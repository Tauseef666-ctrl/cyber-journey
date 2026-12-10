#!/usr/bin/env python3
"""Build the Cyber Journey static site.

Usage:
    python3 site/build.py

Requires the `markdown` package (see site/requirements.txt). The build reads the
course Markdown from `journey/`, renders it into `site/dist/`, and writes the
search index, progress data and assets.
"""

from __future__ import annotations

import html as html_lib
import json
import os
import re
import shutil
import sys
from dataclasses import dataclass
from datetime import date
from pathlib import Path

try:
    import markdown
except ImportError:  # pragma: no cover - helpful local message
    sys.exit(
        "Missing dependency: markdown.\n"
        "Run: python3 -m pip install -r site/requirements.txt"
    )


ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
DIST = SITE / "dist"
TEMPLATES = SITE / "templates"
STATIC = SITE / "static"
JOURNEY = ROOT / "journey"
REPO_URL = "https://github.com/Tauseef666-ctrl/cyber-journey"
UPSTREAM_URL = "https://github.com/farhanashrafdev/90DaysOfCyberSecurity"
BASE_URL = (
    os.environ.get("SITE_BASE_URL")
    or "https://tauseef666-ctrl.github.io/cyber-journey/"
).rstrip("/") + "/"
BUILD_MONTH = date.today().strftime("%B %Y")

MODULE_RE = re.compile(r"^## Module (\d+)\s+—\s+(.+?)\s+\(Days\s+([^)]+)\)\s*$", re.M)
DAY_RE = re.compile(r"^- \[[ xX]\] \*\*Day (\d+)\*\* — (.+)$")
CAPSTONE_RE = re.compile(r"^\|\s*(M\d+)\s*\|\s*(.+?)\s*\|\s*\[[ xX]\]\s*\|\s*$")
TABLE_ROW_RE = re.compile(
    r"^\|\s*(\d+)\s*\|\s*(.+?)\s*\|\s*([^|]+?)\s*\|\s*(.+?)\s*\|\s*(.+?)\s*\|\s*$",
    re.M,
)
FIELD_LABELS = [
    "Goal", "Checkpoint", "Capstone link", "Key questions", "Lab", "Concepts",
    "Time", "Prerequisite", "You will be able to", "Scope", "Deliverable",
    "Safety check", "Why this matters", "Beginner traps",
]


@dataclass
class Module:
    n: int
    title: str
    tag: str
    days: str
    start: int
    end: int
    question: str
    artifact: str
    slug: str
    body: str
    goal: str

    @property
    def label(self) -> str:
        return f"{self.n:02d} {self.title}"

    @property
    def day_range(self) -> str:
        return f"{self.start:02d}–{self.end:02d}"


def slugify(value: str) -> str:
    value = value.lower().replace("+", " ")
    return re.sub(r"[^a-z0-9]+", "-", value).strip("-")


def strip_first_h1(text: str) -> str:
    return re.sub(r"\A#\s+.+\n+", "", text, count=1)


def plain_text(value: str) -> str:
    value = re.sub(r"`([^`]+)`", r"\1", value)
    value = re.sub(r"\*\*([^*]+)\*\*", r"\1", value)
    value = re.sub(r"\*([^*]+)\*", r"\1", value)
    value = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", value)
    return re.sub(r"\s+", " ", value).strip()


def inline_code(value: str) -> str:
    escaped = html_lib.escape(value)
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)


def parse_modules() -> tuple[list[Module], str]:
    text = (JOURNEY / "SYLLABUS.md").read_text(encoding="utf-8")
    matches = list(MODULE_RE.finditer(text))
    if not matches:
        raise RuntimeError("No modules found in journey/SYLLABUS.md")
    intro = text[: matches[0].start()]
    table: dict[int, dict[str, str]] = {}
    for row in TABLE_ROW_RE.finditer(intro):
        n = int(row.group(1))
        table[n] = {
            "title": row.group(2).strip(),
            "days": row.group(3).strip(),
            "question": row.group(4).strip(),
            "artifact": row.group(5).strip(),
        }

    modules: list[Module] = []
    for i, match in enumerate(matches):
        n = int(match.group(1))
        raw_title = match.group(2).strip()
        days = match.group(3).strip()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        body = text[match.end():end].strip()
        body = re.sub(r"\n---\s*$", "", body).strip()
        goal_match = re.search(r"\*\*Goal:\*\*\s*(.+?)(?:\n\s*\n|\Z)", body, re.S)
        goal = plain_text(goal_match.group(1)) if goal_match else ""
        if goal_match:
            body = body[: goal_match.start()] + body[goal_match.end():]
            body = body.strip()
        tag_match = re.search(r"\(([^)]+)\)", raw_title)
        tag = tag_match.group(1) if tag_match else ""
        title = re.sub(r"\s*\([^)]*\)", "", raw_title).strip()
        numbers = [int(x) for x in re.findall(r"\d+", days)]
        start_day, end_day = (numbers[0], numbers[-1]) if len(numbers) >= 2 else (0, 0)
        row = table.get(n, {})
        modules.append(
            Module(
                n=n,
                title=title,
                tag=tag,
                days=days,
                start=start_day,
                end=end_day,
                question=row.get("question", ""),
                artifact=row.get("artifact", ""),
                slug=f"module-{n:02d}-{slugify(title)}",
                body=body,
                goal=goal,
            )
        )
    return modules, intro


def parse_progress(modules: list[Module]) -> dict:
    text = (JOURNEY / "PROGRESS.md").read_text(encoding="utf-8")
    days: list[dict] = []
    groups: list[dict] = []
    capstone: list[dict] = []
    current: dict | None = None

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if line.startswith("## "):
            heading = line[3:].strip()
            if heading.startswith("Phase ") or heading.startswith("Career "):
                current = next((g for g in groups if g["name"] == heading), None)
                if current is None:
                    current = {"name": heading, "days": []}
                    groups.append(current)
            else:
                current = None
            continue
        day_match = DAY_RE.match(line)
        if day_match and current is not None:
            n = int(day_match.group(1))
            label = day_match.group(2).strip()
            module = next(
                (m for m in modules if m.start <= n <= m.end),
                None,
            )
            day = {
                "id": f"day-{n:02d}",
                "n": n,
                "label": label,
                "group": current["name"],
                "module": module.slug if module else None,
            }
            days.append(day)
            current["days"].append(day)
        cap_match = CAPSTONE_RE.match(line)
        if cap_match:
            mid = cap_match.group(1)
            artifact = plain_text(cap_match.group(2))
            capstone.append(
                {
                    "id": f"capstone-{mid.lower()}",
                    "mid": mid,
                    "label": artifact,
                }
            )

    if not days:
        raise RuntimeError("No days found in journey/PROGRESS.md")
    capstone.sort(key=lambda item: int(item["mid"][1:]))
    return {"days": days, "groups": groups, "capstone": capstone}


def render_markdown(text: str) -> tuple[str, list]:
    md = markdown.Markdown(
        extensions=["tables", "fenced_code", "toc", "sane_lists"],
        extension_configs={"toc": {"toc_depth": "2-3"}},
        output_format="html5",
    )
    rendered = md.convert(text)
    return rendered, md.toc_tokens


def task_lists(text: str) -> str:
    return re.sub(
        r"^(\s*)- \[ \] (.+)$",
        r'\1- <span class="task-box" aria-hidden="true"></span> \2',
        text,
        flags=re.M,
    )


def render_toc(tokens: list, level: int = 0) -> str:
    items = []
    for token in tokens:
        if token.get("level", 2) > 3:
            continue
        name = html_lib.escape(token.get("name", ""))
        children = render_toc(token.get("children", []), level + 1)
        items.append(
            f'<li class="toc__item toc__item--l{token.get("level", 2)}">'
            f'<a href="#{token.get("id", "")}">{name}</a>{children}</li>'
        )
    if not items:
        return ""
    return f'<ul class="toc__list toc__list--l{level}">{"".join(items)}</ul>'


def count_toc(tokens: list) -> int:
    total = 0
    for token in tokens:
        if token.get("level", 2) <= 3:
            total += 1
        total += count_toc(token.get("children", []))
    return total


