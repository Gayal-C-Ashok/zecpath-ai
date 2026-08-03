import json
import os
from typing import Any, Dict, List

from utils.logger import logger


def score_hr_interview(answers: List[Dict[str, Any]], communication_scores: List[float], confidence_scores: List[float], question_bank: List[Dict[str, Any]], consistency_score: float = 80.0) -> Dict[str, Any]:
    """Score an HR interview using weighted criteria and explainable breakdown."""
    breakdown: List[Dict[str, Any]] = []
    total_weight = 0.0
    weighted_total = 0.0

    for answer in answers:
        question_id = answer.get("question_id")
        question = next((item for item in question_bank if item.get("id") == question_id), {})
        weight = float(question.get("weight", 1.0))
        relevance = 80.0 if answer.get("answer") else 40.0
        communication = communication_scores[0] if communication_scores else 70.0
        confidence = confidence_scores[0] if confidence_scores else 70.0
        score = round((relevance * 0.3) + (communication * 0.25) + (confidence * 0.2) + (consistency_score * 0.25), 2)
        breakdown.append({"question_id": question_id, "score": score, "weight": weight, "relevance": relevance})
        total_weight += weight
        weighted_total += score * weight

    total_score = round((weighted_total / total_weight) if total_weight else 0.0, 2)
    return {"total_score": total_score, "breakdown": breakdown, "consistency_score": round(consistency_score, 2)}


if __name__ == "__main__":
    answers = [{"question_id": "q1", "answer": "I have strong leadership experience."}]
    result = score_hr_interview(answers, communication_scores=[75.0], confidence_scores=[80.0], question_bank=[{"id": "q1", "weight": 1.0}])
    out_path = os.path.join(os.path.dirname(__file__), "..", "data", "processed_data", "day37_hr_score_sample.json")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=4)
    print(f"Day 37 sample generated at: {out_path}")
