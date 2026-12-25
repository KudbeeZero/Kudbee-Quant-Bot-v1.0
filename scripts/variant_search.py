#!/usr/bin/env python3
"""Choose a rule change on 2019-22, then judge it on two later windows (read-only).

One change at a time versus the live rules, same ten coins, 1h, taker fees, stops
breached on the fill candle counted as losses. SELECT = 2019-01→2022-05. The winner
(highest risk-adjusted weekly R) must then beat the live rules on CONFIRM-A
(2022-09→2024-05) AND CONFIRM-B (2024-06→2026-12-24). Only the winner's confirm result
is a test; the other rows are context.
"""
from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_window_test as fw  # noqa: E402

WINS = {"SELECT": ("2019-01-01", "2022-05-15"), "CONFIRM-A": ("2022-09-01", "2024-06-01"),
        "CONFIRM-B": ("2024-06-01", "2026-12-24")}
# name: (stop_atr, target_r, max_bars, gate)
VARIANTS = {
    "live rules": (1.5, 3, 24, None),
    "hold 36h": (1.5, 3, 36, None), "hold 48h": (1.5, 3, 48, None), "hold 72h": (1.5, 3, 72, None),
    "4R, hold 48h": (1.5, 4, 48, None), "5R, hold 72h": (1.5, 5, 72, None),
    "no target, 72h": (1.5, 99, 72, None),
    "wide stop 2.5, 48h": (2.5, 3, 48, None), "wide stop 2.5 2R 48h": (2.5, 2, 48, None),
    "skip weekends": (1.5, 3, 24, "weekday"),
    "with BTC trend": (1.5, 3, 24, "btc"), "BTC trending (ER)": (1.5, 3, 24, "er"),
    "coin vol high": (1.5, 3, 24, "vol"),
}


def btc_state(a: str, b: str) -> pd.DataFrame:
    x = fw.BinanceClient().klines_range("BTCUSDT", "1h", a, b)
    c = x["close"]
    er = c.diff(720).abs() / c.diff().abs().rolling(720).sum()       # 30-day efficiency ratio
    return pd.DataFrame({"timestamp": x["timestamp"], "btc": np.sign(c - c.ewm(span=800).mean()),
                         "er": (er > er.rolling(4320, min_periods=720).median())})


def walk(df, s, stop_atr, tgt, bars):
    hi, lo, cl, atr = (df[c].to_numpy() for c in ("high", "low", "close", "atr"))
    n, out, busy = len(df), [], -1
    for t in np.flatnonzero(s):
        if t <= busy or t >= n - 1 or not np.isfinite(atr[t]) or atr[t] <= 0:
            continue
        d, sd = np.sign(s[t]), stop_atr * atr[t]
        lim = cl[t] - d * fw.RETRACE_ATR * atr[t]
        w = slice(t + 1, min(t + fw.ENTRY_WINDOW, n - 1) + 1)
        hit = np.flatnonzero(lo[w] <= lim if d > 0 else hi[w] >= lim)
        if not len(hit):
            continue
        e = t + 1 + hit[0]
        end = min(e + bars, n - 1)
        adv = (lim - lo[e:end + 1]) / sd if d > 0 else (hi[e:end + 1] - lim) / sd
        fav = (hi[e:end + 1] - lim) / sd if d > 0 else (lim - lo[e:end + 1]) / sd
        fav[0] = -np.inf                                 # no credit for the fill candle's high
        si = np.argmax(adv >= 1) if (adv >= 1).any() else 10**9
        ti = np.argmax(fav >= tgt) if (fav >= tgt).any() else 10**9
        if si == ti == 10**9:
            r, x = d * (cl[end] - lim) / sd, end
        else:
            r, x = (-1.0, e + si) if si <= ti else (float(tgt), e + ti)
        out.append((t, x, d, r, r - fw.TAKER_FEE_PCT * lim / sd))
        busy = x
    return out


def work(job):
    wname, sym = job
    a, b = WINS[wname]
    raw = fw.BinanceClient().klines_range(sym, "1h", max(a, fw.LISTED[sym]), b)
    df = fw.build_levels(raw).reset_index(drop=True)
    s = fw.confluence_position(df, min_pct=fw.MIN_PCT, trend_align=True).fillna(0)
    st = df[["timestamp"]].merge(btc_state(a, b), on="timestamp", how="left")
    v = df["atr"] / df["close"]
    gates = {"weekday": df["timestamp"].dt.dayofweek < 5, "btc": st["btc"] == np.sign(s),
             "er": st["er"].fillna(False).astype(bool), "vol": v > v.rolling(2160, min_periods=500).median()}
    rows = []
    for name, (sa, tg, mb, g) in VARIANTS.items():
        z = (s if g is None else s.where(gates[g], 0)).to_numpy()
        q = pd.DataFrame(walk(df, z, sa, tg, mb), columns=["t", "x", "d", "gross", "net"])
        rows.append(q.assign(time=df["timestamp"].to_numpy()[q.t], v=name, win=wname, sym=sym))
    return pd.concat(rows)


def main():
    with ProcessPoolExecutor(4) as ex:
        x = pd.concat(ex.map(work, [(w, s) for w in WINS for s in fw.LISTED]), ignore_index=True)
    x["wk"] = pd.to_datetime(x.time, utc=True).dt.tz_localize(None).dt.to_period("W")
    rng, res = np.random.default_rng(7), {}
    for w in WINS:
        p = x[x.win == w].pivot_table(index="wk", columns="v", values="net", aggfunc="sum", fill_value=0.0)
        ix = rng.integers(0, len(p), (4000, len(p)))
        print(f"\n{w}: {len(p)} weeks\n{'variant':22}{'trades':>7}{'gross':>8}{'net/tr':>8}{'total R':>9}{'maxDD':>8}{'wk Sharpe':>10}{'dTotal':>8}{'p better':>9}{'dSharpe 95% CI':>18}")
        for v in VARIANTS:
            q, k, base = x[(x.win == w) & (x.v == v)], p[v].to_numpy(), p["live rules"].to_numpy()
            c = k.cumsum()
            sh = k.mean() / k.std() * 52**.5
            dt = k[ix].sum(1) - base[ix].sum(1)
            ds = (k[ix].mean(1) / k[ix].std(1) - base[ix].mean(1) / base[ix].std(1)) * 52**.5
            res[w, v] = sh
            print(f"{v:22}{len(q):7}{q.gross.mean():+8.3f}{q.net.mean():+8.3f}{k.sum():+9.0f}{(c - np.maximum.accumulate(np.r_[0, c])[1:]).min():8.0f}"
                  f"{sh:+10.2f}{k.sum() - base.sum():+8.0f}{(dt <= 0).mean():9.3f}   [{np.percentile(ds, 2.5):+.2f},{np.percentile(ds, 97.5):+.2f}]")
    best = max((v for v in VARIANTS), key=lambda v: res["SELECT", v])
    print(f"\nCHOSEN on SELECT: {best}")
    for w in ("CONFIRM-A", "CONFIRM-B"):
        print(f"  {w}: Sharpe {res[w, best]:+.2f} vs live rules {res[w, 'live rules']:+.2f}")


if __name__ == "__main__":
    main()
