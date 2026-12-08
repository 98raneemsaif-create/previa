"""Need tags derived from usage (Section 6.6)."""
from __future__ import annotations


def need_tags(r) -> set[str]:
    t = {"always"}
    used, allow = r.data_used_gb_30d, r.data_allowance_gb
    if used >= .9 * allow:
        t.add("data")
    if used <= .5 * allow or used > 1.2 * allow:
        t.add("plan_fit")
    if r.intl_minutes_30d >= 60:
        t.add("intl")
    if r.roaming_days_12m >= 5:
        t.add("roaming")
    if r.streaming_share >= .4:
        t.add("streaming")
    if r.social_share >= .4:
        t.add("social")
    if r.household_lines >= 2:
        t.add("family")
    if r.tenure_months % 12 in (11, 0):
        t.add("milestone")
    if r.line_type == "postpaid" and r.contract_months_left <= 3:
        t.add("renewal")
    return t
