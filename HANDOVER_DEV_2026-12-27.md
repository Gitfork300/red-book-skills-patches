# 交接卡 · 2026-12-27 skill 版本更新（开发端接手专用）

> 生成：2026-12-27｜对象：本 skill 全树（root 门面 + 14 个 patch + `tools/`）
> 用途：本次技能计划更新，**本卡是生产端交给开发端的行动清单**：实况、权威事实源、待开发/回灌条目、红线与验收命令。读完再动文件。
> 静态基线见 [`HANDOVER.md`](./HANDOVER.md)、[`HANDOVER_BASELINE.md`](./HANDOVER_BASELINE.md)；周排期见 [`HANDOVER_WEEKLY.md`](./HANDOVER_WEEKLY.md)；条目事实见 [`DEV_BACKLOG.md`](./DEV_BACKLOG.md)。
> 本卡随目录手工复制到 Git 处发布，**必须脱敏**：`<PORT_PUBLISH>` / `<PORT_COMMENT>`、`<SKILL_ROOT>` / `<USER_HOME>` / `<WORKSPACE>`、`<NICKNAME>`；禁真实端口、机器路径、cookie/token。

## §0 接手第一句回执（30 秒结论）

- **现状**：root `SKILL.md` **1.3.18**，`comment-reply-guard` **1.25.0**（12-18 已入 `INDEX.md` / `HANDOVER.md` §五并重生基线），其余 patch 版本见 `HANDOVER_BASELINE.md` §二。本机为逐文件复制部署、**无 `.git`**；12-24 双 feed 检查：SELF 远端 `1.3.9`、CORE(A2) `b043748`，本地领先、pending 为空，下次检查 12-31。
- **开工体检（12-27 实跑）**：`doctor.py` **10 步全绿**（含 1 步自愈），基线 `--check` 一致。
- **更新动因**：1.3.18 之后 12-15～12-27 积累已验证结论（评论 DOM、路径错配、rc=5、自动化入口、跨日起跑/inflight、铁律 39），部分已在业务侧修复但**未回灌 skill 或升版**；周台账停在 W49，§九末行为 12-04 1.3.18。
- **边界**：开发端只改 skill 树，**不碰业务工作区运行态**、不改 `runtime/`、不整树覆盖；以 `doctor.py` 全绿 + 基线 `--check` 一致交付。

## §1 事实源与权威分工（避免拿错版本）

| 位置 | 角色与口径 |
| --- | --- |
| `<SKILL_ROOT>/HANDOVER.md`、`HANDOVER_BASELINE.md`、`HANDOVER_WEEKLY.md`、`DEV_BACKLOG.md`、`CHANGELOG.md` | 随包交接面（基线/排期/条目/版本）；改受管文件必重跑 `gen_handover_baseline.py` |
| `<SKILL_ROOT>/topics/`（17 篇含 `QUICKREF.md`） | 规则**脱敏版**，端口占位符；运行版回灌须脱敏归一，禁整目录覆盖 |
| `<WORKSPACE>/.workbuddy/memory/MEMORY.md` + `topics/` | 规则**运行版**（真实端口）；实时铁律权威，只取结论回灌 |
| `<WORKSPACE>/xhs_publish/_BUGS.md` | 业务事故权威台账（现至 B-189）；skill 内只带结论与指针 |
| `<WORKSPACE>/.workbuddy/memory/2026-12-15.md`～`2026-12-27.md` | 逐日实施与实跑证据；不随包 |
| `<WORKSPACE>/_HANDOVER_2026-12-24_账号切换与数据隔离.md` | 账号切换/隔离交接（解释旧用户名路径错配）；含隐私，**不入包** |

## §2 当前台账缺口（交付前必须补齐）

1. `HANDOVER.md` §九「升级记录表」末行仍是 2026-12-04 root 1.3.18；**12-18 `comment-reply-guard` 1.25.0 未入 §九**（版本台账与 `INDEX.md` 已同步）。
2. `HANDOVER_WEEKLY.md` 无 W50～W52 当周段；W49 段仍把 B-174/B-176 列为「待拍板」，而 12-04 用户已裁定（B-174 自动建仓不空等、B-176 重复回复忽略且两条保留），须以补记行追加、不回改历史段。
3. `DEV_BACKLOG.md`：DEV-01～10 ✅；DEV-11 / 12 / 13 ⏳ 待排；12-27 新稳定结论尚未立编号。

