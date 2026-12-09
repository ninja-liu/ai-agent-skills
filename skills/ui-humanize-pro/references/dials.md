# 三拨盘 + 设计系统映射（流程 A 的 A1）

来源：taste-skill 的三拨盘 + brief→design system map。

## 三个拨盘（1-10）

每个布局/动效/密度决策都由这三个值门控：

- **DESIGN_VARIANCE**（设计方差）— 1 = 完全对称，10 = 艺术混乱
- **MOTION_INTENSITY**（动效强度）— 1 = 静态，10 = 电影感/物理
- **VISUAL_DENSITY**（视觉密度）— 1 = 艺术馆/留白，10 = 驾驶舱/密集数据

**基线：8 / 6 / 4**。除非设计 Read 覆盖，否则用这个；不要在文件里让用户改，覆盖走对话。

### 拨盘推断表

| 信号 | VARIANCE | MOTION | DENSITY |
|---|---|---|---|
| minimalist / clean / calm / editorial / Linear-style | 5-6 | 3-4 | 2-3 |
| premium consumer / Apple-y / luxury / brand | 7-8 | 5-7 | 3-4 |
| playful / wild / Dribbble / Awwwards / experimental / agency | 9-10 | 8-10 | 3-4 |
| landing / portfolio / marketing (default) | 7-9 | 6-8 | 3-5 |
| trust-first / public-sector / regulated / a11y-critical | 3-4 | 2-3 | 4-5 |
| redesign - preserve | match existing | +1 | match existing |
| redesign - overhaul | +2 | +2 | match existing |

### 用例预设

| 用例 | VARIANCE | MOTION | DENSITY |
|---|---|---|---|
| Landing (SaaS 主流) | 7 | 6 | 4 |
| Landing (Agency/创意) | 9 | 8 | 3 |
| Landing (高端消费) | 7 | 6 | 3 |
| Portfolio (Designer/studio) | 8 | 7 | 3 |
| Portfolio (Developer) | 6 | 5 | 4 |
| Editorial / Blog | 6 | 4 | 3 |
| 公共部门服务 | 3 | 2 | 5 |
| 改造 - 保留 | match | match+1 | match |
| 改造 - 推倒 | +2 | +2 | match |

## 什么时候用真实设计系统（用官方包）

| Brief 像… | 用 | 原因 |
|---|---|---|
| Microsoft / 企业 SaaS / 后台 | `@fluentui/react-components` | 官方 Fluent UI |
| Google 风 / Material 产品 | `@material/web` + M3 tokens | 官方 + Material Theming |
| IBM 风 B2B / 企业分析 | `@carbon/react` + `@carbon/styles` | 官方 Carbon |
| Shopify app 表面 | Polaris | Shopify admin 必需 |
| Atlassian / Jira 风 | `@atlaskit/*` + tokens | 官方 Atlassian DS |
| GitHub 风 devtool / 社区 | `@primer/css` 或 `@primer/react-brand` | 官方 Primer |
| 英国公共部门 | `govuk-frontend` | 法规/监管要求 |
| 美国公共部门 / 信任优先 | `uswds` | 同上 |
| 快速本地小生意 / agency MVP | Bootstrap 5.3 | 快、稳、能用 |
| 现代可访问 React 基座 | `@radix-ui/themes` | 原语 + 打磨主题 |
| 现代 SaaS 自己控组件 | shadcn/ui | 代码归你，禁止默认态裸奔 |
| Tailwind 现代 SaaS / AI 营销 | Tailwind v4 utilities | 独立/小团队默认 |

**诚实规则**：Brief 读起来属于某个系统，就装官方包，别手写复刻它的 CSS；也不要导入一个系统的 tokens 又覆盖 90%。

**一个项目一个系统**。别在同一棵树混 Fluent React 和 Carbon。

## 纯审美方向（无官方包）

| 审美 | 诚实实现 |
|---|---|
| Glassmorphism | `backdrop-filter` + 分层边框 + 高光；`prefers-reduced-transparency` 时给实心兜底 |
| Bento (Apple 风) | CSS Grid 混合尺寸，无库拥有它 |
| Brutalism | 原生 CSS + 等宽 + 生边框，无库 |
| Editorial / 杂志 | 衬线 + 非对称网格 + 大留白，无库 |
| 暗黑科技 / hacker | Mono + 霓虹点缀 + 终端母题，无库 |
| Aurora / 网格渐变 | SVG 或分层径向渐变，无库 |
| Kinetic typography | 原生 CSS 动画 + scroll-driven + GSAP 劫持，无库 |
| Apple Liquid Glass | 无官方 web CSS，标注为近似（backdrop-filter + 分层边框 + 高光） |
