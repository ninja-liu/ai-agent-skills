#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scan_ai_signals.py —— 扫描前端项目中的「AI 味」信号。

用法:
    python scan_ai_signals.py <project-dir> [--ext .tsx .ts .vue .jsx .js .html .kt .swift .wxss .css]

输出:
    - emoji 用作 UI 图标的命中
    - 冷色 palette 命中（blue/indigo/cyan/sky/violet/purple 系）
    - AI 套话文案命中
    - AI 标志字体引用
    - 模板占位（Lorem/TODO/xxx）

配合 ui-humanize SKILL 的 Step 1（扫描）与 Step 6（回归验证）使用。
改造完成后重跑，确认 0 命中。
"""

import os
import re
import sys
import argparse

EMOJI_RE = re.compile(r'[\U0001F300-\U0001FAFF\u2600-\u27BF\uFE0F\u2B00-\u2BFF]')

COLD_COLOR_RE = re.compile(
    r'\b(?:from|to|via|text|bg|border|ring|fill|stroke)-(?:blue|indigo|cyan|sky|violet|purple)'
    r'(?:-\d+)?\b'
    # 只匹配冷色系 hex（blue/indigo/cyan/purple 近似），不匹配品牌绿等暖 hex
    r'|#(?:2563EB|3B82F6|0EA5E9|6366F1|8B5CF6|60A5FA|38BDF8|818CF8|A78BFA|1D4ED8|0369A1|4338CA|7E22CE)\b'
    r'|Color\.(?:Blue|Cyan|Indigo|Magenta|Purple)\b'
)

AI_CLICHE_RE = re.compile(
    r'猜你喜欢|为你推荐|智能推荐|精选好物|品质生活|尊享|极致|全新升级'
    r'|开启.{0,6}之旅|解锁|一站式|畅享|奢华|高效便捷|优雅'
    r'|全程冷链直发|匠心|甄选|遇见美好'
)

# 只匹配真正的字体引用（font-family / @import / <link>），不匹配 CSS 类名里的 "inter"
AI_FONT_RE = re.compile(
    r'font-family\s*:.*?(?:Plus\s*Jakarta\s*Sans|Space\s*Grotesk|Inter\b)'
    r'|(?:Plus\s*Jakarta\s*Sans|Space\s*Grotesk)'
    r'|@import.*?fonts\.googleapis\.com',
    re.IGNORECASE,
)

PLACEHOLDER_RE = re.compile(r'Lorem\s*ipsum|TODO|FIXME|待补充', re.IGNORECASE)


def scan_file(path: str, base: str) -> list:
    hits = []
    try:
        with open(path, encoding='utf-8') as f:
            lines = f.readlines()
    except (UnicodeDecodeError, OSError):
        return hits
    for i, line in enumerate(lines, 1):
        for name, rx in [
            ('emoji', EMOJI_RE),
            ('冷色', COLD_COLOR_RE),
            ('AI套话', AI_CLICHE_RE),
            ('AI字体', AI_FONT_RE),
            ('占位', PLACEHOLDER_RE),
        ]:
            m = rx.search(line)
            if m:
                try:
                    rel = os.path.relpath(path, base)
                except ValueError:
                    rel = path
                hits.append(f'  [{name}] {rel}:{i}: {line.strip()[:70]}')
    return hits


def main() -> int:
    parser = argparse.ArgumentParser(description='Scan frontend project for AI-generated telltales')
    parser.add_argument('project_dir', help='Project root directory')
    parser.add_argument('--ext', nargs='*', default=['.tsx', '.ts', '.vue', '.jsx', '.js', '.html', '.kt', '.swift', '.wxss', '.css'],
                        help='File extensions to scan')
    args = parser.parse_args()

    total = 0
    for root, dirs, files in os.walk(args.project_dir):
        # skip common noise dirs
        dirs[:] = [d for d in dirs if d not in ('node_modules', 'dist', 'build', '.git', 'target', 'Pods', '.gradle')]
        for fname in files:
            if any(fname.endswith(e) for e in args.ext):
                hits = scan_file(os.path.join(root, fname), args.project_dir)
                for h in hits:
                    print(h)
                    total += 1
    print(f'\n--- 共 {total} 处 AI 味信号（目标：改造后为 0）')
    return 0 if total == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
