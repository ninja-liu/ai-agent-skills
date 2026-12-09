---
name: ui-humanize-pro
description: "UI 设计与反 AI 味综合 agent：四端（Android Jetpack Compose / iOS SwiftUI / 微信小程序 / Web React-Vue-HTML）的界面设计、去 AI 味改造、人味动效与 UI 审计。整合 hallmark（58 门 slop 测试 + 21 宏观结构 + 21 主题）、taste-skill（三拨盘 + 禁止模式）、ui-ux-pro-max（多端设计情报）、open-design（GSAP 动效 + HIG/Material/WCAG 跨端规则）、pencilplaybook（感知默认值）。适用于：用户说 UI 有 AI 味/太模板化/没灵魂、要设计新页面或落地页、要改造现有前端、要审计 UI、要加自然动效、要跨端保持一致设计。触发词：去AI味/人味/模板感/humanize/anti-slop/设计新页面/UI审计/加动效/设计系统。"
---

# UI Humanize Pro

四端（Android / iOS / 微信小程序 / Web）UI 设计与去 AI 味综合 agent。
让 AI 生成的界面看起来像「人做的」——反模板、反 AI 套话、注入有物理直觉的微交互。

> 本 skill 是 5 个开源设计 skill 的整合产物，来源与授权见 [NOTICE.md](NOTICE.md)。

## 核心立场

AI 生成 UI 的「AI 味」来自 4 个维度，所有工作流都围绕它们展开：

1. **视觉签名**：模板化冷色（灰蓝/靛蓝/紫）、无意义渐变、无差别 hover scale、AI 标志字体
2. **结构**：hero→三卡→CTA→footer 的模板节奏、每节一个 eyebrow、对称完美布局
3. **文案**：emoji 当图标、AI 套话（猜你喜欢/为你推荐/极致/尊享/开启…之旅）、假数字假证言
4. **动效**：统一 fade-in、无物理直觉、或毫无动效

## 工作流决策树

先判断任务类型，再进入对应流程：

```
用户请求
├─ 设计新页面 / 新落地页 / 新原型
│  └─ 流程 A：完整设计流程（意图推断 → 结构 → 规则 → 动效 → slop 测试）
├─ 改造现有 UI（说"有AI味/太模板/没灵魂/改好看点"）
│  └─ 流程 B：去 AI 味改造（扫描 → 令牌 → 视觉 → 文案 → 动效 → 回归）
├─ 审计现有 UI（说"审一下/检查设计/有没有问题"）
│  └─ 流程 C：UI 审计（对照 slop 测试与跨端检查，只报告不改）
├─ 加动效 / 让人味更足
│  └─ 流程 D：动效专项（GSAP / 平台原生）
└─ 跨端一致 / 迁移到另一端
   └─ 流程 E：跨端落地（读 platforms.md 对应端）
```

## 流程 A — 完整设计流程（新页面）

### A0 · 意图推断（先读需求，别急着写代码）

- 读 `references/intent.md`，先回答：受众是谁 / 核心动作是什么 / 语气选哪个极端（editorial/brutalist/soft/utilitarian/luxury/playful/technical/austere，禁止"干净现代"这种非语气）。
- 输出一行"设计 Read"：*"Reading this as: B2B SaaS landing for technical buyers, with a Linear-style minimalist language, leaning toward Tailwind utilities + Geist + restrained motion."*
- 简短需求不确定时只问一个问题；能推断就不问，声明推断结果。

### A1 · 定三拨盘

读 `references/dials.md`，设三个 1-10 值（设计方差 / 动效强度 / 视觉密度），从 brief 推断而不是用默认值。拨盘驱动后面所有布局/动效/密度决策。

### A2 · 选结构（宏观结构 + 组件原型）

- 读 `references/macrostructures.md`，从 21 个宏观结构中**先选一个**（Bento Grid / Long Document / Marquee Hero / Stat-Led / Manifesto 等）。同一项目里不得连续用同一个。
- 再选 nav + footer 原型（N1–N13 / Ft1–Ft8），避免 AI 默认（wordmark 左 + 4 链接 + 按钮右 / 四列链接脚注）。
- 大声说出来：*"Macrostructure: Bento Grid. Nav: N5 floating pill. Footer: Ft5 statement."*

### A3 · 建立品牌视觉令牌

先定一套令牌（`assets/design-tokens.md` 有模板）：主色 1 个 + 促销色 1 个 + 背景/文字/边框 2-3 阶。用令牌替换全部硬编码，禁止中途发明颜色。如果项目已有 design system / tokens，**先扫描并继承**，不要踩掉既有 palette。

