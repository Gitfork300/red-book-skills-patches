# 版本更新记录

## 1.3.26（2026-12-27，本机配置完整性检查）

- `local_values.py` 增加统一配置验证，检查发布/评论端口范围、昵称及三个 Profile 路径；`check_env.py` 不再把缺失配置显示为通过，并给出修复指引。
- 将 `topics/03a-rhythm-details.md` 中保留的动态任务树明确标注为历史口径，当前规则以固定 9 个子分支的 `topics/03-publish-rhythm.md` 为准。
- README 增加本版本摘要及首次配置后运行完整自检的步骤。
- **版本**：root 1.3.26；patch 版本不变。
- **验证**：78 项 unittest、文档分层、patch 版本和交接基线检查通过；缺失本机配置的 CLI 验证返回失败并报告 `ports` 缺项。

## 1.3.25（2026-12-27，忽略时间戳本机备份文件）

- 比对云端 main 与本地副本时发现 `.bak1116` / `.bak1116b` 等带时间戳的本机临时备份不匹配既有 `*.bak` 忽略规则，存在被批量暂存上传的风险。
- `.gitignore` 增加 `*.bak[0-9]*`，防止时间戳后缀备份文件混入公开提交；融合时仍逐项排除本机备份。
- **版本**：root 1.3.25；patch 版本不变。
- **验证**：只读比较云端 main 与本地可发布文件：云端 190 个文件本地全有；本地 210 个文件中 100 个相同、90 个内容更新、20 个新增，无云端独有文件；12 个本机 `.bak<日期>` 文件已排除。版本、文档分层、基线及 230 个文本文件公开扫描通过；当前环境没有 Git/gh 或 GitHub 写凭据，不能执行严格 tracked-path 检查或推送。

## 1.3.24（2026-12-27，重装恢复与备份边界裁定）

- 按使用方确认，将区域级、机构级、企业级及 X 类近似稿限次定为 24 小时内最多 1 篇；移除 helper 与规则文档中的“待确认”标记，实际限次值不变。
- 统一恢复口径：故障无法安全修复时允许从可信发布源重装 Skill；主要恢复组合为最新 Skill 包 + 本机 `C:\xhs` 工作区，配合可基本恢复。明确 `.venv` 重建、本机重新配置及扫码登录步骤。
- 明确宿主侧计划任务和本地聊天记录属于使用者整体环境，但不随 Skill 包或 `C:\xhs` 快照管理；使用者自行备份，重装后检查任务引用路径。此项不承诺灾难恢复。
- 更新 `INSTALL.md`、`UPGRADING.md`、`RUNTIME_SETUP.md`、`SKILL.md`、`helpenvo.md` 及 `backup_snapshots.py` 说明；日常升级与故障重装分开表述。
- **版本**：root 1.3.24；patch 版本不变（既有口径确认与说明更新，限次实现值不变）。
- **验证**：近似稿限次临时用例确认区域/机构/企业/X 均为 24 小时窗口且窗口内上限 1 篇；备份工具 3 项测试通过；文档分层、版本、交接基线通过；公开发布扫描 230 个文本文件通过。当前副本无 Git，tracked-path 门禁未执行。

## 1.3.23（2026-12-27，已知问题指引索引）

- 新增 `help/README.md`：为后续 `help_<topic>.md` 操作/修复文档建立统一索引、检索流程和内容约定；登记现有环境指南，避免重复维护步骤。
- 在 `SKILL.md`、`HELP.md`、`README.md` 增加入口，要求 AI 先匹配并阅读指引、运行诊断、按输出处理并验证；保留根目录 `helpenvo.md` 以兼容既有链接。
- **版本**：root 1.3.23；patch 版本不变。
- **验证**：文档分层、版本、交接基线通过；公开发布扫描 230 个文本文件通过。当前副本无 Git，tracked-path 门禁未执行。

## 1.3.22（2026-12-27，首次配置与安全覆盖安装说明）

- 新增 `helpenvo.md`：提供黑窗安装位置诊断、首次工作区初始化、本机 `_skill_local.json` 交互式生成与验证、覆盖/重装时保留 `C:\xhs` 的步骤。
- 配置向导只询问本机端口、昵称和 profile 路径；拒绝覆盖已有配置，不采集密码、Cookie、Token 或二维码，并要求先审阅覆盖层 dry-run。
- `HELP.md`、`INSTALL.md`、`README.md` 增加环境准备指南入口；重装说明明确 `C:\xhs` 不包含 Skill 树内所有本机状态，当前没有一键状态恢复器。
- **版本**：root 1.3.22；patch 版本不变。
- **验证**：4 个 PowerShell 代码块语法解析通过；临时工作区生成配置后被 `local_values.py` 正确读取、无 UTF-8 BOM，且重复运行会拒绝覆盖；文档分层、版本、交接基线通过；公开发布扫描 229 个文本文件通过。当前副本无 Git，tracked-path 门禁未执行。

## 1.3.21（2026-12-27，异构 AI 客户端安装路径防误写）

> 范围：先从 Skill 实际安装位置识别宿主；当前工作区布局仍是 WorkBuddy 约定，发现 Doubao/其他宿主时停止写入并引导 Skill 修复。

- **黑窗安装诊断**：新增 `tools/diagnose_install.py` 和共享路径识别器 `tools/install_context.py`；`init_runtime.py`、`init_workspace.py`、案例安装器、环境/文档检查在检测到非 WorkBuddy 技能根目录时明确阻止或报出修复提示，不再静默写入错误目录。
- **技能扫描根目录**：`check_skill_name_collisions.py` 优先按当前 Skill 所在的 `skills/` 目录扫描；无法从源代码目录识别时保留 WorkBuddy 兼容回退并打印提示。
- **企业修复提示词**：新增非敏感 `workspace_examples/skill-repair-prompt.md`，诊断黑窗直接展示可复制提示词；要求企业 AI 先只读核路径、不得搬迁/覆盖业务数据、不得读取账号与登录态，并在修复后运行门禁。首次使用案例新增诊断步骤。
- **版本**：root 1.3.21；`core-overrides` 1.5.6。
- **验收**：72 项 unittest 通过（含 WorkBuddy/Doubao/其他客户端及未知源码目录的路径模拟、Doubao 下初始化前阻断）；隔离工作区成功安装 4 个示例资源及修复提示词；`doctor.py` 10/10 步全绿；版本、文档分层、技能撞名、公开发布扫描（228 个文本文件）和交接基线检查通过。当前复制目录无 Git，tracked-path 严格检查未执行。

