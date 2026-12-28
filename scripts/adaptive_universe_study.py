#!/usr/bin/env python3
"""Would picking coins by the hour's volume beat the fixed ten? (read-only)

Same live rules for every group (signals, pullback entry, stop, 3R, 24 bars, fill-candle stops). Only the list of
coins allowed at each signal changes, using nothing later than the signal candle. The pool is every USDT coin
Binance lists, including those since delisted, without stablecoins, currencies, metals, leveraged tokens and stock tokens.

Groups, decided at each hourly close:
  top10/20/40  highest dollar volume in that hour
  relvol10     of the 40 highest by 24h volume, the ten with the most volume against their own 30-day median hour
  volatile10   of the same 40, the ten with the largest ATR as a share of price
  hybrid       the fixed ten plus top10

Rule fixed before the first run. A group passes only if ALL hold:
  1 higher average R per trade AND higher total R / max drawdown than the fixed ten in both periods
  2 the average-R difference in the later period is significant (weeks resampled, Holm-corrected over six groups)
  3 rule 1 still holds when coins outside the fixed ten cost 0.20% a round trip instead of 0.09% (wider spreads)

Added after the first run, as a check and not a candidate: "steady10", the ten coins with the highest volume over the
last 90 days, re-picked daily. The fixed ten were chosen knowing which coins survived; steady10 could not know.

Usage: adaptive_universe_study.py fetch | run
"""
import json
import sys
import urllib.request
import warnings
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import fresh_window_test as f  # noqa: E402

START, END = "2022-08-01", "2026-12-25"
PERIODS = {"2022-09 to 2024-05": ("2022-09-05", "2024-06-01"), "2024-06 to 2026-12": ("2024-06-01", END)}
BASES = ("https://data-api.binance.vision",)
PEGGED = {"EUR", "GBP", "AUD", "TRY", "PAXG", "XAUT", "DAI", "U", "KGST", "AEUR", "EURI", "UST", "USTC", "WBTC", "WBETH", "BNSOL"}
# Binance stock tokens all end in B. These are the coins that do too; any other name ending in B is left out.
COINS_IN_B = {"AMB", "ARB", "BB", "BNB", "CKB", "DGB", "MOB", "PHB", "SHIB", "TRB", "VIB", "YB"}
OTHER_COST = 0.0020


def pool():
    info = json.load(urllib.request.urlopen(BASES[0] + "/api/v3/exchangeInfo", timeout=30))["symbols"]
    names = {s["symbol"] for s in info if s["quoteAsset"] == "USDT" and s["symbol"].isascii()}
    base = {n[:-4] for n in names}

    def ok(n):
        b = n[:-4]
        stock = b.endswith("B") and b not in COINS_IN_B
        lever = b.endswith(("UP", "DOWN", "BULL", "BEAR")) and (b.removesuffix("UP").removesuffix("DOWN")
                                                                .removesuffix("BULL").removesuffix("BEAR") in base)
        return not (b in PEGGED or "USD" in b or stock or lever)
    return sorted(n for n in names if ok(n))


def load(sym):
    return f.BinanceClient(bases=BASES).klines_range(sym, "1h", START, END)


def fetch_one(sym):
    try:
        return sym, len(load(sym))
    except Exception as e:  # noqa: BLE001 — reported by the caller
        return sym, repr(e)[:70]


def work(sym):
    """Every signal's would-be trade, plus hourly dollar volume and ATR share."""
    warnings.filterwarnings("ignore")
    try:
        raw = load(sym)
        if len(raw) < 1000:
            return sym, None, None
        df = f.build_levels(raw).reset_index(drop=True)
        sig = f.confluence_position(df, min_pct=f.MIN_PCT, trend_align=True).fillna(0).to_numpy()
    except Exception:  # noqa: BLE001 — counted by the caller
        return sym, None, None
    hi, lo, cl, atr = (df[c].to_numpy() for c in ("high", "low", "close", "atr"))
    n, ts, out = len(df), pd.to_datetime(df["timestamp"], utc=True), []
    for t in np.flatnonzero(sig):
        sd = f.STOP_ATR * atr[t]
        if t < 800 or t >= n - 1 or not np.isfinite(sd) or sd <= 0:   # 800 EMA needs its history
            continue
        d = 1.0 if sig[t] > 0 else -1.0
        lim = cl[t] - d * f.RETRACE_ATR * atr[t]
        w = slice(t + 1, min(t + f.ENTRY_WINDOW, n - 1) + 1)
        hit = np.flatnonzero(lo[w] <= lim if d > 0 else hi[w] >= lim)
        if not len(hit):
            continue
        e = t + 1 + hit[0]
        stop, end = lim - d * sd, min(e + f.MAX_BARS, n - 1)
        if (lo[e] <= stop) if d > 0 else (hi[e] >= stop):
            r, x = -1.0, e
        else:
            o = f.resolve_bracket(d, lim, stop, lim + d * sd * f.TARGET_R, sd, f.TARGET_R, hi[e + 1:end + 1],
                                  lo[e + 1:end + 1], cl[e + 1:end + 1], force_close_at_end=True)
            r, x = (d * (cl[end] - lim) / sd, end) if o.exit_offset is None else (o.outcome_r, e + 1 + o.exit_offset)
        out.append((sym, ts[t], ts[x], r, lim / sd))
    qv = raw["quote_volume"] if "quote_volume" in raw else raw["volume"] * raw["close"]
    side = pd.DataFrame({"qv": qv.to_numpy("float32"), "atrp": (atr / cl).astype("float32")}, index=ts)
    return sym, pd.DataFrame(out, columns=["sym", "t", "x", "gross", "notional"]), side[~side.index.duplicated()]


