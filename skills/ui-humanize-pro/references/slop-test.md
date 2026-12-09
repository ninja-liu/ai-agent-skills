# Slop 测试 — 58 门门控 + pre-emit 自评

来源：hallmark 的 slop-test（完整 58 门）。交付前逐项跑，**每项答案必须为 no**。任何一项为"是"就修，不要带着已知缺陷交付。

## Pre-emit 自评（六轴，先于门控跑）

按 1-5 打分计划中的产出，**任何轴 < 3 就触发一轮修改**，别把已知弱点带进 58 门审查。两轮是正常，三轮说明 brief 错了而不是设计错了——重读 brief。

| 轴 | 你在评什么 |
|---|---|
| Philosophy | 有没有清晰的"为什么"——页面在立场的？还是只是个布局？ |
| Hierarchy | 读者 2 秒内能分清主/次/三级吗？还是所有东西一样重？ |
| Execution | 细节（规则粗细、accent 面积、文字换行、焦点环、对比度）都合规吗？ |
| Specificity | 这像*这个 brief*——还是像一个"能是任何人"的通用页？ |
| Restraint | 删掉了一切不值得占位的东西吗？装饰/冗余/为 padding 而 padding？ |
| Variety | 和本项目之前输出共享结构指纹吗？（看结构距离，不看视觉距离——换色不算多样） |

在文件顶部加一行评论：`/* pre-emit critique: P5 H4 E5 S4 R5 V5 */`

## 视觉

1. display 字体是 Inter/Roboto/Open Sans/Poppins/Lato 或系统默认？
2. 有紫到蓝（或 cyan 到 magenta）渐变？——**包括 `background-clip: text` 渐变标题**。任何流派不允许渐变文字。
3. 有 3 等分卡片网格 + 图标在标题上方？
4. 有卡片嵌套卡片？
5. 有卡片厚色左右侧条边框？
6. **Hero 全居中**：`min-height: 100vh` 全居中，或 eyebrow+标题+lede+CTA 全在同一垂直轴？自动失败。最多 2 个居中元素，其余破对齐（margin 对齐、右对齐、数字锚定）。（atmospheric/playful 允许 canvas 本身是设计的居中 hero）
7. 有纯 `#000` 或纯 `#fff` 作底色？（modern-minimal 允许纯 #fff 纸底）

## 结构

8. 复用了不该复用的结构——通用 AI 模板（Hero→3 features→CTA→footer）或与项目之前输出相同的结构指纹？（看 `.hallmark/log.json` 或 CSS macrostructure stamp，本次必须与上次不同）
9. 各 section 只靠等量留白分隔，无规则、无装饰、无色移——每节节奏相同？

## 微交互

10. 用了 `transition-all`（或 `transition: all`）？（要写明确属性）
11. `hover:scale-105`（或任意统一 hover-scale）用在多个不相关元素？
12. 弹性/过冲 easing（`cubic-bezier(0.34, 1.56, ...)`）用于 UI 状态变化（按钮/弹窗/工具提示）？（过冲只留给物理交互）
13. 任一元素同一时间有*多个* hover 效果（translate+scale+shadow+color+rotate）？
14. 在动画 width/height/top/left/margin/padding？
15. 焦点环渐变出现？（焦点环必须立即出现——键盘用户需要即时指示）
16. 有庆祝 toast 用于用户已能看到效果的动作？（静默成功是品味）
17. 工具提示 hover 延迟和 focus 延迟相等？（hover 800-1000ms，focus 0ms）
18. 自动轮播内容（carousel/banner/stats）缺少 hover-and-focus 暂停？（WCAG 2.2.2）
19. 有占位名 "Jane Doe / John Smith" 或 startup 套话（Acme/Nexus/Seamless/Unleash）？

## 多样性

