# AI Agent Skills 开源集

> Curated, battle-tested AI agent skills — copy-paste methodologies, scripts & templates for Trae / WorkBuddy / Qoder / Cursor / Doubao. Verified on real projects.

> 经真实项目验证的 AI Agent 技能合集——可即拷即用的方法论、脚本与模板，供 Trae、WorkBuddy、Qoder、Cursor、豆包 等 agent 直接加载。

## 这是什么

这是一个**持续沉淀**的仓库：把日常开发中验证有效的 agent 技能固化下来，跨 agent、跨项目复用。

- **Skills**：方法论 + 脚本/模板，按 `skills/<name>/SKILL.md` 组织，即拷即用
- **Agents**：更复杂的多步工作流 / 子 agent 配置（规划中）

## 收录技能

| 技能 | 说明 | 适用端 |
|---|---|---|
| [ui-humanize](skills/ui-humanize) | 去除 AI 生成 UI 的「模板味」，注入手作感：扫描 AI 信号 → 品牌令牌 → 视觉替换 → 文案去套话 → 加人味动效 → 验证 | Android / iOS / 微信小程序 / Web |
| [ui-humanize-pro](skills/ui-humanize-pro) | **完整版综合设计 agent**：整合 hallmark（58 门 slop 测试 + 21 宏观结构 + 21 主题）、taste-skill（三拨盘 + 禁止模式）、ui-ux-pro-max（多端设计情报）、open-design（GSAP 动效 + 跨端规则）、pencilplaybook（感知默认值）。支持设计新页面、去 AI 味改造、UI 审计、动效专项、跨端落地五类工作流 | Android / iOS / 微信小程序 / Web |
| [global-av-insider-chief-editor](skills/global-av-insider-chief-editor) | **主编与全球情报分析工作流**：全球热点 + Pro AV 产业双层扫描 → 九维选题评分 → 精确事件去重/关联 → 多来源深度调查 → 五级事实核验 → 编辑判断 → 原创分析稿 → 12 项质量审核 → 草稿与发布建议 → 增量进度保存。五种专业视角由单个 Agent 完成；通用方法论与 GLOBAL AV INSIDER 适配分层；第一阶段只产出草稿、不自动发布。含离线模拟与静态校验脚本 | 通用（首个应用场景：GLOBAL AV INSIDER） |

## WorkBuddy 发布打包

本仓库的 SKILL.md 遵循「frontmatter 仅 `name` + `description`」的即拷即用规范；
WorkBuddy 开放平台要求 8 个必填 frontmatter 字段、一层技能目录 ZIP 与
`@references/` 引用语法。两者由打包器在**构建时**转换，源码 SKILL.md 不改动。

```bash
python scripts/package_workbuddy_skill.py --skill skills/<name> --check-only
python scripts/package_workbuddy_skill.py --skill skills/<name>
python scripts/test_package_workbuddy_skill.py
```

生成物在 `dist/workbuddy/<name>-<version>.zip`（该目录被 `.gitignore` 忽略，
属本地构建产物）。首个验证对象为 `global-av-insider-chief-editor` 1.0.0。
完整规范、11 项自动检查、版本台账与"未验证平台兼容事项"见
[docs/workbuddy-packaging.md](docs/workbuddy-packaging.md)。
本机制**不上传、不提交发布审核、不执行真实发布**。

## ui-humanize-pro 整合来源

`ui-humanize-pro` 是 5 个开源 UI 设计 skill 的整合产物（提炼与再组织，非逐字复制）。各来源的许可证与授权均允许再分发，详见技能内的 [NOTICE.md](skills/ui-humanize-pro/NOTICE.md)：

| 上游 skill | 许可证 | 吸收内容 |
|---|---|---|
| **hallmark** | MIT | 58 门 slop 测试、21 宏观结构、21 主题目录、nav/footer 原型、组件菜谱、token 纪律 |
| **taste-skill** | MIT | 三拨盘（方差/动效/密度）、brief 意图推断、设计系统映射、AI tells 禁止模式 |
| **ui-ux-pro-max** | MIT | UX 规则优先级 10 类、四端技术栈要点 |
| **open-design** | Apache-2.0 | GSAP 动效系列（core/scrolltrigger/timeline）、HIG/Material/WCAG 跨端检查 |
| **pencilplaybook** | MIT | 感知心理学默认值（触控/对比度/字距/行高/动效时长） |
| **ui-humanize**（本仓库原创） | MIT | 四端落地差异、AI 味扫描脚本、工作流编排 |

## 快速开始

以 `ui-humanize-pro` 为例，把技能文件夹拷到你使用的 agent 的 skills 目录：

```bash
# Cursor / Claude Code
cp -r skills/ui-humanize-pro ~/.cursor/skills/
# 或 Trae / Qoder / WorkBuddy 的自定义技能目录
cp -r skills/ui-humanize-pro <你的-agent-技能目录>/
```

agent 会在用户说「这 UI 一股 AI 味」或要求「设计新页面 / 审计 UI / 加人味动效」时自动触发该技能。

也可以直接调用配套脚本：

```bash
# 扫描项目里的 AI 味信号（emoji / 冷色 / AI 套话 / 标志字体 / em-dash / 假指标 / 模板渐变）
python skills/ui-humanize-pro/scripts/scan_ai_signals.py <项目目录>
```

## 目录结构

```
├── skills/                    # 技能集合（即拷即用）
│   ├── ui-humanize/           # 精简版：去 AI 味 + 人味动效
│   └── ui-humanize-pro/       # 完整版：四端设计 + 反 AI 味综合 agent
│       ├── SKILL.md           # 触发说明 + 工作流决策树（agent 加载入口）
│       ├── NOTICE.md          # 整合来源与许可证声明
│       ├── references/        # 意图推断/三拨盘/反AI味规则/58门slop测试/宏观结构/跨端/动效/感知默认值
│       ├── assets/            # 品牌令牌模板等
│       └── scripts/           # 可执行脚本（已验证）
├── agents/                    # 复杂子 agent / 工作流配方（规划中）
└── LICENSE
```

## 如何贡献

欢迎把你验证过的好技能沉淀进来：

1. Fork 本仓库
2. 在 `skills/<name>/` 下创建技能，结构参考 [ui-humanize](skills/ui-humanize)：
   - `SKILL.md`：YAML frontmatter（name + description，description 里写清触发场景）+ 工作流
   - `references/`：详细清单、平台差异等按需加载的资料
   - `scripts/`：可重复执行的脚本（必须能跑通）
   - `assets/`：模板、令牌等产出物
3. 在下方表格登记一行，发 PR

### 技能编写规范

- `SKILL.md` 保持精简（<500 行），详细内容放 references/
- description 必须写清「何时触发」—— 这是 agent 决定是否加载的唯一依据
- 脚本必须经过真实运行验证，禁止放没测过的代码
- 一个技能只解决一类问题，不塞无关内容

## License

[MIT](LICENSE)
