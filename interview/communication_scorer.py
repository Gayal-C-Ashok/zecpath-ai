import json
import os
import re
from typing import Any, Dict, List

from utils.logger import logger


def score_communication(answer: str) -> Dict[str, Any]:
    """Score communication quality using simple rule-based heuristics."""
    clean = (answer or "").strip()
    if not clean:
        return {"total_score": 0.0, "breakdown": {"fluency": 0.0, "grammar": 0.0, "vocabulary": 0.0, "clarity": 0.0, "filler_penalty": 100.0}}

    sentences = [s for s in re.split(r"(?<=[.!?])\s+", clean) if s]
    word_count = len(clean.split())
    unique_ratio = len(set(clean.lower().split())) / max(1, word_count)
    sentence_lengths = [len(sentence.split()) for sentence in sentences] if sentences else [0]
    avg_sentence_length = sum(sentence_lengths) / max(1, len(sentence_lengths))
    filler_count = len(re.findall(r"\b(um|uh|like|you know)\b", clean.lower()))
    fragment_penalty = sum(1 for token in clean.split() if len(token) < 3) if clean else 0

    fluency = min(100.0, 50.0 + min(30.0, abs(avg_sentence_length - 15) * 1.2))
    grammar = min(100.0, 70.0 + (10 if len(sentences) >= 1 else 0) - (5 * filler_count))
    vocabulary = min(100.0, 50.0 + unique_ratio * 50.0)
    clarity = max(0.0, 100.0 - fragment_penalty * 5.0 - filler_count * 8.0)
    filler_penalty = max(0.0, 100.0 - filler_count * 15.0)

    total_score = round((fluency * 0.25 + grammar * 0.25 + vocabulary * 0.25 + clarity * 0.25) * (filler_penalty / 100.0), 2)
    return {
        "total_score": round(total_score, 2),
        "breakdown": {
            "fluency": round(fluency, 2),
            "grammar": round(grammar, 2),
            "vocabulary": round(vocabulary, 2),
            "clarity": round(clarity, 2),
            "filler_penalty": round(filler_penalty, 2),
        },
    }


if __name__ == "__main__":
    result = score_communication("I am confident and I can lead a team effectively.")
    out_path = os.path.join(os.path.dirname(__file__), "..", "data", "processed_data", "day35_communication_score_sample.json")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=4)
    print(f"Day 35 sample generated at: {out_path}")
