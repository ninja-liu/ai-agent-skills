# 贡献指南

感谢你想往这个仓库沉淀技能。请遵循以下流程，确保每个技能开箱即用。

## 新增一个技能

1. **Fork + Clone** 本仓库。
2. 在 `skills/` 下新建目录 `skills/<your-skill-name>/`。
3. 使用 [skills/TEMPLATE.md](skills/TEMPLATE.md) 作为起点，创建 `SKILL.md`。
4. 按需补充 `references/`（详细资料）、`scripts/`（可执行脚本）、`assets/`（模板/令牌）。
5. 运行技能配套脚本做一次真实验证（脚本必须能跑通）。
6. 在 `README.md` 的「收录技能」表格登记一行。
7. 提交 PR。

## SKILL.md 编写规范

- **frontmatter 只有两个字段**：`name` 和 `description`。
  - `description` 必须写清「何时触发」：具体场景、文件类型、任务类型。这是 agent 决定是否加载技能的唯一依据。
- **正文用祈使句**，写给另一个 agent 看，不写给人类读者。
- 保持精简（<500 行），详细清单放 `references/`。
- 工作流必须有**验证步骤**（构建 / 测试 / 截图），不能只讲怎么做。

## 脚本要求

- 脚本必须**真实运行过**再提交。
- 用 Python/Bash 等常见语言，声明依赖和用法（`argparse` 或注释）。
- 考虑跨平台（Windows / macOS / Linux），路径处理要健壮。

## 命名建议

- 技能名小写连字符（如 `ui-humanize`、`pdf-splitter`）。
- 一个技能只解决一类问题，宁拆勿堆。

## 发布到 WorkBuddy（可选）

需要 WorkBuddy 开放平台 ZIP 发布包时，在 `skills/<name>/` 下增加
`workbuddy.json`（8 个必填字段 + 版本 + 排除/重映射/改写规则），然后：

```bash
python scripts/package_workbuddy_skill.py --skill skills/<name> --check-only
python scripts/package_workbuddy_skill.py --skill skills/<name>
python scripts/test_package_workbuddy_skill.py
```

- 源码 `SKILL.md` 仍只保留 `name` + `description`，**不要**为平台改写成 8 字段；
  打包器会在构建时生成发布版 frontmatter 与 `@references/` 语法。
- 官方只支持 `references/`、`scripts/`、`templates/`；`assets/` 需配置重映射。
- 版本号只改 `workbuddy.json`，不要手工编辑 ZIP；同版本源码变化会被台账拒绝。
- 构建产物在 `dist/workbuddy/`（已被忽略），版本对应关系在
  `scripts/workbuddy/release-ledger.json`（需提交）。
- 只生成本地测试包；上传与发布由 OWNER 另行决定，见
  [docs/workbuddy-packaging.md](docs/workbuddy-packaging.md)。

## 代码风格

- 仓库保持整洁，不提交临时文件、缓存、`node_modules`。
- 提交信息用祈使句（如 `feat: add ui-humanize skill`）。
