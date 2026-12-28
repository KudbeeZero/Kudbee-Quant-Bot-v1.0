#!/usr/bin/env python3
"""Check the journal's fill and exit rules against two other implementations. (read-only, §124)

The same real orders are settled three ways:
  journal  the real TradeJournal under today's rules, one scan an hour (scripts/corrected_record_study.py)
  minutes  written from the rules alone, walking one-minute candles; shares no code with the journal
  hourly   backtest/live_rules.py, the engine the backtests use
"""
import json
import logging
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import corrected_record_study as rec  # noqa: E402
from kudbee_quant.backtest.live_rules import run_order  # noqa: E402

H = pd.Timedelta("1h")


def minute_truth(x, m):
    """(filled, gross R). Fill: after the order, inside the first hour by the minute, later only in candles that
    closed within 12h. Exit: stop before target within a minute; out at the close of the last hour closed by 24h."""
    made, d, entry, stop, target = pd.Timestamp(x["created_at"]), x["direction"], x["entry"], x["stop"], x["target"]
    last_fill = (made + pd.Timedelta("12h")).floor("h")
    last_exit = (made + pd.Timedelta("24h")).floor("h")
    w = m[(m.index >= made.ceil("min")) & (m.index < last_exit)]
    hi, lo, cl, ts = w.high.to_numpy(), w.low.to_numpy(), w.close.to_numpy(), w.index
    hit = np.flatnonzero(((lo <= entry) if d > 0 else (hi >= entry)) & (ts < last_fill))
    if not len(hit):
        return False, 0.0
    risk = abs(entry - stop)
    for i in range(hit[0], len(w)):
        if (lo[i] <= stop) if d > 0 else (hi[i] >= stop):
            return True, -1.0
        if i > hit[0] and ((hi[i] >= target) if d > 0 else (lo[i] <= target)):
            return True, float(x["target_r"])
    return True, float(d * (cl[-1] - entry) / risk)


def coin(job):
    sym, rows, end = job
    logging.disable(logging.CRITICAL)
    rec.J.datetime = rec.Clock
    hours = rec.CLIENT.klines_range(sym, "1h", "2026-07-01", end)
    hours = hours.assign(timestamp=pd.to_datetime(hours.timestamp, utc=True))
    mins = rec.CLIENT.klines_range(sym, "1m", "2026-07-01", end)
    mins = mins.set_index(pd.to_datetime(mins.timestamp, utc=True))
    feed, out = rec.Feed(hours), []
    hi, lo, cl = (hours[c].to_numpy() for c in ("high", "low", "close"))
    at = pd.Index(hours.timestamp)
    for x in rows:
        made = pd.Timestamp(x["created_at"])
        first = mins[(mins.index >= made.ceil("min")) & (mins.index < made.floor("h") + H)]
        t = at.get_indexer([made.floor("h") - H])[0]              # the signal candle
        if len(first) < 0.9 * (59 - made.minute) or t < 0:
            continue
        status, _ = rec.replay(x, feed, rec.RULES["all corrections"] | {"strict_fill": True})
        p = rec.J.Prediction(**x)
        q = rec.J.Prediction(**{**x, "status": "pending", "filled_at": None, "outcome_r": None, "resolved_at": None,
                               "first_hour_fill": True, "strict_exits": True, "strict_fill": True})
        j_status, j_net = rec.replay(x, feed, rec.RULES["all corrections"] | {"strict_fill": True})
        cost = rec.J.net_outcome_r(rec.J.Prediction(**{**vars(q), "status": "miss", "outcome_r": 0.0})) or 0.0
        filled_m, r_m = minute_truth(x, mins)
        filled_h, r_h, _ = run_order(hi, lo, cl, t, p.direction, p.entry, abs(p.entry - p.stop), float(p.target_r))
        out.append((made.minute, status != "cancelled", j_net, filled_m, (r_m + cost) if filled_m else 0.0,
                    filled_h, (r_h + cost) if filled_h else 0.0))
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
    with ProcessPoolExecutor(5) as ex:
        out = [r for part in ex.map(coin, [(s, r, end) for s, r in by.items()]) for r in part]
    d = pd.DataFrame(out, columns=["minute", "fj", "j", "fm", "m", "fh", "h"])
    print(f"{len(rows)} finished orders, {len(rows) - len(d)} left out (no minute data)")
    for k, name in (("j", "journal"), ("m", "minutes"), ("h", "hourly engine")):
        n = int(d["f" + k].sum())
        print(f"  {name:14} {n:5} trades, {d[k].sum():+7.1f}R after fees, {d[k].sum() / n:+.4f} a trade")
    for k, name in (("m", "minutes"), ("h", "hourly engine")):
        same = (d.fj == d["f" + k]) & ((d.j - d[k]).abs() < 0.02)
        gap = (d[k] - d.j)[~same]
        print(f"  {name} agrees with the journal on {same.sum()}/{len(d)} ({same.mean():.1%}); "
              f"the {len(gap)} others differ by {gap.sum():+.1f}R in total, largest {gap.abs().max() if len(gap) else 0:.2f}R")
    print("by the minute of the hour the order was placed (hourly engine against the journal):")
    for name, g in d.groupby(pd.cut(d.minute, [-1, 5, 15, 30, 60], labels=["0-5", "6-15", "16-30", "31-59"]), observed=True):
        diff = (g.fj != g.fh) | ((g.h - g.j).abs() >= 0.02)
        print(f"  {name:6} {len(g):5} orders, {diff.sum():3} differ, engine higher by {(g.h - g.j).sum():+6.1f}R")


if __name__ == "__main__":
    main()
