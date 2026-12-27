# 常见问题（HELP）

> 本文件覆盖安装、变量、工作区、登录态、门禁等最常见的问题，自助排查。
> 首次环境设置、覆盖安装和保留 `C:\xhs` 的步骤见 [`helpenvo.md`](./helpenvo.md)。
> 已知问题的操作/修复指引索引见 [`help/README.md`](./help/README.md)。
> 排查前先跑一次环境自检，能定位大多数「变量未设置 / 依赖缺失」问题：

```powershell
.\.venv\Scripts\python.exe tools\check_env.py --fix-hint
```

退出码 0 = 全部就绪；1 = 有缺失（会逐项列出缺什么、怎么补）。
首次初始化前先运行 `tools\diagnose_install.py`；若 Skill 安装在 Doubao 或其他非兼容目录，黑窗会阻止写入并打印可交给企业 AI 的路径修复提示词。

---

## 一、安装与首次运行

### Q：clone 之后第一步该做什么？

按 [`INSTALL.md`](./INSTALL.md) 从 GitHub clone 完整仓库，再用系统 Python 运行 setup 创建本机 `.venv`；
确认 `.venv\Scripts\python.exe` 已生成后，才用它初始化运行环境、工作区和门禁。
GitHub 上没有 `.venv/` 是预期行为，不影响云端源码；本机首次 setup 会创建自己的环境。
不要从 VS Code 展示的 Skill 文件夹复制 `.venv`，也不要在 setup 前运行 `.venv` 内的解释器。
命令默认使用 `py -3`；若没有 Python Launcher，改用 `python tools\setup_runtime.py`：

```powershell
py -3 tools\setup_runtime.py
if ($LASTEXITCODE -ne 0) { throw "setup 失败，停止安装并检查 Python、pip 和网络" }
$SkillPython = Join-Path (Get-Location) ".venv\Scripts\python.exe"
if (-not (Test-Path $SkillPython)) { throw "未生成本机虚拟环境解释器" }
& $SkillPython --version
if ($LASTEXITCODE -ne 0) { throw "本机虚拟环境解释器无法启动" }
& $SkillPython tools\diagnose_install.py
if ($LASTEXITCODE -ne 0) { throw "宿主路径不兼容；按黑窗输出的提示词先完成 Skill 修复。" }
& $SkillPython tools\init_runtime.py
$workspace = if ($env:XHS_WORKSPACE) { $env:XHS_WORKSPACE } else { "C:\xhs" }
$memory = Join-Path $workspace ".workbuddy\memory"
if (-not (Test-Path $memory)) {
    & $SkillPython tools\init_workspace.py --workspace $workspace
    if ($LASTEXITCODE -ne 0) { throw "工作区初始化失败；检查错误并保留现有内容。" }
} else {
    Write-Host "检测到已有 memory 目录，跳过初始化，不覆盖业务记忆。"
}
& $SkillPython tools\check_env.py --fix-hint
```

`doctor.py` 会清理生成物并可能应用覆盖层，先检查 dry-run 和现有修改，再决定执行。

### Q：`doctor.py` 报 `缺少 requests`？

你用了**系统 Python** 而不是 `.venv` 里的解释器。所有脚本统一用 `.venv\Scripts\python.exe` 运行：

```powershell
.\.venv\Scripts\python.exe tools\doctor.py
```

不要用 `python tools\doctor.py`（系统 Python 没有装 `requests`）。

### Q：`doctor.py` 退出码 0 / 1 / 2 分别是什么意思？

- `0` = 全通过，可以正常使用；
- `1` = 有警告（不阻断，但要记账，比如环境变量缺失）；
- `2` = 有阻断项，**必须先修再发布**。

---

## 二、变量与工作区

### Q：`check_env.py` 报「未定位到业务工作区」？

业务工作区是守卫脚本和文档校验的依据，判定锚点是 `.workbuddy\memory\MEMORY.md`。定位顺序：

1. 环境变量 `XHS_WORKSPACE`（最高优先）
2. 硬编码 `C:\xhs`（默认，零配置）
3. 当前目录向上回溯
4. `~/WorkBuddy/` 下一层扫描

修复（任选其一）：

```powershell
# 方式 A：把业务工作区放到默认位置 C:\xhs
# 方式 B：用环境变量指向你的实际位置
$env:XHS_WORKSPACE = "D:\your-workspace"
```

### Q：端口占位符 `<PORT_PUBLISH>` / `<PORT_COMMENT>` 是什么？

它们是公开规则文档中的**脱敏占位符**，不是可直接输入命令的字面量。使用命令时，将占位符替换为本机对应 Chrome/CDP 实例实际监听的端口；不要把本机端口写回 Skill 文档或提交到仓库。

| 占位符 | 对应实例 | 自检变量 |
| --- | --- | --- |
| `<PORT_PUBLISH>` | 发布实例 | `XHS_CDP_PORT_PUBLISH` |
| `<PORT_COMMENT>` | 评论实例 | `XHS_CDP_PORT_COMMENT` |

