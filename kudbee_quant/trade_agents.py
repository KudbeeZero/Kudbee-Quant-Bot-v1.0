"""The agent desk (§115): AI specialists review each new paper trade.

Four specialists (Liquidity, Vector, Structure, Risk) each judge one side of the setup, then
a Reviewer weighs them and says TAKE or SKIP. This is a recorded opinion only: nothing here
can open, block, size or close a trade. Each review is saved before the result is known, so
``score`` can later show whether the Reviewer's calls were worth anything.

Runs on DeepSeek (the owner's key), through its OpenAI-style API.
Off unless DEEPSEEK_API_KEY is set. Spending stops at a monthly dollar cap.
"""
from __future__ import annotations

import json
import os
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path
from threading import Lock
from typing import Literal

import pandas as pd
from pydantic import BaseModel, ValidationError

from .confluence.trace import factor_trace
from .journal import Prediction, TradeJournal, fee_r_of, main_book, net_outcome_r
from .levels import build_levels

PATH = Path("data/agent_reviews.json")
BASE_URL = "https://api.deepseek.com"
MODEL = "deepseek-flash"
USD_PER_MTOK = (0.30, 1.20)         # input, output: peak price, so spending is never undercounted
MAX_TOKENS = 8000                   # includes the model's thinking
RESERVE_USD = 0.06                  # upper estimate for one full review (5 calls)
DEFAULT_CAP_USD = 2.0
MAX_AGE = timedelta(hours=2)        # older trades may already show how they are doing
MAX_PER_RUN = 6
MIN_SCORED = 100                    # closed reviews needed before the score means anything

COMMON = (
    "You review trades for a paper-trading research bot. No real money is involved. Judge only "
    "from the numbers given; if they do not settle it, say so with low confidence. Never invent a "
    "level, event or statistic. Facts about this system: entry is a limit order on a 0.25 ATR "
    "pullback, stop 1.5 ATR, target 3R, exit after 24 hours. About one trade in three wins, and "
    "after fees the system has not shown a proven edge, so a setup that merely follows the rules "
    "is not a reason for high confidence. Write the reason in plain words, 30 words at most, "
    "naming the numbers that decided it. "
)
SPECIALISTS = {
    "liquidity": ("You are the Liquidity specialist. Ask where stops are resting, whether price has "
                  "just swept a level, and whether entry sits at a good price in the day's range.",
                  ("v_sweep", "v_pd", "v_dopen", "v_pivot")),
    "vector": ("You are the Vector (PVSRA) specialist. Ask what the high-volume candles and "
               "imbalances say, and whether an unrecovered vector zone stands between entry and "
               "target. A green vector at the highs is not a buy signal; mirror that for shorts.",
               ("v_vector", "v_fvg")),
    "structure": ("You are the Structure specialist. Ask whether the trend, moving averages and "
                  "recent swing highs and lows support this direction, or price is stretched.",
                  ("v_emastack", "v_emafast", "v_cloud", "v_vwap")),
    "risk": ("You are the Risk specialist. Ignore direction. Ask whether the stop is beyond normal "
             "noise, the target is reachable in 24 hours, fees take too much of the trade, and "
             "other active trades already make the same bet.", ()),
}
REVIEWER = ("You are the Reviewer. Four specialists have reported. Weigh them against the data rather "
            "than counting votes, look for the strongest argument against the trade, and decide "
            "TAKE or SKIP. Confidence is your probability that the trade ends with a profit after "
            "fees.")


class BadAnswer(RuntimeError):
    """The model stopped early or sent nothing."""


class Opinion(BaseModel):
    verdict: Literal["for", "against", "neutral"]
    confidence: int
    reason: str

    @staticmethod
    def shape() -> str:
        return (' Answer only with json in this form: {"verdict": "for", "confidence": 55, "reason": "..."}. '
                'verdict is "for", "against" or "neutral" toward taking the trade; confidence is a whole '
                "number from 0 to 100.")


class Decision(BaseModel):
    call: Literal["take", "skip"]
    confidence: int
    reason: str

    @staticmethod
    def shape() -> str:
        return (' Answer only with json in this form: {"call": "skip", "confidence": 30, "reason": "..."}. '
                'call is "take" or "skip"; confidence is a whole number from 0 to 100.')


