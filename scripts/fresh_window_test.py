#!/usr/bin/env python3
"""Test the live-journal leads on price history nobody here has fitted to (read-only).

Windows: 2019-01→2022-05-14 and 2022-09→2024-05, 1h, the ten live majors. Neither the
live journal nor the §41 backtest used them. Live rules, frozen. The five leads were
fixed BEFORE this data was fetched (they had the same sign in both halves of the live
journal, scripts/journal_edge_study.py):
  1 band50 beats 60%+    2 weekend is worse    3 4+ coins same side same hour is worse
  4 London shorts are worse    5 a coin whose last trade lost does better next
Fees = the journal's taker round trip. Inference resamples whole WEEKS across coins.

`net` also counts a stop breached on the FILL candle as the loss it is: the limit sits
between price and the stop, so a bar that reached the stop passed the limit first.
`net_engine` reproduces bracket_backtest, which skips that candle.
"""
from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from kudbee_quant.backtest.bracket import bracket_backtest  # noqa: E402
from kudbee_quant.backtest.resolver import resolve_bracket  # noqa: E402
from kudbee_quant.config.validated_defaults import (  # noqa: E402
    ENTRY_WINDOW, MAX_BARS, MIN_PCT, RETRACE_ATR, STOP_ATR, TAKER_FEE_PCT, TARGET_R)
from kudbee_quant.confluence.stack import confluence_position, confluence_score  # noqa: E402
from kudbee_quant.ingest.binance import BinanceClient  # noqa: E402
from kudbee_quant.levels import build_levels  # noqa: E402

LISTED = {"BTCUSDT": "2019-01-01", "ETHUSDT": "2019-01-01", "BNBUSDT": "2019-01-01",
          "ADAUSDT": "2019-01-01", "XRPUSDT": "2019-01-01", "LINKUSDT": "2019-02-01",
          "DOGEUSDT": "2019-08-01", "SOLUSDT": "2020-09-01", "AVAXUSDT": "2020-10-01",
          "DOTUSDT": "2020-09-01"}
WINDOWS = [("2019-01-01", "2022-05-15"), ("2022-09-01", "2024-06-01")]
BOOT = 4000


def trades(df: pd.DataFrame, sig: pd.Series, pct: pd.Series, fill_bar_stop: bool) -> list[dict]:
    """bracket_backtest's entry/exit walk, keeping each trade's context."""
    hi, lo, cl, atr = (df[c].to_numpy() for c in ("high", "low", "close", "atr"))
    s, p, ts, n = sig.fillna(0).to_numpy(), pct.to_numpy(), df["timestamp"], len(df)
    out, busy = [], -1
    for t in np.flatnonzero(s):
        sd = STOP_ATR * atr[t]
        if t <= busy or t >= n - 1 or not np.isfinite(sd) or sd <= 0:
            continue
        d = 1.0 if s[t] > 0 else -1.0
        lim = cl[t] - d * RETRACE_ATR * atr[t]
        w = slice(t + 1, min(t + ENTRY_WINDOW, n - 1) + 1)
        hit = np.flatnonzero(lo[w] <= lim if d > 0 else hi[w] >= lim)
        if not len(hit):
            continue
        e = t + 1 + hit[0]
        stop, end = lim - d * sd, min(e + MAX_BARS, n - 1)
        dead = (lo[e] <= stop) if d > 0 else (hi[e] >= stop)
        if fill_bar_stop and dead:
            r, x = -1.0, e
        else:
            o = resolve_bracket(d, lim, stop, lim + d * sd * TARGET_R, sd, TARGET_R,
                                hi[e + 1:end + 1], lo[e + 1:end + 1], cl[e + 1:end + 1],
                                force_close_at_end=True)
            r, x = (d * (cl[end] - lim) / sd, end) if o.exit_offset is None else (o.outcome_r, e + 1 + o.exit_offset)
        out.append(dict(t=ts.iloc[t] + pd.Timedelta("1h"), d=d, pct=p[t], gross=r, dead=dead,
                        net=r - TAKER_FEE_PCT * lim / sd))
        busy = x
    return out


