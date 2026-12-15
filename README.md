<p align="center">
  <img src="assets/banner.svg" alt="unslop-design banner" width="100%" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/version-2.0.0-141413?style=flat-square" alt="Version 2.0.0" />
  <img src="https://img.shields.io/badge/rules-30_anti--slop_checks-B84222?style=flat-square" alt="30 Anti-Slop Checks" />
  <img src="https://img.shields.io/badge/platforms-13_AI_tools-215732?style=flat-square" alt="13 AI Tools" />
  <img src="https://img.shields.io/badge/dependencies-zero_(Python_3.9%2B)-0047AB?style=flat-square" alt="Zero Dependencies" />
  <img src="https://img.shields.io/badge/license-MIT-52525B?style=flat-square" alt="MIT License" />
</p>

Remove generic **"AI slop"** design patterns from your AI-assisted web and UI projects — **before generation** (via native AI rules, skills, and workflows) and **after generation** (via a zero-dependency CLI scanner, interactive HTML audit reports, pre-commit hook, and reusable GitHub Action).

## What's Inside

- **30 Machine-Readable Anti-Slop Rules (`core/rules.json`)**: Catches purple-blue gradients, 3-stop neon gradients, floating `blur-3xl` orbs, neon glow shadows, glassmorphism bloat, fake macOS traffic-light dots, decorative UI emojis, pulsing hero pills, Inter-only defaults, AI buzzword headlines, fake testimonials, vanity metrics, missing `prefers-reduced-motion`, and accessibility issues.
- **13 Native AI Platform Adapters (`adapters/`)**: Automatically synced from one canonical source (`core/SYSTEM_PROMPT.md`) via `unslop sync`.
- **5 Curated Non-Slop Design Token Presets (`presets/`)**: `editorial-paper`, `swiss-grid`, `studio-dark`, `botanical-calm`, and `industrial-mono`.
- **Zero-Dependency CLI (`cli/unslop.py`)**: Outputs `text`, `json`, `markdown`, or a filterable **interactive HTML audit report** (`--format html`).
- **Config & Escape Hatches**: Supports `.unsloprc.json`, `.unslopignore`, and inline `unslop-ignore` / `unslop-ignore-next-line` comments.
- **CI/CD Ready**: Includes a reusable **GitHub Action (`action.yml`)** and **pre-commit hook (`.pre-commit-hooks.yaml`)**.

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

Requires **Python 3.9+** with zero external packages.

### 1. Install rules + a curated design preset into your project

```bash
# Install for Claude Code with the Swiss Grid preset
python3 cli/unslop.py install --target claude-code --dest /path/to/your-project --preset swiss-grid

# Install for Antigravity, Gemini, or OpenCode
python3 cli/unslop.py install --target antigravity --dest /path/to/your-project --preset editorial-paper

# Or install all 13 adapters at once
python3 cli/unslop.py install --target all --dest /path/to/your-project --force
```

Windows PowerShell:

```powershell
.\scripts\install.ps1 -Target opencode -Dest C:\path\to\your-project -Preset studio-dark
```

### 2. Scan your UI code & generate an HTML report

```bash
# Terminal summary with Slop Score (0-100)
python3 cli/unslop.py scan ./src

# Generate an interactive HTML audit report
python3 cli/unslop.py scan ./src --format html --output slop-report.html

# Strict CI gate (fails on any error-level slop finding)
python3 cli/unslop.py scan ./src --strict --max-score 15
```

### 3. Customize rules or suppress intentional exceptions

```bash
# Create .unsloprc.json and .unslopignore
python3 cli/unslop.py init
```

Inline suppression in HTML/CSS/JSX:

```html
<!-- unslop-ignore-next-line COLOR-003 -->
<h1 class="bg-clip-text text-transparent">Intentional art-direction headline</h1>
```

### 4. Use as a GitHub Action in any repository

```yaml
- name: Audit UI for AI slop
  uses: YOUR-USERNAME/unslop-design@main
  with:
    path: src
    strict: "true"
    max-score: "20"
```

## Contributing & Adapter Sync

Edit `core/SYSTEM_PROMPT.md` once and run:

```bash
python3 cli/unslop.py sync
python3 -m unittest discover -s tests -v
```

CI automatically enforces `python3 cli/unslop.py sync --check` so adapters never drift out of sync.

## License

MIT — see [LICENSE](LICENSE).
