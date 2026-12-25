#!/usr/bin/env python3
"""Eight confluences the 10 votes cannot see (read-only).

Live rules, fill-candle stops counted, taker fees, same walk as fresh_window_test.py.
Every feature is known at the signal bar's close. "with" means the trade's direction.

Fixed before the first run (direction of the hypothesis in brackets):
  rel_strength [better]  coin's 72h return ranks top 30% of the coins (bottom 30% for shorts)
  breadth      [better]  70%+ of coins are on the trade's side of their own 800 EMA
  btc_with     [better]  BTC moved with the trade over 24h (alts only)
  big_trades   [better]  average trade size is 1.5x its 10-day median or more
  clean_trend  [better]  48h efficiency ratio (net move / path) 0.3 or higher
  high_vol     [better]  ATR/price in the top 30% of the last 30 days
  absorption   [better]  price moved with the trade over 6h while takers net traded against it
  stretched    [worse]   price 10 ATR or more beyond the 800 EMA in the trade's direction
Pass = one-sided week-bootstrap p < 0.05/8 and the right sign in both discovery windows,
then p < 0.05 on the 2024-06 to 2026-12 holdout (tested only for discovery passes).

`--confirm` (added after the first run found btc_with backwards): one test on the holdout.
Pass = alt trades AGAINST BTC's 24h move do better, one-sided p < 0.05.
"""
from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from fresh_window_test import BOOT, LISTED, WINDOWS, boot, trades  # noqa: E402
from kudbee_quant.config.validated_defaults import MIN_PCT  # noqa: E402
from kudbee_quant.confluence.stack import confluence_position, confluence_score  # noqa: E402
from kudbee_quant.ingest.binance import BinanceClient  # noqa: E402
from kudbee_quant.levels import build_levels  # noqa: E402

HOLDOUT = ("2024-06-01", "2026-12-25")
TESTS = {"rel_strength": 1, "breadth": 1, "btc_with": 1, "big_trades": 1,
         "clean_trend": 1, "high_vol": 1, "absorption": 1, "stretched": -1}


def work(job):
    sym, a, b = job
    raw = BinanceClient().klines_range(sym, "1h", max(a, LISTED[sym]), b)
    if raw.attrs.get("source_venues") and any(".us" in str(v) for v in raw.attrs["source_venues"]):
        raise RuntimeError(f"{sym}: cross-venue data")
    df = build_levels(raw).reset_index(drop=True)
    sig = confluence_position(df, min_pct=MIN_PCT, trend_align=True)
    pct = confluence_score(df)["confluence_pct"]
    r = raw.set_index("timestamp").reindex(df["timestamp"]).reset_index(drop=True)
    c, atr = df["close"], df["atr"]
    ema = c.ewm(span=800, adjust=False).mean()
    size = r["quote_volume"] / r["trades"].replace(0, np.nan)
    f = pd.DataFrame({
        "t": df["timestamp"] + pd.Timedelta("1h"),
        "ret72": c.pct_change(72), "ret24": c.pct_change(24), "ret6": c.pct_change(6),
        "above": (c > ema).astype(float),
        "size_x": size / size.rolling(240).median(),
        "er": (c - c.shift(48)).abs() / c.diff().abs().rolling(48).sum(),
        "vol_rank": (atr / c).rolling(720).rank(pct=True),
        "flow6": (2 * r["taker_buy_base"] - r["volume"]).rolling(6).sum(),
        "stretch": (c - ema) / atr,
    })
    return sym, a, f, pd.DataFrame(trades(df, sig, pct, True)).assign(sym=sym, win=a)


