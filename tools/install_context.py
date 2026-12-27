#!/usr/bin/env python3
"""Detect the host application from the installed Skill path and guard setup."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPAIR_PROMPT = ROOT / "workspace_examples" / "skill-repair-prompt.md"
KNOWN_HOSTS = {
    "workbuddy": "workbuddy",
    "work-buddy": "workbuddy",
    "doubao": "Doubao",
    "claude": "Claude",
    "codex": "Codex",
    "cursor": "Cursor",
    "copilot": "Copilot",
    "continue": "Continue",
    "aider": "Aider",
}


def _host_key(component: str) -> str:
    return component.strip(". _-").casefold()


def inspect_skill_root(skill_root: Path = ROOT) -> dict[str, str | bool | None]:
    """Inspect exact ``skills`` path components; never infer from the Python executable."""
    root = skill_root.resolve()
    parts = root.parts
    skill_index = next(
        (index for index in range(len(parts) - 1, -1, -1)
         if parts[index].casefold() in {"skills", "skill"}),
        None,
    )
    if skill_index is None or skill_index == 0:
        detected = next(
            ((index, KNOWN_HOSTS[_host_key(component)])
             for index, component in enumerate(parts)
             if _host_key(component) in KNOWN_HOSTS),
            None,
        )
        if detected:
            _, host = detected
            supported = host == "workbuddy"
            return {
                "skill_root": str(root),
                "skills_root": None,
                "host": host,
                "supported": supported,
                "warning": (
                    "已识别宿主名称，但路径中没有明确的 skills/ 目录；"
                    "请先确认实际 Skill 安装位置。"
                    if supported else
                    f"检测到 {host} 客户端路径，但当前工作区规则入口仍使用 WorkBuddy 约定。"
                ),
            }
        return {
            "skill_root": str(root),
            "skills_root": None,
            "host": "unknown",
            "supported": True,
            "warning": (
                "无法从当前目录确认宿主应用；将按 WorkBuddy 兼容路径继续。"
                "若实际使用 Doubao 或其他 AI 客户端，请先运行 Skill 修复诊断。"
            ),
        }

    host_component = parts[skill_index - 1]
    host_key = _host_key(host_component)
    skills_root = Path(*parts[:skill_index + 1])
    if KNOWN_HOSTS.get(host_key) == "workbuddy":
        host = "workbuddy"
        supported = True
        warning = None
    else:
        host = host_component
        supported = False
        warning = (
            f"检测到 Skill 位于「{host_component}\\skills」下，但当前工作区规则入口"
            "仍使用 WorkBuddy 目录约定；为避免写错位置，已阻止初始化。"
        )

    return {
        "skill_root": str(root),
        "skills_root": str(skills_root),
        "host": host,
        "supported": supported,
        "warning": warning,
    }


def repair_guidance(context: dict[str, str | bool | None]) -> str:
    lines = [
        f"Skill 根目录：{context['skill_root']}",
        f"宿主识别：{context['host']}",
    ]
    warning = context.get("warning")
    if warning:
        lines.extend(["", f"提示：{warning}"])
    if context["host"] == "unknown":
        lines.extend([
            "若确认当前使用 WorkBuddy，可继续采用现有兼容路径；",
            "若实际使用 Doubao 或其他 AI 客户端，请先停止初始化/升级并使用下方修复提示词。",
        ])
    else:
        lines.extend([
            "下一步：停止初始化/升级，在企业 AI 客户端中使用以下 Skill 修复提示词；",
            "确认修复并通过门禁后，再重新运行当前黑窗命令。",
        ])
    lines.append(f"提示词文件：{REPAIR_PROMPT}")
    try:
        prompt = REPAIR_PROMPT.read_text(encoding="utf-8").strip()
    except OSError as exc:
        lines.append(f"无法读取提示词文件：{exc}")
    else:
        lines.extend(["", "----- 可复制给企业 AI 的提示词 -----", prompt,
                      "----- 提示词结束 -----"])
    return "\n".join(lines)


def require_supported_host(skill_root: Path = ROOT) -> dict[str, str | bool | None]:
    context = inspect_skill_root(skill_root)
    if not context["supported"]:
        raise RuntimeError(repair_guidance(context))
    return context
