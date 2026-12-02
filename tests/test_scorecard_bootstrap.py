"""Bootstrap CI on the forward scorecard (§97) — informational, verdict rule unchanged."""
from kudbee_quant import scorecard as sc


def test_ci_brackets_mean_and_is_deterministic():
    rs = [3.0, -1.0, -1.0, 3.0, -1.0, -1.0, -1.0, 3.0] * 10
    a, b = sc._stats(rs), sc._stats(rs)
    assert a == b
    assert a["ci95_lo"] < a["expectancy_r"] < a["ci95_hi"]


def test_sig_labels():
    assert sc._stats([1.0, 1.2, 0.9, 1.1] * 20)["sig"] == "+"
    assert sc._stats([-1.0, -0.8, -1.1] * 20)["sig"] == "−"
    assert sc._stats([3.0, -1.0, -1.0, -1.0] * 20)["sig"] == "n.s."  # mean 0


def test_verdict_rule_unchanged_by_ci():
    st = sc._stats([3.0, -1.0, -1.0] * 12)   # +0.333 mean, n=36
    assert sc._verdict(st) == "KEEP"
    assert sc._verdict(sc._stats([0.5] * 5)) == "WAIT"


def test_single_trade_has_no_ci():
    st = sc._stats([1.0])
    assert st["ci95_lo"] is None and st["sig"] == "n.s."
    assert sc._ci_txt(st) == ""
