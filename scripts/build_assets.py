#!/usr/bin/env python3
"""Generate custom Obsidian-Emerald SVG assets for PhucTruong11's GitHub Profile.

Usage:
    python3 scripts/build_assets.py

Icons come from scripts/icons.json (simple-icons paths, CC0).
Tools without a matching icon render a crisp coloured monogram tile instead.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ICONS = json.loads((Path(__file__).parent / "icons.json").read_text(encoding="utf-8"))

# ----------------------------------------------------------------------------
# Design Tokens — Obsidian Emerald & Amber Blueprint (PhucTruong11 signature)
# ----------------------------------------------------------------------------
BG = "#0B0F14"
SURFACE = "#11161D"
SURFACE_2 = "#161D26"
BORDER = "#24303E"
GRID = "#1A232E"
TEXT = "#F1F5F9"
TEXT_2 = "#CBD5E1"
MUTED = "#7B8A9C"
DIM = "#384657"

TEAL = "#2DD4BF"
EMERALD = "#34D399"
SKY = "#38BDF8"
AMBER = "#F59E0B"
BRONZE = "#FB923C"
SILVER = "#94A3B8"
VIOLET = "#A78BFA"
ROSE = "#FB7185"

SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, Inter, Helvetica, Arial, sans-serif"
MONO = "'JetBrains Mono', 'Cascadia Code', 'SF Mono', Menlo, Consolas, monospace"

W = 900
GITHUB_USER = "PhucTruong11"

# ----------------------------------------------------------------------------
# Profile Data — 100% authentic Phuc Truong information
# ----------------------------------------------------------------------------
ABOUT_YAML = [
    ("comment", "# profile.yml — Phuc Truong · Learning & Building Data Systems"),
    ("key", "profile:", 0),
    ("kv", "name", '"Phuc Truong"', 1),
    ("kv", "role", '"Student | Aspiring Data Engineer"', 1),
    ("key", "currently_learning:", 1),
    ("item", '"Python for Data Engineering (ETL & ELT scripting, API integration)"', 2),
    ("item", '"SQL & PostgreSQL (Query optimization, Architecture internals)"', 2),
    ("item", '"Docker (Containerization)"', 2),
    ("item", '"Git & GitHub (Version control, Collaboration)"', 2),
    ("key", "goals:", 1),
    ("kv", "short_term", '"Master SQL + Python fundamentals for DE"', 2),
    ("kv", "long_term", '"Build production-grade Data Pipelines (Airflow, dbt, Cloud)"', 2),
    ("kv", "currently_reading", '"Fundamentals of Data Engineering — Joe Reis"', 1),
    ("kv", "fun_fact", '"I document everything I learn — check out my DE-Journey repo!"', 1),
]

LEARNING_TRACK = [
    ("01", "Foundations", "ACTIVE", TEAL, [
        "Python ETL / ELT scripting",
        "REST API & JSON / Parquet I/O",
        "SQL & PostgreSQL internals",
        "Query plans & indexing",
    ]),
    ("02", "Engineering & Ops", "ACTIVE", SKY, [
        "Docker containerization",
        "Git branching & PR workflows",
        "Linux CLI & automation",
        "Idempotency & recovery",
    ]),
    ("03", "Modern ELT", "BUILDING", AMBER, [
        "dbt Medallion (Bronze/Silver/Gold)",
        "Dimensional modeling (Fact/Dim)",
        "Airflow & Dagster orchestration",
        "Data quality & freshness tests",
    ]),
    ("04", "Scale & Cloud", "NEXT", VIOLET, [
        "Apache Spark / PySpark",
        "Lakehouse (Iceberg / Delta)",
        "Cloud DWH (BigQuery / Snowflake)",
        "CI/CD for data pipelines",
    ]),
]

# Featured repositories: (repo, category, description, tech chips, fallback stars, fallback forks)
PROJECTS = [
    (
        "DE-Journey",
        "knowledge",
        "Structured Data Engineering architecture notes & interactive local atlas: Python, SQL, dbt, Airflow, Spark.",
        [("Python", "python", None, None), ("SQL", None, "SQL", SKY), ("dbt", "dbt", None, None)],
        0,
        0,
    ),
    (
        "laplaptech_pipeline",
        "elt pipeline",
        "End-to-end analytics pipeline: ClickHouse -> Python -> PostgreSQL -> dbt -> Streamlit on Airflow + Docker.",
        [("Airflow", "apacheairflow", None, None), ("dbt", "dbt", None, None), ("PostgreSQL", "postgresql", None, None)],
        0,
        0,
    ),
    (
        "E_commerce_pipeline",
        "analytics",
        "Commercial analytics with dbt: business questions -> grain & metrics -> Bronze/Silver/Gold models & tests.",
        [("dbt", "dbt", None, None), ("SQL", None, "SQL", SKY), ("Docker", "docker", None, None)],
        0,
        0,
    ),
    (
        "VN_commerce_pipeline",
        "medallion",
        "Batch e-commerce observations pipeline (TikTok & Shopee) using Dagster, dbt, DuckDB & Streamlit.",
        [("DuckDB", "duckdb", None, None), ("dbt", "dbt", None, None), ("Python", "python", None, None)],
        0,
        0,
    ),
    (
        "crypto-quantamental-pipeline",
        "lakehouse",
        "Crypto & DeFi quantamental pipeline combining Binance orderflow, OKX candles & DefiLlama protocol metrics.",
        [("Python", "python", None, None), ("ClickHouse", "clickhouse", None, None), ("Docker", "docker", None, None)],
        0,
        0,
    ),
    (
        "FPT_Stock_Forecasting",
        "forecasting",
        "End-to-end time-series data pipeline and forecasting workflow for Vietnamese equity market analysis.",
        [("Python", "python", None, None), ("SQL", None, "SQL", SKY), ("Jupyter", "jupyter", None, None)],
        0,
        0,
    ),
]

CAT_COLORS = {
    "knowledge": TEAL,
    "elt pipeline": SKY,
    "analytics": AMBER,
    "medallion": EMERALD,
    "lakehouse": VIOLET,
    "forecasting": BRONZE,
}

CORE_STACK = [
    ("Python", "python", None, None),
    ("SQL", None, "SQL", SKY),
    ("PostgreSQL", "postgresql", None, None),
    ("Docker", "docker", None, None),
    ("Git", "git", None, None),
    ("GitHub", "github", None, None),
]

PIPELINE_STAGES = [
    ("Ingest", TEAL, [
        ("Python", "python", None, None),
        ("REST API", None, "API", TEAL),
        ("ClickHouse", "clickhouse", None, None),
    ]),
    ("Store", BRONZE, [
        ("PostgreSQL", "postgresql", None, None),
        ("DuckDB", "duckdb", None, None),
        ("Parquet", None, "PQ", BRONZE),
    ]),
    ("Transform", SKY, [
        ("SQL", None, "SQL", SKY),
        ("dbt", "dbt", None, None),
        ("Jinja", "jinja", None, None),
    ]),
    ("Orchestrate", AMBER, [
        ("Airflow", "apacheairflow", None, None),
        ("Dagster", None, "DG", AMBER),
        ("GH Actions", "githubactions", None, None),
    ]),
    ("Explore Next", VIOLET, [
        ("Spark", "apachespark", None, None),
        ("Iceberg", None, "IC", VIOLET),
        ("Cloud DWH", "googlebigquery", None, None),
    ]),
]

FALLBACK_COMMITS = [
    ("DE-Journey", "docs(local-app): sync README and DESIGN with streamlined scope", "recent"),
    ("laplaptech_pipeline", "docs: use classic look for Mermaid diagrams", "recent"),
    ("E_commerce_pipeline", "docs: use classic look for Mermaid diagrams", "recent"),
    ("VN_commerce_pipeline", "docs: use classic look for Mermaid diagrams", "recent"),
    ("crypto-quantamental-pipeline", "docs: use classic look for Mermaid diagrams", "recent"),
    ("FPT_Stock_Forecasting", "docs: use classic look for Mermaid diagrams", "recent"),
]

# ----------------------------------------------------------------------------
# SVG Primitives
# ----------------------------------------------------------------------------
def text_w(s: str, size: float, mono: bool = False, bold: bool = False) -> float:
    if mono:
        return len(s) * size * 0.61
    w = 0.0
    for ch in s:
        if ch in "il.,:;'|!":
            w += 0.28
        elif ch in "fjrtI ":
            w += 0.36
        elif ch in "mwMW":
            w += 0.86
        elif ch.isupper() or ch.isdigit():
            w += 0.64
        else:
            w += 0.54
    return w * size * (1.06 if bold else 1.0)


def truncate(s: str, max_px: float, size: float, mono: bool = False) -> str:
    if text_w(s, size, mono=mono) <= max_px:
        return s
    while len(s) > 4 and text_w(s + "...", size, mono=mono) > max_px:
        s = s[:-1]
    return s.rstrip() + "..."


def svg(width: int, height: int, body: str, title: str, style: str = "") -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" fill="none" role="img" aria-label="{escape(title)}">\n'
        f"<title>{escape(title)}</title>\n"
        f"<style>{style}</style>\n{body}\n</svg>\n"
    )


def card_bg(width: int, height: int, uid: str, glow: bool = True) -> str:
    out = f"""
