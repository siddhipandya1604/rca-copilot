# app/ai/graph — RCA LangGraph workflow

`extract_fields -> [five_whys || fishbone] -> identify_causes -> [evidence_gaps || capa] -> validate_output`. Nodes make one LLM call each; validation is deterministic and checks quoted evidence against the source text.

## Files

| File | Tag | Responsibility |
|---|---|---|
| `state.py` | `[core]` | `RCAState` TypedDict shared by all nodes. |
| `nodes.py` | `[core]` | `RCANodes` — one method per step, bound to an injected `LLMClient`. |
| `validation.py` | `[core]` | Pure `build_result`: assembles the form-shaped result, verifies quotes, caps confidence, adds warnings. |
| `builder.py` | `[core]` | Compiles the graph; `NODE_LABELS` for progress streaming. |

## Depends on

- `app.ai.llm` — LLM abstraction.
- `app.ai.schemas`, `app.ai.prompt_loader` — step schemas and prompts.
- `app.schemas.analysis` — `AnalysisResult`.
