import json
import os
import re
from typing import Any, Dict, List

from utils.logger import logger


def score_aptitude(answer: str) -> Dict[str, Any]:
    """Score a reasoning-based answer using structure and keyword heuristics."""
    text = (answer or "").lower()
    keywords = [word for word in ["because", "therefore", "however", "step", "first", "then", "finally", "analysis", "action", "follow-up"] if word in text]
    structure_score = 0.0
    if "because" in text:
        structure_score += 20
    if "therefore" in text or "however" in text:
        structure_score += 20
    if "step" in text or "first" in text:
        structure_score += 20
    if "action" in text or "follow-up" in text:
        structure_score += 20
    if len(keywords) >= 2:
        structure_score += 20

    clarity = min(100.0, structure_score)
    score = round(min(100.0, clarity), 2)
    return {
        "aptitude_score": score,
        "keywords": keywords,
        "reasoning_structure": "clear" if score >= 60 else "needs_improvement",
    }


if __name__ == "__main__":
    result = score_aptitude("First, I would understand the issue, because empathy matters, and then I would take action with follow-up.")
    out_path = os.path.join(os.path.dirname(__file__), "..", "data", "processed_data", "day38_aptitude_sample.json")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=4)
    print(f"Day 38 sample generated at: {out_path}")
