# Scoring Logic – Zecpath ATS

## Overview

The ATS score is a weighted composite of four independent dimensions, each capturing a different aspect of candidate-job fit:

```
Final Score = (skill_match × 0.40)
            + (experience_relevance × 0.25)
            + (education_alignment × 0.15)
            + (semantic_similarity × 0.20)
```

All component scores are in the range **[0, 100]**.

---

## 1. Skill Match Score (Weight: 40%)

**Formula:**
```
skill_match_score = (# JD skills found in candidate profile / total JD skills) × 100
```

**Rationale:** Skill coverage is the most direct indicator of technical fit. A weight of 40% makes it the dominant factor. An exact keyword match (case-insensitive) is used.

**Example:**
- JD requires: `[PLC, SCADA, CMMS, Root Cause Analysis, Hydraulics]` (5 skills)
- Candidate has: `[PLC, SCADA, Root Cause Analysis]`
- Score = (3/5) × 100 = **60.0**

---

## 2. Experience Relevance Score (Weight: 25%)

**Formula:**
```
If candidate_years >= required_years:
    score = min(100, 80 + (candidate_years - required_years) × 4)
Else:
    score = (candidate_years / required_years) × 80
```

**Rationale:** Experience beyond the requirement earns a bonus (up to 100), rewarding senior candidates. Under-qualified candidates receive proportional partial credit rather than a hard zero, avoiding over-penalization for slightly short tenures.

**Example:**
- Required: 4 years, Candidate has: 6 years
- Score = min(100, 80 + 2 × 4) = **88.0**

---

## 3. Education Alignment Score (Weight: 15%)

**Degree Hierarchy (ascending):**
```
DIPLOMA → BACHELORS → B.SC → B.E → B.TECH → M.SC → MBA → PHD
```

**Formula:**
```
If candidate_degree_rank >= required_degree_rank:
    score = 100
Else:
    score = max(0, 60 - (required_rank - candidate_rank) × 15)
```

**Rationale:** Higher education than required is always acceptable (score = 100). Each step below the requirement deducts 15 points, ensuring proportional penalties.

**Example:**
- Required: B.TECH (rank 4), Candidate: DIPLOMA (rank 0)
- Score = max(0, 60 - 4 × 15) = **0.0**

---

## 4. Semantic Similarity Score (Weight: 20%)

**Algorithm:**
1. Encode candidate skills text and JD skills text using `all-MiniLM-L6-v2`
2. Compute cosine similarity of the two 384-dimensional vectors
3. Scale to [0, 100]

**Formula:**
```
semantic_score = cosine_similarity(embed(text1), embed(text2)) × 100
```

**Rationale:** Keyword-based matching misses synonyms and contextual relevance (e.g., "HVAC systems" vs "climate control engineering"). Semantic embeddings capture intent and context, complementing the rule-based components.

---

## Handling Missing Data

| Missing Field | Default Score |
|---|---|
| No JD skills listed | Skill Match = 50.0 (neutral) |
| No required degree | Education = 50.0 (neutral) |
| No semantic score provided | Semantic = 50.0 (neutral) |
| Required experience = 0 | Experience = 80.0 (favourable) |
| Candidate degree missing | Education = 30.0 (slight penalty) |

---

## Score Normalization (Fairness)

After individual scoring, `min_max_normalize()` is applied across the candidate pool:

```
normalized = target_min + (score - pool_min) / (pool_max - pool_min) × (target_max - target_min)
```

This ensures relative fairness when score ranges are compressed in a highly homogeneous candidate pool.

---

## Shortlisting Thresholds

| Score Range | Disposition |
|---|---|
| ≥ 75 | **Shortlist** |
| 60 – 74 | **Review** |
| < 60 | **Reject** |

Thresholds are configurable in `parsers/ranking.py → DEFAULT_THRESHOLDS`.
