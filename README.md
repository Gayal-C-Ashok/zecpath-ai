# Zecpath AI

Zecpath AI is a full AI hiring platform that covers the entire candidate workflow from resume parsing to final hiring recommendation. The system combines ATS scoring, AI voice screening, HR and technical interview simulation, machine tests, cross-round scoring, governance, and recruiter reporting in one modular project.

## What the platform does
- Parses job descriptions and resumes.
- Extracts skills, experience, education, and semantic match signals.
- Scores candidates through ATS, screening, HR, technical, and machine-test rounds.
- Aggregates results into a unified hiring-fit score and decision.
- Generates recruiter-friendly reports and audit logs.

## Main modules
- parsers/ — ATS parsing and matching engine
- screening/ — AI voice screening flow and scoring
- interview/ — HR interview simulation and analysis
- technical/ — technical interview and behavioral analysis
- machine_test/ — machine-test scenario design and scoring
- scoring/ — cross-round aggregation and decision intelligence
- reporting/ — hiring intelligence reporting
- security/ — governance and audit trail logic
- integration/ — API mapping and system integration planning
- tests/ — regression and full-pipeline tests

## Quick start

### 1. Create and activate a virtual environment
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 2. Install dependencies
```powershell
pip install -r requirements.txt
```

### 3. Run the test suite
```powershell
pytest -q
```

### 4. Run the main demo or pipeline entry point
```powershell
python main.py
```

### 5. Run a specific demo
```powershell
python scoring/cross_round_aggregator.py
python reporting/hiring_report_generator.py
python security/audit_trail.py
```

## Key capabilities
- ATS scoring and resume-JD matching
- Voice-screening simulation with transcript processing
- HR and technical interview scoring
- Machine-test evaluation
- End-to-end candidate decision pipeline
- Governance, reporting, and audit support
