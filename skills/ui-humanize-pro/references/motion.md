# 人味动效：GSAP 模式 + 各端实现 + 微交互原理

来源：ui-humanize 动效 + open-design 的 GSAP 系列（gsap-core/scrolltrigger/timeline）+ taste-skill 动效纪律 + pencilplaybook 动效时长表。

## 动效原理：什么是"人味"动效

AI 生成的动效是**统一 fade-in**（无方向、无物理感）。人做的动效有物理直觉：

1. **错落入场**：元素逐个 `back.out` 弹入（带轻微过冲），而非统一淡入
2. **数字跳动**：倒计时/价格刷新时轻微上浮
3. **物理反馈**：按压时 `scale[0.98]`、角标弹性弹跳
4. **空间连续性**：元素移动遵循真实路径（抛物线），而非瞬间位移

**动效必须有动机**：加动画前问"它在传达什么？"——hierarchy（吸引注意）/ storytelling（按叙事顺序揭示）/ feedback（确认用户动作）/ state transition（显示变化）是有效答案，"看起来酷"无效。

**克制优先**：大多数页面动效过多而非过少。如果删掉一个动画不损失用户信息，删掉它。

## 动效时长与缓动（pencilplaybook 科学默认值）

| 属性 | 默认值 | 理由 |
|---|---|---|
| 时长下限 | 100ms | 低于此不可感知，应 snap |
| 时长标准 | 200-300ms | 多数 UI 过渡 |
| 时长上限 | 400ms | 复杂编排专用，从不超 500ms |
| 入场缓动 | `cubic-bezier(0, 0, 0.2, 1)` | 减速——到达元素稳定 |
| 离场缓动 | `cubic-bezier(0.4, 0, 1, 1)` | 加速——离开元素快速消失 |
| 标准缓动 | `cubic-bezier(0.4, 0, 0.2, 1)` | 屏内重定位 |

**只动 transform + opacity**。永不动画 width/height/top/left/margin/padding。所有动效必须 `prefers-reduced-motion: reduce` 兜底（空间动效塌缩为 ≤150ms opacity 交叉淡入）。

## Web — GSAP 模式

### 基础设施
```js
import gsap from 'gsap';
// 用 gsap.context() 包裹并 ctx.revert() 清理，避免 StrictMode/卸载泄漏
useEffect(() => {
  if (!ref.current) return;
  const ctx = gsap.context(() => { /* tweens */ }, ref);
  return () => ctx.revert();
}, []);
// 元素不存在时先判空再建 tween
// 沙箱/测试环境 rAF 会被节流，验证动画用真实浏览器
```

### 加购飞入购物车（抛物线 + 角标弹性弹跳）
```js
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
```
要点：手动创建 DOM 圆点时，动画结束必须 `remove()` 清理。

### 列表错落入场
```js
gsap.fromTo('#grid > *', { y: 10, scale: 0.9, opacity: 0 },
  { y: 0, scale: 1, opacity: 1, stagger: 0.035,
    ease: 'back.out(1.7)', clearProps: 'transform' });
```

### 数字跳动（倒计时/价格）
```js
gsap.fromTo(num, { y: -6, opacity: 0.4 },
  { y: 0, opacity: 1, duration: 0.45, ease: 'back.out(2)' });
```

### Banner 文字错落滑入
```js
gsap.fromTo('[data-banner-title]', { y: 12, opacity: 0 },
  { y: 0, opacity: 1, delay: 0.06, ease: 'back.out(1.6)' });
```

### ScrollTrigger 要点（滚动驱动）
- Sticky-stack 用 `start: "top top"`（不是 `"top center"` 或 `"top 80%"`），`pin: true`
- Horizontal-pan：pin wrapper，`end: () => "+=${distance}"`，`scrub: 1`，`invalidateOnRefresh: true`
- 简单 scroll-reveal 优先用 Motion `whileInView`（更轻），GSAP 留给 pin/scrub 工作
- `gsap.registerPlugin(ScrollTrigger)`；组件卸载 `ctx.revert()`

### GSAP 推荐场景（vs CSS）
优先 GSAP：timeline 排序、运行时控制（pause/reverse/seek）、复杂 easing、scroll 驱动、JS 计算的动态值、SVG morph。简单过渡用 CSS 动画就够。

## Android — Compose（代码见 platforms.md）

- 用 `animate*AsState` + spring（`Spring.DampingRatioMediumBouncy`）
- 不用 `useState` 追连续值（鼠标/scroll/物理）——Compose 用 `animateFloatAsState` 等
- 抛物线用正弦插值（`sin(p * PI) * arcHeight`）

## iOS — SwiftUI（代码见 platforms.md）

- `withAnimation(.spring(response:dampingFraction:))` 做弹性
- `.contentTransition(.numericText())` 做数字滚动
- 尊重 `@Environment(\.accessibilityReduceMotion)`

## 小程序 — CSS/Animation（代码见 platforms.md）

- 无 rAF，用 CSS animation/transition 或 `wx.createAnimation`
- 避免 JS 每帧 setData（性能差）
- 入场用 `cubic-bezier(.34,1.56,.64,1)`（带过冲），延迟用 nth-child

## 禁止的动效模式

- **禁止 `window.addEventListener("scroll", ...)`** — 用 Motion `useScroll()` / GSAP ScrollTrigger / IntersectionObserver / CSS scroll-driven animations
- **禁止动画 layout 属性**（width/height/top/left/margin/padding）
- **禁止统一 hover scale**（`hover:scale-105` 到处用）
- **禁止状态变化的 overshoot 缓动**（按钮/弹窗/工具提示；过冲只留给物理交互）
- **禁止焦点环动画**（必须立即出现）
- **禁止庆祝 toast** 用于用户已能看到效果的动作
- **禁止混合 GSAP + Motion 在同一组件树**（争帧）
- **禁止 marquee 每页 >1 个**
