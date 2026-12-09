# GLOBAL AV INSIDER Adapter — 项目适配说明

> **仅当目标项目是 GLOBAL AV INSIDER 时加载。** 本文件是适配层，不是 Skill 的存在前提；
> 删除本文件不影响通用方法论可用。
> 盘点基准：2026-12-09 只读核查（`develop`）。路径均为仓库相对路径，能力以**实际代码为准**。

## 1. 权威入口与启动规则

1. 先读项目根 `AGENTS.md`：它规定项目所有者是范围、优先级、凭据、外部副作用、预算与 push/merge 的唯一权威。
2. 按 `AGENTS.md` 的 ACP 强制启动规则读 `agent-continuity/OWNER-DECISIONS.md`（**有效授权权威源**，截至 2026-12-09 记录至 G8）、`CURRENT-STATE.md`、`HANDOFF-CURRENT.md`、`AGENT-REGISTRY.md`。
3. 读 `docs/KNOWLEDGE-BASE-INTEGRATION.md` 定位任务相关实践条目。
4. **AI 入口说明（重要）**：GAVI 仓库本地**没有** `AI-INDEX.md`。`AGENTS.md` 指向的中央工程知识库唯一入口是远端
   `https://github.com/ninja-liu/engineering-knowledge-base/blob/main/AI-INDEX.md`。
   用只读方式获取（`gh api repos/ninja-liu/engineering-knowledge-base/contents/AI-INDEX.md -H "Accept: application/vnd.github.raw+json"`），
   按其中的「渐进式加载」规则逐层读取：**不要**默认加载整个知识库。
   核心硬规则：先读入口再决定读什么；只加载当前任务需要的一层；`EXPERIMENTAL` 不得当标准；
   `Scope: project:*` 只读「为什么」不照抄；发现文档不一致要登记而不是自行选一个；
   复用优先（P6）、风险分级交付（P7）、分支生命周期纪律、报告发布与 CI 治理。
5. 内容定位以 `OWNER-DECISIONS.md` 的生效决策为准。Skill 的「全球热点 + Pro AV 产业」双层策略是**工作方法**；
   若与项目当前定位不一致，记录差异并按项目权威决策收敛，**不擅自改写项目定位**。

## 2. 可复用能力清单（先复用，不重复开发）

### 2.1 采集与入口发现

| 能力 | 代码 |
|---|---|
| RSS/Atom 解析（含 `parseTolerant`） | `backend/.../module/source/RssAtomFeedParser.java` |
| RSS 采集 worker | `backend/.../module/source/RssAtomIngestionWorker.java` |
| HTML 正文抽取（JSON-LD / OpenGraph / 结构容器） | `backend/.../module/source/HtmlArticleExtractor.java` |
| 列表页链接抽取 | `backend/.../module/source/HtmlListingExtractor.java` |
| 自适应抽取与来源配置 | `SourceAdaptiveExtraction.java`、`SourceExtractionProfile.java` |
| 受控 HTTP 传输（含访问边界） | `CollectorHttpTransport.java` |
| 入口诊断、Feed URL 重定向建议 | `crawler/platform/EntryPageDiagnostics.java`、`source/FeedUrlRedirectAdvisor.java` |
| 平台侧批次交付 | `crawler/platform/PlatformNode.java`、`FeedCollector.java`、`BodyUpgrader.java`、`HtmlListingEnhancer.java` |

用法：Step 1–2 优先读项目现有的来源登记与采集结果，**不另写采集器**。Sitemap/HTML 列表入口用现有的抽取与诊断能力；能力不可用则改用只读本地文件或手工来源清单，并在 `progress.gaps` 记录。

### 2.2 正文、去重与事件关联

| 能力 | 代码 / 结构 |
|---|---|
| 内容入库与 URL 身份 | `module/content/ContentIntakeService.java`；`uk_content_source_url_identity(source_id, domain_id, domain_config_version, canonical_url_sha256)` |
| 抽取快照读 API | `ContentExtractionQueryService.java`（`latest` / `bestAvailable` / `history` / `feed`） |
| 快照 append-only 历史 | `uk_extraction_content_run(content_id, ingestion_run_id)` + `INSERT IGNORE` |
| 交付记录 ↔ 服务端内容精确关联 | `understanding/reading/CrawlerContentReconciler.java`（`URL_EXACT`；**明确禁止**用 `contentSha256` 作跨抽取器身份键） |
| 来源独立性判定 | `understanding/reading/SourceIndependenceJudge.java` |
| 事件/图谱与新闻处理管线 | `ContentGraphPipeline.java`、`understanding/reading/NewsProcessingPipeline.java` |
| 桥接与结果结构 | `crawler/CrawlerIngestBridgeService.java`（`DeliveryItem` / `Result`） |

**Step 4 必须沿用 `CrawlerContentReconciler` 的精确关联键**：规范化 URL / canonical URL / 项目已有 `content_id`。
禁止用标题、模糊 URL、相似正文或正文哈希做事件合并。快照 append-only 是既有设计，不新建版本体系。

