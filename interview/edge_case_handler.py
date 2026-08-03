import json
import os
from typing import Any, Dict, List, Optional

from utils.logger import logger


def handle_edge_case(
    stt_confidence: float,
    language_mix: bool,
    answer: str,
    attempts: int,
    background_noise: bool,
    api_error: Optional[bool] = False,
) -> Dict[str, Any]:
    """Handle screening edge cases using lightweight rule-based fallbacks."""
    if api_error:
        logger.warning("STT/API failure detected; continuing to next question")
        return {"action": "skip", "message": "Api unavailable. Moving to next question.", "retry": False}

    if stt_confidence < 0.6:
        logger.info("Low STT confidence detected; prompting retry")
        return {"action": "retry", "message": "Could you repeat that? The audio quality was unclear.", "retry": True}

    if language_mix:
        logger.info("Language mixing detected; requesting clarification")
        return {"action": "clarify", "message": "Please answer in English so I can evaluate clearly.", "retry": False}

    if not answer or not str(answer).strip():
        if attempts >= 3:
            logger.info("Answer missing after multiple attempts; skipping question")
            return {"action": "skip", "message": "No answer detected after several attempts. Skipping this question.", "retry": False}
        return {"action": "retry", "message": "Could you provide a short answer?", "retry": True}

    if background_noise:
        logger.info("Background noise detected; prompting retry")
        return {"action": "retry", "message": "Could you repeat that? There is background noise.", "retry": True}

    return {"action": "continue", "message": "Answer captured successfully.", "retry": False}


if __name__ == "__main__":
    sample = handle_edge_case(stt_confidence=0.4, language_mix=False, answer="", attempts=1, background_noise=True)
    out_path = os.path.join(os.path.dirname(__file__), "..", "data", "processed_data", "day31_edge_case_sample.json")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as handle:
        json.dump(sample, handle, indent=4)
    print(f"Day 31 sample generated at: {out_path}")
