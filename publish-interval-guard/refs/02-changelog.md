# 修改记录（历史归档指针）

| 事项 | 判据 | 处置 |
| --- | --- | --- |
| 发布间隔曾多次调整 | 仅当前 `SKILL.md` / 检查器中的范围有效；历史范围不得复用 | 完整原始记录保存在 [history](../../history/patches/publish-interval-guard/refs/02-changelog.md) |
| v1.6.2（2026-11-07） | 并发 `reserve` 时 Windows 锁文件 `os.open` 可能返回 EACCES，原实现误判为参数错误 exit 2，导致 unittest / doctor 间歇性阻断 | `os.open` 纳入同一重试循环与 deadline；8 轮复现全为 `[0, 3]`，`tests/test_runtime_state.py` 固定 3 轮回归。另修正头部「版本沿革」，明确现行 360–840 秒 |
| v1.6.2 口径 | 头部注释只写到 8–18 分钟（480–1080 秒），与 `DEFAULT_MIN/MAX` 不符 | 沿革补 2026-10-31 的 6–14 分钟档，并注明**现行值以常量为准** |
