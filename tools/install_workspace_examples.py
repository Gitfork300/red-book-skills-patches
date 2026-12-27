#!/usr/bin/env python3
"""Install non-sensitive starter examples without overwriting workspace files."""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "workspace_examples"
DEFAULT_WORKSPACE = os.environ.get("XHS_WORKSPACE") or "C:/xhs"
try:
    from install_context import require_supported_host
except ModuleNotFoundError:
    from tools.install_context import require_supported_host


def install_examples(workspace: Path) -> tuple[int, int, Path]:
    sources = sorted(path for path in SOURCE.rglob("*") if path.is_file())
    if not sources:
        raise FileNotFoundError(f"没有可安装的示例文件：{SOURCE}")

    destination = workspace / ".workbuddy" / "examples" / "red-book-skills-patch"
    installed = 0
    preserved = 0
    for source in sources:
        target = destination / source.relative_to(SOURCE)
        target.parent.mkdir(parents=True, exist_ok=True)
        created = False
        try:
            with target.open("xb") as output, source.open("rb") as input_file:
                created = True
                output.write(input_file.read())
            installed += 1
        except FileExistsError:
            preserved += 1
        except OSError:
            if created and target.exists():
                target.unlink()
            raise
    return installed, preserved, destination


def main() -> int:
    parser = argparse.ArgumentParser(
        description="安装本机工作区示例（只补缺失文件，不覆盖已有内容）"
    )
    parser.add_argument(
        "--workspace",
        default=DEFAULT_WORKSPACE,
        help="本机业务工作区（默认 XHS_WORKSPACE 或 C:/xhs）",
    )
    args = parser.parse_args()

    try:
        context = require_supported_host(ROOT)
        if context["warning"]:
            print(f"WARN {context['warning']}", file=sys.stderr)
        installed, preserved, destination = install_examples(Path(args.workspace))
    except (OSError, RuntimeError) as exc:
        print(f"FAIL 无法安装工作区示例：{exc}", file=sys.stderr)
        return 2

    print(
        f"OK workspace examples: installed {installed}, preserved {preserved}"
        f" (no overwrite) -> {destination}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
