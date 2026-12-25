"""Proximity of a signal to unrecovered PVSRA vector zones (§102). Recorded, never traded on."""
from __future__ import annotations

import logging

import numpy as np
import pandas as pd

from ..intelligence.vector_tracker import BULLISH_TYPES, VECTOR_TYPES
from .pvsra import pvsra_vector_candles

logger = logging.getLogger(__name__)

NEAR_ATR = 2.0
FLAGS = ("support", "backstop", "ahead")
# Older zones matter: 600 bars disagreed with full history on ~14% of signals, 10k on ~1%.
TAG_HISTORY = 10_000


def zone_flags(df: pd.DataFrame, sig: pd.Series) -> pd.DataFrame:
    """Per signal bar: the three proximity conditions for that bar's direction.

    Causal: bar t sees only vectors from earlier bars not recovered by any bar <= t.
    """
    vec = pvsra_vector_candles(df)["vector"].to_numpy()
    op, hi, lo, cl, atr = (df[c].to_numpy() for c in ("open", "high", "low", "close", "atr"))
    s = sig.fillna(0).to_numpy()
    out = np.zeros((len(df), len(FLAGS)), dtype=bool)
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
    return pd.DataFrame(out, columns=list(FLAGS), index=df.index)


def zone_ahead(client, symbol: str, interval: str, direction: float, atr: float) -> bool | None:
    """The "ahead" flag for the last closed bar, or None if unknown. Never raises.

    Only 1h was studied, so other timeframes are not tagged.
    """
    if interval != "1h":
        return None
    try:
        df = client.klines(symbol, interval=interval, limit=TAG_HISTORY).reset_index(drop=True)
        df = df.assign(atr=atr)
        sig = pd.Series(0.0, index=df.index)
        sig.iloc[-1] = direction
        return bool(zone_flags(df, sig)["ahead"].iloc[-1])
    except Exception as e:  # noqa: BLE001 — a tag must never stop a trade being logged
        logger.warning("zone tag skipped for %s: %s", symbol, e)
        return None
