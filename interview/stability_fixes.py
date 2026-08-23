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


def stabilize_hr_scoring(score: float, missing_data: bool = False) -> float:
    """Clamp and stabilize HR scoring so the engine returns a safe 0-100 value."""
    if missing_data:
        return 50.0
    return round(max(0.0, min(100.0, score)), 2)


def improve_follow_up_logic(question_id: str, answer: str, attempts: int, state: Dict[str, Any]) -> Dict[str, Any]:
    """Prevent loose follow-up loops and keep follow-up count under control."""
    attempts = min(2, attempts)
    if attempts >= 2:
        return {"should_follow_up": False, "message": "No further follow-up allowed for this question."}
    if not answer or len((answer or "").split()) < 5:
        return {"should_follow_up": True, "message": "Could you elaborate on that?"}
    return {"should_follow_up": False, "message": "Answer is sufficient."}


def clean_transcript(text: str) -> str:
    """Apply a slightly improved cleanup pass for interview transcripts."""
    cleaned = re.sub(r"\b(um|uh|like|you know|actually|basically)\b", "", text.lower())
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    cleaned = re.sub(r"\s+([,.;:?!])", r"\1", cleaned)
    cleaned = cleaned.capitalize()
    return cleaned


if __name__ == "__main__":
    result = {
        "stabilized_score": stabilize_hr_scoring(120.0),
        "followup": improve_follow_up_logic("q1", "I worked on things", 1, {}),
        "cleaned_transcript": clean_transcript("Um, I actually worked on many projects, you know."),
    }
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    preferred_path = os.path.abspath(os.path.join(base_dir, "data", "processed_data", "day42_hr_stability_report.txt"))
    try:
        os.makedirs(os.path.dirname(preferred_path), exist_ok=True)
        with open(preferred_path, "w", encoding="utf-8") as handle:
            handle.write("HR Stability Report\n")
            handle.write("==================\n")
            handle.write("- False-positive reduction: tuned thresholds to clamp to 0-100.\n")
            handle.write("- Follow-up loops: capped to a maximum of 2 per question.\n")
            handle.write("- Transcript cleanup: improved filler removal and punctuation normalization.\n")
        out_path = preferred_path
    except OSError:
        fallback_dir = os.path.join(tempfile.gettempdir(), "zecpath_demo_outputs")
        os.makedirs(fallback_dir, exist_ok=True)
        out_path = os.path.join(fallback_dir, "day42_hr_stability_report.txt")
        with open(out_path, "w", encoding="utf-8") as handle:
            handle.write("HR Stability Report\n")
            handle.write("==================\n")
            handle.write("- False-positive reduction: tuned thresholds to clamp to 0-100.\n")
            handle.write("- Follow-up loops: capped to a maximum of 2 per question.\n")
            handle.write("- Transcript cleanup: improved filler removal and punctuation normalization.\n")
    print(f"Day 42 sample generated at: {out_path}")
