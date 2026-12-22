# -*- coding: utf-8 -*-
"""S10 交叉引用命名空间门禁

与 S8（符号命名空间）同源的错误类型：一个"名字"在引用侧指向不存在或指错的对象。
S8 管"符号→所指唯一"，本脚本管"编号→对象存在且唯一"：
  节号  §x.y / §S1.k      引用处必须能在某个文件的标题里找到
  式号  式 (n)            引用处必须有 \\tag{n}
  图号  图 n              引用处必须有 **图 n 的题注
  表号  表 n              引用处必须有 **表 n 的题注

只报"引用存在、定义缺失"（F）与"定义了但从未被引用"（W）。
用法: python check_xrefs.py <v4 目录> <plos 目录> <out.txt>
"""
import os
import re
import sys

V4 = sys.argv[1]
V5 = sys.argv[2]
OUT = sys.argv[3]

FILES = []
for base, tag in ((V4, 'v4'), (V5, 'v5'), (os.path.join(V5, 'manuscript'), 'ms')):
    if not os.path.isdir(base):
        continue
    for f in sorted(os.listdir(base)):
        if f.endswith('.md'):
            FILES.append((tag, f, os.path.join(base, f)))

# 主文件集合：v4 的 paper2_*.md + S1_Text + build 产物
MAIN = [(t, f, p) for t, f, p in FILES
        if f.startswith('paper2_') or f == 'S1_Text.md'
        or f in ('00_front.md', '02_introduction.md', '03_results.md',
                 '04_discussion.md', '05_methods.md')]

TEXT = {p: open(p, encoding='utf-8').read() for _, _, p in FILES}

# ---------- 定义侧 ----------
sec_def = {}          # '12.6' -> (file, 标题)
eq_def = set()
fig_def = {}
tab_def = {}

for tag, f, p in FILES:
    txt = TEXT[p]
    for line in txt.split('\n'):
        m = re.match(r'^#{1,4}\s+(\d+(?:\.\d+)*)[\s、\.]', line)
        if m:
            sec_def.setdefault(m.group(1), (f, line.strip('# ').strip()))
        m = re.match(r'^#{1,4}\s+(S1\.\d+(?:\.\d+)?)[\s、\.]', line)
        if m:
            sec_def.setdefault(m.group(1), (f, line.strip('# ').strip()))
    for m in re.finditer(r'\\tag\{(\d+)\}', txt):
        eq_def.add(m.group(1))
    for m in re.finditer(r'\*\*图\s*(\d+)', txt):
        fig_def.setdefault(m.group(1), f)
    for m in re.finditer(r'\*\*表\s*(\d+)', txt):
        tab_def.setdefault(m.group(1), f)
    for m in re.finditer(r'如表\s*(\d+)', txt):
        tab_def.setdefault(m.group(1), f)
    for m in re.finditer(r'见表\s*(\d+)', txt):
        tab_def.setdefault(m.group(1), f)

# S1 内部对象：题注可能是 "**S1 Fig 1 | …**" 或 "## S1 Table 1 …"
s1fig_def = {}
s1tab_def = {}
for tag, f, p in FILES:
    txt = TEXT[p]
    for m in re.finditer(r'\*\*S1 Fig\s*(\d+)', txt):
        s1fig_def.setdefault(m.group(1), f)
    for m in re.finditer(r'\*\*S1 Table\s*(\d+)', txt):
        s1tab_def.setdefault(m.group(1), f)
    for m in re.finditer(r'^#{1,3}\s+S1 Table\s*(\d+)', txt, re.M):
        s1tab_def.setdefault(m.group(1), f)

# ---------- 引用侧 ----------
sec_ref = {}
eq_ref = {}
fig_ref = {}
tab_ref = {}
s1fig_ref = {}
s1tab_ref = {}

for tag, f, p in MAIN:
    txt = TEXT[p]
    for line in txt.split('\n'):
        if line.lstrip().startswith('#'):
            continue          # 标题本身是定义侧，不算引用
        # 剔掉式号载体：\tag{S1.21} 与 "式 (S1.21)" 是式定义/式引用，不是节引用
        line = re.sub(r'\\tag\{[^}]*\}', ' ', line)
        line = re.sub(r'[（(]\s*S1\.\d+(?:\.\d+)?\s*[)）]', ' ', line)
        # ① 带 § 前缀（§2.3、§S1.18）
        for m in re.finditer(r'§\s*(S1\.\d+(?:\.\d+)?|\d+(?:\.\d+)*)', line):
            sec_ref.setdefault(m.group(1), []).append(f)
        # ② 裸写的 S1.N / S1.N.M（59 号发现的 off-by-one 正是这种写法逃过了旧正则）
        for m in re.finditer(r'(?<![§\w])S1\.\d+(?:\.\d+)?', line):
            sec_ref.setdefault(m.group(0), []).append(f)
    for m in re.finditer(r'式\s*[（(](\d+)[)）]', txt):
        eq_ref.setdefault(m.group(1), []).append(f)
    for m in re.finditer(r'图\s*(\d+)', txt):
        fig_ref.setdefault(m.group(1), []).append(f)
    for m in re.finditer(r'表\s*(\d+)', txt):
        tab_ref.setdefault(m.group(1), []).append(f)
    # S1 Table N / S1 Fig N：只认正文（不含 S1 自身与其索引行）的引用
    if f != 'S1_Text.md':
        for line in txt.split('\n'):
            if '表图索引' in line:
                continue
            for m in re.finditer(r'S1 Fig\s*(\d+)', line):
                s1fig_ref.setdefault(m.group(1), []).append(f)
            for m in re.finditer(r'S1 Table\s*(\d+)', line):
                s1tab_ref.setdefault(m.group(1), []).append(f)

