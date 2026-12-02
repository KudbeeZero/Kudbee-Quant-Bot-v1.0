"""Tests for the local-JSON intelligence fallback (intelligence/local_store.py).

Pins the 2026-12-02 /vectors fix: the store must hold only still-UNRECOVERED climax
candles, with real zones (the candle's own high/low), using the same recovery rule as
the D1 tracker — not the 50 oldest climaxes with blank zones.
"""
from __future__ import annotations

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
    df = _frame([
        (100, 110, 100, 109, "bull_climax"),  # 0: later low 99 <= 100.3 -> RECOVERED
        (105, 106, 99, 105, None),
        (120, 130, 119, 129, "bull_climax"),  # 2: later lows stay >= 125 -> UNRECOVERED
        (129, 131, 125, 128, None),
        (140, 150, 130, 131, "bear_climax"),  # 4: later highs <= 140 -> UNRECOVERED
        (131, 140, 128, 135, None),
    ])
    ls.persist_vectors(df, "btcusdt")
    rows = ls.get_vectors("BTCUSDT")
    assert [r["candle_type"] for r in rows] == ["bull_climax", "bear_climax"]
    bull, bear = rows
    assert (bull["candle_low"], bull["candle_high"], bull["body_close"]) == (119.0, 130.0, 129.0)
    assert bull["days_open"] == 3 and bear["days_open"] == 1
    assert not any(r["recovered"] for r in rows)


def test_bear_recovery_rule_matches_d1_tracker():
    # bear climax high 100 -> recovered once a later high >= 100*(1-0.003) = 99.7
    df = _frame([
        (99, 100, 90, 91, "bear_climax"),
        (91, 99.8, 90, 95, None),
    ])
    ls.persist_vectors(df, "ETHUSDT")
    assert ls.get_vectors("ETHUSDT") == []


def test_keeps_newest_50_unrecovered():
    rows = [(p, p, p * 0.99, p * 0.99, "bear_climax") for p in (1000 * 0.98 ** i for i in range(60))]
    ls.persist_vectors(_frame(rows), "SOLUSDT")   # highs fall 2%/bar > 0.3% tol -> none recovered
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
