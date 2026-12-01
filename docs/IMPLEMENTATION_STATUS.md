# Implementation Status

## Subtask 0: Foundation

- Django/DRF project, PostgreSQL environment configuration, custom UUID email user and initial migration.
- CORS allowlist, SimpleJWT authentication defaults, centralized DRF exception handling, response helper, owner permission and upload-size validator.
- Console logging, OpenAPI schema and Swagger UI, and `.env.example`.
- No frontend code added.

## Subtask 1: Accounts and Profiles

- Registration, login, refresh rotation, logout revocation, current-user retrieval, and email password-reset request/confirmation.
- Case-insensitive email uniqueness, Django password validation and hashing, and invalidation of prior tokens after a password change.
- UUID candidate profiles with validated fields and authenticated private image retrieval; fresher defaults require neither projects nor experience.
- Pillow is required by Django's image field. New account, profile and SimpleJWT blacklist migrations are included.
- Expired token-record cleanup commands are available; schedule them in production.

## Subtask 2: Resume and AI Analysis

- Private PDF uploads with type, extension, size, page, encryption and extractable-text checks; PyMuPDF text extraction and UUID-based persisted resume records.
- Gemini integration with environment-based configuration, Pydantic JSON validation, literal source-excerpt checks and persistent analysis status/error codes.
- Owner-only upload, analysis and retry endpoints; caching for unchanged extracted text and stale-attempt protection.
- Google Gemini calls are mocked in tests. No Gemini API key was configured, so live connectivity and quota were not verified.

## Interview Setup and Question Generation

- Source implements authenticated, owner-scoped interview creation, detail, preview, generation, start, and current-question retrieval. Preview returns interview metadata, not generated question content. A selected resume must belong to the caller.
- Interview and question models and initial migrations are present. Configuration choices and allowed question counts are documented in `API_CONTRACT.md`.
- Gemini question generation is synchronous, validates structured output, persists questions and tracks generation state and errors. Failed attempts can be retried; active attempts are protected against stale results. Candidate question responses omit answer keys and evaluation metadata.
- Generation uses selected profile data and, if available, a completed resume analysis. No resume or prior work experience is required. Provider output still needs review; validation cannot guarantee that generated content is correct or contains no inadvertent disclosures.
- The question endpoint returns the first unanswered question by order, or null once all are answered while still `IN_PROGRESS`; it rejects requests outside that state.

## Answers, Reports and Analytics

- `POST /api/interviews/{id}/answers/` accepts the next question's answer, evaluates and persists it, and returns the existing evaluation on an identical retry while in progress. MCQs are scored deterministically; text answers are evaluated synchronously with Gemini and validated. Failed text evaluations can be retried without saving an answer.
- `POST /api/interviews/{id}/complete/` requires every configured question to have an evaluated answer, validates stored evaluations, then atomically saves a report and completes the interview. `GET /api/interviews/{id}/results/` retrieves that snapshot; completion retries return it unchanged. Report generation does not call Gemini.
- Report levels use the unrounded overall percentage: `EXCELLENT` >= 80%, `GOOD` >= 60% and < 80%, otherwise `NEEDS_IMPROVEMENT`. Category scores use the interview-level category, including `MIXED`.
- `GET /api/reports/dashboard/` summarizes only owned completed interviews with reports. Scores are percentages, category performance is weighted by maximum score, and unavailable scores are null; invalid category entries are omitted.
- `GET /api/interviews/history/` lists owned interviews of all statuses with exact role, mode, difficulty, status and `completed_at` calendar-date filters. Page size defaults to 20 and is capped at 100. Details and response fields are in `API_CONTRACT.md`.

## Remaining

- Voice is future scope.
- SMTP credentials, the frontend reset URL, private durable media storage and edge rate limiting must be configured for deployment. Real email delivery was not verified.
- PostgreSQL connectivity and migrations require an accessible PostgreSQL instance and credentials; see verification results below. If an existing database was created while the application migrations were undiscovered, reconcile its tables and migration history before deployment; do not blindly apply or fake migrations.

## Verification

- Earlier verification passed 60 Django tests on in-memory SQLite, including interview configuration, generation validation, failures, retries, ownership and candidate response privacy. Gemini calls were mocked. This count predates the answer, report and analytics flows.
- The focused answer, report and analytics tests could not be run during this documentation update because Django was not installed in the available Python environment.
- Earlier Django system checks passed, migration drift check found no changes, and all then-discovered migrations applied to a fresh in-memory SQLite database.
- `docs/openapi.yaml` was previously regenerated and validated with drf-spectacular warnings treated as errors; the snapshot predates the answer, report, dashboard and history endpoints.
- PostgreSQL migration and concurrent row-lock behavior were not tested because no PostgreSQL server was available. Live Gemini connectivity was not tested. The tests simulate superseded attempts but do not establish real concurrent behavior.
