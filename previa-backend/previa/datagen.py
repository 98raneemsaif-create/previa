"""Synthetic data generator (Team Reference Section 8). Deterministic: seeds 42 / 43 / 44.

The random draw order is part of the contract: persona outcomes and campaign totals
in the tests depend on it. Do not reorder draws.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import config as C

_HERO = dict(
    tenure_months=48, avg_monthly_recharge_sar=50, recharge_interval_cv_6m=0.05, recharge_amount_cv_6m=0.05,
    active_days_90d=90, app_logins_90d=40, recharge_interval_trend=1.0, data_allowance_gb=20, data_used_gb_30d=26,
    intl_minutes_30d=0, roaming_days_12m=9, streaming_share=0.1, social_share=0.1, household_lines=1,
    benefits_redeemed_12m=0, recognition_events_12m=0, days_since_last_recognition=999, benefit_cost_12m=0.0,
    marketing_consent=True, contacts_30d=0,
)
_PHERO = dict(
    tenure_months=36, avg_monthly_bill_sar=180, bill_ontime_ratio_12m=1.0, bill_amount_cv_6m=0.03,
    active_days_90d=90, app_logins_90d=40, contract_months_left=2, autorenew_flag=False,
    device_installment_flag=False, data_allowance_gb=50, data_used_gb_30d=40, intl_minutes_30d=0,
    roaming_days_12m=0, streaming_share=0.6, social_share=0.1, household_lines=1, benefits_redeemed_12m=0,
    recognition_events_12m=0, days_since_last_recognition=999, benefit_cost_12m=0.0, marketing_consent=True,
    contacts_30d=0,
)

PERSONA_OVERRIDES: dict[str, dict] = {
    "C0001": _HERO,
    "C0002": {**_HERO, "tenure_months": 70, "data_used_gb_30d": 15, "benefits_redeemed_12m": 10,
              "recognition_events_12m": 6, "days_since_last_recognition": 20, "benefit_cost_12m": 2.0},
    "C0003": {**_HERO, "marketing_consent": False},
    "C0004": {**_HERO, "recharge_interval_trend": 1.8},
    "C0005": {**_HERO, "contacts_30d": 3},
    "C0006": {**_HERO, "tenure_months": 3, "recharge_interval_cv_6m": 1.3, "recharge_amount_cv_6m": 1.0,
              "active_days_90d": 20, "app_logins_90d": 1},
    "C0007": {**_HERO, "open_complaints_90d": 2},
    "P0001": _PHERO,
    "P0002": {**_PHERO, "contract_months_left": 14},
}


def _prepaid() -> pd.DataFrame:
    rng = np.random.default_rng(C.SEED_PREPAID)
    N = C.N_PREPAID
    L = rng.uniform(0, 1, N)
    V = rng.uniform(0, 1, N)
    d = pd.DataFrame({"customer_id": [f"C{i:04d}" for i in range(1, N + 1)]})
    d["tenure_months"] = np.clip(np.round(1 + 95 * L**0.8 + rng.normal(0, 6, N)), 1, 96).astype(int)
    d["avg_monthly_recharge_sar"] = np.clip(rng.normal(45, 20, N), 10, 200)
    d["recharge_interval_cv_6m"] = np.maximum(0.02, 1.2 * (1 - L) + rng.normal(0, 0.1, N))
    d["recharge_amount_cv_6m"] = np.maximum(0.02, 0.9 * (1 - L) + rng.normal(0, 0.1, N))
    d["active_days_90d"] = np.clip(np.round(30 + 60 * L + rng.normal(0, 8, N)), 0, 90).astype(int)
    d["app_logins_90d"] = rng.poisson(2 + 20 * L)
    tr = rng.normal(1.0, 0.15, N)
    m = rng.uniform(size=N) < 0.08
    tr[m] = rng.uniform(1.5, 2.2, m.sum())
    d["recharge_interval_trend"] = tr
    d["data_allowance_gb"] = rng.choice([5, 10, 20, 50, 100], N)
    d["data_used_gb_30d"] = d.data_allowance_gb * rng.uniform(0.2, 1.4, N)
    d["intl_minutes_30d"] = np.where(rng.uniform(size=N) < 0.7, rng.poisson(5, N), rng.poisson(150, N))
    d["roaming_days_12m"] = np.where(rng.uniform(size=N) < 0.8, 0, rng.poisson(8, N))
    d["streaming_share"] = rng.beta(2, 3, N)
    d["social_share"] = rng.beta(2, 3, N)
    d["household_lines"] = rng.choice([1, 2, 3], N, p=[.6, .25, .15])
    d["benefits_redeemed_12m"] = rng.poisson(6 * V)
    d["recognition_events_12m"] = rng.poisson(4 * V)
    d["days_since_last_recognition"] = np.where(
        d.recognition_events_12m == 0, 999,
        np.round(365 * (1 - V) * rng.uniform(0.3, 1, N))).astype(int)
    d["benefit_cost_12m"] = rng.uniform(0, 3, N) * V
    d["marketing_consent"] = rng.uniform(size=N) < 0.8
    d["contacts_30d"] = rng.choice([0, 1, 2, 3], N, p=[.5, .3, .15, .05])
    d["channel_preference"] = rng.choice(["app", "sms"], N, p=[.6, .4])
    d["experiment_arm"] = rng.choice(["A", "B", "C"], N)
    d["line_type"] = "prepaid"
    return d


def _postpaid() -> pd.DataFrame:
    r = np.random.default_rng(C.SEED_POSTPAID)
    N = C.N_POSTPAID
    L = r.uniform(0, 1, N)
    V = r.uniform(0, 1, N)
    q = pd.DataFrame({"customer_id": [f"P{i:04d}" for i in range(1, N + 1)]})
    q["tenure_months"] = np.clip(np.round(1 + 95 * L**0.8 + r.normal(0, 6, N)), 1, 96).astype(int)
    q["avg_monthly_bill_sar"] = np.clip(r.normal(150, 50, N), 75, 500)
    q["bill_ontime_ratio_12m"] = np.clip(0.6 + 0.4 * L + r.normal(0, 0.05, N), 0, 1)
    q["bill_amount_cv_6m"] = np.maximum(0.02, 0.6 * (1 - L) + r.normal(0, 0.08, N))
    q["active_days_90d"] = np.clip(np.round(30 + 60 * L + r.normal(0, 8, N)), 0, 90).astype(int)
    q["app_logins_90d"] = r.poisson(2 + 20 * L)
    q["contract_months_left"] = r.integers(0, 25, N)
    q["autorenew_flag"] = r.uniform(size=N) < 0.6
    q["device_installment_flag"] = r.uniform(size=N) < 0.35
    q["data_allowance_gb"] = r.choice([10, 20, 50, 100], N)
    q["data_used_gb_30d"] = q.data_allowance_gb * r.uniform(0.2, 1.4, N)
    q["intl_minutes_30d"] = np.where(r.uniform(size=N) < 0.7, r.poisson(5, N), r.poisson(150, N))
    q["roaming_days_12m"] = np.where(r.uniform(size=N) < 0.7, 0, r.poisson(10, N))
    q["streaming_share"] = r.beta(2, 3, N)
    q["social_share"] = r.beta(2, 3, N)
    q["household_lines"] = r.choice([1, 2, 3], N, p=[.5, .3, .2])
    q["benefits_redeemed_12m"] = r.poisson(6 * V)
    q["recognition_events_12m"] = r.poisson(4 * V)
    q["days_since_last_recognition"] = np.where(
        q.recognition_events_12m == 0, 999,
        np.round(365 * (1 - V) * r.uniform(0.3, 1, N))).astype(int)
    q["benefit_cost_12m"] = r.uniform(0, 3, N) * V
    q["marketing_consent"] = r.uniform(size=N) < 0.8
    q["contacts_30d"] = r.choice([0, 1, 2, 3], N, p=[.5, .3, .15, .05])
    q["channel_preference"] = r.choice(["app", "sms"], N, p=[.6, .4])
    q["experiment_arm"] = r.choice(["A", "B", "C"], N)
    q["line_type"] = "postpaid"
    return q


def generate() -> pd.DataFrame:
    """Return the full synthetic customer table (prepaid + postpaid) with demo personas applied."""
    d = pd.concat([_prepaid(), _postpaid()], ignore_index=True)
    d["open_complaints_90d"] = np.random.default_rng(C.SEED_COMPLAINTS).choice([0, 1, 2], len(d), p=[.80, .15, .05])
    for cid, vals in PERSONA_OVERRIDES.items():
        for k, v in {"open_complaints_90d": 0, **vals}.items():
            d.loc[d.customer_id == cid, k] = v
    d["monthly_revenue_sar"] = d.avg_monthly_recharge_sar.fillna(d.avg_monthly_bill_sar)
    d["data_status"] = C.DATA_STATUS
    return d
