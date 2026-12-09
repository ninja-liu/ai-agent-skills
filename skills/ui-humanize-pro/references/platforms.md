# 四端落地差异与动效实现

来源：ui-humanize 的 platforms.md + ui-ux-pro-max 的多端栈规则（Web / Android / iOS / 小程序）。

## 平台速查

| 维度 | Android | iOS | 微信小程序 | Web |
|---|---|---|---|---|
| 布局 | Jetpack Compose | SwiftUI | WXML+WXSS | React/Vue/HTML |
| 图标 | Material Icons | SF Symbols | iconfont/图片 | lucide-react 等 |
| 动效 | `animate*AsState`+spring | `withAnimation(.spring)` | CSS animation/transition | GSAP / motion |
| 字体 | 系统默认 | SF | 系统默认 | 系统字体栈 |
| 触控目标 | ≥48dp（Material） | ≥44pt（HIG） | ≥44px | ≥44px（WCAG 2.5.8） |
| 安全区 | systemBars 内边距 | safeAreaInset | env(safe-area-inset) | viewport-fit=cover |

## 通用 UX 优先级（ui-ux-pro-max 10 类规则优先级）

1. **Accessibility**（CRITICAL）：对比度 4.5:1、alt 文本、键盘导航、aria-labels
2. **Touch & Interaction**（CRITICAL）：最小 44×44、8px+ 间距、loading 反馈
3. **Performance**（HIGH）：WebP/AVIF、懒加载、预留空间（CLS<0.1）
4. **Style Selection**（HIGH）：匹配产品类型、一致性、SVG 图标（禁 emoji）
5. **Layout & Responsive**（HIGH）：移动优先断点、无横向滚动
6. **Typography & Color**（MEDIUM）：base 16px、行高 1.5、语义色 token
7. **Animation**（MEDIUM）：上下文感知 timing、动效传达意义、空间连续性
8. **Forms & Feedback**（MEDIUM）：可见标签、错误近字段、渐进披露
9. **Navigation**（HIGH）：可预测返回、底部 nav ≤5、深链
10. **Charts & Data**（LOW）：图例、tooltip、可访问色

## Android（Jetpack Compose）

### 去 AI 味要点
- 图标：`material-icons` / `material-icons-extended`，禁用 emoji 当图标
- 颜色：品牌色定义在 `Color.kt`，用 `MaterialTheme.colorScheme` 派生；禁止 `Color.Blue` 裸用
- 字体：`FontFamily.Default`（系统 Roboto/苹方）；自定义需随包
- 状态语义：主操作=品牌色，促销/预警=暖橙，错误/售后=玫瑰红
- Material 3 风格：用 M3 tokens（`MaterialTheme.colorScheme.primary` 等），避免硬编码

### 人味动效（Compose）
```kotlin
// 加购飞入：animateFloatAsState + 抛物线（手动插值）
val progress by animateFloatAsState(
    targetValue = if (flying) 1f else 0f,
    animationSpec = tween(600, easing = FastOutSlowInEasing)
)
// 位置：x = lerp(start.x, end.x, p)
//       y = lerp(start.y, end.y, p) + sin(p * PI) * arcHeight

// 角标弹跳（elastic 弹簧）
val badgeScale by animateFloatAsState(
    targetValue = if (bumped) 1f else 0f,
    animationSpec = spring(dampingRatio = Spring.DampingRatioMediumBouncy,
                           stiffness = Spring.StiffnessMedium)
)

// 列表错落入场
items.forEachIndexed { i, item ->
    val alpha by animateFloatAsState(
        targetValue = 1f,
        animationSpec = tween(400, delayMillis = i * 40,
                              easing = DecelerateEasing)
    )
}
```

## iOS（SwiftUI）

### 去 AI 味要点
- 图标：SF Symbols（`Image(systemName:)`），禁用 emoji
- 颜色：`Color(red:green:blue:)` 定义在 Asset Catalog；用 `Color.accentColor` 派生
- 字体：系统 SF（`.font(.system(...))`）；自定义字体需嵌入
- 禁用 `.foregroundStyle(.blue)` 等硬编码

### 人味动效（SwiftUI）
```swift
// 加购飞入：withAnimation 驱动位置插值
withAnimation(.easeInOut(duration: 0.6)) { isFlying = true }
// 角标弹跳
withAnimation(.spring(response: 0.4, dampingFraction: 0.5)) { badgeBump = true }

// 列表错落入场
ForEach(items) { item in
    .opacity(shown ? 1 : 0)
    .offset(y: shown ? 0 : 12)
    .animation(.spring(response: 0.4, dampingFraction: 0.7)
               .delay(Double(index) * 0.05), value: shown)
}
```

## 微信小程序（WXML + WXSS）

### 去 AI 味要点
- 图标：iconfont（`<text class="iconfont icon-cart">`）或雪碧图，禁用 emoji
- 颜色：全局 WXSS 变量 `page` 或 CSS 自定义属性，禁止硬编码冷色
- 字体：系统默认（不额外引入 web font）
- 组件：用 `view/text/image` 组合，禁用模板化 `scale-95` 类

### 人味动效（CSS + 小程序 API）
```css
/* 错落入场 */
@keyframes pop-in {
  0%   { opacity: 0; transform: translateY(12px) scale(0.9); }
  100% { opacity: 1; transform: none; }
}
.item { animation: pop-in .4s cubic-bezier(.34,1.56,.64,1) both; }
.item:nth-child(2) { animation-delay: .05s; }
.item:nth-child(3) { animation-delay: .1s; }

/* 数字跳动 */
@keyframes tick {
  0%   { transform: translateY(-4px); opacity: .4; }
  100% { transform: none; opacity: 1; }
}
```
```js
// 加购飞入：用 wx.createSelectorQuery() 取起点/购物车角标坐标，
// 用 wx.createAnimation 做抛物线（分帧插值）到角标，到达后角标弹跳。
// 或简化：只在加购按钮处做缩放脉冲 + 角标 pop 动画。
```
注意：小程序无 rAF，动画用 CSS animation/transition 或 `wx.createAnimation`，避免 JS 每帧 setData（性能差）。

### 小程序特有规则
- 底部 tabBar 建议 ≤5 个；图标用 iconfont 或本地图片
- 页面用 `navigationBarTitleText` 配置导航栏，避免自定义导航复杂度
- `rpx` 单位（750 设计稿基准）做响应式，但**注意**：纯 CSS 动画属性不受 rpx 影响可用 px
- 长列表用 `recycle-view` 或虚拟滚动，避免 setData 大对象

## Web（React/Vue/HTML）

### 去 AI 味要点
- 图标：lucide-react（React）/ vue-feather（Vue）/ 内联 SVG
- 颜色：Tailwind `@theme` 变量或 CSS 自定义属性，禁止 blue-600 类
- 字体：系统栈 + 至多 1 个中文 webfont（Noto Sans SC）
- 渐变：品牌色渐变 `from-brand to-brand-deep`

### 人味动效（GSAP）
见 `motion.md` 的完整 GSAP 模式。

## 跨端一致原则

跨端一致 ≠ 逐像素相同。是**设计语言一致**：色板/间距/语气/交互语义保持一致；实现各按其端规范（iOS 用 SF 而非 Roboto、Android 用 Material 而非自定义、小程序用系统字体）。这样用户在四端感受同一品牌，但每端都用其原生最佳实践。
