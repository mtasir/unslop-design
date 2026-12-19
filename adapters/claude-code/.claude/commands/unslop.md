---
description: Audit, auto-fix, and refactor UI files to remove AI-slop design patterns
argument-hint: <file-or-directory>
---

Audit `$ARGUMENTS` for AI-slop design patterns:
1. Run `python3 cli/unslop.py scan $ARGUMENTS` and `python3 cli/unslop.py fix $ARGUMENTS` if available.
2. Refactor remaining visual, layout, copy, and accessibility issues into domain-specific craft.
3. Re-run `python3 cli/unslop.py scan $ARGUMENTS --strict` and report the before/after Slop Score.