<defs>
  <pattern id="grid-{uid}" width="28" height="28" patternUnits="userSpaceOnUse">
    <path d="M 28 0 L 0 0 0 28" fill="none" stroke="{GRID}" stroke-width="0.7" opacity="0.75"/>
  </pattern>
  <radialGradient id="g1-{uid}" cx="0.88" cy="0.08" r="0.58">
    <stop offset="0" stop-color="{TEAL}" stop-opacity="0.14"/>
    <stop offset="1" stop-color="{TEAL}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="g2-{uid}" cx="0.06" cy="0.96" r="0.55">
    <stop offset="0" stop-color="{AMBER}" stop-opacity="0.09"/>
    <stop offset="1" stop-color="{AMBER}" stop-opacity="0"/>
  </radialGradient>
  <clipPath id="clip-{uid}"><rect width="{width}" height="{height}" rx="16"/></clipPath>
</defs>
<g clip-path="url(#clip-{uid})">
  <rect width="{width}" height="{height}" fill="{BG}"/>
  <rect width="{width}" height="{height}" fill="url(#grid-{uid})"/>"""
    if glow:
        out += f"""
  <rect width="{width}" height="{height}" fill="url(#g1-{uid})"/>
  <rect width="{width}" height="{height}" fill="url(#g2-{uid})"/>"""
    out += f"""
</g>
<rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="15.5" stroke="{BORDER}"/>"""
    return out


def window_chrome(width: int, label: str, right: str = "") -> str:
    out = f"""
<g>
  <circle cx="24" cy="22" r="5" fill="#FF5F57" opacity="0.9"/>
  <circle cx="41" cy="22" r="5" fill="#FEBC2E" opacity="0.9"/>
  <circle cx="58" cy="22" r="5" fill="#28C840" opacity="0.9"/>
  <text x="{width / 2}" y="26" text-anchor="middle" font-family="{MONO}" font-size="11.5" fill="{MUTED}">{escape(label)}</text>"""
    if right:
        out += f"""
  <text x="{width - 24}" y="26" text-anchor="end" font-family="{MONO}" font-size="11" fill="{TEAL}">{escape(right)}</text>"""
    out += f"""
  <line x1="0" y1="43" x2="{width}" y2="43" stroke="{BORDER}"/>
