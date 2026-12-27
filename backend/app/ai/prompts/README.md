# app/ai/prompts — versioned prompt files

Plain-text prompts, never inlined in code. The shared `system.md` (role, no-invention and "suggestion only" guardrails) is prepended to each task prompt. Bump the version folder when changing behaviour.

## Files

| File | Tag | Responsibility |
|---|---|---|
| `v1/system.md` | `[core]` | Role and guardrails applied to every call. |
| `v1/extract_fields.md` | `[core]` | Header field extraction rules. |
| `v1/five_whys.md` | `[core]` | 5 Whys chain construction. |
| `v1/fishbone.md` | `[core]` | 6M fishbone construction. |
| `v1/root_causes.md` | `[core]` | Root cause / contributing factor rules incl. verbatim evidence quote. |
| `v1/evidence_gaps.md` | `[core]` | Missing-evidence listing rules. |
| `v1/capa.md` | `[core]` | Corrective / preventive action recommendations. |

## Depends on

- `app.ai.prompt_loader` — reads these files.
