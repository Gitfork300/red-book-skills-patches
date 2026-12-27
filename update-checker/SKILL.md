---
name: update-checker
system: shared
version: 1.5.1
description: "双 feed 更新检查：SELF_REPO 监控本 skill 自身发行版本、CORE_REPO 监控 A2 Fork main 提交并持续提示待评估更新，含 diff-local 映射差异与覆盖冲突；不自动合并。触发词：检查上游更新、评估 A2、diff-local、检查本 skill 新版本。"
patch_for: red-book-skills
applies_to_main_version: ">=0.1.0"
priority: 5
author: Project maintainers
created: 2026-09-04
---

# update-checker

> Patch：定期检查可信上游 Fork `Gitfork300/xiaohongshu-skills-A2` 是否有更新。
> 适用范围：本仓库随附的独立 runtime。

## 为什么需要

- A2 Fork 采用与当前 Windows 兼容运行层不同的项目结构。更新只作为参照源；脚本改动需先做适配评估，不能整仓替换。
- 更新检查让用户**及时**知道何时需要评估和选择性合并。
- agent 不主动检查会"忘了"，必须由脚本定时跑。
- 不能自动合并——更新可能引入不兼容变更，必须人工决策。

## 加载方式

主 skill 顶部 `Loaded patches` 段会引用本 patch。
本 patch 自包含 `helpers/update_check.py`，可直接调用。

## 触发方式

### 1. 周期自动化（推荐）

由 WorkBuddy 自动化每周触发（已注册，cron 详见 `../.workbuddy/automations/`）。
自动化 prompt 调用本 patch 的 helper（见下）。

### 2. 手工触发

```bash
# 距上次检查 >= 间隔才执行（默认 --source all：SELF_REPO + CORE_REPO 双 feed）
python <patch>/helpers/update_check.py check

# 强制立即检查（忽略间隔）
python <patch>/helpers/update_check.py check-now

# 只看单一来源（退出码与提示只反映该源）
python <patch>/helpers/update_check.py check-now --source self
python <patch>/helpers/update_check.py check-now --source core

# 查看状态
python <patch>/helpers/update_check.py status

# 内容级对比：拉上游快照，逐文件比对本地 skill（忽略行尾/BOM 假阳性）
python <patch>/helpers/update_check.py diff-local

# 对比结果打 JSON（供自动化/脚本消费）
python <patch>/helpers/update_check.py diff-local --json

# 调整检查间隔（默认 604800 = 7 天；当前 432000 = 5 天）
# ⚠️ 间隔必须显著小于触发周期（automation 每周五 10:00 = 7 天），
#    否则「距上次 < 间隔」时 check 会静默 exit 0，检查被跳过且看不出来
python <patch>/helpers/update_check.py set-interval 432000

# 标记已读（避免重复提醒；默认 core）
python <patch>/helpers/update_check.py acknowledge --sha <commit-sha>
# 自仓发行更新必须显式指定来源
python <patch>/helpers/update_check.py acknowledge --source self --sha <commit-sha>
```

### 为什么需要 `diff-local`

只订阅 commit sha 只能回答"上游动没动"，回答不了"这次改动会不会砸到我的本地定制"。
本地 bundled runtime 随 Patch 分发，且包含若干本地增强
（发布按钮三级重试、Windows 沙箱下 Chrome 脱离 job object、发布间隔记录等）。
`diff-local` 下载上游 tarball 做内容级比对，输出四类结果：

| 分类 | 含义 | 处置 |
| --- | --- | --- |
| 相同 | 双方一致 | 无需动作 |
| 内容不同 | 本地定制 或 上游已改 | **逐项 diff 判断**，不能整体覆盖 |
| 仅上游有 | 上游新增文件 | 评估是否引入 |
| 仅本地有 | 本地增强、bundled runtime 文件或运行时产物 | 保留；仅清理确认无用的运行时产物 |

**必须忽略行尾差异**：Windows 副本是 CRLF、上游是 LF，不归一化会导致
几乎所有文件被误报为"不同"。脚本已内置归一化（统一行尾 + 去 BOM），
并跳过 `.venv`/`tmp`/`__pycache__`/`.pytest_cache` 等运行时目录。

## 行为规范

### 检测源（双 feed）

- `SELF_REPO`：拉 `Gitfork300/red-book-skills-patches/main/SKILL.md`（ETag 缓存）读
  frontmatter `version`，与本地 root `SKILL.md` 的 `metadata.version` 比对；再用
  `git ls-remote ... refs/heads/main` 取 HEAD 作待评估标识（best-effort，失败不阻断）。
- `CORE_REPO`：先读可信 Fork `pyproject.toml` 的版本号，再按以下顺序查询 `main`
  最新 commit；即使版本号未变也检查提交：

1. `https://api.github.com/repos/Gitfork300/xiaohongshu-skills-A2/commits?per_page=1&sha=main`
2. `git ls-remote https://github.com/Gitfork300/xiaohongshu-skills-A2.git refs/heads/main`（仅当 git 可用）

