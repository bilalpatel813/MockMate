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

All interview endpoints require a bearer token. An interview is scoped to its owner; a valid UUID belonging to another user or an absent interview returns 404. The optional resume must belong to the caller; a nonexistent or another user's resume is rejected as a 400 validation error at creation. There is no interview list, update, or delete endpoint.

| Method and path | Request | Result |
| --- | --- | --- |
| `POST /api/interviews/` | Interview configuration as JSON | HTTP 201, interview in `DRAFT` with `NOT_STARTED` generation and zero questions |
| `GET /api/interviews/{id}/` | None | HTTP 200, interview configuration and state |
| `POST /api/interviews/{id}/generate/` | No body | HTTP 200, current interview state after a synchronous generation attempt, or the existing state when already ready or actively generating |
| `GET /api/interviews/{id}/preview/` | None | HTTP 200, same interview representation as detail; does not return questions |
| `POST /api/interviews/{id}/start/` | No body | HTTP 200, starts a ready interview with its full question count; repeating while `IN_PROGRESS` returns its current state |
| `GET /api/interviews/{id}/questions/` | None | HTTP 200, the first question by order, only while `IN_PROGRESS` |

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

`TEXT` questions have `question_type` `TEXT` and an empty `options` array. The candidate serializer omits `correct_answer`, `expected_concepts`, and `evaluation_criteria`. The questions endpoint always returns the first question; answer submission and question progression are not implemented.

Invalid configuration returns HTTP 400 in the standard error envelope. A state conflict returns HTTP 409 with code `invalid_interview_state`, for example:

```json
{"error":{"code":"invalid_interview_state","details":{"detail":"Interview must have all generated questions before it can start."}}}
```

Conflicts also occur when generating after the interview has started, when questions already exist in a non-ready state, when requesting a question before start, or when no question is available. Missing or invalid credentials return 401. Malformed UUID paths may be rejected by Django routing outside the standardized API error envelope. There is no implemented completion, answer evaluation, report, or history flow; `COMPLETED` is a defined state, not a transition exposed by these endpoints.
