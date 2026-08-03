import json
import os
import sys
from typing import Any, Dict, List

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from screening.confidence_analyzer import analyze_confidence
from screening.conversation_flow import next_question
from screening.eligibility_engine import evaluate_eligibility
from screening.intent_classifier import classify_answer
from screening.report_generator import generate_screening_report
from screening.screening_scorer import score_answers
from screening.stt_cleaner import clean_raw_transcript
from utils.logger import logger


def run_screening_demo(profile: Dict[str, Any], job: Dict[str, Any], answers: List[Dict[str, Any]], question_bank: List[Dict[str, Any]], raw_transcript: str) -> Dict[str, Any]:
    """Run a simplified screening pipeline over candidate answers and transcript text."""
    cleaned = clean_raw_transcript(raw_transcript)
    eligibility = evaluate_eligibility(profile, job)
    scoring = score_answers(answers, question_bank)

    classifications = [classify_answer(item.get("answer", "")) for item in answers]
    confidence_scores = [analyze_confidence(item.get("answer", "")) for item in answers]
    average_confidence = round(sum(item["confidence_score"] for item in confidence_scores) / max(1, len(confidence_scores)), 2) if confidence_scores else 0.0

    report = generate_screening_report(eligibility, scoring, {"confidence_score": average_confidence})
    state = {"completed_questions": [item.get("question_id") for item in answers if item.get("question_id")]}
    flow = next_question(state, question_bank)

    return {
        "cleaned_transcript": cleaned,
        "eligibility": eligibility,
        "scoring": scoring,
        "classifications": classifications,
        "average_confidence": average_confidence,
        "report": report,
        "conversation_flow": flow,
    }


if __name__ == "__main__":
    profile = {"ats_score": 78, "skills": ["PLC", "SCADA"], "experience_years": 5, "location": "Bengaluru"}
    job = {
        "required_skills": ["PLC", "SCADA", "CMMS"],
        "min_experience_years": 4,
        "max_experience_years": 8,
        "location_constraints": ["Bengaluru"],
        "minimum_ats_score": 75,
    }
    answers = [
        {"question_id": "q1", "answer": "I have five years of PLC experience.", "category": "experience"},
        {"question_id": "q2", "answer": "I can work in Bengaluru.", "category": "location"},
    ]
    question_bank = [
        {"id": "q1", "category": "experience", "mandatory": True, "scoring_importance": 0.8},
        {"id": "q2", "category": "location", "mandatory": True, "scoring_importance": 0.2},
    ]
    raw_transcript = "Um, I have five years of PLC experience and I can work in Bengaluru."
    result = run_screening_demo(profile, job, answers, question_bank, raw_transcript)
    output_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "processed_data"))
    os.makedirs(output_dir, exist_ok=True)
    out_path = os.path.join(output_dir, "day30_screening_runner_sample.json")
    try:
        with open(out_path, "w", encoding="utf-8") as handle:
            json.dump(result, handle, indent=4)
    except OSError:
        fallback_dir = os.path.abspath(os.path.join(os.getcwd(), "data", "processed_data"))
        os.makedirs(fallback_dir, exist_ok=True)
        fallback_path = os.path.join(fallback_dir, "day30_screening_runner_sample.json")
        with open(fallback_path, "w", encoding="utf-8") as handle:
            json.dump(result, handle, indent=4)
        out_path = fallback_path
    print(f"Day 30 sample generated at: {out_path}")