#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
package_workbuddy_skill.py — 通用 WorkBuddy Skill 发布打包器。

官方规范来源: https://open.workbuddy.cn/docs/skill
核实结果固化在 scripts/workbuddy/official-spec.json（2026-12-09 两次读取一致）。

用法:
    python scripts/package_workbuddy_skill.py --skill skills/<name> [--check-only]
    python scripts/package_workbuddy_skill.py --skill skills/<name> --verify-only <zip>
    python scripts/package_workbuddy_skill.py --self-test

设计:
  - 源码 SKILL.md 保持仓库规范（仅 name + description），不做任何改动。
  - 每个要发布的 Skill 提供 skills/<name>/workbuddy.json，声明 8 个必填
    元数据、版本、排除规则、路径重映射与正文改写。打包器通用执行这些规则。
  - 预检对象始终是 **转换后的发布内容**（不是源码），避免"源码合规但发布包不合规"。
  - 先在临时目录构建并校验，全部通过才写入 dist/workbuddy/；失败不产出残包。
  - 版本对应关系写入可提交的 scripts/workbuddy/release-ledger.json；
    同版本但源码 hash 变化会拒绝打包（要求 bump version），防止手工改包漂移。

零第三方依赖：PyYAML 若存在则做额外严格校验，不存在也能完整运行。
只读仓库源码；只写 dist/workbuddy/ 与 ledger；不上传、不发布、不联网。
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import io
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

REPO = pathlib.Path(__file__).resolve().parents[1]
SPEC_PATH = REPO / "scripts/workbuddy/official-spec.json"
LEDGER_PATH = REPO / "scripts/workbuddy/release-ledger.json"
DIST_DIR = REPO / "dist/workbuddy"
CONFIG_NAME = "workbuddy.json"

# 本地保守护栏（官方该页未规定数值上限，严禁冒充官方要求）
LOCAL_MAX_FILE_BYTES = 2 * 1024 * 1024
LOCAL_MAX_ZIP_BYTES = 8 * 1024 * 1024
LOCAL_MAX_PATH_DEPTH = 3  # {skill-name}/references/file.md

SKIP_NAMES = {"__pycache__", ".DS_Store", "Thumbs.db", ".git", ".idea", ".vscode"}
SKIP_SUFFIXES = {".pyc", ".pyo", ".log", ".env", ".env.local"}

