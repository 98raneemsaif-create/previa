"""Gemini layer: rules decide, the model only writes. Everything must work offline."""
import json
import os
import pathlib
import tempfile

from previa.agent import explain, parse_feedback, validate
from previa.events import log_event
from previa.export import decision_records
from tests._helpers import result


def _decision(cid="C0001"):
    return next(r for r in decision_records(result()) if r["customer_id"] == cid)


GOOD = {"operator_rationale": "ولاء مرتفع وقيمة منخفضة.", "customer_message_ar": "شكرًا لك.",
        "customer_message_en": "Thank you.", "extracted_tags": ["data"]}


def test_llm_off_uses_templates():
    os.environ["PREVIA_LLM"] = "off"
    out = explain(_decision())
    assert out["explanation_source"] == "template" and out["customer_message_ar"] and out["customer_message_en"]


def test_valid_model_output_is_accepted():
    out = explain(_decision(), call=lambda _p: json.dumps(GOOD))
    assert out["explanation_source"] == "gemini" and out["customer_message_en"] == "Thank you."


def test_invalid_json_retries_once_then_falls_back():
    calls = []

    def bad(_p):
        calls.append(1)
        return "not json"
    out = explain(_decision(), call=bad)
    assert len(calls) == 2 and out["explanation_source"] == "template"


def test_retry_can_recover():
    seq = iter(["oops", json.dumps(GOOD)])
    assert explain(_decision(), call=lambda _p: next(seq))["explanation_source"] == "gemini"


def test_model_cannot_mention_unselected_benefit_or_price_cut():
    d = _decision()
    for bad_text in ("Enjoy INTL_MIN_30 today", "Get a 20% discount", "خصم خاص لك"):
        try:
            validate({**GOOD, "customer_message_en": bad_text}, d)
        except ValueError:
            continue
        raise AssertionError(f"accepted: {bad_text}")


def test_model_tags_must_come_from_fixed_list():
    try:
        validate({**GOOD, "extracted_tags": ["crypto"]}, _decision())
    except ValueError:
        return
    raise AssertionError("tag outside the fixed list was accepted")


def test_no_message_for_blocked_decisions():
    for cid in ("C0003", "C0005", "C0006", "C0002"):
        out = explain(_decision(cid), call=lambda _p: json.dumps(GOOD))
        assert out["customer_message_ar"] == "" and out["explanation_source"] == "template"


def test_service_recovery_message_has_no_offer():
    out = explain(_decision("C0007"), call=lambda _p: (_ for _ in ()).throw(RuntimeError("down")))
    assert "فريق الجودة" in out["customer_message_ar"]


def test_feedback_keywords_offline():
    assert parse_feedback("أبغى بيانات أكثر وتجوال") == ["data", "roaming"]
    assert parse_feedback("I stream a lot, need more data") == ["data", "streaming"]


def test_event_log_append_only():
    p = pathlib.Path(tempfile.mkdtemp()) / "events.csv"
    log_event(p, "C0001", "OFFER_SHOWN", {"options": 3})
    log_event(p, "C0001", "BENEFIT_CHOSEN", {"benefit": "PLAN_FIT_ADVICE"})
    lines = p.read_text(encoding="utf-8").strip().splitlines()
    assert lines[0] == "timestamp,customer_id,event_type,payload_json" and len(lines) == 3
    try:
        log_event(p, "C0001", "NOT_AN_EVENT")
    except ValueError:
        return
    raise AssertionError("unknown event type accepted")
