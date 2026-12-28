"""No level may know the future, and a stop in the fill candle is a loss (§125)."""
import numpy as np
import pandas as pd
import pytest

from kudbee_quant.backtest.bracket import bracket_backtest, bracket_excursions
from kudbee_quant.backtest.execution_modes import run_variant
from kudbee_quant.backtest.money import trade_log
from kudbee_quant.confluence import confluence_score
from kudbee_quant.levels import build_levels
from kudbee_quant.ml.labels import trade_outcomes


def _hours(n=24 * 100, seed=5):
    rng = np.random.default_rng(seed)
    close = 100 * np.exp(np.cumsum(rng.normal(0, 0.006, n)))
    open_ = np.r_[100.0, close[:-1]]
    return pd.DataFrame({"timestamp": pd.date_range("2026-02-18", periods=n, freq="h", tz="UTC"), "open": open_,
                         "high": np.maximum(open_, close) * (1 + rng.exponential(0.003, n)),
                         "low": np.minimum(open_, close) * (1 - rng.exponential(0.003, n)),
                         "close": close, "volume": rng.lognormal(6, 1, n)})


def test_no_column_changes_when_later_bars_arrive():
    """Value at bar k from data up to k (what the live scan sees) == value at k from all the data."""
    raw = _hours()
    full = build_levels(raw)
    scored = confluence_score(full)
    bad = set()
    for k in range(24 * 75, 24 * 75 + 49):            # two days, every hour
        cut = build_levels(raw.iloc[:k + 1].reset_index(drop=True))
        for whole, part in ((full, cut), (scored, confluence_score(cut))):
            for c in part.columns:
                a, b = whole[c].iloc[k], part[c].iloc[-1]
                same = (pd.isna(a) and pd.isna(b)) or a == b or (
                    isinstance(a, (float, np.floating)) and np.isclose(a, b, rtol=1e-9, atol=0))
                if not same:
                    bad.add(c)
    assert not bad, sorted(bad)


def test_part_first_week_is_left_out_of_the_weekly_range():
    raw = _hours()
    raw = raw[raw.timestamp >= "2026-02-28"].reset_index(drop=True)      # starts on a Saturday
    out = build_levels(raw)
    week = pd.to_datetime(out.timestamp).dt.tz_convert("America/New_York").dt.tz_localize(None).dt.to_period("W")
    rng = out.groupby(week).high.max() - out.groupby(week).low.min()
    assert out.awr[week == rng.index[1]].isna().all()
    assert out.awr[week == rng.index[2]].iloc[0] == pytest.approx(rng.iloc[1])


# signal at bar 0 (close 100, ATR 1): long limit 99.75, stop 98.75, target 102.75
def _fill_then(low1, high2=103.0, low2=99.7):
    df = pd.DataFrame({"open": [100, 100, 100, 101], "high": [100.2, 100.2, high2, 101],
                       "low": [99.8, low1, low2, 100], "close": [100.0, 99.9, 101, 101], "atr": 1.0})
    return df, pd.Series([1.0, 0, 0, 0])


@pytest.mark.parametrize("low1,want", [(98.0, -1.0), (99.0, 3.0)])
def test_every_backtester_counts_a_stop_in_the_fill_candle(low1, want):
    df, sig = _fill_then(low1)
    kw = dict(stop_atr=1.0, target_r=3.0, max_bars=3)
    assert bracket_backtest(df, sig, fee_r=0.0, limit_retrace_atr=0.25, **kw).trades == [want]
    assert trade_log(df, sig, fee_pct=0.0, limit_retrace_atr=0.25, **kw).outcome_r.tolist() == [want]
    assert trade_outcomes(df, sig, fee_pct=0.0, limit_retrace_atr=0.25, **kw).realized_r.tolist() == [want]
    got = run_variant(df, sig, mode="maker_retrace", retrace_atr=0.25, maker_side=0.0, taker_side=0.0, **kw)
    assert [t["gross_r"] for t in got["trades"]] == [want]


def test_market_order_owns_its_entry_candle():
    df, sig = _fill_then(low1=98.0)                    # buys bar 1's open (100), stop 99
    got = run_variant(df, sig, mode="market", stop_atr=1.0, target_r=3.0, max_bars=3)
    assert [(t["gross_r"], t["exit_bar"]) for t in got["trades"]] == [(-1.0, 1)]


def test_excursions_do_not_bank_the_stop_candle():
    df, sig = _fill_then(low1=99.5, high2=102.0, low2=98.0)    # bar 2 goes up and also stops out
    ex = bracket_excursions(df, sig, stop_atr=1.0, max_bars=3, limit_retrace_atr=0.25)
    assert ex.stopped.iloc[0] and ex.mfe_r.iloc[0] == 0.0
    df, sig = _fill_then(low1=98.0)
    ex = bracket_excursions(df, sig, stop_atr=1.0, max_bars=3, limit_retrace_atr=0.25)
    assert (ex.stopped.iloc[0], ex.mfe_r.iloc[0], ex.mae_r.iloc[0]) == (True, 0.0, -1.0)


def test_an_unfilled_order_still_blocks_its_window():
    """Signal at bar 0 never fills. A second signal inside the window may not be used: at that moment
    nobody knows the first order will expire."""
    df = pd.DataFrame({"open": 101.0, "high": [101.2, 101.2, 101.2, 101.2, 101.2, 106], "atr": 1.0,
                       "low": [100.9, 100.5, 100.9, 98.9, 100.9, 100.9], "close": [101.0, 101, 101, 101, 101, 101]})
    df.loc[0, "close"] = 100.0                       # first limit 99.75, not touched in bars 1-2
    sig = pd.Series([1.0, 1, 0, 0, 0, 0])            # second signal would fill in bar 3
    kw = dict(stop_atr=1.0, target_r=3.0, max_bars=3)
    assert bracket_backtest(df, sig, limit_retrace_atr=0.25, entry_window=2, **kw).n_trades == 0
    assert trade_log(df, sig, limit_retrace_atr=0.25, entry_window=2, **kw).empty
    assert trade_outcomes(df, sig, limit_retrace_atr=0.25, entry_window=2, **kw).empty
    assert bracket_excursions(df, sig, stop_atr=1.0, max_bars=3, limit_retrace_atr=0.25, entry_window=2).empty
    assert not run_variant(df, sig, mode="maker_retrace", retrace_atr=0.25, entry_window=2, **kw)["trades"]
