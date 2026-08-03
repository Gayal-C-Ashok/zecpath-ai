import json
import os
import re
from typing import Dict, List

from utils.logger import logger

_FILLERS = ["um", "uh", "like", "you know", "actually", "basically"]


def clean_raw_transcript(raw_text: str) -> str:
    """Clean raw transcript text by removing fillers and normalizing punctuation."""
    if not raw_text or not raw_text.strip():
        return "[silence]"

    text = raw_text.strip()
    text = re.sub(r"\b(?:" + "|".join(re.escape(item) for item in _FILLERS) + r")\b", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s+", " ", text)
    text = text.replace("..", ".")
    text = re.sub(r"\s+([,.;:?])", r"\1", text)
    text = re.sub(r"([a-z])([A-Z])", r"\1 \2", text)
    text = re.sub(r"\b([a-z])", lambda m: m.group(1).upper(), text, count=1)
    text = re.sub(r"\b(i)\b", "I", text)
    text = re.sub(r"\s+([?.!,;:])", r"\1", text)
    text = re.sub(r"(?<!\.)\s+(?=[A-Z][a-z])", ". ", text)

    if not text or not re.search(r"[A-Za-z0-9]", text):
        return "[silence]"

    return text.strip()


def mock_stt(audio_bytes: bytes | None = None, sample_text: str | None = None) -> str:
    """Mock STT function for local testing."""
    logger.info("Mock STT invoked")
    return sample_text or "I have five years of experience in maintenance."


if __name__ == "__main__":
    raw_text = "Um, I have uh five years of experience actually, you know, in maintenance."
    cleaned = clean_raw_transcript(raw_text)
    out_path = os.path.join(os.path.dirname(__file__), "..", "data", "processed_data", "day24_cleaned_transcript_sample.json")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as handle:
        json.dump({"raw_text": raw_text, "cleaned_text": cleaned}, handle, indent=4)
    print(f"Day 24 sample generated at: {out_path}")