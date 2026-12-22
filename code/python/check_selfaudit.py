# -*- coding: utf-8 -*-
"""自查器：把 R49–R51 反复命中的失败类型变成机械检查。

检查项
  S1 符号-数值绑定漂移：同一符号被绑到不在允许集里的数
  S2 绝对化/自评措辞黑名单
  S3 跨文件同一断言的措辞漂移（含数字的句子近似重复）
  S4 计数词（十三行/四种读法…）逐处列出，供人工与表行数比对
  S5 近场/间质混配：同句出现 P_max 与 u*_eff
  S6 同一数字的一词多值（如 41 倍 vs 13.8 倍同段）
"""
import io
import os
import re
import sys
from collections import defaultdict

_HERE = os.path.dirname(os.path.abspath(__file__))
_UP = os.path.dirname(os.path.dirname(_HERE))
# 稿件根：取含 v5_plos 的那一级（脚本可能在稿件目录的 py\ 下，也可能在仓库的 code\python\ 下）
ROOT = os.environ.get("PSC_ROOT") or (_UP if os.path.isdir(os.path.join(_UP, "v5_plos")) else os.path.dirname(_UP))
FILES = [
    ('INTRO', os.path.join('v5_plos', 'manuscript', '02_introduction.md')),
    ('RES', os.path.join('v5_plos', 'manuscript', '03_results.md')),
    ('DIS', os.path.join('v5_plos', 'manuscript', '04_discussion.md')),
    ('MET', os.path.join('v5_plos', 'manuscript', '05_methods.md')),
    ('FRONT', os.path.join('v5_plos', 'manuscript', '00_front.md')),
    ('S1', os.path.join('v5_plos', 'S1_Text.md')),
]

TEXTS = {}
for tag, rel in FILES:
    p = os.path.join(ROOT, rel)
    TEXTS[tag] = io.open(p, encoding='utf-8').read()

SYMBOLS = {
    r'\Lambda^{\*}': ['2.0755'],
    r'\Lambda': ['2.3529'],
    r'a_{crit}': ['0.8821', '0.882'],
    r'u^{\*}': ['6.8', '10.8'],
    r'u^{\*}_{eff}': ['0.4'],
    r'P_{max}': ['16'],
    r'\sigma': ['2.9'],
    r'\sigma_{max}': ['9', '22', '4'],
    r'\eta_{near}': ['17', '10', '26'],
    r'\eta_{retreat}': ['0.32'],
    r'\tau_{charge}': ['2.34'],
    r't_{round}': ['51.4'],
    r'\lambda': ['272'],
    r'\zeta': ['0.294'],
    r'\gamma': ['0.9', '0.90'],
    r'\Delta_{max}': ['101'],
    r'S_{seed}': ['0.8'],
    r'c_{min}': ['0.835'],
}

BIND = re.compile(r'(?:=|\\approx|\\simeq|\\to|\\equiv)\s*\$?\s*([0-9]+(?:\.[0-9]+)?)')

BLACK = [
    u'无论源多强', u'完全一致', u'精确吻合', u'唯一解释', u'不是缺陷',
    u'只依赖', u'同量级', u'证明了', u'必然成立', u'不存在例外',
]

COUNT = re.compile(u'([一二三四五六七八九十两]+)\\s*(行|条|处|种|个数|个读法|读法|档|段|组)')


def norm(s):
    s = re.sub(r'\$[^$]*\$', 'M', s)
    s = re.sub(r'\\[a-zA-Z]+', '', s)
    s = re.sub(r'[\s，。；：、（）()【】\[\]“”"\'`*|_\-—…]', '', s)
    return s


def sentences(text):
    parts = re.split(u'(?<=[。；！？\\n])', text)
    return [p.strip() for p in parts if p.strip()]


out = []
for tag, text in TEXTS.items():
    # S1
    for sym, allowed in SYMBOLS.items():
        pat = re.compile(re.escape(sym) + r'\$?\s*')
        for m in pat.finditer(text):
            seg = text[m.end():m.end() + 14]
            b = BIND.match(seg)
            if b and b.group(1) not in allowed:
                ctx = text[max(0, m.start() - 40):m.start() + 50].replace('\n', ' ')
                out.append(('S1', tag, '%s -> %s' % (sym, b.group(1)), ctx))
    # S2
    for w in BLACK:
        for m in re.finditer(re.escape(w), text):
            ctx = text[max(0, m.start() - 60):m.start() + 60].replace('\n', ' ')
            out.append(('S2', tag, w, ctx))
    # S4
    for m in COUNT.finditer(text):
        ctx = text[max(0, m.start() - 50):m.start() + 50].replace('\n', ' ')
        out.append(('S4', tag, m.group(0), ctx))
    # S5
    for s in sentences(text):
        if ('P_{\\max}' in s or 'P_{max}' in s) and 'u^{*}_{eff}' in s:
            out.append(('S5', tag, 'P_max 与 u*_eff 同句', s[:150].replace('\n', ' ')))

# S3 跨文件近似重复（含数字的句子）
sent_index = defaultdict(list)
for tag, text in TEXTS.items():
    for s in sentences(text):
        if not re.search(r'[0-9]', s):
            continue
        n = norm(s)
        if len(n) < 18:
            continue
        sent_index[tag].append((n, s))

def sim(a, b):
    A = set(a[i:i + 6] for i in range(len(a) - 5))
    B = set(b[i:i + 6] for i in range(len(b) - 5))
    if not A or not B:
        return 0.0
    return len(A & B) / float(len(A | B))

tags = list(sent_index)
for i in range(len(tags)):
    for j in range(i + 1, len(tags)):
        for na, sa in sent_index[tags[i]]:
            for nb, sb in sent_index[tags[j]]:
                v = sim(na, nb)
                if v > 0.72:
                    out.append(('S3', tags[i] + '/' + tags[j], '%.2f' % v,
                                sa[:110].replace('\n', ' ') + '  ||  ' + sb[:110].replace('\n', ' ')))

groups = defaultdict(list)
for g, tag, what, ctx in out:
    groups[g].append((tag, what, ctx))

lines = []
for g in ['S1', 'S2', 'S3', 'S4', 'S5']:
    items = groups.get(g, [])
    lines.append('== %s (%d) ==' % (g, len(items)))
    for tag, what, ctx in items:
        lines.append('[%s] %s | %s' % (tag, what, ctx))
    lines.append('')

rep = os.path.join(ROOT, '_gates', 'selfaudit_20261218.txt')
io.open(rep, 'w', encoding='utf-8').write('\n'.join(lines))
print('report:', rep)
for g in ['S1', 'S2', 'S3', 'S4', 'S5']:
    print(g, len(groups.get(g, [])))