# 四端落地差异与动效实现

## Android（Jetpack Compose）

### 去 AI 味要点
- 图标：`material-icons` / `material-icons-extended`，禁用 emoji 当图标
- 颜色：品牌色定义在 `Color.kt`，用 `MaterialTheme.colorScheme` 派生；禁止 `Color.Blue` 裸用
- 字体：`FontFamily.Default`（系统 Roboto/苹方）；自定义需随包
- 状态语义：主操作=品牌色，促销/预警=暖橙，错误/售后=玫瑰红

### 人味动效（Compose）
```kotlin
// 加购飞入：用 animateFloatAsState + 抛物线（手动插值）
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

// 倒计时数字跳动
// 文本变化时触发 scale 1→1.08→1 的 keyframes，配合 y 微位移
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

// 数字跳动
// 用 .contentTransition(.numericText()) + .animation 实现倒计时数字滚动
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

## Web（React/Vue/HTML）

### 去 AI 味要点
- 图标：lucide-react（React）/ vue-feather（Vue）/ 内联 SVG
- 颜色：Tailwind `@theme` 变量或 CSS 自定义属性，禁止 blue-600 类
- 字体：系统栈 + 至多 1 个中文 webfont（Noto Sans SC）
- 渐变：品牌色渐变 `from-brand to-brand-deep`

### 人味动效（GSAP）
```js
import gsap from 'gsap';

// 加购飞入：圆点沿抛物线飞向购物车 + 角标弹性弹跳
gsap.to(state, { p: 1, duration: 0.62, ease: 'power1.inOut',
  onUpdate: () => {
    const p = state.p;
    const x = sx + (tx - sx) * p;
    const y = sy + (ty - sy) * p + Math.sin(p * Math.PI) * -arcH;
    dot.style.transform = `translate(${x}px, ${y}px)`;
  },
  onComplete: () => {
    dot.remove();
    gsap.fromTo(badge, { scale: 0.3 }, {
      scale: 1, duration: 0.45, ease: 'elastic.out(1, 0.45)'
    });
  }
});

// 列表错落入场
gsap.fromTo('#grid > *', { y: 10, scale: 0.9, opacity: 0 },
  { y: 0, scale: 1, opacity: 1, stagger: 0.035,
    ease: 'back.out(1.7)', clearProps: 'transform' });

// 倒计时数字跳动
gsap.fromTo(num, { y: -6, opacity: 0.4 },
  { y: 0, opacity: 1, duration: 0.45, ease: 'back.out(2)' });

// Banner 文字错落滑入
gsap.fromTo('[data-banner-title]', { y: 12, opacity: 0 },
  { y: 0, opacity: 1, delay: 0.06, ease: 'back.out(1.6)' });
```

**GSAP 注意事项**：
- 用 `gsap.context()` 包裹并 `ctx.revert()` 清理，避免 StrictMode/卸载泄漏
- 元素不存在时先判空再建 tween，否则 GSAP 报警告
- 沙箱/测试环境 rAF 会被节流，验证动画用真实浏览器
- 手动创建 DOM 圆点时，动画结束必须 `remove()` 清理
