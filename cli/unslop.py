#!/usr/bin/env python3
"""unslop v3.0: Anti-AI-slop linter, auto-fixer, token exporter, contrast checker & cross-AI installer."""

from __future__ import annotations

import argparse
import difflib
import fnmatch
import html
import json
import os
import re
import shutil
import sys
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable

__version__ = "3.0.0"

REPO_ROOT = Path(__file__).resolve().parent.parent
RULES_PATH = REPO_ROOT / "core" / "rules.json"
SYSTEM_PROMPT_PATH = REPO_ROOT / "core" / "SYSTEM_PROMPT.md"
PRESETS_DIR = REPO_ROOT / "presets"
PRESETS_JSON_PATH = REPO_ROOT / "presets" / "presets.json"

IGNORED_DIRS = {
    ".git",
    "node_modules",
    "dist",
    "build",
    ".next",
    ".nuxt",
    ".venv",
    "venv",
    "__pycache__",
    ".cache",
    "coverage",
}

PLATFORM_TARGETS = {
    "gemini": [
        ("adapters/gemini/GEMINI.md", "GEMINI.md"),
    ],
    "antigravity": [
        ("adapters/antigravity/.agent/rules/unslop-design.md", ".agent/rules/unslop-design.md"),
        ("adapters/antigravity/.agent/workflows/audit-ui-slop.md", ".agent/workflows/audit-ui-slop.md"),
        ("adapters/antigravity/.agent/skills/unslop-design/SKILL.md", ".agent/skills/unslop-design/SKILL.md"),
    ],
    "chatgpt": [
        ("adapters/chatgpt/custom-instructions.md", "docs/ai-rules/chatgpt-custom-instructions.md"),
        ("adapters/chatgpt/gpt-system-prompt.md", "docs/ai-rules/chatgpt-gpt-system-prompt.md"),
    ],
    "codex": [
        ("adapters/codex/AGENTS.md", "AGENTS.md"),
    ],
    "claude": [
        ("adapters/claude/project-instructions.md", "docs/ai-rules/claude-project-instructions.md"),
        ("adapters/claude/skill/SKILL.md", "docs/ai-rules/claude-skill/SKILL.md"),
    ],
    "claude-code": [
        ("adapters/claude-code/CLAUDE.md", "CLAUDE.md"),
        ("adapters/claude-code/.claude/commands/unslop.md", ".claude/commands/unslop.md"),
        ("adapters/claude-code/.claude/skills/unslop-design/SKILL.md", ".claude/skills/unslop-design/SKILL.md"),
    ],
    "opencode": [
        ("adapters/opencode/AGENTS.md", "AGENTS.md"),
        ("adapters/opencode/.opencode/agent/design-auditor.md", ".opencode/agent/design-auditor.md"),
        ("adapters/opencode/.opencode/command/unslop.md", ".opencode/command/unslop.md"),
    ],
    "cursor": [
        ("adapters/cursor/.cursor/rules/unslop-design.mdc", ".cursor/rules/unslop-design.mdc"),
    ],
    "windsurf": [
        ("adapters/windsurf/.windsurfrules", ".windsurfrules"),
    ],
    "copilot": [
        ("adapters/copilot/.github/copilot-instructions.md", ".github/copilot-instructions.md"),
    ],
    "cline": [
        ("adapters/cline/.clinerules", ".clinerules"),
    ],
    "aider": [
        ("adapters/aider/CONVENTIONS.md", "CONVENTIONS.md"),
    ],
    "zed": [
        ("adapters/zed/.rules", ".rules"),
    ],
}

DESIGN_BRIEFS = {
    "saas": {
        "preset": "nordic-slate",
        "reference": "Calm architectural B2B software (Linear/Stripe restraint, zero neon)",
        "layout": "Left-aligned hero with real product screenshot, 2-column capability matrix, transparent pricing table without fake 'Most Popular' hype.",
    },
    "editorial": {
        "preset": "editorial-paper",
        "reference": "Independent print magazine and long-form journalism",
        "layout": "Masthead rule, serif display headline (max 18ch), 64ch reading measure, numbered specification rows separated by 1px hairlines.",
    },
    "dashboard": {
        "preset": "industrial-mono",
        "reference": "Precision hardware telemetry and high-density engineering console",
        "layout": "Fixed 220px sidebar, tabular-nums KPI strip with hairline borders, clean chart canvas, zero glassmorphism or hover-scale jitter.",
    },
    "portfolio": {
        "preset": "warm-brutalist",
        "reference": "Independent design studio monograph",
        "layout": "Asymmetric index list of real work with year/role metadata, generous negative space, crisp 1.5px rules, zero buzzword bios.",
    },
    "docs": {
        "preset": "swiss-grid",
        "reference": "Swiss technical manual and API specification",
        "layout": "Three-pane docs shell (nav, 62ch prose, on-page TOC), monospace code blocks with copy button, strict WCAG >= 4.5:1 contrast.",
    },
    "ecommerce": {
        "preset": "botanical-calm",
        "reference": "Tactile specialty retail storefront",
        "layout": "Full-bleed photography with explicit aspect ratios, calm limestone surfaces, honest material specs, direct 'Add to Bag' primary CTA.",
    },
}

