"""tests/test_pipeline.py — tools/pipeline.py 的验收测试（由"大脑"写，执行者不得修改）

  python -m unittest tests.test_pipeline -v
"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import pipeline as P  # noqa: E402

EXAMPLE = """
nodes:
  - id: D
    name: 数据
    status: doing
    children:
      - id: D1
        name: 正演
        status: done
      - id: D2
        name: 加噪
        status: doing
        after: [D1]
  - id: T
    name: 训练
    status: todo
    after: [D]
  - id: E
    name: 评测
    status: todo
    after: [T]
  - id: P
    name: 论文
    status: todo
    after: [E]
"""


def write(text: str) -> Path:
    d = Path(tempfile.mkdtemp())
    fp = d / "pipeline.yaml"
    fp.write_text(text, encoding="utf-8")
    return fp


try:
    import yaml  # noqa: F401
    HAS_YAML = True
except ImportError:
    HAS_YAML = False


@unittest.skipUnless(HAS_YAML, "需要 PyYAML：pip install pyyaml")
class TestPipeline(unittest.TestCase):
    def setUp(self):
        self.p = P.load(write(EXAMPLE))

    def test_flatten_order_and_parent(self):
        flat = P.flatten(self.p)
        self.assertEqual([n["id"] for n in flat], ["D", "D1", "D2", "T", "E", "P"])     # 深度优先
        par = {n["id"]: n["parent"] for n in flat}
        self.assertEqual(par, {"D": None, "D1": "D", "D2": "D", "T": None, "E": None, "P": None})

    def test_validate_ok(self):
        self.assertEqual(P.validate(self.p), [])

    def test_validate_errors(self):
        bad = P.load(write("""
nodes:
  - id: A
    name: a
    status: done
  - id: A
    name: dup
    status: finished
    after: [Z]
"""))
        errs = P.validate(bad)
        self.assertTrue(any("重复" in e and "A" in e for e in errs), errs)
        self.assertTrue(any("status" in e and "finished" in e for e in errs), errs)
        self.assertTrue(any("Z" in e for e in errs), errs)

    def test_validate_cycle(self):
        cyc = P.load(write("""
nodes:
  - {id: A, name: a, status: todo, after: [C]}
  - {id: B, name: b, status: todo, after: [A]}
  - {id: C, name: c, status: todo, after: [B]}
"""))
        self.assertTrue(any("环" in e for e in P.validate(cyc)))

    def test_downstream(self):
        self.assertEqual(P.downstream(self.p, "T"), ["E", "P"])
        self.assertEqual(P.downstream(self.p, "P"), [])
        # 子节点变了：父节点受影响，父节点的下游也受影响
        self.assertEqual(P.downstream(self.p, "D1"), ["D", "D2", "E", "P", "T"])
        with self.assertRaises(KeyError):
            P.downstream(self.p, "X")

    def test_to_mermaid(self):
        m = P.to_mermaid(self.p)
        self.assertTrue(m.startswith("flowchart LR"))
        self.assertIn('subgraph D["数据"]', m)
        self.assertIn('D1["正演"]', m)
        self.assertIn("D1 --> D2", m)
        self.assertIn("D --> T", m)
        self.assertIn("T --> E", m)
        self.assertEqual(m.count("subgraph"), 1)
        self.assertEqual(m.count("end"), 1)
        for st in ("done", "doing", "todo"):                                  # 每种状态一个样式类
            self.assertIn(f"classDef {st}", m)
        self.assertIn("class D1 done", m)

    def test_cli(self):
        fp = write(EXAMPLE)
        run = lambda *a: subprocess.run([sys.executable, str(ROOT / "tools" / "pipeline.py"), *a],
                                        capture_output=True, text=True)
        r = run("validate", str(fp))
        self.assertEqual(r.returncode, 0, r.stderr)
        r = run("impact", str(fp), "T")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.split(), ["E", "P"])
        r = run("render", str(fp))
        self.assertIn("flowchart LR", r.stdout)
        bad = write("nodes:\n  - {id: A, name: a, status: oops}\n")
        self.assertEqual(run("validate", str(bad)).returncode, 1)


class TestJson(unittest.TestCase):
    def test_json_without_yaml(self):
        import json as J
        d = Path(tempfile.mkdtemp()) / "p.json"
        d.write_text(J.dumps({"nodes": [{"id": "A", "name": "a", "status": "done"},
                                        {"id": "B", "name": "b", "status": "todo", "after": ["A"]}]}))
        p = P.load(d)
        self.assertEqual(P.validate(p), [])
        self.assertEqual(P.downstream(p, "A"), ["B"])


if __name__ == "__main__":
    unittest.main()
