#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""收尾第 7 步 · 事故台账盘点（防「只记不闭环」）。

为什么需要
----------
事故写进 `_BUGS.md` 后，如果没有固定窗口回头看，就会长期挂着没人修（B-053 类问题）。
本脚本在日终收口时把**未闭环**条目列出来，逼出一次「能修当场修 / 不能修登记进 _NEXT_」的动作。

判定口径
--------
- 条目 = `_BUGS.md` 中 `## ` 开头的段落；编号取标题里的 `B-<数字>`。
- **未闭环** = 标题或正文**不含**「已修 / 已闭环 / 已解决 / 已修复」；
  含「未修 / 待查 / 待观察 / 登记」关键字的会**强制判为未闭环**（防止正文里出现「已」字误判）。
- 只做只读盘点，**不改写台账**（回写由执行者手工完成 —— 见 SKILL.md 第三节第 4 点）。

用法
----
    python helpers/bug_ledger.py                       # 自动探测工作区
    python helpers/bug_ledger.py --root <工作区路径>
    python helpers/bug_ledger.py --json
    python helpers/bug_ledger.py --fail-on-open        # 有未闭环则退出码 1（供断言）
    python helpers/bug_ledger.py --ledger <台账文件路径>   # 显式指定（最高优先）

台账定位（DEV-07 + B-163 建议①，2026-11-16）：
  1. `--ledger <文件>` 显式指定，最高优先；
  2. `XHS_BUG_LEDGER` 环境变量（文件直接用；目录取其两份候选 mtime 较新者）；
  3. 默认在工作区根收集两份候选 `<工作区>/xhs_publish/_BUGS.md`（业务权威）
     与 `<工作区>/_BUGS.md`（根目录历史副本），**固定优先业务权威台账**
     并打印 `ledger_path=...`；仅当权威副本不存在才回退根副本。
     ⚠️ 不按 mtime 取较新者（B-163：两份同时写入时较少的根副本可能更新）。
  `--root <工作区根>` 与 `--root <工作区根>/xhs_publish` 归一到同一工作区，
  输出同一份清单。

