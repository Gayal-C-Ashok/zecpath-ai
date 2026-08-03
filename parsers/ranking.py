import json
import os
from typing import List, Dict, Any, Optional
from utils.logger import logger

# Default thresholds
DEFAULT_THRESHOLDS = {
    "shortlist": 75.0,
    "review": 60.0,
    # below 60 -> reject
}


def rank_candidates(
    scored_candidates: List[Dict[str, Any]],
    thresholds: Optional[Dict[str, float]] = None,
) -> Dict[str, Any]:
    """
    Day 14: Sorts and shortlists candidates based on ATS scores.
    
    PDF Documentation Content:
    The `rank_candidates` function implements a transparent, configurable shortlisting system.
    Candidates are sorted in descending order of their final ATS score, then assigned a 
    disposition bucket: 'Shortlist' (score >= 75), 'Review' (60 <= score < 75), or 
    'Reject' (score < 60). The thresholds are fully configurable via the `thresholds` 
    argument, enabling HR teams to tune sensitivity based on job criticality. The output 
    includes a ranked list with absolute ranks, disposition labels, and a summary count 
    for each bucket, making it immediately usable for dashboard or report generation.

    Args:
        scored_candidates: List of dicts from ats_scorer.batch_score_candidates or compute_ats_score.
                           Each must have 'final_ats_score', 'candidate_id', 'candidate_name'.
        thresholds: Dict with 'shortlist' and 'review' float values. Defaults to DEFAULT_THRESHOLDS.

    Returns:
        dict: Contains 'ranked_candidates' (list with rank and disposition), 'summary' (count per bucket).
    """
    if thresholds is None:
        thresholds = DEFAULT_THRESHOLDS

    shortlist_thresh = thresholds.get("shortlist", 75.0)
    review_thresh = thresholds.get("review", 60.0)

    # Sort by final_ats_score descending
    sorted_candidates = sorted(
        scored_candidates,
        key=lambda x: x.get("final_ats_score", 0.0),
        reverse=True,
    )

    ranked = []
    summary = {"shortlist": 0, "review": 0, "reject": 0}

    for rank, candidate in enumerate(sorted_candidates, start=1):
        score = candidate.get("final_ats_score", 0.0)

        if score >= shortlist_thresh:
            disposition = "Shortlist"
            summary["shortlist"] += 1
        elif score >= review_thresh:
            disposition = "Review"
            summary["review"] += 1
        else:
            disposition = "Reject"
            summary["reject"] += 1

        ranked.append({
            "rank": rank,
            "candidate_id": candidate.get("candidate_id", ""),
            "candidate_name": candidate.get("candidate_name", ""),
            "final_ats_score": score,
            "disposition": disposition,
            "score_breakdown": {
                "skill_match": candidate.get("skill_match_score", 0.0),
                "experience": candidate.get("experience_relevance_score", 0.0),
                "education": candidate.get("education_alignment_score", 0.0),
                "semantic": candidate.get("semantic_similarity_score", 0.0),
            },
        })

    logger.info(
        f"Ranked {len(ranked)} candidates: {summary['shortlist']} Shortlisted, "
        f"{summary['review']} Under Review, {summary['reject']} Rejected."
    )

    return {
        "thresholds_used": thresholds,
        "ranked_candidates": ranked,
        "summary": summary,
    }


if __name__ == "__main__":
    root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    output_file = os.path.join(root_dir, "data", "processed_data", "day14_sample.json")

    mock_scored = [
        {"candidate_id": "C001", "candidate_name": "Ravi Sharma", "final_ats_score": 82.4,
         "skill_match_score": 90, "experience_relevance_score": 80, "education_alignment_score": 100, "semantic_similarity_score": 60},
        {"candidate_id": "C002", "candidate_name": "Priya Menon", "final_ats_score": 74.1,
         "skill_match_score": 70, "experience_relevance_score": 72, "education_alignment_score": 85, "semantic_similarity_score": 68},
        {"candidate_id": "C003", "candidate_name": "Sanjay Gupta", "final_ats_score": 65.5,
         "skill_match_score": 60, "experience_relevance_score": 65, "education_alignment_score": 75, "semantic_similarity_score": 55},
        {"candidate_id": "C004", "candidate_name": "Ali Raza", "final_ats_score": 55.0,
         "skill_match_score": 45, "experience_relevance_score": 60, "education_alignment_score": 60, "semantic_similarity_score": 50},
        {"candidate_id": "C005", "candidate_name": "Nina Patel", "final_ats_score": 88.9,
         "skill_match_score": 95, "experience_relevance_score": 90, "education_alignment_score": 100, "semantic_similarity_score": 72},
        {"candidate_id": "C006", "candidate_name": "John Mathew", "final_ats_score": 40.0,
         "skill_match_score": 30, "experience_relevance_score": 40, "education_alignment_score": 60, "semantic_similarity_score": 35},
        {"candidate_id": "C007", "candidate_name": "Sara Khan", "final_ats_score": 76.8,
         "skill_match_score": 75, "experience_relevance_score": 78, "education_alignment_score": 85, "semantic_similarity_score": 70},
    ]

    result = rank_candidates(mock_scored)
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    with open(output_file, "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=4)
    print(f"Day 14 sample generated at: {output_file}")
