#!/usr/bin/env python3
"""Replay the entry rule over full history (research only, changes nothing live).

For every signal of the live core book, compare:
  limit  - the live rule: limit 0.25 ATR back, 12 h to fill, stop 1.5 ATR, 3R target, 24 h deadline
  market - the same stop and target, entered at the next candle's open
Usage: entry_rule_replay.py DIR   (DIR holds the {SYM}_1h.pkl files)
"""
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from scripts import component_audit as ca  # noqa: E402
from scripts.vector_recovery_round1 import LISTED  # noqa: E402

FEE = 0.0009


def one(args):
    folder, sym = args
    warnings.filterwarnings("ignore")
    df = pd.read_pickle(Path(folder) / f"{sym}_1h.pkl").reset_index(drop=True)
    s = ca.signals(df)
    sig = ca.signal_of(s, ca.variants()["A01 baseline"])
    high, low, close, opn = df.high.to_numpy(), df.low.to_numpy(), df.close.to_numpy(), df.open.to_numpy()
    n = len(df)
    out = []
    for t in np.flatnonzero(sig):
        if t + ca.DEADLINE_BARS >= n:
            continue
        d, atr = int(sig[t]), s["atr"][t]
        if not atr > 0:
            continue
        risk = ca.STOP_ATR * atr
        entry_m = opn[t + 1]
        stop_m, tgt_m = entry_m - d * risk, entry_m + d * risk * ca.TARGET_R
        # market: resolve from the candle after entry, stop first on a shared candle
        res_m = resolve(high, low, close, t + 1, d, stop_m, tgt_m, entry_m, risk)
        limit = close[t] - d * ca.RETRACE * atr
        stop_l, tgt_l = limit - d * risk, limit + d * risk * ca.TARGET_R
        filled = np.flatnonzero(low[t + 1:t + 1 + ca.FILL_BARS] <= limit) if d > 0 else \
            np.flatnonzero(high[t + 1:t + 1 + ca.FILL_BARS] >= limit)
        if len(filled):
            f = t + 1 + filled[0]
            res_l = resolve(high, low, close, f + 1, d, stop_l, tgt_l, limit, risk)
            limit_r = res_l - FEE * limit / risk
        else:
            limit_r = np.nan
        out.append((sym, df.timestamp.iloc[t], d, bool(len(filled)), limit_r, res_m - FEE * entry_m / risk))
    return out


def resolve(high, low, close, start, d, stop, tgt, entry, risk):
    """Walk candles from start for 24 bars; stop first when a candle touches both."""
    for k in range(start, min(start + ca.DEADLINE_BARS, len(close))):
        hs = low[k] <= stop if d > 0 else high[k] >= stop
        ht = high[k] >= tgt if d > 0 else low[k] <= tgt
        if hs:
            return -1.0
        if ht:
            return ca.TARGET_R
    last = close[min(start + ca.DEADLINE_BARS, len(close)) - 1]
    return d * (last - entry) / risk


if __name__ == "__main__":
    folder = sys.argv[1]
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex:
        rows = [r for part in ex.map(one, [(folder, s) for s in LISTED]) for r in part]
    df = pd.DataFrame(rows, columns=["sym", "time", "d", "filled", "limit_r", "market_r"])
    df["year"] = pd.to_datetime(df.time, utc=True).dt.year
    n = len(df)
    f = df[df.filled]
    print(f"signals {n}; limit fills {len(f)} ({len(f) / n:.1%})")
    print(f"limit rule, filled trades only: mean net R {f.limit_r.mean():+.4f}, win-rate {(f.limit_r > 0).mean():.1%}")
    print(f"market entry, every signal:     mean net R {df.market_r.mean():+.4f}")
    print(f"market entry, the same signals the limit missed: mean net R {df[~df.filled].market_r.mean():+.4f}")
    print(f"market entry, the same signals the limit filled: mean net R {f.market_r.mean():+.4f}")
    print(df.groupby("year").agg(signals=("sym", "size"), fill_rate=("filled", "mean"),
                                 limit_net=("limit_r", "mean"), market_net=("market_r", "mean")).round(4).to_string())
    df.to_csv(ROOT / "docs/research/entry_rule_replay.csv", index=False, float_format="%.5g")
