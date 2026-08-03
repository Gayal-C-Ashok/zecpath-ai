import json
import os
from typing import Any, Dict, List

from utils.logger import logger


def score_answers(answers: List[Dict[str, Any]], question_bank: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Score screening answers with clarity, relevance, completeness, and consistency components."""
    breakdown: List[Dict[str, Any]] = []
    total_weighted = 0.0
    total_weight = 0.0

    question_lookup = {item["id"]: item for item in question_bank}
    for answer in answers:
        question_id = answer.get("question_id")
        question = question_lookup.get(question_id, {})
        text = str(answer.get("answer", "")).strip()
        word_count = len(text.split()) if text else 0

        clarity = min(100.0, 40.0 + min(30.0, word_count * 2.0))
        relevance = 100.0 if text and len(text) > 5 else 40.0
        completeness = min(100.0, 50.0 + min(40.0, word_count * 3.0))
        consistency = 100.0 if word_count >= 4 else 60.0

        weight = float(question.get("scoring_importance", 0.5))
        weighted_total = (clarity * 0.25 + relevance * 0.25 + completeness * 0.25 + consistency * 0.25) * weight
        total_weighted += weighted_total
        total_weight += weight

        breakdown.append({
            "question_id": question_id,
            "clarity": round(clarity, 2),
            "relevance": round(relevance, 2),
            "completeness": round(completeness, 2),
            "consistency": round(consistency, 2),
            "weight": weight,
            "weighted_score": round(weighted_total, 2),
        })

    total_score = round((total_weighted / total_weight) if total_weight else 0.0, 2)
    return {"total_score": total_score, "breakdown": breakdown}


if __name__ == "__main__":
    answers = [
        {"question_id": "q1", "answer": "I have five years of PLC experience.", "category": "experience"},
        {"question_id": "q2", "answer": "I can work in Bengaluru.", "category": "location"},
    ]
    question_bank = [
        {"id": "q1", "category": "experience", "mandatory": True, "scoring_importance": 0.8},
        {"id": "q2", "category": "location", "mandatory": True, "scoring_importance": 0.2},
    ]
    result = score_answers(answers, question_bank)
    root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    output_dir = os.path.join(root_dir, "data", "processed_data")
    os.makedirs(output_dir, exist_ok=True)
    out_path = os.path.join(output_dir, "day26_screening_score_sample.json")
    with open(out_path, "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=4)
    print(f"Day 26 sample generated at: {out_path}")