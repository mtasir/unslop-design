#!/usr/bin/env python3
"""unslop: Detect AI-slop UI design patterns and install cross-AI agent rules."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable

REPO_ROOT = Path(__file__).resolve().parent.parent
RULES_PATH = REPO_ROOT / "core" / "rules.json"
ADAPTERS_DIR = REPO_ROOT / "adapters"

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
}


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


def load_rules(rules_path: Path = RULES_PATH) -> list[dict]:
    data = json.loads(rules_path.read_text(encoding="utf-8"))
    return data["rules"]


def iter_target_files(paths: Iterable[Path], allowed_exts: set[str]) -> list[Path]:
    collected: list[Path] = []
    for raw in paths:
        if raw.is_file():
            if raw.suffix.lower() in allowed_exts:
                collected.append(raw)
        elif raw.is_dir():
            for root, dirs, files in os.walk(raw):
                dirs[:] = sorted(d for d in dirs if d not in IGNORED_DIRS)
                for fname in sorted(files):
                    fpath = Path(root) / fname
                    if fpath.suffix.lower() in allowed_exts:
                        collected.append(fpath)
    return collected


def scan_paths(paths: list[Path], rules: list[dict]) -> tuple[list[Finding], int, int]:
    allowed_exts = {ext.lower() for r in rules for ext in r["file_types"]}
    files = iter_target_files(paths, allowed_exts)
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
        ext = fpath.suffix.lower()
        for rule, regex in compiled:
            if ext not in rule["file_types"]:
                continue
            for match in regex.finditer(text):
                line_no = text.count("\n", 0, match.start()) + 1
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

    raw_score = sum(f.weight for f in findings)
    slop_score = min(100, raw_score)
    return findings, slop_score, len(files)


def format_text(findings: list[Finding], slop_score: int, file_count: int) -> str:
    errors = sum(1 for f in findings if f.severity == "error")
    warns = sum(1 for f in findings if f.severity == "warn")
    grade = (
        "CRAFT" if slop_score == 0 else
        "CLEAN" if slop_score <= 15 else
        "NEEDS POLISH" if slop_score <= 40 else
        "HIGH SLOP"
    )
    lines = [
        f"unslop scan summary: {file_count} file(s) scanned | Slop Score: {slop_score}/100 ({grade})",
        f"Findings: {errors} error(s), {warns} warning(s)",
    ]
    if findings:
        lines.append("")
        for f in findings:
            lines.append(f"[{f.severity.upper()}] {f.rule_id} ({f.category}) {f.file}:{f.line}")
            lines.append(f"  Issue:   {f.title}")
            lines.append(f"  Match:   {f.snippet}")
            lines.append(f"  Fix:     {f.fix}")
    return "\n".join(lines)


def format_markdown(findings: list[Finding], slop_score: int, file_count: int) -> str:
    lines = [
        f"## Unslop Audit Report",
        f"",
        f"- **Files scanned:** {file_count}",
        f"- **Slop Score:** {slop_score}/100",
        f"- **Findings:** {len(findings)}",
        f"",
    ]
    if not findings:
        lines.append("No AI-slop patterns detected.")
        return "\n".join(lines)

    lines.append("| Severity | Rule | Location | Issue | Fix |")
    lines.append("| :--- | :--- | :--- | :--- | :--- |")
    for f in findings:
        loc = f"`{f.file}:{f.line}`"
        lines.append(f"| {f.severity} | `{f.rule_id}` | {loc} | {f.title} | {f.fix} |")
    return "\n".join(lines)


def cmd_scan(args: argparse.Namespace) -> int:
    rules = load_rules()
    targets = [Path(p) for p in args.paths]
    missing = [str(p) for p in targets if not p.exists()]
    if missing:
        print(f"Error: path(s) not found: {', '.join(missing)}", file=sys.stderr)
        return 2

    findings, slop_score, file_count = scan_paths(targets, rules)

    if args.format == "json":
        payload = {
            "files_scanned": file_count,
            "slop_score": slop_score,
            "errors": sum(1 for f in findings if f.severity == "error"),
            "warnings": sum(1 for f in findings if f.severity == "warn"),
            "findings": [asdict(f) for f in findings],
        }
        print(json.dumps(payload, indent=2))
    elif args.format == "markdown":
        print(format_markdown(findings, slop_score, file_count))
    else:
        print(format_text(findings, slop_score, file_count))

    if args.strict and any(f.severity == "error" for f in findings):
        return 1
    if args.max_score is not None and slop_score > args.max_score:
        return 1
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

    if args.with_tokens:
        tok_dst = dest / "styles" / "unslop-tokens.css"
        tok_dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(REPO_ROOT / "core" / "DESIGN_TOKENS_STARTER.css", tok_dst)
        copied.append(str(tok_dst))

    print(f"Installed {len(copied)} file(s) into {dest} for target '{args.target}'.")
    for item in copied:
        print(f"  + {item}")
    return 0


def cmd_list_rules(_args: argparse.Namespace) -> int:
    rules = load_rules()
    for r in rules:
        print(f"{r['id']:<10} [{r['severity']:<5}] ({r['category']:<13}) {r['title']}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="unslop",
        description="Remove AI-slop design patterns and install anti-slop rules across AI coding & design tools.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_scan = sub.add_parser("scan", help="Scan files or directories for AI-slop design patterns.")
    p_scan.add_argument("paths", nargs="+", help="Files or directories to scan.")
    p_scan.add_argument("--format", choices=["text", "json", "markdown"], default="text")
    p_scan.add_argument("--strict", action="store_true", help="Exit with code 1 if any error-level finding is detected.")
    p_scan.add_argument("--max-score", type=int, default=None, help="Exit with code 1 if slop score exceeds threshold.")
    p_scan.set_defaults(func=cmd_scan)

    p_install = sub.add_parser("install", help="Install anti-slop rules for a specific AI tool into your project.")
    p_install.add_argument(
        "--target",
        required=True,
        choices=["all", *PLATFORM_TARGETS.keys()],
        help="Target AI tool or 'all'.",
    )
    p_install.add_argument("--dest", default=".", help="Destination project directory (default: current directory).")
    p_install.add_argument("--force", action="store_true", help="Overwrite existing files.")
    p_install.add_argument("--with-tokens", action="store_true", help="Also copy starter CSS design tokens.")
    p_install.set_defaults(func=cmd_install)

    p_rules = sub.add_parser("list-rules", help="List all active anti-slop detection rules.")
    p_rules.set_defaults(func=cmd_list_rules)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
