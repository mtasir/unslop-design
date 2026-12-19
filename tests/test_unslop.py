#!/usr/bin/env python3
"""Unit tests for unslop-design v3.0.0."""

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


class TestUnslopDesignV3(unittest.TestCase):
    def test_rules_schema_and_regex_compile(self) -> None:
        data = json.loads(RULES_PATH.read_text(encoding="utf-8"))
        self.assertEqual(data["schema_version"], "3.0.0")
        self.assertGreaterEqual(len(data["rules"]), 35)
        seen_ids: set[str] = set()
        for rule in data["rules"]:
            self.assertNotIn(rule["id"], seen_ids)
            seen_ids.add(rule["id"])
            re.compile(rule["pattern"], re.IGNORECASE | re.MULTILINE)

    def test_slop_and_crafted_examples(self) -> None:
        slop = subprocess.run(
            [sys.executable, str(CLI_PATH), "scan", str(REPO_ROOT / "examples" / "slop-landing.html"), "--format", "json", "--strict"],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(slop.returncode, 1)
        self.assertEqual(json.loads(slop.stdout)["slop_score"], 100)

        craft = subprocess.run(
            [sys.executable, str(CLI_PATH), "scan", str(REPO_ROOT / "examples" / "crafted-landing.html"), "--format", "json", "--strict"],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(craft.returncode, 0, msg=craft.stdout)
        self.assertEqual(json.loads(craft.stdout)["slop_score"], 0)

    def test_autofix_dry_run_and_write(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            sample = Path(tmp) / "messy.html"
            sample.write_text(
                '<div class="hover:scale-105 animate-bounce tracking-widest uppercase">🚀 Launch</div>\n',
                encoding="utf-8",
            )
            dry = subprocess.run([sys.executable, str(CLI_PATH), "fix", str(sample)], capture_output=True, text=True, check=False)
            self.assertEqual(dry.returncode, 0)
            self.assertIn("hover:scale-105", sample.read_text(encoding="utf-8"))

            apply = subprocess.run([sys.executable, str(CLI_PATH), "fix", str(sample), "--write"], capture_output=True, text=True, check=False)
            self.assertEqual(apply.returncode, 0)
            cleaned = sample.read_text(encoding="utf-8")
            self.assertNotIn("hover:scale-105", cleaned)
            self.assertNotIn("animate-bounce", cleaned)
            self.assertNotIn("🚀", cleaned)

    def test_export_tokens_tailwind_and_shadcn(self) -> None:
        tw = subprocess.run(
            [sys.executable, str(CLI_PATH), "export-tokens", "--preset", "tokyo-ink", "--format", "tailwind"],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(tw.returncode, 0)
        self.assertIn("@theme", tw.stdout)
        self.assertIn("#d94336", tw.stdout)

        sc = subprocess.run(
            [sys.executable, str(CLI_PATH), "export-tokens", "--preset", "nordic-slate", "--format", "shadcn"],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(sc.returncode, 0)
        self.assertIn("--primary:", sc.stdout)

    def test_contrast_checker(self) -> None:
        good = subprocess.run([sys.executable, str(CLI_PATH), "contrast", "#141413", "#faf9f6"], capture_output=True, text=True, check=False)
        self.assertEqual(good.returncode, 0)
        self.assertIn("PASS", good.stdout)

        bad = subprocess.run([sys.executable, str(CLI_PATH), "contrast", "#cbd5e1", "#ffffff"], capture_output=True, text=True, check=False)
        self.assertEqual(bad.returncode, 1)
        self.assertIn("FAIL", bad.stdout)

    def test_design_brief_generator(self) -> None:
        res = subprocess.run([sys.executable, str(CLI_PATH), "brief", "--domain", "saas"], capture_output=True, text=True, check=False)
        self.assertEqual(res.returncode, 0)
        self.assertIn("Pre-Flight Anti-Slop Design Brief", res.stdout)

    def test_sync_check_and_playground_exist(self) -> None:
        sync = subprocess.run([sys.executable, str(CLI_PATH), "sync", "--check"], capture_output=True, text=True, check=False)
        self.assertEqual(sync.returncode, 0, msg=sync.stderr)
        self.assertTrue((REPO_ROOT / "playground" / "index.html").exists())


if __name__ == "__main__":
    unittest.main()
