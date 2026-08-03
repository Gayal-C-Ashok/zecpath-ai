# ATS Architecture Documentation

## Overview

The Zecpath AI ATS (Applicant Tracking System) is a modular, rule-and-AI-hybrid pipeline for evaluating candidate fit against Maintenance Engineering job descriptions. It combines regex-based extraction, NLP processing, and deep learning embeddings to produce explainable, bias-reduced ATS scores.

---

## System Flow

```
Raw Input (JD or Resume Text)
          │
          ▼
┌─────────────────────┐
│  1. JD / Resume     │  parsers/jd_parser.py
│     Parser          │  → Extracts role, skills, experience, education (basic)
└─────────────────────┘
          │
          ▼
┌─────────────────────┐
│  2. Section         │  parsers/section_segmenter.py
│     Segmenter       │  → Identifies "Skills", "Responsibilities", "Education" sections
└─────────────────────┘
          │
          ▼
┌─────────────────────┐
│  3. Skill Extractor │  parsers/skill_extractor.py
│                     │  → Maps tokens to master skill dictionary with confidence scores
└─────────────────────┘
          │
          ▼
┌─────────────────────┐
│  4. Experience      │  parsers/experience_parser.py
│     Parser          │  → Extracts total years, companies, roles, duration
└─────────────────────┘
          │
          ▼
┌─────────────────────┐
│  5. Education &     │  parsers/edu_cert_parser.py
│     Cert Parser     │  → Extracts degree, field, institution, certifications
└─────────────────────┘
          │
          ▼
┌─────────────────────┐
│  6. Fairness Layer  │  parsers/fairness.py
│                     │  → Masks PII, dampens keyword stuffing, normalizes scores
└─────────────────────┘
          │
          ▼
┌─────────────────────┐
│  7. Semantic        │  parsers/semantic_matcher.py
│     Matcher         │  → all-MiniLM-L6-v2 embeddings → cosine similarity (0-100)
└─────────────────────┘
          │
          ▼
┌─────────────────────┐
│  8. ATS Scorer      │  parsers/ats_scorer.py
│                     │  → Weighted formula: skill(40%) + exp(25%) + edu(15%) + sem(20%)
└─────────────────────┘
          │
          ▼
┌─────────────────────┐
│  9. Ranking &       │  parsers/ranking.py
│     Shortlisting    │  → Sort descending, bucket into Shortlist / Review / Reject
└─────────────────────┘
          │
          ▼
┌─────────────────────┐
│  10. API Layer      │  api.py (FastAPI)
│                     │  → REST endpoints: /parse, /score, /shortlist
└─────────────────────┘
          │
          ▼
    JSON Output / Dashboard
```

---

## Component Descriptions

| Component | Module | Responsibility |
|---|---|---|
| JD Parser | `parsers/jd_parser.py` | Extract structured fields from raw JD text |
| Section Segmenter | `parsers/section_segmenter.py` | Identify text sections by keyword patterns |
| Skill Extractor | `parsers/skill_extractor.py` | NLP-based skill extraction with scoring |
| Experience Parser | `parsers/experience_parser.py` | Extract tenure and quantify experience |
| Edu/Cert Parser | `parsers/edu_cert_parser.py` | Extract degrees and certifications |
| Fairness Layer | `parsers/fairness.py` | PII masking, normalization, bias checks |
| Semantic Matcher | `parsers/semantic_matcher.py` | Embedding-based contextual similarity |
| ATS Scorer | `parsers/ats_scorer.py` | Configurable weighted score computation |
| Ranking | `parsers/ranking.py` | Sort and bucket candidates |
| API | `api.py` | REST interface via FastAPI |

---

## Technology Stack

- **Python 3.10+**
- **spaCy** (`en_core_web_sm`) – NLP tokenization and entity recognition
- **sentence-transformers** (`all-MiniLM-L6-v2`) – Semantic embeddings
- **scikit-learn** – Normalization, cosine similarity
- **FastAPI + Uvicorn** – Async REST API
- **Pydantic** – Request/response validation
- **Loguru** – Structured logging
- **pytest** – Unit testing framework
