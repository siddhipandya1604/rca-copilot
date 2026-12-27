# prompt_loader.py
"""Loads versioned prompt files from ai/prompts/<version>/."""

from functools import lru_cache
from pathlib import Path

PROMPT_VERSION = "v1"
_PROMPT_DIR = Path(__file__).parent / "prompts"


@lru_cache(maxsize=None)
def load_prompt(name: str, version: str = PROMPT_VERSION) -> str:
    """
    Reads a prompt file.

    Args:
        name: File name without extension, e.g. ``"five_whys"``.
        version: Prompt set to read from.

    Returns:
        The prompt text.

    Raises:
        FileNotFoundError: If the prompt does not exist.
    """
    return (_PROMPT_DIR / version / f"{name}.md").read_text(encoding="utf-8").strip()
