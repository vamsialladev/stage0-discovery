"""Make reports/*.json from the copied discovery documents and the pricing script.   python -m tools.build_reports

Nothing is added: each value is a cell of a source table, a count of rows, or what source/pricing.py returns.
"""

from __future__ import annotations

import re
from typing import Any

from source import pricing
from tools import parse

SIMULATED = "simulated: fictional people and written answers"
JUDGEMENT = "judgement: my scores after the simulated sessions, not measurements"
PROJECTION = "projection: stated assumptions, not results"
MEASURED = "measured: release runs on synthetic data, saved in the eval-harness repository"


def interviews() -> dict[str, Any]:
    doc = parse.text("DISCOVERY.md")
    sessions = []
    for heading in re.findall(r"^## \d\. .+$", doc, re.M):
        (rows,) = parse.tables(parse.section(doc, heading))
        sessions.append(
            {
                "who": heading.split(". ", 1)[1],
                "questions": [{"question": r["Question I asked"], "answer": r["Answer (simulated)"]} for r in rows],
            }
        )
    return {
        "label": SIMULATED,
        "count": len(sessions),
        "asked": sum(len(s["questions"]) for s in sessions),
        "sessions": sessions,
    }


def selection() -> dict[str, Any]:
    doc = parse.text("PROBLEM_SELECTION.md")
    (scores,) = parse.tables(parse.section(doc, "## Scores"))
    (checks,) = parse.tables(parse.section(doc, "## The 4-check test"))
    (order,) = parse.tables(parse.section(doc, "## The order, and why"))
    cases = []
    for s, c in zip(scores, checks, strict=True):
        parts = {k: int(s[k]) for k in ("Value", "Feasibility", "Risk (5 = low)", "Data readiness")}
        if s["#"] != c["#"] or sum(parts.values()) != int(s["Total"]):
            raise ValueError(f"use case {s['#']}: the tables do not agree")
        cases.append(
            {
                "id": s["#"],
                "name": s["Use case"],
                "scores": parts,
                "total": int(s["Total"]),
                "checks": {k: v for k, v in c.items() if k not in ("#", "Use case", "Pass?")},
                "result": c["Pass?"],
            }
        )
    passed = sum(c["result"].startswith("Pass") for c in cases)
    return {
        "label": JUDGEMENT,
        "considered": len(cases),
        "passed": passed,
        "not_yet": [c["name"] for c in cases if c["result"] == "Not yet"],
        "failed": [c["name"] for c in cases if c["result"] == "Fail"],
        "use_cases": cases,
        "order": order,
    }


def prices() -> dict[str, Any]:
    (inputs,) = parse.tables(parse.section(parse.text("PRICING.md"), "## What's measured and what's assumed"))
    sizes = {}
    for n in (2, 100):
        base = pricing.Assumptions(properties=n)
        sizes[str(n)] = {name: pricing.summary(pricing.scenario(name, base)) for name in pricing.SCENARIOS}
        for s in sizes[str(n)].values():
            s["model_share"] = f"{s['model'] / s['run']:.1%}"
    return {
        "label": PROJECTION,
        "measured": {
            "label": MEASURED,
            "assistant_per_1000": pricing.ASSISTANT_COST_PER_1000,
            "agent_per_1000": pricing.AGENT_COST_PER_1000,
        },
        "inputs": inputs,
        "properties": sizes,
    }


def pilot() -> dict[str, Any]:
    doc = parse.text("DISCOVERY.md")
    (metrics,) = parse.tables(parse.section(doc, "### Success metrics (agreed for the pilot)"))
    questions = re.findall(r"^\d+\. (.+)$", parse.section(doc, "### Open questions (taken back to the client)"), re.M)
    (risks,) = parse.tables(parse.text("RISKS.md"))
    return {
        "label": JUDGEMENT,
        "metrics": metrics,
        "open_questions": questions,
        "risks": risks,
        "risk_count": len(risks),
    }


def build() -> dict[str, Any]:
    return {"interviews": interviews(), "selection": selection(), "prices": prices(), "pilot": pilot()}


if __name__ == "__main__":
    parse.dump(build(), parse.ROOT / "reports")