def map_link(href: str) -> str:
    href = href.strip()
    if not href or href.startswith(("#", "mailto:", "tel:", "data:")):
        return href
    if href.startswith("http://") or href.startswith("https://"):
        return href
    clean = href[2:] if href.startswith("./") else href
    exact = {
        "learn.md": "resources.html",
        "README.md": "index.html",
        "journey/README.md": "start-here.html",
        "journey/SYLLABUS.md": "syllabus.html",
        "journey/PROGRESS.md": "progress.html",
        "journey/glossary.md": "glossary.html",
        "journey/lessons/01-network-foundations.md": "lesson-01.html",
        "journey/lessons/02-security-fundamentals.md": "lesson-02.html",
        "journey/labs/lab-01-network-basics.md": "lab-01.html",
        "journey/labs/lab-02-threat-model.md": "lab-02.html",
        "journey/labs/lab01_probe.py": "files/lab01_probe.py",
        "journey/capstone/DESIGN.md": "capstone.html",
        "journey/notes/README.md": "notes.html",
        "journey/notes/daily-log.md": "notes-daily-log.html",
        "journey/notes/weekly-review.md": "notes-weekly-review.html",
        "journey/notes/lab-writeup.md": "notes-lab-writeup.html",
        "journey/cheatsheets/README.md": "cheatsheets.html",
        "journey/cheatsheets/networking.md": "cheatsheet-networking.html",
        "journey/cheatsheets/linux.md": "cheatsheet-linux.html",
        "journey/cheatsheets/git.md": "cheatsheet-git.html",
        "journey/cheatsheets/wireshark.md": "cheatsheet-wireshark.html",
    }
    if clean in exact:
        return exact[clean]
    basename = Path(clean).name
    by_name = {
        "README.md": "start-here.html",
        "SYLLABUS.md": "syllabus.html",
        "PROGRESS.md": "progress.html",
        "glossary.md": "glossary.html",
        "01-network-foundations.md": "lesson-01.html",
        "02-security-fundamentals.md": "lesson-02.html",
        "lab-01-network-basics.md": "lab-01.html",
        "lab-02-threat-model.md": "lab-02.html",
        "daily-log.md": "notes-daily-log.html",
        "weekly-review.md": "notes-weekly-review.html",
        "lab-writeup.md": "notes-lab-writeup.html",
        "networking.md": "cheatsheet-networking.html",
        "linux.md": "cheatsheet-linux.html",
        "git.md": "cheatsheet-git.html",
        "wireshark.md": "cheatsheet-wireshark.html",
        "DESIGN.md": "capstone.html",
        "learn.md": "resources.html",
    }
    if basename in by_name:
        return by_name[basename]
    if clean.startswith("translations/"):
        return f"{UPSTREAM_URL}/blob/main/{clean}"
    return href


def rewrite_links(html: str) -> str:
    def repl(match: re.Match) -> str:
        href = html_lib.unescape(match.group(1))
        new = map_link(href)
        extra = ""
        if new.startswith("http"):
            extra = ' target="_blank" rel="noopener noreferrer"'
        elif new.startswith("files/"):
            extra = " download"
        return f'href="{html_lib.escape(new)}"{extra}'

    return re.sub(r'href="([^"]*)"', repl, html)


def wrap_tables(html: str) -> str:
    return html.replace("<table>", '<div class="table-wrap"><table>').replace(
        "</table>", "</table></div>"
    )


def add_code_labels(html: str) -> str:
    html = re.sub(
        r'<pre><code class="language-([^"]+)">',
        r'<pre data-lang="\1"><code class="language-\1">',
        html,
    )
    return html.replace("<pre><code>", '<pre data-lang="text"><code>')


def calloutize(html: str) -> str:
    labels = "|".join(re.escape(label) for label in FIELD_LABELS)
    pattern = re.compile(rf"<p><strong>({labels}):</strong>(.*?)</p>", re.S)

    def repl(match: re.Match) -> str:
        label = match.group(1)
        extra = ""
        if label == "Checkpoint":
            extra = " fieldnote--check"
        elif label in {"Time", "Scope", "Deliverable", "Safety check"}:
            extra = " fieldnote--meta"
        return (
            f'<p class="fieldnote{extra}"><strong>{label}:</strong>'
            f"{match.group(2)}</p>"
        )

    return pattern.sub(repl, html)

MODULES, SYLLABUS_INTRO = parse_modules()
PROGRESS = parse_progress(MODULES)


def esc(value: str) -> str:
    return html_lib.escape(value, quote=True)


def url_for(slug: str) -> str:
    return "index.html" if slug == "index" else f"{slug}.html"


def meta_chips(items: list[str]) -> str:
    return "".join(f'<span class="meta-chip">{esc(item)}</span>' for item in items)


def nav_link(slug: str, label: str, active: str) -> str:
    cls = " is-active" if slug == active else ""
    current = ' aria-current="page"' if slug == active else ""
    return (
        f'<a class="nav-link{cls}" href="{url_for(slug)}"{current}>'
        f"<span>{label}</span></a>"
    )


def sidebar_html(active: str) -> str:
    module_active = active.startswith("module-") or active == "modules"
    module_links = []
    for module in MODULES:
        cls = " is-active" if active == module.slug else ""
        current = ' aria-current="page"' if active == module.slug else ""
        ready = module.n in CONTENT_STATUS
        dot = '<span class="nav-module__dot" aria-label="Lesson and lab ready" title="Lesson and lab ready"></span>' if ready else ''
        module_links.append(
            f'<a class="nav-module{cls}" href="{module.slug}.html"{current}>'
            f'<span class="nav-module__num">{module.n:02d}</span>'
            f"<span>{esc(module.title)}</span>{dot}</a>"
        )
    return f"""
<aside class="sidebar" id="sidebar" aria-label="Course navigation">
  <div class="sidebar__top">
    <a class="brand" href="index.html" aria-label="Cyber Journey home">
      <span class="brand__mark" aria-hidden="true">
        <svg viewBox="0 0 64 64"><rect width="64" height="64" rx="6" fill="none"/><path d="M15 45V21h9l8 13 8-13h9v24" fill="none" stroke="currentColor" stroke-width="4"/><circle cx="49" cy="16" r="4" fill="var(--signal)"/></svg>
      </span>
      <span class="brand__text"><strong>CYBER JOURNEY</strong><small>90-day field manual</small></span>
    </a>
    <button class="icon-btn sidebar__close" id="nav-close" type="button" aria-label="Close navigation">
      <svg class="icon" aria-hidden="true"><use href="#i-close"/></svg>
    </button>
  </div>

  <nav class="sidebar__nav" aria-label="Sections">
    <div class="nav-group">
      <p class="nav-label">Overview</p>
      {nav_link("index", "Mission Control", active)}
      {nav_link("start-here", "Start Here", active)}
      {nav_link("roadmap", "90-Day Path", active)}
    </div>

    <div class="nav-group">
      <p class="nav-label">Curriculum</p>
      {nav_link("syllabus", "Syllabus", active)}
      {nav_link("modules", "All modules", active)}
      <details class="nav-modules" {"open" if module_active else ""}>
        <summary><span>Modules</span><span class="nav-modules__count">10</span></summary>
        <div class="nav-modules__list">{"".join(module_links)}</div>
      </details>
    </div>

    <div class="nav-group">
      <p class="nav-label">Field work</p>
      {nav_link("lesson-01", "Lesson 01", active)}
      {nav_link("lab-01", "Lab 01", active)}
      {nav_link("lesson-02", "Lesson 02", active)}
      {nav_link("lab-02", "Lab 02", active)}
      {nav_link("capstone", "Capstone: MiniSOC", active)}
    </div>

    <div class="nav-group">
      <p class="nav-label">Track</p>
      {nav_link("progress", "Progress", active)}
      {nav_link("notes", "Notes templates", active)}
    </div>

    <div class="nav-group">
      <p class="nav-label">Reference</p>
      {nav_link("cheatsheets", "Cheatsheets", active)}
      {nav_link("glossary", "Glossary", active)}
      {nav_link("resources", "Resources", active)}
    </div>
  </nav>

  <div class="sidebar__progress">
    <div class="meter-row meter-row--dark">
      <span>Course days</span><span id="side-progress-count">0 / 90</span>
    </div>
    <div class="meter meter--dark"><span id="side-progress-bar"></span></div>
    <a class="sidebar__progress-link" href="progress.html">Open tracker
      <svg class="icon" aria-hidden="true"><use href="#i-arrow-right"/></svg>
    </a>
  </div>

  <div class="sidebar__foot">
    <span>STUDY ETHICALLY</span>
    <span>No unauthorized targets</span>
  </div>
</aside>
"""


def topbar_html(section_label: str) -> str:
    return f"""
<header class="topbar">
  <button class="icon-btn menu-btn" id="nav-toggle" type="button" aria-label="Open navigation" aria-expanded="false" aria-controls="sidebar">
    <svg class="icon" aria-hidden="true"><use href="#i-menu"/></svg>
  </button>
  <div class="topbar__context">
    <span class="topbar__label">Field manual</span>
    <span class="topbar__divider" aria-hidden="true">/</span>
    <span class="topbar__page">{esc(section_label)}</span>
  </div>
  <div class="topbar__actions">
    <button class="search-trigger" id="search-open" type="button" aria-label="Search the manual">
      <svg class="icon" aria-hidden="true"><use href="#i-search"/></svg>
      <span>Search the manual</span><kbd>/</kbd>
    </button>
    <button class="icon-btn" id="theme-toggle" type="button" aria-label="Switch to night mode">
      <svg class="icon icon--sun" aria-hidden="true"><use href="#i-sun"/></svg>
      <svg class="icon icon--moon" aria-hidden="true"><use href="#i-moon"/></svg>
    </button>
    <a class="icon-btn" href="{REPO_URL}" target="_blank" rel="noopener noreferrer" aria-label="Open the GitHub repository">
      <svg class="icon" aria-hidden="true"><use href="#i-github"/></svg>
    </a>
  </div>
</header>
"""


