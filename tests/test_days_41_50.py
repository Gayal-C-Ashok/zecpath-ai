import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from scoring.unified_scorer import calculate_unified_score
from interview.stability_fixes import stabilize_hr_scoring, improve_follow_up_logic, clean_transcript
from technical.tech_scorer import score_technical_answer
from technical.behavioral_ai import score_behavioral_signals
from technical.malpractice_detector import detect_malpractice
from machine_test.machine_test_design import evaluate_machine_test


def test_calculate_unified_score_returns_weighted_breakdown():
    result = calculate_unified_score(82.0, 76.0, 78.0, 85.0, 88.0, role_type="technical")
    assert result["hiring_fit_score"] >= 0
    assert result["weights"]["technical"] > 0


def test_stability_fixes_clamp_and_followup_rules():
    assert stabilize_hr_scoring(140.0) == 100.0
    assert improve_follow_up_logic("q1", "short", 2, {})["should_follow_up"] is False
    assert "worked" in clean_transcript("Um, I worked on projects.").lower()


def test_technical_scorer_returns_breakdown():
    result = score_technical_answer("I used React and Node.js in a production project because the team needed a scalable API.", question_type="scenario", difficulty="medium")
    assert result["total_score"] <= 100
    assert result["reasoning"] >= 0


def test_behavioral_ai_scores_signals():
    result = score_behavioral_signals({"distraction_events": 3, "focus_loss_seconds": 12, "nervous_gestures": 2})
    assert result["behavioral_score"] <= 100
    assert result["flags"]


def test_malpractice_detector_flags_risk():
    result = detect_malpractice({"tab_switches": 4, "focus_loss_seconds": 12, "external_voice_detections": 3})
    assert result["risk_level"] in {"Medium", "High"}
    assert result["integrity_score"] <= 100


def test_machine_test_evaluation_weights_metrics():
    result = evaluate_machine_test({"correctness": 88.0, "efficiency": 76.0, "quality": 82.0, "approach": 80.0})
    assert result["machine_test_score"] <= 100
    assert result["weights"]["correctness"] > 0
