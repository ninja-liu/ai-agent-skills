# Phase 2 — 真实 Agent 安装与真实数据业务验证（2026-12-09）

> 只做功能验证：**真实安装 + 一次真实数据业务执行**。不启用 Scheduler、不发布、
> 不做新采集、不调用付费 API、不改通用规范或 GAVI 采集/发布/权限策略。
> 结构化结果：`docs/agent-validation/PHASE2-VALIDATION-20261209.json`。

## 1. 版本说明（与任务描述有出入，如实记录）

| 项 | 值 |
|---|---|
| 任务描述的「当前最终版本」 | `7ddbaf0a2a934d41e28ac142360f34cc5038c94d` |
| 中央仓库实际 HEAD（本轮） | **`1f0e50dd46f82443213bf3140f75108ba306ec02`** |
| 差异 | 之后新增 WorkBuddy 打包机制；Skill 目录内仅多 `workbuddy.json`、`workbuddy/host-project-adapter.md` 两个**发布配置**文件，`SKILL.md`/`references/`/`scripts/` 未改 |
| 实际安装版本 | `1f0e50d`（当前中央版本），全部已安装文件与中央版本逐字节一致 |

## 2. 真实安装与发现验证

| 项 | 结果 |
|---|---|
| 实际安装路径 | `C:\Users\iamli\.codebuddy\skills\global-av-insider-chief-editor` |
| 发现机制 | 该目录是真实 Agent 的 user Skills 目录：安装前 11 个目录与本次会话 `<available_skills>` 中的 11 个内置 Skill 完全一致 |
| 同名冲突 | **安装前不存在同名 Skill** ⇒ 全新安装，未覆盖任何内容 |
| 其他 Skills / 全局配置 | 安装前后其他 76 个文件哈希**完全一致**；未修改任何全局配置 |
| 安装完整性 | 全部已安装文件与中央仓库 HEAD 逐字节一致 |
| 发现结果 | 目录扫描发现 **12** 个含 `SKILL.md` 的 Skill，包含新装 Skill |
| frontmatter | 可解析，`name` + `description` 两字段，`description` 886 字符含触发场景 |
| 触发识别 | 5/5 正确：3 个新闻/情报/核验类查询命中；「改按钮 UI 配色」「PDF 转 Word」不命中 |
| references 实际加载 | 8 篇全部可读、非空、有标题；本轮按渐进式规则实际加载 7 篇（项目专用 adapter 未加载，因未接入 GAVI 私有系统） |
| 声明资源 | `SKILL.md` 中 11 个资源引用 **11/11 可解析** |
| 安装态脚本 | `validate_skill.py` rc=0（8 PASS/1 SKIP/0 FAIL）；`dry_run.py --self-test` PASS |

> 边界：本会话的 Skills 注册表在启动时加载，**未验证运行时自动触发/热加载**。
> 已验证的是目录发现机制、frontmatter 解析、触发条件匹配与 references 实际读取。

## 3. 真实数据业务执行

- 数据来源：GAVI 已归档 **2026-12-05 真实采集批次**（36 个 bundle、100 条记录、
  100 条 delivery、manifest / platform-run / body-upgrade 全在仓库内可查）。
- **真实数据标记**：`REAL_ARCHIVED_2026-12-05`；本轮**未使用任何 SIMULATED 数据**得出业务结论
  （`dry-run-fixture.json` 属模拟样例，未参与）。
- 零新采集、零网络访问、零付费 API、零 DB 写入、零访问控制绕过。
- 按合规边界，选题**只从技术与产业类来源**评分；政治/政府政策/地缘冲突类材料未纳入选题。
- 复用 GAVI 既有能力：`CrawlerContentReconciler` 的 `URL_EXACT` 关联语义、
  `SourceIndependenceJudge` 的独立性分组语义、`ContentIntakeService` 的
  `FEED_CONTENT`/`FEED_METADATA` 与快照 append-only 结论；未重复建设。

### 3.1 选题与九维评分（6 个候选）

| ID | 选题 | 分数 | 处置 |
|---|---|---:|---|
| **C1** | 用了 AI 之后，我变得不幸福了（IFANR，引用厂商研究报告） | **76** | **深度调查** |
| C2 | 沉浸式演出上线 Vision 平台（早报一行，Pro AV 产业信号） | 64 | 硬门槛拦截：无一手材料 |
| C3 | AI 隐私「开盒」指控 | 70 | 硬门槛拦截：涉及可识别个人、无一手材料 ⇒ 人工确认 |
| C4 | WIPO PCT Yearly Review 2026（出版物目录页） | 64 | 观察项 |
| C5 | 「简」/「News」/「Books」导航残页（1/4/5 字符） | 14 | 硬门槛拦截：非文章 |
| C6 | 气候研究闪电频率（社区转述） | 64 | 观察项 |