## §3 本次开发清单（按优先级，含证据与验收判据）

### A. 已验证结论回灌（规则文档 / 门禁，不擅自改 runtime 行为）

| 序 | 条目 | 现象与既有结论（权威证据） | 回灌落点与验收 |
| --- | --- | --- | --- |
| A1 | **铁律 39 巡检同步舆情识别**（12-18 `comment-reply-guard` 1.25.0） | L1 内容质疑/纠错、L2 情绪化骂声/附和独立登记；L1 须 ≥2 独立源（转载合并 1 源）；处置用户拍板，收尾第 7 步必念未闭环 L1/L2 | 已入 `comment-reply-guard/SKILL.md`、`refs/06` §40 与 `CHANGELOG.md`；核 `topics/07-platform.md` / `11-ops-playbook.md` 交叉指针，补 `HANDOVER.md` §九 |
| A2 | **评论 DOM id 加 `comment-` 前缀**（B-180，12-16） | `getElementById('<cid>')` 全失效→`'comment-'+CID`；drain 报 `POST_UNCONFIRMED`(-32000) 但实际落库，**以 reload 复读为准** | 复核 `comment-reply-guard` 脚本/`refs/` 已固化前缀与复读判据（`doc_layers.json` 锚点已含 `comment-`），缺则补并加单测 |
| A3 | **路径本地化与旧用户名残留**（B-184 / B-187，12-27） | 回切后旧用户名不存在，约 270 个历史脚本含旧路径；监控台 `PATCH` 旧路径致 `NotADirectoryError(267)` 反复重拉失败 | 核 `tools/local_values.py` / `runtime_paths.py`：env > `_skill_local.json` > 显式报错；建议 `check_public_release.py` 增旧用户名形态/用户目录字面量回归用例 |
| A4 | **脱离 job 派生静默 rc=5**（B-184，12-27） | 本机安全策略拒绝 breakaway 进程派生子进程（连 `python -c` 都空输出 rc=5）；规避＝会话内单链常驻直调；防线＝探针不通 exit3 + 连续 3 档静默 rc=5 熔断 | `windows-sandbox-workaround` 增判据、探针模板与熔断策略（脱敏）；与 B-178/182/183 合并为「进程托管可靠性」排查清单 |
| A5 | **自动化入口稳定化**（B-185 / B-186，12-27） | 评论巡检复制历史日期模板致 captcha 判据漏继承、历史收尾污染台账；其余 7 条有授权顺序、天气 `JOBS` 漏 `jobs_5`、排名覆盖、页签 ≤10 冲突 | 将「无日期化固定入口 + 固定 venv + captcha pre + 先建 `_NEXT_<MMDD>.md` 再授权 + 排名不覆盖 + 页签 ≥10 回收至 ≤9」写入 `topics/11-ops-playbook.md`、`daily-closeout-guard`（DEV-16） |
| A6 | **跨日起跑锚点与 inflight 权威**（B-188 / B-189，12-27） | D-1 提前起跑误判「偏离 857/864 分钟」→ `must_start_min` 须锚定 D 日 00:00；inflight 误写树内 `state/` 致在队 13 篇未豁免，`_PREBUILD_` 在 `_START_` 存在后仍豁免 | `topics/11-ops-playbook.md` F-1 与 `publish-loop-guard` 明确：锚定 D 日、预建豁免加开工判据、inflight 唯一权威路径（DEV-15） |
| A7 | **已裁定长期项收敛** | B-174 不建通知/不空等/重试 3 次才等用户；B-176 重复回复忽略且两条保留、巡检时段错开；DEV-06 固定 9 子分支+篇数每日重算 | W49 待拍板改已裁定结论（补记行），从 📋 移除对应项 |

### B. 代码 / 门禁候选（登记 `DEV_BACKLOG.md`，每周只领一个批次，默认 ≤2 项）

