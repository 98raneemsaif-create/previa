"""Loyalty Strength (LSS), Value Delivered (VDS), Value Gap and segmentation (Section 6.1-6.4).

All percentiles are computed WITHIN each line_type, so adding postpaid never changes prepaid results.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import config as C


def _pct(s: pd.Series) -> pd.Series:
    return s.rank(pct=True) * 100


def _score_segment(g: pd.DataFrame) -> pd.DataFrame:
    g = g.copy()
    if g.line_type.iloc[0] == "prepaid":
        regularity = 100 - _pct(g.recharge_interval_cv_6m)
        stability = 100 - _pct(g.recharge_amount_cv_6m)
        g["drift_flag"] = g.recharge_interval_trend >= C.PREPAID_DRIFT_TREND
    else:
        regularity = _pct(g.bill_ontime_ratio_12m)
        stability = 100 - _pct(g.bill_amount_cv_6m)
        g["drift_flag"] = g.contract_months_left <= C.POSTPAID_CONTRACT_WINDOW
    lparts = [_pct(g.tenure_months), regularity, stability, _pct(g.active_days_90d), _pct(g.app_logins_90d)]
    g["LSS"] = _pct(sum(w * p for w, p in zip(C.LSS_WEIGHTS, lparts)))

    plan_fit = 1 - np.minimum((g.data_used_gb_30d - g.data_allowance_gb).abs() / g.data_allowance_gb, 1)
    vparts = [_pct(g.benefits_redeemed_12m), _pct(g.recognition_events_12m), _pct(plan_fit),
              100 - _pct(g.days_since_last_recognition)]
    g["VDS"] = _pct(sum(w * p for w, p in zip(C.VDS_WEIGHTS, vparts)))

    g["lparts"] = list(zip(*[p.round(2) for p in lparts]))     # per-feature percentiles for the UI
    g["vparts"] = list(zip(*[p.round(2) for p in vparts]))
    return g


def compute_scores(df: pd.DataFrame) -> pd.DataFrame:
    out = pd.concat([_score_segment(g) for _, g in df.groupby("line_type", sort=False)], ignore_index=True)
    out["gap"] = out.LSS - out.VDS
    out["segment"] = np.where(out.LSS < C.LSS_MIN, "OUT_OF_SCOPE",
                              np.where(out.VDS <= C.VDS_MAX_EXPOSED, "HABIT_EXPOSED", "VALUE_LOYAL"))
    return out
