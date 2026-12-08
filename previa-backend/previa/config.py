"""All weights, thresholds, costs and caps live here (Team Reference Section 6).

Every value is a [DECISION] for the MVP and is recalibrated on operator data in a pilot.
"""
from __future__ import annotations

SEED_PREPAID, N_PREPAID = 42, 5000
SEED_POSTPAID, N_POSTPAID = 43, 1500
SEED_COMPLAINTS = 44
DATA_STATUS = "SYNTHETIC"

LSS_MIN = 70
VDS_MAX_EXPOSED = 40

PREPAID_DRIFT_TREND = 1.5
POSTPAID_CONTRACT_WINDOW = 3

CONTACT_CAP_30D = 2
RECENT_RECOGNITION_DAYS = 90
DEFER_DAYS = 14

BUDGET_PER_RECOGNIZE_SAR = 2.00
CUSTOMER_CAP_12M_SAR = 10.00
FREE_ITEM_MAX_COST = 0.10
MAX_OPTIONS = 3
MAX_PAID_OPTIONS = 1
PRIORITY_CARE_MIN_TENURE = 24

# Feature order: tenure, regularity (interval CV | on-time ratio), stability, activity, digital.
LSS_WEIGHTS = (.25, .30, .15, .20, .10)
# benefits redeemed, recognition events, plan fit, recency of last recognition.
VDS_WEIGHTS = (.35, .25, .25, .15)

# id: (tags, cost_sar, eligibility rule, name_ar, name_en, why_ar)
CATALOG = {
    "VALUE_SUMMARY":          ({"always"},    0.02, None,  "ملخص قيمتك الشهري", "Your monthly value summary", "اطّلع على القيمة التي تلقيتها"),
    "TENURE_MILESTONE":       ({"milestone"}, 0.05, None,  "شكر بمناسبة ذكرى اشتراكك وشارة ولاء", "Anniversary thank-you + loyalty badge", "تقدير سنوات استمراريتك"),
    "PLAN_FIT_ADVICE":        ({"plan_fit"},  0.00, None,  "باقة تناسب استخدامك الفعلي", "A bundle that fits your actual usage", "استخدامك يشير إلى فرصة لمواءمة الباقة"),
    "RENEWAL_PLAN_REVIEW":    ({"renewal"},   0.00, None,  "مراجعة شخصية لباقتك قبل انتهاء العقد", "Personal plan review before contract end", "اقترب موعد انتهاء عقدك"),
    "PRIORITY_CARE_90D":      ({"always"},    0.80, "t24", "أولوية خدمة العملاء لمدة 90 يومًا", "Priority customer care for 90 days", "تقدير علاقتك الممتدة"),
    "DATA_BOOST_2GB_7D":      ({"data"},      0.50, None,  "2 جيجابايت عند الشحن القادم (7 أيام)", "2 GB on next recharge (7 days)", "تستهلك معظم بيانات باقتك أو أكثر"),
    "SOCIAL_OFFPEAK_7D":      ({"social"},    0.30, None,  "تطبيقات التواصل بلا حد خارج الذروة (7 أيام)", "Unlimited social apps off-peak (7 days)", "استخدام مرتفع للتواصل الاجتماعي"),
    "INTL_MIN_30":            ({"intl"},      1.50, None,  "30 دقيقة دولية", "30 international minutes", "تستخدم المكالمات الدولية"),
    "ROAMING_DAY_PASS":       ({"roaming"},   3.00, None,  "يوم تجوال في الخليج", "One GCC roaming day pass", "لديك استخدام سابق للتجوال"),
    "FAMILY_SHARE_TRIAL_30D": ({"family"},    0.50, None,  "مشاركة البيانات مع العائلة (30 يومًا)", "Family data sharing (30 days)", "لديك أكثر من خط عائلي"),
    "STREAMING_TRIAL_30D":    ({"streaming"}, 4.00, None,  "تجربة خدمة بث شريكة (30 يومًا)", "30-day partner streaming trial", "تستخدم خدمات البث بكثرة"),
}

PERSONAS = ["C0001", "C0002", "C0003", "C0004", "C0005", "C0006", "C0007", "P0001", "P0002"]
GUARDRAIL_LABELS_AR = ("الموافقة التسويقية", "حد التواصل", "لا شكاوى مفتوحة")
ADVOCACY_MIN_SCORE = 9

ROI_DEFAULTS = {
    "prepaid":  {"N": 1_000_000, "arpu": 40,  "margin": 35, "survival": 98, "baseline": 20, "reduction": 10, "cost": 4.1},
    "postpaid": {"N": 1_000_000, "arpu": 150, "margin": 35, "survival": 99, "baseline": 10, "reduction": 10, "cost": 4.1},
}
ROI_SCENARIOS = (5, 10, 15)
ROI_HIGH_MARGIN = 60
