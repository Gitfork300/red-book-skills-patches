"""New workspace bootstrap must not overwrite existing memory."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class InitWorkspaceTests(unittest.TestCase):
    def test_new_workspace_and_existing_memory_protection(self):
        with tempfile.TemporaryDirectory() as temp:
            workspace = Path(temp) / "workspace"
            command = [sys.executable, str(ROOT / "tools" / "init_workspace.py"),
                       "--workspace", str(workspace)]
            result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(result.returncode, 0, result.stderr)
            memory = workspace / ".workbuddy" / "memory"
            main = (memory / "MEMORY.md").read_text(encoding="utf-8")
            self.assertIn("topics/03-publish-rhythm.md", main)
            self.assertTrue((workspace / "xhs_publish").is_dir())
            # 2026-11-07：曾硬编码 15，新增 topics/03a-rhythm-details.md 后误报。
            # 改为「与模板逐文件一致」+ 「每个文件在主入口都有引用」，
            # 这样以后按 DOC_LAYOUT.md 拆分文档不再需要改测试，且可追溯性仍被断言。
            expected = sorted(
                p.name for p in (ROOT / "topics").glob("*.md") if p.name != "QUICKREF.md"
            )
            copied = sorted(p.name for p in (memory / "topics").glob("*.md"))
            self.assertEqual(copied, expected)
            for name in expected:
                self.assertIn("topics/%s" % name, main)
            self.assertTrue((memory / "topics" / "14-group-rules.md").is_file())
            self.assertIn("topics/14-group-rules.md", main)
            env = os.environ.copy()
            env["XHS_WORKSPACE"] = str(workspace)
            state_init = subprocess.run(
                [sys.executable, str(ROOT / "tools" / "runtime_paths.py"),
                 "--no-migrate", "--json"],
                capture_output=True, text=True, encoding="utf-8", env=env,
            )
            self.assertEqual(state_init.returncode, 0, state_init.stdout + state_init.stderr)
            state = json.loads(state_init.stdout)
            self.assertEqual(Path(state["workspace"]), workspace)
            self.assertEqual(Path(state["state_root"]), workspace / ".state")
            for name in ("publish", "covers", "cache", "pycache", "tmp"):
                self.assertTrue((workspace / ".state" / name).is_dir())
            checked = subprocess.run(
                [sys.executable, str(ROOT / "tools" / "check_doc_layers.py")],
                capture_output=True, text=True, encoding="utf-8", env=env,
            )
            self.assertEqual(checked.returncode, 0, checked.stdout + checked.stderr)
            result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(result.returncode, 2)
            self.assertEqual((memory / "MEMORY.md").read_text(encoding="utf-8"), main)


if __name__ == "__main__":
    unittest.main()
