"""Optional Gemini layer: writes and understands, never decides (Section 7).

Rules decide money and consent. The model receives only pseudonymous, derived fields and the
already-selected benefit ids. Output is validated; on failure we retry once, then fall back to templates.
Set PREVIA_LLM=off (or omit GEMINI_API_KEY) to run entirely on templates.
"""
from __future__ import annotations

import json
import os
import re
from typing import Callable

from . import config as C
from .templates import customer_message, operator_rationale

FIXED_TAGS = {"data", "plan_fit", "intl", "roaming", "streaming", "social", "family"}
MODEL = os.environ.get("PREVIA_GEMINI_MODEL", "gemini-flash-latest")   # confirm the model name for your key
_PRICE_CUT = re.compile(r"(خصم|تخفيض|discount|price cut|% off)", re.I)


def llm_enabled() -> bool:
    return os.environ.get("PREVIA_LLM", "on").lower() != "off" and bool(os.environ.get("GEMINI_API_KEY"))


def _prompt(d: dict) -> str:
    safe = {k: d[k] for k in ("customer_id", "line_type", "segment", "loyalty_strength", "value_delivered",
                              "value_gap", "priority", "recommended_action", "need_tags",
                              "recommended_benefits", "decision_reason_codes")}
    return ("You write short texts for a telecom loyalty tool. Do NOT add, remove or rename benefits. "
            "Never mention discounts or price cuts. Return ONLY JSON with keys: operator_rationale (<=300 chars, Arabic), "
            "customer_message_ar (<=280), customer_message_en (<=280), extracted_tags (subset of "
            f"{sorted(FIXED_TAGS)}).\nInput: {json.dumps(safe, ensure_ascii=False)}")


def validate(out: dict, decision: dict) -> dict:
    """Raise ValueError if the model output breaks the contract (Section 9.2 + guardrails)."""
    req = ("operator_rationale", "customer_message_ar", "customer_message_en", "extracted_tags")
    if not isinstance(out, dict) or any(k not in out for k in req):
        raise ValueError("missing keys")
    if len(out["operator_rationale"]) > 300 or len(out["customer_message_ar"]) > 280 or len(out["customer_message_en"]) > 280:
        raise ValueError("too long")
    if not set(out["extracted_tags"]) <= FIXED_TAGS:
        raise ValueError("tags outside fixed list")
    text = " ".join(str(out[k]) for k in req[:3])
    if _PRICE_CUT.search(text):
        raise ValueError("price-cut language")
    chosen = set(decision["recommended_benefits"])
    if any(b in text and b not in chosen for b in C.CATALOG):
        raise ValueError("mentions a benefit the rules did not select")
    return out


def _gemini_call(prompt: str) -> str:                       # pragma: no cover - needs network + key
    from google import genai
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    resp = client.models.generate_content(model=MODEL, contents=prompt,
                                          config={"response_mime_type": "application/json"})
    return resp.text


def template_texts(decision: dict) -> dict:
    ar, en = customer_message(decision["recommended_action"], decision["recommended_benefits"])
    return {"operator_rationale": operator_rationale(decision["recommended_action"], decision["priority"],
                                                     decision["recommended_benefits"], decision["line_type"],
                                                     decision["loyalty_strength"], decision["value_delivered"]),
            "customer_message_ar": ar, "customer_message_en": en,
            "extracted_tags": [], "explanation_source": "template"}


def explain(decision: dict, call: Callable[[str], str] | None = None) -> dict:
    """Texts for one decision record. `call` is injectable for tests; no LLM -> templates."""
    fallback = template_texts(decision)
    if decision["recommended_action"] not in ("RECOGNIZE", "MAINTAIN", "SERVICE_RECOVERY"):
        return fallback                                       # no message is ever generated for these
    if call is None:
        if not llm_enabled():
            return fallback
        call = _gemini_call
    for _ in range(2):                                        # first try + one retry
        try:
            out = validate(json.loads(call(_prompt(decision))), decision)
            return {**{k: out[k] for k in ("operator_rationale", "customer_message_ar", "customer_message_en",
                                           "extracted_tags")}, "explanation_source": "gemini"}
        except Exception:                                     # invalid JSON, network error, contract breach
            continue
    return fallback


_KEYWORDS = {"data": ("بيانات", "انترنت", "إنترنت", "data", "internet"), "roaming": ("تجوال", "roaming", "سفر"),
             "streaming": ("بث", "نتفلكس", "stream", "netflix"), "social": ("تواصل", "social"),
             "intl": ("دولي", "international"), "family": ("عائلة", "family"), "plan_fit": ("باقة", "plan", "bundle")}


def parse_feedback(text: str, call: Callable[[str], str] | None = None) -> list[str]:
    """Free-text feedback -> tags from the fixed list. Keyword fallback works offline."""
    if call is not None:
        try:
            tags = json.loads(call(f"Return a JSON list of tags from {sorted(FIXED_TAGS)} for: {text}"))
            if isinstance(tags, list) and set(tags) <= FIXED_TAGS:
                return sorted(set(tags))
        except Exception:
            pass
    low = text.lower()
    return sorted(t for t, words in _KEYWORDS.items() if any(w in low for w in words))