## 1.3.20（2026-12-27，DEV-15 合并前复核补修）

> 范围：消除 inflight 旧写入指引，补齐按机器隔离的首次工作区准备，并为安装/升级增加安全的本机简易案例。

- **inflight 写入路径**：`core-overrides`、`publish-preflight-guard`、`publish-loop-guard` 及受管运行说明统一要求从 `tools/runtime_paths.py --json` 的 `inflight` 字段取得新写入路径；`inflight_in_use` 和旧树内地址仅用于兼容读取，防止新旧文件并存时漏发复核读错队列。
- **每机工作区初始化**：默认使用该机器本地 `C:\xhs`，`XHS_WORKSPACE` 可覆盖；缺目录时运行 `init_runtime.py` / `init_workspace.py` 建立运行态、规则入口和空稿件目录；已有 memory 不覆盖。首次发布前由 `check_env.py` / `doctor.py` 引导完成依赖、Chrome、端口、账号与登录准备，并提示使用者扫码登录自己的账号。
- **本机案例安装器**：新增 `workspace_examples/` 与 `tools/install_workspace_examples.py`，`ensure_compatible.py` 在兼容缓存命中或刷新时都会将缺失案例安装到 `<WORKSPACE>/.workbuddy/examples/red-book-skills-patch/`；只补缺失文件，不覆盖使用者修改。样例明确标记不可直接发布，不含账号、密码、二维码、Cookie、Token 或真实用户数据。
- **防丢基线**：`HANDOVER_BASELINE.md` 增列案例安装器、兼容门禁和示例文件 hash，避免案例资源在打包/升级中静默丢失。
- **版本**：root 1.3.20；`core-overrides` 1.5.5；`publish-preflight-guard` 1.20.1；`publish-loop-guard` 1.13.5。
- **验收**：67 项 unittest 通过；隔离临时工作区实测初始化后，`ensure_compatible.py --refresh` 安装 3 个非敏感案例并同步受管运行说明；兼容缓存命中测试确认仍会安装缺失案例，重复安装不覆盖本机修改。`doctor.py` 10/10 步全绿，patch 版本、文档分层、技能撞名、全树公开发布内容门禁与交接基线检查通过。当前目录无 Git，tracked-path 严格检查须在 Git 仓库发布前补跑。

## 1.3.19（2026-12-27，交接卡 12-27 开发批次）

> 范围：回灌已验证规则，并完成 W52 批次 DEV-14 / DEV-15。未修改 `runtime/`，未改动业务工作区运行态。

- **铁律 39 交叉指针**：`topics/07-platform.md` 链接至 `comment-reply-guard` 铁律 39 / `refs/06` §40；收尾第 7 步提醒未闭环 L1/L2。
- **受限派生进程 rc=5**：`windows-sandbox-workaround` 增最小哨兵探针、探针失败 exit 3、连续 3 档静默 rc=5 熔断与同会话单链规避。
- **自动化入口与跨日规则**：`topics/11-ops-playbook.md`、`daily-closeout-guard` 固化固定入口/venv/captcha preflight/NEXT 先于授权/排名不覆盖/页签回收到 ≤9；`must_start_min` 锚定发布日 D 00:00。
- **漏发复核状态源**：`tools/runtime_paths.py` 新增 workspace `.state/publish/inflight.json` 解析和 `XHS_INFLIGHT` 覆盖；仅当新址不存在时只读回退旧 `publish-loop-guard/state/inflight.json`。`check_missing.py` 与 `watch_missing.py` 共用路径。对应 patch 升至 publish-loop-guard 1.13.4、windows-sandbox-workaround 1.7.1、daily-closeout-guard 1.4.3。
- **DEV-14 门禁缺口**：`check_public_release.py` 新增 `/c/Users/<user>/...` 检查；`--allow-non-git` 端到端回归验证 Windows 与 POSIX 路径均 exit 1。
- **已核规则**：`comment-reply-guard` 的 `comment-` 前缀及发送后复读已固化；`check_missing.py` 已按 `_START_<tag>` 判定预建豁免，本次补回归测试。
- **台账补记**：新增 W50-W52 记录；纠正 W49 历史待拍板状态：B-174 已裁定（不空等、连续重试 3 次再等用户），B-176 已裁定（重复回复忽略、两条保留、巡检时段错开）。
- **DEV-16**（固定自动化入口与 prompt 自检）登记为待排；本轮不改自动化配置或业务端 prompt。
- **验收（2026-12-27）**：完整 unittest 65 项通过；`doctor.py` 10/10 步全绿（含 unittest）；`ensure_compatible.py --refresh` 返回 active；patch 版本、文档分层、技能撞名、公开发布内容门禁与交接基线检查均通过。非 Git 复制包按部署形态使用 `--allow-non-git`，因此 tracked-path 检查须在 Git 仓库发布前补跑。

## comment-reply-guard 1.25.0（2026-12-18，本地更新，尚未提交或发布）
> 触发：用户「后续评论私信检测的时候，分析是否是舆情」。起因：12-17 GLM-5.2 笔记首发日期写错，
> 评论区两条负面（质疑+骂声）因巡检只判「回不回」未识别舆情而拖到次日才发现。
- **新增铁律 39：巡检同步舆情识别**。每轮评论/私信巡检除判「回不回」外，同步判 L1 内容质疑/纠错（高）、
  L2 情绪化骂声/附和（中）、L3 一般疑问/闲聊（无）；L1/L2 独立登记，不受铁律 13「不回」影响。
