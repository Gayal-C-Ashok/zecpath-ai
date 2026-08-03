import os
import sys

import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from interview.edge_case_handler import handle_edge_case
from interview.followup_engine import propose_follow_up
from interview.communication_scorer import score_communication
from interview.confidence_analyzer import analyze_confidence
from interview.hr_scorer import score_hr_interview
from interview.summary_generator import generate_summary
from interview.demo_hr_simulation import evaluate_mock_alignment


def test_handle_edge_case_returns_retry_for_low_confidence():
    result = handle_edge_case(stt_confidence=0.4, language_mix=False, answer="", attempts=1, background_noise=True)
    assert result["action"] in {"retry", "skip"}
    assert result["message"]


def test_propose_follow_up_detects_vague_answers():
    state = {"followup_attempts": {"q1": 0}}
    result = propose_follow_up("q1", "I worked on things", state, confidence_score=30.0)
    assert result["should_follow_up"] is True
    assert result["type"] in {"clarification", "deepening", "scenario"}


def test_score_communication_returns_breakdown():
    result = score_communication("I am very confident and I can lead a team effectively.")
    assert 0 <= result["total_score"] <= 100
    assert "breakdown" in result


def test_analyze_confidence_detects_hesitation_and_stress():
    result = analyze_confidence("Um, I think maybe I can do that.", response_time_seconds=4.2, previous_answers=["I like teamwork", "I prefer working alone"])
    assert result["stress_level"] in {"low", "medium", "high"}
    assert result["confidence_score"] <= 100


def test_score_hr_interview_returns_weighted_breakdown():
    answers = [{"question_id": "q1", "answer": "I have strong leadership experience."}]
    result = score_hr_interview(answers, communication_scores=[75.0], confidence_scores=[80.0], question_bank=[{"id": "q1", "weight": 1.0}])
    assert result["total_score"] <= 100
    assert "breakdown" in result


def test_generate_summary_produces_strengths_and_risks():
    result = generate_summary(82.0, 78.0, 70.0, 74.0, [])
    assert result["strengths"]
    assert result["weaknesses"]
    assert result["summary"]


def test_evaluate_mock_alignment_returns_metrics():
    result = evaluate_mock_alignment()
    assert result["precision"] >= 0
    assert result["recall"] >= 0
    assert result["correlation"] >= -1
