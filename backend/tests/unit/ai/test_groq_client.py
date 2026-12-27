# test_groq_client.py
"""Unit tests for GroqLLMClient retry and fallback (ChatGroq is patched)."""

from unittest.mock import MagicMock, patch

import pytest

from app.ai.llm.groq_client import ATTEMPTS_PER_MODEL, GroqLLMClient
from app.ai.schemas import EvidenceGaps
from app.exceptions import AIProviderError

PATCH_TARGET = "app.ai.llm.groq_client.ChatGroq"


def _chat_returning(*outcomes: object) -> MagicMock:
    chat = MagicMock()
    chat.with_structured_output.return_value.invoke.side_effect = list(outcomes)
    return chat


class TestGroqLLMClient:
    def test_generate_success_returns_parsed_schema(self) -> None:
        expected = EvidenceGaps(items=[])

        with patch(PATCH_TARGET, return_value=_chat_returning(expected)) as chat_cls:
            result = GroqLLMClient("key", "primary", "backup").generate("s", "u", EvidenceGaps)

        assert result is expected
        assert chat_cls.call_args.kwargs["model_name"] == "primary"

    def test_generate_primary_failure_retries_then_succeeds(self) -> None:
        expected = EvidenceGaps(items=[])
        chat = _chat_returning(RuntimeError("429"), expected)

        with patch(PATCH_TARGET, return_value=chat):
            result = GroqLLMClient("key", "primary").generate("s", "u", EvidenceGaps)

        assert result is expected

    def test_generate_primary_exhausted_uses_fallback_model(self) -> None:
        expected = EvidenceGaps(items=[])
        outcomes = [RuntimeError("down")] * ATTEMPTS_PER_MODEL + [expected]

        with patch(PATCH_TARGET, return_value=_chat_returning(*outcomes)) as chat_cls:
            result = GroqLLMClient("key", "primary", "backup").generate("s", "u", EvidenceGaps)

        assert result is expected
        assert chat_cls.call_args.kwargs["model_name"] == "backup"

    def test_generate_all_attempts_fail_raises_provider_error(self) -> None:
        outcomes = [RuntimeError("down")] * (2 * ATTEMPTS_PER_MODEL)
        client = GroqLLMClient("key", "primary", "backup")

        with patch(PATCH_TARGET, return_value=_chat_returning(*outcomes)), pytest.raises(
            AIProviderError, match="down"
        ):
            client.generate("s", "u", EvidenceGaps)

    def test_generate_unparsable_output_is_treated_as_failure(self) -> None:
        outcomes = [None] * ATTEMPTS_PER_MODEL
        client = GroqLLMClient("key", "primary")

        with patch(PATCH_TARGET, return_value=_chat_returning(*outcomes)), pytest.raises(
            AIProviderError
        ):
            client.generate("s", "u", EvidenceGaps)

    def test_init_same_fallback_as_primary_is_not_duplicated(self) -> None:
        outcomes = [RuntimeError("x")] * ATTEMPTS_PER_MODEL
        client = GroqLLMClient("key", "same", "same")

        patched = patch(PATCH_TARGET, return_value=_chat_returning(*outcomes))
        with patched as chat_cls, pytest.raises(AIProviderError):
            client.generate("s", "u", EvidenceGaps)

        assert chat_cls.call_count == ATTEMPTS_PER_MODEL