def work(job):
    sym, a, b = job
    raw = BinanceClient().klines_range(sym, "1h", max(a, LISTED[sym]), b)
    if raw.attrs.get("source_venues") and any(".us" in str(v) for v in raw.attrs["source_venues"]):
        raise RuntimeError(f"{sym}: cross-venue data")
    df = build_levels(raw).reset_index(drop=True)
    sig = confluence_position(df, min_pct=MIN_PCT, trend_align=True)
    pct = confluence_score(df)["confluence_pct"]
    eng = trades(df, sig, pct, False)
    ref = bracket_backtest(df, sig, fee_pct=TAKER_FEE_PCT, stop_atr=STOP_ATR, target_r=TARGET_R,
                           max_bars=MAX_BARS, limit_retrace_atr=RETRACE_ATR, entry_window=ENTRY_WINDOW).trades
    assert len(ref) == len(eng) and np.allclose(ref, [r["net"] for r in eng]), "walk != engine"
    # look-ahead check: signals on truncated history must equal full-history signals
    bad = tot = 0
    for k in np.linspace(3000, len(df) - 50, 6).astype(int):
        cut = build_levels(raw.iloc[k - 2500:k]).reset_index(drop=True)
        full = build_levels(raw.iloc[k - 2500:k + 48]).reset_index(drop=True)
        c = confluence_position(cut, min_pct=MIN_PCT, trend_align=True).to_numpy()[-24:]
        f = confluence_position(full, min_pct=MIN_PCT, trend_align=True).to_numpy()[:len(cut)][-24:]
        bad, tot = bad + int((np.nan_to_num(c) != np.nan_to_num(f)).sum()), tot + 24
    bands = {k: trades(df, sig.where(m, 0.0), pct, True) for k, m in
             {"only50": pct < 0.6 - 1e-9, "only60+": pct >= 0.6 - 1e-9}.items()}
    return sym, a, len(df), trades(df, sig, pct, True), eng, bands, bad, tot


def boot(x: pd.DataFrame, m: pd.Series | None = None):
    wk = x.t.dt.tz_localize(None).dt.to_period("W")
    ws = wk.unique()
    ix = np.random.default_rng(7).integers(0, len(ws), (BOOT, len(ws)))
    def mean(k):
        a = x.net[k].groupby(wk[k]).agg(["sum", "count"]).reindex(ws, fill_value=0).to_numpy()[ix].sum(1)
        return a[:, 0] / a[:, 1]
    return mean(pd.Series(True, x.index)) if m is None else mean(m) - mean(~m)


def line(name, x):
    lo, hi = np.percentile(boot(x), [2.5, 97.5])
    print(f"{name:22} n={len(x):6} gross {x.gross.mean():+.3f} net {x.net.mean():+.3f} CI[{lo:+.3f},{hi:+.3f}]")


def main():
    jobs = [(s, a, b) for a, b in WINDOWS for s in LISTED]
    with ProcessPoolExecutor(4) as ex:
        res = list(ex.map(work, jobs))
    def frame(i, key=None):
        return pd.concat([pd.DataFrame(r[i][key] if key else r[i]).assign(sym=r[0], win=r[1])
                          for r in res], ignore_index=True)
    print(f"bars {sum(r[2] for r in res):,} | look-ahead mismatches {sum(r[6] for r in res)}/{sum(r[7] for r in res)}")
    x, eng = frame(3), frame(4)
    print(f"stopped on the fill candle: {eng.dead.mean():.1%} of trades")
    line("engine (as published)", eng)
    line("fill-candle fixed", x)
    for y, g in x.groupby(x.t.dt.year):
        line(f"  {y}", g)
    for k in ("only50", "only60+"):
        line(f"traded alone: {k}", frame(5, k))
    x = x.sort_values(["sym", "win", "t"]).reset_index(drop=True)
    prev = x.groupby(["sym", "win"]).net.shift()
    tests = {
        "1 band50 vs 60+": (x, x.pct < 0.6 - 1e-9, +1),
        "2 weekend": (x, x.t.dt.dayofweek >= 5, -1),
        "3 crowd 4+": (x, x.groupby(["t", "d"]).sym.transform("nunique") >= 4, -1),
        "4 London shorts": (x, (x.d < 0) & x.t.dt.hour.between(7, 12), -1),
        "5 after a loss": (x[prev.notna()], (prev[prev.notna()] < 0), +1)}
    print("\nlead                 n_in   net_in  net_out   diff   95% CI            p(right direction)")
    for k, (f, m, sgn) in tests.items():
        b = boot(f, m)
        lo, hi = np.percentile(b, [2.5, 97.5])
        w = [f.net[m & (f.win == a)].mean() - f.net[~m & (f.win == a)].mean() for a, _ in WINDOWS]
        print(f"{k:18} {m.sum():6} {f.net[m].mean():+8.3f} {f.net[~m].mean():+8.3f} {f.net[m].mean()-f.net[~m].mean():+7.3f} "
              f"[{lo:+.3f},{hi:+.3f}]  p={max((b*sgn <= 0).mean(), 1/BOOT):.4f}  per window {w[0]:+.3f}/{w[1]:+.3f}")
    print("Pass = p < 0.01 (0.05 / 5 leads) and the right sign in both windows")


if __name__ == "__main__":
    main()
