# 宏观结构 + 组件原型 + 主题目录

来源：hallmark 的 macrostructures + component-cookbook。

## 21 宏观结构（选一个，再写代码）

每个都是完整指纹——标题位置、正文构成、分隔语言、按钮语气、图片处理、reveal 模式，打包成一个命名选择。

**多样化规则（强制）**：同一项目里，前一个输出的宏观结构不得复用。看现有 CSS 里的 `/* macrostructure: <name> */` stamp，本次必须不同。含糊 brief 从 **前 10 个**里选（最强非 Specimen 形状，覆盖 ~80% brief）。

| # | 宏观结构 | 一句话 |
|---|---|---|
| 01 | **Bento Grid** | 不规则网格的模块块，节奏来自尺寸变化 |
| 02 | **Long Document** | 像 memo/信/日记，无营销结构，关于产品的文学 |
| 03 | **Marquee Hero** | hero 就是首屏，单一大胆陈述，下面变成别的 |
| 04 | **Stat-Led** | hero 是巨大数字，后续全支撑它，数据即叙事 |
| 05 | **Workbench** | 产品截图是主要内容，引导式产品导览 |
| 06 | **Conversational FAQ** | 大胆问题 + 简短回答，与产品的诚实访谈 |
| 07 | **Manifesto** | 论战性大字，先告诉读者信什么再卖什么 |
| 08 | **Photographic** | 单张巨大图占每折，文字是小注释 |
| 09 | **Quote-Led** | hero 是带署名的引语，借用可信度开场 |
| 10 | **Specimen**（默认禁用） | 编号左边距 + 超大衬线 + 非对称 + 纯排版 CTA，仅 editorial/foundry |
| 11 | **Catalogue** | 同一事物的变化网格——字体/色板/SKU |
| 12 | **Letter** | 第一人称书面亲密，折叠区无按钮 |
| 13 | **Index-First** | 页面就是链接列表，无 hero 无叙事 |
| 14 | **Narrative Workflow** | 编号阶段讲用户怎么用，过程时间线 |
| 15 | **Split Studio** | 双联画，每块内容分屏，方向交替 |
| 16 | **Feature Stack** | sticky 左窗格 + scroll 同步右窗格，电影节奏 |
| 17 | **Type Specimen** | 字体就是设计，字库首页 |
| 18 | **Portfolio Grid** | 可筛选项目卡片，作品是产品 |
| 19 | **Map / Diagram** | 单个大空间图组织页面 |
| 20 | **Ecosystem Index** | 多发现面——featured/latest/category/people |
| 21 | **Component Playground** | 交互代码预览块是主要内容 |

## 选择方法

1. **读 brief**，记下强信号词（"data heavy"、"tell a story"、"a list of links"、"many small features"、"personal note"）。
2. **查代码库**现有 stamp，排除同名。
3. **匹配 brief 能量**到宏观结构；选与用户过去输出最类目性远的。
4. **先说出来再写**："Macrostructure: Bento Grid."
5. 真纠结就给用户 3 个不同类别的选项（如 Bento + Long Document + Manifesto）。

## SaaS 页面顺序（Bento/Stat-Led/Workbench/Marquee + B2B SaaS 时）

1. Hero（宏观结构专属，双 CTA）
2. Social proof / logo wall（6-8 客户 logo 单色）
3. Features（3-6 卡）
4. Testimonials（2-4 引语卡：引语+姓名+职位+公司）
5. Pricing（2-3 档对比表，**显示真实价格**；中档推荐 badge）
6. FAQ（5-10 问题）
7. 最终 CTA strip（单按钮 + 一句）
8. Footer

**不是模板**——是"应该有什么"的配方。宏观结构决定每节长什么样。非 SaaS（editorial/manifesto/letter/long document/quote-led）不适用此顺序。

## Nav 原型（N1-N13，避开 AI 默认 N1a）

