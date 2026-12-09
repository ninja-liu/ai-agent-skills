# 品牌视觉令牌模板

在动手改造前，先据品牌定位确立令牌，再用令牌替换全部硬编码颜色。以下用「生鲜电商」为示例，可套用到任何品类。

## 色板（生鲜电商示例）

| 令牌 | 值 | 用途 |
|---|---|---|
| `--brand` | `#2E7D32` | 主操作、主品牌色 |
| `--brand-deep` | `#1B5E20` | 渐变深端、按压态 |
| `--brand-dark` | `#14522B` | 深色背景（如手机外壳） |
| `--promo` | `#FF8F00` | 促销、折扣、秒杀 |
| `--bg` | `#F6FAF5` | 页面背景（暖白） |
| `--bg-sub` | `#F0F6EF` | 次级背景（卡片分隔） |
| `--ink` | `#1A3A2A` | 主文字（墨绿黑） |
| `--text-2` | `#45624F` | 次级文字 |
| `--text-3` | `#6B8474` | 辅助文字 |
| `--rule` | `rgba(46,125,50,.12)` | 边框（品牌色低透明） |
| `--shadow` | `0 4px 24px rgba(46,125,50,.08)` | 柔和品牌投影 |

## 中性色体系（替代冷灰蓝 slate）

AI 默认的 slate 冷灰蓝会带来 AI 味。用暖绿中性灰替代（Tailwind 全量覆盖示例）：

```css
--color-slate-50:  #F8FAF7;
--color-slate-100: #EFF4EE;
--color-slate-200: #DFE7DD;
--color-slate-300: #C5D2C2;
--color-slate-400: #A3B6A0;
--color-slate-500: #839A80;
--color-slate-600: #647E62;
--color-slate-700: #4D644C;
--color-slate-800: #374B37;
--color-slate-900: #27362A;
--color-slate-950: #14201A;
```

## 语义色映射

| 场景 | 颜色 | 禁用项 |
|---|---|---|
| 主操作/选中 | 品牌绿 | blue-600 |
| 促销/秒杀/库存紧张 | 促销橙 | red-500 直用（除非错误） |
| 等待/分拣中 | 琥珀 amber | — |
| 错误/售后/售罄 | 玫瑰红 rose | 大范围 red |
| 中性分隔 | 暖绿中性灰 | slate 冷灰 |

## 状态色徽章对照

- 待配送/进行中 → 品牌绿
- 促销/仅剩 N 份 → 促销橙
- 待支付/分拣中 → 琥珀
- 退款/售后 → 玫瑰红（或品牌绿+文案区分）

## 字体栈

- Web：`Noto Sans SC`（400-700 一档即可），或纯系统栈 `system-ui, -apple-system, "PingFang SC", "Microsoft YaHei"`
- Android：`FontFamily.Default`
- iOS：系统 SF
- 小程序：系统默认
- **禁用**：Plus Jakarta Sans、Space Grotesk 等"为了好看"引入的字体
