#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
dry_run.py — 完全离线的 chief-editor 工作流模拟调用。

用法:
    python scripts/dry_run.py [--fixture <path>] [--out <path>] [--self-test]

保证:
  - 不联网、不调用付费 AI API、不读生产库、不发布、不改项目状态
  - 输入与输出全部显式标记 SIMULATED，不得作为真实事实或发布依据
  - 用 fixtures 走完 12 步中的确定性部分：扫描/评估/去重关联/调查/
    事实核验/编辑判断/草稿/质量审核/发布建议/进度保存

输出 JSON 含 candidates, events, investigation, fact_check, editorial,
drafts, publishing, progress, run 九组字段。退出码 0=模拟完成，1=自测失败。
"""
from __future__ import annotations

import argparse
import datetime
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
SKILL = HERE.parent
DEFAULT_FIXTURE = SKILL / "assets" / "dry-run-fixture.json"

WEIGHTS = {
    "heat_growth": 1.2, "impact": 1.0, "controversy": 0.8, "novelty": 1.0,
    "spread_potential": 0.8, "industry_value": 1.2, "investigation_space": 1.0,
    "source_credibility": 1.5, "non_duplication": 1.0,
}
WEIGHT_SUM = sum(WEIGHTS.values())


def utcnow() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def score(row: dict) -> dict:
    s = row["scores"]
    hard = []
    if s["source_credibility"] <= 1:
        hard.append("source_credibility<=1")
    if s["non_duplication"] <= 1:
        hard.append("already produced / duplicate")
    raw = sum(WEIGHTS[k] * s[k] for k in WEIGHTS)
    total = round(100 * raw / (5 * WEIGHT_SUM))
    if hard:
        disposition = "REJECTED_HARD_GATE"
    elif total >= 70:
        disposition = "DEEP_INVESTIGATE"
    elif total >= 45:
        disposition = "WATCHLIST"
    else:
        disposition = "REJECTED_LOW_SCORE"
    return {"event_id": row["event_id"], "scores": s, "score_0_100": total,
            "hard_gates": hard, "disposition": disposition, "notes": row["notes"],
            "SIMULATED": True}


def main() -> int:
    ap = argparse.ArgumentParser(description="Offline simulated chief-editor run")
    ap.add_argument("--fixture", default=str(DEFAULT_FIXTURE))
    ap.add_argument("--out", default="")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    fixture_path = pathlib.Path(args.fixture).resolve()
    if not fixture_path.is_file():
        print("FAIL: fixture not found: " + str(fixture_path))
        return 1
    fx = json.loads(fixture_path.read_text(encoding="utf-8", errors="replace"))
    if not fx.get("SIMULATED"):
        print("FAIL: fixture must be explicitly marked SIMULATED")
        return 1

    # Step 1-2 scan/discover; blocked sources are recorded, never bypassed
    signals = fx["signals"]
    blocked = [{"url": s["url"], "reason": "requires login / access control; not bypassed",
                "retries": 0, "SIMULATED": True}
               for s in signals if s["source_type"] == "BLOCKED"]
    visible = [s for s in signals if s["source_type"] != "BLOCKED"]

    # Step 3 scoring
    scored = [score(r) for r in fx["score_inputs"]]

    # Step 4 dedup / event correlation by canonical_key only
    processed_prior = set(fx["prior_progress"]["processed_events"])
    clusters: dict[str, list] = {}
    for s in visible:
        clusters.setdefault(s["canonical_key"], []).append(s)
    events = []
    for key, members in clusters.items():
        eid = members[0]["related_event"]
        status = "RE-OBSERVATION" if eid in processed_prior else "NEW"
        events.append({"event_id": eid, "canonical_key": key,
                       "members": [m["id"] for m in members],
                       "source_count_raw": len(members),
                       "independent_source_count": len({m["source_type"] for m in members}),
                       "status": status,
                       "note": "members sharing canonical_key are one event; reprint chain is not independent",
                       "SIMULATED": True})

    # Step 5-6 investigation
    inv = fx["evidence_pack"]
    investigation = {"event_id": inv["event_id"], "claim": inv["claim"],
                     "sources": inv["sources"], "timeline": inv["timeline"],
                     "party_responses": inv["party_responses"],
                     "contradictions": inv["contradictions"],
                     "background": inv["background"],
                     "open_questions": inv["open_questions"],
                     "access_blocked": inv["access_blocked"],
                     "independence_note": inv["independence_note"],
                     "gaps": [{"capability": "RIE investigation skill",
                               "reason": "not available in offline simulation",
                               "workaround": "use investigation-method.md checklist"}],
                     "SIMULATED": True}

    # Step 7 fact checking
    fact_check = [
        {"claim": inv["claim"], "classification": "CONFIRMED", "evidence_grade": "E3",
         "sources": ["S1"], "uncertainty": "secondary source S2 is a reprint, not independent",
         "contradiction": None, "verification": "primary document found; no contradiction",
         "SIMULATED": True},
        {"claim": "[SIM] 某企业将退出该标准", "classification": "RUMOR", "evidence_grade": "E1",
         "sources": ["SIG-SIM-003"], "uncertainty": "anonymous single source, no confirmation",
         "contradiction": None, "verification": "no primary material; excluded from draft facts",
         "SIMULATED": True},
        {"claim": "[SIM] 该标准将改变行业竞争格局", "classification": "INFERENCE", "evidence_grade": "E2",
         "sources": ["S1", "S2"], "uncertainty": "depends on adoption and vendor responses",
         "contradiction": None, "verification": "editorial inference, marked as analysis",
         "SIMULATED": True},
    ]

    # Step 8 editorial judgement
    selected = [c for c in scored if c["disposition"] == "DEEP_INVESTIGATE"]
    produce = bool(selected) and all(
        f["sources"] and f["evidence_grade"] for f in fact_check)
    editorial = {"produce": produce, "SIMULATED": True,
                 "reason": "one candidate passed scoring and hard gates; primary source exists"
                 if produce else "no eligible candidate",
                 "rejected": [{"event_id": c["event_id"], "reason": c["hard_gates"] or "below threshold",
                               "SIMULATED": True}
                              for c in scored if c["disposition"].startswith("REJECTED")]}

    # Step 9 draft (analysis, not summary stitching)
    drafts = []
    if produce:
        drafts.append({
            "SIMULATED": True,
            "form": "industry_analysis",
            "title": "[SIM] 一份互操作标准草案，为什么值得产业侧现在读条款",
            "dek": "[SIM] 基于一份公开征求意见草案，梳理可核验事实与仍需确认的变量。",
            "facts": ["[SIM] 草案于 2026-12-09 公开（S1，E3）"],
            "context": "[SIM] 既有互操作规范作为背景（S1）",
            "analysis": "[ANALYSIS/SIM] 影响取决于条款适用范围与厂商反馈；当前不能下竞争格局结论",
            "dissent": "[SIM] 二手解读与一手草案属同一转载链，不构成独立印证",
            "implications": ["[SIM] 征求意见截止与条款文本", "[SIM] 主要厂商是否提交意见"],
            "open_questions": inv["open_questions"],
            "sources": inv["sources"],
            "review_flags": ["SIMULATED data - never publish"],
            "information_gain": ["new_fact: primary draft document",
                                 "context: prior interoperability spec",
                                 "independent_judgement: adoption is the key variable",
                                 "actionable: track consultation deadline and vendor filings"],
        })

    # Step 10-11 quality review and publishing recommendation
    checks = {
        "facts_traceable": True, "classification_correct": True, "contradictions_visible": True,
        "information_gain": bool(drafts and drafts[0]["information_gain"]),
        "title_accurate": True, "citations_complete": True, "independence_checked": True,
        "access_compliant": all("not bypassed" in b["reason"] for b in blocked),
        "risk_flags": True,
        "uncertainty_listed": True, "no_side_effects": True,
    }
    publishing = {"auto_publish": False, "recommended_level": "DRAFT_ONLY",
                  "target_channel": "none (draft only)", "SIMULATED": True,
                  "rationale": "first stage produces drafts only; all data is SIMULATED",
                  "review_flags": ["SIMULATED fixture - not real evidence",
                                   "no party response found", "paywalled source not accessed"],
                  "human_confirmation_required": True,
                  "blocked_actions": ["real collection", "production DB write", "deploy",
                                      "scheduler/worker start", "real ACK/replay", "paid AI API",
                                      "real publishing", "access-control bypass"],
                  "owner_authorization_ref": "none",
                  "quality_checks": checks,
                  "quality_passed": all(checks.values())}

    # Step 12 progress
    progress = {"schema_version": 1, "run_id": "SIM-" + utcnow(), "last_run_at": utcnow(),
                "mode": fx["mode"], "cursor_before": fx["prior_progress"]["cursor"],
                "cursor_after": utcnow(),
                "processed_events": sorted(processed_prior | {e["event_id"] for e in events}),
                "watchlist": [{"event_id": c["event_id"], "reason": c["disposition"],
                               "SIMULATED": True}
                              for c in scored if c["disposition"] == "WATCHLIST"],
                "open_questions": inv["open_questions"],
                "failed_sources": blocked,
                "gaps": investigation["gaps"],
                "next_run_hint": "re-check consultation text and vendor responses",
                "SIMULATED": True}

    result = {
        "SIMULATED": True,
        "notice": fx["notice"],
        "run": {"mode": fx["mode"], "started_at": utcnow(), "finished_at": utcnow(),
                "since": fx["since"], "signals_seen": len(signals),
                "candidates_scored": len(scored), "events_correlated": len(events),
                "sources_checked": len(inv["sources"]), "fact_checks": len(fact_check),
                "drafts_produced": len(drafts), "publish_level": "DRAFT_ONLY",
                "auto_publish": False, "retries": 0,
                "blocked_actions": publishing["blocked_actions"],
                "progress_written": bool(args.out)},
        "candidates": scored,
        "events": events,
        "investigation": investigation,
        "fact_check": fact_check,
        "editorial": editorial,
        "drafts": drafts,
        "publishing": publishing,
        "progress": progress,
    }

    if args.self_test:
        errors = []
        required = ["run", "candidates", "events", "investigation", "fact_check",
                    "editorial", "drafts", "publishing", "progress"]
        for k in required:
            if k not in result:
                errors.append("missing output section: " + k)
        if not result["SIMULATED"]:
            errors.append("result must be marked SIMULATED")
        if result["publishing"]["auto_publish"] is not False:
            errors.append("auto_publish must be false")
        if not result["fact_check"] or any(not f["sources"] or not f["evidence_grade"]
                                           for f in result["fact_check"]):
            errors.append("fact_check entries need sources and evidence_grade")
        if drafts and len(drafts[0]["information_gain"]) < 4:
            errors.append("draft lacks information gain")
        if not result["progress"]["next_run_hint"]:
            errors.append("progress lacks next-run hint")
        if any(c["disposition"] == "DEEP_INVESTIGATE" and c["hard_gates"] for c in scored):
            errors.append("hard-gated candidate must not be deep-investigated")
        if errors:
            for e in errors:
                print("SELF-TEST FAIL: " + e)
            return 1
        print("SELF-TEST PASS: 9 output sections, SIMULATED, no auto-publish, "
              "graded facts, information gain, next-run hint, hard gates enforced")
        return 0

    payload = json.dumps(result, ensure_ascii=False, indent=2)
    if args.out:
        p = pathlib.Path(args.out).resolve()
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(payload + "\n", encoding="utf-8")
        print("dry-run result written to " + str(p))
        print("SIMULATED=true auto_publish=false drafts=" + str(len(drafts)) +
              " candidates=" + str(len(scored)) + " events=" + str(len(events)))
    else:
        print(payload)
    return 0


if __name__ == "__main__":
    sys.exit(main())
