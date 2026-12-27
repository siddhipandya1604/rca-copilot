# app/api — HTTP layer

FastAPI dependency wiring and exception-to-response mapping. Versioned route modules live in `v1/`. Contains HTTP concerns only; no business logic.

## Files

| File | Tag | Responsibility |
|---|---|---|
| `deps.py` | `[infra]` | Dependency providers; the one place concrete repositories/services are composed. |
| `error_handlers.py` | `[handler]` | Maps domain exceptions (404/413/415/422) to the `{"error": {code, message}}` envelope. |

## Depends on

- `app.services` — business logic invoked by routes.
- `app.repositories`, `app.db` — composed in `deps.py`.
- `app.exceptions` — mapped in `error_handlers.py`.
