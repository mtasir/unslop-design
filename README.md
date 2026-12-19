<p align="center">
  <img src="assets/banner.svg" alt="unslop-design banner" width="100%" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/version-3.0.0-141413?style=flat-square" alt="Version 3.0.0" />
  <img src="https://img.shields.io/badge/rules-35_anti--slop_checks-B84222?style=flat-square" alt="35 Anti-Slop Checks" />
  <img src="https://img.shields.io/badge/platforms-13_AI_tools-215732?style=flat-square" alt="13 AI Tools" />
  <img src="https://img.shields.io/badge/presets-8_craft_themes-0047AB?style=flat-square" alt="8 Craft Themes" />
  <img src="https://img.shields.io/badge/license-MIT-52525B?style=flat-square" alt="MIT License" />
</p>

Remove generic **"AI slop"** design patterns from AI-assisted web and UI projects — **before generation** (via native rules across 13 AI tools and Pre-Flight Design Briefs) and **after generation** (via a zero-dependency linter, auto-fix engine, Tailwind v4 / shadcn/ui token exporter, WCAG contrast checker, and live browser playground).

## New in v3.0

- **Auto-Fix Engine (`unslop fix`)**: Preview unified diffs (`--dry-run`) or automatically strip mechanical slop (`--write`) like decorative UI emojis, bouncy `hover:scale-105` cards, `animate-bounce`, gradient-clipped headlines, over-tracked labels, `#000` backgrounds, and low-contrast gray text.
- **Interactive Browser Playground (`playground/index.html`)**: Zero-dependency studio (GitHub Pages ready) featuring a live 8-preset theme switcher, client-side slop scanner, one-click CSS / Tailwind v4 / shadcn/ui exporter, and WCAG contrast checker.
- **Tailwind CSS v4 `@theme` & shadcn/ui Exporter (`unslop export-tokens`)**: Export any preset directly to `css`, `tailwind`, `shadcn`, or `json`.
- **8 Curated Non-Slop Presets**: Added `warm-brutalist`, `nordic-slate`, and `tokyo-ink` alongside `editorial-paper`, `swiss-grid`, `studio-dark`, `botanical-calm`, and `industrial-mono`.
- **WCAG 2.1 Contrast Checker (`unslop contrast #fg #bg`)**: Verify AA/AAA text contrast from your terminal or CI.
- **Pre-Flight Design Brief Generator (`unslop brief --domain saas`)**: Generate copy-pasteable anti-slop design briefs for `saas`, `editorial`, `dashboard`, `portfolio`, `docs`, and `ecommerce`.
- **35 Anti-Slop Rules**: Expanded coverage including missing `<img>` `alt` attributes, card-inside-card nesting, translucent dark-card ring bloat, oversized headlines missing tight line-height, and synthetic SaaS copy.

## Platform Compatibility Matrix (13 Tools)

| Tool / Platform | Install Target | Installed Files |
| :--- | :--- | :--- |
| **Google Gemini / Gemini CLI** | `--target gemini` | `GEMINI.md` (+ `gem-instructions.md` for Gems/AI Studio) |
| **Google Antigravity** | `--target antigravity` | `.agent/rules/unslop-design.md`, `.agent/workflows/audit-ui-slop.md`, `.agent/skills/unslop-design/SKILL.md` |
| **ChatGPT (Projects & GPTs)** | `--target chatgpt` | `docs/ai-rules/chatgpt-custom-instructions.md`, `docs/ai-rules/chatgpt-gpt-system-prompt.md` |
| **OpenAI Codex CLI** | `--target codex` | `AGENTS.md` |
| **Claude (Projects & Skills)** | `--target claude` | `docs/ai-rules/claude-project-instructions.md`, `docs/ai-rules/claude-skill/SKILL.md` |
| **Claude Code** | `--target claude-code` | `CLAUDE.md`, `.claude/commands/unslop.md`, `.claude/skills/unslop-design/SKILL.md` |
| **OpenCode** | `--target opencode` | `AGENTS.md`, `.opencode/agent/design-auditor.md`, `.opencode/command/unslop.md` |
| **Cursor** | `--target cursor` | `.cursor/rules/unslop-design.mdc` |
| **Windsurf** | `--target windsurf` | `.windsurfrules` |
| **GitHub Copilot** | `--target copilot` | `.github/copilot-instructions.md` |
| **Cline / Roo Code** | `--target cline` | `.clinerules` |
| **Aider** | `--target aider` | `CONVENTIONS.md` |
| **Zed Assistant** | `--target zed` | `.rules` |

## Quickstart

Requires **Python 3.9+** (zero external dependencies).

```bash
# 1. Install rules + a curated design preset into your project
python3 cli/unslop.py install --target claude-code --dest /path/to/project --preset nordic-slate

# 2. Scan your UI code & generate an interactive HTML audit report
python3 cli/unslop.py scan ./src --format html --output slop-report.html

# 3. Auto-fix mechanical slop (preview diff first, then write)
python3 cli/unslop.py fix ./src
python3 cli/unslop.py fix ./src --write

# 4. Export Tailwind v4 @theme or shadcn/ui theme variables
python3 cli/unslop.py export-tokens --preset tokyo-ink --format tailwind
python3 cli/unslop.py export-tokens --preset editorial-paper --format shadcn

# 5. Check WCAG contrast or generate a Pre-Flight Design Brief
python3 cli/unslop.py contrast "#141413" "#FAF9F6"
python3 cli/unslop.py brief --domain saas
```

### Use as a GitHub Action

```yaml
- name: Audit UI for AI slop
  uses: mtasir/unslop-design@v3.0.0
  with:
    path: src
    strict: "true"
    max-score: "20"
```

### Live Playground (GitHub Pages)
Open `playground/index.html` locally in any browser, or enable **Settings → Pages → GitHub Actions** to publish the included `.github/workflows/pages.yml` automatically.

## License

MIT — see [LICENSE](LICENSE).
