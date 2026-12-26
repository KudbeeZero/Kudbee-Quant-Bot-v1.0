#!/usr/bin/env python3
"""Does Binance futures positioning improve the bot's trades? (read-only)

    python scripts/positioning_study.py CACHE_DIR

Data: Binance's public daily "metrics" files (5-minute open interest and long/short ratios).
Trades are the live rules on the ten live coins, fill-candle stops counted, taker fees. Each
feature uses the last reading at least 5 minutes before the signal bar closes (stale after 1h).
z = against the coin's own trailing 30 days. "with" means the trade's direction.

Fixed before the first run (direction of the hypothesis in brackets):
  smart_gap     [better]  top traders' positions lean with the trade more than usual vs all accounts
  smart_trend   [better]  top traders' long/short ratio moved with the trade over 24h
  crowd_against [better]  all accounts lean against the trade (z)
  crowd_extreme [worse]   all accounts lean 1.5 z or more with the trade
  oi_rising     [better]  open interest rose over 24h
Discovery 2022-01 to 2024-12: one-sided week-bootstrap p < 0.05/5 and the right sign in both
halves (split 2023-07). Holdout 2025-01 to 2026-12: p < 0.05, run only for discovery passes.
A trade with no reading is left out of that test; coverage is printed.
"""
from __future__ import annotations

import io
import sys
import zipfile
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from fresh_window_test import BOOT, LISTED, boot, trades  # noqa: E402
from kudbee_quant.config.validated_defaults import MIN_PCT  # noqa: E402
from kudbee_quant.confluence.stack import confluence_position, confluence_score  # noqa: E402
from kudbee_quant.ingest.binance import BinanceClient  # noqa: E402
from kudbee_quant.levels import build_levels  # noqa: E402

BASE = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision/data/futures/um/daily/metrics"
DAYS = pd.date_range("2021-12-01", "2026-12-24")
START, HALF, HOLD = (pd.Timestamp(x, tz="UTC") for x in ("2022-01-01", "2023-07-01", "2025-01-01"))
TESTS = {"smart_gap": 1, "smart_trend": 1, "crowd_against": 1, "crowd_extreme": -1, "oi_rising": 1}
COLS = ["create_time", "sum_open_interest", "sum_toptrader_long_short_ratio", "count_long_short_ratio"]


def fetch(job):
    cache, sym, day = job
    path = cache / f"{sym}-{day:%Y-%m-%d}.zip"
    if path.exists():
        return "ok"
    for _ in range(3):
        try:
            r = requests.get(f"{BASE}/{sym}/{sym}-metrics-{day:%Y-%m-%d}.zip", timeout=30)
        except requests.RequestException:
            continue
        if r.status_code == 200:
            path.write_bytes(r.content)
            return "ok"
        if r.status_code == 404:
            return "missing"
    return "failed"


def metrics(cache: Path, sym: str) -> pd.DataFrame:
    parts = []
    for path in sorted(cache.glob(f"{sym}-*.zip")):
        with zipfile.ZipFile(path) as z:           # read in memory, nothing is extracted
            parts.append(pd.read_csv(io.BytesIO(z.read(z.namelist()[0])), usecols=COLS))
    m = pd.concat(parts, ignore_index=True)
    m["time"] = pd.to_datetime(m.pop("create_time"), utc=True)
    for c in COLS[1:]:
        m[c] = pd.to_numeric(m[c], errors="coerce").where(lambda s: s > 0)
    return m.drop_duplicates("time").sort_values("time")


def features(cache: Path, sym: str, closes: pd.Series) -> pd.DataFrame:
    """One row per signal-bar close time."""
    want = pd.DataFrame({"t": closes, "asof": closes - pd.Timedelta("5min")})
    g = pd.merge_asof(want, metrics(cache, sym), left_on="asof", right_on="time",
                      direction="backward", tolerance=pd.Timedelta("1h"))
    top, crowd = np.log(g["sum_toptrader_long_short_ratio"]), np.log(g["count_long_short_ratio"])

    def z(s):
        roll = s.rolling(720, min_periods=360)
        return (s - roll.mean()) / roll.std()

    return pd.DataFrame({"t": g["t"], "gap_z": z(top - crowd), "crowd_z": z(crowd),
                         "top_d24": top - top.shift(24),
                         "oi_d24": np.log(g["sum_open_interest"]).diff(24)})