AUTO_FIX_TRANSFORMS = [
    ("STYLE-003", re.compile(r"(?:✨|🚀|⚡|🔥|💡|🎯|🌟|🤖)\s+(?=[A-Za-z0-9])"), ""),
    ("COLOR-003", re.compile(r"\bbg-clip-text\s+text-transparent\b|\btext-transparent\s+bg-clip-text\b"), ""),
    ("MOTION-001", re.compile(r"\bhover:scale-(?:105|110)\b"), "transition-colors"),
    ("MOTION-002", re.compile(r"\banimate-bounce\b"), ""),
    ("TYPE-002", re.compile(r"\btracking-widest\b"), "tracking-wider"),
    ("COLOR-004", re.compile(r"background(?:-color)?:\s*(?:#000000|#000\b)"), "background-color: #111214"),
    ("A11Y-001", re.compile(r"\btext-(?:gray|slate|zinc)-(?:300|400)\b(?=[^\n]*bg-(?:white|gray-50|slate-50))"), "text-slate-600"),
]


@dataclass
class Finding:
    rule_id: str
    severity: str
    category: str
    weight: int
    title: str
    file: str
    line: int
    snippet: str
    fix: str


def load_presets_data() -> dict:
    return json.loads(PRESETS_JSON_PATH.read_text(encoding="utf-8"))


def load_config(cwd: Path) -> dict:
    cfg_path = cwd / ".unsloprc.json"
    if not cfg_path.exists():
        return {"disabled_rules": [], "severity_overrides": {}, "ignore_paths": []}
    try:
        raw = json.loads(cfg_path.read_text(encoding="utf-8"))
        return {
            "disabled_rules": list(raw.get("disabled_rules", [])),
            "severity_overrides": dict(raw.get("severity_overrides", {})),
            "ignore_paths": list(raw.get("ignore_paths", [])),
        }
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Warning: could not parse {cfg_path}: {exc}", file=sys.stderr)
        return {"disabled_rules": [], "severity_overrides": {}, "ignore_paths": []}


def load_ignore_patterns(cwd: Path, config: dict) -> list[str]:
    patterns = list(config.get("ignore_paths", []))
    ignore_file = cwd / ".unslopignore"
    if ignore_file.exists():
        for line in ignore_file.read_text(encoding="utf-8").splitlines():
            stripped = line.strip()
            if stripped and not stripped.startswith("#"):
                patterns.append(stripped)
    return patterns


def is_ignored_path(path: Path, ignore_patterns: list[str]) -> bool:
    posix = path.as_posix()
    for pat in ignore_patterns:
        if fnmatch.fnmatch(posix, pat) or fnmatch.fnmatch(path.name, pat):
            return True
    return False


def load_rules(rules_path: Path = RULES_PATH, config: dict | None = None) -> list[dict]:
    data = json.loads(rules_path.read_text(encoding="utf-8"))
    rules = data["rules"]
    if not config:
        return rules
    disabled = set(config.get("disabled_rules", []))
    overrides = config.get("severity_overrides", {})
    filtered: list[dict] = []
    for r in rules:
        if r["id"] in disabled:
            continue
        item = dict(r)
        if r["id"] in overrides and overrides[r["id"]] in ("error", "warn"):
            item["severity"] = overrides[r["id"]]
        filtered.append(item)
    return filtered


def iter_target_files(paths: Iterable[Path], allowed_exts: set[str], ignore_patterns: list[str]) -> list[Path]:
    collected: list[Path] = []
    for raw in paths:
        if raw.is_file():
            if raw.suffix.lower() in allowed_exts and not is_ignored_path(raw, ignore_patterns):
                collected.append(raw)
        elif raw.is_dir():
            for root, dirs, files in os.walk(raw):
                dirs[:] = sorted(d for d in dirs if d not in IGNORED_DIRS)
                for fname in sorted(files):
                    fpath = Path(root) / fname
                    if fpath.suffix.lower() in allowed_exts and not is_ignored_path(fpath, ignore_patterns):
                        collected.append(fpath)
    return collected


def is_line_suppressed(lines: list[str], line_no: int, rule_id: str) -> bool:
    idx = line_no - 1
    current = lines[idx] if 0 <= idx < len(lines) else ""
    prev = lines[idx - 1] if idx - 1 >= 0 else ""
    for candidate, marker in ((current, "unslop-ignore"), (prev, "unslop-ignore-next-line")):
        if marker in candidate:
            after = candidate.split(marker, 1)[1]
            after = re.sub(r"(-->|\*/).*$", "", after).strip()
            specific = [tok.strip(" ,:") for tok in after.split() if re.match(r"^[A-Z]+-\d+$", tok.strip(" ,:"))]
            if not specific or rule_id in specific:
                return True
    return False


