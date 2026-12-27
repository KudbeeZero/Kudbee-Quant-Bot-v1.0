#!/usr/bin/env python3
"""Does a limit on same-direction open trades beat simply trading smaller? (read-only)

Live rules, fill-candle stops counted, taker fees. Signals are replayed across all coins in time
order (stronger confluence first on ties). A signal is dropped if its coin is busy or if, when its
limit would fill, CAP trades in the same direction are already open. With no cap this is exactly the
per-coin walk used elsewhere (checked). Trading smaller scales return and drawdown alike, so the
measure is total R divided by max drawdown (closed trades, ordered by exit).

Fixed before the first run:
  1 on the ten live coins, take the cap (1, 2, 3, 5) with the best ratio over 2019-2024
  2 it passes only if its ratio beats no cap in both 2019-2024 windows, AND on the 2024-06 to
    2026-12 holdout, AND on the ten unseen coins over the whole span
"""
from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import fresh_window_test as f  # noqa: E402
from target_4r_study import UNSEEN  # noqa: E402

HOLDOUT = ("2024-06-01", "2026-12-25")
CAPS = (1, 2, 3, 5, None)


def work(job):
    """Every signal's would-be trade, whether or not the coin was free."""
    sym, a, b = job
    raw = f.BinanceClient().klines_range(sym, "1h", max(a, f.LISTED.get(sym, a)), b)
    if raw.attrs.get("source_venues") and any(".us" in str(v) for v in raw.attrs["source_venues"]):
        raise RuntimeError(f"{sym}: cross-venue data")
    df = f.build_levels(raw).reset_index(drop=True)
    sig = f.confluence_position(df, min_pct=f.MIN_PCT, trend_align=True).fillna(0).to_numpy()
    pct = f.confluence_score(df)["confluence_pct"].to_numpy()
    hi, lo, cl, atr = (df[c].to_numpy() for c in ("high", "low", "close", "atr"))
    ts, n, out = df["timestamp"], len(df), []
    for t in np.flatnonzero(sig):
        sd = f.STOP_ATR * atr[t]
        if t >= n - 1 or not np.isfinite(sd) or sd <= 0:
            continue
        d = 1.0 if sig[t] > 0 else -1.0
        lim = cl[t] - d * f.RETRACE_ATR * atr[t]
        w = slice(t + 1, min(t + f.ENTRY_WINDOW, n - 1) + 1)
        hit = np.flatnonzero(lo[w] <= lim if d > 0 else hi[w] >= lim)
        if not len(hit):
            continue
        e = t + 1 + hit[0]
        stop, end = lim - d * sd, min(e + f.MAX_BARS, n - 1)
        if (lo[e] <= stop) if d > 0 else (hi[e] >= stop):
            r, x = -1.0, e
        else:
            o = f.resolve_bracket(d, lim, stop, lim + d * sd * f.TARGET_R, sd, f.TARGET_R,
                                  hi[e + 1:end + 1], lo[e + 1:end + 1], cl[e + 1:end + 1],
                                  force_close_at_end=True)
            r, x = (d * (cl[end] - lim) / sd, end) if o.exit_offset is None else (o.outcome_r, e + 1 + o.exit_offset)
        out.append((ts.iloc[t], ts.iloc[e], ts.iloc[x], d, pct[t], r - f.TAKER_FEE_PCT * lim / sd, sym, lim, sd))
    walk = f.trades(df, pd.Series(sig), pd.Series(pct), True)
    return pd.DataFrame(out, columns=["t", "e", "x", "d", "pct", "net", "sym", "lim", "sd"]), sum(r["net"] for r in walk), len(walk), \
        pd.Series(cl, index=ts, name=sym)


def replay(c: pd.DataFrame, cap):
    busy, live, keep = {}, {1.0: [], -1.0: []}, []
    for i, r in enumerate(c.itertuples(index=False)):
        if r.sym in busy and r.t <= busy[r.sym]:
            continue
        if cap is not None:
            live[r.d] = [(e, x) for e, x in live[r.d] if x >= r.t]
            if sum(e <= r.e <= x for e, x in live[r.d]) >= cap:
                continue
            live[r.d].append((r.e, r.x))
        busy[r.sym] = r.x
        keep.append(i)
    return c.iloc[keep]


def stats(x):
    eq = x.sort_values("x", kind="stable").net.cumsum()
    dd = float((eq.cummax().clip(lower=0) - eq).max())
    return len(x), float(x.net.sum()), dd, float(x.net.sum()) / dd


def run(coins, a, b):
    with ProcessPoolExecutor(4) as ex:
        res = list(ex.map(work, [(s, a, b) for s in coins]))
    c = pd.concat([r[0] for r in res]).sort_values(["t", "pct"], ascending=[True, False], kind="stable")
    base = replay(c, None)
    assert len(base) == sum(r[2] for r in res) and np.isclose(base.net.sum(), sum(r[1] for r in res)), "replay != walk"
    return {cap: stats(base if cap is None else replay(c, cap)) for cap in CAPS}


def show(name, out):
    print(name)
    for cap, (n, total, dd, ratio) in out.items():
        print(f"  cap {str(cap):4} trades {n:6} total {total:+6.0f}R avg {total / n:+.3f} max drawdown {dd:5.0f}R ratio {ratio:5.2f}")


def main():
    live = list(f.LISTED)
    disc = {a: run(live, a, b) for a, b in f.WINDOWS}
    for a, out in disc.items():
        show(f"live coins from {a}", out)
    best = max(CAPS[:-1], key=lambda c: sum(o[c][1] for o in disc.values()) / sum(o[c][2] for o in disc.values()))
    hold, unseen = run(live, *HOLDOUT), run(UNSEEN, "2019-01-01", "2026-12-25")
    show("HOLDOUT live coins 2024-06 on", hold)
    show("UNSEEN coins 2019 on", unseen)
    ok = [all(o[best][3] > o[None][3] for o in disc.values()), hold[best][3] > hold[None][3],
          unseen[best][3] > unseen[None][3]]
    print(f"chosen cap {best}: discovery/holdout/unseen {ok} -> {'PASS' if all(ok) else 'FAIL'}")


if __name__ == "__main__":
    main()