def footer_html() -> str:
    year = date.today().year
    return f"""
<footer class="footer">
  <div class="footer__grid">
    <div class="footer__brand">
      <span class="label">Cyber Journey</span>
      <p>A 90-day cybersecurity field manual built on the <a href="{UPSTREAM_URL}" target="_blank" rel="noopener noreferrer">90DaysOfCyberSecurity</a> roadmap.</p>
      <p class="footer__fine">Open source learning project · site generated from Markdown · {BUILD_MONTH}</p>
    </div>
    <div class="footer__links">
      <span class="label">Manual</span>
      <a href="start-here.html">Start here</a>
      <a href="roadmap.html">90-day path</a>
      <a href="progress.html">Progress</a>
      <a href="resources.html">Resources</a>
    </div>
    <div class="footer__links">
      <span class="label">Build</span>
      <a href="lesson-01.html">Lesson 01</a>
      <a href="lab-01.html">Lab 01</a>
      <a href="capstone.html">MiniSOC</a>
      <a href="{REPO_URL}" target="_blank" rel="noopener noreferrer">Source repo</a>
      <a href="https://github.com/Tauseef666-ctrl/cybersec-hub" target="_blank" rel="noopener noreferrer">CyberSec Hub</a>
    </div>
  </div>
  <div class="footer__bottom">
    <p>Study ethically. Only test systems you own or have written permission to test.</p>
    <p>Roadmap content MIT © farhanashrafdev · Cyber Journey site and original materials © {year}</p>
  </div>
</footer>
"""


SEARCH_DIALOG = """
<dialog class="search-dialog" id="search-dialog" aria-labelledby="search-title">
  <div class="search-dialog__head">
    <svg class="icon" aria-hidden="true"><use href="#i-search"/></svg>
    <label class="sr-only" id="search-title" for="search-input">Search the field manual</label>
    <input id="search-input" type="search" placeholder="Search lessons, modules, days…" autocomplete="off" spellcheck="false" role="combobox" aria-controls="search-results" aria-expanded="true" aria-autocomplete="list">
    <button class="icon-btn" id="search-close" type="button" aria-label="Close search">
      <svg class="icon" aria-hidden="true"><use href="#i-close"/></svg>
    </button>
  </div>
  <div class="search-results" id="search-results" role="listbox" aria-label="Search results"></div>
  <p class="search-empty" id="search-empty" hidden>No results. Try “DNS”, “port scan”, or “capstone”.</p>
  <div class="search-dialog__foot">
    <span><kbd>Up</kbd><kbd>Down</kbd> navigate</span>
    <span><kbd>Enter</kbd> open</span>
    <span><kbd>Esc</kbd> close</span>
  </div>
</dialog>
"""


def page_shell(
    *,
    title: str,
    description: str,
    body: str,
    slug: str,
    section_label: str,
    page_class: str = "page-doc",
) -> str:
    canonical = BASE_URL + ("" if slug == "index" else f"{slug}.html")
    base = (TEMPLATES / "base.html").read_text(encoding="utf-8")
    replacements = {
        "@@TITLE@@": esc(title),
        "@@DESCRIPTION@@": esc(description),
        "@@CANONICAL@@": esc(canonical),
        "@@PAGE_CLASS@@": page_class,
        "@@SECTION@@": esc(section_label),
        "@@SIDEBAR@@": sidebar_html(slug),
        "@@TOPBAR@@": topbar_html(section_label),
        "@@BODY@@": body,
        "@@FOOTER@@": footer_html(),
        "@@SEARCH@@": SEARCH_DIALOG,
    }
    for token, value in replacements.items():
        base = base.replace(token, value)
    return base


def page_header(
    *,
    title: str,
    lede: str,
    group: str,
    crumb_label: str,
    meta: list[str],
) -> str:
    return f"""
<header class="page-head">
  <nav class="breadcrumb" aria-label="Breadcrumb">
    <a href="index.html">Mission Control</a><span>/</span><span>{esc(group)}</span><span>/</span><span aria-current="page">{esc(crumb_label)}</span>
  </nav>
  <h1>{esc(title)}</h1>
  <p class="page-lede">{esc(lede)}</p>
  <div class="page-meta">{meta_chips(meta)}</div>
</header>
"""


def page_toc(toc_html: str) -> str:
    if not toc_html:
        return ""
    return f"""
<aside class="page-toc" aria-label="On this page">
  <span class="label">On this page</span>
  {toc_html}
</aside>
"""

PAGE_ORDER: list[dict] = []
PAGE_HTML: dict[str, tuple[str, str, str]] = {}
SEARCH_DOCS: list[dict] = []


def add_search(
    *,
    slug: str,
    title: str,
    group: str,
    description: str,
    text: str,
) -> None:
    cleaned = re.sub(r"```[a-zA-Z0-9_-]*", " ", text)
    cleaned = re.sub(r"<[^>]+>", " ", cleaned)
    cleaned = plain_text(cleaned)
    SEARCH_DOCS.append(
        {
            "title": title,
            "group": group,
            "url": url_for(slug),
            "description": description,
            "text": cleaned[:8000],
        }
    )


def source_link(source_rel: str) -> str:
    return (
        f'<p class="source-link">Source: '
        f'<a href="{REPO_URL}/blob/main/{source_rel}" target="_blank" rel="noopener noreferrer">'
        f"{esc(source_rel)}</a></p>"
    )


def pager_html(slug: str) -> str:
    index = next((i for i, page in enumerate(PAGE_ORDER) if page["slug"] == slug), -1)
    if index == -1:
        return ""
    prev_page = PAGE_ORDER[index - 1] if index > 0 else None
    next_page = PAGE_ORDER[index + 1] if index + 1 < len(PAGE_ORDER) else None
    parts = []
    if prev_page:
        parts.append(
            f'<a class="pager__item pager__item--prev" href="{prev_page["slug"]}.html">'
            f'<span class="label">Previous</span><strong>{esc(prev_page["nav_title"])}</strong></a>'
        )
    if next_page:
        parts.append(
            f'<a class="pager__item pager__item--next" href="{next_page["slug"]}.html">'
            f'<span class="label">Next</span><strong>{esc(next_page["nav_title"])}</strong></a>'
        )
    if not parts:
        return ""
    return f'<nav class="pager" aria-label="Page navigation">{"".join(parts)}</nav>'


def render_doc_page(
    *,
    slug: str,
    title: str,
    group: str,
    section_label: str,
    source_rel: str,
    body_md: str,
    description: str,
    meta: list[str],
    extra_html: str = "",
    page_class: str = "page-doc",
) -> str:
    body_md = task_lists(body_md)
    rendered, tokens = render_markdown(body_md)
    rendered = rewrite_links(rendered)
    rendered = calloutize(rendered)
    rendered = wrap_tables(rendered)
    rendered = add_code_labels(rendered)
    toc_html = render_toc(tokens)
    content_class = "content-grid" if toc_html else "content-grid content-grid--no-toc"
    body = (
        page_header(
            title=title,
            lede=description,
            group=group,
            crumb_label=title,
            meta=meta,
        )
        + f'<div class="{content_class}">'
        + f'<article class="prose">{rendered}</article>'
        + page_toc(toc_html)
        + "</div>"
        + extra_html
        + pager_html(slug)
        + source_link(source_rel)
    )
    PAGE_HTML[slug] = (title, group, body)
    add_search(
        slug=slug,
        title=title,
        group=group,
        description=description,
        text=source_rel + "\n" + body_md,
    )
    return page_shell(
        title=title,
        description=description,
        body=body,
        slug=slug,
        section_label=section_label,
        page_class=page_class,
    )



CONTENT_STATUS = {
    1: {"lesson": "lesson-01.html", "lab": "lab-01.html", "label": "Lesson + Lab ready"},
    2: {"lesson": "lesson-02.html", "lab": "lab-02.html", "label": "Lesson + Lab ready"},
}
def build_home() -> str:
    manifest_rows = []
    for i, module in enumerate(MODULES):
        manifest_rows.append(
            f'<li style="--i:{i}"><a class="manifest__row" href="{module.slug}.html" '
            f'data-module="{module.n}" data-start="{module.start}" data-end="{module.end}">'
            f'<span class="manifest__num">{module.n:02d}</span>'
            f'<span class="manifest__title">{esc(module.title)}</span>'
            f'<span class="manifest__days">{module.day_range}</span>'
            f'<span class="manifest__state" data-module-status>Not started</span></a></li>'
        )

    route_rows = []
    for module in MODULES:
        route_rows.append(
            f'<a class="route-row" href="{module.slug}.html" data-module="{module.n}" '
            f'data-start="{module.start}" data-end="{module.end}">'
            f'<span class="route-row__num">{module.n:02d}</span>'
            f'<span class="route-row__title"><strong>{esc(module.title)}</strong>'
            f'<small>{esc(module.question)}</small></span>'
            f'<span class="route-row__days">{module.day_range}</span>'
            f'<span class="route-row__status" data-module-status>Not started</span>'
            f'<svg class="icon route-row__arrow" aria-hidden="true"><use href="#i-arrow-right"/></svg></a>'
        )

    signal_ticks = "".join(
        f'<span class="signal__tick{" signal__tick--ten" if day % 10 == 0 else ""}" '
        f'data-signal-day="{day}"></span>'
        for day in range(1, 91)
    )
    template = (TEMPLATES / "home.html").read_text(encoding="utf-8")
    body = (
        template.replace("@@MANIFEST@@", "".join(manifest_rows))
        .replace("@@PATH_ROWS@@", "".join(route_rows))
        .replace("@@SIGNAL@@", signal_ticks)
    )
    PAGE_HTML["index"] = (
        "Mission Control",
        "Overview",
        "<p>A 90-day cybersecurity field manual. Ten modules, one MiniSOC capstone, "
        "and a progress tracker that lives in your browser.</p>",
    )
    add_search(
        slug="index",
        title="Mission Control",
        group="Overview",
        description="A 90-day cybersecurity field manual with ten modules, one capstone and a local progress tracker.",
        text="Cyber Journey 90-day field manual networking security Linux Python traffic analysis Git ELK cloud review hacking career MiniSOC capstone progress",
    )
    return page_shell(
        title="A 90-day cybersecurity field manual",
        description="A 90-day cybersecurity field manual for networking, Linux, Python, traffic analysis, and the MiniSOC capstone.",
        body=body,
        slug="index",
        section_label="Mission Control",
        page_class="page-home",
    )


