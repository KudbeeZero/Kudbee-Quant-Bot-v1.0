"""A failed or incomplete scan must never look healthy, and Telegram must not be flooded (§123)."""
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import pytest

from kudbee_quant import cli
from kudbee_quant.journal import Prediction, TradeJournal
from kudbee_quant.notifications import heartbeat as hb
from kudbee_quant.notifications import scan_health as sh
from kudbee_quant.paper import paper

NOW = datetime(2026, 12, 28, 9, 3, tzinfo=timezone.utc)
EXPECT = ["core", "trend"]
ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def run(tmp_path):
    steps, journal = tmp_path / "steps.jsonl", tmp_path / "journal.json"
    journal.write_text(json.dumps([{"id": "a"}]))

    def go(*rows, expect=EXPECT):
        for name, facts in rows:
            sh.note_step(name, path=steps, **facts)
        out = sh.judge(expect, now=NOW, steps_path=steps, journal_path=journal)
        assert not steps.exists()       # the next run starts clean
        return out
    go.journal, go.steps = journal, steps
    return go


GOOD = {"ok": ["BTC"], "failed": [], "stale": []}


@pytest.mark.parametrize("rows,state,says", [
    ([("core", GOOD), ("trend", GOOD)], "healthy", None),
    ([("core", {**GOOD, "failed": ["SOL"]}), ("trend", GOOD)], "degraded", "no data for SOL"),
    ([("core", {**GOOD, "stale": ["ADA"]}), ("trend", GOOD)], "degraded", "old data for ADA"),
    ([("core", GOOD)], "degraded", "trend did not run"),
    ([("core", GOOD), ("trend", {"error": "KeyError"})], "degraded", "trend stopped (KeyError)"),
    ([("core", {"error": "RuntimeError"}), ("trend", GOOD)], "failed", "core stopped"),
    ([("trend", GOOD)], "failed", "core did not run"),
    ([], "failed", "core did not run"),
    ([("core", {**GOOD, "new": ["a", "lost"]}), ("trend", GOOD)], "failed", "missing from the journal"),
    ([("core", {**GOOD, "seconds": 1500}), ("trend", GOOD)], "degraded", "took 25 minutes"),
])
def test_states(run, rows, state, says):
    out = run(*rows)
    assert out["state"] == state
    assert says is None and not out["reasons"] or says in "; ".join(out["reasons"])


def test_broken_journal_and_garbled_notes_are_failures(run):
    run.journal.write_text('[{"id": "a"')
    assert "journal cannot be read" in run(("core", GOOD), ("trend", GOOD))["reasons"][0]
    run.steps.write_text("not json\n[1]\n")
    assert run()["state"] == "failed"


def test_failed_scan_is_not_stamped_and_shows(tmp_path, run):
    p = tmp_path / "hb.json"
    hb.record_run(path=p, now=NOW - timedelta(hours=1), scan=run(("core", GOOD), ("trend", GOOD)))
    hb.record_run(path=p, now=NOW, scan=run(("core", {"error": "RuntimeError"}), ("trend", GOOD)))
    health = hb.load_health(path=p, now=NOW)
    assert health["runs_24h"] == 1 and health["state"] == "failed" and health["gap_min"] == 60
    assert hb.health_line(health).startswith("⚠️ Latest scan failed: core stopped (RuntimeError)")
    assert hb.load_health(path=p, now=NOW + timedelta(hours=9))["state"] == "failed"
    hb.record_run(path=p, now=NOW, scan=run(("core", GOOD), ("trend", GOOD)))
    assert hb.load_health(path=p, now=NOW)["state"] == "healthy"
    assert hb.load_health(path=p, now=NOW + timedelta(hours=4))["state"] == "stale"


def _alerts(states):
    kept, sent = {}, []
    for i, state in enumerate(states):
        scan = {"state": state, "reasons": ["x"], "journal": {"readable": True, "missing": []}}
        text, kept = sh.next_alert(kept, scan, NOW + timedelta(hours=i))
        if text:
            sent.append((i, text))
    return sent


