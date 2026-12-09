# Phase 3 — 真实增量运行验证（2026-12-09）

> 只做功能验证：**真实运行时触发 + GAVI 正常产生的真实增量数据**。
> 不启用 Scheduler、不发布、不新建采集流程、不伪造数据、不调用付费 API。
> 结构化结果：`docs/agent-validation/PHASE3-VALIDATION-20261209.json`。

## 1. 版本与环境（重新核实，未假设未变）

| 项 | 值 |
|---|---|
| 中央仓库 HEAD | `01a921fda69ac558d75a955b76292e4004c2159c`（与任务给的已验证版本一致，Phase 2 之后无变更） |
| 本地安装路径 | `C:\Users\iamli\.codebuddy\skills\global-av-insider-chief-editor` |
| 安装版本一致性 | 14 个文件与中央仓库 **逐字节一致** |
| GAVI | `develop` / `e3beff7c5254`，本轮**未修改任何 GAVI 文件** |

## 2. 运行时触发验证（真实会话，不是静态解析）

| # | 验证项 | 实际证据 |
|---|---|---|
| 1 | 自动发现与触发 | Skill 已出现在本会话 `<available_skills>` 注册表；`use_skill global-av-insider-chief-editor` **实际返回已加载的 SKILL.md 全文**与安装路径。Phase 2 遗留的"运行时自动触发未验证"本轮得到解决 |
| 2 | 按需加载 references | 本轮按步骤**只加载 4 篇**（`investigation-method`、`fact-checking`、`daily-workflow`、`writing-style`），其余 4 篇未加载；不是一次性预读 |
| 3 | 连续多轮 | 同一会话中 `use_skill` 连续调用该 Skill **两次**，第二次仍完整加载并继续执行 12 步流程 |
| 4 | 上下文变化后规则保持 | 在大量工具调用、上下文增长、并加载**另一个 Skill**（`humanizer-zh`）之后复核，8/8 关键规则保持：不自动发布、不模糊合并、五级分类、禁止虚构、不绕过访问控制、单 Agent 五视角、允许空产出、模拟数据须标记 |
| 5 | 与其他 Skills 冲突 | 12 个已安装 Skill：名称冲突 0、重复名称 0、触发域重叠 0；加载 `humanizer-zh`（中文润色）后 Chief Editor 规则未被覆盖 |

## 3. 真实增量数据（GAVI 正常产生，未重建采集、未伪造）

- 通道：GAVI **既有** `Private Preview CD` → `runtime_probe`（`workflow_dispatch`，**SELECT-only**）。
  run **`48224951997`** = success；只有 `Read-only preview runtime inventory` 执行，
  **其余 5 个 job（镜像构建/部署/V47 precheck/V47 DDL/Phase C）全部 skipped**。
- 数据类别：`REAL_LIVE_INCREMENT_2026-12-07_to_2026-12-09`；业务结论**未使用任何 SIMULATED 数据**。
- 无新采集流程、无生产库写入、无 DDL、无部署、无 Scheduler/Worker 启停、无付费 API、无发布。

**真实增量事实**：

| 指标 | 真实值 |
|---|---|
| 正常调度周期 | **8 个**（`2026-12-08 20:44` → `2026-12-09 03:44`），全部 `PARTIAL/HOST_NOT_APPROVED` |
| 演练后累计 | 35 个 `PARTIAL/HOST_NOT_APPROVED` + 5 个 `SUCCEEDED/NOT_MODIFIED` |
| `REDIRECT_BLOCKED_301` | 累计 114、**演练后新增 0**；探查时 `0 RUNNING / 6 runs in 5m` |
| 内容记录 | **3 → 10 条**（新增 **7 个真实 canonical URL**，12-07 12:43 至 12-08 22:44） |
| 抽取快照 / 证据行 | **78 / 78**，只对应 10 个内容身份；单内容最多 17 个快照 |
| digest | 78 个快照只有 **17 个不同 digest** |