</g>"""
    return out


def icon(slug: str | None, mono: str | None, mono_color: str | None, x: float, y: float, size: float = 14) -> str:
    if slug and slug in ICONS:
        info = ICONS[slug]
        color = info["hex"]
        if color.upper() in ("#000000", "#181717", "#232F3E", "#382923", "#172B4D"):
            color = TEXT
        s = size / 24
        return f'<path transform="translate({x:.1f} {y:.1f}) scale({s:.4f})" d="{info["path"]}" fill="{color}"/>'
    label = mono or "?"
    fs = size * (0.60 if len(label) <= 1 else 0.48 if len(label) == 2 else 0.39)
    return (
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}" rx="3.5" fill="{mono_color or TEAL}"/>'
        f'<text x="{x + size / 2:.1f}" y="{y + size / 2 + fs * 0.36:.1f}" text-anchor="middle" '
        f'font-family="{SANS}" font-weight="800" font-size="{fs:.1f}" fill="{BG}">{escape(label)}</text>'
    )


CHIP_H = 25


def chip_width(label: str) -> float:
    return 30 + text_w(label, 11.5) + 12


def chip(label: str, slug, mono, mono_color, x: float, y: float, width: float | None = None, delay: float = 0, accent: str | None = None) -> str:
    w = width or chip_width(label)
    stroke = accent or BORDER
    stroke_op = ' stroke-opacity="0.55"' if accent else ""
    return (
        f'<g class="chip" style="animation-delay:{delay:.2f}s">'
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{CHIP_H}" rx="7" fill="{SURFACE_2}" stroke="{stroke}"{stroke_op}/>'
        + icon(slug, mono, mono_color, x + 8, y + 5.5)
        + f'<text x="{x + 30:.1f}" y="{y + 16.5:.1f}" font-family="{SANS}" font-size="11.5" fill="{TEXT_2}">{escape(label)}</text>'
        "</g>"
    )


def write(name: str, content: str) -> None:
    (ASSETS / name).parent.mkdir(parents=True, exist_ok=True)
    (ASSETS / name).write_text(content, encoding="utf-8")
    print(f"  wrote assets/{name}  ({len(content.encode()) / 1024:.1f} KB)")


def wrap(text: str, size: float, max_w: float) -> list[str]:
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if cur and text_w(trial, size) > max_w:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    return lines + [cur] if cur else lines


def kfmt(n: int) -> str:
    return f"{n / 1000:.1f}k".replace(".0k", "k") if n >= 1000 else str(n)


# ----------------------------------------------------------------------------
# 0. Hero Banner — Obsidian Blueprint + Animated Medallion Pipeline
# ----------------------------------------------------------------------------
def build_hero() -> None:
    H = 338
    lines = [
        ("Student | Aspiring Data Engineer", TEAL),
        ("Python · SQL · PostgreSQL · Docker", SKY),
        ("Building Data Pipelines from scratch", AMBER),
        ("One query at a time", EMERALD),
    ]
    cycle = 3.8
    total = cycle * len(lines)
    fs = 16.5
    type_y = 204
    type_x = 46 + text_w("$ ", fs, mono=True)

    typing = []
    for i, (txt, col) in enumerate(lines):
        tw = text_w(txt, fs, mono=True) + 2
        assert type_x + tw < 498, f"typing line too wide: {txt!r}"
        t0 = i * cycle / total
        t_typed = (i * cycle + 1.35) / total
        t_hold = (i * cycle + 3.05) / total
        t_gone = (i * cycle + 3.45) / total
        kt = sorted(set(round(k, 4) for k in [0, t0, t_typed, t_hold, t_gone, 1]))

        def vals(a: float) -> str:
            m = {0: 0, round(t0, 4): 0, round(t_typed, 4): a, round(t_hold, 4): a, round(t_gone, 4): 0, 1: 0}
            return ";".join(f"{m[k]:.1f}" for k in kt)

        vis_kt = sorted(set([0, round(t0, 4), round(t_gone, 4), 1]))
        vis_m = {0: 1 if i == 0 else 0, round(t0, 4): 1, round(t_gone, 4): 0, 1: 0}
        kts = ";".join(f"{k:g}" for k in kt)
        typing.append(f"""
  <clipPath id="type-{i}"><rect x="{type_x:.1f}" y="{type_y - 19}" width="0" height="27">
    <animate attributeName="width" dur="{total:.1f}s" repeatCount="indefinite" keyTimes="{kts}" values="{vals(tw)}"/>
  </rect></clipPath>
  <text clip-path="url(#type-{i})" x="{type_x:.1f}" y="{type_y}" font-family="{MONO}" font-size="{fs}" font-weight="600" fill="{col}">{escape(txt)}</text>
  <rect y="{type_y - 15}" width="8.5" height="19" fill="{col}" class="blink" opacity="0">
    <animate attributeName="x" dur="{total:.1f}s" repeatCount="indefinite" keyTimes="{kts}" values="{';'.join(f'{type_x + float(v) + 2:.1f}' for v in vals(tw).split(';'))}"/>
    <animate attributeName="opacity" dur="{total:.1f}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{';'.join(f'{k:g}' for k in vis_kt)}" values="{';'.join(str(vis_m[k]) for k in vis_kt)}"/>
  </rect>""")

    # Right side: Medallion Data Pipeline Blueprint (Bronze -> Silver -> Gold)
    nodes = {
        "api_csv": (534, 112, 92, BRONZE, "API / CSV"),
        "clickhouse": (534, 172, 92, BRONZE, "ClickHouse"),
        "raw_pg": (534, 232, 92, BRONZE, "Raw Store"),
        "bronze_stg": (654, 140, 92, SILVER, "Silver Clean"),
        "dbt_tests": (654, 204, 92, SILVER, "dbt Tests"),
        "gold_marts": (774, 172, 96, AMBER, "Gold Marts"),
    }
    edges = [
        ("api_csv", "bronze_stg", TEAL),
        ("clickhouse", "bronze_stg", TEAL),
        ("raw_pg", "dbt_tests", SKY),
        ("clickhouse", "dbt_tests", SKY),
        ("bronze_stg", "gold_marts", AMBER),
        ("dbt_tests", "gold_marts", AMBER),
    ]
    dag = []
    for label, x, col in (("BRONZE", 534, BRONZE), ("SILVER", 654, SILVER), ("GOLD", 774, AMBER)):
        dag.append(f'<text x="{x}" y="82" font-family="{MONO}" font-size="9.5" font-weight="700" letter-spacing="1.6" fill="{col}">{label}</text>')

    for i, (a, b, col) in enumerate(edges):
        ax, ay, aw, _, _ = nodes[a]
        bx, by, _, _, _ = nodes[b]
        x1, y1 = ax + aw, ay
        x2, y2 = bx, by
        mx = (x1 + x2) / 2
        d = f"M{x1},{y1} C{mx},{y1} {mx},{y2} {x2},{y2}"
        dag.append(f'<path id="pe{i}" d="{d}" stroke="{DIM}" stroke-width="1.4"/>')
        dag.append(f'<path d="{d}" stroke="{col}" stroke-width="1.5" class="flow" style="animation-delay:{i * 0.4:.2f}s" opacity="0.65"/>')
        dag.append(
            f'<circle r="2.7" fill="{col}"><animateMotion dur="2.6s" begin="{i * 0.35:.2f}s" repeatCount="indefinite">'
            f'<mpath href="#pe{i}"/></animateMotion></circle>'
        )

    for _, (x, y, w, col, label) in nodes.items():
        dag.append(
            f'<rect x="{x}" y="{y - 14}" width="{w}" height="28" rx="8" fill="{SURFACE_2}" stroke="{col}" stroke-opacity="0.55"/>'
            f'<circle cx="{x + 11}" cy="{y}" r="3" fill="{col}"/>'
            f'<text x="{x + 20}" y="{y + 4}" font-family="{MONO}" font-size="10.2" fill="{TEXT}">{escape(label)}</text>'
        )

    dag.append(
        f'<rect x="534" y="266" width="336" height="32" rx="8" fill="{SURFACE}" stroke="{BORDER}"/>'
        f'<circle cx="550" cy="282" r="3.5" fill="{TEAL}" class="pulse"/>'
        f'<text x="562" y="286" font-family="{MONO}" font-size="10.5" fill="{TEXT_2}">medallion</text>'
        f'<text x="634" y="286" font-family="{MONO}" font-size="10.5" fill="{TEAL}">ELT</text>'
        f'<text x="662" y="286" font-family="{MONO}" font-size="10.5" fill="{MUTED}">· documented in DE-Journey</text>'
    )

    # Bottom status pills (left)
    cx, cy = 46, 278
    status_txt = "Learning & Building"
    w0 = text_w(status_txt, 11, mono=True) + 32
    pills = [
        f'<rect x="{cx}" y="{cy}" width="{w0:.0f}" height="26" rx="13" fill="{TEAL}" fill-opacity="0.12" stroke="{TEAL}" stroke-opacity="0.5"/>'
        f'<circle cx="{cx + 14}" cy="{cy + 13}" r="3.5" fill="{TEAL}" class="pulse"/>'
        f'<text x="{cx + 24}" y="{cy + 17}" font-family="{MONO}" font-size="11" fill="{TEAL}">{escape(status_txt)}</text>'
    ]
    cx += w0 + 8
    for txt, col in [("SQL + Python", SKY), ("Airflow + dbt", AMBER), ("Docker", EMERALD)]:
        pw = text_w(txt, 11, mono=True) + 20
        pills.append(
            f'<rect x="{cx:.0f}" y="{cy}" width="{pw:.0f}" height="26" rx="13" fill="{SURFACE_2}" stroke="{BORDER}"/>'
            f'<text x="{cx + 10:.0f}" y="{cy + 17}" font-family="{MONO}" font-size="11" fill="{col}">{txt}</text>'
        )
        cx += pw + 8

    style = """
