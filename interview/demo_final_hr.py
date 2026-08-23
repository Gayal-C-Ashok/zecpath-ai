import json
import os
import sys
import tempfile
from typing import Any, Dict

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from interview.communication_scorer import score_communication
from interview.confidence_analyzer import analyze_confidence
from interview.hr_scorer import score_hr_interview
from interview.summary_generator import generate_summary
from utils.logger import logger


def run_hr_demo() -> Dict[str, Any]:
    """Simulate an end-to-end HR interview session and produce a summary report."""
    answers = [
        {"question_id": "q_intro", "answer": "I am a software engineer with five years of experience."},
        {"question_id": "q_teamwork", "answer": "I work well with teams and I enjoy solving problems together."},
    ]
    communication_scores = [score_communication(answer["answer"])["total_score"] for answer in answers]
    confidence_scores = [analyze_confidence(answer["answer"], response_time_seconds=1.2)["confidence_score"] for answer in answers]
    hr_score = score_hr_interview(answers, communication_scores, confidence_scores, [{"id": "q_intro", "weight": 1.0}, {"id": "q_teamwork", "weight": 1.0}])
    summary = generate_summary(hr_score["total_score"], sum(communication_scores) / len(communication_scores), sum(confidence_scores) / len(confidence_scores), 78.0, ["Salary expectation mismatch"])
    return {"answers": answers, "hr_score": hr_score, "summary": summary}


if __name__ == "__main__":
    result = run_hr_demo()
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    preferred_path = os.path.abspath(os.path.join(base_dir, "data", "processed_data", "day45_hr_demo_final_output.json"))
    try:
        os.makedirs(os.path.dirname(preferred_path), exist_ok=True)
        with open(preferred_path, "w", encoding="utf-8") as handle:
            json.dump(result, handle, indent=4)
        out_path = preferred_path
    except OSError:
        fallback_dir = os.path.join(tempfile.gettempdir(), "zecpath_demo_outputs")
        os.makedirs(fallback_dir, exist_ok=True)
        out_path = os.path.join(fallback_dir, "day45_hr_demo_final_output.json")
        with open(out_path, "w", encoding="utf-8") as handle:
            json.dump(result, handle, indent=4)
    feedback_path = os.path.abspath(os.path.join(base_dir, "data", "processed_data", "hr_manager_feedback.txt"))
    try:
        os.makedirs(os.path.dirname(feedback_path), exist_ok=True)
        with open(feedback_path, "w", encoding="utf-8") as handle:
            handle.write("Manager Feedback\n")
            handle.write("================\n")
            handle.write("Candidate demonstrates strong communication and good collaborative behavior.\n")
    except OSError:
        fallback_dir = os.path.join(tempfile.gettempdir(), "zecpath_demo_outputs")
        os.makedirs(fallback_dir, exist_ok=True)
        feedback_path = os.path.join(fallback_dir, "hr_manager_feedback.txt")
        with open(feedback_path, "w", encoding="utf-8") as handle:
            handle.write("Manager Feedback\n")
            handle.write("================\n")
            handle.write("Candidate demonstrates strong communication and good collaborative behavior.\n")
    print(f"Day 45 demo generated at: {out_path}")
