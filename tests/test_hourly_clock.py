"""Runs scripts/hourly_clock.sh against a fake `gh` and a fake clock (§100)."""
from __future__ import annotations

import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
WF = ROOT / ".github" / "workflows"
START = int(datetime(2026, 12, 25, 10, 30, tzinfo=timezone.utc).timestamp())

GH = """#!/usr/bin/env bash
case "$*" in
  *status=pending*) echo "${FAKE_PENDING:-0}" ;;
  *per_page=1*) echo "$FAKE_LAST" ;;
  *telegram-poll*) echo "$(cat "$FAKE/now") $*" >> "$FAKE/calls"; exit "${FAKE_POLL_FAIL:-0}" ;;
  *dispatches*) echo "$(cat "$FAKE/now") $*" >> "$FAKE/calls"; exit "${FAKE_FAIL:-0}" ;;
esac
"""
DATE = '#!/usr/bin/env bash\ncat "$FAKE/now"\n'
SLEEP = '#!/usr/bin/env bash\necho $(( $(cat "$FAKE/now") + $1 )) > "$FAKE/now"\n'


@pytest.fixture
def clock(tmp_path):
    for name, body in (("gh", GH), ("date", DATE), ("sleep", SLEEP)):
        (tmp_path / name).write_text(body)
        (tmp_path / name).chmod(0o755)
    (tmp_path / "now").write_text(str(START))

    def run(**env):
        r = subprocess.run(["bash", str(ROOT / "scripts" / "hourly_clock.sh")], text=True,
                           capture_output=True, timeout=60,
                           env={**os.environ, "PATH": f"{tmp_path}:{os.environ['PATH']}",
                                "FAKE": str(tmp_path), "GITHUB_REPOSITORY": "o/r",
                                "FAKE_LAST": "2026-12-25T09:02:00Z", **env})
        calls = (tmp_path / "calls").read_text().splitlines() if (tmp_path / "calls").exists() else []
        out = []
        for c in calls:
            t = datetime.fromtimestamp(int(c.split()[0]), timezone.utc).strftime("%H:%M")
            kind = ("scan" if "paper-trade-confluence.yml" in c
                    else "poll" if "telegram-poll.yml" in c else "handover")
            out.append((t, kind))
        return r, out
    return run


def test_scans_two_minutes_past_every_hour_then_hands_over(clock):
    r, calls = clock()
    assert r.returncode == 0, r.stderr
    hours = ["10:30", "11:02", "12:02", "13:02", "14:02", "15:02"]
    assert calls == [(t, k) for t in hours for k in ("scan", "poll")] + [("15:02", "handover")]


def test_does_not_repeat_an_hour_already_scanned(clock):
    _, calls = clock(FAKE_LAST="2026-12-25T10:02:10Z")
    assert calls[0] == ("11:02", "scan")


def test_a_failing_poll_does_not_stop_the_clock(clock):
    r, calls = clock(FAKE_POLL_FAIL="1")
    assert r.returncode == 0 and calls[-1] == ("15:02", "handover")
    assert sum(kind == "scan" for _, kind in calls) == 6


def test_waiting_copy_takes_over_instead_of_a_second_one(clock):
    r, calls = clock(FAKE_PENDING="1")
    assert r.returncode == 0 and ("15:02", "handover") not in calls


def test_a_dead_token_stops_instead_of_looping(clock):
    r, calls = clock(FAKE_FAIL="1")
    assert r.returncode == 1
    assert "handover" not in [kind for _, kind in calls]
    assert len(calls) == 9                       # three hours, three tries each


def test_names_and_time_limits_match_the_workflows():
    sh = (ROOT / "scripts" / "hourly_clock.sh").read_text()
    wf = (WF / "hourly-clock.yml").read_text()
    for name in ("paper-trade-confluence.yml", "hourly-clock.yml", "telegram-poll.yml"):
        assert name in sh and "workflow_dispatch:" in (WF / name).read_text()
    assert "actions: write" in wf
    # The script must end well before the job timeout, which must be under GitHub's 6h.
    assert "MAX_SECONDS:-19200" in sh and "timeout-minutes: 350" in wf
