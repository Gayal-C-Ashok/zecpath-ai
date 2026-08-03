"""
Day 16: ATS API Design & Integration
FastAPI application exposing core ATS endpoints with async background processing.
"""

import json
import os
import tempfile
from typing import List, Optional, Any, Dict
from fastapi import FastAPI, BackgroundTasks, HTTPException
from pydantic import BaseModel, Field
from utils.logger import logger

app = FastAPI(
    title="Zecpath ATS API",
    description="AI-powered Applicant Tracking System for Maintenance Engineering roles.",
    version="1.0.0",
)

# ---------------------------------------------------------------------------
# Pydantic Request / Response Schemas
# ---------------------------------------------------------------------------

class JDParseRequest(BaseModel):
    text: str = Field(..., description="Raw job description text to parse.")

class JDParseResponse(BaseModel):
    role: str
    skills: List[str]
    experience: str
    education: str
    certifications: List[str]

class ResumeParseRequest(BaseModel):
    text: str = Field(..., description="Raw resume text to parse.")

class ResumeParseResponse(BaseModel):
    name: Optional[str]
    skills: List[str]
    experience_years: float
    degree: str
    certifications: List[str]

class ATSScoreRequest(BaseModel):
    candidate: Dict[str, Any] = Field(..., description="Candidate profile dict.")
    job: Dict[str, Any] = Field(..., description="Job requirements dict.")
    weights: Optional[Dict[str, float]] = Field(
        default=None,
        description="Optional custom scoring weights. Must sum to 1.0."
    )

class ATSScoreResponse(BaseModel):
    skill_match_score: float
    experience_relevance_score: float
    education_alignment_score: float
    semantic_similarity_score: float
    final_ats_score: float
    weights_used: Dict[str, float]

class ShortlistRequest(BaseModel):
    candidates: List[Dict[str, Any]] = Field(..., description="List of scored candidate dicts with final_ats_score.")
    shortlist_threshold: float = Field(default=75.0)
    review_threshold: float = Field(default=60.0)

class ShortlistResponse(BaseModel):
    ranked_candidates: List[Dict[str, Any]]
    summary: Dict[str, int]

# ---------------------------------------------------------------------------
# Background Tasks
# ---------------------------------------------------------------------------

def _embed_in_background(text1: str, text2: str, output_path: str):
    """
    Background worker: computes semantic similarity and saves result.
    Used to offload heavy embedding computation from request thread.
    """
    try:
        from parsers.semantic_matcher import SemanticMatcher
        matcher = SemanticMatcher()
        score = matcher.compute_similarity(text1, text2)
        result = {"semantic_score": score}
        fd, tmp = tempfile.mkstemp(suffix=".json")
        with open(fd, 'w') as f:
            json.dump(result, f)
        import shutil
        shutil.move(tmp, output_path)
        logger.info(f"Background embedding task complete. Score: {score:.2f}")
    except Exception as e:
        logger.error(f"Background embedding failed: {e}")


# ---------------------------------------------------------------------------
# API Endpoints
# ---------------------------------------------------------------------------

@app.post("/api/jd/parse", response_model=JDParseResponse, tags=["JD"])
async def parse_jd(request: JDParseRequest):
    """
    Accepts raw JD text and returns a structured JD JSON with role, skills, experience, education.
    """
    try:
        from parsers.jd_parser import parse_jd as _parse_jd
        result = _parse_jd(request.text)
        return JDParseResponse(
            role=result.get("role", ""),
            skills=result.get("skills", []),
            experience=result.get("experience", ""),
            education=result.get("education", ""),
            certifications=result.get("certifications", []),
        )
    except Exception as e:
        logger.error(f"JD parse error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/resume/parse", response_model=ResumeParseResponse, tags=["Resume"])
async def parse_resume(request: ResumeParseRequest):
    """
    Accepts raw resume text and returns a structured candidate profile.
    """
    try:
        from parsers.jd_parser import parse_jd as _parse
        from parsers.edu_cert_parser import parse_education_and_certs
        from parsers.experience_parser import parse_experience_section

        parsed = _parse(request.text)
        edu = parse_education_and_certs(request.text)
        exp = parse_experience_section(request.text, job_title=parsed.get("role", ""))

        degree = edu["education"][0]["degree"] if edu["education"] else ""

        return ResumeParseResponse(
            name=None,  # PII masking - name not returned
            skills=parsed.get("skills", []),
            experience_years=float(exp.get("total_years_experience", 0)),
            degree=degree,
            certifications=[c["name"] for c in edu["certifications"]],
        )
    except Exception as e:
        logger.error(f"Resume parse error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/ats/score", response_model=ATSScoreResponse, tags=["ATS"])
async def score_candidate(request: ATSScoreRequest, background_tasks: BackgroundTasks):
    """
    Accepts candidate profile and job requirements, returns a full ATS score breakdown.
    Semantic similarity is computed synchronously here but can be offloaded via BackgroundTasks
    for heavier batch operations by calling _embed_in_background.
    """
    try:
        from parsers.ats_scorer import compute_ats_score
        from parsers.semantic_matcher import SemanticMatcher

        # Compute semantic similarity between skill lists as text
        cand_skills_text = " ".join(request.candidate.get("skills", []))
        job_skills_text = " ".join(request.job.get("skills", []))
        matcher = SemanticMatcher()
        sem_score = matcher.compute_similarity(cand_skills_text, job_skills_text)

        result = compute_ats_score(
            candidate=request.candidate,
            job=request.job,
            weights=request.weights,
            semantic_score=sem_score,
        )
        return ATSScoreResponse(**result)
    except Exception as e:
        logger.error(f"ATS score error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/ats/shortlist", response_model=ShortlistResponse, tags=["ATS"])
async def shortlist_candidates(request: ShortlistRequest):
    """
    Accepts a list of scored candidates and a threshold, returns a ranked shortlist.
    """
    try:
        from parsers.ranking import rank_candidates

        thresholds = {
            "shortlist": request.shortlist_threshold,
            "review": request.review_threshold,
        }
        result = rank_candidates(request.candidates, thresholds=thresholds)
        return ShortlistResponse(
            ranked_candidates=result["ranked_candidates"],
            summary=result["summary"],
        )
    except Exception as e:
        logger.error(f"Shortlist error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health", tags=["Health"])
async def health_check():
    """Returns API health status."""
    return {"status": "healthy", "version": "1.0.0"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True)
