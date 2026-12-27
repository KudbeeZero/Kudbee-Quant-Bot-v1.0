"""The agent desk (§115): opinions only, no hindsight, capped spending. No network."""
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS

import numpy as np
import pandas as pd
import pytest

from kudbee_quant import trade_agents as ta
from kudbee_quant.journal import Prediction, TradeJournal

NOW = datetime(2026, 12, 27, 0, 30, tzinfo=timezone.utc)


class Bars:
    def klines(self, *a, **k):
        ts = pd.date_range(end=pd.Timestamp(NOW).floor("h") + pd.Timedelta(hours=5), periods=605, freq="h")
        px = 100 + np.sin(np.arange(605) / 9)
        df = pd.DataFrame({"timestamp": ts, "open": px, "high": px + .5, "low": px - .5,
                           "close": px + .1, "volume": 10.0})
        df.loc[ts + pd.Timedelta(hours=1) > pd.Timestamp(NOW), ["high", "close"]] = 54321.0   # the future
        return df


class Model:
    def __init__(self, stop="stop", blanks=0):
        self.calls, self.stop, self.blanks = [], stop, blanks
        self.chat = NS(completions=NS(create=self.create))

    def create(self, **kw):
        self.calls.append(kw)
        v = {"call": "skip"} if "Reviewer" in kw["messages"][0]["content"] else {"verdict": "against"}
        text = json.dumps({**v, "confidence": 140, "reason": "Zone in the way."})
        if len(self.calls) <= self.blanks:
            text = "   "
        return NS(usage=NS(prompt_tokens=2000, completion_tokens=500),
                  choices=[NS(finish_reason=self.stop, message=NS(content=text))])


def trade(**kw):
    return Prediction(**{**dict(
        symbol="SOLUSDT", kind="bracket", level=100.0, entry=100.0, stop=101.5, target=95.5,
        direction=-1.0, target_r=3.0, deadline_days=1.0, timeframe="1h", setup="confluence_r_60pct_tf",
        status="pending", signal_price=99.9, created_at=NOW.isoformat(), zone_ahead=True), **kw})


@pytest.fixture
def journal(tmp_path):
    j = TradeJournal(path=tmp_path / "j.json", client=Bars())
    j.predictions = [trade(id="core"), trade(id="trend", setup="confluence_r_60pct_tf_cts"),
                     trade(id="side", setup="confluence_r_60pct_tf_zc"),
                     trade(id="old", symbol="ADAUSDT", created_at=(NOW - timedelta(hours=3)).isoformat()),
                     trade(id="done", symbol="DOTUSDT", status="miss", outcome_r=-1.0)]
    return j


def go(j, tmp_path, model=None, **kw):
    return ta.run(j, desk=ta.Desk(model or Model()), path=tmp_path / "r.json", now=NOW, **kw)


def test_one_review_per_signal_and_trades_untouched(journal, tmp_path):
    before = [dict(vars(p)) for p in journal.predictions]
    c = Model()
    r = go(journal, tmp_path, c)
    assert [x["trade_ids"] for x in r] == [["core", "trend"]] and len(c.calls) == 5
    assert set(r[0]["specialists"]) == set(ta.SPECIALISTS) and r[0]["reviewer"]["confidence"] == 100
    assert [dict(vars(p)) for p in journal.predictions] == before and not journal.path.exists()
    assert go(journal, tmp_path) == []                       # never reviewed twice
    text = ta.message(r)
    assert "SKIP" in text and "do not change any trade" in text


def test_agents_never_see_later_candles(journal, tmp_path):
    c = Model()
    go(journal, tmp_path, c)
    assert all("54321" not in k["messages"][1]["content"] for k in c.calls)
    assert '"short": ["ADAUSDT"]' in c.calls[0]["messages"][1]["content"]   # its own twin is not "another" bet


def test_spending_is_counted_and_capped(journal, tmp_path):
    assert go(journal, tmp_path, cap_usd=0.01) == []
    go(journal, tmp_path, cap_usd=5)
    assert ta.load(tmp_path / "r.json")["spend_usd"]["2026-12"] == pytest.approx(5 * 0.0012)
    assert ta.DEFAULT_CAP_USD == 2.0


def test_failed_answer_is_not_recorded_but_is_paid_for(journal, tmp_path):
    assert go(journal, tmp_path, Model(stop="length")) == []
    b = ta.load(tmp_path / "r.json")
    assert b["reviews"] == [] and b["spend_usd"]["2026-12"] > 0


def test_a_blank_reply_is_asked_again(journal, tmp_path):
    m = Model(blanks=1)
    assert len(go(journal, tmp_path, m)) == 1 and len(m.calls) == 6


def test_off_without_a_key(journal, monkeypatch):
    monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)
    assert ta.run(journal) == []


def test_score_compares_take_and_skip(journal):
    book = {"reviews": [{"trade_ids": ["done"], "reviewer": {"call": "skip"}},
                        {"trade_ids": ["core"], "reviewer": {"call": "take"}}]}
    s = ta.score(journal.predictions, book)
    assert s["closed"] == 1 and not s["enough_to_judge"]
    assert s["skip"]["avg_r_after_fees"] < -1 and s["take"]["trades"] == 0