.blink{animation:blink 1s steps(1) infinite}
@keyframes blink{50%{fill-opacity:0}}
.pulse{animation:pulse 2.2s ease-in-out infinite;transform-box:fill-box;transform-origin:center}
@keyframes pulse{0%,100%{opacity:1;transform:scale(1)}50%{opacity:.35;transform:scale(1.5)}}
.flow{stroke-dasharray:8 210;animation:flow 2.8s linear infinite}
@keyframes flow{from{stroke-dashoffset:218}to{stroke-dashoffset:0}}
.fade{opacity:0;animation:fade .7s ease-out forwards}
@keyframes fade{to{opacity:1}}
"""
    body = card_bg(W, H, "hero") + window_chrome(W, "phuctruong11@de-journey: ~/pipelines", "main ●")
    body += f"""
<defs>
  <linearGradient id="name-grad" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#FFFFFF"/>
    <stop offset="0.55" stop-color="#A7F3D0"/>
    <stop offset="1" stop-color="{TEAL}"/>
  </linearGradient>
</defs>
<g class="fade">
  <text x="46" y="88" font-family="{MONO}" font-size="13.5"><tspan fill="{TEAL}">❯</tspan><tspan fill="{MUTED}" dx="8">whoami --role=data-engineer</tspan></text>
  <text x="44" y="150" font-family="{SANS}" font-weight="800" font-size="54" letter-spacing="-1.4" fill="url(#name-grad)">Phuc Truong</text>
  <text x="46" y="{type_y}" font-family="{MONO}" font-size="{fs}" font-weight="600" fill="{MUTED}">$</text>
  {''.join(typing)}
  <text x="46" y="240" font-family="{SANS}" font-size="13.8" fill="{SILVER}">Documenting everything I learn — building real ETL/ELT pipelines</text>
  <text x="46" y="260" font-family="{SANS}" font-size="13.8" fill="{SILVER}">from business questions &amp; contracts to clean, tested data marts.</text>
  {''.join(pills)}
</g>
<line x1="510" y1="64" x2="510" y2="308" stroke="{BORDER}" stroke-dasharray="3 5"/>
<g class="fade" style="animation-delay:.25s">{''.join(dag)}</g>
"""
    write("hero.svg", svg(W, H, body, "Phuc Truong — Student | Aspiring Data Engineer", style))


# ----------------------------------------------------------------------------
# 1. Section Headers — Blueprint Step Badges
# ----------------------------------------------------------------------------
SECTIONS = [
    ("01", "About Me", "cat profile.yml", TEAL),
    ("02", "Learning Roadmap", "de-journey --track", SKY),
    ("03", "Featured Projects", "gh repo list --de", AMBER),
    ("04", "Tech Stack", "tree ./data-stack", EMERALD),
    ("05", "Activity & Commit Bot", "git log --all --stat", TEAL),
    ("06", "About Endpoint", "GET /api/v1/about-me", VIOLET),
]


def build_headers() -> None:
    H = 60
    for num, title, cmd, col in SECTIONS:
        uid = f"h{num}"
        tx = 72
        title_w = text_w(title, 21, bold=True)
        cmd_x = tx + title_w + 16
        cmd_txt = f"❯ {cmd}"
        line_x = cmd_x + text_w(cmd_txt, 11.5, mono=True) + 18
        line_end = W - 14
        style = f"""
.pkt{{animation:run 3.8s cubic-bezier(.45,0,.55,1) infinite}}
@keyframes run{{0%{{transform:translateX(0);opacity:0}}12%{{opacity:1}}88%{{opacity:1}}100%{{transform:translateX({max(10, line_end - line_x - 4):.0f}px);opacity:0}}}}
"""
        body = f"""
<defs>
  <linearGradient id="ln-{uid}" gradientUnits="userSpaceOnUse" x1="{line_x:.0f}" y1="0" x2="{line_end}" y2="0">
    <stop offset="0" stop-color="{col}" stop-opacity="0.85"/>
    <stop offset="1" stop-color="{col}" stop-opacity="0"/>
  </linearGradient>
</defs>
<polygon points="10,16 52,16 60,30 52,44 10,44 10,16" fill="{col}" fill-opacity="0.12" stroke="{col}" stroke-opacity="0.55"/>
<text x="32" y="35" text-anchor="middle" font-family="{MONO}" font-weight="700" font-size="13.5" fill="{col}">{num}</text>
<text x="{tx}" y="37" font-family="{SANS}" font-weight="700" font-size="21" letter-spacing="-0.3" fill="{TEXT}">{escape(title)}</text>
<text x="{cmd_x:.0f}" y="36" font-family="{MONO}" font-size="11.5" fill="{MUTED}">{escape(cmd_txt)}</text>
<line x1="{line_x:.0f}" y1="30" x2="{line_end}" y2="30" stroke="url(#ln-{uid})" stroke-width="1.5"/>
<rect class="pkt" x="{line_x:.0f}" y="27.5" width="10" height="5" rx="2.5" fill="{col}"/>
"""
        write(f"header_{num}.svg", svg(W, H, body, f"{num} · {title}", style))


# ----------------------------------------------------------------------------
# 2. About Card — Highlighted YAML Editor
# ----------------------------------------------------------------------------
def build_about() -> None:
    LH = 22
    top = 74
    H = top + LH * len(ABOUT_YAML) + 46
    gutter = 54
    fs = 12.6
    cw = fs * 0.61
    rows = []
    minimap = []
    for i, entry in enumerate(ABOUT_YAML):
        y = top + i * LH
        kind = entry[0]
        if kind == "comment":
            indent, parts = 0, [(entry[1], MUTED)]
        elif kind == "key":
            indent = entry[2]
            parts = [(entry[1][:-1], TEAL if indent == 0 else SKY), (":", MUTED)]
        elif kind == "kv":
            indent = entry[3]
            val = entry[2]
            parts = [(entry[1], SKY), (": ", MUTED), (val, EMERALD)]
        else:
            indent = entry[2]
            parts = [("- ", AMBER), (entry[1], TEXT_2)]
        tspans = "".join(f'<tspan fill="{c}">{escape(t)}</tspan>' for t, c in parts)
        x = gutter + 18 + indent * 2 * cw
        rows.append(
            f'<g class="ln" style="animation-delay:{0.12 + i * 0.05:.2f}s">'
            f'<text x="{gutter - 8}" y="{y}" text-anchor="end" font-family="{MONO}" font-size="{fs}" fill="{DIM}">{i + 1}</text>'
            f'<text x="{x:.1f}" y="{y}" font-family="{MONO}" font-size="{fs}" xml:space="preserve">{tspans}</text></g>'
        )
        length = sum(len(t) for t, _ in parts)
        mx = W - 92 + indent * 3
        minimap.append(
            f'<rect x="{mx}" y="{top - 12 + i * 4.5:.1f}" width="{min(length * 0.72, 70):.1f}" height="2.4" rx="1" fill="{parts[-1][1]}" opacity="0.45"/>'
        )

    last_y = top + (len(ABOUT_YAML) - 1) * LH
    style = """
