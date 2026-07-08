#!/usr/bin/env python3
"""Generate Cartograph explanatory diagrams as SVG assets.

The drawings are intentionally plain SVG: no external packages, deterministic
output, and easy rerendering with rsvg-convert.
"""

from __future__ import annotations

import html
import math
import textwrap
from pathlib import Path


OUT = Path(__file__).resolve().parent

W = 1800
H = 1100

COLORS = {
    "bg": "#131313",
    "panel": "#201f1f",
    "panel_hi": "#2a2a2a",
    "panel_lo": "#1c1b1b",
    "text": "#e5e2e1",
    "muted": "#c1c6d5",
    "subtle": "#888888",
    "border": "#414753",
    "blue": "#abc7ff",
    "green": "#27c93f",
    "cyan": "#2d9cdb",
    "yellow": "#f2c94c",
    "red": "#eb5757",
    "orange": "#ffb688",
    "violet": "#d6bcff",
}


def esc(s: object) -> str:
    return html.escape(str(s), quote=True)


def line_wrap(text: str, width: int) -> list[str]:
    lines: list[str] = []
    for para in text.split("\n"):
        if not para:
            lines.append("")
            continue
        lines.extend(textwrap.wrap(para, width=width, break_long_words=False))
    return lines


class Svg:
    def __init__(self, title: str, subtitle: str):
        self.parts: list[str] = []
        self.title = title
        self.subtitle = subtitle
        self.parts.append(
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
            f'viewBox="0 0 {W} {H}" role="img" aria-labelledby="title desc">'
        )
        self.parts.append(f"<title id=\"title\">{esc(title)}</title>")
        self.parts.append(f"<desc id=\"desc\">{esc(subtitle)}</desc>")
        self.parts.append(
            """
<defs>
  <marker id="arrow-blue" markerWidth="10" markerHeight="10" refX="8" refY="5"
          orient="auto" markerUnits="strokeWidth">
    <path d="M2,2 L8,5 L2,8 Z" fill="#abc7ff"/>
  </marker>
  <marker id="arrow-muted" markerWidth="10" markerHeight="10" refX="8" refY="5"
          orient="auto" markerUnits="strokeWidth">
    <path d="M2,2 L8,5 L2,8 Z" fill="#8b919f"/>
  </marker>
  <marker id="arrow-green" markerWidth="10" markerHeight="10" refX="8" refY="5"
          orient="auto" markerUnits="strokeWidth">
    <path d="M2,2 L8,5 L2,8 Z" fill="#27c93f"/>
  </marker>
  <marker id="arrow-red" markerWidth="10" markerHeight="10" refX="8" refY="5"
          orient="auto" markerUnits="strokeWidth">
    <path d="M2,2 L8,5 L2,8 Z" fill="#eb5757"/>
  </marker>
  <filter id="soft-shadow" x="-20%" y="-20%" width="140%" height="140%">
    <feDropShadow dx="0" dy="10" stdDeviation="14" flood-color="#000000" flood-opacity="0.30"/>
  </filter>
  <linearGradient id="header-grad" x1="0" x2="1" y1="0" y2="0">
    <stop offset="0%" stop-color="#243246"/>
    <stop offset="55%" stop-color="#202b2d"/>
    <stop offset="100%" stop-color="#2d251f"/>
  </linearGradient>
  <style>
    .title { font: 700 34px -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; fill: #e5e2e1; }
    .subtitle { font: 400 17px -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; fill: #c1c6d5; }
    .section { font: 700 13px -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; fill: #888888; letter-spacing: 1.6px; }
    .card-title { font: 700 21px -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; fill: #e5e2e1; }
    .card-small-title { font: 700 17px -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; fill: #e5e2e1; }
    .body { font: 400 15px -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; fill: #c1c6d5; }
    .body-small { font: 400 13px -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; fill: #c1c6d5; }
    .mono { font: 500 13px "SFMono-Regular", Menlo, Consolas, monospace; fill: #c1c6d5; }
    .pill { font: 800 11px -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; letter-spacing: 1.1px; }
    .micro { font: 700 11px -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; fill: #888888; letter-spacing: 1.2px; }
    .label { font: 700 14px -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; fill: #e5e2e1; }
  </style>
</defs>
"""
        )
        self.parts.append(f'<rect width="{W}" height="{H}" fill="{COLORS["bg"]}"/>')
        self.parts.append(
            '<path d="M0 0 H1800 V1100 H0 Z" fill="none" stroke="#252525" stroke-width="2"/>'
        )
        self.parts.append(
            '<g opacity="0.18" stroke="#333333" stroke-width="1">'
            + "".join(f'<line x1="{x}" y1="0" x2="{x}" y2="{H}"/>' for x in range(0, W + 1, 80))
            + "".join(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}"/>' for y in range(0, H + 1, 80))
            + "</g>"
        )
        self.header(title, subtitle)

    def header(self, title: str, subtitle: str) -> None:
        self.parts.append(
            '<rect x="48" y="38" width="1704" height="96" rx="10" fill="url(#header-grad)" '
            'stroke="#414753" filter="url(#soft-shadow)"/>'
        )
        self.parts.append(f'<text x="78" y="88" class="title">{esc(title)}</text>')
        self.parts.append(f'<text x="78" y="116" class="subtitle">{esc(subtitle)}</text>')

    def text(
        self,
        x: float,
        y: float,
        text: str,
        cls: str = "body",
        width: int | None = None,
        line_h: int = 20,
        color: str | None = None,
        anchor: str = "start",
    ) -> float:
        style = f' fill="{color}"' if color else ""
        lines = line_wrap(text, width) if width else text.split("\n")
        self.parts.append(f'<text x="{x:.1f}" y="{y:.1f}" class="{cls}" text-anchor="{anchor}"{style}>')
        for i, line in enumerate(lines):
            dy = 0 if i == 0 else line_h
            self.parts.append(f'<tspan x="{x:.1f}" dy="{dy}">{esc(line)}</tspan>')
        self.parts.append("</text>")
        return y + max(0, len(lines) - 1) * line_h

    def rect(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        fill: str = COLORS["panel"],
        stroke: str = COLORS["border"],
        rx: int = 10,
        sw: int = 1,
        dash: str | None = None,
        opacity: float = 1.0,
    ) -> None:
        dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
        self.parts.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
            f'rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{dash_attr} opacity="{opacity}"/>'
        )

    def card(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        title: str,
        body: list[str] | str,
        accent: str = COLORS["blue"],
        title_cls: str = "card-small-title",
        icon: str | None = None,
        dash: str | None = None,
    ) -> None:
        self.rect(x, y, w, h, fill=COLORS["panel"], stroke="#3d4550", rx=10, dash=dash)
        self.parts.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="6" height="{h:.1f}" rx="3" fill="{accent}"/>'
        )
        if icon:
            self.parts.append(
                f'<circle cx="{x + 28:.1f}" cy="{y + 31:.1f}" r="14" fill="{accent}" opacity="0.22"/>'
            )
            self.text(x + 28, y + 36, icon, "label", anchor="middle", color=accent)
            tx = x + 52
        else:
            tx = x + 22
        self.text(tx, y + 34, title, title_cls)
        items = body if isinstance(body, list) else [body]
        yy = y + 63
        for item in items:
            yy = self.text(x + 22, yy, item, "body-small", width=max(20, int((w - 44) / 8.0)), line_h=17) + 20

    def pill(self, x: float, y: float, text: str, color: str, w: float | None = None) -> None:
        width = w or max(78, len(text) * 8 + 24)
        self.rect(x, y, width, 25, fill=f"{color}22", stroke=color, rx=4)
        self.text(x + width / 2, y + 17, text.upper(), "pill", color=color, anchor="middle")

    def connector_label(self, x: float, y: float, text: str) -> None:
        width = max(74, len(text) * 8.6 + 18)
        self.rect(x - width / 2, y - 15, width, 26, fill=COLORS["bg"], stroke="#333333", rx=4)
        self.text(x, y + 3, text, "micro", color=COLORS["muted"], anchor="middle")

    def arrow(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        color: str = COLORS["blue"],
        label: str | None = None,
        bend: float = 0.0,
        dashed: bool = False,
    ) -> None:
        marker = "arrow-blue"
        if color == COLORS["green"]:
            marker = "arrow-green"
        elif color == COLORS["red"]:
            marker = "arrow-red"
        elif color not in (COLORS["blue"], COLORS["green"], COLORS["red"]):
            marker = "arrow-muted"
        dash = ' stroke-dasharray="8 8"' if dashed else ""
        if bend:
            mx = (x1 + x2) / 2
            my = (y1 + y2) / 2 + bend
            d = f"M{x1:.1f},{y1:.1f} Q{mx:.1f},{my:.1f} {x2:.1f},{y2:.1f}"
            self.parts.append(
                f'<path d="{d}" fill="none" stroke="{color}" stroke-width="3" marker-end="url(#{marker})"{dash}/>'
            )
        else:
            self.parts.append(
                f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                f'stroke="{color}" stroke-width="3" marker-end="url(#{marker})"{dash}/>'
            )
        if label:
            lx = (x1 + x2) / 2
            ly = (y1 + y2) / 2 + bend / 2 - 8
            self.rect(lx - len(label) * 4.7 - 10, ly - 16, len(label) * 9.4 + 20, 25, fill=COLORS["bg"], stroke="#333333", rx=4)
            self.text(lx, ly + 2, label, "micro", color=COLORS["muted"], anchor="middle")

    def lane_label(self, x: float, y: float, text: str) -> None:
        self.text(x, y, text.upper(), "section")

    def save(self, name: str) -> None:
        self.parts.append("</svg>\n")
        (OUT / name).write_text("\n".join(self.parts), encoding="utf-8")


