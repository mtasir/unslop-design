---
description: Audit and refactor a UI component or page to eliminate AI-slop design patterns.
---

1. Run `python3 cli/unslop.py scan <target-path> --format html --output slop-report.html` (or inspect files against `.agent/rules/unslop-design.md`).
2. List every detected visual, typographic, layout, motion, copy, and accessibility issue.
3. Choose one curated preset from `presets/` (or define a domain-specific 3-role palette and typography pairing).
4. Refactor the target files to eliminate all `error` and `warn` slop findings without breaking functionality.
5. Re-run `python3 cli/unslop.py scan <target-path> --strict` and confirm a clean pass.
