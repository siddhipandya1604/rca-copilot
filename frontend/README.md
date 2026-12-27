# RCA frontend

React 19 + TypeScript + Vite, Redux Toolkit (form + AI panel state) and RTK Query (REST).

## Run

```bash
npm install
npm run dev        # http://localhost:5173 — proxies /api to http://localhost:8010
npm test           # vitest
npm run lint && npm run typecheck
```

## Structure

| Path | Responsibility |
|---|---|
| `src/app/` | Routes (`/`, `/investigations/new`, `/investigations/:id`). |
| `src/store/` | `configureStore`, typed hooks. |
| `src/services/api.ts` | RTK Query endpoints (CRUD, file ingest) and error-message helper. |
| `src/services/sse.ts` | POST + server-sent-event reader for `/analyze`. |
| `src/features/ai-panel/` | AI panel UI + `aiSlice` (source text, step progress, `runAnalysis` thunk). |
| `src/features/investigations/` | Form state (`formSlice`), header section, save bar, pages. |
| `src/features/rca-analysis/` | 5 Whys, fishbone, root causes, missing evidence sections. |
| `src/features/capa/` | CAPA section. |
| `src/components/ui/` | `Field`, `Badge`, `Section`. |
| `src/types/api.ts` | Types mirroring backend schemas. |
| `tests/` | Vitest + Testing Library. |

## Data flow

AI panel → `runAnalysis` thunk → `streamAnalysis` (SSE) → each `progress` event ticks a step → the `result` event dispatches `applyAnalysis`, which replaces the form and marks filled header fields as AI-sourced. Editing a field flips its badge to *Edited*; editing a row sets its `origin` to `user`. Opening a different investigation resets the AI panel, and results from a run started earlier are ignored. Save sends the form to `POST/PUT /investigations`.
