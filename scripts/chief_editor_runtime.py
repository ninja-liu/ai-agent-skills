"""Chief Editor Skill runtime progress store (local, offline, append-only).

This is a supporting tool for scheduled runs of the Skill. It does NOT collect
data, call any API, write a database, or publish anything. It only maintains a
local progress file so each run can be incremental, idempotent and recoverable.

Usage:
  python scripts/chief_editor_runtime.py --init
  python scripts/chief_editor_runtime.py --read
  python scripts/chief_editor_runtime.py --begin-run --mode scheduled
  python scripts/chief_editor_runtime.py --end-run --run-id <id> \
      --new-urls <url> [--new-urls <url> ...] [--digest url=sha256 ...]
      [--watch <item> ...] [--gap <item> ...] [--failed <item> ...]
      [--ok] [--note <text>]
"""
from __future__ import annotations

import argparse
import datetime
import json
import pathlib
import sys

HOME = pathlib.Path.home()
RUNTIME_DIR = HOME / ".codebuddy" / "chief-editor-runtime"
PROGRESS = RUNTIME_DIR / "progress.json"
SCHEMA_VERSION = 1
MAX_RETRIES = 2


def utcnow() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def blank() -> dict:
    return {
        "schema_version": SCHEMA_VERSION,
        "created_at_utc": utcnow(),
        "last_run_at": None,
        # Cursor is NOT a single timestamp: a processed canonical URL set plus
        # the last content digest per URL (real increment evidence: one URL
        # produced 6 distinct digests while URL stayed the same).
        "cursor": {"processed_canonical_urls": {}, "last_run_at": None},
        "processed_events": [],
        "open_questions": [],
        "watchlist": [],
        "failed_sources": [],
        "run_history": [],
        "scheduler": {"enabled": False, "frequency": None, "mode": None},
        "boundaries": {
            "auto_publish": False,
            "publish_level": "DRAFT_ONLY",
            "no_new_collection": True,
            "no_paid_api": True,
            "no_access_control_bypass": True,
            "bounded_retries": MAX_RETRIES,
        },
    }


def load() -> dict:
    if not PROGRESS.is_file():
        raise SystemExit("progress file missing; run --init first")
    data = json.loads(PROGRESS.read_text(encoding="utf-8"))
    if data.get("schema_version") != SCHEMA_VERSION:
        raise SystemExit("unsupported progress schema_version")
    return data


def save(data: dict) -> None:
    RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
    PROGRESS.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                        encoding="utf-8", newline="\n")


