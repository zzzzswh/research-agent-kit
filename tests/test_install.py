"""tests/test_install.py — install.sh 在空项目和已有项目上的行为

  python -m unittest tests.test_install -v
"""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(proj, *args):
    return subprocess.run(["bash", str(ROOT / "install.sh"), str(proj), *args], capture_output=True, text=True)


class TestInstall(unittest.TestCase):
    def test_fresh_project_all(self):
        with tempfile.TemporaryDirectory() as d:
            r = run(d, "--claude", "--antigravity", "--init")
            self.assertEqual(r.returncode, 0, r.stderr)
            p = Path(d)
            for f in (".claude/skills/research-loop/SKILL.md", ".claude/commands/diagnose.md", ".claude/hooks/guard.py",
                      ".agents/skills/impact-report/SKILL.md", ".agents/workflows/status.md", "AGENTS.md", "CLAUDE.md",
                      "docs/ROADMAP.md", "docs/PIPELINE.md", "docs/SCIENCE.md", "paper/PAPER.md", "tools/pipeline.py"):
                self.assertTrue((p / f).exists(), f)
            self.assertTrue((p / ".agent").is_symlink())
            hooks = json.loads((p / ".claude/settings.json").read_text())
            cmd = hooks["hooks"]["PreToolUse"][0]["hooks"][0]["command"]
            self.assertIn("CLAUDE_PROJECT_DIR", cmd)
            self.assertNotIn("CLAUDE_PLUGIN_ROOT", cmd)

    def test_existing_files_not_overwritten(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            (p / "AGENTS.md").write_text("mine")
            (p / ".claude").mkdir()
            (p / ".claude/settings.json").write_text("{}")
            r = run(d, "--init", "--claude")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual((p / "AGENTS.md").read_text(), "mine")
            self.assertEqual((p / ".claude/settings.json").read_text(), "{}")
            self.assertIn("已存在", r.stdout)

    def test_needs_target(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertNotEqual(run(d).returncode, 0)


if __name__ == "__main__":
    unittest.main()
