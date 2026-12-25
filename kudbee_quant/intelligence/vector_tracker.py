"""Vector Candle Tracker — persists unrecovered PVSRA vectors to D1.

An "unrecovered" vector candle is a price magnet (all four types tracked):
  - bullish vectors whose body has NOT been revisited = demand zone
  - bearish vectors whose body has NOT been revisited = supply zone

Updated every scan run:
  1. Upsert new climax candles (INSERT OR IGNORE).
  2. Check all active vectors for recovery against later bars.
  3. Mark recovered ones (active=0, recovery_price, recovered_at).
  4. Update days_open on all still-active vectors.

Recovery definition (canonical Traders Reality):
  Zone = candle BODY (min/max of open,close).
  Recovered when price has traded through BOTH top AND bottom of the body.

NEVER touches trading logic — it only reads pvsra_vector_candles() output.
"""
from __future__ import annotations

import math

import pandas as pd

from .d1_client import d1_execute, d1_query

VECTOR_TYPES = {"bull_climax", "bear_climax", "bull_rising", "bear_rising"}
BULLISH_TYPES = {"bull_climax", "bull_rising"}
BEARISH_TYPES = {"bear_climax", "bear_rising"}


def update_vectors(df: pd.DataFrame, symbol: str, timeframe: str = "1h") -> dict:
    """Process vector candles for a symbol.

    Returns: ``{"new": N, "recovered": N, "still_active": N}``.
    """
    from kudbee_quant.signals.pvsra import pvsra_vector_candles
    vec_df = pvsra_vector_candles(df)

    vectors = vec_df[vec_df["vector"].isin(VECTOR_TYPES)].copy()

    # 1. Upsert new vector candles (all four types).
    new_count = 0
    for _, row in vectors.iterrows():
        result = d1_execute("""
            INSERT OR IGNORE INTO unrecovered_vectors
              (symbol, timeframe, candle_time, candle_type,
               body_open, body_close, candle_high, candle_low, volume)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, [
            symbol, timeframe, str(row["timestamp"]), row["vector"],
            _safe(row["open"]), _safe(row["close"]),
            _safe(row["high"]), _safe(row["low"]),
            _safe(row.get("volume")),
        ])
        if result.get("changes", 0) > 0:
            new_count += 1

    # 2. Check active vectors for recovery against LATER bars.
    # Canonical TR: zone = candle BODY (min/max of open,close).
    # Recovered when price has traded through BOTH the top AND bottom.
    active = d1_query("""
        SELECT id, candle_type, body_open, body_close, candle_time
        FROM unrecovered_vectors
        WHERE symbol = ? AND timeframe = ? AND active = 1
    """, [symbol, timeframe])

    recovered_count = 0
    for v in active:
        candle_ts = pd.to_datetime(v["candle_time"], utc=True)
        future = vec_df[pd.to_datetime(vec_df["timestamp"], utc=True) > candle_ts]
        if future.empty:
            continue

        body_top = max(v["body_open"], v["body_close"])
        body_bot = min(v["body_open"], v["body_close"])

        top_hit = future[future["high"] >= body_top]
        bot_hit = future[future["low"] <= body_bot]
        recovered = not top_hit.empty and not bot_hit.empty

        if recovered:
            rec_ts_top = top_hit["timestamp"].min()
            rec_ts_bot = bot_hit["timestamp"].min()
            rec_bar = str(max(rec_ts_top, rec_ts_bot))
            rec_price = float(bot_hit["low"].min()) if v["candle_type"] in BULLISH_TYPES else float(top_hit["high"].max())
            d1_execute("""
                UPDATE unrecovered_vectors
                SET active = 0, recovery_price = ?, recovered_at = ?
                WHERE id = ?
            """, [_safe(rec_price), rec_bar, v["id"]])
            recovered_count += 1

    # 3. Update days_open on all still-active vectors for this symbol.
    today = str(vec_df.iloc[-1]["timestamp"])[:10]
    d1_execute("""
        UPDATE unrecovered_vectors
        SET days_open = CAST(
            (julianday(?) - julianday(substr(candle_time, 1, 10))) AS INTEGER
        )
        WHERE symbol = ? AND timeframe = ? AND active = 1
    """, [today, symbol, timeframe])

    still_active = d1_query("""
        SELECT COUNT(*) AS n FROM unrecovered_vectors
        WHERE symbol = ? AND timeframe = ? AND active = 1
    """, [symbol, timeframe])

    return {
        "new": new_count,
        "recovered": recovered_count,
        "still_active": still_active[0]["n"] if still_active else 0,
    }


def _safe(val):
    """Convert numpy types and NaN to a Python native value or None."""
    if val is None:
        return None
    try:
        import numpy as np
        if isinstance(val, np.generic):
            val = val.item()
    except Exception:  # noqa: BLE001
        pass
    if isinstance(val, float) and math.isnan(val):
        return None
    return val
