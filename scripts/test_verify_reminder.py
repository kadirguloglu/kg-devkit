#!/usr/bin/env python3
"""kg-devkit `hooks/verify_reminder.py` Stop kancasını sentetik transkriptlerle doğrular.

Kullanım: python3 scripts/test_verify_reminder.py
Yalnız standart kütüphane; geçici dizinlerde çalışır, gerçek depoya veya kullanıcı ayarlarına dokunmaz.
"""

import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOOK = ROOT / "plugins" / "kg-devkit" / "hooks" / "verify_reminder.py"
HOOKS_JSON = ROOT / "plugins" / "kg-devkit" / "hooks" / "hooks.json"


def tool_use(name, tool_input, uid, sidechain=False):
    return {"type": "assistant", "isSidechain": sidechain,
            "message": {"content": [{"type": "tool_use", "id": uid, "name": name, "input": tool_input}]}}


def user_text(text):
    return {"type": "user", "isSidechain": False, "message": {"content": text}}


class VerifyReminderTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.repo = base / "repo"
        (self.repo / ".git").mkdir(parents=True)
        self.state = base / "state"
        self.transcript = base / "t.jsonl"
        self.entries = []
        self.n = 0

    def tearDown(self):
        self.tmp.cleanup()

    def edit(self, rel, tool="Edit", sidechain=False, absolute=None):
        self.n += 1
        path = absolute or str(self.repo / rel)
        key = "notebook_path" if tool == "NotebookEdit" else "file_path"
        self.entries.append(tool_use(tool, {key: path}, f"toolu_{self.n}", sidechain))

    def stop(self, extra=None, env=None, cwd=None):
        self.transcript.write_text("\n".join(json.dumps(e) for e in self.entries) + "\n")
        payload = {"session_id": "s1", "transcript_path": str(self.transcript), "cwd": str(cwd or self.repo)}
        payload.update(extra or {})
        environ = {k: v for k, v in os.environ.items() if k not in ("CLAUDE_PROJECT_DIR", "KG_VERIFY_REMINDER")}
        environ.update(env or {})
        res = subprocess.run(["python3", str(HOOK), str(self.state)], input=json.dumps(payload),
                             capture_output=True, text=True, env=environ, timeout=10)
        self.assertEqual(res.returncode, 0, res.stderr)
        out = res.stdout.strip()
        if not out:
            return ""
        data = json.loads(out)
        self.assertEqual(data["decision"], "block")
        return data["reason"]

    def test_no_edits_is_silent(self):
        self.entries.append(tool_use("Bash", {"command": "ls"}, "toolu_x"))
        self.assertEqual(self.stop(), "")

    def test_edit_reminds_once(self):
        self.edit("src/a.py")
        self.edit("src/b.py", tool="Write")
        reason = self.stop()
        self.assertIn("verify-change", reason)
        self.assertIn("`src/a.py`", reason)
        self.assertIn("`src/b.py`", reason)
        self.assertEqual(self.stop(), "")

    def test_new_edit_after_reminder_reminds_again(self):
        self.edit("a.py")
        self.assertNotEqual(self.stop(), "")
        self.edit("b.py")
        self.assertIn("`b.py`", self.stop())

    def test_skill_call_clears(self):
        self.edit("a.py")
        self.entries.append(tool_use("Skill", {"skill": "kg-devkit:verify-change"}, "toolu_s"))
        self.assertEqual(self.stop(), "")

    def test_slash_command_clears(self):
        self.edit("a.py")
        self.entries.append(user_text("<command-message>kg-devkit:verify-change</command-message>\n"
                                      "<command-name>/kg-devkit:verify-change</command-name>"))
        self.assertEqual(self.stop(), "")

    def test_edit_after_verify_reminds_only_new_files(self):
        self.edit("a.py")
        self.entries.append(tool_use("Skill", {"skill": "verify-change"}, "toolu_s"))
        self.edit("c.py", tool="NotebookEdit")
        reason = self.stop()
        self.assertIn("`c.py`", reason)
        self.assertNotIn("`a.py`", reason)

    def test_outside_project_and_sidechain_ignored(self):
        self.edit(None, absolute=str(Path(self.tmp.name) / "elsewhere" / "memory.md"))
        self.edit("../repo-sibling/x.py")
        self.edit("sub.py", sidechain=True)
        self.assertEqual(self.stop(), "")

    def test_project_dir_env_wins_over_cwd(self):
        self.edit("a.py")
        sub = self.repo / "sub"
        sub.mkdir()
        self.assertNotEqual(self.stop(cwd=sub, env={"CLAUDE_PROJECT_DIR": str(self.repo)}), "")

    def test_stop_hook_active_and_off_switch(self):
        self.edit("a.py")
        self.assertEqual(self.stop({"stop_hook_active": True}), "")
        self.assertEqual(self.stop(env={"KG_VERIFY_REMINDER": "off"}), "")
        self.assertNotEqual(self.stop(), "")

    def test_not_a_git_repo_is_silent(self):
        (self.repo / ".git").rmdir()
        self.edit("a.py")
        self.assertEqual(self.stop(), "")

    def test_many_files_are_truncated(self):
        for i in range(8):
            self.edit(f"f{i}.py")
        self.assertIn("and 3 more", self.stop())

    def test_bad_input_fails_open(self):
        for raw in ("", "not json", "[]", json.dumps({"transcript_path": "/nonexistent"})):
            res = subprocess.run(["python3", str(HOOK), str(self.state)], input=raw,
                                 capture_output=True, text=True, timeout=10)
            self.assertEqual((res.returncode, res.stdout), (0, ""))

    def test_registered_as_stop_hook(self):
        hooks = json.loads(HOOKS_JSON.read_text())["hooks"]["Stop"]
        commands = [h["command"] for group in hooks for h in group["hooks"]]
        self.assertTrue(any("verify_reminder.py" in c and "${CLAUDE_PLUGIN_DATA}" in c for c in commands))


if __name__ == "__main__":
    unittest.main()
