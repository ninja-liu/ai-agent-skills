# 16 美元、70 美元、100 美元：一份 AI 画像研究里被混用的三个成本数字

> 一篇中文科技报道转述了一份关于 AI 大规模个人画像的论文。真正值得注意的不是「AI 能开盒所有人」，而是能力、可靠性和成本被压缩成了同一句话。

| 项 | 值 |
|---|---|
| 状态 | `DRAFT_ONLY / auto_publish=false / human confirmation required` |
| 数据来源 | GAVI 已归档真实采集正文（2026-12-05）；本轮未联网、未访问一手材料 |
| 形式 | 行业分析（草稿） |

## 事实（均可在归档正文逐字复核）

- F1: 归档批次 IFANR_CN 第 3 条记录（3,512 字符，sha256 3148abf2…）转述了 12 月 1 日一篇名为《AI Agents Enable Mass Profiling》的研究，正文给出 arxiv.org/abs/2612.02638 链接。[S1]

- F2: 该报道称：约 140 名志愿者、89 人完整阅读档案；每份档案平均 12,800 英文单词、12 张照片、成本约 100 美元；80% 的人至少有一项发现令其震惊，准确性自评 8.2/10。[S1]

- F3: 同一报道给出三组成本：AI 以 16 美元达到三位专业私家侦探花 284 美元、约 4 小时取得的 55% 得分；继续到 70 美元把得分提到 78%；生成一份完整档案约 100 美元。[S1]

- F4: 同一报道明确写道：高达 97% 的志愿者在档案中发现至少一处错误，被评估的错误陈述中 13% 被认为可能造成重大伤害；论文因滥用风险未公开 Agent 具体实现。[S1]

- F5: 报道开头提到「AI 攻破比特币底层密码」的传言导致市场波动，并紧接着写明「目前还没有公开证据表明 AI 已经攻破了比特币的密码算法」。[S1]

## 背景

报道借用了 Practical Obscurity（事实上的隐蔽性）概念：公开信息散落在不同站点，过去是「逐条收集的人力成本」在保护普通人的隐私，而不是加密或权限。若关联成本下降，隐私保护的机制本身就变了。[S1] 本轮只使用 GAVI 已归档的真实采集正文，未联网访问论文、平台公告或任何一手材料。

## 分析

- A1（编辑判断，核心信息增量）：标题「AI 已经能开盒所有人」把三件不同的事压成一句——能关联出多少信息（能力）、关联结果有多可靠（97% 档案含错）、做到哪一步要花多少钱（三组成本）。这三件事必须分开写。把 16 美元写成「AI 花 16 美元就能把一个人查个底朝天」是最容易出现的失真：16 美元对应的是「达到私家侦探 55% 得分」，既不是完整档案（100 美元），也不是最高得分（78% / 70 美元）。

- A2（矛盾证据不自行择一）：报道同时给出「准确性 8.2/10、80% 的人感到震惊」与「97% 的档案至少一处错误、13% 的错误可能造成重大伤害」。这不是互相否定的两组数据，而是同一系统在高召回下的低精确度特征：一份上万字、含大量真实信息的报告里混入错误，反而更容易被相信。编辑侧应保留这个张力，不能只取耸动的一半。

- A3（一手 vs 二手，不冒充）：归档里只有中文媒体转述和一个 arxiv 链接（CLAIMED_PRIMARY，本轮未访问）。论文作者还刻意未公开实现，可复现性受限。因此所有数字只能写「据该报道转述」，不能写「研究证实」；当事方与论文作者回应为 not_found，登记为缺口。

- A4（传言隔离）：F5 的市场波动是 RUMOR/E1，且报道自己给出了「无公开证据」的否定。它与论文是两件事，不能用来给论文的可信度背书，也不能写成事实。

- A5（来源独立性）：本轮 100 条真实归档记录中，跨出版商共同引用同一外部链接的样本为 0；IFANR 三条与 SOLIDOT 三条各自引用不同外部站点，不构成同一事件的多来源印证。按注册域聚合会把 gov.cn 下 7 个不同机构误算为一个出版实体，也会把 CGTN 三个子域误算成三个独立来源——两者都错。

## 异议

反方视角：16 美元与 284 美元的对比即便口径有限，仍显示了数量级差异；97% 错误率不代表能力无效，只代表不能自动化采信。本轮未访问论文，因此也不否定论文的结论，只否定把转述升级为已证实事实。

## 对产业与流程的意义

- 对内容与视听产业：当「把散落公开信息关联成个人画像」的成本下降，沉浸式演出采集观众影像/合唱、平台处理 AI 生成音乐与声音仿冒，都属于同一类「采集与生成成本重排权利结构」的问题。归档早报里确有两条相关线索（沉浸式演出上线 Vision 平台、平台调整全 AI 歌曲订阅分成），但都只有单行、无一手的平台公告，按硬门槛只列观察项，不写入结论。

- 对编辑流程：涉及具体个人或企业的严重指控、以及含未证实传言的市场波动，必须人工确认；本稿全部为 DRAFT_ONLY。

- 对增量处理：同一 canonical URL 在不同采集周期正文 digest 会变化（真实增量中已观测到 6 个 digest），判「新事件」不能只看有没有新快照。

## 待补查

- 取得并核对 arxiv 2612.02638 原文、样本构成与 55%/78% 的评分口径

- 确认 16/70/100 美元三组成本各自对应的任务边界

- 查证 97% 错误率与 13% 重大伤害的评估方法

- 寻找论文作者、Anthropic 或平台的原始回应 / 独立复现

- 取得沉浸式演出与平台音乐分成政策的一手公告，再评估 Pro AV 选题

## 来源

- S1 docs/acceptance/evidence/2026-12-05-real-crawl/bundles/IFANR_CN/records.jsonl#3 (real archived article body, 3,512 chars, sha256 3148abf2aabb942d74b32250f808aafa534a27e02871f3bbf94ff52ff236f117)

- S2 GAVI Private Preview read-only runtime_probe 48224951997 (digest drift / snapshot semantics, 2026-12-09)

- S3 skills/global-av-insider-chief-editor/references/fact-checking.md (five-level classification)

## 审查标记

- All paper figures are SUPPORTED_UNCONFIRMED E2 via a single media recap

- arxiv link is CLAIMED_PRIMARY only; not accessed this session

- Bitcoin rumour is RUMOR E1 with explicit absence of public evidence; excluded from facts

- DRAFT_ONLY; auto_publish=false; no first-party response found

## 信息增量

- new_fact: three distinct cost figures (16/70/100 USD) separated by task boundary

- independent_judgement: capability vs reliability vs cost are three different curves; headline collapses them

- contradiction preserved: 8.2/10 accuracy alongside 97% error rate

- actionable: claimed-primary vs verified-primary distinction; registrable-domain misuse as a source-independence trap


---

本稿为 `DRAFT_ONLY`，未对外发布；所有论文数字为「据该报道转述」（`SUPPORTED_UNCONFIRMED / E2`），
arxiv 链接为 `CLAIMED_PRIMARY` 且本轮未访问；比特币相关说法为 `RUMOR / E1`，已排除在事实段之外。
