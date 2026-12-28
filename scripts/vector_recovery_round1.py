#!/usr/bin/env python3
"""Vector Recovery Lab, Round 1 (V01-V05), as preregistered in docs/VECTOR_RECOVERY_RESEARCH_PLAN.md. Read-only."""
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from kudbee_quant.ingest.binance import BinanceClient  # noqa: E402
from kudbee_quant.signals.pvsra import pvsra_vector_candles  # noqa: E402
from kudbee_quant.signals.vector_recovery import MIN_BODY_ATR, VECTOR_KINDS, first_reach, milestone_price  # noqa: E402

LISTED = {"BTCUSDT": "2019-01-01", "ETHUSDT": "2019-01-01", "BNBUSDT": "2019-01-01", "ADAUSDT": "2019-01-01",
          "XRPUSDT": "2019-01-01", "LINKUSDT": "2019-02-01", "DOGEUSDT": "2019-08-01", "SOLUSDT": "2020-09-01",
          "AVAXUSDT": "2020-10-01", "DOTUSDT": "2020-09-01"}
TIMEFRAMES = {"1h": 1, "4h": 4, "1d": 24}
PERIODS = {"dev 2019-22": ("2019-01-01", "2023-01-01"), "val 2023-24": ("2023-01-01", "2025-01-01"),
           "oos 2025-26": ("2025-01-01", "2026-12-25")}
HORIZON, FEE, BOOT = 48, 0.0009, 4000
LEVELS = (25, 50, 75, 100)


def candles(sym, hours):
    raw = BinanceClient(bases=("https://data-api.binance.vision",)).klines_range(sym, "1h", LISTED[sym], "2026-12-25")
    raw = raw.assign(timestamp=pd.to_datetime(raw.timestamp, utc=True))
    if hours == 1:
        return raw.reset_index(drop=True)
    g = raw.groupby(raw.timestamp.dt.floor(f"{hours}h"))
    out = g.agg({"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"})
    return out[g.size() == hours].reset_index()          # complete candles only


