#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""公开发布前的本地安全门禁。

只检查当前工作树和 Git 索引，不联网，不读取或输出敏感值。
业务标题、活动名称和规则文本允许保留；登录态、凭据和运行日志必须阻断。

两种部署形态（2026-11-07 适配）
--------------------------------
1. **Git 仓库 / 公开发布前**（默认）：必须有 `.git`，用 `git ls-files` 检查已跟踪
   路径；仓库不存在或 git 不可用一律 FAIL，不允许降级。维护方把本机目录手工
   复制到 Git 仓库后，就在这个形态下跑本门禁。
2. **本机复制包 / 日常运行**（`--allow-non-git`）：本机 skill 常是逐文件复制的
   目录，没有 `.git`。此时跳过 tracked-path 检查，但仍执行 `check_files()` 的
   全树内容扫描（凭据 + 机器专属路径）；`doctor.py` 用此模式做本机体检。
   该开关**只给本机用**，复制到 Git 仓库后必须不带此开关重跑一次。
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

FORBIDDEN_PATH = re.compile(
    r"(^|/)(?:logs?|state|sessions?|auth|credentials|profiles?|browser-profile|chrome-profile)(?:/|$)"
    r"|(?:cookies?|accounts?|credentials?|auth|session)\.(?:json|cookie|cookies?)$",
    re.IGNORECASE,
)
SECRET_PATTERN = re.compile(
    r"(?:-----BEGIN (?:RSA|OPENSSH|EC|DSA|PGP) PRIVATE KEY-----)"
    r"|(?:\b(?:gh[pousr]_[A-Za-z0-9_]{20,}|github_pat_[A-Za-z0-9_]{20,})\b)"
    r"|(?:\bAKIA[0-9A-Z]{16}\b)"
    r"|(?:\bsk-[A-Za-z0-9]{20,}\b)"
    r"|(?:\bBearer\s+[A-Za-z0-9._~+/=-]{20,})"
    r"|(?:\b(?:password|passwd|client_secret|api[_-]?key|access[_-]?token|refresh[_-]?token)\s*[:=]\s*[\"']?[^ \t\"']{8,})",
    re.IGNORECASE,
)
MACHINE_PATH_PATTERN = re.compile(
    r"(?i)(?:\b[A-Z]:[\\/](?:Users|Documents and Settings)[\\/](?!<)[^\\/\s<>`\"']+"
    r"|(?:^|/)[a-z]/(?:Users|Documents and Settings)/(?!<)[^/\s<>`\"']+"
    r"|\bD:[\\/]VS-SKILL(?:[\\/]|$))"
)


def git(*args: str) -> list[str] | None:
    """在仓库内执行 git；仓库不存在 / git 不可用时返回 None（不抛异常）。

    2026-10-09 修：本机技能目录常常只是解压出来的文件夹、没有 .git，
    原先 check=True 会让 git 以 128 退出并抛 CalledProcessError，
    整个门禁以 traceback 结束 —— 看起来像「skill 崩了」，实际只是没建仓库。
    """
    try:
        result = subprocess.run(
            ["git", "-C", str(ROOT), *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return None
    return [line for line in result.stdout.splitlines() if line]


def check_paths(allow_non_git: bool = False) -> list[str]:
    tracked = git("ls-files")
    if tracked is None:
        if allow_non_git:
            print("WARN 非 Git 部署：跳过 tracked-path 检查；全树内容扫描仍执行。"
                  "公开发布前须在 Git 仓库内不带 --allow-non-git 重跑本门禁。")
            return []
        raise RuntimeError("无法检查 Git 已跟踪文件；请确认 Git 可用且当前目录为仓库")
    findings = []
    for path in tracked:
        normalized = path.replace("\\", "/")
        allowed_placeholder = normalized.endswith(("/README.md", "/.gitkeep"))
        if FORBIDDEN_PATH.search(normalized) and not allowed_placeholder:
            findings.append(f"tracked private path: {path}")
    return findings


def check_files() -> tuple[list[str], int]:
    findings = []
    scanned = 0
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [
            d for d in dirs
            if d not in {".git", "_archive", "__pycache__", ".venv"}
        ]
        for name in files:
            path = Path(base) / name
            try:
                data = path.read_bytes()
            except OSError as exc:
                findings.append(f"cannot scan file: {path.relative_to(ROOT)}: {exc}")
                continue
            if b"\x00" in data[:4096]:
                continue
            scanned += 1
            text = data.decode("utf-8", "replace")
            match = SECRET_PATTERN.search(text)
            if match:
                line = text.count("\n", 0, match.start()) + 1
                findings.append(f"credential-like content: {path.relative_to(ROOT)}:{line}")
            path_match = MACHINE_PATH_PATTERN.search(text)
            if path_match:
                line = text.count("\n", 0, path_match.start()) + 1
                findings.append(f"machine-specific path: {path.relative_to(ROOT)}:{line}")
    return findings, scanned


def main() -> int:
    parser = argparse.ArgumentParser(description="公开发布前本地安全门禁")
    parser.add_argument("--quiet", action="store_true", help="只输出失败项")
    parser.add_argument(
        "--allow-non-git", action="store_true",
        help="本机复制包部署（无 .git）时跳过 tracked-path 检查；公开发布前不得使用",
    )
    args = parser.parse_args()

    try:
        path_findings = check_paths(allow_non_git=args.allow_non_git)
    except RuntimeError as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        return 2
    content_findings, scanned = check_files()
    findings = path_findings + content_findings

    if findings:
        for finding in findings:
            print(f"FAIL {finding}")
        return 1

    if not args.quiet:
        print(f"OK public release check passed; scanned {scanned} text files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
