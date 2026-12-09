# Publishing Policy — 质量审核与发布边界

> Step 10–11 使用。**第一阶段默认只产出草稿与发布建议，不自动对外发布。**

## 1. 质量审核清单（逐项过，记录 pass/fail）

| # | 检查项 | 判据 |
|---|---|---|
| 1 | 事实可追溯 | 标题与 `facts` 段每个事实都有 `fact_check` 条目与来源 |
| 2 | 分级正确 | 无 `RUMOR`/`INFERENCE`/`OPINION` 被写成 `CONFIRMED` |
| 3 | 矛盾可见 | 来源分歧已标注，未自行择一 |
| 4 | 信息增量 | `writing-style.md` 四问均可回答，非摘要拼接 |
| 5 | 标题准确 | 无限定省略、无绝对化词滥用、与证据等级一致 |
| 6 | 引用完整 | 来源 ID ↔ 引用清单一致，无虚构 URL/引文 |
| 7 | 独立性 | 印证来源不属同一转载链 |
| 8 | 合规 | 来源获取未绕过访问控制；无付费墙/登录/验证码绕过 |
| 9 | 风险标记 | 严重指控、重大争议、未证实爆料已标 `review_flags` |
| 10 | 不确定性 | `open_questions` 与下一轮观察点已列出 |
| 11 | 空产出合规 | 若本轮不产出，理由与证据不足项已记录 |
| 12 | 副作用 | 无部署、无生产库写入、无真实发布、无付费 API 调用 |

任一 `fail` → 退回对应步骤修改；不得带着 `fail` 进入交付。

## 2. 发布分级

| 级别 | 条件 | 允许动作 |
|---|---|---|
| `DRAFT_ONLY`（默认） | 本 Skill 第一阶段 | 生成草稿 + 发布建议 + 人工确认项 |
| `SUBMIT_FOR_REVIEW` | 调用方明确授权且目标项目具备送审接口 | 提交项目内审流程，仍不对外 |
| `PUBLISH` | 目标项目 OWNER 明确授权 + 平台规则允许 + 人工确认完成 | 按项目既有发布通道执行 |

Skill 本身**不执行** `PUBLISH`；只输出建议与所需授权清单。真实发布必须遵循目标项目已有的 OWNER 授权与平台规则。

## 3. 必须人工确认的情形

- 涉及具体个人或企业的严重指控；
- 重大争议事件且来源存在实质矛盾；
- 未经证实的爆料、匿名材料；
- 可能影响市场、合作关系或监管判断的结论；
- 任何 `evidence_grade < E3` 却影响核心结论的事实；
- 首次启用新的发布通道或新的外部平台。

在结果中写 `publishing.human_confirmation_required: true` 并逐条列出待确认项，不因分数高而自动放行。

## 4. 发布建议字段

```
publishing:
  auto_publish: false                 # 第一阶段恒为 false
  recommended_level: DRAFT_ONLY | SUBMIT_FOR_REVIEW
  target_channel: <项目内通道/待定>
  rationale: <为何建议该级别>
  review_flags: [...]
  human_confirmation_required: true|false
  blocked_actions: [未授权的动作]
  owner_authorization_ref: <授权文件或"none">
```

`owner_authorization_ref` 为 `none` 时禁止建议 `PUBLISH`。禁止用「建议尽快发布」等话术绕过人工确认。

## 5. 权限边界（不可逾越）

- 不部署服务、不启动生产 Scheduler/Worker、不写生产数据库、不执行 DDL。
- 不执行真实 ACK、不重放历史任务包。
- 不调用真实付费 AI API。
- 不执行真实对外发布。
- 不绕过网站登录、付费墙、验证码、身份验证、robots 或限流。
- 不修改目标项目核心系统、事实判定体系或 Event Resolution 冻结边界。
- 来源准入遵循目标项目现有 OWNER 政策；政策文档存在不等于代码已符合，需按项目实际能力执行。

## 6. 与项目发布能力的关系

目标项目已有草稿/送审/发布接口时，按 `global-av-insider-adapter.md` 复用其**读接口与草稿结构**，不新建发布链路。接口不存在或不可用时，输出本地草稿文件 + `progress.gaps` 记录缺口，不自行搭建替代服务。
