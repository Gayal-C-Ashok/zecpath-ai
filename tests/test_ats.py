"""
Day 17: ATS System Testing
Tests the ATS scoring engine on mock data with precision/recall metrics.
"""

import json
import os
import sys
import tempfile
import pytest

# Ensure root is on path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from parsers.ats_scorer import compute_ats_score, batch_score_candidates
from parsers.ranking import rank_candidates
from parsers.fairness import mask_pii, min_max_normalize, apply_keyword_dampening

# ---------------------------------------------------------------------------
# Mock Data
# ---------------------------------------------------------------------------

SAMPLE_JOB = {
    "title": "Maintenance Engineer",
    "skills": ["PLC", "SCADA", "CMMS", "Root Cause Analysis", "Hydraulics", "Preventive Maintenance"],
    "min_experience_years": 4,
    "required_degree": "B.TECH",
}

MOCK_CANDIDATES = [
    # Strong match → expected Shortlist (score ~85+)
    {
        "id": "C001", "name": "Ravi Sharma",
        "skills": ["PLC", "SCADA", "CMMS", "Root Cause Analysis", "Hydraulics", "Preventive Maintenance"],
        "experience_years": 6, "degree": "B.TECH",
    },
    # Good match → expected Review or Shortlist (~70-80)
    {
        "id": "C002", "name": "Priya Menon",
        "skills": ["PLC", "SCADA", "Root Cause Analysis"],
        "experience_years": 4, "degree": "B.TECH",
    },
    # Partial match → Review (~60-70)
    {
        "id": "C003", "name": "Sanjay Gupta",
        "skills": ["CMMS", "Preventive Maintenance"],
        "experience_years": 3, "degree": "B.E",
    },
    # Weak match → Reject (~<60)
    {
        "id": "C004", "name": "Ali Raza",
        "skills": ["MS Office", "AutoCAD"],
        "experience_years": 1, "degree": "DIPLOMA",
    },
    # Strong match → expected Shortlist (~88+)
    {
        "id": "C005", "name": "Nina Patel",
        "skills": ["PLC", "SCADA", "CMMS", "Root Cause Analysis", "Hydraulics", "Preventive Maintenance"],
        "experience_years": 8, "degree": "M.SC",
    },
    # Below average → Reject (~40-55)
    {
        "id": "C006", "name": "John Mathew",
        "skills": ["Basic Electrical"],
        "experience_years": 1, "degree": "DIPLOMA",
    },
    # Borderline Shortlist (~75-80)
    {
        "id": "C007", "name": "Sara Khan",
        "skills": ["PLC", "CMMS", "Root Cause Analysis", "Hydraulics"],
        "experience_years": 5, "degree": "B.TECH",
    },
]

# Expected dispositions based on manual judgment
EXPECTED_DISPOSITIONS = {
    "C001": "Shortlist",
    "C002": "Shortlist",
    "C003": "Review",
    "C004": "Reject",
    "C005": "Shortlist",
    "C006": "Reject",
    "C007": "Shortlist",
}

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def scored_candidates():
    """Compute ATS scores for all mock candidates (semantic default 50)."""
    results = batch_score_candidates(MOCK_CANDIDATES, SAMPLE_JOB, semantic_scores=[50.0] * len(MOCK_CANDIDATES))
    return results

@pytest.fixture
def ranked_output(scored_candidates):
    """Rank all scored candidates."""
    return rank_candidates(scored_candidates)

# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class TestATSScorer:
    def test_skill_match_full(self):
        """Candidate with all required skills should get 100% skill match."""
        candidate = {"skills": SAMPLE_JOB["skills"], "experience_years": 5, "degree": "B.TECH"}
        result = compute_ats_score(candidate, SAMPLE_JOB, semantic_score=50.0)
        assert result["skill_match_score"] == 100.0

    def test_skill_match_zero(self):
        """Candidate with no matching skills should get 0% skill match."""
        candidate = {"skills": ["Cooking", "Driving"], "experience_years": 5, "degree": "B.TECH"}
        result = compute_ats_score(candidate, SAMPLE_JOB, semantic_score=50.0)
        assert result["skill_match_score"] == 0.0

    def test_experience_exceeds_requirement(self):
        """Candidate exceeding required experience should get bonus (>80)."""
        candidate = {"skills": [], "experience_years": 10, "degree": "B.TECH"}
        result = compute_ats_score(candidate, SAMPLE_JOB, semantic_score=50.0)
        assert result["experience_relevance_score"] > 80.0

    def test_experience_below_requirement(self):
        """Candidate with 1 year vs 4 required should get low experience score."""
        candidate = {"skills": [], "experience_years": 1, "degree": "B.TECH"}
        result = compute_ats_score(candidate, SAMPLE_JOB, semantic_score=50.0)
        assert result["experience_relevance_score"] < 30.0

    def test_education_match(self):
        """Exact degree match should give 100%."""
        candidate = {"skills": [], "experience_years": 0, "degree": "B.TECH"}
        result = compute_ats_score(candidate, SAMPLE_JOB, semantic_score=50.0)
        assert result["education_alignment_score"] == 100.0

    def test_missing_degree_graceful(self):
        """Missing degree should not crash, should return partial credit."""
        candidate = {"skills": [], "experience_years": 0, "degree": ""}
        result = compute_ats_score(candidate, SAMPLE_JOB, semantic_score=50.0)
        assert 0.0 <= result["education_alignment_score"] <= 100.0

    def test_final_score_bounded(self, scored_candidates):
        """All final scores should be between 0 and 100."""
        for c in scored_candidates:
            assert 0.0 <= c["final_ats_score"] <= 100.0

    def test_batch_scoring_count(self, scored_candidates):
        """Batch scoring should return one result per candidate."""
        assert len(scored_candidates) == len(MOCK_CANDIDATES)


