"""双 feed 更新检查 —— 分别监控本 skill 自身发行与 A2 Fork 参照源（DEV-01 / W48）。

两个源：
  - SELF_REPO = Gitfork300/red-book-skills-patches
      比对 root SKILL.md 的 metadata.version 与远端发行版本标记（raw SKILL.md + ETag），
      解决 1.3.0→1.3.9 共 9 个版本零提示的问题。
  - CORE_REPO = Gitfork300/xiaohongshu-skills-A2
      保留原有 A2 提交差异评估（version marker + 最新 commit）。
  state 按源分键 pending_sha：core 沿用顶层键（向后兼容既有 state 文件），
  self 存 state['sources']['self']；diff-local 保持单源语义，只针对 CORE_REPO。

为什么独立成脚本：
  - agent 不主动检查；必须定时跑
  - 只读 GitHub API，不修改任何 skill 文件
  - 优雅降级：无网/限流不抛错；自仓探测失败不阻断 core 检查
  - 退出码语义化：0=无需检查/最新；1=有更新；2=网络错误；3=限流

用法：
  check [--source core|self|all]   默认 all（双 feed）；距上次 < 间隔则 exit 0
  check-now [--source ...]         强制立即检查（忽略间隔）
  status                          打印 state/update_state.json 的可读摘要（含 self 段）
  diff-local                      下载 A2 快照，逐文件比对 bundled runtime（单源，忽略行尾/BOM）
  set-interval <秒>               调整检查间隔（默认 604800 = 7 天）
  acknowledge --sha SHA [--source core|self]   标记某源某 commit 已读（默认 core）

为什么需要 diff-local：
  只比 commit sha 无法回答"这次上游改动会不会砸到我的本地定制"。
  bundled runtime 随 Patch 仓库分发，且与 A2 目录结构不同；
  订阅 sha 只能告诉你"上游动了"，不能告诉你"动了哪里"。
  diff-local 拉上游 tarball 做内容级比对，并按行尾归一化消除
  Windows CRLF 与上游 LF 造成的满屏假阳性。
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.error
import urllib.request
from datetime import datetime

PATCH_ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
STATE_DIR = os.path.join(PATCH_ROOT, "state")
STATE_FILE = os.path.join(STATE_DIR, "update_state.json")

# A2 是 CORE_REPO（更新评估来源）；当前独立 runtime 随仓库分发。
LOCAL_SKILL = os.path.normpath(os.path.join(PATCH_ROOT, "..", "runtime"))
LOCAL_ROOT_SKILL = os.path.normpath(os.path.join(PATCH_ROOT, "..", "SKILL.md"))

REPO = "Gitfork300/xiaohongshu-skills-A2"      # 兼容旧引用（diff-local 等）
CORE_REPO = REPO
SELF_REPO = "Gitfork300/red-book-skills-patches"
GITHUB_API = "https://api.github.com"
UPSTREAM_VERSION_URL = f"https://raw.githubusercontent.com/{REPO}/main/pyproject.toml"
SELF_SKILL_URL = f"https://raw.githubusercontent.com/{SELF_REPO}/main/SKILL.md"
GIT_LS_REMOTE = f"https://github.com/{REPO}.git"
SELF_GIT_REMOTE = f"https://github.com/{SELF_REPO}.git"
DEFAULT_INTERVAL = 7 * 24 * 3600
USER_AGENT = "xhs-update-checker/1.4"
SOURCES = ("self", "core")
SOURCE_LABEL = {"self": "SELF_REPO", "core": "CORE_REPO"}
SOURCE_REPO = {"self": SELF_REPO, "core": CORE_REPO}

# 对比时跳过的目录：运行时产物，不属于 skill 源码，比了只会刷屏
DIFF_SKIP_DIRS = {".git", ".venv", "venv", "__pycache__", "tmp", ".pytest_cache", "node_modules"}

ENDPOINTS = [
    f"{GITHUB_API}/repos/{REPO}/commits?per_page=1&sha=main",
]


def _now():
    return time.time()


def _fmt(ts):
    return datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M:%S")


def _iso(ts):
    return datetime.fromtimestamp(ts).astimezone().isoformat(timespec="seconds")


def _source_view(state, source):
    """按源取 state 视图：core 用顶层键（向后兼容既有 state 文件与回归测试），
    self 用 state['sources']['self'] 子字典（pending_sha 按源分键）。"""
    if source != "self":
        return state
    sources = state.get("sources")
    if not isinstance(sources, dict):
        sources = {}
        state["sources"] = sources
    view = sources.get("self")
    if not isinstance(view, dict):
        view = {}
        sources["self"] = view
    return view


def _parse_skill_version(text):
    """从 root SKILL.md 的 YAML frontmatter 读顶层 `version:`（不取嵌套 metadata）。"""
    fm = re.search(r"(?ms)\A---\s*\n(.*?)\n---", text)
    if not fm:
        raise RuntimeError("SKILL.md 缺少 frontmatter")
    m = re.search(r"(?m)^version:\s*([^\s#]+)", fm.group(1))
    if not m:
        raise RuntimeError("SKILL.md frontmatter 缺少 version")
    return m.group(1).strip().strip('"').strip("'")


def _local_self_version():
    with open(LOCAL_ROOT_SKILL, encoding="utf-8", errors="replace") as f:
        return _parse_skill_version(f.read())


def fetch_self_version(view):
    """拉远端 root SKILL.md 读版本标记，使用 ETag 缓存（同 CORE_REPO 的轻量探测）。"""
    headers = {"User-Agent": USER_AGENT}
    etag = view.get("version_etag")
    if etag:
        headers["If-None-Match"] = etag
    req = urllib.request.Request(SELF_SKILL_URL, headers=headers)
    with urllib.request.urlopen(req, timeout=10) as response:
        text = response.read().decode("utf-8", errors="replace")
        return {"version": _parse_skill_version(text), "etag": response.headers.get("ETag")}


def fetch_self_head():
    """git ls-remote SELF_REPO main -> sha；best-effort，任何失败都返回 None。"""
    try:
        out = subprocess.run(
            ["git", "ls-remote", SELF_GIT_REMOTE, "refs/heads/main"],
            capture_output=True, text=True, encoding="utf-8",
            errors="replace", timeout=15,
        )
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return None
    if out.returncode != 0:
        return None
    lines = (out.stdout or "").strip().splitlines()
    return lines[0].split()[0] if lines else None


def _rc_text(rc):
    return {0: "已是最新", 1: "有更新（待评估）", 2: "网络错误", 3: "API 限流"}.get(rc, f"退出码 {rc}")


def _load_state():
    if not os.path.exists(STATE_FILE):
        return {
            "last_check_epoch": 0,
            "last_check_iso": None,
            "last_check_status": None,
            "last_known_version": None,
            "upstream_version_etag": None,
            "last_known_sha": None,
            "last_known_iso": None,
            "last_known_message": None,
            "last_notified_sha": None,
            "interval_sec": DEFAULT_INTERVAL,
        }
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"无法读取上游更新状态 {STATE_FILE}：{exc}") from exc
    if not isinstance(d, dict):
        raise RuntimeError(f"上游更新状态格式无效（应为对象）：{STATE_FILE}")
    d.setdefault("interval_sec", DEFAULT_INTERVAL)
    return d


def _save_state(d):
    os.makedirs(STATE_DIR, exist_ok=True)
    tmp = STATE_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
    os.replace(tmp, STATE_FILE)


def _http_get_json(url, timeout=10):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        if r.status == 403:
            raise RuntimeError("rate_limited")
        if r.status >= 400:
            raise RuntimeError(f"http {r.status}")
        return json.loads(r.read().decode("utf-8", errors="replace"))


def _git_ls_remote():
    try:
        out = subprocess.run(
            ["git", "ls-remote", GIT_LS_REMOTE, "refs/heads/main"],
            capture_output=True, text=True, encoding="utf-8",
            errors="replace", timeout=15,
        )
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return None
    if out.returncode != 0:
        return None
    line = (out.stdout or "").strip().splitlines()
    if not line:
        return None
    sha = line[0].split()[0]
    return {"sha": sha, "iso": None, "message": "(via git ls-remote, no timestamp)"}


def _parse_upstream_version(pyproject_text):
    """Read project.version from the upstream pyproject.toml."""
    project = re.search(
        r"(?ms)^\[project\]\s*(.*?)(?=^\[|\Z)",
        pyproject_text,
    )
    if not project:
        raise RuntimeError("upstream pyproject.toml has no [project] section")
    version = re.search(
        r"""(?m)^\s*version\s*=\s*["']([^"']+)["']\s*(?:#.*)?$""",
        project.group(1),
    )
    if not version:
        raise RuntimeError("upstream pyproject.toml has no project.version")
    return version.group(1)


