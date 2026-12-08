"""Decision reason codes and guardrail checks (Section 9.1)."""
from __future__ import annotations

from . import config as C


def reason_codes(r) -> list[str]:
    codes = ["HIGH_CONSISTENCY" if r.LSS >= C.LSS_MIN else "LOW_CONSISTENCY"]
    if r.benefits_redeemed_12m == 0:
        codes.append("NO_REDEMPTIONS_12M")
    if r.days_since_last_recognition == 999:
        codes.append("NEVER_RECOGNIZED")
    if r.data_used_gb_30d > 1.2 * r.data_allowance_gb:
        codes.append("EXCEEDS_DATA_ALLOWANCE")
    elif r.data_used_gb_30d <= 0.5 * r.data_allowance_gb:
        codes.append("UNDERUSES_PLAN")
    if r.tenure_months % 12 in (11, 0):
        codes.append("TENURE_MILESTONE")
    if r.drift_flag:
        codes.append("HABIT_WEAKENING" if r.line_type == "prepaid" else "CONTRACT_ENDING")
    if r.open_complaints_90d >= 1:
        codes.append("SERVICE_ISSUE")
    if not r.marketing_consent:
        codes.append("NO_CONSENT")
    if r.contacts_30d >= C.CONTACT_CAP_30D:
        codes.append("CONTACT_CAP")
    if r.segment == "VALUE_LOYAL" and r.days_since_last_recognition < C.RECENT_RECOGNITION_DAYS:
        codes.append("RECENTLY_RECOGNIZED")
    return codes


def guardrails(r) -> list[dict]:
    passed = (bool(r.marketing_consent), r.contacts_30d < C.CONTACT_CAP_30D, r.open_complaints_90d == 0)
    return [{"check": label, "passed": bool(ok)} for label, ok in zip(C.GUARDRAIL_LABELS_AR, passed)]
