"""Deterministic Arabic/English fallback texts (Section 7). The demo must work with these alone."""
from __future__ import annotations

from . import config as C

ACTION_REASON_AR = {
    "RECOGNIZE": "استمرارية مرتفعة وقيمة مقدَّمة منخفضة؛ المزايا مرتبة حسب الملاءمة ثم التكلفة.",
    "MAINTAIN": "عميل ذو ولاء قائم على القيمة؛ خيارات بتكلفة لا تتجاوز 0.10 ر.س للميزة.",
    "NO_ACTION": "حصل المشترك على تقدير خلال آخر 90 يومًا.",
    "NO_CONTACT": "لا توجد موافقة تسويقية؛ لا يُرسل عرض.",
    "DEFER": "بلغ المشترك حد التواصل؛ إعادة التقييم بعد 14 يومًا.",
    "ROUTE_TO_CRM": "قوة الولاء أقل من 70؛ يتولى CRM الحالي الحالة.",
    "SERVICE_RECOVERY": "شكوى خدمة مفتوحة؛ فريق الجودة والدعم الفني أولًا، ولا مزايا حتى إغلاق الشكوى وإعادة التقييم.",
}


def _names(options: list[str], lang: int) -> list[str]:
    idx = 3 if lang == 0 else 4          # CATALOG tuple: (tags, cost, rule, name_ar, name_en, why_ar)
    return [C.CATALOG[b][idx] for b in options]


def operator_rationale(action: str, priority: str, options: list[str], line_type: str, lss: int, vds: int) -> str:
    base = ACTION_REASON_AR[action]
    if action == "RECOGNIZE":
        urgency = ""
        if priority == "URGENT":
            urgency = " عاجل: " + ("فاصل الشحن ≥ 1.5×." if line_type == "prepaid" else "نافذة انتهاء العقد ≤ 3 أشهر.")
        return f"الولاء {lss} مقابل القيمة {vds}. {base}{urgency}"[:300]
    return base[:300]


def customer_message(action: str, options: list[str]) -> tuple[str, str]:
    """(arabic, english); empty strings when no message must be sent. Never promises a price cut."""
    if action in ("RECOGNIZE", "MAINTAIN") and options:
        ar = "شكرًا لاستمرارك معنا. اخترنا لك: " + "، ".join(_names(options, 0)) + ". اختر ما يناسبك."
        en = "Thank you for staying with us. We picked these for you: " + "; ".join(_names(options, 1)) + ". Choose what suits you."
        return ar[:280], en[:280]
    if action == "SERVICE_RECOVERY":
        return ("نعتذر عن مشكلة الخدمة. يعمل فريق الجودة والدعم الفني على معالجتها أولًا.",
                "We apologize for the service issue. Our quality and technical support team will address it first.")
    return "", ""
