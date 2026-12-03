#!/usr/bin/env python3
"""Generate ``assets/agent-card.svg`` and refresh the live feed in ``README.md``.

The card is a terminal window that "types" a short session: who I am, the
thesis, Agora's pipeline, the agent repos, and a live stats line pulled from
the GitHub GraphQL API. Like ``gen_terryh_snake.py`` it is a single
self-contained SVG animated with pure CSS keyframes (no JavaScript, no SMIL),
so it renders when GitHub embeds it with ``<img src="...svg">``.

The README feed lives between ``<!-- feed:start -->`` and ``<!-- feed:end -->``
and lists recent releases and commits from PUBLIC, non-fork repos only.

Usage::

    GITHUB_TOKEN=... python scripts/gen_agent_card.py
    python scripts/gen_agent_card.py --offline     # placeholder stats, no network
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape

LOGIN = "cdexswzaq0110"
FLAGSHIP = "Agora"
ROOT = Path(__file__).resolve().parent.parent
SVG_OUT = ROOT / "assets" / "agent-card.svg"
README = ROOT / "README.md"

FEED_REPOS_EXCLUDE = {LOGIN}          # the profile repo itself
FEED_RELEASES = 4
FEED_COMMITS = 5

# Repos whose docs/lessons/NNNN-*.md files feed the "lessons" section, and how
# many of each repo's newest lessons to show.
LESSON_REPOS = {"Agora": 2, "Serendipity-Epiphany": 1, "Agent-System-Design": 1, "ThermoForge": 1}
LESSON_LABEL = {"Agent-System-Design": "Agent Kernel", "Serendipity-Epiphany": "Serendipity-Epiphany"}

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
query($login: String!, $flagship: String!) {
  user(login: $login) {
    contributionsCollection { contributionCalendar { totalContributions } }
    repositories(privacy: PUBLIC, ownerAffiliations: OWNER, isFork: false,
                 first: 20, orderBy: {field: PUSHED_AT, direction: DESC}) {
      totalCount
      nodes {
        name url isPrivate isFork
        releases(first: 3, orderBy: {field: CREATED_AT, direction: DESC}) {
          nodes { tagName name url publishedAt isDraft }
        }
        defaultBranchRef { target { ... on Commit {
          history(first: 4) { nodes { messageHeadline committedDate url
                                      author { user { login } } } }
        } } }
      }
    }
  }
  repository(owner: $login, name: $flagship) {
    latestRelease { tagName publishedAt }
  }
}
"""


def lessons_query() -> str:
    parts = []
    for i, repo in enumerate(LESSON_REPOS):
        parts.append(f'''
  l{i}: repository(owner: $login, name: "{repo}") {{
    name isPrivate
    object(expression: "HEAD:docs/lessons") {{
      ... on Tree {{ entries {{ name object {{ ... on Blob {{ text }} }} }} }}
    }}
  }}''')
    return QUERY.rstrip().rstrip("}") + "".join(parts) + "\n}\n"


LESSON_FILE = re.compile(r"^(\d{4})-(.+)\.md$")
LESSON_DATE = re.compile(r"(?:\*\*Date\*\*:\s*|^date:\s*)(\d{4}-\d{2}-\d{2})", re.M)


def summarize_lessons(data: dict) -> dict:
    picked, total = [], 0
    for i, (repo, keep) in enumerate(LESSON_REPOS.items()):
        node = data.get(f"l{i}") or {}
        if not node or node.get("isPrivate"):
            continue
        entries = ((node.get("object") or {}).get("entries")) or []
        rows = []
        for e in entries:
            m = LESSON_FILE.match(e["name"])
            if not m:
                continue
            text = (e.get("object") or {}).get("text") or ""
            d = LESSON_DATE.search(text)
            title = m.group(2).replace("-", " ")
            rows.append({"repo": repo, "num": m.group(1), "title": title[:1].upper() + title[1:],
                         "date": d.group(1) if d else "",
                         "url": f"https://github.com/{LOGIN}/{repo}/blob/HEAD/docs/lessons/{e['name']}"})
        total += len(rows)
        rows.sort(key=lambda r: r["num"], reverse=True)
        picked += rows[:keep]
    picked.sort(key=lambda r: r["date"] or "0000", reverse=True)
    return {"lessons": picked, "lessons_total": total}


