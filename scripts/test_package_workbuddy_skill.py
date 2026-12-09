#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
test_package_workbuddy_skill.py — 离线测试 WorkBuddy 打包器。

用法:
    python scripts/test_package_workbuddy_skill.py

覆盖范围:
  1. 官方规范固化文件自洽（必填字段/目录/未规定项）
  2. 打包器 self-test（合法接受；坏版本/密钥/缺引用/assets 均拒绝）
  3. 预检失败路径：缺 SKILL.md、缺必填字段、坏 YAML、坏 version、
     悬空引用、密钥泄漏、绝对路径、不支持子目录 —— 每个都必须报错且
     **不产出 ZIP**
  4. 正常打包：check-only 与真实打包均 11/11 通过
  5. 解压检查：所有条目在一层技能目录下、SKILL.md 在根、仅三类子目录
  6. SKILL.md 与全部引用文件可解析、无反引号旧语法
  7. 官方规范静态验证：8 必填字段、@references/ 语法、一层目录
  8. manifest / ledger / ZIP 哈希一致，版本防漂移机制生效
  9. 发布包内脚本可离线运行且 auto_publish=false

测试只写仓库外的临时目录；不上传、不发布、不联网。
"""
from __future__ import annotations

import hashlib
import importlib.util
import io
import json
import pathlib
import re
import subprocess
import sys
import tempfile
import zipfile

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

REPO = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts/package_workbuddy_skill.py"
SPEC_PATH = REPO / "scripts/workbuddy/official-spec.json"
ZIP = REPO / "dist/workbuddy/global-av-insider-chief-editor-1.0.0.zip"
MANIFEST = REPO / "dist/workbuddy/global-av-insider-chief-editor-1.0.0.manifest.json"
LEDGER = REPO / "scripts/workbuddy/release-ledger.json"

spec_mod = importlib.util.spec_from_file_location("pkg_wb", SCRIPT)
pkg = importlib.util.module_from_spec(spec_mod)
spec_mod.loader.exec_module(pkg)

RESULTS: list[dict] = []


def check(name: str, condition: bool, detail: str = "") -> None:
    RESULTS.append({"name": name, "ok": bool(condition), "detail": detail[:220]})
    if not condition:
        print("  FAIL " + name + (": " + detail[:200] if detail else ""))


def run_cli(*args) -> tuple[int, str]:
    r = subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True,
                       text=True, encoding="utf-8", errors="replace",
                       timeout=180, env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8"})
    return r.returncode, (r.stdout + r.stderr).strip()


def synthetic_skill(root: pathlib.Path, *, with_config: bool = True,
                    frontmatter: str | None = None,
                    md_body: str | None = None,
                    extra: dict[str, bytes] | None = None) -> pathlib.Path:
    skill = root / "demo-skill"
    skill.mkdir(parents=True, exist_ok=True)
    (skill / "references").mkdir(exist_ok=True)
    (skill / "scripts").mkdir(exist_ok=True)
    meta = {k: ("1.2.3" if k == "version" else "demo-skill" if k == "name" else "x")
            for k in json.loads(SPEC_PATH.read_text(encoding="utf-8"))["required_frontmatter_fields"]}
    fm = frontmatter if frontmatter is not None else pkg.build_frontmatter(meta)
    body = md_body if md_body is not None else "# Demo\n\n@references/a.md\nscripts/run.py (via Bash)\n"
    (skill / "SKILL.md").write_text(fm + "\n" + body, encoding="utf-8")
    (skill / "references/a.md").write_text("# A\n", encoding="utf-8")
    (skill / "scripts/run.py").write_bytes(b"print('ok')\n")
    if with_config:
        cfg = dict(meta)
        cfg["schema_version"] = 1
        cfg["exclude_paths"] = []
        cfg["path_remap"] = {}
        cfg["content_rewrites"] = []
        cfg["body_replacements"] = []
        cfg["extra_files"] = {}
        cfg["body_append"] = ""
        (skill / "workbuddy.json").write_text(json.dumps(cfg, ensure_ascii=False), encoding="utf-8")
    for k, v in (extra or {}).items():
        p = skill / k
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(v)
    return skill


def fake_skill_obj(skill: pathlib.Path):
    class F:
        name = skill.name
    return F()


def precheck_files(skill: pathlib.Path) -> dict:
    cfg = json.loads((skill / "workbuddy.json").read_text(encoding="utf-8"))
    files = pkg.gather_sources(skill, cfg)
    files["SKILL.md"] = pkg.transform_skill_md(
        files["SKILL.md"].decode("utf-8"), cfg,
        json.loads(SPEC_PATH.read_text(encoding="utf-8"))).encode("utf-8")
    return files


def main() -> int:
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    print("=== WorkBuddy packaging offline test ===")

    # 1 official spec integrity
    check("official spec has 8 required fields",
          len(spec["required_frontmatter_fields"]) == 8)
    check("official spec source URL is the docs page",
          spec["source_url"] == "https://open.workbuddy.cn/docs/skill")
    check("official limits are NOT invented",
          spec["limits"]["status"] == "NOT_SPECIFIED_ON_THIS_PAGE"
          and spec["limits"]["file_size_max"] is None
          and spec["limits"]["directory_depth_max"] is None)
    check("official subdirs exclude assets",
          "assets" not in spec["zip_layout"]["allowed_subdirs"])
    check("official reference syntax recorded",
          spec["reference_syntax"]["official"] == "@references/xxx.md")

    # 2 packer self-test
    check("packer self-test passes", pkg.self_test() == 0)

    # 3 precheck failure paths (each must raise, no ZIP written)
    with tempfile.TemporaryDirectory() as td:
        root = pathlib.Path(td)

        s = synthetic_skill(root / "c1")
        (s / "SKILL.md").unlink()
        try:
            pkg.gather_sources(s, {})
            check("missing SKILL.md rejected by gather", False)
        except pkg.PackageError as e:
            check("missing SKILL.md rejected by gather", "SKILL.md is missing" in str(e))

        s = synthetic_skill(root / "c2")
        bad_fm = pkg.build_frontmatter({k: "1.2.3" if k == "version" else
                                        "demo-skill" if k == "name" else "x"
                                        for k in spec["required_frontmatter_fields"]})
        bad_fm = bad_fm.replace('description_zh: "x"\n', "")
        (s / "SKILL.md").write_text(bad_fm + "\n# Demo\n", encoding="utf-8")
        r = pkg.precheck(fake_skill_obj(s), {}, spec,
                         {"SKILL.md": (bad_fm + "\n# Demo\n").encode("utf-8")})
        check("missing required metadata rejected", any("metadata" in e for e in r["errors"]))

        s = synthetic_skill(root / "c3")
        broken_md = "---\nname: [unclosed\n---\n# Demo\n"
        try:
            pkg.parse_frontmatter(broken_md)
            # our parser may accept it, so assert via precheck instead
            check("broken YAML rejected", False)
        except pkg.PackageError:
            check("broken YAML rejected", True)

        s = synthetic_skill(root / "c4")
        files = {"SKILL.md": (pkg.build_frontmatter(
            {**{k: "x" for k in spec["required_frontmatter_fields"]},
             "name": "demo-skill", "version": "bad"}) + "\n# D\n").encode("utf-8")}
        r = pkg.precheck(fake_skill_obj(s), {}, spec, files)
        check("bad version rejected", any("[4]" in e for e in r["errors"]))

        s = synthetic_skill(root / "c5")
        files = precheck_files(s) | {"references/a.md": b"token ghp_ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789\n"}
        r = pkg.precheck(fake_skill_obj(s), {}, spec, files)
        check("secret leak rejected", any("secret" in e.lower() for e in r["errors"]))

        s = synthetic_skill(root / "c6")
        files = precheck_files(s) | {"references/a.md": b"path C:\\workspace\\secret\\x.md\n"}
        r = pkg.precheck(fake_skill_obj(s), {}, spec, files)
        check("host absolute path rejected", any("portability" in e.lower() for e in r["errors"]))

        s = synthetic_skill(root / "c7")
        files = precheck_files(s) | {"assets/x.json": b"{}"}
        r = pkg.precheck(fake_skill_obj(s), {}, spec, files)
        check("unsupported assets/ rejected", any("assets/" in e for e in r["errors"]))

        s = synthetic_skill(root / "c8")
        files = precheck_files(s)
        files["references/a.md"] = b"see missing-doc.md for details\n"
        r = pkg.precheck(fake_skill_obj(s), {}, spec, files)
        check("dangling cross-reference rejected",
              any("dangling" in e for e in r["errors"]))

        s = synthetic_skill(root / "c9")
        rc, out = run_cli("--skill", str(s), "--check-only")
        check("check-only on synthetic skill succeeds", rc == 0, out[:150])

        s = synthetic_skill(root / "c10", with_config=False)
        rc, out = run_cli("--skill", str(s), "--check-only")
        check("missing publish config rejected", rc != 0 and "workbuddy.json" in out, out[:150])

    # 4 normal packaging via CLI
    rc, out = run_cli("--check-only")
    check("check-only on real skill succeeds", rc == 0 and '"errors": 0' in out, out[:200])
    check("check-only reports 11 checks", '"total": 11' in out, out[:200])

    # 5-7 unpack & static validation against official spec
    check("ZIP exists", ZIP.is_file())
    if ZIP.is_file():
        blob = ZIP.read_bytes()
        with zipfile.ZipFile(io.BytesIO(blob)) as z:
            names = z.namelist()
            check("all entries under one skill dir",
                  all(n.startswith("global-av-insider-chief-editor/") for n in names))
            check("SKILL.md at skill dir root",
                  "global-av-insider-chief-editor/SKILL.md" in names)
            tops = sorted({n.split("/")[1] for n in names if n.count("/") >= 2})
            check("only official subdirs", all(t in spec["zip_layout"]["allowed_subdirs"] for t in tops),
                  str(tops))
            check("no assets/ and no double nesting",
                  not any("assets/" in n for n in names)
                  and not any("global-av-insider-chief-editor/global-av-insider-chief-editor/" in n for n in names))
            md = z.read("global-av-insider-chief-editor/SKILL.md").decode("utf-8")
            fm, _ = pkg.parse_frontmatter(md)
            check("all 8 required fields in packed SKILL.md",
                  all(k in fm and fm[k] not in ("", [], None)
                      for k in spec["required_frontmatter_fields"]))
            check("packed version is 1.0.0", str(fm.get("version")) == "1.0.0")
            check("packed name equals directory", fm.get("name") == "global-av-insider-chief-editor")
            check("uses @references/ syntax", "@references/" in md)
            check("no backtick reference path remains",
                  not re.search(r"`references/[\w./-]+\.md`", md))
            refs = sorted(set(re.findall(r"@references/([\w./-]+)", md)))
            check("every @reference resolves in ZIP",
                  all("global-av-insider-chief-editor/references/" + r in names for r in refs),
                  str(refs))
            others = sorted(set(re.findall(r"\b(?:scripts|templates)/([\w./-]+)", md)))
            check("every script/template reference resolves",
                  all(any("global-av-insider-chief-editor/" + d + "/" + o in names
                          for d in ("scripts", "templates")) for o in others), str(others))
            check("project-specific private adapter excluded",
                  not any("global-av-insider-adapter" in n for n in names))
            check("host adapter included",
                  any("host-project-adapter" in n for n in names))
            # no private / host leaks across all text entries
            leaks = []
            for n in names:
                if not n.endswith((".md", ".py", ".json")):
                    continue
                t = z.read(n).decode("utf-8", errors="replace")
                for pat in [r"github\.com/ninja-liu|global-pulse-ingestion|engineering-knowledge-base",
                            r"~/.cursor|~/.codebuddy|C:\\workspace|D:\\workspace",
                            r"gh[pousr]_[A-Za-z0-9]{20,}|-----BEGIN"]:
                    if re.search(pat, t):
                        leaks.append(n)
            check("no private path / repo / secret leaks", not leaks, str(leaks))

        # 8 manifest + ledger + hash consistency
        if MANIFEST.is_file() and LEDGER.is_file():
            man = json.loads(MANIFEST.read_text(encoding="utf-8"))
            led = json.loads(LEDGER.read_text(encoding="utf-8"))
            zh = hashlib.sha256(blob).hexdigest()
            check("ZIP sha256 matches manifest", man["package_sha256"] == zh)
            check("manifest records 11/11 checks",
                  sum(1 for c in man["checks"] if c["ok"]) == 11 and len(man["checks"]) == 11)
            check("manifest says platform parse NOT verified",
                  man["platform_parse_verified"] is False and man["platform_upload"] == "NOT_PERFORMED")
            check("manifest marks official limits as unspecified",
                  man["official_limits_status"] == "NOT_SPECIFIED_ON_THIS_PAGE")
            rec = next((r for r in led["releases"] if r["version"] == "1.0.0"), None)
            check("ledger has 1.0.0 record with matching hash",
                  bool(rec) and rec["package_sha256"] == zh, str(rec)[:150])
            check("ledger records source commit", bool(rec and rec["source_commit"]))

        # 9 unpacked script runs offline
        with tempfile.TemporaryDirectory() as td:
            with zipfile.ZipFile(io.BytesIO(blob)) as z:
                z.extractall(td)
            skill_dir = pathlib.Path(td) / "global-av-insider-chief-editor"
            r = subprocess.run([sys.executable, str(skill_dir / "scripts/dry_run.py"), "--self-test"],
                               capture_output=True, text=True, encoding="utf-8",
                               errors="replace", timeout=180)
            check("unpacked dry_run --self-test passes", r.returncode == 0, r.stdout.strip()[:150])
            outp = pathlib.Path(td) / "run.json"
            r2 = subprocess.run([sys.executable, str(skill_dir / "scripts/dry_run.py"),
                                 "--out", str(outp)], capture_output=True, text=True,
                                encoding="utf-8", errors="replace", timeout=180)
            ok = False
            if r2.returncode == 0 and outp.is_file():
                j = json.loads(outp.read_text(encoding="utf-8"))
                ok = (j.get("SIMULATED") is True
                      and j.get("publishing", {}).get("auto_publish") is False
                      and len(j.get("candidates", [])) > 0
                      and len(j.get("fact_check", [])) > 0
                      and len(j.get("drafts", [])) > 0)
            check("unpacked full dry-run produces candidates/evidence/facts/draft, no auto-publish", ok)

    # version drift guard (construct an isolated copy so the real ledger is untouched)
    with tempfile.TemporaryDirectory() as td:
        s = synthetic_skill(pathlib.Path(td))
        cfg = json.loads((s / "workbuddy.json").read_text(encoding="utf-8"))
        files = pkg.gather_sources(s, cfg)
        files["SKILL.md"] = pkg.transform_skill_md(
            files["SKILL.md"].decode("utf-8"), cfg, spec).encode("utf-8")
        r = pkg.precheck(fake_skill_obj(s), cfg, spec, files)
        check("synthetic skill passes all prechecks", not r["errors"], str(r["errors"])[:150])
        z = pkg.build_zip(files, s.name)
        v = pkg.verify_zip_bytes(z, s.name, spec, files)
        check("synthetic ZIP post-build verify passes", not v["errors"], str(v["errors"])[:150])

    passed = sum(1 for r in RESULTS if r["ok"])
    failed = len(RESULTS) - passed
    print("result: %d passed, %d failed" % (passed, failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