退出码：0 = 盘点完成 / 1 = 有未闭环（仅在 --fail-on-open）/ 2 = 未找到台账
"""
import argparse
import json
import os
import re
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

BUG_RE = re.compile(r"##\s*(B-\d+)")
CLOSED_WORDS = ("已修", "已闭环", "已解决", "已修复", "CLOSED")
OPEN_WORDS = ("未修", "待查", "待观察", "待修", "OPEN")


def _mtime(path):
    try:
        return os.path.getmtime(path)
    except OSError:
        return -1.0


def _ledger_candidates(workspace):
    """工作区内两份候选台账：业务权威（xhs_publish）与根目录历史副本。"""
    return (
        os.path.join(workspace, "xhs_publish", "_BUGS.md"),
        os.path.join(workspace, "_BUGS.md"),
    )


def _newer_existing(candidates):
    """在存在的候选中取 mtime 较新者；并列（mtime 相等）时取列表靠前者
    （即优先 ``xhs_publish/_BUGS.md`` 这份业务权威台账）。"""
    existing = [c for c in candidates if os.path.isfile(c)]
    if not existing:
        return None
    return max(existing, key=_mtime)


def _resolve_workspace(explicit):
    """把 ``--root`` 归一到工作区根：传入 ``xhs_publish`` 子目录时回退父级，
    保证 ``--root <根>`` 与 ``--root <根>/xhs_publish`` 落到同一份清单。"""
    if explicit:
        p = os.path.abspath(explicit)
        if os.path.basename(p).lower() == "xhs_publish":
            return os.path.dirname(p)
        return p
    here = os.path.abspath(os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "..", ".."))
    bases = []
    ws = os.environ.get("XHS_WORKSPACE")
    if ws and os.path.isdir(ws):
        bases.append(ws)
    bases.extend((os.getcwd(), here, "C:/xhs"))
    for base in bases:
        if any(os.path.isfile(c) for c in _ledger_candidates(base)):
            return base
    return "C:/xhs"


def locate_root(explicit=None, explicit_ledger=None):
    """返回权威 _BUGS.md 台账的**文件路径**（调用方直接 open，不再拼文件名）。

    定位优先级（DEV-07 + B-163 建议①，2026-11-16；03:3x 主会话校正）：
      1. ``--ledger <文件>``：显式指定，最高优先，直接用。
      2. ``XHS_BUG_LEDGER``：文件路径直接用；为目录时取该目录下两份候选中
         mtime 较新者。
      3. 默认：**固定优先业务权威台账** ``<工作区>/xhs_publish/_BUGS.md``
         （条目最全、日常登记写入处）；仅当它不存在才回退根目录历史副本
         ``<工作区>/_BUGS.md``，并打印 ``ledger_path=...``。
         ⚠️ 不按 mtime 取较新者：11-16 两份「同时写入」规避会让较旧/较少的
         根副本新 16ms，反而把 B-162/B-163 等新事故漏出盘点（B-163 复发）。
         ``--root <根>`` 与 ``--root <根>/xhs_publish`` 归一到同一工作区，
         输出同一份清单。
    """
    if explicit_ledger:
        return os.path.abspath(explicit_ledger)

    env = os.environ.get("XHS_BUG_LEDGER")
    if env:
        target = os.path.abspath(env)
        if os.path.isdir(target):
            chosen = _newer_existing(_ledger_candidates(target))
            return chosen or os.path.join(target, "_BUGS.md")
        return target  # 显式文件；不存在由 main 以 rc=2 报出

    workspace = _resolve_workspace(explicit)
    cands = _ledger_candidates(workspace)
    # 默认钉住权威全量副本，不按 mtime 漂移
    for c in cands:
        if os.path.isfile(c):
            return c
    return cands[0]


def parse(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        text = f.read()
    chunks = re.split(r"(?m)^##\s+", text)
    items = []
    for chunk in chunks[1:]:
        head = chunk.splitlines()[0] if chunk.splitlines() else ""
        body = chunk
        m = BUG_RE.search("## " + head)
        if not m:
            m = re.search(r"(B-\d+)", head)
        bid = m.group(1) if m else "(无编号)"
        if bid == "(无编号)":
            continue  # B-157：非事故章节（登记规范/分组标题）不计入盘点
        title = head.strip()
        # B-157：只看「状态」行判定闭环；标题「（日期 登记）」与现象描述里的「未修」
        # 曾让全部条目 forced_open（11-13 收尾实测 closed=0）。无状态行时回退整段。
        status = "\n".join(ln.strip() for ln in chunk.splitlines()[1:]
                           if "状态" in ln and ("**" in ln or "：" in ln))
        lowered = status if status.strip() else (title + "\n" + body)
        forced_open = any(w in lowered for w in OPEN_WORDS)
        closed = (not forced_open) and any(w in lowered for w in CLOSED_WORDS)
        summary = ""
        for line in chunk.splitlines()[1:]:
            line = line.strip()
            if line.startswith("-") and ("现象" in line or "影响" in line or line.startswith("- **现象")):
                summary = line.lstrip("- ").strip()
                break
        if not summary:
            for line in chunk.splitlines()[1:]:
                if line.strip():
                    summary = line.strip()
                    break
        items.append({"id": bid, "title": title, "closed": closed, "summary": summary[:120]})
    return items


def main():
    ap = argparse.ArgumentParser(description="收尾第 7 步：事故台账未闭环盘点")
    ap.add_argument("--root", default=None, help="工作区根目录（含 _BUGS.md）")
    ap.add_argument("--ledger", default=None,
                    help="显式指定台账文件路径（最高优先，覆盖 --root / XHS_BUG_LEDGER）")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    ap.add_argument("--fail-on-open", action="store_true", help="存在未闭环时退出码 1")
    args = ap.parse_args()

    path = locate_root(args.root, args.ledger)
    if not os.path.exists(path):
        sys.stderr.write("[bug-ledger] 未找到台账：%s（先建 _BUGS.md 或用 --root 指定）\n" % path)
        return 2

    items = parse(path)
    # 同编号多段（登记段 + 解除段）按编号聚合：任一段落已闭环即视为该编号闭环
    merged = {}
    order = []
    for it in items:
        key = it["id"]
        if key == "(无编号)":
            order.append(it)
            continue
        if key not in merged:
            merged[key] = dict(it)
            order.append(merged[key])
        else:
            merged[key]["closed"] = merged[key]["closed"] or it["closed"]
            if not merged[key]["summary"] and it["summary"]:
                merged[key]["summary"] = it["summary"]

    opened = [i for i in order if not i["closed"]]
    closed = [i for i in order if i["closed"]]

    if args.json:
        # 保持既有键结构（root/total/open/closed_count），仅新增 ledger_path
        print(json.dumps({"root": os.path.dirname(os.path.abspath(path)),
                          "ledger_path": path,
                          "total": len(items),
                          "open": opened, "closed_count": len(closed)},
                         ensure_ascii=False, indent=2))
        sys.stderr.write("ledger_path=%s\n" % path)
    else:
        print("[bug-ledger] ledger_path=%s" % path)
        print("[bug-ledger] 台账：%s" % path)
        print("[bug-ledger] 总条目 %d —— 未闭环 %d / 已闭环 %d" % (len(items), len(opened), len(closed)))
        if opened:
            print("\n== 未闭环（收尾须处理：能修当场修 ≤2 项，否则登记进 _NEXT_）==")
            for i in opened:
                print("  - %s %s" % (i["id"], i["title"]))
                if i["summary"]:
                    print("      %s" % i["summary"])
        else:
            print("\n== 无未闭环条目 ==")
        print("\n提示：修完须复跑对应校验脚本（check_patch_versions / check_doc_layers）才可回写「已修」。")

    return 1 if (args.fail_on_open and opened) else 0


if __name__ == "__main__":
    sys.exit(main())
