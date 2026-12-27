---
name: red-book-skills-patch
description: |
  独立运行的小红书发布与运营 skill。内置 Windows 兼容执行脚本、质量门禁和本地规则；
  A2 Fork 仅作为可选更新评估来源，不是运行依赖。
metadata:
  trigger: 小红书发布、登录、检索、评论、互动
  source: bundled-runtime
system: shared
version: 1.3.26
---

# red-book-skills-patch

本 skill 自包含脚本、规则、覆盖层及质量门禁；
无需同级 `red-book-skills`，运行时不访问 GitHub。可信 A2 Fork 仅供评估更新和择优
移植，A2 快照不得覆盖本地 runtime。

## 首次安装与验证

在本仓库根目录运行：

```powershell
py -3 tools\setup_runtime.py
.\.venv\Scripts\python.exe tools\diagnose_install.py
if ($LASTEXITCODE -ne 0) { throw "宿主路径不兼容；先按黑窗提示完成 Skill 修复。" }
.\.venv\Scripts\python.exe tools\init_runtime.py
$workspace = if ($env:XHS_WORKSPACE) { $env:XHS_WORKSPACE } else { "C:\xhs" }
$memory = Join-Path $workspace ".workbuddy\memory"
if (-not (Test-Path $memory)) {
    .\.venv\Scripts\python.exe tools\init_workspace.py --workspace $workspace
    if ($LASTEXITCODE -ne 0) { throw "工作区初始化失败；保留现有内容并检查错误。" }
} else {
    Write-Host "检测到已有 memory 目录，跳过初始化并保留现有内容；请人工核对 MEMORY.md。"
}
.\.venv\Scripts\python.exe tools\check_env.py --fix-hint   # 环境与变量自检（Python/venv/工作区/Chrome/端口）
```