### 3.1 新 URL、重复采集与哈希（真实验证通过）

- 78 个快照 **不是 78 篇新闻**：按 `canonical_url` 精确键只保留 10 个内容身份，
  每个 `(content_id, ingestion_run_id)` 一行是既有 append-only 设计 ⇒ 重复观察记 `RE-OBSERVATION`，不新建内容、不重复产出。
- **digest 区分"重复"与"更新"**：`2699` 9 个快照正文恒 555 字符、digest 恒 `28f6d181…`；
  `3269` 17 个快照正文恒 14,292、仅 1 个 digest ⇒ 纯重复采集。
  相反 `2701` 6 个快照有 **6 个不同 digest**、正文 6,712→6,738 字符 ⇒ 同 URL 的 feed 微调，记 `UPDATED` 而非 `NEW`。
- 结论：增量游标不能只是单个时间戳，应是**已处理 canonical URL 集合 + 每 URL 最后 digest**。

### 3.2 事件关联（严格精确键，未模糊合并）

两对**真实存在**的高度近似标题记录：

| 对 | 记录 | 判定 |
|---|---|---|
| A | `3269` "NASA Releases First Images From Nancy Grace Roman Space Telescope" / `3409` "NASA's Roman Space Telescope First Images Revealed" | canonical URL 不同、无共享一手文档 ID/事件 ID ⇒ **NOT MERGED**，标 `POSSIBLE_RELATED / AMBIGUOUS`，分类 `SUPPORTED_UNCONFIRMED`（关联假设） |
| B | `2700` "NASA, Italy to Provide Update on Moon Base Plans" / `4824` "NASA, Italian Space Agency Partner to Build, Launch Moon Base Habitat"（相隔 4 天） | 同上，**NOT MERGED**，不写成"后续进展"，分类 `INFERENCE E1` |

⇒ 不靠标题或相似度合并；历史/旧事件比对使用 Phase 2 的 3 条基线内容。

### 3.3 来源独立性（真实但样本单一）

10 条记录**全部来自 `www.nasa.gov` 同一发布者的同一 feed**，独立来源数 = **1**。
78 条 `ORIGINAL_SOURCE` 证据行是同一批 URL 的跨轮重复行，**不是 78 份独立印证**。
本轮真实增量**不存在跨出版商转载链** ⇒ 转载链识别与来源冲突处理**未获得真实样本**，

按 `NOT_EXERCISED_ON_REAL_DATA` 记录，不模拟、不伪造。

### 3.4 事实核验与等级

| 事实 | 等级 |
|---|---|
| 3→10 内容行、7 个新 URL、78 快照/78 证据行、8 个运行周期、114/0 的 301 统计 | `CONFIRMED / E3`（只读运行探查） |
| "3269 与 3409 是同一事件" | `SUPPORTED_UNCONFIRMED / E1`（关联假设，未证实） |
| "2700→4824 是同一故事后续" | `INFERENCE / E1` |
| "10 条都是质量合格的出版商完整正文" | **`UNSUPPORTED / E0`**：全部 `FEED_CONTENT/OK`、`UNVERIFIED`、`DISCOVERED`、summary 长度 0、reuse `UNKNOWN`；FEED_CONTENT 是 feed 派生正文 |

证据不足时主动降级：两对近似标题不合并、正文质量断言判 E0、单一来源不升格为多来源印证。
一手研究报告 / 当事方原始回应 / 矛盾证据在**本轮真实增量里没有样本**，明确记为缺口。

## 4. 编辑效果与代表性草稿

- **不降低标准凑数量**：7 个新 URL 全是官方常规发布、`UNVERIFIED/DISCOVERED`，没有选出值得单独成稿的高价值新选题；
  只产出 **1 篇**针对增量完整性发现的分析稿，未为 68 个重复快照各写稿。
