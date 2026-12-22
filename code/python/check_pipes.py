# -*- coding: utf-8 -*-
"""S18 表格结构门禁：GFM 表格的列数一致 + 单元格内不得出现未转义的竖线。

动因（第 50 轮）：P20 的判据写成 $|\\Delta p|\\le0.3$ cm，绝对值竖线在 GFM 里是列分隔符，
整行被切成 7 格——**表格在渲染时就已经坏了**，而所有文字门禁都读得到文字、看不出这一点。
S17 打分也因同一原因把 P20 判成"无数值判据"（数字落在被切断的那部分）。
故把"列数一致"与"数学里不许有裸竖线"做成判据。

用法: python check_pipes.py <v4目录> <S1_Text.md> <out.txt>
判据:
  F-a 同一表块内某行列数与表头不一致
  F-b 表格行内 $...$ 中出现未转义的 |（\\lvert/\\rvert/\\mid 允许）
  W-a 表头分隔行的连字符段数与表头不一致（列数声明与实现不符）
"""
import os
import re
import sys

V4, S1, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
findings = []
nblocks = [0]
nrows = [0]


def add(sev, code, where, msg):
    findings.append((sev, code, where, msg))


def files():
    out = []
    for f in sorted(os.listdir(V4)):
        if f.endswith(".md"):
            out.append(os.path.join(V4, f))
    if os.path.exists(S1):
        out.append(S1)
    return out


def cells(line):
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    return [c for c in s.split("|")]


def is_sep(line):
    return re.match(r"^\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$", line.strip()) is not None


def math_bits(s):
    return re.findall(r"\$[^$]*\$", s)


for path in files():
    name = os.path.basename(path)
    lines = open(path, encoding="utf-8-sig").read().split("\n")
    i = 0
    while i < len(lines):
        # 表块起点：一行以 | 开头且下一行是分隔行
        if lines[i].strip().startswith("|") and i + 1 < len(lines) and is_sep(lines[i + 1]):
            head = cells(lines[i])
            ncol = len(head)
            nblocks[0] += 1
            sep = cells(lines[i + 1])
            if len(sep) != ncol:
                add("W", "S18-a", "%s:L%d" % (name, i + 2),
                    "分隔行 %d 段 ≠ 表头 %d 列" % (len(sep), ncol))
            j = i
            while j < len(lines) and lines[j].strip().startswith("|"):
                row = cells(lines[j])
                nrows[0] += 1
                if j != i and not is_sep(lines[j]) and len(row) != ncol:
                    add("F", "S18-a", "%s:L%d" % (name, j + 1),
                        "列数 %d ≠ 表头 %d（竖直切断了这一行）：%s"
                        % (len(row), ncol, lines[j].strip()[:70]))
                for m in math_bits(lines[j]):
                    body = m.strip("$")
                    for mm in re.finditer(r"(?<!\\)\|", body):
                        ctx = body[max(0, mm.start() - 12):mm.start() + 12]
                        add("F", "S18-b", "%s:L%d" % (name, j + 1),
                            "单元格数学里有裸竖线：…%s…（改 \\lvert/\\rvert）" % ctx)
                        break
                j += 1
            i = j
        else:
            i += 1

lines_out = ["== S18 表格结构 ==",
             "文件 %d 个；表块 %d 个、表行 %d 行；F(硬) = %d   W(提醒) = %d"
             % (len(files()), nblocks[0], nrows[0],
                sum(1 for f in findings if f[0] == "F"),
                sum(1 for f in findings if f[0] == "W")), ""]
for sev, code, where, msg in findings:
    lines_out.append("[%s] %s  %-22s %s" % (sev, code, where, msg))
open(OUT, "w", encoding="utf-8").write("\n".join(lines_out) + "\n")
print("\n".join(lines_out[:3]))