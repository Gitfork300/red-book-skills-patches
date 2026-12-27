#!/usr/bin/env python3
"""Black-window installation path check with a safe Skill repair handoff."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

try:
    from install_context import inspect_skill_root, repair_guidance
except ModuleNotFoundError:
    from tools.install_context import inspect_skill_root, repair_guidance


def main() -> int:
    parser = argparse.ArgumentParser(
        description="按当前 Skill 实际安装目录检查宿主，必要时输出修复提示词"
    )
    parser.add_argument("--json", action="store_true", help="输出结构化探测结果")
    args = parser.parse_args()

    context = inspect_skill_root(Path(__file__).resolve().parent.parent)
    if args.json:
        print(json.dumps(context, ensure_ascii=False, indent=2))
    else:
        print("=" * 68)
        print("red-book-skills-patch 安装位置诊断")
        print("=" * 68)
        print(f"Skill 根目录：{context['skill_root']}")
        print(f"宿主识别：{context['host']}")
        if context["skills_root"]:
            print(f"技能目录：{context['skills_root']}")
        if context["supported"]:
            print("状态：可继续；初始化前仍须确认工作区和本机账号准备。")
            if context["warning"]:
                print(f"注意：{context['warning']}")
                print(repair_guidance(context))
        else:
            print("状态：STOP；检测到非 WorkBuddy 技能目录，尚未写入工作区。")
            print(repair_guidance(context))

    return 0 if context["supported"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
