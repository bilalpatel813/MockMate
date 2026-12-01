# API Contract

The live OpenAPI schema is at `GET /api/schema/`, Swagger UI is at `GET /api/docs/`, and a generated snapshot is in `docs/openapi.yaml`. These documentation endpoints use drf-spectacular's native format. Django admin is not part of the REST contract.

## Conventions

Application success responses use `{"data": ...}`. Handled errors use `{"error":{"code":"invalid","details":{"field":["message"]}}}`; `details` can also be `{"detail":"message"}`. Invalid input returns 400, invalid or missing credentials return 401, and a missing image returns 404. Unhandled server and non-API Django errors are not standardized.

Send `Authorization: Bearer <access>` to protected endpoints. Access tokens expire after 15 minutes. Refresh tokens expire after seven days and are rotated on use; always replace the previous refresh token with the one returned. Public endpoints do not require authentication.

## Accounts

| Method and path | Auth | Request | Success `data` |
| --- | --- | --- | --- |
| `POST /api/auth/register/` | Public | `{"email":"...","password":"..."}` | `{"id":"uuid","email":"...","date_joined":"..."}`; HTTP 201 |
| `POST /api/auth/login/` | Public | `{"email":"...","password":"..."}` | `{"access":"...","refresh":"..."}` |
| `POST /api/auth/token/refresh/` | Public | `{"refresh":"..."}` | `{"access":"...","refresh":"..."}` |
| `POST /api/auth/logout/` | Bearer | `{"refresh":"..."}` | `{"message":"Logged out."}` |
| `GET /api/auth/me/` | Bearer | None | `{"id":"uuid","email":"...","date_joined":"..."}` |
| `POST /api/auth/password-reset/` | Public | `{"email":"..."}` | Generic message whether or not an eligible account exists |
| `POST /api/auth/password-reset/confirm/` | Public | `{"uid":"...","token":"...","new_password":"..."}` | `{"message":"Password reset successful."}` |

Email addresses are normalized to lowercase and unique case-insensitively. Passwords use Django's configured validators and password hashing; passwords are never returned. Registration also creates a default candidate profile. Login does not automatically occur on registration.

Logout revokes the bearer access token used for the request and blacklists the supplied refresh token, which must belong to the same user. It does not revoke access tokens previously issued in other requests or other sessions; those remain valid until expiry. A password reset invalidates all previously issued access and refresh tokens for that user. Reset links are single-use and expire according to Django's `PASSWORD_RESET_TIMEOUT` (three days by default).

The reset email links to `FRONTEND_PASSWORD_RESET_URL` with `uid` and `token` query parameters. The React client submits those values and `new_password` to the confirmation endpoint. Configure SMTP and the frontend URL before using recovery. The request response remains generic if delivery fails, and operators must monitor server logs. Apply rate limiting to authentication and reset endpoints at the deployment edge before public deployment; this application does not currently implement it.

## Candidate Profile

`GET /api/profiles/me/` and `PATCH /api/profiles/me/` require a bearer token. Only the authenticated user's profile can be retrieved or modified. Send JSON for text fields or multipart form data for `profile_image`; send JSON arrays as JSON-encoded strings when using multipart. `id` and `user` are read-only UUIDs.

| Field | Validation and default |
| --- | --- |
| `phone` | Optional string, up to 30 characters, digits and `+ ()-.` only; default empty |
| `bio` | Optional string, up to 5,000 characters; default empty |
| `education`, `college` | Optional strings, up to 255 characters; default empty |
| `graduation_year` | Integer from 1900 through the current year plus 10, or null; default null |
| `skills` | Array of up to 100 non-empty strings of at most 100 characters; default `[]` |
| `experience_level` | `fresher` or `experienced`; default `fresher` |
| `projects` | Array of up to 100 JSON objects; default `[]` |
| `profile_image` | Optional uploaded image, max 5 MiB; send null to clear. Response contains an authenticated image URL or null |

`GET /api/profiles/me/image/` streams the current user's image and requires a bearer token. Because a normal HTML image tag cannot add the bearer header, clients should fetch the image with authorization and display the resulting blob. Do not expose `MEDIA_ROOT` directly from a web server. Local files require durable private storage in a real deployment.

## Resumes

Resumes are optional; a user can upload multiple. All endpoints require a bearer token and return 404 for another user's resume. Files and extracted text are not exposed by these endpoints.

