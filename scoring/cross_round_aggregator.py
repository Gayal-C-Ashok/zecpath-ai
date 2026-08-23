import json
import os
import sys
import tempfile
from typing import Any, Dict, List

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from utils.logger import logger


def aggregate_scores(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Aggregate ATS, screening, HR, technical, and machine test scores into one hiring fit score."""
    role_type = payload.get("role_type", "technical")
    weights = {
        "technical": {"ats": 0.15, "screening": 0.10, "hr": 0.15, "technical": 0.30, "machine_test": 0.30},
        "non_technical": {"ats": 0.20, "screening": 0.15, "hr": 0.30, "technical": 0.15, "machine_test": 0.20},
    }
    selected = weights.get(role_type, weights["technical"])

    component_scores = {
        "ats": max(0.0, min(100.0, float(payload.get("ats_score", 0.0)))),
        "screening": max(0.0, min(100.0, float(payload.get("screening_score", 0.0)))),
        "hr": max(0.0, min(100.0, float(payload.get("hr_score", 0.0)))),
        "technical": max(0.0, min(100.0, float(payload.get("technical_score", 0.0)))),
        "machine_test": max(0.0, min(100.0, float(payload.get("machine_test_score", 0.0)))),
    }

    missing_rounds = [name for name, value in component_scores.items() if value <= 0]
    if missing_rounds:
        for name in missing_rounds:
            component_scores[name] = 0.0

    total_score = sum(component_scores[name] * selected[name] for name in selected)
    confidence = max(0.0, min(100.0, 60.0 + (sum(component_scores.values()) / len(component_scores)) * 0.3))

    breakdown = [
        {"component": "ATS", "score": round(component_scores["ats"], 2), "weight": selected["ats"]},
        {"component": "Screening", "score": round(component_scores["screening"], 2), "weight": selected["screening"]},
        {"component": "HR", "score": round(component_scores["hr"], 2), "weight": selected["hr"]},
        {"component": "Technical", "score": round(component_scores["technical"], 2), "weight": selected["technical"]},
        {"component": "Machine Test", "score": round(component_scores["machine_test"], 2), "weight": selected["machine_test"]},
    ]

    return {
        "candidate_id": payload.get("candidate_id", "unknown"),
        "role_type": role_type,
        "hiring_fit_score": round(total_score, 2),
        "confidence_percentage": round(confidence, 2),
        "weights": selected,
        "component_scores": component_scores,
        "breakdown": breakdown,
        "missing_rounds": missing_rounds,
    }


if __name__ == "__main__":
    sample = aggregate_scores({
        "candidate_id": "c1",
        "ats_score": 82.0,
        "screening_score": 76.0,
        "hr_score": 78.0,
        "technical_score": 85.0,
        "machine_test_score": 88.0,
        "role_type": "technical",
    })
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    preferred_path = os.path.abspath(os.path.join(base_dir, "data", "processed_data", "day51_cross_round_score_sample.json"))
    try:
        os.makedirs(os.path.dirname(preferred_path), exist_ok=True)
        with open(preferred_path, "w", encoding="utf-8") as handle:
            json.dump(sample, handle, indent=4)
        out_path = preferred_path
    except OSError:
        fallback_dir = os.path.join(tempfile.gettempdir(), "zecpath_demo_outputs")
        os.makedirs(fallback_dir, exist_ok=True)
        out_path = os.path.join(fallback_dir, "day51_cross_round_score_sample.json")
        with open(out_path, "w", encoding="utf-8") as handle:
            json.dump(sample, handle, indent=4)
    logger.info("Day 51 sample generated at %s", out_path)
    print(f"Day 51 sample generated at: {out_path}")
