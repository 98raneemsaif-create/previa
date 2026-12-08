"""Business-rule invariants over the whole synthetic population."""
from previa import config as C
from previa.datagen import generate
from previa.decision import COST
from previa.pipeline import run
from previa.scoring import compute_scores
from tests._helpers import result


def test_population_size():
    d = result().df
    assert (d.line_type == "prepaid").sum() == 5000 and (d.line_type == "postpaid").sum() == 1500


def test_deterministic():
    a, b = run().df, run().df
    assert list(a.customer_id) == list(b.customer_id)
    assert (a.LSS.values == b.LSS.values).all() and list(a.action) == list(b.action)


def test_scores_in_range_and_segments_consistent():
    d = result().df
    assert d.LSS.between(0, 100).all() and d.VDS.between(0, 100).all()
    assert (d[d.segment == "OUT_OF_SCOPE"].LSS < C.LSS_MIN).all()
    exposed = d[d.segment == "HABIT_EXPOSED"]
    assert (exposed.LSS >= C.LSS_MIN).all() and (exposed.VDS <= C.VDS_MAX_EXPOSED).all()
    loyal = d[d.segment == "VALUE_LOYAL"]
    assert (loyal.LSS >= C.LSS_MIN).all() and (loyal.VDS > C.VDS_MAX_EXPOSED).all()


def test_segment_isolation_prepaid_unchanged_by_postpaid():
    full = generate()
    only = full[full.line_type == "prepaid"].reset_index(drop=True)
    a = compute_scores(full)
    a = a[a.line_type == "prepaid"].sort_values("customer_id").reset_index(drop=True)
    b = compute_scores(only).sort_values("customer_id").reset_index(drop=True)
    assert (a.LSS.values == b.LSS.values).all() and (a.VDS.values == b.VDS.values).all()


def test_decision_precedence():
    d = result().df
    assert (d[d.action == "ROUTE_TO_CRM"].segment == "OUT_OF_SCOPE").all()
    assert (d[d.segment == "OUT_OF_SCOPE"].action == "ROUTE_TO_CRM").all()
    sr = d[d.action == "SERVICE_RECOVERY"]
    assert (sr.open_complaints_90d >= 1).all() and (sr.segment != "OUT_OF_SCOPE").all()
    assert (d[d.action == "NO_CONTACT"].marketing_consent == False).all()          # noqa: E712
    assert (d[d.action == "DEFER"].contacts_30d >= C.CONTACT_CAP_30D).all()
    rec = d[d.action == "RECOGNIZE"]
    assert (rec.segment == "HABIT_EXPOSED").all() and rec.marketing_consent.all()
    assert (rec.contacts_30d < C.CONTACT_CAP_30D).all() and (rec.open_complaints_90d == 0).all()


def test_no_benefits_unless_recognize_or_maintain():
    d = result().df
    other = d[~d.action.isin(["RECOGNIZE", "MAINTAIN"])]
    assert other.options.map(len).eq(0).all() and (other.cost == 0).all()


def test_priority_rules():
    d = result().df
    rec = d[d.action == "RECOGNIZE"]
    assert (rec[rec.drift_flag].priority == "URGENT").all() and (rec[~rec.drift_flag].priority == "HIGH").all()
    assert (d[d.action != "RECOGNIZE"].priority == "NONE").all()


def test_budget_and_caps():
    r = result()
    d = r.df
    rec = d[d.action == "RECOGNIZE"]
    assert rec.cost.sum() <= C.BUDGET_PER_RECOGNIZE_SAR * len(rec) + 1e-9
    assert r.spent <= r.budget
    for x in d[d.options.map(len) > 0].itertuples():
        paid = [b for b in x.options if COST[b] > C.FREE_ITEM_MAX_COST]
        assert len(paid) <= C.MAX_PAID_OPTIONS and len(x.options) <= C.MAX_OPTIONS
        if x.action == "RECOGNIZE":
            assert x.benefit_cost_12m + x.cost <= C.CUSTOMER_CAP_12M_SAR + 1e-9


def test_maintain_is_free_only():
    d = result().df
    for x in d[d.action == "MAINTAIN"].itertuples():
        assert all(COST[b] <= C.FREE_ITEM_MAX_COST for b in x.options)


def test_contract_is_not_a_loyalty_signal():
    """Postpaid LSS must not change when contract / installment / auto-renew fields change."""
    d = generate()
    base = compute_scores(d)
    d2 = d.copy()
    pp = d2.line_type == "postpaid"
    d2.loc[pp, "contract_months_left"] = 24
    d2.loc[pp, "autorenew_flag"] = True
    d2.loc[pp, "device_installment_flag"] = True
    assert (base.LSS.values == compute_scores(d2).LSS.values).all()
