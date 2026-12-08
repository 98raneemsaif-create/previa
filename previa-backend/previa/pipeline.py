"""End-to-end batch: generate -> score -> decide -> records.

Percentile scores need the whole population, so the engine always runs as a batch and
the results are exported to files that the prototype reads.
"""
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from .datagen import generate
from .decision import decide_all
from .reasons import guardrails, reason_codes
from .scoring import compute_scores
from .tags import need_tags

PRIORITY_ORDER = {"URGENT": 0, "HIGH": 1, "NONE": 2}


@dataclass
class RunResult:
    df: pd.DataFrame
    picks: dict
    budget: float
    spent: float


def run(df: pd.DataFrame | None = None) -> RunResult:
    raw = generate() if df is None else df
    decided, picks, budget, spent = decide_all(compute_scores(raw))
    decided["need_tags"] = decided.apply(lambda r: sorted(need_tags(r)), axis=1)
    decided["reason_codes"] = decided.apply(reason_codes, axis=1)
    decided["guardrails"] = decided.apply(guardrails, axis=1)
    decided["options"] = decided.customer_id.map(lambda c: picks.get(c, ([], 0.0))[0])
    decided["cost"] = decided.customer_id.map(lambda c: picks.get(c, ([], 0.0))[1])
    # Queue order: URGENT, HIGH, rest; value gap desc then revenue desc. Gap is rounded to 8 decimals
    # first so float noise (76.60000000000001 vs 76.6) never breaks a tie.
    decided["_p"] = decided.priority.map(PRIORITY_ORDER)
    decided["_g"] = decided.gap.round(8)
    decided = (decided.sort_values(["_p", "_g", "monthly_revenue_sar"], ascending=[True, False, False],
                                   kind="mergesort").drop(columns=["_p", "_g"]).reset_index(drop=True))
    return RunResult(decided, picks, budget, spent)
