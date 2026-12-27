# app/api/v1 — version 1 routes

Route modules mounted under `/api/v1`. Each route validates input via schemas, delegates to a service, and serialises the result.

## Files

| File | Tag | Responsibility |
|---|---|---|
| `router.py` | `[handler]` | Aggregates all v1 routers under the `/api/v1` prefix. |
| `ingest.py` | `[handler]` | `POST /ingest` — file upload or pasted text to plain text. |
| `investigations.py` | `[handler]` | Investigation CRUD endpoints (create, list, get, replace, soft-delete). |
| `analyze.py` | `[handler]` | `POST /analyze` — streams workflow progress and the result as server-sent events. |

## Depends on

- `app.api.deps` — service providers.
- `app.schemas` — request/response models.
- `app.services.analysis_service` — runs the workflow.
