"""A time exit must not be announced as a target or a stop."""
from types import SimpleNamespace

from kudbee_quant.notifications.exit_kind import exit_label, exit_price
from kudbee_quant.notifications.notify import format_trades_resolved


def _p(r, *, direction=-1, tp1=None, target_r=None):
    d = direction
    return SimpleNamespace(symbol="BTCUSDT", timeframe="1h", direction=d, id="abc", setup="confluence_r_50pct_tf",
                           entry=100.0, stop=100.0 - d * 2, target=100.0 + d * 6, target_r=target_r,
                           tp1=tp1, trailing_atr=None, outcome_r=r, status="hit" if r > 0 else "miss")


def test_full_stop_and_full_target_keep_their_names():
    assert exit_label(_p(-1.0)) == "STOPPED"
    assert exit_label(_p(3.0)) == "TARGET"
    assert exit_price(_p(-1.0)) == 102.0 and exit_price(_p(3.0)) == 94.0


def test_time_exits_are_named_and_priced_from_r():
    assert exit_label(_p(-0.75)) == exit_label(_p(0.84)) == "TIME EXIT"
    assert exit_price(_p(-0.75)) == 101.5
    assert exit_price(_p(0.5, direction=1)) == 101.0
    out = format_trades_resolved([_p(-0.75), _p(0.84)])
    assert out.count("TIME EXIT") == 2 and "TARGET" not in out and "STOPPED" not in out


def test_runner_placeholder_target_is_a_time_exit():
    assert exit_label(_p(4.0, direction=1, target_r=99.0)) == "TIME EXIT"


def test_partial_exits_are_not_guessed():
    assert exit_label(_p(0.5, tp1=97.0)) == "CLOSED"