| 原型 | 一句话 |
|---|---|
| N1a · Wordmark 2 links | 最少：wordmark 左 + 2 文本链接右（默认避开） |
| N1b · 规范 SaaS 三段 | wordmark 左 + 居中 4-6 链接 + sign-in/CTA 右（现代主流，可接受） |
| N2 · Floating chip | 角落固定小 chip |
| N3 · Side rail | 左边细竖条，wordmark 旋转 + 点指示器 |
| N4 · Hidden behind ⌘K | 无可见 nav，命令面板 |
| N5 · Floating pill | 圆角全 pill nav，离页边距、软模糊 |
| N6 · Newspaper masthead | 全宽 header，居中大字 wordmark |
| N7 · Brutal slab | 重全宽 nav，2px 实心下边框 |
| N8 · Terminal command | nav 像 CLI 提示符 |
| N9 · Edge aligned minimal | wordmark 硬左 + 单 CTA 硬右，中间大片空 |
| N10 · Scroll morph | sticky 条滚动变 floating pill |
| N11 · Mega-menu panel | 触发器开全宽多列面板 |
| N12 · Banner + retract | 彩色 promo banner + 滚动收回 nav |
| N13 · Inline ⌘K pill | 可见搜索 pill + ⌘K 提示 |

## Footer 原型（Ft1-Ft8，避开 AI 默认 Ft3 四列）

| 原型 | 一句话 |
|---|---|
| Ft1 · Mast headed | wordmark + tagline 锚定单横带 |
| Ft2 · Inline rule single line | 单行 credits/地址/版权，发丝上框 |
| Ft3 · Index style | 3-4 短列分类链接（默认避开，除非 docs hub） |
| Ft4 · Dense typographic | 单大块文本，小 mono 字体 |
| Ft5 · Statement | 大 display 句主导 footer（Stripe 风） |
| Ft6 · Letter close | 像信一样收尾："Yours, the team. 2026." |
| Ft7 · Newsletter first | 表单是 footer 主元素 |
| Ft8 · Marquee scroll | 横向无限滚动 tagline |

## 组件原型（页面内 section 用，同页无重复原型）

**Heroes**：H1 Marquee · H2 Split diptych · H3 Quote led · H4 Stat led · H5 Letter hero · H6 Photographic fold · H7 Demo video clipped · H8 Mockup split browser framed · H9 Custom illustration centerpiece

**Section heads**：S1 Left margin numbered · S2 Hanging · S3 Sticky pinned · S4 Inline no break · S5 Bottom anchored

**Features**：F1 Bento grid · F2 Sticky scroll stack · F3 Tabular spec sheet · F4 Step sequence · F5 Annotated screenshot · F6 Product card grid

**CTAs**：C1 Outlined chip · C2 Inline form as cta · C3 Typographic link · C4 Sticky bottom bar

**Testimonials**：T1 Pull quote with marginalia · T2 Logo wall hairline · T3 Single huge quote · T4 Numbered stat strip

## 主题目录（21 主题 + 多样化）

选主题时要和上次输出在**至少一个轴**上不同：

- **纸带**：暗（L<30%）/ 中（30-85%）/ 亮（>85%）
- **display 风格**：高对比 serif / roman serif / classical serif / geometric sans / grotesk sans / rounded sans / mono / display-condensed / display-heavy / risograph-bold（全罗马，斜体标题全局禁）
- **accent hue**：暖（红/橙/琥珀 10-60°）/ 冷（蓝/靛/青 200-300°）/ 中性（无彩色 accent）/ 其它色相（绿/叶绿/磷光）

21 主题：Specimen · Atelier · Brutal · Newsprint · Studio · Manifesto · Terminal · Midnight · Almanac · Garden · Riso · Sport · Bloom · Coral · Cobalt · Aurora · Editorial · Carnival · Lumen · Hum · Grid

**多样化强制**：两连续输出若三轴全同（如都是 light + high-contrast-serif + warm）则失败。至少一轴不同。状态行：*"Last: Newsprint (light · roman-serif · warm). Picking Studio (light · high-contrast-serif · green) — accent hue differs."*
