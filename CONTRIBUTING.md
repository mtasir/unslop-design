# Contributing to unslop-design

1. Add or refine detection rules in `core/rules.json`.
2. Update `core/SYSTEM_PROMPT.md` and `core/ANTI_PATTERNS.md` when introducing new guidance.
3. Add test cases in `tests/test_unslop.py` covering both a positive slop sample and a clean crafted sample.
4. Run `python3 -m unittest discover -s tests -v` before opening a pull request.