def fetch_upstream_version(state):
    """Fetch the lightweight release marker, using ETag when available."""
    headers = {"User-Agent": USER_AGENT}
    etag = state.get("upstream_version_etag")
    if etag:
        headers["If-None-Match"] = etag
    req = urllib.request.Request(UPSTREAM_VERSION_URL, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=10) as response:
            text = response.read().decode("utf-8", errors="replace")
            version = _parse_upstream_version(text)
            return {
                "version": version,
                "etag": response.headers.get("ETag"),
            }
    except urllib.error.HTTPError as error:
        if error.code == 304 and state.get("last_known_version"):
            return {
                "version": state["last_known_version"],
                "etag": etag,
            }
        raise


def fetch_latest():
    """依次尝试 GitHub API → git ls-remote；返回 dict 或抛 RuntimeError。"""
    last_err = None
    for url in ENDPOINTS:
        try:
            data = _http_get_json(url)
        except RuntimeError as e:
            last_err = e
            continue
        except (urllib.error.URLError, OSError) as e:
            last_err = e
            continue
        if isinstance(data, list) and data:
            c = data[0]
            sha = c.get("sha")
            commit = c.get("commit", {})
            ts = commit.get("author", {}).get("date") or commit.get("committer", {}).get("date")
            msg = (commit.get("message") or "").split("\n", 1)[0]
            return {"sha": sha, "iso": ts, "message": msg}
    g = _git_ls_remote()
    if g:
        return g
    raise RuntimeError(last_err or "all probes failed")


