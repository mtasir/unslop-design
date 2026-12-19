# Changelog

## v3.0.0
- Added **Auto-Fix Engine** (`unslop fix` with `--dry-run` diff preview and `--write`).
- Added **Interactive Browser Playground** (`playground/index.html`) + GitHub Pages deployment workflow (`.github/workflows/pages.yml`).
- Added **Token Exporter** (`unslop export-tokens`) for CSS custom properties, **Tailwind CSS v4 `@theme`**, **shadcn/ui**, and JSON.
- Added **3 new curated presets** (`warm-brutalist`, `nordic-slate`, `tokyo-ink`) — 8 presets total.
- Added **WCAG 2.1 Contrast Checker** (`unslop contrast #fg #bg`) and **Pre-Flight Design Brief Generator** (`unslop brief --domain <type>`).
- Expanded detection engine from 30 to **35 anti-slop rules**.

## v2.0.0
- Expanded to 30 rules, 13 AI platforms, 5 CSS presets, HTML reports, `unslop sync`, inline suppressions, and Composite GitHub Action.

## v1.0.0
- Initial release with 20 anti-slop rules, 10 AI platform adapters, CLI scanner, and CI workflow.
