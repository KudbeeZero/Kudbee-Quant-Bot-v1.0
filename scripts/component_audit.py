#!/usr/bin/env python3
"""Strategy component audit (A01-A15), as preregistered in docs/research/component_audit_prereg.md.

Usage: component_audit.py DIR   (DIR holds the 1h and 5m files written by vector_lab_data.py)
Read-only research: it imports the live votes and order rules and changes nothing.
"""
import json
import re
import sys
import warnings
import zlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from kudbee_quant.backtest.live_rules import DEADLINE_BARS, FILL_BARS, entries_allowed, run_order  # noqa: E402
from kudbee_quant.confluence.stack import factor_votes  # noqa: E402
from kudbee_quant.intelligence.event_calendar import is_friday_close_window, is_monday_open_window  # noqa: E402
from kudbee_quant.levels import build_levels  # noqa: E402
from scripts.vector_recovery_round1 import LISTED  # noqa: E402

OUT = ROOT / "docs/research/component_audit"
WINDOW = 599                       # closed candles the live scan sees (600 fetched, the forming one dropped)
STOP_ATR, TARGET_R, RETRACE = 1.5, 3.0, 0.25
FEES = {"net": 0.0009, "stress": 0.0014, "severe": 0.0025}
PERIODS = {"dev": (2019, 2022), "val": (2023, 2024), "later": (2025, 2026)}
VOTES = ["v_emastack", "v_emafast", "v_cloud", "v_vwap", "v_dopen", "v_pivot", "v_pd", "v_sweep", "v_vector", "v_fvg"]
DELAYS = (0, 5, 15, 30, 55)        # minutes after the candle close
BOOT, MIN_TRADES = 10000, 500
HOUR = np.int64(3600 * 10**9)


def window_ema(close: pd.Series, span: int = 800, window: int = WINDOW) -> np.ndarray:
    """The EMA (adjust=False) computed over only the latest ``window`` closes, for every candle."""
    full = close.ewm(span=span, adjust=False).mean()
    keep = (1 - 2 / (span + 1)) ** (window - 1)
    out = (full - keep * (full.shift(window - 1) - close.shift(window - 1))).to_numpy().copy()
    out[:window - 1] = full.to_numpy()[:window - 1]
    return out


def gap_states(low, high, window: int = WINDOW):
    """For each candle and side: the state of the latest earlier 3-candle gap, judged on the candles between.

    Returns (bull_zone_touched, bear_zone_touched, bull_state, bear_state); state 0 fresh, 1 partly used,
    2 traded through, -1 no gap in view.
    """
    n = len(low)
    touched = np.zeros((2, n), bool)
    state = np.full((2, n), -1)
    for side in (0, 1):                               # 0 bull, 1 bear
        at, bottom, top, extreme = -1, 0.0, 0.0, 0.0
        for t in range(n):
            if at >= 0 and t - at <= window - 3:
                if side == 0:
                    state[side, t] = 0 if extreme > top else (1 if extreme > bottom else 2)
                else:
                    state[side, t] = 0 if extreme < bottom else (1 if extreme < top else 2)
                touched[side, t] = low[t] <= top and high[t] >= bottom
            if at >= 0 and at < t:                    # this candle counts for later ones
                extreme = min(extreme, low[t]) if side == 0 else max(extreme, high[t])
            if t >= 2 and (low[t] > high[t - 2] if side == 0 else high[t] < low[t - 2]):
                at = t
                bottom, top = (high[t - 2], low[t]) if side == 0 else (high[t], low[t - 2])
                extreme = np.inf if side == 0 else -np.inf
    return touched[0], touched[1], state[0], state[1]


def trailing_rank(x: pd.Series) -> np.ndarray:
    return x.rolling(2001, min_periods=2001).rank(pct=True).to_numpy()


