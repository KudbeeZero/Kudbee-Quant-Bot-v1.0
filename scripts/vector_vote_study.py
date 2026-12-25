#!/usr/bin/env python3
"""Should the vector-candle vote follow Tino's reading? (read-only)

Live rules, fill-candle stops counted, taker fees, same walk as fresh_window_test.py.
Only the vector vote changes. Fixed before the first run:
  current  bull climax = long vote, bear climax = short vote
  none     vector candles never vote
  flip     every climax votes the other way
  extremes a bull climax at a 24-bar high votes short, a bear climax at a 24-bar low votes
           long, others unchanged (the low side mirrors his quote; he spoke of highs)
Pass = higher net R per trade than current in all three windows, and pooled week-bootstrap
p < 0.05/3.
"""
from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from fresh_window_test import BOOT, LISTED, WINDOWS, trades  # noqa: E402
from kudbee_quant.config.validated_defaults import MIN_PCT  # noqa: E402
from kudbee_quant.confluence.stack import confluence_position, confluence_score  # noqa: E402
from kudbee_quant.ingest.binance import BinanceClient  # noqa: E402
from kudbee_quant.levels import build_levels  # noqa: E402

ALL_WINDOWS = WINDOWS + [("2024-06-01", "2026-12-25")]
VARIANTS = ("current", "none", "flip", "extremes")
LOOKBACK = 24
SWAP = {"bull_climax": "bear_climax", "bear_climax": "bull_climax"}


def revote(df: pd.DataFrame, variant: str) -> pd.DataFrame:
    v = df["vector"]
    if variant == "current":
        return df
    if variant == "none":
        return df.assign(vector="neutral")
    if variant == "flip":
        return df.assign(vector=v.replace(SWAP))
    at_high = df["high"] > df["high"].shift(1).rolling(LOOKBACK).max()
    at_low = df["low"] < df["low"].shift(1).rolling(LOOKBACK).min()
    swap = ((v == "bull_climax") & at_high) | ((v == "bear_climax") & at_low)
    return df.assign(vector=v.where(~swap, v.replace(SWAP)))


def work(job):
    sym, a, b = job
    raw = BinanceClient().klines_range(sym, "1h", max(a, LISTED[sym]), b)
    if raw.attrs.get("source_venues") and any(".us" in str(v) for v in raw.attrs["source_venues"]):
        raise RuntimeError(f"{sym}: cross-venue data")
    df = build_levels(raw).reset_index(drop=True)
    assert "vector" in df, "no vector column: the variants would all be identical"
    out = {}
    for name in VARIANTS:
        d = revote(df, name)
        sig = confluence_position(d, min_pct=MIN_PCT, trend_align=True)
        pct = confluence_score(d)["confluence_pct"]
        out[name] = pd.DataFrame(trades(d, sig, pct, True)).assign(sym=sym, win=a)
    return out


def main():
    jobs = [(s, a, b) for a, b in ALL_WINDOWS for s in LISTED]
    with ProcessPoolExecutor(4) as ex:
        res = list(ex.map(work, jobs))
    x = {k: pd.concat([r[k] for r in res], ignore_index=True) for k in VARIANTS}
    week = {k: v.t.dt.tz_localize(None).dt.to_period("W") for k, v in x.items()}
    weeks = pd.PeriodIndex(sorted(set().union(*[set(w) for w in week.values()])))
    ix = np.random.default_rng(7).integers(0, len(weeks), (BOOT, len(weeks)))

    def means(k):
        a = x[k].net.groupby(week[k]).agg(["sum", "count"]).reindex(weeks, fill_value=0).to_numpy()[ix].sum(1)
        return a[:, 0] / a[:, 1]

    base = means("current")
    print(f"{'variant':9} {'trades':>7} {'R/trade':>8} {'total R':>8}   per window R/trade        diff   95% CI            p")
    for k in VARIANTS:
        w = [x[k].net[x[k].win == a].mean() for a, _ in ALL_WINDOWS]
        row = f"{k:9} {len(x[k]):7} {x[k].net.mean():+8.4f} {x[k].net.sum():+8.0f}   " + " ".join(f"{v:+.3f}" for v in w)
        if k != "current":
            d = means(k) - base
            lo, hi = np.percentile(d, [2.5, 97.5])
            row += (f"   {x[k].net.mean() - x['current'].net.mean():+.4f} [{lo:+.4f},{hi:+.4f}]"
                    f" p={max((d <= 0).mean(), 1 / BOOT):.4f}")
        print(row)


if __name__ == "__main__":
    main()
