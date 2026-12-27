# nodes.py
"""LangGraph node functions; each makes one LLM call and returns a partial state update."""

import json
from typing import Any, Dict, Type

from pydantic import BaseModel

from app.ai.graph.state import RCAState
from app.ai.graph.validation import build_result
from app.ai.llm.base import LLMClient
from app.ai.prompt_loader import load_prompt
from app.ai.schemas import (
    CapaPlan,
    CauseAnalysis,
    EvidenceGaps,
    ExtractedFields,
    FishboneDraft,
    WhyChain,
)

MAX_SOURCE_CHARS = 24_000


class RCANodes:
    """Graph nodes bound to one injected LLMClient."""

    def __init__(self, llm: LLMClient) -> None:
        self._llm = llm

    def extract_fields(self, state: RCAState) -> Dict[str, Any]:
        """Extracts the form header fields."""
        return {"extracted": self._run("extract_fields", state, ExtractedFields)}

    def build_five_whys(self, state: RCAState) -> Dict[str, Any]:
        """Builds the 5 Whys chain."""
        return {"why_chain": self._run("five_whys", state, WhyChain, "extracted")}

    def build_fishbone(self, state: RCAState) -> Dict[str, Any]:
        """Builds the 6M fishbone."""
        return {"fishbone": self._run("fishbone", state, FishboneDraft, "extracted")}

    def identify_causes(self, state: RCAState) -> Dict[str, Any]:
        """Proposes root causes and contributing factors from the earlier analyses."""
        return {
            "causes": self._run(
                "root_causes", state, CauseAnalysis, "extracted", "why_chain", "fishbone"
            )
        }

    def detect_evidence_gaps(self, state: RCAState) -> Dict[str, Any]:
        """Lists missing evidence."""
        return {"gaps": self._run("evidence_gaps", state, EvidenceGaps, "extracted", "causes")}

    def recommend_capa(self, state: RCAState) -> Dict[str, Any]:
        """Recommends corrective and preventive actions."""
        return {"capa": self._run("capa", state, CapaPlan, "extracted", "causes")}

    def validate_output(self, state: RCAState) -> Dict[str, Any]:
        """Assembles the final result and applies the evidence guardrails (no LLM call)."""
        return {"result": build_result(state)}

    def _run(
        self, task: str, state: RCAState, schema: Type[BaseModel], *context_keys: str
    ) -> Any:
        system = f"{load_prompt('system')}\n\n{load_prompt(task)}"
        return self._llm.generate(system, self._user_prompt(state, context_keys), schema)

    @staticmethod
    def _user_prompt(state: RCAState, context_keys: tuple[str, ...]) -> str:
        source = state["raw_text"][:MAX_SOURCE_CHARS]
        parts = [f"INCIDENT DOCUMENT:\n<<<\n{source}\n>>>"]
        for key in context_keys:
            value = state[key]  # type: ignore[literal-required]
            payload = value.model_dump(mode="json") if isinstance(value, BaseModel) else value
            parts.append(f"CONTEXT - {key}:\n{json.dumps(payload, ensure_ascii=False)}")
        return "\n\n".join(parts)
