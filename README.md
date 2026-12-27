# red-book-skills-patches

[![Python tests](https://github.com/Gitfork300/red-book-skills-patches/actions/workflows/python-app.yml/badge.svg)](https://github.com/Gitfork300/red-book-skills-patches/actions/workflows/python-app.yml)

面向小红书内容发布与互动流程的独立 Skill 集合，包含随仓库分发的 Windows 兼容运行层、可组合规则 Patch、预检工具和本机状态保护。仓库首页由本 README 提供。

本仓库自包含运行所需代码，不依赖同级安装另一份主 Skill。日常运行不需要访问 GitHub；浏览器自动化需要本机安装 Chrome 或 Chromium。

## 最新更新

**1.3.26（2026-12-27）**：环境自检现在会验证本机发布/评论端口、昵称和三个浏览器 Profile；旧版动态任务树已明确标为历史规则。
首次配置步骤见 [`helpenvo.md`](./helpenvo.md)，完整变更见 [`CHANGELOG.md`](./CHANGELOG.md)。

## 功能概览

- **独立运行**：发布执行代码和参考文档位于 [`runtime/`](./runtime/)，由本仓库统一维护。
- **规则分层**：发布、评论及共用基座各自维护；Patch 清单、版本和加载顺序见 [`INDEX.md`](./INDEX.md)。
- **发布前守卫**：提供稿件预检、用词与时效规则、重复内容检查和运行状态保护。
- **可审查升级**：可信参考来源为 [`Gitfork300/xiaohongshu-skills-A2`](https://github.com/Gitfork300/xiaohongshu-skills-A2)；发现更新后评估并移植适用的 core 改动，它不是运行依赖。
- **隐私优先**：Cookie、账号配置、浏览器 Profile、稿件及运行状态属于本机数据，不应提交或跨设备复制。

## 环境要求

- Windows PowerShell（本仓库主要运行环境）
- Python 3.10 或更新版本
- 本机安装 Chrome 或 Chromium
- 网络连接仅在安装 Python 依赖或主动检查参考源更新时需要
- Git 及完整 Git 仓库（公开发布检查需要）

Python 直接依赖为 `requests`、`websockets`、`opencv-python` 和 `Pillow`，由仓库脚本安装到本地 `.venv/`。
这是 Skill 专用的本机环境，首次安装后日常升级不得修改；维护方可更新新安装使用的环境方案。
详情见 [`RUNTIME_SETUP.md`](./RUNTIME_SETUP.md#虚拟环境的来源与维护)。

## 快速开始

```powershell
git clone https://github.com/Gitfork300/red-book-skills-patches.git
Set-Location red-book-skills-patches
py -3 tools\setup_runtime.py
.\.venv\Scripts\python.exe tools\diagnose_install.py
if ($LASTEXITCODE -ne 0) { throw "宿主路径不兼容；按黑窗提示先完成 Skill 修复。" }
.\.venv\Scripts\python.exe tools\init_runtime.py
$workspace = if ($env:XHS_WORKSPACE) { $env:XHS_WORKSPACE } else { "C:\xhs" }
$memory = Join-Path $workspace ".workbuddy\memory"
if (-not (Test-Path $memory)) {
    .\.venv\Scripts\python.exe tools\init_workspace.py --workspace $workspace
    if ($LASTEXITCODE -ne 0) { throw "工作区初始化失败；保留现有内容并检查错误。" }
} else {
    Write-Host "检测到已有 memory 目录，跳过初始化并保留现有内容。"
}
```

每台机器默认使用自己的本地 `C:\xhs`，可用 `XHS_WORKSPACE` 改成本机其他目录；不要复制其他机器的状态、账号或登录态。
`ensure_compatible.py` 会在首次安装/升级时补齐本机非敏感案例，不覆盖已存在文件。首次业务操作前按自检完成准备，
并在可见浏览器中扫描二维码登录自己的账号。
安装诊断从脚本实际所在目录识别 WorkBuddy/Doubao 等技能目录；发现与当前路径约定不匹配时会停止写入并在黑窗输出企业 AI 修复提示词。
本机运行配置和覆盖安装流程见 [`helpenvo.md`](./helpenvo.md)。
已知安装、环境及故障修复指引见 [`help/README.md`](./help/README.md)。

完成 [`helpenvo.md`](./helpenvo.md) 第 3 节的本机配置后，再运行完整配置与环境检查：

```powershell
.\.venv\Scripts\python.exe runtime\scripts\local_values.py
if ($LASTEXITCODE -ne 0) { throw "本机运行配置无效；按帮助提示修复后再继续。" }
.\.venv\Scripts\python.exe tools\check_env.py --fix-hint
```

GitHub 仓库只发布源码和规则，不包含 `.venv/`。更新已有安装时应原位更新受跟踪文件，
保留原目录中的 `.venv/`；不要先删除安装目录再重新 clone。新机器完整步骤、
已有数据保护及 `doctor` 的清理/覆盖影响见 [`INSTALL.md`](./INSTALL.md)；审查影响并通过门禁后，
按仓库根目录 [`SKILL.md`](./SKILL.md) 加载和使用本 Skill。版本与更新内容见 [`CHANGELOG.md`](./CHANGELOG.md)。
发布脚本的相对路径以 `runtime/` 为当前目录，例如：

```powershell
Set-Location runtime
..\.venv\Scripts\python.exe scripts\publish_pipeline.py --help
```

遇到兼容门禁失败、文件漂移或依赖缺失时，应先停止并排查，不要跳过检查直接运行发布流程。更多说明见 [`INSTALL.md`](./INSTALL.md)、[`RUNTIME_SETUP.md`](./RUNTIME_SETUP.md)，常见问题见 [`HELP.md`](./HELP.md)。

## 项目结构

| 路径 | 内容 |
| --- | --- |
| [`runtime/`](./runtime/) | 随仓库分发的独立运行层及操作参考 |
| [`core-overrides/`](./core-overrides/) | 运行层受管覆盖文件及应用、验证工具 |
| 各 Patch 目录 | 专项规则、辅助脚本、版本元数据和状态说明 |
| [`tools/`](./tools/) | 安装、兼容性、文档、版本与发布安全检查 |
| [`workspace_examples/`](./workspace_examples/) | 首次准备和简易草稿案例模板（安装时复制到本机工作区） |
| [`tests/`](./tests/) | 自动化回归测试 |

## 维护与验证

安装依赖后，先审查 [`INSTALL.md`](./INSTALL.md) 中的 dry-run 和现存修改，再在仓库根目录执行：

```powershell
.\.venv\Scripts\python.exe tools\doctor.py
```

它依次执行（先自愈、后校验）：

```powershell
.\.venv\Scripts\python.exe core-overrides\helpers\apply_overrides.py clean   # 自愈：清覆盖层编译缓存
.\.venv\Scripts\python.exe tools\check_env.py                                # 环境与变量自检（缺失仅警告）
.\.venv\Scripts\python.exe tools\ensure_compatible.py --refresh
.\.venv\Scripts\python.exe tools\post_sync_check.py                           # 内含覆盖层 verify
.\.venv\Scripts\python.exe tools\check_patch_versions.py
.\.venv\Scripts\python.exe tools\check_doc_layers.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_*.py"
.\.venv\Scripts\python.exe tools\check_public_release.py --quiet
# 随后检查 HANDOVER.md 的交接锚点及 gen_handover_baseline.py --check（均为告警项）
```

评估参考源更新时只择优合并经过检查的改动，不将上游快照直接覆盖到 `runtime/`。详细约定见 [`UPGRADING.md`](./UPGRADING.md)、[`UPDATE_LOCATIONS.md`](./UPDATE_LOCATIONS.md) 和 [`SYSTEMS.md`](./SYSTEMS.md)。

## 本机数据与安全

不要提交或公开 Cookie、账号配置、浏览器 Profile、认证响应、稿件、日志或运行时状态文件。运行前应审阅规则和脚本；平台页面、接口与政策可能变化，关键行为需在当前环境重新验证。

## 许可证

当前仓库未提供有效的许可证文件。公开复用或再分发前，请先由维护者确认适用许可。
