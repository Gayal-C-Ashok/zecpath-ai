import json
import os
from typing import Any, Dict, List

from utils.logger import logger


def generate_summary(hr_score: float, communication_score: float, confidence_score: float, aptitude_score: float, risks: List[str]) -> Dict[str, Any]:
    """Generate a recruiter-friendly summary from interview metrics."""
    strengths = []
    weaknesses = []
    if hr_score >= 75:
        strengths.append("Strong overall interview performance")
    if communication_score >= 75:
        strengths.append("Strong communication")
    if aptitude_score >= 70:
        strengths.append("Good problem-solving")
    if confidence_score < 60:
        weaknesses.append("Low confidence in structured responses")
    if communication_score < 70:
        weaknesses.append("Communication needs improvement")
    if hr_score < 70:
        weaknesses.append("Needs better alignment with role expectations")
    if not weaknesses:
        weaknesses.append("Needs more evidence in leadership or role-specific scenarios")

    summary = "Candidate is a strong fit for technical roles with solid communication and problem-solving potential, but may need support in leadership situations."
    return {
        "hr_score": round(hr_score, 2),
        "communication_score": round(communication_score, 2),
        "confidence_score": round(confidence_score, 2),
        "aptitude_score": round(aptitude_score, 2),
        "strengths": strengths,
        "weaknesses": weaknesses,
        "risks": risks,
        "summary": summary,
    }


if __name__ == "__main__":
    result = generate_summary(82.0, 78.0, 70.0, 74.0, ["Salary expectation mismatch"])
    out_path = os.path.join(os.path.dirname(__file__), "..", "data", "processed_data", "day39_hr_summary_report.json")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=4)
    print(f"Day 39 sample generated at: {out_path}")
