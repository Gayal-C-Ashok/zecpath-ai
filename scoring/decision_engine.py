import json
import os
import sys
import tempfile
from typing import Any, Dict, List

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from utils.logger import logger


def decide_candidate(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Apply rule-based and score-based logic to create a hiring decision."""
    score = float(payload.get("hiring_fit_score", 0.0))
    confidence = float(payload.get("confidence_percentage", 0.0))
    flags = payload.get("flags", []) or []

    if score >= 80 and confidence >= 70 and not flags:
        decision = "Selected"
        reason = "Strong overall profile with low risk indicators."
    elif score >= 60 and confidence >= 50:
        decision = "Hold / Review"
        reason = "Promising profile but needs additional review."
    else:
        decision = "Rejected"
        reason = "Profile does not meet the required hiring threshold."

    if flags:
        confidence = max(0.0, confidence - len(flags) * 4.0)

    return {
        "candidate_id": payload.get("candidate_id", "unknown"),
        "decision": decision,
        "reason": reason,
        "confidence": round(confidence, 2),
        "flags": flags,
    }


if __name__ == "__main__":
    sample = decide_candidate({
        "candidate_id": "c1",
        "hiring_fit_score": 83.0,
        "confidence_percentage": 74.0,
        "flags": ["Low focus"],
    })
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    preferred_path = os.path.abspath(os.path.join(base_dir, "data", "processed_data", "day52_decision_sample.json"))
    try:
        os.makedirs(os.path.dirname(preferred_path), exist_ok=True)
        with open(preferred_path, "w", encoding="utf-8") as handle:
            json.dump(sample, handle, indent=4)
        out_path = preferred_path
    except OSError:
        fallback_dir = os.path.join(tempfile.gettempdir(), "zecpath_demo_outputs")
        os.makedirs(fallback_dir, exist_ok=True)
        out_path = os.path.join(fallback_dir, "day52_decision_sample.json")
        with open(out_path, "w", encoding="utf-8") as handle:
            json.dump(sample, handle, indent=4)
    logger.info("Day 52 sample generated at %s", out_path)
    print(f"Day 52 sample generated at: {out_path}")
