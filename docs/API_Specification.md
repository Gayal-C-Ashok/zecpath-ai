# docs/API_Specification.md
"""API Specification for Zecpath AI Job Portal
================================================

The API follows a RESTful design and uses JSON payloads. Below are the primary
endpoints with request/response Pydantic models. The full OpenAPI schema can be
generated from these definitions using **FastAPI**'s automatic docs.

---
## 1. Parse Resume
**POST** `/api/v1/parse_resume`
```json
{
  "resume_file": "base64‑encoded PDF content",
  "candidate_id": "string"
}
```
**Response** (`200`):
```json
{
  "candidate_id": "string",
  "profile": {
    "name": "string",
    "email": "string",
    "skills": ["string"],
    "experience_years": 3.5,
    "education": [{"degree": "string", "institution": "string"}]
  }
}
```
---
## 2. Screening
**POST** `/api/v1/screen_candidate`
```json
{
  "candidate_id": "string",
  "job_id": "string"
}
```
**Response** (`200`):
```json
{
  "candidate_id": "string",
  "screening_score": 78,
  "answers": [{"question_id": "q1", "answer": "text"}],
  "metadata": {"latency_ms": 124}
}
```
---
## 3. HR Interview
**POST** `/api/v1/run_hr_interview`
```json
{"candidate_id": "string", "job_id": "string"}
```
**Response** (`200`):
```json
{
  "candidate_id": "string",
  "hr_score": 72,
  "behavioural_traits": {"communication": "high", "leadership": "medium"}
}
```
---
## 4. Technical Interview
**POST** `/api/v1/run_technical`
```json
{"candidate_id": "string", "job_id": "string"}
```
**Response** (`200`):
```json
{
  "candidate_id": "string",
  "technical_score": 85,
  "code_quality": "A",
  "problem_solving": "B+"
}
```
---
## 5. Machine Test
**POST** `/api/v1/run_machine_test`
```json
{"candidate_id": "string", "job_id": "string"}
```
**Response** (`200`):
```json
{
  "candidate_id": "string",
  "machine_test_score": 68,
  "task_results": [{"task_id": "t1", "score": 70}]
}
```
---
## 6. Score Aggregation
**POST** `/api/v1/aggregate_scores`
```json
{"candidate_id": "string"}
```
**Response** (`200`):
```json
{
  "candidate_id": "string",
  "hiring_fit_score": 78,
  "breakdown": {
    "ats": 80,
    "screening": 75,
    "hr": 70,
    "technical": 85,
    "machine_test": 70
  }
}
```
---
## 7. Decision Engine
**POST** `/api/v1/decision`
```json
{"candidate_id": "string"}
```
**Response** (`200`):
```json
{
  "candidate_id": "string",
  "final_decision": "Selected",
  "confidence": 0.92,
  "risk_factors": []
}
```
---
## 8. Hiring Report
**GET** `/api/v1/report/{candidate_id}`
**Response** (`200`):
```json
{
  "candidate_id": "string",
  "report": {
    "summary": "text",
    "scores": {"ats":80,"screening":75,...},
    "highlights": ["..."],
    "risks": []
  }
}
```
---
### Error Model
All error responses use the following schema:
```json
{
  "error": {
    "code": "string",
    "message": "human readable description",
    "details": "optional"
  }
}
```

---
*All request bodies are validated with Pydantic models defined in `api/models.py`.*
