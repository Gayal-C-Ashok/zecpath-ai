import json
import os
import sys
import tempfile
from typing import Any, Dict, List

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from utils.logger import logger


def build_api_contract() -> Dict[str, Any]:
    """Describe the AI module API mapping and the processing strategy for each endpoint."""
    return {
        "/api/parse": {"module": "resume parsing", "method": "POST", "processing": "async"},
        "/api/ats/score": {"module": "ATS scoring", "method": "POST", "processing": "sync"},
        "/api/screening/start": {"module": "screening", "method": "POST", "processing": "async"},
        "/api/hr/start": {"module": "HR interview", "method": "POST", "processing": "async"},
        "/api/tech/start": {"module": "technical interview", "method": "POST", "processing": "async"},
        "/api/machine/start": {"module": "machine test", "method": "POST", "processing": "async"},
        "/api/decision": {"module": "decision engine", "method": "POST", "processing": "sync"},
    }


if __name__ == "__main__":
    sample = build_api_contract()
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    preferred_path = os.path.abspath(os.path.join(base_dir, "data", "processed_data", "day59_api_mapping.json"))
    try:
        os.makedirs(os.path.dirname(preferred_path), exist_ok=True)
        with open(preferred_path, "w", encoding="utf-8") as handle:
            json.dump(sample, handle, indent=4)
        out_path = preferred_path
    except OSError:
        fallback_dir = os.path.join(tempfile.gettempdir(), "zecpath_demo_outputs")
        os.makedirs(fallback_dir, exist_ok=True)
        out_path = os.path.join(fallback_dir, "day59_api_mapping.json")
        with open(out_path, "w", encoding="utf-8") as handle:
            json.dump(sample, handle, indent=4)
    logger.info("Day 59 API mapping sample generated at %s", out_path)
    print(f"Day 59 API mapping sample generated at: {out_path}")
