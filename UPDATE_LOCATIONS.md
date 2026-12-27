# 运行目录与更新来源

运行代码随本仓库分发；A2 Fork 是独立、可选的评估来源。不要把运行位置、仓库地址和
上游参考地址混为一谈。

| 用途 | 地址或路径 |
| --- | --- |
| 可信参考 Fork | `https://github.com/Gitfork300/xiaohongshu-skills-A2` |
| 本 Patch/独立 Skill 仓库 | `https://github.com/Gitfork300/red-book-skills-patches` |
| 当前工作区 | `<repo-root>/` |
| 随仓库分发的运行代码 | `<repo-root>/runtime/` |
| 本地 Python 虚拟环境 | `<repo-root>/.venv/` |
| apply 前备份 | `<workspace>/_skill-backup/core-overrides-preapply/` |
| 业务工作区（运营内容） | `C:\xhs`（2026-11-02 起；含 `.workbuddy/memory` + `xhs_publish/`） |

## 更新运行代码

1. 把 A2 `main` 快照下载到临时目录，仅作差异评估。
2. 依照 [`UPGRADING.md`](./UPGRADING.md) 复核模块行为与安全约束。
3. 选择性移植已批准的修改到 `core-overrides/overrides/` 或 runtime 的其他独立文件。
4. 执行 `apply_overrides.py apply`、`verify`、本地测试和 `ensure_compatible.py --refresh`。
5. 更新 baseline/mapping 与修改记录；不要把 A2 快照直接作为运行层。

A2 与当前 Windows 兼容脚本布局不同。不得对 A2 快照运行旧布局的 `rebase --from`、
`post_sync_check.py --upstream`，也不得目录级覆盖。

## 本机状态和账号

`runtime/config/accounts.json`、`runtime/tmp/`、各 patch `state/`、Chrome 登录态、
稿件及日志均为本机数据。它们不属于公开仓库内容。安装脚本不会创建账号、Cookie、
浏览器 Profile 或业务状态。

## 业务内容与规范内容边界（补充）

- Skill 内的 `topics/` 与各 patch 规则是**强制规范**（含分组概述与分组规范数据），属于版本内容。
- `C:/xhs` 下每日生成的待分发结果、发布进度、运行日志与中间文件是**业务内容**，不回写 skill。

## 部署形态与必须随包带走的记录（2026-11-07）

维护方把**本机目录手工复制**到 Git 处发布，所以本机目录不一定是 Git 仓库（实测无 `.git`），
但下面这些**必须写在本目录内**才会随包走；只写在业务工作区或聊天记录里等于没记录：

| 类别 | 文件 | 说明 |
| --- | --- | --- |
| 版本与变更 | `SKILL.md`（`metadata.version`）、`CHANGELOG.md`、各 patch `META.json` / `SKILL.md`、`INDEX.md` 版本列 | 四处版本号必须一致，`check_patch_versions.py` 会判 |
| 交接 | `HANDOVER.md`（静态基线）、`HANDOVER_WEEKLY.md`（按周滚动）、`HANDOVER_BASELINE.md` | 改受管文件后必须重跑 `gen_handover_baseline.py`；逐周排期与顺延只写周台账 |
| 流程 | `UPGRADING.md`、`INSTALL.md`、`HELP.md`、本文件 | 含「手工复制到 Git 处」双场景门禁清单 |
| 规则 | `topics/`（脱敏版） | 工作区运行版另存 `C:/xhs/.workbuddy/memory/topics/`，不得把真实端口写回 |
| 代码与用例 | `runtime/`、`core-overrides/overrides/`、`tools/`、`tests/` | 改动须跑 doctor + unittest |
| 开发端待办 | `DEV_BACKLOG.md` | 大需求登记册，随包给开发端认领；**批次列与 `HANDOVER_WEEKLY.md` 互引**；`CHANGELOG.md`「已知未修」段须留指针 |

本机**不随包且必须保留**：`.venv/`、`*/state/*.json`（含 `core-overrides/state/applied.json`）、
`runtime/config/`、`runtime/tmp/`。业务工作区 `C:/xhs` 内的复核报告、日志、备份快照**不会被复制**，
需要留档的结论请写进上表文件。Github 推送状态一律用 `git ls-remote` 实测，不能用本机 `git status` 推断。

## 生产端 / 开发端分工（2026-11-07 用户裁定）

> 原话：「你是生产端，可随时修改简单需求，避免生产停止。大需求可以登记在册。等开发端解决。」

- **运行方 AI = 生产端**：文档口径、规则副本、简单脚本修正、门禁参数等**随时可改**，
  判据是「不停止生产、改动可回滚、跑得过 `doctor.py`」，不必等确认。
- **大需求 = 登记在册**：涉及架构 / 代码接口 / 门禁行为的需求（双 feed 更新检查器、
  状态快照扩项、给 skill `topics/` 加体量校验等）**不擅自实施**，
  登记到 `DEV_BACKLOG.md`（业务工作区另有 `_SKILL_OPT_BACKLOG.md` 历史册），
  每条写清现象 / 证据 / 当前规避 / 建议方案 / 验证方式，等开发端排期。
- **登记不等于搁置**：登记项须在 `CHANGELOG.md`「已知未修」段留指针，
  避免 `doctor.py` 全绿被误读为无风险；📋 标记的是**待使用方拍板**项，不是开发端排期项。
- 单篇超字符上限时按 `DOC_LAYOUT.md` 第四节**拆分**并留可追溯引用，不靠调上限或豁免绕过。
- **按周管理（2026-11-07 追加裁定）**：handover 的滚动部分走 `HANDOVER_WEEKLY.md`，
  开发端**每周只领一个批次**（默认 ≤2 项）；周一开盘、周末收口由生产端维护当周段，
  顺延与批次调整必须留痕；📋 待拍板项拍板前不排周、不改行为。
