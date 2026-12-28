#!/usr/bin/env python3
"""Vector Recovery Lab round 2, exactly as preregistered in docs/research/vector_recovery_round2_prereg.md.

Usage: vector_lab_data.py DIR, then vector_recovery_round2.py DIR. Read-only research; nothing trades from it.
"""
import json
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from kudbee_quant.signals import vector_events as ve  # noqa: E402
from kudbee_quant.signals.pvsra import pvsra_vector_candles  # noqa: E402
from kudbee_quant.signals.vector_recovery import MIN_BODY_ATR, VECTOR_KINDS, milestone_price  # noqa: E402
from scripts.vector_recovery_round1 import LISTED  # noqa: E402

TFS = ("5m", "15m", "1h", "4h", "1d")
BASE = {"5m": ("5m", 1), "15m": ("5m", 3), "1h": ("1h", 1), "4h": ("1h", 4), "1d": ("1h", 24)}
HIGHER = {"5m": "1h", "15m": "4h", "1h": "1d", "4h": "1d"}
MINUTES = {"5m": 5, "15m": 15, "1h": 60, "4h": 240, "1d": 1440}
FEES = {"net": 0.0009, "stress": 0.0014, "severe": 0.0025}
PERIODS = {"dev": (2019, 2022), "val": (2023, 2024), "oos": (2025, 2026)}
BOOT, MIN_CASES, MIN_WEEKS, MIN_COVER = 20000, 200, 52, 0.70
OUT = ROOT / "docs/research/vector_lab"


def candles(folder, sym, tf):
    source, size = BASE[tf]
    raw = pd.read_pickle(Path(folder) / f"{sym}_{source}.pkl")
    if size == 1:
        return raw.reset_index(drop=True)
    step = pd.Timedelta(minutes=MINUTES[tf])
    g = raw.groupby(raw.timestamp.dt.floor(step))
    out = g.agg({"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"})
    return out[g.size() == size].reset_index()          # complete candles only