def test_alerts_only_when_trouble_lasts():
    h, d, f = "healthy", "degraded", "failed"
    assert _alerts([h, f, h, d, h, d, d, h]) == []                      # passing faults stay quiet
    assert [i for i, _ in _alerts([f] * 30)] == [1, 25]                 # once, then once a day
    assert [i for i, _ in _alerts([d] * 20 + [h, h])] == [2, 20]        # once, then "healthy again" once
    assert [i for i, _ in _alerts([d, d, d, d, f, f, f])] == [2, 5]     # getting worse is news
    # flipping between bad kinds must not reset the quiet period
    assert len(_alerts([d, d, d, f, f, d, f, f, d, d, d])) == 2


def test_lost_order_alerts_at_once_but_not_every_hour():
    scan = {"state": "failed", "reasons": ["1 new order(s) missing"], "journal": {"readable": True, "missing": ["z"]}}
    text, kept = sh.next_alert({}, scan, NOW)
    assert text
    assert sh.next_alert(kept, scan, NOW + timedelta(hours=1))[0] is None


class _Feed:
    """Quiet market; the coins in ``dead`` raise, the ones in ``old`` stopped updating."""
    def __init__(self, dead=(), old=()):
        self.dead, self.old, self.asked = dead, old, []

    def klines(self, symbol, interval="1h", limit=600):
        self.asked.append(symbol)
        if symbol in self.dead:
            raise ConnectionError("secret-url")
        end = pd.Timestamp.now("UTC").floor("h") - pd.Timedelta(hours=9 if symbol in self.old else 1)
        c = pd.Series([100.0 + (i % 7) * 0.1 for i in range(300)])
        return pd.DataFrame({"timestamp": pd.date_range(end=end, periods=300, freq="h"), "open": c, "high": c + 1,
                             "low": c - 1, "close": c, "volume": 1000.0})


