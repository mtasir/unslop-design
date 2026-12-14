#!/usr/bin/env python3
"""Unit tests for unslop-design CLI, ruleset, examples, and platform adapters."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CLI_PATH = REPO_ROOT / "cli" / "unslop.py"
RULES_PATH = REPO_ROOT / "core" / "rules.json"


class TestUnslopDesign(unittest.TestCase):
    def test_rules_schema_and_regex_compile(self) -> None:
        data = json.loads(RULES_PATH.read_text(encoding="utf-8"))
        self.assertIn("rules", data)
        self.assertGreaterEqual(len(data["rules"]), 15)
        seen_ids: set[str] = set()
        for rule in data["rules"]:
            for field in ("id", "category", "severity", "weight", "title", "pattern", "file_types", "why", "fix"):
                self.assertIn(field, rule)
            self.assertNotIn(rule["id"], seen_ids)
            seen_ids.add(rule["id"])
            self.assertIn(rule["severity"], ("error", "warn"))
            re.compile(rule["pattern"], re.IGNORECASE | re.MULTILINE)

    def test_slop_example_is_flagged_strict(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(CLI_PATH), "scan", str(REPO_ROOT / "examples" / "slop-landing.html"), "--format", "json", "--strict"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 1)
        payload = json.loads(proc.stdout)
        self.assertGreaterEqual(payload["slop_score"], 60)
        self.assertGreaterEqual(payload["errors"], 4)

    def test_crafted_example_passes_cleanly(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(CLI_PATH), "scan", str(REPO_ROOT / "examples" / "crafted-landing.html"), "--format", "json", "--strict"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stdout + proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["slop_score"], 0)
        self.assertEqual(payload["errors"], 0)

    def test_install_all_targets(self) -> None:
        targets = [
            "gemini",
            "antigravity",
            "chatgpt",
            "codex",
            "claude",
            "claude-code",
            "opencode",
            "cursor",
            "windsurf",
            "copilot",
        ]
        for target in targets:
            with tempfile.TemporaryDirectory() as tmp:
                proc = subprocess.run(
                    [sys.executable, str(CLI_PATH), "install", "--target", target, "--dest", tmp, "--with-tokens"],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(proc.returncode, 0, msg=f"Failed for {target}: {proc.stderr}")
                self.assertTrue((Path(tmp) / "styles" / "unslop-tokens.css").exists())

    def test_list_rules_command(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(CLI_PATH), "list-rules"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0)
        self.assertIn("COLOR-001", proc.stdout)
        self.assertIn("COPY-001", proc.stdout)


if __name__ == "__main__":
    unittest.main()
