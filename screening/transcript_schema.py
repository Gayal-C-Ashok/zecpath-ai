import json
import os
from typing import Any, Dict, List


def build_sample_transcript() -> Dict[str, Any]:
    """Create a sample transcript object matching the screening schema."""
    return {
        "call_id": "call_001",
        "candidate_id": "cand_001",
        "job_id": "job_maintenance_engineer",
        "timestamp": "2026-08-03T10:00:00Z",
        "questions": [
            {
                "question_id": "q_exp_1",
                "question_text": "How many years of experience do you have?",
                "candidate_answer_raw": "I have about five years in maintenance.",
                "candidate_answer_cleaned": "I have about five years in maintenance.",
                "confidence_score": 0.87,
                "timestamp_start": 0,
                "timestamp_end": 8,
                "intent": "experience",
                "extracted_entities": {"years": 5},
            }
        ],
        "metadata": {
            "total_duration_seconds": 240,
            "language_detected": "en",
            "model_version": "screening-v1",
        },
    }


if __name__ == "__main__":
    transcript = build_sample_transcript()
    out_path = os.path.join(os.path.dirname(__file__), "..", "data", "processed_data", "day23_transcript_sample.json")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as handle:
        json.dump(transcript, handle, indent=4)
    print(f"Day 23 sample generated at: {out_path}")