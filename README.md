# unslop-design

Remove generic **"AI slop"** design patterns from your AI-assisted web and UI projects.

`unslop-design` combines a **single canonical anti-slop design rulebook**, a **zero-dependency CLI scanner**, and **native adapters** for every major AI coding and design environment: **Gemini, Google Antigravity, ChatGPT, OpenAI Codex, Claude, Claude Code, OpenCode, Cursor, Windsurf, and GitHub Copilot**.

## Why This Exists

Out of the box, LLMs converge on the exact same visual clichés:
- Purple-to-blue gradients and floating `blur-3xl` neon orbs
- Stacked frosted-glass cards with `rounded-3xl shadow-2xl hover:scale-105`
- Pulsing `✨ AI-Powered` hero badges and decorative rocket/sparkle emojis
- Empty copy (*"Unleash the power of"*, *"Elevate your workflow"*) and fabricated testimonials (*"Sarah Jenkins, CTO at TechFlow"*)

`unslop-design` stops those patterns **before generation** (via native AI rules/skills) and **after generation** (via static linting in your terminal or GitHub Actions).

## Platform Compatibility Matrix

| Tool / Platform | Install Target | Installed Files |
| :--- | :--- | :--- |
| **Google Gemini / Gemini CLI** | `--target gemini` | `GEMINI.md` (+ `adapters/gemini/gem-instructions.md` for Gems) |
| **Google Antigravity** | `--target antigravity` | `.agent/rules/unslop-design.md`, `.agent/workflows/audit-ui-slop.md`, `.agent/skills/unslop-design/SKILL.md` |
| **ChatGPT (Projects & GPTs)** | `--target chatgpt` | `docs/ai-rules/chatgpt-custom-instructions.md`, `docs/ai-rules/chatgpt-gpt-system-prompt.md` |
| **OpenAI Codex CLI** | `--target codex` | `AGENTS.md` |
| **Claude (Projects & Skills)** | `--target claude` | `docs/ai-rules/claude-project-instructions.md`, `docs/ai-rules/claude-skill/SKILL.md` |
| **Claude Code** | `--target claude-code` | `CLAUDE.md`, `.claude/commands/unslop.md`, `.claude/skills/unslop-design/SKILL.md` |
| **OpenCode** | `--target opencode` | `AGENTS.md`, `.opencode/agent/design-auditor.md`, `.opencode/command/unslop.md` |
| **Cursor** | `--target cursor` | `.cursor/rules/unslop-design.mdc` |
| **Windsurf** | `--target windsurf` | `.windsurfrules` |
| **GitHub Copilot** | `--target copilot` | `.github/copilot-instructions.md` |

## Quickstart

Requires **Python 3.9+** (zero external dependencies).

### 1. Install rules into your project

```bash
# Install for a specific tool (e.g., Claude Code, Antigravity, OpenCode, Gemini)
python3 cli/unslop.py install --target claude-code --dest /path/to/your-project --with-tokens

# Or install adapters for all supported tools at once
python3 cli/unslop.py install --target all --dest /path/to/your-project --force
```

On Windows PowerShell:

```powershell
.\scripts\install.ps1 -Target opencode -Dest C:\path\to\your-project
```

### 2. Scan a project for AI-slop patterns

```bash
# Human-readable report with Slop Score (0-100)
python3 cli/unslop.py scan ./src

# Strict CI mode (exits 1 if any error-level slop rule triggers)
python3 cli/unslop.py scan ./src --strict

# JSON or Markdown output for PR comments
python3 cli/unslop.py scan ./src --format markdown
```

### 3. Try it on the bundled before/after examples

```bash
python3 cli/unslop.py scan examples/slop-landing.html
python3 cli/unslop.py scan examples/crafted-landing.html --strict
```

## Repository Structure

```text
unslop-design/
├── core/
│   ├── SYSTEM_PROMPT.md          # Canonical anti-slop design rules
│   ├── ANTI_PATTERNS.md          # Side-by-side Slop vs. Craft guide
│   ├── DESIGN_TOKENS_STARTER.css # Restraint-first CSS custom properties
│   └── rules.json                # 20 machine-readable detection rules
├── adapters/                     # Native configs for 10+ AI tools
├── cli/
│   └── unslop.py                 # Zero-dependency scanner & installer CLI
├── bin/                          # POSIX & Windows command wrappers
├── scripts/                      # install.sh & install.ps1 helpers
├── examples/                     # Before (slop) vs. After (crafted) HTML
├── tests/                        # Automated unittest suite
└── .github/workflows/ci.yml      # GitHub Actions quality gate
```

## Running Tests

```bash
python3 -m unittest discover -s tests -v
```

## License

MIT — see [LICENSE](LICENSE).
