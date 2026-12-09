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

## 代码风格

- 仓库保持整洁，不提交临时文件、缓存、`node_modules`。
- 提交信息用祈使句（如 `feat: add ui-humanize skill`）。
