# app/ai — AI workflow

LangGraph-based RCA workflow on top of an injected LLM client. Sub-packages hold the provider adapter (`llm/`), the graph (`graph/`) and versioned prompt files (`prompts/`).

## Files

| File | Tag | Responsibility |
|---|---|---|
| `schemas.py` | `[core]` | Pydantic schemas the LLM must return at each step. |
| `prompt_loader.py` | `[util]` | Loads versioned prompt files from `prompts/<version>/`. |

## Depends on

- `app.models.enums` — shared vocabularies.
- `app.schemas` — final `AnalysisResult`.
