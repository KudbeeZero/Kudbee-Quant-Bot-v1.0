#!/usr/bin/env python3
"""How much of the edge needs a fill on a bare touch of the limit price? (read-only)"""
import inspect
import sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import pandas as pd
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent.parent)]
import fresh_window_test as f
# same walk, but price must trade BP beyond the limit before it counts as filled
src = inspect.getsource(f.trades)
old = "lo[w] <= lim if d > 0 else hi[w] >= lim"
assert src.count(old) == 1
exec(src.replace(old, "lo[w] <= lim * (1 - BP) if d > 0 else hi[w] >= lim * (1 + BP)"), f.__dict__)
W = f.WINDOWS + [("2024-06-01", "2026-12-25")]
BPS = (0, 1, 3, 5, 10)
def work(job):
    s, a, b = job
    df = f.build_levels(f.BinanceClient().klines_range(s, "1h", max(a, f.LISTED[s]), b)).reset_index(drop=True)
    sig = f.confluence_position(df, min_pct=f.MIN_PCT, trend_align=True)
    pct = f.confluence_score(df)["confluence_pct"]
    out = {}
    for bp in BPS:
        f.BP = bp / 1e4
        out[bp] = pd.DataFrame(f.trades(df, sig, pct, True)).assign(late=a >= "2024")
    return out
if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex:
        res = list(ex.map(work, [(s, a, b) for a, b in W for s in f.LISTED]))
    for bp in BPS:
        x = pd.concat([o[bp] for o in res], ignore_index=True)
        print(f"through {bp:2}bp: trades {len(x)} net {x.net.mean():+.4f} total {x.net.sum():+.0f}R | 2019-24 {x.net[~x.late].mean():+.3f} 2024-26 {x.net[x.late].mean():+.3f}")
