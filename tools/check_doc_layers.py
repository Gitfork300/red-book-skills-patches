# -*- coding: utf-8 -*-
"""文档分层校验 —— 拆 md 之后的机器兜底。

为什么需要：
  拆分最大的风险不是"切歪了"，而是**规则被静默删掉**：
  一段话挪走时顺手丢了半句硬限制，事后没人发现，直到某天踩坑。
  本脚本用四条检查把这件事变成可检测的错误。

检查项：
  1. 字数/行数是否超过该层上限
  2. 主入口索引里引用的文件是否真实存在（防断链）
  3. 详情目录里是否有没被主入口引用的孤儿文件（防漏挂）
  4. 主入口是否仍包含声明的关键锚点词（**防规则被误删** —— 核心保险）
  5. `DOC_LAYOUT.md` 上限表的数字 == `doc_layers.json` 配置实值（防规范/配置漂移，DEV-04）
  6. skill 树 `topics/` 目录扫描型体量校验（不造假 main，DEV-03）

用法：
  python tools/check_doc_layers.py                 # 用默认 manifest
  python tools/check_doc_layers.py --all-md        # 额外全量扫描 md 体量
  python tools/check_doc_layers.py --manifest x.json

退出码：0=全部通过 / 1=有问题 / 2=错误
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

try:
    from install_context import inspect_skill_root, repair_guidance
except ModuleNotFoundError:
    from tools.install_context import inspect_skill_root, repair_guidance

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
PATCH_ROOT = os.path.normpath(os.path.join(HERE, ".."))
SKILLS = os.path.normpath(os.path.join(PATCH_ROOT, ".."))
INSTALL_CONTEXT = inspect_skill_root(Path(PATCH_ROOT))


def _looks_like_workspace(path):
    return os.path.exists(os.path.join(path, ".workbuddy", "memory", "MEMORY.md"))


def resolve_workspace():
    """定位业务工作区；找不到返回 None（调用方跳过相关条目，不算问题）。

    2026-10-09 修：原来硬编码 ~/xhs-workspace。该目录在本机根本不存在，
    于是每次运行都稳定报一条「workspace-memory 主入口不存在」——
    真问题被这条噪音淹没，久了就没人看这个门禁了。
    2026-11-02 改：业务工作区统一硬编码为 C:/xhs（用户拍板，避免冗余数据
    侵占 user 目录）。定位顺序：环境变量 XHS_WORKSPACE → C:/xhs 硬编码 →
    当前工作目录向上回溯 → ~/WorkBuddy 下一层扫描（历史兜底）。
    """
    env = os.environ.get("XHS_WORKSPACE")
    if env:
        return env
    if _looks_like_workspace("C:/xhs"):
        return "C:/xhs"
    cur = os.path.abspath(os.getcwd())
    for _ in range(6):
        if _looks_like_workspace(cur):
            return cur
        parent = os.path.dirname(cur)
        if parent == cur:
            break
        cur = parent
    hub = os.path.expanduser("~/WorkBuddy")
    if os.path.isdir(hub):
        best, best_mtime = None, -1.0
        try:
            for name in sorted(os.listdir(hub))[:200]:
                cand = os.path.join(hub, name)
                if not os.path.isdir(cand) or not _looks_like_workspace(cand):
                    continue
                mtime = os.path.getmtime(os.path.join(cand, ".workbuddy", "memory", "MEMORY.md"))
                if mtime > best_mtime:
                    best, best_mtime = cand, mtime
        except OSError:
            pass
        if best:
            return best
    return None


WORKSPACE = resolve_workspace() if INSTALL_CONTEXT["supported"] else None

DEFAULT_MANIFEST = os.path.join(HERE, "doc_layers.json")

# 引用形如 `references/foo.md` / `topics/01-x.md`，出现在主入口文本里
REF_RE = re.compile(r"`?((?:references|topics|refs)/[A-Za-z0-9_\-\.]+\.md)`?")

# 归档类详情文件（changelog / archive / incidents 的历史部分）：
# 保留在 refs/ 供人工追溯，但不挂主入口索引 —— 挂索引会让模型每次都读到
# 无运行时价值的历史记录。故豁免「孤儿文件」检查（2026-10-30）。
ARCHIVE_RE = re.compile(r"(changelog|archive)", re.I)


def read(path):
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        return f.read()


def stats(path):
    t = read(path)
    return len(t), t.count("\n") + 1


def check_entry(entry, problems, infos):
    raw_root = entry["root"]
    if "${WORKSPACE}" in raw_root and not WORKSPACE:
        if entry.get("optional", False):
            infos.append("[%s] 跳过：未定位到业务工作区（设 XHS_WORKSPACE 指定）"
                         % entry["id"])
            return
        problems.append("[%s] 未定位到业务工作区，无法校验 %s；"
                        "请设 XHS_WORKSPACE 指向工作区根目录" % (entry["id"], raw_root))
        return
    root = raw_root.replace("${PATCH_ROOT}", PATCH_ROOT)
    root = root.replace("${SKILLS}", SKILLS).replace("${WORKSPACE}", WORKSPACE or "")
    main_rel = entry["main"]
    main_path = os.path.join(root, main_rel)

    if not os.path.exists(main_path):
        if entry.get("optional", False):
            infos.append("[%s] 跳过：主入口不在本机（%s）" % (entry["id"], main_path))
            return
        problems.append("[%s] 主入口不存在: %s" % (entry["id"], main_path))
        return

    chars, lines = stats(main_path)
    lim_c = entry.get("limit_main", 6000)
    lim_l = entry.get("limit_main_lines", 180)
    tag = "[%s] %s" % (entry["id"], main_rel)
    if chars > lim_c:
        problems.append("%s 主入口 %d 字符 > 上限 %d（超 %d）"
                        % (tag, chars, lim_c, chars - lim_c))
    if lines > lim_l:
        problems.append("%s 主入口 %d 行 > 上限 %d" % (tag, lines, lim_l))
    infos.append("%s %d 字符 / %d 行（上限 %d / %d）" % (tag, chars, lines, lim_c, lim_l))

    main_txt = read(main_path)

    # 检查 2：索引里引用的文件必须存在
    refs = sorted(set(REF_RE.findall(main_txt)))
    for r in refs:
        p = os.path.join(root, r.replace("/", os.sep))
        if not os.path.exists(p):
            problems.append("%s 引用了不存在的文件: %s" % (tag, r))

    # 检查 3：详情目录里的文件必须被主入口引用（防孤儿）
    for d in entry.get("detail_dirs", []):
        dd = os.path.join(root, d)
        if not os.path.isdir(dd):
            continue
        for fn in sorted(os.listdir(dd)):
            if not fn.lower().endswith(".md"):
                continue
            if ARCHIVE_RE.search(fn):
                continue
            rel = "%s/%s" % (d, fn)
            if rel not in main_txt and fn not in main_txt:
                problems.append("%s 孤儿文件（未被主入口索引）: %s" % (tag, rel))
            fp = os.path.join(dd, fn)
            c, l = stats(fp)
            lc = entry.get("limit_detail", 9000)
            ll = entry.get("limit_detail_lines", 260)
            if c > lc:
                problems.append("%s 详情 %s %d 字符 > 上限 %d" % (tag, rel, c, lc))
            if l > ll:
                problems.append("%s 详情 %s %d 行 > 上限 %d" % (tag, rel, l, ll))
            infos.append("%s %s %d 字符 / %d 行" % (tag, rel, c, l))

    # 检查 4：关键锚点必须还在主入口（防规则被误删）—— 核心保险
    miss = [a for a in entry.get("anchors", []) if a not in main_txt]
    for a in miss:
        problems.append("%s **关键锚点丢失**: %r —— 拆分时把规则删掉了？" % (tag, a))
    if entry.get("anchors") and not miss:
        infos.append("%s 锚点 %d/%d 命中" % (tag, len(entry["anchors"]), len(entry["anchors"])))


def scan_all_md():
    roots = [PATCH_ROOT]
    if WORKSPACE:
        roots.append(os.path.join(WORKSPACE, ".workbuddy", "memory"))
    skip = {".venv", "site-packages", "__pycache__", ".git", "backup", ".pytest_cache"}
    rows = []
    for root in roots:
        if not os.path.isdir(root):
            continue
        for dp, dns, fns in os.walk(root):
            dns[:] = [d for d in dns if d not in skip]
            for fn in fns:
                if not fn.lower().endswith(".md"):
                    continue
                p = os.path.join(dp, fn)
                c, l = stats(p)
                if c >= 3000:
                    rows.append((c, l, os.path.relpath(p, root)))
    rows.sort(reverse=True)
    return rows


def check_layout_consistency(problems, infos):
    """DEV-04：DOC_LAYOUT.md 第三节上限表的数字必须 == doc_layers.json 配置实值。

    只认第三节表格（不扫正文/修改记录里的旧值 2900/9000），逐行按「对象」关键词
    映射到配置条目的 limit_* 字段；缺行或数值不符都判红，防止规范/配置漂移后
    表格仍停留在旧值而无人发现。L2 日志行没有对应配置条目，不参与校验。
    """
    tag = "[layout-consistency]"
    layout_path = os.path.join(PATCH_ROOT, "DOC_LAYOUT.md")
    if not os.path.exists(layout_path):
        problems.append("%s 找不到 DOC_LAYOUT.md，无法校验上限表一致性" % tag)
        return
    try:
        with open(DEFAULT_MANIFEST, encoding="utf-8") as f:
            cfg = json.load(f)
    except (OSError, ValueError) as exc:
        problems.append("%s 无法读取 doc_layers.json：%s" % (tag, exc))
        return
    by_id = {e["id"]: e for e in cfg.get("entries", [])}

    text = read(layout_path)
    section_match = re.search(r"(?ms)^##\s*三、字数上限.*?(?=^##\s|\Z)", text)
    section = section_match.group(0) if section_match else ""
    if not section:
        problems.append("%s 未找到第三节「字数上限」表格，无法校验" % tag)
        return

    rows = (
        ("工作区 `MEMORY.md`", "workspace-memory", "limit_main", "limit_main_lines"),
        ("工作区 `topics/*.md`", "workspace-memory", "limit_detail", "limit_detail_lines"),
        ("其他 L0 主入口", "main-skill", "limit_main", "limit_main_lines"),
        ("L1 详情单文件", "main-skill", "limit_detail", "limit_detail_lines"),
    )
    for key, eid, ck, lk in rows:
        entry = by_id.get(eid)
        if not entry:
            problems.append("%s 配置缺少条目 %s" % (tag, eid))
            continue
        exp_c, exp_l = entry.get(ck), entry.get(lk)
        line = next((ln for ln in section.splitlines()
                     if ln.startswith("|") and key in ln), None)
        if line is None:
            problems.append("%s 上限表缺少行：%s（防止整行被删造假绿）" % (tag, key))
            continue
        # strip("|") 后：cols[0]=对象 / cols[1]=字符上限 / cols[2]=行数上限 / cols[3]=说明
        cols = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cols) < 3:
            problems.append("%s 上限表行 %s 列数不足" % (tag, key))
            continue
        gc_nums = re.findall(r"\d+", cols[1])
        gl_nums = re.findall(r"\d+", cols[2])
        gc = int(gc_nums[0]) if gc_nums else None
        gl = int(gl_nums[0]) if gl_nums else None
        if gc != exp_c or gl != exp_l:
            problems.append(
                "%s 上限表「%s」字符/行数 = %s/%s，配置实值 = %s/%s（%s.%s / %s.%s）"
                " —— 改上限须配置与表格同步"
                % (tag, key, gc, gl, exp_c, exp_l, eid, ck, eid, lk))
        else:
            infos.append("%s 上限表「%s」= %s 字符 / %s 行，与配置一致"
                         % (tag, key, exp_c, exp_l))


def check_skill_topics(problems, infos):
    """DEV-03：skill 树 topics/ 的目录扫描型体量校验（不造假 main、不依赖 manifest 条目）。

    规范写了 9000 但此前无自动门禁。这里直接扫 topics/*.md 每篇的 len(text) 与行数，
    上限取自 doc_layers.json 的 main-skill.limit_detail（同类 L1 详情，单一权威，
    与 DOC_LAYOUT.md 第三节表格一致）。目录不存在时跳过（不在其它部署形态下假红）。
    """
    tag = "[skill-topics]"
    topics_dir = os.path.join(PATCH_ROOT, "topics")
    if not os.path.isdir(topics_dir):
        infos.append("%s 跳过：未找到 skill 树 topics/ 目录" % tag)
        return
    try:
        with open(DEFAULT_MANIFEST, encoding="utf-8") as f:
            cfg = json.load(f)
    except (OSError, ValueError):
        cfg = {}
    ref = next((e for e in cfg.get("entries", []) if e.get("id") == "main-skill"), {})
    lim_c = ref.get("limit_detail", 9000)
    lim_l = ref.get("limit_detail_lines", 260)

    files = sorted(fn for fn in os.listdir(topics_dir) if fn.lower().endswith(".md"))
    if not files:
        infos.append("%s topics/ 下没有 md 文件，跳过" % tag)
        return
    worst_c, worst_l, over = 0, 0, 0
    for fn in files:
        c, l = stats(os.path.join(topics_dir, fn))
        worst_c, worst_l = max(worst_c, c), max(worst_l, l)
        if c > lim_c or l > lim_l:
            over += 1
            problems.append(
                "%s topics/%s %d 字符 / %d 行 > 上限 %d / %d（目录扫描型门禁）"
                % (tag, fn, c, l, lim_c, lim_l))
    if not over:
        infos.append("%s %d 篇全部合规（最大 %d 字符 / %d 行，上限 %d / %d）"
                     % (tag, len(files), worst_c, worst_l, lim_c, lim_l))


def main():
    ap = argparse.ArgumentParser(description="文档分层校验")
    ap.add_argument("--manifest", default=DEFAULT_MANIFEST)
    ap.add_argument("--all-md", action="store_true", help="额外列出所有 ≥3000 字符的 md")
    args = ap.parse_args()

    if not os.path.exists(args.manifest):
        print("!! 找不到 manifest: %s" % args.manifest)
        return 2
    with open(args.manifest, encoding="utf-8") as f:
        manifest = json.load(f)

    problems, infos = [], []
    if not INSTALL_CONTEXT["supported"]:
        problems.append("[install-context] " + repair_guidance(INSTALL_CONTEXT))
    elif INSTALL_CONTEXT["warning"]:
        infos.append("[install-context] " + str(INSTALL_CONTEXT["warning"]))
    for e in manifest.get("entries", []):
        check_entry(e, problems, infos)
    check_layout_consistency(problems, infos)
    check_skill_topics(problems, infos)

    for i in infos:
        print("   " + i)
    print()

    if problems:
        print("!! 发现 %d 个问题：" % len(problems))
        for p in problems:
            print("   - " + p)
    else:
        print("OK 文档分层校验全部通过（%d 个条目）" % len(manifest.get("entries", [])))

    if args.all_md:
        print("\n---- 体量扫描（≥3000 字符）----")
        for c, l, rel in scan_all_md():
            print("   %7d 字符 %5d 行  %s" % (c, l, rel))

    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
