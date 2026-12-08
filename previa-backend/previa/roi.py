"""Operator ROI model (Section 13.4). Pure functions, no I/O.

  M  = sum_{t=1..24} s^t
  V  = ARPU x margin x M
  saved = N x baseline x relative_reduction
  net   = saved x V - N x cost_per_actioned
  break-even (pp) = cost / V
"""
from __future__ import annotations

from . import config as C


def roi(N: float, arpu: float, margin: float, survival: float, baseline: float, reduction: float, cost: float) -> dict:
    """Percent inputs (margin, survival, baseline, reduction) are 0-100 numbers."""
    s = survival / 100
    months = sum(s ** t for t in range(1, 25))
    value = arpu * (margin / 100) * months
    saved = N * (baseline / 100) * (reduction / 100)
    spend = N * cost
    net = saved * value - spend
    monthly_return = saved * arpu * (margin / 100)
    return {
        "months": months,
        "value_per_saved_sar": value,
        "saved_customers": saved,
        "break_even_per_100": cost / value * 100,
        "net_value_sar": net,
        "roi_pct": net / spend * 100 if spend else 0.0,
        "payback_months": spend / monthly_return if monthly_return else float("inf"),
    }


def snapshot(line_type: str) -> dict:
    """ROI block consumed by the prototype."""
    d = dict(C.ROI_DEFAULTS[line_type])
    base = roi(**d)
    scenarios = []
    for red in C.ROI_SCENARIOS:
        lo = roi(**{**d, "reduction": red})
        hi = roi(**{**d, "reduction": red, "margin": C.ROI_HIGH_MARGIN})
        scenarios.append([red, int(round(lo["net_value_sar"], -4)), round(lo["roi_pct"]),
                          int(round(hi["net_value_sar"], -4)), round(hi["roi_pct"])])
    return {
        "defaults": d,
        "base": {
            "value_per_saved_sar": round(base["value_per_saved_sar"]),
            "break_even_per_100": round(base["break_even_per_100"], 2),
            "net_value_sar": int(round(base["net_value_sar"], -4)),
            "roi_pct": round(base["roi_pct"]),
            "payback_months": round(base["payback_months"]),
        },
        "scenarios": scenarios,
    }