### 状态文件

`state/update_state.json`：

```json
{
  "last_check_epoch": 1725450000,
  "last_check_iso": "2026-09-04T16:54:55+08:00",
  "last_check_status": "ok | network_error | rate_limited",
  "last_known_version": "0.1.0",
  "upstream_version_etag": "W/...",
  "last_known_sha": "abc123...",
  "last_known_iso": "2026-09-01T10:00:00+08:00",
  "last_known_message": "fix: ...",
  "last_notified_sha": "abc123...",
  "interval_sec": 604800
}
```

版本号取自可信 Fork `pyproject.toml` 的 `[project].version`。每次到期检查只探测该
小文件，并使用 HTTP ETag；若版本与状态文件相同（包括服务端返回 304），就记录本次
检查时间并继续查询 commit；不修改版本号的上游提交也会提示评估。新提交保存在
`pending_sha`，直到经评估移植或记录不适用后使用 `acknowledge --sha` 确认。
旧版状态只记录已发现提交，不能证明已评估；升级后首次检查会要求核对当前提交。
状态文件损坏时检查会报错退出，不会静默重置待处理记录。

`SELF_REPO` 的状态**单独**记在 `sources.self`（`pending_sha` / `last_known_version` /
`last_known_sha` / `local_version` / `version_etag` / `last_check_status`），不与顶层
`CORE_REPO` 键混用；`status` 会附带打印该段。两个源的 `pending_sha` 各自独立，
`acknowledge --source` 只清对应源的待评估记录。

### 退出码

| 退出码 | 含义 |
| --- | --- |
| 0 | 无需检查（距上次 < 间隔）/ 已是最新 / `diff-local` 判定本地与上游完全一致 |
| 1 | 有可用更新；或 `diff-local` 检出差异（**注意：有本地定制时属正常**） |
| 2 | 网络错误（已写入 state.last_check_status=network_error）；`diff-local` 下载/解压失败或本地目录不存在 |
| 3 | API 限流（已写入 state.last_check_status=rate_limited） |

`--source all` 时：任一源有更新返回 1；CORE_REPO 网络/限流返回 2/3；SELF_REPO
探测失败仅告警、不阻断（汇总标「跳过」）。单源模式返回的码只反映该源。

### 重要原则

- **只读**：本脚本从不修改 bundled runtime 或 patch 文件（`diff-local` 也仅在系统临时目录解压）
- **不自动合并**：检测到更新只通知，不动手
- **持续提示**：待评估提交未确认时，`check` 在检查间隔内也返回 1；不得把已发现当成已移植。
- **优雅降级**：无网/限流时退出 2/3，不影响其他流程
- **`diff-local` 退出码 1 不等于有问题**：只要本地有定制，退出码必然是 1；应看清单内容而非退出码
- **两个来源互不混淆**：`SELF_REPO` 是本 skill 自身发行、`CORE_REPO` 是 A2 上游参照；
  提示与 `pending_sha` 都按源分键，不把 A2 提交误判为本 skill 发行（也不反过来）。
- **`CORE_REPO` 提交优先**：到期检查 A2 `main` 的 commit，即使版本号未变也不会漏掉改动。
- **自仓探测优雅降级**：双 feed 模式下自仓无网/远端缺文件只告警，不阻断 A2 检查。
- **只合并审核通过的改动**：非覆盖文件按需逐文件同步；覆盖文件先合并到 `core-overrides/overrides/` 再 apply，禁止整目录覆盖。

## 监控范围边界（v1.5.1 增补；2026-11-16 DEV-01 改为双 feed）

**本 patch 现在有两个互不混淆的更新源**（`--source` 可单独查看）：

| 源 | 仓库 | 用途 | 判据 |
| --- | --- | --- | --- |
| `SELF_REPO` | `Gitfork300/red-book-skills-patches` | **本 skill 自身发行版本** | root `SKILL.md` 的 `metadata.version` vs 远端 `main` 的 `SKILL.md` 版本标记（raw + ETag），辅以 `git ls-remote` HEAD |
| `CORE_REPO` | `Gitfork300/xiaohongshu-skills-A2` | A2 上游差异评估（原有） | `pyproject.toml` 版本 + `main` 最新 commit |

- `check` / `check-now` **默认 `--source all`**：两源分别检查，输出按 `[SELF_REPO]` /
  `[CORE_REPO]` 分区并给出「汇总（按源）」，任一源有更新即 exit 1；可用
  `--source core|self` 单跑一源，退出码与提示只反映该源。
- `pending_sha` **按源分键**：`CORE_REPO` 沿用 `state/update_state.json` 顶层键
  （向后兼容旧 state），`SELF_REPO` 存 `sources.self.pending_sha`。
  `acknowledge` 必须带 `--source core|self`（默认 core）；`--source all` 会被拒绝。