| 建议 ID | 事项 | 现状与来源 | 验证方式 |
| --- | --- | --- | --- |
| DEV-11 | 并行巡检互斥 + 懒加载完成前禁止预检判「未回复」 | ⏳ 待排；B-176 已裁定重复回复**不删**，方案改为互斥锁 + 双源复读 | 两实例并发模拟，36h 窗内同笔记不产生两条 `[A1]` |
| DEV-12 | `_reply_quota.py status` 字段兜底 | ⏳ 待排；B-177；业务侧已用 `.get('items', [])` 修复，需核 skill 侧实现 | 用 11-29 缺 `items` 的历史记录跑 status 不抛 KeyError |
| DEV-13 | 排名自动化 venv / 黑窗 `_RANK_*` allow / 锁路径唯一口径 | ⏳ 待排；12-03 三项，权威锁在 `<WORKSPACE>/.state/publish/` | 排名脚本绑 patch venv；黑窗不把 `_RANK_*` 当预建物 |
| DEV-14（建议新立） | 路径本地化残留检测与回归测试 | B-184 / B-187；`check_public_release` 现只拦 `C:/Users/<用户名>` 与凭据，不识别旧用户名形态残留 | 注入含旧用户名路径的样例文件，`--allow-non-git` 应 exit1 |
| DEV-15（建议新立） | 跨日起跑锚点 + 预建/inflight 判据固化 | B-188 / B-189 | D-1 17:xx 起跑 `--check` 应 GO；`_START_<tag>` 存在时 `_PREBUILD_` 不再豁免 |
| DEV-16（建议新立） | 自动化稳定入口模板与 prompt 自检 | B-185 / B-186 | 固定入口 + 固定 venv + captcha pre + 授权顺序四项均有断言 |

### C. 工程线 OPEN（只登记/文档化，不擅自改 runtime）

B-178（会话内后台回收）、B-179（账号级评论权限，须用户 App 人工验证）、B-181（12-19 零发布）、B-182（Chrome/profile 丢失与安装路径双回退）、B-183（停档后链未自愈 + 04:00 班次延迟）、B-184（脱离 job 派生 rc=5，护栏已加待长期观察）、B-052（自动化偶发不触发）均以 `<WORKSPACE>/xhs_publish/_BUGS.md` 为准；skill 内保留现象/判据/排查清单，**不把业务侧临时脚本整包搬进 skill**。

## §4 红线与不可越界

1. **不直接改 `runtime/`**；改动进 `core-overrides/overrides/`，再 `apply --dry-run` → `apply` → `verify`。
2. **A2 快照不得整仓覆盖**，禁 `apply_overrides.py rebase --from` / `post_sync_check.py --upstream`。
3. **脱敏硬闸门**：分发文档禁真实端口与 `C:/Users/<用户名>` 形态路径；登录态/profile/cookie 永不入包；`__pycache__/*.pyc` 永久 DRIFTED，先 `apply_overrides.py clean`。
4. **版本四处同步**：`SKILL.md` frontmatter、`<patch>/META.json`、`INDEX.md` 版本列、覆盖层基线/契约/state（改名时）；root 无 `META.json`，改它须同步 `HANDOVER.md` §五/§九。改受管文件必重生基线。
5. **交接卡不可弱化**：`HANDOVER.md` 三锚点（`全量替换包` / `本地定制清单` / `升级记录表`）由 `doctor` 第 9 步守卫；当天改动当天写进 §九。
6. **skills 树内不得留第二份带 `name` frontmatter 的 `SKILL.md`**（撞名静默回退）；新文档不写 frontmatter。
7. **Git 边界（11-27 裁定）**：本机目录由维护方手工复制到 Git 处发布；生产端对话不理会 Git 门禁、不跑不带 `--allow-non-git` 的严格门禁、不列「复制到 Git 后重跑门禁」为待办；开发端按自身流程在 Git 侧执行。
8. **分工**：生产端简单需求随时改；架构/接口/门禁大需求只登记 `DEV_BACKLOG.md`，开发端领取改 🔄，每周一批，📋 拍板前不改行为。

## §5 开发端标准动作与验收命令

```powershell
# 工作目录：<SKILL_ROOT>
.\.venv\Scripts\python.exe tools\backup_snapshots.py
.\.venv\Scripts\python.exe core-overrides\helpers\apply_overrides.py apply --dry-run
.\.venv\Scripts\python.exe core-overrides\helpers\apply_overrides.py apply
.\.venv\Scripts\python.exe core-overrides\helpers\apply_overrides.py verify

# 全链验收（任一红即停，不许跳过）
.\.venv\Scripts\python.exe tools\doctor.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_*.py"
.\.venv\Scripts\python.exe tools\ensure_compatible.py --refresh
.\.venv\Scripts\python.exe tools\check_patch_versions.py
.\.venv\Scripts\python.exe tools\check_doc_layers.py
.\.venv\Scripts\python.exe tools\check_skill_name_collisions.py
.\.venv\Scripts\python.exe tools\gen_handover_baseline.py
.\.venv\Scripts\python.exe tools\gen_handover_baseline.py --check
.\.venv\Scripts\python.exe tools\check_public_release.py --allow-non-git
```