def overview() -> None:
    s = Svg(
        "Cartograph: How the Spec-Recovery Engine Works",
        "Lowest-proof tier wins: recover facts, keep provenance, compile an honest system specification.",
    )
    s.lane_label(80, 184, "Inputs")
    inputs = [
        ("GitHub repos", "1..N repositories; GitHub App/PAT/gh auth ladder; read-only shallow clone.", COLORS["blue"], "R"),
        ("Infra and cloud", "Terraform HCL, Pulumi shape, AWS capability registry, resolved topology evidence.", COLORS["orange"], "I"),
        ("Server and events", "TypeScript/Express, call graph, SDK event producer/consumer signatures.", COLORS["green"], "S"),
        ("Client and config", "React routes, fetch sites, env files, topology manifest channel identities.", COLORS["cyan"], "C"),
        ("Observed evidence", "Terraform state, Pulumi export, traces, tests, logs when available.", COLORS["violet"], "O"),
    ]
    y = 212
    for title, body, color, icon in inputs:
        s.card(70, y, 330, 104, title, body, color, icon=icon)
        y += 124

    s.lane_label(515, 184, "Escalation ladder")
    ladder = [
        ("T0 Deterministic", "Static parse, IaC graph, framework/event registries. Emits Confirmed facts.", COLORS["green"]),
        ("T1 Dynamic", "Observed state, traces, logs, and test evidence. Also Confirmed.", COLORS["green"]),
        ("T2 Semantic", "Local embeddings and name/contract matching. Emits InferredStrong.", COLORS["cyan"]),
        ("T3 Agentic", "Bounded LLM proposals with cited evidence. Emits InferredWeak only.", COLORS["yellow"]),
        ("Gap", "If no tier can prove a hop, emit an explicit unresolved node.", COLORS["red"]),
    ]
    y = 212
    for i, (title, body, color) in enumerate(ladder):
        s.card(475, y, 385, 94, title, body, color)
        if i < len(ladder) - 1:
            s.arrow(667, y + 97, 667, y + 120, COLORS["muted"])
        y += 117
    s.rect(490, 827, 340, 62, fill="#151515", stroke="#414753", rx=8)
    s.text(660, 852, "R-INT-1", "pill", color=COLORS["blue"], anchor="middle")
    s.text(660, 876, "T2/T3 never overwrite T0/T1 facts", "body-small", anchor="middle")

    s.arrow(410, 528, 468, 528, COLORS["blue"], "extract")
    s.arrow(868, 528, 928, 528, COLORS["blue"], "store")

    s.lane_label(980, 184, "Unified graph")
    s.rect(940, 215, 374, 300, fill="#1a1a1a", stroke="#414753", rx=12)
    s.text(970, 254, "Code layer", "card-title")
    for i, (label, color) in enumerate([
        ("Repo", COLORS["blue"]),
        ("File", COLORS["muted"]),
        ("Symbol", COLORS["green"]),
        ("Endpoint", COLORS["cyan"]),
        ("Resource", COLORS["orange"]),
        ("Channel", COLORS["violet"]),
        ("Gap", COLORS["red"]),
    ]):
        x = 975 + (i % 3) * 104
        yy = 285 + (i // 3) * 58
        s.rect(x, yy, 88, 34, fill=f"{color}18", stroke=color, rx=5)
        s.text(x + 44, yy + 22, label, "body-small", color=COLORS["text"], anchor="middle")
    s.text(970, 450, "Edges: IMPORTS, CALLS, HANDLES, FETCHES, PUBLISHES, SUBSCRIBES, REFERENCES, GRANTS", "body-small", width=41)

    s.rect(1340, 215, 374, 300, fill="#1a1a1a", stroke="#414753", rx=12)
    s.text(1370, 254, "Domain layer", "card-title")
    for i, (label, color) in enumerate([
        ("Capability", COLORS["blue"]),
        ("BusinessFlow", COLORS["green"]),
        ("BusinessRule", COLORS["orange"]),
        ("DomainEntity", COLORS["cyan"]),
        ("Actor", COLORS["violet"]),
        ("ADR", COLORS["yellow"]),
    ]):
        x = 1374 + (i % 2) * 160
        yy = 286 + (i // 2) * 62
        s.rect(x, yy, 135, 36, fill=f"{color}18", stroke=color, rx=5)
        s.text(x + 67.5, yy + 23, label, "body-small", color=COLORS["text"], anchor="middle")
    s.text(1370, 472, "Projected from evidence-backed code facts; inferred domain facts stay visibly tiered.", "body-small", width=38)

    s.lane_label(980, 580, "Outputs and surfaces")
    outputs = [
        ("Official spec artifacts", "US/AC, ADRs, flow dossiers, traceability matrix, topology map, data model, gap and drift registers.", COLORS["blue"], 940, 608, 374, 148),
        ("Atlas and Flow Inspector", "Graph canvas, layer filters, tier overlays, sequence views, explicit gaps, verified-only/best-effort toggles.", COLORS["green"], 1340, 608, 374, 148),
        ("Spec Workbench", "Accept, reject, and annotate inferred proposals. Curation decisions persist across re-ingest.", COLORS["yellow"], 940, 780, 374, 128),
        ("Evidence Panel", "Read-only source windows for file/span/commit. Navigation only; target code is never edited.", COLORS["cyan"], 1340, 780, 374, 128),
    ]
    for title, body, color, x, yy, ww, hh in outputs:
        s.card(x, yy, ww, hh, title, body, color)
    s.arrow(1130, 520, 1130, 603, COLORS["blue"])
    s.arrow(1530, 520, 1530, 603, COLORS["blue"])
    s.save("01-product-overview.svg")


def architecture() -> None:
    s = Svg(
        "Cartograph Current Architecture",
        "React/Tauri shell drives Rust extractors, SQLite graph/state stores, artifact exports, and source evidence.",
    )
    cols = [
        (70, 190, 340, "React UI"),
        (465, 190, 330, "Tauri command layer"),
        (850, 190, 520, "Rust analysis crates"),
        (1430, 190, 300, "Stores and artifacts"),
    ]
    for x, y, w, label in cols:
        s.lane_label(x, y, label)

    ui_cards = [
        ("IngestCard", "Add local path, GitHub repo, or cartograph.system.toml manifest.", COLORS["blue"]),
        ("GraphStats / Jobs", "Show node/edge counts and durable job status from the state spine.", COLORS["green"]),
        ("Endpoints / Topology / Flows", "Display recovered endpoints, Mermaid topology, and flow dossiers.", COLORS["cyan"]),
        ("EvidencePanel", "Fetch a bounded read-only source window for selected evidence.", COLORS["yellow"]),
    ]
    y = 220
    for t, b, c in ui_cards:
        s.card(70, y, 340, 100, t, b, c)
        y += 119

    cmd_cards = [
        ("ingest_path", "Analyze a local tree as local/<basename>@workdir.", COLORS["blue"]),
        ("add_repo", "Clone a GitHub repo read-only, then ingest with real owner/name@sha.", COLORS["green"]),
        ("add_system", "Load manifest, apply layer hints and known env/channel identities.", COLORS["cyan"]),
        ("export_topology / export_flows", "Compile graph facts into Mermaid and Markdown artifacts.", COLORS["orange"]),
        ("list_nodes / read_evidence", "Query graph nodes and resolve source spans safely under repo roots.", COLORS["yellow"]),
    ]
    y = 220
    for t, b, c in cmd_cards:
        s.card(465, y, 330, 88, t, b, c)
        y += 104

    crate_groups = [
        ("Integrity spine", ["core-prov: Tier, ConfidenceTier, EvidenceRef, content hash", "core-graph: SQLite/WAL GraphStore, nodes, edges, recursive CTE"], COLORS["blue"], 850, 220, 520, 150),
        ("Input and extraction", ["ingest: auth ladder, shallow clone, topology manifest", "adapters-lang-ts: TS/React/Express/tree-sitter facts", "iac: Terraform HCL resource graph + AWS capability registry"], COLORS["green"], 850, 390, 520, 170),
        ("Stitching and tracing", ["events: channel identity, fetch-to-endpoint resolution, Gap nodes", "flowtracer: Screen/Endpoint/Channel triggers, hop scoring", "spec: topology Mermaid and flow dossier Markdown"], COLORS["cyan"], 850, 580, 520, 170),
        ("Future/provider shells", ["dynamic, semantic, agents, llm are placeholder crates for later T1-T3 rungs."], COLORS["yellow"], 850, 770, 520, 92),
    ]
    for t, items, c, x, y, w, h in crate_groups:
        s.card(x, y, w, h, t, items, c)

    stores = [
        ("graph.db", "Disposable ingest artifact: nodes, edges, props, provenance.", COLORS["blue"]),
        ("state.db", "Durable job table with queued/running/done/failed status.", COLORS["green"]),
        ("Evidence files", "Original repo checkout paths; source reads are windowed and root-confined.", COLORS["yellow"]),
        ("Artifacts", "Mermaid topology, Markdown flow dossiers, traced flow JSON.", COLORS["cyan"]),
    ]
    y = 220
    for t, b, c in stores:
        s.card(1430, y, 300, 104, t, b, c)
        y += 124

    for yy in [270, 389, 508, 627]:
        s.arrow(412, yy, 462, yy, COLORS["blue"])
    for yy in [264, 368, 472, 576, 680]:
        s.arrow(798, yy, 846, yy, COLORS["blue"])
    s.arrow(1373, 295, 1427, 272, COLORS["green"])
    s.arrow(1373, 472, 1427, 396, COLORS["green"])
    s.arrow(1373, 658, 1427, 520, COLORS["green"])
    s.arrow(1373, 690, 1427, 644, COLORS["green"])
    s.rect(82, 935, 1648, 104, fill="#151515", stroke="#414753", rx=10)
    s.text(108, 968, "Current-state note", "card-small-title", color=COLORS["blue"])
    s.text(
        108,
        996,
        "The README still describes M0 as status, but the checked-out source contains working slices through T0 TypeScript/IaC extraction, event/fetch stitching, flow tracing, and artifact export.",
        "body-small",
        width=170,
    )
    s.save("02-current-architecture.svg")


def ingest_pipeline() -> None:
    s = Svg(
        "Deterministic Ingest Pipeline",
        "The current engine builds Confirmed T0 graph facts first; unresolved identities become explicit Gap nodes.",
    )
    s.lane_label(80, 186, "Repository intake")
    s.card(70, 220, 310, 124, "Input selector", ["local path", "GitHub repo URL", "cartograph.system.toml"], COLORS["blue"])
    s.card(70, 380, 310, 124, "Identity and auth", ["GitHub App/PAT/gh token ladder", "real owner/name + commit SHA", "no partial clone on auth failure"], COLORS["green"])
    s.card(70, 540, 310, 124, "Layer hints", ["infra / cloud", "server / events / client", "empty means run everything"], COLORS["cyan"])

    s.lane_label(485, 186, "T0 extractors")
    s.card(455, 220, 360, 148, "TypeScript adapter", ["tree-sitter parse", "File, Symbol, Endpoint, Screen facts", "IMPORTS, CALLS, HANDLES", "event sites and fetch sites"], COLORS["green"])
    s.card(455, 418, 360, 148, "Terraform/IaC adapter", ["hcl-edit parser", "Resource DAG from interpolation refs", "DEPENDS_ON and REFERENCES", "AWS capability registry edges"], COLORS["orange"])
    s.card(455, 616, 360, 132, "Provenance on every fact", ["tier: Deterministic", "confidence_tier: Confirmed", "file/span/commit/evidence hash"], COLORS["blue"])

    s.lane_label(915, 186, "Stitchers")
    s.card(890, 220, 380, 132, "ConfigIndex", [".env and .env.* scan", "manifest env overrides", "first definition wins deterministically"], COLORS["cyan"])
    s.card(890, 392, 380, 150, "Channel resolver", ["literal identity -> Channel", "env identity -> Channel via config", "computed/missing -> Gap", "PUBLISHES and SUBSCRIBES edges"], COLORS["violet"])
    s.card(890, 582, 380, 150, "Fetch resolver", ["literal/env URL -> route match", "method + path matches one endpoint", "computed/no/ambiguous match -> Gap", "FETCHES edges"], COLORS["green"])

    s.lane_label(1380, 186, "Graph and output")
    s.card(1380, 220, 330, 128, "Close over endpoints", ["placeholder nodes for unresolved graph endpoints", "foreign keys stay valid"], COLORS["yellow"])
    s.card(1380, 388, 330, 128, "SQLite GraphStore", ["Repo node", "upsert nodes and edges", "recursive reachability queries"], COLORS["blue"])
    s.card(1380, 556, 330, 128, "Spec compiler", ["resource/topology Mermaid", "flow dossier Markdown", "flow list JSON for UI"], COLORS["cyan"])
    s.card(1380, 724, 330, 128, "User-facing surfaces", ["Dashboard cards", "Atlas/Topology", "Flow Inspector", "Evidence Panel"], COLORS["green"])

    s.arrow(382, 282, 452, 282, COLORS["blue"], "path")
    s.arrow(382, 442, 452, 492, COLORS["blue"], "repos")
    s.arrow(382, 602, 452, 642, COLORS["blue"], "hints")
    s.arrow(818, 295, 887, 286, COLORS["green"], "sites")
    s.arrow(818, 492, 887, 468, COLORS["green"], "resources")
    s.arrow(818, 682, 887, 657, COLORS["green"], "prov")
    s.arrow(1274, 462, 1377, 284, COLORS["blue"], "facts")
    s.arrow(1274, 657, 1377, 452, COLORS["blue"], "facts")
    s.arrow(1545, 350, 1545, 385, COLORS["muted"])
    s.arrow(1545, 518, 1545, 553, COLORS["muted"])
    s.arrow(1545, 686, 1545, 721, COLORS["muted"])

    s.rect(430, 862, 840, 98, fill="#151515", stroke=COLORS["red"], rx=10, dash="10 8")
    s.text(456, 897, "Gap rule", "card-small-title", color=COLORS["red"])
    s.text(
        456,
        926,
        "When T0 cannot establish a channel or fetch target, Cartograph records the failed hop as a Gap with reason and attempted tiers. It does not invent a relationship.",
        "body-small",
        width=103,
    )
    s.save("03-deterministic-ingest-pipeline.svg")


def flow_trace() -> None:
    s = Svg(
        "Business-Flow Tracing and Confidence",
        "Flow tracing walks graph edges in a bounded, deterministic order and exposes every hop's tier, confidence, and evidence.",
    )
    y = 420
    nodes = [
        (90, "Screen", "route/action", COLORS["blue"]),
        (300, "Component", "React UI", COLORS["cyan"]),
        (520, "Endpoint", "GET/POST path", COLORS["green"]),
        (740, "Symbol", "handler", COLORS["orange"]),
        (955, "Symbol", "call chain", COLORS["orange"]),
        (1170, "Channel", "queue/topic/event", COLORS["violet"]),
        (1395, "Symbol", "consumer", COLORS["orange"]),
        (1600, "Terminal", "write/external", COLORS["green"]),
    ]
    for x, title, subtitle, color in nodes:
        s.rect(x, y, 155, 96, fill="#1a1a1a", stroke=color, rx=10)
        s.text(x + 77.5, y + 38, title, "card-small-title", anchor="middle")
        s.text(x + 77.5, y + 66, subtitle, "body-small", color=COLORS["muted"], anchor="middle")
        s.pill(x + 36, y + 110, "Confirmed", COLORS["green"], w=88)
    edge_labels = ["RENDERS", "FETCHES", "HANDLES", "CALLS*", "PUBLISHES", "SUBSCRIBES", "CALLS/WRITES"]
    for i in range(len(nodes) - 1):
        x1 = nodes[i][0] + 158
        x2 = nodes[i + 1][0] - 5
        s.arrow(x1, y + 48, x2, y + 48, COLORS["green"])
        s.connector_label((x1 + x2) / 2, y + 24, edge_labels[i])

    s.lane_label(90, 190, "Trigger discovery")
    s.card(90, 220, 360, 120, "Start points", ["Screen nodes first", "endpoints not reached by a screen", "orphan channels with consumers"], COLORS["blue"])
    s.lane_label(520, 190, "Hop resolution")
    s.card(520, 220, 370, 120, "Walkable labels", ["RENDERS, FETCHES, HANDLES, CALLS", "PUBLISHES, SUBSCRIBES", "SUBSCRIBES is walked channel -> consumer"], COLORS["green"])
    s.lane_label(960, 190, "Scoring")
    s.card(960, 220, 370, 140, "Mean hop weight", "Confirmed = 1.0\nInferredStrong = 0.6\nInferredWeak = 0.3\nGap = 0.0", COLORS["yellow"])
    s.lane_label(1400, 190, "Status")
    s.card(1400, 220, 300, 140, "Flow status", "Verified: all Confirmed\nInferred: no Gap, some inferred\nPartial: any Gap or depth limit", COLORS["cyan"])

    s.rect(690, 690, 430, 150, fill="#171717", stroke=COLORS["red"], rx=12, dash="10 8")
    s.text(718, 730, "Unresolved hop", "card-title", color=COLORS["red"])
    s.text(
        718,
        760,
        "If a channel, fetch, or continuation cannot be proven, the branch is truncated at a Gap node. The flow is still exported, but it is marked Partial and the reason is shown.",
        "body-small",
        width=49,
    )
    s.parts.append(
        f'<polygon points="1170,725 1218,765 1170,805 1122,765" fill="#2a1616" stroke="{COLORS["red"]}" stroke-width="2"/>'
    )
    s.text(1170, 770, "Gap", "card-small-title", color=COLORS["red"], anchor="middle")
    s.arrow(995, 516, 1144, 741, COLORS["red"], "computed identity", bend=45, dashed=True)
    s.arrow(1218, 765, 1360, 765, COLORS["red"], dashed=True)
    s.rect(1270, 734, 228, 27, fill=COLORS["bg"], stroke="#333333", rx=4)
    s.text(1384, 752, "no guess beyond gap", "micro", color=COLORS["muted"], anchor="middle")

    s.rect(94, 900, 1600, 92, fill="#151515", stroke="#414753", rx=10)
    s.text(124, 935, "Artifact result", "card-small-title", color=COLORS["blue"])
    s.text(
        124,
        965,
        "The spec compiler renders each traced flow as Markdown plus a Mermaid sequence diagram and provenance table, so readers can see the path, tier, confidence, evidence span, and score together.",
        "body-small",
        width=160,
    )
    s.save("04-flow-tracing-and-gaps.svg")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    overview()
    architecture()
    ingest_pipeline()
    flow_trace()


if __name__ == "__main__":
    main()
