# app/db — database connectivity

Owns the SQLAlchemy engine and the request-scoped session factory.

## Files

| File | Tag | Responsibility |
|---|---|---|
| `session.py` | `[infra]` | Cached engine and `get_session` generator (always closes the session). |

## Depends on

- `app.config` — database URL.