def scheduled_cycle(a) -> int:
    """One deterministic, offline, incremental scheduler tick.

    Reads only already-archived real records on local disk. Never collects,
    never calls an API, never writes a DB, never publishes. Produces a short
    handoff brief for the Agent to run the editorial workflow in a session.
    """
    import hashlib
    archive = pathlib.Path(a.archive)
    if not PROGRESS.is_file():
        raise SystemExit("progress file missing; run --init first")
    data = load()
    if not data["scheduler"]["enabled"]:
        raise SystemExit("scheduler not enabled in runtime progress; refusing tick")
    if not archive.is_dir():
        raise SystemExit("archive directory unavailable")

    observed: dict[str, dict] = {}
    for f in sorted(archive.glob("*/records.jsonl")):
        for line in f.read_text(encoding="utf-8", errors="replace").splitlines():
            if not line.strip():
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            url = str(rec.get("originalUrl") or "")
            if not url.startswith("http"):
                continue
            body = str(rec.get("contentText") or "")
            observed[url] = {"digest": hashlib.sha256(body.encode()).hexdigest(),
                             "title": str(rec.get("title") or "")[:120],
                             "bundle": f.parent.name}

    seen = data["cursor"]["processed_canonical_urls"]
    new_urls, updated, reobs = [], [], []
    for url, info in sorted(observed.items()):
        if url not in seen:
            new_urls.append(url)
        elif seen[url].get("last_digest") not in (None, info["digest"]):
            updated.append(url)
        else:
            reobs.append(url)

    stamp = datetime.datetime.now(datetime.timezone.utc)
    rid = "SCHED-%s-%s" % (stamp.strftime("%Y%m%dT%H%M%SZ"), a.slot)
    if any(r.get("run_id") == rid for r in data["run_history"]):
        print(json.dumps({"run_id": rid, "status": "IDEMPOTENT_SKIP"}, ensure_ascii=False))
        return 0
    data["run_history"].append({
        "run_id": rid, "mode": "scheduled", "slot": a.slot,
        "started_at": stamp.isoformat(), "finished_at": stamp.isoformat(),
        "status": "OK", "cursor_before": len(seen),
        "signals_seen": len(observed), "new_urls": len(new_urls),
        "updated": len(updated), "re_observations": len(reobs),
        "note": "deterministic offline incremental scan; no collection or publishing",
    })
    for url in new_urls:
        seen[url] = {"last_digest": observed[url]["digest"], "last_seen": stamp.isoformat()}
    for url in updated:
        seen[url]["last_digest"] = observed[url]["digest"]
        seen[url]["last_seen"] = stamp.isoformat()
    data["last_run_at"] = stamp.isoformat()
    data["cursor"]["last_run_at"] = stamp.isoformat()
    save(data)

    brief = {
        "run_id": rid, "slot": a.slot, "generated_at_utc": stamp.isoformat(),
        "data_class": "REAL_ARCHIVED_LOCAL_SCAN", "network_access": False,
        "signals_seen": len(observed), "new_urls": len(new_urls),
        "updated_urls": len(updated), "re_observations": len(reobs),
        "new_candidates": [{"url": u, "title": observed[u]["title"],
                            "bundle": observed[u]["bundle"]} for u in new_urls[:20]],
        "watchlist": data["watchlist"], "gaps": data["open_questions"],
        "boundaries": data["boundaries"],
        "handoff": "Run the Chief Editor Skill 12-step workflow in an Agent session; "
                   "this tick only maintains incremental state and does NOT produce content.",
    }
    bp = RUNTIME_DIR / ("brief-%s-%s.json" % (stamp.strftime("%Y%m%dT%H%M%SZ"), a.slot))
    bp.write_text(json.dumps(brief, ensure_ascii=False, indent=2) + "\n",
                  encoding="utf-8", newline="\n")
    print(json.dumps({"run_id": rid, "status": "OK", "signals_seen": len(observed),
                      "new_urls": len(new_urls), "updated": len(updated),
                      "re_observations": len(reobs), "brief": str(bp)}, ensure_ascii=False))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Chief Editor runtime progress store")
    ap.add_argument("--init", action="store_true")
    ap.add_argument("--read", action="store_true")
    ap.add_argument("--begin-run", action="store_true")
    ap.add_argument("--end-run", action="store_true")
    ap.add_argument("--run-id")
    ap.add_argument("--mode", default="scheduled")
    ap.add_argument("--new-urls", action="append", default=[])
    ap.add_argument("--digest", action="append", default=[],
                    help="url=sha256 pairs for the cursor")
    ap.add_argument("--watch", action="append", default=[])
    ap.add_argument("--gap", action="append", default=[])
    ap.add_argument("--failed", action="append", default=[])
    ap.add_argument("--event", action="append", default=[])
    ap.add_argument("--ok", action="store_true", help="mark the run successful")
    ap.add_argument("--note", default="")
    ap.add_argument("--enable-scheduler", action="store_true")
    ap.add_argument("--frequency")
    ap.add_argument("--scheduled-cycle", action="store_true",
                    help="deterministic offline incremental cycle for OS scheduler")
    ap.add_argument("--slot", default="manual", help="morning|evening|manual")
    ap.add_argument("--archive", default="C:/workspace/global-pulse-ingestion/docs/"
                    "acceptance/evidence/2026-12-05-real-crawl/bundles")
    a = ap.parse_args()

    if a.scheduled_cycle:
        return scheduled_cycle(a)

    if a.init:
        if PROGRESS.is_file():
            print("progress already exists (idempotent): " + str(PROGRESS))
        else:
            save(blank())
            print("initialised: " + str(PROGRESS))
        return 0

    data = load()
    if a.enable_scheduler:
        data["scheduler"] = {"enabled": True, "frequency": a.frequency or "twice daily",
                             "mode": "manual|scheduled", "enabled_at_utc": utcnow()}
        save(data)
        print("scheduler marked enabled in runtime progress")
        return 0

    if a.read:
        print(json.dumps({
            "path": str(PROGRESS),
            "last_run_at": data["last_run_at"],
            "cursor_urls": len(data["cursor"]["processed_canonical_urls"]),
            "processed_events": len(data["processed_events"]),
            "watchlist": len(data["watchlist"]),
            "run_history": len(data["run_history"]),
            "scheduler": data["scheduler"],
            "boundaries": data["boundaries"],
        }, ensure_ascii=False, indent=2))
        return 0

    if a.begin_run:
        rid = a.run_id or ("CHIEF-EDITOR-" + datetime.datetime.now(
            datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ"))
        if any(r.get("run_id") == rid for r in data["run_history"]):
            raise SystemExit("duplicate run_id; refusing to create a second history entry")
        data["run_history"].append({
            "run_id": rid, "mode": a.mode, "started_at": utcnow(),
            "finished_at": None, "status": "RUNNING",
            "cursor_before": len(data["cursor"]["processed_canonical_urls"]),
            "new_urls": [], "note": a.note,
        })
        save(data)
        print(json.dumps({"run_id": rid, "status": "RUNNING",
                          "progress": str(PROGRESS)}, ensure_ascii=False))
        return 0

    if a.end_run:
        if not a.run_id:
            raise SystemExit("--end-run requires --run-id")
        entry = next((r for r in data["run_history"] if r.get("run_id") == a.run_id), None)
        if entry is None or entry.get("status") != "RUNNING":
            raise SystemExit("no RUNNING entry for this run_id")
        for pair in a.digest:
            if "=" not in pair:
                raise SystemExit("--digest expects url=sha256")
            url, sha = pair.split("=", 1)
            data["cursor"]["processed_canonical_urls"][url] = {"last_digest": sha,
                                                              "last_seen": utcnow()}
        entry["new_urls"] = sorted(set(a.new_urls))
        entry["finished_at"] = utcnow()
        entry["status"] = "OK" if a.ok else "PARTIAL"
        entry["note"] = a.note
        for url in entry["new_urls"]:
            if url not in data["cursor"]["processed_canonical_urls"]:
                data["cursor"]["processed_canonical_urls"][url] = {
                    "last_digest": None, "last_seen": utcnow()}
        # compute AFTER the new URLs have been added to the cursor
        entry["cursor_after"] = len(data["cursor"]["processed_canonical_urls"])
        for item in a.event:
            if item not in data["processed_events"]:
                data["processed_events"].append(item)
        for item in a.watch:
            if item not in data["watchlist"]:
                data["watchlist"].append(item)
        for item in a.gap:
            if item not in data["open_questions"]:
                data["open_questions"].append(item)
        for item in a.failed:
            matches = [f for f in data["failed_sources"] if f.get("url") == item]
            if matches:
                f = matches[0]
                f["retries"] = min(f.get("retries", 0) + 1, MAX_RETRIES)
                f["last_attempt_at"] = utcnow()
                f["retryable"] = f["retries"] < MAX_RETRIES
            else:
                data["failed_sources"].append({"url": item, "retries": 0,
                                               "last_attempt_at": utcnow(),
                                               "retryable": True})
        data["last_run_at"] = entry["finished_at"]
        data["cursor"]["last_run_at"] = entry["finished_at"]
        save(data)
        print(json.dumps({"run_id": a.run_id, "status": entry["status"],
                          "cursor_after": entry["cursor_after"]}, ensure_ascii=False))
        return 0

    ap.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
