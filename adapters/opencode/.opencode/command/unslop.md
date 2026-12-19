---
description: Scan, auto-fix, and refactor a UI path to eliminate AI-slop design patterns
---

Run an anti-slop UI audit on `$ARGUMENTS`:
1. Execute `python3 cli/unslop.py scan $ARGUMENTS` and preview mechanical fixes via `python3 cli/unslop.py fix $ARGUMENTS`.
2. Refactor all flagged slop patterns into cohesive, restrained, domain-appropriate UI.
3. Re-scan with `--strict` and report the updated Slop Score.
