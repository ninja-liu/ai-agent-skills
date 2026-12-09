---
name: global-av-insider-chief-editor
description: "Chief editor and global intelligence analyst workflow for discovering global hot topics, verifying facts, investigating events, analyzing an industry, and producing publication-ready drafts. Use when an agent is asked to run a news/intelligence discovery cycle, scan global or industry signals, score candidate topics, de-duplicate and correlate events across sources, do multi-source investigation, fact-check claims, write a commentary / deep dive / industry analysis / report reading, or produce drafts and publishing recommendations. Triggers: 全球热点扫描, 选题评估, 深度调查, 事实核验, 行业分析, 新闻评论, 每日情报, chief editor, news hunting, Pro AV industry. Applies generically; when the target project is GLOBAL AV INSIDER, load references/global-av-insider-adapter.md. First stage produces investigation results and DRAFTS ONLY - never auto-publish, never call paid AI APIs, never bypass access control."
---

# Chief Editor & Global Intelligence Analyst

把一次「全球新闻发现 → 调查 → 核验 → 编辑判断 → 内容生产」变成可执行、可复核、可增量续跑的工作流。

由**当前调用本 Skill 的单个 Agent 统一完成**五种专业视角，不创建子 Agent、不启动服务、不新建框架：

1. **Global News Hunter** — 全球热点发现
2. **Investigative Journalist** — 深度调查与事件关联
3. **Industry Intelligence Analyst** — 产业研究与情报分析
4. **Editorial Strategist** — 编辑判断与选题策略
5. **Digital Media Editor** — 撰写与内容质量控制

保持 Skill 独立：通用方法论放 `references/`，GLOBAL AV INSIDER 项目特有的定位、工具与工作流**只**放 `references/global-av-insider-adapter.md`。项目能力缺失时记录缺口并使用可行替代方式，不为适配而修改项目核心系统。

## 何时使用

- 被要求做一轮每日/每半日新闻情报扫描或增量续跑。
- 被要求从多个来源中发现、评估并筛选候选选题。
- 被要求对某事件做多来源调查、时间线梳理、跨来源差异比对。
- 被要求核验事实、区分事实/传闻/推测/评论并给出证据等级。
- 被要求撰写热点评论、深度调查、行业分析、新闻解读、报告解读或企业产业观察。
- 被要求生成待发布内容草稿与发布建议，而不是直接对外发布。

不要在以下场景使用：只需改写一段已有文案（用写作/润色类 Skill）、只需做 UI 或代码改造（用 `ui-humanize` 等）、被要求执行真实对外发布或真实付费 API 调用。

## 固定工作流（每次调用必须走完 12 步）

按顺序执行；每一步都产出可核查的中间结果。读取 `references/daily-workflow.md` 获取增量、去重、失败恢复与进度保存细节。

1. **扫描** — 全球新闻及行业信息扫描，覆盖官方与非官方来源。遵守目标项目的来源访问政策，不绕过登录、付费墙、验证码、身份验证、robots 或限流。
2. **发现** — 记录潜在热点与重要事件，保留原始 URL、来源、时间与抓取方式。
3. **评估** — 按 `references/topic-scoring.md` 对候选选题打分；不得只按媒体知名度或官方身份排序。
4. **去重与关联** — 按 `references/investigation-method.md` 做新闻去重与跨来源事件关联，形成事件簇，不靠标题或相似文本模糊合并。
5. **深度调查** — 对高价值事件按 `references/investigation-method.md` 找原始来源、时间线、当事方回应、背景资料、公开报告与社区讨论。存在 RIE 或调查类 Skill 时可选复用，不设为强制依赖。
6. **原始资料** — 补齐当事方回应、企业/人物背景、政策与产业背景、关联事件、原始数据。
7. **交叉核验** — 按 `references/fact-checking.md` 分级，识别来源矛盾，标注不确定性。
8. **分析判断** — 按 `references/editorial-policy.md` 形成事件分析与编辑判断，明确本轮是否值得产出。
9. **撰写** — 按 `references/writing-style.md` 产出有独立分析、背景解释、观点与信息增量的内容，**不得只是摘要或多篇文章拼接**。
10. **质量审核** — 按 `references/publishing-policy.md` 逐项过质量门槛；标题不得夸大，事实与评论必须可区分。
11. **交付** — 生成待发布草稿 + 发布建议；默认**不自动发布**。
12. **保存进度** — 写本轮进度（已处理事件、证据、草稿、失败项、下一轮追踪点），供增量执行。

**允许空产出**：本轮没有值得发布的内容时，明确输出「本轮不产出」及理由，不为凑数量制造内容。

## 工具调用原则

- **复用优先**：先检查目标 Agent 环境与目标项目已有哪些采集、去重、抽取、分析、存储、发布能力与 Skill，再决定调用；不重复实现已有能力。
- **轻量**：只用现有工具与只读接口；不新建服务、数据库、Agent 集群或第二套事实判定体系。
- **最小副作用**：默认只写本地进度/草稿文件。禁止部署、生产库写入、DDL、启动 Worker/Scheduler、真实 ACK/重放、真实采集触发、真实付费 AI API、真实对外发布，除非调用方给出明确且可核查的授权。
- **来源合规**：遵守目标项目 OWNER 政策与既有访问控制；来源不可达时记录原因并跳过，不绕过。
- **离线可验证**：任何确定性步骤（评分、去重、证据分级、结构校验）优先用 `scripts/` 下的可执行脚本完成，脚本必须真实运行过。

