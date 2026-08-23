import json
import os
import sys
import tempfile
from typing import Any, Dict, List

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from utils.logger import logger


def evaluate_access(role: str, job_id: str, candidate_id: str) -> str:
    """Apply simple access-control rules for recruiters and admins."""
    if role == "admin":
        return "allowed"
    if role == "recruiter" and job_id and candidate_id:
        return "allowed"
    return "denied"


if __name__ == "__main__":
    sample = {"access": evaluate_access("recruiter", "job-1", "c1")}
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    preferred_path = os.path.abspath(os.path.join(base_dir, "data", "processed_data", "day55_governance_sample.json"))
    try:
        os.makedirs(os.path.dirname(preferred_path), exist_ok=True)
        with open(preferred_path, "w", encoding="utf-8") as handle:
            json.dump(sample, handle, indent=4)
        out_path = preferred_path
    except OSError:
        fallback_dir = os.path.join(tempfile.gettempdir(), "zecpath_demo_outputs")
        os.makedirs(fallback_dir, exist_ok=True)
        out_path = os.path.join(fallback_dir, "day55_governance_sample.json")
        with open(out_path, "w", encoding="utf-8") as handle:
            json.dump(sample, handle, indent=4)
    logger.info("Day 55 governance sample generated at %s", out_path)
    print(f"Day 55 governance sample generated at: {out_path}")
