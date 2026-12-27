# base.py
"""LLM client contract — lets graph nodes depend on an abstraction, not on Groq."""

from abc import ABC, abstractmethod
from typing import Type, TypeVar

from pydantic import BaseModel

SchemaT = TypeVar("SchemaT", bound=BaseModel)


class LLMClient(ABC):
    """Produces a schema-validated object from a system and a user prompt."""

    @abstractmethod
    def generate(self, system: str, user: str, schema: Type[SchemaT]) -> SchemaT:
        """
        Calls the model and returns its answer parsed into ``schema``.

        Args:
            system: System prompt (role, rules, guardrails).
            user: User prompt (task input).
            schema: Pydantic model describing the required JSON output.

        Returns:
            A validated instance of ``schema``.

        Raises:
            AIProviderError: If the provider fails after retries and fallback.
        """