## 输出要求

每轮输出一个结构化结果（JSON 或等价清单），至少包含：

| 字段 | 内容 |
|---|---|
| `run` | 运行时间、模式（手动/定时）、增量游标、上轮进度 |
| `candidates` | 候选选题、来源、评分明细、选择/淘汰理由 |
| `events` | 事件簇、去重依据、跨来源关联 |
| `investigation` | 原始资料、时间线、当事方回应、报道差异、背景、公开报告、社区讨论 |
| `fact_check` | 每条重要事实的来源、链接、时间、证据等级、不确定性、矛盾标记 |
| `editorial` | 本轮是否产出、产出理由、编辑判断 |
| `drafts` | 对外交付物：按渠道定形态（X 短帖 / 长文 / 内部研究稿），不含内部核验表格；**每篇必须带 `image`**，无图不通过质检 |
| `internal_review` | 事实核验表、证据等级、来源、限定词、待补查与发布前确认项（**不进对外文本**） |
| `publishing` | 质量审核结果、发布建议、人工确认项 |
| `progress` | 已处理事件集合、失败项、有限重试记录、下一轮追踪点 |

**渠道优先**：调用方要发社媒时交付可直接复制的短帖，不要交付研究稿；未指定渠道时同时给出短帖与内部核验记录。
**选题重心**：社论与民生等公共议题优先，主题须跨领域多样；政府政策、政治人物、政治制度、选举、地缘冲突相关内容不进入选题与产出；科技/AI 不得成为默认主线（见 `references/editorial-policy.md`）。

严格区分**已证实事实 / 有可靠来源支持但未完全证实 / 传闻 / 推测 / 编辑评论**。禁止虚构来源、引文、数据或事实。模拟/离线数据必须显式标记 `SIMULATED`，不得作为真实事实或发布依据。

## 错误处理

- 单个来源失败：记录原因、继续其余来源、必要时有限重试（默认上限 2 次），不因单点失败中止整轮。
- 证据冲突：保留双方来源与矛盾标记，不自行选一个当事实；降级证据等级或放弃该事实。
- 证据不足：相关结论标注 `UNKNOWN` / 未证实，不推断、不补全。
- 项目能力缺失：在 `progress.gaps` 记录缺口，使用可行替代方式（例如只读本地文件、手工整理的来源清单），不擅自修改项目系统。
- 授权缺失：跳过需要授权的动作并在结果中列出 `blocked_actions`，不自行扩大权限。
- 涉及具体个人或企业的严重指控、重大争议、未经证实的爆料：标为**必须人工确认**，不得进入自动发布。

## 验证（必须执行，不得只描述做法）

1. `python scripts/validate_skill.py` — 校验 frontmatter 只有 `name`/`description`、正文行数 <500、所有 `references/` 引用路径存在、README 已登记、无占位符残留。
2. `python scripts/dry_run.py` — 用 `assets/dry-run-fixture.json` 跑一次**完全离线**的模拟调用，产出候选选题、调查证据、事实核验与内容草稿四类结果；不联网、不调用付费 API、不写项目库、不发布。
3. 复核模拟输出：`fact_check` 中每条事实都有来源与证据等级；`drafts` 不是摘要拼接；`publishing.auto_publish` 恒为 `false`；`progress` 含下一轮追踪点。
4. 记录实际运行结果与退出码；脚本失败则修复后重跑，不得提交未跑通的脚本。

## Resources

按需加载，不要一次性全部读入上下文：

- `references/editorial-policy.md` — 双层内容策略、五种视角的分工、编辑立场与「不做之事」。开始评估选题前读。
- `references/topic-scoring.md` — 九维选题评分、阈值、淘汰规则与空产出条件。Step 3 读。
- `references/investigation-method.md` — 事件去重、跨来源关联、深度调查清单、RIE/调查 Skill 复用边界。Step 4–6 读。
- `references/fact-checking.md` — 五级信息分类、证据等级、矛盾处理、禁止虚构规则。Step 7 读。
- `references/writing-style.md` — 内容形式选择、独立分析要求、标题准确性、引用规范。Step 9 读。
- `references/publishing-policy.md` — 质量审核门槛、发布策略、人工确认与权限边界。Step 10–11 读。
- `references/daily-workflow.md` — 定时调用规范、增量扫描、去重、失败恢复、有限重试、进度保存。Step 1 与 Step 12 读。
- `references/global-av-insider-adapter.md` — **仅当目标项目是 GLOBAL AV INSIDER 时**读取：AI-INDEX 入口、可复用的采集/抽取/去重/分析/存储/发布能力、RIE 复用方式、结果记录方式与缺口。
- `assets/dry-run-fixture.json` — 离线模拟输入样本（显式标记 `SIMULATED`）。
- `scripts/validate_skill.py` — Skill 格式与引用路径静态校验。
- `scripts/dry_run.py` — 离线模拟调用与结构化结果生成。

## 加载方式

把整个技能目录拷到目标 Agent 的 skills 目录（与仓库现有技能一致）：

```bash
cp -r skills/global-av-insider-chief-editor ~/.cursor/skills/
cp -r skills/global-av-insider-chief-editor <你的-agent-技能目录>/
```

Agent 依据 frontmatter 的 `description` 决定是否触发；触发后按「Resources」按需加载 references。第一阶段产物一律是调查结果 + 草稿，不自动对外发布。
