# 交接基线（机器可核对）
> 生成：由 `tools/gen_handover_baseline.py` 自动产出｜root 1.3.25
> 用途：`HANDOVER.md` 的**可核对副本**。全量替换后按本页逐行比对，任何一行不符即停并回滚。
> 纪律：改完任何受管文件必须 `python tools/gen_handover_baseline.py` 重跑本页，否则记录与实物脱钩。

## 一、覆盖层受管文件（全量包必须原样携带，hash 必须一致）

| 文件 | sha256（前 16 位） |
| --- | --- |
| `INSTRUCTIONS.md` | `2be05c40e0c85e3c` |
| `references/01-publish-flow.md` | `27d126814a8ccc3f` |
| `references/03-constraints.md` | `241675e63af95432` |
| `references/04-pitfalls.md` | `e4b80502595f2529` |
| `references/05-patches-upstream.md` | `681ff08161127a76` |
| `scripts/cdp_publish.py` | `688008449327de2a` |
| `scripts/chrome_launcher.py` | `c18cac27a1039350` |
| `scripts/local_values.py` | `f7539fb79a519b21` |
| `scripts/publish_pipeline.py` | `b42fcb14a8bb9f73` |
| `scripts/run_lock.py` | `f49e32fb898d6922` |

> 共 10 个文件。

## 二、版本（不得回退）

| 组件 | 版本 | 优先级 |
| --- | --- | --- |
| root `SKILL.md` | 1.3.25 | — |
| `core-overrides` | 1.5.6 | 2 |
| `update-checker` | 1.5.1 | 5 |
| `windows-sandbox-workaround` | 1.7.1 | 10 |
| `comment-reply-guard` | 1.25.0 | 11 |
| `xhs-risk-guard` | 1.3.0 | 12 |
| `safe-wording-guard` | 0.8.0 | 15 |
| `publish-interval-guard` | 1.6.2 | 20 |
| `timeliness-window` | 1.9.1 | 22 |
| `organizer-qualification-guard` | 1.3.0 | 23 |
| `publish-preflight-guard` | 1.20.1 | 25 |
| `publish-loop-guard` | 1.13.5 | 28 |
| `writing-facts-only` | 1.6.2 | 30 |
| `cover-image-rules` | 1.8.3 | 50 |
| `daily-closeout-guard` | 1.4.3 | 60 |

## 三、规则知识库 `topics/`（不得少于下列字符数）

| 文件 | 字符数 |
| --- | --- |
| `00-rules-detail.md` | 7045 |
| `01-architecture.md` | 3888 |
| `02-timeliness.md` | 1715 |
| `03-publish-rhythm.md` | 8644 |
| `03a-rhythm-details.md` | 2532 |
| `04-content-redlines.md` | 6048 |
| `05-covers.md` | 8288 |
| `06-pitfalls.md` | 8817 |
| `07-platform.md` | 7425 |
| `08-weather.md` | 5715 |
| `09-cleanup.md` | 5572 |
| `10-legacy-xhs.md` | 4839 |
| `11-ops-playbook.md` | 11473 |
| `12-tab-rules.md` | 4128 |
| `13-deadline.md` | 2528 |
| `14-group-rules.md` | 2029 |
| `QUICKREF.md` | 4257 |
| **合计** | **94943** |

## 四、首次安装/升级案例（安装器与示例不得缺失或漂移）

| 文件 | sha256（前 16 位） |
| --- | --- |
| `tools/diagnose_install.py` | `92d6f652efe75386` |
| `tools/ensure_compatible.py` | `2c5a3db7a4fdd6e4` |
| `tools/install_context.py` | `dad93eda9d02b85a` |
| `tools/install_workspace_examples.py` | `72130f9010b81f46` |
| `workspace_examples/README.md` | `bfd6a060b1437376` |
| `workspace_examples/first-use-checklist.md` | `39b8de175a138ffd` |
| `workspace_examples/simple-draft.md` | `b3d6edefff3f33b3` |
| `workspace_examples/skill-repair-prompt.md` | `d849bda04e7d739f` |

> 共 8 个安装器/示例文件。

## 五、结构性判据

- `core-overrides/META.json`：`files` = 15、`overrides.targets` = 9
- `topics/`：正文篇数 = 17（含 `QUICKREF.md`）
- `HANDOVER.md` 三锚点：`全量替换包`、`本地定制清单`、`升级记录表`
- 敏感值：所有 Markdown 分发文档不得出现真实端口字面量；使用 `<PORT_PUBLISH>` / `<PORT_COMMENT>` 占位
