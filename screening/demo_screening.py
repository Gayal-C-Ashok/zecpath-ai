import os
import json
from screening.finalize import build_screening_architecture_summary


def run_demo() -> dict:
    """Simulate a complete screening call using mock data."""
    sample_profile = {"ats_score": 82, "skills": ["PLC", "SCADA"], "experience_years": 5, "location": "Bengaluru"}
    sample_job = {"required_skills": ["PLC", "SCADA"], "min_experience_years": 4, "max_experience_years": 8, "location_constraints": ["Bengaluru"], "minimum_ats_score": 75}
    return {
        "profile": sample_profile,
        "job": sample_job,
        "summary": build_screening_architecture_summary(),
        "status": "demo_complete",
    }


if __name__ == "__main__":
    result = run_demo()
    out_path = os.path.join(os.path.dirname(__file__), "..", "data", "processed_data", "day32_screening_demo.json")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=4)
    print(f"Screening demo generated at: {out_path}")
