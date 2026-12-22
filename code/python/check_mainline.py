# -*- coding: utf-8 -*-
"""check_mainline.py — 主线偏离检查

用法:
    cd py
    python check_mainline.py ..\v4        # 检查 v4 稿
    python check_mainline.py ..\v3        # 检查 v3（应变红，用于示范）

判据来自 v4/00_MAINLINE.md：
  A. 必须出现的锚点（缺失即 [FAIL]）
  B. 禁止出现的旧口径（出现即 [FAIL]）
  C. 数字一致性（关键数出现时，其配套数必须同时在场）
  D. 图件引用数（结果文件里至少 5 处）
  E. 身份词（摘要/引言里不得出现"可迁移"）
"""
import io, os, re, sys

ANCHORS = [
    ("机制隔离", ["机制隔离"]),
    ("四段现象谱", ["四段"]),
    ("两个达阈", ["单点达阈", "自持达阈"]),
    ("静默基态", ["静默"]),
    ("上界带 39–66", ["39", "66"]),
    ("五个体积 (sigma 谱)", ["五个体积"]),
    ("阈的读法", ["min", "11.8"]),
    ("维度约化", ["101", "188"]),
    ("非循环一致 (35 um)", ["35"]),
    ("P16 证伪线", ["P16"]),
]

FORBID = [
    ("已作废的 Lambda* 15.89", "15.89"),
    ("错误的 T 管腔档 5-8", "5\u20138 mM/s"),
    ("挑点说法 相差 2%", "相差 2%"),
    ("发散式挑点 距端点 9.6%", "9.6%"),
    ("旧示踪口径 3-4 个量级", "3\u20134 个量级"),
    ("旧示踪比值 45-440（应为 23-441）", "$45$\u2013$440$"),
    ("把 sigma 写成 0.03 以外的整块值当局部值", "__never__"),
]

IDENTITY_FILES = ["paper2_00_title_abstract.md", "paper2_01_introduction.md"]


def read_all(d):
    """只扫稿件本体 paper2_*.md；README、计划文件不参与判定。"""
    buf = {}
    for f in sorted(os.listdir(d)):
        if f.endswith(".md") and f.startswith("paper2_"):
            buf[f] = io.open(os.path.join(d, f), encoding="utf-8").read()
    return buf


def exempt(text, pat, span=60):
    """出现在'已废弃/作废/不再/旧口径'近旁的历史说明，不计为违规。"""
    marks = ["已废弃", "作废", "不再", "旧口径", "已删", "勿用", "不说", "不得", "禁止", "严禁", "不许"]
    start = 0
    while True:
        i = text.find(pat, start)
        if i < 0:
            return 0
        seg = text[max(0, i - span): i + len(pat) + span]
        if not any(m in seg for m in marks):
            return 1
        start = i + len(pat)


def main():
    d = sys.argv[1] if len(sys.argv) > 1 else "..\\v4"
    if not os.path.isdir(d):
        print("[ERROR] 目录不存在: %s" % d)
        return 2
    files = read_all(d)
    if not files:
        print("[PENDING] 目录下没有 paper2_*.md：本版尚未开写（%s）" % os.path.abspath(d))
        return 0
    whole = "\n".join(files.values())
    fails = 0
    print("目录: %s   文件数: %d   总字符: %d\n" % (os.path.abspath(d), len(files), len(whole)))

    print("== A. 必须出现的锚点 ==")
    for name, keys in ANCHORS:
        miss = [k for k in keys if k not in whole]
        if miss:
            fails += 1
            print("  [FAIL] %-24s 缺: %s" % (name, ", ".join(miss)))
        else:
            print("  [ok]   %-24s" % name)

    print("\n== B. 禁止出现的旧口径 ==")
    for name, pat in FORBID:
        if pat == "__never__":
            print("  [ok]   %-24s (未启用)" % name)
            continue
        n = exempt(whole, pat) if pat.startswith("3") else whole.count(pat)
        if n:
            fails += 1
            print("  [FAIL] %-24s 出现 %d 次: %s" % (name, n, pat))
        else:
            print("  [ok]   %-24s" % name)

    print("\n== C. 数字配套 ==")
    pairs = [
        ("Lambda* 与工作点", ["2.075", "2.3529"], ["2.075", "2.353"]),
        ("上界带与 46", ["39", "66", "46"], ["39", "66"]),
        ("sigma 与 T 管腔档", ["2.9", "3", "10"], ["2.9"]),
    ]
    for name, alts1, alts2 in pairs:
        ok = (all(a in whole for a in alts1) or all(a in whole for a in alts2))
        if ok:
            print("  [ok]   %-24s" % name)
        else:
            fails += 1
            print("  [FAIL] %-24s 需同时出现: %s" % (name, alts1))

    print("\n== D. 图件引用 ==")
    whole_fig = re.findall(r"图\s*(\d+)", whole)
    nfig = len(set(whole_fig))
    nref = len(whole_fig)
    if nfig >= 5:
        print("  [ok]   全稿引用 %d 处、%d 张不同图" % (nref, nfig))
    else:
        fails += 1
        print("  [FAIL] 全稿仅引用 %d 张不同图（需 >= 5）" % nfig)

    print("\n== E. 身份词 ==")
    # 丙：不作"可迁移传播律"论旨。除了字样，还要挡住不点名字的同一说法：
    # "更一般地…任何介质都应有…"、"第一个被这样算出来的实例"。
    LAW_MARKS = ["可迁移", "更一般地", "第一个被这样算"]
    bad = 0
    for f in IDENTITY_FILES:
        if f in files:
            for m in LAW_MARKS:
                n = files[f].count(m)
                if n:
                    bad += 1
                    print("  [FAIL] %s 出现 '%s' %d 次" % (f, m, n))
    if not bad:
        print("  [ok]   摘要/引言无 '可迁移'/'更一般地'/'第一个被这样算'")
    fails += bad

    print("\n%s  共 %d 项未通过" % ("[FAIL]" if fails else "[ok]", fails))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())