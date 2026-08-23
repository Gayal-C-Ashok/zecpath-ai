# HR Interview API Specification

## Endpoints
- POST /api/hr/start: Start a new interview session.
- POST /api/hr/answer: Submit an answer and receive the next question.
- POST /api/hr/finish: End the session and receive a score/report.

## Request/response schema
```json
{
  "session_id": "string",
  "question_id": "string",
  "answer": "string"
}
```

## Error handling
- 400 Bad Request for missing fields.
- 404 Not Found for unknown session.
- 500 Internal Server Error for processing failures.

## Integration guide
1. Create a session with /api/hr/start.
2. Submit answers with /api/hr/answer.
3. Finish the session with /api/hr/finish to receive the final report.

## Troubleshooting
- If no next question is returned, the interview has reached completion.
- If audio quality is poor, the system can request a retry.