- **`diff-local` 保持单源语义**：只下载 `CORE_REPO`(A2) 快照比对 bundled runtime，
  不掺入自仓 feed。自仓更新不走 diff-local，按 `UPGRADING.md` 跨版本流程人工核对
  CHANGELOG / 远端 HEAD 后评估，不要整仓覆盖运行层。
- 自仓探测失败（无网 / 远端无该文件）在双 feed 模式下**优雅降级**：仅告警、不阻断
  CORE_REPO 检查；单独 `--source self` 时返回 2。
- 本机目录仍是**逐文件复制的部署形态**（通常无 `.git`）；自仓 feed 只读远端
  raw 文件与 `git ls-remote`，不要求本机有 remote。

> 事件背景：1.3.0 → 1.3.9 的 9 个版本全部发在本仓库 main，而旧版 `update_check.py`
> 固定只读 A2（基线 2026-05-23），期间零提示，最终靠人工拉取才发现。DEV-01 起
> `check` 默认双 feed，自仓新版本会像 A2 一样持续提示待评估。

## 与主 skill 的冲突点

- **无**。本 patch 只读取 Fork 的 GitHub API/codeload 和本地 bundled runtime；`diff-local` 仅在临时目录解压，不改写本地文件。

## 配合使用（更新发现后如何合并）

1. 看到 `UPDATE_AVAILABLE` 提示后，先跑 `diff-local` 看清**上游到底改了哪些文件**，
   再对比 `state/update_state.json` 中的 `last_known_message`
2. 决策：
   - **更新影响小**（仅文档/示例）→ 逐个审核并同步批准的文件
   - **更新影响 patch 范围** → 查 `patches/*/META.json` 的 `applies_to_main_version` 是否还满足
   - **更新含 BREAKING**（如 `scripts/cdp_publish.py` 改了关键签名）→ 暂停使用，联系 patch 作者适配
3. **切勿整体覆盖本地 runtime**：它与 A2 架构不同，覆盖即破坏接口；仅移植审核批准的功能
4. 合并完成后执行 `acknowledge --sha <新 sha>`（默认 core）；若确认的是自仓发行，
   须用 `acknowledge --source self --sha <新 sha>`，避免重复提醒
5. 复核：再跑一次 `diff-local`，确认只剩预期中的定制差异

### 已知本地增强（截至 2026-09-12）

| 文件 | 本地改动 | 若被覆盖的后果 |
| --- | --- | --- |
| `scripts/cdp_publish.py` | 发布按钮三级激活重试（组件事件 → 真实鼠标 → 键盘 Enter） | 发布按钮被 Creator Center 换监听后静默失败 |
| `scripts/chrome_launcher.py` | Windows 下 Chrome 脱离 job object（`CREATE_BREAKAWAY_FROM_JOB` 等） | 启动器退出后 <PORT_COMMENT> 端口约 5 秒内死掉 |
| `scripts/publish_pipeline.py` | 接入 `publish-interval-guard`，发布成功后写间隔记录 | 批量发布时间隔守卫查不到记录，误判可立即发布 |
| `SKILL.md` | 合并各 patch 规则（封面规范/写作规范/间隔/时效地域/用词） | 所有 patch 规则失效 |

## 修改记录

- 2026-11-16 (DEV-01 / W48) 实现 `SELF_REPO` / `CORE_REPO` 双 feed：`check` 默认
  `--source all`，state 按源分键 `pending_sha`，`acknowledge --source` 按源确认，
  `diff-local` 保持单源；新增 `tests/test_update_checker_dual_feed.py`（两个 mock remote）。
  仅脚本与文档行为变更，**未升版本号**。
- v1.5.1 (2026-11-07) 增「监控范围边界」：明确只监控 A2 Fork、不监控本仓库自身发行版本；
  补人工 `git ls-remote` 核对口径与开工清单要求。仅文档澄清，不改脚本行为。
- v1.5.0 (2026-11-06) 每次到期检查 main 提交；未确认的更新持续提示，避免版本号未变或仅已发现导致漏移植。
- v1.4.1 (2026-11-06) 更新提示禁止直接 pull 和覆盖运行层，要求逐项评估移植。
- v1.4.0 (2026-10-08) 增加 A2 `pyproject.toml` 项目版本探测和 ETag 缓存；版本未变时跳过 commit 查询。
- v1.3.0 (2026-10-08) 更新可信源为 `Gitfork300/xiaohongshu-skills-A2`；说明该项目结构不同，只能经评估适配，不得整仓替换。
- v1.2.0 (2026-10-08) 更新检查源切换为用户维护的 Fork，并明确只通知、不拉取；上游变更须评估后选择性合并。
- v1.1.0 (2026-09-12) 新增 `diff-local` 子命令：拉上游快照做内容级对比，
  内置行尾/BOM 归一化，输出四分类差异；补记本地增强清单
- v1.0.0 (2026-09-04) 初版
