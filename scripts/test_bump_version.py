#!/usr/bin/env python3
"""scripts/bump-version.py betiğini geçici bir repo kopyasında doğrular.

Kullanım: python3 scripts/test_bump_version.py
Yalnız standart kütüphane; gerçek depodaki plugin.json ve CHANGELOG.md dosyalarına dokunmaz.
"""

import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/o/r"


class BumpVersionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "scripts").mkdir()
        shutil.copy(ROOT / "scripts" / "bump-version.py", self.root / "scripts")
        for name in ("a", "b"):
            path = self.root / "plugins" / name / ".claude-plugin" / "plugin.json"
            path.parent.mkdir(parents=True)
            path.write_text(json.dumps({"name": name, "version": "1.2.3", "repository": REPO}))

    def tearDown(self):
        self.tmp.cleanup()

    def bump(self, *args):
        return subprocess.run(["python3", str(self.root / "scripts" / "bump-version.py"), *args],
                              capture_output=True, text=True)

    def changelog(self, text=None):
        path = self.root / "CHANGELOG.md"
        if text is not None:
            path.write_text(text)
        return path.read_text()

    def versions(self):
        return {json.loads(p.read_text())["version"] for p in self.root.glob("plugins/*/.claude-plugin/plugin.json")}

    def test_levels_bump_every_plugin_together(self):
        self.assertEqual(self.bump("--from-message", "fix: x").stdout.strip(), "1.2.4")
        self.assertEqual(self.bump("--from-message", "[minor] feat").stdout.strip(), "1.3.0")
        self.assertEqual(self.bump("--from-message", "[minor] a\n[major] b").stdout.strip(), "2.0.0")
        self.assertEqual(self.versions(), {"2.0.0"})

    def test_mismatched_versions_stop(self):
        path = self.root / "plugins" / "b" / ".claude-plugin" / "plugin.json"
        path.write_text(json.dumps({"name": "b", "version": "9.9.9"}))
        p = self.bump("patch")
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("farklı", p.stderr)

    def test_unreleased_heading_becomes_version_with_pr_link(self):
        self.changelog("# Günlük\n\n## Yayınlanmadı (öneri: major)\n- x\n\n## Yayınlanmadı eski\n- y\n")
        self.bump("--from-message", "Merge pull request #42 from o/feat\n\n[major] böl")
        text = self.changelog()
        self.assertRegex(text, r"## 2\.0\.0 – \d{4}-\d{2}-\d{2} \(\[#42\]\(https://github\.com/o/r/pull/42\)\)\n- x")
        self.assertIn("## Yayınlanmadı eski", text)  # yalnız ilk başlık çevrilir

    def test_squash_message_pr_number(self):
        self.changelog("## Yayınlanmadı\n- x\n")
        self.bump("--from-message", "[minor] fix(seo): x (#7)")
        self.assertIn("([#7](https://github.com/o/r/pull/7))", self.changelog())

    def test_no_unreleased_section_leaves_changelog(self):
        before = "# Günlük\n\nSürümler `## Yayınlanmadı` başlığından çevrilir.\n\n## 1.2.3 – 2026-01-01\n- x\n"
        self.changelog(before)
        self.bump("patch")
        self.assertEqual(self.changelog(), before)

    def test_without_pr_number_heading_has_no_link(self):
        self.changelog("## Yayınlanmadı\n")
        self.bump("patch")
        self.assertTrue(re.fullmatch(r"## 1\.2\.4 – \d{4}-\d{2}-\d{2}\n", self.changelog()))


if __name__ == "__main__":
    unittest.main()