def _dt(s: str) -> datetime:
    t = datetime.fromisoformat(s)
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


def load(path: Path = PATH) -> dict:
    if path.exists():
        return json.loads(path.read_text())
    return {"spend_usd": {}, "reviews": []}


def _save(book: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(book, indent=1))
    tmp.replace(path)


def new_signals(predictions, book: dict, now: datetime) -> list[list[Prediction]]:
    """Fresh, unreviewed trades. Core and trend often log one signal twice: grouped here."""
    seen = {i for r in book["reviews"] for i in r["trade_ids"]}
    known = {(r["symbol"], r["side"], r["signal_utc"][:13]) for r in book["reviews"]}
    groups: dict[tuple, list] = {}
    for p in main_book(predictions):
        if (p.kind != "bracket" or p.source != "bot" or p.status not in ("open", "pending")
                or p.id in seen or now - _dt(p.created_at) > MAX_AGE):
            continue
        key = (p.symbol, _side(p), p.created_at[:13])
        if key not in known:
            groups.setdefault(key, []).append(p)
    return list(groups.values())


def _side(p: Prediction) -> str:
    return "long" if p.direction > 0 else "short"


def _num(x) -> float | None:
    return None if x is None or pd.isna(x) else float(f"{float(x):.6g}")


def packet(p: Prediction, client, predictions) -> dict:
    """What the agents see: only candles that had closed when the signal was made."""
    bars = client.klines(p.symbol, interval=p.timeframe, limit=600)
    ts = pd.to_datetime(bars["timestamp"], utc=True)
    bars = bars[ts + pd.Timedelta(p.timeframe) <= pd.Timestamp(_dt(p.created_at))]
    f = build_levels(bars.reset_index(drop=True))
    row = factor_trace(f)[-1]
    risk = abs(p.entry - p.stop)
    active = [q for q in main_book(predictions) if q.status in ("open", "pending")
              and (q.symbol, _side(q), q.created_at[:13]) != (p.symbol, _side(p), p.created_at[:13])]
    return {
        "trade": {"symbol": p.symbol, "side": _side(p), "signal_utc": p.created_at[:16],
                  "signal_price": _num(p.signal_price), "entry": _num(p.entry), "stop": _num(p.stop),
                  "target": _num(p.target), "stop_pct_of_price": round(risk / p.entry * 100, 3),
                  "fee_in_r": round(fee_r_of(p), 3), "atr": row["atr"]},
        "vector_zone_ahead": p.zone_ahead,
        "votes": {x["key"]: {"name": x["label"], "vote": x["vote"], "detail": x["detail"]}
                  for x in row["factors"]},
        "other_active_trades": {s: sorted({q.symbol for q in active if _side(q) == s})
                                for s in ("long", "short")},
        "last_48_candles_oldest_first": {
            "columns": ["open", "high", "low", "close", "volume"],
            "rows": [[_num(v) for v in r] for r in
                     f[["open", "high", "low", "close", "volume"]].tail(48).to_numpy()]},
    }


