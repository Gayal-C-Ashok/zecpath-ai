import json
import os
import sys
import tempfile
from typing import Any, Dict, List

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from utils.logger import logger


def normalize_score(value: float, minimum: float = 0.0, maximum: float = 100.0) -> float:
    """Clamp and normalize a score into the 0-100 range."""
    return round(max(minimum, min(maximum, value)), 2)


def calculate_unified_score(
    ats_score: float,
    screening_score: float,
    hr_score: float,
    technical_score: float,
    machine_test_score: float,
    role_type: str = "technical",
) -> Dict[str, Any]:
    """Combine all evaluation rounds into a hiring fit score with explainable breakdown."""
    weights = {
        "technical": {"ats": 0.15, "screening": 0.10, "hr": 0.15, "technical": 0.30, "machine_test": 0.30},
        "non_technical": {"ats": 0.20, "screening": 0.15, "hr": 0.30, "technical": 0.15, "machine_test": 0.20},
    }
    selected = weights.get(role_type, weights["technical"])

    normalized = {
        "ats": normalize_score(ats_score),
        "screening": normalize_score(screening_score),
        "hr": normalize_score(hr_score),
        "technical": normalize_score(technical_score),
        "machine_test": normalize_score(machine_test_score),
    }

    total_score = (
        normalized["ats"] * selected["ats"]
        + normalized["screening"] * selected["screening"]
        + normalized["hr"] * selected["hr"]
        + normalized["technical"] * selected["technical"]
        + normalized["machine_test"] * selected["machine_test"]
    )

    breakdown = [
        {"component": "ATS", "score": normalized["ats"], "weight": selected["ats"]},
        {"component": "Screening", "score": normalized["screening"], "weight": selected["screening"]},
        {"component": "HR", "score": normalized["hr"], "weight": selected["hr"]},
        {"component": "Technical", "score": normalized["technical"], "weight": selected["technical"]},
        {"component": "Machine Test", "score": normalized["machine_test"], "weight": selected["machine_test"]},
    ]

    return {
        "hiring_fit_score": round(total_score, 2),
        "role_type": role_type,
        "weights": selected,
        "component_scores": normalized,
        "breakdown": breakdown,
    }


if __name__ == "__main__":
    result = calculate_unified_score(82.0, 76.0, 78.0, 85.0, 88.0, role_type="technical")
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    preferred_path = os.path.abspath(os.path.join(base_dir, "data", "processed_data", "day41_unified_score_sample.json"))
    try:
        os.makedirs(os.path.dirname(preferred_path), exist_ok=True)
        with open(preferred_path, "w", encoding="utf-8") as handle:
            json.dump(result, handle, indent=4)
        out_path = preferred_path
    except OSError:
        fallback_dir = os.path.join(tempfile.gettempdir(), "zecpath_demo_outputs")
        os.makedirs(fallback_dir, exist_ok=True)
        out_path = os.path.join(fallback_dir, "day41_unified_score_sample.json")
        with open(out_path, "w", encoding="utf-8") as handle:
            json.dump(result, handle, indent=4)
    print(f"Day 41 sample generated at: {out_path}")