**正文来源与证据状态**：`frontend/src/api/body-provenance.ts` 的三维度契约
（`origin` / `upgradeState` / `evidenceState`）说明 `FEED_CONTENT` 只是 feed 派生正文，
`SELECTOR` 等方法名不等于质量合格。写稿时不得把 feed 正文表述为出版商完整正文。
相关报告：`docs/sources/activation/BODY-EVIDENCE-SEMANTICS-20261209.md`。

### 2.3 AI 分析、存储与接口

| 能力 | 代码 |
|---|---|
| 富化/实体提示/信号 | `module/content/NewsEnrichmentService.java`、`t_content_enrichment_result` |
| 本地 Agent 批次编排 | `module/understanding/localagent/LocalAgentBatchOrchestrator.java`、`LocalAgentBatchPlanner.java`、`LocalAgentDeliveryChain.java` |
| 内容/证据/抽取存储 | `t_content_item`、`t_content_source_evidence`、`t_content_extraction` |
| 查询接口 | `frontend/src/api/` 下 `content.ts` / `discovery.ts` / `events.ts` / `entities.ts` / `extractions.ts` / `sources.ts` / `ingestion.ts` / `graph.ts` / `domains.ts` |
| 草稿与送审 | `module/content/EditorialDraftController.java`（`PUT /{draftId}`、`POST /{draftId}/submit`、`/review`、`/revoke-approval`） |
| 发布任务 | `module/publishing/PublicationJobController.java`、`PublicationJobService.java` |

用法：Step 8–11 优先用**只读**查询接口获取已有事实与事件；草稿结构对齐项目现有 `EditorialDraft` 概念。
本 Skill 第一阶段**不调用任何写接口**，不写生产库、不提交送审、不创建发布任务。

### 2.4 RIE 与调查能力

GAVI 文档将 RIE（Research Intelligence Entity）记为**独立项目接口协作**，历史任务中处于暂停/规划状态。
按 `investigation-method.md`：RIE 或调查类 Skill 可用时**可选**复用；不可用时不强制、不等待、不标记为失败，
改用本 Skill 的调查清单并在 `progress.gaps` 记录。禁止修改 RIE Relation Taxonomy 或 Event Resolution 冻结边界。

## 3. 结果记录方式

- 进度、证据包、草稿写到调用方指定的**本地路径**（例如项目外的临时工作目录），不写生产数据库。
- 每个事件簇记录项目已有的 `content_id` / `canonical_url_sha256`（若可获取），便于下一轮精确增量。
- `fact_check` 的证据等级若与项目体系不同，记录映射关系；**不修改项目 `verification_status`、事件判定或事实独立性体系**。
- 记录 `progress.gaps`：哪些项目能力未找到、哪些接口未授权、使用了什么替代方式。
- 每次运行写 `run` 统计与 `publishing.auto_publish: false`。

## 4. 项目政策与边界（必须遵守）

- 来源访问遵循 GAVI 现有 OWNER 政策与既有访问控制；**不绕过**登录、付费墙、验证码、身份验证、robots 或限流。
  政策文档存在不等于代码已符合新政策，以实际可达性与授权为准。
- G1/G3、跨主机来源与来源扩围按项目冻结状态处理；不启用新来源、不改来源状态或访问范围。
- 不部署、不写生产库、不执行 DDL、不启动 Worker/Scheduler、不执行真实 ACK/重放、不调用付费 AI API、不真实发布。
- 不修改 GAVI 核心系统架构、数据模型或 Event Resolution 冻结边界来适配本 Skill。
- pending ACK 历史包保持不删除、不覆盖、不 ACK、不重放。
- 涉及共享远端的多 Agent 分支/PR/worktree 操作，遵循中央知识库的分支生命周期纪律；本 Skill 默认不创建分支。

## 5. 已知缺口（如实记录，不虚构能力）

| 缺口 | 现状 | 替代方式 |
|---|---|---|
| 平台 manifest 证据未进入服务端读链路 | `DeliveryItem` 无证据信封，`ExtractionSummaryView` 无对应字段，前端 `evidenceState` 缺省 `UNKNOWN` | 按 `UNKNOWN` 处理；不推断质量结论 |
| AI-INDEX 为远端中央知识库 | 项目本地无该文件 | 只读远端入口 + 渐进式加载；不可达时按 `AGENTS.md` 与 OWNER 决策执行并记 `gaps` |
| RIE 独立且未接线 | 暂停/规划状态 | 使用本 Skill 调查清单，不强制依赖 |
| 真实运行闭环（#2/#3）未验收 | 无新增真实采集/回执运行证据 | 本 Skill 只做离线/只读与草稿产出，不声称端到端运行已验证 |

> 能力清单来自静态代码核查，**不代表这些能力已在运行环境验证**。使用前按实际可达性确认，
> 不可达时按 `daily-workflow.md` 记录失败与替代方式。
