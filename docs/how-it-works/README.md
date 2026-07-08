# Cartograph: How It Works

Generated review diagrams for `qwtm/cartograph` at commit `d6ca7e908e44`
(`2026-07-06`).

## What Cartograph Does

Cartograph is a local-first desktop spec-recovery engine. It ingests one or
more repositories that make up a running system, extracts evidence-backed facts
from code, infrastructure, config, and observed runtime data, stores them as a
provenance-tagged graph, and compiles official specification artifacts such as
flow dossiers, topology maps, ADRs, traceability tables, and gap/drift
registers.

Its core product rule is the escalation ladder:

- `T0 Deterministic`: static parsers, framework registries, IaC/resource graphs.
- `T1 Dynamic`: observed state, traces, logs, and test evidence.
- `T2 Semantic`: local embeddings and strong inferred matches.
- `T3 Agentic`: bounded LLM proposals with cited evidence.
- `Gap`: explicit unresolved nodes when no tier can prove a relationship.

The important integrity rule is that higher tiers do not overwrite confirmed
lower-tier facts. Inferred content stays visibly different from confirmed
content in graph data, UI, and exported artifacts.

## Generated Images

| Image | PNG | SVG |
|---|---|---|
| Product overview | [01-product-overview.png](01-product-overview.png) | [01-product-overview.svg](01-product-overview.svg) |
| Current architecture | [02-current-architecture.png](02-current-architecture.png) | [02-current-architecture.svg](02-current-architecture.svg) |
| Deterministic ingest pipeline | [03-deterministic-ingest-pipeline.png](03-deterministic-ingest-pipeline.png) | [03-deterministic-ingest-pipeline.svg](03-deterministic-ingest-pipeline.svg) |
| Flow tracing and gaps | [04-flow-tracing-and-gaps.png](04-flow-tracing-and-gaps.png) | [04-flow-tracing-and-gaps.svg](04-flow-tracing-and-gaps.svg) |

## Regenerate

```sh
python3 docs/how-it-works/generate_diagrams.py
for f in docs/how-it-works/*.svg; do
  rsvg-convert -w 3600 -h 2200 "$f" -o "${f%.svg}.png"
done
```

