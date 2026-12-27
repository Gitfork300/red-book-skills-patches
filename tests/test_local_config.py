import importlib.util
import json
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parent.parent


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


local_values = load("local_values_config_test", "runtime/scripts/local_values.py")
check_env = load("check_env_config_test", "tools/check_env.py")


def valid_config():
    return {
        "port_publish": 9333,
        "port_comment": 9222,
        "nickname": "sample account",
        "profile_dirs": {
            "default": "profiles/default",
            "publish": "profiles/publish",
            "comment": "profiles/comment",
        },
    }


class LocalConfigurationTests(unittest.TestCase):
    def run_validate(self, config):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "_skill_local.json"
            path.write_text(json.dumps(config), encoding="utf-8")
            with patch.dict(
                "os.environ",
                {"XHS_SKILL_LOCAL_CONFIG": str(path)},
                clear=True,
            ):
                return local_values.validate()

    def test_validates_all_required_local_values(self):
        result = self.run_validate(valid_config())
        self.assertEqual(result["port_publish"], 9333)
        self.assertEqual(result["port_comment"], 9222)
        self.assertEqual(set(result["profile_dirs"]), {"default", "publish", "comment"})

    def test_rejects_out_of_range_ports(self):
        config = valid_config()
        config["port_publish"] = 70000
        with self.assertRaisesRegex(RuntimeError, "port_publish"):
            self.run_validate(config)

    def test_rejects_missing_profile_path(self):
        config = valid_config()
        del config["profile_dirs"]["comment"]
        with self.assertRaisesRegex(RuntimeError, "profile_dirs"):
            self.run_validate(config)

    def test_missing_file_is_an_explicit_validation_error(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "missing.json"
            with patch.dict(
                "os.environ",
                {"XHS_SKILL_LOCAL_CONFIG": str(path)},
                clear=True,
            ):
                with self.assertRaisesRegex(RuntimeError, "缺少本地敏感值配置"):
                    local_values.validate()

    def test_check_env_reports_invalid_configuration_as_failure(self):
        stub = types.ModuleType("local_values")

        def fail_validation():
            raise RuntimeError("测试缺少配置")

        stub.validate = fail_validation
        with patch.dict(sys.modules, {"local_values": stub}):
            ok, message = check_env.check_ports()
        self.assertFalse(ok)
        self.assertIn("本机运行配置缺失或无效", message)
        self.assertIn("helpenvo.md", message)

    def test_check_env_passes_only_after_validator_succeeds(self):
        stub = types.ModuleType("local_values")
        stub.validate = lambda: valid_config()
        with patch.dict(sys.modules, {"local_values": stub}):
            ok, message = check_env.check_ports()
        self.assertTrue(ok)
        self.assertIn("Profile 均已配置", message)


if __name__ == "__main__":
    unittest.main()
