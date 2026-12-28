import re
from pathlib import Path

import numpy as np

from kudbee_quant.signals import vector_events as ve

A = np.array


def bars(rows):
    return ve.Bars(*zip(*rows))


FLAT = (100, 100.4, 99.6, 100)


def test_limit_fill_candle_can_lose_but_not_win():
    b = bars([(100, 103, 100, 101)] + [FLAT] * 60)
    r, _ = ve.trade(b, A([0]), A([101.0]), A([1]), A([1.0]), limit=True)
    assert r[0] == -1.0                      # low 100 is a full ATR under 101; the 103 high does not count
    r, _ = ve.trade(b, A([0]), A([101.0]), A([1]), A([1.5]), limit=True)
    assert r[0] != 1.0


def test_stop_first_and_market_entry_is_next_open():
    b = bars([FLAT, (105, 107, 103, 105)] + [FLAT] * 60)
    r, bar, out, price = ve.market(b, A([0]), A([1]), A([1.0]))
    assert (r[0], bar[0], out[0], price[0]) == (-1.0, 1, 1, 105.0)


def test_no_trade_without_enough_future():
    b = bars([FLAT] * 20)
    assert np.isnan(ve.market(b, A([0]), A([1]), A([1.0]))[0][0])


def test_failed_recovery_dies_if_the_next_level_is_reached_first():
    # bullish zone 100-110: 50% = 105, 75% = 102.5, 25% = 107.5
    o, c, d = A([100.0]), A([110.0]), A([1])
    good = bars([(110, 111, 105, 106), (106, 108, 105.5, 108)])
    dead = bars([(110, 111, 105, 106), (106, 106, 102, 103), (103, 109, 103, 108)])
    assert ve.failed_recovery(good, o, c, d, A([0]), 50)[0] == 1
    assert ve.failed_recovery(dead, o, c, d, A([0]), 50)[0] == -1


def test_stacked_ignores_recovered_and_later_zones():
    t, d = A([10, 20, 30]), A([1, 1, 1])
    lo, hi, atr = A([100.0, 100.5, 100.2]), A([101.0, 101.5, 101.2]), A([1.0, 1, 1])
    assert ve.stacked(t, d, lo, hi, atr, A([-1, -1, -1])).tolist() == [False, True, True]
    assert ve.stacked(t, d, lo, hi, atr, A([15, 25, -1])).tolist() == [False, False, False]


def test_gaps_and_freshness():
    b = bars([(1, 2, 1, 2), (2, 6, 2, 6), (6, 8, 5, 7), (7, 8, 3, 4), (4, 4, 1.5, 2), FLAT])
    atr = np.ones(b.n)
    i, d, bottom, top, through = ve.gaps(b, atr)
    assert (i[0], d[0], bottom[0], top[0], through[0]) == (2, 1, 2, 5, 4)
    g = (i, d, bottom, top, through)
    at = lambda j: ve.fresh_gap_overlap(b.n, g, A([j]), A([1]), A([3.0]), A([4.0]))[0]  # noqa: E731
    assert not at(2) and at(3) and at(4) and not at(5)


def test_later_candles_never_change_an_earlier_decision():
    rng = np.random.default_rng(1)
    close = 100 + rng.normal(0, 1, 900).cumsum()
    open_ = np.r_[100, close[:-1]]
    high, low = np.maximum(open_, close) + rng.random(900), np.minimum(open_, close) - rng.random(900)
    t = np.arange(30, 500, 3)
    o, c = open_[t], close[t]
    d = np.where(c > o, 1, -1)
    atr = np.ones(len(t)) * 1.5

    def decisions(n):
        b = ve.Bars(open_[:n], high[:n], low[:n], close[:n])
        got = ve.reach(b, ve.milestone_price(o, c, 0.5), d, t + 1, 48)
        return [got, ve.failed_recovery(b, o, c, d, got, 50), ve.continuation(b, c, d, got), ve.sweep(b, d, got)]

    full, cut = decisions(900), decisions(400)
    for a, b in zip(full, cut):
        known = t < 399
        same = np.where(a[known] < 400, a[known], -1)
        assert (same == b[known]).all()


def test_nothing_that_trades_imports_the_vector_lab():
    root = Path(__file__).resolve().parent.parent / "kudbee_quant"
    for path in root.rglob("*.py"):
        if path.name not in ("vector_events.py", "vector_recovery.py"):
            assert not re.search(r"(from|import)[^\n]*\bvector_(events|recovery)\b", path.read_text()), path
