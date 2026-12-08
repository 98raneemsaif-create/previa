"""Advocacy gate (Section 6.9): invite only if score >= 9, the customer opts in, and no invite in 90 days.
The referrer gets nothing conditional on the referral."""
from __future__ import annotations

from . import config as C


def advocacy_status(score: int | None, opt_in: bool, recent_invite: bool = False) -> str:
    if recent_invite:
        return "RECENT_INVITE"
    if score is not None and score >= C.ADVOCACY_MIN_SCORE and opt_in:
        return "ELIGIBLE"
    return "NOT_ELIGIBLE_YET"


def invite_table() -> dict[str, str]:
    """Lookup used by the prototype: key '<score>:<opt_in>' -> status."""
    return {f"{s}:{str(o).lower()}": advocacy_status(s, o) for s in range(0, 11) for o in (False, True)}