def one(job):
    """One row per candle with a real body: what happened to each level of its body afterwards."""
    sym, tf = job
    warnings.filterwarnings("ignore")
    df = pvsra_vector_candles(candles(sym, TIMEFRAMES[tf]))
    o, h, lo, c = (df[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    atr = pd.concat([df.high - df.low, (df.high - df.close.shift()).abs(), (df.low - df.close.shift()).abs()],
                    axis=1).max(axis=1).rolling(14).mean().to_numpy()
    n = len(df)
    t = np.flatnonzero((np.abs(c - o) >= MIN_BODY_ATR * atr) & (np.abs(c - o) > 0) & (atr > 0))
    t = t[t >= 14]
    t = t[t + 2 * HORIZON + 1 < n]                      # every row can be followed to the end of both waits
    d = np.where(c[t] > o[t], 1, -1)
    a = atr[t]
    out = {"sym": sym, "tf": tf, "t": df.timestamp.to_numpy()[t], "d": d, "vector": df.vector.isin(VECTOR_KINDS).to_numpy()[t],
           "kind": df.vector.to_numpy()[t], "body": np.abs(c[t] - o[t]) / a, "vol": a / c[t]}
    at = {p: first_reach(h, lo, milestone_price(o[t], c[t], p / 100), d, t + 1, HORIZON) for p in LEVELS}
    for p in LEVELS:
        hit = at[p] >= 0
        out[f"reach{p}"] = hit
        out[f"bars{p}"] = np.where(hit, at[p] - t, np.nan)
        if p < 100:      # V05: from the candle that first reached p, is the next level reached within another wait?
            nxt = first_reach(h, lo, milestone_price(o[t], c[t], (p + 25) / 100), d, np.where(hit, at[p], -1), HORIZON + 1)
            out[f"next{p}"] = np.where(hit, (nxt >= 0).astype(float), np.nan)
        # V01-V04: limit at p in the vector's direction, stop and target 1 ATR
        level = milestone_price(o[t], c[t], p / 100)
        j = at[p]
        r = np.full(len(t), np.nan)
        mfe, mae = r.copy(), r.copy()
        for i in np.flatnonzero(hit):
            e, k, L, A = j[i], d[i], level[i], a[i]
            good = (h if k > 0 else lo)[e + 1:e + 1 + HORIZON]
            bad = (lo if k > 0 else h)[e:e + 1 + HORIZON]
            up = k * (good - L) >= A
            down = k * (L - bad) >= A                    # includes the fill candle
            first_down = int(np.argmax(down)) if down.any() else HORIZON + 1
            first_up = int(np.argmax(up)) + 1 if up.any() else HORIZON + 2
            if first_down <= HORIZON and first_down <= first_up:
                r[i], end = -1.0, first_down
            elif up.any():
                r[i], end = 1.0, first_up
            else:
                r[i], end = k * (c[e + HORIZON] - L) / A, HORIZON
            mfe[i] = 1.0 if r[i] == 1.0 else min(1.0, float((k * (good[:max(end - 1, 0)] - L)).max(initial=0.0)) / A)
            mae[i] = min(0.0, float((k * (bad[:end + 1] - L)).min(initial=0.0)) / A)
        out[f"gross{p}"], out[f"mfe{p}"], out[f"mae{p}"] = r, mfe, mae
        out[f"cost{p}"] = level / a                       # fee in R = fee * price / ATR
    return pd.DataFrame(out)


def matched(d, col):
    """Each vector row's value minus the average of ordinary candles in its cell."""
    have = d[d[col].notna()]
    control = have[~have.vector].groupby("cell")[col].agg(["mean", "size"])
    v = have[have.vector].join(control, on="cell")
    v = v[v["size"] >= 5]
    return v.assign(diff=v[col].astype(float) - v["mean"])


def interval(v, rng):
    """Mean difference, 95% interval and one-sided p for "not above zero", resampling whole weeks."""
    w = v.groupby("week")["diff"].agg(["sum", "size"]).to_numpy()
    if len(w) < 20:
        return np.nan, np.nan, np.nan, 1.0
    i = rng.integers(0, len(w), (BOOT, len(w)))
    boot = w[i, 0].sum(1) / w[i, 1].sum(1)
    return float(v["diff"].mean()), *np.percentile(boot, [2.5, 97.5]), float((1 + (boot <= 0).sum()) / (BOOT + 1))


def holm(p):
    order, out, worst = np.argsort(p), np.zeros(len(p)), 0.0
    for rank, i in enumerate(order):
        worst = max(worst, min(1.0, (len(p) - rank) * p[i]))
        out[i] = worst
    return out


def period(d, a, b):
    return d[(d.t >= pd.Timestamp(a, tz="UTC")) & (d.t < pd.Timestamp(b, tz="UTC"))]


def judge(d, tests, floor):
    """tests: (label, timeframe, column). Returns one row per test with its verdict."""
    rng, rows = np.random.default_rng(7), []
    for label, tf, col, fee_col in tests:
        x = d[d.tf == tf]
        if fee_col:
            x = x.assign(**{col: x[col] - FEE * x[fee_col]})
        v = matched(x, col)
        mean, low, high, p = interval(v, rng)
        row = {"test": label, "tf": tf, "n": len(v), "weeks": v.week.nunique(), "vector": v[col].mean(),
               "control": v["mean"].mean(), "diff": mean, "lo": low, "hi": high, "p": p}
        for name, (a, b) in PERIODS.items():
            q = period(v, a, b)
            m = interval(q, rng)
            row[name], row[name + " lo"], row[name + " net"] = m[0], m[1], q[col].mean()
        rows.append(row)
    out = pd.DataFrame(rows)
    out["p_holm"] = holm(out.p.to_numpy())
    good = (out[list(PERIODS)] > 0).all(axis=1) & (out.p_holm < 0.05) & (out["oos 2025-26 lo"] > 0)
    if tests[0][3]:
        good &= out["oos 2025-26 net"] > 0
    out["verdict"] = np.where(good, "CANDIDATE", np.where(out.hi < floor, "REJECTED", "INCONCLUSIVE"))
    return out


def main():
    jobs = [(s, tf) for tf in TIMEFRAMES for s in LISTED]
    with ProcessPoolExecutor(5) as ex:
        d = pd.concat(ex.map(one, jobs), ignore_index=True)
    d["t"] = pd.to_datetime(d.t, utc=True)
    d["week"] = d.t.dt.tz_localize(None).dt.to_period("W").astype(str)
    cut = lambda x, q: x.groupby([d.sym, d.tf]).transform(lambda s: pd.qcut(s, q, labels=False, duplicates="drop"))  # noqa: E731
    d["cell"] = (d.sym + d.tf + d.d.astype(str) + "|" + cut(d.body, 5).astype(str) + "|" + cut(d.vol, 3).astype(str)
                 + "|" + d.t.dt.tz_localize(None).dt.to_period("Q").astype(str))
    print(f"{int(d.vector.sum())} vector candles, {int((~d.vector).sum())} ordinary candles with a body")
    size = d[~d.vector].groupby("cell").size()
    print("share of vectors with at least 5 ordinary candles in their cell (the rest cannot be compared): "
          + ", ".join(f"{tf} {d[(d.tf == tf) & d.vector].cell.map(size).ge(5).mean():.0%}" for tf in TIMEFRAMES) + "\n")

    print("Share of bodies reaching each level within 48 candles, and median candles to get there")
    for tf in TIMEFRAMES:
        for flag, name in ((True, "vector"), (False, "ordinary (unmatched)")):
            x = d[(d.tf == tf) & (d.vector == flag)]
            print(f"  {tf} {name:22}" + "".join(f"  {p}%: {x[f'reach{p}'].mean():6.1%} ({x[f'bars{p}'].median():.0f})" for p in LEVELS))

    pct = lambda s: f"{s:+.2%}" if pd.notna(s) else "n/a"  # noqa: E731
    v05 = judge(d, [(f"{p}->{p + 25}", tf, f"next{p}", None) for tf in TIMEFRAMES for p in (25, 50, 75)], 0.02)
    print("\nV05 progression: chance of the next level, vector against matched ordinary candles")
    print(f"  {'step':8}{'tf':4}{'n':>8}{'vector':>8}{'control':>9}{'diff':>8}{'95% interval':>20}{'Holm p':>8}  dev / val / oos         verdict")
    for r in v05.to_dict("records"):
        print(f"  {r['test']:8}{r['tf']:4}{r['n']:8}{r['vector']:8.1%}{r['control']:9.1%}{pct(r['diff']):>8}"
              f"{pct(r['lo']) + ' to ' + pct(r['hi']):>20}{r['p_holm']:8.3f}  "
              f"{' / '.join(pct(r[k]) for k in PERIODS):24}{r['verdict']}")

    names = {25: "V01 25%", 50: "V02 50%", 75: "V03 75%", 100: "V04 100%"}
    v14 = judge(d, [(names[p], tf, f"gross{p}", f"cost{p}") for tf in TIMEFRAMES for p in LEVELS], 0.05)
    print("\nV01-V04 rejection, 1 ATR stop and target, net of 0.09% (R per trade)")
    print(f"  {'test':9}{'tf':4}{'trades':>8}{'net':>8}{'control':>9}{'diff':>8}{'95% interval':>18}{'Holm p':>8}  oos net   verdict")
    for r in v14.to_dict("records"):
        print(f"  {r['test']:9}{r['tf']:4}{r['n']:8}{r['vector']:+8.3f}{r['control']:+9.3f}{r['diff']:+8.3f}"
              f"{r['lo']:+9.3f} to {r['hi']:+.3f}{r['p_holm']:8.3f}  {r['oos 2025-26 net']:+.3f}   {r['verdict']}")

    print("\nDetail for vector trades (all periods): win rate, profit factor, max drawdown R, mean MFE and MAE in ATR,")
    print("net R at 0% / 0.09% / 0.20% fee")
    for tf in TIMEFRAMES:
        for p in LEVELS:
            x = d[(d.tf == tf) & d.vector & d[f"gross{p}"].notna()].sort_values("t")
            net = x[f"gross{p}"] - FEE * x[f"cost{p}"]
            eq = net.cumsum()
            costs = " / ".join(f"{(x[f'gross{p}'] - f * x[f'cost{p}']).mean():+.3f}" for f in (0, FEE, 0.002))
            print(f"  {tf} {p:3}%  win {(net > 0).mean():5.1%}  PF {net[net > 0].sum() / -net[net < 0].sum():4.2f}"
                  f"  maxDD {(eq.cummax().clip(lower=0) - eq).max():7.0f}  MFE {x[f'mfe{p}'].mean():.2f}  MAE {x[f'mae{p}'].mean():.2f}  {costs}")

    print("\nBy colour, 50->75 and 75->100 against control (descriptive, not tested)")
    for tf in TIMEFRAMES:
        for kind in VECTOR_KINDS:
            x = d[(d.tf == tf) & ((~d.vector) | (d.kind == kind))]
            print(f"  {tf} {kind:12}" + "".join(f"  {p}->{p + 25}: {matched(x, f'next{p}')['diff'].mean():+.2%}" for p in (50, 75)))


if __name__ == "__main__":
    main()
