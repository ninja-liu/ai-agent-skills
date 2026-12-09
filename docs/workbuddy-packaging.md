# WorkBuddy Skill 发布打包规范

> 目标：从本统一仓库中任选一个 Skill，生成符合 WorkBuddy 开放平台规范的
> **独立 ZIP 发布包**。本机制只做本地构建与校验，**不上传、不提交审核、不发布**。

## 1. 官方规范核实结果

来源：<https://open.workbuddy.cn/docs/skill>（2026-12-09 读取两次，内容一致）。
结构化固化在 `scripts/workbuddy/official-spec.json`，可被工具与测试直接引用。

### 1.1 SKILL.md frontmatter

**必填 8 个字段**：

| 字段 | 含义 |
|---|---|
| `name` | 技能标识 |
| `display_name` | 市场中文展示名称 |
| `display_name_en` | 市场英文展示名称 |
| `description` | 写清用途和触发词 |
| `description_zh` | 简短中文介绍（详情页） |
| `description_en` | 简短英文介绍（详情页） |
| `version` | 版本号（官方示例 `1.0.0`） |
| `author` | 合作方名称 |

**可选**：`allowed-tools`（工具白名单，逗号分隔）、`examples_zh`、`examples_en`。

> 官方该页未说明 `allowed-tools` 的具体取值与生效方式，本机制不设置该字段，
> 也不假称平台具备特定工具。

### 1.2 ZIP 内部目录层级

官方「技能基础结构」：

```
{skill-name}/
├── SKILL.md              # ★ 必须，位于技能目录根部
├── references/           # 可选
├── scripts/              # 可选
└── templates/            # 可选
```

- ZIP 内**只有一层技能目录**，`SKILL.md` 直接在其下；不得把 `SKILL.md` 放在
  ZIP 根，也不得再套一层父目录。
- 官方**只列出** `references/`、`scripts/`、`templates/` 三类子目录，
  **没有 `assets/`**。本机制把 `assets/` 重映射到 `templates/` 并改写引用。

### 1.3 子资源与引用兼容

| 目录 | 官方用法 | 本机制 |
|---|---|---|
| `references/` | 在 SKILL.md 中通过 **`@references/xxx.md`** 引用，AI 执行时读入上下文 | 打包器自动把反引号路径转换为 `@references/xxx.md`，并校验每个引用存在 |
| `scripts/` | AI 通过 **Bash** 工具执行；在 SKILL.md 中声明调用命令和参数 | 保留脚本；正文写成可调用命令形式；同时检查是否存在不可移植依赖 |
| `templates/` | 可复用模板脚本或配置文件 | 承接 `assets/` 的样例/模板数据 |

### 1.4 上传限制：**官方该页未规定**

该页**没有**给出 ZIP 大小、单文件大小、目录嵌套层数或扩展名的数值上限，
也没有列出禁止的文件类型。因此：

- `official-spec.json` 中这些字段记为 `null` + `NOT_SPECIFIED_ON_THIS_PAGE`；
- 打包器里的 `LOCAL_MAX_FILE_BYTES` / `LOCAL_MAX_ZIP_BYTES` /
  `LOCAL_MAX_PATH_DEPTH` 是**本地保守护栏**，**不是官方要求**；
- manifest 明确写出 `"local_guards_note"`，不把自设约束冒充平台规则。

官方只说明：提交 ZIP 后解析失败可对照「技能基础结构」「子资源目录说明」定位，
仍无法定位可联系运营 `openworkbuddy@tencent.com`。

## 2. 仓库规范与平台规范的冲突（及解决方式）

| 项 | 本仓库 `CONTRIBUTING.md` | WorkBuddy | 解决 |
|---|---|---|---|
| frontmatter | **只有** `name` + `description` | 必填 8 个字段 | **不改源码 SKILL.md**；每个待发布 Skill 提供 `workbuddy.json`，打包器生成发布版 frontmatter |
| 目录 | 允许 `assets/` | 不支持 `assets/` | 打包时重映射到 `templates/` |
| 引用语法 | 反引号路径 | `@references/` | 打包时自动转换 |
| 加载方式 | `cp -r` 到 agent skills 目录 | 上传 ZIP 到开放平台 | 发布版正文改写为平台安装说明 |

⇒ 源码保持"即拷即用"，发布版满足平台规范，两者由**同一份配置 + 同一套转换**
生成，不手工编辑 ZIP。

## 3. 使用方法

```bash
# 预检（不写任何文件；含内存构建 + ZIP 校验）
python scripts/package_workbuddy_skill.py --skill skills/<name> --check-only

# 生成发布包到 dist/workbuddy/<name>-<version>.zip
python scripts/package_workbuddy_skill.py --skill skills/<name>

# 校验已生成的 ZIP 是否与当前源码一致
python scripts/package_workbuddy_skill.py --skill skills/<name> \
  --verify-only dist/workbuddy/<name>-<version>.zip

# 打包器自检 / 完整离线测试
python scripts/package_workbuddy_skill.py --self-test
python scripts/test_package_workbuddy_skill.py
```

`--skill` 缺省为 `skills/global-av-insider-chief-editor`。每个要发布的 Skill
必须提供 `skills/<name>/workbuddy.json`；没有该配置的 Skill 会被明确拒绝，
不会被静默打包。

### `workbuddy.json` 字段