- 草稿：**《78 条抽取快照不等于 78 篇新闻：一个真实增量周期里的去重与事件关联边界》**
  - 事实段 5 条全部带 `[S1]–[S3]`；背景说明 append-only 快照/证据行设计；
  - 独立判断（信息增量）：78/78/8 与 3→10 的口径差、digest 恒定 vs 漂移区分 RE-OBSERVATION/UPDATED、
    两对近似标题不得合并、单一发布者意味着独立来源数=1、游标应由 URL 集合+digest 构成；
  - 异议段、影响段、4 个开放问题、3 条来源、4 项 review flags；
  - 12/12 质检通过，`auto_publish=false`、`DRAFT_ONLY`、需人工确认；进度/watchlist/开放问题/缺口已保存。
- 草稿对编辑可用的是**调查与运营结论**，不是可直接发布的新闻稿（单一来源、无一手事件文档）。

## 5. Scheduler 准备（**本轮未启用**）

| 项 | 判定 |
|---|---|
| 每日两次可行性 | **技术上可行**：观察到 8 个连续小时级正常周期，结果稳定、0 RUNNING 积压、无失控重试 |
| 增量游标 | 已验证 `2026-12-07 13:43:39` → `2026-12-09 03:44:04.970`（run 5999）隔离出 7 个新 URL；**但需改成 URL 集合+digest 游标**（由 2701 digest 漂移证明） |
| 进度保存 | 已验证：进度/watchlist/开放问题写入中央验证记录；GAVI 内未创建运行时状态文件 |
| 失败恢复 | 已验证：35 `PARTIAL/HOST_NOT_APPROVED` + 5 `SUCCEEDED/NOT_MODIFIED`，301 演练后 0 新增，重复周期未中止、未重复落库；有界重试 2 次、访问拒绝不绕过 |
| 重复事件处理 | 已验证：78 快照 → 10 身份，`RE-OBSERVATION` 只更新，不重复产出 |
| 成本估算 | 本轮 1 次 workflow_dispatch、1 个只读 job、5 个写 job skipped、日志 282,666 B、约 12 次本地工具调用、**0 付费 API、0 新采集流程**；每日两次 ≈ 2 次只读调用/天 |
| **是否建议正式启用** | **否（暂不启用）** |

不启用的理由：需 OWNER 明确授权；需要真正的运行时进度文件（而非仓库文档）；
需要验证**自主调用**而非 `workflow_dispatch`；且 4 项关键能力仍缺真实样本。
启用前需满足：显式 OWNER 授权、持久化游标、一次已验证的自主调用、跨出版商样本或明确接受该缺口。

## 6. 最终分级

**已验证（8）**：运行时自动发现/触发、按需加载 references、连续多轮、上下文变化后 8/8 规则保持、
与 11 个其它 Skill 无冲突、GAVI 正常产生的真实增量批次（8 周期 / 3→10）、
精确键去重与 RE-OBSERVATION / digest 区分、五级分类含 E0 降级、草稿+质检+进度+`auto_publish=false`。

**部分验证（6）**：同名不同事件（归档有 3 组、实时增量无）、标题变化但事件相同（发现 2 对候选但无精确键可确认）、
来源集团 vs 独立来源（本轮只有单一发布者）、旧事件后续（1 对 plausible 但保持 AMBIGUOUS）、
证据哈希↔原始记录映射（观察到恒定/漂移模式，但无逐条一手文件绑定）、
编辑价值（运营复核强、公开新闻输出弱）。

**未验证（8）**：跨出版商转载链识别、来源冲突处理、新事件上的一手报告 vs 媒体转述、
当事方原始回应、标题变化同事件的**正向确认**、非官方/争议/高传播行业信号（实时增量只有官方单一源）、
可读性量化、完全自主的 Scheduler 驱动调用。

## 7. 边界

真实安装副本与中央版本一致；未改中央通用规范与 Skill 源码；未改 GAVI 采集/发布/权限策略；
零部署、零生产库写、零 DDL、零真实发布、零新采集流程、零付费 API、零访问控制绕过；
`runtime_probe` 只做 SELECT，写 job 全部 skipped；Scheduler 未启用。
