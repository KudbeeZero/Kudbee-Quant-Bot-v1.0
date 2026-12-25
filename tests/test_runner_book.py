"""The "let winners run" test book (§100): same signals, own exits, never mixed in."""
from __future__ import annotations

import json
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import pytest

import kudbee_quant.paper.paper as pp
from kudbee_quant.exposure import portfolio_exposure, total_gross_risk
from kudbee_quant.journal import Prediction, TradeJournal, is_test_book
from kudbee_quant.notifications import notify as nt
from kudbee_quant.review import open_trades_report
from kudbee_quant.scorecard import book_of, book_scorecard, today_autopsy

ROOT = Path(__file__).resolve().parent.parent


class _Client:
    def __init__(self, bars=None):
        self.bars = bars

    def klines(self, *a, **k):
        return self.bars if self.bars is not None else pd.DataFrame({"close": [100.0]})


@pytest.fixture
def scan(tmp_path, monkeypatch):
    monkeypatch.setattr(pp, "get_blocking_event", lambda **k: None)
    monkeypatch.setattr(pp, "is_friday_close_window", lambda: False)
    monkeypatch.setattr(pp, "is_monday_open_window", lambda: False)
    monkeypatch.setattr(pp, "build_levels", lambda df: df)
    direction = {"v": 1.0}
    monkeypatch.setattr(pp, "confluence_score", lambda df: pd.DataFrame(
        {"close": [100.0], "atr": [1.0], "strength": [6.0],
         "direction": [direction["v"]], "confluence_pct": [0.6]}))
    j = TradeJournal(path=tmp_path / "j.json", client=_Client())

    def run(**kw):
        direction["v"] = kw.pop("direction", 1.0)
        kw.setdefault("clean_trend_stack", False)
        return pp.paper_scan(["BTCUSDT"], trend_filter=True, journal=j, client=_Client(), **kw)
    run.journal = j
    return run


def test_same_entry_and_stop_different_exit(scan):
    core, run = scan()[0], scan(let_run=True)[0]
    assert (run.entry, run.stop, run.fill_deadline_days) == (core.entry, core.stop, core.fill_deadline_days)
    assert run.setup == core.setup + "_run"
    assert run.deadline_days == pytest.approx(3.0) and core.deadline_days == pytest.approx(1.0)
    assert run.target_r == pp.RUNNER_TARGET_R and core.target_r == 3.0
    assert "no target" in run.note
    assert scan(let_run=True) == []            # one open trade per book


def test_neither_side_uses_up_the_others_risk_cap(scan):
    """Cap = two trades per coin. A test trade must not take a real book's slot."""
    assert scan(let_run=True)
    assert scan()                               # core opens despite the test trade
    j = scan.journal
    j.add(Prediction(**{**_trade("x_tf_cts"), "status": "open"}))   # real books now full
    j.predictions = [p for p in j.predictions if not is_test_book(p)]
    assert scan(let_run=True)                   # test book opens although the cap is full


def _trade(setup, r=None, **kw):
    now = datetime.now(timezone.utc).isoformat()
    d = dict(symbol="BTCUSDT", kind="bracket", level=100.0, entry=100.0, stop=98.5, target=104.5,
             direction=1.0, target_r=3.0, deadline_days=3.0, timeframe="1h", setup=setup)
    if r is not None:
        d.update(status="hit" if r > 0 else "miss", outcome_r=r, resolved_at=now, filled_at=now)
    return {**d, **kw}


