# test_prompt_loader.py
"""Unit tests for the prompt loader."""

import pytest

from app.ai.prompt_loader import load_prompt

PROMPT_NAMES = [
    "system",
    "extract_fields",
    "five_whys",
    "fishbone",
    "root_causes",
    "evidence_gaps",
    "capa",
]


class TestLoadPrompt:
    @pytest.mark.parametrize("name", PROMPT_NAMES)
    def test_load_prompt_existing_file_returns_text(self, name: str) -> None:
        assert load_prompt(name)

    def test_load_prompt_missing_file_raises(self) -> None:
        with pytest.raises(FileNotFoundError):
            load_prompt("does_not_exist")
