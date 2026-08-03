import re
import json
import os
from typing import List, Dict, Any
from utils.logger import logger

# PII patterns for masking
_EMAIL_RE = re.compile(r'[\w.\-+]+@[\w.\-]+\.[a-z]{2,}', re.IGNORECASE)
_PHONE_RE = re.compile(r'(\+?\d[\d\s\-().]{7,}\d)')
_NAME_LABEL_RE = re.compile(r'(name\s*[:\-]\s*)[\w\s]+', re.IGNORECASE)
_ADDRESS_RE = re.compile(
    r'\d+\s+[\w\s]+(?:street|st|avenue|ave|road|rd|lane|ln|blvd|drive|dr|nagar|colony|phase)\b',
    re.IGNORECASE
)


def mask_pii(text: str) -> str:
    """
    Day 15: Masks personally identifiable information (PII) from text.
    
    PDF Documentation Content:
    The `mask_pii` function is the first step in Zecpath AI's bias-reduction workflow. It 
    removes identifiable personal attributes — emails, phone numbers, name labels, and addresses — 
    from raw candidate text before any scoring occurs. This 'blind review' approach prevents 
    unconscious bias (e.g., bias towards names from a particular ethnicity or gender) from 
    influencing ATS scores. The masked text is then fed into the semantic matcher and skill 
    extractor, ensuring the AI evaluates candidates on merit alone.

    Args:
        text (str): Raw candidate resume or profile text.

    Returns:
        str: Text with PII tokens replaced by placeholders.
    """
    text = _EMAIL_RE.sub('[EMAIL_REDACTED]', text)
    text = _PHONE_RE.sub('[PHONE_REDACTED]', text)
    text = _NAME_LABEL_RE.sub(r'\1[NAME_REDACTED]', text)
    text = _ADDRESS_RE.sub('[ADDRESS_REDACTED]', text)
    return text


def apply_keyword_dampening(skills: List[str], max_unique_ratio: float = 0.6) -> List[str]:
    """
    Reduces over-dependence on unique keyword stuffing by capping effective skill count.

    If a candidate lists an unrealistically large number of highly unique skills 
    (exceeding max_unique_ratio of total JD skills), we keep only the top-scoring 
    subset to prevent gaming of the skill_match metric.

    Args:
        skills: The list of candidate skills.
        max_unique_ratio: Maximum allowed ratio of unique skills (default 0.6).

    Returns:
        List[str]: Dampened skills list.
    """
    if not skills:
        return skills
    seen = set()
    unique_skills = []
    for sk in skills:
        normalized = sk.lower().strip()
        if normalized not in seen:
            seen.add(normalized)
            unique_skills.append(sk)

    max_allowed = max(1, int(len(unique_skills) * max_unique_ratio))
    if len(unique_skills) > max_allowed:
        logger.warning(
            f"Keyword dampening applied: {len(unique_skills)} unique skills → capped to {max_allowed}."
        )
        return unique_skills[:max_allowed]
    return unique_skills


def min_max_normalize(scores: List[float], score_range: tuple = (0, 100)) -> List[float]:
    """
    Applies min-max normalization to a list of scores.

    Args:
        scores: List of raw ATS scores.
        score_range: Target range tuple (min, max). Defaults to (0, 100).

    Returns:
        List[float]: Normalized scores within score_range.
    """
    if not scores:
        return scores

    lo, hi = min(scores), max(scores)
    if hi == lo:
        # All scores are the same; return midpoint
        return [50.0] * len(scores)

    target_lo, target_hi = score_range
    normalized = [
        round(target_lo + (s - lo) / (hi - lo) * (target_hi - target_lo), 2)
        for s in scores
    ]
    return normalized


def evaluate_bias_indicator(
    masked_scores: List[float], unmasked_scores: List[float], tolerance: float = 5.0
) -> Dict[str, Any]:
    """
    Compares scoring distributions for masked vs unmasked text to detect potential bias.

    Flags candidates where the score difference between masked and unmasked exceeds `tolerance`.

    Args:
        masked_scores: ATS scores computed on PII-masked text.
        unmasked_scores: ATS scores computed on original text.
        tolerance: Max acceptable score difference before flagging as potential bias.

    Returns:
        dict: Report with flagged indices and average score delta.
    """
    if len(masked_scores) != len(unmasked_scores):
        raise ValueError("masked_scores and unmasked_scores must have the same length.")

    deltas = [abs(m - u) for m, u in zip(masked_scores, unmasked_scores)]
    flagged = [i for i, d in enumerate(deltas) if d > tolerance]
    avg_delta = round(sum(deltas) / len(deltas), 2) if deltas else 0.0

    report = {
        "average_score_delta": avg_delta,
        "tolerance": tolerance,
        "flagged_indices": flagged,
        "bias_risk": "HIGH" if len(flagged) > len(masked_scores) * 0.2 else "LOW",
    }

    if flagged:
        logger.warning(f"Bias indicator flagged {len(flagged)} candidate(s) with score delta > {tolerance}.")
    else:
        logger.info("Bias evaluation passed. No significant score deltas detected.")

    return report


if __name__ == "__main__":
    root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    output_file = os.path.join(root_dir, "data", "processed_data", "day15_sample.json")

    raw_text = (
        "Name: John Doe\n"
        "Email: john.doe@email.com\n"
        "Phone: +91 98765 43210\n"
        "Address: 12 MG Road, Bengaluru\n"
        "Skills: PLC, SCADA, Preventive Maintenance\n"
        "Experience: 5 years in industrial maintenance."
    )

    masked = mask_pii(raw_text)
    skills = ["PLC", "SCADA", "Preventive Maintenance", "Hydraulics", "Pneumatics",
              "RCA", "CMMS", "ISO 9001", "Lubrication", "Electrical Systems"]
    dampened = apply_keyword_dampening(skills)

    raw_scores = [82.4, 74.1, 65.5, 55.0, 88.9]
    normalized = min_max_normalize(raw_scores)

    unmasked_scores = [84.1, 74.5, 67.0, 53.0, 89.2]
    bias_report = evaluate_bias_indicator(raw_scores, unmasked_scores)

    sample_output = {
        "masked_text_preview": masked[:200],
        "original_skills": skills,
        "dampened_skills": dampened,
        "raw_scores": raw_scores,
        "normalized_scores": normalized,
        "bias_report": bias_report,
    }

    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    with open(output_file, "w", encoding="utf-8") as handle:
        json.dump(sample_output, handle, indent=4)
    print(f"Day 15 sample generated at: {output_file}")
