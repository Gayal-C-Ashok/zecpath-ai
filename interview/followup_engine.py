import json
import os
from typing import Any, Dict, List

from utils.logger import logger


def propose_follow_up(question_id: str, answer: str, state: Dict[str, Any], confidence_score: float) -> Dict[str, Any]:
    """Suggest a follow-up based on answer quality and confidence."""
    token_count = len((answer or "").split())
    has_keywords = any(word in (answer or "").lower() for word in ["because", "example", "team", "lead", "improve", "challenge"])
    attempts = state.get("followup_attempts", {}).get(question_id, 0)

    should_follow_up = token_count < 5 or not has_keywords
    follow_up_type = "clarification"
    if confidence_score >= 70 and token_count >= 5:
        follow_up_type = "scenario"
    elif token_count < 5:
        follow_up_type = "clarification"
    else:
        follow_up_type = "deepening"

    if attempts >= 2:
        should_follow_up = False

    state.setdefault("followup_attempts", {})[question_id] = attempts + 1 if should_follow_up else attempts
    state.setdefault("questions_followed_up", []).append(question_id) if should_follow_up else None

    return {
        "question_id": question_id,
        "should_follow_up": should_follow_up,
        "type": follow_up_type,
        "message": {
            "clarification": "Could you elaborate on that?",
            "deepening": "Can you give a specific example?",
            "scenario": "How would you handle a similar situation in practice?",
        }[follow_up_type],
        "attempt": state["followup_attempts"][question_id],
    }


if __name__ == "__main__":
    state = {"followup_attempts": {"q1": 0}}
    result = propose_follow_up("q1", "I worked on things", state, confidence_score=30.0)
    out_path = os.path.join(os.path.dirname(__file__), "..", "data", "processed_data", "day34_followup_sample.json")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=4)
    print(f"Day 34 sample generated at: {out_path}")
