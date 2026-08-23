# utils/production_ready.py
"""Production‑ready helper utilities for Zecpath AI.

The functions in this module are intended to be imported by the various AI
modules before they emit scores or responses. They enforce clamping, formatting
and robust error handling with exponential back‑off.
"""

import time
from typing import Callable, Any, Dict

# Use the shared Loguru logger from utils.logger
from utils import logger as prod_logger

def validate_all_scores(scores: Dict[str, float]) -> Dict[str, float]:
    """Clamp every score in ``scores`` to the 0‑100 range.

    Parameters
    ----------
    scores: dict
        Mapping from round name to raw score (may be outside bounds).

    Returns
    -------
    dict
        Same keys with values forced into ``[0, 100]``.
    """
    validated = {}
    for key, value in scores.items():
        if value is None:
            clamped = 0.0
        else:
            clamped = max(0.0, min(100.0, float(value)))
        validated[key] = clamped
    return validated

def format_recruiter_output(data: Dict[str, Any]) -> str:
    """Convert a raw pipeline JSON into a recruiter‑friendly plain‑text summary.

    Example output::

        Candidate: John Doe (ID: cand_001)
        Overall Fit: 78 / 100
        Scores:
          • ATS: 80
          • Screening: 75
          • HR Interview: 70
          • Technical: 85
          • Machine Test: 70
        Decision: Selected
        Highlights: Strong Python experience, good communication.
    """
    lines = []
    lines.append(f"Candidate: {data.get('name', 'N/A')} (ID: {data.get('candidate_id', 'N/A')})")
    lines.append(f"Overall Fit: {data.get('hiring_fit_score', 'N/A')} / 100")
    lines.append("Scores:")
    for round_name in ["ats_score", "screening_score", "hr_score", "technical_score", "machine_test_score"]:
        score = data.get(round_name, "-")
        pretty_name = round_name.replace('_', ' ').title()
        lines.append(f"  • {pretty_name}: {score}")
    lines.append(f"Decision: {data.get('final_decision', 'N/A')}")
    lines.append(f"Highlights: {data.get('highlights', 'N/A')}")
    return "\n".join(lines)

def error_handler(func: Callable, *args, max_retries: int = 3, backoff_factor: float = 0.5, **kwargs) -> Any:
    """Execute ``func`` with retry‑with‑backoff semantics.

    Parameters
    ----------
    func: callable
        Function to invoke.
    max_retries: int, default 3
        Number of attempts before raising the exception.
    backoff_factor: float, default 0.5
        Sleep time multiplier; actual sleep = backoff_factor * (2 ** attempt).
    *args, **kwargs: any
        Arguments passed to ``func``.
    """
    attempt = 0
    while True:
        try:
            return func(*args, **kwargs)
        except Exception as exc:  # pylint: disable=broad-except
            if attempt >= max_retries:
                prod_logger.error("Function %s failed after %s retries", func.__name__, attempt, exc_info=exc)
                raise
            sleep_time = backoff_factor * (2 ** attempt)
            prod_logger.warning(
                "Retry %s/%s for %s after %.2fs due to %s",
                attempt + 1,
                max_retries,
                func.__name__,
                sleep_time,
                exc,
            )
            time.sleep(sleep_time)
            attempt += 1

if __name__ == "__main__":
    # Demonstrate clamping and formatting
    raw = {
        "candidate_id": "cand_001",
        "name": "Alice Example",
        "ats_score": 105,
        "screening_score": -5,
        "hr_score": 78,
        "technical_score": 88,
        "machine_test_score": 92,
        "hiring_fit_score": 84,
        "final_decision": "Selected",
        "highlights": "Strong Python, good communication",
    }
    # Validate scores
    scores = {k: raw[k] for k in raw if k.endswith('_score')}
    validated = validate_all_scores(scores)
    raw.update(validated)
    formatted = format_recruiter_output(raw)
    from pathlib import Path
    out_path = Path("data/processed_data/day65_production_ready_sample.txt")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(formatted)
    prod_logger.info(f"Sample recruiter output written to {out_path}")