def signals(df: pd.DataFrame) -> dict:
    """Votes, filters and descriptive features per closed candle, as the live scan would see them."""
    df = df.reset_index(drop=True)
    levels = build_levels(df)
    ema = window_ema(df.close)
    levels["ema_800"] = ema
    votes = factor_votes(levels)[VOTES].to_numpy().astype(np.int8)
    bull, bear, s_bull, s_bear = gap_states(df.low.to_numpy(), df.high.to_numpy())

    def gap_vote(allowed):
        return np.where(bull & np.isin(s_bull, allowed), 1,
                        np.where(bear & np.isin(s_bear, allowed), -1, 0)).astype(np.int8)

    ts = pd.to_datetime(df.timestamp, utc=True)
    closes = (ts + pd.Timedelta("1h")).dt
    path = df.close.diff().abs().rolling(72).sum()
    return {
        "votes": votes, "fvg_fresh": gap_vote([0]), "fvg_partial": gap_vote([1]), "fvg_unfilled": gap_vote([0, 1]),
        "trend": np.sign(df.close.to_numpy() - ema), "atr": levels.atr.to_numpy(),
        "friday": np.array([not is_friday_close_window(now=x) for x in closes.to_pydatetime()]),
        "monday": np.array([not is_monday_open_window(now=x) for x in closes.to_pydatetime()]),
        "efficiency": trailing_rank((df.close.diff(72).abs() / path)),
        "volatility": trailing_rank(levels.atr / df.close),
        "hour": closes.hour.to_numpy(), "time": ts.to_numpy().astype("datetime64[ns]").astype(np.int64),
        "year": ts.dt.year.to_numpy(),
    }


def variants() -> dict:
    """name -> (votes kept, gap column or None, threshold, filters applied)."""
    every = ("trend", "friday", "monday")
    out = {"A01 baseline": (VOTES, None, 5, every)}
    removed = [("A02 no", "v_fvg"), ("A06 no", "v_vector")] + [("A07 no", v) for v in VOTES[:8]]
    for prefix, vote in removed:
        kept = [v for v in VOTES if v != vote]
        out[f"{prefix} {vote} (5 of 9)"] = (kept, None, 5, every)
        out[f"{prefix} {vote} (4 of 9)"] = (kept, None, 4, every)
    out["A03 fresh gaps only"] = (VOTES, "fvg_fresh", 5, every)
    out["A04 partly used gaps only"] = (VOTES, "fvg_partial", 5, every)
    out["A05 no fully used gaps"] = (VOTES, "fvg_unfilled", 5, every)
    for f in every:
        out[f"A08 no {f} filter"] = (VOTES, None, 5, tuple(x for x in every if x != f))
    return out


def signal_of(s: dict, spec) -> np.ndarray:
    kept, gap, threshold, filters = spec
    v = s["votes"][:, [VOTES.index(k) for k in kept]].astype(int)
    if gap:
        v = v.copy()
        v[:, kept.index("v_fvg")] = s[gap]
    net = v.sum(axis=1)
    out = np.where(np.abs(net) >= threshold, np.sign(net), 0)
    if "trend" in filters:
        out = np.where(out == s["trend"], out, 0)
    for f in ("friday", "monday"):
        if f in filters:
            out = np.where(s[f], out, 0)
    out[~(s["atr"] > 0)] = 0
    out[:WINDOW] = 0
    return out


def walk(sig: np.ndarray, order) -> list:
    """One order per coin: (signal candle, direction, filled, gross R, exit hour index, cost per unit fee)."""
    rows, busy = [], -1
    for t in np.flatnonzero(sig):
        if t <= busy:
            continue
        res = order(int(t), float(sig[t]))
        if res is None:
            continue
        filled, gross, busy, per_fee = res
        rows.append((int(t), int(sig[t]), filled, gross, busy, per_fee))
    return rows


def hourly_orders(df, s):
    high, low, close = df.high.to_numpy(), df.low.to_numpy(), df.close.to_numpy()
    n, cache = len(df), {}

    def order(t, d):
        if t + DEADLINE_BARS >= n:                    # cannot be finished inside the data
            return None
        if (t, d) not in cache:
            dist = STOP_ATR * s["atr"][t]
            limit = close[t] - d * RETRACE * s["atr"][t]
            filled, gross, done = run_order(high, low, close, t, d, limit, dist, TARGET_R)
            cache[t, d] = filled, gross, done, limit / dist
        return cache[t, d]
    return order


