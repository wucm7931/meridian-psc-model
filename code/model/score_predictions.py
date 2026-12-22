# -*- coding: utf-8 -*-
"""
S17 falsifiability scoring of P1-P24: each prediction is scored on three items worth 1 point each.
 A numeric criterion: contains a threshold with units or an explicit quantity (a number plus a unit/fold/count/percentage)
 B comparative relation: contains a comparison that can be judged true or false, such as above/below/exceeds/less than/fold/unchanged/zero/monotonic/rises/falls
 C measurable object: contains a measurable noun such as electrode/recording/curve/spectrum/measure/ratio/imaging/biopsy
 3 points = decidable today; 2 points = requires the measurement protocol to be fixed first; 1 point = direction only.
Usage: python score_predictions.py <paper2_09_predictions.md> <out.txt>
"""
import re
import sys

if len(sys.argv) < 3:
    print("score_predictions.py -- score P1-P24 by reading the manuscript source (a text tool; it produces no numerical conclusions)")
    print("Usage: python score_predictions.py <paper2_09_predictions.md> <out.txt>")
    print("No arguments given, skipped.")
    sys.exit(0)

src, out = sys.argv[1], sys.argv[2]
lines = open(src, encoding='utf-8').read().split('\n')

UNITS = r'(cm/s|mM/s|mM|µm|\\mu\\mathrm\{m\}|mm|cm|s\b|ms|°C|Hz|fold|%|\\times)'
CMP = r'(above|below|exceed|less than|greater than|smaller than|independent of|unchanged|zero|monotonic|rises|falls|not equal|>|<)'
OBS = r'(electrode|recording|curve|spectrum|measure|ratio|imaging|biopsy|separation|time course|spacing|linewidth|line|peak|phase|half width)'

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
    f.write('== S17 falsifiability scoring of the predictions ==\n')
    f.write('items %d; 3 points %d, 2 points %d, 1 point %d, 0 points %d\n\n' % (
        len(rows),
        sum(1 for r in rows if r[1] == 3), sum(1 for r in rows if r[1] == 2),
        sum(1 for r in rows if r[1] == 1), sum(1 for r in rows if r[1] == 0)))
    f.write('ID  pts  numeric  compare  measurable  prediction excerpt\n')
    for pid, sc, a, b, c, pred in rows:
        f.write('%-4s %d   %s    %s    %s   %s\n' % (pid, sc, 'Y' if a else '-', 'Y' if b else '-', 'Y' if c else '-', pred))
    f.write('\n== missing a numeric criterion (A=0) ==\n')
    for pid, sc, a, b, c, pred in rows:
        if not a:
            f.write('%s: %s\n' % (pid, pred))
print('done')