# 7) 敏感/本机内容扫描（针对发布内容）
SECRET_PATTERNS = [
    (r"gh[pousr]_[A-Za-z0-9]{20,}", "GitHub token"),
    (r"github_pat_[A-Za-z0-9_]{20,}", "GitHub PAT"),
    (r"\bsk-[A-Za-z0-9]{20,}\b", "API key (sk-)"),
    (r"\bAKIA[0-9A-Z]{16}\b", "AWS access key"),
    (r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----", "private key"),
    (r"(?i)\b(?:api[_-]?key|access[_-]?token|secret|password|passwd)\s*[:=]\s*['\"][^'\"\s]{8,}['\"]",
     "hard-coded credential"),
    (r"(?i)\bcookie\s*[:=]\s*['\"][^'\"\s]{8,}['\"]", "hard-coded cookie"),
    (r"(?i)\bbearer\s+[A-Za-z0-9._-]{20,}", "bearer token"),
]

# 7+8) 本机绝对路径 / 不可移植依赖
PORTABILITY_PATTERNS = [
    (r"(?<![A-Za-z0-9])[A-Za-z]:[\\/](?![/])[^\s`'\"|]*", "Windows absolute path"),
    (r"(?<![\w])/(?:Users|home|var|opt|mnt|workspace)/[^\s`'\"|]*", "POSIX absolute path"),
    (r"[A-Za-z0-9_.-]+\.local\b|\b127\.0\.0\.1\b|\bhttps?://localhost\b", "localhost/private host"),
    (r"(?i)\b(?:load_dotenv|dotenv_values|os\.environ\[|getenv\()", "local env-file/secret runtime"),
    (r"(?i)\bgh\s+api\b|\bgit\s+-C\s+[A-Za-z]:", "local CLI/private repo dependency"),
    (r"(?i)subprocess\.(?:run|Popen|call|check_output)\s*\(\s*\[?\s*['\"](?:git|ssh|gh|docker|mysql)['\"]",
     "local process dependency"),
    (r"(?i)from\s+(?:requests|bs4|yaml|pandas|selenium|playwright)\s+import|import\s+(?:requests|bs4|pandas|selenium|playwright)\b",
     "third-party runtime import"),
    (r"(?i)pip\s+install|npm\s+install|apt-get\s+install", "install-time dependency"),
]

# 8) 私有/内部系统引用（不得假装平台能访问）
PRIVATE_REF_PATTERNS = [
    (r"github\.com/social-media-projects-extended/", "private project repo"),
    (r"global-pulse-preview|global-pulse-ingestion", "internal project path/name"),
    (r"(?i)OWNER-DECISIONS\.md|AGENTS\.md|HANDOFF-CURRENT\.md", "internal governance file"),
    (r"(?i)engineering-knowledge-base", "private knowledge base"),
    (r"~/.codebuddy|~/.cursor|\.cursor/skills|\.codebuddy/skills", "host agent install path"),
]


class PackageError(Exception):
    """预检或校验失败；绝不静默生成不完整发布包。"""


def utcnow() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git_head(repo: pathlib.Path) -> str:
    try:
        r = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"],
                           capture_output=True, text=True, timeout=20, check=False)
        return r.stdout.strip() or "UNKNOWN"
    except Exception:
        return "UNKNOWN"


def load_spec() -> dict:
    if not SPEC_PATH.is_file():
        raise PackageError("official-spec.json missing: " + str(SPEC_PATH))
    return json.loads(SPEC_PATH.read_text(encoding="utf-8"))


# ---------------------------------------------------------------- frontmatter