def cmd_check(args):
    # 真实 CLI 默认 all（双 feed）；直接调 cmd_check 的旧调用点（无 source 属性）
    # 退回 core 单源，保证既有 state 语义与回归测试不变、且不触发自仓网络探测。
    source = getattr(args, "source", "core") or "core"
    state = _load_state()
    interval = state.get("interval_sec", DEFAULT_INTERVAL)
    last_check = state.get("last_check_epoch", 0) or 0
    if not args.now and (_now() - last_check) < interval:
        pending = _pending_by_source(state, source)
        if pending:
            for src, sha in pending:
                label = SOURCE_LABEL[src]
                print(f"[{label}] 更新待评估：{sha}；"
                      f"评估完成后使用 acknowledge --source {src} --sha {sha}")
            return 1
        print(f"距上次检查仅 {_fmt(_now() - last_check)}，未到间隔 ({interval}s)，跳过")
        print("如需立即检查，加 --now")
        return 0
    if source == "all":
        return _do_check_all(state)
    if source == "self":
        print(f"[SELF_REPO] {SELF_REPO}")
        return _do_check_self(state, strict=True)
    print(f"[CORE_REPO] {CORE_REPO}")
    return _do_check(state)


def _pending_by_source(state, source):
    """间隔内持续提示：返回 [(源, pending_sha)]，按源分键读取。"""
    wanted = SOURCES if source == "all" else (source,)
    out = []
    for src in wanted:
        view = _source_view(state, src)
        sha = view.get("pending_sha")
        if sha:
            out.append((src, sha))
    return out


def _self_fail(state, view, strict, msg):
    view.update({
        "last_check_epoch": _now(),
        "last_check_iso": _iso(_now()),
        "last_check_status": "network_error",
    })
    _save_state(state)
    print(f"!! [SELF_REPO] 检查失败：network_error（{msg}）")
    if not strict:
        print("   （双 feed 模式：自仓探测失败不阻断 CORE_REPO 检查；"
              "可单独重试 check-now --source self）")
    return 2


