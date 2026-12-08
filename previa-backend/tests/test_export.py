"""Output contracts (Section 9.1) and prototype payload."""
import json
import pathlib
import tempfile

from previa import config as C
from previa.export import decision_records, inject_into_html, prototype_records, snapshot
from tests._helpers import result

ACTIONS = {"RECOGNIZE", "MAINTAIN", "NO_ACTION", "DEFER", "NO_CONTACT", "ROUTE_TO_CRM", "SERVICE_RECOVERY"}
KEYS = {"customer_id", "line_type", "segment", "loyalty_strength", "value_delivered", "value_gap", "drift_flag",
        "priority", "recommended_action", "need_tags", "recommended_benefits", "benefit_cost_sar",
        "decision_reason_codes", "operator_rationale", "customer_message_ar", "customer_message_en",
        "advocacy_status", "experiment_arm", "data_status"}


def test_decision_contract():
    recs = decision_records(result())
    assert len(recs) == 6500 and len({r["customer_id"] for r in recs}) == 6500
    for r in recs:
        assert KEYS <= set(r)
        assert r["segment"] in {"HABIT_EXPOSED", "VALUE_LOYAL", "OUT_OF_SCOPE"}
        assert r["priority"] in {"URGENT", "HIGH", "NONE"} and r["recommended_action"] in ACTIONS
        assert r["data_status"] == "SYNTHETIC" and r["advocacy_status"] == "NOT_ELIGIBLE_YET"
        assert len(r["operator_rationale"]) <= 300 and len(r["customer_message_ar"]) <= 280
        assert set(r["recommended_benefits"]) <= set(C.CATALOG)
    c1 = next(r for r in recs if r["customer_id"] == "C0001")
    assert (c1["loyalty_strength"], c1["value_delivered"], c1["value_gap"]) == (83, 7, 76)


def test_json_serialisable():
    json.dumps(decision_records(result())[:50], ensure_ascii=False)
    json.dumps(snapshot(result()), ensure_ascii=False)


def test_snapshot_headline_numbers():
    k = snapshot(result())["kpis"]["all"]
    assert (k["customers_analyzed"], k["habit_exposed"], k["urgent"]) == (6500, 751, 38)
    assert (k["service_recovery"], k["consent_blocked"]) == (414, 301)
    assert k["budget"]["budget_sar"] == 784 and k["budget"]["spent_sar"] == 274.06


def test_prototype_records_cover_everyone_in_queue_order():
    recs = prototype_records(result())
    assert len(recs) == 6500 and recs[0]["priority"] == "URGENT"
    first_none = next(i for i, r in enumerate(recs) if r["priority"] == "NONE")
    assert all(r["priority"] in ("URGENT", "HIGH") for r in recs[:first_none])
    assert [r["customer_id"] for r in recs[:first_none]].count("C0004") == 1


def test_inject_replaces_only_data_and_snap():
    d = pathlib.Path(tempfile.mkdtemp())
    html = d / "index.html"
    html.write_text("<html><script>const DATA=[];\nconst SNAP={};\nconst catalog={x:1};\nrun()</script></html>", encoding="utf-8")
    s = inject_into_html(html, d / "out.html").read_text(encoding="utf-8")
    assert s.startswith("<html><script>const DATA=[{") and s.endswith("\nconst catalog={x:1};\nrun()</script></html>")
    assert '"customer_id":"C0001"' in s and "const SNAP={" in s
