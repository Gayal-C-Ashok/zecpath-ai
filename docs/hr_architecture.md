# HR Interview Architecture

## Flow
1. Session initialization.
2. Question selection from the HR question bank.
3. Answer capture and edge-case handling.
4. Follow-up logic and scoring.
5. Summary generation and final report.

## Modules
- interview/edge_case_handler.py
- interview/followup_engine.py
- interview/communication_scorer.py
- interview/confidence_analyzer.py
- interview/hr_scorer.py
- interview/summary_generator.py

## Data flow
- Interview state stores question id, response, follow-up attempts, and conversation phase.
- Scoring modules produce communication, confidence, and HR totals.
- Summary generator builds recruiter-friendly output.