.ln{opacity:0;animation:ln .45s ease-out forwards}
@keyframes ln{from{opacity:0;transform:translateX(-5px)}to{opacity:1;transform:none}}
.blink{animation:blink 1s steps(1) infinite}
@keyframes blink{50%{opacity:0}}
"""
    body = card_bg(W, H, "about")
    body += f"""
<rect x="0.5" y="0.5" width="{W - 1}" height="43" rx="15.5" fill="{SURFACE}"/>
<rect x="0.5" y="28" width="{W - 1}" height="15" fill="{SURFACE}"/>
{window_chrome(W, "", "YAML · UTF-8")}
<g font-family="{MONO}" font-size="11.5">
  <rect x="84" y="8" width="126" height="36" fill="{BG}"/>
  <rect x="84" y="8" width="126" height="2" fill="{TEAL}"/>
  <text x="104" y="30" fill="{TEXT}">profile.yml</text>
  <text x="230" y="30" fill="{MUTED}">DE-Journey/</text>
  <text x="330" y="30" fill="{MUTED}">README.md</text>
</g>
<rect x="0" y="44" width="{gutter + 4}" height="{H - 44 - 26}" fill="{SURFACE}" opacity="0.5"/>
{''.join(rows)}
<rect x="{gutter + 18}" y="{last_y + LH - 14}" width="8" height="15" fill="{TEAL}" class="blink"/>
<g opacity="0.9">{''.join(minimap)}</g>
<line x1="0" y1="{H - 26}" x2="{W}" y2="{H - 26}" stroke="{BORDER}"/>
<g font-family="{MONO}" font-size="10.5">
  <text x="20" y="{H - 9}" fill="{TEAL}">✓ schema valid</text>
  <text x="145" y="{H - 9}" fill="{MUTED}">⎇ main · PhucTruong11</text>
  <text x="{W - 20}" y="{H - 9}" text-anchor="end" fill="{MUTED}">Ln {len(ABOUT_YAML)}, Col 1 · Spaces: 2</text>
</g>
"""
    write("about.svg", svg(W, H, body, "About Phuc Truong — profile.yml", style))


# ----------------------------------------------------------------------------
# 3. Learning Roadmap Card — 4-Stage DE Progression
# ----------------------------------------------------------------------------
def build_roadmap() -> None:
    pad, gap = 20, 12
    cols = len(LEARNING_TRACK)
    cw = (W - 2 * pad - (cols - 1) * gap) / cols
    top = 56
    ch = 164
    H = top + ch + 22
    parts = []
    for i, (num, title, status, col, bullets) in enumerate(LEARNING_TRACK):
        x = pad + i * (cw + gap)
        delay = 0.1 + i * 0.12
        sw = text_w(status, 9, mono=True) + 16
        bullet_svg = []
        for j, b in enumerate(bullets):
            by = top + 74 + j * 22
            bullet_svg.append(
                f'<circle cx="{x + 16:.1f}" cy="{by - 3.5}" r="2.2" fill="{col}" opacity="0.85"/>'
                f'<text x="{x + 25:.1f}" y="{by}" font-family="{SANS}" font-size="11.3" fill="{TEXT_2}">{escape(truncate(b, cw - 34, 11.3))}</text>'
            )
        parts.append(
            f'<g class="tile" style="animation-delay:{delay:.2f}s">'
            f'<rect x="{x:.1f}" y="{top}" width="{cw:.1f}" height="{ch}" rx="12" fill="{SURFACE}" stroke="{BORDER}"/>'
            f'<rect x="{x + 12:.1f}" y="{top}" width="{cw - 24:.1f}" height="2.2" rx="1" fill="{col}"/>'
            f'<text x="{x + 14:.1f}" y="{top + 26}" font-family="{MONO}" font-size="11" font-weight="700" fill="{col}">STAGE {num}</text>'
            f'<rect x="{x + cw - sw - 12:.1f}" y="{top + 13}" width="{sw:.0f}" height="18" rx="9" fill="{col}" fill-opacity="0.14" stroke="{col}" stroke-opacity="0.5"/>'
            f'<text x="{x + cw - sw / 2 - 12:.1f}" y="{top + 25}" text-anchor="middle" font-family="{MONO}" font-size="9" font-weight="700" fill="{col}">{status}</text>'
            f'<text x="{x + 14:.1f}" y="{top + 49}" font-family="{SANS}" font-size="15" font-weight="700" fill="{TEXT}">{escape(title)}</text>'
            f'<line x1="{x + 14:.1f}" y1="{top + 58}" x2="{x + cw - 14:.1f}" y2="{top + 58}" stroke="{BORDER}"/>'
            + "".join(bullet_svg)
            + "</g>"
        )
        if i < cols - 1:
            gx = x + cw + gap / 2
            parts.append(
                f'<circle cx="{gx:.1f}" cy="{top + 38}" r="7.5" fill="{BG}" stroke="{BORDER}"/>'
                f'<path d="M{gx - 2:.1f},{top + 35} l3,3 l-3,3" stroke="{col}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
            )

    style = """
