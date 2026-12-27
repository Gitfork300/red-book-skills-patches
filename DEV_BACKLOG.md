# 开发端待办登记册（随包分发）

> 2026-11-07 使用方裁定：**运行方 AI 是生产端**，简单需求随时改、避免生产停止；
> **涉及架构 / 代码接口 / 门禁行为的大需求不擅自实施，登记在册，等开发端解决**。
> 本文件随 Skill 手工复制到 Git 处发布，供开发端认领；业务工作区另有一份
> `_SKILL_OPT_BACKLOG.md`（含历史 P0 完成清单、P1/P2 与踩坑记录），两边以本文件的编号互相索引。
>
> 登记口径沿用工作区 `_BUGS.md` 的异常登记制度：每条 = 现象 + 证据 + 当前规避 +
> 建议方案 + 验证方式。**登记不等于搁置**：`CHANGELOG.md`「已知未修」段须留指针，
> 避免 `doctor.py` 全绿被误读为无风险。
>
> 状态：⏳ 待开发端 ｜ 🔄 开发中 ｜ ⏭ 顺延 ｜ 📋 待使用方拍板 ｜ ✅ 已完成
>
> **2026-11-07 追加裁定：handover 按周管理**。本册的「批次」列与
> [`HANDOVER_WEEKLY.md`](./HANDOVER_WEEKLY.md) 是同一套排期：开发端**每周只领一个批次**
> （默认 ≤2 项），📋 项不排周；顺延、调整批次必须留痕，完成须登记验收并重跑基线。
> 状态与批次以周台账当周段为准，本册只记条目本身的事实（现象 / 证据 / 方案 / 验证）。

---

## 一、本轮新增（2026-11-07，1.3.11 登记；1.3.12 加批次列）

