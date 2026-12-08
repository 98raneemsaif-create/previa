"""Append-only event log (Section 9.3): timestamp, customer_id, event_type, payload_json."""
from __future__ import annotations

import csv
import json
from datetime import datetime, timezone
from pathlib import Path

EVENT_TYPES = {"SERVICE_RECOVERY_SENT", "DECISION_MADE", "OFFER_SHOWN", "BENEFIT_CHOSEN",
               "FEEDBACK_GIVEN", "INVITE_SHOWN", "INVITE_SENT", "OPT_OUT"}
FIELDS = ["timestamp", "customer_id", "event_type", "payload_json"]


def log_event(path: str | Path, customer_id: str, event_type: str, payload: dict | None = None) -> dict:
    if event_type not in EVENT_TYPES:
        raise ValueError(f"unknown event_type: {event_type}")
    row = {"timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"), "customer_id": customer_id,
           "event_type": event_type, "payload_json": json.dumps(payload or {}, ensure_ascii=False)}
    path = Path(path)
    new = not path.exists()
    with path.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            w.writeheader()
        w.writerow(row)
    return row
