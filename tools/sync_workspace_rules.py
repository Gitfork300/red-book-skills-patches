#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""规则副本归一化比对（DEV-05 / W49）—— 默认 dry-run，只报不改。

背景
----
skill 的 `topics/` 是随包分发的现行规则，业务工作区 `.workbuddy/memory/topics/`
是运行版副本。两边长期靠人工逐篇比对、再手工回灌（1.3.11 曾人工回灌 6 篇 + 拆分
2 篇）。工作区保留真实端口与本机路径，skill 保持占位符；直接按文本对比会被
`<PORT_PUBLISH>` / `<PORT_COMMENT>` / 行尾(CRLF)差异刷屏，看不出真正的规则漂移。

本工具做**归一化比对**：把 skill 版的端口占位符 / 工作区路径占位符替换成本机值，
统一行尾与 BOM 后，与工作区版逐文件比较，输出 DIFF 清单
（文件路径 + 差异类型 + 摘要），供人工确认。

边界（本次 W49 只做 dry-run）
----------------------------
- **默认且仅支持 dry-run**：全程只读，绝不写任何规则文件；输出末尾显式声明
  「未写入任何文件」，JSON 里 `modified_files` 恒为 []。
- `--apply` 本次**未开放**：传入会明确拒绝（exit 2）。回灌须人工确认后由后续版本实现，
  且实现时必须保持默认 dry-run、写前备份。
- `check_doc_layers.py` 的权威口径不在这里；本工具只发现差异，不判定谁对谁错，
  也不改 skill `topics/` 或工作区文件。

用法
----
    python tools/sync_workspace_rules.py                 # 默认 dry-run，输出清单
    python tools/sync_workspace_rules.py --dry-run        # 显式声明（等价）
    python tools/sync_workspace_rules.py --json           # 结构化输出
    python tools/sync_workspace_rules.py --workspace <ws>
    python tools/sync_workspace_rules.py --port-publish <PORT_PUBLISH> --port-comment <PORT_COMMENT>

差异类型
--------
  SAME               归一化后一致，且原文也一致
  NORMALIZED_ONLY    原文不同，但仅占位符/行尾/BOM 差异，归一后一致（无需处理）
  CONTENT_DIFF       归一化后仍不同 —— 需人工逐项确认
  ONLY_IN_SKILL      skill 有、工作区无
  ONLY_IN_WORKSPACE  工作区有、skill 无

退出码：0 = dry-run 正常完成（是否检出差异看 needs_review）/ 2 = 目录错误或参数错误
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass

HERE = Path(__file__).resolve().parent
PATCH_ROOT = HERE.parent
DEFAULT_SKILL_TOPICS = PATCH_ROOT / "topics"
DEFAULT_WORKSPACE = os.environ.get("XHS_WORKSPACE") or "C:/xhs"
try:
    from install_context import require_supported_host
except ModuleNotFoundError:
    from tools.install_context import require_supported_host


def _env(name, default):
    return os.environ.get(name) or default


def build_mapping(workspace, port_publish, port_comment):
    """skill 占位符 -> 本机值。工作区路径占位符为可扩展能力（当前文件未用到）。"""
    return {
        "<PORT_PUBLISH>": port_publish,
        "<PORT_COMMENT>": port_comment,
        "<WORKSPACE>": workspace,
        "${WORKSPACE}": workspace,
        "<WS_ROOT>": workspace,
    }


def read_text(path):
    with open(path, "rb") as f:
        data = f.read()
    return data.decode("utf-8", errors="replace").lstrip("\ufeff")


def normalize(text, mapping):
    for key, value in mapping.items():
        text = text.replace(key, value)
    return text.replace("\r\n", "\n").replace("\r", "\n")


def first_diff_line(a, b):
    la, lb = a.splitlines(), b.splitlines()
    for i in range(max(len(la), len(lb))):
        x = la[i] if i < len(la) else "<EOF>"
        y = lb[i] if i < len(lb) else "<EOF>"
        if x != y:
            return i + 1, x[:48], y[:48]
    return None, "", ""


def summarize(raw_skill, raw_ws, norm_skill, norm_ws):
    """返回 (差异类型, 摘要)。"""
    if norm_skill == norm_ws:
        if raw_skill == raw_ws:
            return "SAME", "内容一致"
        return "NORMALIZED_ONLY", "仅占位符/行尾/BOM 差异，归一后一致"
    line, sa, sb = first_diff_line(norm_skill, norm_ws)
    detail = (f"skill {len(norm_skill)} 字符/{len(norm_skill.splitlines())} 行, "
              f"工作区 {len(norm_ws)} 字符/{len(norm_ws.splitlines())} 行")
    if line:
        detail += f"; 首差异 L{line}: skill={sa!r} / ws={sb!r}"
    return "CONTENT_DIFF", detail


