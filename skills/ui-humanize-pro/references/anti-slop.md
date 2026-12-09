# 反 AI 味规则引擎：禁止模式 + 信号清单

来源：taste-skill 的 AI Tells + ui-humanize 的信号清单 + hallmark 的 anti-patterns 要点。

## A. 视觉 & CSS 禁止

- **无霓虹/外发光** 默认。用内边框或淡色阴影。
- **无纯黑 `#000000` / 纯白 `#ffffff`**。用 off-black（zinc-950、暖近黑）和 off-white。纯值杀深度。（modern-minimal 允许纯白纸底）
- **无过度饱和 accent**。去饱和到与中性色融合。
- **无大标题渐变文字**（`background-clip: text` 渐变标题，任何流派都不允许）。
- **无自定义鼠标光标**。过时、无障碍不友好、性能不友好。
- **无 3 等分功能卡片**。三张相同卡片横排 = 直接禁止。用 2 列 zig-zag、非对称网格、scroll-pinned 或横向滚动。
- **无 AI 紫渐变**：`#667eea → #764ba2` 一类的经典紫渐变、`from-amber-500 to-emerald-600`、`from-blue-600 to-teal-600`。
- **无 AI 标志字体默认**：Plus Jakarta Sans、Space Grotesk、Inter 裸用（无设计系统时）。Inter 仅在用户明确要中性/标准/Linear 风或公共部门时可用。
- **无 uniform hover scale**：所有按钮 `active:scale-95` / `hover:scale-105` 是模板特征。

## B. 排版纪律

- **至多 3 个 font-family**：display + body + 最多一个 outlier（wordmark/hero 数字/引语）。第四族 = slop。
- **标题永远不斜体**（`font-style: italic` 在 h1-h6 上）。用加粗、accent 色或手绘下划线承载强调。斜体只允许正文段落内强调。
- **Outlier 字体最多用 2 个槽位**。
- **Serif 纪律**：serif 默认被强烈反对。"创意 brief = serif" 是 AI tell。只有品牌点名 serif、或真正 editorial/luxury/publication 且能说明为什么合适时用。**默认禁用 Fraunces 和 Instrument_Serif**。
- **Em-dash（—）全面禁止**。它是 LLM 的签名拐杖，是 #1 视觉 tell。标题、eyebrow、按钮、正文、引语、署名、alt 全禁。用句号、逗号、括号、冒号，或用普通连字符。**En-dash（–）作分隔符也禁止**。日期范围用 `2018-2026` 连字符。
- 标题强调同一族内用斜体/加粗，**不要把随机 serif 词塞进 sans 标题**（混族强调 = 业余）。

## C. 布局禁止

- **Eyebrow 限量**：每 3 个 section 最多 1 个 eyebrow。hero 算 1。9 个 section 最多 3 个。
- **Split-header 禁止**：左边大标题 + 右边小说明段落 = 默认禁止。堆叠（标题在上、正文在下、max 65ch）。
- **Zig-zag 交替上限**：左右交替图片+文字模式最多连续 2 个 section，第 3 个必须破局。
- **Section 布局族重复禁止**：8 个 section 至少用 4 种不同布局族。
- **Bento 必须有节奏**：不要 6 个左图右文排成一列；变化尺寸。
- **Bento cell 数 = 内容数**：3 项 → 3 cell。空 cell = 你规划错了。
- **居中 hero 避免**（VARIANCE > 4 时）：用 split-screen、左对齐+右资源、非对称留白、scroll-pinned。
- **hero 顶部 padding ≤ pt-24（≈6rem）**，hero 必须首屏放下（标题 ≤2 行、副文 ≤20 词 ≤3-4 行、CTA 无需滚动可见）。

## D. 文案禁止（"Jane Doe" 效应）

- **无通用名**：John Doe、Sarah Chan、Jack Su → 用有创意、真实、地域合适的名字。
- **无通用头像**：SVG "蛋"、Lucide user 图标 → 真实照片占位或特定样式。
- **无假完美数字**：99.99%、50%、1234567 → 用有机真实数据（47.2%、+1 (312) 847-1928）。
- **无 startup-slop 品牌名**：Acme、Nexus、SmartFlow、Cloudly → 发明语境化、高级、听起来真实的品牌名。
- **无填充动词**：Elevate、Seamless、Unleash、Next-Gen、Revolutionize → 具体动词。
- **无编造指标**："10× faster"、"trusted by 50,000+ teams"、"+47% conversion" → 要么真实数据，要么用 `—` + 标注"待确认"，要么重建 section。**统计数字永远不单独当 hero 标题**（要有文字配）。
- **无假证言**：testimonial 需姓名 + 职位 + 公司。占位 brief 用合理名字，绝不用 Jane Doe。
- **AI 套话词表**：猜你喜欢 | 为你推荐 | 智能推荐 | 精选好物 | 品质生活 | 尊享 | 极致 | 全新升级 | 开启…之旅 | 解锁 | 一站式 | 畅享 | 奢华 | 高效便捷 | 优雅 | 全程冷链直发 | 匠心 | 甄选 | 遇见美好
- **中文文案改写示例**："猜你喜欢·当季鲜蔬" → "今天买点啥·时令鲜蔬"；"全程冷链直发" → "次日达 · 满29免运费"（真实配送约束）；"极致新鲜" → "晨间采摘 · 当日送达"。

