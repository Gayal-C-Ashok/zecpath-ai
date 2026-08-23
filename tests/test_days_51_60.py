import json
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from reporting.hiring_report_generator import generate_hiring_report
from scoring.cross_round_aggregator import aggregate_scores
from scoring.decision_engine import decide_candidate
from scoring.optimization_tuner import optimize_scoring
from security.audit_trail import write_audit_log, build_retention_policy
from security.governance import evaluate_access
from utils.stabilizer import stabilize_payload
from utils.performance_tuner import benchmark_performance


def test_cross_round_aggregator_returns_score_and_breakdown():
    payload = {
        "ats_score": 82.0,
        "screening_score": 76.0,
        "hr_score": 78.0,
        "technical_score": 85.0,
        "machine_test_score": 88.0,
        "role_type": "technical",
    }
    result = aggregate_scores(payload)
    assert result["hiring_fit_score"] >= 0
    assert result["confidence_percentage"] >= 0
    assert result["breakdown"][0]["component"] == "ATS"


def test_decision_engine_returns_reasonable_decision():
    result = decide_candidate({"hiring_fit_score": 83.0, "confidence_percentage": 74.0, "flags": []})
    assert result["decision"] in {"Selected", "Hold / Review", "Rejected"}
    assert result["confidence"] >= 0


def test_hiring_report_generator_creates_json_and_text():
    result = generate_hiring_report({"candidate_id": "c1", "ats_score": 82.0, "screening_score": 76.0, "hr_score": 78.0, "technical_score": 85.0, "machine_test_score": 88.0})
    assert "summary" in result
    assert "strengths" in result
    assert result["recommendation"] in {"Selected", "Hold / Review", "Rejected"}


def test_optimization_tuner_returns_metrics():
    report = optimize_scoring([{"shortlisted": True, "actual": False}, {"shortlisted": False, "actual": True}], 70.0, 55.0)
    assert report["precision"] >= 0
    assert report["f1_score"] >= 0


def test_governance_and_audit_logs_are_structured():
    log = write_audit_log("c1", "u1", "DECISION_MADE", {"decision": "Selected"})
    assert log["candidate_id"] == "c1"
    policy = build_retention_policy()
    assert policy["resumes_transcripts"]["retention_period_months"] > 0
    access = evaluate_access("recruiter", "job-1", "c1")
    assert access in {"allowed", "denied"}


def test_stabilizer_clamps_and_handles_json():
    payload = stabilize_payload({"ats_score": 150.0, "screening_score": -10.0, "answers": ["x"]})
    assert payload["ats_score"] <= 100
    assert payload["screening_score"] >= 0


def test_performance_tuner_builds_benchmark_summary():
    summary = benchmark_performance(100, 1.0, 500, 2.0)
    assert summary["target_met"] is True
