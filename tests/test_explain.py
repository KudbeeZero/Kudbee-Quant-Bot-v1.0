from kudbee_quant.journal import Prediction, TradeJournal
from kudbee_quant.telegram_commands import dispatch


def _trade():
    return Prediction(symbol="BTCUSDT", kind="bracket", level=100.0, entry=100.0, stop=98.0,
                      target=106.0, direction=1.0, deadline_days=1.0, pending_limit=True,
                      setup="confluence_r_60pct_tf", factors={"v_vwap": 1, "v_pd": -1, "v_fvg": 0},
                      zone_ahead=True)


def test_trades_shows_reasons_and_survives_a_reload(tmp_path):
    TradeJournal(path=tmp_path / "j.json").add(_trade())
    out = dispatch("/trades", "1", journal=TradeJournal(path=tmp_path / "j.json"))
    for part in ("BTCUSDT LONG", "Reward 3.0R", "For: session VWAP",
                 "Against: discount / premium", "Zone ahead: yes"):
        assert part in out


def test_strategy_labels_the_quote_source(tmp_path):
    out = dispatch("/strategy", "1", journal=TradeJournal(path=tmp_path / "j.json"))
    assert "third-party transcript digest" in out and "does not endorse" in out