- **登记三处**：`_NEXT_MMDD.md` 顶部「🔴 负面舆情待办」块（含「收尾必提醒」）+ 当日 memory 钩子 + 巡检报告 L1/L2 标签。
- **查证口径**：L1 须 ≥2 独立口径，**洗稿/通稿转载合并算 1 源**（复用铁律 8）；结论三选一（属实/不实/存疑）。
- **处置一律用户拍板**（据实更正/删评/删笔记/忽略），不擅自执行；收尾第 7 步必把未闭环 L1/L2 念给用户。
- **判级避坑**：作者署名/推荐卡片的我方昵称是假阳性（本次命中 2 处）；回复数 counter 是全部子回复，
  可能是他人负面附和（本次 KARMA 占了唯一的「1」），须展开核验内容。
- 变更文件：`comment-reply-guard/SKILL.md`（v1.25.0）、`refs/06-rules-detail.md`（§40）、`META.json`。

## 1.3.18（2026-12-04，近期 BUG / 规则事件批量同步；本地更新，尚未提交或发布）

> 触发：用户「更新近期的事件至 skill，我需要临时复制出去做版本更新」，明确事件＝BUG 或其他需更新内容。
> 覆盖 **1.3.17（11-28）之后的 11-29~12-04**，并回补此前只在业务规则源落地、未随包同步的
> 11-25/11-28/11-30 机制。**仅规则文档 + 交接/版本台账，未改任何 patch 代码、运行脚本或 patch 版本号**；
> 业务侧新增 BUG 的权威原文仍在 `xhs_publish/_BUGS.md`，本版只带结论与指针。

### 一、规则 / 机制同步（随包可执行的口径）

- **黑窗门控（B-171）**：阶段切换前 `_blackout_gate.py --prev <MMDD> --target <MMDD> --require-clean`
  四判据（真实发布静默 ≥45min、活链心跳 <3min、无 CDP、无预建仓）；只认 progress/publish_log，
  `.hb/.log` 空转不算发布。补三条判读例外：`prev==target` 自身产物误报、常驻监控台/<PORT_COMMENT> 巡检不算残留、
  `_RANK_*` 不算预建产物。→ `topics/11-ops-playbook.md` F-1。
- **次日预建仓 ≤50%（铁律 31/31b）**：`_PREBUILD_<MMDD>.json` 记账 + `_prebuild_guard.py --date` 三判据
  （数量 / 天气稿禁预建 / 展会时效按发布日 D）；链脚本仍等开工指令；`check_missing.py` 排除预建 key。
  同步更正 C-2 旧「不预建次日仓」口径。→ 同上。
- **监控台随开工/收尾拉起（铁律 33）**：`_ensure_console.py` 幂等；`FRESH=150 > REFRESH=30`；
  先停监控台再停 <PORT_COMMENT>。→ 同上。
- **开工前先核进度（11-29 教训）**：先读当日 memory + progress + publish_log 末条，勿只信注入时钟，
  已发完只报实绩不重复起链。→ 同上。
- **备稿前置门禁（11-28）**：写完即跑 `_preflight_1010.py`（AI 主题词 ≥3 且首 3 段有落点，
  注意空行导致「头段」只算第一段）、`check_wording` P0、`dup_check`、封面二维码/语义；
  公共门禁脚本归位时留根目录。→ 同上 / `topics/09-cleanup.md`（已有指针）。
- **天气 W 组触发时点改 06:00（12-02 用户裁定，铁律 10c）**：`FREQ=DAILY;BYHOUR=6;BYMINUTE=0`；
  判据 / 地域硬闸门 / 不跨日口径不变。补 12-04 登录缓存假象判据（绕过 cache 直连 creator 裸域，
  SPA 侧边栏不算已登录，短信验证码登录须用户本机完成 + 一次性 automation 补跑）。
  → `topics/08-weather.md`、`topics/07-platform.md`。
- **🔴 天气超时＝实时核对，不是历史记录核对（12-04 09:33 用户裁定）**：补跑／故障补检／错过窗口后重判，
  必须**重新实时抓当天 nmc 数据**核对触发条件与地域闸门；不得拿历史简报 / 昨日 scoped 快照 / 旧结论
  当「已确认事实」照发。与「不跨日、重检不是重发」同口径。→ `topics/08-weather.md` 故障补检表。
- **心跳阈值更正（B-161）**：`HB_TIMEOUT` 旧文档写 20min 与生产脚本不符，改为默认 300s 可配，
  wd 死 / 心跳陈旧立即自愈。→ `topics/11-ops-playbook.md` C-3。
- **页签连接/回收竞态（12-03）**：`cdp_publish.connect` 与 tab 回收并发时用裸 websocket 直连复核；
  `tab_guard.py` 缺位时用 `_clean_creator_tabs.py --clean --keep 1`；收口四步防保活抢跑。
  → `topics/12-tab-rules.md` 1.6。

### 二、近期 BUG / 待拍板（登记，不擅自改行为）

| 编号 / 事件 | 结论 | 状态 |
| --- | --- | --- |
| B-174（11-21 源待核无超时兜底 → 整日 27 篇归零） | **12-04 裁定：不建通知、不空等、不设超时阈值**；开工遇源待核/登录异常直接按默认流程自动建仓发文件，同一环节连续重试 3 次仍失败才停下等用户 | ✅ 已裁定；整体替代旧 4 项建议（配套项本轮不做）→ `topics/11-ops-playbook.md` F-1 |
| B-176（12-03 两巡检实例并行 → 同笔记两条 `[A1]`） | **12-04 裁定：重复回复忽略、两条都保留不删**；后续评论检索时段须与上一轮错开、不得重叠；懒加载双源复读保留为护栏 | ✅ 已裁定（撤销「删 21:14」建议）；`comment-reply-guard/refs/06` §39 |
| B-177（12-03 `_reply_quota.py status` 缺 `items` 抛 KeyError） | 不影响发送；用 `.get('items', [])` 兜底，查配额直读 JSON | ⏳ 交开发端（登记 DEV-12） |
| 12-03 排名自动化缺 `websockets` / 黑窗把 `_RANK_*` 当预建 / 锁按旧址查 | 绑 patch venv；门控 allow 加 `_rank_`；锁唯一权威 `C:/xhs/.state/publish/` | ⏳ 交开发端（登记 DEV-13） |
| 12-04 creator 登录态真实失效（仅短信登录） | 清 cache 实时判活；当日 W 稿不跨日，挂一次性 automation 补跑 | ✅ 当日诊断闭环；W 稿待登录后补发 |

