import json
import os
import sys
import tempfile
from typing import Any, Dict, List

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from utils.logger import logger


def build_machine_test_questions() -> List[Dict[str, Any]]:
    """Provide sample machine-test questions across different task types."""
    return [
        {"id": "mc1", "type": "coding", "prompt": "Write a function to reverse a string.", "weight": 1.0},
        {"id": "mc2", "type": "debugging", "prompt": "Fix the provided bug in a JSON parser.", "weight": 1.0},
        {"id": "mc3", "type": "file", "prompt": "Process a CSV file and return totals.", "weight": 1.0},
    ]


def evaluate_machine_test(results: Dict[str, Any]) -> Dict[str, Any]:
    """Evaluate a machine test using weighted metrics."""
    correctness = results.get("correctness", 0.0)
    efficiency = results.get("efficiency", 0.0)
    quality = results.get("quality", 0.0)
    approach = results.get("approach", 0.0)
    total = correctness * 0.4 + efficiency * 0.2 + quality * 0.2 + approach * 0.2
    return {
        "machine_test_score": round(total, 2),
        "weights": {"correctness": 0.4, "efficiency": 0.2, "quality": 0.2, "approach": 0.2},
        "details": {"correctness": correctness, "efficiency": efficiency, "quality": quality, "approach": approach},
    }


if __name__ == "__main__":
    result = evaluate_machine_test({"correctness": 88.0, "efficiency": 76.0, "quality": 82.0, "approach": 80.0})
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    preferred_path = os.path.abspath(os.path.join(base_dir, "data", "processed_data", "day50_machine_test_sample.json"))
    try:
        os.makedirs(os.path.dirname(preferred_path), exist_ok=True)
        with open(preferred_path, "w", encoding="utf-8") as handle:
            json.dump(result, handle, indent=4)
        out_path = preferred_path
    except OSError:
        fallback_dir = os.path.join(tempfile.gettempdir(), "zecpath_demo_outputs")
        os.makedirs(fallback_dir, exist_ok=True)
        out_path = os.path.join(fallback_dir, "day50_machine_test_sample.json")
        with open(out_path, "w", encoding="utf-8") as handle:
            json.dump(result, handle, indent=4)
    question_path = os.path.abspath(os.path.join(base_dir, "data", "processed_data", "machine_test_question_bank.json"))
    try:
        os.makedirs(os.path.dirname(question_path), exist_ok=True)
        with open(question_path, "w", encoding="utf-8") as handle:
            json.dump(build_machine_test_questions(), handle, indent=4)
    except OSError:
        fallback_dir = os.path.join(tempfile.gettempdir(), "zecpath_demo_outputs")
        os.makedirs(fallback_dir, exist_ok=True)
        question_path = os.path.join(fallback_dir, "machine_test_question_bank.json")
        with open(question_path, "w", encoding="utf-8") as handle:
            json.dump(build_machine_test_questions(), handle, indent=4)
    print(f"Day 50 sample generated at: {out_path}")
