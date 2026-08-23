import json
import os
import sys
import tempfile
from typing import Any, Dict, List

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from utils.logger import logger


def generate_hiring_report(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Build a recruiter-friendly hiring report from candidate evaluation data."""
    ats_score = float(payload.get("ats_score", 0.0))
    screening_score = float(payload.get("screening_score", 0.0))
    hr_score = float(payload.get("hr_score", 0.0))
    technical_score = float(payload.get("technical_score", 0.0))
    machine_test_score = float(payload.get("machine_test_score", 0.0))

    strengths = []
    weaknesses = []
    if technical_score >= 80:
        strengths.append("Strong technical execution")
    if hr_score >= 75:
        strengths.append("Good communication and collaboration")
    if machine_test_score >= 80:
        strengths.append("Strong machine-test performance")
    if ats_score < 70:
        weaknesses.append("ATS alignment is below target")
    if screening_score < 70:
        weaknesses.append("Screening performance needs improvement")
    if technical_score < 70:
        weaknesses.append("Technical depth is limited")

    overall_score = round((ats_score * 0.2 + screening_score * 0.15 + hr_score * 0.2 + technical_score * 0.25 + machine_test_score * 0.2), 2)
    recommendation = "Selected" if overall_score >= 80 else "Hold / Review" if overall_score >= 60 else "Rejected"
    summary = (
        "Candidate shows solid technical capability and strong evaluation consistency, "
        "but should be reviewed further if communication or screening confidence is weak."
    )

    return {
        "candidate_id": payload.get("candidate_id", "unknown"),
        "ats_summary": {"score": round(ats_score, 2), "shortlist_status": "shortlisted" if ats_score >= 70 else "not shortlisted"},
        "screening_results": {"score": round(screening_score, 2), "key_answers": payload.get("screening_answers", [])},
        "hr_insights": {"score": round(hr_score, 2), "strengths": strengths[:2], "weaknesses": weaknesses[:2]},
        "technical_performance": {"score": round(technical_score, 2), "skill_breakdown": {"problem_solving": round(technical_score, 2)}},
        "machine_test_results": {"score": round(machine_test_score, 2), "correctness": round(machine_test_score, 2), "efficiency": round(machine_test_score - 5, 2)},
        "behavioral_flags": payload.get("behavioral_flags", []),
        "recommendation": recommendation,
        "strengths": strengths[:3],
        "weaknesses": weaknesses[:3],
        "summary": summary,
    }


if __name__ == "__main__":
    sample = generate_hiring_report({
        "candidate_id": "c1",
        "ats_score": 82.0,
        "screening_score": 76.0,
        "hr_score": 78.0,
        "technical_score": 85.0,
        "machine_test_score": 88.0,
        "screening_answers": ["Strong problem-solving", "Collaborative"],
        "behavioral_flags": ["Low focus"],
    })
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    preferred_json = os.path.abspath(os.path.join(base_dir, "data", "processed_data", "day53_hiring_report_sample.json"))
    preferred_text = os.path.abspath(os.path.join(base_dir, "data", "processed_data", "day53_hiring_report_sample.txt"))
    try:
        os.makedirs(os.path.dirname(preferred_json), exist_ok=True)
        with open(preferred_json, "w", encoding="utf-8") as handle:
            json.dump(sample, handle, indent=4)
        with open(preferred_text, "w", encoding="utf-8") as handle:
            handle.write("Hiring Report\n")
            handle.write("============\n")
            handle.write(f"Recommendation: {sample['recommendation']}\n")
            handle.write(f"Summary: {sample['summary']}\n")
        out_path = preferred_json
    except OSError:
        fallback_dir = os.path.join(tempfile.gettempdir(), "zecpath_demo_outputs")
        os.makedirs(fallback_dir, exist_ok=True)
        out_path = os.path.join(fallback_dir, "day53_hiring_report_sample.json")
        with open(out_path, "w", encoding="utf-8") as handle:
            json.dump(sample, handle, indent=4)
        text_path = os.path.join(fallback_dir, "day53_hiring_report_sample.txt")
        with open(text_path, "w", encoding="utf-8") as handle:
            handle.write("Hiring Report\n")
            handle.write("============\n")
            handle.write(f"Recommendation: {sample['recommendation']}\n")
            handle.write(f"Summary: {sample['summary']}\n")
    logger.info("Day 53 sample generated at %s", out_path)
    print(f"Day 53 sample generated at: {out_path}")