def five_minute_orders(df, s, m5, delay: int, at_market: bool = False):
    """The same order placed ``delay`` minutes after the close, filled and closed on 5-minute candles.

    ``at_market`` (added after the first results): an order whose price is already passed when it goes
    live fills at the market, as a real limit order would, not at the limit. Stop and target stay put.
    """
    close = df.close.to_numpy()
    start = pd.to_datetime(m5.timestamp, utc=True).to_numpy().astype("datetime64[ns]").astype(np.int64)
    high, low, last = m5.high.to_numpy(), m5.low.to_numpy(), m5.close.to_numpy()
    opens = m5.open.to_numpy()
    step, n = np.int64(300 * 10**9), len(df)

    def order(t, d):
        if t + DEADLINE_BARS + 1 >= n:
            return None
        dist = STOP_ATR * s["atr"][t]
        limit = close[t] - d * RETRACE * s["atr"][t]
        created = s["time"][t] + HOUR + np.int64(delay * 60 * 10**9)
        a = np.searchsorted(start, created, side="left")
        b = np.searchsorted(start, created + FILL_BARS * HOUR - step, side="right")
        hit = np.flatnonzero(low[a:b] <= limit if d > 0 else high[a:b] >= limit)
        if not len(hit):
            return False, 0.0, t + FILL_BARS, limit / dist
        e = a + hit[0]
        price = opens[e]
        better = d * (limit - price) if at_market and e == a and d * (limit - price) > 0 else 0.0
        stop, target = limit - d * dist, limit + d * dist * TARGET_R
        z = np.searchsorted(start, created + DEADLINE_BARS * HOUR - step, side="right")
        if better and d * (price - stop) <= 0:        # already through the stop: out at once
            return True, 0.0, t, limit / dist
        hs = low[e:z] <= stop if d > 0 else high[e:z] >= stop
        ht = high[e:z] >= target if d > 0 else low[e:z] <= target
        ht[:1] = False                                # a target in the fill candle may predate the fill
        first_s = np.argmax(hs) if hs.any() else len(hs)
        first_t = np.argmax(ht) if ht.any() else len(ht)
        if first_s < len(hs) and first_s <= first_t:
            k, gross = e + first_s, -1.0
        elif first_t < len(ht):
            k, gross = e + first_t, TARGET_R
        else:
            k = max(z - 1, e)
            gross = d * (last[k] - limit) / dist
        done = int(np.searchsorted(s["time"], start[k], side="right")) - 1
        return True, float(gross + better / dist), done, limit / dist
    return order


def check_live(job):
    """How often the vectorised signals differ from the real pipeline run on the live window."""
    folder, sym, picks = job
    df = pd.read_pickle(Path(folder) / f"{sym}_1h.pkl").reset_index(drop=True)
    s, bad = signals(df), []
    for t in picks:
        t = int(WINDOW + t % (len(df) - WINDOW))
        levels = build_levels(df.iloc[t - WINDOW + 1:t + 1].reset_index(drop=True))
        live = factor_votes(levels).iloc[-1][VOTES].to_numpy().astype(int)
        side = np.sign(levels.close.iloc[-1] - levels.ema_800.iloc[-1])
        diff = [v for v, a, b in zip(VOTES, live, s["votes"][t]) if a != b]
        if side != s["trend"][t]:
            diff.append("trend")
        if not np.isclose(levels.atr.iloc[-1], s["atr"][t], rtol=1e-6):
            diff.append("atr")
        bad += diff
    return len(picks), bad