lines = []
F = []
W = []

lines.append('== S10 交叉引用命名空间 ==')
lines.append('文件 %d 个（主文件 %d 个）；节定义 %d、式定义 %d、图定义 %d、表定义 %d'
             % (len(FILES), len(MAIN), len(sec_def), len(eq_def), len(fig_def), len(tab_def)))
lines.append('引用侧：节号 %d 个、式号 %d 个、图号 %d 个、表号 %d 个；S1 Fig %d、S1 Table %d'
             % (len(sec_ref), len(eq_ref), len(fig_ref), len(tab_ref),
                len(s1fig_ref), len(s1tab_ref)))
lines.append('S1 内部对象：S1 Fig 定义 %d、S1 Table 定义 %d'
             % (len(s1fig_def), len(s1tab_def)))
if not (sec_ref and eq_ref and fig_ref and tab_ref):
    lines.append('[F] 引用侧为空——正则未命中，判据失效（不得当作通过）')

# 节号：允许 §x.y 指向 x 文件的子节；对 "§2.3" 这类只看键是否存在
for k, where in sorted(sec_ref.items()):
    if k not in sec_def:
        parent = '.'.join(k.split('.')[:-1])
        # 退一步：可能是 "§5" 指向整章，或 "S1.20.7" 指的子节标题未编号但父节在
        if parent and parent in sec_def:
            W.append('S10-a  节号 %s 未见独立标题，仅其父节 %s 存在（%s）'
                     % (k, parent, where[0]))
        else:
            F.append('S10-a  节号 %s 被引用 %d 次（%s），但全稿无此标题'
                     % (k, len(where), where[0]))

for k, files in sorted(eq_ref.items()):
    if k not in eq_def:
        F.append('S10-b  式 (%s) 被引用 %d 次（%s），但无 \\tag{%s}' % (k, len(files), files[0], k))

for k, files in sorted(fig_ref.items(), key=lambda x: int(x[0])):
    if k not in fig_def:
        F.append('S10-c  图 %s 被引用 %d 次（%s），但无"**图 %s"题注' % (k, len(files), files[0], k))

for k, files in sorted(tab_ref.items(), key=lambda x: int(x[0])):
    if k not in tab_def:
        F.append('S10-d  表 %s 被引用 %d 次（%s），但无"**表 %s"题注' % (k, len(files), files[0], k))

# 反向：定义了但从未被引用
for k in sorted(eq_def, key=int):
    if k not in eq_ref:
        W.append('S10-e  式 (%s) 有 \\tag 但正文从未以"式 (%s)"引用' % (k, k))
for k in sorted(fig_def, key=int):
    if k not in fig_ref:
        W.append('S10-f  图 %s 有题注但正文从未引用' % k)
for k in sorted(tab_def, key=int):
    if k not in tab_ref:
        W.append('S10-g  表 %s 有题注但正文从未引用' % k)

# S1 内部表/图：引用侧（正文）↔ 定义侧（S1）双向
for k, files in sorted(s1fig_ref.items(), key=lambda x: int(x[0])):
    if k not in s1fig_def:
        F.append('S10-h  S1 Fig %s 被正文引用 %d 次（%s），但 S1 内无题注' % (k, len(files), files[0]))
for k in sorted(s1fig_def, key=int):
    if k not in s1fig_ref:
        W.append('S10-h  S1 Fig %s 有题注但正文从未引用' % k)
for k, files in sorted(s1tab_ref.items(), key=lambda x: int(x[0])):
    if k not in s1tab_def:
        F.append('S10-i  S1 Table %s 被正文引用 %d 次（%s），但 S1 内无题注' % (k, len(files), files[0]))
for k in sorted(s1tab_def, key=int):
    if k not in s1tab_ref:
        W.append('S10-i  S1 Table %s 有题注但正文从未引用' % k)

# S1 显示式编号：tag 唯一 + "式 (S1.n)" 可解析（第 65 轮新增，防编号被批量改写带塌）
s1all = ''
for tag, f, p in FILES:
    if f == 'S1_Text.md':
        s1all += TEXT[p] + '\n'
s1tags = {}
for m in re.finditer(r'\\tag\{([^}]+)\}', s1all):
    k = m.group(1)
    s1tags[k] = s1tags.get(k, 0) + 1
for k, n in s1tags.items():
    if n > 1:
        F.append('S10-j  S1 显示式 \\tag{%s} 出现 %d 次（编号不唯一，引用不可定位）' % (k, n))
s1eqref = {}
for m in re.finditer(r'式\s*\(S1\.(\d+)\)', s1all):
    k = 'S1.' + m.group(1)
    s1eqref[k] = s1eqref.get(k, 0) + 1
for k in s1eqref:
    if k not in s1tags:
        F.append('S10-k  S1 内引用"式 (%s)"，但无对应 \\tag{%s}' % (k, k))
lines.append('S1 显示式：tag %d 个（唯一 %d），式号引用 %d 处' % (sum(s1tags.values()), len(s1tags), sum(s1eqref.values())))

for x in F:
    lines.append('[F] ' + x)
for x in W:
    lines.append('[W] ' + x)
lines.append('')
lines.append('==== 汇总 ====')
lines.append('F(硬) = %d   W(提醒) = %d' % (len(F), len(W)))
out = '\n'.join(lines) + '\n'
open(OUT, 'w', encoding='utf-8').write(out)
print(out)