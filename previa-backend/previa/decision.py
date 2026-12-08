"""Decision engine (Section 6.5 - 6.8): first matching rule wins; benefits are ranked and budgeted.

Pure Python rules: auditable, deterministic, no LLM involved.
"""
from __future__ import annotations

import pandas as pd

from . import config as C
from .tags import need_tags

_CAT = [(bid, tags, cost, rule) for bid, (tags, cost, rule, *_names) in C.CATALOG.items()]
COST = {bid: cost for bid, _, cost, _ in _CAT}


def decide_action(r) -> str:
    if r.segment == "OUT_OF_SCOPE":
        return "ROUTE_TO_CRM"
    if r.open_complaints_90d >= 1:
        return "SERVICE_RECOVERY"
    if not r.marketing_consent:
        return "NO_CONTACT"
    if r.contacts_30d >= C.CONTACT_CAP_30D:
        return "DEFER"
    if r.segment == "VALUE_LOYAL" and r.days_since_last_recognition < C.RECENT_RECOGNITION_DAYS:
        return "NO_ACTION"
    if r.segment == "VALUE_LOYAL":
        return "MAINTAIN"
    return "RECOGNIZE"


def pick_benefits(r, budget_left: float, maintain: bool) -> tuple[list[str], float]:
    """Relevance desc, cost asc, id asc; <=3 items, <=1 paid, campaign and customer caps respected."""
    tags = need_tags(r)
    eligible = []
    for bid, btags, cost, rule in _CAT:
        if not (btags & tags):
            continue
        if rule == "t24" and r.tenure_months < C.PRIORITY_CARE_MIN_TENURE:
            continue
        if maintain and cost > C.FREE_ITEM_MAX_COST:
            continue
        relevance = sum(0.5 if t == "always" else 1 for t in btags & tags)
        eligible.append((-relevance, cost, bid))
    eligible.sort()
    chosen: list[str] = []
    paid, total = 0, 0.0
    for _, cost, bid in eligible:
        if len(chosen) == C.MAX_OPTIONS:
            break
        if cost > C.FREE_ITEM_MAX_COST:
            if (paid >= C.MAX_PAID_OPTIONS or cost > budget_left
                    or r.benefit_cost_12m + total + cost > C.CUSTOMER_CAP_12M_SAR):
                continue
            paid += 1
        chosen.append(bid)
        total += cost
    return chosen, round(total, 2)


def decide_all(df: pd.DataFrame):
    """Return (df with action/priority, picks by customer, campaign budget, spent)."""
    d = df.copy()
    d["action"] = d.apply(decide_action, axis=1)
    d["priority"] = "NONE"
    m = d.action == "RECOGNIZE"
    d.loc[m, "priority"] = d.loc[m, "drift_flag"].map({True: "URGENT", False: "HIGH"})

    rec = d[m].copy()
    rec["prio_rank"] = (rec.priority != "URGENT").astype(int)
    rec = rec.sort_values(["prio_rank", "gap", "monthly_revenue_sar"], ascending=[True, False, False])
    budget = C.BUDGET_PER_RECOGNIZE_SAR * len(rec)
    spent = 0.0
    picks: dict[str, tuple[list[str], float]] = {}
    for _, r in rec.iterrows():
        items, cost = pick_benefits(r, budget - spent, maintain=False)
        spent += cost
        picks[r.customer_id] = (items, cost)
    for _, r in d[d.action == "MAINTAIN"].iterrows():
        picks[r.customer_id] = pick_benefits(r, 0, maintain=True)
    return d, picks, budget, spent