**空产出纪律**：C2/C3/C5 被拦截或保留，未为凑数量降低阈值。

### 3.2 事件聚类与来源独立性（真实数据）

- 100 条记录 = **100 个不同 URL**，精确重复 URL **0**；按精确 URL/recordSha256 保持 100 个独立事件。
- 发现 **3 组标题完全相同但 URL 不同**的记录（某政策法规栏目 3 条、
  arxiv.org 的 `Artificial Intelligence` 3 条、某央行中文版页面 3 条）。
  ⇒ **按标题合并会凭空造出「同一事件多来源印证」；本轮全部保持分离**。
- 与来源 2 真实运行证据（content 2699/2700/2701）比对：URL 与正文哈希**无重叠** ⇒ 全部记为 NEW，未误标 RE-OBSERVATION。
- 来源独立性：CGTN 三个子域（`news` / `newsus` / `newsaf`.cgtn.com）= **一个媒体集团，不是 3 个独立来源**；
  每个 bundle 的 3 条来自同一 host = 同一来源；arxiv 3 条同名既不是 3 个独立印证、也不是同一事件。
- C1 引用 Anthropic 报告，但归档里**只有媒体转述、没有一手报告** ⇒ 记为 `CLAIMED_ONLY`，
  当事方/第三方回应 `not_found`。

### 3.3 证据链与事实核验（C1）

| 事实 | 分级 | 依据 |
|---|---|---|
| 归档存在 5,155 字符文章，URL 带 utm，feed `Sat, 05 Dec 2026 02:03:35 +0000`、抓取 `03:36:29Z` | `CONFIRMED / E3` | `records.jsonl#1` |
| 重算 `sha256(contentText)` == `delivery.contentSha256`；全批 **100/100** 绑定一致 | `CONFIRMED / E3` | `delivery.jsonl` + `manifest.json` |
| 平台报告 `REAL_ARTICLE_BODY`、`verify.verified=true`；`notVerified` 含 6 项（含 `serverReceiveAndIngest`） | `CONFIRMED / E3` | `platform-run.json`；语义核对 `DeliveryBundle.verifyOnDisk` |
| 厂商研究的 4.21→4.12、0.27、25%/7%、624 回访等数字 | **`SUPPORTED_UNCONFIRMED / E2`** | 仅 1 篇媒体转述；一手报告未访问 |
| 「AI 导致技能退化」 | `INFERENCE / E1` | 相关性≠因果；同一报道自承退化者自信未明显下降 |
| 沉浸式演出上线（Pro AV 信号） | `RUMOR / E1` | 早报单行，无专门报道/公告 |

所有引用数字均可在真实正文中逐字复核。**`verify.verified` 是交付包内部一致性，不是质量验收或事实核验**——
这正是本轮 Skill 阻止的最大误判。

### 3.4 内容草稿（工业分析型，`DRAFT_ONLY`）

标题：**《一份 5,155 字的 AI 报道能证明什么：从真实归档批次看正文证据链的三层边界》**

- **事实段**：上述 F1–F5，逐条带 `[S1]…[S6]` 来源。
- **背景**：`evidenceLevel`（平台正文来源标签）、`verify.verified`（包自检）、
  `extraction_method`（服务端落库）三者语义分离；DB 中不存在 `REAL_ARTICLE_BODY` 枚举。
- **独立判断（信息增量）**：
  1. 交付层自洽 ≠ 来源层标签 ≠ 事实层核验，三层常被混为一谈；
  2. **标题叙事与自身引用数据不同向**：报道称「变得不幸福」，但其转述的研究显示
     生活满意度/自我认知/人际关系基本稳定，且承认技能退化者能力自信并未明显下降；
  3. 样本是厂商自家产品用户、自报量表、无对照组、研究主体自行发布 ⇒ 只能写「据该报道转述」；
  4. 同名不同 URL 与同 host 多记录不能当多来源印证。
- **异议/影响/开放问题**：保留反方视角；提出按 `recordSha256` 透传证据、
  把「自评信心」与「实测技能」拆成两个指标；列出 5 项待补查。
- **来源清单**：6 条，全部指向 GAVI 仓库内真实归档文件或既有代码/报告路径。
- **审查标记**：研究数字全部 E2、未访问一手报告、沉浸式演出仍为 RUMOR、`auto_publish=false`。

