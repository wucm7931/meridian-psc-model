# -*- coding: utf-8 -*-
"""ref_form 门禁：检查**输出层**（v5_plos/refs/refs_map.tsv）每条参考文献是否真的像一条题录。

背景（2026-12-15）：c367 的第 47 条曾被印成中文注释"沿用（+3.08 mM…见 v4 §9.2）"，
根因是 builder 取"最长列"。已在 builder 端修（pick_citation），本门禁在**输出端**再守一遍，
防止同类问题以别的路径回流（换数据源、手工补条目、新增来源文件）。

判据（F = 硬失败）：
  F1 缺四位年份
  F2 命中注释/内部指针词（沿用 / 新增 / 见 v4 / 见 v5 / § / 未纳入 / KEEP）
  F3 以数字、括号、冒号、破折号开头（不是作者起首）
  F4 页码区间起点 >= 终点，或跨度 > 40 页
  F5 长度 < 25 字（不像题录）
W（不判死）：页码区间的终点等于起点；条目里同时出现两个年份。

用法：python check_ref_form.py [refs_map.tsv]
"""
import io
import os
import re
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
_UP = os.path.dirname(os.path.dirname(_HERE))
# 稿件根：取含 v5_plos 的那一级（脚本可能在稿件目录的 py\ 下，也可能在仓库的 code\python\ 下）
ROOT = os.environ.get("PSC_ROOT") or (_UP if os.path.isdir(os.path.join(_UP, "v5_plos")) else os.path.dirname(_UP))
DEFAULT = os.path.join(ROOT, 'v5_plos', 'refs', 'refs_map.tsv')
path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT

NOTE_WORDS = ('沿用', '新增', '见 v4', '见 v5', '见 v9', '见 v11', '见 v12', '§',
              '未纳入', 'KEEP', '内部报告见', '**')

F, W = [], []
rows = 0
for ln in io.open(path, encoding='utf-8').read().splitlines():
    if not ln.strip():
        continue
    p = ln.split('\t')
    if len(p) < 3:
        continue
    num, key, cit = p[0].strip(), p[1].strip(), p[2].strip()
    if not num.isdigit():
        continue          # 表头
    rows += 1
    tag = '%s(%s)' % (num, key)

    if not re.search(r'(19|20)\d{2}', cit):
        F.append((tag, 'F1 缺四位年份', cit[:60]))
    hit = [w for w in NOTE_WORDS if w in cit]
    if hit:
        F.append((tag, 'F2 命中注释/内部指针 %s' % hit, cit[:60]))
    if re.match(r'^\d', cit) and not re.match(r'^\d{2,6}\s+[\u4e00-\u9fffA-Za-z]', cit) \
            and not re.match(r'^\d{2,6}\s*$', cit):
        F.append((tag, 'F3 不以作者起首', cit[:40]))
    if len(cit) < 25:
        F.append((tag, 'F5 过短', cit))
    if '备选' in cit or re.search(r'\[[^\]]*[\u4e00-\u9fff][^\]]*\]', cit):
        F.append((tag, 'F6 内部工作注/备选条目混入', cit[:60]))

    m = re.search(r'[:：]\s*(\d{1,4})\s*[–\-—]\s*(\d{1,4})', cit)
    if m:
        sa, sb = m.group(1), m.group(2)
        a, b = int(sa), int(sb)
        # 温哥华式缩写末页：452-6 = 452–456，235-7 = 235–237
        if b < a and len(sb) < len(sa):
            b = int(sa[:len(sa) - len(sb)] + sb)
        if b <= a:
            F.append((tag, 'F4 页码区间 %s–%s 不倒序/不递增' % (sa, sb), cit[-40:]))
        elif b - a > 40:
            F.append((tag, 'F4 页码跨度 %d 页过大' % (b - a), cit[-40:]))
        elif b == a:
            W.append((tag, 'W 页码端点重合', cit[-40:]))
    # 年份检查前先剥掉 DOI 与页码串（"199869"、"C2090–C2095" 会误当年份）
    core = re.sub(r'doi:\s*\S+', ' ', cit, flags=re.I)
    core = re.sub(r'[:：]\s*[A-Z]?\d{1,4}\s*[–\-—]\s*[A-Z]?\d{1,4}', ' ', core)
    core = re.sub(r'\b\d{5,}\b', ' ', core)
    yrs = set(re.findall(r'(?:19|20)\d{2}', core))
    if len(yrs) > 1:
        W.append((tag, 'W 多个年份 %s' % sorted(yrs), cit[-50:]))

print('=== ref_form 门禁 ===')
print('条目数：%d' % rows)
print('F（硬失败）：%d' % len(F))
for t in F:
    print('  [F] %s %s | %s' % t)
print('W（提示）：%d' % len(W))
for t in W:
    print('  [W] %s %s | %s' % t)
print('结果：%s' % ('PASS' if not F else 'FAIL'))
sys.exit(0)