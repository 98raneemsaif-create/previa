"""ROI model reproduces the numbers in Team Reference 13.4."""
from previa import config as C
from previa.roi import roi, snapshot


def test_prepaid_base_case_conservative_margin():
    r = roi(**C.ROI_DEFAULTS["prepaid"])
    assert round(r["months"], 1) == 18.8
    assert round(r["value_per_saved_sar"]) == 264
    assert round(r["break_even_per_100"], 2) == 1.56
    assert round(r["net_value_sar"], -4) == 1_170_000 and round(r["roi_pct"]) == 29
    assert round(r["payback_months"]) == 15


def test_prepaid_base_margin_60():
    r = roi(**{**C.ROI_DEFAULTS["prepaid"], "margin": 60})
    assert round(r["value_per_saved_sar"]) == 452 and round(r["break_even_per_100"], 2) == 0.91
    assert round(r["net_value_sar"], -4) == 4_940_000 and round(r["roi_pct"]) == 120


def test_postpaid_base_case():
    r = roi(**C.ROI_DEFAULTS["postpaid"])
    assert round(r["months"], 1) == 21.2 and round(r["value_per_saved_sar"]) == 1114
    assert round(r["break_even_per_100"], 2) == 0.37
    assert round(r["net_value_sar"], -4) == 7_040_000 and round(r["roi_pct"]) == 172
    assert round(r["payback_months"]) == 8


def test_losing_scenario_is_shown_honestly():
    s = snapshot("prepaid")["scenarios"][0]       # 5% relative reduction, 35% margin
    assert s[1] < 0 and s[2] < 0


def test_zero_reduction_loses_exactly_the_spend():
    r = roi(**{**C.ROI_DEFAULTS["prepaid"], "reduction": 0})
    assert round(r["net_value_sar"]) == -4_100_000 and round(r["roi_pct"]) == -100
