# app/services — business logic

Use-case orchestration. Services receive repositories via constructor injection and never import from `app.api`.

## Files

| File | Tag | Responsibility |
|---|---|---|
| `investigation_service.py` | `[service]` | Create/get/list/replace/delete investigations; RCA-number generation; schema→ORM mapping. |
| `ingestion_service.py` | `[service]` | Size/type validation and text extraction for uploads and pasted text. |
| `analysis_service.py` | `[service]` | Runs the LangGraph workflow and yields progress/result/error events. |

## Depends on

- `app.repositories` — persistence contract.
- `app.models`, `app.schemas` — entities and payloads.
- `app.ingestion` — parsers and factory.
- `app.exceptions` — `InvestigationNotFoundError`.
- `app.ai` — workflow and LLM abstraction.
