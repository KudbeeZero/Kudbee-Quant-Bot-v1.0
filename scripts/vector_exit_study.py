#!/usr/bin/env python3
"""Does getting out when a vector candle comes in against an open trade beat the current rules?

Usage: vector_exit_study.py DIR   (DIR holds the 1h and 5m files written by vector_lab_data.py)
Read-only research: same signals, entry, stop, target and 24h deadline as the live book, walked on 5m.

Fixed before the first run:
  "against" = a climax vector (the live PVSRA rule) pointing the other way: green for a short, red for a long.
  It counts only if its candle opened after the fill candle. Timeframes: 5m, 15m, 1h.
  exit     close the trade at that candle's close
  extreme  the same, only when the vector prints at the 24h extreme (a green one at the lows for a short)
  tighten  move the stop to -0.5R (close at once if price is already past it)
  Stop and target are checked first inside every candle. Nine rules.
  PASS: gain per trade > 0 in 2019-2023 AND in 2024-2026, and p < 0.05/9 (clustered by week) on all trades.
"""
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor
from math import erfc, sqrt
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from kudbee_quant.signals.pvsra import pvsra_vector_candles  # noqa: E402
from scripts import component_audit as ca  # noqa: E402
from scripts.vector_recovery_round1 import LISTED  # noqa: E402

FEE = 0.0009
TFS = {"5m": 1, "15m": 3, "1h": 12}          # 5-minute bars per candle
RULES = ["exit", "extreme", "tighten"]
STEP = np.int64(300 * 10**9)


def flags(m5: pd.DataFrame, n: int):
    """(green, red, green at 24h low, red at 24h high), each placed on the candle's last 5m bar."""
    ts = pd.to_datetime(m5.timestamp, utc=True)
    g = m5.assign(b=ts.dt.floor(f"{n * 5}min"), i=np.arange(len(m5))).groupby("b", sort=True).agg(
        open=("open", "first"), high=("high", "max"), low=("low", "min"), close=("close", "last"),
        volume=("volume", "sum"), i=("i", "last"), first=("i", "first"))
    v = pvsra_vector_candles(g)
    day = 288 // n
    green, red = (v.vector == "bull_climax").to_numpy(), (v.vector == "bear_climax").to_numpy()
    low = (g.low <= g.low.shift(1).rolling(day).min()).to_numpy()
    high = (g.high >= g.high.shift(1).rolling(day).max()).to_numpy()
    out = []
    for m in (green, red, green & low, red & high):
        a = np.full(len(m5), -1, dtype=np.int64)          # holds the candle's first 5m bar, -1 = none
        a[g.i.to_numpy()[m]] = g["first"].to_numpy()[m]
        out.append(a)
    return out


def coin(sym_dir):
    sym, folder = sym_dir
    warnings.filterwarnings("ignore")
    df = pd.read_pickle(Path(folder) / f"{sym}_1h.pkl").reset_index(drop=True)
    m5 = pd.read_pickle(Path(folder) / f"{sym}_5m.pkl").reset_index(drop=True)
    s = ca.signals(df)
    start = pd.to_datetime(m5.timestamp, utc=True).to_numpy().astype("datetime64[ns]").astype(np.int64)
    high, low, last = m5.high.to_numpy(), m5.low.to_numpy(), m5.close.to_numpy()
    vec = {tf: flags(m5, n) for tf, n in TFS.items()}
    close = df.close.to_numpy()
    rows = []
    base_signal = ca.signal_of(s, ca.variants()["A01 baseline"])
    for t, d, filled, *_ in ca.walk(base_signal, ca.hourly_orders(df, s)):
        dist = ca.STOP_ATR * s["atr"][t]
        limit = close[t] - d * ca.RETRACE * s["atr"][t]
        created = s["time"][t] + ca.HOUR
        a = np.searchsorted(start, created, "left")
        b = np.searchsorted(start, created + ca.FILL_BARS * ca.HOUR - STEP, "right")
        z = np.searchsorted(start, created + ca.DEADLINE_BARS * ca.HOUR - STEP, "right")
        hit = np.flatnonzero(low[a:b] <= limit if d > 0 else high[a:b] >= limit)
        if not len(hit):
            continue
        e = a + hit[0]

        def first(price, lo, is_stop):
            seg = slice(lo, z)
            m = (low[seg] <= price if d > 0 else high[seg] >= price) if is_stop else \
                (high[seg] >= price if d > 0 else low[seg] <= price)
            return lo + int(np.argmax(m)) if m.any() else z

        stop_at = first(limit - d * dist, e, True)
        target_at = first(limit + d * dist * ca.TARGET_R, e + 1, False)
        end = min(stop_at, target_at, z - 1)
        if stop_at <= target_at and stop_at < z:
            base = -1.0
        elif target_at < z:
            base = ca.TARGET_R
        else:
            base = d * (last[end] - limit) / dist
        row = {"sym": sym, "time": s["time"][t], "fee": FEE * limit / dist, "base": float(base)}
        for tf in TFS:
            green, red, green_low, red_high = vec[tf]
            for rule in RULES:
                against = (red_high if d > 0 else green_low) if rule == "extreme" else (red if d > 0 else green)
                seg = against[e + 1:end]                  # strictly before the bar that ends the trade
                k = np.flatnonzero(seg > e)
                r, acted = base, False
                if len(k):
                    v = e + 1 + int(k[0])
                    now = d * (last[v] - limit) / dist
                    if rule != "tighten" or now <= -0.5:
                        r, acted = now, True
                    else:
                        new = first(limit - d * 0.5 * dist, v + 1, True)
                        if new < z and new <= target_at:   # otherwise the old target or deadline stands
                            r, acted = -0.5, True
                row[f"{tf} {rule}"], row[f"{tf} {rule} acted"] = float(r), acted
        rows.append(row)
    return pd.DataFrame(rows)


def main(folder):
    with ProcessPoolExecutor(4) as ex:
        T = pd.concat(ex.map(coin, [(s, folder) for s in LISTED]), ignore_index=True)
    when = pd.to_datetime(T.time)
    old = (when < "2024-01-01").to_numpy()
    week = when.dt.to_period("W").astype(str).factorize()[0]
    print(f"filled trades {len(T)} (2019-2023 {old.sum()}, 2024-2026 {(~old).sum()})")

    def line(name, r):
        net = r - T.fee.to_numpy()
        return f"{name:13s} net/trade {net[old].mean():+.4f} | {net[~old].mean():+.4f}  win {100 * (r > 0).mean():.0f}%"

    print(line("current", T.base.to_numpy()))
    for tf in TFS:
        for rule in RULES:
            name = f"{tf} {rule}"
            r, acted = T[name].to_numpy(), T[f"{name} acted"].to_numpy().astype(bool)
            diff = r - T.base.to_numpy()
            mu = diff.mean()
            se = sqrt((np.bincount(week, weights=diff - mu) ** 2).sum()) / len(diff)
            p = erfc(abs(mu / se) / sqrt(2)) if se else 1.0
            ok = diff[old].mean() > 0 and diff[~old].mean() > 0 and p < 0.05 / 9
            print(line(name, r), f" gain {diff[old].mean():+.4f} | {diff[~old].mean():+.4f} p={p:.4f}"
                  f"  acted {100 * acted.mean():.0f}% (those: {T.base[acted].mean():+.3f} -> {r[acted].mean():+.3f})"
                  f"  {'PASS' if ok else 'fail'}")


if __name__ == "__main__":
    main(sys.argv[1])
