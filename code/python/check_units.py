# -*- coding: utf-8 -*-
"""S11 数值-单位一致性门禁（与 S8 同族：符号的"量纲命名空间"）

S8 管"一个符号指几样东西"，S4 管"同一个符号给了几个数"，
本脚本管第三件：**同一个符号带了几种单位写出来的值**。
v12 的先例：sigma 既是 9 mM/s 又是 31 uM/s（同一量的两个口径，必须写明哪个是哪个），
若正文两处各写一个而不加对照，读者会当成矛盾。

判据：对 symbol_table.tsv 里登记的符号，抽出所有 "<符号> = <数> \\mathrm{<单位>}"，
按单位字符串归类；出现 >=2 种单位 → W（提醒人工确认是否已显式对照）。
显式对照过（同句有"两种口径/同一量/记作/即"等）→ 降级为提示。

用法: python check_units.py <symbol_table.tsv> <v4目录> <v5_plos目录> <out.txt>
"""
import collections
import os
import re
import sys

TABLE, V4, V5, OUT = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]

rows = []
for line in open(TABLE, encoding='utf-8').read().splitlines():
    p = line.split('\t')
    if len(p) >= 3 and p[0] and not p[0].startswith('#'):
        rows.append(p[0])

texts = []
for base in (V4, V5, os.path.join(V5, 'manuscript')):
    if not os.path.isdir(base):
        continue
    for f in sorted(os.listdir(base)):
        if f.endswith('.md'):
            texts.append((f, open(os.path.join(base, f), encoding='utf-8').read()))

NUM = r'[-+]?\d[\d\.]*(?:\s*\\times\s*10\^\{?-?\d+\}?)?'
hits = collections.defaultdict(list)   # sym -> [(unit, value, file, sentence)]

for f, txt in texts:
    for s in rows:
        pat = re.compile(r'(?<![A-Za-z\\])' + re.escape(s) + r'\s*=\s*(' + NUM
                         + r')\s*([^$\n]{0,12}?)\\mathrm\{((?:[^{}]|\{[^{}]*\})*)\}')
        for m in pat.finditer(txt):
            val, mid, unit = m.group(1), m.group(2), m.group(3)
            unit = re.sub(r'\\[,;:]', '', unit).replace(' ', '')
            # 只看紧跟数值、中间只有空白或 \, 的情形
            if mid.strip('\\,;: '):
                continue
            # 公式内作分母的情形（如 $c=L\sigma_{max}/u^{*}_{eff}=45$）不是"给该符号赋值"
            if '/' in txt[max(0, m.start() - 25):m.start()]:
                continue
            sent = txt[max(0, m.start() - 90):m.end() + 40].replace('\n', ' ')
            hits[s].append((unit, val.strip(), f, sent))

F, W, INFO = [], [], []
for s in sorted(hits):
    units = collections.Counter(u for u, _, _, _ in hits[s])
    if len(units) < 2:
        continue
    detail = '；'.join('%s ×%d（如 %s）' % (u, c, next(v for uu, v, _, _ in hits[s] if uu == u))
                      for u, c in units.most_common())
    joined = ' '.join(se for _, _, _, se in hits[s])
    marked = any(k in joined for k in ('两种口径', '同一量', '记作', '即 ', '口径'))
    line = 'S11  %s 出现 %d 种单位：%s' % (s, len(units), detail)
    (W if marked else F).append(line)

for s in sorted(hits):
    INFO.append('%s  %d 处带单位赋值' % (s, len(hits[s])))

lines = ['== S11 数值-单位一致性 ==',
         '登记符号 %d 个；有带单位赋值的 %d 个' % (len(rows), len(hits))]
lines += ['[F] ' + x for x in F]
lines += ['[W] ' + x for x in W]
lines += ['-- 明细 --'] + ['  ' + x for x in INFO]
lines += ['-- 每处抽样句 --']
for s in sorted(hits):
    lim = 6 if len(set(u for u, _, _, _ in hits[s])) > 1 else 1
    for u, v, f, se in hits[s][:lim]:
        lines.append('  %s = %s [%s] %s | %s' % (s, v, u, f, se[:120]))
lines += ['', '==== 汇总 ====', 'F(硬) = %d   W(提醒) = %d' % (len(F), len(W))]
out = '\n'.join(lines) + '\n'
open(OUT, 'w', encoding='utf-8').write(out)
print(out)