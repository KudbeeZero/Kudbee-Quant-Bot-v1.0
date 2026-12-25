"""Tests for the local-JSON intelligence fallback (intelligence/local_store.py).

Pins vector tracking: the store must hold only still-UNRECOVERED vector candles
(all 4 types), with body-based zones, using the canonical TR recovery rule
(both sides of body traded through) — matching the D1 tracker.
"""
from __future__ import annotations

import json
import pandas as pd
import pytest

from kudbee_quant.intelligence import local_store as ls


@pytest.fixture(autouse=True)
def _tmp_store(tmp_path, monkeypatch):
    monkeypatch.setattr(ls, "LEVELS_SNAPSHOT", tmp_path / "levels.json")
    monkeypatch.setattr(ls, "VECTORS_SNAPSHOT", tmp_path / "vectors.json")


def _frame(rows):
    ts = pd.date_range("2026-11-01", periods=len(rows), freq="1D", tz="UTC")
    df = pd.DataFrame(rows, columns=["open", "high", "low", "close", "vector"])
    df.insert(0, "timestamp", ts)
    df["volume"] = 1.0
    return df


def test_recovered_vectors_are_dropped_and_zones_are_real():
    # Recovery = BOTH sides of BODY traded through.
    # Bar 0: bull_climax, body=(100,109). top hit at bar 2 (h=130>=109),
    #   bot hit at bar 1 (l=99<=100) -> RECOVERED.
    # Bar 2: bull_climax, body=(120,129). top hit at bar 3 (h=131>=129),
    #   but bot never hit (all later lows >= 125 > 120) -> UNRECOVERED.
    # Bar 4: bear_climax, body=(131,140). top hit at bar 5 (h=140>=140),
    #   bot hit at bar 5 (l=128<=131) -> RECOVERED.
    df = _frame([
        (100, 110, 100, 109, "bull_climax"),  # 0: RECOVERED
        (105, 106, 99, 105, None),
        (120, 130, 119, 129, "bull_climax"),  # 2: UNRECOVERED (only survivor)
        (129, 131, 125, 128, None),
        (140, 150, 130, 131, "bear_climax"),  # 4: RECOVERED
        (131, 140, 128, 135, None),
    ])
    ls.persist_vectors(df, "btcusdt")
    rows = ls.get_vectors("BTCUSDT")
    assert [r["candle_type"] for r in rows] == ["bull_climax"]
    bull = rows[0]
    assert (bull["candle_low"], bull["candle_high"], bull["body_close"]) == (119.0, 130.0, 129.0)
    assert bull["days_open"] == 3
    assert not any(r["recovered"] for r in rows)


def test_bear_recovery_rule_matches_d1_tracker():
    # bear_climax body = min(99,91)=91, max(99,91)=99.
    # Both-sides recovery: high >= 99 AND low <= 91.
    # Bar 1: high=99.8 >= 99 (top hit), low=90 <= 91 (bot hit) -> RECOVERED.
    df = _frame([
        (99, 100, 90, 91, "bear_climax"),
        (91, 99.8, 90, 95, None),
    ])
    ls.persist_vectors(df, "ETHUSDT")
    assert ls.get_vectors("ETHUSDT") == []


def test_keeps_newest_50_unrecovered():
    # Each bar has body = (p, p*0.99), so body_top = p, body_bot = p*0.99.
    # Later bars have smaller p values, so highs never reach body_top -> NOT recovered.
    rows = [(p, p, p * 0.99, p * 0.99, "bear_climax") for p in (1000 * 0.98 ** i for i in range(60))]
    ls.persist_vectors(_frame(rows), "SOLUSDT")
    out = ls.get_vectors("SOLUSDT")
    assert len(out) == 50
    assert out[-1]["candle_time"].startswith("2026-12-30")  # newest kept, oldest 10 dropped


def test_computes_vector_column_when_absent():
    df = _frame([(1, 2, 0.5, 1.5, None)] * 30).drop(columns=["vector"])
    ls.persist_vectors(df, "ADAUSDT")  # must not raise KeyError
    assert isinstance(ls.get_vectors("ADAUSDT"), list)


def test_levels_roundtrip_one_row_per_date():
    df = pd.DataFrame({"timestamp": ["2026-12-01T10:00:00+00:00"], "ny_date": ["2026-12-01"],
                       "pivot_pp": [100.0], "mlevel_m0": [float("nan")]})
    ls.persist_levels(df, "BTCUSDT")
    df["timestamp"] = ["2026-12-01T11:00:00+00:00"]
    df["pivot_pp"] = [101.0]
    ls.persist_levels(df, "BTCUSDT")
    rows = ls.get_levels("BTCUSDT")
    assert len(rows) == 1 and rows[0]["pivot_pp"] == 101.0 and rows[0]["mlevel_m0"] is None


def test_brief_command_reads_the_real_brief_shape(tmp_path, monkeypatch):
    from kudbee_quant import agent_brief
    from kudbee_quant.journal import TradeJournal
    from kudbee_quant.telegram_commands import cmd_brief

    j = TradeJournal(path=tmp_path / "j.json")
    agent_brief.write(j, out_dir=tmp_path / "data")
    brief = tmp_path / "data" / "agent_brief.json"
    d = json.loads(brief.read_text())
    d["active_trades"] = [{"status": "open"}, {"status": "pending"}]
    d["results"]["current_rules"] = {"closed": 4, "win_rate": 0.25, "avg_r_after_fees": 0.1}
    brief.write_text(json.dumps(d))
    monkeypatch.chdir(tmp_path)

    out = cmd_brief(j)
    assert "Open: 1  |  Pending: 1" in out
    assert "Current rules: 4 closed, 25% win, +0.100R/trade" in out
