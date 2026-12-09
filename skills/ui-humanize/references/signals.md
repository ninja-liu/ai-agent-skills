# AI 味信号完整清单

按维度分组。出现任一条即判定为「AI 味」，应修复。适用于 Android / iOS / 微信小程序 / Web。

## 1. 视觉签名（最明显）

### 冷色默认 palette
AI 模型默认偏好冷灰蓝系，与品牌无关时一律替换为品牌令牌色：

- Tailwind：`text-blue-600` / `bg-blue-50` / `border-blue-600` / `from-blue-600 to-teal-600` / `from-indigo` / `from-cyan` / `from-sky` / `from-violet` / `from-purple`
- 十六进制：`#2563EB`(blue-600)、`#3B82F6`(blue-500)、`#0EA5E9`(sky-500)、`#6366F1`(indigo-500)、`#8B5CF6`(violet-500) 等
- Compose：`Color(0xFF2563EB)`、`Color.Blue`、`Color.Cyan`、`Color.Magenta` 裸用
- SwiftUI：`.blue`、`.indigo`、`.cyan`、`.purple` 裸用
- 小程序：WXSS 里的 `#2563EB` 系硬编码

### 默认渐变组合
AI 常用的"默认好看"渐变，无品牌语义时替换：
- `from-amber-500 to-emerald-600`（黄绿）
- `from-blue-600 to-teal-600`（蓝青）
- `from-emerald-700 to-teal-500`（青绿）
- `from-green-600 to-emerald-800`
- `linear-gradient(45deg, #667eea, #764ba2)`（紫色经典 AI 渐变）

### 无意义 hover/scale
- 所有按钮统一 `active:scale-95` / `hover:scale-105` —— 无差别缩放是 AI 模板特征
- 无 hover 状态变化（只有颜色深浅变化）的整排卡片

## 2. 字体（Web 特征）

- 引入 Plus Jakarta Sans、Space Grotesk、Inter 等"为了好看"的字体，且与品牌无关
- `<link>` 加载多个 web font 家族（AI 常一次引 3-4 个）
- 全站标题用 font-black + tracking-tight 的"海报感"

修复：删除多余字体，用系统栈。中文场景用 Noto Sans SC / PingFang / 微软雅黑；保留系统字体优先。

## 3. 文案

### emoji 当 UI 图标
- 金刚区/导航用 emoji（🥬🥔🍅🍄🧄🥦📦🎁）
- 按钮前缀 emoji（🎉 已满减 / 🔥 仅剩）
- 状态提示用 emoji（✅❌⚠️）

修复：替换为图标库对应图标。Web=lucide-react，Android=Material Icons，iOS=SF Symbols，小程序=iconfont。

### AI 套话模板
高频命中词（出现即改）：

```
猜你喜欢 | 为你推荐 | 智能推荐 | 精选好物 | 品质生活 | 尊享 | 极致
全新升级 | 开启…之旅 | 解锁 | 一站式 | 畅享 | 奢华 | 高效便捷 | 优雅
全程冷链直发 | 极致体验 | 匠心 | 甄选 | 遇见美好
```

替换为**真实业务约束**：
- "猜你喜欢·当季鲜蔬" → "今天买点啥·时令鲜蔬"
- "全程冷链直发" → "次日达 · 满29免运费"（用真实配送约束）
- "极致新鲜" → "晨间采摘 · 当日送达"

### 完美对称/模板结构
- 所有 section 标题格式完全一致（图标+标题+右侧"查看更多"）
- 列表每项字数严格相等、结尾无变化

## 4. 动效

- 全站统一 `fade-in` / `opacity 0→1`（无方向、无物理感）
- 页面切换只有透明度变化
- 无任何微交互（加购无反馈、角标无变化）

修复方向：见 SKILL.md Step 5 的 4 个"人味"动效模式。

## 5. 调试/占位残留

- 按钮、icon 里的 ➕⚡🔧 等调试前缀
- `Lorem ipsum`、`TODO`、`FIXME`、`xxx` 占位
- 明显是演示用的 `demo` / `示例` 硬编码文案（保留时需说明）
