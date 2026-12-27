# app — application root

Entry point and cross-cutting modules. `main.py` only wires the application; all behaviour lives in the sub-packages (`api → services → repositories → db`).

## Files

| File | Tag | Responsibility |
|---|---|---|
| `main.py` | `[core]` | Builds the FastAPI app: CORS, error handlers, routers, `/health`. |
| `config.py` | `[core]` | Typed environment settings with cached singleton accessor. |
| `exceptions.py` | `[core]` | Domain exception hierarchy (`AppError` and subclasses). |

## Depends on

- `app.api` — routers and error handlers wired in `main.py`.
