# Developer Guide – Zecpath ATS

## Prerequisites

- Python 3.10 or above
- Windows / macOS / Linux

## Setup

```bash
# 1. Clone the repository
git clone https://github.com/Gayal-C-Ashok/zecpath-ai.git
cd Zecpath_AI_Project

# 2. Install dependencies
pip install -r requirements.txt

# 3. Install spaCy model
python -m spacy download en_core_web_sm
```

## Running the Pipeline

### Full ATS Pipeline (Day 20)
```bash
python run_full_ats_pipeline.py
```
Output is saved to `data/processed_data/final_pipeline_output.json`.

### Individual Module Demo
Each parser module has an `if __name__ == "__main__":` block. Run any with:
```bash
python -m parsers.edu_cert_parser
python -m parsers.ats_scorer
python -m parsers.ranking
python -m parsers.fairness
```

### Start the API Server
```bash
python api.py
# Or
uvicorn api:app --host 0.0.0.0 --port 8000 --reload
```
API docs available at: http://localhost:8000/docs

### Run Tests
```bash
pytest tests/test_parsers.py -v
pytest tests/test_ats.py -v
```

### Performance Report
```bash
python performance_report.py
```

---

## Adding New JD Files

1. Place new `.txt` files in `data/raw_data/`
2. Naming convention: `snake_case_role_name.txt` (e.g., `civil_maintenance_engineer.txt`)
3. Re-run `run_full_ats_pipeline.py`

---

## Configuring Scoring Weights

Edit `DEFAULT_WEIGHTS` in `parsers/ats_scorer.py`:
```python
DEFAULT_WEIGHTS = {
    "skill_match": 0.40,          # 40% weight on skill overlap
    "experience_relevance": 0.25, # 25% on years of experience
    "education_alignment": 0.15,  # 15% on degree level
    "semantic_similarity": 0.20,  # 20% on contextual similarity
}
```
Or pass a custom dict to `compute_ats_score(candidate, job, weights={...})`.

---

## Configuring Shortlisting Thresholds

Edit `DEFAULT_THRESHOLDS` in `parsers/ranking.py`:
```python
DEFAULT_THRESHOLDS = {
    "shortlist": 75.0,  # Score >= 75 → Shortlist
    "review": 60.0,     # Score 60-74 → Review
    # Below 60 → Reject
}
```

---

## Directory Structure

```
Zecpath_AI_Project/
├── api.py                         # FastAPI server
├── pipeline.py                    # JD processing pipeline (Days 6-10)
├── run_full_ats_pipeline.py       # End-to-end ATS orchestrator (Day 20)
├── performance_report.py          # Benchmarking script (Day 18)
├── data/
│   ├── raw_data/                  # Input JD .txt files
│   └── processed_data/            # All outputs (JSON, reports)
├── parsers/
│   ├── jd_parser.py
│   ├── section_segmenter.py
│   ├── skill_extractor.py
│   ├── experience_parser.py
│   ├── edu_cert_parser.py         # Day 11
│   ├── semantic_matcher.py        # Day 12 & 18
│   ├── ats_scorer.py              # Day 13 & 18
│   ├── ranking.py                 # Day 14
│   └── fairness.py                # Day 15
├── docs/
│   ├── ATS_ARCHITECTURE.md
│   ├── DEVELOPER_GUIDE.md
│   ├── SCORING_LOGIC.md
│   └── PRODUCTION_READINESS_CHECKLIST.md
├── tests/
│   ├── test_parsers.py
│   └── test_ats.py
└── utils/
    └── logger.py
```
