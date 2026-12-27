# app/ai/llm — LLM provider adapters

The `LLMClient` abstraction used by graph nodes, and its Groq implementation (JSON-schema output, retry, model fallback).

## Files

| File | Tag | Responsibility |
|---|---|---|
| `base.py` | `[core]` | `LLMClient` ABC: prompt + schema in, validated object out. |
| `groq_client.py` | `[adapter]` | `GroqLLMClient` — Groq via langchain-groq; retries then falls back to a second model. |

## Depends on

- `app.exceptions` — `AIProviderError`.
