import json
import os
import re
import sys
import tempfile
from typing import Any, Dict, List

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from utils.logger import logger


def score_technical_answer(answer: str, question_type: str = "conceptual", difficulty: str = "medium") -> Dict[str, Any]:
    """Score a technical answer on accuracy, depth, reasoning, and real-world applicability."""
    text = (answer or "").lower()
    keywords = re.findall(r"\b[a-z0-9._-]+\b", text)
    accuracy = 50.0 + min(30.0, len([k for k in ["react", "node", "docker", "kubernetes", "spring", "hibernate", "mongodb", "api", "database"] if k in text]) * 8.0)
    depth = min(100.0, 40.0 + len(keywords) * 0.8)
    reasoning = min(100.0, 35.0 + (20 if "because" in text or "therefore" in text else 0) + (10 if "step" in text or "first" in text else 0))
    applicability = min(100.0, 45.0 + (10 if "project" in text or "team" in text or "production" in text else 0) + (10 if "result" in text or "impact" in text else 0))

    if difficulty == "hard":
        accuracy += 5
        depth += 3
    elif difficulty == "easy":
        accuracy -= 5

    total_score = round((accuracy * 0.25 + depth * 0.25 + reasoning * 0.25 + applicability * 0.25), 2)
    return {
        "accuracy": round(accuracy, 2),
        "depth": round(depth, 2),
        "reasoning": round(reasoning, 2),
        "applicability": round(applicability, 2),
        "total_score": round(total_score, 2),
        "question_type": question_type,
    }


if __name__ == "__main__":
    result = score_technical_answer("I used React and Node.js in a production project because the team needed a scalable API.", question_type="scenario", difficulty="medium")
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    preferred_path = os.path.abspath(os.path.join(base_dir, "data", "processed_data", "day47_tech_score_sample.json"))
    try:
        os.makedirs(os.path.dirname(preferred_path), exist_ok=True)
        with open(preferred_path, "w", encoding="utf-8") as handle:
            json.dump(result, handle, indent=4)
        out_path = preferred_path
    except OSError:
        fallback_dir = os.path.join(tempfile.gettempdir(), "zecpath_demo_outputs")
        os.makedirs(fallback_dir, exist_ok=True)
        out_path = os.path.join(fallback_dir, "day47_tech_score_sample.json")
        with open(out_path, "w", encoding="utf-8") as handle:
            json.dump(result, handle, indent=4)
    print(f"Day 47 sample generated at: {out_path}")
