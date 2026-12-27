# 环境准备与覆盖安装指南

本指南面向首次安装和在原位置覆盖 Skill 文件的使用者。它不替代 `INSTALL.md`、`RUNTIME_SETUP.md`
或业务规则；重点是让黑窗按步骤完成检查，并保护本机工作区。

## 1. 安装前确认 Skill 位置

必须从包含 `SKILL.md`、`runtime/`、`tools/`、`topics/` 的**完整 Skill 根目录**打开 PowerShell。
Skill 本体应放在 AI 客户端实际加载的目录中，而不是只复制一个 `SKILL.md`。

```powershell
Set-Location "<完整 Skill 根目录>"
py -3 tools\diagnose_install.py
if ($LASTEXITCODE -ne 0) {
    throw "检测到不兼容的 Skill 宿主目录；先按黑窗输出的提示词完成 Skill 修复。"
}
```

- WorkBuddy 兼容路径可继续。
- Doubao 或其他客户端路径当前不会自动改写为对应宿主目录；诊断会阻止初始化并输出可交给企业 AI 的修复提示词。
- 若结果为 `unknown`，表示无法从 Skill 根目录判定宿主。确认此目录确实是客户端加载的完整 Skill；只有确认使用 WorkBuddy 兼容布局时，才继续初始化。

## 2. 首次安装与工作区初始化

工作区默认是每台机器自己的 `C:\xhs`。需使用其他本机位置时，先设置 `XHS_WORKSPACE`。
不要把其他机器的工作区、账号或登录态复制过来。

```powershell
$SkillRoot = (Get-Location).Path
$bootstrap = Get-Command py -ErrorAction SilentlyContinue
if ($bootstrap) {
    & $bootstrap.Source -3 tools\diagnose_install.py
    if ($LASTEXITCODE -ne 0) { throw "Skill 宿主路径不兼容；先完成 Skill 修复。" }
    & $bootstrap.Source -3 tools\setup_runtime.py
} else {
    $bootstrap = Get-Command python -ErrorAction Stop
    & $bootstrap.Source tools\diagnose_install.py
    if ($LASTEXITCODE -ne 0) { throw "Skill 宿主路径不兼容；先完成 Skill 修复。" }
    & $bootstrap.Source tools\setup_runtime.py
}
if ($LASTEXITCODE -ne 0) { throw "Python 环境创建失败；按黑窗错误排查后重试。" }

$SkillPython = Join-Path $SkillRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $SkillPython)) { throw "未生成 Skill 专用 Python：$SkillPython" }
& $SkillPython tools\init_runtime.py
if ($LASTEXITCODE -ne 0) { throw "运行目录初始化失败；停止后按错误提示处理。" }

$workspace = if ($env:XHS_WORKSPACE) { $env:XHS_WORKSPACE } else { "C:\xhs" }
$memory = Join-Path $workspace ".workbuddy\memory"
if (-not (Test-Path $memory)) {
    & $SkillPython tools\init_workspace.py --workspace $workspace
    if ($LASTEXITCODE -ne 0) { throw "工作区初始化失败；不要删除已有数据。" }
} else {
    Write-Host "发现已有 memory，跳过初始化并保留现有业务资料。"
}
```

## 3. 设置本机运行配置

发布和浏览器工具需要本机的发布/评论端口、账号昵称以及三个浏览器 profile 路径。
配置保存在本机工作区的 `xhs_publish\_skill_local.json`，不随 Skill 分享；下面的黑窗命令会读取已设置的
端口/昵称环境变量，否则在黑窗中询问，并提示输入本机 profile 路径。不会询问密码、Cookie、Token 或二维码。

```powershell
$workspace = if ($env:XHS_WORKSPACE) { $env:XHS_WORKSPACE } else { "C:\xhs" }
$configDir = Join-Path $workspace "xhs_publish"
New-Item -ItemType Directory -Path $configDir -Force | Out-Null
$configPath = Join-Path $configDir "_skill_local.json"
if (Test-Path $configPath) {
    throw "配置已存在：$configPath。先备份并核对，不会覆盖原文件。"
}

if ($env:XHS_CDP_PORT_PUBLISH) {
    $portPublish = [int]$env:XHS_CDP_PORT_PUBLISH
} else {
    $portPublish = [int](Read-Host "输入发布 Chrome/CDP 实际端口")
}
if ($env:XHS_CDP_PORT_COMMENT) {
    $portComment = [int]$env:XHS_CDP_PORT_COMMENT
} else {
    $portComment = [int](Read-Host "输入评论 Chrome/CDP 实际端口")
}
if ($portPublish -lt 1 -or $portPublish -gt 65535 -or
    $portComment -lt 1 -or $portComment -gt 65535) {
    throw "端口须为 1 到 65535 之间的实际本机端口。"
}

$nickname = if ($env:XHS_NICKNAME) { $env:XHS_NICKNAME } else {
    Read-Host "输入你自己的账号昵称"
}
$profileDefault = Read-Host "输入 default 浏览器 profile 的本机完整路径"
$profilePublish = Read-Host "输入 publish 浏览器 profile 的本机完整路径"
$profileComment = Read-Host "输入 comment 浏览器 profile 的本机完整路径"
if (-not $nickname -or -not $profileDefault -or -not $profilePublish -or -not $profileComment) {
    throw "昵称和三个本机 profile 路径均为必填项。"
}

$config = @{
    port_publish = $portPublish
    port_comment = $portComment
    nickname = $nickname
    profile_dirs = @{
        default = $profileDefault
        publish = $profilePublish
        comment = $profileComment
    }
}
$json = $config | ConvertTo-Json -Depth 4
$utf8NoBom = New-Object System.Text.UTF8Encoding -ArgumentList $false
[System.IO.File]::WriteAllText($configPath, $json, $utf8NoBom)
Write-Host "本机运行配置已写入：$configPath"
```