def _do_check_self(state, strict=True):
    """SELF_REPO 单源检查：比对本地 root SKILL.md version 与远端发行版本标记。

    判据 = 远端版本 != 本地版本，或远端 HEAD sha 与上次记录不同，或首次检查需核对。
    pending_sha 按源分键存于 state['sources']['self']；acknowledge 必须带 --source self。
    网络失败：strict=True 返回 2；strict=False（all 模式）仅告警、由 _do_check_all 归并，
    不阻断 core 检查（优雅降级）。
    """
    view = _source_view(state, "self")
    print(f"=== 检查本 skill 自身发行（SELF_REPO: {SELF_REPO}）===", flush=True)
    try:
        local_version = _local_self_version()
    except (OSError, RuntimeError) as e:
        print(f"!! [SELF_REPO] 无法读取本地 root SKILL.md：{e}")
        return 2 if strict else 0

    try:
        remote = fetch_self_version(view)
    except urllib.error.HTTPError as e:
        if e.code == 304 and view.get("last_known_version"):
            remote = {"version": view["last_known_version"],
                      "etag": view.get("version_etag")}
        else:
            return _self_fail(state, view, strict, f"http {e.code}")
    except (urllib.error.URLError, OSError, RuntimeError) as e:
        return _self_fail(state, view, strict, str(e))

    remote_version = remote["version"]
    head = fetch_self_head()          # best-effort，失败返回 None
    sha = head or ("version:" + remote_version)
    prev_sha = view.get("last_known_sha")
    prev_version = view.get("last_known_version")

    view.update({
        "last_check_epoch": _now(),
        "last_check_iso": _iso(_now()),
        "last_check_status": "ok",
        "local_version": local_version,
        "last_known_version": remote_version,
        "version_etag": remote.get("etag"),
        "last_known_sha": head,
        "last_known_message": f"release {remote_version}",
    })

    needs_review = (remote_version != local_version) or (head is not None and head != prev_sha)
    if "pending_sha" not in view and prev_version is None:
        needs_review = True   # 旧 state 无 self 段：首次检查先要求核对
    if needs_review:
        view["pending_sha"] = sha

    if view.get("pending_sha") != sha:
        print(f"[SELF_REPO] 已是最新：本地 {local_version} / 远端 {remote_version}（{sha[:12]}）")
        _save_state(state)
        return 0

    view["last_notified_sha"] = sha
    _save_state(state)
    print()
    print("=== [SELF_REPO] UPDATE_AVAILABLE ===", flush=True)
    print(f"  本 skill 发行仓库: {SELF_REPO}")
    print(f"  本地版本        : {local_version}")
    print(f"  远端版本        : {remote_version}")
    print(f"  远端 HEAD       : {head or '(git ls-remote 不可用，以版本标记作标识)'}")
    print(f"  待评估标识      : {sha}")
    print()
    print("  处置：这是本 skill 自身发行，不是 A2 提交；按 UPGRADING.md 跨版本流程")
    print("        人工核对远端 HEAD 与 CHANGELOG 后评估，不要整仓覆盖运行层。")
    print(f"  评估完成后：acknowledge --source self --sha {sha}")
    return 1


def _do_check_all(state):
    """双 feed 汇总：分别跑 CORE_REPO（原逻辑）与 SELF_REPO，按源打印并可区分来源。"""
    print("=== 更新检查（双 feed：SELF_REPO 本 skill 发行 + CORE_REPO A2 参照）===", flush=True)
    print()
    print(f"[CORE_REPO] ======== {CORE_REPO}（差异评估来源）========")
    core_rc = _do_check(state)
    print()
    print(f"[SELF_REPO] ======== {SELF_REPO}（本 skill 自身发行）========")
    self_rc_raw = _do_check_self(state, strict=False)
    self_skipped = self_rc_raw in (2, 3)
    self_rc = 0 if self_skipped else self_rc_raw
    print()
    print("=== 汇总（按源，可据此区分来源）===")
    print(f"  [SELF_REPO] {SELF_REPO}: "
          + ("跳过（自仓探测失败，不阻断）" if self_skipped else _rc_text(self_rc)))
    print(f"  [CORE_REPO] {CORE_REPO}: {_rc_text(core_rc)}")
    if core_rc in (2, 3):
        return core_rc
    return 1 if (core_rc == 1 or self_rc == 1) else 0


