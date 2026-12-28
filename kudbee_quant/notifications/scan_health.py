"""Is the hourly scan really working? One of four states, and an alert only when it matters (§123).

    healthy   every step ran and every coin's data was read and fresh
    degraded  the core scan worked, but something was missing (named in ``reasons``)
    failed    the core scan did not work, or the journal lost an order: this hour does not count
    stale     no good scan for ``STALE_AFTER_MIN`` (worked out when read, since nothing ran to write it)

The workflow's scan steps never fail the job, so one broken book cannot stop the others. Each step
therefore notes how it went (``note_step``); ``judge`` reads the notes once at the end of the run.
Nothing here can change a trade. The repo is public: notes hold error types, never error text.
"""
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

STEPS_PATH = Path("data/scan_steps.jsonl")   # this run's notes; git-ignored
JOURNAL_PATH = Path("data/journal.json")
CORE = "core"
SLOW_AFTER_S = 20 * 60
# Consecutive bad runs before Telegram hears about it. One bad run is usually a passing network fault,
# and the hour's backup run tries a failed scan again.
ALERT_AFTER = {"failed": 2, "degraded": 3}
REMIND_AFTER = timedelta(hours=24)


def note_step(name: str, *, path: Path | None = None, **facts) -> None:
    """Append one step's facts. Never raises: a note must not break a scan."""
    path = path or STEPS_PATH
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a") as fh:
            fh.write(json.dumps({"step": name, **facts}) + "\n")
    except (OSError, TypeError):
        pass


def _read_steps(path: Path) -> dict[str, dict]:
    steps: dict[str, dict] = {}
    try:
        lines = path.read_text().splitlines()
    except OSError:
        return steps
    for line in lines:
        try:
            row = json.loads(line)
            name = row.pop("step")
        except (ValueError, KeyError, TypeError, AttributeError):
            continue        # an unreadable note leaves its step missing, which is reported
        old = steps.get(name)
        if old:             # a step that wrote twice: keep all facts and the worst of both
            row = {**old, **row, "failed": [*old.get("failed", []), *row.get("failed", [])],
                   "error": row.get("error") or old.get("error"),
                   "seconds": old.get("seconds", 0) + row.get("seconds", 0)}
        steps[name] = row
    return steps


def _journal_facts(path: Path, new_ids: set[str]) -> dict:
    try:
        ids = {p["id"] for p in json.loads(path.read_text())}
    except (OSError, ValueError, KeyError, TypeError):
        return {"readable": False, "orders": 0, "missing": sorted(new_ids)}
    return {"readable": True, "orders": len(ids), "missing": sorted(new_ids - ids)}


def judge(expect: list[str], *, now: datetime | None = None, steps_path: Path | None = None,
          journal_path: Path | None = None) -> dict:
    """Read and clear this run's notes and decide how the run went."""
    steps_path = steps_path or STEPS_PATH
    steps = _read_steps(steps_path)
    steps_path.unlink(missing_ok=True)
    journal = _journal_facts(journal_path or JOURNAL_PATH, {i for s in steps.values() for i in s.get("new", [])})
    core, reasons = steps.get(CORE), []
    if not journal["readable"]:
        reasons.append("the journal cannot be read")
    elif journal["missing"]:
        reasons.append(f"{len(journal['missing'])} new order(s) missing from the journal")
    failed = bool(reasons) or core is None or bool(core.get("error"))
    for name in [*expect, *(s for s in steps if s not in expect)]:
        s = steps.get(name)
        if s is None:
            reasons.append(f"{name} did not run")
            continue
        if s.get("error"):
            reasons.append(f"{name} stopped ({s['error']})")
        elif s.get("failed"):
            reasons.append(f"{name}: no data for {', '.join(dict.fromkeys(s['failed']))}")
        if s.get("stale"):
            reasons.append(f"{name}: old data for {', '.join(s['stale'])}")
    seconds = round(sum(s.get("seconds", 0) for s in steps.values()), 1)
    if seconds > SLOW_AFTER_S:
        reasons.append(f"the scan took {seconds / 60:.0f} minutes")
    return {"at": (now or datetime.now(timezone.utc)).isoformat(),
            "state": "failed" if failed else "degraded" if reasons else "healthy",
            "reasons": list(dict.fromkeys(reasons)), "seconds": seconds, "journal": journal, "steps": steps}


def next_alert(prev: dict | None, scan: dict, now: datetime) -> tuple[str | None, dict]:
    """(message to send or None, state to keep). Speaks when trouble lasts, once a day while it
    goes on, at once if the journal lost something, and once when it is over."""
    prev = prev or {}
    state = scan["state"]
    if state == "healthy":
        told = prev.get("told")
        return (f"Scans are healthy again (they were {told})." if told else None), {}
    runs = prev.get("runs", 0) + 1
    fails = prev.get("fails", 0) + 1 if state == "failed" else 0
    keep = {"runs": runs, "fails": fails, "told": prev.get("told"), "told_at": prev.get("told_at")}
    lost = not scan["journal"]["readable"] or bool(scan["journal"]["missing"])
    due = lost or (fails >= ALERT_AFTER["failed"] if state == "failed" else runs >= ALERT_AFTER["degraded"])
    worse = state == "failed" and prev.get("told") != "failed"
    remind = not prev.get("told_at") or now - datetime.fromisoformat(prev["told_at"]) >= REMIND_AFTER
    if not (due and (worse or remind)):
        return None, keep
    word = "failing" if state == "failed" else "incomplete"
    n = fails if state == "failed" else runs
    keep.update(told=state, told_at=now.isoformat())
    return f"Scans are {word} ({n} in a row): {'; '.join(scan['reasons'])}.", keep