def build_modules_index() -> str:
    rows = []
    for module in MODULES:
        cs = CONTENT_STATUS.get(module.n)
        content = (
            '<span class="status-chip status-chip--ready">Lesson + lab ready</span>'
            if cs else
            '<span class="status-chip status-chip--queued">Field work queued</span>'
        )
        rows.append(
            f'<a class="module-row" href="{module.slug}.html" data-module="{module.n}" '
            f'data-start="{module.start}" data-end="{module.end}">'
            f'<span class="module-row__num">{module.n:02d}</span>'
            f'<span class="module-row__body"><strong>{esc(module.title)}</strong>'
            f'<small>{esc(module.question)}</small>{content}</span>'
            f'<span class="module-row__days">{module.day_range}</span>'
            f'<span class="module-row__artifact">{esc(module.artifact)}</span>'
            f'<span class="module-row__status" data-module-status>Not started</span>'
            f'<svg class="icon module-row__arrow" aria-hidden="true"><use href="#i-arrow-right"/></svg></a>'
        )
    template = (TEMPLATES / "modules.html").read_text(encoding="utf-8")
    body = template.replace("@@MODULE_ROWS@@", "".join(rows))
    PAGE_HTML["modules"] = (
        "The 10 modules",
        "Curriculum",
        "<p>Networking, Security, Linux, Python, Traffic Analysis, Git, ELK, Cloud, "
        "Review and Hacking, Career. Each module ends with a checkpoint and a piece of MiniSOC.</p>",
    )
    add_search(
        slug="modules",
        title="The 10 modules",
        group="Curriculum",
        description="The full module index with focus questions, day ranges and capstone artifacts.",
        text=" ".join(
            f"Module {m.n} {m.title} {m.question} {m.goal} {m.artifact} days {m.days}"
            for m in MODULES
        ),
    )
    return page_shell(
        title="The 10 modules",
        description="The full 10-module curriculum: networking, security, Linux, Python, traffic analysis, Git, ELK, cloud, review and hacking, and career.",
        body=body,
        slug="modules",
        section_label="Curriculum",
        page_class="page-index",
    )


def build_roadmap() -> str:
    phases = []
    for module in MODULES:
        group = next(
            (
                g
                for g in PROGRESS["groups"]
                if any(module.start <= day["n"] <= module.end for day in g["days"])
            ),
            None,
        )
        days = [day for day in PROGRESS["days"] if module.start <= day["n"] <= module.end]
        day_items = "".join(
            f'<li><span class="phase__day-num">Day {day["n"]:02d}</span>'
            f'<span>{inline_code(day["label"])}</span></li>'
            for day in days
        )
        group_name = group["name"] if group else f"Phase {module.n}"
        phases.append(
            f'<article class="phase" data-module="{module.n}" data-start="{module.start}" data-end="{module.end}">'
            f'<div class="phase__marker"><span>{module.n:02d}</span></div>'
            f'<div class="phase__body">'
            f'<div class="phase__meta"><span>{esc(group_name)}</span><span>{module.day_range} days</span></div>'
            f'<h2><a href="{module.slug}.html">{esc(module.title)}</a></h2>'
            f'<p class="phase__question">{esc(module.question)}</p>'
            f'<p class="phase__goal">{esc(module.goal)}</p>'
            f'<p class="phase__artifact"><span class="label">Artifact</span> {esc(module.artifact)}</p>'
            f'<details class="phase__days"><summary>{len(days)} daily steps</summary><ol>{day_items}</ol></details>'
            f'<a class="text-link" href="{module.slug}.html">Open module <svg class="icon" aria-hidden="true"><use href="#i-arrow-right"/></svg></a>'
            f'</div></article>'
        )
    template = (TEMPLATES / "roadmap.html").read_text(encoding="utf-8")
    body = template.replace("@@PHASES@@", "".join(phases))
    PAGE_HTML["roadmap"] = (
        "The 90-day path",
        "Overview",
        "<p>Ten phases from networking to career, with daily steps, artifacts and the MiniSOC build.</p>",
    )
    add_search(
        slug="roadmap",
        title="The 90-day path",
        group="Overview",
        description="The full 90-day path with ten phases, daily topics, capstone artifacts and career days.",
        text=" ".join(
            [f"Module {m.n} {m.title} {m.goal} {m.artifact}" for m in MODULES]
            + [f"Day {day['n']} {day['label']}" for day in PROGRESS["days"]]
        ),
    )
    return page_shell(
        title="The 90-day path",
        description="The full 90-day cybersecurity path: 10 phases, daily topics, capstone artifacts and career days.",
        body=body,
        slug="roadmap",
        section_label="90-Day Path",
        page_class="page-index",
    )

def group_heading(name: str) -> tuple[str, str]:
    match = re.match(r"(.+?) \(Days ([^)]+)\)", name)
    if match:
        return match.group(1), match.group(2)
    return name, ""


def check_item(day: dict, with_link: bool = True) -> str:
    module = next((m for m in MODULES if m.slug == day["module"]), None)
    link = ""
    if with_link and module:
        link = (
            f'<a class="check-item__link" href="{module.slug}.html" '
            f'aria-label="Open Module {module.n:02d}: {esc(module.title)}">'
            f'<svg class="icon" aria-hidden="true"><use href="#i-arrow-up-right"/></svg></a>'
        )
    return (
        f'<div class="check-item">'
        f'<input type="checkbox" id="{day["id"]}" data-progress-id="{day["id"]}">'
        f'<label for="{day["id"]}"><span class="check-item__box" aria-hidden="true"></span>'
        f'<span class="check-item__day">Day {day["n"]:02d}</span>'
        f'<span class="check-item__text">{inline_code(day["label"])}</span></label>'
        f"{link}</div>"
    )


def build_progress_page() -> str:
    sections = []
    for group in PROGRESS["groups"]:
        title, group_days = group_heading(group["name"])
        days = group["days"]
        items = "".join(check_item(day) for day in days)
        sections.append(
            f'<section class="check-phase" data-group="{esc(group["name"])}">'
            f'<div class="check-phase__head"><h2>{esc(title)}</h2>'
            f'<span class="check-phase__count" data-group-count>0 / {len(days)}</span></div>'
            f'<p class="check-phase__meta">Days {esc(group_days)}</p>'
            f'<div class="meter"><span data-group-bar></span></div>'
            f'<div class="checklist">{items}</div></section>'
        )

    capstone_items = []
    for item in PROGRESS["capstone"]:
        capstone_items.append(
            f'<div class="check-item check-item--capstone">'
            f'<input type="checkbox" id="{item["id"]}" data-progress-id="{item["id"]}">'
            f'<label for="{item["id"]}"><span class="check-item__box" aria-hidden="true"></span>'
            f'<span class="check-item__day">{item["mid"]}</span>'
            f'<span class="check-item__text">{inline_code(item["label"])}</span></label>'
            f'<a class="check-item__link" href="capstone.html" aria-label="Open the capstone brief">'
            f'<svg class="icon" aria-hidden="true"><use href="#i-arrow-up-right"/></svg></a></div>'
        )
    template = (TEMPLATES / "progress.html").read_text(encoding="utf-8")
    body = (
        template.replace("@@PROGRESS_SECTIONS@@", "".join(sections))
        .replace("@@CAPSTONE_ITEMS@@", "".join(capstone_items))
    )
    PAGE_HTML["progress"] = (
        "Progress tracker",
        "Track",
        "<p>Track the 90 core days, 5 career days and 10 capstone milestones. "
        "Progress is stored only in this browser.</p>",
    )
    add_search(
        slug="progress",
        title="Progress tracker",
        group="Track",
        description="Track the 90 core days, five career days and ten MiniSOC milestones in your browser.",
        text="progress tracker local storage export import reset "
        + " ".join(f"Day {day['n']} {day['label']}" for day in PROGRESS["days"])
        + " "
        + " ".join(f"{item['mid']} {item['label']}" for item in PROGRESS["capstone"]),
    )
    return page_shell(
        title="Progress tracker",
        description="Track your 90-day cybersecurity path, career days and MiniSOC milestones. Stored locally in your browser.",
        body=body,
        slug="progress",
        section_label="Progress",
        page_class="page-index",
    )


