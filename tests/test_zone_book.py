"""The "no zone ahead" test book (§114): core rules, minus trades with a zone in the way."""
from __future__ import annotations

import pytest

import kudbee_quant.paper.paper as pp
from kudbee_quant.agent_brief import build
from kudbee_quant.journal import Prediction, is_test_book, main_book
from kudbee_quant.notifications.notify import test_book_line as summary_line
from kudbee_quant.scorecard import book_of
from tests.test_runner_book import _trade, scan  # noqa: F401 — shared fixture


@pytest.mark.parametrize("zone,trades", [(False, 1), (True, 0), (None, 0)])
def test_only_trades_with_a_clear_path(scan, monkeypatch, zone, trades):  # noqa: F811
    monkeypatch.setattr(pp, "zone_ahead", lambda *a: zone)
    core = scan()
    assert len(core) == 1                       # core never looks at the zone
    got = scan(zone_clear=True)
    assert len(got) == trades
    if got:
        assert got[0].setup == core[0].setup + "_zc"
        assert (got[0].entry, got[0].stop, got[0].target, got[0].deadline_days) == (
            core[0].entry, core[0].stop, core[0].target, core[0].deadline_days)


def test_books_keep_separate_risk_counts(scan, monkeypatch):  # noqa: F811
    monkeypatch.setattr(pp, "zone_ahead", lambda *a: False)
    for setup in ("a_run", "b_run", "c_tf", "d_tf"):
        scan.journal.add(Prediction(**_trade(setup)))      # both other counts are full
    assert scan() == []
    assert scan(zone_clear=True)
    with pytest.raises(ValueError):
        scan(zone_clear=True, let_run=True)


def test_scored_apart_and_target_shown(scan):  # noqa: F811
    j = scan.journal
    j.add(Prediction(**_trade("x_60pct_tf_zc", 3.0)))
    j.add(Prediction(**_trade("x_60pct_tf_run", 5.0)))
    assert all(is_test_book(p) for p in j.predictions) and main_book(j.predictions) == []
    assert book_of("x_60pct_tf_zc") == "zone-clear(_zc)"
    b = build(j)
    assert b["results"]["all_time"]["closed"] == 0
    assert b["test_book_no_zone_ahead"]["closed"] == b["test_book_let_winners_run"]["closed"] == 1
    assert summary_line(j.predictions).count("\n") == 1
