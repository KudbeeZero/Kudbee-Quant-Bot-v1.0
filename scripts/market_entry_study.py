#!/usr/bin/env python3
"""Enter at the market price, or wait for the 0.25 ATR pullback? Same fee for both. (read-only)

Live rules otherwise. Market = fill at the signal candle's close, stop and target the same distance away.
Each entry style walks each coin on its own, one trade at a time.
Rule fixed before the first run: market wins only if its average R per trade AND total R are higher in both
2019-2024 windows, on the 2024-06 on holdout and on the ten unseen coins, and the holdout total R difference
is significant (95% range from resampling weeks excludes zero).
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import fresh_window_test as f  # noqa: E402
from target_4r_study import UNSEEN  # noqa: E402

HOLDOUT = ("2024-06-01", "2026-12-25")


def walk(df, sig, market):
    hi, lo, cl, atr = (df[c].to_numpy() for c in ("high", "low", "close", "atr"))
    n, out, free = len(df), [], -1
    for t in np.flatnonzero(sig):
        sd = f.STOP_ATR * atr[t]
        if t <= free or t >= n - 1 or not np.isfinite(sd) or sd <= 0:
            continue
        d = 1.0 if sig[t] > 0 else -1.0
        if market:
            entry, e, first = cl[t], t, t + 1
        else:
            entry = cl[t] - d * f.RETRACE_ATR * atr[t]
            w = slice(t + 1, min(t + f.ENTRY_WINDOW, n - 1) + 1)
            hit = np.flatnonzero(lo[w] <= entry if d > 0 else hi[w] >= entry)
            if not len(hit):
                continue
            e = t + 1 + hit[0]
            first = e + 1
        stop, end = entry - d * sd, min(e + f.MAX_BARS, n - 1)
        if not market and ((lo[e] <= stop) if d > 0 else (hi[e] >= stop)):
            r, free = -1.0, e
        else:
            o = f.resolve_bracket(d, entry, stop, entry + d * sd * f.TARGET_R, sd, f.TARGET_R, hi[first:end + 1],
                                  lo[first:end + 1], cl[first:end + 1], force_close_at_end=True)
            r, free = (d * (cl[end] - entry) / sd, end) if o.exit_offset is None else (o.outcome_r, first + o.exit_offset)
        out.append((df["timestamp"].iloc[t], r - f.TAKER_FEE_PCT * entry / sd, r))
    return pd.DataFrame(out, columns=["t", "net", "gross"])


def work(job):
    sym, a, b = job
    raw = f.BinanceClient().klines_range(sym, "1h", max(a, f.LISTED.get(sym, a)), b)
    if raw.attrs.get("source_venues") and any(".us" in str(v) for v in raw.attrs["source_venues"]):
        raise RuntimeError(f"{sym}: cross-venue data")
    df = f.build_levels(raw).reset_index(drop=True)
    s = f.confluence_position(df, min_pct=f.MIN_PCT, trend_align=True).fillna(0)
    lim = walk(df, s.to_numpy(), False)
    base = f.trades(df, s, f.confluence_score(df)["confluence_pct"], True)
    assert len(base) == len(lim) and np.isclose(sum(r["net"] for r in base), lim.net.sum()), f"{sym}: walk differs"
    return lim, walk(df, s.to_numpy(), True)


def run(name, coins, a, b):
    with ProcessPoolExecutor(4) as ex:
        res = list(ex.map(work, [(s, a, b) for s in coins]))
    lim, mkt = (pd.concat([r[i] for r in res]) for i in (0, 1))
    wk = [x.net.groupby(pd.to_datetime(x.t, utc=True).dt.tz_localize(None).dt.to_period("W")).sum() for x in (lim, mkt)]
    diff = wk[1].sub(wk[0], fill_value=0).to_numpy()
    bs = np.random.default_rng(0).choice(diff, (5000, len(diff))).sum(1)
    lo, hi = np.percentile(bs, [2.5, 97.5])
    for label, x in (("limit ", lim), ("market", mkt)):
        print(f"{name:16} {label} {len(x):6} trades, net {x.net.sum():+7.0f}R, avg {x.net.mean():+.4f}, before fees {x.gross.mean():+.4f}")
    print(f"{name:16} market minus limit {diff.sum():+.0f}R, 95% {lo:+.0f} to {hi:+.0f}", flush=True)
    return mkt.net.mean() > lim.net.mean() and mkt.net.sum() > lim.net.sum(), lo > 0


if __name__ == "__main__":
    live = list(f.LISTED)
    ok = [run(f"live {a[:7]}", live, a, b)[0] for a, b in f.WINDOWS]
    better, sig = run("HOLDOUT 2024-06", live, *HOLDOUT)
    ok += [better, sig, run("UNSEEN 2019 on", UNSEEN, "2019-01-01", "2026-12-25")[0]]
    print("PASS" if all(ok) else "FAIL", ok)
