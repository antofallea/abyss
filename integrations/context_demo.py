"""Replay the RIS fixture through STRATA, RIFT, PARALLAX, ChronoWeave and NEXUS."""

import asyncio
import json
from datetime import datetime
from pathlib import Path

from nexus_ai.engine import Engine
from nexus_ai.schema import Policy, Rejected

from abyss import Case, Session
from abyss.bridges import chronoweave_recall, nexus_preflight
from rift import loads


async def main():
    result = loads(Path("integrations/ris_result.json").read_text())
    spec = loads(Path("cases/twins.json").read_text())
    pair = result["candidate"]
    spec["context"] = f"RIS #{pair['nodes'][0]} / #{pair['nodes'][1]} · coseno {pair['cosine']:.4f}. " + spec["context"]
    with Session(Case(spec)) as session:
        before = session.report("duplicate")
        assert before["answer"] == result["before"]
        rev = session.observe("apart", True, source="simulated sonar", expected=0)
        after = session.report("duplicate")
        assert after["answer"] == result["after"]
        when = datetime.fromisoformat(session.log.history(rev)[0].recorded).timestamp()
        hits = chronoweave_recall(session, rev, after["question"], now=when + 60)
        assert [x["ref"] for x in hits] == ["@1"]
        engine = Engine(Policy.load())
        try:
            route = nexus_preflight(engine, after, hits)
            assert route["backend"] == "demo" and route["context_before"] > 0
            try:
                nexus_preflight(engine, after, hits, budget_usd=0)
            except Rejected:
                pass
            else:
                raise AssertionError("zero budget should reject this demo route")
            assert not engine.history
        finally:
            await engine.client.aclose()
        print(json.dumps({"ris": pair, "plan_before": before["policy"],
                          "decision": after["answer"], "chronoweave": hits,
                          "nexus_preflight": route, "model_calls_executed": 0},
                         indent=2, ensure_ascii=False))


if __name__ == "__main__":
    asyncio.run(main())