def build_resources() -> str:
    raw = (ROOT / "learn.md").read_text(encoding="utf-8")
    body_md = strip_first_h1(raw)
    translations = [
        ("Arabic / العربية", "arabic"),
        ("Chinese / 中文", "chinese"),
        ("French / Français", "french"),
        ("Hindi / हिंदी", "hindi"),
        ("Portuguese / Português", "portuguese"),
        ("Russian / Русский", "russian"),
        ("Spanish / Español", "spanish"),
    ]
    translation_links = "\n".join(
        f"- [{label}]({UPSTREAM_URL}/blob/main/translations/{folder}/README.md)"
        for label, folder in translations
    )
    body_md += f"""

## Go further with CyberSec Hub

Want a bigger library beyond this 90-day path? CyberSec Hub is the companion learning
hub for cybersecurity and developer learning.

- [CyberSec Hub website](https://cybersec-hub-website.netlify.app/)
- [CyberSec Hub on GitHub](https://github.com/Tauseef666-ctrl/cybersec-hub)

Use Cyber Journey for the structured day-by-day path. Use CyberSec Hub to explore more
topics and keep building.

## Roadmap foundation & translations

Cyber Journey follows a 90-day roadmap structure inspired by the open-source
90DaysOfCyberSecurity project. The original roadmap and community translations are
credited below.

{translation_links}

## Credits & license

- Roadmap structure and original resource inspiration: [90DaysOfCyberSecurity]({UPSTREAM_URL})
  by farhanashrafdev (MIT). See the [upstream license]({UPSTREAM_URL}/blob/main/License.md).
- Cyber Journey lessons, labs, study tools, capstone, and site: MIT — see the
  [license](https://github.com/Tauseef666-ctrl/cyber-journey/blob/main/License.md).

> Study ethically. Only test systems you own or have written permission to test.
"""
    return render_doc_page(
        slug="resources",
        title="Resources",
        group="Reference",
        section_label="Resources",
        source_rel="learn.md",
        body_md=body_md,
        description="The reading list, courses, labs and credits behind the 90-day plan.",
        meta=["Reference", "External links", "MIT licensed"],
    )


def build_404() -> str:
    body = (TEMPLATES / "404.html").read_text(encoding="utf-8")
    return page_shell(
        title="Signal lost",
        description="That page is not in the field manual.",
        body=body,
        slug="404",
        section_label="404",
        page_class="page-404",
    )

MODULE_RESOURCES: dict[int, list[tuple[str, str, str]]] = {
    1: [
        ("Professor Messer — Network+ N10-009", "https://www.youtube.com/playlist?list=PLG49S3nxzAnl_tQe3kvnmeMid0mjF8Le8", "Video course"),
        ("CompTIA Network+ exam objectives", "https://www.comptia.org/certifications/network", "Reference"),
        ("Cloudflare Learning Center — networking", "https://www.cloudflare.com/learning/", "Reference"),
    ],
    2: [
        ("Professor Messer — Security+ SY0-701", "https://www.youtube.com/playlist?list=PLG49S3nxzAnl4QDVqK-hOnoqcSKEIDDuv", "Video course"),
        ("Pete Zerger — Security+ SY0-701", "https://www.youtube.com/playlist?list=PL7XJSuT7Dq_UDJgYoQGIW9viwM5hc4C7n", "Alternative course"),
        ("NIST Cybersecurity Framework", "https://www.nist.gov/cyberframework", "Reference"),
    ],
    3: [
        ("Linux Journey", "https://linuxjourney.com/", "Interactive course"),
        ("Cisco — Linux Unhatched", "https://www.netacad.com/courses/linux-unhatched", "Course"),
        ("LabEx free Linux labs", "https://labex.io/free-labs/linux", "Hands-on labs"),
    ],
    4: [
        ("freeCodeCamp — Learn Python", "https://www.youtube.com/watch?v=rfscVS0vtbw", "Video course"),
        ("The Python Tutorial", "https://docs.python.org/3/tutorial/", "Reference"),
        ("Real Python", "https://realpython.com/", "Tutorials"),
        ("HackerRank Python", "https://www.hackerrank.com/domains/python", "Practice"),
    ],
    5: [
        ("Wireshark educational content", "https://www.wireshark.org/#educationalContent", "Course"),
        ("Wireshark tutorial — Guru99", "https://www.guru99.com/wireshark-tutorial.html", "Tutorial"),
        ("tcpdump tutorial — Daniel Miessler", "https://danielmiessler.com/study/tcpdump/", "Reference"),
        ("Suricata quickstart", "https://docs.suricata.io/en/latest/quickstart.html", "Tool docs"),
    ],
    6: [
        ("Learn Git Branching", "https://learngitbranching.js.org/", "Interactive lab"),
        ("Git Immersion", "http://gitimmersion.com", "Tutorial"),
        ("Git reference manual", "https://git-scm.com/docs", "Reference"),
    ],
    7: [
        ("Complete guide to the ELK stack", "https://logz.io/learn/complete-guide-elk-stack/", "Guide"),
        ("Elastic Stack — get started", "https://www.elastic.co/docs/get-started", "Official docs"),
    ],
    8: [
        ("Google Cloud — getting started", "https://cloud.google.com/getting-started/", "Cloud path"),
        ("AWS — getting started", "https://aws.amazon.com/getting-started/", "Cloud path"),
        ("Azure Fundamentals", "https://learn.microsoft.com/en-us/training/azure/", "Cloud path"),
        ("GitHub Pages documentation", "https://docs.github.com/en/pages", "Deployment"),
    ],
    9: [
        ("TryHackMe", "https://tryhackme.com", "Guided labs"),
        ("Hack The Box", "https://www.hackthebox.com", "Practice labs"),
        ("VulnHub", "https://www.vulnhub.com", "Local targets"),
        ("OWASP Top 10", "https://owasp.org/www-project-top-ten/", "Reference"),
        ("MITRE ATT&CK", "https://attack.mitre.org/", "Reference"),
    ],
    10: [
        ("CyberSeek career pathways", "https://www.cyberseek.org/pathway.html", "Career map"),
        ("Killer cyber resume", "https://bowtiedcyber.substack.com/p/killer-cyber-resume-part-ii", "Template"),
        ("career-ops", "https://github.com/career-ops-hq/career-ops", "Job-search tool"),
    ],
}

MODULE_CAPSTONE: dict[int, str] = {
    1: "The network baseline that makes “normal” measurable.",
    2: "The threat model that decides which detections are worth building.",
    3: "`collect.sh` — timestamped evidence from a live Linux host.",
    4: "`parse_logs.py` and `detect.py` — normalization and R01–R08.",
    5: "`pcap_summary.py` and the traffic detections.",
    6: "A clean repository with branches, tags and releases.",
    7: "The dashboard views built from alerts and events.",
    8: "A deployed, read-only demo with synthetic data.",
    9: "Five validated simulations and the incident report.",
    10: "README, demo script, resume bullets and STAR stories.",
}


def split_fields(markdown_text: str) -> dict[str, str]:
    matches = list(re.finditer(r"(?:^|\n)\*\*([^*\n]+):\*\*\s*", markdown_text))
    fields: dict[str, str] = {}
    for i, match in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(markdown_text)
        value = markdown_text[match.end():end].strip()
        value = re.sub(r"\n---\s*$", "", value).strip()
        fields[match.group(1).strip().lower()] = value
    return fields


def mini_md(markdown_text: str) -> str:
    if not markdown_text:
        return ""
    rendered, _ = render_markdown(markdown_text)
    rendered = rewrite_links(rendered)
    paragraph = re.fullmatch(r"<p>(.*)</p>", rendered.strip(), re.S)
    if paragraph:
        return paragraph.group(1)
    return rendered


def module_days(module: Module) -> list[dict]:
    return [day for day in PROGRESS["days"] if module.start <= day["n"] <= module.end]


def module_pager(module: Module) -> str:
    prev_module = next((m for m in MODULES if m.n == module.n - 1), None)
    next_module = next((m for m in MODULES if m.n == module.n + 1), None)
    parts = []
    if prev_module:
        parts.append(
            f'<a class="pager__item pager__item--prev" href="{prev_module.slug}.html">'
            f'<span class="label">Previous module</span>'
            f'<strong>{prev_module.n:02d} · {esc(prev_module.title)}</strong></a>'
        )
    if next_module:
        parts.append(
            f'<a class="pager__item pager__item--next" href="{next_module.slug}.html">'
            f'<span class="label">Next module</span>'
            f'<strong>{next_module.n:02d} · {esc(next_module.title)}</strong></a>'
        )
    else:
        parts.append(
            '<a class="pager__item pager__item--next" href="capstone.html">'
            '<span class="label">Next</span><strong>Assemble the MiniSOC capstone</strong></a>'
        )
    if not prev_module:
        parts.insert(
            0,
            '<a class="pager__item pager__item--prev" href="modules.html">'
            '<span class="label">All modules</span><strong>The 10-module index</strong></a>',
        )
    return f'<nav class="pager" aria-label="Module navigation">{"".join(parts)}</nav>'