.tile{opacity:0;animation:tile .55s ease-out forwards}
@keyframes tile{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
"""
    body = card_bg(W, H, "road")
    body += f"""
<g font-family="{MONO}" font-size="11.5">
  <text x="22" y="33"><tspan fill="{TEAL}">❯</tspan><tspan fill="{TEXT_2}" dx="8">de-journey --roadmap --focus=production-pipelines</tspan></text>
  <text x="{W - 22}" y="33" text-anchor="end" fill="{MUTED}">question → contract → pipeline → marts</text>
</g>
{''.join(parts)}
"""
    write("roadmap.svg", svg(W, H, body, "Data Engineering Learning Roadmap", style))


# ----------------------------------------------------------------------------
# 4. Featured Projects — Live GitHub API Stats + Clickable SVG Cards
# ----------------------------------------------------------------------------
def gh_get(url: str):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "PhucTruong11-profile-bot"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=10) as r:
        return json.load(r)


def fetch_repo_stats() -> dict[str, tuple[int, int]]:
    stats = {}
    for repo, *_ in PROJECTS:
        try:
            d = gh_get(f"https://api.github.com/repos/{GITHUB_USER}/{repo}")
            stats[repo] = (int(d.get("stargazers_count", 0)), int(d.get("forks_count", 0)))
        except Exception as exc:
            print(f"  ! fallback stats for {repo}: {exc}")
    return stats


def build_projects() -> list[str]:
    live = fetch_repo_stats()
    rows = []
    for idx, (repo, cat, desc, tech, fb_stars, fb_forks) in enumerate(PROJECTS):
        stars, forks = live.get(repo, (fb_stars, fb_forks))
        rows.append((stars, idx, repo, cat, desc, tech, forks))
    rows.sort(key=lambda r: (-r[0], r[1]))

    CW, CH = 440, 158
    for i, (stars, _, repo, cat, desc, tech, forks) in enumerate(rows):
        col = CAT_COLORS.get(cat, TEAL)
        lines = wrap(desc, 12.2, CW - 44)[:2]
        name_size = 13.8 if text_w(repo, 13.8, mono=True) < CW - 155 else 12.2
        cat_w = text_w(cat.upper(), 9.2, mono=True) + len(cat) * 1.1 + 18
        parts = [card_bg(CW, CH, f"p{i}")]
        parts.append(
            f'<rect x="0" y="22" width="3.5" height="28" rx="1.75" fill="{col}"/>'
            f'<path transform="translate(20 25)" fill="{MUTED}" d="M2 2.5A2.5 2.5 0 0 1 4.5 0h8.75a.75.75 0 0 1 .75.75v12.5a.75.75 0 0 1-.75.75h-2.5a.75.75 0 0 1 0-1.5h1.75v-2h-8a1 1 0 0 0-.714 1.7.75.75 0 1 1-1.072 1.05A2.495 2.495 0 0 1 2 11.5Zm10.5-1h-8a1 1 0 0 0-1 1v6.708A2.486 2.486 0 0 1 4.5 9h8ZM5 12.25a.25.25 0 0 1 .25-.25h3.5a.25.25 0 0 1 .25.25v3.25a.25.25 0 0 1-.4.2l-1.45-1.087a.249.249 0 0 0-.3 0L5.4 15.7a.25.25 0 0 1-.4-.2Z"/>'
            f'<text x="42" y="38" font-family="{MONO}" font-weight="700" font-size="{name_size}" fill="{TEXT}">{escape(repo)}</text>'
            f'<rect x="{CW - 18 - cat_w:.0f}" y="23" width="{cat_w:.0f}" height="20" rx="10" fill="{col}" fill-opacity="0.12" stroke="{col}" stroke-opacity="0.5"/>'
            f'<text x="{CW - 18 - cat_w / 2:.0f}" y="36.5" text-anchor="middle" font-family="{MONO}" font-size="9.2" letter-spacing="1.1" fill="{col}">{escape(cat.upper())}</text>'
        )
        for k, ln in enumerate(lines):
            parts.append(f'<text x="20" y="{68 + k * 18}" font-family="{SANS}" font-size="12.2" fill="{SILVER}">{escape(ln)}</text>')
        cx = 20
        for t in tech:
            parts.append(chip(*t, cx, 114))
            cx += chip_width(t[0]) + 6

        sx = CW - 18
        fork_txt, star_txt = kfmt(forks), kfmt(stars)
        fw = text_w(fork_txt, 11.5, mono=True)
        stw = text_w(star_txt, 11.5, mono=True)
        parts.append(
            f'<g font-family="{MONO}" font-size="11.5">'
            f'<text x="{sx}" y="131" text-anchor="end" fill="{MUTED}">{fork_txt}</text>'
            f'<path transform="translate({sx - fw - 17:.0f} 119)" fill="{MUTED}" d="M5 5.372v.878c0 .414.336.75.75.75h4.5a.75.75 0 0 0 .75-.75v-.878a2.25 2.25 0 1 1 1.5 0v.878a2.25 2.25 0 0 1-2.25 2.25h-1.5v2.128a2.251 2.251 0 1 1-1.5 0V8.5h-1.5A2.25 2.25 0 0 1 3.5 6.25v-.878a2.25 2.25 0 1 1 1.5 0ZM5 3.25a.75.75 0 1 0-1.5 0 .75.75 0 0 0 1.5 0Zm6.75.75a.75.75 0 1 0 0-1.5.75.75 0 0 0 0 1.5Zm-3 8.75a.75.75 0 1 0-1.5 0 .75.75 0 0 0 1.5 0Z"/>'
            f'<text x="{sx - fw - 26:.0f}" y="131" text-anchor="end" fill="{AMBER}">{star_txt}</text>'
            f'<path class="tw" transform="translate({sx - fw - 26 - stw - 17:.0f} 119)" fill="{AMBER}" d="M8 .25a.75.75 0 0 1 .673.418l1.882 3.815 4.21.612a.75.75 0 0 1 .416 1.279l-3.046 2.97.719 4.192a.751.751 0 0 1-1.088.791L8 12.347l-3.766 1.98a.75.75 0 0 1-1.088-.79l.72-4.194L.818 6.374a.75.75 0 0 1 .416-1.28l4.21-.611L7.327.668A.75.75 0 0 1 8 .25Z"/>'
            "</g>"
        )
        style = """
.chip{opacity:0;animation:pop .45s ease-out forwards}
@keyframes pop{from{opacity:0;transform:translateY(4px)}to{opacity:1;transform:none}}
.tw{animation:tw 2.6s ease-in-out infinite;transform-box:fill-box;transform-origin:center}
@keyframes tw{0%,100%{opacity:1}50%{opacity:.45}}
"""
        write(f"projects/{repo}.svg", svg(CW, CH, "".join(parts), f"{repo} — {desc}", style))
    return [r[2] for r in rows]


def sync_readme_projects(order: list[str]) -> None:
    readme = ROOT / "README.md"
    if not readme.exists():
        return
    text = readme.read_text(encoding="utf-8")
    start, end = "<!--START_SECTION:projects-->", "<!--END_SECTION:projects-->"
    if start not in text or end not in text:
        return
    cells = [
        f'    <td width="50%"><a href="https://github.com/{GITHUB_USER}/{repo}">'
        f'<img src="assets/projects/{repo}.svg" width="100%" alt="{repo}" /></a></td>'
        for repo in order
    ]
    rows = ["  <tr>\n" + "\n".join(cells[i:i + 2]) + "\n  </tr>" for i in range(0, len(cells), 2)]
    grid = f'{start}\n<table align="center">\n' + "\n".join(rows) + f"\n</table>\n{end}"
    head, rest = text.split(start, 1)
    _, tail = rest.split(end, 1)
    readme.write_text(head + grid + tail, encoding="utf-8")
    print("  synced README project grid")


# ----------------------------------------------------------------------------
# 5. Tech Stack Card — Core Foundations + Pipeline Layers
# ----------------------------------------------------------------------------
def build_stack() -> None:
    pad, gap = 20, 10
    parts = []
    # Top band: Core Foundations
    y_core = 54
    core_h = 54
    parts.append(
        f'<rect x="{pad}" y="{y_core}" width="{W - 2 * pad}" height="{core_h}" rx="12" fill="{SURFACE}" stroke="{TEAL}" stroke-opacity="0.35"/>'
        f'<rect x="{pad}" y="{y_core + 12}" width="3.5" height="{core_h - 24}" rx="1.75" fill="{TEAL}"/>'
        f'<text x="{pad + 18}" y="{y_core + 31}" font-family="{MONO}" font-size="10.5" font-weight="700" letter-spacing="1.4" fill="{TEAL}">CORE STACK</text>'
    )
    cx = pad + 128
    for idx, item in enumerate(CORE_STACK):
        parts.append(chip(*item, cx, y_core + 14.5, delay=0.1 + idx * 0.05, accent=TEAL if idx < 4 else None))
        cx += chip_width(item[0]) + 8

    # Pipeline stage columns
    y_cols = y_core + core_h + 20
    ncol = len(PIPELINE_STAGES)
    col_w = (W - 2 * pad - (ncol - 1) * gap) / ncol
    max_items = max(len(items) for _, _, items in PIPELINE_STAGES)
    col_h = 46 + max_items * (CHIP_H + 8) + 8

    for i, (name, col, items) in enumerate(PIPELINE_STAGES):
        x = pad + i * (col_w + gap)
        cxm = x + col_w / 2
        parts.append(f'<line x1="{cxm:.1f}" y1="{y_core + core_h}" x2="{cxm:.1f}" y2="{y_cols}" stroke="{col}" stroke-opacity="0.5" class="drop" style="animation-delay:{i * 0.18:.2f}s"/>')
        parts.append(
            f'<rect x="{x:.1f}" y="{y_cols}" width="{col_w:.1f}" height="{col_h}" rx="12" fill="{SURFACE}" stroke="{BORDER}"/>'
            f'<rect x="{x + 12:.1f}" y="{y_cols}" width="{col_w - 24:.1f}" height="2" rx="1" fill="{col}"/>'
            f'<text x="{x + 12:.1f}" y="{y_cols + 26}" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{col}">0{i + 1}</text>'
            f'<text x="{x + 34:.1f}" y="{y_cols + 26}" font-family="{SANS}" font-size="13.5" font-weight="700" fill="{TEXT}">{escape(name)}</text>'
        )
        for j, item in enumerate(items):
            parts.append(chip(*item, x + 8, y_cols + 42 + j * (CHIP_H + 8), width=col_w - 16, delay=0.2 + i * 0.08 + j * 0.05))
        if i < ncol - 1:
            gx = x + col_w + gap / 2
            parts.append(
                f'<circle cx="{gx:.1f}" cy="{y_cols + 22}" r="7" fill="{BG}" stroke="{BORDER}"/>'
                f'<path d="M{gx - 2:.1f},{y_cols + 19} l3,3 l-3,3" stroke="{col}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" class="chev" style="animation-delay:{i * 0.25:.2f}s"/>'
            )

    H = int(y_cols + col_h + 20)
    style = """
.chip{opacity:0;animation:pop .45s ease-out forwards}
@keyframes pop{from{opacity:0;transform:translateY(4px)}to{opacity:1;transform:none}}
.drop{stroke-dasharray:3 4;animation:drop 1s linear infinite}
@keyframes drop{to{stroke-dashoffset:-14}}
.chev{animation:chev 1.6s ease-in-out infinite}
@keyframes chev{0%,100%{opacity:.35}50%{opacity:1}}
"""
    body = card_bg(W, H, "stack")
    body += f"""
<g font-family="{MONO}" font-size="11.5">
  <text x="22" y="33"><tspan fill="{TEAL}">❯</tspan><tspan fill="{TEXT_2}" dx="8">tree ./de-stack</tspan></text>
  <text x="{W - 22}" y="33" text-anchor="end" fill="{MUTED}">extract → load → transform → orchestrate → scale</text>
</g>
{''.join(parts)}
"""
    write("stack.svg", svg(W, H, body, "Phuc Truong Data Engineering Stack", style))


# ----------------------------------------------------------------------------
# 6. Automated Commit Tracker Card — Live GitHub Public Commits Bot
# ----------------------------------------------------------------------------
def fetch_recent_commits(limit: int = 7) -> list[tuple[str, str, str, str]]:
    """Fetch recent public commits across default & recently pushed branches."""
    commits: list[tuple[str, str, str, str, str]] = []
    seen: set[str] = set()
    public_repos: set[str] = set()
    branch_targets: list[tuple[str, str | None]] = []
    seen_targets: set[tuple[str, str | None]] = set()

    def add_target(repo_name: str, ref: str | None) -> None:
        key = (repo_name, ref)
        if key not in seen_targets:
            seen_targets.add(key)
            branch_targets.append(key)

    # 1. Inspect public PushEvents first so non-default branches (develop, feature/*) are captured.
    try:
        events = gh_get(f"https://api.github.com/users/{GITHUB_USER}/events/public?per_page=30")
        for ev in events:
            if ev.get("type") != "PushEvent" or not ev.get("public", True):
                continue
            full_name = (ev.get("repo") or {}).get("name", "")
            if not full_name.startswith(f"{GITHUB_USER}/"):
                continue
            repo_name = full_name.split("/", 1)[1]
            if not repo_name or repo_name == GITHUB_USER:
                continue
            payload = ev.get("payload") or {}
            head = payload.get("head") or ""
            ref = (payload.get("ref") or "").removeprefix("refs/heads/")
            sha_or_branch = head or ref or None
            public_repos.add(repo_name)
            add_target(repo_name, sha_or_branch)
            if len(branch_targets) >= 12:
                break
    except Exception as exc:
        print(f"  ! could not fetch public events: {exc}")

    # 2. Also include recently pushed public owner repos' default branches as baseline.
    try:
        repos = gh_get(f"https://api.github.com/users/{GITHUB_USER}/repos?sort=pushed&per_page=12&type=owner")
        for r in repos:
            name = r.get("name", "")
            if not name or name == GITHUB_USER or r.get("fork") or r.get("private"):
                continue
            public_repos.add(name)
            add_target(name, None)
    except Exception as exc:
        print(f"  ! could not fetch recent repos: {exc}")

    # 3. Fetch commits for each public (repo, branch/head) target.
    for repo_name, sha_or_branch in branch_targets:
        if repo_name not in public_repos:
            continue
        url = f"https://api.github.com/repos/{GITHUB_USER}/{repo_name}/commits?per_page=3"
        if sha_or_branch:
            url += f"&sha={urllib.parse.quote(sha_or_branch, safe='')}"
        try:
            items = gh_get(url)
        except Exception:
            continue
        for item in items:
            sha = (item.get("sha") or "")[:7]
            commit = item.get("commit") or {}
            author_name = (commit.get("author") or {}).get("name") or ""
            msg = (commit.get("message") or "").splitlines()[0].strip()
            iso = (commit.get("author") or {}).get("date") or (commit.get("committer") or {}).get("date") or ""
            if (
                not sha
                or not msg
                or sha in seen
                or author_name == "github-actions[bot]"
                or msg.startswith("chore: re-render profile")
                or msg.startswith("chore: update 3D isometric")
                or msg.startswith("Merge ")
            ):
                continue
            seen.add(sha)
            commits.append((iso, sha, repo_name, msg, iso[:10]))

    commits.sort(key=lambda row: row[0], reverse=True)
    if commits:
        return [(sha, repo, msg, dt) for _, sha, repo, msg, dt in commits[:limit]]
    return [
        (hashlib.sha1(f"{repo}:{msg}:{dt}".encode()).hexdigest()[:7], repo, msg, dt)
        for repo, msg, dt in FALLBACK_COMMITS[:limit]
    ]


def build_commit_log() -> None:
    commits = fetch_recent_commits(limit=7)
    LH = 29
    top = 68
    H = top + LH * len(commits) + 28
    gx = 30
    now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    parts = [f'<line x1="{gx}" y1="{top - 4}" x2="{gx}" y2="{top + LH * (len(commits) - 1)}" stroke="{DIM}" stroke-width="1.8"/>']

    palette = [TEAL, SKY, AMBER, EMERALD, VIOLET, BRONZE]
    repo_col_w = max(text_w(repo, 11.5, mono=True) for _, repo, _, _ in commits) + 18
    repo_col_w = min(max(repo_col_w, 130), 215)

    for i, (sha, repo, msg, dt) in enumerate(commits):
        y = top + i * LH
        col = palette[i % len(palette)]
        delay = 0.1 + i * 0.07
        repo_x = gx + 80
        msg_x = repo_x + repo_col_w + 10
        date_x = W - 22
        max_msg_w = date_x - 86 - msg_x
        parts.append(
            f'<g class="ln" style="animation-delay:{delay:.2f}s">'
            f'<circle cx="{gx}" cy="{y - 4}" r="{5 if i == 0 else 4}" fill="{BG}" stroke="{col}" stroke-width="2"/>'
            f'<text x="{gx + 16}" y="{y}" font-family="{MONO}" font-size="11.5" fill="{AMBER}" fill-opacity="0.85">{sha}</text>'
            f'<rect x="{repo_x:.0f}" y="{y - 14}" width="{repo_col_w:.0f}" height="19" rx="5" fill="{col}" fill-opacity="0.11" stroke="{col}" stroke-opacity="0.4"/>'
            f'<text x="{repo_x + 8:.0f}" y="{y - 1}" font-family="{MONO}" font-size="10.8" fill="{col}">{escape(truncate(repo, repo_col_w - 14, 10.8, mono=True))}</text>'
            f'<text x="{msg_x:.0f}" y="{y}" font-family="{SANS}" font-size="12.5" fill="{TEXT_2}">{escape(truncate(msg, max_msg_w, 12.5))}</text>'
            f'<text x="{date_x}" y="{y}" text-anchor="end" font-family="{MONO}" font-size="10.5" fill="{MUTED}">{escape(dt)}</text>'
            "</g>"
        )

    style = """
.ln{opacity:0;animation:ln .45s ease-out forwards}
@keyframes ln{from{opacity:0;transform:translateX(-6px)}to{opacity:1;transform:none}}
.pulse{animation:pulse 2.2s ease-in-out infinite;transform-box:fill-box;transform-origin:center}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.35}}
"""
    sync_label = f"auto-synced · {now_utc}"
    dot_x = W - 22 - text_w(sync_label, 11.5, mono=True) - 18
    body = card_bg(W, H, "commits")
    body += f"""