| Method and path | Request | Result |
| --- | --- | --- |
| `POST /api/resumes/upload/` | Multipart `file` | Validates and extracts a PDF, creates a resume, then attempts analysis synchronously. Returns HTTP 201 with the resume and status even if analysis fails. |
| `POST /api/resumes/{id}/analyze/` | No body | Uses a completed cached analysis when extracted text is unchanged; otherwise attempts or retries analysis synchronously. Returns HTTP 200 with the resume and status. |
| `GET /api/resumes/{id}/analysis/` | None | Returns HTTP 200 with the resume and its current analysis and status. |

Upload requires `.pdf`, `application/pdf`, a valid readable unencrypted PDF of at most 5 MiB and 100 pages, and non-empty extractable text of at most 100,000 characters. Scanned image-only PDFs without a text layer are rejected; OCR is not implemented. Invalid uploads return HTTP 400 and are not stored.

Each successful response has this shape (lists shown abbreviated):

```json
{"data":{"id":"resume-uuid","processing_status":"completed","uploaded_at":"...","analysis":{"id":"analysis-uuid","summary":"...","skills":[],"education":[],"experience":[],"projects":[],"strengths":[],"missing_skills":[],"suggested_topics":[],"analysis_status":"completed","error_code":""}}}
```

Statuses are `pending`, `processing`, `completed`, and `failed`. Because processing is synchronous, a normal request waits for Gemini; if another request is already processing the same resume, it returns the current `processing` status. A failed AI attempt does not undo the upload and can be retried with `POST /analyze/`. `error_code` is empty unless an attempt failed; possible values are `not_configured`, `quota_exceeded`, `timeout`, `invalid_response`, and `provider_error`. Do not treat HTTP 200/201 alone as analysis success.

Analysis sends the extracted resume text to Google Gemini. The application instructs Gemini to treat that text as untrusted, validates its JSON with Pydantic, and rejects candidate facts that are not literal excerpts of the extracted text. Suggestions are not candidate facts. Literal matching cannot verify the context or truth of an excerpt, so AI output should be reviewed. Uploaded files are immutable through this API; no list, download, update, or delete endpoint is included in this subtask.

## Interviews

All interview and report endpoints require a bearer token. An interview is scoped to its owner; a valid UUID belonging to another user or an absent interview returns 404. The optional resume must belong to the caller; a nonexistent or another user's resume is rejected as a 400 validation error at creation. History lists owned interviews; there is no interview update or delete endpoint.

| Method and path | Request | Result |
| --- | --- | --- |
| `POST /api/interviews/` | Interview configuration as JSON | HTTP 201, interview in `DRAFT` with `NOT_STARTED` generation and zero questions |
| `GET /api/interviews/{id}/` | None | HTTP 200, interview configuration and state |
| `POST /api/interviews/{id}/generate/` | No body | HTTP 200, current interview state after a synchronous generation attempt, or the existing state when already ready or actively generating |
| `GET /api/interviews/{id}/preview/` | None | HTTP 200, same interview representation as detail; does not return questions |
| `POST /api/interviews/{id}/start/` | No body | HTTP 200, starts a ready interview with its full question count; repeating while `IN_PROGRESS` returns its current state |
| `GET /api/interviews/{id}/questions/` | None | HTTP 200, the first unanswered question by order, or `question: null` when all are answered; only while `IN_PROGRESS` |
| `POST /api/interviews/{id}/answers/` | `{"question_id":"uuid","answer":"..."}` | HTTP 201 for a new evaluated answer; HTTP 200 for an identical retry while `IN_PROGRESS` |
| `POST /api/interviews/{id}/complete/` | No body | HTTP 200, creates and returns the report, or returns the existing report on a completed retry |
| `GET /api/interviews/{id}/results/` | None | HTTP 200, returns the completed report |
| `GET /api/interviews/history/` | Optional query filters and pagination | HTTP 200, paginated owned interviews of all statuses |
| `GET /api/reports/dashboard/` | None | HTTP 200, analytics for owned completed interviews with reports |

Create fields and accepted values (case-sensitive):