| ID | 批次 | 需求 | 状态 | 现象 / 证据 |
| --- | --- | --- | --- | --- |
| DEV-01 | W48 | 更新检查器拆 `SELF_REPO` / `CORE_REPO` 双 feed | ✅ | `update-checker/helpers/update_check.py` 固定只监控 A2 Fork，**不监控本仓库自身发行版本**；1.3.0→1.3.9 共 9 个版本零提示，靠人工拉取才发现 |
| DEV-02 | W47 | 把 `applied.json` / `accounts.json` 纳入 `runtime_paths.snapshot()` | ✅ | 两者仍在 tree 内活状态、被 `.gitignore` 排除，不在状态快照与备份覆盖内；整包替换会丢，丢 `applied.json` 会触发假 `DRIFTED` |
| DEV-03 | W46 | skill 树 `topics/` 纳入 `check_doc_layers.py` 体量校验 | ✅ | `tools/doc_layers.json` 的 workspace-memory 只覆盖工作区 `topics/`；skill 树 `topics/` 不在任何 entry 内，规范写了 9000 但无自动门禁 |
| DEV-04 | W46 | `DOC_LAYOUT.md` 上限表与 `doc_layers.json` 的一致性校验 | ✅ | 表格长期停留 2900/9000，配置实为 5500/10000，本次靠人工发现并修正；缺自动防漂移 |
| DEV-05 | W49 | 规则副本自动同步工具 `sync_workspace_rules.py --dry-run` | ✅ | 归一化端口后须人工逐篇比对 skill `topics/` 与工作区运行版；本次人工回灌 6 篇 + 拆分 2 篇，易漏 |
| DEV-06 | ✅ W48（11-27 拍板结项） | 任务树口径统一（动态子任务 vs 固定 9 子日表） | ✅ | **用户 11-27 拍板：任务分支固定 9 子不变，只有分支篇数每日重新计算，并考核是否排名翻倍**。Skill 1.3.9 的「动态建子任务」建议不采纳；结构固定、数量动态，`_RANK_RULE.md` 翻倍机制照常计入篇数 |
| DEV-07 | W47 | 收口盘点脚本 `bug_ledger.py` 定位到错误台账 | ✅ | `locate_root()` 在 `--root <工作区根>` 时读根目录 `C:/xhs/_BUGS.md`（11-02 旧副本、编号止于 B-120），报未闭环 15 条；权威台账 `xhs_publish/_BUGS.md` 重盘为 total 39 / **24 条**，漏掉 B-125~B-135 等近期事故（业务台账编号 **B-135**） |
| DEV-08 | ✅ W46 生产端即修(11-13) | 开工即按 06:00 收口反推起跑，建仓与起链并行编排 | ✅ | 11-09~11-13 **连续 5 天时间线偏离**：11-13 开工 00:30，数源/写稿/封面/门禁工具链耗时跨至 08:29 才起链，越过 06:00 硬收口 2h29m 与 08:00 熔断线 29m；期间 08:00 天气自动化并发发稿（B-150/153）。根因是「先全部建仓再起链」的串行编排，与 `_deadline_guard.py plan` 反推的起跑时刻脱节 |
| DEV-09 | ✅ W46 生产端即修(11-13) | watchdog / 发布链脱离会话级后台任务托管 | ✅ | **B-156（11-13）**：09:18 主链 reserve 后，会话级后台任务组（托管器 + 漏发复核 + 自动收口 + <PORT_PUBLISH> Chrome）被整体回收，python 0、CDP 拒连、心跳停在 09:19、progress 停在 4/9，并留下会让重试被拒的 `pending` 占位。靠人工撤销占位 + 重启托管器恢复。11-12 起已多次出现同族中断 |
| DEV-10 | ✅ W46 生产端即修(11-13) | 闸门类 automation 链脚本隔离 + 进度判定权威源统一（代码层） | ✅ | **B-153（11-13，B-150 第 2 次复现）**：08:00 天气 automation 在主链未起跑时自行建仓发 W 稿，且生成的 `_publish_loop_1113.py` 把主链 A/B/C/E/F/G/H 的 jobs 文件也并进 `JOBS`。生产端已在 prompt 与 `_deadline_guard.py` 侧修（jobs 差集），但「JOBS 只含本组」目前仍是 prompt 约束，非代码硬约束 |
| DEV-11 | 未排（待排） | 并行巡检互斥 + 懒加载完成前禁止预检判「未回复」 | ⏳ | **B-176（12-03）**：20:30 晚轮与 20:55 午 2 补跑并行操作 `6b0aa841`，`a1_in_node` 在评论懒加载未渲染时读 0 → 同笔记两条 `[A1]`，口径不一 |
| DEV-12 | 未排（待排） | `_reply_quota.py status` 字段兜底 | ⏳ | **B-177（12-03）**：历史条目缺 `items` 字段抛 `KeyError: 'items'`，状态查询失败（不影响实际发送） |
| DEV-13 | 未排（待排） | 排名自动化 venv / 黑窗 rank allow / 锁路径唯一口径 | ⏳ | 12-03 三项：排名自动化缺 `websockets` 未产 `_RANK_*`；黑窗把 `_RANK_*` 误认预建物；按 `xhs_publish/state/` 旧址查锁误报缺失（权威为 `<workspace>/.state/publish/`） |
| DEV-14 | W52 | 路径本地化残留检测与回归测试 | ✅ | B-184 / B-187：门禁原已拦 Windows `C:\Users\<user>\...`，但漏拦常见 POSIX `/c/Users/<user>/...` 形态；W52 补齐检测并加端到端断言 |
| DEV-15 | W52 | 跨日起跑锚点 + 预建/inflight 判据固化 | ✅ | B-188 / B-189：明确发布日 D 00:00 锚点、`_START` 后预建稿不豁免；复核/看门狗共享解析路径，队列只写 `inflight` 新址；补每机独立 `C:\xhs` 首次初始化、扫码准备引导和安装/升级不覆盖的非敏感简易案例 |
| DEV-16 | 未排（待排） | 自动化稳定入口模板与 prompt 自检 | ⏳ | B-185 / B-186：固定入口、固定 venv、captcha pre、先建 `_NEXT_<MMDD>.md` 再授权、排名不覆盖、页签达到 10 回收至 ≤9；后续补模板与 prompt 自检 |

> **2026-11-16 03:5x 批量结项（生产端直接完成 + 验收）**：DEV-01 / DEV-02 / DEV-03 /
> DEV-04 / DEV-05 / DEV-07 均由生产端 5 路开发代理直接完成并验收
> （`doctor.py` 全绿、61 项 unittest 通过、改动脚本留 `.bak1116*` 备份），状态列改 ✅。
> - **DEV-05 裁剪范围**：本次仅交付 dry-run 只读能力（`sync_workspace_rules.py --dry-run`
>   归一化 + DIFF 清单）；`--apply` 回灌未实现，全能力留 W49 后续。
> - **DEV-06 已于 11-27 由使用方拍板结项**：分支固定 9 子、篇数每日重算并考核翻倍；不需要改脚本（本就按固定槽位执行），仅统一文档口径，见 W48 当周段。

### 批次规则（与 `HANDOVER_WEEKLY.md` 互为索引）

