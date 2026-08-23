# Integration Plan

## API Endpoints
- POST /api/parse
- POST /api/ats/score
- POST /api/screening/start
- POST /api/hr/start
- POST /api/tech/start
- POST /api/machine/start
- POST /api/decision

## Data Flow
1. Resume upload -> parser -> ATS scoring.
2. ATS result -> screening workflow -> HR and technical rounds.
3. Each round stores results in the database and emits event hooks.
4. Decision engine aggregates results and writes the final recommendation.

## Processing Strategy
- Resume parsing and long interviews: async via queue.
- Real-time scoring: sync for immediate feedback.
- Webhooks: used for interview completion events.

## Security
- JWT-based authentication.
- Role-based access control.
- Retry policy: 3 attempts with exponential backoff.