这两个环境变量供 `check_env.py` 显示本机期望值；它们**不会自动改写所有运行脚本或 Chrome 启动配置**。
运行时仍以实际启动的浏览器端口和对应命令的 `--port` 参数为准。若使用非默认端口，先在本机 Chrome 启动配置中设置，再将该值传给支持 `--port` 的命令并运行环境自检；不要仅设置自检变量后就假定已完成重配置。

### Q：`doctor.py` 报 `check_public_release` FAIL「无法检查 Git 已跟踪文件」？

本机 skill 目录常是**逐文件复制**出来的，没有 `.git`；门禁的 tracked-path 检查依赖 `git ls-files`，
没有仓库就会失败。1.3.10 起 `doctor.py` 自动带 `--allow-non-git`：跳过 tracked-path 检查，
但**全树内容扫描（凭据、机器专属路径）照常执行**，体检结论会标注「复制包（无 .git）」。

手工调用时：

```powershell
.\.venv\Scripts\python.exe tools\check_public_release.py --allow-non-git   # 仅本机
```

**把目录复制到 Git 处发布之前，必须不带该开关重跑一次**（`python tools\check_public_release.py`），
此时无 `.git` 返回 exit 2 是正确阻断，不要加开关绕过。详见 `UPGRADING.md`「手工复制到 Git 处」。
另外：`update-checker` 不检查本 skill 自身仓库的新版本，升级前需人工 `git ls-remote` 核对。

### Q：换机器 / 换位置后怎么保证行为一致？

全新工作区运行 `tools\init_workspace.py`，已有业务资料须逐项核对后安全迁移；
不要整目录复制。首次安装/升级运行 `tools\ensure_compatible.py` 会补齐本机非敏感简易案例，但不覆盖同名文件。
首次登录使用可见浏览器扫描二维码登录使用者自己的账号；凭据、锁和浏览器 Profile 禁止跨设备复制；
历史台账如需延续，须先停发布进程并核对冲突。

---

## 三、登录态与账号

### Q：发布/评论提示 461 全败？

HTTP 461 + body `{"code":0,...}` = **creator 登录态失效**（不是风控、不是稿件问题）。

排查：删 `runtime\tmp\login_status_cache.json` 后跑 `check-login`，若导航落到 `/login` 即确诊。恢复：起 `login` 开二维码页 → 扫码 → 续跑。UI 显示"已登录"可能是缓存假象，以 `check-login` 落点为准。

### Q：账号配置、Cookie 应该放在哪？

一律放本机（`runtime/config/`、`runtime/tmp/`、各 patch 的 `state/`），**不要提交到 Git、不要跨设备复制**。每台电脑独立登录。

---

## 四、门禁与规则

### Q：`ensure_compatible` 一直报 DRIFTED 修不好？

大概率是 `__pycache__/*.pyc` 被当成覆盖文件（pyc 内嵌路径与 mtime，永远对不上）。`doctor.py` 已自动清理；手动处理：

```powershell
.\.venv\Scripts\python.exe core-overrides\helpers\apply_overrides.py clean
```

### Q：`check_doc_layers.py` 报「工作区主入口不存在」？

见「二、变量与工作区」。旧版曾硬编码路径，现版已自动探测；仍失败就设 `XHS_WORKSPACE` 再跑。

### Q：中文打印变成乱码 / traceback？

Windows 下中文 print 可能撞系统 ANSI 代码页。先检查专用 `.venv` 和 `sitecustomize.py`；
不要为排错直接重跑 setup 修改已安装环境。确需修复时，按 `RUNTIME_SETUP.md` 审查和安全迁移。

### Q：`check_public_release.py` 抛 `CalledProcessError`？

Git 不可用或目录不是有效的 Git 仓库时检查会失败；恢复 Git 和仓库后重跑，不可跳过。

---

## 五、规则知识在哪？

- 铁律速查 → `topics/QUICKREF.md`；
- 各主题规则细节 → `topics/00-rules-detail.md` ~ `14-group-rules.md`；
- 边界与交叉点 → `SYSTEMS.md`；
- 文档分层规范 → `DOC_LAYOUT.md`；
- 升级/备份/回滚 → `UPGRADING.md`。

> 说明：`topics/` 下的规则文档是随 skill 分发的**脱敏副本**（账号、运营数据已去除，端口以占位符表示），供复刻环境复核规则；你本机的真实运营数据仍在业务工作区，不进 Git。

---

## 六、快速排查速查表

| 症状 | 先跑 | 大概率原因 |
| --- | --- | --- |
| 刚 clone 就报缺依赖 | `setup_runtime.py` | 没建 .venv |
| 环境变量缺失提示 | `check_env.py --fix-hint` | 没设 `XHS_WORKSPACE` 等 |
| 工作区定位失败 | `check_env.py` | `C:\xhs` 不存在且没设环境变量 |
| 门禁 DRIFTED | `doctor.py` | 覆盖层混入 `__pycache__` |
| 发布 461 | `check-login` | creator 登录失效 |
| 中文乱码 | 查阅 `RUNTIME_SETUP.md` 的环境维护说明 | 可能丢了 `sitecustomize.py` 兜底 |