- 未闭环的 B-166 / B-168 / B-169 / B-170 / B-172 / B-173 等长期项不在此重述，以权威台账为准。

### 三、版本与交接

- root `SKILL.md` **1.3.17 → 1.3.18**；`HANDOVER.md` §五版本台账与 §九升级记录表补行；
  `HANDOVER_WEEKLY.md` 补 **W49 当周段**（11-30~12-06）与新增待排 DEV-11~13；
  `DEV_BACKLOG.md` 增三条待办。`HANDOVER_BASELINE.md` 随文档改动重生成。
- **工作区侧（非 skill 树）**：`C:\xhs\.workbuddy\memory\MEMORY.md` 因铁律增至 38 条超出
  `check_doc_layers.py` 的 7500 字符上限，将「时段与成本 / 工作目录域」全文外移至
  `topics/03a-rhythm-details.md`，主卡留一行指针（规则未删改）。
- **校验（skill venv 实跑，2026-12-04）**：`doctor.py` **10 步全绿**；`check_doc_layers.py`
  **12 条目全通过**（skill-topics 17 篇合规）；`check_patch_versions.py` 14 个 patch 版本一致；
  `gen_handover_baseline.py` 重生成后 `--check` 一致；基线生成无端口字面量 WARN。
  - **09:33 / 09:4x 三项裁定并入后复跑（同版本，不升号）**：B-176 忽略、W 超时实时核对、B-174 自动建仓不空等
    （重试 3 次才等用户）。基线重生成 + `--check` 一致、patch 版本一致、doc_layers 12 条全过、
    `doctor.py` 10 步全绿；工作区 `MEMORY.md` 加铁律 10 后 7381 字符 < 7500。
    本轮三项裁定均未改 patch 代码 / 未建通知 automation / 未改生产脚本。

## 1.3.17（2026-11-28，B-175 修复 + 同帖口径自洽；本地更新）

> 触发：用户「继续 11-27 工作」→ 拍板两项遗留：① B-175 修复方向①（归位器留根目录，不改读脚本）；② 20:30 巡检遗留的同帖口径矛盾。**仅工作区归位器 + 文档口径同步，无 skill 运行脚本改动。**

- **comment-reply-guard 1.24.1→1.24.2**：新增铁律 38「口径自洽」+ `refs/06-rules-detail.md` §38——同帖历史回复矛盾时不删旧回复、登记后由用户拍板统一口径，后续同类问题按统一口径；超 36h 存量未回评论不补答仅留痕。已定口径：24小时图书馆类＝「图书馆不提供住宿，只保证通宵开放阅读」（原「🉑」/「原则上不允许过夜」孤立表述作废）。同步工作区 `topics/07-platform.md` 与 11-27 20:30 巡检报告（两项待确认改为已裁定）。

- **工作区 `_organize_zones.py`**：新增 `_RUNTIME_STATE_RE` + `is_current_state()`，`_MMDD_pub_progress.json` / `_NEXT_MMDD.md` / `_chain_MMDD_jobs*` / `_RANK_MMDD*` / `_START_MMDD.json` / `_publish_status_MMDD.md` / `_REVIEW_MMDD*` / `_REVIEW_DATA_*` 且日期戳 ∈ {今日, 次日} → **留根目录**，绝不进三区。归位报告增「留根目录·运行态文件」明细。
- **口径同步**：`_BUGS.md` B-175 → ✅ 已修；工作区 `_ZONE_CONVENTION.md` 四区表 + 存放约定；skill `topics/09-cleanup.md`；工作区 `MEMORY.md` 铁律 34。
- **验证**：16/16 单元判定用例通过；`--dry-run` 实测 6 个 `_RANK_1128*` 全留根目录、零进分区。

## 1.3.16（2026-11-27，敏感信息本地化分割；本地更新，尚未提交或发布）

> 触发：用户「skill 不应该包含敏感信息，敏感信息应该储存在本地。请分割」。两层全做 + 工作区 `_skill_local.json`。

- **本地配置**：真实端口 / 路径 / 昵称只存工作区 `C:\xhs\xhs_publish\_skill_local.json`（不随 skill 分发）。
  skill 侧统一读取 helper `scripts/local_values.py`：环境变量 > 本地配置 > 明确报错（不硬编码兜底）。
- **脚本层（改 patch 不过本体）**：`cdp_publish` / `chrome_launcher` / `publish_pipeline` / `tab_guard` /
  4 个 publish-loop-guard helper / `xhs_login_wait` / `check_env` / `sync_workspace_rules` /
  `gen_handover_baseline` 的端口与 profile 路径全部改为从本地配置读取；新增 `local_values.py`
  已在 `core-overrides/baseline.json` 以 `upstream_absent` 模式登记，`ensure_compatible` 通过。
- **文档/JSON 层**：端口→`<PORT_PUBLISH>`/`<PORT_COMMENT>`、昵称→`<NICKNAME>`、`accounts.json` 路径→`<LOCALAPPDATA>`；
  `doc_layers.json` 锚点同步。全树 grep 零真实端口 / 用户路径 / 昵称残留（历史段亦清）。
- **校验**：`doctor.py` 10 步全绿、`ensure_compatible` OK、`check_doc_layers` 12 条全绿、基线重生成且无端口 WARN。

## 1.3.15（2026-11-27，DEV-06 任务树口径拍板结案；本地更新，尚未提交或发布）

> 触发：用户拍板「任务分支应该是固定的，只是分支的篇数每日重新计算，需考核是否翻倍」。
> **仅统一文档口径，无脚本改动、无运行行为变更。**

