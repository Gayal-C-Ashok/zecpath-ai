import json
import os
from typing import Any, Dict, List

from utils.logger import logger


class QuestionTemplate:
    """Reusable template for constructing screening questions."""

    def __init__(self, question_id: str, category: str, text: str, expected_answer_type: str = "free_text", mandatory: bool = True, scoring_importance: float = 0.5):
        self.question_id = question_id
        self.category = category
        self.text = text
        self.expected_answer_type = expected_answer_type
        self.mandatory = mandatory
        self.scoring_importance = scoring_importance

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.question_id,
            "category": self.category,
            "text": self.text,
            "expected_answer_type": self.expected_answer_type,
            "mandatory": self.mandatory,
            "scoring_importance": self.scoring_importance,
            "multilingual": {"en": self.text},
        }


def build_question_bank() -> List[Dict[str, Any]]:
    """Build a structured HR screening question bank."""
    templates = [
        QuestionTemplate("q_intro_1", "Introduction", "Can you tell me about yourself and your current role?", "free_text", True, 0.8),
        QuestionTemplate("q_edu_1", "Education", "What is your highest qualification and field of study?", "free_text", True, 0.7),
        QuestionTemplate("q_exp_1", "Experience", "How many years of experience do you have in maintenance engineering?", "numeric", True, 0.9),
        QuestionTemplate("q_skill_1", "Skills", "Which tools or systems have you worked with most recently?", "list", True, 0.9),
        QuestionTemplate("q_loc_1", "Location", "What is your current location and are you willing to relocate?", "free_text", True, 0.6),
        QuestionTemplate("q_salary_1", "Salary", "What is your expected salary range?", "numeric", False, 0.5),
        QuestionTemplate("q_notice_1", "Notice Period", "What is your notice period or availability to join?", "numeric", True, 0.6),
    ]
    return [template.to_dict() for template in templates]


if __name__ == "__main__":
    bank = build_question_bank()
    out_path = os.path.join(os.path.dirname(__file__), "..", "data", "processed_data", "day22_question_bank.json")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as handle:
        json.dump(bank, handle, indent=4)
    print(f"Day 22 sample generated at: {out_path}")