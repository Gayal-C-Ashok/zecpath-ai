# docs/Developer_Onboarding_Guide.md
"""Developer Onboarding Guide for Zecpath AI Job Portal
=====================================================

This guide walks a new developer from a fresh checkout to a running end‑to‑end pipeline.
All commands assume you are using PowerShell on Windows.

---
## 1. Prerequisites
- **Python 3.11+** (use the Windows installer).
- **Git** – to clone the repository.
- **Docker Desktop** – optional for containerised execution.
- **Virtual environment** – we recommend `venv`.
- **Ports** – the API runs on port `8000` by default; ensure it is free.

---
## 2. Clone the repository
```powershell
git clone https://github.com/your-org/zecpath-ai.git
cd zecpath-ai
```

---
## 3. Set up the Python environment
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1   # Activate the venv
pip install -r requirements.txt
```

---
## 4. Configure environment variables
Create a copy of the example file:
```powershell
cp .env.example .env
```
Edit `.env` and fill in any required secrets (e.g., OpenAI API key, DB credentials).

---
## 5. Initialise data directories
```powershell
mkdir data\raw_data
mkdir data\processed_data
mkdir logs
```
Place your sample resumes and job description `.txt` files into `data\raw_data`.

---
## 6. Run the pipeline locally
The entry point `pipeline.py` orchestrates the full flow.
```powershell
python pipeline.py --resume data\raw_data\sample_resume.pdf \
    --job data\raw_data\sample_job.txt
```
You should see a series of INFO logs and a final JSON report written to
`data\processed_data\hiring_report_{timestamp}.json`.

---
## 7. Start the API server
```powershell
uvicorn api:app --host 0.0.0.0 --port 8000
```
Open your browser at <http://localhost:8000/docs> to explore the OpenAPI UI.

---
## 8. Run the test suite
```powershell
pytest tests/ --maxfail=1 --quiet
```
All unit and integration tests should pass. A short summary will be printed.

---
## 9. Inspect logs & monitoring
- Logs are written to `logs/ai_activity.log` (configured via `utils/logger.py`).
- Structured logging for API calls, model outputs, errors and audit events can be
  inspected using the helper functions in `monitoring/logging_config.py`.
- Sample metric collection and alert evaluation can be executed with:
  ```powershell
  python -m monitoring.alert_rules
  ```

---
## 10. Build the Docker image (optional)
```powershell
docker build -t zecpath-ai .
docker run -p 8000:8000 zecpath-ai
```

---
## 11. Common troubleshooting
| Issue | Check | Fix |
|-------|-------|-----|
| `ImportError: cannot import name logger` | `utils/logger.py` is present and writable. | Ensure `logs/` directory exists and is writable. |
| API returns 500 on `/parse_resume` | Look at `error.log` via `log_error`. | Verify the resume PDF is not corrupted. |
| Scores > 100 | Missing clamping. | Run `utils.production_ready.validate_all_scores` before aggregation. |

---
**You are now ready to develop, test, and deploy Zecpath AI!**
"""
