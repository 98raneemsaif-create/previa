"""PREVIA executable reference spec (Team Reference v3.1, Sections 6 and 8).
Covers prepaid (C-ids, seed 42) and postpaid (P-ids, seed 43).
Team modules must reproduce these persona outcomes. Run: python previa_reference_rules.py
"""
import numpy as np, pandas as pd

# ---------------- PREPAID (unchanged from v2.0: same seed, same draw order) ----------------
rng = np.random.default_rng(42)
N = 5000
L = rng.uniform(0, 1, N); V = rng.uniform(0, 1, N)
d = pd.DataFrame({"customer_id": [f"C{i:04d}" for i in range(1, N + 1)]})
d["tenure_months"] = np.clip(np.round(1 + 95 * L**0.8 + rng.normal(0, 6, N)), 1, 96).astype(int)
d["avg_monthly_recharge_sar"] = np.clip(rng.normal(45, 20, N), 10, 200)
d["recharge_interval_cv_6m"] = np.maximum(0.02, 1.2 * (1 - L) + rng.normal(0, 0.1, N))
d["recharge_amount_cv_6m"] = np.maximum(0.02, 0.9 * (1 - L) + rng.normal(0, 0.1, N))
d["active_days_90d"] = np.clip(np.round(30 + 60 * L + rng.normal(0, 8, N)), 0, 90).astype(int)
d["app_logins_90d"] = rng.poisson(2 + 20 * L)
tr = rng.normal(1.0, 0.15, N); m = rng.uniform(size=N) < 0.08; tr[m] = rng.uniform(1.5, 2.2, m.sum())
d["recharge_interval_trend"] = tr
d["data_allowance_gb"] = rng.choice([5, 10, 20, 50, 100], N)
d["data_used_gb_30d"] = d.data_allowance_gb * rng.uniform(0.2, 1.4, N)
d["intl_minutes_30d"] = np.where(rng.uniform(size=N) < 0.7, rng.poisson(5, N), rng.poisson(150, N))
d["roaming_days_12m"] = np.where(rng.uniform(size=N) < 0.8, 0, rng.poisson(8, N))
d["streaming_share"] = rng.beta(2, 3, N); d["social_share"] = rng.beta(2, 3, N)
d["household_lines"] = rng.choice([1, 2, 3], N, p=[.6, .25, .15])
d["benefits_redeemed_12m"] = rng.poisson(6 * V); d["recognition_events_12m"] = rng.poisson(4 * V)
d["days_since_last_recognition"] = np.where(d.recognition_events_12m == 0, 999,
    np.round(365 * (1 - V) * rng.uniform(0.3, 1, N))).astype(int)
d["benefit_cost_12m"] = rng.uniform(0, 3, N) * V
d["marketing_consent"] = rng.uniform(size=N) < 0.8
d["contacts_30d"] = rng.choice([0, 1, 2, 3], N, p=[.5, .3, .15, .05])
d["channel_preference"] = rng.choice(["app", "sms"], N, p=[.6, .4])
d["experiment_arm"] = rng.choice(["A", "B", "C"], N)
d["line_type"] = "prepaid"

hero = dict(tenure_months=48, avg_monthly_recharge_sar=50, recharge_interval_cv_6m=0.05, recharge_amount_cv_6m=0.05,
            active_days_90d=90, app_logins_90d=40, recharge_interval_trend=1.0, data_allowance_gb=20, data_used_gb_30d=26,
            intl_minutes_30d=0, roaming_days_12m=9, streaming_share=0.1, social_share=0.1, household_lines=1,
            benefits_redeemed_12m=0, recognition_events_12m=0, days_since_last_recognition=999, benefit_cost_12m=0.0,
            marketing_consent=True, contacts_30d=0)
P = {
 "C0001": hero,
 "C0002": {**hero, "tenure_months": 70, "data_used_gb_30d": 15, "benefits_redeemed_12m": 10, "recognition_events_12m": 6,
           "days_since_last_recognition": 20, "benefit_cost_12m": 2.0},
 "C0003": {**hero, "marketing_consent": False},
 "C0004": {**hero, "recharge_interval_trend": 1.8},
 "C0005": {**hero, "contacts_30d": 3},
 "C0006": {**hero, "tenure_months": 3, "recharge_interval_cv_6m": 1.3, "recharge_amount_cv_6m": 1.0, "active_days_90d": 20, "app_logins_90d": 1},
}

