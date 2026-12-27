import importlib.util
import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parent.parent
SPEC = importlib.util.spec_from_file_location(
    "install_context_test", ROOT / "tools" / "install_context.py"
)
install_context = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(install_context)
RUNTIME_SPEC = importlib.util.spec_from_file_location(
    "init_runtime_install_context_test", ROOT / "tools" / "init_runtime.py"
)
init_runtime = importlib.util.module_from_spec(RUNTIME_SPEC)
RUNTIME_SPEC.loader.exec_module(init_runtime)


class SkillInstallContextTests(unittest.TestCase):
    def test_detects_supported_workbuddy_install_location(self):
        with tempfile.TemporaryDirectory() as temp:
            skill_root = Path(temp) / "WorkBuddy" / "skills" / "red-book-skills-patch"
            context = install_context.inspect_skill_root(skill_root)
            self.assertEqual(context["host"], "workbuddy")
            self.assertTrue(context["supported"])
            self.assertEqual(
                Path(context["skills_root"]),
                Path(temp) / "WorkBuddy" / "skills",
            )

    def test_blocks_doubao_install_location_with_repair_guidance(self):
        with tempfile.TemporaryDirectory() as temp:
            skill_root = Path(temp) / "Doubao" / "skills" / "red-book-skills-patch"
            context = install_context.inspect_skill_root(skill_root)
            self.assertEqual(context["host"], "Doubao")
            self.assertFalse(context["supported"])
            self.assertIn("修复提示词", install_context.repair_guidance(context))
            with self.assertRaisesRegex(RuntimeError, "修复提示词"):
                install_context.require_supported_host(skill_root)

    def test_detects_known_host_name_without_skills_component(self):
        with tempfile.TemporaryDirectory() as temp:
            skill_root = Path(temp) / "Doubao" / "extensions" / "red-book-skills-patch"
            context = install_context.inspect_skill_root(skill_root)
            self.assertEqual(context["host"], "Doubao")
            self.assertFalse(context["supported"])

    def test_unknown_source_checkout_keeps_legacy_path_with_warning(self):
        with tempfile.TemporaryDirectory() as temp:
            skill_root = Path(temp) / "red-book-skills-patches"
            context = install_context.inspect_skill_root(skill_root)
            self.assertEqual(context["host"], "unknown")
            self.assertTrue(context["supported"])
            self.assertIsNotNone(context["warning"])

    def test_init_runtime_stops_before_creating_files_for_doubao(self):
        with tempfile.TemporaryDirectory() as temp:
            skill_root = Path(temp) / "Doubao" / "skills" / "red-book-skills-patch"
            with patch.object(init_runtime, "ROOT", skill_root), \
                 contextlib.redirect_stderr(io.StringIO()):
                result = init_runtime.main()
            self.assertEqual(result, 2)
            self.assertFalse(skill_root.exists())


if __name__ == "__main__":
    unittest.main()
