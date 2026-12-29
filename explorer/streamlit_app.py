"""Discovery Explorer: the saved discovery work of Stage 0, read-only.

It reads committed files in `reports/`. It calls no AI model, needs no key and saves nothing. Run it:

    python -m pip install -r explorer/requirements.txt
    python -m streamlit run explorer/streamlit_app.py

Simulated client, fictional people, synthetic data.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st  # noqa: E402

from explorer import figures as fx  # noqa: E402
from explorer.parts import evidence_tab, footer, headline, md, rows, table  # noqa: E402

PRICE_ROWS = {
    "model": "Model, per month (measured cost, assumed volume)",
    "infra": "Hosting, database, monitoring, per month",
    "support": "Support, per month",
    "run": "Running cost, per month",
    "build": "Build, once",
    "pilot": "Pilot price: build and 3 months",
    "per_property_month": "Price per hotel per month",
    "group_year": "Price for the whole group per year",
}


def decision_tab(figures: list[fx.Figure]) -> None:
    s = fx.report("selection")
    st.warning(
        md(
            f"**Build the staff policy assistant first.** {s['passed']} of {s['considered']} ideas passed the test. "
            f'Not yet: "{s["not_yet"][0]}". Refused: "{s["failed"][0]}", because the manager would switch it off.'
        )
    )
    headline(figures, "top")
    st.subheader("The order, and why")
    table(s["order"])
    st.caption(
        "This was written after stages 1 to 5 were built. It explains their order. It did not predict it. "
        "Stage 6 was not built when this was written. It has been built since."
    )


def interviews_tab(figures: list[fx.Figure]) -> None:
    d = fx.report("interviews")
    names = [s["who"] for s in d["sessions"]]
    pick = st.selectbox("Who", names, key="who")
    st.caption("Fictional person, written answers. No real interview took place.")
    table(
        [
            {"I asked": q["question"], "Answer (simulated)": q["answer"]}
            for q in d["sessions"][names.index(pick)]["questions"]
        ]
    )


def scores_tab(figures: list[fx.Figure]) -> None:
    s = fx.report("selection")
    st.markdown("Each idea got 1 (poor) to 5 (strong) on four points. **These are my judgements, not measurements.**")
    table(
        [
            {
                "Idea": f"{c['id']}. {c['name']}",
                "Total, of 20": c["total"],
                "Four-check test": c["result"],
            }
            for c in sorted(s["use_cases"], key=lambda c: -c["total"])
        ]
    )
    st.subheader("One idea in full")
    names = {f"{c['id']}. {c['name']}": c for c in s["use_cases"]}
    c = names[st.selectbox("Idea", list(names), key="idea")]
    table([{"Point": k, "Score, 1 to 5": v} for k, v in c["scores"].items()])
    table([{"Check": k, "Answer": v} for k, v in c["checks"].items()])
    st.markdown(f"**Result: {c['result']}**")


def price_tab(figures: list[fx.Figure]) -> None:
    st.markdown("Only the two model costs are measured. **Every price is a projection from assumptions.**")
    rows(figures, "price")
    p = fx.report("prices")
    n = st.radio("Hotels", list(p["properties"]), horizontal=True, key="hotels")
    table(
        [
            {
                "Per case": name,
                **{
                    label: fx.render(p["properties"][n][case][key], "cents" if key == "model" else "usd")
                    for case, label in (("pessimistic", "Pessimistic"), ("base", "Base"), ("optimistic", "Optimistic"))
                },
            }
            for key, name in PRICE_ROWS.items()
        ]
    )
    st.caption("Pessimistic is for the seller: the build runs over, and traffic and support double.")
    with st.expander("Every input, and which two are measured"):
        table(p["inputs"])


def risks_tab(figures: list[fx.Figure]) -> None:
    p = fx.report("pilot")
    rows(figures, "other")
    st.subheader("What would let the pilot go on")
    table(p["metrics"])
    st.caption("These are targets for a simulated pilot. No pilot took place, so none of them has a result.")
    st.subheader("Risks")
    table(
        [
            {"Risk": r["Risk"], "Likelihood": r["Likelihood"], "Impact": r["Impact"], "What we do": r["Mitigation"]}
            for r in p["risks"]
        ]
    )
    st.subheader("Still open")
    st.markdown(md("\n".join(f"- {q}" for q in p["open_questions"])))


def main() -> None:
    st.set_page_config(page_title="Discovery Explorer", page_icon="🧭", layout="wide")
    st.title("Discovery Explorer")
    st.markdown(
        "What should a hotel group build first with AI, and what should it refuse? This is the **saved discovery work**."
    )
    st.info(
        "**Simulated client, fictional people, synthetic data.** The scores are my judgement and the prices are projections. "
        "Only two model costs are measured, in later stages. Nothing runs here."
    )
    figures = fx.load()
    show = (decision_tab, interviews_tab, scores_tab, price_tab, risks_tab, evidence_tab)
    for tab, part in zip(st.tabs(fx.SETUP["tabs"]), show, strict=True):
        with tab:
            part(figures)
    footer()


main()
