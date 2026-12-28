"""Backtest an order exactly the way the paper journal runs it (§124). Hourly candles.

Candle ``t`` is the signal candle; the order is placed as it closes. Then:
  * it can fill in candles t+1 .. t+FILL_BARS, else it is cancelled
  * a stop reached in the fill candle counts as a loss; stop before target in any candle
  * it must end by candle t+DEADLINE_BARS (counted from the order, NOT from the fill), at that close
  * while it is pending or open, that coin takes no other order
  * no new orders in the Friday-close and Monday-open windows

Differences left. The journal reads the first candle minute by minute, so it can see a target reached
after the fill inside that candle; hourly data cannot. This module takes the signal frame it is given:
the live scan builds its indicators (including the 800-EMA) from the latest 600 candles only, so a
study that wants live signals must compute them that way (§129). Event-list pauses are not replayed.
"""
from __future__ import annotations

import pandas as pd

from ..intelligence.event_calendar import is_friday_close_window, is_monday_open_window
from .resolver import resolve_bracket

FILL_BARS = 12
DEADLINE_BARS = 24


def run_order(high, low, close, t: int, direction: float, limit: float, stop_dist: float,
              target_r: float) -> tuple[bool, float, int]:
    """(filled, gross R, last candle the order is live). ``done`` is what frees the coin."""
    n = len(close)
    stop = limit - direction * stop_dist
    for e in range(t + 1, min(t + FILL_BARS, n - 1) + 1):
        if (low[e] <= limit) if direction > 0 else (high[e] >= limit):
            break
    else:
        return False, 0.0, t + FILL_BARS
    if (low[e] <= stop) if direction > 0 else (high[e] >= stop):
        return True, -1.0, e
    end = min(t + DEADLINE_BARS, n - 1)
    out = resolve_bracket(direction, limit, stop, limit + direction * stop_dist * target_r, stop_dist, target_r,
                          high[e + 1:end + 1], low[e + 1:end + 1], close[e + 1:end + 1], force_close_at_end=True)
    if out.exit_offset is None:          # nothing after the fill candle: out at the deadline close
        return True, float(direction * (close[end] - limit) / stop_dist), end
    return True, float(out.outcome_r), e + 1 + out.exit_offset


def entries_allowed(signal_candle_open: pd.Timestamp, interval: str = "1h") -> bool:
    """Would the live scan, running as this candle closes, place a new order?"""
    now = (signal_candle_open + pd.Timedelta(interval)).to_pydatetime()
    return not (is_friday_close_window(now=now) or is_monday_open_window(now=now))
