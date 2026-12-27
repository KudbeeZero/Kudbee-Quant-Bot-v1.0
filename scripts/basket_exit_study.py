#!/usr/bin/env python3
"""When the whole book is up big at once, should we close everything and bank it? (read-only)

Live rules, fill-candle stops counted, taker fees. At each hourly close, add up the open profit of
every filled trade (after fees). If it reaches LOCK, close them all at that price; coins are then
free for later signals. With no lock this is the ordinary replay used elsewhere (checked).
Measure: total R divided by max drawdown, with open trades valued every hour.

Fixed before the first run:
  1 on the ten live coins, take the lock (3, 5, 8, 12 R) with the best ratio over 2019-2024
  2 it passes only if its ratio beats no lock in both 2019-2024 windows, AND on the 2024-06 to
    2026-12 holdout, AND on the ten unseen coins over the whole span
Also reported, not a test: what happened next when 5+ trades, all on one side and all in profit,
were up 5R or more together.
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
from trade_cap_study import HOLDOUT, replay, work  # noqa: E402

LOCKS = (3, 5, 8, 12, None)


def simulate(c, closes, lock, late=False):
    """c sorted by signal time. Returns closed trades' net R, max drawdown, "all winning" moments and
    each trade's closing hour. late=True closes one hour after the lock is reached."""
    px, hours, col = closes.to_numpy(), closes.index, {s: i for i, s in enumerate(closes.columns)}
    t, e, x = (hours.get_indexer(c[k]) for k in ("t", "e", "x"))
    d, net, lim, sd = (c[k].to_numpy() for k in ("d", "net", "lim", "sd"))
    sym = c.sym.map(col).to_numpy()
    fee = f.TAKER_FEE_PCT * lim / sd
    free = np.full(len(col), -1)            # last hour each coin was busy
    book, done, closed, peak, dd = [], [], 0.0, 0.0, 0.0
    moments, last, when, armed = [], -99, [], False
    k = 0
    for h in range(len(hours)):
        # trades that end or are open in this hour (signals from earlier hours only)
        still, marks = [], []
        for i in book:
            if x[i] <= h:
                closed += net[i]
                done.append(net[i])
                when.append(x[i])
            else:
                still.append(i)
                if e[i] <= h:
                    marks.append((i, d[i] * (px[h, sym[i]] - lim[i]) / sd[i] - fee[i]))
        book, up = still, sum(m for _, m in marks)
        fire = armed if late else lock is not None and up >= lock
        armed = late and not armed and up >= lock
        if fire:
            for i, m in marks:
                closed += m
                done.append(m)
                when.append(h)
                free[sym[i]] = h
            gone = {i for i, _ in marks}
            book, up = [i for i in book if i not in gone], 0.0
        elif (lock is None and len(marks) >= 5 and up >= 5 and h - last >= 24
              and len({d[i] for i, _ in marks}) == 1 and min(m for _, m in marks) > 0):
            moments.append((up, sum(net[i] for i, _ in marks), len(marks)))
            last = h
        peak = max(peak, closed + up)
        dd = max(dd, peak - closed - up)
        while k < len(t) and t[k] == h:
            if free[sym[k]] < h:
                book.append(k)
                free[sym[k]] = x[k]
            k += 1
    for i in book:
        done.append(net[i])
        when.append(x[i])
    return np.array(done), dd, moments, hours[np.array(when)]


def one(job):
    c, closes, lock = job
    return simulate(c, closes, lock)


def run(coins, a, b):
    with ProcessPoolExecutor(4) as ex:
        res = list(ex.map(work, [(s, a, b) for s in coins]))
        c = pd.concat([r[0] for r in res]).sort_values(["t", "pct"], ascending=[True, False], kind="stable")
        closes = pd.concat([r[3] for r in res], axis=1).sort_index()
        out = dict(zip(LOCKS, ex.map(one, [(c, closes.ffill(), k) for k in LOCKS])))
    base = replay(c, None)
    assert len(out[None][0]) == len(base) and np.isclose(out[None][0].sum(), base.net.sum()), "no lock != replay"
    return out


def ratio(o):
    return o[0].sum() / o[1]


def show(name, out):
    print(name, flush=True)
    for lock, o in out.items():
        n, tot = len(o[0]), o[0].sum()
        print(f"  lock {str(lock):4} trades {n:6} total {tot:+6.0f}R avg {tot / n:+.3f} max drawdown {o[1]:5.0f}R ratio {ratio(o):5.2f}")


def main():
    live = list(f.LISTED)
    disc = {a: run(live, a, b) for a, b in f.WINDOWS}
    for a, out in disc.items():
        show(f"live coins from {a}", out)
    best = max(LOCKS[:-1], key=lambda k: sum(o[k][0].sum() for o in disc.values()) / sum(o[k][1] for o in disc.values()))
    hold, unseen = run(live, *HOLDOUT), run(UNSEEN, "2019-01-01", "2026-12-25")
    show("HOLDOUT live coins 2024-06 on", hold)
    show("UNSEEN coins 2019 on", unseen)
    ok = [all(ratio(o[best]) > ratio(o[None]) for o in disc.values()), bool(ratio(hold[best]) > ratio(hold[None])),
          bool(ratio(unseen[best]) > ratio(unseen[None]))]
    print(f"chosen lock {best}: discovery/holdout/unseen {ok} -> {'PASS' if all(ok) else 'FAIL'}")
    m = np.array([x for o in [*disc.values(), hold] for x in o[None][2]])
    diff = m[:, 1] - m[:, 0]
    print(f"moments all winning, 5+ same side, up 5R+: {len(m)}; avg open {m[:, 0].mean():+.1f}R, ended {m[:, 1].mean():+.1f}R; "
          f"kept or grew {np.mean(diff >= 0):.0%}; ended negative {np.mean(m[:, 1] < 0):.0%}; "
          f"middle half ended {np.percentile(m[:, 1], 25):+.1f} to {np.percentile(m[:, 1], 75):+.1f}R")


if __name__ == "__main__":
    main()
