# Architecture

MockMate is a modular Django monolith. React is a separate client and communicates via REST; no frontend is included here. PostgreSQL is the intended source of truth. UUIDs are used for the custom user model, and future persisted domain entities should use UUID primary keys too.

## Layout

- `backend/config`: settings, URL routing, ASGI and WSGI.
- `backend/accounts`: UUID email-based user, authentication, password recovery and token revocation.
- `backend/profiles`: one-to-one candidate profile and authenticated private image delivery.
- `backend/resumes`: private PDF ingestion, extraction, ownership checks and persisted analysis status.
- `backend/interviews`: owner-scoped interview setup, generation, start, completion, reports and analytics.
- `backend/questions`: UUID question model, admin, candidate-facing serializers (no answer keys) and the current-question service.
- `backend/answers`: answers, evaluations and evaluation attempts, scoring and the answer endpoint.
- `backend/ai`: Gemini client, untrusted-input prompts, response parser and Pydantic validation.
- `backend/common`: response and error conventions, ownership permission, constants and upload validator.

API views require JWT authentication by default. Explicitly mark public endpoints as public when implementing them. The object permission checks an object's `user_id`; list and create endpoints must also filter and assign the authenticated user explicitly. Do not expose MCQ answer keys in candidate responses. Resume uploads are optional; freshers must not be required to provide experience or a resume.

SimpleJWT refresh tokens are rotated and blacklisted on use; access tokens used to log out are stored as revoked until expiry. A password-hash claim makes old access and refresh tokens unusable after a password change. Run `python manage.py flushexpiredtokens` and `python manage.py cleanup_revoked_access_tokens` periodically to prune expired records. Logout is scoped to the presented access and refresh tokens, not every token in a session. A profile image is stored privately and served only through an authenticated endpoint; deployment infrastructure must not serve `MEDIA_ROOT` publicly.

Resume extraction runs with PyMuPDF and analysis calls Gemini synchronously without Celery or Redis. Each successful analysis is cached against a hash of the extracted text. A database row lock and per-attempt identifier prevent concurrent or stale attempts from overwriting newer work; a processing attempt older than `max(2 * GEMINI_TIMEOUT_SECONDS + 30, 120)` seconds can be retried. These concurrency semantics require PostgreSQL and have not been verified against a live PostgreSQL instance here. Text is sent to Google Gemini, so operators must meet applicable consent and privacy obligations. The prompt treats resume text as untrusted, and output is schema-checked and checked for literal supporting excerpts, but neither measure can guarantee semantic truth or eliminate prompt injection.

Question generation calls Gemini synchronously, validates the requested mode, count and structure, and persists a complete batch atomically. Candidate responses omit stored answer keys and evaluation metadata. Answer submission, evaluation, grading, progression and reports are implemented; voice interviews are future scope.

## Setup

1. Create a virtual environment and install `requirements.txt`.
2. Copy `.env.example` to `.env` and provide a unique secret, PostgreSQL and SMTP credentials, a frontend password-reset URL, and `GEMINI_API_KEY`. Configure `GEMINI_MODEL`, `GEMINI_TIMEOUT_SECONDS`, allowed hosts and frontend origins for the deployment.
3. From `backend/`, run `python manage.py migrate`, then `python manage.py runserver` for development. Run `python manage.py createsuperuser` to access Django admin.
4. Visit `/api/docs/` for the interactive documentation and `/api/schema/` for the generated schema.

Environment values override `.env` values. PostgreSQL is the default database. An explicit `DATABASE_ENGINE=sqlite` is supported for local checks only; `config.test_settings` selects SQLite for tests. Never use the development server in production. Configure HTTPS, secure cookies, trusted hosts, durable private media storage, request rate limiting, and production-specific logging before deployment. Ensure web servers cannot serve `MEDIA_ROOT` directly. Since untrusted PDF parsing and synchronous AI calls consume worker resources, enforce reverse-proxy request limits and appropriate process time/memory limits. SMTP delivery failures are logged but the password-reset API returns the same generic response to prevent account enumeration. Secrets must not be committed. Resolve any existing case-insensitive duplicate emails before applying the new user uniqueness constraint.

Run tests with `python manage.py test --settings=config.test_settings` and validate the schema with `python manage.py spectacular --validate --settings=config.test_settings` from `backend/`. Regenerate the checked-in snapshot with `python manage.py spectacular --validate --file ../docs/openapi.yaml --settings=config.test_settings` after changing API views. Test settings use an in-memory database, so changes do not persist between processes.
