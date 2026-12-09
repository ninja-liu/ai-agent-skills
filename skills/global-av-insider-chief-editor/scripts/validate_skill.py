#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
validate_skill.py — 静态校验 global-av-insider-chief-editor Skill。

用法:
    python scripts/validate_skill.py [--skill-dir <path>] [--repo-root <path>]

校验项:
  - SKILL.md 存在，YAML frontmatter 只有 name / description 两个字段
  - name 为小写连字符；description 含触发场景说明
  - SKILL.md 正文 < 500 行
  - SKILL.md 中所有 references/ 与 scripts/、assets/ 引用路径真实存在
  - README.md 的「收录技能」表格已登记本 Skill
  - 无 TODO / 占位符残留
  - 所有 references/*.md 非空且带标题

只读工具；不联网、不写文件、不修改仓库。退出码 0=全部通过，1=存在失败项。
"""
from __future__ import annotations

import argparse
import pathlib
import re
import sys

SKILL_NAME = "global-av-insider-chief-editor"


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate a repository skill statically")
    ap.add_argument("--skill-dir", default=str(pathlib.Path(__file__).resolve().parent.parent))
    ap.add_argument("--repo-root", default=str(pathlib.Path(__file__).resolve().parents[3]))
    args = ap.parse_args()
    skill = pathlib.Path(args.skill_dir).resolve()
    repo = pathlib.Path(args.repo_root).resolve()

    ok: list[str] = []
    fail: list[str] = []
    skill_md = skill / "SKILL.md"

    if not skill_md.is_file():
        print("FAIL: SKILL.md missing at " + str(skill_md))
        return 1
    text = skill_md.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()

    # frontmatter
    if not text.startswith("---"):
        fail.append("SKILL.md must start with YAML frontmatter")
    else:
        end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
        if end is None:
            fail.append("frontmatter closing --- missing")
        else:
            fm = lines[1:end]
            keys = [re.match(r"^([A-Za-z_][A-Za-z0-9_-]*):", l).group(1)
                    for l in fm if re.match(r"^([A-Za-z_][A-Za-z0-9_-]*):", l)]
            if sorted(keys) != ["description", "name"]:
                fail.append("frontmatter must contain ONLY name and description, got " + str(keys))
            else:
                ok.append("frontmatter has exactly name + description")
            name_m = next((re.match(r"^name:\s*(.+)$", l) for l in fm if l.startswith("name:")), None)
            if not name_m or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name_m.group(1).strip()):
                fail.append("name must be lowercase-hyphenated")
            elif name_m.group(1).strip() != SKILL_NAME:
                fail.append("name must equal directory name " + SKILL_NAME)
            else:
                ok.append("name matches directory: " + SKILL_NAME)
            desc = " ".join(l for l in fm if l.startswith("description:") or l.startswith(" "))
            if len(desc) < 120 or "Use when" not in desc:
                fail.append("description must state concrete trigger scenarios (Use when ...)")
            else:
                ok.append("description states trigger scenarios")

    body = lines[(end + 1):] if "end" in locals() and end else lines
    if len(lines) >= 500:
        fail.append("SKILL.md must be < 500 lines, got " + str(len(lines)))
    else:
        ok.append("SKILL.md line count OK: " + str(len(lines)))

    if re.search(r"\bTODO\b|your-skill-name|\[占位|\[待填", text):
        fail.append("placeholder/TODO text remains in SKILL.md")
    else:
        ok.append("no placeholder text")

    if "## 验证" not in text and "## Verification" not in text:
        fail.append("SKILL.md must contain a verification section")
    else:
        ok.append("verification section present")

    # referenced relative paths
    refs = sorted(set(re.findall(r"`((?:references|scripts|assets)/[\w./-]+)`", text)))
    missing = [r for r in refs if not (skill / r).is_file()]
    if missing:
        fail.append("referenced paths missing: " + ", ".join(missing[:8]))
    else:
        ok.append("all " + str(len(refs)) + " referenced resource paths exist")

    for name in ["editorial-policy.md", "topic-scoring.md", "investigation-method.md",
                 "fact-checking.md", "writing-style.md", "publishing-policy.md",
                 "daily-workflow.md", "global-av-insider-adapter.md"]:
        p = skill / "references" / name
        if not p.is_file() or p.stat().st_size < 200:
            fail.append("reference missing or too small: " + name)
        elif not p.read_text(encoding="utf-8", errors="replace").lstrip().startswith("#"):
            fail.append("reference lacks a markdown title: " + name)
    ok.append("8 references checked")

    # README registration: strict inside the source repo, SKIP after the skill
    # has been copied into an agent's skills directory (no repo README there).
    readme = repo / "README.md"
    skipped: list[str] = []
    if not readme.is_file():
        skipped.append("repo README.md not present (installed copy; registration check skipped)")
    elif SKILL_NAME not in readme.read_text(encoding="utf-8", errors="replace"):
        fail.append("README.md does not register " + SKILL_NAME)
    else:
        ok.append("README.md registers the skill")

    print("=== validate_skill.py ===")
    for o in ok:
        print("  PASS " + o)
    for s in skipped:
        print("  SKIP " + s)
    for f in fail:
        print("  FAIL " + f)
    print("result: %d passed, %d skipped, %d failed" % (len(ok), len(skipped), len(fail)))
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