def fetch(token: str) -> dict:
    body = json.dumps({"query": lessons_query(),
                       "variables": {"login": LOGIN, "flagship": FLAGSHIP}}).encode()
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
    repos = [r for r in user["repositories"]["nodes"]
             if not r["isPrivate"] and not r["isFork"] and r["name"] not in FEED_REPOS_EXCLUDE]

    releases, commits = [], []
    for r in repos:
        for rel in r["releases"]["nodes"]:
            if rel["isDraft"] or not rel["publishedAt"]:
                continue
            releases.append({"repo": r["name"], "tag": rel["tagName"],
                             "url": rel["url"], "date": rel["publishedAt"][:10]})
            break                       # newest release per repo only
        ref = r.get("defaultBranchRef") or {}
        for c in ((ref.get("target") or {}).get("history") or {}).get("nodes", []):
            who = ((c.get("author") or {}).get("user") or {}).get("login", "")
            msg = c["messageHeadline"].strip()
            if who != LOGIN or "[skip ci]" in msg or msg.startswith("Merge "):
                continue
            commits.append({"repo": r["name"], "msg": msg, "url": c["url"],
                            "date": c["committedDate"][:10]})

    releases.sort(key=lambda x: x["date"], reverse=True)
    commits.sort(key=lambda x: x["date"], reverse=True)
    latest = (data.get("repository") or {}).get("latestRelease") or {}
    return {
        "contributions": user["contributionsCollection"]["contributionCalendar"]["totalContributions"],
        "public_repos": user["repositories"]["totalCount"],
        "flagship_tag": latest.get("tagName", "—"),
        "flagship_date": (latest.get("publishedAt") or "")[:10],
        "releases": releases[:FEED_RELEASES],
        "commits": commits[:FEED_COMMITS],
        "today": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        **summarize_lessons(data),
    }


OFFLINE = {
    "contributions": 0, "public_repos": 0, "flagship_tag": "v0.0.0",
    "flagship_date": "", "releases": [], "commits": [], "lessons": [], "lessons_total": 0,
    "today": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
}

# --------------------------------------------------------------------------
# Session script
# --------------------------------------------------------------------------
# ("cmd", command, right-aligned comment)
# ("out", [(column_in_chars, text, colour), ...])
# ("gap",)