<g font-family="{MONO}" font-size="11.5">
  <text x="22" y="33"><tspan fill="{TEAL}">❯</tspan><tspan fill="{TEXT_2}" dx="8">git log --all --author="{GITHUB_USER}" --oneline -n {len(commits)}</tspan></text>
  <circle cx="{dot_x:.1f}" cy="29" r="3.5" fill="{EMERALD}" class="pulse"/>
  <text x="{W - 22}" y="33" text-anchor="end" fill="{MUTED}">{escape(sync_label)}</text>
</g>
{''.join(parts)}
<line x1="0" y1="{H - 22}" x2="{W}" y2="{H - 22}" stroke="{BORDER}"/>
<text x="22" y="{H - 7}" font-family="{MONO}" font-size="10" fill="{MUTED}">Refreshed every 4h by GitHub Actions bot · tracks recent public commits across branches</text>
"""
    write("commit_log.svg", svg(W, H, body, "Recent commits tracked automatically by GitHub Actions", style))


# ----------------------------------------------------------------------------
# 7. Footer — Obsidian Emerald Wave
# ----------------------------------------------------------------------------
def build_footer() -> None:
    H = 166
    style = """
.blink{animation:blink 1s steps(1) infinite}
@keyframes blink{50%{opacity:0}}
.wave{animation:wave 6.5s linear infinite}
@keyframes wave{to{transform:translateX(-300px)}}
"""
    wave_pts = [f"{k},{H - 34 + 8 * math.sin(k / 47.7):.1f}" for k in range(0, 1501, 25)]
    wave = " ".join(wave_pts)
    body = card_bg(W, H, "foot")
    body += f"""
