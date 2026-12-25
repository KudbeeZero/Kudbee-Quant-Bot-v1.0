#!/usr/bin/env python3
"""Discover-then-confirm study of the forward paper journal (read-only, offline).

Asks "which trades should we skip?" without fooling ourselves:
  * population: current-rules era only (1h crypto confluence, created >= 2026-07-01, §75-§77)
  * the same signal logged by both books (core + _cts) counts ONCE
  * outcomes are net of the journal's own fee model
  * every slice uses only facts known when the order is placed (except `fill_wait`,
    known at the fill, which maps to a shorter fill deadline)
  * DISCOVER on Jul-Aug, CONFIRM on Sep onward; bin edges come from DISCOVER only
  * inference resamples whole DAYS, because same-day trades on correlated coins are
    not independent; BH-FDR across every slice tried in DISCOVER

Usage: python scripts/journal_edge_study.py [--split 2026-09-01]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from kudbee_quant.journal.journal import TradeJournal, fee_r_of, net_outcome_r  # noqa: E402
from kudbee_quant.scorecard import book_of  # noqa: E402

ERA, BOOT, MIN_N = "2026-07-01", 4000, 40


def load(since: str = ERA) -> pd.DataFrame:
    rows = []
    for p in TradeJournal().predictions:
        book = book_of(p.setup)
        if (p.timeframe != "1h" or p.created_at < since or p.status not in ("hit", "miss")
                or p.outcome_r is None or book not in ("core", "trend(_cts)")
                or not p.setup.startswith("confluence_r")):
            continue
        rows.append(dict(
            sym=p.symbol, created=pd.Timestamp(p.created_at), resolved=pd.Timestamp(p.resolved_at),
            filled=pd.Timestamp(p.filled_at) if p.filled_at else pd.NaT, book=book,
            side="long" if p.direction > 0 else "short", dirn=p.direction,
            conf=p.setup.split("_")[2], gross=p.outcome_r, net=net_outcome_r(p), fee=fee_r_of(p),
            stop_pct=abs(p.entry - p.stop) / p.entry * 100, entry=p.entry))
    d = pd.DataFrame(rows).sort_values("created")
    d["hour"] = d.created.dt.floor("h")
    both = d.groupby(["sym", "hour", "side"]).book.transform("nunique") > 1
    d["trend_stack"] = np.where(both | (d.book != "core"), "clean_trend", "no_clean_trend")
    d = d.sort_values(["created", "book"]).drop_duplicates(["sym", "hour", "side"]).reset_index(drop=True)
    d["day"] = d.created.dt.strftime("%Y-%m-%d")
    # context known at order time
    grp = d.groupby("hour")
    d["same_side_now"] = d.groupby(["hour", "side"]).sym.transform("nunique")
    d["net_breadth"] = grp.dirn.transform("sum") * d.dirn
    prev, last10, open_same = [], [], []
    for r in d.itertuples():
        done = d[d.resolved < r.created]
        ps = done[done.sym == r.sym]
        prev.append("none" if ps.empty else ("after_win" if ps.sort_values("resolved").net.iloc[-1] > 0 else "after_loss"))
        l10 = done.sort_values("resolved").net.tail(10)
        last10.append(l10.mean() if len(l10) == 10 else np.nan)
        live = d[(d.created < r.created) & (d.resolved > r.created) & (d.side == r.side)]
        open_same.append(len(live))
    d["prev_same_coin"], d["last10"], d["open_same"] = prev, last10, open_same
    d["scan_delay"] = d.created.dt.minute
    d["fill_wait"] = (d.filled - d.created).dt.total_seconds() / 3600
    return d


def slices(d: pd.DataFrame, disc: pd.Series) -> dict[str, pd.Series]:
    def terc(col):
        q = d.loc[disc, col].quantile([1 / 3, 2 / 3]).values
        return pd.cut(d[col], [-np.inf, *q, np.inf], labels=["low", "mid", "high"], duplicates="drop").astype(str)
    h = d.created.dt.hour
    sess = pd.cut(h, [-1, 6, 12, 20, 23], labels=["asia", "london", "ny", "late"]).astype(str)
    return {
        "side": d.side, "coin": d.sym, "confluence": d.conf, "clean_trend": d.trend_stack,
        "stop_width": terc("stop_pct"), "session": sess,
        "weekday": d.created.dt.day_name(),
        "weekend": pd.Series(np.where(d.created.dt.dayofweek >= 5, "weekend", "weekday"), d.index),
        "crowd_same_scan": pd.cut(d.same_side_now, [0, 1, 3, 20], labels=["1", "2-3", "4+"]).astype(str),
        "open_same_side": pd.cut(d.open_same, [-1, 0, 3, 100], labels=["0", "1-3", "4+"]).astype(str),
        "prev_same_coin": d.prev_same_coin,
        "book_form_last10": pd.Series(np.where(d.last10.isna(), "na", np.where(d.last10 > 0, "hot", "cold")), d.index),
        "scan_delay": pd.cut(d.scan_delay, [-1, 15, 35, 60], labels=["0-15m", "16-35m", "36m+"]).astype(str),
        "fill_wait": pd.cut(d.fill_wait, [-99, 1, 4, 99], labels=["<1h", "1-4h", "4h+"]).astype(str),
        "side_x_session": d.side + "_" + sess,
        "side_x_stop": d.side + "_" + terc("stop_pct"),
    }


def day_boot(net: pd.Series, day: pd.Series, mask: pd.Series | None = None, seed: int = 7):
    """Day-clustered bootstrap. No mask: draws of mean(net). Mask: mean(in) - mean(out)."""
    def agg(m):
        return net[m].groupby(day[m]).agg(["sum", "count"]).reindex(days, fill_value=0).values
    days = day.unique()
    idx = np.random.default_rng(seed).integers(0, len(days), (BOOT, len(days)))
    def mean(m):
        a = agg(m)[idx].sum(axis=1)
        return a[:, 0] / np.where(a[:, 1] == 0, np.nan, a[:, 1])
    if mask is None:
        return mean(pd.Series(True, net.index))
    return mean(mask) - mean(~mask)


def ptwo(b):
    b = b[~np.isnan(b)]
    return max(2 * min((b <= 0).mean(), (b >= 0).mean()), 1 / BOOT)


def bh(p: np.ndarray) -> np.ndarray:
    o = np.argsort(p)
    q = np.minimum.accumulate((p[o] * len(p) / np.arange(1, len(p) + 1))[::-1])[::-1]
    out = np.empty_like(q)
    out[o] = np.minimum(q, 1)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default="2026-09-01")
    a = ap.parse_args()
    d = load()
    disc = d.day < a.split
    print(f"unique trades {len(d)} | days {d.day.nunique()} | discover {disc.sum()} | confirm {(~disc).sum()}")
    for name, m in [("all", disc | ~disc), ("discover", disc), ("confirm", ~disc)]:
        x, b = d[m], day_boot(d.net[m], d.day[m])
        lo, hi = np.nanpercentile(b, [2.5, 97.5])
        print(f"{name:9} n={len(x):4} gross {x.gross.mean():+.3f} fee {x.fee.mean():.3f} net {x.net.mean():+.3f} "
              f"CI[{lo:+.3f},{hi:+.3f}] win {100*(x.net>0).mean():.0f}% full-stop {100*(x.gross<=-1).mean():.0f}% 3R {100*(x.gross>=3).mean():.0f}%")
    print("\nmonthly net R/trade:", d.groupby(d.day.str[:7]).net.agg(["count", "mean", "sum"]).round(3).to_dict("index"))
    rows = []
    for dim, lab in slices(d, disc).items():
        for v in sorted(lab.unique()):
            if v in ("nan", "na", "none"):
                continue
            m = lab == v
            nd, nc = (m & disc).sum(), (m & ~disc).sum()
            if nd < MIN_N or (~m & disc).sum() < MIN_N:
                continue
            bd = day_boot(d.net[disc], d.day[disc], m[disc])
            rows.append(dict(
                slice=f"{dim}={v}", n_d=nd, net_d=d.net[m & disc].mean(), diff_d=d.net[m & disc].mean() - d.net[~m & disc].mean(), p_d=ptwo(bd),
                n_c=nc, net_c=d.net[m & ~disc].mean(), diff_c=d.net[m & ~disc].mean() - d.net[~m & ~disc].mean(),
                p_c=ptwo(day_boot(d.net[~disc], d.day[~disc], m[~disc])) if nc >= 15 else np.nan))
    t = pd.DataFrame(rows)
    t["q_d"] = bh(t.p_d.values)
    t["same_sign"] = np.sign(t.diff_d) == np.sign(t.diff_c)
    pd.set_option("display.width", 200)
    print(f"\n{len(t)} slices tried; sorted by discovery p-value")
    print(t.sort_values("p_d").round(3).to_string(index=False))
    print(f"\nsign agreement discover->confirm: {t.same_sign.mean():.0%} (50% = pure noise); "
          f"corr of effects {t.diff_d.corr(t.diff_c):+.2f}")
    print(f"survive FDR 10% in discovery: {(t.q_d < .10).sum()}")

    structural(d, disc)


def curve(x: pd.DataFrame) -> str:
    """Total net R, worst peak-to-trough (by resolve time) and their ratio."""
    c = x.sort_values("resolved").net.cumsum()
    dd = (c - c.cummax().clip(lower=0)).min()
    return f"n={len(x):4} net/trade {x.net.mean():+.3f} total {c.iloc[-1]:+7.1f}R maxDD {dd:7.1f}R"


def capped(x: pd.DataFrame, cap: int) -> pd.DataFrame:
    """Replay the book refusing a new trade while `cap` same-side trades are open."""
    keep, live = [], []
    for r in x.sort_values("created").itertuples():
        live = [q for q in live if q[0] > r.created]
        if sum(q[1] == r.side for q in live) < cap:
            keep.append(r.Index)
            live.append((r.resolved, r.side))
    return x.loc[keep]


def structural(d: pd.DataFrame, disc: pd.Series) -> None:
    print("\n--- only the 50% confluence bucket vs 60%+ ---")
    lo = d.conf == "50pct"
    for name, m in [("discover", disc), ("confirm", ~disc), ("all", disc | ~disc),
                    ("after 12-02", d.day >= "2026-12-02")]:
        b = day_boot(d.net[m], d.day[m], lo[m])
        only = day_boot(d.net[m & lo], d.day[m & lo])
        l1, h1 = np.nanpercentile(only, [2.5, 97.5])
        print(f"{name:12} 50%: n={(m & lo).sum()} {d.net[m & lo].mean():+.3f} CI[{l1:+.3f},{h1:+.3f}]  "
              f"60%+: n={(m & ~lo).sum()} {d.net[m & ~lo].mean():+.3f}  diff p={ptwo(b):.3f}")
    print("\n--- cap on simultaneous same-direction trades ---")
    for name, m in [("discover", disc), ("confirm", ~disc)]:
        print(f"{name:9} no cap  {curve(d[m])}")
        for c in (2, 3, 5):
            print(f"{name:9} cap {c}   {curve(capped(d[m], c))}")
    se = day_boot(d.net, d.day).std()
    print(f"\nPOWER: standard error now {se:.3f}R on {len(d)} trades; seeing a true +0.10R edge "
          f"(80% power) needs ~{len(d) * (se * 2.8 / 0.10) ** 2:,.0f} trades")
    q = d.net.groupby(d.day).sum().sort_values()
    print(f"best 5 days {q.tail(5).sum():+.0f}R, worst 5 days {q.head(5).sum():+.0f}R, total {q.sum():+.0f}R")


if __name__ == "__main__":
    main()