def coin(job):
    """Everything for one coin: the trade rows of every variant, plus vote moments for A09."""
    folder, sym = job
    warnings.filterwarnings("ignore")
    df = pd.read_pickle(Path(folder) / f"{sym}_1h.pkl").reset_index(drop=True)
    m5 = pd.read_pickle(Path(folder) / f"{sym}_5m.pkl").reset_index(drop=True)
    s = signals(df)

    def table(rows, name):
        t = np.array([r[0] for r in rows])
        out = pd.DataFrame(rows, columns=["t", "d", "filled", "gross", "done", "per_fee"]).assign(variant=name, sym=sym)
        out["time"], out["year"] = s["time"][t], s["year"][t]
        out["end"] = s["time"][np.minimum(out.done.to_numpy(), len(df) - 1)]
        for key in ("efficiency", "volatility", "hour"):
            out[key] = s[key][t]
        return out

    order = hourly_orders(df, s)
    tables = [table(walk(signal_of(s, spec), order), name) for name, spec in variants().items()]
    base = signal_of(s, variants()["A01 baseline"])
    for delay in DELAYS:
        tables.append(table(walk(base, five_minute_orders(df, s, m5, delay)), f"5m delay {delay}"))
        tables.append(table(walk(base, five_minute_orders(df, s, m5, delay, at_market=True)),
                            f"market fill delay {delay}"))
    v = s["votes"][WINDOW:].astype(float)
    both = np.abs(v).T @ np.abs(v)                    # candles where both votes are non-zero
    return pd.concat(tables, ignore_index=True), (len(v), v.sum(axis=0), v.T @ v, both)


