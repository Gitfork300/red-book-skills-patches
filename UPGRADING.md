# A2 更新评估与独立运行维护

可信参考源为 [`Gitfork300/xiaohongshu-skills-A2`](https://github.com/Gitfork300/xiaohongshu-skills-A2)。
此仓库的 `runtime/` 是可独立执行的 Windows 兼容运行层；A2 是 core 更新参考源，不是运行依赖。

## 运行边界

- 发布、登录、搜索和互动使用本仓库 `runtime/scripts/`，不要求同级安装、不要求 Git remote，
  日常运行不访问 GitHub。
- Python 直接依赖为 `requests`、`websockets`、`opencv-python` 和 `Pillow`，通过 `tools/setup_runtime.py` 安装到仓库
  `.venv/`。已安装环境在日常升级时保持不变；维护方可更新首次安装方案，但须评估既有环境兼容性。
  详见 `RUNTIME_SETUP.md`。Chrome/Chromium 由本机提供。
- `.venv/` 被 Git 忽略，因此不随提交上传到 GitHub；推送不会删除部署机器上的环境。
  日常更新部署时保留原安装目录，只更新受跟踪内容；不得清空目标目录。
  若 Skill 故障且无法安全修复，允许从可信发布源重新安装 Skill，但必须保留 `C:\xhs`，
  并按 [`helpenvo.md`](./helpenvo.md) 重建 `.venv`、重新配置和扫码登录。宿主侧计划任务与本地聊天记录不随 Skill 包迁移，
  由使用者自行备份；重装后须检查计划任务引用的 Skill 路径。
- 账号配置、登录态、Chrome Profile、稿件和运行状态均为本机数据，不进入仓库或跨设备复制。

## 故障重装与数据恢复边界

本项目的主要恢复组合是**可信发布源的最新 Skill 包 + 本机 `C:\xhs` 工作区**；两者配合可基本恢复 Skill
功能与业务工作区内容。日常升级优先原目录覆盖跟踪文件；只有故障无法安全修复时，才重建 Skill 安装目录。
重建后需在本机重新创建 `.venv`、核对本机运行配置并扫码登录；不要从其他机器复制账号、Cookie 或浏览器 Profile。

Skill 包和 `C:\xhs` 不包含宿主全局的计划任务定义及本地聊天记录；它们无法可靠地按单个 XHS Skill 拆分，
由使用者自行备份。重装后须检查并重新绑定计划任务的 Skill 路径。该流程不承诺灾难恢复或完整还原宿主应用状态。

## A2 与本地架构

A2 使用模块化 `scripts/xhs/`、`skills/` 和浏览器扩展；本地运行层依赖
`scripts/cdp_publish.py`、`scripts/publish_pipeline.py` 等兼容接口。不能把 A2 同名文件当作
本地实现直接覆盖，也不能将 A2 克隆为运行目录。

当前记录的 A2 基线：

| 项目 | 值 |
| --- | --- |
| 分支 | `main` |
| commit | `b043748282a57e347c52f517dfb59819121134ab` |
| 日期 | `2026-05-23T16:14:35Z` |
| 发布模块映射 | `scripts/xhs/publish.py`, `scripts/xhs/cdp.py`, `scripts/xhs/errors.py` |

`core-overrides/baseline.json` 仅追踪 root `SKILL.md` 和已声明的 A2 对应模块哈希。
未建立一对一映射的本地文件明确不可比较；检查结果不是可覆盖许可。

## 评估和移植步骤

1. 运行 `.\.venv\Scripts\python.exe update-checker\helpers\update_check.py check-now`
   查看 A2 `main` 最新提交；版本不变也会检查。发现新提交后运行 `diff-local` 并审查完整差异。
2. 对每个候选改动核对 A2 实际实现、本地行为、平台风险和当前测试；适用改动须适配进 core，
   明确记录采纳、保留或不适用的理由。`UPDATE_AVAILABLE` 不代表已更新。
3. 已采纳改动先合并进 `core-overrides/overrides/`；没有覆盖层的受管文件则更新 bundled `runtime/`。
4. 运行：

   ```powershell
   .\.venv\Scripts\python.exe core-overrides\helpers\apply_overrides.py apply --dry-run
   .\.venv\Scripts\python.exe core-overrides\helpers\apply_overrides.py apply
   .\.venv\Scripts\python.exe core-overrides\helpers\apply_overrides.py verify
   .\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_*.py"
   .\.venv\Scripts\python.exe tools\ensure_compatible.py --refresh
   .\.venv\Scripts\python.exe tools\check_doc_layers.py
   ```

`ensure_compatible.py` 会同时将缺失的非敏感简易案例安装到本机工作区；已有同名案例不会被升级覆盖。

5. 确认全部通过后才更新 baseline/mapping、版本与修改记录，并 acknowledge 上游 commit。

**禁止**把 A2 快照传给 `apply_overrides.py rebase --from` 或
`tools/post_sync_check.py --upstream`。这两个旧布局工具需要同路径文件；A2 不满足输入契约。
不得用整仓复制、`git pull`、`checkout` 或 `reset` 更新本地运行层。

## 已移植的 A2 改进

- 发布页 tab 定位过滤 `data-hp-kind`/`button-hp-installed` 蜜罐节点，优先使用可信绑定节点，
  并验证可见和 active 状态；仅在上传区已就绪时兼容回退。
- 明确识别 `-9130` 至 `-9140` 风控响应及相关限制消息，保留精确发布响应校验和标题回查。
- 未移植页面内 fetch/XHR/console/MutationObserver 多层 hook；当前实现直接使用 CDP Network
  响应验证，侵入性更低且发布成功判据更严格。
- 未替换现有 `run_lock.py`；本地跨平台内核锁实现避免了旧式文件锁竞态。

对应实现位于 `core-overrides/overrides/scripts/cdp_publish.py`；回归用例位于 `tests/`。

## 手工复制到 Git 处（维护方流程，2026-11-07 用户明确）

本机 skill 目录是**逐文件复制的部署形态**，通常没有 `.git`；维护方把它**手工复制**到
Git 仓库后发布。因此门禁必须按两种形态分别判定，不能一刀切：

| 形态 | 位置 | 命令 | 判据 |
| --- | --- | --- | --- |
| 本机运行 / 升级验收 | 复制包目录（无 `.git`） | `python tools/doctor.py`（内部带 `--allow-non-git`） | 跳过 tracked-path 检查，**全树内容扫描仍执行**；退出码 0/1 视为可运行 |
| Git 侧公开发布前 | 已复制到 Git 仓库（有 `.git`） | `python tools/check_public_release.py`（**不带** `--allow-non-git`） | 必须 exit 0；无 Git 时 exit 2 属正确阻断，不得加开关绕过 |

`--allow-non-git` 只给本机体检用。**复制到 Git 处后不重跑一遍严格门禁，等于没做发布安全检查。**
`doctor.py` 会在输出里标注当前部署形态，便于留痕。

### 复制到 Git 处之前必做清单

1. `python tools/doctor.py` 全绿（本机形态），并保存退出码与输出。
2. 版本号三处一致：root `SKILL.md`、各 patch 的 `META.json` / `SKILL.md`、`INDEX.md` 版本列；
   `python tools/check_patch_versions.py` 通过。
3. `python tools/gen_handover_baseline.py` 重新生成 `HANDOVER_BASELINE.md`，再跑 `--check`。
4. 更新 `CHANGELOG.md`、`HANDOVER.md` 的「远端 HEAD / 是否已推送」字段；**不要凭本机 `git status` 判断**，
   用 `git ls-remote https://github.com/Gitfork300/red-book-skills-patches.git refs/heads/main` 实测。
5. 分发文档不得出现真实端口字面量与本机账号路径（用 `<PORT_PUBLISH>` / `<PORT_COMMENT>` 占位）；
   `check_public_release.py` 的全树扫描会拦截机器专属路径。
6. 确认四类本机文件**不随包、且在本机保留**：`.venv/`、`*/state/*.json`（含
   `core-overrides/state/applied.json`，丢失会引发假 `DRIFTED`）、`runtime/config/`、`runtime/tmp/`。
7. 把 `topics/` 的现行规则合并回业务工作区 `.workbuddy/memory/topics/`（工作区保留真实端口）；
   两份副本不一致时以 Skill 的现行规则为准，但本机专属信息（自动化标识、快照路径）保留在工作区。
8. 在 Git 仓库内跑严格门禁与全套验证，全部通过后再提交。

### 更新检查器的监控边界（2026-11-16 DEV-01 起为双 feed）

`update-checker` 现在拆成 `SELF_REPO` / `CORE_REPO` 两个互不混淆的源：

| 源 | 仓库 | 用途 |
| --- | --- | --- |
| `SELF_REPO` | `Gitfork300/red-book-skills-patches` | 本 skill 自身发行版本（1.3.x 等发在此） |
| `CORE_REPO` | `Gitfork300/xiaohongshu-skills-A2` | A2 上游差异评估（原有） |

- `check` / `check-now` **默认 `--source all`**，两源分别提示、汇总按源分区；
  `--source core|self` 可单跑一源，`UPDATE_AVAILABLE` 标题与汇总都会标 `[SELF_REPO]` /
  `[CORE_REPO]`，不再只代表 A2。
- `SELF_REPO` 比对 root `SKILL.md` 的 `metadata.version` 与远端 `main` 的 `SKILL.md`
  版本标记（raw + ETag），辅以 `git ls-remote` HEAD；state 按源分记 `pending_sha`
  （core 顶层、self 在 `sources.self`），`acknowledge --source core|self` 分别确认。
- **`diff-local` 仍只针对 `CORE_REPO`**（单源语义）：拉 A2 快照比对 bundled runtime，
  不掺入自仓 feed。
- 自仓探测失败在双 feed 模式下优雅降级，仅告警、不阻断 A2 检查。
- 上面清单第 4 条的人工 `git ls-remote` 实测**仍然有效**：脚本提示用于「及时知道有更新」，
  跨版本影响面仍须按本文件流程人工核对 CHANGELOG / 远端 HEAD，不能凭脚本提示直接覆盖。

> 历史背景：1.3.1→1.3.9 共 9 个版本发布在自仓 main，旧版检查器固定只读 A2，期间零提示。

## 本机快照备份

`tools/backup_snapshots.py` 用于备份 bundled runtime、Patch 工作区，并将发布台账和封面二维码白名单
分开复制到业务状态快照；源码包不包含各 `state/` 目录里的 JSON。它不备份 Chrome Profile、Cookie、
账号配置或 `.git` 历史，也不备份宿主侧计划任务定义或本地聊天记录；这些由使用者自行备份。
备份写入 `C:/xhs/_skill-backup/`，
源码快照保留最近 30 份，业务状态快照不自动删除；保留策略和告警见脚本头部说明。
Local Agent Host 每日 10:00 运行此工具。备份未加密且与源数据同机，不能替代异机/离线备份。
不要把生成的快照放进技能树或提交到公开仓库。
