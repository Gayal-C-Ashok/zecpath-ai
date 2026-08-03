import json
import os
from typing import Any, Dict, List

from utils.logger import logger


def next_question(state: Dict[str, Any], question_bank: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Return the next question based on current progress and completion state."""
    completed_ids = set(state.get("completed_questions", []))
    pending = [item for item in question_bank if item.get("id") not in completed_ids]
    if not pending:
        return {"status": "completed", "question": None}

    next_item = pending[0]
    return {
        "status": "in_progress",
        "question": next_item,
        "question_number": len(completed_ids) + 1,
    }


if __name__ == "__main__":
    state = {"completed_questions": []}
    bank = [{"id": "q1", "category": "experience"}, {"id": "q2", "category": "location"}]
    result = next_question(state, bank)
    root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    output_dir = os.path.join(root_dir, "data", "processed_data")
    os.makedirs(output_dir, exist_ok=True)
    out_path = os.path.join(output_dir, "day29_conversation_flow_sample.json")
    with open(out_path, "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=4)
    print(f"Day 29 sample generated at: {out_path}")