- **DEV-06 结案**：状态 📋 → ✅（W48 拍板），不采纳 Skill 1.3.9「动态建子任务」建议。
  **固定 9 子分支**（建仓/A/B/C/D/W/Canary/巡检/收尾），**每个分支篇数每日重算**＝当日配额 × 源闸门 ×
  排名翻倍考核（`_RANK_RULE.md`）；无配额组保留空槽位、不建空任务。
- **口径同步**：skill `topics/03-publish-rhythm.md`；工作区 `00-rules-detail.md`、`03a-rhythm-details.md`、
  `11-ops-playbook.md`、`14-group-rules.md`、`MEMORY.md` 铁律 21b；`DEV_BACKLOG.md` 条目/详情/注记、
  `HANDOVER_WEEKLY.md` W48 当周段与批次表。
- **校验**：`check_doc_layers.py` / `check_patch_versions.py` / `doctor.py` 全绿，基线重生成。

## 1.3.14（2026-11-27，文档字数上限分层调整；本地更新，尚未提交或发布）

> 触发：用户要求「重新评估文字上限是否合理，现在 AI 的进度是否可以调整」。
> 体检发现 MEMORY.md 6612 字符超旧上限 1112、多个 L0 余量个位数字符
> （`INSTRUCTIONS.md` 仅余 7），已实质阻碍规则迭代；同时当前模型上下文容量远大于这些上限。
> **仅调整上限与制度表述，不改任何业务规则、`check_doc_layers.py` 未改（其退出码本就正确）**。

- **`tools/doc_layers.json` 分层调整**：工作区入口 5500/90→**7500/120**、工作区详情 10000/260→**12000/300**、
  其他 L0 6000/180→**8000/200**、L1 详情 9000/260→**12000/300**；`_limit_note` 记录三段沿革。
- **`DOC_LAYOUT.md`** 同步上限表，并修订 11-07 裁定为「**优先拆分；高频硬规则的结构性超限可调上限**，
  须改配置+本表+CHANGELOG 留痕，仍不得用门禁豁免绕过」。
- **误报纠正**：上一轮报告称 `check_doc_layers.py` 返回 exit 0 是门禁缺陷——实为验证命令把 `tail`
  的退出码当成脚本的。脚本第 337 行本就返回 `1 if problems else 0`，实测超限状态退出码 = 1，**无需修复**。

## 1.3.13（2026-11-27，工作区三区存放约定同步；本地更新，尚未提交或发布）

> 触发：用户裁定「删除范围必须靠文件夹限制，不能每次删除时判断；存放时按约定保存，然后白名单保护」。
> 本次为**文档/约定同步 + 收口边界指针**，skill 侧无发布运行行为变更。

- **`topics/09-cleanup.md` 重写清理口径**：以 `_KEEP`/`_ACTIVE`/`_EXPIRED` 三区物理隔离替代旧「必删/归档/保留」判断式清理。补两步流程（`--dry-run` 标记报告 → 用户确认 `--apply` 外移回收站）、关联在归位时保护（`_KEEP/_REFERENCED` + 来源索引）、长期资产永久白名单、报告自指坑。旧口径标为「历史参考、不再执行」。
- **`daily-closeout-guard` 1.4.1→1.4.2**：§五补「不做历史清理」边界——收尾第 4 步只外移当日锁，历史清理走 `_ZONE_CONVENTION.md`，每周日 22:30 自动化只出报告。`META.json` 与 `INDEX.md` 版本列同步。
- **`SYSTEMS.md` X7** 补一条交叉判定：历史清理不属收口范畴，独立走三区机制。
- **工作区侧（非 skill 树，随包文档引用）**：`xhs_publish/_ZONE_CONVENTION.md`、`_organize_zones.py`、`_cleanup_expired.py`；归位已完成（`_KEEP` 2109 / `_ACTIVE` 188 / `_EXPIRED` 7312 文件），bug 台账与升级记录永久白名单。旧 `_auto_cleanup_7d.py` 弃用，清理只留 `_cleanup_expired.py` 一个入口。

## 1.3.12（2026-11-07，交接按周管理；本地更新，尚未提交或发布）

> 触发：使用方裁定「**handover 后续按照周管理，方便开发端分批执行**」。
> 按「手工复制到 Git 处」流程，改动全部落在 skill 树内随包走。**仅文档与记录，无运行行为变更**。

- **新增随包 `HANDOVER_WEEKLY.md`**：静态基线卡 `HANDOVER.md` 与滚动周台账分工；
  周编号＝ ISO 周 `YYYY-Www`（周一至周日，用脚本计算）；固定节奏为
  「周一开盘新增当周段 + 顺延留痕 → 周内开发端只领一个批次（默认 ≤2 项）→
  单项完成登记版本与验收并重跑基线 → 周末收口全套体检」。
  周段写定后不回改，纠错用「补记」；批次调整须留「原批次 → 新批次 + 原因」。
- **批次排期（建议，可调）**：W45 收口周不领；W46 = DEV-03 + DEV-04；
  W47 = DEV-02；W48 = DEV-01（最大，单列一周）；W49 = DEV-05（依赖 DEV-03/04）；
  DEV-06 = 📋 阻塞、不排周。`DEV_BACKLOG.md` 增「批次」列与
  🔄 开发中 / ⏭ 顺延 状态，并写清完成时的登记动作。
- **待拍板项集中登记**（周台账第三节，不再散落在对话里）：DEV-06 任务树口径、
  P-012 W 组豁免 AI 门禁口径、标记体系 5 项；每项都写明「未拍板前维持的默认行为」，
  避免开发端误当已授权。
  > 补记（2026-11-08 00:08 日终收口）：**P-009 已结案** —— 列出自动化实测
  > 天气每日 08:00 条目 **ACTIVE**（新 id），功能与口径都在，无需重建或拍板；
  > 待拍板由 4 组降为 **3 组**。周台账第三节已同步。
  >
  > 补记 2（同次收口）：盘点发现 `daily-closeout-guard/helpers/bug_ledger.py`
  > 在 `--root <工作区根>` 时读根目录 11-02 旧台账，未闭环数长期偏小（15 vs 实际 24）。
  > 按「大需求登记在册」新增 **DEV-07**（W47，业务台账 B-135），**本版不改脚本**；
  > 收口临时口径为显式 `--root <workspace>/xhs_publish`，已写入周台账与次日交接卡。