@pytest.mark.parametrize("direction", [1.0, -1.0])
def test_runs_past_3r_and_closes_at_the_deadline(tmp_path, direction):
    """+8R at the 72h exit is recorded as +8R, for shorts too (whose 99R 'target' is
    below zero and so can never be touched)."""
    start = datetime.now(timezone.utc) - timedelta(hours=80)
    ts = pd.date_range(start, periods=79, freq="h")
    px = [100 + direction * min(i, 60) * 0.2 for i in range(79)]
    bars = pd.DataFrame({"timestamp": ts, "open": px, "high": px, "low": px, "close": px})
    j = TradeJournal(path=tmp_path / "j.json", client=_Client(bars))
    j.add(Prediction(**_trade("core_60pct_tf_run", direction=direction, stop=100 - direction * 1.5,
                              target=100 + direction * 1.5 * 99, target_r=99.0,
                              created_at=start.isoformat())))
    j.check_open()
    assert j.predictions[0].status == "hit"
    assert j.predictions[0].outcome_r == pytest.approx(8.0)


@pytest.fixture
def mixed(tmp_path):
    j = TradeJournal(path=tmp_path / "j.json", client=_Client(pd.DataFrame()))
    for s, r in (("core_60pct_tf", -1.0), ("core_60pct_tf_run", 20.0),
                 ("core_60pct_tf", None), ("core_60pct_tf_run", None)):
        j.add(Prediction(**_trade(s, r)))
    return j


def test_headline_numbers_leave_the_test_book_out(mixed):
    j = mixed
    assert j.venue_record()["crypto"]["n"] == 1
    assert j.source_record()["bot"]["n"] == 1
    assert [r["r"] for r in j.resolved_series()] == [-1.0]
    assert j.symbol_record()["n"].sum() == 1 and j.session_record()["n"].sum() == 1
    assert open_trades_report(j, j.client)["portfolio"]["total_open"] == 1
    assert total_gross_risk(j.predictions) == pytest.approx(0.01)
    assert portfolio_exposure(j.predictions)[0].n_long == 1
    assert today_autopsy(j)["n"] == 1
    sc = book_scorecard(j)
    assert sc["overall"]["n"] == 1
    assert sc["books"]["runner(_run)"]["n"] == 1      # but it IS scored on its own


def test_silent_except_one_summary_line(mixed, monkeypatch):
    sent = []
    monkeypatch.setattr(nt, "telegram_enabled", lambda: True)
    monkeypatch.setattr(nt, "send_telegram", lambda t, *a, **k: sent.append(t) or True)
    test_only = [p for p in mixed.predictions if is_test_book(p)]
    assert not nt.notify_trades_opened(test_only) and not nt.notify_trades_resolved(test_only)
    assert nt.notify_trade_open_events(test_only) == nt.notify_trade_close_events(test_only) == 0
    assert sent == []
    line = nt.test_book_line(mixed.predictions)
    assert line.startswith("Test (let winners run): 1 active  ·  1 closed (+19.")
    assert nt.test_book_line([]) is None
    assert nt._book_label("core_60pct_tf_run") == "test"
    assert book_of("core_60pct_tf_cts") == "trend(_cts)"


def test_heartbeat_workflow_filter_skips_the_test_book(tmp_path):
    """The heartbeat message counts trades with jq, outside the Python helpers."""
    wf = (ROOT / ".github/workflows/telegram-heartbeat.yml").read_text()
    main = next(ln for ln in wf.splitlines() if ln.strip().startswith("MAIN=")).split("'")[1]
    f = tmp_path / "j.json"
    f.write_text(json.dumps([{"setup": "a_tf"}, {"setup": None}, {"setup": "a_tf_run"}]))
    assert subprocess.check_output(["jq", main + "length", str(f)], text=True).strip() == "2"


def test_scan_saves_level_snapshots(scan, monkeypatch):
    """A wrong relative import made every scan skip this, so Telegram /levels had no data."""
    from kudbee_quant.intelligence import local_store
    saved = []
    monkeypatch.setattr(local_store, "persist_levels", lambda f, s, **k: saved.append(("levels", s)))
    monkeypatch.setattr(local_store, "persist_vectors", lambda f, s, **k: saved.append(("vectors", s)))
    scan()
    assert saved == [("levels", "BTCUSDT"), ("vectors", "BTCUSDT")]