- 周次用 ISO 周编号；**批次只是建议**，开发端调整时须在周台账写「原批次 → 新批次 + 原因」。
- 领取后改 🔄；跨周未完成改 ⏭ 并在当周段写明原因，**不许静默删行**。
- 完成改 ✅ 的同时：登记版本号、实跑 `doctor.py` / unittest 结果、重跑 `gen_handover_baseline.py`，
  并在 `CHANGELOG.md` 对应版本条目里把该项从「已知未修」移除。
- 📋 项由使用方拍板后，生产端写结论并分配批次；**拍板前不得由 AI 或脚本自动改写行为**。

### DEV-01 详情

- **当前规避**：`update-checker/SKILL.md`「监控范围边界」已写明人工 `git ls-remote` 核对口径，
  `UPGRADING.md` 发布前清单要求实测，不凭本机 `git status` 判断。
- **建议方案**：`SELF_REPO` 比对 root `SKILL.md` 的 `metadata.version` 与远端 HEAD；
  `CORE_REPO` 保留 A2 差异评估。state 分记 `pending_sha`，`acknowledge` 增加 `--source`；
  `diff-local` 保持单源语义，避免把两源混为一谈。
- **验证方式**：单元测试用两个 mock remote 分别产出更新；`check` 的退出码与提示能区分来源；
  运行 `doctor.py` 全绿。

### DEV-02 详情

- **当前规避**：`UPGRADING.md` / `UPDATE_LOCATIONS.md` 已列四类必须保留的本机会话态
  （`.venv/`、`*/state/*.json`、`runtime/config/`、`runtime/tmp/`），靠人工兜底。
- **建议方案**：`runtime_paths.snapshot()` 增加这两项登记；`tools/backup_snapshots.py`
  与业务状态快照 sources 同步；账号文件只登记路径，不复制凭据内容。
- **验证方式**：在临时副本模拟整包替换，确认 `apply_overrides.py verify` 不报假 DRIFTED。

### DEV-03 / DEV-04 详情

- **当前规避**：DEV-03 靠 `DOC_LAYOUT.md` 规范约束 + 人工 `len(text)` 复核；
  DEV-04 本次已手工把表格改为配置实值，并注明「以 `doc_layers.json` 为唯一权威」。
- **建议方案**：DEV-03 在 manifest 增加 skill `topics/` 条目（需设计一个只读主入口或
  改用目录扫描型校验，避免造一个假的 `main`）；DEV-04 加一条「表格值 == 配置值」的轻量断言。
- **验证方式**：故意造一个超限文件应判红；改配置不改表格应判红；正常状态 `doctor.py` 全绿。
- ⚠️ 收紧门禁前先确认现有文件全部合规，否则会让 doctor 由绿转红、阻断生产（生产端优先原则）。

### DEV-05 / DEV-06 详情

- **DEV-05 建议**：归一化（端口/工作区占位符 → 本机值）后输出 DIFF 清单，
  `--dry-run` 默认只报不改；人工确认后才回灌。工作区保留真实端口、Skill 保持占位符。
- **DEV-06 结论（2026-11-27 使用方拍板，已结项）**：**任务分支固定为 9 子槽位**（建仓/A/B/C/D/W/Canary/巡检/收尾，槽位名历史沿革），
  **不采用动态建子任务**；每个分支的**篇数每日重新计算**（当日配额 × 源闸门 × 排名翻倍考核），
  没有配额的分支仍保留槽位但不建空任务。无脚本改动，仅统一 `00`/`03`/`11`/`14`/`03a` 与工作区口径。

### DEV-07 详情（2026-11-08 00:08 日终收口登记）

- **当前规避**：收口一律显式 `--root <workspace>/xhs_publish`；已写入
  `_REVIEW_1107.md`、`_NEXT_1108.md`、当日 memory 与随包周台账。
  根目录旧副本 `C:/xhs/_BUGS.md` 保留不删（历史证据）。
- **建议方案**：`locate_root()` 候选路径增加 `xhs_publish/_BUGS.md` 并优先，
  或支持 `XHS_BUG_LEDGER` 环境变量显式指定；同步 `daily-closeout-guard/SKILL.md` 第 7 步用法。
- **验证方式**：`--root <工作区根>` 与 `--root <工作区>/xhs_publish` 应输出同一份未闭环清单；
  故意在根目录副本加一条假 B 编号，正确实现应忽略它；`doctor.py` 全绿。
- 业务台账编号 **B-135**，两边按编号互引；本轮**未改脚本**（等开发端）。

