# -*- coding: utf-8 -*-
"""S17 P1–P24 可判死性打分：每条预言分三项，各 1 分。
 A 数值判据：含带单位或明确数量的阈值（数字 + 单位/倍/次/成）
 B 比较关系：含 高于/低于/超过/少于/倍/不变/为零/单调/上升/下降 等可判真假的比较词
 C 可测对象：含 电极/记录/曲线/谱/测/比/成像/活检 等可测名词
 3 分=今天就能判；2 分=需先定测法；1 分=只有方向。
用法: python score_predictions.py <paper2_09_predictions.md> <out.txt>
"""
import re
import sys

src, out = sys.argv[1], sys.argv[2]
lines = open(src, encoding='utf-8').read().split('\n')

UNITS = r'(cm/s|mM/s|mM|µm|\\mu\\mathrm\{m\}|mm|cm|s\b|ms|°C|Hz|倍|%|\\times)'
CMP = r'(高于|低于|超过|少于|大于|小于|不随|不变|为零|单调|上升|下降|不等于|>|<)'
OBS = r'(电极|记录|曲线|谱|测|比|成像|活检|分离|时程|间距|线宽|线|峰|相位|半宽)'

rows = []
for ln in lines:
    if not re.match(r'^\|\s*P\d+', ln):
        continue
    cells = [c.strip() for c in ln.strip().strip('|').split('|')]
    pid = cells[0]
    pred = cells[1]
    kill = cells[-1] if len(cells) >= 3 else ''
    body = pred + ' ' + kill
    a = bool(re.search(r'\d', pred)) and bool(re.search(UNITS, pred))
    b = bool(re.search(CMP, body))
    c = bool(re.search(OBS, pred))
    sc = int(a) + int(b) + int(c)
    rows.append((pid, sc, a, b, c, pred[:70]))

with open(out, 'w', encoding='utf-8') as f:
    f.write('== S17 预言可判死性打分 ==\n')
    f.write('条目 %d；3 分 %d、2 分 %d、1 分 %d、0 分 %d\n\n' % (
        len(rows),
        sum(1 for r in rows if r[1] == 3), sum(1 for r in rows if r[1] == 2),
        sum(1 for r in rows if r[1] == 1), sum(1 for r in rows if r[1] == 0)))
    f.write('编号 分 数值 比较 可测  预言摘录\n')
    for pid, sc, a, b, c, pred in rows:
        f.write('%-4s %d   %s    %s    %s   %s\n' % (pid, sc, 'Y' if a else '-', 'Y' if b else '-', 'Y' if c else '-', pred))
    f.write('\n== 缺数值判据（A=0）==\n')
    for pid, sc, a, b, c, pred in rows:
        if not a:
            f.write('%s: %s\n' % (pid, pred))
print('done')