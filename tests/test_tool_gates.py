import importlib.util
import io
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parent.parent


def load(name, relative):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


release = load("release_test", "tools/check_public_release.py")
doctor = load("doctor_test", "tools/doctor.py")
setup = load("setup_test", "tools/setup_runtime.py")


class ToolGateTests(unittest.TestCase):
    def test_setup_fails_if_sitecustomize_cannot_be_written(self):
        with patch.object(setup, "VENV_DIR", Path("nonexistent-setup-test-venv")), \
             patch.object(setup.venv, "EnvBuilder"):
            with patch.object(setup.subprocess, "run") as run:
                run.return_value.returncode = 0
                with patch.object(setup, "write_sitecustomize", side_effect=OSError("denied")):
                    with patch("sys.stderr", new_callable=io.StringIO) as stderr:
                        self.assertEqual(setup.main(), 2)
                        self.assertIn("denied", stderr.getvalue())

    def test_setup_preserves_existing_environment(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(setup, "VENV_DIR", Path(directory)), \
                 patch.object(setup.venv, "EnvBuilder") as builder, \
                 patch.object(setup.subprocess, "run") as run, \
                 patch.object(setup, "write_sitecustomize") as write, \
                 patch("sys.stderr", new_callable=io.StringIO) as stderr:
                self.assertEqual(setup.main(), 2)
                self.assertIn("不会修改", stderr.getvalue())
                builder.assert_not_called()
                run.assert_not_called()
                write.assert_not_called()

    def test_release_gate_fails_when_git_is_unavailable(self):
        with patch.object(release, "git", return_value=None):
            with self.assertRaisesRegex(RuntimeError, "无法检查 Git"):
                release.check_paths()

    def test_release_gate_allows_non_git_only_when_explicit(self):
        # 2026-11-07：本机是手工复制的目录（无 .git），doctor 需要放行；
        # 但默认形态（Git 侧公开发布）必须继续严格阻断。
        with patch.object(release, "git", return_value=None):
            with patch("sys.stdout", new_callable=io.StringIO) as stdout:
                self.assertEqual(release.check_paths(allow_non_git=True), [])
                self.assertIn("非 Git 部署", stdout.getvalue())
            with self.assertRaisesRegex(RuntimeError, "无法检查 Git"):
                release.check_paths()

    def test_release_main_is_strict_by_default(self):
        with patch.object(release, "git", return_value=None), \
             patch.object(release, "check_files", return_value=([], 0)), \
             patch("sys.stderr", new_callable=io.StringIO):
            with patch("sys.argv", ["check_public_release.py", "--quiet"]):
                self.assertEqual(release.main(), 2)
            with patch("sys.argv", ["check_public_release.py", "--quiet", "--allow-non-git"]), \
                 patch("sys.stdout", new_callable=io.StringIO):
                self.assertEqual(release.main(), 0)

    def test_doctor_passes_allow_non_git_to_release_gate(self):
        seen = []

        def fake_step(args, **kwargs):
            seen.append([str(a) for a in args])
            return 0, "ok"

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "HANDOVER.md").write_text("全量替换包 本地定制清单 升级记录表", encoding="utf-8")
            with patch.object(doctor, "ROOT", root), \
                 patch.object(doctor, "run_step", side_effect=fake_step), \
                 patch("sys.argv", ["doctor", "--quick"]), \
                 patch("sys.stdout", new_callable=io.StringIO):
                doctor.main()
        release_calls = [call for call in seen
                         if any("check_public_release.py" in arg for arg in call)]
        self.assertTrue(release_calls, "doctor 未调用发布安全门禁")
        self.assertIn("--allow-non-git", release_calls[0])

    def test_release_gate_detects_machine_specific_paths(self):
        windows_path = "C:" + "\\Users\\" + "LegacyUser\\Python\\python.exe"
        posix_path = "/c/" + "Users/" + "LegacyUser/Python/python.exe"
        examples = (
            f"Local interpreter: `{windows_path}`",
            f"Local interpreter: `{posix_path}`",
        )
        for example in examples:
            with self.subTest(path=example), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                (root / "INSTALL.md").write_text(example + "\n", encoding="utf-8")
                with patch.object(release, "ROOT", root), \
                     patch.object(release, "git", return_value=None), \
                     patch("sys.argv", ["check_public_release.py", "--allow-non-git"]), \
                     patch("sys.stdout", new_callable=io.StringIO):
                    self.assertEqual(release.main(), 1)

    def test_failed_cleanup_blocks_doctor(self):
        def fake_step(args, **kwargs):
            if args[-1] == "clean":
                return 1, "cleanup failed"
            return 0, "ok"

        with tempfile.TemporaryDirectory() as directory:
            handover = Path(directory) / "HANDOVER.md"
            handover.write_text("全量替换包 本地定制清单 升级记录表", encoding="utf-8")
            with patch.object(doctor, "ROOT", Path(directory)):
                with patch.object(doctor, "run_step", side_effect=fake_step):
                    with patch("sys.argv", ["doctor", "--quick"]), patch("sys.stdout", new_callable=io.StringIO):
                        self.assertEqual(doctor.main(), doctor.EXIT_FAIL)

    def test_environment_warning_is_reported_by_doctor(self):
        def fake_step(args, **kwargs):
            if str(args[-1]).endswith("check_env.py"):
                return 1, "missing environment"
            return 0, "ok"

        with tempfile.TemporaryDirectory() as directory:
            handover = Path(directory) / "HANDOVER.md"
            handover.write_text("全量替换包 本地定制清单 升级记录表", encoding="utf-8")
            with patch.object(doctor, "ROOT", Path(directory)):
                with patch.object(doctor, "run_step", side_effect=fake_step):
                    with patch("sys.argv", ["doctor", "--quick"]), patch("sys.stdout", new_callable=io.StringIO):
                        self.assertEqual(doctor.main(), doctor.EXIT_WARN)


if __name__ == "__main__":
    unittest.main()
