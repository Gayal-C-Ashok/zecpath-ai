# data/generate_demo_data.py
"""Utility to generate mock demo dataset for Zecpath AI.

Running this script creates a `demo_dataset/` subdirectory under `data/` containing
* candidates.json
* job_descriptions.json
* screening_responses.json
* full_pipeline_data.json

All files are small mock objects suitable for demos and unit‑tests.
"""

import json
import pathlib
from datetime import datetime

BASE_DIR = pathlib.Path(__file__).parent / "demo_dataset"
BASE_DIR.mkdir(parents=True, exist_ok=True)

# 1. candidates.json – 5 mock candidates
candidates = [
    {
        "candidate_id": f"cand_{i+1:03d}",
        "name": f"Candidate {i+1}",
        "profile": "confident" if i == 0 else "hesitant" if i == 1 else "inexperienced" if i == 2 else "overqualified" if i == 3 else "balanced",
        "experience_years": [5, 2, 0.5, 12, 4][i],
        "skills": ["Python", "SQL", "Docker"] if i % 2 == 0 else ["Java", "Kubernetes"],
    }
    for i in range(5)
]

# 2. job_descriptions.json – 2 mock JDs
job_descriptions = [
    {
        "job_id": "job_001",
        "title": "MERN Stack Engineer",
        "required_skills": ["Node.js", "React", "MongoDB", "Express"],
        "seniority": "mid",
        "description": "Develop and maintain MERN applications."
    },
    {
        "job_id": "job_002",
        "title": "General Tech Engineer",
        "required_skills": ["Python", "AWS", "CI/CD"],
        "seniority": "senior",
        "description": "Lead technical initiatives across the stack."
    },
]

# 3. screening_responses.json – mock Q&A per candidate
screening_responses = {
    cand["candidate_id"]: {
        "answers": [
            f"Answer {j+1} for {cand['candidate_id']}" for j in range(3)
        ]
    }
    for cand in candidates
}

# 4. full_pipeline_data.json – pre‑computed scores and decision
full_pipeline = []
for cand in candidates:
    pipeline_entry = {
        "candidate_id": cand["candidate_id"],
        "ats_score": 78,
        "screening_score": 70,
        "hr_score": 75,
        "technical_score": 82,
        "machine_test_score": 68,
        "final_decision": "Selected" if cand["profile"] != "inexperienced" else "Hold/Review",
        "hiring_fit_score": 75,
        "timestamp": datetime.utcnow().isoformat()
    }
    full_pipeline.append(pipeline_entry)

# Write files
(BASE_DIR / "candidates.json").write_text(json.dumps(candidates, indent=2))
(BASE_DIR / "job_descriptions.json").write_text(json.dumps(job_descriptions, indent=2))
(BASE_DIR / "screening_responses.json").write_text(json.dumps(screening_responses, indent=2))
(BASE_DIR / "full_pipeline_data.json").write_text(json.dumps(full_pipeline, indent=2))

print("Demo dataset generated under", BASE_DIR)
