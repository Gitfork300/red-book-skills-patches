# 首次使用准备清单

1. 工作区默认是当前机器本地的 `C:\xhs`；需要其他位置时，先设置本机环境变量 `XHS_WORKSPACE`。不要复制其他机器的工作区、账号或运行状态。
2. 先运行 `tools/diagnose_install.py`。若识别为 Doubao 或其他 AI 客户端路径，停止后续安装，把 `skill-repair-prompt.md` 交给企业 AI；完成修复并通过门禁后再继续。
3. 运行 `tools/init_runtime.py` 建立运行态目录。仅当 `.workbuddy\memory` 目录不存在时运行 `tools/init_workspace.py`；已有 memory 目录时保留原数据并人工核对。
4. 运行 `tools/check_env.py --fix-hint` 和 `tools/doctor.py`，按诊断结果准备 Python 环境、Chrome、端口及所需本机工具。
5. 使用 Skill 的登录流程打开可见浏览器，扫描页面显示的二维码，登录使用者自己的账号并确认登录状态。不要把账号、密码、二维码、Cookie、Token 或浏览器配置写进示例文件或提交到 Skill。
6. 以上准备与账号登录完成、使用者确认前，不启动发布或互动任务。
