import json
import os
import sys
import tempfile
from typing import Any, Dict, List

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from utils.logger import logger


def build_technical_flow() -> str:
    """Return an ASCII flow diagram for the technical interview."""
    return "Introduction -> Experience-based Q&A -> Conceptual Q&A -> Scenario-based problems -> Closing"


def build_role_domain_map() -> Dict[str, List[str]]:
    """Map roles to relevant skill domains."""
    return {
        "MERN": ["React", "Node.js", "MongoDB"],
        "Java": ["Spring", "Hibernate", "Java Collections"],
        "DevOps": ["AWS", "Docker", "Kubernetes"],
    }


def build_question_bank() -> List[Dict[str, Any]]:
    """Create a technical question bank with progression by experience level."""
    return [
        {"id": "t1", "category": "fundamentals", "difficulty": "easy", "role": "general", "question": "Explain the difference between a list and a tuple."},
        {"id": "t2", "category": "design", "difficulty": "medium", "role": "MERN", "question": "How would you design a scalable React component architecture?"},
        {"id": "t3", "category": "scenario", "difficulty": "hard", "role": "DevOps", "question": "How would you design a resilient deployment pipeline for a microservice app?"},
    ]


if __name__ == "__main__":
    result = {"flow": build_technical_flow(), "roles": build_role_domain_map(), "questions": build_question_bank()}
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    preferred_path = os.path.abspath(os.path.join(base_dir, "data", "processed_data", "day46_tech_design_sample.json"))
    try:
        os.makedirs(os.path.dirname(preferred_path), exist_ok=True)
        with open(preferred_path, "w", encoding="utf-8") as handle:
            json.dump(result, handle, indent=4)
        out_path = preferred_path
    except OSError:
        fallback_dir = os.path.join(tempfile.gettempdir(), "zecpath_demo_outputs")
        os.makedirs(fallback_dir, exist_ok=True)
        out_path = os.path.join(fallback_dir, "day46_tech_design_sample.json")
        with open(out_path, "w", encoding="utf-8") as handle:
            json.dump(result, handle, indent=4)
    flow_path = os.path.abspath(os.path.join(base_dir, "data", "processed_data", "tech_flow_diagram.txt"))
    try:
        os.makedirs(os.path.dirname(flow_path), exist_ok=True)
        with open(flow_path, "w", encoding="utf-8") as handle:
            handle.write(build_technical_flow())
    except OSError:
        fallback_dir = os.path.join(tempfile.gettempdir(), "zecpath_demo_outputs")
        os.makedirs(fallback_dir, exist_ok=True)
        flow_path = os.path.join(fallback_dir, "tech_flow_diagram.txt")
        with open(flow_path, "w", encoding="utf-8") as handle:
            handle.write(build_technical_flow())
    print(f"Day 46 sample generated at: {out_path}")