def weekly(t: pd.DataFrame, fee: float):
    f = t[t.filled]
    r = f.gross - fee * f.per_fee
    g = r.groupby((f.time // (24 * HOUR) + 3) // 7).agg(["sum", "size"])      # Monday weeks
    return g


def compare(a: pd.DataFrame, b: pd.DataFrame, rng) -> tuple:
    """mean net R of a minus b, with a week-block bootstrap interval and two-sided p."""
    x, y = weekly(a, FEES["net"]), weekly(b, FEES["net"])
    weeks = x.index.union(y.index)
    x, y = x.reindex(weeks, fill_value=0).to_numpy(float), y.reindex(weeks, fill_value=0).to_numpy(float)
    diff = x[:, 0].sum() / x[:, 1].sum() - y[:, 0].sum() / y[:, 1].sum()
    boot = np.empty(BOOT)
    with np.errstate(invalid="ignore", divide="ignore"):
        for k in range(0, BOOT, 1000):
            i = rng.integers(0, len(weeks), (1000, len(weeks)))
            boot[k:k + 1000] = x[i, 0].sum(1) / x[i, 1].sum(1) - y[i, 0].sum(1) / y[i, 1].sum(1)
    boot = boot[np.isfinite(boot)]
    p = min(1.0, 2 * (1 + min((boot <= 0).sum(), (boot >= 0).sum())) / (len(boot) + 1))
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return float(diff), float(lo), float(hi), float(p)


def metrics(t: pd.DataFrame, weeks: float) -> dict:
    f = t[t.filled].sort_values(["end", "sym"], kind="mergesort")
    out = {"orders": len(t), "filled": len(f), "orders_per_week": len(t) / weeks, "trades_per_week": len(f) / weeks}
    for name, fee in FEES.items():
        out[name] = float((f.gross - fee * f.per_fee).mean())
    r = (f.gross - FEES["net"] * f.per_fee).to_numpy()
    eq = r.cumsum()
    out["total_r_per_week"] = float(r.sum() / weeks)
    out["profit_factor"] = float(r[r > 0].sum() / -r[r < 0].sum())
    out["max_drawdown_r"] = float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max())
    run = worst = 0
    for x in r:
        run = run + 1 if x < 0 else 0
        worst = max(worst, run)
    out["max_losses"] = worst
    for name, (lo, hi) in PERIODS.items():
        q = f[(f.year >= lo) & (f.year <= hi)]
        out[name] = float((q.gross - FEES["net"] * q.per_fee).mean())
    return out


def seeded(name: str):
    """Each test draws from its own stream, so adding rows never moves another row's interval."""
    return np.random.default_rng(zlib.crc32(name.encode()))


def interval(t: pd.DataFrame, rng) -> tuple:
    """95% week-block bootstrap interval for one variant's net R per trade."""
    g = weekly(t, FEES["net"]).to_numpy(float)
    i = rng.integers(0, len(g), (BOOT, len(g)))
    return tuple(float(x) for x in np.percentile(g[i, 0].sum(1) / g[i, 1].sum(1), [2.5, 97.5]))


def per_group(t: pd.DataFrame, by: str, fee: float) -> pd.Series:
    f = t[t.filled]
    return (f.gross - fee * f.per_fee).groupby(f[by]).mean()


def holm(p: np.ndarray) -> np.ndarray:
    order, out, worst = np.argsort(p, kind="stable"), np.ones(len(p)), 0.0
    for rank, i in enumerate(order):
        worst = max(worst, min(1.0, (len(p) - rank) * p[i]))
        out[i] = worst
    return out


def exposure(base: pd.DataFrame):
    """Orders already open in the same direction when each baseline order is created (A15)."""
    b = base.sort_values(["time", "sym"], kind="mergesort").reset_index(drop=True)
    live_to = b.end + HOUR
    same, everything = np.zeros(len(b), int), np.zeros(len(b), int)
    open_ = []
    for i, (when, d, until) in enumerate(zip(b.time, b.d, live_to)):
        open_ = [x for x in open_ if x[0] > when]
        same[i], everything[i] = sum(1 for x in open_ if x[1] == d), len(open_)
        open_.append((until, d))
    b["same_open"], b["all_open"] = same, everything
    f = b[b.filled].reset_index(drop=True)
    r = (f.gross - FEES["net"] * f.per_fee).to_numpy()
    start, stop, d = f.time.to_numpy(), (f.end + HOUR).to_numpy(), f.d.to_numpy()
    xs, ys = [], []
    for i in range(len(f)):
        j = i + 1
        while j < len(f) and start[j] < stop[i]:
            if d[j] == d[i]:
                xs += [r[i], r[j]]
                ys += [r[j], r[i]]
            j += 1
    rho = float(np.corrcoef(xs, ys)[0, 1])
    return b, {"mean_open": float(all_mean(everything)), "max_open": int(everything.max() + 1),
               "max_same_direction": int(same.max() + 1),
               "share_with_3_same_open": float((same >= 3).mean()),
               "correlation_of_overlapping_same_direction_results": rho, "overlapping_pairs": len(xs) // 2,
               "independent_bets_in_10_same_direction": float(10 / (1 + 9 * max(rho, 0)))}


def all_mean(x):
    return np.mean(x) + 1                            # including the order itself


def classify(row, coins_needed=7) -> str:
    def passes(sign):
        return (all(sign * row[f"d_{p}"] > 0 for p in PERIODS) and row["p_holm"] < 0.05 and sign * row["d_stress"] > 0
                and (row["coins_up"] if sign > 0 else row["coins"] - row["coins_up"]) >= coins_needed
                and (row["years_up"] if sign > 0 else row["years"] - row["years_up"]) >= 0.75 * row["years"]
                and sign * row.get("d_normalised", sign) >= 0)
    if min(row["filled"], row["base_filled"]) < MIN_TRADES:
        return "INCONCLUSIVE"
    if passes(1):
        return "REMOVE CANDIDATE"
    if passes(-1):
        return "KEEP"
    small = row["lo"] > -0.02 and row["hi"] < 0.02 and row.get("max_corr", 0) >= 0.6
    if row["orders_changed"] < 0.05 or small:
        return "REDUNDANT"
    return "INCONCLUSIVE"


def main(folder):
    jobs = [(folder, s) for s in LISTED]
    rng = np.random.default_rng(7)
    with ProcessPoolExecutor(4) as ex:
        checks = list(ex.map(check_live, [(folder, s, rng.integers(0, 10**9, 200).tolist()) for s in LISTED]))
        done = list(ex.map(coin, jobs))
    checked = sum(c[0] for c in checks)
    bad = pd.Series([x for c in checks for x in c[1]], dtype=str).value_counts().to_dict()
    print(f"checked {checked} coin-hours against the live pipeline; differences: {bad}")
    if sum(bad.values()) > 0.001 * checked:
        raise SystemExit("the fast signals do not match the live scan: results not accepted")
    trades = pd.concat([d[0] for d in done], ignore_index=True)
    n = sum(d[1][0] for d in done)
    mean = sum(d[1][1] for d in done) / n
    cov = sum(d[1][2] for d in done) / n - np.outer(mean, mean)
    corr = cov / np.sqrt(np.outer(np.diag(cov), np.diag(cov)))
    eig = np.linalg.eigvalsh(corr)
    agree = (1 + sum(d[1][2] for d in done) / sum(d[1][3] for d in done)) / 2

    by = {k: g for k, g in trades.groupby("variant", sort=False)}
    base = by["A01 baseline"]
    weeks = (base.time.max() - base.time.min()) / (7 * 24 * HOUR)
    table = {name: metrics(by[name], weeks) for name in by}
    for name in by:
        table[name]["net_lo"], table[name]["net_hi"] = interval(by[name], seeded(name))

    def stability(a, b):
        coins = (per_group(a, "sym", FEES["net"]) - per_group(b, "sym", FEES["net"])).dropna()
        years = (per_group(a, "year", FEES["net"]) - per_group(b, "year", FEES["net"])).dropna()
        return {"coins_up": int((coins > 0).sum()), "coins": len(coins), "years_up": int((years > 0).sum()),
                "years": len(years)}

    def test_row(name, a, b):
        diff, lo, hi, p = compare(a, b, seeded(name))
        ma, mb = metrics(a, weeks), metrics(b, weeks)
        return {"test": name, "filled": ma["filled"], "base_filled": mb["filled"], "variant_net": ma["net"],
                "base_net": mb["net"], "diff": diff, "lo": lo, "hi": hi, "p": p, "d_stress": ma["stress"] - mb["stress"],
                **{f"d_{k}": ma[k] - mb[k] for k in PERIODS}, **stability(a, b)}

    keys = ["sym", "t", "d"]
    base_keys = base[keys + ["filled", "gross", "per_fee"]]
    rows, changes = [], []
    for name in variants():
        if name == "A01 baseline":
            continue
        row = test_row(name, by[name], base)
        merged = base_keys.merge(by[name][keys + ["filled", "gross", "per_fee"]], on=keys, how="outer",
                                 suffixes=("_base", ""), indicator=True)
        dropped, added = merged[merged._merge == "left_only"], merged[merged._merge == "right_only"]
        row["orders_changed"] = (len(dropped) + len(added)) / len(base)
        mean_net = lambda f, s: float((f[f"gross{s}"] - FEES["net"] * f[f"per_fee{s}"])[f[f"filled{s}"] == True].mean())  # noqa: E712,E731
        changes.append({"test": name, "dropped": len(dropped), "dropped_net": mean_net(dropped, "_base"),
                        "added": len(added), "added_net": mean_net(added, "")})
        rows.append(row)

    segments = {
        "A10 longs minus shorts": (base[base.d > 0], base[base.d < 0]),
        "A11 trending minus ranging": (base[base.efficiency > 2 / 3], base[base.efficiency <= 1 / 3]),
        "A12 high minus low volatility": (base[base.volatility > 2 / 3], base[base.volatility <= 1 / 3]),
    }
    sessions = {"London": (7, 12), "overlap": (12, 15), "New York": (15, 20), "Asia": (20, 7)}
    for name, (a, b) in sessions.items():
        inside = base.hour.between(a, b - 1) if a < b else (base.hour >= a) | (base.hour < b)
        segments[f"A13 {name} minus rest"] = (base[inside], base[~inside])
    for delay in DELAYS:
        if delay != 5:
            segments[f"A14 delay {delay} min minus 5 min"] = (by[f"5m delay {delay}"], by["5m delay 5"])
    exp_rows, exp_facts = exposure(base)
    segments["A15 3+ same direction open minus fewer"] = (exp_rows[exp_rows.same_open >= 3],
                                                          exp_rows[exp_rows.same_open < 3])
    rows += [test_row(name, a, b) for name, (a, b) in segments.items()]
    sides = pd.DataFrame([{"test": name, "side": side, **metrics(t, weeks)}
                          for name, pair in segments.items() for side, t in zip(("first", "other"), pair)])
    res = pd.DataFrame(rows)
    res["p_holm"] = holm(res.p.to_numpy())

    max_corr = {v: float(np.abs(np.delete(corr[i], i)).max()) for i, v in enumerate(VOTES)}
    verdicts = {}
    for i, row in res.iterrows():
        name = row.test
        if name.startswith(("A02", "A06", "A07")) and name.endswith("(5 of 9)"):
            vote = name.split()[2]
            other = res.loc[res.test == name.replace("(5 of 9)", "(4 of 9)")].iloc[0]
            verdicts[vote] = res.loc[i, "verdict"] = classify(
                {**row, "d_normalised": other["diff"], "max_corr": max_corr[vote]})
        elif name.startswith("A08"):
            verdicts[name.split()[2] + " filter"] = res.loc[i, "verdict"] = classify(row.to_dict())
        elif name.startswith(("A03", "A04", "A05")):
            label = classify(row.to_dict())
            res.loc[i, "verdict"] = {"REMOVE CANDIDATE": "better", "KEEP": "worse"}.get(label, "inconclusive")
    res["verdict"] = res.verdict.fillna("")
    later = pd.DataFrame([test_row(f"delay {d} min minus 5 min, passed orders fill at market",
                                   by[f"market fill delay {d}"], by["market fill delay 5"])
                          for d in DELAYS if d != 5])

    actual = [pd.Timestamp(x["created_at"]) for x in json.loads((ROOT / "data/journal.json").read_text())
              if re.fullmatch(r"confluence_r_\d+pct_tf", x.get("setup", "")) and x.get("pending_limit")
              and x.get("timeframe") == "1h" and x["created_at"] >= "2026-12-01"]
    delays = np.array([(t - t.floor("h")).total_seconds() / 60 for t in actual])

    OUT.mkdir(parents=True, exist_ok=True)
    res.to_csv(OUT / "tests.csv", index=False, float_format="%.5g")
    later.to_csv(OUT / "added_later_delay.csv", index=False, float_format="%.5g")
    sides.to_csv(OUT / "segments.csv", index=False, float_format="%.5g")
    pd.DataFrame(table).T.rename_axis("variant").to_csv(OUT / "variants.csv", float_format="%.5g")
    pd.DataFrame(changes).to_csv(OUT / "orders_changed.csv", index=False, float_format="%.5g")
    groups = [per_group(by[v], g, FEES["net"]).rename("net").rename_axis("group").reset_index()
              .assign(variant=v, by=g) for v in variants() for g in ("sym", "year", "d")]
    pd.concat(groups)[["variant", "by", "group", "net"]].to_csv(OUT / "breakdowns.csv", index=False, float_format="%.4g")
    pd.DataFrame(corr, VOTES, VOTES).to_csv(OUT / "vote_correlation.csv", float_format="%.3f")
    pd.DataFrame(agree, VOTES, VOTES).to_csv(OUT / "vote_agreement.csv", float_format="%.3f")
    (OUT / "facts.json").write_text(json.dumps({
        "live_check": {"coin_hours": checked, "differences": bad},
        "votes_active_share": {v: float(cov[i, i] + mean[i] ** 2) for i, v in enumerate(VOTES)},
        "effective_independent_votes": float(eig.sum() ** 2 / (eig ** 2).sum()),
        "exposure": exp_facts, "verdicts": verdicts, "weeks": float(weeks),
        "actual_delay_minutes": {"orders": len(delays), **{f"p{q}": float(np.percentile(delays, q))
                                                           for q in (10, 50, 90)}} if len(delays) else {},
    }, indent=1))
    print(res[["test", "filled", "variant_net", "diff", "lo", "hi", "p_holm", "verdict"]].round(4).to_string(index=False))
    print(json.dumps(verdicts))
    print(later[["test", "variant_net", "base_net", "diff", "lo", "hi", "p"]].round(4).to_string(index=False))


if __name__ == "__main__":
    main(sys.argv[1])