# ---------------- POSTPAID (new in v3.0) ----------------
r2 = np.random.default_rng(43)
NP = 1500
L2 = r2.uniform(0, 1, NP); V2 = r2.uniform(0, 1, NP)
q = pd.DataFrame({"customer_id": [f"P{i:04d}" for i in range(1, NP + 1)]})
q["tenure_months"] = np.clip(np.round(1 + 95 * L2**0.8 + r2.normal(0, 6, NP)), 1, 96).astype(int)
q["avg_monthly_bill_sar"] = np.clip(r2.normal(150, 50, NP), 75, 500)
q["bill_ontime_ratio_12m"] = np.clip(0.6 + 0.4 * L2 + r2.normal(0, 0.05, NP), 0, 1)
q["bill_amount_cv_6m"] = np.maximum(0.02, 0.6 * (1 - L2) + r2.normal(0, 0.08, NP))
q["active_days_90d"] = np.clip(np.round(30 + 60 * L2 + r2.normal(0, 8, NP)), 0, 90).astype(int)
q["app_logins_90d"] = r2.poisson(2 + 20 * L2)
q["contract_months_left"] = r2.integers(0, 25, NP)
q["autorenew_flag"] = r2.uniform(size=NP) < 0.6
q["device_installment_flag"] = r2.uniform(size=NP) < 0.35
q["data_allowance_gb"] = r2.choice([10, 20, 50, 100], NP)
q["data_used_gb_30d"] = q.data_allowance_gb * r2.uniform(0.2, 1.4, NP)
q["intl_minutes_30d"] = np.where(r2.uniform(size=NP) < 0.7, r2.poisson(5, NP), r2.poisson(150, NP))
q["roaming_days_12m"] = np.where(r2.uniform(size=NP) < 0.7, 0, r2.poisson(10, NP))
q["streaming_share"] = r2.beta(2, 3, NP); q["social_share"] = r2.beta(2, 3, NP)
q["household_lines"] = r2.choice([1, 2, 3], NP, p=[.5, .3, .2])
q["benefits_redeemed_12m"] = r2.poisson(6 * V2); q["recognition_events_12m"] = r2.poisson(4 * V2)
q["days_since_last_recognition"] = np.where(q.recognition_events_12m == 0, 999,
    np.round(365 * (1 - V2) * r2.uniform(0.3, 1, NP))).astype(int)
q["benefit_cost_12m"] = r2.uniform(0, 3, NP) * V2
q["marketing_consent"] = r2.uniform(size=NP) < 0.8
q["contacts_30d"] = r2.choice([0, 1, 2, 3], NP, p=[.5, .3, .15, .05])
q["channel_preference"] = r2.choice(["app", "sms"], NP, p=[.6, .4])
q["experiment_arm"] = r2.choice(["A", "B", "C"], NP)
q["line_type"] = "postpaid"

phero = dict(tenure_months=36, avg_monthly_bill_sar=180, bill_ontime_ratio_12m=1.0, bill_amount_cv_6m=0.03,
             active_days_90d=90, app_logins_90d=40, contract_months_left=2, autorenew_flag=False, device_installment_flag=False,
             data_allowance_gb=50, data_used_gb_30d=40, intl_minutes_30d=0, roaming_days_12m=0, streaming_share=0.6,
             social_share=0.1, household_lines=1, benefits_redeemed_12m=0, recognition_events_12m=0,
             days_since_last_recognition=999, benefit_cost_12m=0.0, marketing_consent=True, contacts_30d=0)
P.update({
 "P0001": phero,
 "P0002": {**phero, "contract_months_left": 14},
})

d = pd.concat([d, q], ignore_index=True)
# v3.1: open service complaints (separate seed so earlier draws are unchanged)
r3 = np.random.default_rng(44)
d["open_complaints_90d"] = r3.choice([0, 1, 2], len(d), p=[.80, .15, .05])
P.update({"C0007": {**hero, "open_complaints_90d": 2}})
for cid in list(P):
    P[cid].setdefault("open_complaints_90d", 0)
for cid, vals in P.items():
    for k, v in vals.items(): d.loc[d.customer_id == cid, k] = v
