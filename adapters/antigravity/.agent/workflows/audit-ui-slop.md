---
description: Audit, auto-fix, and refactor a UI component or page to eliminate AI-slop design patterns.
---

1. Run `python3 cli/unslop.py scan <target-path> --format html --output slop-report.html`.
2. Preview mechanical fixes with `python3 cli/unslop.py fix <target-path>` and apply safe fixes with `--write`.
3. Export a curated design preset (`python3 cli/unslop.py export-tokens --preset nordic-slate --format tailwind`) or generate a design brief (`python3 cli/unslop.py brief --domain saas`).
4. Refactor remaining visual, copy, and layout findings and verify `python3 cli/unslop.py scan <target-path> --strict` passes.
