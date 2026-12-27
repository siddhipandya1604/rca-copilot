# app/schemas — API contracts

Pydantic v2 request and response models. ORM objects never leave the service layer; routes return these.

## Files

| File | Tag | Responsibility |
|---|---|---|
| `investigation.py` | `[core]` | Input (`*In`) and output (`*Out`, `InvestigationSummary`) models for investigations and children. |
| `ingestion.py` | `[core]` | `IngestResponse` for the ingest endpoint. |
| `analysis.py` | `[core]` | `AnalyzeRequest`, form-shaped `AnalysisResult`, `AnalysisEvent` (SSE payload). |

## Depends on

- `app.models.enums` — shared vocabularies.
