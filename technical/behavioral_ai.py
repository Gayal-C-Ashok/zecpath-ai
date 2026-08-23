import json
import os
import sys
import tempfile
from typing import Any, Dict, List

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from utils.logger import logger


def score_behavioral_signals(signals: Dict[str, Any]) -> Dict[str, Any]:
    """Score behavioral signals in a non-invasive and explainable manner."""
    focus_level = max(0.0, min(100.0, 100.0 - signals.get("distraction_events", 0) * 8.0 - signals.get("focus_loss_seconds", 0) * 0.2))
    distraction_frequency = signals.get("distraction_events", 0)
    nervous_gestures = signals.get("nervous_gestures", 0)
    flags = []
    if distraction_frequency > 2:
        flags.append("Distraction detected")
    if focus_level < 70:
        flags.append("Low focus")
    if nervous_gestures > 2:
        flags.append("Nervous gestures observed")

    return {
        "behavioral_score": round(focus_level, 2),
        "distraction_frequency": distraction_frequency,
        "nervous_gestures": nervous_gestures,
        "flags": flags,
    }


if __name__ == "__main__":
    result = score_behavioral_signals({"distraction_events": 3, "focus_loss_seconds": 12, "nervous_gestures": 2})
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    preferred_path = os.path.abspath(os.path.join(base_dir, "data", "processed_data", "day48_behavioral_sample.json"))
    try:
        os.makedirs(os.path.dirname(preferred_path), exist_ok=True)
        with open(preferred_path, "w", encoding="utf-8") as handle:
            json.dump(result, handle, indent=4)
        out_path = preferred_path
    except OSError:
        fallback_dir = os.path.join(tempfile.gettempdir(), "zecpath_demo_outputs")
        os.makedirs(fallback_dir, exist_ok=True)
        out_path = os.path.join(fallback_dir, "day48_behavioral_sample.json")
        with open(out_path, "w", encoding="utf-8") as handle:
            json.dump(result, handle, indent=4)
    print(f"Day 48 sample generated at: {out_path}")