- **交接卡对齐实物**：`HANDOVER.md` 增 §零「按周交接」；§五 版本台账
  root 1.3.9→**1.3.12**、`publish-interval-guard` 1.6.1→**1.6.2**、
  `update-checker` 1.5.0→**1.5.1**（此前卡与实物不符）；§九 补登记漏掉的
  1.3.10 / 1.3.11 与本版 1.3.12 三行，满足「一条改动 = 一次登记」纪律。
- **指针**：`SKILL.md`、`UPDATE_LOCATIONS.md`、`DEV_BACKLOG.md` 均指向周台账；
  `UPDATE_LOCATIONS.md` 随包记录表新增 `HANDOVER_WEEKLY.md`。
- 版本：root **1.3.12**；未改任何 patch 代码、patch 版本、规则正文或运行态。
- 验证：`doctor.py` 全绿、unittest、`check_doc_layers.py` 12 条、patch 版本一致、
  `gen_handover_baseline.py --check`、门禁双场景（Git 严格 / 本机放行）；
  验证日志留在业务工作区，不随包。

## 1.3.11（2026-11-07，生产端口径修订；本地更新，尚未提交或发布）

> 触发：使用方三条裁定 —— ① 每日配额存在、生成不确定性允许次日补发、补发可超配额故须受限；
> ② 单篇超字符上限应拆分到可追溯的关联文件；③ 运行方 AI 是生产端，简单需求随时改，
> 大需求登记在册等开发端。按「手工复制到 Git 处」流程，改动全部落在 skill 树内随包走。

- **配额与补发口径（铁律 11j）**：明确配额**存在且有效**、是当日**新稿**上限；
  生成不确定性（写稿失败 / 无合规源 / 门禁判红 / 进程中断）导致的「有稿未发」允许次日补发；
  补发叠加新稿可超配额，故受 Z 纪律、总量 28 篇与 06:00 硬收口约束。
  澄清源闸门「无源归零 / 下调总量」**只作用于当日新稿检索**，
  **不等于取消配额或禁止 Z 补发**。落点：`topics/14-group-rules.md` 第 6 条、
  `topics/03-publish-rhythm.md` 新增小节、`topics/00-rules-detail.md` 附录；
  工作区 `MEMORY.md` 铁律 11j 与运行版同步。
- **文档拆分（用户裁定「可追溯即生效」）**：`topics/03-publish-rhythm.md`
  由 9644 → **8516** 字符，次要内容（多批串行细节 / 任务树沿革 / 白天超时预算）
  移入新建 `topics/03a-rhythm-details.md`（2532 字符），主文件留 `topics/...` 形式引用；
  工作区运行版同步拆分（9882 → 8572，关联文件 2714 字符），`MEMORY.md` 展开阅读段加引用。
  `check_doc_layers.py` 的引用存在性 / 孤儿文件 / 锚点三道检查全部通过。
- **口径更正**：`check_doc_layers.py` **确实校验**工作区 `topics/` 单篇体量
  （`tools/doc_layers.json` 的 workspace-memory：`limit_main=5500` / `limit_detail=10000`），
  只是不校验 skill 树 `topics/`；`DOC_LAYOUT.md` 表格的 2900 / 9000 是旧值，
  已改为配置实值并注明「以 `doc_layers.json` 为唯一权威」。
- **分工与登记册**：新增随包 `DEV_BACKLOG.md`（DEV-01~06），
  `UPDATE_LOCATIONS.md` 增「生产端 / 开发端分工」；工作区 `_SKILL_OPT_BACKLOG.md`
  追加第七节与踩坑记录 6 / 7，两边按编号互引；根 `SKILL.md` 与 `HANDOVER.md` 加指针。
- **回归修复（生产端直接处理）**：新增 `topics/03a-rhythm-details.md` 后，
  `tests/test_init_workspace.py` 硬编码「恰好 15 个 md」的断言失败，`doctor.py` 的 unittest 步阻断。
  改为「与模板逐文件一致 + 每个文件在主入口都有引用」—— 以后按 `DOC_LAYOUT.md` 再拆文档
  不必改测试，且把「文件可追溯」变成被断言的约束。
- **可追溯性**：`MEMORY.md` 的长同步记录段移入 `topics/00-rules-detail.md` 附录 A，
  主入口只留指针（守住 5500 上限）；三条裁定原文落在附录 B。
- 版本：root **1.3.11**；未改任何 patch 代码或 patch 版本，`HANDOVER_BASELINE.md` 已重生成。
- 验证：`doctor.py` 全绿、`check_doc_layers.py` 12 条、unittest、patch 版本、
  baseline `--check`、门禁双场景；验证日志留在业务工作区（不随包）。

## 1.3.10（2026-11-07，适配复核后修订；本地更新，尚未提交或发布）

> 触发：把 1.3.0 → 1.3.9 的本地升级做独立适配复核，发现「本机复制包部署」与
> 「维护方手工复制到 Git 处发布」两种形态被当成同一种形态处理。完整复核记录见
> 业务工作区 `C:/xhs/_upgrade_1107/_ADAPTATION_REVIEW_1107.md`（不随包）。

- **门禁双场景**：`tools/check_public_release.py` 新增 `--allow-non-git`（默认仍严格）。
  本机目录无 `.git` 时跳过 tracked-path 检查但**全树内容扫描照常**；`tools/doctor.py`
  调用时带该开关，并在体检输出标注部署形态。复制到 Git 仓库后**必须不带该开关重跑**，
  否则公开发布门禁形同虚设。补 3 项回归用例（`tests/test_tool_gates.py`）。
