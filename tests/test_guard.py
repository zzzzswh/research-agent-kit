"""tests/test_guard.py — 钩子的拦截规则

  python -m unittest tests.test_guard -v
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "plugin" / "hooks"))
import guard as G  # noqa: E402


class TestGuard(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())

    def test_blocks(self):
        for cmd in ("git push", "git push origin main", "cd x && git push", "git reset --hard HEAD~1",
                    "git add -A", "git add .", "git add --all && git commit -m x",
                    "rm -rf runs/S8", "rm -r real/R_formal_v1", "rm -rf ./data/x", "ls; rm -rf runs"):
            self.assertIsNotNone(G.check(cmd, self.root), cmd)

    def test_allows(self):
        for cmd in ("git add tokgen/picking.py docs/ROADMAP.md", "git commit -m 'x'", "git status",
                    "rm -rf /tmp/foo", "rm runs/x.log", "mv runs/S8/noisy runs/S8/_old_noisy",
                    "CUDA_VISIBLE_DEVICES=3 python train.py", "echo git pushy"):
            self.assertIsNone(G.check(cmd, self.root), cmd)

    def test_gpus_and_off(self):
        (self.root / ".rak").mkdir()
        (self.root / ".rak" / "gpus").write_text("0,1\n")
        self.assertIsNone(G.check("CUDA_VISIBLE_DEVICES=1 python t.py", self.root))
        self.assertIsNotNone(G.check("CUDA_VISIBLE_DEVICES=0,3 python t.py", self.root))
        (self.root / ".rak" / "protect").write_text("ckpt\n")
        self.assertIsNotNone(G.check("rm -rf ckpt/a", self.root))
        self.assertIsNone(G.check("rm -rf runs/a", self.root))                      # 自定义清单替换了默认
        (self.root / ".rak" / "off").touch()
        self.assertIsNone(G.check("git push", self.root))

    def test_main_exit_codes(self):
        run = lambda payload: subprocess.run([sys.executable, str(ROOT / "plugin/hooks/guard.py")],
                                             input=json.dumps(payload), capture_output=True, text=True)
        r = run({"tool_name": "Bash", "tool_input": {"command": "git push"}, "cwd": str(self.root)})
        self.assertEqual(r.returncode, 2)
        self.assertIn("已拦截", r.stderr)
        self.assertEqual(run({"tool_name": "Bash", "tool_input": {"command": "ls"}, "cwd": str(self.root)}).returncode, 0)
        self.assertEqual(run({"tool_name": "Edit", "tool_input": {}}).returncode, 0)


if __name__ == "__main__":
    unittest.main()
