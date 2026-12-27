import importlib.util
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parent.parent


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


installer = load("workspace_examples_installer_test", ROOT / "tools" / "install_workspace_examples.py")
compatibility = load("ensure_compatible_examples_test", ROOT / "tools" / "ensure_compatible.py")


class WorkspaceExampleInstallTests(unittest.TestCase):
    def test_installs_missing_examples_without_overwriting_local_edits(self):
        with tempfile.TemporaryDirectory() as temp:
            workspace = Path(temp) / "workspace"
            installed, preserved, destination = installer.install_examples(workspace)
            sources = [path for path in installer.SOURCE.rglob("*") if path.is_file()]
            self.assertEqual(installed, len(sources))
            self.assertEqual(preserved, 0)
            self.assertTrue((destination / "first-use-checklist.md").is_file())

            local_example = destination / "simple-draft.md"
            local_example.write_text("local edit", encoding="utf-8")
            installed, preserved, _ = installer.install_examples(workspace)
            self.assertEqual(installed, 0)
            self.assertEqual(preserved, len(sources))
            self.assertEqual(local_example.read_text(encoding="utf-8"), "local edit")

    def test_compatibility_cache_hit_still_runs_example_installer(self):
        completed = subprocess.CompletedProcess([], 0, "installed\n", "")
        with patch.object(compatibility, "check_upstream_root", return_value=None), \
             patch.object(compatibility, "resolve_main", return_value=Path("runtime")), \
             patch.object(compatibility, "install_workspace_examples", return_value=completed) as install, \
             patch.object(compatibility, "_fingerprint", return_value="fingerprint"), \
             patch.object(compatibility, "_load_cache", return_value=True), \
             patch("sys.argv", ["ensure_compatible.py"]), \
             patch("sys.stdout", new_callable=io.StringIO):
            result = compatibility.main()
        self.assertEqual(result, 0)
        install.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
