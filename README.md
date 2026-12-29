# Discovery Explorer (Stage 0)

**Six ideas for AI in a hotel group. Which one comes first, and which one should be refused? A page to read the scores, the simulated
interviews and the price model.**

> **Simulated client, fictional people, synthetic data.** The scores are my judgement and the prices are projections. Only two model costs
> are measured, in later stages.

**Demo video:** [a walk through the discovery documents](https://vamsialla.com/projects/hotel-ai-discovery.html#demo) (AI-narrated). It
was made before this page, so it does not show it.

**Live app:** [Discovery Explorer](https://stage0-discovery-explorer.streamlit.app/) (free hosting: may take about 30 seconds to wake). It is read-only and calls no model.

## At a glance

| | |
|---|---|
| Problem | A hotel group wants AI at the front desk. It has not agreed what to build first, what it may touch, or what it should cost |
| Answer | Build the staff policy assistant first. Four of six ideas passed a four-check test. Automatic refunds were refused |
| Measured | Two model costs: $0.18 for 1,000 questions and $1.24 for 1,000 emails. Everything else is judgement or projection |
| Price | $22,000 for a pilot in two hotels, base case. A projection, not a quote |
| Cost to run | No model is called |

## The problem

The original [discovery pack](https://github.com/vamsialladev/hotel-ai-discovery) is eleven documents and a script. It is a lot to open to
see one decision. This repository shows the same content on one page.

## What it does

| Tab | What it shows |
|---|---|
| Decision | What to build first, what waits, what is refused, and the order |
| Interviews | 70 questions to six fictional people, with the written answers |
| Scores | Six ideas on four points, and the four checks for each |
| Price | Three scenarios for 2 and 100 hotels, and which inputs are measured |
| Risks and pilot | 13 risks, the targets for a pilot, and the open questions |
| Evidence | Every headline figure with its file, and where each source file came from |

## Architecture

```mermaid
flowchart LR
    A[Discovery pack, public repository] -->|unchanged copies, with hashes| B[source/]
    B -->|tools/build_reports.py| C[reports/*.json]
    C --> D[Streamlit page]
    E[figures.toml: published values] -->|a test compares| C
```

The page reads files only. See [the decisions](docs/DECISIONS.md).

## Results

There is no model here, so there is no evaluation score. The tests show that the page says what the documents say: every headline figure
matches its file, the reports can be rebuilt from the source files, and those are unchanged copies.

## Design at scale

| Question | Answer |
|---|---|
| Model choice | None here. The pack proposes Claude Haiku 5.5 for the later stages |
| Personal data and separate clients | No personal data. The people are fictional. A real client's notes would not be on a public page |
| 10,000 to 1 million users | Each visitor loads the same small files. Free hosting is the first limit; the fix is a static page |
| Monitoring, and catching made-up answers | Nothing is generated. A wrong figure fails a test before it is published |
| When it breaks | The page stops, and nothing else depends on it. Go back to the earlier commit |

## Run locally

```bash
python -m pip install -r explorer/requirements.txt
python -m streamlit run explorer/streamlit_app.py
```

Tests: `python -m pip install -r requirements-dev.txt`, then `python -m pytest`. Rebuild the reports: `python -m tools.build_reports`.

## Limitations

- No real interview, client or pilot. The pilot targets have no results.
- The pack was written after stages 1 to 5 were built. It explains their order and did not predict it.
- The scores are one person's judgement.
- Built with an AI coding assistant (Claude Code), under my direction. No outside person has reviewed it.

By Vamsi Alla · [Case study](https://vamsialla.com/projects/hotel-ai-discovery.html) · [MIT License](LICENSE) · [Security](SECURITY.md)
