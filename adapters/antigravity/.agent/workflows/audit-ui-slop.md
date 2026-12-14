---
description: Audit and refactor a UI component or page to eliminate AI-slop design patterns.
---

1. Run `python3 cli/unslop.py scan <target-path>` (or inspect the target UI files manually against `.agent/rules/unslop-design.md`).
2. List every detected visual, typographic, layout, motion, and copy cliché.
3. Propose a domain-specific palette (max 3 color roles), typography pairing, and varied section rhythm.
4. Refactor the target files to eliminate all `error` and `warn` slop findings without breaking functionality.
5. Re-run `python3 cli/unslop.py scan <target-path> --strict` and confirm a clean pass.
