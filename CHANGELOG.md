# Changelog

## v2.0.0
- Expanded detection engine from 20 to **30 anti-slop rules** across 7 categories.
- Added **3 new platform adapters** (Cline/Roo Code, Aider, Zed) for **13 total AI tools**.
- Added **5 curated non-slop CSS design token presets** (`editorial-paper`, `swiss-grid`, `studio-dark`, `botanical-calm`, `industrial-mono`).
- Added `--format html` interactive audit report generator and `--output` flag.
- Added `unslop sync` / `unslop sync --check` to prevent adapter drift.
- Added `unslop init`, `.unsloprc.json`, `.unslopignore`, and inline `unslop-ignore` suppression comments.
- Added reusable GitHub Action (`action.yml`), `.pre-commit-hooks.yaml`, and editorial SVG repo banner (`assets/banner.svg`).

## v1.0.0
- Initial release with 20 anti-slop rules, 10 AI platform adapters, CLI scanner, examples, and CI workflow.
