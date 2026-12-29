"""Offline installation checks in a temporary user directory."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
GROUPS = json.loads((ROOT / "skills.json").read_text(encoding="utf-8"))


class Installation(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve()
        self.dest = self.home / ".codex/skills"

    def cli(self, *options, expected=0):
        env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home),
                   CODEX_HOME=str(self.dest.parent), PYTHONDONTWRITEBYTECODE="1")
        proc = subprocess.run([sys.executable, "-I", "-B", str(ROOT / "install.py"), *options],
                              cwd=self.home, env=env, capture_output=True, text=True)
        self.assertEqual(proc.returncode, expected, proc.stdout + proc.stderr)
        return proc.stdout

    def test_preview_install_verify_and_repeat(self):
        self.assertIn("would-install=30", self.cli())
        self.assertFalse(self.dest.exists())
        self.assertIn("installed=30", self.cli("--apply"))
        self.assertIn("verified=30", self.cli("--verify"))
        self.assertIn("skip-existing=30", self.cli("--apply"))
        self.assertEqual(len(list(self.dest.rglob("SKILL.md"))), 30)
        for mode, names in GROUPS.items():
            for name in names:
                metadata = (self.dest / name / "agents/openai.yaml").read_text(encoding="utf-8")
                self.assertIn("allow_implicit_invocation: " + str(mode == "automatic").lower(), metadata)
        self.assertEqual(len(list((self.dest / "vlmkit/workflows").glob("*/GUIDE.md"))), 13)
        if os.name != "nt":
            self.assertTrue(os.access(self.dest / "frontend/scripts/audit-triage.sh", os.X_OK))

    def test_existing_user_and_agent_skills_are_not_replaced(self):
        for name, path in (("pair", self.dest / "pair"), ("how", self.home / ".agents/skills/local-how")):
            path.mkdir(parents=True)
            (path / "SKILL.md").write_text(f"---\nname: {name}\n---\ncustom", encoding="utf-8")
        output = self.cli("--apply", "--only", "pair", "how", "formal")
        self.assertIn("skip-existing=2", output)
        self.assertFalse((self.dest / "how").exists())
        self.assertTrue((self.dest / "formal/SKILL.md").exists())
        self.assertTrue((self.dest / "pair/SKILL.md").read_text().endswith("custom"))
        self.assertIn("missing-or-different=1", self.cli("--only", "pair", "--verify", expected=1))

    def test_explicit_destination(self):
        other = self.home / "separate"
        self.assertIn("installed=1", self.cli("--dest", str(other), "--only", "e2e", "--apply"))
        self.assertTrue((other / "e2e/SKILL.md").is_file())
        self.assertFalse(self.dest.exists())

    def test_unknown_selection_rejected_before_writes(self):
        self.cli("--apply", "--only", "e2e", "../other", expected=2)
        self.assertFalse(self.dest.exists())


if __name__ == "__main__":
    unittest.main()