@pytest.fixture
def scan(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    for gate in ("is_friday_close_window", "is_monday_open_window", "_manual_paused"):
        monkeypatch.setattr(paper, gate, lambda *a, **k: False)
    monkeypatch.setattr(paper, "get_blocking_event", lambda **k: None)

    def go(feed):
        report = {}
        j = TradeJournal(path=tmp_path / "j.json", client=feed)
        paper.paper_scan(["AAAUSDT", "BBBUSDT", "CCCUSDT"], interval="1h", journal=j, client=feed, report=report, min_pct=2)
        return report
    return go


def test_one_dead_coin_does_not_stop_the_rest(scan):
    feed = _Feed(dead=["AAAUSDT"], old=["CCCUSDT"])
    r = scan(feed)
    assert feed.asked == ["AAAUSDT", "BBBUSDT", "CCCUSDT"]
    assert (r["requested"], r["ok"], r["failed"], r["stale"]) == (3, ["BBBUSDT", "CCCUSDT"], ["AAAUSDT"], ["CCCUSDT"])


def test_no_data_at_all_is_an_error(scan):
    with pytest.raises(RuntimeError, match="no market data"):
        scan(_Feed(dead=["AAAUSDT", "BBBUSDT", "CCCUSDT"]))


def test_trade_check_names_the_coins_it_could_not_check(tmp_path):
    j = TradeJournal(path=tmp_path / "j.json", client=_Feed(dead=["DDDUSDT"]))
    old = (datetime.now(timezone.utc) - timedelta(hours=5)).isoformat()
    j.add(Prediction(symbol="DDDUSDT", kind="bracket", level=1, entry=1, stop=0.9, target=1.3, direction=1.0,
                     deadline_days=1, created_at=old))
    j.check_open()
    assert j.check_failed == ["DDDUSDT"]


def test_workflow_and_cli_agree_on_the_steps(tmp_path, monkeypatch, capsys):
    """Run the workflow's own command line: every step it expects must be one the CLI writes."""
    text = (ROOT / ".github/workflows/paper-trade-confluence.yml").read_text()
    expect = re.search(r"record-run --expect (.*)", text).group(1)
    names = [a or b for a, b in re.findall(r'"([^"]+)"|(\S+)', expect)]
    src = Path(cli.__file__).read_text()
    checks = re.findall(r'journal-check --step "([^"]+)"', text)
    assert names[0] == sh.CORE and all(f'"{n}"' in src for n in names[1:] if n not in checks)
    assert text.count("cli paper-scan") == len(names) - len(checks)
    monkeypatch.chdir(tmp_path)
    Path("data").mkdir()
    Path("data/journal.json").write_text("[]")
    sent = []
    monkeypatch.setattr("kudbee_quant.notifications.notify.notify_error", lambda t, d="": sent.append(t))
    parser_args = type("A", (), {"expect": names})
    cli._record_run(parser_args)                    # nothing ran: failed, quiet the first time
    assert not sent and "System state: failed" in capsys.readouterr().out
    cli._record_run(parser_args)
    assert len(sent) == 1 and "core did not run" in sent[0]


def test_verify_saved_reports_lost_orders():
    import importlib.util
    spec = importlib.util.spec_from_file_location("vs", ROOT / "scripts/verify_saved.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert mod.missing([{"id": "a"}, {"id": "b"}], [{"id": "b"}, {"id": "c"}]) == ["a"]


def test_a_failed_write_is_loud_and_never_reads_as_the_old_healthy_state(tmp_path, monkeypatch, capsys):
    beat = tmp_path / "heartbeat.json"
    hb.record_run(path=beat, now=NOW, scan={"state": "healthy", "reasons": []})
    before = beat.read_text()

    def full_disk(self, *a, **k):
        raise OSError("disk full")
    monkeypatch.setattr(Path, "write_text", full_disk)
    with pytest.raises(OSError):
        hb.record_run(path=beat, now=NOW, scan={"state": "failed", "reasons": ["core stopped"]})
    assert beat.read_text() == before                       # the old file is intact, not half written
    got = hb.load_health(path=beat, now=NOW)
    assert got["state"] == "failed" and hb.UNSAVED_REASON in got["reasons"]

    said = []
    monkeypatch.setattr(hb, "HEARTBEAT_PATH", beat)
    monkeypatch.setattr("kudbee_quant.notifications.notify.notify_error", lambda *a, **k: said.append(a[0]))
    with pytest.raises(SystemExit) as stop:
        cli._record_run(type("A", (), {"expect": []})())
    assert stop.value.code == 1 and "could not be saved" in said[0] and "::error::" in capsys.readouterr().out

    monkeypatch.undo()                                       # the disk is back: the marker goes
    hb.record_run(path=beat, now=NOW, scan={"state": "healthy", "reasons": []})
    assert hb.load_health(path=beat, now=NOW)["state"] == "healthy"


CHECKS = ["trade check: core", "trade check: trend"]


@pytest.mark.parametrize("gone", CHECKS)
def test_either_trade_check_missing_is_reported(run, gone):
    rows = [("core", GOOD), ("trend", GOOD)] + [(n, {"failed": []}) for n in CHECKS if n != gone]
    out = run(*rows, expect=["core", "trend", *CHECKS])
    assert out["state"] == "degraded" and f"{gone} did not run" in out["reasons"]


def test_the_workflow_names_every_step_once_and_hides_no_health_error():
    text = (ROOT / ".github/workflows/paper-trade-confluence.yml").read_text()
    used = re.findall(r'journal-check --step "([^"]+)"', text)
    assert used == CHECKS and len(re.findall(r"cli journal-check", text)) == len(CHECKS)
    record = re.search(r"cli record-run --expect (.*)", text).group(1)
    assert "|| true" not in record and all(f'"{n}"' in record for n in CHECKS)
    assert "steps.health.outcome == 'failure'" in text
    assert text.index("- name: Fail if the health record") > text.index("bash scripts/commit_journal.sh")


def test_workflows_are_valid_yaml():
    """An unquoted ": " in a one-line ``run:`` stops the whole workflow from loading."""
    for path in (ROOT / ".github/workflows").glob("*.yml"):
        for line in path.read_text().splitlines():
            cmd = re.match(r"\s*(?:- )?run:\s+([^|>\s\"'].*)", line)
            assert not (cmd and ": " in cmd.group(1)), f"{path.name}: {line.strip()}"
    yaml = pytest.importorskip("yaml")
    for path in (ROOT / ".github/workflows").glob("*.yml"):
        yaml.safe_load(path.read_text())
