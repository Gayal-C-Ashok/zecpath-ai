import json
import os
from typing import Any, Dict, List

from utils.logger import logger


class InterviewQuestion:
    """Blueprint for an HR interview question."""

    def __init__(self, question_id: str, category: str, text: str, role_type: str = "general", weight: float = 1.0):
        self.question_id = question_id
        self.category = category
        self.text = text
        self.role_type = role_type
        self.weight = weight

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.question_id,
            "category": self.category,
            "text": self.text,
            "role_type": self.role_type,
            "weight": self.weight,
        }


def build_hr_question_bank() -> List[Dict[str, Any]]:
    """Create a role-based HR interview question bank."""
    questions = [
        InterviewQuestion("q_intro", "Self-introduction", "Can you introduce yourself and your professional background?", "general", 1.0),
        InterviewQuestion("q_career", "Career journey", "Can you walk me through your career journey and major milestones?", "general", 1.0),
        InterviewQuestion("q_strengths", "Strengths & Weaknesses", "What are your strengths and one area you are improving?", "general", 1.1),
        InterviewQuestion("q_teamwork", "Teamwork & Culture fit", "Describe a time you worked well in a team and how you contributed.", "general", 1.1),
        InterviewQuestion("q_goals", "Career goals", "Where do you see yourself in the next few years?", "general", 1.0),
        InterviewQuestion("q_commitment", "Availability & Commitment", "What is your notice period and are you ready to commit to the role?", "general", 1.0),
        InterviewQuestion("q_fresher", "Role-specific", "What motivates you to start your career in this field?", "fresher", 0.9),
        InterviewQuestion("q_experienced", "Role-specific", "How have you led or influenced outcomes in your current or previous roles?", "experienced", 1.2),
    ]
    return [question.to_dict() for question in questions]


def build_interview_state() -> Dict[str, Any]:
    """Define the interview state structure for a live session."""
    return {
        "question_id": None,
        "response_capture": "",
        "follow_up_eligibility": False,
        "conversation_phase": "Introduction",
        "questions_asked": [],
        "follow_up_attempts": {},
    }


def build_flow_diagram() -> str:
    """Return an ASCII flow diagram for the HR interview process."""
    return "\n".join([
        "Introduction -> Core HR Questions -> Role-specific Evaluation -> Closing",
        "     |                  |                      |                     |",
        "     v                  v                      v                     v",
        "Self-intro        Career journey         Teamwork / culture       Availability",
    ])


if __name__ == "__main__":
    bank = build_hr_question_bank()
    state = build_interview_state()
    out_path = os.path.join(os.path.dirname(__file__), "..", "data", "processed_data", "day33_hr_design_sample.json")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as handle:
        json.dump({"question_bank": bank, "state": state, "flow": build_flow_diagram()}, handle, indent=4)
    flow_path = os.path.join(os.path.dirname(__file__), "..", "data", "processed_data", "hr_flow_diagram.txt")
    with open(flow_path, "w", encoding="utf-8") as handle:
        handle.write(build_flow_diagram())
    print(f"Day 33 sample generated at: {out_path}")
