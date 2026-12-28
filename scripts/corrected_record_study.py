#!/usr/bin/env python3
"""The track record as recorded, beside the same orders under today's journal rules. (read-only)

Every finished core and trend order since 2026-07-02 is replayed through the real TradeJournal, one scan an hour
at :02, seeing only closed candles and reloading between scans as the workflow does. Nothing is written.
Orders themselves are the ones the bot really placed; a corrected exit time could have freed a coin sooner or
later for the next signal, and that is not modelled.
"""
import json
import logging
import sys
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import kudbee_quant.journal.journal as J  # noqa: E402
from kudbee_quant.ingest.binance import BinanceClient  # noqa: E402

CLIENT = BinanceClient(bases=("https://data-api.binance.vision",))
RULES = {"as recorded rule": {}, "first-hour fills": {"first_hour_fill": True},
         "all corrections": {"first_hour_fill": True, "strict_exits": True}}
NOW = [None]


class Clock(datetime):
    @classmethod
    def now(cls, tz=None):
        return NOW[0]


class Feed:
    def __init__(self, bars):
        self.bars = bars

    def klines(self, symbol, interval="1h", limit=1000):
        i = self.bars.timestamp.searchsorted(pd.Timestamp(NOW[0]).floor("h"))    # closed candles only
        return self.bars.iloc[max(0, i - 60):i]

    def minutes(self, symbol, start, end):
        assert end <= pd.Timestamp(NOW[0]), "look-ahead"
        return CLIENT.klines_range(symbol, "1m", start.strftime("%Y-%m-%d %H:%M"), end.strftime("%Y-%m-%d %H:%M"))


def replay(x, feed, flags):
    keep = {"status": "pending", "filled_at": None, "outcome_r": None, "resolved_at": None}
    p = J.Prediction(**{**x, **keep, **flags})
    j = J.TradeJournal(path="/nonexistent/journal.json", client=feed)
    j.predictions = [p]
    j.save = lambda: setattr(j, "predictions", [J.Prediction(**vars(j.predictions[0]))])
    for h in range(1, 28):
        NOW[0] = (pd.Timestamp(x["created_at"]).floor("h") + pd.Timedelta(hours=h, minutes=2)).to_pydatetime()
        j.check_open()
        if j.predictions[0].status in ("hit", "miss", "cancelled"):
            break
    q = j.predictions[0]
    return q.status, J.net_outcome_r(q) or 0.0


def coin(job):
    sym, rows, end = job
    logging.disable(logging.CRITICAL)
    J.datetime = Clock
    k = CLIENT.klines_range(sym, "1h", "2026-07-01", end)
    feed, out = Feed(k.assign(timestamp=pd.to_datetime(k.timestamp, utc=True))), []
    for x in rows:
        made = pd.Timestamp(x["created_at"])
        try:
            NOW[0] = pd.Timestamp.now("UTC")
            m = feed.minutes(sym, made.ceil("min"), made.floor("h") + pd.Timedelta("1h"))
            if len(m) < 0.9 * (59 - made.minute):
                raise ValueError("minutes missing")
        except Exception:  # noqa: BLE001 — left out of every column alike, and counted
            continue
        rec = J.net_outcome_r(J.Prediction(**x)) if x["status"] in ("hit", "miss") else 0.0
        out.append((x["created_at"], "trend" if x["setup"].endswith("_cts") else "core", x["status"], rec,
                    *(v for f in RULES.values() for v in replay(x, feed, f))))
    return out


def main():
    rows = [x for x in json.load(open("data/journal.json")) if x["pending_limit"] and x["timeframe"] == "1h"
            and x["symbol"].endswith("USDT") and x["created_at"] >= "2026-07-02" and x["target_r"] == 3.0
            and x["deadline_days"] == 1.0 and not x["setup"].endswith(("_run", "_zc")) and x.get("tp1") is None
            and x["status"] in ("hit", "miss", "cancelled")]
    end = pd.Timestamp.now("UTC").strftime("%Y-%m-%d %H:00")
    by = {}
    for x in rows:
        by.setdefault(x["symbol"], []).append(x)
    with ProcessPoolExecutor(4) as ex:
        out = [r for part in ex.map(coin, [(s, r, end) for s, r in by.items()]) for r in part]
    cols = ["t", "book", "s_journal", "journal"] + [f"{a}_{n}" if a else n for n in RULES for a in ("s", "")]
    d = pd.DataFrame(out, columns=cols)
    print(f"{len(rows)} finished orders, {len(rows) - len(d)} left out (no minute data)")
    for name, g in [("all", d), *d.groupby("book"), *d.groupby(d.t.str[:7])]:
        print(name)
        for n in ("journal", *RULES):
            done = g[f"s_{n}"].isin(["hit", "miss"])
            print(f"  {n:18} {done.sum():5} trades, {(g.loc[done, n] > 0).mean():4.0%} won, {g[n].sum():+7.1f}R after fees, {g[n].sum() / done.sum():+.3f} a trade")
    day = (d["all corrections"] - d["journal"]).groupby(d.t.str[:10]).sum().to_numpy()
    b = np.random.default_rng(0).choice(day, (5000, len(day))).sum(1)
    print(f"all corrections minus journal {day.sum():+.1f}R, 95% {np.percentile(b, 2.5):+.1f} to {np.percentile(b, 97.5):+.1f}")


if __name__ == "__main__":
    main()
