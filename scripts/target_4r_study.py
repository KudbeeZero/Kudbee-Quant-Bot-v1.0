#!/usr/bin/env python3
"""Is a 4R target better than the live 3R? (read-only)

Live rules otherwise (24-bar deadline included), fill-candle stops counted, taker fees.
The ten live coins had already been seen at both targets (2019-2026), so the deciding sample is
ten coins never used here. Fixed before the first run, all on the unseen coins:
  1 total R higher at 4R, one-sided week-bootstrap p < 0.05 on the difference
  2 net R per trade higher at 4R in both halves (before / from 2024-06)
  3 max drawdown (in R) no more than 20% deeper than at 3R
Pass = all three.
"""
from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import fresh_window_test as f  # noqa: E402

UNSEEN = ["LTCUSDT", "BCHUSDT", "TRXUSDT", "ETCUSDT", "XLMUSDT",
          "ATOMUSDT", "UNIUSDT", "NEARUSDT", "FILUSDT", "AAVEUSDT"]
SPANS = [("2019-01-01", "2026-12-25")]
TARGETS = (3.0, 4.0)


def work(sym):
    raw = f.BinanceClient().klines_range(sym, "1h", SPANS[0][0], SPANS[0][1])
    if raw.attrs.get("source_venues") and any(".us" in str(v) for v in raw.attrs["source_venues"]):
        raise RuntimeError(f"{sym}: cross-venue data")
    df = f.build_levels(raw).reset_index(drop=True)
    sig = f.confluence_position(df, min_pct=f.MIN_PCT, trend_align=True)
    pct = f.confluence_score(df)["confluence_pct"]
    out = {}
    for r in TARGETS:
        f.TARGET_R = r
        out[r] = pd.DataFrame(f.trades(df, sig, pct, True)).assign(sym=sym)
    return out


def risk(x):
    x = x.sort_values("t", kind="stable")
    eq = x.net.cumsum()
    lost = (x.net <= 0).astype(int)
    streak = lost.groupby((lost == 0).cumsum()).sum().max()
    return float((eq.cummax().clip(lower=0) - eq).max()), int(streak)


def main():
    with ProcessPoolExecutor(4) as ex:
        res = list(ex.map(work, UNSEEN))
    x = {r: pd.concat([o[r] for o in res], ignore_index=True) for r in TARGETS}
    week = {r: v.t.dt.tz_localize(None).dt.to_period("W") for r, v in x.items()}
    weeks = pd.PeriodIndex(sorted(set(week[3.0]) | set(week[4.0])))
    diff = (x[4.0].net.groupby(week[4.0]).sum().reindex(weeks, fill_value=0)
            - x[3.0].net.groupby(week[3.0]).sum().reindex(weeks, fill_value=0)).to_numpy()
    boot = diff[np.random.default_rng(7).integers(0, len(diff), (f.BOOT, len(diff)))].sum(1)
    cut = pd.Timestamp("2024-06-01", tz="UTC")
    halves, dd = {}, {}
    for r, v in x.items():
        halves[r] = [v.net[v.t < cut].mean(), v.net[v.t >= cut].mean()]
        dd[r], streak = risk(v)
        print(f"{r}R trades {len(v):6} win {(v.net > 0).mean():.1%} net {v.net.mean():+.4f} total {v.net.sum():+.0f}R "
              f"| 2019-24 {halves[r][0]:+.3f} 2024-26 {halves[r][1]:+.3f} | max drawdown {dd[r]:.0f}R "
              f"| longest losing run {streak}")
    p = max((boot <= 0).mean(), 1 / f.BOOT)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    ok = [p < 0.05, all(a > b for a, b in zip(halves[4.0], halves[3.0])), dd[4.0] <= 1.2 * dd[3.0]]
    print(f"total diff {diff.sum():+.0f}R CI[{lo:+.0f},{hi:+.0f}] p={p:.4f}")
    print(f"coins better at 4R: {sum(o[4.0].net.sum() > o[3.0].net.sum() for o in res)}/{len(res)}")
    print(f"checks total/halves/drawdown: {ok} -> {'PASS' if all(ok) else 'FAIL'}")


if __name__ == "__main__":
    main()