def build_syllabus_page() -> str:
    intro_md = strip_first_h1(SYLLABUS_INTRO)
    intro_md = re.sub(r"\n---\s*$", "", intro_md).strip()
    intro_html, _ = render_markdown(intro_md)
    intro_html = wrap_tables(rewrite_links(intro_html))

    entries = []
    search_text = [intro_md]
    for module in MODULES:
        fields = split_fields(module.body)
        concepts = mini_md(fields.get("concepts", ""))
        checkpoint = mini_md(fields.get("checkpoint", ""))
        lab = mini_md(fields.get("lab", ""))
        search_text.append(
            f"Module {module.n} {module.title} {module.goal} "
            f"{fields.get('concepts', '')} {fields.get('checkpoint', '')}"
        )
        entries.append(
            f'<article class="syllabus-entry" data-module="{module.n}" '
            f'data-start="{module.start}" data-end="{module.end}">'
            f'<div class="syllabus-entry__head">'
            f'<span class="syllabus-entry__num">{module.n:02d}</span>'
            f'<div class="syllabus-entry__title">'
            f'<p class="mono">Days {module.day_range} · {esc(module.tag or "Module")}</p>'
            f'<h2><a href="{module.slug}.html">{esc(module.title)}</a></h2>'
            f'<p>{esc(module.goal)}</p></div>'
            f'<span class="status-pill" data-module-status>Not started</span>'
            f'</div>'
            f'<div class="syllabus-entry__body">'
            f'<div class="syllabus-field"><span class="label">Concepts</span>'
            f'<div>{concepts}</div></div>'
            f'<div class="syllabus-field"><span class="label">Lab</span>'
            f'<div>{lab}</div></div>'
            f'<div class="syllabus-field syllabus-field--check"><span class="label">Checkpoint</span>'
            f'<div>{checkpoint}</div></div>'
            f'</div>'
            f'<div class="syllabus-entry__foot">'
            f'<span><span class="label">Artifact</span> {esc(module.artifact)}</span>'
            f'<a class="text-link" href="{module.slug}.html">Open module '
            f'<svg class="icon" aria-hidden="true"><use href="#i-arrow-right"/></svg></a>'
            f"</div></article>"
        )

    body = (
        page_header(
            title="The syllabus",
            lede="The whole 10-module path in one place: what each module asks, the concepts it "
            "covers, its lab, its checkpoint and the piece of MiniSOC it produces.",
            group="Curriculum",
            crumb_label="Syllabus",
            meta=["10 modules", "95 days", "1 capstone"],
        )
        + f'<div class="syllabus-intro prose prose--wide">{intro_html}</div>'
        + '<div class="syllabus-list">'
        + "".join(entries)
        + "</div>"
        + """
<section class="closing closing--compact">
  <p class="closing__line">The syllabus is the map.</p>
  <h2>The field notes and labs are the trip.</h2>
  <div class="closing__actions">
    <a class="btn btn--paper" href="module-01-networking.html">Open Module 01 <svg class="icon" aria-hidden="true"><use href="#i-arrow-right"/></svg></a>
    <a class="text-link text-link--paper" href="progress.html">Open the tracker <svg class="icon" aria-hidden="true"><use href="#i-arrow-right"/></svg></a>
  </div>
</section>
"""
        + pager_html("syllabus")
        + source_link("journey/SYLLABUS.md")
    )
    PAGE_HTML["syllabus"] = (
        "The syllabus",
        "Curriculum",
        "<p>The whole 10-module path: concepts, labs, checkpoints and capstone artifacts.</p>",
    )
    add_search(
        slug="syllabus",
        title="The syllabus",
        group="Curriculum",
        description="All ten modules with concepts, labs, checkpoints and capstone artifacts.",
        text="\n".join(search_text),
    )
    return page_shell(
        title="The syllabus",
        description="The complete 10-module cybersecurity syllabus: networking, security, Linux, Python, traffic, Git, ELK, cloud, review and career.",
        body=body,
        slug="syllabus",
        section_label="Syllabus",
        page_class="page-index",
    )


def build_module_page(module: Module) -> str:
    fields = split_fields(module.body)
    body_html, _ = render_markdown(module.body)
    body_html = rewrite_links(body_html)
    body_html = calloutize(body_html)
    body_html = wrap_tables(body_html)
    body_html = add_code_labels(body_html)

    days = module_days(module)
    day_items = "".join(check_item(day, with_link=False) for day in days)
    artifacts = MODULE_RESOURCES.get(module.n, [])
    resource_items = "".join(
        f'<li><a href="{esc(url)}" target="_blank" rel="noopener noreferrer">'
        f'<span>{esc(title)}</span><span class="rail-resources__type">{esc(kind)}</span>'
        f'<svg class="icon" aria-hidden="true"><use href="#i-arrow-up-right"/></svg></a></li>'
        for title, url, kind in artifacts
    )

    fieldwork_items = {
        1: ("How networks actually work", "60–90 min read", "Map your own network", "45–60 min · this machine only"),
        2: ("Security fundamentals", "60–90 min read", "Build a tiny threat model", "45–75 min · your own system"),
    }
    if module.n in fieldwork_items:
        lesson_title, lesson_meta, lab_title, lab_meta = fieldwork_items[module.n]
        fieldwork = f"""
<div class="rail-fieldwork">
  <a class="rail-fieldwork__item" href="lesson-{module.n:02d}.html">
    <span class="label">Field note</span>
    <strong>{esc(lesson_title)}</strong>
    <small>{esc(lesson_meta)}</small>
  </a>
  <a class="rail-fieldwork__item" href="lab-{module.n:02d}.html">
    <span class="label">Lab {module.n:02d}</span>
    <strong>{esc(lab_title)}</strong>
    <small>{esc(lab_meta)}</small>
  </a>
</div>"""
    else:
        fieldwork = f"""
<div class="rail-fieldwork rail-fieldwork--queued">
  <span class="label">Field work</span>
  <p>The field note for this module is queued. For now, work from the resource list and the
  daily steps; the lab and lesson will appear here as they are written.</p>
  <a class="text-link" href="resources.html">Open resources
    <svg class="icon" aria-hidden="true"><use href="#i-arrow-right"/></svg></a>
</div>"""

    header = f"""
<header class="page-head module-head" data-module="{module.n}" data-start="{module.start}" data-end="{module.end}">
  <nav class="breadcrumb" aria-label="Breadcrumb">
    <a href="index.html">Mission Control</a><span>/</span><a href="modules.html">Modules</a><span>/</span><span aria-current="page">{module.n:02d} {esc(module.title)}</span>
  </nav>
  <div class="module-head__top">
    <span class="mono">Module {module.n:02d}</span>
    <span class="mono">Days {module.day_range}</span>
    <span class="status-pill" data-module-status>Not started</span>
  </div>
  <h1>{esc(module.title)}</h1>
  <p class="page-lede">{esc(module.goal)}</p>
  <div class="module-head__facts">
    <div><span class="label">Core question</span><p>{esc(module.question)}</p></div>
    <div><span class="label">Capstone artifact</span><p>{esc(module.artifact)}</p></div>
  </div>
</header>
"""
    body = (
        header
        + f'<div class="module-layout" data-module-scope data-start="{module.start}" data-end="{module.end}">'
        + '<article class="module-main">'
        + f'<div class="prose">{body_html}</div>'
        + f"""
<section class="module-steps" aria-labelledby="module-steps-title">
  <div class="module-steps__head">
    <div><span class="label">The daily path</span><h2 id="module-steps-title">Daily steps</h2></div>
    <span class="mono">{len(days)} days</span>
  </div>
  <div class="checklist">{day_items}</div>
  <div class="module-steps__foot">
    <p>Tick a day here or in the tracker — both use the same local progress.</p>
    <a class="text-link" href="progress.html">Open the full tracker <svg class="icon" aria-hidden="true"><use href="#i-arrow-right"/></svg></a>
  </div>
</section>
</article>
<aside class="module-rail" aria-label="Module details">
  <div class="rail-card rail-card--progress">
    <span class="label">Module progress</span>
    <p class="rail-big" data-module-count>0 / {len(days)}</p>
    <div class="meter"><span data-module-bar></span></div>
    <p class="rail-status" data-module-status-text>Not started</p>
  </div>
  {fieldwork}
  <div class="rail-card">
    <span class="label">Capstone contribution</span>
    <p class="rail-card__body">{mini_md(MODULE_CAPSTONE[module.n])}</p>
    <a class="text-link" href="capstone.html">Open the build brief <svg class="icon" aria-hidden="true"><use href="#i-arrow-right"/></svg></a>
  </div>
  <div class="rail-card rail-card--resources">
    <span class="label">Module resources</span>
    <ul class="rail-resources">{resource_items}</ul>
    <a class="text-link" href="resources.html">All resources <svg class="icon" aria-hidden="true"><use href="#i-arrow-right"/></svg></a>
  </div>
</aside>
</div>
"""
        + module_pager(module)
        + source_link("journey/SYLLABUS.md")
    )
    PAGE_HTML[module.slug] = (f"{module.n:02d} {module.title}", "Curriculum", body)
    add_search(
        slug=module.slug,
        title=f"{module.n:02d} · {module.title}",
        group="Curriculum",
        description=module.goal,
        text="\n".join(
            [module.title, module.goal, module.question, module.artifact]
            + [fields.get(key, "") for key in fields]
            + [day["label"] for day in days]
        ),
    )
    return page_shell(
        title=f"{module.title} · Module {module.n:02d}",
        description=module.goal,
        body=body,
        slug=module.slug,
        section_label=f"Module {module.n:02d}",
        page_class="page-module",
    )

def build_start_here() -> str:
    raw = (JOURNEY / "README.md").read_text(encoding="utf-8")
    body_md = strip_first_h1(raw)
    extra = """
<section class="fieldwork-pair">
  <a class="fieldwork-card" href="roadmap.html">
    <span class="label">The map</span>
    <h2>See the whole 90 days first</h2>
    <p>Ten phases, daily steps and the capstone milestone each one produces. The day numbers are a guide, not a deadline.</p>
    <span class="text-link">Open the 90-day path <svg class="icon" aria-hidden="true"><use href="#i-arrow-right"/></svg></span>
  </a>
  <a class="fieldwork-card fieldwork-card--signal" href="lesson-01.html">
    <span class="label">The first move</span>
    <h2>Read the networking field note</h2>
    <p>Then run Lab 01 against your own machine and write the first baseline for MiniSOC.</p>
    <span class="text-link">Open Lesson 01 <svg class="icon" aria-hidden="true"><use href="#i-arrow-right"/></svg></span>
  </a>
</section>
"""
    return render_doc_page(
        slug="start-here",
        title="Start here",
        group="Overview",
        section_label="Start Here",
        source_rel="journey/README.md",
        body_md=body_md,
        description="How the field manual works: the study loop, the rules of engagement, the environment and the MiniSOC through-line.",
        meta=["Orientation", "Study rules", "Setup"],
        extra_html=extra,
    )


