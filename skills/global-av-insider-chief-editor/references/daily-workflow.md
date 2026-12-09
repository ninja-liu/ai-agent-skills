# Daily Workflow — 定时调用、增量与失败恢复

> Step 1 与 Step 12 使用。只定义**调用规范**，不启动 Scheduler。

## 1. 调用方式

| 模式 | 触发 | 说明 |
|---|---|---|
| 手动 | 调用方明确要求跑一轮 | 默认模式，读取上轮进度后执行 |
| 定时 | 现有 Scheduler 调用本 Skill | 建议初始频率**每日两次**；本 Skill 不创建/启用 Scheduler |

调用方传入：`mode`、`since`（增量起点）、`progress_path`、`project`（可选）、`scope`（可选）。缺少 `since` 时以上轮 `progress.last_run_at` 为准；首次运行记为 `bootstrap` 并全量扫描。

## 2. 增量扫描

- 只处理 `since` 之后的新信号，或上轮标记为 `OPEN` 的事件簇。
- 用规范化 URL / canonical URL / 项目已有 ID 做已处理去重（见 `investigation-method.md`），**不靠标题相似或内容相似匹配**。
- 已处理事件再次出现 → 记 `RE-OBSERVATION`，仅更新 `last_seen` 与新来源，不重复产出。
- Feed 内容变化但 URL 不变 → 记 `UPDATED`，比较证据与摘要差异后决定是否补查，不直接新开内容。
- **判定依据用内容 digest，不用快照数量或抓取时间。** 真实增量观测（2026-12-09，78 个快照 / 10 个 canonical URL / 8 个调度周期）：digest 恒定（如 9 个快照、正文恒 555 字符）= `RE-OBSERVATION`；digest 变化但 URL 不变（如 6 个快照出现 6 个不同 digest、正文 6,712→6,738 字符）= `UPDATED`；新 canonical URL = `NEW`。仅有"新快照"既不等于新事件，也不等于内容变化。
- **游标不是单一时间戳**：`cursor` 至少保存「已处理 canonical URL 集合 + 每 URL 最后一次 digest」。单一 `last_run_at` 会漏掉同 URL 的内容变化，也会把 append-only 快照误判为新事件。
- 重复投递/同一任务多次调用 → 按 `run_id + event_id` 幂等，结果追加而非覆盖。

## 3. 进度文件结构

```
progress:
  schema_version: 1
  run_id:            <稳定标识，含时间与模式>
  mode:              manual | scheduled | bootstrap
  last_run_at:       UTC
  cursor:            <增量游标 / next_fetch_at 等价物>
  processed_events:  [{event_id, canonical_key, status, last_seen, produced_draft_id}]
  open_questions:    [{event_id, question, owner, added_at}]
  watchlist:         [{event_id, reason, next_check_at}]
  failed_sources:    [{url, reason, retries, last_attempt_at}]
  gaps:              [{capability, reason, workaround}]
  blocked_actions:   [{action, reason}]
  next_run_hint:     <下一轮应优先补查的项>
```

进度文件写到调用方指定的**本地路径**，不写生产数据库。每轮结束必须写，包括空产出轮次。保存失败 → 本轮标记 `progress_write_failed` 并在输出中完整打印进度，供调用方手工保存。

## 4. 失败与有限重试

| 情形 | 处理 |
|---|---|
| 单来源失败/超时 | 记 `failed_sources`，最多**有限重试 2 次**，之后跳过并继续其余来源 |
| 403 / 401 / 付费墙 / 验证码 / robots 禁止 | 不重试、不绕过，记 `blocked` 与原因 |
| 429 / 限流 | 退避或本轮跳过；遵守项目限流策略，不加大压力 |
| 项目能力不可用 | 记 `gaps`，改用可行替代（本地只读文件、手工来源清单），不修改项目系统 |
| 授权缺失 | 记 `blocked_actions`，跳过该动作，不扩大权限 |
| 证据冲突 | 保留双方来源，降级结论（见 `fact-checking.md`） |
| 进度写入失败 | 打印完整进度，标记不完整的轮次，下一轮先补齐 |

**禁止无限重试、禁止整体重跑覆盖历史结果、禁止为凑结果降低阈值。**

## 5. 下一轮持续追踪

每轮 `watchlist` 至少包含：

- 分数 `45–69` 的观察项；
- `open_questions` 中未补查的原始资料；
- 已产出事件的关键变量（当事方回应、后续数据、监管进展）；
- 上轮 `failed_sources` 中可合法重试的项。

下一轮先读 `progress`，再按 `watchlist` 优先补查，最后做新增信号扫描。

## 6. 空产出轮次

`editorial.produce = false` 时仍必须：写进度、记录观察项与理由、更新 `cursor`、给出下一轮追踪点。禁止因为「没有内容」而跳过 Step 12。

## 7. 运行记录（每轮结果必带）

```
run:
  mode, started_at, finished_at, since, cursor_before, cursor_after,
  signals_seen, candidates_scored, events_correlated, sources_checked,
  fact_checks, drafts_produced, publish_level, auto_publish(false),
  retries, blocked_actions, gaps, progress_written
```

`auto_publish` 恒为 `false`，`publish_level` 默认 `DRAFT_ONLY`。定时模式也不改变该默认值。