class Market:
    """One coin and timeframe: candles, matching cells and the vector and placebo zone sets."""

    def __init__(self, folder, sym, tf):
        df = pvsra_vector_candles(candles(folder, sym, tf))
        self.b = b = ve.Bars(df.open, df.high, df.low, df.close)
        prev = df.close.shift()
        atr = pd.concat([df.high - df.low, (df.high - prev).abs(), (df.low - prev).abs()], axis=1).max(axis=1)
        self.atr = atr.rolling(14).mean().to_numpy()
        ts = pd.to_datetime(df.timestamp, utc=True)
        self.open_ns = ts.to_numpy().astype("datetime64[ns]").astype(np.int64)
        self.close_ns = self.open_ns + MINUTES[tf] * 60 * 10**9
        self.year = ts.dt.year.to_numpy()
        self.week = ((self.open_ns // (86400 * 10**9) + 3) // 7).astype(np.int32)      # Monday weeks
        self.ema = df.close.ewm(span=200, adjust=False, min_periods=200).mean().to_numpy()
        volat = pd.Series(self.atr / b.c)
        self.vol_rank = volat.rolling(501, min_periods=501).rank(pct=True).to_numpy()
        self.rel = (df.volume / df.avg_volume).to_numpy()
        body = np.abs(b.c - b.o)
        t = np.flatnonzero((body >= MIN_BODY_ATR * self.atr) & (body > 0) & (self.atr > 0))
        t = t[t >= 14]
        side = np.where(b.c[t] > b.o[t], 1, -1)
        coarse_bins, vol_bins = (3 if tf == "1d" else 5), 3
        bodyq = pd.qcut(body[t] / self.atr[t], coarse_bins, labels=False, duplicates="drop")
        volq = pd.qcut((self.atr / b.c)[t], vol_bins, labels=False, duplicates="drop")
        month = ts.dt.month.to_numpy()[t]
        sub = {"4h": (month - 1) // 6, "1d": np.zeros(len(t), int)}.get(tf, (month - 1) // 3)
        fine = self.year[t] * 1000 + (side > 0) * 500 + bodyq * 50 + volq * 10 + sub
        coarse = self.year[t] * 100 + (side > 0) * 50 + bodyq
        self.cell = np.full(b.n, -1, np.int64)
        self.coarse = np.full(b.n, -1, np.int64)
        self.cell[t], self.coarse[t] = fine, coarse
        is_vec = df.vector.isin(VECTOR_KINDS).to_numpy()[t]
        need = pd.Series(fine[is_vec]).value_counts()
        ordinary = pd.Series(t[~is_vec]).groupby(fine[~is_vec]).apply(np.array)
        sets = [t[is_vec]]
        for seed in (1, 2, 3):
            rng = np.random.default_rng(seed)
            picks = [rng.choice(ordinary[c], min(k, len(ordinary[c])), replace=False)
                     for c, k in need.sort_index().items() if c in ordinary.index]
            sets.append(np.sort(np.concatenate(picks)) if picks else np.array([], int))
        self.sets = [Zones(self, x) for x in sets]


class Zones:
    def __init__(self, m, t):
        b = m.b
        self.t, self.o, self.c = t, b.o[t], b.c[t]
        self.d = np.where(self.c > self.o, 1, -1)
        self.lo, self.hi = np.minimum(self.o, self.c), np.maximum(self.o, self.c)
        self.atr = m.atr[t]
        self.level = {p: milestone_price(self.o, self.c, p / 100) for p in (25, 50, 75, 100)}
        self.at = {p: ve.reach(b, self.level[p], self.d, t + 1, ve.WAIT) for p in (25, 50, 75, 100)}
        self.full_long = ve.reach(b, self.level[100], self.d, t + 1, ve.LONG)
        self.rel = m.rel[t]
        with np.errstate(invalid="ignore"):
            self.trend = np.where(np.isnan(m.ema[t]), 0, np.where(self.d * (b.c[t] - m.ema[t]) > 0, 1, -1))
            self.vol = np.where(np.isnan(m.vol_rank[t]), 9, np.where(m.vol_rank[t] > 2 / 3, 1,
                                np.where(m.vol_rank[t] <= 1 / 3, -1, 0)))


def cases(m, z, rows, value, decision, exit_bar, price, atr=None):
    """A table of the cases selected by ``rows``, dropping those without a result."""
    rows = rows & ~np.isnan(value) & (decision >= 0)
    atr = z.atr if atr is None else atr
    j = np.clip(decision, 0, m.b.n - 1)[rows]
    return pd.DataFrame({"v": value[rows], "cell": m.cell[z.t[rows]], "coarse": m.coarse[z.t[rows]], "d": z.d[rows],
                         "trend": z.trend[rows], "vol": z.vol[rows], "week": m.week[j], "year": m.year[j],
                         "cost": price[rows] / atr[rows], "entry": decision[rows], "exit": exit_bar[rows]})


def limit_trade(m, z, p, at=None):
    at = z.at[p] if at is None else at
    r, out = ve.trade(m.b, at, z.level[p], z.d, z.atr, limit=True)
    return r, at, out, z.level[p]


def aligned(m, z, high, hz):
    """V13: a same-direction higher-timeframe zone, closed before the decision candle opened, not fully
    recovered by then, at most 480 of its candles old, overlapping this body."""
    out = np.zeros(len(z.t), bool)
    decision = z.at[50]
    full = np.where(hz.full_long >= 0, high.close_ns[np.clip(hz.full_long, 0, high.b.n - 1)], np.iinfo(np.int64).max)
    for side in (1, -1):
        have = np.flatnonzero(hz.d == side)
        rows = np.flatnonzero((z.d == side) & (decision >= 0))
        if not len(have) or not len(rows):
            continue
        when = m.open_ns[decision[rows]]
        last = np.searchsorted(high.close_ns[hz.t[have]], when, side="right") - 1
        newest = np.searchsorted(high.close_ns, when, side="right") - 1
        for back in range(ve.LONG):
            k = last - back
            ok = k >= 0
            if not ok.any():
                break
            r, x = rows[ok], have[k[ok]]
            out[r] |= ((newest[ok] - hz.t[x] <= ve.LONG) & (full[x] > when[ok])
                       & (hz.lo[x] <= z.hi[r]) & (hz.hi[x] >= z.lo[r]))
    return out


def experiments(m, z, gaps, high=None, hz=None):
    """test id -> cases, for one zone set."""
    b, t, d = m.b, z.t, z.d
    every = np.ones(len(t), bool)
    out = {}
    half = limit_trade(m, z, 50)
    take = lambda rows: cases(m, z, rows, *half)  # noqa: E731
    out["V06 stacked"] = take(ve.stacked(t, d, z.lo, z.hi, z.atr, z.full_long))
    for p in (25, 50, 75, 100):
        at = ve.failed_recovery(b, z.o, z.c, d, z.at[p], p)
        r, bar, ex, price = ve.market(b, at, d, z.atr)
        out[f"V07 failed {p}%"] = cases(m, z, every, r, bar, ex, price)
    j50 = z.at[50]
    nxt = ve.reach(b, z.level[75], d, np.where(j50 >= 0, j50 + 1, -1), ve.WAIT)
    value = np.where((j50 >= 0) & (j50 + ve.WAIT < b.n), (nxt >= 0).astype(float), np.nan)
    fresh75 = z.at[75] != j50
    for name, rows in (("fast", j50 - t == 1), ("slow", j50 - t > 6), ("accelerating", j50 - z.at[25] < z.at[25] - t)):
        out[f"V08 {name}"] = cases(m, z, rows & fresh75, value, j50, np.where(nxt >= 0, nxt, j50 + ve.WAIT), z.level[50])
    j25 = ve.reach(b, z.level[25], d, t + 1, ve.LONG)
    quarter = limit_trade(m, z, 25, j25)
    age = j25 - t
    for name, lo_, hi_ in (("1-6", 1, 6), ("7-48", 7, 48), ("49-480", 49, 480)):
        out[f"V09 age {name}"] = cases(m, z, (age >= lo_) & (age <= hi_), *quarter)
    out["V10 bullish"], out["V10 bearish"] = take(d > 0), take(d < 0)
    for name, at, side in (("V11 continuation", ve.continuation(b, z.c, d, j50), d),
                           ("V12 reversal", ve.reversal(b, z.o, d, z.atr, z.at[100]), -d),
                           ("V16 sweep", ve.sweep(b, d, j50), d)):
        r, bar, ex, price = ve.market(b, at, side, z.atr)
        out[name] = cases(m, z, every, r, bar, ex, price)
    if hz is not None:
        out["V13 aligned"] = take(aligned(m, z, high, hz))
    out["V14a fresh FVG"] = take(ve.fresh_gap_overlap(b.n, gaps, j50, d, z.lo, z.hi))
    out["V17 with trend"], out["V17 against trend"] = take(z.trend == 1), take(z.trend == -1)
    out["V17 high volatility"], out["V17 low volatility"] = take(z.vol == 1), take(z.vol == -1)
    out["all 50%"] = take(every)
    out["_volume high"], out["_volume low"] = take(z.rel >= 3), take((z.rel >= 1.5) & (z.rel < 2))
    return out


def used_gaps(m, gaps):
    """V14b: first touch of a gap (v=fresh) and the first return after a full trade-through (used)."""
    i, d, bottom, top, through = gaps
    b = m.b
    keep = (i >= 14) & (m.atr[i] > 0)
    i, d, bottom, top, through = (x[keep] for x in (i, d, bottom, top, through))
    near = np.where(d > 0, top, bottom)
    first = ve.reach(b, near, d, i + 1, ve.LONG)
    after = np.where(through >= 0, through, -1)
    back = ve.confirm(b, after, ve.LONG, lambda r, k: d[r] * (b.c[k] - near[r]) > 0, stop=i + ve.LONG + 1)
    again = ve.reach(b, near, d, np.where(back >= 0, back + 1, -1), ve.LONG)
    again = np.where(again - i <= ve.LONG, again, -1)
    month = pd.to_datetime(m.open_ns[i]).month.to_numpy()
    cell = m.year[i] * 100 + (d > 0) * 10 + (month - 1) // 3
    out = []
    for at in (first, again):
        r, ex = ve.trade(b, at, near, d, m.atr[i], limit=True)
        rows = (at >= 0) & ~np.isnan(r)
        j = np.clip(at, 0, b.n - 1)[rows]
        out.append(pd.DataFrame({"v": r[rows], "cell": cell[rows], "coarse": cell[rows], "d": d[rows], "trend": 0,
                                 "vol": 9, "week": m.week[j], "year": m.year[j], "cost": near[rows] / m.atr[i][rows],
                                 "entry": at[rows], "exit": ex[rows]}))
    return out


def matched(v, ctrl):
    """Each case with the mean control of its cell (the coarser cell if the fine one has fewer than 5)."""
    ctrl_v = ctrl.v.astype(float)
    value = pd.Series(np.nan, index=v.index)
    for key in ("cell", "coarse"):
        g = ctrl_v.groupby(ctrl[key]).agg(["mean", "size"])
        g = g.loc[g["size"] >= 5, "mean"]
        value = value.fillna(v[key].map(g))
    return value


def one_at_a_time(v, m):
    """Trades in order with one open per coin; returns entry time and net result."""
    keep, free = [], -1
    v = v.sort_values("entry")
    for i, (a, z) in enumerate(zip(v.entry.to_numpy(), v.exit.to_numpy())):
        if a >= free:
            keep.append(i)
            free = z + 1
    x = v.iloc[keep]
    return pd.DataFrame({"when": m.open_ns[x.entry.to_numpy()], "r": x.v - FEES["net"] * x.cost})


def work(job):
    folder, sym, tf = job
    warnings.filterwarnings("ignore")
    m = Market(folder, sym, tf)
    gaps = ve.gaps(m.b, m.atr)
    high = Market(folder, sym, HIGHER[tf]) if tf in HIGHER else None
    per_set = [experiments(m, z, gaps, high, high.sets[s] if high else None) for s, z in enumerate(m.sets)]
    vec = per_set[0]
    pooled = {k: pd.concat([x[k] for x in per_set[1:]], ignore_index=True) for k in vec}
    pairs = {k: (vec[k], pooled[k]) for k in vec if not k.startswith(("_", "all"))}
    pairs["V15 volume 3x"] = (vec["_volume high"], pooled["all 50%"])
    pairs["V15 volume 3x against 1.5-2x"] = (vec["_volume high"], vec["_volume low"])
    pairs["V14b fresh against used gap"] = tuple(used_gaps(m, gaps))
    sums, seq = [], []
    for test, (v, ctrl) in pairs.items():
        v = v.reset_index(drop=True)
        base = matched(v, ctrl) if len(ctrl) else pd.Series(np.nan, index=v.index)
        v = v.assign(ctrl=base, n=base.notna().astype(int), cases=1)
        v["diff"] = (v.v - v.ctrl).fillna(0.0)
        v["value"] = v.v.where(v.n == 1, 0.0)
        for name, fee in FEES.items():
            v[name] = (v.v - fee * v.cost).where(v.n == 1, 0.0)
        v["ctrl"] = v.ctrl.fillna(0.0)
        g = v.groupby(["year", "week", "d", "trend", "vol"])[["cases", "n", "diff", "value", "ctrl", *FEES]].sum()
        sums.append(g.reset_index().assign(test=test, tf=tf, sym=sym))
        if not test.startswith("V08"):
            seq.append(one_at_a_time(v, m).assign(test=test, tf=tf, sym=sym))
    return pd.concat(sums, ignore_index=True), pd.concat(seq, ignore_index=True)


def interval(g, rng):
    """Mean difference, 95% interval and one-sided p, resampling whole weeks."""
    w = g.groupby("week")[["diff", "n"]].sum()
    w = w[w.n > 0].to_numpy(float)
    if len(w) < 2:
        return np.nan, np.nan, np.nan, 1.0, len(w)
    boot = np.empty(BOOT)
    for a in range(0, BOOT, 2000):
        i = rng.integers(0, len(w), (2000, len(w)))
        boot[a:a + 2000] = w[i, 0].sum(1) / w[i, 1].sum(1)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return w[:, 0].sum() / w[:, 1].sum(), lo, hi, (1 + (boot <= 0).sum()) / (BOOT + 1), len(w)


def drawdown(s):
    r = s.sort_values("when").r.to_numpy()
    if not len(r):
        return 0, 0.0, 0
    eq = r.cumsum()
    run = worst = 0
    for x in r:
        run = run + 1 if x < 0 else 0
        worst = max(worst, run)
    return len(r), float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max()), worst


def labels(test):
    """(what the case is, what it is compared with, what the two value columns measure). No commas."""
    vec, plain = "vector candle cases", "matched ordinary candles"
    if test.startswith("V08"):
        return vec, plain, "probability of reaching 75%"
    if test == "V14b fresh against used gap":
        return "first touch of a fresh gap", "return to a used gap", "gross R"
    if test == "V15 volume 3x":
        return "vectors with 3x volume or more", "all matched ordinary candles", "gross R"
    if test == "V15 volume 3x against 1.5-2x":
        return "vectors with 3x volume or more", "vectors with 1.5x to 2x volume", "gross R"
    return vec, plain, "gross R"


def summarise(sums, seq):
    rng = np.random.default_rng(11)
    rows = []
    for (test, tf), g in sums.groupby(["test", "tf"], sort=True):
        diff, lo, hi, p, weeks = interval(g, rng)
        tot = g[["cases", "n", "diff", "value", "ctrl", *FEES]].sum()
        n = int(tot.n)
        row = {"test": test, "tf": tf, **dict(zip(("case", "compared_with", "measure"), labels(test))), "n": n, "weeks": weeks, "coverage": n / tot.cases if tot.cases else 0.0,
               "vector": tot.value / n if n else np.nan, "control": tot.ctrl / n if n else np.nan,
               "diff": diff, "lo": lo, "hi": hi, "p": p}
        for name in FEES:
            row[name] = tot[name] / n if n else np.nan
        for name, (a, b) in PERIODS.items():
            q = g[(g.year >= a) & (g.year <= b)]
            d_, l_, *_ = interval(q, rng)
            k = q.n.sum()
            row[name], row[name + "_lo"] = d_, l_
            row[name + "_stress"] = q.stress.sum() / k if k else np.nan
        y = g.groupby("year")[["diff", "n"]].sum()
        y = y[y.n >= 30]
        row["years_up"], row["years"] = int((y["diff"] > 0).sum()), len(y)
        s = seq[(seq.test == test) & (seq.tf == tf)]
        parts = [drawdown(x) for _, x in s.groupby("sym")]
        row["dd_trades"] = sum(x[0] for x in parts)
        row["max_dd"], row["max_losses"] = max((x[1] for x in parts), default=0.0), max((x[2] for x in parts), default=0)
        rows.append(row)
    out = pd.DataFrame(rows)
    order, adj, worst = np.argsort(out.p.to_numpy(), kind="stable"), np.ones(len(out)), 0.0
    for rank, i in enumerate(order):
        worst = max(worst, min(1.0, (len(out) - rank) * out.p.iloc[i]))
        adj[i] = worst
    out["p_holm"] = adj
    out.loc[out.test.str.startswith("V08"), [*FEES, *(f"{p}_stress" for p in PERIODS), "dd_trades", "max_dd",
                                            "max_losses"]] = np.nan      # a probability, not a trade
    informative = out.test.str.startswith(("V08", "V14b"))
    enough = (out.n >= MIN_CASES) & (out.weeks >= MIN_WEEKS) & (out.coverage >= MIN_COVER)
    good = (enough & (out[list(PERIODS)] > 0).all(axis=1) & (out.p_holm < 0.05) & (out.oos_lo > 0)
            & (out.years_up >= 0.75 * out.years) & (out.years > 0) & (informative | (out.oos_stress > 0)))
    floor = np.where(out.test.str.startswith("V08"), 0.02, 0.05)
    out["verdict"] = np.select([good & informative, good, enough & (out.hi < floor), ~enough],
                               ["INFORMATIVE", "CANDIDATE", "REJECTED", "INCONCLUSIVE (sample)"], "INCONCLUSIVE")
    return out


def breakdowns(sums):
    labels = {"sym": None, "d": {1: "bullish", -1: "bearish"}, "trend": {1: "with trend", -1: "against trend"},
              "vol": {1: "high volatility", 0: "mid volatility", -1: "low volatility"}}
    out = []
    for dim, names in labels.items():
        g = sums.groupby(["test", "tf", dim])[["n", "diff", "value", "ctrl", "net"]].sum().reset_index()
        if names:
            g = g[g[dim].isin(names)].assign(**{dim: lambda x, names=names: x[dim].map(names)})
        g = g[g.n > 0]
        out.append(pd.DataFrame({"test": g.test, "tf": g.tf, "by": {"sym": "coin", "d": "direction"}.get(dim, "regime"),
                                 "group": g[dim], "n": g.n, "vector": g.value / g.n, "control": g.ctrl / g.n,
                                 "diff": g["diff"] / g.n, "net": np.where(g.test.str.startswith("V08"), np.nan,
                                                                          g.net / g.n)}))
    return pd.concat(out, ignore_index=True).sort_values(["test", "tf", "by", "group"])


def main(folder, tfs=TFS):
    jobs = [(folder, s, tf) for tf in tfs for s in LISTED]
    with ProcessPoolExecutor(4) as ex:
        done = list(ex.map(work, jobs))
    sums = pd.concat([x[0] for x in done], ignore_index=True)
    seq = pd.concat([x[1] for x in done], ignore_index=True)
    res = summarise(sums, seq)
    OUT.mkdir(parents=True, exist_ok=True)
    res.to_csv(OUT / "round2_results.csv", index=False, float_format="%.5g")
    breakdowns(sums).to_csv(OUT / "round2_breakdowns.csv", index=False, float_format="%.4g")
    (OUT / "round2_config.json").write_text(json.dumps(
        {"fees": FEES, "periods": PERIODS, "bootstrap": BOOT, "min_cases": MIN_CASES, "min_weeks": MIN_WEEKS,
         "min_coverage": MIN_COVER, "wait": ve.WAIT, "long": ve.LONG, "placebo_seeds": [1, 2, 3],
         "bootstrap_seed": 11, "tests": int(len(res))}, indent=1))
    print(res.verdict.value_counts().to_string())
    print(f"{len(res)} tests")


if __name__ == "__main__":
    main(sys.argv[1], tuple(sys.argv[2:]) or TFS)
