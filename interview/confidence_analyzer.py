import json
import os
import re
from typing import Any, Dict, List

from utils.logger import logger


def analyze_confidence(answer: str, response_time_seconds: float = 0.0, previous_answers: List[str] | None = None) -> Dict[str, Any]:
    """Analyze hesitation, sentiment, contradictions, and stress indicators."""
    previous_answers = previous_answers or []
    lowered = (answer or "").lower()
    hesitation_markers = [marker for marker in ["um", "uh", "i think", "maybe", "not sure", "probably"] if marker in lowered]
    repeated_words = [word for word in re.findall(r"\b([a-z]+)\b", lowered) if lowered.count(word) > 1] if lowered else []
    long_pause = response_time_seconds > 3.0
    sentiment_score = 0
    if any(term in lowered for term in ["good", "great", "confident", "happy"]):
        sentiment_score += 1
    if any(term in lowered for term in ["bad", "difficult", "not", "worried", "stress"]):
        sentiment_score -= 1

    contradiction = False
    if any(term in lowered for term in ["teamwork", "team"]) and any(term in lowered for term in ["alone", "independent"]):
        contradiction = True

    confidence_score = 100.0
    if hesitation_markers:
        confidence_score -= 12 * len(hesitation_markers)
    if repeated_words:
        confidence_score -= 8
    if long_pause:
        confidence_score -= 10
    if sentiment_score < 0:
        confidence_score -= 10
    if contradiction:
        confidence_score -= 15

    confidence_score = max(0.0, min(100.0, confidence_score))
    stress_level = "high" if confidence_score < 40 else "medium" if confidence_score < 70 else "low"
    return {
        "confidence_score": round(confidence_score, 2),
        "stress_level": stress_level,
        "hesitation_markers": hesitation_markers,
        "repeated_words": repeated_words,
        "long_pause": long_pause,
        "sentiment": "positive" if sentiment_score > 0 else "negative" if sentiment_score < 0 else "neutral",
        "contradiction": contradiction,
        "behavioral_indicators": {
            "hesitant": bool(hesitation_markers),
            "uncertain": bool(hesitation_markers) or long_pause,
            "stress_signal": stress_level != "low",
        },
    }


if __name__ == "__main__":
    result = analyze_confidence("Um, I think maybe I can do that.", response_time_seconds=4.2, previous_answers=["I like teamwork", "I prefer working alone"])
    out_path = os.path.join(os.path.dirname(__file__), "..", "data", "processed_data", "day36_confidence_hr_sample.json")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=4)
    print(f"Day 36 sample generated at: {out_path}")