def _do_check(state):
    print("=== 检查可信 Fork 版本 ===", flush=True)
    try:
        version_info = fetch_upstream_version(state)
    except (urllib.error.URLError, OSError, RuntimeError) as e:
        msg = str(e)
        status = "network_error"
        state.update({
            "last_check_epoch": _now(),
            "last_check_iso": _iso(_now()),
            "last_check_status": status,
        })
        _save_state(state)
        print(f"!! 检查失败：{status}（{msg}）")
        return 2

    version = version_info["version"]
    known_version = state.get("last_known_version")
    print(f"上游版本：{known_version or '(无记录)'} → {version}")
    print("=== 检查可信 Fork 最新 commit ===", flush=True)
    try:
        latest = fetch_latest()
    except RuntimeError as e:
        msg = str(e)
        status = "rate_limited" if "rate_limited" in msg else "network_error"
        state.update({
            "last_check_epoch": _now(),
            "last_check_iso": _iso(_now()),
            "last_check_status": status,
        })
        _save_state(state)
        print(f"!! 检查失败：{status}（{msg}）")
        return 2 if status == "network_error" else 3

    sha = latest["sha"]
    if not sha:
        state.update({
            "last_check_epoch": _now(),
            "last_check_iso": _iso(_now()),
            "last_check_status": "network_error",
        })
        _save_state(state)
        print("!! 检查失败：上游未返回 commit SHA")
        return 2
    iso = latest.get("iso")
    msg = latest.get("message", "")
    last_known = state.get("last_known_sha")

    state.update({
        "last_check_epoch": _now(),
        "last_check_iso": _iso(_now()),
        "last_check_status": "ok",
        "last_known_version": version,
        "upstream_version_etag": version_info.get("etag"),
        "last_known_sha": sha,
        "last_known_iso": iso,
        "last_known_message": msg,
    })

    if "pending_sha" not in state or last_known != sha:
        state["pending_sha"] = sha
    if state.get("pending_sha") != sha:
        print(f"已是最新：{sha[:10]}  {msg}")
        _save_state(state)
        return 0

    state["last_notified_sha"] = sha
    _save_state(state)

    print("=== [CORE_REPO] UPDATE_AVAILABLE ===", flush=True)
    print(f"可信 Fork: {REPO}")
    print(f"  上游版本: {version}")
    print(f"  新 commit: {sha}")
    print(f"  时间    : {iso}")
    print(f"  标题    : {msg}")
    print(f"  本地最后: {last_known or '(无记录)'}")
    print()
    print("如何评估（详见 update-checker SKILL.md 和 UPGRADING.md）：")
    print("  1. 使用 diff-local 评估映射差异，不要直接 pull 或整仓覆盖运行层")
    print("  2. 逐项审阅并适配需要引入的改动，核对契约和测试")
    print("  3. 评估完成后：acknowledge --sha", sha)
    return 1


def _fetch_default_branch():
    try:
        d = _http_get_json(f"{GITHUB_API}/repos/{REPO}")
        return d.get("default_branch")
    except Exception:
        return None


def _download_upstream(dest):
    """下载上游默认分支 tar.gz 并解压；返回解压后的仓库根目录。"""
    branch = _fetch_default_branch() or "main"
    url = f"https://codeload.github.com/{REPO}/tar.gz/refs/heads/{branch}"
    tgz = os.path.join(dest, "upstream.tgz")
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=60) as r, open(tgz, "wb") as f:
            shutil.copyfileobj(r, f)
    except (urllib.error.URLError, OSError) as e:
        raise RuntimeError(f"download failed: {e}")
    try:
        with tarfile.open(tgz, "r:gz") as tf:
            # 3.12+ 显式传 filter，避免 DeprecationWarning 与路径穿越风险
            try:
                tf.extractall(dest, filter="data")
            except TypeError:
                tf.extractall(dest)
    except (tarfile.TarError, OSError) as e:
        raise RuntimeError(f"extract failed: {e}")

    for entry in sorted(os.listdir(dest)):
        cand = os.path.join(dest, entry)
        if os.path.isdir(cand) and os.path.exists(os.path.join(cand, "SKILL.md")):
            return cand
    return None


