import json
import os
import re
from typing import List, Dict, Any
from utils.logger import logger


# Default ATS scoring weights
DEFAULT_WEIGHTS = {
    "skill_match": 0.40,
    "experience_relevance": 0.25,
    "education_alignment": 0.15,
    "semantic_similarity": 0.20,
}


def _score_skill_match(candidate_skills: List[str], jd_skills: List[str]) -> float:
    """
    Computes skill match score as percentage of JD skills found in candidate profile.

    Args:
        candidate_skills: List of skills from candidate resume/profile.
        jd_skills: List of required skills from JD.

    Returns:
        float: Score 0-100.
    """
    if not jd_skills:
        return 50.0
    candidate_lower = {s.lower() for s in candidate_skills}
    matched = sum(1 for sk in jd_skills if sk.lower() in candidate_lower)
    return round((matched / len(jd_skills)) * 100, 2)


def _score_experience_relevance(candidate_years: float, required_years: float) -> float:
    """
    Computes experience relevance score by comparing candidate's years with required years.

    Args:
        candidate_years: Total years of experience the candidate has.
        required_years: Minimum years required by the JD.

    Returns:
        float: Score 0-100.
    """
    if required_years <= 0:
        return 80.0  # neutral if JD doesn't specify
    if candidate_years >= required_years:
        # Bonus for exceeding, capped at 100
        return min(100.0, 80.0 + (candidate_years - required_years) * 4.0)
    else:
        ratio = candidate_years / required_years
        return round(ratio * 80.0, 2)


def _score_education_alignment(candidate_degree: str, required_degree: str) -> float:
    """
    Computes education alignment score by comparing degree levels.

    Args:
        candidate_degree: Normalized degree from candidate (e.g., 'B.TECH').
        required_degree: Normalized degree from JD (e.g., 'B.TECH').

    Returns:
        float: Score 0-100.
    """
    if not required_degree:
        return 50.0  # default if missing
    if not candidate_degree:
        return 30.0

    degree_hierarchy = ["DIPLOMA", "BACHELORS", "B.SC", "B.E", "B.TECH", "M.SC", "MBA", "PHD"]

    def rank(d: str) -> int:
        d_upper = d.upper()
        for i, level in enumerate(degree_hierarchy):
            if level in d_upper:
                return i
        return -1

    req_rank = rank(required_degree)
    cand_rank = rank(candidate_degree)

    if req_rank < 0:
        return 50.0
    if cand_rank < 0:
        return 30.0
    if cand_rank >= req_rank:
        return 100.0
    else:
        # Partial credit for lower degree
        return max(0.0, round(60.0 - (req_rank - cand_rank) * 15.0, 2))


def compute_ats_score(
    candidate: Dict[str, Any],
    job: Dict[str, Any],
    weights: Dict[str, float] = None,
    semantic_score: float = None,
) -> Dict[str, Any]:
    """
    Day 13: Computes an ATS score for a candidate against a job description.
    
    PDF Documentation Content:
    The `compute_ats_score` function is the central scoring engine. It applies a configurable 
    weighted formula across four dimensions: (1) Skill Match – the proportion of required job 
    skills found in the candidate's profile (weight: 40%); (2) Experience Relevance – a comparison 
    of the candidate's total years of experience against the minimum required (weight: 25%); 
    (3) Education Alignment – a degree-hierarchy comparison to determine if the candidate meets 
    the educational threshold (weight: 15%); and (4) Semantic Similarity – a deep contextual 
    embedding score using sentence transformers to account for narrative alignment beyond keywords 
    (weight: 20%). All component scores are bounded 0-100, and missing data is handled gracefully 
    with neutral default scores to prevent unfair penalization.

    Args:
        candidate: Dict with keys 'skills' (list), 'experience_years' (float), 'degree' (str).
        job: Dict with keys 'skills' (list), 'min_experience_years' (float), 'required_degree' (str).
        weights: Optional dict of scoring weights. Defaults to DEFAULT_WEIGHTS.
        semantic_score: Pre-computed semantic similarity score (0-100). If None, defaults to 50.0.

    Returns:
        dict: Breakdown of component scores and final weighted score.
    """
    if weights is None:
        weights = DEFAULT_WEIGHTS

    # Validate weights sum to ~1.0
    total_weight = sum(weights.values())
    if abs(total_weight - 1.0) > 0.01:
        logger.warning(f"Weights sum to {total_weight:.2f}, expected 1.0. Normalizing.")
        weights = {k: v / total_weight for k, v in weights.items()}

    skill_score = _score_skill_match(
        candidate.get("skills", []),
        job.get("skills", [])
    )

    exp_score = _score_experience_relevance(
        float(candidate.get("experience_years", 0)),
        float(job.get("min_experience_years", 0))
    )

    edu_score = _score_education_alignment(
        candidate.get("degree", ""),
        job.get("required_degree", "")
    )

    sem_score = semantic_score if semantic_score is not None else 50.0

    final_score = round(
        skill_score * weights["skill_match"]
        + exp_score * weights["experience_relevance"]
        + edu_score * weights["education_alignment"]
        + sem_score * weights["semantic_similarity"],
        2
    )

    breakdown = {
        "skill_match_score": skill_score,
        "experience_relevance_score": exp_score,
        "education_alignment_score": edu_score,
        "semantic_similarity_score": round(sem_score, 2),
        "weights_used": weights,
        "final_ats_score": final_score,
    }

    logger.info(f"ATS Score computed: {final_score}")
    return breakdown


def batch_score_candidates(
    candidates: List[Dict[str, Any]],
    job: Dict[str, Any],
    weights: Dict[str, float] = None,
    semantic_scores: List[float] = None,
) -> List[Dict[str, Any]]:
    """
    Day 18: Batch-scores multiple candidates against a single job description.

    Args:
        candidates: List of candidate profile dicts.
        job: Job description dict.
        weights: Optional weight dict.
        semantic_scores: Optional list of pre-computed semantic scores (one per candidate).

    Returns:
        List of dicts each containing candidate_id, name, and score breakdown.
    """
    results = []
    for i, candidate in enumerate(candidates):
        sem_score = semantic_scores[i] if semantic_scores and i < len(semantic_scores) else None
        score = compute_ats_score(candidate, job, weights=weights, semantic_score=sem_score)
        results.append({
            "candidate_id": candidate.get("id", i),
            "candidate_name": candidate.get("name", f"Candidate_{i}"),
            **score
        })
    return results


if __name__ == "__main__":
    root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    output_file = os.path.join(root_dir, "data", "processed_data", "day13_sample.json")

    sample_candidate = {
        "id": "C001",
        "name": "Ravi Sharma",
        "skills": ["PLC", "SCADA", "Preventive Maintenance", "Root Cause Analysis", "Hydraulics"],
        "experience_years": 5,
        "degree": "B.TECH",
    }

    sample_job = {
        "title": "Maintenance Engineer",
        "skills": ["PLC", "SCADA", "CMMS", "Root Cause Analysis", "Mechanical Systems", "Hydraulics"],
        "min_experience_years": 4,
        "required_degree": "B.TECH",
    }

    result = compute_ats_score(sample_candidate, sample_job, semantic_score=72.5)
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    with open(output_file, "w", encoding="utf-8") as handle:
        json.dump({"candidate": sample_candidate, "job": sample_job, "ats_result": result}, handle, indent=4)
    print(f"Day 13 sample generated at: {output_file}")