def scan_paths(
    paths: list[Path],
    rules: list[dict],
    ignore_patterns: list[str] | None = None,
) -> tuple[list[Finding], int, int]:
    ignore_patterns = ignore_patterns or []
    allowed_exts = {ext.lower() for r in rules for ext in r["file_types"]}
    files = iter_target_files(paths, allowed_exts, ignore_patterns)
    compiled = [
        (r, re.compile(r["pattern"], re.IGNORECASE | re.MULTILINE))
        for r in rules
    ]

    findings: list[Finding] = []
    for fpath in files:
        try:
            text = fpath.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        if "unslop-ignore-file" in text[:300]:
            continue
        lines = text.splitlines()
        ext = fpath.suffix.lower()
        for rule, regex in compiled:
            if ext not in rule["file_types"]:
                continue
            for match in regex.finditer(text):
                line_no = text.count("\n", 0, match.start()) + 1
                if is_line_suppressed(lines, line_no, rule["id"]):
                    continue
                raw_snippet = match.group(0).replace("\n", " ").strip()
                snippet = (raw_snippet[:97] + "...") if len(raw_snippet) > 100 else raw_snippet
                findings.append(
                    Finding(
                        rule_id=rule["id"],
                        severity=rule["severity"],
                        category=rule["category"],
                        weight=rule["weight"],
                        title=rule["title"],
                        file=str(fpath),
                        line=line_no,
                        snippet=snippet,
                        fix=rule["fix"],
                    )
                )

    slop_score = min(100, sum(f.weight for f in findings))
    return findings, slop_score, len(files)


def grade_for_score(slop_score: int) -> str:
    if slop_score == 0:
        return "CRAFT"
    if slop_score <= 15:
        return "CLEAN"
    if slop_score <= 40:
        return "NEEDS POLISH"
    return "HIGH SLOP"


def parse_hex_color(value: str) -> tuple[int, int, int]:
    cleaned = value.strip().lstrip("#")
    if len(cleaned) == 3:
        cleaned = "".join(ch * 2 for ch in cleaned)
    if len(cleaned) != 6 or not re.fullmatch(r"[0-9a-fA-F]{6}", cleaned):
        raise ValueError(f"Invalid hex color: {value}")
    return int(cleaned[0:2], 16), int(cleaned[2:4], 16), int(cleaned[4:6], 16)


def relative_luminance(rgb: tuple[int, int, int]) -> float:
    def channel(c: int) -> float:
        s = c / 255.0
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4
    r, g, b = rgb
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def contrast_ratio(fg: str, bg: str) -> float:
    l1 = relative_luminance(parse_hex_color(fg))
    l2 = relative_luminance(parse_hex_color(bg))
    lighter, darker = max(l1, l2), min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


def format_text(findings: list[Finding], slop_score: int, file_count: int) -> str:
    errors = sum(1 for f in findings if f.severity == "error")
    warns = sum(1 for f in findings if f.severity == "warn")
    lines = [
        f"unslop v{__version__} scan: {file_count} file(s) | Slop Score: {slop_score}/100 ({grade_for_score(slop_score)})",
        f"Findings: {errors} error(s), {warns} warning(s)",
    ]
    if findings:
        lines.append("")
        for f in findings:
            lines.append(f"[{f.severity.upper()}] {f.rule_id} ({f.category}) {f.file}:{f.line}")
            lines.append(f"  Issue: {f.title}")
            lines.append(f"  Match: {f.snippet}")
            lines.append(f"  Fix:   {f.fix}")
    return "\n".join(lines)


def format_markdown(findings: list[Finding], slop_score: int, file_count: int) -> str:
    errors = sum(1 for f in findings if f.severity == "error")
    warns = sum(1 for f in findings if f.severity == "warn")
    lines = [
        "## Unslop Design Audit Report",
        "",
        f"- **Files scanned:** {file_count}",
        f"- **Slop Score:** `{slop_score}/100` ({grade_for_score(slop_score)})",
        f"- **Findings:** {errors} error(s), {warns} warning(s)",
        "",
    ]
    if not findings:
        lines.append("No AI-slop patterns detected.")
        return "\n".join(lines)

    lines.append("| Severity | Rule | Location | Issue | Recommended Fix |")
    lines.append("| :--- | :--- | :--- | :--- | :--- |")
    for f in findings:
        lines.append(f"| `{f.severity.upper()}` | `{f.rule_id}` | `{f.file}:{f.line}` | {f.title} | {f.fix} |")
    return "\n".join(lines)


