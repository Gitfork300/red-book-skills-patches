# 发布循环本地状态

本目录仅保留旧版本机状态和 abandoned 清单：

- `inflight.json`：旧版运行中批次；新版本只在工作区 `.state/publish/inflight.json` 写入，
  仅当新址不存在时由 `tools/runtime_paths.py` 只读回退到此文件
- `abandoned.json`：本机放弃项

`XHS_INFLIGHT` 可覆盖 inflight 路径。看门狗与漏发复核共用解析结果；不要复制其他电脑的状态文件。
