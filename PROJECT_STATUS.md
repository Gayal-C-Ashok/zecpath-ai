# Zecpath AI Project Status

## Overview
Zecpath AI is a full-stack AI hiring platform that covers the complete candidate journey from resume parsing to final hiring recommendation. The system currently supports ATS scoring, AI voice screening, HR and technical interview simulation, machine tests, cross-round aggregation, decision intelligence, reporting, governance, and integration planning.

## Major Modules

### ATS and Parsing
- Folder: parsers/
- Purpose: Parses job descriptions and resumes, extracts skills/experience/education, performs semantic matching, and produces ATS-style scores and rankings.

### ATS Engine
- Folder: ats_engine/
- Purpose: Provides the core ATS scoring pipeline and supporting utilities for JD parsing and candidate evaluation.

### Screening AI
- Folder: screening/
- Purpose: Simulates AI voice screening, handles question flow, transcript cleaning, intent detection, scoring, and confidence analysis.

### Interview AI
- Folder: interview/
- Purpose: Implements HR interview simulation, follow-up logic, communication scoring, confidence analysis, and interview summarization.

### Technical Interview AI
- Folder: technical/
- Purpose: Builds structured technical interviews, scores technical answers, and evaluates behavioral signals and malpractice indicators.

### Machine Test AI
- Folder: machine_test/
- Purpose: Defines machine-test scenarios for coding, debugging, file-processing, and system-design tasks and evaluates them with weighted scoring.

### Scoring and Decisioning
- Folder: scoring/
- Purpose: Combines ATS, screening, HR, technical, and machine-test results into unified hiring-fit scores and final hiring decisions.

### Reporting
- Folder: reporting/
- Purpose: Generates recruiter-friendly hiring intelligence reports with strengths, weaknesses, summaries, and recommendations.

### Security and Governance
- Folder: security/
- Purpose: Provides governance rules, audit-trail logging, retention policies, and access-control logic for secure AI hiring operations.

### Integration Planning
- Folder: integration/
- Purpose: Maps AI modules to API endpoints and outlines backend-to-AI-to-database data flow, authentication, and retry behavior.

### Utilities and Config
- Folder: utils/, config/
- Purpose: Provides shared logging, stabilization helpers, performance tooling, and runtime configuration.

### Tests
- Folder: tests/
- Purpose: Contains regression tests for ATS, screening, HR, technical, and end-to-end pipeline simulations.

## Project Structure

```text
Zecpath_AI_Project/
├── api.py
├── main.py
├── performance_report.py
├── pipeline.py
├── README.md
├── requirements.txt
├── run_full_ats_pipeline.py
├── ats_engine/
├── data/
│   ├── Job_Description/
│   ├── pipeline/
│   ├── processed_data/
│   └── raw_data/
├── docs/
├── interview/
├── machine_test/
├── parsers/
├── reporting/
├── scoring/
├── screening/
├── security/
├── integration/
├── tests/
├── technical/
├── utils/
└── logs/
```

## Quick Start

### 1. Create and activate a virtual environment
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 2. Install dependencies
```powershell
pip install -r requirements.txt
```

### 3. Run the full test suite
```powershell
pytest -q
```

### 4. Run the full pipeline demo
```powershell
python main.py
```

### 5. Run a specific demo
```powershell
python scoring/cross_round_aggregator.py
python reporting/hiring_report_generator.py
python security/audit_trail.py
python utils/performance_tuner.py
```

## Key Features Implemented
- ATS scoring with JD-resume semantic matching and ranking.
- AI voice screening with transcript cleaning, intent detection, and confidence scoring.
- HR interview simulation with communication and confidence analysis.
- Technical interview evaluation with behavioral and malpractice checks.
- Machine-test evaluation for coding, debugging, and file-processing tasks.
- Cross-round scoring and final decision intelligence.
- Hiring report generation and governance/audit support.
- End-to-end pipeline simulation and regression testing.
