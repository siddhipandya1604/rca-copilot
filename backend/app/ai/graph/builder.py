# builder.py
"""Builds the compiled RCA LangGraph workflow.

extract_fields -> [five_whys || fishbone] -> identify_causes
               -> [evidence_gaps || capa] -> validate_output
"""

from typing import Any, Dict

from langgraph.graph import END, START, StateGraph

from app.ai.graph.nodes import RCANodes
from app.ai.graph.state import RCAState
from app.ai.llm.base import LLMClient

# Human-readable progress labels streamed to the UI, in execution order.
NODE_LABELS: Dict[str, str] = {
    "extract_fields": "Extracting incident details",
    "five_whys": "Building 5 Whys analysis",
    "fishbone": "Building fishbone (6M) analysis",
    "identify_causes": "Identifying probable root causes",
    "evidence_gaps": "Detecting missing evidence",
    "capa": "Recommending CAPA",
    "validate_output": "Validating evidence and assembling result",
}


def build_rca_graph(llm: LLMClient) -> Any:
    """
    Compiles the workflow with the given LLM client.

    Args:
        llm: Client used by every LLM node.

    Returns:
        A compiled LangGraph graph; invoke or stream it with ``{"raw_text": ...}``.
    """
    nodes = RCANodes(llm)
    graph = StateGraph(RCAState)
    graph.add_node("extract_fields", nodes.extract_fields)
    graph.add_node("five_whys", nodes.build_five_whys)
    graph.add_node("fishbone", nodes.build_fishbone)
    graph.add_node("identify_causes", nodes.identify_causes)
    graph.add_node("evidence_gaps", nodes.detect_evidence_gaps)
    graph.add_node("capa", nodes.recommend_capa)
    graph.add_node("validate_output", nodes.validate_output)

    graph.add_edge(START, "extract_fields")
    graph.add_edge("extract_fields", "five_whys")
    graph.add_edge("extract_fields", "fishbone")
    graph.add_edge(["five_whys", "fishbone"], "identify_causes")
    graph.add_edge("identify_causes", "evidence_gaps")
    graph.add_edge("identify_causes", "capa")
    graph.add_edge(["evidence_gaps", "capa"], "validate_output")
    graph.add_edge("validate_output", END)
    return graph.compile()
