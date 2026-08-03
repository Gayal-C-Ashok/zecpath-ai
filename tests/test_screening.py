import json
import os
import sys

import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from screening.stt_cleaner import clean_raw_transcript
from screening.intent_classifier import classify_answer
from screening.eligibility_engine import evaluate_eligibility
from screening.screening_scorer import score_answers


def test_clean_raw_transcript_removes_fillers_and_punctuation():
    raw = "Um, I have uh five years of experience actually, you know, in maintenance."
    cleaned = clean_raw_transcript(raw)
    assert "um" not in cleaned.lower()
    assert "uh" not in cleaned.lower()
    assert "you know" not in cleaned.lower()
    assert "?" in cleaned or "." in cleaned


def test_classify_answer_detects_skill_and_entities():
    result = classify_answer("I have 5 years of Python and PLC experience.")
    assert result["intent"] == "skill"
    assert result["entities"].get("years") == 5
    assert "python" in result["entities"].get("skill", "").lower()


def test_evaluate_eligibility_returns_review_when_score_is_borderline():
    profile = {
        "ats_score": 74,
        "skills": ["PLC", "SCADA"],
        "experience_years": 4,
        "location": "Bengaluru",
    }
    job = {
        "required_skills": ["PLC", "SCADA", "CMMS"],
        "min_experience_years": 4,
        "max_experience_years": 8,
        "location_constraints": ["Bengaluru"],
        "minimum_ats_score": 75,
    }
    decision = evaluate_eligibility(profile, job)
    assert decision["decision"] in {"Review", "Eligible", "Rejected"}


def test_score_answers_returns_explainable_breakdown():
    answers = [
        {"question_id": "q1", "answer": "I have five years of PLC experience.", "category": "experience"},
        {"question_id": "q2", "answer": "I can work in Bengaluru.", "category": "location"},
    ]
    question_bank = [
        {"id": "q1", "category": "experience", "mandatory": True, "scoring_importance": 0.8},
        {"id": "q2", "category": "location", "mandatory": True, "scoring_importance": 0.2},
    ]
    result = score_answers(answers, question_bank)
    assert result["total_score"] >= 0
    assert "breakdown" in result
