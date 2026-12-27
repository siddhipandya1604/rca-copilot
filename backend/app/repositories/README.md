# app/repositories — data access layer

Abstract repository contracts plus their SQLAlchemy implementations. Each method commits or rolls back its own unit of work.

## Files

| File | Tag | Responsibility |
|---|---|---|
| `investigation_repository.py` | `[adapter]` | `InvestigationRepository` ABC and `PostgresInvestigationRepository` (soft-delete aware). |

## Depends on

- `app.models` — entities persisted.
