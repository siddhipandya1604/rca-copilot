# groq_client.py
"""Groq adapter — structured LLM calls with retry and model fallback."""

from typing import List, Optional, Type

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq
from pydantic import SecretStr

from app.ai.llm.base import LLMClient, SchemaT
from app.exceptions import AIProviderError
from app.utils.logger import get_logger

logger = get_logger(__name__)

ATTEMPTS_PER_MODEL = 2
REQUEST_TIMEOUT_SECONDS = 60


class GroqLLMClient(LLMClient):
    """Calls Groq with JSON-schema output; falls back to a second model on failure."""

    def __init__(
        self,
        api_key: str,
        model: str,
        fallback_model: Optional[str] = None,
        temperature: float = 0.1,
    ) -> None:
        self._api_key = SecretStr(api_key)
        self._models: List[str] = [model]
        if fallback_model and fallback_model != model:
            self._models.append(fallback_model)
        self._temperature = temperature

    def generate(self, system: str, user: str, schema: Type[SchemaT]) -> SchemaT:
        last_error: Optional[Exception] = None
        for model in self._models:
            for attempt in range(1, ATTEMPTS_PER_MODEL + 1):
                try:
                    return self._call(model, system, user, schema)
                except Exception as exc:  # SDK, network and parsing errors share one retry policy
                    last_error = exc
                    logger.warning("Groq call failed (%s, attempt %d): %s", model, attempt, exc)
        raise AIProviderError(f"The AI provider failed: {last_error}") from last_error

    def _call(self, model: str, system: str, user: str, schema: Type[SchemaT]) -> SchemaT:
        chat = ChatGroq(
            model_name=model,
            reasoning_effort="low",
            api_key=self._api_key,
            temperature=self._temperature,
            timeout=REQUEST_TIMEOUT_SECONDS,
            max_retries=2,
        )
        structured = chat.with_structured_output(schema, method="json_schema")
        result = structured.invoke([SystemMessage(content=system), HumanMessage(content=user)])
        if not isinstance(result, schema):
            raise ValueError("Model returned no parsable structured output.")
        return result
