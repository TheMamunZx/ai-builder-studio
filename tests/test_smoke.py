#!/usr/bin/env python3
"""Stdlib smoke tests for manifest, pack validator, and project scaffolder."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VALIDATE_SCRIPT = ROOT / "scripts" / "validate_pack.py"
NEW_PROJECT_SCRIPT = ROOT / "scripts" / "new_project.py"
MANIFEST_PATH = ROOT / "skill-manifest.json"


class TestAIBuilderStudioSmoke(unittest.TestCase):
    def test_validate_pack_passes(self) -> None:
        result = subprocess.run(
            [sys.executable, str(VALIDATE_SCRIPT)],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        self.assertEqual(result.returncode, 0, msg=f"stdout={result.stdout}\nstderr={result.stderr}")
        self.assertIn("VALIDATION PASSED", result.stdout)

    def test_manifest_schema_and_counts(self) -> None:
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        self.assertEqual(manifest.get("version"), "1.0.0")
        self.assertEqual(manifest.get("module_count"), 15)
        self.assertEqual(manifest.get("index_file"), "references/INDEX.md")
        modules = manifest.get("internal_modules")
        self.assertIsInstance(modules, list)
        self.assertEqual(len(modules), 15)
        self.assertNotIn("INDEX.md", modules)
        self.assertIn("ai-agent-architect.md", modules)
        self.assertIn("ai-security-guardrails.md", modules)
        templates = manifest.get("templates")
        self.assertEqual(
            templates,
            [
                "project-brief.yaml",
                "decision-log.md",
                "delivery-report.md",
                "eval-cases.jsonl",
                "provider-matrix.md",
            ],
        )

    def test_new_project_creates_expected_scaffold_and_templates(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            project_name = "demo-ai-app"
            result = subprocess.run(
                [sys.executable, str(NEW_PROJECT_SCRIPT), project_name, "--output", tmpdir],
                cwd=str(ROOT),
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=False,
            )
            self.assertEqual(result.returncode, 0, msg=f"stdout={result.stdout}\nstderr={result.stderr}")

            project_dir = Path(tmpdir) / project_name
            for sub in ("docs", "src", "tests", "artifacts"):
                self.assertTrue((project_dir / sub).is_dir(), f"Missing directory: {sub}")
            self.assertTrue((project_dir / "README.md").is_file())

            for doc_tpl in ("project-brief.yaml", "decision-log.md", "delivery-report.md", "provider-matrix.md"):
                self.assertTrue((project_dir / "docs" / doc_tpl).is_file(), f"Missing docs/{doc_tpl}")

            eval_file = project_dir / "tests" / "eval-cases.jsonl"
            self.assertTrue(eval_file.is_file())
            lines = [ln for ln in eval_file.read_text(encoding="utf-8").splitlines() if ln.strip()]
            self.assertGreater(len(lines), 0)
            for line in lines:
                parsed = json.loads(line)
                self.assertIsInstance(parsed, dict)

            # Duplicate creation must fail cleanly.
            dup = subprocess.run(
                [sys.executable, str(NEW_PROJECT_SCRIPT), project_name, "--output", tmpdir],
                cwd=str(ROOT),
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=False,
            )
            self.assertNotEqual(dup.returncode, 0)
            self.assertTrue((dup.stderr or dup.stdout).strip())

    def test_new_project_rejects_path_traversal_and_unsafe_names(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            for bad_name in ("../escape", "nested/dir", "bad:name", "CON", " "):
                result = subprocess.run(
                    [sys.executable, str(NEW_PROJECT_SCRIPT), bad_name, "--output", tmpdir],
                    cwd=str(ROOT),
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    check=False,
                )
                self.assertNotEqual(result.returncode, 0, f"Expected failure for {bad_name!r}")


if __name__ == "__main__":
    unittest.main()