## E. 图标 & 资源

- **图标库**：允许 Phosphor / HugeIcons / Radix / Tabler（Web）；Material Icons（Android）；SF Symbols（iOS）；iconfont（小程序）。**Lucide 仅当用户点名或项目已依赖**。
- **禁止手画 SVG 图标路径**。缺 glyph 就装第二个库或从原语组合。
- **一个项目一个图标族**，统一 `strokeWidth`（1.5 或 2.0）。
- **emoji 当图标默认禁止**（Web 金刚区/导航/按钮前缀/状态提示都是 AI tell）。修复：换图标库。
- **禁止 div 拼的假截图**：fake product UI、fake terminal、fake dashboard 用 div 拼出来 = #1 tell。用真实截图/生成图/真实组件预览，或干脆不展示。
- **禁止重绘浏览器/手机/代码窗口 chrome**（URL pill + 红绿灯点、手机圆角+刘海、fake IDE 标签）。用户环境已有真实 chrome。
- **无手绘装饰 SVG 默认**（自定义插画/logo/mark）：仅当 brief 明确要时做。

## F. 动效禁止

- **禁止 `window.addEventListener("scroll", ...)`**。用 Motion `useScroll()`、GSAP ScrollTrigger、IntersectionObserver、或 CSS scroll-driven animations。
- **禁止动画 width/height/top/left/margin/padding**。只动 transform + opacity。
- **禁止过度弹性缓动用于 UI 状态**（`cubic-bezier(0.34, 1.56, ...)` 这类 overshoot 只用于物理交互）。页面入场可以用 back.out，但按钮/弹窗/工具提示的状态变化用标准 easing。
- **禁止一个元素同时有多个 hover 效果**（translate+scale+shadow+color+rotate）。
- **禁止 fade-in 焦点环**。焦点环必须立即出现。
- **禁止庆祝 toast 用于用户已能看到效果的动作**。静默成功是品味；toast 用于失败和隐形效果。
- **工具提示 hover 延迟 800-1000ms，focus 延迟 0ms**。
- **自动轮播内容必须 hover/focus 暂停**（WCAG 2.2.2）。
- **动效必须有动机**：加动画前问"它在传达什么？"——hierarchy/storytelling/feedback/state transition 是有效答案，"看起来酷"无效。GSAP 到处用因为可用 = 业余。
- **marquee 每页最多 1 个**。

## G. 交互状态

- 每个交互组件实现完整 8 态：default · hover · :focus-visible · :active · disabled · loading · error · success。
- **按钮对比度检查**：文字对背景 ≥4.5:1（正文）/3:1（大字 18px+）。白按钮+白字、透明按钮无边框 = 禁止。
- **CTA 不换行**：桌面端按钮文字必须一行内。3 词上限（主 CTA 1-2 词最佳）。
- **无重复 CTA 意图**：一页内"Get in touch"+"Contact us"+"Let's talk" = 失败。一个意图一个标签。
- **输入框状态**：border-width 各状态不变（改 background/outline/box-shadow/border-color）；焦点环用 outline 不用 border；input 高度 = 相邻按钮高度（44px floor）；helper 槽预占位 min-height；disabled 三通道（opacity 0.55 + cursor not-allowed + disabled 属性）。
- **触觉反馈**：`:active` 用 `-translate-y-[1px]` 或 `scale-[0.98]` 模拟物理按压。

## H. 其他（chrome/内容）

- **无版本号 footer**：`v1.4.2`、`Build 0048`、`last sync 4s ago · main` 是 CLI/devtool 特征，不是落地页内容。
- **无 hero 底部装饰文字条**：`BRAND. MOTION. SPATIAL.` 这类 agency 套话。
- **无滚动提示**：`Scroll`、`↓ scroll`、`Scroll to explore`。用户知道什么是滚动。
- **无天气/地点/时间条**：`LIS 14:23 · 18°C` 在 header/footer = 装饰 tell。
- **无伪精确摄影署名**：`Field study no. 12 · Ines Caetano`（无真实摄影师时）。
- **无图片上的 pill 覆盖**：`Brand · 02`、`PLATE · BRAND`。
- **无彩色装饰点**：每个 nav/list/badge 前的小圆点 = tell。仅真实语义状态（服务器状态、可用性标志）可用且每 section 限 1。
- **无 section 编号 eyebrow**：`00 / INDEX`、`001 · Capabilities`、`06 · how it works`。
- **无长列表每行 border-t+border-b**。选一个，稀疏用。
- **无评分条**（filled background track）作为对比视觉。用数字+小图标或小内联条。

## 修复路径速查

| AI 味 | 修法 |
|---|---|
| emoji 图标 | 换图标库（lucide/Material/SF/iconfont） |
| 冷色 blue-600 等 | 换品牌令牌 |
| AI 字体 Inter/PJS | 删，用系统栈 + Noto Sans SC（Web） |
| 默认渐变 amber→emerald | 换品牌色渐变 |
| 假数字/假证言 | 删或标"待确认" |
| 三卡均分 | 改非对称/zig-zag/bento |
| 统一 fade-in | 换错落 back.out 入场 |