- **修复并发锁竞态**：Windows 上另一进程持有 `msvcrt` 字节锁时，`os.open` 同一锁文件会返回
  `PermissionError(EACCES)`；原实现把它当参数错误（`exit 2`），导致并发 `reserve` 随机失败、
  `unittest`/`doctor` 间歇性阻断。把 `os.open` 纳入同一重试循环与 deadline 后，8 轮复现
  全部为 `[0, 3]`（一个成功、一个同标题拒绝）；`tests/test_runtime_state.py` 改为固定 3 轮回归。
- **口径修正**：`publish-interval-guard/helpers/publish_interval.py` 头部「版本沿革」补上
  2026-10-31 的 6–14 分钟（360–840 秒）现行档，明确历史档不得当现行规则。
- **监控边界澄清**：`update-checker` 只监控 A2 Fork，**不监控本 skill 自身发行仓库**；
  `SKILL.md` 增「监控范围边界」并给出人工 `git ls-remote` 核对口径（v1.5.1）。
- **流程与记录**：`UPGRADING.md` 新增「手工复制到 Git 处」章节与发布前清单；
  `HELP.md` 增非 Git 部署 Q&A；`UPDATE_LOCATIONS.md` 增部署形态与必带记录清单；
  `HANDOVER.md` 补 1.3.10 复核记录并把旧的推送状态标注为需实测。
- **状态清单**：明确复制/整包替换时必须保留的四类本机文件（`.venv/`、`*/state/*.json`、
  `runtime/config/`、`runtime/tmp/`），其中 `core-overrides/state/applied.json` 是覆盖层指纹，
  丢失会引发假 `DRIFTED`。
- **规则回灌**：明确升级后须把 `topics/` 的现行规则合并回业务工作区
  `.workbuddy/memory/topics/`（工作区保留真实端口、Skill 保持脱敏占位符）。
- **文档自洽（P2）**：`CHANGELOG` 1.3.9 补「无运行行为变更仅对单版成立」的跨版本提示；
  `HANDOVER.md` 把「脚本无硬编码绝对路径」改为准确表述 ——
  `tools/runtime_paths.py` 的 `WORKSPACE` 仍有 `or "C:/xhs"` 缺省回落（本机未设
  `XHS_WORKSPACE`，删掉会打断现有发布链，故**不改行为，只补注释**并要求换机显式设变量）。
- **已确认无需改动**：`topics/07-platform.md` 等命令示例中的 `<PORT_PUBLISH>` 占位符确有
  「不可直接执行」的观感，但 `HELP.md`「二、变量与工作区」已有全局替换说明；
  就近再加提示收益有限，保留现有口径。
- 版本：root 1.3.10、`publish-interval-guard` 1.6.2、`update-checker` 1.5.1；
  `HANDOVER_BASELINE.md` 已重新生成。
- 验证：`doctor.py` 全绿、56 项 unittest 连跑 2 次通过、patch 版本登记、
  `check_doc_layers.py`、`gen_handover_baseline.py --check`、`check_skill_name_collisions.py`、
  `ensure_compatible.py --refresh`；门禁双场景分别实测 exit 2（Git 侧严格）与 exit 0（本机放行）。
- **跨版本提示**：本次是 1.3.0 → 1.3.9 + 1.3.10 的跨度，1.3.1 起引入独立 runtime / 覆盖层 /
  状态外置 / 间隔 360–840，不能按 1.3.9 单版「仅文档更新」判断影响面；见 `UPGRADING.md`。
- **已知未修（doctor 全绿 ≠ 无风险）**：统一登记到随包 `DEV_BACKLOG.md`
  （DEV-01 更新检查器双 feed、DEV-02 `applied.json` / `accounts.json` 纳入状态快照、
  DEV-03 skill `topics/` 体量校验、DEV-04 上限表与配置一致性校验、DEV-05 规则副本同步工具、
  DEV-06 任务树口径统一〔📋 待使用方拍板〕）。每条含现象 / 证据 / 当前规避 / 建议 / 验证方式；
  **1.3.12 起按周批次执行**，排期与顺延见 `HANDOVER_WEEKLY.md`，📋 项不排周。
  ⚠️ **1.3.10 原第 ① 条已更正**：`check_doc_layers.py` 确实校验工作区 `topics/` 体量，
  只是不校验 skill 树 `topics/`；`03-publish-rhythm.md` 的超限已在 1.3.11 用拆分解决。
  > **2026-11-16 03:5x 批量结项补记（不新增版本号）**：上列 DEV-01 / DEV-02 / DEV-03 /
  > DEV-04 / DEV-05 / DEV-07 已于 11-16 由生产端 5 路开发代理直接完成并验收
  > （`doctor.py` 全绿、61 项 unittest 通过、改动脚本留 `.bak1116*` 备份），从「已知未修」移除；
  > 对应业务事故 B-158 / B-159 / B-161 / B-162 / B-163 ✅ CLOSED、B-160 🟡 部分已修。
  > DEV-05 本次仅交付 dry-run 只读能力（`--apply` 回灌未实现，全能力留 W49 后续）；
  > **DEV-06 仍 📋 待使用方拍板、未修，不排周**。详见 `DEV_BACKLOG.md` 状态列、
  > `HANDOVER_WEEKLY.md` 当周段「2026-11-16 03:5x 批量结项」补记与两份 `_BUGS.md`。

## 1.3.9（2026-11-07）

- 明确首次安装必须克隆完整仓库，并使用系统 Python 创建目标机器本地 `.venv`；不依赖 VS Code Skill 缓存或复制虚拟环境。
- 安装指引先检查 setup 成功与解释器存在，再执行后续初始化，避免在首次创建前调用失效的 `.venv\Scripts\python.exe`。
- 仅安装文档与版本记录更新，无运行行为变更。
  ⚠️ **本条只对 1.3.8 → 1.3.9 单版成立**：从 1.3.0 直接跨到 1.3.9 时，中间版本含独立
  runtime、覆盖层、状态外置、间隔 360–840 等**运行行为变更**，不可按本条判断影响面；
  按 `UPGRADING.md`「跨版本升级」逐版评估。

## 1.3.8（2026-11-07）

