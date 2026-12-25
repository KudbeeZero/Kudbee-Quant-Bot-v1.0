#!/usr/bin/env python3
"""Stress the "let winners run" lead + compare live fills with a same-months backtest.
Follow-up to variant_search.py; exploratory (the lead was noticed after seeing results)."""
from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import variant_search as vs  # noqa: E402
from journal_edge_study import load  # noqa: E402

vs.VARIANTS = {k: vs.VARIANTS[k] for k in ("live rules", "hold 72h", "no target, 72h")}


def main():
    with ProcessPoolExecutor(4) as ex:
        x = pd.concat(ex.map(vs.work, [(w, s) for w in vs.WINS for s in vs.fw.LISTED]), ignore_index=True)
    x["time"] = pd.to_datetime(x.time, utc=True)
    x["wk"] = x.time.dt.tz_localize(None).dt.to_period("W")
    rng = np.random.default_rng(7)
    c = x[x.win != "SELECT"].pivot_table(index="wk", columns="v", values="net", aggfunc="sum", fill_value=0.0)
    ix = rng.integers(0, len(c), (4000, len(c)))
    d = (c["no target, 72h"] - c["live rules"]).to_numpy()
    print(f"both later windows, runner minus live rules: {d.sum():+.0f}R over {len(d)} weeks, p={(d[ix].sum(1) <= 0).mean():.3f}; "
          f"without its best 5 weeks {np.sort(d)[:-5].sum():+.0f}R")
    for v, g in x[x.win != "SELECT"].groupby("v"):
        k = np.sort(g.net.to_numpy())
        print(f"  {v:16} win {100*(k>0).mean():.0f}%  median {np.median(k):+.2f}R  best {k[-1]:+.1f}R  net/trade {k.mean():+.3f}, without top 1% {k[:-len(k)//100].mean():+.3f}  hold {(g.x-g.t).mean():.0f}h")
    by = x.assign(coin=x.sym).pivot_table(index="coin", columns="v", values="net", aggfunc="sum")
    print(f"  coins where runner beats live rules (all windows): {(by['no target, 72h'] > by['live rules']).sum()}/10")
    yr = x.pivot_table(index=x.time.dt.year, columns="v", values="net", aggfunc="sum").round(0)
    print(yr)
    live = load()
    b = x[(x.v == "live rules") & (x.time >= "2026-07-01")]
    print("\nmonth     live n  net/tr | same-month backtest n  net/tr")
    for m in sorted(live.day.str[:7].unique()):
        l, q = live[live.day.str[:7] == m], b[b.time.dt.strftime("%Y-%m") == m]
        print(f"{m}  {len(l):5} {l.net.mean():+7.3f} | {len(q):5} {q.net.mean():+7.3f}")
    print(f"total    {len(live):5} {live.net.mean():+7.3f} | {len(b):5} {b.net.mean():+7.3f}  (October: no live trades)")


if __name__ == "__main__":
    main()