def build_lesson_01() -> str:
    body_md = (JOURNEY / "lessons/01-network-foundations.md").read_text(encoding="utf-8")
    body_md = strip_first_h1(body_md)
    extra = """
<section class="fieldwork-pair">
  <a class="fieldwork-card fieldwork-card--signal" href="lab-01.html">
    <span class="label">Now do it</span>
    <h2>Lab 01 — Map your own network</h2>
    <p>Interfaces, routes, listeners, DNS and a live TLS certificate. Read-only, 45–60 minutes, this machine only.</p>
    <span class="text-link">Open the lab <svg class="icon" aria-hidden="true"><use href="#i-arrow-right"/></svg></span>
  </a>
  <a class="fieldwork-card" href="module-01-networking.html">
    <span class="label">Module 01</span>
    <h2>Networking, days 01–07</h2>
    <p>The full module brief, daily steps and the network baseline artifact this lesson feeds into.</p>
    <span class="text-link">Open Module 01 <svg class="icon" aria-hidden="true"><use href="#i-arrow-right"/></svg></span>
  </a>
</section>
"""
    return render_doc_page(
        slug="lesson-01",
        title="How networks actually work",
        group="Module 01 · Field note",
        section_label="Lesson 01",
        source_rel="journey/lessons/01-network-foundations.md",
        body_md=body_md,
        description="A working mental model of networks: encapsulation, addresses, TCP and UDP, DNS, ARP, TLS, and the security question behind all of it.",
        meta=["60–90 minutes", "Module 01", "Quiz included"],
        extra_html=extra,
        page_class="page-doc page-lesson",
    )


def build_lab_01() -> str:
    body_md = (JOURNEY / "labs/lab-01-network-basics.md").read_text(encoding="utf-8")
    body_md = strip_first_h1(body_md)
    extra = """
<section class="fieldwork-pair">
  <a class="fieldwork-card" href="lesson-01.html">
    <span class="label">Background</span>
    <h2>Lesson 01 — The mental model</h2>
    <p>The reading that explains what each command in this lab is doing and why it matters for defense.</p>
    <span class="text-link">Open the field note <svg class="icon" aria-hidden="true"><use href="#i-arrow-right"/></svg></span>
  </a>
  <a class="fieldwork-card" href="files/lab01_probe.py" download>
    <span class="label">Download</span>
    <h2>`lab01_probe.py`</h2>
    <p>The tested, standard-library probe used in Part E. No third-party dependencies, no scanning.</p>
    <span class="text-link">Download the script <svg class="icon" aria-hidden="true"><use href="#i-download"/></svg></span>
  </a>
</section>
"""
    return render_doc_page(
        slug="lab-01",
        title="Map your own network",
        group="Module 01 · Lab",
        section_label="Lab 01",
        source_rel="journey/labs/lab-01-network-basics.md",
        body_md=body_md,
        description="Inspect your interfaces, routes, listeners, DNS and a real TLS connection, then write the first MiniSOC baseline.",
        meta=["45–60 minutes", "This machine only", "Baseline artifact"],
        extra_html=extra,
        page_class="page-doc page-lab",
    )


def build_lesson_02() -> str:
    body_md = (JOURNEY / "lessons/02-security-fundamentals.md").read_text(encoding="utf-8")
    body_md = strip_first_h1(body_md)
    extra = """
<section class="fieldwork-pair">
  <a class="fieldwork-card fieldwork-card--signal" href="lab-02.html">
    <span class="label">Now do it</span>
    <h2>Lab 02 — Build a tiny threat model</h2>
    <p>Model your own system: assets, entry points, threats, controls, gaps, and the detections MiniSOC needs.</p>
    <span class="text-link">Open the lab <svg class="icon" aria-hidden="true"><use href="#i-arrow-right"/></svg></span>
  </a>
  <a class="fieldwork-card" href="module-02-security.html">
    <span class="label">Module 02</span>
    <h2>Security+, days 08–14</h2>
    <p>The full module brief and daily steps for CIA, AAA, risk, and controls.</p>
    <span class="text-link">Open Module 02 <svg class="icon" aria-hidden="true"><use href="#i-arrow-right"/></svg></span>
  </a>
</section>
"""
    return render_doc_page(
        slug="lesson-02",
        title="Security fundamentals: think like a defender",
        group="Module 02 · Field note",
        section_label="Lesson 02",
        source_rel="journey/lessons/02-security-fundamentals.md",
        body_md=body_md,
        description="A practical mental model for security: CIA, AAA, threats, vulnerabilities, risk, controls, and a tiny threat model for your lab.",
        meta=["60–90 minutes", "Module 02", "Threat model"],
        extra_html=extra,
        page_class="page-doc page-lesson",
    )


def build_lab_02() -> str:
    body_md = (JOURNEY / "labs/lab-02-threat-model.md").read_text(encoding="utf-8")
    body_md = strip_first_h1(body_md)
    extra = """
<section class="fieldwork-pair">
  <a class="fieldwork-card" href="lesson-02.html">
    <span class="label">Background</span>
    <h2>Lesson 02 — The mental model</h2>
    <p>The CIA/AAA/risk lens behind this lab and how it feeds MiniSOC detections.</p>
    <span class="text-link">Open the field note <svg class="icon" aria-hidden="true"><use href="#i-arrow-right"/></svg></span>
  </a>
  <a class="fieldwork-card" href="notes-lab-writeup.html">
    <span class="label">Template</span>
    <h2>Lab writeup template</h2>
    <p>Use this structure to capture evidence and conclusions without storing sensitive data.</p>
    <span class="text-link">Open template <svg class="icon" aria-hidden="true"><use href="#i-arrow-right"/></svg></span>
  </a>
</section>
"""
    return render_doc_page(
        slug="lab-02",
        title="Build a tiny threat model",
        group="Module 02 · Lab",
        section_label="Lab 02",
        source_rel="journey/labs/lab-02-threat-model.md",
        body_md=body_md,
        description="Create MiniSOC threat model v1 for your own system: assets, entry points, risks, controls, gaps, and detections.",
        meta=["45–75 minutes", "Your own system", "Threat model artifact"],
        extra_html=extra,
        page_class="page-doc page-lab",
    )


def build_capstone_page() -> str:
    body_md = (JOURNEY / "capstone/DESIGN.md").read_text(encoding="utf-8")
    body_md = strip_first_h1(body_md)
    extra = """
<section class="fieldwork-pair">
  <a class="fieldwork-card fieldwork-card--signal" href="progress.html">
    <span class="label">Track the build</span>
    <h2>Ten capstone milestones</h2>
    <p>M0 through M9, from the approved threat model to the final incident report. Tick them off as they land.</p>
    <span class="text-link">Open the milestones <svg class="icon" aria-hidden="true"><use href="#i-arrow-right"/></svg></span>
  </a>
  <a class="fieldwork-card" href="module-09-review-hacking.html">
    <span class="label">The proving ground</span>
    <h2>Module 09 — Attack and defend</h2>
    <p>Five safe simulations in your own lab, the detections that catch them, and the false-positive story.</p>
    <span class="text-link">Open Module 09 <svg class="icon" aria-hidden="true"><use href="#i-arrow-right"/></svg></span>
  </a>
</section>
"""
    return render_doc_page(
        slug="capstone",
        title="MiniSOC capstone",
        group="Build",
        section_label="Capstone",
        source_rel="journey/capstone/DESIGN.md",
        body_md=body_md,
        description="A lightweight security operations center for a home lab: collect, normalize, detect, visualize and report.",
        meta=["10 milestones", "8 detections", "One portfolio piece"],
        extra_html=extra,
        page_class="page-doc page-capstone",
    )


def build_notes_page() -> str:
    body_md = (JOURNEY / "notes/README.md").read_text(encoding="utf-8")
    body_md = strip_first_h1(body_md)
    extra = """
<section class="fieldwork-pair">
  <a class="fieldwork-card" href="notes-daily-log.html"><span class="label">Template</span><h2>Daily log</h2><p>Capture what you studied, commands you ran, and what to do next.</p><span class="text-link">Open template <svg class="icon" aria-hidden="true"><use href="#i-arrow-right"/></svg></span></a>
  <a class="fieldwork-card" href="notes-lab-writeup.html"><span class="label">Template</span><h2>Lab writeup</h2><p>Document evidence, analysis, and remediation for every lab.</p><span class="text-link">Open template <svg class="icon" aria-hidden="true"><use href="#i-arrow-right"/></svg></span></a>
</section>
"""
    return render_doc_page(
        slug="notes", title="Notes templates", group="Track", section_label="Notes",
        source_rel="journey/notes/README.md", body_md=body_md,
        description="Templates for daily logs, weekly reviews, and lab writeups — evidence you can learn from.",
        meta=["Daily log", "Weekly review", "Lab writeup"], extra_html=extra,
        page_class="page-doc")


def build_notes_daily_log() -> str:
    return render_doc_page(
        slug="notes-daily-log", title="Daily log template", group="Track", section_label="Daily log",
        source_rel="journey/notes/daily-log.md",
        body_md=strip_first_h1((JOURNEY / "notes/daily-log.md").read_text(encoding="utf-8")),
        description="A short daily log for study sessions: what you learned, what you ran, and what comes next.",
        meta=["Template", "Copy into your notes"], page_class="page-doc")