业务工作区按机器隔离：默认是该机器自己的 `C:\xhs`，可用 `XHS_WORKSPACE` 覆盖为本机其他路径；不复制其他机器的状态、账号或登录态。若该目录不存在，`init_runtime.py` 与 `init_workspace.py` 会建立 `.state/`、规则入口和空 `xhs_publish/`；若 memory 已存在，则跳过工作区初始化并保留原数据。`ensure_compatible.py` 首次安装及升级时会把缺失的简易案例补到 `<WORKSPACE>\.workbuddy\examples\red-book-skills-patch\`，但不覆盖本机已存在的同名文件。首次发布/互动前按 `check_env.py --fix-hint` 和 `doctor.py` 的结果完成 Chrome、端口、账号、登录态等准备；按指引用可见浏览器扫描二维码登录自己的账号，未就绪时先引导用户处理，不启动业务操作。
首次初始化/升级前先运行 `tools/diagnose_install.py`：脚本从自身安装路径识别宿主；若检测到 Doubao 或其他尚未适配的目录，会阻止写入并在黑窗显示企业 AI 修复提示词，修复并通过门禁前不得继续。

先审查覆盖层 dry-run 和现存修改，再运行 `.\.venv\Scripts\python.exe tools\doctor.py`；
新机器完整流程见 [`INSTALL.md`](./INSTALL.md)。
日常更新已安装副本时须保留原安装目录和其中的 `.venv`，不得清空目标目录。
若故障无法安全修复，允许从可信发布源重装 Skill；先保留 `C:\xhs`，再按
[`helpenvo.md`](./helpenvo.md) 重建环境、重新配置并扫码登录。宿主计划任务和本地聊天记录由使用者自行备份。
最新 Skill 包与本机 `C:\xhs` 工作区组合可基本恢复；重装后检查计划任务是否仍指向正确的 Skill 路径。
`doctor.py` 先自愈再校验，一次串完环境自检、覆盖层、契约、版本登记、文档分层、
回归测试与发布安全门禁（退出码 0 全通过 / 1 仅警告 / 2 阻断）。任一步失败都必须
停止并修复；不要跳过门禁直接发布。日常只需跑 `ensure_compatible.py`（不带
`--refresh` 会复用本次会话已通过的缓存结果）；代码或规则更新后重新运行
`ensure_compatible.py --refresh`。

## Skill 规则与业务工作区

强制规则和分组概述随 Skill 保存在 `topics/`；每日排名、选题、稿件、队列、进度及发布台账属于业务数据，
应保存在当前机器的工作区或其 `.state/`，不得回写 Skill。默认工作区为本机 `C:\xhs`，可由
`XHS_WORKSPACE` 覆盖。`init_workspace.py` 只复制规则并创建空的 `xhs_publish/` 目录，不迁移旧业务结果，
也不安装工作区专用执行器；使用前需单独确认所需工具存在。

> 环境变量（`XHS_WORKSPACE`、实例端口等）未设置不会让脚本崩溃，而是**静默退化**；
> 用 `check_env.py` 能主动暴露这些缺口并给出修复命令。常见问题见 [`HELP.md`](./HELP.md)。
遇到已知安装、环境或故障排查问题时，先按关键词检索 [`help/README.md`](./help/README.md)，
读取匹配指引并运行诊断；按输出选择修复步骤，完成文档指定的验证后再恢复业务操作。

## 常见故障速查

| 现象 | 原因 | 处置 |
| --- | --- | --- |
| `ensure_compatible` 报 DRIFTED 且总是修不好 | `overrides/scripts/__pycache__/*.pyc` 被当成覆盖文件；pyc 内嵌路径与 mtime，永远对不上 | 已被 `doctor.py` / `ensure_compatible.py` 自动清理；手动：`apply_overrides.py clean` |
| 命令"失败"但看不到业务错误，输出里是 traceback | Windows 下中文 print 撞系统 ANSI 代码页 | 检查专用环境，必要时按 `RUNTIME_SETUP.md` 安全迁移 |
| `doctor.py` 的 `check_public_release` 报「无法检查 Git 已跟踪文件」 | 本机是手工复制的目录，没有 `.git` | 1.3.10 起 doctor 自动带 `--allow-non-git` 放行（全树内容扫描仍执行）；**手工复制到 Git 处后必须不带该开关重跑严格门禁**，见 `UPGRADING.md` |
| `check_doc_layers.py` 报工作区主入口不存在 | 旧版硬编码 `C:/xhs` | 已改为自动探测；如需指定：`$env:XHS_WORKSPACE="…"` |
| 环境变量缺失 / 依赖没装却"跑通了" | 脚本静默退化，没主动报缺 | 先跑 `tools\check_env.py --fix-hint` 主动暴露缺口 |
| 其他安装、变量、登录态、门禁问题 | — | 见 [`HELP.md`](./HELP.md) |

## 执行任务

每次执行前先遵守本文件、[`INDEX.md`](./INDEX.md)、[`SYSTEMS.md`](./SYSTEMS.md) 和
[`runtime/INSTRUCTIONS.md`](./runtime/INSTRUCTIONS.md) 中的发布安全、内容和核验规则。
详见 `runtime/references/`。

**触发词**：用户说「**收尾**」「**落盘**」「日终收口」= 立即执行日终收口，不等补充指令；
标准 **≤30 分钟**，带「加急」则 **≤5 分钟**。流程与清单见
[`daily-closeout-guard`](./daily-closeout-guard/SKILL.md)。

**触发即回执**（通用，适用于本 skill 所有触发词，如「启动」「收尾」）：
听到触发词时**第一句先回执** —— 「收到关键词「<原词>」，正在执行：<流程名>（<预算/模式>），
目标 <对象/日期>」，然后立即开工。回执要让对方一眼确认**识别到的词、将做的事、时间预算**；
对方可随即纠偏，未纠偏即按回执执行到底。

运行相对路径为 `scripts/...` 的脚本时，将工作目录设为 `runtime/`：

```powershell
Set-Location runtime
..\.venv\Scripts\python.exe scripts\publish_pipeline.py --help
```

底层脚本可直接使用同一虚拟环境解释器，例如：

```powershell
..\.venv\Scripts\python.exe scripts\cdp_publish.py check-login
```

本机需安装 Chrome/Chromium；登录态、账号配置、浏览器 Profile、稿件和状态文件均保留
在本机，不要提交到 GitHub 或跨设备复制。

## 依赖和更新

- Python 3.10+；直接 Python 依赖包括 `requests`、`websockets`、`opencv-python` 和 `Pillow`，由
  `tools/setup_runtime.py` 安装到仓库内 `.venv/`。
- Chrome/Chromium 是本机外部程序，不随仓库分发。
- A2 更新检查由 `update-checker` 按需访问 GitHub，发现提交后须评估并将适用改动移植至 core；发布、登录、搜索和互动不依赖 A2、
  Git remote 或网络下载代码。**DEV-01 起拆 `SELF_REPO`（本 skill 自身发行版本）/ `CORE_REPO`（A2）双 feed，`check` 默认两源都查**；跨版本影响面仍按 `UPGRADING.md` 人工核对。
- **部署形态**：本机目录是逐文件复制的部署形态（通常无 `.git`），由维护方手工复制到 Git 处发布。
  `doctor.py` 以 `--allow-non-git` 在本机体检；Git 侧发布前必须不带该开关重跑
  `tools/check_public_release.py`，且版本、交接卡、变更记录都要写在本目录内才会随包走。
- **生产端 / 开发端分工**（2026-11-07 裁定）：运行方是生产端，文档口径与简单修正随时可改、
  避免生产停止；涉及架构 / 代码接口 / 门禁行为的大需求登记到 [`DEV_BACKLOG.md`](./DEV_BACKLOG.md)
  等开发端解决。单篇超字符上限按 [`DOC_LAYOUT.md`](./DOC_LAYOUT.md) 拆分并留可追溯引用，
  不靠调上限或豁免绕过。
- 评估更新时只移植经过复核且兼容本地行为的改动，禁止整仓覆盖。
- 升级交接状态、待办清单与回滚点见 [`HANDOVER.md`](./HANDOVER.md)（静态基线）；
  **按周滚动的排期与顺延见 [`HANDOVER_WEEKLY.md`](./HANDOVER_WEEKLY.md)**，
  开发端每周只领一个批次，📋 待拍板项拍板前不排周、不改行为。
