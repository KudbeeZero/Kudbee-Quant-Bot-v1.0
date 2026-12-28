"""The public Lab says what its data and engine actually do (§129)."""
import csv
import inspect
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from kudbee_quant.backtest import live_rules
from kudbee_quant.backtest.money import simulate_account, trade_log
from kudbee_quant.intelligence.event_calendar import is_friday_close_window, is_monday_open_window
from kudbee_quant.paper import paper as paper_bot

ROOT = Path(__file__).resolve().parent.parent
PAGE = " ".join((ROOT / "lab.html").read_text().split())


def _lab():
    return json.loads((ROOT / "assets/js/lab-data.js").read_text().split("= ", 1)[1].rstrip().rstrip(";"))


def _sample():
    return pd.read_csv(ROOT / "docs/research/lab_equity_trades.csv", parse_dates=["timestamp", "exit_timestamp"])


def test_published_curves_are_the_saved_trades_at_full_resolution_in_fill_order():
    trades, lab = _sample(), _lab()
    assert trades.timestamp.is_monotonic_increasing and len(trades) == 300
    for name, c in lab["equity"]["curves"].items():
        r = simulate_account(trades, 100.0, mode=c["mode"], risk_frac=c["risk_frac"] or 0.02, leverage=c["leverage"])
        assert np.allclose(c["curve"], r.equity_curve, rtol=1e-6, atol=1e-3), name   # saved to 4 decimals
        curve = np.array(c["curve"])
        assert c["peak_at"] <= c["trough_at"] and curve[c["trough_at"]] == pytest.approx(c["trough"], abs=0.01)
        assert curve.argmin() == c["low_at"] and curve.argmax() == c["high_at"]


def test_the_sizing_story_on_the_page_matches_the_data():
    c = _lab()["equity"]["curves"]["10x full notional"]
    assert f"fell to ${c['low']:.0f} early (trade {c['low_at']})" in PAGE
    assert f"near ${round(c['peak'], -3):,.0f} (trade {c['peak_at']})" in PAGE
    assert f"down to ${c['trough']:.0f} by trade {c['trough_at']}" in PAGE
    assert f"ended near ${round(c['final'], -2):,.0f}" in PAGE
    assert "luck of the order" not in PAGE


def test_order_changes_the_path_and_the_stop_out_but_not_the_end():
    trades = _sample()
    ends, falls = [], []
    for seed in range(20):
        r = simulate_account(trades.sample(frac=1, random_state=seed), 100.0, mode="full_notional",
                             leverage=10.0, ruin_floor=0.0)
        ends.append(r.equity_final)
        falls.append(r.max_drawdown_pct)
    assert np.allclose(ends, ends[0], rtol=1e-6)
    assert max(falls) - min(falls) > 1


def test_ruin_is_a_share_of_the_starting_balance_not_of_the_high():
    trades = pd.DataFrame({"net_r": [3.0] * 5 + [-1.0] * 3, "stop_pct": [0.05] * 8})
    r = simulate_account(trades, 100.0, mode="full_notional", leverage=10.0)
    assert r.max_drawdown_pct < -80 and r.equity_final > 10 and not r.ruined


def test_stated_differences_from_the_paper_bot_are_the_real_ones():
    lab_fill = inspect.signature(trade_log).parameters["entry_window"].default
    assert f"can fill for {lab_fill} hours; the paper bot keeps it for {paper_bot._FILL_BARS}" in PAGE
    assert live_rules.FILL_BARS == paper_bot._FILL_BARS
    assert inspect.signature(trade_log).parameters["max_bars"].default == paper_bot._DEADLINE_BARS == 24
    friday = pd.Timestamp("2026-12-25T18:00Z")
    monday = pd.Timestamp("2026-12-28T01:00Z")
    assert is_friday_close_window(now=friday) and not is_friday_close_window(now=friday - pd.Timedelta("1h"))
    assert is_monday_open_window(now=monday) and not is_monday_open_window(now=monday + pd.Timedelta("1h"))
    assert "Friday 18:00 UTC" in PAGE and "Monday before 02:00 UTC" in PAGE
    assert "limit=600" in inspect.getsource(paper_bot.paper_scan) and "latest 600 candles" in PAGE
    for phrase in ("Fill window", "Deadline", "Pauses", "Overlapping positions", "History used"):
        assert f"<strong>{phrase}:</strong>" in PAGE


def test_open_at_once_is_counted_from_the_saved_trades():
    t = _sample()
    most = max(((t.timestamp <= x) & (t.exit_timestamp >= x)).sum() for x in t.timestamp)
    assert most == _lab()["equity"]["sample"]["most_open"]
    assert 'id="most-open"' in PAGE


def test_vector_lab_rows_say_what_they_compare_and_measure():
    with open(ROOT / "docs/research/vector_lab/round2_results.csv") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 124
    for r in rows:
        if r["test"].startswith("V08"):
            assert r["measure"].startswith("probability") and r["net"] == ""
        else:
            assert r["measure"] == "gross R" and r["net"] != ""
        if r["test"].startswith("V14b"):
            assert "used gap" in r["compared_with"] and "vector" not in r["case"] + r["compared_with"]
        if r["test"].startswith("V15"):
            assert "3x volume" in r["case"]
            assert ("1.5x to 2x" in r["compared_with"]) == r["test"].endswith("1.5-2x")
    page = (ROOT / "vector-lab.html").read_text()
    script = (ROOT / "assets/js/vector-lab.js").read_text()
    assert not re.search(r"<th>(Vector|Ordinary|Net R)</th>", page)
    assert all(h in page for h in ("<th>Measure</th>", "<th>Case</th>", "<th>Compared with</th>", "<th>Case net R</th>"))
    assert "d.compared_with" in script and "d.measure" in script
