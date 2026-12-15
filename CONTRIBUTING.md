# Contributing to unslop-design

1. Add or refine detection rules in `core/rules.json`.
2. Update `core/SYSTEM_PROMPT.md` and run `python3 cli/unslop.py sync` to update all 13 platform adapters automatically.
3. Add unit tests in `tests/test_unslop.py` covering positive, negative, and suppression cases.
4. Run `python3 -m unittest discover -s tests -v` and `python3 cli/unslop.py sync --check` before opening a pull request.