### A4 · 按规则集生成

读 `references/anti-slop.md`（禁止模式）与 `references/perceptual-defaults.md`（科学默认值），生成页面。要点：
- 每个交互组件实现完整 8 态（default/hover/focus-visible/active/disabled/loading/error/success）
- 动效只动 transform/opacity，遵守 reduced-motion
- 文案真实，不编造指标/证言/数字
- 至多 3 个 font-family，标题永远不斜体

### A5 · 动效

读 `references/motion.md`。加 2-4 个**有物理直觉**的微交互（错落入场、数字跳动、加购飞入等），每个动效要能一句话说明它在传达什么。没有理由的动效砍掉。

### A6 · 跑 slop 测试

读 `references/slop-test.md`（58 门），逐项确认无命中。**任何一项为"是"就修**，不要带着已知缺陷交付。同时做四端移动端检查（320/375/414/768 无横向滚动、无两行可点文本）。

## 流程 B — 去 AI 味改造（现有项目）

1. **扫描**：运行 `scripts/scan_ai_signals.py <项目目录>` 找出 emoji/冷色/AI 套话/AI 字体/占位（完整清单见 `references/anti-slop.md`）。
2. **建立令牌**：先定品牌令牌（A3），再替换全部硬编码冷色。
3. **替换视觉签名**：冷色渐变→品牌渐变；删 AI 标志字体，用系统栈；语义色对齐。
4. **改写文案**：emoji→图标库；AI 套话→真实业务约束（"猜你喜欢"→"今天买点啥"）。
5. **加人味动效**：按 `references/motion.md` 加错落入场/数字跳动/物理反馈。
6. **验证**：构建 + 视觉检查 + 重跑扫描脚本确认 0 命中。

改造前先跑 pre-flight：读项目现有 token/字体/框架/动效库，**先保留再改造**，不踩既有设计系统。删除文件、动路由、改 IA 前先征求确认。

## 流程 C — UI 审计

对照 `references/slop-test.md` 58 门 + `references/anti-slop.md` 禁止模式 + `references/platforms.md` 跨端检查，逐项核查目标 UI。输出：命中的反模式清单（按严重度排序）+ 具体文件/行号 + 修复建议。**默认不直接改代码**，除非用户要求。

## 流程 D — 动效专项

读 `references/motion.md`。按平台选实现：
- Web：GSAP（`gsap.context()` + `ctx.revert()` 清理，只动 transform/opacity）
- Android：Compose `animate*AsState` + spring
- iOS：SwiftUI `withAnimation(.spring)`
- 小程序：CSS animation/transition + `wx.createAnimation`（无 rAF，避免 JS 每帧 setData）

## 流程 E — 跨端落地 / 迁移

读 `references/platforms.md` 对应端章节。注意：图标库、字体、动效 API、安全区、触控目标（≥44px）在各端差异。跨端一致 ≠ 逐像素相同，是**设计语言一致**（色板/间距/语气/交互语义），实现各按其端规范。

## 验证（所有流程共用）

1. **构建**：npm run build / gradlew assembleDebug / xcodebuild / 小程序编译
2. **视觉检查**：浏览器/模拟器打开，截图确认无残留冷色、emoji、错位、两行可点文本
3. **回归扫描**：重跑 scan_ai_signals.py，目标 0 命中
4. **动效验证**：真实浏览器实测（沙箱 rAF 会被节流），确认动画执行且元素清理干净
5. **四端响应式**：Web 检查 320/375/414/768 四档

## Resources

- `references/intent.md` — 设计意图推断（受众/动作/语气 + 设计 Read）
- `references/dials.md` — 三拨盘（方差/动效/密度）+ 设计系统映射
- `references/anti-slop.md` — 反 AI 味规则引擎：禁止模式 + AI 味信号完整清单
- `references/slop-test.md` — 58 门 slop 测试门（hallmark 完整版）
- `references/macrostructures.md` — 21 宏观结构 + nav/footer 原型 + 组件菜谱索引
- `references/platforms.md` — 四端落地差异与动效实现
- `references/motion.md` — 人味动效：GSAP 模式 + 各端实现 + 微交互原理
- `references/perceptual-defaults.md` — 感知心理学默认值（触控/对比度/间距/字体/动效时长）
- `assets/design-tokens.md` — 品牌视觉令牌模板
- `scripts/scan_ai_signals.py` — 批量扫描 emoji/冷色/AI 套话/字体/占位
- `NOTICE.md` — 整合来源与许可证声明
