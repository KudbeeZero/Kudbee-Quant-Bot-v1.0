#!/usr/bin/env python3
"""How many fills does the paper book miss in the hour an order is placed? (read-only)

Orders go in a few minutes after the hour, but the journal only looks for a fill from the NEXT
hourly candle. Here the rest of the first hour is replayed on one-minute candles. If price reached
the limit there, the trade is taken from that minute: stop, target and time exit as in the live
rules, stop first when one candle holds both. All other trades keep their journal result.
Usage: first_hour_fill_study.py [journal.json]
"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from kudbee_quant.backtest.resolver import resolve_bracket  # noqa: E402
from kudbee_quant.ingest.binance import BinanceClient  # noqa: E402

SINCE, HOUR = "2026-07-02", pd.Timedelta("1h")
CLIENT = BinanceClient()


def fee(x):
    return 0.0009 * x["entry"] / abs(x["entry"] - x["stop"])


def result(x):
    """Journal result after fees; a cancelled order is 0."""
    return x["outcome_r"] - fee(x) if x["status"] in ("hit", "miss") else 0.0


def replay(x, hours):
    """(filled in the first hour?, net R that way or None if it has not finished)."""
    made = pd.Timestamp(x["created_at"])
    a, b = made.ceil("min"), made.floor("h") + HOUR
    m = CLIENT.klines_range(x["symbol"], "1m", a.strftime("%Y-%m-%d %H:%M"), b.strftime("%Y-%m-%d %H:%M"))
    ts = pd.to_datetime(m["timestamp"], utc=True)
    m = m[(ts >= a) & (ts < b)]
    if len(m) < 0.9 * (b - a).total_seconds() / 60 - 1:
        raise ValueError(f"only {len(m)} minutes of data")
    d, e, s, t = x["direction"], x["entry"], x["stop"], x["target"]
    hit = np.flatnonzero(m["low"] <= e if d > 0 else m["high"] >= e)
    if not len(hit):
        return False, None
    m = m.iloc[hit[0]:]
    if (m["low"].iloc[0] <= s) if d > 0 else (m["high"].iloc[0] >= s):
        return True, -1.0 - fee(x)
    end = made + pd.Timedelta(days=x["deadline_days"])
    h = hours[(hours.index >= b) & (hours.index < end)]
    path = pd.concat([m.iloc[1:][["high", "low", "close"]], h[["high", "low", "close"]]])
    over = hours.index[-1] + HOUR >= end
    out = resolve_bracket(d, e, s, t, abs(e - s), x["target_r"], *(path[k].to_numpy() for k in path),
                          force_close_at_end=over)
    return True, (out.outcome_r - fee(x) if out.exited else None)


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "data/journal.json"
    rows = [x for x in json.load(open(path)) if x["pending_limit"] and x["timeframe"] == "1h"
            and x["symbol"].endswith("USDT") and x["created_at"] >= SINCE and x["target_r"] == 3.0
            and x["deadline_days"] == 1.0 and not x["setup"].endswith(("_run", "_zc"))
            and x["status"] in ("hit", "miss", "cancelled") and x.get("tp1") is None]
    bars = {}
    for s in {x["symbol"] for x in rows}:
        k = CLIENT.klines_range(s, "1h", "2026-07-01", pd.Timestamp.now("UTC").strftime("%Y-%m-%d %H:%M"))
        bars[s] = k.set_index(pd.to_datetime(k["timestamp"], utc=True))

    def one(x):
        try:
            return x, *replay(x, bars[x["symbol"]])
        except Exception as exc:  # noqa: BLE001 — counted and printed below
            return x, None, repr(exc)[:90]
    with ThreadPoolExecutor(8) as ex:
        out = list(ex.map(one, rows))
    bad = [o for o in out if o[1] is None]
    print(f"{len(rows)} finished orders, {len(bad)} without usable minute data", {o[2] for o in bad[:3]} or "")
    done = [o for o in out if o[1] is not None and not (o[1] and o[2] is None)]
    d = pd.DataFrame([{"day": x["created_at"][:10], "book": "trend" if x["setup"].endswith("_cts") else "core",
                       "status": x["status"], "first": f, "old": result(x), "new": r if f else result(x)}
                      for x, f, r in done])
    print(d.groupby(["status", "first"]).agg(n=("old", "size"), old=("old", "sum"), new=("new", "sum")).round(1))
    for name, g in [("all", d), *d.groupby("book"), *d.groupby(d.day.str[:7])]:
        took = (g.status != "cancelled")
        print(f"{name:8} journal {g.old.sum():+7.1f}R on {took.sum()} trades ({g.old.sum() / took.sum():+.3f}) | "
              f"with first hour {g.new.sum():+7.1f}R on {(took | g['first']).sum()} ({g.new.sum() / (took | g['first']).sum():+.3f})")
    day = (d.new - d.old).groupby(d.day).sum().to_numpy()
    b = np.random.default_rng(0).choice(day, (5000, len(day))).sum(1)
    print(f"difference {day.sum():+.1f}R, 95% {np.percentile(b, 2.5):+.1f} to {np.percentile(b, 97.5):+.1f} (resampling days)")


if __name__ == "__main__":
    main()
