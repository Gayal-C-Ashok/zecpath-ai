import json
import os
from typing import Any, Dict, List

from interview.communication_scorer import score_communication
from interview.confidence_analyzer import analyze_confidence
from interview.hr_scorer import score_hr_interview
from interview.summary_generator import generate_summary
from interview.aptitude_engine import score_aptitude
from utils.logger import logger


def evaluate_mock_alignment() -> Dict[str, Any]:
    """Simulate multiple candidate profiles and compare against mock human scores."""
    profiles = [
        {"name": "confident", "answer": "I am confident and I can lead a team effectively.", "response_time": 1.0, "human_score": 85.0},
        {"name": "hesitant", "answer": "Um, I think maybe I can do that.", "response_time": 4.2, "human_score": 58.0},
        {"name": "inexperienced", "answer": "I worked on things and I can learn.", "response_time": 2.5, "human_score": 49.0},
        {"name": "overqualified", "answer": "I have deep expertise and I prefer to mentor others.", "response_time": 1.5, "human_score": 76.0},
    ]

    ai_scores = []
    human_scores = []
    for profile in profiles:
        comm = score_communication(profile["answer"])
        conf = analyze_confidence(profile["answer"], response_time_seconds=profile["response_time"])
        apt = score_aptitude(profile["answer"])
        hr = score_hr_interview(
            [{"question_id": "q1", "answer": profile["answer"]}],
            communication_scores=[comm["total_score"]],
            confidence_scores=[conf["confidence_score"]],
            question_bank=[{"id": "q1", "weight": 1.0}],
        )
        ai_scores.append(hr["total_score"])
        human_scores.append(profile["human_score"])

    precision = sum(1 for ai, human in zip(ai_scores, human_scores) if ai >= human - 10) / max(1, len(ai_scores))
    recall = sum(1 for ai, human in zip(ai_scores, human_scores) if ai >= human) / max(1, len(ai_scores))
    correlation = 0.0
    if len(ai_scores) > 1:
        mean_ai = sum(ai_scores) / len(ai_scores)
        mean_h = sum(human_scores) / len(human_scores)
        num = sum((ai - mean_ai) * (hu - mean_h) for ai, hu in zip(ai_scores, human_scores))
        den = ((sum((ai - mean_ai) ** 2 for ai in ai_scores) * sum((hu - mean_h) ** 2 for hu in human_scores)) ** 0.5)
        correlation = num / den if den else 0.0

    return {
        "precision": round(precision, 2),
        "recall": round(recall, 2),
        "correlation": round(correlation, 2),
        "ai_scores": ai_scores,
        "human_scores": human_scores,
        "summary": "Mock evaluation dashboard generated.",
    }


if __name__ == "__main__":
    result = evaluate_mock_alignment()
    out_path = os.path.join(os.path.dirname(__file__), "..", "data", "processed_data", "day40_hr_interview_test_report.txt")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as handle:
        handle.write("HR Interview Test Report\n")
        handle.write("=======================\n")
        handle.write(f"Precision: {result['precision']}\n")
        handle.write(f"Recall: {result['recall']}\n")
        handle.write(f"Correlation: {result['correlation']}\n")
        handle.write("Recommendations: Reduce penalty on hesitation and increase weighting for evidence-based answers.\n")
    print(f"Day 40 sample generated at: {out_path}")
