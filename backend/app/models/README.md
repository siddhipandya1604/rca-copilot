# app/models — ORM entities

SQLAlchemy 2.0 typed models for the investigation aggregate. Column types are portable so the same schema runs on PostgreSQL (production) and SQLite (tests). Importing the package registers every table on `Base.metadata`.

## Files

| File | Tag | Responsibility |
|---|---|---|
| `base.py` | `[core]` | Declarative `Base`, UUID primary-key mixin, `utcnow`. |
| `enums.py` | `[core]` | Controlled vocabularies: origin, status, severity, 6M, cause/CAPA types. |
| `investigation.py` | `[core]` | `Investigation` aggregate root and `SourceDocument`. |
| `analysis.py` | `[core]` | `WhyStep`, `FishboneCause`, `RootCause`, `MissingEvidence`. |
| `capa.py` | `[core]` | `CapaAction`. |

## Depends on

- None (leaf module).
