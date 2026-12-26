#!/usr/bin/env python3
"""Generate ``assets/agent-card.svg``, the terminal card in ``README.md``.

The card is a terminal window that "types" a short session: who I am, what the
capstone is built with, my machine learning projects, and a live stats line pulled from the
GitHub GraphQL API. Like ``gen_terryh_snake.py`` it is a single
self-contained SVG animated with pure CSS keyframes (no JavaScript, no SMIL),
so it renders when GitHub embeds it with ``<img src="...svg">``.

Usage::

    GITHUB_TOKEN=... python scripts/gen_agent_card.py
    python scripts/gen_agent_card.py --offline     # placeholder stats, no network
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape

LOGIN = "cdexswzaq0110"
ROOT = Path(__file__).resolve().parent.parent
SVG_OUT = ROOT / "assets" / "agent-card.svg"

# --------------------------------------------------------------------------
# Look
# --------------------------------------------------------------------------

W = 860
PAD_X = 28
TOP = 64            # first baseline, below the title bar
LINE_H = 21
FONT_SIZE = 14
CHAR_W = 8.4        # ~0.6em, used only for the typing mask width

BG = "#0d1117"
BAR = "#161b22"
BORDER = "#30363d"
TEXT = "#e6edf3"
DIM = "#8b949e"
PINK = "#db5a86"
GREEN = "#3fb950"
BLUE = "#58a6ff"
YELLOW = "#d29922"
PURPLE = "#bc8cff"

TYPE_PER_CHAR = 0.045   # seconds per typed character
OUT_STEP = 0.11         # seconds between output lines
AFTER_CMD = 0.25        # pause between a typed command and its output

# --------------------------------------------------------------------------
# Data
# --------------------------------------------------------------------------

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection { contributionCalendar { totalContributions } }
    repositories(privacy: PUBLIC, ownerAffiliations: OWNER, isFork: false) { totalCount }
  }
}
"""