20. CSS 顶部缺少 `/* macrostructure: <name> · ... */` stamp？
21. 默认用了 Specimen 宏观结构（左边距编号 + 超大衬线 + 非对称跨度 + 纯排版 CTA），而 brief 没有明确要 editorial/foundry/specimen？（Specimen fall-through 禁止）

## 实现门控

22. 中性/表面色是 `oklch(... 0 ...)`（零 chroma）？纯灰读起来平。每个中性色朝锚定 hue 倾斜——最小 0.005 chroma。（modern-minimal 允许零 chroma 中性）
23. accent 色覆盖超过单视口 ~5%？（数面积：实心填充、accent 大标题、全宽 accent 背景）。accent 是强调不是填充。（atmospheric 允许 accent 径向光晕达 ~20%）
24. 任何 padding/gap/margin 不在命名间距尺度上（`--space-*`，4px 倍数）？任意 `padding: 17px` 是 tell。
25. 任何 prose 容器 max-width 不在 45-75ch 范围？
26. 任何交互元素缺 `:focus-visible`、`:active` 或 `:disabled` 样式？（8 态规则。default+hover 才两个，至少要有 default+hover+focus-visible+active+disabled）
27. 有 transform/animation keyframe 没有 `@media (prefers-reduced-motion: reduce)` 兜底？

## Hero 增强门控（有 enrichment 时）

28. demo 视频自动播放带声？缺 poster？缺 `fetchpriority="high"`？LCP 元素用 `loading="lazy"`？
29. 抽象背景超过 1 个 accent 色？超过 ~5% 面积？整页动画 mesh 渐变？（Aurora blobs 和 mesh-on-everything 失败）
30. **图标 tell**：(a) 混合 2+ 图标库（Material+Heroicons+Lucide 同页），或 (b) 用 emoji glyph（✨🚀⚡🔥🎯✅）当 feature-card/value-prop/step/pricing-tier 图标？选一个图标库，或自定义 SVG，或干脆去图标用排版。
31. 有插画却默认用 Lottie 库，而手建 SVG 或纯 CSS 就能做？（Lottie 是最后手段）

## 多样化门控

32. 用了与上次输出相同的原型，却一个*变化旋钮*都没换？（两个 Bento Grid tiles=6, spans=irregular, accent=corner-only 是同一个 Bento——要在 stamp 里声明 knob 变化）
33. 任何纯视觉 `<svg>`/自定义 art `<div>`/`<canvas>`/装饰 figure 缺 `aria-label` 或 `aria-hidden="true"`？

## 布局安全门控

34. **320-1920px 任何视口横向滚动？** 打开渲染页，拖 dev-tools 宽度滑块扫全范围。有横向滚动条就失败。修法：`overflow-x: clip` 在 html 和 body **都**设（用 clip 不用 hidden，clip 保留 sticky/fixed 后代）。
35. 每个装饰性文字效果（高亮 `<mark>`/`<em>` band/accent 描边/下划线）目视确认了位置和尺寸？高亮 band 要坐在 x-height 后面（`linear-gradient(180deg, transparent ~38%, accent ~38%, accent ~92%, transparent ~92%)`），不是基线（读起来像粗下划线）。下划线 1-2px、偏移 1-2px，从不 5px+。
36. 交互条（nav/toolbar/command bar/hero CTA 行/footer 链接带）明确垂直居中？默认 flex 继承 `align-items: stretch`，让按钮比兄弟文本高、破坏视觉基线。混合不同高度的 flex 行（按钮+文本、图标+文本、mark+正文）必须声明 `align-items: center` 且带固有高度的元素 `line-height: 1`。

## 排版纪律门控