def parse_frontmatter(text: str) -> tuple[dict, str]:
    """Parse YAML frontmatter with stdlib only; optionally cross-check with PyYAML."""
    if not text.startswith("---"):
        raise PackageError("SKILL.md must start with --- YAML frontmatter")
    lines = text.splitlines()
    end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
    if end is None:
        raise PackageError("YAML frontmatter closing --- not found")
    raw = "\n".join(lines[1:end])
    data: dict = {}
    current_list_key: str | None = None
    for ln in raw.splitlines():
        if not ln.strip() or ln.lstrip().startswith("#"):
            continue
        m = re.match(r"^([A-Za-z_][A-Za-z0-9_-]*):\s*(.*)$", ln)
        if m:
            key, val = m.group(1), m.group(2).strip()
            current_list_key = None
            if val == "":
                data[key] = []
                current_list_key = key
            elif val.startswith("[") and val.endswith("]"):
                try:
                    data[key] = json.loads(val)
                except Exception:
                    data[key] = [v.strip().strip("'\"") for v in val[1:-1].split(",") if v.strip()]
            elif (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
                try:
                    data[key] = json.loads(val) if val.startswith('"') else val[1:-1]
                except Exception:
                    data[key] = val[1:-1]
            else:
                data[key] = val.split(" #", 1)[0].strip()
            continue
        li = re.match(r"^\s*-\s+(.*)$", ln)
        if li and current_list_key:
            v = li.group(1).strip()
            if v.startswith('"') and v.endswith('"'):
                try:
                    v = json.loads(v)
                except Exception:
                    v = v[1:-1]
            data[current_list_key].append(v)
            continue
        raise PackageError("unsupported YAML frontmatter line: " + ln[:100])
    try:
        import yaml  # optional strict cross-check
    except ImportError:
        yaml = None
    if yaml is not None:
        try:
            strict = yaml.safe_load(raw)
        except Exception as e:
            raise PackageError("YAML frontmatter is not parseable: %s: %s" %
                               (type(e).__name__, str(e)[:160]))
        if not isinstance(strict, dict):
            raise PackageError("frontmatter does not parse to a mapping")
        for k in data:
            if k not in strict:
                raise PackageError("strict YAML parser disagrees on key: " + k)
    return data, "\n".join(lines[end + 1:])


def build_frontmatter(meta: dict) -> str:
    """Emit deterministic YAML using JSON-quoted scalars (YAML superset)."""
    fields = ["name", "display_name", "display_name_en", "description",
              "description_zh", "description_en", "version", "author"]
    opt = ["allowed-tools", "examples_zh", "examples_en"]
    out = ["---"]
    for k in fields + opt:
        if k not in meta or meta[k] is None:
            continue
        v = meta[k]
        if isinstance(v, list):
            out.append(k + ":")
            for item in v:
                out.append("- " + json.dumps(str(item), ensure_ascii=False))
        else:
            out.append(k + ": " + json.dumps(str(v), ensure_ascii=False))
    out.append("---")
    return "\n".join(out)


# ---------------------------------------------------------------- source gather

def gather_sources(skill: pathlib.Path, cfg: dict) -> dict[str, bytes]:
    """Return {release_path: content} after exclude/remap/rewrite/extra transforms."""
    exclude = set(cfg.get("exclude_paths", []))
    remap: dict[str, str] = cfg.get("path_remap", {})
    rewrites = cfg.get("content_rewrites", [])
    extras: dict[str, str] = cfg.get("extra_files", {})

    files: dict[str, bytes] = {}
    for p in sorted(skill.rglob("*")):
        if not p.is_file():
            continue
        rel = str(p.relative_to(skill)).replace("\\", "/")
        if rel == CONFIG_NAME or rel.startswith("workbuddy/"):
            continue
        if any(part in SKIP_NAMES for part in p.parts) or p.suffix.lower() in SKIP_SUFFIXES:
            continue
        if rel in exclude or any(rel.startswith(x.rstrip("/") + "/") for x in exclude):
            continue
        target = rel
        for src_prefix, dst_prefix in remap.items():
            if rel.startswith(src_prefix):
                target = dst_prefix + rel[len(src_prefix):]
                break
        data = p.read_bytes()
        for rw in rewrites:
            if rel in rw.get("files", []):
                old, new = rw["from"], rw["to"]
                s = data.decode("utf-8")
                if old not in s:
                    raise PackageError("content rewrite target not found in " + rel + ": " + old[:80])
                data = s.replace(old, new).encode("utf-8")
        files[target] = data

    for src_rel, dst_rel in extras.items():
        p = skill / src_rel
        if not p.is_file():
            raise PackageError("extra_file missing: " + src_rel)
        files[dst_rel] = p.read_bytes()

    if "SKILL.md" not in files:
        raise PackageError("SKILL.md is missing after transforms")
    return files


def transform_skill_md(source_md: str, cfg: dict, spec: dict) -> str:
    _, body = parse_frontmatter(source_md)
    for rep in cfg.get("body_replacements", []):
        old, new = rep["from"], rep["to"]
        if old not in body:
            raise PackageError("body replacement target not found: " + old[:100])
        body = body.replace(old, new)
    # 官方引用语法: @references/xxx.md
    body = re.sub(r"`references/([\w./-]+\.md)`", r"@references/\1", body)
    body = re.sub(r"`templates/([\w./-]+)`", r"templates/\1", body)
    body = re.sub(r"`scripts/([\w./-]+\.py)`", r"scripts/\1 (via Bash)", body)
    appendix = cfg.get("body_append", "")
    if appendix:
        body = body.rstrip() + "\n\n" + appendix.strip() + "\n"
    return build_frontmatter(cfg) + "\n" + body.lstrip("\n")


# ---------------------------------------------------------------- checks

def scan_text(path: str, data: bytes, patterns, label: str) -> list[str]:
    try:
        s = data.decode("utf-8")
    except UnicodeDecodeError:
        return ["%s: %s: non-UTF8 text cannot be scanned" % (label, path)]
    issues = []
    for pat, desc in patterns:
        for m in re.finditer(pat, s):
            line = s[:m.start()].count("\n") + 1
            issues.append("%s: %s:%d %s -> %s" %
                          (label, path, line, desc, m.group(0)[:90]))
    return issues


def referenced_paths(md: str) -> tuple[list[str], list[str]]:
    """Return (reference targets, script/template targets) mentioned by SKILL.md."""
    refs = set(re.findall(r"@references/([\w./-]+)", md))
    refs |= set(re.findall(r"`references/([\w./-]+\.md)`", md))
    plain_refs = re.findall(r"(?<!@)\breferences/([\w./-]+\.md)", md)
    refs |= set(plain_refs)
    others = set(re.findall(r"\b(?:scripts|templates)/([\w./-]+)", md))
    return sorted(refs), sorted(others)


def precheck(skill: pathlib.Path, cfg: dict, spec: dict,
             files: dict[str, bytes]) -> dict:
    """10 checks against the TRANSFORMED release content. Raises on any failure."""
    checks: list[dict] = []
    errors: list[str] = []
    warnings: list[str] = []

    def record(no: int, name: str, ok: bool, detail: str, fatal: bool = True):
        checks.append({"no": no, "name": name, "ok": ok, "detail": detail})
        if not ok and fatal:
            errors.append("[%d] %s: %s" % (no, name, detail))

    # 1 SKILL.md exists
    record(1, "SKILL.md exists", "SKILL.md" in files,
           "SKILL.md present in release content" if "SKILL.md" in files else "missing")

    md = files["SKILL.md"].decode("utf-8") if "SKILL.md" in files else ""
    # 2 frontmatter parseable
    try:
        fm, _ = parse_frontmatter(md)
        record(2, "YAML frontmatter parseable", True, "parsed %d keys" % len(fm))
    except PackageError as e:
        fm = {}
        record(2, "YAML frontmatter parseable", False, str(e))
        md = ""

    # 3 required WorkBuddy metadata
    required = spec["required_frontmatter_fields"]
    missing = [k for k in required if k not in fm or fm[k] in ("", [], None)]
    record(3, "required WorkBuddy metadata", not missing,
           "all %d required fields present" % len(required) if not missing
           else "missing: " + ", ".join(missing))
    unknown = sorted(set(fm) - set(required) - set(spec["optional_frontmatter_fields"]))
    if unknown:
        warnings.append("non-official frontmatter keys (not claimed supported): " + ", ".join(unknown))

    # 4 name / version legality
    name = str(fm.get("name", ""))
    version = str(fm.get("version", ""))
    name_ok = bool(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name)) and name == skill.name
    ver_ok = bool(re.fullmatch(r"\d+\.\d+\.\d+", version))
    record(4, "name/version legal", name_ok and ver_ok,
           "name=%s version=%s" % (name or "-", version or "-"))
    if not name_ok:
        errors.append("[4] name must be lowercase-hyphenated and equal directory name")
    if not ver_ok:
        errors.append("[4] version must be X.Y.Z")

    # 5/6 referenced files exist
    refs, others = referenced_paths(md)
    missing_refs = [r for r in refs if "references/" + r not in files]
    missing_others = [o for o in others
                      if not any(k == "scripts/" + o or k == "templates/" + o for k in files)]
    record(5, "references exist", not missing_refs,
           "%d referenced, %d present" % (len(refs), len(refs) - len(missing_refs))
           + (" missing: " + ", ".join(missing_refs) if missing_refs else ""))
    record(6, "scripts/templates exist", not missing_others,
           "%d referenced, %d present" % (len(others), len(others) - len(missing_others))
           + (" missing: " + ", ".join(missing_others) if missing_others else ""))

    # 6b) no dangling .md document references anywhere in the release content
    # (references/*.md often cross-link each other; an excluded adapter must not
    # leave a broken pointer inside a published reference file)
    dangling: list[str] = []
    for rel, data in sorted(files.items()):
        if pathlib.Path(rel).suffix.lower() not in {".md", ".json", ".py"}:
            continue
        try:
            s = data.decode("utf-8")
        except UnicodeDecodeError:
            continue
        # @references/ links are validated by check 5; strip them so only
        # plain-text document names are checked here (hyphenated names must
        # stay intact, e.g. fact-checking.md, not "checking.md").
        s = re.sub(r"@references/[\w./-]+", "", s)
        for m in re.finditer(r"(?<![\w-])([\w][\w-]*\.md)", s):
            doc = m.group(1)
            if doc == "SKILL.md":
                continue
            if ("references/" + doc) not in files:
                dangling.append("%s -> %s" % (rel, doc))
    record(11, "no dangling document references", not dangling,
           "all cross-linked .md files present" if not dangling
           else "%d dangling: %s" % (len(dangling), ", ".join(sorted(set(dangling))[:8])))

    # 7 secrets / absolute paths / non-portable / private refs
    sensitive: list[str] = []
    for rel, data in sorted(files.items()):
        if pathlib.Path(rel).suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".zip"}:
            continue
        sensitive += scan_text(rel, data, SECRET_PATTERNS, "secret")
        sensitive += scan_text(rel, data, PORTABILITY_PATTERNS, "portability")
        sensitive += scan_text(rel, data, PRIVATE_REF_PATTERNS, "private-ref")
    record(7, "no secrets / host paths / non-portable deps / private refs",
           not sensitive, "clean" if not sensitive else "%d finding(s)" % len(sensitive))
    errors += sensitive[:12]

    # 8 explicit platform dependency guard (derived from 7 findings + layout)
    bad_top = sorted({k.split("/")[0] for k in files if "/" in k}
                     - {"references", "scripts", "templates"})
    layout_ok = not bad_top
    record(8, "only official subdirs / no unsupported top-level dirs", layout_ok,
           "subdirs: " + (", ".join(sorted({k.split("/")[0] for k in files if "/" in k})) or "none")
           + (" unsupported: " + ", ".join(bad_top) if bad_top else ""))
    if "assets" in bad_top:
        errors.append("[8] assets/ is not an official WorkBuddy subdir; remap to templates/")

    # 9 completeness (all non-empty expected files, SKILL.md at root)
    empty = [k for k, v in files.items() if len(v) == 0]
    complete = not empty and md.startswith("---") and len(files) >= 1
    record(9, "ZIP content complete", complete,
           "%d files, %d bytes" % (len(files), sum(len(v) for v in files.values()))
           + (" empty: " + ", ".join(empty) if empty else ""))

    # 10 ZIP path layout (validated pre-build on the planned entries)
    planned = [name + "/" + k for k in files]
    bad_paths = [p for p in planned
                 if p.startswith("/") or ".." in p.split("/") or "\\" in p
                 or (p.count("/") + 1) > LOCAL_MAX_PATH_DEPTH]
    record(10, "ZIP internal path layout", not bad_paths,
           "all %d entries under %s/ with depth<=%d" % (len(planned), name, LOCAL_MAX_PATH_DEPTH)
           if not bad_paths else "bad: " + ", ".join(bad_paths[:5]))

    # local guards (NOT official limits)
    oversized = [k for k, v in files.items() if len(v) > LOCAL_MAX_FILE_BYTES]
    if oversized:
        errors.append("[local guard] file exceeds %d bytes: %s" %
                      (LOCAL_MAX_FILE_BYTES, ", ".join(oversized)))
    if sum(len(v) for v in files.values()) > LOCAL_MAX_ZIP_BYTES:
        errors.append("[local guard] total content exceeds %d bytes" % LOCAL_MAX_ZIP_BYTES)

    return {"checks": checks, "errors": errors, "warnings": warnings,
            "name": name, "version": version, "frontmatter": fm,
            "references": refs, "other_references": others,
            "file_count": len(files)}


