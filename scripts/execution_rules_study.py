#!/usr/bin/env python3
"""Which live execution rule costs the fixed ten their backtest profit? (read-only, §124)

Same signals, entry, stop, target and fee throughout. Rules are switched on one at a time, from how the
studies used to run a trade to how the paper journal runs it. The last row is backtest/live_rules.py.
"""
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_window_test as f  # noqa: E402
from kudbee_quant.backtest.live_rules import entries_allowed, run_order  # noqa: E402
from kudbee_quant.backtest.resolver import resolve_bracket  # noqa: E402

WINDOWS = f.WINDOWS + [("2024-06-01", "2026-12-25")]
# name: fill bars, 24 bars counted from the fill, a resting order blocks the coin, Friday/Monday pauses
LADDER = {
    "1 as the studies ran it":          (6, True, False, False),
    "2 + twelve hours to fill":         (12, True, False, False),
    "3 + unfilled order blocks coin":   (12, True, True, False),
    "4 + 24h counted from the order":   (12, False, True, False),
    "5 + Friday/Monday pauses (live)":  (12, False, True, True),
    # Not live. Added after seeing row 3: the fair version of row 1, using only what is known at the time.
    "6 idea: new signal replaces order": (12, False, False, True),
}


def one(sym):
    warnings.filterwarnings("ignore")
    raw = f.BinanceClient(bases=("https://data-api.binance.vision",)).klines_range(sym, "1h", f.LISTED[sym], "2026-12-25")
    df = f.build_levels(raw).reset_index(drop=True)
    sig = f.confluence_position(df, min_pct=f.MIN_PCT, trend_align=True).fillna(0).to_numpy()
    hi, lo, cl, atr = (df[c].to_numpy() for c in ("high", "low", "close", "atr"))
    ts, n, out = pd.to_datetime(df["timestamp"], utc=True), len(df), []
    hits = np.flatnonzero(sig)
    hits = [t for t in hits if 800 <= t < n - 1 and np.isfinite(atr[t]) and atr[t] > 0]
    allowed = {t: entries_allowed(ts[t]) for t in hits}
    for name, (fill_bars, from_fill, blocks, pauses) in LADDER.items():
        busy = -1
        for t in hits:
            if t <= busy or (pauses and not allowed[t]):
                continue
            d, sd = 1.0 if sig[t] > 0 else -1.0, f.STOP_ATR * atr[t]
            lim = cl[t] - d * f.RETRACE_ATR * atr[t]
            if name[0] in "56":
                filled, r, done = run_order(hi, lo, cl, t, d, lim, sd, f.TARGET_R)
                if name[0] == "6":      # resting until filled or until a newer signal takes its place
                    e = next((j for j in range(t + 1, min(t + 12, n - 1) + 1)
                              if ((lo[j] <= lim) if d > 0 else (hi[j] >= lim))), None)
                    newer = next((u for u in hits if u > t and allowed[u]), n)
                    if e is None or newer < e:
                        filled = False
            else:
                e = next((j for j in range(t + 1, min(t + fill_bars, n - 1) + 1)
                          if ((lo[j] <= lim) if d > 0 else (hi[j] >= lim))), None)
                filled, r, done = e is not None, 0.0, t + fill_bars
                if filled:
                    stop = lim - d * sd
                    end = min((e if from_fill else t) + 24, n - 1)
                    if (lo[e] <= stop) if d > 0 else (hi[e] >= stop):
                        r, done = -1.0, e
                    else:
                        o = resolve_bracket(d, lim, stop, lim + d * sd * f.TARGET_R, sd, f.TARGET_R, hi[e + 1:end + 1],
                                            lo[e + 1:end + 1], cl[e + 1:end + 1], force_close_at_end=True)
                        r, done = ((d * (cl[end] - lim) / sd, end) if o.exit_offset is None
                                   else (o.outcome_r, e + 1 + o.exit_offset))
            if filled or blocks:
                busy = done
            if filled:
                out.append((name, ts[t], float(r - f.TAKER_FEE_PCT * lim / sd)))
    return out


def band(g):
    """95% range of the average, resampling whole weeks (trades in one week move together)."""
    w = g.groupby(g.t.dt.tz_localize(None).dt.to_period("W")).net.agg(["sum", "size"]).to_numpy()
    i = np.random.default_rng(1).integers(0, len(w), (4000, len(w)))
    return np.percentile(w[i, 0].sum(1) / w[i, 1].sum(1), [2.5, 97.5])


def main():
    with ProcessPoolExecutor(5) as ex:
        d = pd.DataFrame([r for p in ex.map(one, list(f.LISTED)) for r in p], columns=["rules", "t", "net"])
    for a, b in WINDOWS:
        w = d[(d.t >= pd.Timestamp(a, tz="UTC")) & (d.t < pd.Timestamp(b, tz="UTC"))]
        print(f"\n{a} to {b}\n{'rules':34}{'trades':>8}{'total R':>9}{'avg R':>9}   95% range")
        for name, g in w.groupby("rules"):
            lo, hi = band(g)
            print(f"{name:34}{len(g):8}{g.net.sum():+9.0f}{g.net.mean():+9.4f}   {lo:+.4f} to {hi:+.4f}")


if __name__ == "__main__":
    main()
