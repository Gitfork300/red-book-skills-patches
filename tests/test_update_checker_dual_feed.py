"""DEV-01 双 feed 回归：两个 mock remote 分别产出更新，check 按源区分 rc/提示/state。

设计要点：
  - CORE_REPO 的探测函数沿用单源时代的 fetch_upstream_version / fetch_latest；
  - SELF_REPO 用 fetch_self_version / fetch_self_head 两个独立 mock remote；
  - 全程 patch 掉 _save_state 与 _load_state，绝不写真实 state 文件、不联网。
"""
import argparse
import contextlib
import io
import os
import sys
import unittest
from unittest.mock import patch

HELPER_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "update-checker", "helpers")
)
if HELPER_DIR not in sys.path:
    sys.path.insert(0, HELPER_DIR)

import update_check as u

CORE_NEW = "c0re-new-sha-1111"
CORE_OLD = "c0re-old-sha-1111"
SELF_NEW = "5e1f-new-sha-2222"
SELF_OLD = "5e1f-old-sha-2222"
SELF_REMOTE_NEW_VERSION = "9.9.9"   # 故意不同于本地 root SKILL.md version


class DualFeedTests(unittest.TestCase):
    def _state(self):
        return {
            "interval_sec": 0,
            "last_check_epoch": 0,
            "last_known_version": "0.1.0",
            "last_known_sha": CORE_OLD,
            "pending_sha": None,
            "sources": {"self": {
                "last_known_version": u._local_self_version(),
                "last_known_sha": SELF_OLD,
                "pending_sha": None,
            }},
        }

    def _check(self, namespace, *, self_ver=None, self_head=SELF_NEW,
               core_sha=CORE_NEW, core_ver="0.2.0"):
        state = self._state()
        if self_ver is None:
            self_ver = SELF_REMOTE_NEW_VERSION
        buf = io.StringIO()
        with patch.object(u, "_load_state", return_value=state), \
             patch.object(u, "_save_state"), \
             patch.object(u, "fetch_upstream_version",
                          return_value={"version": core_ver, "etag": '"ce"'}), \
             patch.object(u, "fetch_latest",
                          return_value={"sha": core_sha, "iso": "2026-11-16T00:00:00Z",
                                        "message": "upstream change"}), \
             patch.object(u, "fetch_self_version",
                          return_value={"version": self_ver, "etag": '"se"'}), \
             patch.object(u, "fetch_self_head", return_value=self_head), \
             contextlib.redirect_stdout(buf):
            rc = u.cmd_check(namespace)
        return rc, buf.getvalue(), state

    def test_two_mock_remotes_distinguish_source(self):
        """两个 mock remote 都有更新：core/self/all 各自 rc=1，提示带来源标签。"""
        rc_core, out_core, st_core = self._check(argparse.Namespace(now=True, source="core"))
        rc_self, out_self, st_self = self._check(argparse.Namespace(now=True, source="self"))
        rc_all, out_all, st_all = self._check(argparse.Namespace(now=True, source="all"))
        self.assertEqual((rc_core, rc_self, rc_all), (1, 1, 1))
        self.assertIn("[CORE_REPO]", out_core)
        self.assertNotIn("SELF_REPO", out_core)
        self.assertIn("[SELF_REPO]", out_self)
        self.assertIn("UPDATE_AVAILABLE", out_self)
        self.assertIn("[SELF_REPO]", out_all)
        self.assertIn("[CORE_REPO]", out_all)
        self.assertIn("汇总（按源", out_all)
        # pending_sha 按源分键：core 顶层、self 子字典，互不覆盖
        self.assertEqual(st_core["pending_sha"], CORE_NEW)
        self.assertIsNone(st_core["sources"]["self"]["pending_sha"])
        self.assertEqual(st_self["sources"]["self"]["pending_sha"], SELF_NEW)
        self.assertIsNone(st_self.get("pending_sha"))
        self.assertEqual(st_all["pending_sha"], CORE_NEW)
        self.assertEqual(st_all["sources"]["self"]["pending_sha"], SELF_NEW)

    def test_only_self_update_summary_distinguishes(self):
        """只有 SELF_REPO 更新时，汇总必须只把 self 标成有更新。"""
        rc, out, _ = self._check(
            argparse.Namespace(now=True, source="all"),
            self_ver=SELF_REMOTE_NEW_VERSION, self_head=SELF_NEW,
            core_sha=CORE_OLD)
        self.assertEqual(rc, 1)
        lines = out.splitlines()
        self.assertTrue(any("[SELF_REPO]" in l and "有更新" in l for l in lines))
        self.assertTrue(any("[CORE_REPO]" in l and "已是最新" in l for l in lines))

    def test_only_core_update_summary_distinguishes(self):
        """只有 CORE_REPO 更新时，汇总必须只把 core 标成有更新。"""
        local_v = u._local_self_version()
        rc, out, _ = self._check(
            argparse.Namespace(now=True, source="all"),
            self_ver=local_v, self_head=SELF_OLD,
            core_sha=CORE_NEW)
        self.assertEqual(rc, 1)
        lines = out.splitlines()
        self.assertTrue(any("[CORE_REPO]" in l and "有更新" in l for l in lines))
        self.assertTrue(any("[SELF_REPO]" in l and "已是最新" in l for l in lines))

    def test_acknowledge_source_isolation(self):
        """--source 使两个源的 pending 互不串台；--source all 拒绝确认。"""
        _, _, st = self._check(argparse.Namespace(now=True, source="all"))
        with patch.object(u, "_load_state", return_value=st), \
             patch.object(u, "_save_state"), \
             contextlib.redirect_stderr(io.StringIO()), \
             contextlib.redirect_stdout(io.StringIO()):
            wrong = u.cmd_acknowledge(argparse.Namespace(sha=SELF_NEW, source="core"))
            ok_self = u.cmd_acknowledge(argparse.Namespace(sha=SELF_NEW, source="self"))
            ok_core = u.cmd_acknowledge(argparse.Namespace(sha=CORE_NEW, source="core"))
            rejected = u.cmd_acknowledge(argparse.Namespace(sha=CORE_NEW, source="all"))
        self.assertEqual((wrong, ok_self, ok_core, rejected), (2, 0, 0, 2))
        self.assertIsNone(st["pending_sha"])
        self.assertIsNone(st["sources"]["self"]["pending_sha"])

    def test_legacy_call_without_source_stays_core_only(self):
        """旧调用点（Namespace 无 source）保持 core 单源，不触发自仓探测。"""
        rc, out, st = self._check(argparse.Namespace(now=True))
        self.assertEqual(rc, 1)
        self.assertNotIn("SELF_REPO", out)
        self.assertEqual(st["pending_sha"], CORE_NEW)
        self.assertIsNone(st["sources"]["self"]["pending_sha"])


if __name__ == "__main__":
    unittest.main()