def format_html(findings: list[Finding], slop_score: int, file_count: int) -> str:
    errors = sum(1 for f in findings if f.severity == "error")
    warns = sum(1 for f in findings if f.severity == "warn")
    grade = grade_for_score(slop_score)
    cat_counts = Counter(f.category for f in findings)
    max_cat = max(cat_counts.values(), default=1)

    cat_rows = "".join(
        f'<div class="cat-row"><span class="cat-name">{html.escape(cat)}</span>'
        f'<div class="cat-bar-track"><div class="cat-bar-fill" style="width:{int((cnt / max_cat) * 100)}%"></div></div>'
        f'<span class="cat-val">{cnt}</span></div>'
        for cat, cnt in sorted(cat_counts.items(), key=lambda kv: (-kv[1], kv[0]))
    ) or '<p class="muted">Zero slop categories triggered.</p>'

    rows_html = "".join(
        f'<tr data-sev="{html.escape(f.severity)}" data-cat="{html.escape(f.category)}">'
        f'<td><span class="badge badge-{html.escape(f.severity)}">{html.escape(f.severity.upper())}</span></td>'
        f'<td><code>{html.escape(f.rule_id)}</code></td>'
        f'<td><code>{html.escape(f.file)}:{f.line}</code></td>'
        f'<td><strong>{html.escape(f.title)}</strong><div class="snippet"><code>{html.escape(f.snippet)}</code></div></td>'
        f'<td>{html.escape(f.fix)}</td>'
        f"</tr>"
        for f in findings
    )
    table_section = (
        f"<table><thead><tr><th>Severity</th><th>Rule</th><th>Location</th><th>Issue &amp; Match</th><th>Recommended Fix</th></tr></thead><tbody>{rows_html}</tbody></table>"
        if findings
        else '<p class="clean-pass">No AI-slop patterns detected across the scanned files.</p>'
    )

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Unslop Design Audit Report</title>
  <style>
    :root {{ --bg: #faf9f6; --surface: #ffffff; --subtle: #f2f0eb; --ink: #141413; --muted: #5e5d58; --border: #e4e1d9; --accent: #b84222; --ok: #215732; --warn: #9a5b13; }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; background: var(--bg); color: var(--ink); font-family: system-ui, -apple-system, sans-serif; line-height: 1.5; }}
    main {{ max-width: 1120px; margin: 0 auto; padding: 3rem 1.5rem 4rem; }}
    .eyebrow {{ font-family: ui-monospace, monospace; font-size: 0.75rem; letter-spacing: 0.08em; text-transform: uppercase; color: var(--muted); }}
    h1 {{ font-family: Georgia, serif; font-size: 2.4rem; margin: 0.4rem 0 1.5rem; font-weight: 700; }}
    .metrics {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 1rem; margin-bottom: 2rem; }}
    .metric {{ background: var(--surface); border: 1px solid var(--border); padding: 1.1rem 1.25rem; border-radius: 6px; }}
    .metric-label {{ font-size: 0.8rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.06em; }}
    .metric-val {{ font-size: 1.9rem; font-weight: 700; margin-top: 0.25rem; font-family: ui-monospace, monospace; }}
    .panel {{ background: var(--surface); border: 1px solid var(--border); border-radius: 6px; padding: 1.25rem 1.5rem; margin-bottom: 1.5rem; }}
    .cat-row {{ display: grid; grid-template-columns: 120px 1fr 40px; align-items: center; gap: 0.75rem; margin: 0.5rem 0; }}
    .cat-name {{ font-family: ui-monospace, monospace; font-size: 0.85rem; }}
    .cat-bar-track {{ height: 8px; background: var(--subtle); border-radius: 2px; overflow: hidden; }}
    .cat-bar-fill {{ height: 100%; background: var(--accent); }}
    .cat-val {{ text-align: right; font-family: ui-monospace, monospace; font-size: 0.85rem; color: var(--muted); }}
    .filters {{ display: flex; gap: 0.5rem; margin-bottom: 1rem; }}
    .filter-btn {{ border: 1px solid var(--border); background: var(--surface); color: var(--ink); padding: 0.4rem 0.8rem; border-radius: 4px; cursor: pointer; font-size: 0.85rem; }}
    .filter-btn.active {{ background: var(--ink); color: var(--bg); border-color: var(--ink); }}
    table {{ width: 100%; border-collapse: collapse; font-size: 0.9rem; }}
    th, td {{ text-align: left; padding: 0.75rem 0.65rem; border-bottom: 1px solid var(--border); vertical-align: top; }}
    th {{ font-family: ui-monospace, monospace; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.06em; color: var(--muted); }}
    .badge {{ display: inline-block; padding: 0.15rem 0.45rem; border-radius: 3px; font-family: ui-monospace, monospace; font-size: 0.72rem; font-weight: 700; }}
    .badge-error {{ background: #fbeae5; color: var(--accent); }}
    .badge-warn {{ background: #f8f0dc; color: var(--warn); }}
    .snippet {{ margin-top: 0.35rem; font-size: 0.8rem; color: var(--muted); word-break: break-word; }}
    .clean-pass {{ color: var(--ok); font-weight: 600; }}
    .muted {{ color: var(--muted); }}
  </style>
</head>
<body>
  <main>
    <div class="eyebrow">unslop-design v{__version__} // static ui audit</div>
    <h1>AI-Slop Design Audit Report</h1>
    <section class="metrics">
      <div class="metric"><div class="metric-label">Slop Score</div><div class="metric-val">{slop_score}/100</div></div>
      <div class="metric"><div class="metric-label">Grade</div><div class="metric-val">{html.escape(grade)}</div></div>
      <div class="metric"><div class="metric-label">Files Scanned</div><div class="metric-val">{file_count}</div></div>
      <div class="metric"><div class="metric-label">Errors / Warnings</div><div class="metric-val">{errors} / {warns}</div></div>
    </section>
    <section class="panel"><div class="eyebrow">Category Breakdown</div>{cat_rows}</section>
    <section class="panel">
      <div class="filters">
        <button class="filter-btn active" type="button" onclick="filterRows('all', this)">All ({len(findings)})</button>
        <button class="filter-btn" type="button" onclick="filterRows('error', this)">Errors ({errors})</button>
        <button class="filter-btn" type="button" onclick="filterRows('warn', this)">Warnings ({warns})</button>
      </div>
      {table_section}
    </section>
  </main>
  <script>
    function filterRows(sev, btn) {{
      document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      document.querySelectorAll('tbody tr').forEach(tr => {{
        tr.style.display = (sev === 'all' || tr.dataset.sev === sev) ? '' : 'none';
      }});
    }}
  </script>
</body>
</html>
"""


def render_synced_adapters(core_body: str) -> dict[str, str]:
    body = core_body.strip()
    return {
        "adapters/gemini/GEMINI.md": f"<!-- Adapter: Google Gemini CLI (place in project root as GEMINI.md) -->\n{body}\n",
        "adapters/gemini/gem-instructions.md": (
            "# Gemini Gem / AI Studio System Instructions — Unslop Design\n\n"
            "Paste the instructions below into a custom **Gemini Gem** or **Google AI Studio** System Instruction field.\n\n"
            f"{body}\n"
        ),
        "adapters/antigravity/.agent/rules/unslop-design.md": (
            "---\ntrigger: always_on\ndescription: Enforce human-crafted UI design and block AI-slop visual, layout, and copy patterns.\n---\n\n"
            f"{body}\n"
        ),
        "adapters/antigravity/.agent/skills/unslop-design/SKILL.md": (
            "---\nname: unslop-design\ndescription: Remove AI-slop design patterns (purple gradients, neon orbs, glassmorphism bloat, generic copy) and enforce intentional UI craft.\n---\n\n"
            f"{body}\n"
        ),
        "adapters/chatgpt/gpt-system-prompt.md": (
            "# ChatGPT Custom GPT / Project Instructions — Unslop Design\n\n"
            "Paste into your **ChatGPT Project Instructions** or **Custom GPT Instructions**:\n\n"
            f"{body}\n"
        ),
        "adapters/codex/AGENTS.md": (
            "<!-- Adapter: OpenAI Codex CLI (place in repository root as AGENTS.md) -->\n"
            f"{body}\n\n"
            "## Codex Execution Workflow\n"
            "- Before editing frontend files, run `python3 cli/unslop.py scan <dir>` if available.\n"
            "- After UI edits, re-run `python3 cli/unslop.py scan <dir> --strict` and resolve all `error` findings.\n"
        ),
        "adapters/claude/project-instructions.md": (
            "# Claude Project Instructions — Unslop Design\n\n"
            "Paste into **Claude Project -> Project Instructions**:\n\n"
            f"{body}\n"
        ),
        "adapters/claude/skill/SKILL.md": (
            "---\nname: unslop-design\ndescription: Enforce human-crafted, non-generic UI design and strip AI-slop visual, layout, and copy patterns from frontend projects.\n---\n\n"
            f"{body}\n"
        ),
        "adapters/claude-code/CLAUDE.md": (
            "<!-- Adapter: Claude Code (place in repository root as CLAUDE.md) -->\n"
            f"{body}\n\n"
            "## Claude Code Verification\n"
            "- Run `python3 cli/unslop.py scan <target> --strict` after UI edits when the CLI is present.\n"
            "- Use `/unslop <path>` to perform a structured anti-slop refactor pass.\n"
        ),
        "adapters/claude-code/.claude/skills/unslop-design/SKILL.md": (
            "---\nname: unslop-design\ndescription: Remove AI-slop design cliches from HTML, CSS, Tailwind, React, Vue, and Svelte codebases.\n---\n\n"
            f"{body}\n"
        ),
        "adapters/opencode/AGENTS.md": f"<!-- Adapter: OpenCode (place in repository root as AGENTS.md) -->\n{body}\n",
        "adapters/opencode/.opencode/agent/design-auditor.md": (
            "---\ndescription: Specialized UI design auditor that detects and removes AI-slop aesthetics from frontend codebases.\nmode: subagent\n---\n\n"
            f"{body}\n\n"
            "## Audit Protocol\n"
            "1. Scan target files with `python3 cli/unslop.py scan <path> --format json` if available.\n"
            "2. Refactor offending templates, styles, and copy while keeping layout responsive and WCAG AA compliant.\n"
            "3. Verify zero `error`-level slop rules remain.\n"
        ),
        "adapters/cursor/.cursor/rules/unslop-design.mdc": (
            "---\ndescription: Prevent and remove AI-slop UI design patterns in frontend code\n"
            'globs: ["**/*.html", "**/*.css", "**/*.scss", "**/*.jsx", "**/*.tsx", "**/*.vue", "**/*.svelte"]\n'
            "alwaysApply: true\n---\n\n"
            f"{body}\n"
        ),
        "adapters/windsurf/.windsurfrules": f"# Windsurf Rules — Unslop Design\n\n{body}\n",
        "adapters/copilot/.github/copilot-instructions.md": f"# GitHub Copilot Instructions — Unslop Design\n\n{body}\n",
        "adapters/cline/.clinerules": f"# Cline / Roo Code Rules — Unslop Design\n\n{body}\n",
        "adapters/aider/CONVENTIONS.md": f"# Aider Conventions — Unslop Design\n\n{body}\n",
        "adapters/zed/.rules": f"# Zed Assistant Rules — Unslop Design\n\n{body}\n",
        "adapters/universal/AGENTS.md": f"<!-- Universal AGENTS.md compatible with Codex, OpenCode, Aider, Zed, and multi-agent setups -->\n{body}\n",
    }


def cmd_scan(args: argparse.Namespace) -> int:
    cwd = Path.cwd()
    config = load_config(cwd)
    ignore_patterns = load_ignore_patterns(cwd, config)
    rules = load_rules(RULES_PATH, config)

    targets = [Path(p) for p in args.paths]
    missing = [str(p) for p in targets if not p.exists()]
    if missing:
        print(f"Error: path(s) not found: {', '.join(missing)}", file=sys.stderr)
        return 2

    findings, slop_score, file_count = scan_paths(targets, rules, ignore_patterns)

    if args.format == "json":
        output = json.dumps(
            {
                "version": __version__,
                "files_scanned": file_count,
                "slop_score": slop_score,
                "grade": grade_for_score(slop_score),
                "errors": sum(1 for f in findings if f.severity == "error"),
                "warnings": sum(1 for f in findings if f.severity == "warn"),
                "findings": [asdict(f) for f in findings],
            },
            indent=2,
        )
    elif args.format == "markdown":
        output = format_markdown(findings, slop_score, file_count)
    elif args.format == "html":
        output = format_html(findings, slop_score, file_count)
    else:
        output = format_text(findings, slop_score, file_count)

    if args.output:
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(output, encoding="utf-8")
        print(f"Wrote {args.format} audit report to {out_path}")
    else:
        print(output)

    if args.strict and any(f.severity == "error" for f in findings):
        return 1
    if args.max_score is not None and slop_score > args.max_score:
        return 1
    return 0


def cmd_fix(args: argparse.Namespace) -> int:
    cwd = Path.cwd()
    config = load_config(cwd)
    ignore_patterns = load_ignore_patterns(cwd, config)
    allowed_exts = {".html", ".css", ".scss", ".jsx", ".tsx", ".vue", ".svelte"}
    files = iter_target_files([Path(p) for p in args.paths], allowed_exts, ignore_patterns)

    changed_files = 0
    total_replacements = 0
    for fpath in files:
        original = fpath.read_text(encoding="utf-8", errors="ignore")
        updated = original
        file_hits = 0
        for _rule_id, regex, replacement in AUTO_FIX_TRANSFORMS:
            updated, count = regex.subn(replacement, updated)
            file_hits += count
        # Collapse double spaces left inside class attributes cleanly
        updated = re.sub(r'class="([^"]+)"', lambda m: 'class="' + " ".join(m.group(1).split()) + '"', updated)

        if updated != original:
            changed_files += 1
            total_replacements += file_hits
            if args.write:
                fpath.write_text(updated, encoding="utf-8")
                print(f"Fixed {fpath} ({file_hits} mechanical slop pattern(s))")
            else:
                diff = difflib.unified_diff(
                    original.splitlines(keepends=True),
                    updated.splitlines(keepends=True),
                    fromfile=str(fpath),
                    tofile=f"{fpath} (auto-fixed)",
                )
                sys.stdout.writelines(diff)

    mode = "Applied" if args.write else "Dry-run preview"
    print(f"{mode}: {changed_files} file(s), {total_replacements} mechanical fix(es).")
    if not args.write and changed_files > 0:
        print("Re-run with --write to apply these changes in place.")
    return 0


def cmd_export_tokens(args: argparse.Namespace) -> int:
    presets = load_presets_data()
    meta = presets[args.preset]
    t = meta["tokens"]

    if args.format == "css":
        out = (PRESETS_DIR / f"{args.preset}.css").read_text(encoding="utf-8")
    elif args.format == "tailwind":
        out = (
            f"/* Tailwind CSS v4 @theme — {meta['label']} */\n"
            "@theme {\n"
            f"  --color-canvas: {t['bg-canvas']};\n"
            f"  --color-surface: {t['bg-surface']};\n"
            f"  --color-subtle: {t['bg-subtle']};\n"
            f"  --color-ink: {t['ink-primary']};\n"
            f"  --color-ink-secondary: {t['ink-secondary']};\n"
            f"  --color-ink-muted: {t['ink-muted']};\n"
            f"  --color-border: {t['border-hairline']};\n"
            f"  --color-accent: {t['accent']};\n"
            f"  --color-accent-hover: {t['accent-hover']};\n"
            f"  --font-display: {t['font-display']};\n"
            f"  --font-sans: {t['font-sans']};\n"
            f"  --font-mono: {t['font-mono']};\n"
            f"  --radius-sm: {t['radius-sm']};\n"
            f"  --radius-md: {t['radius-md']};\n"
            "}\n"
        )
    elif args.format == "shadcn":
        out = (
            f"/* shadcn/ui compatible theme variables — {meta['label']} */\n"
            ":root {\n"
            f"  --background: {t['bg-canvas']};\n"
            f"  --foreground: {t['ink-primary']};\n"
            f"  --card: {t['bg-surface']};\n"
            f"  --card-foreground: {t['ink-primary']};\n"
            f"  --muted: {t['bg-subtle']};\n"
            f"  --muted-foreground: {t['ink-muted']};\n"
            f"  --primary: {t['accent']};\n"
            f"  --primary-foreground: {t['accent-ink']};\n"
            f"  --border: {t['border-hairline']};\n"
            f"  --ring: {t['accent']};\n"
            f"  --radius: {t['radius-md']};\n"
            "}\n"
        )
    else:
        out = json.dumps({"preset": args.preset, "label": meta["label"], "tokens": t}, indent=2) + "\n"

    if args.output:
        p = Path(args.output)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(out, encoding="utf-8")
        print(f"Exported {args.preset} ({args.format}) to {p}")
    else:
        print(out, end="")
    return 0


def cmd_contrast(args: argparse.Namespace) -> int:
    try:
        ratio = contrast_ratio(args.fg, args.bg)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    aa_normal = "PASS" if ratio >= 4.5 else "FAIL"
    aaa_normal = "PASS" if ratio >= 7.0 else "FAIL"
    aa_large = "PASS" if ratio >= 3.0 else "FAIL"
    print(f"Contrast {args.fg} on {args.bg}: {ratio:.2f}:1")
    print(f"  WCAG AA  Normal Text (>=4.5:1): {aa_normal}")
    print(f"  WCAG AAA Normal Text (>=7.0:1): {aaa_normal}")
    print(f"  WCAG AA  Large Text  (>=3.0:1): {aa_large}")
    return 0 if ratio >= 4.5 else 1


def cmd_brief(args: argparse.Namespace) -> int:
    presets = load_presets_data()
    spec = DESIGN_BRIEFS[args.domain]
    preset_key = args.preset or spec["preset"]
    meta = presets[preset_key]
    t = meta["tokens"]
    print(f"# Pre-Flight Anti-Slop Design Brief ({args.domain.upper()})")
    print(f"- **Aesthetic Reference:** {spec['reference']}")
    print(f"- **Preset:** `{preset_key}` ({meta['tagline']})")
    print(f"- **Palette:** Canvas `{t['bg-canvas']}`, Surface `{t['bg-surface']}`, Ink `{t['ink-primary']}`, Muted `{t['ink-muted']}`, Accent `{t['accent']}`")
    print(f"- **Typography:** Display {t['font-display']} | Body {t['font-sans']} | Mono {t['font-mono']}")
    print(f"- **Layout Direction:** {spec['layout']}")
    print("- **Hard Bans:** No purple-blue gradients, no `blur-3xl` orbs, no glassmorphism stacks, no decorative emojis in UI chrome, no fake testimonials/metrics.")
    return 0


def cmd_install(args: argparse.Namespace) -> int:
    dest = Path(args.dest).resolve()
    dest.mkdir(parents=True, exist_ok=True)
    targets = list(PLATFORM_TARGETS.keys()) if args.target == "all" else [args.target]

    copied: list[str] = []
    for target in targets:
        for src_rel, dst_rel in PLATFORM_TARGETS[target]:
            src = REPO_ROOT / src_rel
            dst = dest / dst_rel
            if dst.exists() and not args.force:
                print(f"Skipping existing file (use --force to overwrite): {dst}")
                continue
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            copied.append(str(dst))

    if args.preset:
        preset_src = PRESETS_DIR / f"{args.preset}.css"
        preset_dst = dest / "styles" / f"unslop-{args.preset}.css"
        preset_dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(preset_src, preset_dst)
        copied.append(str(preset_dst))
    elif args.with_tokens:
        tok_dst = dest / "styles" / "unslop-tokens.css"
        tok_dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(REPO_ROOT / "core" / "DESIGN_TOKENS_STARTER.css", tok_dst)
        copied.append(str(tok_dst))

    print(f"Installed {len(copied)} file(s) into {dest} for target '{args.target}'.")
    for item in copied:
        print(f"  + {item}")
    return 0


def cmd_sync(args: argparse.Namespace) -> int:
    core_body = SYSTEM_PROMPT_PATH.read_text(encoding="utf-8")
    expected_map = render_synced_adapters(core_body)
    drifted: list[str] = []

    for rel_path, expected in expected_map.items():
        target = REPO_ROOT / rel_path
        current = target.read_text(encoding="utf-8") if target.exists() else None
        if current != expected:
            drifted.append(rel_path)
            if not args.check:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(expected, encoding="utf-8")

    if args.check:
        if drifted:
            print("Adapter drift detected! Run `python3 cli/unslop.py sync` to update:", file=sys.stderr)
            for item in drifted:
                print(f"  - {item}", file=sys.stderr)
            return 1
        print(f"All {len(expected_map)} adapters are in sync with core/SYSTEM_PROMPT.md.")
        return 0

    print(f"Synced {len(drifted)} updated adapter(s) out of {len(expected_map)} total.")
    return 0


def cmd_init(args: argparse.Namespace) -> int:
    dest = Path(args.dest).resolve()
    dest.mkdir(parents=True, exist_ok=True)
    rc_path = dest / ".unsloprc.json"
    ignore_path = dest / ".unslopignore"

    if not rc_path.exists() or args.force:
        rc_path.write_text(
            json.dumps(
                {
                    "disabled_rules": [],
                    "severity_overrides": {},
                    "ignore_paths": ["dist/*", "build/*", "vendor/*"],
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        print(f"Created {rc_path}")

    if not ignore_path.exists() or args.force:
        ignore_path.write_text(
            "# Paths ignored by unslop scan\nnode_modules/*\ndist/*\nbuild/*\n*.min.css\n*.min.js\n",
            encoding="utf-8",
        )
        print(f"Created {ignore_path}")
    return 0


def cmd_list_rules(_args: argparse.Namespace) -> int:
    for r in load_rules():
        print(f"{r['id']:<10} [{r['severity']:<5}] ({r['category']:<13}) {r['title']}")
    return 0


def cmd_list_presets(_args: argparse.Namespace) -> int:
    for key, meta in load_presets_data().items():
        print(f"{key:<18} {meta['label']:<16} — {meta['tagline']}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    presets_keys = list(load_presets_data().keys()) if PRESETS_JSON_PATH.exists() else []
    parser = argparse.ArgumentParser(
        prog="unslop",
        description="Remove AI-slop design patterns, auto-fix UI clichés, export Tailwind/shadcn tokens, and install rules across 13 AI tools.",
    )
    parser.add_argument("--version", action="version", version=f"unslop {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_scan = sub.add_parser("scan", help="Scan files or directories for AI-slop design patterns.")
    p_scan.add_argument("paths", nargs="+")
    p_scan.add_argument("--format", choices=["text", "json", "markdown", "html"], default="text")
    p_scan.add_argument("--output", "-o", default=None)
    p_scan.add_argument("--strict", action="store_true")
    p_scan.add_argument("--max-score", type=int, default=None)
    p_scan.set_defaults(func=cmd_scan)

    p_fix = sub.add_parser("fix", help="Auto-fix safe mechanical AI-slop patterns (dry-run by default).")
    p_fix.add_argument("paths", nargs="+")
    p_fix.add_argument("--write", action="store_true", help="Apply fixes in place instead of printing a diff.")
    p_fix.set_defaults(func=cmd_fix)

    p_export = sub.add_parser("export-tokens", help="Export a preset as CSS, Tailwind v4 @theme, shadcn/ui, or JSON.")
    p_export.add_argument("--preset", required=True, choices=presets_keys)
    p_export.add_argument("--format", choices=["css", "tailwind", "shadcn", "json"], default="tailwind")
    p_export.add_argument("--output", "-o", default=None)
    p_export.set_defaults(func=cmd_export_tokens)

    p_contrast = sub.add_parser("contrast", help="Check WCAG 2.1 contrast ratio between two hex colors.")
    p_contrast.add_argument("fg", help="Foreground hex color (e.g. #141413)")
    p_contrast.add_argument("bg", help="Background hex color (e.g. #FAF9F6)")
    p_contrast.set_defaults(func=cmd_contrast)

    p_brief = sub.add_parser("brief", help="Generate a ready-to-paste Pre-Flight Anti-Slop Design Brief.")
    p_brief.add_argument("--domain", required=True, choices=list(DESIGN_BRIEFS.keys()))
    p_brief.add_argument("--preset", choices=presets_keys, default=None)
    p_brief.set_defaults(func=cmd_brief)

    p_install = sub.add_parser("install", help="Install anti-slop rules for a specific AI tool into your project.")
    p_install.add_argument("--target", required=True, choices=["all", *PLATFORM_TARGETS.keys()])
    p_install.add_argument("--dest", default=".")
    p_install.add_argument("--force", action="store_true")
    p_install.add_argument("--with-tokens", action="store_true")
    p_install.add_argument("--preset", choices=presets_keys, default=None)
    p_install.set_defaults(func=cmd_install)

    p_sync = sub.add_parser("sync", help="Regenerate or verify all platform adapters from core/SYSTEM_PROMPT.md.")
    p_sync.add_argument("--check", action="store_true")
    p_sync.set_defaults(func=cmd_sync)

    p_init = sub.add_parser("init", help="Create .unsloprc.json and .unslopignore in a project.")
    p_init.add_argument("--dest", default=".")
    p_init.add_argument("--force", action="store_true")
    p_init.set_defaults(func=cmd_init)

    sub.add_parser("list-rules", help="List all 35 active anti-slop detection rules.").set_defaults(func=cmd_list_rules)
    sub.add_parser("list-presets", help="List all 8 curated non-slop design token presets.").set_defaults(func=cmd_list_presets)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
