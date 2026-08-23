import json
import os
import sys
import tempfile
from datetime import datetime
from typing import Any, Dict, List

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from utils.logger import logger


def write_audit_log(candidate_id: str, user_id: str, action: str, details: Dict[str, Any]) -> Dict[str, Any]:
    """Write a structured audit entry for hiring workflow actions."""
    log_entry = {
        "candidate_id": candidate_id,
        "user_id": user_id,
        "action": action,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "details": details,
    }
    return log_entry


def build_retention_policy() -> Dict[str, Any]:
    """Define retention and deletion policy for key data classes."""
    return {
        "resumes_transcripts": {"retention_period_months": 6, "action": "auto-delete"},
        "scores_decisions": {"retention_period_months": 24, "action": "archive_anonymized"},
        "audio_video": {"retention_period_months": 3, "action": "auto-delete"},
    }


if __name__ == "__main__":
    sample = write_audit_log("c1", "u1", "DECISION_MADE", {"decision": "Selected"})
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    preferred_path = os.path.abspath(os.path.join(base_dir, "data", "processed_data", "day55_audit_log_sample.json"))
    try:
        os.makedirs(os.path.dirname(preferred_path), exist_ok=True)
        with open(preferred_path, "w", encoding="utf-8") as handle:
            json.dump([sample], handle, indent=4)
        out_path = preferred_path
    except OSError:
        fallback_dir = os.path.join(tempfile.gettempdir(), "zecpath_demo_outputs")
        os.makedirs(fallback_dir, exist_ok=True)
        out_path = os.path.join(fallback_dir, "day55_audit_log_sample.json")
        with open(out_path, "w", encoding="utf-8") as handle:
            json.dump([sample], handle, indent=4)
    logger.info("Day 55 audit log sample generated at %s", out_path)
    print(f"Day 55 audit log sample generated at: {out_path}")