（草稿全文与字段见 `PHASE2-VALIDATION-20261209.json` 的 `draft`。）

### 3.5 发布前质检与进度

- 12 项质检全通过；`auto_publish=false`、`DRAFT_ONLY`、需人工确认；
  明确 blocked：真实发布/新采集/生产库写/部署/Scheduler/付费 API/绕过访问控制。
- 进度：1 个已处理事件、3 个 watchlist（C2/C4/C6）、5 个开放问题、3 项能力缺口、
  下一轮追踪提示、有界重试 2 次、精确键去重策略。空产出轮次也必须写进度。

## 4. 质量验证：是否真正改善了编辑判断

用同一批真实数据做**反事实对照**（不用 Skill 的朴素摘要流程最可能犯的错）：

| 无 Skill 会… | 有 Skill 后（可核查） |
|---|---|
| 把 3 组同名记录合并成「多来源印证」 | 100 个精确 URL 事件，0 模糊合并 |
| 把 `verify.verified=true` 当质量/事实验收 | 识别为包内一致性，研究数字降为 E2 |
| 把 1/4/5 字符导航残页当文章 | 硬门槛淘汰（C5=14 分） |
| 把 3 个 CGTN 子域/同 host 3 条算作 3 个独立来源 | 按媒体集团/host 分组，C1 明确单一来源 |
| 由单篇转述写成「研究证实 AI 侵蚀技能」 | 标 `INFERENCE E1`，并点出报道自身反信号 |
| 对 C3 严重指控自动成稿 | 硬门槛保留给人工确认，未产出 |

⇒ **结论：本轮确实改善了编辑判断，而不只是结构更复杂**。草稿的核心价值（叙事/数据张力、
三层证据边界）来自这些规则，不是来自更多字段。

六项质量问题的回答：

1. 改善编辑判断：**VERIFIED_LOCAL**（6 个可核查拦截）。
2. 发现非官方/争议/产业信号：**PARTIAL** —— 发现 IFANR/SSPAI/Solidot 等非官方来源、
   C1 争议、C3 隐私指控、C2 Pro AV 产业信号；但 C2/C3 依规被保留，**其情报价值尚未验证**。
3. 事件关系/避免模糊合并：**VERIFIED_LOCAL**。
4. 区分独立/转载/同源：**PARTIAL** —— host 与媒体集团分组在真实数据上有效；
   但归档中**不存在同一事件的多出版商转载链**，该能力未被真实数据检验。
5. 证据不足/来源冲突/未回应：**PARTIAL** —— 证据不足与未回应已处理（CLAIMED_ONLY / not_found / E2）；
   归档中**无相互矛盾的同事件报道**，来源冲突处理未被检验。
6. 信息增量/事实准确/可读性：**PARTIAL** —— 前两项可核查；可读性属本会话编辑判断，未做用户测试。

**明确未验证**：平台/会话运行时自动触发与热加载；新实时采集；一手 Anthropic 报告、
当事方回应与独立复现；真实跨出版商转载链与来源冲突；GAVI 实时 DB/读 API 对接；
Pro AV 行业语料深度；发布流程；Scheduler；可读性的量化测量。

## 5. Scheduler（**本轮未启用**）

| 项 | 判定 |
|---|---|
| 真实 Agent 安装通过 | 是 |
| 至少一次真实数据业务执行通过 | 是 |
| 可以**提出**每日两次调用规范 | 是（仅提出） |
| **具备启用条件** | **否** |
| 未启用原因 | 需 OWNER 决定；且需先验证运行时自动触发、至少一次真实增量采集周期、进度写入真实路径；不得改变 GAVI 采集/发布策略 |

提出的规范（不启用）：每日两次；以 `progress.last_run_at` 为增量游标，仅处理新信号 + watchlist；
按精确 canonical URL / `recordSha256` 识别重复事件，`RE-OBSERVATION` 不重复产出；
每轮（含空产出轮）写进度；有界重试上限 2 次、blocked 来源记录但不绕过；
`auto_publish=false`，严重指控人工确认。

## 6. 边界

真实安装到用户 Skills 目录（只新增一个目录）；未改 Agent 全局配置或其他 Skill；
未改中央仓库通用规范（`SKILL.md`/`CONTRIBUTING.md` 未动）；
未改 GAVI 任何文件、采集/发布/权限策略；零部署、零生产库写、零 DDL、
零真实发布、零新采集、零付费 API、零访问控制绕过。
