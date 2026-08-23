import json
import os
import sys
import tempfile
from typing import Any, Dict

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from utils.logger import logger


def detect_malpractice(signals: Dict[str, Any]) -> Dict[str, Any]:
    """Flag possible malpractice or integrity issues using configurable thresholds."""
    tab_switches = signals.get("tab_switches", 0)
    focus_loss_seconds = signals.get("focus_loss_seconds", 0)
    external_voice_detections = signals.get("external_voice_detections", 0)
    flags = []
    risk = "Low"

    if tab_switches > 3:
        flags.append("Frequent tab switching")
        risk = "Medium"
    if focus_loss_seconds > 10:
        flags.append("Extended focus loss")
        risk = "Medium"
    if external_voice_detections > 2:
        flags.append("External voice detected")
        risk = "High"

    integrity_score = max(0.0, min(100.0, 100.0 - tab_switches * 8.0 - focus_loss_seconds * 0.5 - external_voice_detections * 12.0))
    return {"integrity_score": round(integrity_score, 2), "risk_level": risk, "flags": flags}


if __name__ == "__main__":
    result = detect_malpractice({"tab_switches": 4, "focus_loss_seconds": 12, "external_voice_detections": 3})
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    preferred_path = os.path.abspath(os.path.join(base_dir, "data", "processed_data", "day49_malpractice_sample.json"))
    try:
        os.makedirs(os.path.dirname(preferred_path), exist_ok=True)
        with open(preferred_path, "w", encoding="utf-8") as handle:
            json.dump(result, handle, indent=4)
        out_path = preferred_path
    except OSError:
        fallback_dir = os.path.join(tempfile.gettempdir(), "zecpath_demo_outputs")
        os.makedirs(fallback_dir, exist_ok=True)
        out_path = os.path.join(fallback_dir, "day49_malpractice_sample.json")
        with open(out_path, "w", encoding="utf-8") as handle:
            json.dump(result, handle, indent=4)
    print(f"Day 49 sample generated at: {out_path}")
