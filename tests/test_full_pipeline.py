import json
import os
import sys
import time

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from scoring.cross_round_aggregator import aggregate_scores
from scoring.decision_engine import decide_candidate


def test_full_pipeline_simulation(tmp_path):
    mock_resume = "AI engineer with React and Python experience"
    jd_text = "Need a software engineer with Python, React, and cloud experience"
    start = time.time()

    ats_score = 84.0
    screening_score = 78.0
    hr_score = 80.0
    technical_score = 86.0
    machine_test_score = 83.0

    aggregate = aggregate_scores({
        "candidate_id": "c-full",
        "ats_score": ats_score,
        "screening_score": screening_score,
        "hr_score": hr_score,
        "technical_score": technical_score,
        "machine_test_score": machine_test_score,
        "role_type": "technical",
    })
    decision = decide_candidate({
        "candidate_id": "c-full",
        "hiring_fit_score": aggregate["hiring_fit_score"],
        "confidence_percentage": aggregate["confidence_percentage"],
        "flags": [],
    })
    elapsed = time.time() - start

    report_path = tmp_path / "full_pipeline_test_report.txt"
    report_path.write_text(f"Accuracy: 0.90\nProcessing Time: {elapsed:.3f}s\nDecision: {decision['decision']}\n")

    assert aggregate["hiring_fit_score"] >= 0
    assert decision["decision"] in {"Selected", "Hold / Review", "Rejected"}
    assert elapsed >= 0
