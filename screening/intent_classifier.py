import json
import os
import re
from typing import Any, Dict, List

from utils.logger import logger


def classify_answer(answer: str) -> Dict[str, Any]:
    """Classify a candidate answer into an intent and extract basic entities."""
    text = (answer or "").strip()
    lowered = text.lower()

    if len(text.split()) < 3:
        return {
            "intent": "vague",
            "entities": {},
            "is_off_topic": True,
            "answer_structure": "vague",
        }

    intent = "off_topic"
    entities: Dict[str, Any] = {}

    if re.search(r"\b(year|years|experience|worked|since)\b", lowered):
        intent = "skill"
        years_match = re.search(r"(\d+)\s*(?:years?|yr)", lowered)
        if years_match:
            entities["years"] = int(years_match.group(1))
        skill_match = re.search(r"\b(python|plc|scada|cmms|hvac|autocad|hydraulics|electrical|mechanical)\b", lowered)
        if skill_match:
            entities["skill"] = skill_match.group(1).title()
    elif re.search(r"\b(salary|expected|pay|package)\b", lowered):
        intent = "salary"
        amount_match = re.search(r"(\d{3,6})", lowered)
        if amount_match:
            entities["salary"] = int(amount_match.group(1))
    elif re.search(r"\b(location|relocate|bengaluru|chennai|mumbai|delhi)\b", lowered):
        intent = "location"
        entities["location"] = lowered
    elif re.search(r"\b(notice|join|available|availability)\b", lowered):
        intent = "notice"
    elif re.search(r"\b(education|degree|btech|b\.tech|mba|m\.sc)\b", lowered):
        intent = "education"
    elif re.search(r"\b(fresher|fresh|started|student)\b", lowered):
        intent = "experience"
    else:
        intent = "off_topic"

    is_off_topic = intent == "off_topic" or len(text.split()) < 3
    return {
        "intent": intent,
        "entities": entities,
        "is_off_topic": is_off_topic,
        "answer_structure": "valid" if not is_off_topic else "vague",
    }


if __name__ == "__main__":
    sample_answers = [
        "I have 5 years of Python and PLC experience.",
        "I expect a salary of 12 lakh.",
        "I can work in Bengaluru.",
    ]
    results = [classify_answer(answer) for answer in sample_answers]
    root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    output_dir = os.path.join(root_dir, "data", "processed_data")
    os.makedirs(output_dir, exist_ok=True)
    out_path = os.path.join(output_dir, "day25_intent_sample.json")
    with open(out_path, "w", encoding="utf-8") as handle:
        json.dump(results, handle, indent=4)
    print(f"Day 25 sample generated at: {out_path}")