def build(res):
    """Join each trade to its own features and to what the other coins were doing."""
    out = []
    for win in sorted({r[1] for r in res}):
        rows = [r for r in res if r[1] == win]
        feats = {s: f.set_index("t") for s, _, f, _ in rows}
        rank = pd.DataFrame({s: f["ret72"] for s, f in feats.items()}).rank(axis=1, pct=True)
        above = pd.DataFrame({s: f["above"].where(f["ret72"].notna()) for s, f in feats.items()}).mean(axis=1)
        btc = feats["BTCUSDT"]["ret24"]
        for s, _, _, x in rows:
            x = x.join(feats[s], on="t")
            d, t = x.d, x.t
            rs = rank[s].reindex(t).to_numpy()
            br = above.reindex(t).to_numpy()
            x["rel_strength"] = np.where(d > 0, rs, 1 - rs) >= 0.7
            x["breadth"] = np.where(d > 0, br, 1 - br) >= 0.7
            x["btc_with"] = d * btc.reindex(t).to_numpy() > 0
            x["big_trades"] = x.size_x >= 1.5
            x["clean_trend"] = x.er >= 0.3
            x["high_vol"] = x.vol_rank >= 0.7
            x["absorption"] = (d * x.ret6 > 0) & (d * x.flow6 < 0)
            x["stretched"] = d * x.stretch >= 10
            out.append(x)
    return pd.concat(out, ignore_index=True)


def run(windows):
    with ProcessPoolExecutor(4) as ex:
        return build(list(ex.map(work, [(s, a, b) for a, b in windows for s in LISTED])))


def check(x, name):
    if name == "btc_with":
        x = x[x.sym != "BTCUSDT"].reset_index(drop=True)
    m = x[name].astype(bool)
    d = boot(x, m) * TESTS[name]
    diff = x.net[m].mean() - x.net[~m].mean()
    wins = [x.net[m & (x.win == w)].mean() - x.net[~m & (x.win == w)].mean() for w in sorted(x.win.unique())]
    print(f"{name:13} {m.mean():6.1%} {x.net[m].mean():+8.3f} {x.net[~m].mean():+8.3f} {diff:+7.3f} "
          f"gross {x.gross[m].mean() - x.gross[~m].mean():+.3f}  p={max((d <= 0).mean(), 1 / BOOT):.4f}  "
          + "/".join(f"{w:+.3f}" for w in wins))
    return max((d <= 0).mean(), 1 / BOOT), all(w * TESTS[name] > 0 for w in wins)


def confirm():
    y = run([HOLDOUT])
    y = y[y.sym != "BTCUSDT"].reset_index(drop=True)
    m = ~y.btc_with.astype(bool)
    d = boot(y, m)
    lo, hi = np.percentile(d, [2.5, 97.5])
    print(f"HOLDOUT alt trades={len(y)} net={y.net.mean():+.4f}")
    print(f"against BTC: n={m.sum()} ({m.mean():.1%}) net {y.net[m].mean():+.3f} | with BTC: net {y.net[~m].mean():+.3f}")
    print(f"diff {y.net[m].mean() - y.net[~m].mean():+.3f} CI[{lo:+.3f},{hi:+.3f}] "
          f"p={max((d <= 0).mean(), 1 / BOOT):.4f}")
    print(f"coins where against is better: "
          f"{sum(g.net[m.loc[g.index]].mean() > g.net[~m.loc[g.index]].mean() for _, g in y.groupby('sym'))}/{y.sym.nunique()}")
    print(f"total R: all {y.net.sum():+.0f} | against only {y.net[m].sum():+.0f} | half size on with-BTC "
          f"{y.net[m].sum() + 0.5 * y.net[~m].sum():+.0f}")


def main():
    if "--confirm" in sys.argv:
        return confirm()
    head = f"{'test':13} {'share':>6} {'net_in':>8} {'net_out':>8} {'diff':>7}"
    x = run(WINDOWS)
    print(f"DISCOVERY trades={len(x)} net={x.net.mean():+.4f}\n{head}")
    passed = [k for k in TESTS if (lambda p, same: p < 0.05 / len(TESTS) and same)(*check(x, k))]
    print("discovery passes:", passed or "none")
    if passed:
        y = run([HOLDOUT])
        print(f"HOLDOUT trades={len(y)} net={y.net.mean():+.4f} total={y.net.sum():+.0f}R\n{head}")
        for k in passed:
            p, _ = check(y, k)
            m = y[k].astype(bool)
            keep = y.net[m] if TESTS[k] > 0 else y.net[~m]
            print(f"  {'CONFIRMED' if p < 0.05 else 'not confirmed'}; filtered total {keep.sum():+.0f}R "
                  f"on {len(keep)} trades")


if __name__ == "__main__":
    main()
