import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parent.parent


def load(name, relative):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class PublishLoopStateTests(unittest.TestCase):
    def test_started_prebuild_is_no_longer_exempt_from_missing_review(self):
        with tempfile.TemporaryDirectory() as directory:
            scan = Path(directory) / "drafts"
            scan.mkdir()
            (scan / "_PREBUILD_0101.json").write_text(
                json.dumps({"keys": ["event_1"]}), encoding="utf-8"
            )
            (scan / "event_1_title.txt").write_text("活动标题", encoding="utf-8")
            checker = load(
                "check_missing_state_test",
                "publish-loop-guard/helpers/check_missing.py",
            )
            with patch.object(checker, "LOG_PATH", str(scan / "publish_log.json")), \
                 patch.object(checker, "POOL_PATH", str(scan / "pending_pool.json")), \
                 patch.object(checker, "INFLIGHT", str(scan / "inflight.json")), \
                 patch.object(checker, "ABANDONED", str(scan / "abandoned.json")):
                rc, before, error = checker.run(str(scan), None, ["event_1"], False, 0)
                self.assertIsNone(error)
                self.assertEqual(rc, 0)
                self.assertEqual(before["excluded"][0]["why"], "prebuild")

                (scan / "_START_0101.json").write_text("{}", encoding="utf-8")
                rc, after, error = checker.run(str(scan), None, ["event_1"], False, 0)
                self.assertIsNone(error)
                self.assertEqual(rc, 1)
                self.assertEqual(after["candidates"][0]["key"], "event_1")

    def test_checker_and_watchdog_use_same_workspace_inflight_path(self):
        with tempfile.TemporaryDirectory() as directory:
            inflight = Path(directory) / "workspace" / ".state" / "publish" / "inflight.json"
            inflight.parent.mkdir(parents=True)
            inflight.write_text('{"keys":["event_1"]}', encoding="utf-8")
            with patch.dict(os.environ, {"XHS_INFLIGHT": str(inflight)}):
                checker = load(
                    "check_missing_inflight_test",
                    "publish-loop-guard/helpers/check_missing.py",
                )
                watchdog = load(
                    "watch_missing_inflight_test",
                    "publish-loop-guard/helpers/watch_missing.py",
                )
            self.assertEqual(checker.INFLIGHT, str(inflight))
            self.assertEqual(watchdog.INFLIGHT, str(inflight))
            self.assertEqual(watchdog._inflight_keys(), ["event_1"])


if __name__ == "__main__":
    unittest.main()