| 字段 | 用途 |
|---|---|
| `name` / `version` 等 8 个必填字段 | 发布版 frontmatter；`name` 必须等于目录名，`version` 必须 `X.Y.Z` |
| `examples_zh` / `examples_en` | 可选，市场详情页「试试这样用」 |
| `exclude_paths` | 不进入发布包的文件（如项目专用适配文档、仓库专用校验脚本） |
| `path_remap` | 目录重映射，如 `"assets/": "templates/"` |
| `content_rewrites` | 精确文本替换（用于脚本内路径、references 交叉引用） |
| `body_replacements` | SKILL.md 正文的精确替换（平台边界、加载方式等） |
| `extra_files` | 额外注入文件，如通用宿主项目适配文档 |
| `body_append` | 追加到发布版 SKILL.md 末尾的平台说明 |

所有替换都要求**精确命中**，未命中即报错，避免源码演进后发布包悄悄过期。

## 4. 打包前自动检查（11 项）

| # | 检查 | 失败行为 |
|---|---|---|
| 1 | `SKILL.md` 存在 | 报错退出 |
| 2 | YAML frontmatter 可解析（PyYAML 严格校验，缺失时降级到内置解析） | 报错退出 |
| 3 | WorkBuddy 8 个必填元数据齐全 | 报错退出 |
| 4 | `name`（小写连字符且等于目录名）、`version`（`X.Y.Z`）合法 | 报错退出 |
| 5 | `@references/` / `references/` 引用的文件都存在 | 报错退出 |
| 6 | `scripts/` / `templates/` 引用的文件都存在 | 报错退出 |
| 7 | 无密钥/Token/Cookie、本机绝对路径、不可移植依赖、私有系统引用 | 报错退出 |
| 8 | 只有官方三类子目录；`assets/` 等不支持目录被拒绝 | 报错退出 |
| 9 | 发布内容完整（无空文件、必要文件齐全） | 报错退出 |
| 10 | ZIP 路径层级合法（一层技能目录、无 `..`/绝对路径/反斜杠、深度受限） | 报错退出 |
| 11 | 全部发布文件内无悬空 `.md` 文档引用（含 references 之间的交叉引用） | 报错退出 |

**检查对象是转换后的发布内容，不是源码。** 先在内存构建并逐条校验，全部通过
才写入 `dist/workbuddy/`；任一失败不产出残包。写入后再做一次 ZIP 解压级复核
（条目路径、内容哈希、frontmatter、`@references/` 语法）。

## 5. 版本管理

- 版本号**唯一来源**是 `skills/<name>/workbuddy.json` 的 `version`；
  ZIP 名为 `<name>-<version>.zip`。
- 每次构建生成同名 `.manifest.json`：记录源码 commit、源码内容哈希、
  ZIP SHA-256、逐文件哈希、11 项检查结果、官方规范核实时间与"官方未规定限制"标记。
- `scripts/workbuddy/release-ledger.json` 是可提交的**版本台账**，把
  「版本 ↔ 源码 commit/哈希 ↔ 包哈希」绑定。
- **防漂移**：同一版本若源码哈希变化，默认拒绝重建并要求 bump 版本；
  确属"尚未发布的本地重打包"时可显式 `--allow-rebuild`（会同步刷新台账）。
- `dist/` 已被仓库 `.gitignore` 忽略：ZIP 是**本地构建产物**，不入库；
  可提交的 `workbuddy.json` + `release-ledger.json` 保证任何版本都能从源码复现。
- **禁止手工编辑 ZIP**；若发布包与台账哈希不一致，`--verify-only` 会失败。

## 6. 首个 Skill 的 WorkBuddy 适配

`global-av-insider-chief-editor` 分为三层：

| 层 | 发布包处理 |
|---|---|
| 通用能力（8 篇方法论 references + 离线模拟脚本） | **保留**：选题评分、事件关联、深度调查、事实核验、编辑判断、写作、质量审核、增量工作流 |
| GLOBAL AV INSIDER 项目专用知识 | **排除** `references/global-av-insider-adapter.md`（含私有仓库路径、内部治理文件、私有知识库入口、本地路径与内部 API） |
| 依赖本地 Agent / 私有仓库 / 特定工具的能力 | **不假称可用**：注入通用 `references/host-project-adapter.md`，明确"仅当调用方自行提供项目资料时复用，否则登记 `progress.gaps`"；排除仓库专用 `scripts/validate_skill.py` |

发布版 SKILL.md 追加「WorkBuddy 平台边界」段：不自带新闻源、数据库、私有仓库
访问权或外部 API 凭据；`scripts/` 仅在平台提供 Bash/Python 时可用；
`templates/` 中的 JSON 是全量 `SIMULATED` 样例；默认 `auto_publish=false`。

## 7. 已验证 / 未验证

**已本地验证**：官方规范静态对照、11 项预检、正常打包、解压、ZIP 路径、
全部引用解析、frontmatter 8 字段、脚本在解压后可离线运行、manifest/ledger/哈希一致。
详见 `scripts/test_package_workbuddy_skill.py`（43 项）。

**未验证（不得宣称）**：

- 真实开放平台上传、解析与安装（本任务无上传权限，也未执行）；
- 平台实际提供的 Bash/Python 运行时版本与脚本可执行性；
- `allowed-tools` 白名单取值与生效方式；
- 官方未列出的字段/目录是否被静默忽略；
- 官方该页之外的其它页面是否另有数值限制。

> 因此本报告只能说**本地静态验证通过**，不能说「已通过 WorkBuddy 平台解析」。
> `manifest.json` 中 `platform_parse_verified: false`、
> `platform_upload: "NOT_PERFORMED"` 明确记录这一点。
