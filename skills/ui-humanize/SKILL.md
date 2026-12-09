---
name: ui-humanize
description: "Remove 'AI-generated' telltale signs from UI prototypes/apps and add human-crafted micro-interactions. Use when a user says a UI looks 'AI味' / '像AI生成的' / '一股AI味' / too templated / lacks soul, or asks to make a generated UI (from AI Studio, Cursor, v0, Qoder, etc.) feel handcrafted and human. Covers Android (Jetpack Compose), iOS (SwiftUI), WeChat Mini Program (WXML/WXSS), and Web (React/Vue/HTML). Workflow: scan for AI signals -> fix visuals/tokens -> rewrite copy -> add micro-interactions -> verify by build + visual check."
---

# Ui Humanize

去除 AI 生成 UI 的「模板味」，注入手作感。适用 Android / iOS / 微信小程序 / Web 四种端。

## 核心原则

AI 生成 UI 的「AI 味」来自 4 个维度，逐项排查：

1. **视觉签名**：模板化的冷色（灰蓝/靛蓝/紫）、无意义的渐变、统一 scale-95 缩放
2. **字体**：为"好看"引入的 AI 标志性字体（Plus Jakarta Sans 等），而非系统字体
3. **文案**：emoji 图标、AI 套话（"猜你喜欢/为你推荐/开启旅程"）、完美对称的排版
4. **动效**：千篇一律的淡入淡出，或毫无动效；缺少符合物理直觉的微交互

## 工作流

### Step 1 — 扫描 AI 信号

对目标项目做全量文本扫描，寻找以下信号（完整清单见 `references/signals.md`）：

- **emoji 用于 UI 图标**（🥬🍅🎉🔥 等）→ 应替换为图标库（lucide / Material / SF Symbols / iconfont）
- **冷色 palette**：`blue/indigo/cyan/sky/violet/purple` 系 Tailwind 类或等效色值
- **AI 套话文案**：猜你喜欢 / 为你推荐 / 智能推荐 / 精选好物 / 品质生活 / 极致 / 尊享 / 开启…之旅 / 一站式 / 畅享
- **AI 标志字体**：Plus Jakarta Sans、Space Grotesk、Inter 裸用（若无设计系统）
- **模板渐变**：amber→emerald、blue→teal 这类"默认渐变"
- **无意义 debug/emoji**：按钮里的 ➕⚡ 等

用脚本批量扫描（示例见 `scripts/scan_ai_signals.py`）。

### Step 2 — 建立品牌视觉令牌

在动手改前，先定一套**品牌令牌**（参考 `assets/design-tokens.md`）：

- 主色（品牌绿/蓝等 1 个）+ 促销色（1 个暖色）+ 背景/文字/边框各 2-3 阶
- 用令牌替换全部硬编码冷色，禁止再出现 blue-600/indigo 之类

### Step 3 — 替换视觉签名

- 冷色渐变 → 品牌色渐变（如 `from-brand to-brand-deep`）
- 删除 AI 标志字体，保留系统字体栈（Web 用 Noto Sans SC / PingFang；小程序用系统默认；Android 用默认 + 系统无衬线）
- 状态徽章色与语义对齐：品牌绿=主操作、暖橙=促销/预警、琥珀=等待、玫瑰红=售后/错误

### Step 4 — 改写文案去套话

- emoji → 图标库对应图标（`<Check className="w-3 h-3" />` 代替 🎉）
- AI 套话 → 真实业务语言（"猜你喜欢·当季鲜蔬" → "今天买点啥·时令鲜蔬"）
- 平台口语化：Web/小程序可用"明天送到·满29免运费"这类真实约束描述，替代"全程冷链直发"

### Step 5 — 加"人味"微交互

用 GSAP（Web/小程序 web-view）或平台原生动效（Compose `animate*AsState` + 弹簧、SwiftUI `withAnimation` + `spring`、小程序 CSS transition）加：

- **加购飞入购物车**：点击处飞圆点/图标，抛物线到购物车角标，角标弹性弹跳（`elastic.out`）
- **数字跳动**：倒计时/价格每秒刷新时轻微上浮（`back.out(2)`）
- **列表错落入场**：卡片逐个 `back.out(1.7)` 弹入，而非统一淡入
- **Banner 文字错落滑入**：标签→标题→描述依次上浮

要点：**每个动效都要有物理直觉**（抛物线、弹性、错落、阻尼），避免统一 fade-in。

### Step 6 — 验证

1. **构建**：`npm run build` / `./gradlew assembleDebug` / `xcodebuild` / 小程序开发者工具编译
2. **视觉检查**：用浏览器或模拟器打开，截图确认无残留冷色、emoji、错位
3. **回归扫描**：重跑 Step 1 脚本，确认 0 命中
4. **动效验证**：实际触发（加购/切页/倒计时），确认动画执行且完成后元素清理干净

## 平台差异速查

不同端的落地方式差异较大，动手前必读 `references/platforms.md`：

| 维度 | Android | iOS | 微信小程序 | Web |
|---|---|---|---|---|
| 布局 | Jetpack Compose | SwiftUI | WXML+WXSS | React/Vue/HTML |
| 图标 | Material Icons | SF Symbols | iconfont/图片 | lucide-react 等 |
| 动效 | `animate*AsState`+spring | `withAnimation(.spring)` | CSS animation/transition | GSAP / motion |
| 字体 | 系统默认 | SF | 系统默认 | 系统字体栈 |

## Resources

- `references/signals.md` — AI 味信号完整清单（含各端变体），扫描时逐项对照
- `references/platforms.md` — 四端落地差异与动效实现要点
- `assets/design-tokens.md` — 品牌视觉令牌模板（色板/文字/边框规范）
- `scripts/scan_ai_signals.py` — 批量扫描 emoji/冷色/AI 套话/字体，供 Step 1/6 复用