def build_zip(files: dict[str, bytes], name: str) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for rel, data in sorted(files.items()):
            zi = zipfile.ZipInfo(name + "/" + rel, date_time=(2026, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            z.writestr(zi, data)
    return buf.getvalue()


def verify_zip_bytes(blob: bytes, name: str, spec: dict,
                     expected: dict[str, bytes]) -> dict:
    """Post-build verification: unpack, compare, validate layout & SKILL.md."""
    errors: list[str] = []
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        names = z.namelist()
        bad = [n for n in names
               if not n.startswith(name + "/") or "\\" in n or ".." in n.split("/")
               or n.startswith("/") or n.endswith("/")]
        if bad:
            errors.append("bad zip entries: " + ", ".join(bad[:6]))
        if name + "/SKILL.md" not in names:
            errors.append("SKILL.md not at " + name + "/SKILL.md")
        tops = sorted({n[len(name) + 1:].split("/")[0] for n in names
                       if "/" in n[len(name) + 1:]})
        unsupported = [t for t in tops if t not in spec["zip_layout"]["allowed_subdirs"]]
        if unsupported:
            errors.append("unsupported subdirs: " + ", ".join(unsupported))
        for rel, data in expected.items():
            entry = name + "/" + rel
            if entry not in z.namelist():
                errors.append("missing in zip: " + entry)
            elif sha256(z.read(entry)) != sha256(data):
                errors.append("content mismatch: " + entry)
        if len(names) != len(expected):
            errors.append("entry count mismatch: %d vs %d" % (len(names), len(expected)))
        md = z.read(name + "/SKILL.md").decode("utf-8") if name + "/SKILL.md" in names else ""
        fm, _ = parse_frontmatter(md) if md.startswith("---") else ({}, "")
        for k in spec["required_frontmatter_fields"]:
            if k not in fm or fm[k] in ("", [], None):
                errors.append("zip SKILL.md missing required field: " + k)
        if "@references/" not in md:
            errors.append("zip SKILL.md has no @references/ syntax")
    return {"errors": errors, "entries": names,
            "uncompressed_bytes": sum(len(v) for v in expected.values()),
            "compressed_bytes": len(blob)}


# ---------------------------------------------------------------- ledger

def update_ledger(name: str, version: str, source_hash: str,
                  zip_name: str, zip_hash: str, file_count: int,
                  force: bool = False) -> dict:
    ledger = {"schema_version": 1, "releases": []}
    if LEDGER_PATH.is_file():
        ledger = json.loads(LEDGER_PATH.read_text(encoding="utf-8", errors="replace"))
    releases = ledger.setdefault("releases", [])
    key = (name, version)
    existing = next((r for r in releases
                     if (r.get("skill"), r.get("version")) == key), None)
    if existing and existing.get("source_sha256") != source_hash and not force:
        raise PackageError(
            "version %s already released from different source (%s). "
            "Bump version in workbuddy.json instead of rebuilding in place." %
            (version, existing.get("source_sha256", "")[:12]))
    record = {"skill": name, "version": version,
              "package": zip_name, "package_sha256": zip_hash,
              "source_sha256": source_hash, "source_commit": git_head(REPO),
              "built_at_utc": utcnow(), "file_count": file_count,
              "official_spec": "https://open.workbuddy.cn/docs/skill",
              "platform_upload": "NOT_PERFORMED"}
    if existing:
        existing.update(record)
    else:
        releases.append(record)
    ledger["last_updated_utc"] = utcnow()
    LEDGER_PATH.parent.mkdir(parents=True, exist_ok=True)
    LEDGER_PATH.write_text(json.dumps(ledger, ensure_ascii=False, indent=2) + "\n",
                           encoding="utf-8")
    return record


# ---------------------------------------------------------------- main flow

def package(skill_arg: str, check_only: bool = False, allow_rebuild: bool = False) -> dict:
    spec = load_spec()
    skill = (REPO / skill_arg).resolve() if not pathlib.Path(skill_arg).is_absolute() \
        else pathlib.Path(skill_arg).resolve()
    if not skill.is_dir():
        raise PackageError("skill directory not found: " + str(skill))
    if not (skill / "SKILL.md").is_file():
        raise PackageError("[1] SKILL.md missing in source: " + str(skill))
    cfg_path = skill / CONFIG_NAME
    if not cfg_path.is_file():
        raise PackageError("publish config missing: " + str(cfg_path) +
                           " (each published skill needs workbuddy.json)")
    cfg = json.loads(cfg_path.read_text(encoding="utf-8", errors="replace"))
    if cfg.get("name") != skill.name:
        raise PackageError("workbuddy.json name must equal skill directory name")

    files = gather_sources(skill, cfg)
    files["SKILL.md"] = transform_skill_md(
        files["SKILL.md"].decode("utf-8"), cfg, spec).encode("utf-8")

    result = precheck(skill, cfg, spec, files)
    if result["errors"]:
        raise PackageError("PRECHECK FAILED (%d):\n  %s" %
                           (len(result["errors"]), "\n  ".join(result["errors"][:20])))

    name = result["name"]
    version = result["version"]
    zip_name = "%s-%s.zip" % (name, version)
    blob = build_zip(files, name)
    post = verify_zip_bytes(blob, name, spec, files)
    if post["errors"]:
        raise PackageError("POST-BUILD VERIFY FAILED:\n  " + "\n  ".join(post["errors"]))

    source_hash = sha256(b"".join(
        (k + "\0" + sha256(v)).encode("utf-8") for k, v in sorted(files.items())))
    manifest = {
        "schema_version": 1, "skill": name, "version": version,
        "package": zip_name, "package_sha256": sha256(blob),
        "source_sha256": source_hash, "source_commit": git_head(REPO),
        "built_at_utc": utcnow(), "file_count": len(files),
        "official_spec": spec["source_url"],
        "official_spec_verified_at": spec["verified_at_utc"],
        "official_limits_status": spec["limits"]["status"],
        "local_guards_note": "file/ZIP/depth caps are LOCAL conservative guards, not official limits",
        "frontmatter": result["frontmatter"],
        "files": [{"path": k, "sha256": sha256(v), "bytes": len(v)}
                  for k, v in sorted(files.items())],
        "checks": result["checks"], "warnings": result["warnings"],
        "platform_upload": "NOT_PERFORMED", "platform_parse_verified": False,
    }
    out = {"skill": str(skill), "precheck": result, "post_verify": post,
           "zip_name": zip_name, "manifest": manifest, "check_only": check_only}
    if check_only:
        return out

    DIST_DIR.mkdir(parents=True, exist_ok=True)
    zip_path = DIST_DIR / zip_name
    zip_path.write_bytes(blob)
    (DIST_DIR / (zip_name[:-4] + ".manifest.json")).write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    # ledger enforces source<->package version binding
    try:
        rec = update_ledger(name, version, source_hash, zip_name,
                            sha256(blob), len(files), force=allow_rebuild)
        out["ledger_record"] = rec
    except PackageError:
        zip_path.unlink(missing_ok=True)
        (DIST_DIR / (zip_name[:-4] + ".manifest.json")).unlink(missing_ok=True)
        raise
    out["zip_path"] = str(zip_path)
    return out


def verify_only(zip_path: pathlib.Path, skill_arg: str) -> dict:
    spec = load_spec()
    skill = (REPO / skill_arg).resolve()
    cfg = json.loads((skill / CONFIG_NAME).read_text(encoding="utf-8", errors="replace"))
    files = gather_sources(skill, cfg)
    files["SKILL.md"] = transform_skill_md(
        files["SKILL.md"].decode("utf-8"), cfg, spec).encode("utf-8")
    blob = zip_path.read_bytes()
    post = verify_zip_bytes(blob, skill.name, spec, files)
    return {"zip": str(zip_path), "sha256": sha256(blob), "verify": post}


def self_test() -> int:
    """Offline self-test of the checker itself, using an in-memory synthetic skill."""
    spec = load_spec()
    errors = []
    good_meta = {k: ("1.0.0" if k == "version" else
                     "demo-skill" if k == "name" else "x") for k in spec["required_frontmatter_fields"]}
    md = build_frontmatter(good_meta) + "\n# Demo\n\n@references/a.md\nscripts/run.py (via Bash)\n"
    files = {"SKILL.md": md.encode("utf-8"),
             "references/a.md": b"# A\n", "scripts/run.py": b"print('ok')\n"}
    class FakeSkill:
        name = "demo-skill"
    r = precheck(FakeSkill(), {}, spec, files)
    if r["errors"]:
        errors.append("valid synthetic skill rejected: " + "; ".join(r["errors"][:3]))
    broken = dict(files)
    broken["SKILL.md"] = md.replace("version: \"1.0.0\"", "version: \"bad\"").encode("utf-8")
    r2 = precheck(FakeSkill(), {}, spec, broken)
    if not r2["errors"]:
        errors.append("invalid version was not rejected")
    leaky = dict(files)
    leaky["references/a.md"] = b"token ghp_ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789\n"
    r3 = precheck(FakeSkill(), {}, spec, leaky)
    if not r3["errors"]:
        errors.append("secret leak was not rejected")
    missing = {k: v for k, v in files.items() if k != "references/a.md"}
    r4 = precheck(FakeSkill(), {}, spec, missing)
    if not r4["errors"]:
        errors.append("missing reference was not rejected")
    bad = dict(files)
    bad["assets/x.json"] = b"{}"
    r5 = precheck(FakeSkill(), {}, spec, bad)
    if not r5["errors"]:
        errors.append("unsupported assets/ dir was not rejected")
    for e in errors:
        print("SELF-TEST FAIL: " + e)
    if errors:
        return 1
    print("SELF-TEST PASS: valid accepted; bad version / secret / missing ref / assets/ all rejected")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Package a repo skill for WorkBuddy")
    ap.add_argument("--skill", default="skills/global-av-insider-chief-editor",
                    help="skill directory (relative to repo root or absolute)")
    ap.add_argument("--check-only", action="store_true",
                    help="run all prechecks + in-memory build/verify, write nothing")
    ap.add_argument("--verify-only", default="",
                    help="verify an existing ZIP against current source, write nothing")
    ap.add_argument("--allow-rebuild", action="store_true",
                    help="allow rebuild when ledger version already bound to different source")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    try:
        if args.verify_only:
            r = verify_only(pathlib.Path(args.verify_only).resolve(), args.skill)
            print(json.dumps({"zip_sha256": r["sha256"],
                              "entries": len(r["verify"]["entries"]),
                              "errors": r["verify"]["errors"]}, ensure_ascii=False, indent=2))
            return 1 if r["verify"]["errors"] else 0
        r = package(args.skill, args.check_only, args.allow_rebuild)
        summary = {"skill": r["skill"], "check_only": r["check_only"],
                   "precheck": {"passed": len([c for c in r["precheck"]["checks"] if c["ok"]]),
                                "total": len(r["precheck"]["checks"]),
                                "errors": len(r["precheck"]["errors"]),
                                "warnings": r["precheck"]["warnings"]},
                   "post_verify_errors": r["post_verify"]["errors"],
                   "zip_name": r["zip_name"], "file_count": r["manifest"]["file_count"] if "manifest" in r else None}
        if "zip_path" in r:
            summary["zip_path"] = r["zip_path"]
            summary["zip_sha256"] = r["manifest"]["package_sha256"]
            summary["ledger"] = r.get("ledger_record", {}).get("version")
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0
    except PackageError as e:
        print("PACKAGE FAILED: " + str(e))
        return 1
    except Exception as e:
        print("PACKAGE FAILED (unexpected): %s: %s" % (type(e).__name__, e))
        return 1


if __name__ == "__main__":
    sys.exit(main())
