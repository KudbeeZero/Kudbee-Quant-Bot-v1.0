"""Event detection for Vector Lab round 2 (docs/research/vector_recovery_round2_prereg.md). Read-only research.

Every function takes candle arrays plus a set of zones and judges each case with candles up to the decision
candle only; trades start on the next one. ``tests/test_vector_events.py`` holds that to account.
"""
from __future__ import annotations

import numpy as np

from .vector_recovery import first_reach, milestone_price

WAIT = 48        # candles a limit rests, and a trade lasts
LONG = 480


class Bars:
    def __init__(self, open_, high, low, close):
        self.o, self.h, self.l, self.c = (np.asarray(x, float) for x in (open_, high, low, close))
        self.n = len(self.c)


def reach(b: Bars, level, d, start, horizon):
    return first_reach(b.h, b.l, level, d, start, horizon)


def trade(b: Bars, entry_bar, entry, side, atr, *, limit: bool):
    """Stop and target 1 ATR, 48-candle exit. ``entry_bar`` < 0 means no trade. A limit's fill candle can stop
    it out but not pay it. Returns gross R (NaN if no trade or data ends first) and the exit candle."""
    r = np.full(len(entry_bar), np.nan)
    out = np.full(len(entry_bar), -1, dtype=np.int64)
    rows = np.flatnonzero((entry_bar >= 0) & (entry_bar + WAIT < b.n))
    for step in range(WAIT + 1 if limit else WAIT):
        if not len(rows):
            break
        j, k, e, a = entry_bar[rows] + step, side[rows], entry[rows], atr[rows]
        adverse = np.where(k > 0, b.l[j], b.h[j])
        good = np.where(k > 0, b.h[j], b.l[j])
        lost = k * (e - adverse) >= a
        won = ~lost & (k * (good - e) >= a) & (step > 0 or not limit)
        r[rows[lost]], r[rows[won]] = -1.0, 1.0
        done = lost | won
        out[rows[done]] = j[done]
        rows = rows[~done]
    last = WAIT if limit else WAIT - 1
    j = entry_bar[rows] + last
    r[rows] = side[rows] * (b.c[j] - entry[rows]) / atr[rows]
    out[rows] = j
    return r, out


def market(b: Bars, decision, side, atr):
    """Enter at the open after ``decision`` (-1: none). Returns (gross R, entry candle, exit candle, price)."""
    bar = np.where((decision >= 0) & (decision + 1 < b.n), decision + 1, -1)
    price = b.o[np.clip(bar, 0, b.n - 1)]
    r, out = trade(b, bar, price, side, atr, limit=False)
    return r, bar, out, price


def confirm(b: Bars, start, within, ok, stop=None):
    """First candle m in start..start+within-1 where ``ok(rows, m)``; a case dies at candle ``stop``."""
    out = np.full(len(start), -1, dtype=np.int64)
    rows = np.flatnonzero((start >= 0) & (start < b.n))
    for step in range(within):
        m = start[rows] + step
        alive = m < b.n
        if stop is not None:
            alive &= (stop[rows] < 0) | (m < stop[rows])
        rows, m = rows[alive], m[alive]
        if not len(rows):
            break
        hit = ok(rows, m)
        out[rows[hit]] = m[hit]
        rows = rows[~hit]
    return out


def failed_recovery(b: Bars, o, c, d, reached, p):
    """V07: level p reached, no p+25, then within 12 candles a close back on the close's side of p-25."""
    level = milestone_price(o, c, (p - 25) / 100)
    nxt = None
    if p < 100:
        nxt = reach(b, milestone_price(o, c, (p + 25) / 100), d, reached, 12)
    return confirm(b, reached, 12, lambda r, m: d[r] * (b.c[m] - level[r]) > 0, stop=nxt)


def continuation(b: Bars, c, d, reached):
    """V11: after 50%, a close beyond the vector's close within 24 candles."""
    return confirm(b, reached, 24, lambda r, m: d[r] * (b.c[m] - c[r]) > 0)


