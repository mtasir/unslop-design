---
description: Audit and refactor UI files to remove AI-slop design patterns
argument-hint: <file-or-directory>
---

Audit `$ARGUMENTS` for AI-slop visual, layout, typography, motion, accessibility, and copy patterns:
1. Run `python3 cli/unslop.py scan $ARGUMENTS` if available; otherwise inspect `$ARGUMENTS` directly against `CLAUDE.md`.
2. Replace generic gradients, ambient orbs, glassmorphism stacks, emoji chrome, hype copy, and fake metrics with domain-specific craft.
3. Preserve all existing functionality and accessibility semantics.
4. Re-run `python3 cli/unslop.py scan $ARGUMENTS --strict` and summarize the before/after Slop Score.
