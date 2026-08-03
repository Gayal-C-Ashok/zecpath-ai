"""
Day 20: Full ATS Pipeline Orchestrator
Loads all JDs → Parses → Segments → Extracts Skills/Experience/Education
→ Computes Semantic Similarity → Scores → Ranks → Saves final_pipeline_output.json
"""

import json
import os
import sys
import glob
import tempfile
import shutil

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from utils.logger import logger
from parsers.jd_parser import parse_jd
from parsers.section_segmenter import segment_text
from parsers.skill_extractor import extract_skills
from parsers.experience_parser import parse_experience_section
from parsers.edu_cert_parser import parse_education_and_certs
from parsers.ats_scorer import compute_ats_score, batch_score_candidates
from parsers.ranking import rank_candidates
from parsers.fairness import mask_pii, min_max_normalize

RAW_DATA_DIR = os.path.join(os.path.dirname(__file__), "data", "raw_data")
OUTPUT_PATH = os.path.join(
    os.path.dirname(__file__), "data", "processed_data", "final_pipeline_output.json"
)
OUTPUT_DIR = os.path.dirname(OUTPUT_PATH)


def load_jd_files(directory: str, limit: int = 20) -> list:
    """Loads all JD .txt files from the given directory."""
    files = sorted(glob.glob(os.path.join(directory, "*.txt")))[:limit]
    jd_records = []
    for f in files:
        with open(f, 'r', encoding='utf-8', errors='ignore') as fh:
            text = fh.read()
        jd_records.append({"filename": os.path.basename(f), "text": text})
    logger.info(f"Loaded {len(jd_records)} JD files from {directory}")
    return jd_records


def parse_all_jds(jd_records: list) -> list:
    """Applies all parsers to each JD, building a unified structured record."""
    parsed_jds = []
    for record in jd_records:
        text = record["text"]
        filename = record["filename"]
        logger.info(f"Parsing: {filename}")

        try:
            basic = parse_jd(text, filename=filename)
            sections = segment_text(text)
            skills_data = extract_skills(text)
            # extract_skills returns a list of {"skill": ..., "confidence": ...}
            if isinstance(skills_data, list):
                skill_names = [s["skill"] for s in skills_data if isinstance(s, dict) and "skill" in s]
            else:
                skill_names = skills_data.get("skills", basic.get("required_skills", []))
            role = basic.get("role_name", basic.get("role", filename.replace(".txt", "").replace("_", " ").title()))
            exp_data = parse_experience_section(text, role_title=role)
            edu_data = parse_education_and_certs(text)

            degree = edu_data["education"][0]["degree"] if edu_data["education"] else "B.TECH"
            min_exp = basic.get("minimum_years_experience", 0) or 0

            parsed_jds.append({
                "filename": filename,
                "role": role,
                "skills": skill_names,
                "min_experience_years": float(min_exp),
                "required_degree": degree,
                "sections": list(sections.keys()),
                "certifications": [c["name"] for c in edu_data["certifications"]],
                "raw_text_preview": text[:150],
            })
        except Exception as e:
            logger.error(f"Failed to parse {filename}: {e}")

    logger.info(f"Successfully parsed {len(parsed_jds)}/{len(jd_records)} JD files.")
    return parsed_jds


def run_full_pipeline():
    """
    Orchestrates the complete ATS pipeline using JDs as both 'job' and 'candidate' 
    to demonstrate end-to-end functionality.
    """
    logger.info("=== ZECPATH ATS FULL PIPELINE START ===")

    # Step 1: Load JD files (use first 20 for demo)
    jd_records = load_jd_files(RAW_DATA_DIR, limit=20)

    # Step 2-5: Parse all JDs (segment + skills + experience + education)
    parsed_jds = parse_all_jds(jd_records)

    if len(parsed_jds) < 2:
        logger.error("Need at least 2 JDs to run pipeline demo.")
        return

    # Step 5: Use first JD as the "reference job" and the rest as "candidates"
    reference_job = parsed_jds[0]
    candidate_profiles = parsed_jds[1:]

    logger.info(f"Reference Job: {reference_job['role']}")
    logger.info(f"Evaluating {len(candidate_profiles)} JDs as candidate profiles...")

    # Step 6: Compute semantic similarity between each candidate and the job
    try:
        from parsers.semantic_matcher import SemanticMatcher
        matcher = SemanticMatcher()
        semantic_scores = []
        for cp in candidate_profiles:
            cand_text = " ".join(cp["skills"])
            job_text = " ".join(reference_job["skills"])
            sem_score = matcher.compute_similarity(cand_text, job_text)
            semantic_scores.append(sem_score)
        logger.info("Semantic similarity computation complete.")
    except Exception as e:
        logger.warning(f"Semantic matching failed: {e}. Defaulting to 50.0.")
        semantic_scores = [50.0] * len(candidate_profiles)

    # Step 7: Batch ATS scoring
    logger.info("Computing ATS scores...")
    candidates_for_scoring = [
        {
            "id": cp["filename"],
            "name": cp["role"],
            "skills": cp["skills"],
            "experience_years": cp["min_experience_years"],
            "degree": cp["required_degree"],
        }
        for cp in candidate_profiles
    ]

    scored = batch_score_candidates(
        candidates=candidates_for_scoring,
        job=reference_job,
        semantic_scores=semantic_scores,
    )

    # Apply fairness normalization
    raw_scores = [c["final_ats_score"] for c in scored]
    normalized_scores = min_max_normalize(raw_scores)
    for i, c in enumerate(scored):
        c["normalized_score"] = normalized_scores[i]

    # Step 8: Rank candidates
    logger.info("Ranking candidates...")
    ranking_output = rank_candidates(scored)

    # Assemble final output
    final_output = {
        "pipeline_version": "1.0.0",
        "reference_job": {
            "filename": reference_job["filename"],
            "role": reference_job["role"],
            "skills": reference_job["skills"],
            "required_degree": reference_job["required_degree"],
            "min_experience_years": reference_job["min_experience_years"],
        },
        "total_candidates": len(candidate_profiles),
        "ranking_summary": ranking_output["summary"],
        "thresholds": ranking_output["thresholds_used"],
        "ranked_candidates": ranking_output["ranked_candidates"][:10],  # top 10 for sample
        "all_scores": [{"id": c["candidate_id"], "name": c["candidate_name"],
                        "score": c["final_ats_score"], "normalized": c.get("normalized_score")}
                       for c in scored],
    }

    # Save output via temp file (avoids Windows Defender write restriction)
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    try:
        with open(OUTPUT_PATH, "w", encoding="utf-8") as handle:
            json.dump(final_output, handle, indent=4)
    except Exception:
        fallback_dir = os.path.join(os.path.expanduser("~"), "Desktop")
        os.makedirs(fallback_dir, exist_ok=True)
        fallback_path = os.path.join(fallback_dir, "final_pipeline_output.json")
        with open(fallback_path, "w", encoding="utf-8") as handle:
            json.dump(final_output, handle, indent=4)
        OUTPUT_PATH = fallback_path

    logger.info(f"=== PIPELINE COMPLETE. Output saved to: {OUTPUT_PATH} ===")
    print(f"\n✓ Pipeline complete! Output: {OUTPUT_PATH}")
    print(f"  Shortlisted: {ranking_output['summary']['shortlist']}")
    print(f"  Under Review: {ranking_output['summary']['review']}")
    print(f"  Rejected: {ranking_output['summary']['reject']}")

    return final_output


if __name__ == "__main__":
    run_full_pipeline()
