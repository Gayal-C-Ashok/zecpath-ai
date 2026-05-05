# Zecpath AI

A FastAPI-based AI platform for parsing resumes, screening candidates, interview support, scoring, and related automation.

## Folder Structure

```text
Zecpath_AI_Project/
├─ data/
│  ├─ raw_data/
│  └─ processed_data/
├─ parsers/
├─ ats_engine/
├─ screening_ai/
├─ interview_ai/
├─ scoring/
├─ utils/
├─ tests/
├─ logs/
├─ config/
├─ main.py
├─ requirements.txt
└─ README.md
```

## Setup Instructions

1. Create a virtual environment:
   ```powershell
   python -m venv venv
   ```
2. Activate the virtual environment:
   ```powershell
   .\venv\Scripts\Activate.ps1
   ```
3. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
4. Run tests:
   ```powershell
   pytest tests/
   ```
5. Run the server:
   ```powershell
   uvicorn main:app --reload
   ```

## Run tests

```powershell
pytest tests/
```

## Run server

```powershell
uvicorn main:app --reload
```