37. 用了 **3 个以上**不同 font-family？（数：display + body + 最多 1 个 outlier。第 4 族 = slop。同族不同字重算一族。mono 在非代码上下文算一族）
38. **Outlier 字体用在 2 个以上槽位**？（wordmark + hero 数字是标准对，或 wordmark + masthead，或 hero 数字 + 引语。3 个槽 = outlier 变成第三个正文）
38a. 任何**标题/display 类型斜体**（`font-style: italic` 在 h1-h6、`.*__title`、`.hero__title`、wordmark、stat figure、footer statement、或 `<em>`/`<i>` 在标题内）？失败。斜体标题（尤其直立标题里单个斜体强调词）是顶级 AI tell。标题用罗马体；强调来自字重、accent 色或手绘下划线。斜体只允许正文段落内强调。

## 输入状态门控

39. input/textarea/select 正确处理每状态？**任一**失败即失败：
   - 各状态 border-width 变化（default/hover/focus/error 都保持 1px。状态改 background/outline/box-shadow/border-color，从不动 border-width——它移布局）
   - 焦点环用 border 构建而非 outline（必须 `outline: 2px solid var(--color-focus)` + `outline-offset: 1px`；静止时预留 `outline: 2px solid transparent` 防激活时几何位移）
   - input 高度 ≠ 相邻按钮高度（同一表单 44px 基准；38px input + 44px 按钮是常见 tuning slop）
   - helper-text 槽空时塌陷（预占 `min-height: 1lh`）
   - disabled 只靠 opacity（需要三通道：opacity 0.55 + cursor not-allowed + disabled 属性或 aria-disabled）

## 对比度 & 可读性（通用）

对比度计算：每个 (color, background-color) 对跑 **APCA Lc** 或 **WCAG 2.1 ratio**。OKLCH 亮度是快速预检——`|L_text − L_bg| < 50%` 大概率不过 4.5:1。

40. 任何文字/图标/焦点环对其*计算背景*失败？阈值：**正文**（<24px 常规或 <18px 粗体）需要 **WCAG 4.5:1 / APCA Lc ≥ 60**；**大字**（≥24px 常规/≥18px 粗体）、**图标**、**焦点环**需要 **WCAG 3:1 / APCA Lc ≥ 45**。最常错：card 内文字继承 color 但 card 切了背景；muted 文字在 paper-3 上；焦点环色对元素 3:1 但不对页面表面。

41. **最常见的对比失败**，任一失败：
   - **按钮文字 ≈ 按钮填充**——计算文字色和填充在 OKLCH 内相差 <5% 亮度且 <0.05 chroma。抓黑底黑字 bug。
   - **`--color-accent-ink` 缺失或未用**——`--color-accent` 填充承载文字的表面时，`--color-accent-ink` 必须定义（≥ APCA 60/WCAG 4.5:1 对 accent）且应用为填充上的 color。
   - **暗 section 墨上墨**——任何背景亮度 <50% 的 section/panel 必须同时换文字色（通常为 paper）并保证嵌套子元素继承。设 `background: <dark>` 的类必须在同一规则设 `color: <light>`。

CSS stamp 记录：`· contrast: pass (40–41)` 或 `· contrast: FAIL gates <list>`。

## Nav · Footer · Hero 结构 slop（通用）

42. **Nav 指纹**：`<nav>` 是 AI 默认——wordmark 左 + 4-5 内联文本链接居中/右 + 按钮右 + 全宽 + 1px 发丝边框 + 白底？失败，除非 brief 明确证明 N1a 合理。应在 N1b/N2/N3/N4/N5/N6/N7/N8/N9/N10/N11/N12/N13 间轮换。
43. **Footer 指纹**：4 列链接（Product/Company/Resources/Legal）+ 社交图标行 + 底部小版权 + 1px 发丝顶边框 + 中性灰底？失败，除非真是 docs root/hub。默认用 Ft1/Ft2/Ft4/Ft5/Ft6/Ft7/Ft8。
44. **Hero 适配折叠**：(a) `padding-block-end` ≥ 1.3× `padding-block-start`？（对称或上重 padding 让 hero 悬浮）(b) 1280×800 标准笔记本视口下，hero 核心内容（eyebrow+标题+lede+主 CTA+hero 视觉焦点）**无需滚动**全可见？常见元凶：过大的 display clamp、松 line-height（display 用 1.0-1.1 而非 ~1.2）、lede 跑 3+ 行、padding-block 膨胀。把 display clamp() 最大拉下来直到标题 2-3 行、lede ~2 行（≤~60ch）、修剪 hero padding。别过度：本来合适的 hero 就通过。
45. **无目的装饰**：hero 里有装饰元素（光标、扫描线、渐变 blob、抽象形状、装饰、badge、贴纸）无内容语义锚点？失败。装饰必须被驱动：打字命令内的光标（信号"你会输入"）、命名 issue/year/version/chapter 的数字、响应用户的渐变、命名作者/日期的印章。角落随机 "42" 无版本含义 = slop。