| Field | Values and validation |
| --- | --- |
| `resume` | Optional owned resume UUID or null; defaults to null. A completed analysis is not required. |
| `role` | Required: `Python Developer`, `Java Developer`, `Frontend Developer`, `Backend Developer`, `Full Stack Developer`, `Data Analyst`, `Machine Learning Engineer`, `Custom` |
| `custom_role` | Optional string, at most 120 characters; trimmed. Required and nonblank for `Custom`; must be blank or omitted for other roles. |
| `experience_level` | Required: `FRESHER`, `STUDENT`, `0-1`, `1-3`, `3+` |
| `interview_mode` | Required: `MCQ`, `TEXT` |
| `category` | Required: `TECHNICAL`, `HR`, `MIXED` |
| `difficulty` | Required: `BEGINNER`, `INTERMEDIATE`, `ADVANCED` |
| `total_questions` | Required: `5`, `10`, or `15` |

Example create request:

```json
{"role":"Python Developer","experience_level":"FRESHER","interview_mode":"MCQ","category":"TECHNICAL","difficulty":"BEGINNER","total_questions":5}
```

Example HTTP 201 response (UUID and timestamps are illustrative):

```json
{"data":{"id":"123e4567-e89b-12d3-a456-426614174000","resume":null,"role":"Python Developer","custom_role":"","experience_level":"FRESHER","interview_mode":"MCQ","category":"TECHNICAL","difficulty":"BEGINNER","total_questions":5,"status":"DRAFT","generation_status":"NOT_STARTED","generation_error":"","started_at":null,"completed_at":null,"question_count":0}}
```

Interview `status` values are `DRAFT`, `GENERATING`, `READY`, `IN_PROGRESS`, and `COMPLETED`. Generation status values are `NOT_STARTED`, `PROCESSING`, `COMPLETED`, and `FAILED`. Generation normally moves `DRAFT` to `GENERATING` and then `READY`; a failed attempt returns to `DRAFT` with generation status `FAILED`. `generation_error` is empty on success or before an error; failure values are `not_configured`, `invalid_response`, `timeout`, `quota_exceeded`, `provider_error`, and `persistence_error`. A failure can still return HTTP 200, so inspect the state and error rather than HTTP status alone. Retry with `POST /generate/`. An already `READY` interview is returned without regenerating; an active non-stale attempt is returned as-is. A stale attempt can be retried after the larger of 120 seconds or twice `GEMINI_TIMEOUT_SECONDS` plus 30 seconds. A superseded attempt cannot overwrite a newer attempt.

Generation sends the interview configuration, selected profile fields and, when available, selected fields from a completed owned resume analysis to Google Gemini. Resume text and incomplete analyses are not sent by this operation. The prompt treats candidate content as untrusted; generated JSON is validated for the requested count and mode, distinct questions, valid options and other constraints. This validation is not a guarantee of factual correctness, privacy, or the absence of every possible answer disclosure in generated text.

Example candidate question response after starting an MCQ interview:

```json
{"data":{"question":{"id":"123e4567-e89b-12d3-a456-426614174001","question_text":"Which type is immutable in Python?","question_type":"MCQ","options":[{"id":"A","text":"list"},{"id":"B","text":"tuple"}],"max_score":10,"order":1}}}
```

`TEXT` questions have `question_type` `TEXT` and an empty `options` array. The candidate serializer omits `correct_answer`, `expected_concepts`, and `evaluation_criteria`. Once every question has an answer, the questions endpoint returns `{"data":{"question":null}}` while the interview remains `IN_PROGRESS`. After completion it returns 409, not null.

### Answers

Submit only the next unanswered question, by its `question_id`. `answer` must be a nonblank string of at most 20,000 characters; whitespace is trimmed and null characters are rejected. No other request fields are accepted. For `MCQ`, `answer` must be an option ID; scoring is deterministic (full marks or zero). For `TEXT`, Gemini evaluates the answer synchronously against the question and criteria; its score and feedback are validated before persistence. An evaluation failure returns 503 with code `evaluation_unavailable`, saves no answer, and can be retried. An active evaluation or a superseded attempt can return 409.

An identical answer retry for an already answered question returns the existing answer and evaluation with HTTP 200, but only while the interview is `IN_PROGRESS`; a different answer or an out-of-order submission returns 409. Invalid inputs, including a question not belonging to the interview or an invalid option, return 400. Example HTTP 201 response:

```json
{"data":{"id":1,"question_id":"123e4567-e89b-12d3-a456-426614174001","text":"B","evaluation":{"score":"10.00","strengths":[],"weaknesses":[],"recommendations":[]}}}
```

### Completion and Results