d["monthly_revenue_sar"] = d.avg_monthly_recharge_sar.fillna(d.avg_monthly_bill_sar)
d["data_status"] = "SYNTHETIC"

# ---------------- SCORING (percentiles WITHIN each line_type) ----------------
def pct(s): return s.rank(pct=True) * 100
def score_segment(g):
    g = g.copy()
    if g.line_type.iloc[0] == "prepaid":
        lss = (.25 * pct(g.tenure_months) + .30 * (100 - pct(g.recharge_interval_cv_6m)) + .15 * (100 - pct(g.recharge_amount_cv_6m))
               + .20 * pct(g.active_days_90d) + .10 * pct(g.app_logins_90d))
        g["drift_flag"] = g.recharge_interval_trend >= 1.5
    else:
        lss = (.25 * pct(g.tenure_months) + .30 * pct(g.bill_ontime_ratio_12m) + .15 * (100 - pct(g.bill_amount_cv_6m))
               + .20 * pct(g.active_days_90d) + .10 * pct(g.app_logins_90d))
        g["drift_flag"] = g.contract_months_left <= 3          # contract-ending window
    g["LSS"] = pct(lss)
    plan_fit = 1 - np.minimum((g.data_used_gb_30d - g.data_allowance_gb).abs() / g.data_allowance_gb, 1)
    vds = (.35 * pct(g.benefits_redeemed_12m) + .25 * pct(g.recognition_events_12m) + .25 * pct(plan_fit)
           + .15 * (100 - pct(g.days_since_last_recognition)))
    g["VDS"] = pct(vds)
    return g
d = pd.concat([score_segment(g) for _, g in d.groupby("line_type", sort=False)], ignore_index=True)
d["gap"] = d.LSS - d.VDS
d["segment"] = np.where(d.LSS < 70, "OUT_OF_SCOPE", np.where(d.VDS <= 40, "HABIT_EXPOSED", "VALUE_LOYAL"))

# ---------------- CATALOG ----------------
CAT = [("VALUE_SUMMARY", {"always"}, .02, None), ("TENURE_MILESTONE", {"milestone"}, .05, None),
       ("PLAN_FIT_ADVICE", {"plan_fit"}, 0.0, None), ("RENEWAL_PLAN_REVIEW", {"renewal"}, 0.0, None),
       ("PRIORITY_CARE_90D", {"always"}, .80, "t24"),
       ("DATA_BOOST_2GB_7D", {"data"}, .50, None), ("SOCIAL_OFFPEAK_7D", {"social"}, .30, None),
       ("INTL_MIN_30", {"intl"}, 1.50, None), ("ROAMING_DAY_PASS", {"roaming"}, 3.0, None),
       ("FAMILY_SHARE_TRIAL_30D", {"family"}, .50, None), ("STREAMING_TRIAL_30D", {"streaming"}, 4.0, None)]
COST = {b: c for b, _, c, _ in CAT}

def tags(r):
    t = {"always"}; u, a = r.data_used_gb_30d, r.data_allowance_gb
    if u >= .9 * a: t.add("data")
    if u <= .5 * a or u > 1.2 * a: t.add("plan_fit")
    if r.intl_minutes_30d >= 60: t.add("intl")
    if r.roaming_days_12m >= 5: t.add("roaming")
    if r.streaming_share >= .4: t.add("streaming")
    if r.social_share >= .4: t.add("social")
    if r.household_lines >= 2: t.add("family")
    if r.tenure_months % 12 in (11, 0): t.add("milestone")
    if r.line_type == "postpaid" and r.contract_months_left <= 3: t.add("renewal")
    return t

def action(r):
    if r.segment == "OUT_OF_SCOPE": return "ROUTE_TO_CRM"
    if r.open_complaints_90d >= 1: return "SERVICE_RECOVERY"   # quality & technical support team first
    if not r.marketing_consent: return "NO_CONTACT"
    if r.contacts_30d >= 2: return "DEFER"
    if r.segment == "VALUE_LOYAL" and r.days_since_last_recognition < 90: return "NO_ACTION"
    if r.segment == "VALUE_LOYAL": return "MAINTAIN"
    return "RECOGNIZE"