<defs>
  <linearGradient id="wv" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{TEAL}" stop-opacity="0"/>
    <stop offset="0.3" stop-color="{TEAL}"/>
    <stop offset="0.65" stop-color="{SKY}"/>
    <stop offset="1" stop-color="{AMBER}" stop-opacity="0"/>
  </linearGradient>
  <clipPath id="fc"><rect x="1" y="0" width="{W - 2}" height="{H - 1}" rx="15"/></clipPath>
</defs>
<text x="{W / 2}" y="58" text-anchor="middle" font-family="{SANS}" font-weight="800" font-size="24" letter-spacing="-0.4" fill="{TEXT}">Thanks for visiting my profile!</text>
<text x="{W / 2 - 6}" y="90" text-anchor="middle" font-family="{MONO}" font-size="13.5"><tspan fill="{TEAL}">❯</tspan><tspan fill="{SKY}" dx="8">May your queries be fast and your data clean!</tspan></text>
<rect x="{W / 2 + 194}" y="78" width="8" height="15" fill="{TEAL}" class="blink"/>
<g clip-path="url(#fc)" opacity="0.72">
  <g class="wave"><polyline points="{wave}" stroke="url(#wv)" stroke-width="1.6" fill="none"/></g>
</g>
<text x="{W / 2}" y="{H - 11}" text-anchor="middle" font-family="{MONO}" font-size="10.5" fill="{MUTED}">Made with Curiosity &amp; Coffee · PhucTruong11</text>
"""
    write("footer.svg", svg(W, H, body, "Thanks for visiting Phuc Truong's profile", style))


if __name__ == "__main__":
    ASSETS.mkdir(exist_ok=True)
    build_hero()
    build_headers()
    build_about()
    build_roadmap()
    sync_readme_projects(build_projects())
    build_stack()
    build_commit_log()
    build_footer()