def work(job):
    cache, sym = job
    raw = BinanceClient().klines_range(sym, "1h", max("2021-01-01", LISTED[sym]), "2026-12-25")
    if raw.attrs.get("source_venues") and any(".us" in str(v) for v in raw.attrs["source_venues"]):
        raise RuntimeError(f"{sym}: cross-venue data")
    df = build_levels(raw).reset_index(drop=True)
    sig = confluence_position(df, min_pct=MIN_PCT, trend_align=True)
    pct = confluence_score(df)["confluence_pct"]
    x = pd.DataFrame(trades(df, sig, pct, True)).assign(sym=sym)
    x = x.join(features(cache, sym, df["timestamp"] + pd.Timedelta("1h")).set_index("t"), on="t")
    d = x.d

    def flag(value, test):
        return pd.Series(np.where(value.isna(), np.nan, test.astype(float)), index=x.index)

    x["smart_gap"] = flag(x.gap_z, d * x.gap_z > 0)
    x["smart_trend"] = flag(x.top_d24, d * x.top_d24 > 0)
    x["crowd_against"] = flag(x.crowd_z, d * x.crowd_z < 0)
    x["crowd_extreme"] = flag(x.crowd_z, d * x.crowd_z >= 1.5)
    x["oi_rising"] = flag(x.oi_d24, x.oi_d24 > 0)
    return x[x.t >= START]


def check(x, name):
    y = x[x[name].notna()].reset_index(drop=True)
    m = y[name].astype(bool)
    d = boot(y, m) * TESTS[name]
    p = max((d <= 0).mean(), 1 / BOOT)
    halves = [y.net[m & s].mean() - y.net[~m & s].mean() for s in (y.t < HALF, y.t >= HALF)]
    print(f"{name:14} cover {len(y) / len(x):5.1%} share {m.mean():5.1%} in {y.net[m].mean():+.3f} "
          f"out {y.net[~m].mean():+.3f} diff {y.net[m].mean() - y.net[~m].mean():+.3f} p={p:.4f} "
          + ("halves " + "/".join(f"{v:+.3f}" for v in halves) if y.t.min() < HALF else ""))
    return p, all(v * TESTS[name] > 0 for v in halves), y, m


def main():
    cache = Path(sys.argv[1])
    cache.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(32) as ex:
        got = list(ex.map(fetch, [(cache, s, d) for s in LISTED for d in DAYS]))
    print("files:", {k: got.count(k) for k in ("ok", "missing", "failed")})
    with ProcessPoolExecutor(4) as ex:
        x = pd.concat(list(ex.map(work, [(cache, s) for s in LISTED])), ignore_index=True)
    disc, hold = x[x.t < HOLD].reset_index(drop=True), x[x.t >= HOLD].reset_index(drop=True)
    print(f"DISCOVERY trades={len(disc)} net={disc.net.mean():+.4f}")
    passed = []
    for name in TESTS:
        p, same, _, _ = check(disc, name)
        if p < 0.05 / len(TESTS) and same:
            passed.append(name)
    print("discovery passes:", passed or "none")
    if passed:
        print(f"HOLDOUT trades={len(hold)} net={hold.net.mean():+.4f}")
        for name in passed:
            p, _, y, m = check(hold, name)
            keep = y.net[m] if TESTS[name] > 0 else y.net[~m]
            print(f"  {'CONFIRMED' if p < 0.05 else 'not confirmed'}; filtered total {keep.sum():+.0f}R "
                  f"on {len(keep)} trades vs all {y.net.sum():+.0f}R")


if __name__ == "__main__":
    main()