Completion requires an `IN_PROGRESS` interview with exactly the configured number of questions and an evaluated answer for every question. It validates evaluation scores and feedback, including MCQ scores against the answer key; invalid or incomplete state returns 409. Completion atomically saves a report, sets `status` to `COMPLETED` and records `completed_at`. Repeating completion returns the same saved report without recalculation. Results returns 409 until a completed report is available. Report generation aggregates stored evaluations and does not call Gemini.

Example report returned directly in `data` by both endpoints:

```json
{"data":{"id":"123e4567-e89b-12d3-a456-426614174002","interview":"123e4567-e89b-12d3-a456-426614174000","overall_score":"30.00","maximum_score":"50.00","percentage":60.0,"performance_level":"GOOD","category_scores":{"MIXED":{"score":30.0,"maximum_score":50.0,"percentage":60.0}},"strengths":[],"weaknesses":[],"recommendations":[],"created_at":"2026-01-02T12:00:00Z"}}
```

Scores are sums of awarded and maximum scores; `percentage` is their ratio times 100, rounded to two decimal places. Performance levels use the unrounded percentage: `EXCELLENT` at 80% or above, `GOOD` at 60% or above and below 80%, otherwise `NEEDS_IMPROVEMENT`. `category_scores` contains one entry for the interview-level category (`TECHNICAL`, `HR`, or `MIXED`), not a per-question breakdown. Feedback lists aggregate distinct evaluation feedback, with deterministic fallback feedback or recommendations where applicable.

### History

`GET /api/interviews/history/` includes all owned statuses, whether or not an interview has a report. Optional filters are combined as exact matches: `role` (the configured role choices above, including `Custom`), `mode` (`MCQ` or `TEXT`, matched against `interview_mode`), `difficulty` (`BEGINNER`, `INTERMEDIATE`, `ADVANCED`), `status` (the interview status values above), and `date` (strict `YYYY-MM-DD`). `date` matches the `completed_at` calendar date in Django's configured/current time zone, not creation date; interviews without `completed_at` are excluded when it is supplied. Unknown, repeated, or invalid parameters return 400.

`page` defaults to 1 and ranges from 1 to 2147483647; `page_size` defaults to 20 and ranges from 1 to 100. Results are ordered by `completed_at` descending, nulls last, then UUID descending. Out-of-range pages are empty; `total_pages` is 0 when there are no matches. Example:

```json
{"data":{"interviews":[{"id":"123e4567-e89b-12d3-a456-426614174000","role":"Python Developer","custom_role":"","interview_mode":"MCQ","category":"MIXED","difficulty":"BEGINNER","status":"COMPLETED","started_at":"2026-01-02T11:00:00Z","completed_at":"2026-01-02T12:00:00Z"}],"page":1,"page_size":20,"total":1,"total_pages":1}}
```

### Dashboard

`GET /api/reports/dashboard/` includes only the caller's `COMPLETED` interviews with reports. `total_completed_interviews` counts those interviews. `average_score` is the arithmetic mean of valid individual report percentages; `highest_score` is the highest valid percentage; `latest_score` is the newest interview's percentage, even if null. These are percentages, not raw points. Percentages are rounded to two decimals; missing or invalid scores or nonpositive maximums yield null for the affected score and are omitted from average/highest aggregates.

`category_performance` contains `category`, `score`, `maximum_score`, and `percentage`, grouped by the interview-level category including `MIXED`. Its percentage is weighted: sum of category scores divided by sum of category maximum scores times 100. Missing or invalid category entries are omitted, not zero-filled. `score_progression` contains all qualifying interviews oldest first; `recent_interviews` contains at most five newest first. Both use the history item fields plus `percentage`; null `completed_at` values are last, with UUID tie-breaks. An empty dashboard is:

```json
{"data":{"total_completed_interviews":0,"average_score":null,"highest_score":null,"latest_score":null,"category_performance":[],"score_progression":[],"recent_interviews":[]}}
```

Invalid configuration returns HTTP 400 in the standard error envelope. A state conflict returns HTTP 409 with code `invalid_interview_state`, for example:

```json
{"error":{"code":"invalid_interview_state","details":{"detail":"Interview must have all generated questions before it can start."}}}
```

Conflicts also occur when generating after the interview has started, when questions already exist in a non-ready state, or when requesting a question outside `IN_PROGRESS`. Missing or invalid credentials return 401. Malformed UUID paths may be rejected by Django routing outside the standardized API error envelope.