CSS stamp 记录：`· nav: N# · footer: Ft# · slop: pass (42–45)`。

## 诚实文案 · 无编造内容（通用）

46. **编造指标**：有用户没提供、无来源、模型为填充 stat-led 布局/对比行/proof bar 而编造的量化声明——"10× faster"、"saves 5 hours per week"、"trusted by 50,000+ teams"、"99.9% uptime"、"+47% conversion"？修法：数字换 `—` + 标注灰块，或换成给用户的问题（"metric to confirm"），或重建 section 不带 proof 槽。**统计数字从不单独当 hero 的唯一标题**——巨数字只和文字标题并排，巨大数字无文字作主导 hero 文本 = bare-number tell。

## 重绘 chrome（通用）

47. **重绘 chrome**：手建 fake 浏览器条（URL pill + 红绿灯点）、fake 手机框（圆角+刘海+听筒缝）、fake 代码块框（mock 窗口 chrome 包 `<pre>`）、fake 终端框、fake IDE chrome（文件标签+活动条+侧栏）？失败。修法：用 `<picture>`/`<figure>` 放真实截图，或去掉 chrome 让内容自撑。

## Token 纪律（通用）

48. **渲染中途发明 token**：在 `:root`/`[data-theme]` 定义的设计 token 之外引入任何颜色值（`#hex`、`oklch(...)`、`rgb(...)`、`hsl(...)`）或 `font-family` 声明？失败。每个颜色和字体必须引用命名 token（`var(--color-accent)`、`font-family: var(--font-display)`）。内联 OKLCH 或一次性 hex 是中途发明。修法：把值提进 token 块作新命名变量，或换成现有 token。

## 响应式 · 可点伪元素（通用）

49. **两行可点文本**：任何按钮标签、主 nav 链接、footer 链接、tab 标签、面包屑、CTA 文本在 320-1920px 任何视口换行成 2+ 行？失败。修法：缩短标签（"Get started free"→"Start free"）、`white-space: nowrap` 让父级 reflow、窄宽度隐藏非必要 nav 项、或折叠进 sheet/menu。CTA/nav 链接永不允许换行。

CSS stamp 记录：`· honest: pass (46) · chrome: pass (47) · tokens: pass (48) · responsive: pass (49) · icons: pass (30)`。

## 移动端响应式 — 不可协商（通用）

每个产出页必须在 320/375/414/768 CSS-pixel 宽度下完美渲染。门控 34（无横滚）和 49（无两行可点文本）已覆盖主要问题；50-57 固化移动端响应式 pass 发现的模式。

