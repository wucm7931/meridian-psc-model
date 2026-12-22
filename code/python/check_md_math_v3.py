# -*- coding: utf-8 -*-
"""v3 稿的 Markdown 数学格式自检。

规则（本项目约定）：
  1. 行内用单 $...$，显示用 $$...$$，不出现连续三个及以上 $；
  2. 数学内不得含 CJK 字符（符号一律用拉丁字母 / 希腊字母）；
  3. 单 $ 必须成对。
代码块（``` 围栏）与行内代码（`...`）内的美元符号不参与统计。
"""
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
# 用法: python check_md_math_v3.py [..\v4]  —— 缺省仍查 v3
if len(sys.argv) > 1:
    DIRS = [os.path.abspath(sys.argv[1])]
else:
    DIRS = [os.path.join(HERE, "..", "v3")]

CJK = re.compile(r"[\u4e00-\u9fff\u3000-\u303f\uff00-\uffef]")


def strip_code(text):
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    text = re.sub(r"`[^`\n]*`", "", text)
    return text


def check(path):
    raw = open(path, encoding="utf-8").read()
    body = strip_code(raw)
    blocks = re.findall(r"\$\$(.+?)\$\$", body, re.S)
    rest = re.sub(r"\$\$.+?\$\$", "", body, flags=re.S)
    inline = re.findall(r"\$([^$\n]+?)\$", rest)
    problems = []

    if "$$$" in body:
        problems.append("连续三个 $ 出现")
    if rest.count("$") % 2:
        problems.append("行内 $ 未成对（odd）")

    for tag, group in (("display", blocks), ("inline", inline)):
        for m in group:
            if CJK.search(m):
                problems.append("%s 内含 CJK: %s" % (tag, m.strip()[:60]))

    return len(blocks), len(inline), problems


def main():
    bad = 0
    for d in DIRS:
        for p in sorted(glob.glob(os.path.join(d, "*.md"))):
            nb, ni, probs = check(p)
            name = os.path.basename(p)
            if probs:
                bad += 1
                print("[FAIL] %-32s $$=%d $=%d" % (name, nb, ni))
                for q in probs:
                    print("        - " + q)
            else:
                print("[ok]   %-32s $$=%d $=%d" % (name, nb, ni))
    print("\n%d file(s) with problems" % bad)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())