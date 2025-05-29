"""Optional integrations. No score, estimate or model output becomes a hard fact."""

from .case import Case


def ris_candidate(graph, left: int, right: int) -> dict:
    """Compare two live RIS nodes without merging or changing their signatures."""
    if graph.auto_merge:
        raise ValueError("use a RIS graph with auto_merge=False")
    if left == right or left not in graph.nodes or right not in graph.nodes:
        raise ValueError("choose two distinct active RIS records")
    kind = graph.nodes[left]["data"].get("type")
    if not kind or kind != graph.nodes[right]["data"].get("type"):
        raise ValueError("incompatible RIS record types")
    return {"nodes": [left, right], "type": kind, "cosine": graph.similarity(left, right)}


def identity_case(graph, left, right, template):
    """Attach the candidate to an explicit, caller-supplied identity model."""
    pair = ris_candidate(graph, left, right)
    intro = f"RIS #{left} / #{right} · coseno {pair['cosine']:.4f}. "
    data = {**template, "context": intro + template.get("context", "")}
    return Case(data), pair
