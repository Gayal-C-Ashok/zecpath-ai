import json
import os
import re
from typing import Any, Dict, List

from utils.logger import logger


def analyze_confidence(answer: str) -> Dict[str, Any]:
    """Analyze hesitation, length, sentiment, and contradiction signals for an answer."""
    text = (answer or "").strip()
    lowered = text.lower()

    hesitation_markers = [marker for marker in ["um", "uh", "i think", "maybe", "probably"] if marker in lowered]
    word_count = len(text.split())
    sentiment = "positive" if any(token in lowered for token in ["good", "great", "happy", "confident", "yes"]) else "neutral"
    if any(token in lowered for token in ["no", "not", "difficult", "bad", "issue"]):
        sentiment = "negative"

    confidence_score = 100.0
    if hesitation_markers:
        confidence_score -= 15 * len(hesitation_markers)
    if word_count < 4:
        confidence_score -= 20
    if sentiment == "negative":
        confidence_score -= 10

    confidence_score = max(0.0, min(100.0, confidence_score))
    return {
        "hesitation_markers": hesitation_markers,
        "word_count": word_count,
        "sentiment": sentiment,
        "confidence_score": round(confidence_score, 2),
        "behavioral_indicators": {
            "hesitant": bool(hesitation_markers),
            "short_response": word_count < 4,
        },
    }


if __name__ == "__main__":
    sample_answer = "Um, I think I have five years of experience in maintenance."
    result = analyze_confidence(sample_answer)
    root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    output_dir = os.path.join(root_dir, "data", "processed_data")
    os.makedirs(output_dir, exist_ok=True)
    out_path = os.path.join(output_dir, "day27_confidence_sample.json")
    with open(out_path, "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=4)
    print(f"Day 27 sample generated at: {out_path}")