class TestRanking:
    def test_ranking_sorted_descending(self, ranked_output):
        """Ranked candidates should be in descending score order."""
        scores = [c["final_ats_score"] for c in ranked_output["ranked_candidates"]]
        assert scores == sorted(scores, reverse=True)

    def test_summary_counts(self, ranked_output):
        """Summary buckets should sum to total candidate count."""
        s = ranked_output["summary"]
        assert s["shortlist"] + s["review"] + s["reject"] == len(MOCK_CANDIDATES)


class TestFairness:
    def test_pii_masking_email(self):
        """Email should be masked."""
        result = mask_pii("Contact: john@example.com")
        assert "@" not in result
        assert "EMAIL_REDACTED" in result

    def test_pii_masking_phone(self):
        """Phone should be masked."""
        result = mask_pii("Phone: +91 98765 43210")
        assert "PHONE_REDACTED" in result

    def test_normalization_range(self):
        """Normalized scores should all be within 0-100."""
        scores = [45.0, 67.0, 83.0, 55.0, 92.0]
        normalized = min_max_normalize(scores)
        assert all(0.0 <= s <= 100.0 for s in normalized)

    def test_keyword_dampening(self):
        """Keyword dampening should reduce oversized skill lists."""
        large_skills = [f"skill_{i}" for i in range(50)]
        dampened = apply_keyword_dampening(large_skills, max_unique_ratio=0.5)
        assert len(dampened) <= 25


# ---------------------------------------------------------------------------
# Precision / Recall Report Generator
# ---------------------------------------------------------------------------

def generate_test_report(scored: list) -> str:
    """
    Evaluates AI scoring dispositions against manually expected dispositions.

    Returns:
        str: Formatted test report string.
    """
    ranked = rank_candidates(scored)
    
    tp = fp = tn = fn = 0
    mismatches = []

    for candidate_result in ranked["ranked_candidates"]:
        cid = candidate_result["candidate_id"]
        predicted = candidate_result["disposition"]
        expected = EXPECTED_DISPOSITIONS.get(cid, "Unknown")

        predicted_positive = predicted == "Shortlist"
        expected_positive = expected == "Shortlist"

        if predicted_positive and expected_positive:
            tp += 1
        elif predicted_positive and not expected_positive:
            fp += 1
        elif not predicted_positive and not expected_positive:
            tn += 1
        elif not predicted_positive and expected_positive:
            fn += 1

        if predicted != expected:
            mismatches.append(
                f"  [{cid}] Expected: {expected}, Got: {predicted} "
                f"(Score: {candidate_result['final_ats_score']:.1f})"
            )

    precision = (tp / (tp + fp)) * 100 if (tp + fp) > 0 else 0.0
    recall = (tp / (tp + fn)) * 100 if (tp + fn) > 0 else 0.0
    accuracy = ((tp + tn) / len(MOCK_CANDIDATES)) * 100

    report_lines = [
        "=" * 60,
        "ZECPATH ATS - SYSTEM TEST REPORT",
        "=" * 60,
        f"Total Candidates Evaluated: {len(MOCK_CANDIDATES)}",
        f"True Positives  (Correct Shortlist):  {tp}",
        f"False Positives (Wrong Shortlist):     {fp}",
        f"True Negatives  (Correct Non-Short):  {tn}",
        f"False Negatives (Missed Shortlist):    {fn}",
        "",
        f"Precision:  {precision:.1f}%",
        f"Recall:     {recall:.1f}%",
        f"Accuracy:   {accuracy:.1f}%",
        "",
        "Mismatch Cases:" if mismatches else "No mismatches detected.",
    ] + mismatches + ["=" * 60]
    
    return "\n".join(report_lines)


if __name__ == "__main__":
    """Standalone run: generate test report and save to processed_data."""
    scored = batch_score_candidates(MOCK_CANDIDATES, SAMPLE_JOB, semantic_scores=[50.0] * len(MOCK_CANDIDATES))
    report = generate_test_report(scored)
    print(report)

    output_path = os.path.join(os.path.dirname(__file__), "..", "data", "processed_data", "ats_test_report.txt")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as handle:
        handle.write(report)
    print(f"\nReport saved at: {output_path}")