端口必须与本机 Chrome/CDP 实际监听端口相符；profile 路径必须是本机专用目录。不要照抄示例端口、
他人昵称或 profile 路径。若配置已存在，先备份并核对，不要直接重复运行上面的覆盖写入命令。

用运行层解析器核对配置是否完整：

```powershell
& $SkillPython runtime\scripts\local_values.py
if ($LASTEXITCODE -ne 0) { throw "本机运行配置缺失或格式不正确；修好后再继续。" }
& $SkillPython tools\check_env.py --fix-hint
& $SkillPython core-overrides\helpers\apply_overrides.py apply --dry-run
if ($LASTEXITCODE -ne 0) { throw "覆盖层预览失败；停止并检查输出。" }
Read-Host "请先检查上方 dry-run 变更；确认后按 Enter 继续，Ctrl+C 可停止"
& $SkillPython tools\ensure_compatible.py --refresh
if ($LASTEXITCODE -ne 0) { throw "兼容门禁失败；按黑窗提示修复，不要绕过。" }
& $SkillPython tools\doctor.py
$doctorExit = $LASTEXITCODE
if ($doctorExit -eq 2) { throw "doctor 检查存在阻断项；修复前不要运行发布/互动。" }
if ($doctorExit -eq 1) {
    Write-Warning "doctor 有警告；逐项处理后再使用。Chrome、端口或工作区不就绪时不要发布/互动。"
    Read-Host "确认已理解警告并只进行非发布检查时按 Enter，Ctrl+C 停止"
}
```

注意：`check_env.py` 当前主要检查工作区、Python、Chrome 和端口显示值；**不能单独证明**
`_skill_local.json` 存在且字段完整。因此必须先确认 `runtime\scripts\local_values.py` 成功。
首次登录应打开可见浏览器，由使用者扫描二维码登录自己的账号；未登录或准备未完成前不要启动发布/互动。

## 4. 后续覆盖安装

`C:\xhs` 是本机业务工作区，不是可清除的临时目录。它保存规则运行副本、稿件/台账、`.state/`、
`_skill_local.json`、案例和本机备份；覆盖 Skill 时**不要删除或清空它**。

日常覆盖方式是在同一个已确认的 Skill 根目录更新 Skill 文件，同时保留本机忽略数据：

- 保留能正常运行的 `.venv/`；已有 `.venv` 时不要再次运行 `setup_runtime.py`，该脚本会拒绝覆盖。
- 保留 `runtime/config/`、`runtime/tmp/`、各 `*/state/*.json` 和 `C:\xhs`；不要用“先清空目标再复制”的同步方式。
- 日常覆盖后重新运行 `diagnose_install.py`、`local_values.py`、`ensure_compatible.py --refresh` 和 `doctor.py`；检查通过后再使用。
- 首次使用新账号时仍须由使用者在可见浏览器中扫码登录。

如果故障无法安全修复，允许从可信发布源下载最新 Skill 并重建 Skill 安装目录。主要恢复组合是
**最新 Skill 包 + 本机 `C:\xhs` 工作区**，两者配合可基本恢复 Skill 功能和业务工作区内容。
重建前确认没有相关运行进程，并保留 `C:\xhs`；随后按首次安装步骤重建 `.venv`、重新核对本机配置，
再由使用者在可见浏览器中扫码登录。账号配置、登录态和浏览器 Profile 不从其他机器复制。

宿主侧定时任务和本地聊天记录也是使用者工作环境的一部分，但不随 Skill 包或 `C:\xhs` 自动备份；
它们无法可靠地按单个 XHS Skill 拆分，由使用者自行备份。重装后检查并重新绑定定时任务的 Skill 路径。
仓库快照工具仅用于本机源码/指定业务状态的回滚，不是容灾方案，也不提供完整 Skill/宿主状态还原。