def session(s: dict) -> list:
    rel = s["flagship_tag"] + (f" ({s['flagship_date'][5:]})" if s["flagship_date"] else "")
    return [
        ("cmd", "whoami", ""),
        ("out", [(2, "TerryH ", PINK), (None, "(Huang Hua-yu) · ", DIM),
                 (None, "LLM Agent / AI Engineer", TEXT)]),
        ("gap",),
        ("cmd", "cat thesis.txt", ""),
        ("out", [(2, "The model writes the code.", TEXT)]),
        ("out", [(2, "The harness decides what ", TEXT), (None, '"done"', YELLOW),
                 (None, " means, and checks it.", TEXT)]),
        ("gap",),
        ("cmd", "agora pipeline", "# Claude Code × Codex"),
        ("out", [(2, "1", DIM), (5, "analyze", BLUE), (16, "Claude", PURPLE), (31, "requirements → acceptance criteria", TEXT)]),
        ("out", [(2, "2", DIM), (5, "design", BLUE), (16, "Codex", PURPLE), (31, "≤3 vertical slices, each with its own tests", TEXT)]),
        ("out", [(2, "3", DIM), (5, "approve", BLUE), (16, "you", YELLOW), (31, "criteria sealed with ", TEXT), (None, "sha-256", GREEN)]),
        ("out", [(2, "4", DIM), (5, "implement", BLUE), (16, "Claude|Codex", PURPLE), (31, "isolated git worktree", TEXT)]),
        ("out", [(2, "5", DIM), (5, "review", BLUE), (16, "other model", PURPLE), (31, "JSON verdict, checked per criterion", TEXT)]),
        ("out", [(2, "6", DIM), (5, "apply", BLUE), (16, "you", YELLOW), (31, "secret scan → your repo", TEXT)]),
        ("gap",),
        ("cmd", "ls ~/agents", ""),
        ("out", [(2, "Agora/  Agent-Kernel/  Serendipity-Epiphany/  ThermoForge/", BLUE)]),
        ("gap",),
        ("cmd", "gh stats --live", f"# updated {s['today']}"),
        ("out", [(2, f"{s['contributions']:,}", GREEN), (None, " contributions / 1y  ·  ", DIM),
                 (None, str(s["public_repos"]), GREEN), (None, " public repos  ·  ", DIM),
                 (None, "Agora ", TEXT), (None, rel, PINK)]),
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
    text{{font-family:'JetBrains Mono','SFMono-Regular',Consolas,'Liberation Mono',Menlo,monospace;font-size:{FONT_SIZE}px;white-space:pre}}
    .l{{opacity:0;animation:in .01s linear forwards}}
    @keyframes in{{to{{opacity:1}}}}
    .ty{{transform-box:fill-box;transform-origin:100% 50%}}
    @keyframes ty{{from{{transform:scaleX(1)}}to{{transform:scaleX(0)}}}}
    .cur{{animation:blink 1.1s steps(1) infinite}}
    @keyframes blink{{50%{{opacity:0}}}}
    @media (prefers-reduced-motion:reduce){{.l{{opacity:1;animation:none!important}}.ty{{display:none}}.cur{{animation:none}}}}
    """
    title = f"{LOGIN} — ~/harness"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{height}" viewBox="0 0 {W} {height}" role="img" aria-label="Terminal card: TerryH, LLM Agent / AI Engineer. Agora pipeline and live GitHub stats.">
<style>{style}</style>
<rect x="0.5" y="0.5" width="{W - 1}" height="{height - 1}" rx="10" fill="{BG}" stroke="{BORDER}"/>
<path d="M0.5 10.5a10 10 0 0 1 10-10h{W - 21}a10 10 0 0 1 10 10v24h-{W - 1}z" fill="{BAR}"/>
<line x1="0.5" y1="34.5" x2="{W - 0.5}" y2="34.5" stroke="{BORDER}"/>
<circle cx="22" cy="18" r="6" fill="#ff5f56"/><circle cx="42" cy="18" r="6" fill="#ffbd2e"/><circle cx="62" cy="18" r="6" fill="#27c93f"/>
<text x="{W / 2}" y="22" fill="{DIM}" text-anchor="middle" style="font-size:12px">{escape(title)}</text>
{chr(10).join(body)}
</svg>
"""

# --------------------------------------------------------------------------
# README feed
# --------------------------------------------------------------------------


def md(text: str) -> str:
    return text.replace("|", "\\|").replace("<", "&lt;").replace(">", "&gt;")


def short(text: str, width: int = 30) -> str:
    """Trim to a display width, counting CJK characters as two columns."""
    out, used = "", 0
    for ch in text:
        w = 2 if ord(ch) > 0x2E80 else 1
        if used + w > width:
            return out.rstrip() + "…"
        out, used = out + ch, used + w
    return out


def build_feed(s: dict) -> str:
    rel = "<br/>".join(
        f'<a href="{r["url"]}"><b>{md(r["repo"])}</b> {md(r["tag"])}</a> <sub>{r["date"][5:]}</sub>'
        for r in s["releases"]) or "<sub>no releases yet</sub>"
    com = "<br/>".join(
        f'<a href="{c["url"]}"><b>{md(c["repo"])}</b></a> {md(short(c["msg"]))} <sub>{c["date"][5:]}</sub>'
        for c in s["commits"]) or "<sub>no recent commits</sub>"
    return ("<table>\n<tr><th>🚀 Latest releases</th><th>🛠 Recent commits</th></tr>\n"
            f'<tr>\n<td valign="top">\n\n{rel}\n\n</td>\n<td valign="top">\n\n{com}\n\n</td>\n</tr>\n</table>\n'
            f"<sub>Auto-updated daily by <code>scripts/gen_agent_card.py</code> · public repos only · last run {s['today']}</sub>")


def build_lessons(s: dict) -> str:
    if not s["lessons"]:
        return "<sub>no lessons found</sub>"
    rows = "\n".join(
        f'| <a href="{l["url"]}"><code>{l["num"]}</code></a> | {md(l["title"])} | '
        f'{md(LESSON_LABEL.get(l["repo"], l["repo"]))} | <sub>{l["date"][5:] or "—"}</sub> |'
        for l in s["lessons"])
    return (f"<sub><b>{s['lessons_total']}</b> lessons across my agent repos, each written down "
            "when something actually broke, so the same failure is caught next time.</sub>\n\n"
            "| # | Lesson | Repo | Date |\n|---|---|---|---|\n" + rows)


def replace_block(text: str, name: str, content: str) -> str:
    return re.sub(rf"(<!-- {name}:start -->).*?(<!-- {name}:end -->)",
                  lambda m: m.group(1) + "\n" + content + "\n" + m.group(2), text, flags=re.S)


def update_readme(s: dict) -> bool:
    text = README.read_text(encoding="utf-8")
    new = replace_block(text, "feed", build_feed(s))
    new = replace_block(new, "lessons", build_lessons(s))
    if new == text:
        return False
    README.write_text(new, encoding="utf-8")
    return True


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
    changed = update_readme(stats) if README.exists() else False
    print(f"wrote {SVG_OUT.relative_to(ROOT)}; README feed {'updated' if changed else 'unchanged'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
