#!/usr/bin/env python3
"""Does proximity to an unrecovered PVSRA vector zone improve a live-rules trade? (read-only)

Same data, live rules, fill-candle-stop fix and week bootstrap as fresh_window_test.py.
Zones are causal: at signal bar t only vectors from bars < t, not recovered by any bar <= t.
Recovery matches vector_tracker: both sides of the candle body traded through.

Fixed before the first run (distances from the signal close, in ATR; 0 if inside the zone):
  1 support  same-colour zone behind the trade within 2 ATR is better   (primary)
  2 backstop any-colour zone behind the trade within 2 ATR is better
  3 ahead    a zone ahead within 2 ATR differs (magnet = better, barrier = worse; two-sided)
Pass = p < 0.05/3 and the same sign in both windows.

`--confirm` (added after the first run found "ahead" to be a barrier): one test on
2024-06 to 2026-12-25. Pass = trades with a zone ahead do worse, one-sided p < 0.05.
"""
from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from fresh_window_test import BOOT, LISTED, WINDOWS, boot, line, trades  # noqa: E402
from kudbee_quant.config.validated_defaults import MIN_PCT  # noqa: E402
from kudbee_quant.confluence.stack import confluence_position, confluence_score  # noqa: E402
from kudbee_quant.ingest.binance import BinanceClient  # noqa: E402
from kudbee_quant.intelligence.vector_tracker import BULLISH_TYPES, VECTOR_TYPES  # noqa: E402
from kudbee_quant.levels import build_levels  # noqa: E402
from kudbee_quant.signals.pvsra import pvsra_vector_candles  # noqa: E402

NEAR_ATR = 2.0
LEADS = ("support", "backstop", "ahead")


def zone_flags(df: pd.DataFrame, sig: pd.Series) -> pd.DataFrame:
    """Per signal bar: the three proximity conditions for that bar's direction."""
    vec = pvsra_vector_candles(df)["vector"].to_numpy()
    op, hi, lo, cl, atr = (df[c].to_numpy() for c in ("open", "high", "low", "close", "atr"))
    s = sig.fillna(0).to_numpy()
    out = np.zeros((len(df), len(LEADS)), dtype=bool)
    # columns: top, bottom, bullish, top already hit, bottom already hit
    z = np.empty((0, 5))
    for t in range(len(df)):
        z[:, 3] = np.maximum(z[:, 3], hi[t] >= z[:, 0])
        z[:, 4] = np.maximum(z[:, 4], lo[t] <= z[:, 1])
        z = z[~((z[:, 3] == 1) & (z[:, 4] == 1))]
        if s[t] and atr[t] > 0 and len(z):
            top, bot, bull = z[:, 0], z[:, 1], z[:, 2] == 1
            below = (bot <= cl[t]) & (cl[t] - top <= NEAR_ATR * atr[t])
            above = (top >= cl[t]) & (bot - cl[t] <= NEAR_ATR * atr[t])
            behind, ahead = (below, above) if s[t] > 0 else (above, below)
            same = bull if s[t] > 0 else ~bull
            out[t] = (behind & same).any(), behind.any(), ahead.any()
        if vec[t] in VECTOR_TYPES:
            z = np.vstack([z, [max(op[t], cl[t]), min(op[t], cl[t]), vec[t] in BULLISH_TYPES, 0, 0]])
    return pd.DataFrame(out, columns=list(LEADS), index=df.index)


def work(job):
    sym, a, b = job
    raw = BinanceClient().klines_range(sym, "1h", max(a, LISTED[sym]), b)
    if raw.attrs.get("source_venues") and any(".us" in str(v) for v in raw.attrs["source_venues"]):
        raise RuntimeError(f"{sym}: cross-venue data")
    df = build_levels(raw).reset_index(drop=True)
    sig = confluence_position(df, min_pct=MIN_PCT, trend_align=True)
    pct = confluence_score(df)["confluence_pct"]
    flags = zone_flags(df, sig)
    base = pd.DataFrame(trades(df, sig, pct, True))
    keyed = flags.set_index(df["timestamp"] + pd.Timedelta("1h"))
    base = base.join(keyed, on="t")
    alone = {k: pd.DataFrame(trades(df, sig.where(flags[k], 0.0), pct, True)) for k in LEADS}
    return sym, a, base, alone


CONFIRM = ("2024-06-01", "2026-12-25")


def confirm():
    with ProcessPoolExecutor(4) as ex:
        res = list(ex.map(work, [(s, *CONFIRM) for s in LISTED]))
    x = pd.concat([r[2].assign(sym=r[0]) for r in res], ignore_index=True)
    m = x.ahead.astype(bool)
    d = boot(x, m)
    lo, hi = np.percentile(d, [2.5, 97.5])
    line("all trades", x)
    line("zone ahead", x[m])
    line("no zone ahead", x[~m])
    print(f"ahead share {m.mean():.1%} diff {x.net[m].mean() - x.net[~m].mean():+.3f} "
          f"CI[{lo:+.3f},{hi:+.3f}] p(worse)={max((d >= 0).mean(), 1 / BOOT):.4f}")
    print(f"coins where ahead is worse: "
          f"{sum(g.net[g.ahead].mean() < g.net[~g.ahead].mean() for _, g in x.groupby('sym'))}/{x.sym.nunique()}")
    print(f"total R: all {x.net.sum():+.0f} | skipping ahead {x.net[~m].sum():+.0f} | "
          f"half size on ahead {x.net[~m].sum() + 0.5 * x.net[m].sum():+.0f}")


def main():
    if "--confirm" in sys.argv:
        return confirm()
    jobs = [(s, a, b) for a, b in WINDOWS for s in LISTED]
    with ProcessPoolExecutor(4) as ex:
        res = list(ex.map(work, jobs))
    x = pd.concat([r[2].assign(sym=r[0], win=r[1]) for r in res], ignore_index=True)
    line("all trades", x)
    print("\ncondition  share   net_in  net_out    diff   95% CI              p        per window")
    for k, sgn in zip(LEADS, (1, 1, 0)):
        m = x[k].astype(bool)
        d = boot(x, m)
        lo, hi = np.percentile(d, [2.5, 97.5])
        tail = lambda s: (d * s <= 0).mean()
        p = max(tail(sgn) if sgn else min(1.0, 2 * min(tail(1), tail(-1))), 1 / BOOT)
        w = [x.net[m & (x.win == a)].mean() - x.net[~m & (x.win == a)].mean() for a, _ in WINDOWS]
        print(f"{k:9} {m.mean():6.1%} {x.net[m].mean():+8.3f} {x.net[~m].mean():+8.3f} "
              f"{x.net[m].mean() - x.net[~m].mean():+7.3f} [{lo:+.3f},{hi:+.3f}] p={p:.4f}  "
              f"{w[0]:+.3f}/{w[1]:+.3f}")
    print("\ntraded alone as a filter:")
    for k in LEADS:
        y = pd.concat([r[3][k] for r in res], ignore_index=True)
        line(k, y)
        print(f"{'':22} total {y.net.sum():+.0f}R vs unfiltered {x.net.sum():+.0f}R")


if __name__ == "__main__":
    main()