class Desk:
    """Runs the agents and counts what they cost."""

    def __init__(self, client=None):
        if client is None:
            from openai import OpenAI
            client = OpenAI(api_key=os.environ["DEEPSEEK_API_KEY"], base_url=BASE_URL,
                            timeout=90.0, max_retries=0)
        self.client = client
        self.usd = 0.0
        self.lock = Lock()          # four specialists add their cost at once

    def _ask(self, role: str, data: dict, schema) -> dict:
        try:
            return self._call(role, data, schema)
        except (ValidationError, BadAnswer):
            return self._call(role, data, schema)       # it sometimes sends a blank or broken reply

    def _call(self, role: str, data: dict, schema) -> dict:
        cost = RESERVE_USD / 5      # charged when a failed call gives no usage figures
        try:
            r = self.client.chat.completions.create(
                model=MODEL, max_tokens=MAX_TOKENS, reasoning_effort="low",
                extra_body={"thinking": {"type": "enabled"}},
                response_format={"type": "json_object"},
                messages=[{"role": "system", "content": COMMON + role + schema.shape()},
                          {"role": "user", "content": json.dumps(data)}])
            cost = (r.usage.prompt_tokens * USD_PER_MTOK[0]
                    + r.usage.completion_tokens * USD_PER_MTOK[1]) / 1e6
        finally:
            with self.lock:
                self.usd += cost
        answer = r.choices[0]
        if answer.finish_reason != "stop" or not (answer.message.content or "").strip():
            raise BadAnswer(answer.finish_reason)
        out = schema.model_validate_json(answer.message.content).model_dump()
        out["confidence"] = min(100, max(0, out["confidence"]))
        return out

    def review(self, data: dict) -> dict:
        def one(name: str) -> dict:
            role, votes = SPECIALISTS[name]
            view = {**data, "votes": {k: v for k, v in data["votes"].items() if k in votes}}
            if name != "vector":
                view.pop("vector_zone_ahead")
            return self._ask(role, view, Opinion)
        with ThreadPoolExecutor(4) as pool:
            opinions = dict(zip(SPECIALISTS, pool.map(one, SPECIALISTS)))
        return {"specialists": opinions,
                "reviewer": self._ask(REVIEWER, {**data, "specialists": opinions}, Decision)}


def run(journal: TradeJournal | None = None, *, desk: Desk | None = None, path: Path = PATH,
        cap_usd: float | None = None, now: datetime | None = None) -> list[dict]:
    """Review every new signal the budget allows. Returns the new reviews."""
    if desk is None and not os.environ.get("DEEPSEEK_API_KEY"):
        return []
    journal = journal or TradeJournal()
    now = now or datetime.now(timezone.utc)
    if cap_usd is None:
        cap_usd = float(os.environ.get("AGENTS_MONTHLY_USD") or DEFAULT_CAP_USD)
    book, month, done = load(path), now.strftime("%Y-%m"), []
    for group in new_signals(journal.predictions, book, now)[:MAX_PER_RUN]:
        spent = book["spend_usd"].get(month, 0.0)
        if spent + RESERVE_USD > cap_usd:
            print(f"agent desk: monthly cap reached (${spent:.2f} of ${cap_usd:.2f})")
            break
        p = group[0]
        desk = desk or Desk()
        before, result = desk.usd, None
        try:
            result = desk.review(packet(p, journal.client, journal.predictions))
        except Exception as e:  # noqa: BLE001 — an opinion must never break the hourly run
            print(f"agent desk: review failed for {p.symbol} ({type(e).__name__})")
        book["spend_usd"][month] = round(spent + desk.usd - before, 4)
        if result:
            done.append({"trade_ids": [q.id for q in group], "symbol": p.symbol, "side": _side(p),
                         "signal_utc": p.created_at, "model": MODEL,
                         "reviewed_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                         **result})
            book["reviews"].append(done[-1])
        _save(book, path)
    return done


def message(reviews: list[dict]) -> str:
    lines = ["⬡ Agent desk"]
    for r in reviews:
        d = r["reviewer"]
        lines += ["", f"{r['symbol']} {r['side'].upper()} [{r['trade_ids'][0]}]",
                  f"Reviewer: {d['call'].upper()}, {d['confidence']}% chance of profit. {d['reason']}"]
        lines += [f"{n.capitalize()}: {o['verdict']} ({o['confidence']}%). {o['reason']}"
                  for n, o in r["specialists"].items()]
    return "\n".join([*lines, "", "AI opinions on paper trades, not proven. They do not change any trade."])


def score(predictions, book: dict) -> dict:
    """After-fee result of the trades the Reviewer would take, and of those it would skip."""
    by_id = {p.id: p for p in predictions}
    out: dict[str, list[float]] = {"take": [], "skip": []}
    for r in book["reviews"]:
        p = by_id.get(r["trade_ids"][0])
        if p is not None and p.status in ("hit", "miss") and p.outcome_r is not None:
            out[r["reviewer"]["call"]].append(net_outcome_r(p))
    n = sum(map(len, out.values()))
    return {"closed": n, "enough_to_judge": n >= MIN_SCORED,
            **{k: {"trades": len(v), "avg_r_after_fees": round(sum(v) / len(v), 3) if v else None}
               for k, v in out.items()}}