def members(qv, atrp):
    rank = qv.rank(axis=1, ascending=False)
    day = qv.rolling(24, min_periods=24).sum()
    liquid = day.rank(axis=1, ascending=False) <= 40
    rel = (qv / qv.rolling(720, min_periods=240).median()).where(liquid).rank(axis=1, ascending=False)
    out = {f"top{k}": rank <= k for k in (10, 20, 40)}
    out["relvol10"], out["volatile10"] = rel <= 10, atrp.where(liquid).rank(axis=1, ascending=False) <= 10
    fixed = pd.DataFrame(False, index=qv.index, columns=qv.columns)
    fixed[list(f.LISTED)] = True
    out["hybrid"] = fixed | out["top10"]
    slow = day[day.index.hour == 0].rolling(90, min_periods=30).mean()
    steady = (slow.rank(axis=1, ascending=False) <= 10).reindex(qv.index, method="ffill").fillna(False).astype(bool)
    return {"fixed ten": fixed, **out, "steady10": steady & qv.notna()}


def take(c, member):
    """Signals from coins allowed at that hour, one open trade per coin."""
    ok = member.stack()
    ok = ok[ok].index
    c = c[pd.MultiIndex.from_frame(c[["t", "sym"]]).isin(ok)].sort_values(["sym", "t"])
    keep, last, free = [], None, None
    for i, r in zip(c.index, c.itertuples(index=False)):
        if r.sym != last:
            last, free = r.sym, None
        if free is None or r.t > free:
            keep.append(i)
            free = r.x
    return c.loc[keep]


def stat(c, cost):
    net = (c.gross - np.where(c.sym.isin(list(f.LISTED)), f.TAKER_FEE_PCT, cost) * c.notional)
    eq = net.groupby(c.x).sum().sort_index().cumsum()
    dd = float((eq.cummax().clip(lower=0) - eq).max())
    return net, len(c), float(net.sum()), float(net.mean()), float(net.sum()) / dd


def main():
    syms = pool()
    if sys.argv[1] == "fetch":
        with ThreadPoolExecutor(16) as ex:
            res = list(ex.map(fetch_one, syms))
        print(len(syms), "coins,", sum(isinstance(n, int) for _, n in res), "loaded;", [r for r in res if not isinstance(r[1], int)][:8])
        return
    with ProcessPoolExecutor(4) as ex:
        res = [r for r in ex.map(work, syms, chunksize=4)]
    good = [r for r in res if r[1] is not None]
    print(f"{len(syms)} coins in the pool, {len(good)} with enough history")
    c = pd.concat([r[1] for r in good], ignore_index=True)
    qv, atrp = (pd.concat({s: x[k] for s, _, x in good}, axis=1) for k in ("qv", "atrp"))
    mem = members(qv, atrp)
    lo_p, better, robust = {}, {k: [] for k in mem}, {k: [] for k in mem}
    for name, (a, b) in PERIODS.items():
        part = c[(c.t >= pd.Timestamp(a, tz="UTC")) & (c.t < pd.Timestamp(b, tz="UTC"))]
        base = None
        print(f"\n{name}\n{'group':12}{'trades':>8}{'coins':>7}{'total R':>9}{'avg R':>9}{'R/maxDD':>9}{'avg R, wider spreads':>22}")
        for k, m in mem.items():
            tk = take(part, m)
            net, n, tot, avg, ratio = stat(tk, f.TAKER_FEE_PCT)
            _, _, _, avg2, ratio2 = stat(tk, OTHER_COST)
            ours = tk.sym.isin(list(f.LISTED))
            wk = tk.t.dt.tz_localize(None).dt.to_period("W")
            g = net.groupby(wk).agg(["sum", "size"])
            print(f"{k:12}{n:8}{tk.sym.nunique():7}{tot:+9.0f}{avg:+9.4f}{ratio:9.2f}{avg2:+22.4f}"
                  f"   | our ten {net[ours].mean():+.4f}, others {net[~ours].mean():+.4f}")
            if base is None:
                base = (g, avg, ratio)
                continue
            if k != "steady10":
                better[k].append(avg > base[1] and ratio > base[2])
                robust[k].append(avg2 > base[1] and ratio2 > base[2])
            j = base[0].join(g, how="outer", lsuffix="0", rsuffix="1").fillna(0).to_numpy()
            s = j[np.random.default_rng(0).integers(0, len(j), (4000, len(j)))].sum(1)
            diff = s[:, 2] / s[:, 3] - s[:, 0] / s[:, 1]
            if k != "steady10":
                lo_p[k] = float((diff <= 0).mean())
            print(f"{'':12}   avg R minus fixed ten {avg - base[1]:+.4f}, 95% {np.percentile(diff, 2.5):+.4f} to {np.percentile(diff, 97.5):+.4f}")
    order, alive = sorted(lo_p, key=lo_p.get), True
    print()
    for i, k in enumerate(order):
        alive = alive and lo_p[k] <= 0.025 / (len(order) - i)
        ok = all(better[k]) and alive and all(robust[k])
        print(f"{k:12} better in both {better[k]}, significant {alive} (p {lo_p[k]:.4f}), with wider spreads {robust[k]} -> {'PASS' if ok else 'FAIL'}")


if __name__ == "__main__":
    main()
