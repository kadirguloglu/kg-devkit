#!/usr/bin/env python3
"""Bu repodaki kit-review-gate Stop kancasını geçici git depolarında doğrular.

Kullanım: python3 scripts/test_kit_review_gate.py
Yalnız standart kütüphane; gerçek depoyu veya kullanıcı ayarlarını değiştirmez.
"""

import json
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOOK = ROOT / ".claude" / "hooks" / "kit-review-gate.py"


def run(cwd, *args):
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True, check=True).stdout


class KitReviewGateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.remote = base / "remote.git"
        self.repo = base / "repo"
        run(base, "git", "init", "-q", "--bare", "-b", "main", str(self.remote))
        run(base, "git", "init", "-q", "-b", "main", str(self.repo))
        self.git("config", "user.name", "t")
        self.git("config", "user.email", "t@example.com")
        self.git("remote", "add", "origin", str(self.remote))
        self.write("docs/a.md", "ilk\n")
        self.commit("ilk")
        self.git("push", "-q", "-u", "origin", "main")

    def tearDown(self):
        self.tmp.cleanup()

    def git(self, *args):
        return run(self.repo, "git", *args)

    def write(self, rel, text):
        path = self.repo / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def commit(self, msg):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", msg)

    def stop(self, session):
        out = subprocess.run(
            ["python3", str(HOOK)], cwd=self.repo, input=json.dumps({"session_id": session}),
            capture_output=True, text=True, check=True,
        ).stdout.strip()
        return json.loads(out)["reason"] if out else ""

    def remote_commit(self, rel, text):
        """Başka bir klonda commit atıp push eder, sonra bu depoya çeker (pull/merge benzetimi)."""
        other = Path(self.tmp.name) / "other"
        if not other.exists():
            run(self.tmp.name, "git", "clone", "-q", str(self.remote), str(other))
            run(other, "git", "config", "user.name", "o")
            run(other, "git", "config", "user.email", "o@example.com")
        run(other, "git", "pull", "-q")
        (other / rel).parent.mkdir(parents=True, exist_ok=True)
        (other / rel).write_text(text)
        run(other, "git", "add", "-A")
        run(other, "git", "commit", "-q", "-m", "uzak")
        run(other, "git", "push", "-q")
        self.git("pull", "-q")

    def test_clean_first_stop_does_not_block(self):
        self.assertEqual(self.stop("s1"), "")

    def test_uncommitted_doc_change_blocks(self):
        self.stop("s1")
        self.write("docs/a.md", "değişti\n")
        self.assertIn("kit-doc-sync", self.stop("s1"))

    def test_pulled_commits_in_new_session_do_not_block(self):
        self.stop("s1")
        self.remote_commit("docs/a.md", "uzaktan\n")
        self.assertEqual(self.stop("s2"), "")

    def test_pulled_commits_plus_local_edit_still_block(self):
        self.stop("s1")
        self.remote_commit("docs/a.md", "uzaktan\n")
        self.write("docs/b.md", "yerel\n")
        self.assertIn("kit-doc-sync", self.stop("s2"))

    def test_commit_and_push_in_same_session_still_blocks(self):
        self.stop("s1")
        self.write("docs/a.md", "aynı oturum\n")
        self.commit("yerel")
        self.git("push", "-q")
        self.assertIn("kit-doc-sync", self.stop("s1"))

    def test_unpushed_commit_in_new_session_blocks(self):
        self.stop("s1")
        self.write("docs/a.md", "push edilmedi\n")
        self.commit("yerel")
        self.assertIn("kit-doc-sync", self.stop("s2"))

    def test_second_stop_after_block_does_not_repeat(self):
        self.stop("s1")
        self.write("docs/a.md", "değişti\n")
        self.stop("s1")
        self.assertEqual(self.stop("s1"), "")

    def test_version_only_manifest_change_does_not_block(self):
        manifest = "plugins/kg-devkit/.claude-plugin/plugin.json"
        self.write(manifest, '{\n  "name": "kg-devkit",\n  "version": "1.0.0"\n}\n')
        self.commit("manifest")
        self.stop("s1")
        self.write(manifest, '{\n  "name": "kg-devkit",\n  "version": "1.0.1"\n}\n')
        self.commit("chore(release): v1.0.1")
        self.assertEqual(self.stop("s1"), "")
        self.write(manifest, '{\n  "name": "kg-devkit-x",\n  "version": "1.0.1"\n}\n')
        self.assertIn("kit-prompt-sync", self.stop("s1"))

    def test_legacy_state_without_session_keeps_old_behavior(self):
        self.stop("s1")
        state = Path(self.git("rev-parse", "--absolute-git-dir").strip()) / "kit-review-gate" / "state.json"
        legacy = {k: v for k, v in json.loads(state.read_text()).items() if not k.startswith("_")}
        state.write_text(json.dumps(legacy))
        self.remote_commit("docs/a.md", "uzaktan\n")
        self.assertIn("kit-doc-sync", self.stop("s2"))


if __name__ == "__main__":
    unittest.main()