def _norm_bytes(path):
    """读文件并归一化：统一行尾 + 去 BOM。

    Windows 安装的副本通常是 CRLF，上游仓库是 LF；
    不归一化会导致几乎每个文件都被误报为"不同"。
    """
    with open(path, "rb") as f:
        d = f.read()
    return d.replace(b"\r\n", b"\n").replace(b"\r", b"\n").lstrip(b"\xef\xbb\xbf")


def _walk_files(root):
    out = {}
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in DIFF_SKIP_DIRS]
        for fn in fns:
            if fn.endswith(".pyc"):
                continue
            fp = os.path.join(dp, fn)
            out[os.path.relpath(fp, root).replace("\\", "/")] = fp
    return out


def _sha_norm(path):
    return hashlib.sha256(_norm_bytes(path)).hexdigest()


def _check_overrides(up_root):
    """对照 core-overrides/baseline.json，检测上游是否也改动了被我们覆盖的文件。

    返回 None（无覆盖层）或 (unchanged, conflict, missing, unmapped)：
      unchanged 上游未动的被覆盖文件
      conflict  [(rel, baseline_sha, upstream_sha)] 双方都改了 —— 直接覆盖会丢上游改动
      missing   上游已无此文件，且基线未声明其本来就不存在
      unmapped  本地覆盖文件没有可做哈希比较的一对一上游路径
    """
    bl = os.path.normpath(
        os.path.join(PATCH_ROOT, "..", "core-overrides", "baseline.json")
    )
    if not os.path.exists(bl):
        return None
    try:
        with open(bl, encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        return None

    unchanged, conflict, missing, unmapped = [], [], [], []
    for rel, meta in (data.get("files") or {}).items():
        mapped = meta.get("mapped_upstream")
        if isinstance(mapped, dict) and mapped:
            changed = []
            for upstream_rel, baseline_sha in mapped.items():
                upstream_path = os.path.join(up_root, upstream_rel)
                if not os.path.exists(upstream_path):
                    changed.append((upstream_rel, baseline_sha, "(missing)"))
                    continue
                now_sha = _sha_norm(upstream_path)
                if now_sha != baseline_sha:
                    changed.append((upstream_rel, baseline_sha, now_sha))
            if changed:
                conflict.append((rel, changed, "mapped"))
            else:
                unchanged.append(rel)
            continue

        base_sha = meta.get("upstream_sha256")
        cur = os.path.join(up_root, rel)
        if not os.path.exists(cur):
            if meta.get("upstream_absent"):
                unchanged.append(rel)
            else:
                missing.append(rel)
            continue
        if meta.get("upstream_absent"):
            conflict.append((rel, "(absent at baseline)", _sha_norm(cur)))
            continue
        now_sha = _sha_norm(cur)
        if base_sha and now_sha == base_sha:
            unchanged.append(rel)
        elif not base_sha:
            unmapped.append((rel, meta.get("mapping_note", "no comparable upstream path")))
        else:
            conflict.append((rel, base_sha, now_sha))
    return unchanged, conflict, missing, unmapped


def cmd_diff_local(args):
    local = args.local or LOCAL_SKILL
    if not os.path.isdir(local):
        print(f"!! 本地 skill 目录不存在：{local}", file=sys.stderr)
        return 2

    tmp = tempfile.mkdtemp(prefix="rb_upstream_")
    try:
        try:
            up = _download_upstream(tmp)
        except RuntimeError as e:
            print(f"!! 无法获取上游快照：{e}")
            return 2
        if not up:
            print("!! 上游快照解压后未找到 SKILL.md，结构可能变了")
            return 2

        u, l = _walk_files(up), _walk_files(local)
        same, diff, only_local, only_up = [], [], [], []
        for rel in sorted(set(u) | set(l)):
            if rel in u and rel in l:
                (same if _norm_bytes(u[rel]) == _norm_bytes(l[rel]) else diff).append(rel)
            elif rel in l:
                only_local.append(rel)
            else:
                only_up.append(rel)

        ov = _check_overrides(up)
        result = {
            "upstream_root": up,
            "local_root": local,
            "same": same,
            "modified": diff,
            "only_local": only_local,
            "only_upstream": only_up,
        }
        if ov:
            result["overrides_conflict"] = [c[0] for c in ov[1]]
            result["overrides_unmapped"] = [item[0] for item in ov[3]]

        if args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            print(f"本地 skill : {local}")
            print(f"上游快照   : {os.path.basename(up)}")
            print(f"（已忽略行尾差异；跳过 {', '.join(sorted(DIFF_SKIP_DIRS))}）")
            print()
            print(f"相同      : {len(same)} 个文件")
            print(f"内容不同  : {len(diff)} 个")
            for r in diff:
                print(f"   ~ {r}")
            print(f"仅上游有  : {len(only_up)} 个（本地缺失，可能是上游新增文件）")
            for r in only_up:
                print(f"   + {r}")
            print(f"仅本地有  : {len(only_local)} 个（本地增补或运行时产物）")
            for r in only_local:
                print(f"   - {r}")
            print()

            if ov:
                unchanged, conflict, missing, unmapped = ov
                print("=== 覆盖层冲突检查（core-overrides/baseline.json）===")
                if conflict:
                    print(f"  !! 上游改动了 {len(conflict)} 个被我们覆盖的文件 —— 直接覆盖会丢上游改动：")
                    for rel, b, c in conflict:
                        print(f"     {rel}")
                        if c == "mapped":
                            for upstream_rel, old_hash, new_hash in b:
                                print(f"       {upstream_rel}: 基线={old_hash[:12]}   上游当前={new_hash[:12]}")
                        else:
                            print(f"       基线={b[:12]}   上游当前={c[:12]}")
                    print("     处置：把上游改动人工合并进 core-overrides/overrides/ 后再 apply")
                else:
                    print(f"  OK 被覆盖的 {len(unchanged)} 个文件上游均未改动，覆盖层安全")
                for rel in missing:
                    print(f"  ?? 上游已无此文件：{rel}（可能被重构删除/改名）")
                for rel, note in unmapped:
                    print(f"  -- 无一对一上游路径，未作哈希冲突判断：{rel}（{note}）")
                print()

            if not (diff or only_up):
                print("结论：本地与上游内容一致。")
            else:
                print("结论：存在差异。'仅上游有' 与 '内容不同' 中属于上游新增/修改的部分需要评估；")
                print("      '仅本地有' 与本地增强导致的 '内容不同' 属于定制，覆盖会丢失，务必逐项确认。")
            if ov and ov[1]:
                print("      !! 另有覆盖层冲突（见上），合并前不要覆盖本体。")

        return 1 if (diff or only_up) else 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def cmd_status(args):
    state = _load_state()
    print(f"  interval     : {state.get('interval_sec', DEFAULT_INTERVAL)}s ({(state.get('interval_sec', DEFAULT_INTERVAL) or DEFAULT_INTERVAL) // 86400} 天)")
    print(f"  last_check   : {state.get('last_check_iso') or '(never)'}")
    print(f"  status       : {state.get('last_check_status') or '(unknown)'}")
    print(f"  last_version : {state.get('last_known_version') or '(unknown)'}")
    print(f"  last_known   : {state.get('last_known_sha') or '(unknown)'}")
    if state.get("last_known_iso"):
        print(f"                 @ {state['last_known_iso']}")
    if state.get("last_known_message"):
        print(f"                 : {state['last_known_message']}")
    print(f"  last_notify  : {state.get('last_notified_sha') or '(never)'}")
    print(f"  pending      : {state.get('pending_sha') or '(none)'}")
    sv = state.get("sources")
    self_view = sv.get("self") if isinstance(sv, dict) else None
    if isinstance(self_view, dict) and self_view:
        print(f"  --- SELF_REPO: {SELF_REPO} ---")
        print(f"  self.local_version : {self_view.get('local_version') or '(unknown)'}")
        print(f"  self.remote_version: {self_view.get('last_known_version') or '(unknown)'}")
        print(f"  self.last_known_sha: {self_view.get('last_known_sha') or '(unknown)'}")
        print(f"  self.status        : {self_view.get('last_check_status') or '(unknown)'}")
        print(f"  self.pending       : {self_view.get('pending_sha') or '(none)'}")
    if state.get("last_check_epoch"):
        next_due = state["last_check_epoch"] + state.get("interval_sec", DEFAULT_INTERVAL)
        if _now() < next_due:
            print(f"  下次检查     : {_fmt(next_due)}（{int(next_due - _now())} 秒后）")
        else:
            print(f"  下次检查     : 已到期（任何 check 都会执行）")
    return 0


def cmd_set_interval(args):
    state = _load_state()
    state["interval_sec"] = int(args.seconds)
    _save_state(state)
    print(f"已设置 interval = {args.seconds} 秒 ({args.seconds // 86400} 天)")
    return 0


def cmd_acknowledge(args):
    # --source 是新增参数；旧调用点（无该属性）默认 core，行为与单源时代一致。
    source = getattr(args, "source", "core") or "core"
    if source == "all":
        print("!! acknowledge 必须指定单一来源：--source core 或 --source self", file=sys.stderr)
        return 2
    label = SOURCE_LABEL[source]
    state = _load_state()
    view = _source_view(state, source)
    if view.get("pending_sha") and args.sha != view["pending_sha"]:
        print(f"!! [{label}] 待评估提交为 {view['pending_sha']}，拒绝确认其他提交",
              file=sys.stderr)
        return 2
    view["last_notified_sha"] = args.sha
    if view.get("pending_sha") == args.sha:
        view["pending_sha"] = None
    _save_state(state)
    print(f"已标记 [{label}] {args.sha[:10]} 为已读，下次检查起将不再重复提醒此 commit")
    return 0


def main():
    p = argparse.ArgumentParser(description="red-book-skills 双 feed 更新检查")
    p.add_argument("action",
                   choices=["check", "check-now", "status", "diff-local", "set-interval", "acknowledge"])
    p.add_argument("--now", action="store_true",
                   help="(check 用) 忽略间隔，强制执行")
    p.add_argument("seconds", nargs="?", type=int,
                   help="(set-interval 用) 间隔秒数")
    p.add_argument("--sha", help="(acknowledge 用) 标记的 commit sha")
    p.add_argument("--source", choices=["core", "self", "all"], default=None,
                   help="(check/check-now/acknowledge 用) 更新源；"
                        "默认 check=all(双 feed)、acknowledge=core")
    p.add_argument("--local", help="(diff-local 用) 指定本地运行目录，默认 bundled runtime")
    p.add_argument("--json", action="store_true", help="(diff-local 用) 输出 JSON")
    args = p.parse_args()

    if args.action == "check":
        if args.source is None:
            args.source = "all"
        return cmd_check(args)
    if args.action == "check-now":
        args.now = True
        if args.source is None:
            args.source = "all"
        return cmd_check(args)
    if args.action == "status":
        return cmd_status(args)
    if args.action == "diff-local":
        # 单源语义：只下载 CORE_REPO(A2) 快照比对 bundled runtime，不掺入 self feed
        return cmd_diff_local(args)
    if args.action == "set-interval":
        if not args.seconds:
            print("!! set-interval 需要秒数参数", file=sys.stderr)
            return 2
        return cmd_set_interval(args)
    if args.action == "acknowledge":
        if not args.sha:
            print("!! acknowledge 需要 --sha", file=sys.stderr)
            return 2
        if args.source is None:
            args.source = "core"
        if args.source == "all":
            print("!! acknowledge 必须指定单一来源：--source core 或 --source self",
                  file=sys.stderr)
            return 2
        return cmd_acknowledge(args)
    return 2


if __name__ == "__main__":
    try:
        sys.exit(main())
    except RuntimeError as exc:
        print(f"!! {exc}", file=sys.stderr)
        sys.exit(2)