- 将公开 Markdown 中的本机端口值替换为 `<PORT_PUBLISH>` / `<PORT_COMMENT>`，清除维护机路径和自动化标识。
- 补充占位符、本机工作区变量和端口自检变量的安装说明；澄清自检环境变量不是运行脚本的全局端口覆盖。
- 扩大公开发布门禁的机器专属路径检测，并让交接基线扫描所有 Markdown 文档中的裸端口值。
- 版本与基线更新；无运行行为变更。

## 1.3.7（2026-11-07）

- 澄清 GitHub 仅发布受跟踪源码，不上传 `.venv/`；推送不影响部署机器环境。
- 明确更新已有安装必须保留原路径中的 `.venv/`，禁止先删除或清空整个安装目录；同步更新安装、运行维护和升级说明。
- 移除已过期的“1.3.6 尚未推送”提示。
- 仅文档口径修订，无运行行为变更。

## 1.3.6（2026-11-06，本地更新，尚未提交或发布）

- 完成分组任务树、任务状态与台账边界复核：按当天实际分组动态建子任务；每日稿件、排名和任务结果留在业务工作区，`publish_log.json` 仅作发布间隔状态。
- 明确新工作区初始化只复制强制规则并创建空目录，不迁移业务结果或假定执行器已安装。
- 将 15 份 Patch changelog / incident 原文移至仓库 `history/patches/` 保留；在原 references 位置保留简明三列事故处置表或历史指针。
- 将二维码目检白名单默认迁至 `<workspace>/.state/covers/`；旧址仅在新址不存在或内容一致时迁移，冲突时停止，不覆盖任一副本。
- 源码快照不再收录 `state/` 下的 JSON；备份工具另存发布台账和白名单，生成 SHA-256 清单，并保留业务状态历史。
- 将 9 份旧核心快照与上游参考 clone（共 10 个冲突技能入口）安全迁出仓库扫描范围；外置 SHA-256 清单校验副本完整，仓库内撞名检查通过。
- 配置 Local Agent Host 每日 10:00 执行快照；本轮实际生成源码快照和台账快照。备份未加密且同机，不等于异机/离线备份。
- 通过 GitHub 核实 A2 `main` 仍为基线 `b043748282a57e347c52f517dfb59819121134ab`，评估并清除对应 pending 通知；本地更新器当次检查因网络重置失败。
- 版本：root 1.3.6、`cover-image-rules` 1.8.3；不迁移、重建或更新现有 `.venv`。
- 验证：52 项 unittest、patch 版本检查、文档分层检查通过；本轮完整 doctor 未运行。

## 1.3.5（2026-11-06，本地更新，尚未提交或发布）

- 复核交接事项，从业务工作区的分组及排名规范提炼可随 Skill 分发的分组规则，不携带每日业务结果。
- 补齐速查卡的源闸门及 Z 纪律，消除高峰发布时段冲突，登记八个发布 patch 入口。
- 修正索引中过期的状态路径、地域和专题规则摘要，以及运行态路径说明中的锁语义。
- 精简 Patch 索引表并指向各权威规则入口，保留版本检查需要的字段。
- 更新新工作区初始化测试、版本号和机器交接基线；未改变既有虚拟环境和业务台账。
- 核实可见的 Local Agent Host 无已配置自动任务；其他调度器状态仍待确认，未擅自创建长期任务。
- 核实旧 SHA `b006891` 匹配本机历史 `aus666666/red-book-skills` 检出，不属于当前 A2 仓库；保留待确认状态。

## 1.3.4（2026-11-06，本地更新，尚未提交或发布）

- 统一现行专题时段、评级块及源闸门配额口径，同步业务工作区对应规则。
- 修正 A2 移植流程、交接卡历史步骤、发布锁语义、依赖清单及封面检查退出码说明。
- 区分维护方环境构建方案和使用方已安装环境；setup 在已有 `.venv` 时拒绝修改，补充安全迁移说明。
- 按用户边界口径补全规范内容：从 `C:/xhs` 回收被误剥离的规则说明到 skill `topics/`，并保持端口脱敏占位。

## 1.3.3（2026-11-06，本地更新，尚未提交或发布）

- 复核 demo 交接清单和源码；修正工作区天气规则及规则副本中的旧发布台账路径。
- 修复版本快照从仓库根目录采集时误带账号配置、Cookie、浏览器 profile、Git 元数据和运行临时文件；新增回归测试。
- 更新交接卡验收状态，并明确待处理的旧技能副本冲突、历史任务与备份安排。

## 1.3.2（2026-11-06，本地更新，尚未提交或发布）

- 新增新机器业务工作区初始化工具：从随包规则建立入口和详情索引，拒绝覆盖已有 memory。
- `update-checker` 升至 1.5.0：到期检查 A2 `main` 提交，即使项目版本不变也能发现更新；未评估提交持续提示直至确认。
- 完善新机器安装、业务数据保护及上游 core 更新流程；更新检测只提示，需经差异评估、适配和验证后更新 core。
- 修复 Windows 非 UTF-8 环境中 setup 输出失败，无法写入环境兜底时明确报错。

## 1.3.1（2026-11-06，本地更新，尚未提交或发布）

- 基于 patches `main` 的 `7ef76318bd7cb3265b9322faf95e71928ff0cf38` 整合 1106 demo，采用独立 runtime、权威覆盖层和外置运行状态架构。
- 加入日终收口、Tab 守卫、封面唯一性和二维码检查，并更新发布、评论、风控和 Windows 兼容规则。
- 发布间隔统一为 360–840 秒；保护已有发布台账，强化并发锁、状态迁移和损坏输入的失败处理。
- 同步安装、交接和规则文档，新增迁移、封面及门禁回归测试。
- 受管 runtime 覆盖文件及版本清单见 [HANDOVER_BASELINE.md](./HANDOVER_BASELINE.md)；各 patch 的详细历史见各自的修改记录。

当前 A2 参考基线为 `b043748282a57e347c52f517dfb59819121134ab`。本地工作树未提交、未推送，远端 clone 不包含以上更新。