### DEV-08 / DEV-09 / DEV-10 详情（2026-11-13 10:2x，计划偏离专项修复登记）

> 背景：用户 11-13「同步开始修复计划偏离的内容」。生产端当日已直接修掉 5 个脚本缺陷
> （见工作区 `.workbuddy/memory/2026-11-13.md` 与 `_publish_status_1113.md` 第八节），
> 以下三项属于**编排 / 进程托管 / 代码接口级**，10:2x 按 11-07 裁定登记在册。
> 🔴 **11-13 11:0x 用户拍板「仍然复发的问题，请现在解决，不用明天」→ 三项当日由生产端直接修完、全部 CLOSED**，
> 不插 W46 批次、不再待排。实现／验证／次日流程见 `xhs_publish/_RECURRENCE_FIX_1113.md`：
> DEV-08 `_start_day_guard.py` + `_chain_ready_check.py` 第 7 项；DEV-09 `_start_detached.py`
> （WMI 代生脱离会话 job，`IsProcessInJob=False` 实测）+ `_chain_guardian.py` 自愈；
> DEV-10 `_job_keys.py` 唯一权威源 + `_make_chain_scripts.py --group W` 自包含脚本 + 天气 automation 第 6 步重写。
> **裁定更新**：11-07「大需求登记在册等开发端」不适用于**已连续复发的根因**，此类用户明确要求时生产端立即修。

- **DEV-08 当前规避**：每日开工由主 agent 手动跑 `_deadline_guard.py plan --total N --topic M` 反推，
  发现已过 06:00 时按 11j 裁定「全量发完、如实登记偏离、不砍半不转 Z」并请示用户。
  11-13 已给 `_daily_rank.py` 补 `latest_start` / `deadline_risk` 字段，让次日 RANK 自带起跑提示。
- **DEV-08 建议方案**：把「起跑时刻」列为开工第一等产物 —— 数源/源闸门/jobs 完成后立即按
  `plan` 反推并起链，写稿与封面改为**随发随产**（或至少优先产出首档 3~5 篇即起链），
  避免整批 8 小时串行前置；`_chain_ready_check.py` 增加「起跑时刻 vs 反推最晚起跑」硬断言。
- **DEV-08 验证方式**：造一个 22 篇批次，断言起链时刻 ≤ 反推 `latest_start`；
  故意让写稿耗时 2h，断言链仍在跑且首篇已在 00:15 后发出；06:00 前满配且 `check` 返回 0。

- **DEV-09 当前规避**：常驻托管器 `_watchdog_<MMDD>.py` + 后台任务（B-117），
  但会话结束 / 长等待被中断时仍会被整体回收；靠心跳年龄 + CDP 探活人工发现并重启。
- **DEV-09 建议方案**：托管器以独立进程组（Windows `DETACHED_PROCESS` / 计划任务）脱离会话，
  或用一次性 automation 在固定时刻拉起；回收前先 `release` 残留 `reserve` 占位，
  重启后自动跑 `check_missing.py` 与 `_chain_ready_check.py`。
- **DEV-09 验证方式**：主会话主动结束后 30 分钟，链心跳仍新鲜、CDP 可达、progress 持续推进；
  人为 kill 托管器后能在 5 分钟内自愈且不留 `pending=True` 占位。

- **DEV-10 当前规避**：天气 automation prompt 已写「JOBS 只允许本组 W 的 jobs 文件、
  不覆盖主链链脚本」（11-13 09:30 修）；`_deadline_guard.py check/cut` 已改为 jobs 差集读总数
  （11-13 10:12 修，验证：11-13 从误报「总 8 剩 0」变为「总 9 剩 1」）。
- **DEV-10 建议方案**：链脚本生成器按 `--group W` 硬过滤 jobs 文件列表，
  闸门类 automation 只允许写本组 jobs；所有进度/熔断判定统一走 `job_keys()`，
  progress 只作已发凭据，禁止任何脚本用 `len(progress)` 当总数。
- **DEV-10 验证方式**：天气 automation 单独跑一次，断言生成的 loop 脚本 `JOBS` 只含 `jobs_5`；
  主链未起跑时 `check --date <MMDD>` 应报告真实剩余篇数而非「无需熔断」；`doctor.py` 全绿。

### DEV-11 / DEV-12 / DEV-13 详情（2026-12-04，1.3.18 登记）

> 均属**新增待排、不插 W49 批次**。B-176 的「是否删旧回复」另属用户拍板项（📋），
> 开发端只做互斥与预检护栏，不动历史回复。

