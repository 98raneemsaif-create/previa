"""Exports: decisions.json (Section 9.1 contract), summary.json, prototype payload, HTML injection."""
from __future__ import annotations

import json
import math
from pathlib import Path

import pandas as pd

from . import SPEC_VERSION, __version__
from . import config as C
from .advocacy import invite_table
from .agent import explain, template_texts
from .pipeline import RunResult, run
from .roi import snapshot as roi_snapshot

_INT_FIELDS = ("tenure_months", "contacts_30d", "open_complaints_90d", "days_since_last_recognition",
               "benefits_redeemed_12m", "recognition_events_12m", "data_allowance_gb", "active_days_90d",
               "app_logins_90d", "roaming_days_12m", "contract_months_left")
_BOOL_FIELDS = ("drift_flag", "marketing_consent", "autorenew_flag", "device_installment_flag")
_FLOAT_FIELDS = ("monthly_revenue_sar", "LSS", "VDS", "gap", "benefit_cost_12m", "data_used_gb_30d",
                 "recharge_interval_trend", "bill_ontime_ratio_12m", "recharge_interval_cv_6m",
                 "recharge_amount_cv_6m", "bill_amount_cv_6m", "streaming_share")
# Key order of a prototype record (identical to the shipped demo so the UI needs no change).
_PROTO_ORDER = ["customer_id", "line_type", "tenure_months", "monthly_revenue_sar", "LSS", "VDS", "gap", "segment",
                "priority", "action", "drift_flag", "marketing_consent", "contacts_30d", "open_complaints_90d",
                "days_since_last_recognition", "benefits_redeemed_12m", "recognition_events_12m", "benefit_cost_12m",
                "data_allowance_gb", "data_used_gb_30d", "recharge_interval_trend", "contract_months_left",
                "autorenew_flag", "device_installment_flag", "bill_ontime_ratio_12m", "recharge_interval_cv_6m",
                "recharge_amount_cv_6m", "bill_amount_cv_6m", "active_days_90d", "app_logins_90d", "roaming_days_12m",
                "streaming_share", "experiment_arm", "channel_preference", "options", "cost", "tags", "lparts",
                "vparts", "data_status", "loyalty_strength", "value_delivered", "value_gap", "reason_codes",
                "guardrails", "bill_ontime_display"]


def _isnan(v) -> bool:
    return v is None or (isinstance(v, float) and math.isnan(v)) or (v is pd.NA)


def _score_int(x: float) -> int:
    """Displayed integer score: round to 2 decimals, then Python rounding (matches the shipped UI data)."""
    return int(round(round(float(x), 2)))


def _scalar(k: str, v):
    if _isnan(v):
        return None
    if k in _INT_FIELDS:
        return int(v)
    if k in _BOOL_FIELDS:
        return bool(v)
    if k in _FLOAT_FIELDS:
        return round(float(v), 8)
    return v.item() if hasattr(v, "item") else v


def prototype_records(res: RunResult) -> list[dict]:
    """DATA array consumed by the existing prototype (index.html)."""
    out = []
    for r in res.df.itertuples(index=False):
        row = r._asdict()
        rec = {k: _scalar(k, row.get(k)) for k in _PROTO_ORDER if k in row}
        rec["options"] = list(row["options"])
        rec["cost"] = float(row["cost"]) if row["options"] else 0
        rec["tags"] = list(row["need_tags"])
        rec["lparts"] = [round(float(x), 2) for x in row["lparts"]]
        rec["vparts"] = [round(float(x), 2) for x in row["vparts"]]
        rec["loyalty_strength"] = _score_int(row["LSS"])
        rec["value_delivered"] = _score_int(row["VDS"])
        rec["value_gap"] = _score_int(rec["gap"])
        rec["reason_codes"] = list(row["reason_codes"])
        rec["guardrails"] = list(row["guardrails"])
        rec["bill_ontime_display"] = (None if _isnan(row["bill_ontime_ratio_12m"])
                                      else round(float(row["bill_ontime_ratio_12m"]) * 100, 1))
        out.append({k: rec.get(k) for k in _PROTO_ORDER})
    return out


def _kpis(d: pd.DataFrame) -> dict:
    n = len(d)
    he = d[d.segment == "HABIT_EXPOSED"]
    rec = d[d.action == "RECOGNIZE"]
    budget = C.BUDGET_PER_RECOGNIZE_SAR * len(rec)
    spent = round(float(rec.cost.sum()), 2)
    rev = d.monthly_revenue_sar.round(8)          # same 8-decimal precision as the exported records
    return {
        "customers_analyzed": n,
        "habit_exposed": len(he),
        "habit_exposed_pct": len(he) / n * 100,
        "revenue_on_habit_sar": float((rev[he.index] * 12).sum()),
        "revenue_on_habit_pct": float(rev[he.index].sum() / rev.sum() * 100),
        "urgent": int((d.priority == "URGENT").sum()),
        "service_recovery": int((d.action == "SERVICE_RECOVERY").sum()),
        "consent_blocked": int((d.action == "NO_CONTACT").sum()),
        "budget": {"spent_sar": spent, "budget_sar": int(budget) if budget == int(budget) else budget,
                   "display_pct": spent / budget * 100 if budget else 0.0},
    }


