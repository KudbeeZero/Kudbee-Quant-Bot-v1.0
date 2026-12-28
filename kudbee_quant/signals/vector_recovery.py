"""Vector candle recovery: one definition, shared by research and (later) the scanner.

Read-only research code: nothing here places, sizes or blocks a trade. See
docs/VECTOR_RECOVERY_RESEARCH_PLAN.md for the definitions.

Everything is recomputed from closed candles, so a restart cannot count a zone twice and nothing
can know the future: a zone's state at candle k depends only on candles up to k.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .pvsra import pvsra_vector_candles

MILESTONES = (0.25, 0.50, 0.75, 1.00)
MIN_BODY_ATR = 0.1
VECTOR_KINDS = ("bull_climax", "bear_climax", "bull_rising", "bear_rising")


def milestone_price(open_, close, p: float):
    """Price at which a share ``p`` of the body has been recovered, from the close back to the open."""
    return close - p * (close - open_)


def first_reach(high: np.ndarray, low: np.ndarray, level: np.ndarray, direction: np.ndarray,
                start: np.ndarray, horizon: int) -> np.ndarray:
    """For each row, the first candle in ``start .. start+horizon-1`` that reaches ``level``, else -1.
    ``direction`` +1 means the level is approached from above (a bullish zone), -1 from below."""
    n = len(high)
    out = np.full(len(level), -1, dtype=np.int64)
    open_rows = np.flatnonzero((start >= 0) & (start < n))
    for step in range(horizon):
        j = start[open_rows] + step
        open_rows, j = open_rows[j < n], j[j < n]
        hit = np.where(direction[open_rows] > 0, low[j] <= level[open_rows], high[j] >= level[open_rows])
        out[open_rows[hit]] = j[hit]
        open_rows = open_rows[~hit]
        if not len(open_rows):
            break
    return out


def vector_zones(df: pd.DataFrame, symbol: str, timeframe: str) -> pd.DataFrame:
    """One row per vector candle: its zone and how far it has been recovered by the last candle of ``df``."""
    v = df.reset_index(drop=True)
    if "vector" not in v.columns:
        v = pvsra_vector_candles(v)
    o, h, lo, c = (v[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    atr = (v["atr"].to_numpy(float) if "atr" in v.columns else
           pd.concat([v.high - v.low, (v.high - v.close.shift()).abs(), (v.low - v.close.shift()).abs()], axis=1)
           .max(axis=1).rolling(14, min_periods=1).mean().to_numpy())
    idx = np.flatnonzero(v["vector"].isin(VECTOR_KINDS).to_numpy() & (np.abs(c - o) >= MIN_BODY_ATR * atr)
                         & (np.abs(c - o) > 0))
    ts = pd.to_datetime(v["timestamp"], utc=True)
    rows = []
    for t in idx:
        d = 1.0 if c[t] > o[t] else -1.0
        body = abs(c[t] - o[t])
        extreme = lo[t + 1:] if d > 0 else h[t + 1:]
        run = np.minimum.accumulate(extreme) if d > 0 else np.maximum.accumulate(extreme)
        done = np.clip(d * (c[t] - run) / body, 0.0, None)          # share recovered, candle by candle
        inside = (lo[t + 1:] <= max(o[t], c[t])) & (h[t + 1:] >= min(o[t], c[t]))
        full_at = np.flatnonzero(done >= 1.0 - 1e-12)
        if len(full_at):
            inside = inside[:full_at[0] + 1]
        reached = float(min(done[-1], 1.0)) if len(done) else 0.0
        row = {"id": f"{symbol.upper()}:{timeframe}:{ts[t].isoformat()}", "symbol": symbol.upper(),
               "timeframe": timeframe, "created": ts[t], "kind": v["vector"].iloc[t], "direction": int(d),
               "body_low": min(o[t], c[t]), "body_high": max(o[t], c[t]), "wick_low": lo[t], "wick_high": h[t],
               "rel_volume": float(v["volume"].iloc[t] / v["avg_volume"].iloc[t]) if v["avg_volume"].iloc[t] else np.nan,
               "atr": float(atr[t]), "body_atr": float(body / atr[t]) if atr[t] else np.nan,
               "max_recovery": reached, "unrecovered": float((1.0 - reached) * body),
               # separate visits: candles that enter the body after at least one candle outside it
               "retests": int((inside[1:] & ~inside[:-1]).sum() + (inside[0] if len(inside) else 0))}
        for p in MILESTONES:
            key = int(p * 100)
            at = np.flatnonzero(done >= p - 1e-12)
            row[f"price_{key}"] = float(milestone_price(o[t], c[t], p))
            row[f"at_{key}"] = ts[t + 1 + at[0]] if len(at) else pd.NaT
            row[f"bars_{key}"] = int(at[0] + 1) if len(at) else -1
        rows.append(row)
    return pd.DataFrame(rows)