def build_notes_weekly_review() -> str:
    return render_doc_page(
        slug="notes-weekly-review", title="Weekly review template", group="Track", section_label="Weekly review",
        source_rel="journey/notes/weekly-review.md",
        body_md=strip_first_h1((JOURNEY / "notes/weekly-review.md").read_text(encoding="utf-8")),
        description="A weekly review to lock in progress, spot gaps, and plan the next week.",
        meta=["Template", "Weekly reflection"], page_class="page-doc")


def build_notes_lab_writeup() -> str:
    return render_doc_page(
        slug="notes-lab-writeup", title="Lab writeup template", group="Track", section_label="Lab writeup",
        source_rel="journey/notes/lab-writeup.md",
        body_md=strip_first_h1((JOURNEY / "notes/lab-writeup.md").read_text(encoding="utf-8")),
        description="A lab writeup template for evidence, analysis, and lessons learned.",
        meta=["Template", "Evidence"], page_class="page-doc")


def build_cheatsheets_page() -> str:
    body_md = (JOURNEY / "cheatsheets/README.md").read_text(encoding="utf-8")
    body_md = strip_first_h1(body_md)
    extra = """
<section class="fieldwork-pair">
  <a class="fieldwork-card" href="cheatsheet-networking.html"><span class="label">Cheatsheet</span><h2>Networking</h2><p>Ports, DNS, TCP flags, and common commands.</p><span class="text-link">Open <svg class="icon" aria-hidden="true"><use href="#i-arrow-right"/></svg></span></a>
  <a class="fieldwork-card" href="cheatsheet-linux.html"><span class="label">Cheatsheet</span><h2>Linux</h2><p>Files, permissions, processes, logs, and safety.</p><span class="text-link">Open <svg class="icon" aria-hidden="true"><use href="#i-arrow-right"/></svg></span></a>
</section>
<section class="fieldwork-pair">
  <a class="fieldwork-card" href="cheatsheet-git.html"><span class="label">Cheatsheet</span><h2>Git</h2><p>Daily flow, inspection, branches, and safety.</p><span class="text-link">Open <svg class="icon" aria-hidden="true"><use href="#i-arrow-right"/></svg></span></a>
  <a class="fieldwork-card" href="cheatsheet-wireshark.html"><span class="label">Cheatsheet</span><h2>Wireshark &amp; tcpdump</h2><p>Capture filters, display filters, and what to look for.</p><span class="text-link">Open <svg class="icon" aria-hidden="true"><use href="#i-arrow-right"/></svg></span></a>
</section>
"""
    return render_doc_page(
        slug="cheatsheets", title="Cheatsheets", group="Reference", section_label="Cheatsheets",
        source_rel="journey/cheatsheets/README.md", body_md=body_md,
        description="Quick reference sheets for networking, Linux, Git, and packet analysis.",
        meta=["Networking", "Linux", "Git", "Wireshark"], extra_html=extra,
        page_class="page-doc")


def build_cheatsheet(name: str, slug: str, title: str, description: str, meta: list[str]) -> str:
    return render_doc_page(
        slug=slug, title=title, group="Reference", section_label=title,
        source_rel=f"journey/cheatsheets/{name}.md",
        body_md=strip_first_h1((JOURNEY / "cheatsheets" / f"{name}.md").read_text(encoding="utf-8")),
        description=description, meta=meta, page_class="page-doc")


def build_glossary_page() -> str:
    return render_doc_page(
        slug="glossary", title="Glossary", group="Reference", section_label="Glossary",
        source_rel="journey/glossary.md",
        body_md=strip_first_h1((JOURNEY / "glossary.md").read_text(encoding="utf-8")),
        description="Plain-language definitions for the key terms used across Cyber Journey.",
        meta=["A–Z", "Core terms"], page_class="page-doc")


def write_progress_data() -> None:
    modules_payload = []
    for module in MODULES:
        modules_payload.append(
            {
                "n": module.n,
                "title": module.title,
                "slug": module.slug,
                "start": module.start,
                "end": module.end,
                "dayIds": [day["id"] for day in module_days(module)],
            }
        )
    payload = {
        "days": [
            {
                "id": day["id"],
                "n": day["n"],
                "label": plain_text(day["label"]),
                "module": day["module"],
                "group": day["group"],
            }
            for day in PROGRESS["days"]
        ],
        "capstone": PROGRESS["capstone"],
        "modules": modules_payload,
    }
    js = "window.CJ_PROGRESS = " + json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + ";\n"
    (DIST / "assets/js/progress-data.js").write_text(js, encoding="utf-8")


def write_search_data() -> None:
    js = "window.CJ_SEARCH = " + json.dumps(SEARCH_DOCS, ensure_ascii=False, separators=(",", ":")) + ";\n"
    (DIST / "assets/js/search-index.js").write_text(js, encoding="utf-8")


def write_sitemap(pages: dict[str, str]) -> None:
    urls = []
    for slug in sorted(pages.keys()):
        loc = BASE_URL if slug == "index" else BASE_URL + f"{slug}.html"
        urls.append(f"  <url><loc>{esc(loc)}</loc></url>")
    xml = (
        "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n"
        "<urlset xmlns=\"http://www.sitemaps.org/schemas/sitemap/0.9\">\n"
        + "\n".join(urls)
        + "\n</urlset>\n"
    )
    (DIST / "sitemap.xml").write_text(xml, encoding="utf-8")


def stage_assets() -> None:
    assets = DIST / "assets"
    if assets.exists():
        shutil.rmtree(assets)
    shutil.copytree(STATIC, assets)
    files = DIST / "files"
    files.mkdir(parents=True, exist_ok=True)
    shutil.copy2(JOURNEY / "labs/lab01_probe.py", files / "lab01_probe.py")
    (DIST / "robots.txt").write_text(
        "User-agent: *\nAllow: /\nSitemap: " + BASE_URL + "sitemap.xml\n",
        encoding="utf-8",
    )
    (DIST / ".nojekyll").write_text("", encoding="utf-8")
    (DIST / "404.html").write_text(build_404(), encoding="utf-8")


def main() -> None:
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir(parents=True)

    PAGE_ORDER.extend(
        [
            {"slug": "start-here", "nav_title": "Start Here"},
            {"slug": "roadmap", "nav_title": "The 90-day path"},
            {"slug": "syllabus", "nav_title": "The syllabus"},
            {"slug": "modules", "nav_title": "All modules"},
            {"slug": "capstone", "nav_title": "MiniSOC capstone"},
            {"slug": "progress", "nav_title": "Progress tracker"},
            {"slug": "notes", "nav_title": "Notes"},
            {"slug": "cheatsheets", "nav_title": "Cheatsheets"},
            {"slug": "glossary", "nav_title": "Glossary"},
            {"slug": "resources", "nav_title": "Resources"},
        ]
    )

    pages: dict[str, str] = {
        "index": build_home(),
        "modules": build_modules_index(),
        "roadmap": build_roadmap(),
        "syllabus": build_syllabus_page(),
        "progress": build_progress_page(),
    }
    for module in MODULES:
        pages[module.slug] = build_module_page(module)

    pages["start-here"] = build_start_here()
    pages["lesson-01"] = build_lesson_01()
    pages["lab-01"] = build_lab_01()
    pages["lesson-02"] = build_lesson_02()
    pages["lab-02"] = build_lab_02()
    pages["capstone"] = build_capstone_page()
    pages["notes"] = build_notes_page()
    pages["notes-daily-log"] = build_notes_daily_log()
    pages["notes-weekly-review"] = build_notes_weekly_review()
    pages["notes-lab-writeup"] = build_notes_lab_writeup()
    pages["cheatsheets"] = build_cheatsheets_page()
    pages["cheatsheet-networking"] = build_cheatsheet("networking","cheatsheet-networking","Networking cheatsheet","Ports, protocols, DNS, TCP flags, and the core networking commands.",["Ports","DNS","TCP/UDP"])
    pages["cheatsheet-linux"] = build_cheatsheet("linux","cheatsheet-linux","Linux cheatsheet","Essential Linux commands for files, permissions, processes, logs, and networking.",["Files","Permissions","Processes"])
    pages["cheatsheet-git"] = build_cheatsheet("git","cheatsheet-git","Git cheatsheet","Daily Git workflow, inspection, branching, and safety rules.",["Workflow","Branches","Safety"])
    pages["cheatsheet-wireshark"] = build_cheatsheet("wireshark","cheatsheet-wireshark","Wireshark & tcpdump cheatsheet","Capture and display filters, plus what to look for in packet captures.",["tcpdump","Wireshark","Filters"])
    pages["glossary"] = build_glossary_page()
    pages["resources"] = build_resources()

    for slug, markup in pages.items():
        (DIST / f"{slug}.html").write_text(markup, encoding="utf-8")

    stage_assets()
    write_progress_data()
    write_search_data()
    write_sitemap(pages)

    total_bytes = sum(path.stat().st_size for path in DIST.rglob("*") if path.is_file())
    print(f"Built {len(pages)} pages + 404 in {DIST.relative_to(ROOT)}")
    print(f"Search documents: {len(SEARCH_DOCS)}")
    print(f"Total output: {total_bytes / 1024:.1f} KiB")


if __name__ == "__main__":
    main()