d["action"] = d.apply(action, axis=1)
d["priority"] = np.where(d.action == "RECOGNIZE", np.where(d.drift_flag, "URGENT", "HIGH"), "NONE")

def pick(r, budget_left, maintain):
    t = tags(r); el = []
    for bid, bt, c, rule in CAT:
        if not (bt & t): continue
        if rule == "t24" and r.tenure_months < 24: continue
        if maintain and c > .10: continue
        rel = sum(0.5 if x == "always" else 1 for x in bt & t)
        el.append((-rel, c, bid))
    el.sort(); out = []; paid = 0; cost = 0
    for _, c, bid in el:
        if len(out) == 3: break
        if c > .10:
            if paid >= 1 or c > budget_left or r.benefit_cost_12m + cost + c > 10: continue
            paid += 1
        out.append(bid); cost += c
    return out, round(cost, 2)

rec = d[d.action == "RECOGNIZE"].copy()
rec["prio_rank"] = (rec.priority != "URGENT").astype(int)
rec = rec.sort_values(["prio_rank", "gap", "monthly_revenue_sar"], ascending=[True, False, False])
budget = 2.0 * len(rec); spent = 0; picks = {}
for _, r in rec.iterrows():
    b, c = pick(r, budget - spent, False); spent += c; picks[r.customer_id] = (b, c)
for _, r in d[d.action == "MAINTAIN"].iterrows():
    picks[r.customer_id] = pick(r, 0, True)

# ---------------- REPORT ----------------
for lt, g in d.groupby("line_type", sort=False):
    he = g[g.segment == "HABIT_EXPOSED"]
    sp = [picks[c][1] for c in g.customer_id if c in picks and g.set_index("customer_id").loc[c, "action"] == "RECOGNIZE"]
    print(lt, "n", len(g), g.segment.value_counts(normalize=True).round(3).to_dict())
    print("  actions", g.action.value_counts().to_dict())
    print("  avg benefit spend per RECOGNIZE", round(np.mean(sp), 2),
          "| habit-exposed annual revenue SAR", round((he.monthly_revenue_sar * 12).sum()),
          "share", round(he.monthly_revenue_sar.sum() / g.monthly_revenue_sar.sum(), 3))
print("campaign budget", round(budget), "spent", round(spent, 2))
X = d.set_index("customer_id")
for cid in P:
    r = X.loc[cid]
    print(cid, r.line_type, r.segment, round(r.LSS), round(r.VDS), round(r.gap), r.action, r.priority, picks.get(cid))

# ---------------- ACCEPTANCE TESTS ----------------
assert X.loc["C0001", "segment"] == "HABIT_EXPOSED" and X.loc["C0001", "priority"] == "HIGH"
assert picks["C0001"] == (["PLAN_FIT_ADVICE", "TENURE_MILESTONE", "DATA_BOOST_2GB_7D"], 0.55)
assert X.loc["C0002", "action"] == "NO_ACTION" and X.loc["C0002", "segment"] == "VALUE_LOYAL"
assert X.loc["C0003", "action"] == "NO_CONTACT"
assert X.loc["C0004", "priority"] == "URGENT" and X.loc["C0004", "action"] == "RECOGNIZE"
assert X.loc["C0005", "action"] == "DEFER"
assert X.loc["C0006", "action"] == "ROUTE_TO_CRM"
assert X.loc["C0007", "action"] == "SERVICE_RECOVERY" and "C0007" not in picks
assert X.loc["P0001", "segment"] == "HABIT_EXPOSED" and X.loc["P0001", "priority"] == "URGENT"
assert picks["P0001"] == (["RENEWAL_PLAN_REVIEW", "TENURE_MILESTONE", "STREAMING_TRIAL_30D"], 4.05)
assert X.loc["P0002", "priority"] == "HIGH" and X.loc["P0002", "action"] == "RECOGNIZE"
assert picks["P0002"] == (["TENURE_MILESTONE", "STREAMING_TRIAL_30D", "VALUE_SUMMARY"], 4.07)
assert spent <= budget
assert all(sum(1 for b in v[0] if COST[b] > .10) <= 1 for v in picks.values())
assert all(c <= .10 * 3 for k, (b, c) in picks.items() if X.loc[k, "action"] == "MAINTAIN")
print("ALL PERSONA CHECKS PASSED")