def collect(skill_topics, workspace_topics, mapping):
    skill_files = sorted(p.name for p in skill_topics.iterdir()
                         if p.is_file() and p.suffix.lower() == ".md")
    ws_files = sorted(p.name for p in workspace_topics.iterdir()
                      if p.is_file() and p.suffix.lower() == ".md")
    entries = []
    for name in sorted(set(skill_files) | set(ws_files)):
        rel = f"topics/{name}"
        sp, wp = skill_topics / name, workspace_topics / name
        if sp.exists() and wp.exists():
            raw_s, raw_w = read_text(sp), read_text(wp)
            ns, nw = normalize(raw_s, mapping), normalize(raw_w, {})
            kind, summary = summarize(raw_s, raw_w, ns, nw)
            entries.append({"path": rel, "type": kind, "summary": summary})
        elif sp.exists():
            entries.append({"path": rel, "type": "ONLY_IN_SKILL",
                            "summary": f"skill 有、工作区无（{len(read_text(sp))} 字符）"})
        else:
            entries.append({"path": rel, "type": "ONLY_IN_WORKSPACE",
                            "summary": f"工作区有、skill 无（{len(read_text(wp))} 字符）"})
    return entries, skill_files, ws_files


NEEDS_REVIEW = {"CONTENT_DIFF", "ONLY_IN_SKILL", "ONLY_IN_WORKSPACE"}


def main():
    ap = argparse.ArgumentParser(description="规则副本归一化比对（DEV-05 dry-run）")
    ap.add_argument("--dry-run", action="store_true", help="默认即 dry-run；显式声明用")
    ap.add_argument("--json", action="store_true", help="输出结构化 JSON")
    ap.add_argument("--workspace", default=DEFAULT_WORKSPACE,
                    help="业务工作区根目录（默认 XHS_WORKSPACE 或本机默认）")
    ap.add_argument("--skill-topics", default=str(DEFAULT_SKILL_TOPICS),
                    help="skill topics/ 目录（默认包内 topics/）")
    _lv = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', 'core-overrides', 'overrides', 'scripts'))
    if _lv not in sys.path:
        sys.path.insert(0, _lv)
    def _port(key, env):
        v = os.environ.get(env)
        if v:
            return v
        try:
            from local_values import load as _load
            return str(_load().get(key, '')) or None
        except Exception:
            return None
    ap.add_argument("--port-publish", default=_port('port_publish', 'XHS_PORT_PUBLISH'),
                    help="发布实例端口本机值（默认从本地配置读取，可设 XHS_PORT_PUBLISH 覆盖）")
    ap.add_argument("--port-comment", default=_port('port_comment', 'XHS_PORT_COMMENT'),
                    help="评论实例端口本机值（默认从本地配置读取，可设 XHS_PORT_COMMENT 覆盖）")
    ap.add_argument("--apply", action="store_true",
                    help="本次未开放：传入将明确拒绝，不写任何文件")
    args = ap.parse_args()

    if args.apply:
        print("!! --apply 本次未开放（DEV-05 W49 仅实现 dry-run）；未写入任何文件",
              file=sys.stderr)
        return 2
    try:
        context = require_supported_host(PATCH_ROOT)
    except RuntimeError as exc:
        print(f"!! {exc}", file=sys.stderr)
        return 2
    if context["warning"]:
        print(f"注意：{context['warning']}", file=sys.stderr)

    skill_topics = Path(args.skill_topics)
    workspace_topics = Path(args.workspace) / ".workbuddy" / "memory" / "topics"
    if not skill_topics.is_dir():
        print(f"!! skill topics/ 目录不存在：{skill_topics}", file=sys.stderr)
        return 2
    if not workspace_topics.is_dir():
        print(f"!! 工作区 topics/ 目录不存在：{workspace_topics}", file=sys.stderr)
        return 2

    mapping = build_mapping(args.workspace, args.port_publish, args.port_comment)
    entries, skill_files, ws_files = collect(skill_topics, workspace_topics, mapping)
    counts = {}
    for e in entries:
        counts[e["type"]] = counts.get(e["type"], 0) + 1
    needs_review = sum(1 for e in entries if e["type"] in NEEDS_REVIEW)
    payload = {
        "dry_run": True,
        "skill_topics": str(skill_topics),
        "workspace_topics": str(workspace_topics),
        "mapping": mapping,
        "entries": entries,
        "counts": counts,
        "needs_review": needs_review,
        "modified_files": [],
    }

    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    print("=== 规则副本归一化比对（DRY-RUN，未写入任何文件）===")
    print(f"skill  topics : {skill_topics}")
    print(f"工作区 topics: {workspace_topics}")
    print("归一化映射   : " + ", ".join(f"{k}→{v}" for k, v in mapping.items()))
    print(f"扫描文件     : skill {len(skill_files)} 篇 / 工作区 {len(ws_files)} 篇")
    print()
    print("--- DIFF 清单（文件路径 + 差异类型 + 摘要）---")
    for e in entries:
        print(f"[{e['type']:<17}] {e['path']:<34} {e['summary']}")
    print()
    print("汇总: " + "  ".join(f"{k}={v}" for k, v in sorted(counts.items())))
    print(f"需人工确认   : {needs_review} 项（CONTENT_DIFF / ONLY_IN_*）")
    print("DRY-RUN 结束：未写入任何文件；--apply 本次未开放。")
    print("（工作区保留真实端口、Skill 保持占位符；本工具只报差异，不判定谁对谁错）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
