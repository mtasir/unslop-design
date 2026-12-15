#!/usr/bin/env python3
"""Unit tests for unslop-design v2.0 CLI, ruleset, suppression, HTML reports, sync, and adapters."""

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


class TestUnslopDesignV2(unittest.TestCase):
    def test_rules_schema_and_regex_compile(self) -> None:
        data = json.loads(RULES_PATH.read_text(encoding="utf-8"))
        self.assertEqual(data["schema_version"], "2.0.0")
        self.assertGreaterEqual(len(data["rules"]), 30)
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
        self.assertEqual(payload["slop_score"], 100)
        self.assertGreaterEqual(payload["errors"], 5)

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

    def test_inline_suppression_works(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            sample = Path(tmp) / "suppressed.html"
            sample.write_text(
                '<!-- unslop-ignore-next-line COPY-001 -->\n<h1>Elevate your workflow</h1>\n'
                '<div class="from-purple-500 to-blue-500"><!-- unslop-ignore COLOR-001 --></div>\n',
                encoding="utf-8",
            )
            proc = subprocess.run(
                [sys.executable, str(CLI_PATH), "scan", str(sample), "--format", "json", "--strict"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stdout)
            payload = json.loads(proc.stdout)
            self.assertEqual(len(payload["findings"]), 0)

    def test_html_report_generation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "report.html"
            proc = subprocess.run(
                [
                    sys.executable,
                    str(CLI_PATH),
                    "scan",
                    str(REPO_ROOT / "examples" / "slop-landing.html"),
                    "--format",
                    "html",
                    "--output",
                    str(out),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            content = out.read_text(encoding="utf-8")
            self.assertIn("AI-Slop Design Audit Report", content)
            self.assertIn("COLOR-001", content)

    def test_sync_check_passes(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(CLI_PATH), "sync", "--check"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stdout + proc.stderr)

    def test_init_and_rc_disable_rule(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            proc = subprocess.run(
                [sys.executable, str(CLI_PATH), "init", "--dest", str(tmp_path)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0)
            self.assertTrue((tmp_path / ".unsloprc.json").exists())
            self.assertTrue((tmp_path / ".unslopignore").exists())

            (tmp_path / ".unsloprc.json").write_text(
                json.dumps({"disabled_rules": ["COPY-001"], "severity_overrides": {}, "ignore_paths": []}),
                encoding="utf-8",
            )
            sample = tmp_path / "page.html"
            sample.write_text("<h1>Elevate your workflow</h1>", encoding="utf-8")
            scan_proc = subprocess.run(
                [sys.executable, str(CLI_PATH), "scan", str(sample), "--format", "json", "--strict"],
                cwd=tmp_path,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(scan_proc.returncode, 0, msg=scan_proc.stdout)

    def test_install_all_13_targets_and_presets(self) -> None:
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
            "cline",
            "aider",
            "zed",
        ]
        for target in targets:
            with tempfile.TemporaryDirectory() as tmp:
                proc = subprocess.run(
                    [sys.executable, str(CLI_PATH), "install", "--target", target, "--dest", tmp, "--preset", "swiss-grid"],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(proc.returncode, 0, msg=f"Failed for {target}: {proc.stderr}")
                self.assertTrue((Path(tmp) / "styles" / "unslop-swiss-grid.css").exists())


if __name__ == "__main__":
    unittest.main()
