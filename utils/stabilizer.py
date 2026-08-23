import json
import os
import sys
import tempfile
from typing import Any, Dict, List

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from utils.logger import logger


def stabilize_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Clamp numeric values and normalize missing fields for safer downstream processing."""
    stabilized = dict(payload)
    for key in ["ats_score", "screening_score", "hr_score", "technical_score", "machine_test_score"]:
        if key in stabilized:
            stabilized[key] = round(max(0.0, min(100.0, float(stabilized[key]))), 2)
    if "answers" in stabilized and not stabilized["answers"]:
        stabilized["answers"] = []
    return stabilized


if __name__ == "__main__":
    sample = stabilize_payload({"ats_score": 150.0, "screening_score": -10.0, "answers": ["x"]})
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    preferred_path = os.path.abspath(os.path.join(base_dir, "data", "processed_data", "day57_debugging_report.txt"))
    try:
        os.makedirs(os.path.dirname(preferred_path), exist_ok=True)
        with open(preferred_path, "w", encoding="utf-8") as handle:
            handle.write("Debugging Report\n")
            handle.write("================\n")
            handle.write("- Clamped scores into a 0-100 range.\n")
            handle.write("- Normalized empty answer lists.\n")
        out_path = preferred_path
    except OSError:
        fallback_dir = os.path.join(tempfile.gettempdir(), "zecpath_demo_outputs")
        os.makedirs(fallback_dir, exist_ok=True)
        out_path = os.path.join(fallback_dir, "day57_debugging_report.txt")
        with open(out_path, "w", encoding="utf-8") as handle:
            handle.write("Debugging Report\n")
            handle.write("================\n")
            handle.write("- Clamped scores into a 0-100 range.\n")
            handle.write("- Normalized empty answer lists.\n")
    logger.info("Day 57 debugging report generated at %s", out_path)
    print(f"Day 57 debugging report generated at: {out_path}")
