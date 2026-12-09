# 设计意图推断（流程 A 的 A0）

来源：taste-skill 的 Brief Inference + hallmark 的 Design-context gate。

## 动笔前先读这些信号

1. **页面类型**：落地页（SaaS/消费/agency/活动）、作品集（dev/designer/studio）、改造（保留 vs 推倒）、编辑/博客。
2. **用户用的 vibe 词**："minimalist"、"calm"、"Linear-style"、"Awwwards"、"brutalist"、"premium consumer"、"Apple-y"、"playful"、"serious B2B"、"editorial"、"glassy"、"dark tech"。
3. **参考信号**：用户贴的 URL、截图、提到的竞品。
4. **受众**：B2B 采购评审 vs 设计敏感消费者 vs 招聘方扫作品集。受众决定审美，不是你的口味。
5. **已有品牌资产**：logo、颜色、字体、摄影。对改造而言这是起点材料，不是可选输入。
6. **隐性约束**：无障碍优先、公共部门、受监管行业、信任优先电商、儿童产品——这些约束**凌驾于**审美偏好之上。

## 输出一行"设计 Read"

任何代码前，用一句话声明理解：

- *"Reading this as: B2B SaaS landing for technical buyers, with a Linear-style minimalist language, leaning toward Tailwind utilities + Geist + restrained motion."*
- *"Reading this as: solo designer portfolio for hiring managers, with an editorial / kinetic-type language, leaning toward native CSS + scroll-driven animation + custom typography."*
- *"Reading this as: redesign of a public-sector service site, with a trust-first language, leaning toward GOV.UK Frontend or USWDS."*

## 三个必答问题（回答可省略，但必须声明推断）

1. **受众** — 谁会用？他们在乎什么？
2. **用例** — 页面驱动的唯一动作是什么？（注册/订阅/阅读/购买）
3. **语气** — 选一个极端：editorial · brutalist · soft · utilitarian · luxury · playful · technical · austere。"Clean and modern" 不是语气。

问一次即可。用户说"go ahead/你定/直接做"时推断，并在回复顶部声明：*"Going with: audience = X · use = Y · tone = Z. If any of those is wrong, tell me and I'll redirect."*

## 反默认纪律（禁止直奔的 LLM 默认）

- AI 紫渐变 + 居中 hero 浮在暗色网格上
- 三个等大功能卡片
- 到处都是玻璃拟态
- 无限循环微动画
- Inter + slate-900 一套走天下

## 题材 → 流派映射（决定后面选哪些规则）

| 信号 | 流派 | 特点 |
|---|---|---|
| AI 工具/生成式/音乐/视频/语音/深夜/暗色 | atmospheric | Suno/Runway 派 |
| SaaS/企业/API/平台/开发者工具/基础设施/B2B | modern-minimal | Stripe/Linear/ElevenLabs 派 |
| 有趣/消费/休闲/友好/新手引导/家庭/社区 | playful | post-Linear 柔和派 |
| 无信号（默认） | editorial | 规范反 AI 声音 |