50. **图片承载网格轨道缺 `minmax(0, 1fr)`**：任何含 `1fr` track 的 `grid-template-columns` 在该 track 内渲染 `<img>`/`<picture>`/图片承载元素？有就必须 `minmax(0, 1fr)`。纯 `1fr` = `minmax(auto, 1fr)`，auto 最小值是最大内容的固有宽度——1024px+ 原生图就是 1024px+ 最小宽度，把布局推出手机视口。
51. **Display 标题缺长词换行**：任何渲染 display 尺寸文字的元素（h1、`.hero__display`、`.section__title`）缺 `overflow-wrap: anywhere; min-width: 0`？长连字符词（"AI-generated"、大写复合品牌名）只有连字符处有断点，`overflow-wrap: anywhere` 允许引擎在词内断开。
52. **Per-theme section-head 覆盖缺移动端塌陷**：theme/variant 把 `.section__head` 覆盖成非 `1fr` 时，是否包含移动端塌陷规则，或全局 `[data-theme] .section__head { grid-template-columns: 1fr }` 在 `@media (max-width: 48rem)` 存在且匹配特异性？两个都没有就失败。theme 专属 2 列 head 在移动端保持模板，标题绕到 section 标签上。
53. **CSS-only radio tab 滚动跳**：tab 用 `<input type="radio">` 兄弟 + `:checked` 选择器时，(a) radio 保持在正常文档流（零尺寸 + opacity 0，非 `position: absolute; top: 0`），或 (b) 有 JS handler 拦截 label 点击、`e.preventDefault()`、手动设 checked、派发 change、`focus({ preventScroll: true })`？radio 在 `position: absolute; top: 0` 且无 JS guard 就失败。默认位置 radio 导致每次 tab 点击页面跳到 section 顶部。
54. **Section eyebrow 在标题旁**：任何 section 渲染 eyebrow/数字/mono-cap 标签（`01 · THE TOUR`、`02 / FEATURES`、`Chapter Three`）在标题左侧或右侧同一水平行？自动失败。用 eyebrow 时（默认 OFF），标题**正下方同列**，只垂直堆叠。任何含 eyebrow/label/number/kicker + heading 的 wrapper 必须单列布局（`display: block`、`flex-direction: column`、或 `grid-template-columns: 1fr`）。任何多列 grid（`1fr 2fr`、`auto 1fr` 等）禁止。**绑定内容形状**（eyebrow + heading 同 wrapper），不绑定类名白名单。**不可被"保持结构一致/镜像参考"绕过**。
55. **全大写 display 标题 line-height < 1.0 → 大写碰撞**：任何 display 元素（`.hero__display`、`.section__title`、h1、h2）同时声明 `text-transform: uppercase` 和 line-height < 1.0？失败。大写字形无下伸部，cap-top 坐在行框顶部——`line-height: 0.94` 时行 N+1 的 cap-top 与行 N 的基线或逗号可见碰撞。压缩 display 字体（Anton、Inter Tight 900、Bebas Neue）更糟。**全大写 display 头下限 line-height: 1.0；推荐 1.02-1.08**。
56. **`top: 0` 的 sticky 元素在 sticky 页面级 nav 下 → 出血**：在页面级 nav/banner/header 已存在 `top: 0` 时，是否还有其他元素声明 `position: sticky; top: 0;`（即页面有两个 sticky-at-top-0）？自动失败。两者都吸顶重叠，DOM 更深元素画在 nav 上。修法：定义 `--banner-height` token（~44-64px），每个次级 sticky 偏移 `top: var(--banner-height)` 停靠 nav 下方。nav 给更高 z-index——分 `--z-sticky`（页内，200）和 `--z-sticky-nav`（顶部 nav，300）。
57. **研习 DNA 被目录主题丢弃**：对话早前有 `study` 诊断发出，且 build 的 CSS stamp `theme:` 字段命名目录主题而非 `studied-DNA (source: ...)`，且用户没显式 pivot（"use Newsprint instead"/"ignore the DNA"/"rotate to a different theme"）？自动失败。研习 DNA 本应是系统；默认退回目录是吸引子拉力。修法：用研习 DNA 的 token 直接重发（paper OKLCH、accent OKLCH、命名候选字体、macrostructure、原型），stamp 更新为 `theme: studied-DNA (source: <URL or image>)` 并内联值。会话作用域无近期 study 时平凡通过。

CSS stamp 记录：`· mobile: pass (34, 49, 50–57)`。

---

**任何答案为"是"就修。不要交付 slop。**
