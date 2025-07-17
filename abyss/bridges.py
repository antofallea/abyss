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

def chronoweave_recall(session, revision, query, *, limit=5, now=None):
    """Build a temporal view over active observations at one STRATA revision."""
    import time
    from datetime import datetime

    from chronoweave import ChronoWeave, hash_text_embedding

    if type(limit) is not int or not 1 <= limit <= 64:
        raise ValueError("limit must be between 1 and 64")
    index = ChronoWeave(512, backend="flat")
    for event in session.log.active(revision):
        probe = session.case.probes[event.probe]
        text = f"{probe.prompt or probe.name} {'Sì' if event.answer else 'No'} · {event.source}"
        index.upsert(f"@{event.revision}", hash_text_embedding(text, 512),
                     timestamp=datetime.fromisoformat(event.recorded).timestamp(),
                     payload={"text": text}, source_id=event.source,
                     source_group=event.source, support=1.0)
    hits = index.query(hash_text_embedding(query, 512),
                       now=time.time() if now is None else now, k=limit)
    return [{"ref": hit.key, "text": hit.payload["text"], "score": round(hit.score, 7),
             "recency": round(hit.recency, 7)} for hit in hits]

def nexus_preflight(engine, report, hits, *, budget_usd=0.01):
    """Plan a local explanation using real NEXUS routing without invoking a model."""
    import json
    from nexus_ai.schema import Chat

    summary = {k: report[k] for k in ("case", "question", "answer", "policy")}
    request = Chat.model_validate({
        "messages": [{"role": "user", "content": "Spiega il risultato di ABYSS. "
                      + json.dumps(summary, ensure_ascii=False)}],
        "nexus": {"local_only": True, "quality": 0.75, "budget_usd": budget_usd,
                  "context": [item["text"] for item in hits]},
    })
    return engine.plan(request).info