def fetch(token: str) -> dict:
    body = json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql", data=body,
        headers={"Authorization": f"bearer {token}",
                 "Content-Type": "application/json",
                 "User-Agent": "profile-card-generator"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.load(resp)
    if payload.get("errors"):
        raise RuntimeError(payload["errors"])
    return payload["data"]


def summarize(data: dict) -> dict:
    user = data["user"]
    return {
        "contributions": user["contributionsCollection"]["contributionCalendar"]["totalContributions"],
        "public_repos": user["repositories"]["totalCount"],
        "today": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
    }


OFFLINE = {
    "contributions": 0, "public_repos": 0,
    "today": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
}

# --------------------------------------------------------------------------
# Session script
# --------------------------------------------------------------------------
# ("cmd", command, right-aligned comment)
# ("out", [(column_in_chars, text, colour), ...])
# ("gap",)


def session(s: dict) -> list:
    return [
        ("cmd", "whoami", ""),
        ("out", [(2, "TerryH ", PINK), (None, "(Huang Hua-yu) · ", DIM),
                 (None, "Machine Learning Engineer", TEXT)]),
        ("gap",),
        ("cmd", "cat wisdom-vision/stack.txt", "# capstone, six people, 2024"),
        ("out", [(2, "obstacle alert", BLUE), (20, "HC-SR04 ", GREEN), (None, "→ ", DIM), (None, "ESP8266 ", GREEN),
                 (None, "→ ", DIM), (None, "HTTP over Wi-Fi ", GREEN), (None, "→ ", DIM), (None, "Android", GREEN)]),
        ("out", [(2, "positioning", BLUE), (20, "29 markers ", GREEN), (None, "→ ", DIM), (None, "YOLOv8n ", GREEN),
                 (None, "→ ", DIM), (None, "coordinates", GREEN)]),
        ("out", [(2, "2026 rebuild", BLUE), (20, "FastAPI ", GREEN), (None, "+ ", DIM), (None, "YOLO11n ", GREEN),
                 (None, "+ ", DIM), (None, "WebSocket map", GREEN), (None, "  with AI", DIM)]),
        ("gap",),
        ("cmd", "ls ~/projects", "# Python, scikit-learn, Keras"),
        ("out", [(2, "imdb-sentiment/  house-prices/", BLUE)]),
        ("out", [(2, "feature-selection/  pca-lda/  adaboost/", BLUE)]),
        ("gap",),
        ("cmd", "gh stats --live", f"# updated {s['today']}"),
        ("out", [(2, f"{s['contributions']:,}", GREEN), (None, " contributions / 1y  ·  ", DIM),
                 (None, str(s["public_repos"]), GREEN), (None, " public repos", DIM)]),
        ("cursor",),
    ]


def build_svg(s: dict) -> str:
    lines = session(s)
    height = TOP + LINE_H * (len(lines) - 1) + 30
    body, t, y = [], 0.6, TOP

    for item in lines:
        kind = item[0]
        if kind == "gap":
            y += LINE_H
            continue
        if kind == "cursor":
            body.append(
                f'<g class="l" style="animation-delay:{t:.2f}s">'
                f'<text x="{PAD_X}" y="{y}" fill="{PINK}">❯</text>'
                f'<rect class="cur" x="{PAD_X + 18}" y="{y - 13}" width="8" height="16" fill="{TEXT}"/></g>')
            continue
        if kind == "cmd":
            _, cmd, note = item
            dur = max(0.25, len(cmd) * TYPE_PER_CHAR)
            mask_x = PAD_X + 18
            note_svg = (f'<text x="{W - PAD_X}" y="{y}" fill="{DIM}" text-anchor="end">{escape(note)}</text>'
                        if note else "")
            body.append(
                f'<g class="l" style="animation-delay:{t:.2f}s">'
                f'<text x="{PAD_X}" y="{y}" fill="{PINK}">❯</text>'
                f'<text x="{mask_x}" y="{y}" fill="{TEXT}" font-weight="600">{escape(cmd)}</text>'
                f'<rect class="ty" x="{mask_x - 1}" y="{y - 15}" width="{len(cmd) * CHAR_W + 6:.1f}" height="20" '
                f'fill="{BG}" style="animation:ty {dur:.2f}s steps({len(cmd)}) {t + 0.05:.2f}s forwards"/>'
                f'</g>')
            if note:
                body.append(f'<g class="l" style="animation-delay:{t + dur:.2f}s">{note_svg}</g>')
            t += dur + AFTER_CMD
            y += LINE_H
            continue
        # output line
        # A segment with a column starts a new anchored <text>; a segment with
        # column None flows on as a <tspan>, so mixed colours never leave gaps.
        parts = []
        for col, text, colour in item[1]:
            tspan = f'<tspan fill="{colour}">{escape(text)}</tspan>'
            if col is None and parts:
                parts[-1][1].append(tspan)
            else:
                parts.append((col or 0, [tspan]))
        spans = "".join(
            f'<text x="{PAD_X + col * CHAR_W:.1f}" y="{y}">{"".join(ts)}</text>' for col, ts in parts)
        body.append(f'<g class="l" style="animation-delay:{t:.2f}s">{spans}</g>')
        t += OUT_STEP
        y += LINE_H

    style = f"""
    text{{font-family:Consolas,'JetBrains Mono','SFMono-Regular','Liberation Mono',Menlo,monospace;font-size:{FONT_SIZE}px;white-space:pre}}
    .l{{opacity:0;animation:in .01s linear forwards}}
    @keyframes in{{to{{opacity:1}}}}
    .ty{{transform-box:fill-box;transform-origin:100% 50%}}
    @keyframes ty{{from{{transform:scaleX(1)}}to{{transform:scaleX(0)}}}}
    .cur{{animation:blink 1.1s steps(1) infinite}}
    @keyframes blink{{50%{{opacity:0}}}}
    @media (prefers-reduced-motion:reduce){{.l{{opacity:1;animation:none!important}}.ty{{display:none}}.cur{{animation:none}}}}
    """
    title = f"{LOGIN} — ~/ml"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{height}" viewBox="0 0 {W} {height}" role="img" aria-label="Terminal card: TerryH, Machine Learning Engineer. What the capstone is built with, machine learning projects and live GitHub stats.">
<style>{style}</style>
<rect x="0.5" y="0.5" width="{W - 1}" height="{height - 1}" rx="10" fill="{BG}" stroke="{BORDER}"/>
<path d="M0.5 10.5a10 10 0 0 1 10-10h{W - 21}a10 10 0 0 1 10 10v24h-{W - 1}z" fill="{BAR}"/>
<line x1="0.5" y1="34.5" x2="{W - 0.5}" y2="34.5" stroke="{BORDER}"/>
<circle cx="22" cy="18" r="6" fill="#ff5f56"/><circle cx="42" cy="18" r="6" fill="#ffbd2e"/><circle cx="62" cy="18" r="6" fill="#27c93f"/>
<text x="{W / 2}" y="22" fill="{DIM}" text-anchor="middle" style="font-size:12px">{escape(title)}</text>
{chr(10).join(body)}
</svg>
"""

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true", help="placeholder stats, no network")
    args = ap.parse_args()

    if args.offline:
        stats = OFFLINE
    else:
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        if not token:
            print("error: set GITHUB_TOKEN (or use --offline)", file=sys.stderr)
            return 1
        stats = summarize(fetch(token))

    SVG_OUT.parent.mkdir(parents=True, exist_ok=True)
    SVG_OUT.write_text(build_svg(stats), encoding="utf-8")
    print(f"wrote {SVG_OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