def snapshot(res: RunResult) -> dict:
    """SNAP object consumed by the prototype: KPIs, ROI and the advocacy lookup."""
    d = res.df
    return {
        "kpis": {"all": _kpis(d), "prepaid": _kpis(d[d.line_type == "prepaid"]),
                 "postpaid": _kpis(d[d.line_type == "postpaid"])},
        "roi": {"prepaid": roi_snapshot("prepaid"), "postpaid": roi_snapshot("postpaid")},
        "inviteResponses": invite_table(),
    }


def decision_records(res: RunResult, llm_limit: int = 0) -> list[dict]:
    """One decision record per customer following the Section 9.1 contract.

    The first `llm_limit` eligible customers are explained by Gemini (if enabled); everyone else uses templates.
    """
    out, used = [], 0
    for r in res.df.itertuples(index=False):
        rec = {
            "customer_id": r.customer_id, "line_type": r.line_type, "segment": r.segment,
            "loyalty_strength": _score_int(r.LSS), "value_delivered": _score_int(r.VDS),
            "value_gap": _score_int(round(r.gap, 8)), "drift_flag": bool(r.drift_flag), "priority": r.priority,
            "recommended_action": r.action, "need_tags": list(r.need_tags),
            "recommended_benefits": list(r.options), "benefit_cost_sar": float(r.cost) if r.options else 0.0,
            "decision_reason_codes": list(r.reason_codes), "guardrails": list(r.guardrails),
        }
        use_llm = used < llm_limit and r.action in ("RECOGNIZE", "MAINTAIN", "SERVICE_RECOVERY")
        if use_llm:
            used += 1
        rec.update(explain(rec) if use_llm else template_texts(rec))
        rec.update({"advocacy_status": "NOT_ELIGIBLE_YET", "experiment_arm": r.experiment_arm,
                    "channel_preference": r.channel_preference, "data_status": C.DATA_STATUS})
        out.append(rec)
    return out


def summary(res: RunResult) -> dict:
    d = res.df
    return {
        "version": __version__, "spec": SPEC_VERSION, "data_status": C.DATA_STATUS,
        "population": {"prepaid": int((d.line_type == "prepaid").sum()), "postpaid": int((d.line_type == "postpaid").sum())},
        "segments": d.segment.value_counts().to_dict(), "actions": d.action.value_counts().to_dict(),
        "campaign": {"budget_sar": res.budget, "spent_sar": round(res.spent, 2)},
        "snapshot": snapshot(res),
    }


def _dump(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


def write_all(out_dir: str | Path = "output", data_dir: str | Path = "data", llm_limit: int = 0) -> RunResult:
    out_dir, data_dir = Path(out_dir), Path(data_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    data_dir.mkdir(parents=True, exist_ok=True)
    res = run()
    (out_dir / "decisions.json").write_text(_dump(decision_records(res, llm_limit)), encoding="utf-8")
    (out_dir / "prototype_data.json").write_text(_dump({"DATA": prototype_records(res), "SNAP": snapshot(res)}), encoding="utf-8")
    (out_dir / "summary.json").write_text(json.dumps(summary(res), ensure_ascii=False, indent=2), encoding="utf-8")
    keep = [c for c in res.df.columns if c not in ("lparts", "vparts", "guardrails", "need_tags", "options", "reason_codes")]
    res.df[keep].to_csv(data_dir / "customers.csv", index=False)
    pd.DataFrame([{"benefit_id": b, "name_ar": v[3], "name_en": v[4], "tags": "|".join(sorted(v[0])),
                   "marginal_cost_sar": v[1], "eligibility": v[2] or ""} for b, v in C.CATALOG.items()]
                 ).to_csv(data_dir / "benefit_catalog.csv", index=False)
    return res


def inject_into_html(html_path: str | Path, out_path: str | Path | None = None) -> Path:
    """Replace the embedded DATA and SNAP in the prototype with freshly computed engine output."""
    html_path = Path(html_path)
    s = html_path.read_text(encoding="utf-8")
    start = s.index("const DATA=")
    end = s.index("\nconst catalog=", start)
    res = run()
    new = f"const DATA={_dump(prototype_records(res))};\nconst SNAP={_dump(snapshot(res))};"
    target = Path(out_path) if out_path else html_path
    target.write_text(s[:start] + new + s[end:], encoding="utf-8")
    return target
