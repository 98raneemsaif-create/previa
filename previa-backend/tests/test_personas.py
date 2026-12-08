"""Acceptance tests (Team Reference 15.4): the nine fixed demo personas."""
from tests._helpers import row


def test_c0001_habit_exposed_high():
    r = row("C0001")
    assert r.segment == "HABIT_EXPOSED" and r.priority == "HIGH" and r.action == "RECOGNIZE"
    assert list(r.options) == ["PLAN_FIT_ADVICE", "TENURE_MILESTONE", "DATA_BOOST_2GB_7D"]
    assert r.cost == 0.55


def test_c0002_value_loyal_no_action():
    r = row("C0002")
    assert r.segment == "VALUE_LOYAL" and r.action == "NO_ACTION"


def test_c0003_no_consent():
    assert row("C0003").action == "NO_CONTACT"


def test_c0004_urgent():
    r = row("C0004")
    assert r.priority == "URGENT" and r.action == "RECOGNIZE"


def test_c0005_contact_cap():
    assert row("C0005").action == "DEFER"


def test_c0006_out_of_scope():
    r = row("C0006")
    assert r.segment == "OUT_OF_SCOPE" and r.action == "ROUTE_TO_CRM"


def test_c0007_service_recovery_no_benefits():
    r = row("C0007")
    assert r.action == "SERVICE_RECOVERY" and list(r.options) == [] and r.cost == 0


def test_p0001_contract_ending_urgent():
    r = row("P0001")
    assert r.segment == "HABIT_EXPOSED" and r.priority == "URGENT"
    assert list(r.options) == ["RENEWAL_PLAN_REVIEW", "TENURE_MILESTONE", "STREAMING_TRIAL_30D"]
    assert r.cost == 4.05


def test_p0002_high():
    r = row("P0002")
    assert r.priority == "HIGH" and r.action == "RECOGNIZE"
    assert list(r.options) == ["TENURE_MILESTONE", "STREAMING_TRIAL_30D", "VALUE_SUMMARY"]
    assert r.cost == 4.07
