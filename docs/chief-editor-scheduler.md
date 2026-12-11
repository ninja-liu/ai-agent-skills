# Chief Editor 定时调度（G10，2026-12-11 启用）

> OWNER 于 2026-12-11 明确授权启用；权威记录见 GAVI
> `agent-continuity/OWNER-DECISIONS.md` 的 G9 / G10。

## 实际启用状态（可核查）

| 项 | 值 |
|---|---|
| 机制 | Windows 任务计划程序（用户级，无需管理员，可逆） |
| 任务 | `GAVI-ChiefEditor-Morning`（每天 08:00）、`GAVI-ChiefEditor-Evening`（每天 20:00），北京时间 |
| 状态 | `Ready` / `Daily`，查询命令 `schtasks /Query /TN GAVI-ChiefEditor-Morning /FO LIST /V` |
| 执行 | `python scripts/chief_editor_runtime.py --scheduled-cycle --slot morning|evening` |
| 运行时进度 | `~/.codebuddy/chief-editor-runtime/progress.json`（独立于仓库） |
| 每轮交接简报 | 同目录 `brief-<UTC>-<slot>.json` |

## 每轮做什么（确定性、离线）

1. 只读本地**已归档**真实采集记录（`records.jsonl`），不联网、不新采集；
2. 以 `sha256(contentText)` 作内容 digest，与游标比较：
   新 canonical URL = `NEW`、同 URL digest 变化 = `UPDATED`、digest 恒定 = `RE-OBSERVATION`；
3. 游标为**已处理 canonical URL 集合 + 每 URL 最后 digest**，不是单一时间戳；
4. append-only 写 `run_history`，`run_id` 重复时 `IDEMPOTENT_SKIP`；
5. 产出交接简报（新候选、watchlist、缺口、边界），供 Agent 会话执行 12 步工作流；
6. 有界重试上限 2 次，进度文件不覆盖历史。

## 诚实的能力边界

- IDE automation 命令 `codebuddy.automation.updateFromTool` 在本环境不存在，
  且无可后台调用的 Agent CLI ⇒ **定时任务不自动产出内容草稿**。
  12 步编辑工作流、事实核验、X 短帖与配图仍由 Agent 会话按交接简报执行。
- GAVI workflows 无 cron，本机制**未改任何 GAVI CI / 采集 / 发布 / 权限策略**。
- `auto_publish=false`、`DRAFT_ONLY`、不调用付费 AI API、不绕过访问控制。

## 停用 / 复核

```bash
schtasks /Delete /TN GAVI-ChiefEditor-Morning /F
schtasks /Delete /TN GAVI-ChiefEditor-Evening /F
python scripts/chief_editor_runtime.py --read
```

停用后应同步把 `progress.json` 的 `scheduler.enabled` 置回 `false`，
并在权威台账中记录。
