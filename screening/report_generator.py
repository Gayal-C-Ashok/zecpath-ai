import json
import os
from typing import Any, Dict, List

from utils.logger import logger


def generate_screening_report(eligibility: Dict[str, Any], scoring: Dict[str, Any], confidence: Dict[str, Any]) -> Dict[str, Any]:
    """Create a structured screening report summarizing eligibility, score, and confidence."""
    decision = eligibility.get("decision", "Review")
    total_score = scoring.get("total_score", 0.0)
    confidence_score = confidence.get("confidence_score", 0.0)

    if decision == "Eligible" and total_score >= 75 and confidence_score >= 70:
        status = "Proceed"
    elif decision == "Rejected" or total_score < 50:
        status = "Reject"
    else:
        status = "Review"

    return {
        "status": status,
        "decision": decision,
        "total_score": round(total_score, 2),
        "confidence_score": round(confidence_score, 2),
        "summary": f"Candidate {decision.lower()} with a screening score of {round(total_score, 2)} and confidence {round(confidence_score, 2)}.",
    }


if __name__ == "__main__":
    sample = generate_screening_report(
        {"decision": "Eligible"},
        {"total_score": 82.0},
        {"confidence_score": 78.0},
    )
    root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    output_dir = os.path.join(root_dir, "data", "processed_data")
    os.makedirs(output_dir, exist_ok=True)
    out_path = os.path.join(output_dir, "day28_screening_report_sample.json")
    with open(out_path, "w", encoding="utf-8") as handle:
        json.dump(sample, handle, indent=4)
    print(f"Day 28 sample generated at: {out_path}")