**交付判据**：① `doctor.py` 10 步全绿、unittest 全过；② `HANDOVER_BASELINE.md --check` 与实物一致、基线生成无端口字面量 WARN；③ `INDEX.md` / `HANDOVER.md` §五 / §九 / `CHANGELOG.md` / `HANDOVER_WEEKLY.md` / `DEV_BACKLOG.md` 版本号与状态互相自洽；④ 本卡 §2 缺口已补齐；⑤ 无新增真实端口、机器路径或凭据字面量。

## §6 证据索引与回执模板

| 时间 | 关键事件与证据（工作区，不随包） |
| --- | --- |
| 12-04 | 1.3.18、B-174/176 裁定、DEV-11~13 → `CHANGELOG.md` 1.3.18、`2026-12-04.md` |
| 12-15～16 | 停摆复起、日发上限、跨午夜续发、B-180 → `2026-12-15/16.md`、`_BUGS.md` B-178~180 |
| 12-18 | `comment-reply-guard` 1.25.0 铁律 39 → `CHANGELOG.md` 首条、`refs/06` §40 |
| 12-20～24 | 环境重建、停档未自愈、账号切换 → `2026-12-24.md`、 `_HANDOVER_2026-12-24_账号切换与数据隔离.md`、B-181~183 |
| 12-27 | 回切、13/13、自动化修复、1228 预建 → `2026-12-27.md`、B-184~189、`_NEXT_1227/1228.md` |

**开发端开工第一句回执模板**：
> 「已接 red-book-skills-patch **1.3.18**（`comment-reply-guard` 1.25.0）版本更新交接；开工基线 `doctor.py` 10 步全绿、基线 `--check` 一致；本批领取 `<DEV-编号>`，先补 `HANDOVER.md` §九 / `HANDOVER_WEEKLY.md` 周段，不直接改 runtime、不整树覆盖、分发文档全脱敏。」

## §7 开发端交付补记（2026-12-27）

- **交付版本**：root 1.3.20；`core-overrides` 1.5.5；`publish-preflight-guard` 1.20.1；`publish-loop-guard` 1.13.5；`windows-sandbox-workaround` 1.7.1；`daily-closeout-guard` 1.4.3。
- **完成批次**：DEV-14 / DEV-15。`check_public_release.py` 识别 POSIX `/c/Users/<user>/...` 路径；漏发复核和看门狗使用统一的运行态 inflight resolver，并保留旧地址只读回退；所有批量入口改为用 `inflight` 字段写新址；`_START`/预建判据有回归用例。
- **首次使用**：每台机器独立使用 `C:\xhs`（可由 `XHS_WORKSPACE` 覆盖）；目录不存在时初始化 `.state/`、规则入口和空 `xhs_publish/`，已有 memory 不覆盖；首次业务操作前按自检结果完成 Chrome、端口、账号、登录准备。
- **安装/升级案例**：`ensure_compatible.py` 每次通过门禁时补齐 `<WORKSPACE>\.workbuddy\examples\red-book-skills-patch\` 中缺失的简易案例，已有同名文件不覆盖；样例不含账号、密码、二维码、Cookie、Token 或真实用户数据，并引导扫码登录使用者自己的账号。
- **规则回灌**：铁律 39 交叉指针、受限派生进程静默 `rc=5` 探针/熔断、自动化固定入口与执行顺序、跨日 D 日 00:00 起跑锚点。
- **W49 裁定补记**：B-174 不空等、连续重试 3 次失败再等用户；B-176 重复回复忽略且历史两条保留，巡检时段错开。DEV-16 登记待排。
- **边界**：runtime 说明只通过 `core-overrides` 权威层应用同步；未改运行脚本或业务工作区运行态，未整树覆盖，交付文档无新增真实端口、机器用户路径或凭据。
- **最终验收**：本批后 67 项 unittest 通过；隔离临时工作区实测创建案例与运行说明同步；`doctor.py` 10/10 步全绿；兼容性刷新为 active；版本、文档分层、技能撞名、公开发布内容门禁和基线检查均通过。当前是无 Git 的复制包，tracked-path 检查需在 Git 发布仓库补跑。