- **DEV-11 当前规避**：同一时段人工串行巡检；预检后裸 websocket 复读 `a1_count`。
  **建议方案**：档期级互斥锁（同一 note 同时只允许一个实例发送）+ 预检前等懒加载完成、DOM/裸 ws 双源复读。
  **验证方式**：构造两个并发实例指向同一 note，断言第二实例在预检阶段放弃发送；懒加载延迟 3s 仍不误判。
- **DEV-12 当前规避**：查配额直读 `_reply_quota.json` 的 `days[<date>]`。
  **建议方案**：`status` 遍历用 `.get('items', [])` 兜底或读档跳过残缺记录。
  **验证方式**：注入一条缺 `items` 的历史记录，`status` 正常输出且退出码 0。
- **DEV-13 当前规避**：现场绑 patch `.venv` 跑排名、黑窗按证据人工判读、锁固定查 `<workspace>/.state/publish/`。
  **建议方案**：automation 解释器绑 patch venv；`_blackout_gate.py` 的预建 allow 加 `_rank_`；
  全树锁路径统一由 `runtime_paths.py` 解析（旧址只留迁移提示）。
  **验证方式**：无系统 Python 环境下排名档正常产 `_RANK_*`；`_RANK_*` 存在时门控判据④仍 GO；旧址锁缺失不再误报。

### DEV-14 / DEV-15 / DEV-16 详情（2026-12-27）

- **DEV-14 当前规避**：真实 Windows 用户目录路径由门禁阻断；原漏项是 shell 常用 `/c/Users/<user>/...` 形态。
  **实现**：门禁识别 POSIX drive path；`--allow-non-git` 下运行完整扫描的回归断言验证两种路径均 exit 1。
- **DEV-15 当前规避**：预建/start 判据已在 `check_missing.py`，本轮增加回归用例；旧 inflight 位置兼容读取。
  **实现**：`tools/runtime_paths.py` 解析唯一新写入路径，`XHS_INFLIGHT` 可覆盖；`check_missing.py` / `watch_missing.py` 共用 resolver，
  新址优先、旧树内文件仅在新址不存在时回退读取；所有写入说明必须用 `inflight` 字段，不得用 `inflight_in_use` 或硬编码旧址。**不自动迁移/覆盖现存队列文件**。
  同批工作区引导按机器独立使用 `C:\xhs`，缺失时由 `init_runtime.py` + `init_workspace.py` 创建运行态/规则/稿件目录，并以 `check_env.py` + `doctor.py` 引导扫码登录与前期准备；`ensure_compatible.py` 安装缺失案例且不覆盖本机修改。
  **验证方式**：新址与旧址同时存在时新址优先；只有旧址时回退；`_START_<tag>` 创建后预建稿变为漏发候选；看门狗与复核解析到同一路径；隔离临时工作区初始化后有自身 `.state/`，升级兼容缓存命中时仍安装缺失案例且不覆盖本机修改。
- **DEV-16 验证方式**：automation 模板与自检应断言固定入口、patch venv、captcha preflight、`_NEXT_` 先于授权、排名不覆盖和页签回收到 ≤9；本次只做规则文档固化，工程项仍待排。

---

## 二、承接工作区历史册（不重复展开）

`_SKILL_OPT_BACKLOG.md` 已登记：P1-1 changelog/incidents/archive 迁出、
P1-2 铁律正文清历史沿革括号、P2-1 `INDEX.md` 瘦身、P2-2 publish 体系汇总速查页、
P2-3 overrides 改存 diff、P2-4 顶层元文档评估移出，以及 5 条踩坑记录。
开发端认领时以该册为准，本文件不复制其内容（避免双份事实源）。

---

## 三、已在本轮由生产端直接解决（不占开发端排期）

| 事项 | 处理 |
| --- | --- |
| 门禁在本机复制包形态下永久阻断 | `check_public_release.py --allow-non-git` + doctor 标注部署形态；Git 侧不带开关仍硬阻断 |
| 并发 `reserve` 随机 exit 2 | `publish_interval.py` 把 `os.open` 纳入锁重试循环；13 轮复现全部 `[0,3]` |
| 单篇超字符上限 | `03-publish-rhythm.md` 拆出 `topics/03a-rhythm-details.md`，主文件留引用 |
| 端口/工作区口径、监控边界、状态保留清单 | 文档与配置对齐，见 `CHANGELOG.md` 1.3.10 / 1.3.11 |