def reversal(b: Bars, o, d, atr, reached):
    """V12: after 100%, a close at least 0.5 ATR beyond the vector's open within 12 candles."""
    return confirm(b, reached, 12, lambda r, m: d[r] * (o[r] - b.c[m]) >= 0.5 * atr[r])


def sweep(b: Bars, d, reached):
    """V16: the reaching candle takes the prior 20 candles' extreme and closes back inside it."""
    lows = np.full(b.n, np.nan)
    highs = np.full(b.n, np.nan)
    if b.n > 20:
        w = np.lib.stride_tricks.sliding_window_view
        lows[20:] = w(b.l, 20).min(axis=1)[:-1]
        highs[20:] = w(b.h, 20).max(axis=1)[:-1]
    j = np.clip(reached, 0, b.n - 1)
    bull = (b.l[j] < lows[j]) & (b.c[j] > lows[j])
    bear = (b.h[j] > highs[j]) & (b.c[j] < highs[j])
    return np.where((reached >= 0) & np.where(d > 0, bull, bear), reached, -1)


def stacked(t, d, lo, hi, atr, full_at):
    """V06: another same-direction zone of the same set, at most 480 candles old and not fully recovered at
    this zone's close, within 1 ATR of its body. ``full_at`` is the candle that reached 100% (-1: none yet)."""
    out = np.zeros(len(t), dtype=bool)
    for side in (1, -1):
        idx = np.flatnonzero(d == side)          # zones arrive sorted by candle
        for back in range(1, LONG + 1):
            if back >= len(idx):
                break
            me, other = idx[back:], idx[:-back]
            near = np.maximum(lo[me] - hi[other], lo[other] - hi[me]) <= atr[me]
            alive = (full_at[other] < 0) | (full_at[other] > t[me])
            out[me] |= near & alive & (t[me] - t[other] <= LONG) & (t[other] < t[me])
    return out


def gaps(b: Bars, atr):
    """Three-candle fair value gaps of at least 0.1 ATR: (formed, direction, bottom, top, traded-through candle)."""
    up = np.flatnonzero((b.l[2:] - b.h[:-2]) >= 0.1 * atr[2:]) + 2
    down = np.flatnonzero((b.l[:-2] - b.h[2:]) >= 0.1 * atr[2:]) + 2
    i = np.concatenate([up, down])
    d = np.concatenate([np.ones(len(up)), -np.ones(len(down))]).astype(int)
    bottom = np.concatenate([b.h[up - 2], b.h[down]])
    top = np.concatenate([b.l[up], b.l[down - 2]])
    order = np.argsort(i, kind="stable")
    i, d, bottom, top = i[order], d[order], bottom[order], top[order]
    through = reach(b, np.where(d > 0, bottom, top), d, i + 1, LONG)      # nothing older than LONG is used
    return i, d, bottom, top, through


def fresh_gap_overlap(n, g, decision, d, lo, hi):
    """V14a: at candle ``decision`` is there a same-direction gap, formed earlier, at most 480 candles old, not
    traded through before this candle, overlapping [lo, hi]?"""
    i, gd, bottom, top, through = g
    out = np.zeros(len(decision), dtype=bool)
    for side in (1, -1):
        have = np.flatnonzero(gd == side)
        rows = np.flatnonzero((d == side) & (decision >= 0))
        if not len(have) or not len(rows):
            continue
        formed = i[have]
        last = np.searchsorted(formed, decision[rows]) - 1
        for back in range(LONG):
            k = last - back
            ok = k >= 0
            if not ok.any():
                break
            r, x = rows[ok], have[k[ok]]
            out[r] |= ((decision[r] - i[x] <= LONG) & ((through[x] < 0) | (through[x] >= decision[r]))
                       & (bottom[x] <= hi[r]) & (top[x] >= lo[r]))
    return out
