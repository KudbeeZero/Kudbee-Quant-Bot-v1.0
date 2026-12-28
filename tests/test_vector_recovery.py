import numpy as np
import pandas as pd
import pytest

from kudbee_quant.signals.vector_recovery import first_reach, milestone_price, vector_zones


def _df(rows, kinds):
    o, h, lo, c = map(list, zip(*rows))
    return pd.DataFrame({"timestamp": pd.date_range("2026-01-01", periods=len(rows), freq="h", tz="UTC"),
                         "open": o, "high": h, "low": lo, "close": c, "volume": 10.0, "avg_volume": 5.0,
                         "atr": 4.0, "vector": kinds})


BULL = (100.0, 111, 99, 110.0)          # body 100-110: 25% = 107.5, 50% = 105, 75% = 102.5, 100% = 100
BEAR = (110.0, 111, 99, 100.0)          # 25% = 102.5 ... 100% = 110


def test_levels_match_the_owner_example():
    assert [milestone_price(100, 110, p) for p in (.25, .5, .75, 1)] == [107.5, 105, 102.5, 100]
    assert [milestone_price(110, 100, p) for p in (.25, .5, .75, 1)] == [102.5, 105, 107.5, 110]


@pytest.mark.parametrize("low,pct,hit", [(107.51, .249, 0), (107.5, .25, 1), (105.0, .50, 2), (102.5, .75, 3),
                                         (100.0, 1.0, 4), (90.0, 1.0, 4)])
def test_exact_boundaries_and_several_milestones_in_one_candle(low, pct, hit):
    z = vector_zones(_df([BULL, (110, 111, low, 110)], ["bull_climax", "neutral"]), "x", "1h").iloc[0]
    assert z.max_recovery == pytest.approx(pct, abs=1e-3)
    assert [z[f"bars_{k}"] for k in (25, 50, 75, 100)] == [1] * hit + [-1] * (4 - hit)


def test_bearish_mirror_and_timing():
    z = vector_zones(_df([BEAR, (100, 102, 99, 101), (101, 106, 100, 104)],
                         ["bear_rising", "neutral", "neutral"]), "x", "1h").iloc[0]
    assert (z.direction, z.max_recovery, z.bars_25, z.bars_50, z.bars_75) == (-1, 0.6, 2, 2, -1)
    assert z.unrecovered == pytest.approx(4.0)


def test_the_vector_candle_itself_never_counts_and_later_bars_never_rewrite_the_past():
    rows = [BULL, (110, 112, 109, 111), (111, 112, 104, 105)]
    kinds = ["bull_climax", "neutral", "neutral"]
    now = vector_zones(_df(rows[:2], kinds[:2]), "x", "1h").iloc[0]
    later = vector_zones(_df(rows, kinds), "x", "1h").iloc[0]
    assert now.max_recovery == pytest.approx(0.1) and now.bars_25 == -1   # only the next candle (109), not its own low (99)
    assert later.bars_50 == 2 and now.id == later.id           # same zone after a restart, not a second one


def test_zero_and_tiny_bodies_are_not_zones():
    df = _df([(100, 105, 95, 100), (100, 105, 95, 100.3)], ["bull_climax", "bull_climax"])
    assert vector_zones(df, "x", "1h").empty


def test_retests_count_separate_visits():
    rows = [BULL, (112, 113, 111, 112), (112, 113, 108, 112), (112, 113, 109, 112), (112, 113, 111, 112),
            (112, 113, 109, 112)]
    z = vector_zones(_df(rows, ["bull_climax"] + ["neutral"] * 5), "x", "1h").iloc[0]
    assert z.retests == 2


def test_first_reach_respects_the_horizon_and_the_end_of_data():
    high, low = np.array([10.0, 10, 10, 10]), np.array([9.0, 8, 7, 6])
    got = first_reach(high, low, np.array([7.0, 7.0, 1.0, 7.0]), np.array([1, 1, 1, 1]), np.array([0, 0, 2, 4]), 2)
    assert got.tolist() == [-1, -1, -1, -1]
    assert first_reach(high, low, np.array([7.0]), np.array([1]), np.array([1]), 5).tolist() == [2]
