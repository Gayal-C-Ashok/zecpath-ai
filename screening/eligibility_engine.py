import json
import os
from typing import Any, Dict, List

from utils.logger import logger


def evaluate_eligibility(candidate_profile: Dict[str, Any], job_requirements: Dict[str, Any]) -> Dict[str, Any]:
    """Return an eligibility decision for a candidate profile against a job requirement."""
    ats_score = float(candidate_profile.get("ats_score", 0))
    candidate_skills = {str(skill).lower() for skill in candidate_profile.get("skills", [])}
    required_skills = {str(skill).lower() for skill in job_requirements.get("required_skills", [])}
    experience_years = float(candidate_profile.get("experience_years", 0))
    min_exp = float(job_requirements.get("min_experience_years", 0))
    max_exp = float(job_requirements.get("max_experience_years", 999))
    location = str(candidate_profile.get("location", "")).lower()
    location_constraints = [str(item).lower() for item in job_requirements.get("location_constraints", [])]

    min_ats = float(job_requirements.get("minimum_ats_score", 75))
    matched_required_skills = len(required_skills & candidate_skills)
    skill_ratio = matched_required_skills / len(required_skills) if required_skills else 1.0

    if ats_score < min_ats - 10:
        decision = "Rejected"
        reason = "ATS score below minimum threshold"
    elif not (min_exp <= experience_years <= max_exp):
        decision = "Rejected"
        reason = "Experience outside allowed range"
    elif location_constraints and location not in location_constraints:
        decision = "Review"
        reason = "Location does not match stated constraint"
    elif skill_ratio < 0.5:
        decision = "Review"
        reason = "Insufficient mandatory skill overlap"
    elif ats_score >= min_ats:
        decision = "Eligible"
        reason = "Meets minimum ATS score and skill requirements"
    else:
        decision = "Review"
        reason = "Borderline fit"

    return {
        "decision": decision,
        "reason": reason,
        "ats_score": ats_score,
        "skill_overlap_ratio": round(skill_ratio, 2),
        "experience_years": experience_years,
    }


if __name__ == "__main__":
    sample_profile = {
        "ats_score": 78,
        "skills": ["PLC", "SCADA", "CMMS"],
        "experience_years": 5,
        "location": "Bengaluru",
    }
    sample_job = {
        "required_skills": ["PLC", "SCADA", "CMMS"],
        "min_experience_years": 4,
        "max_experience_years": 8,
        "location_constraints": ["Bengaluru"],
        "minimum_ats_score": 75,
    }
    result = evaluate_eligibility(sample_profile, sample_job)
    out_path = os.path.join(os.path.dirname(__file__), "..", "data", "processed_data", "day21_eligibility_sample.json")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=4)
    print(f"Day 21 sample generated at: {out_path}")