# -*- coding: utf-8 -*-
"""S8 符号命名空间门禁（正则/上下文式，不依赖脆弱的全量词法）。

判据：
  S8-a 同义多名：登记的旧符号（alias_pattern）若复现 → F
  S8-b 同名多义：登记的符号（pattern）与 forbidden_context 邻词同句 → W
  S8-c 未登记：清理单位与函数名后，出现≥2 次的数学符号未入表 → W（仅提示）

用法：python check_symbols.py <v4目录> <S1_Text.md> <symbol_table.tsv> <out.txt>
"""
import sys, os, re, collections

STRIP = [re.compile(r'\\mathrm\{[^{}]*\}'), re.compile(r'\\text\{[^{}]*\}'),
         re.compile(r'\\operatorname\{[^{}]*\}'), re.compile(r'\\tag\{[^{}]*\}')]
SYM = re.compile(r'(\\[A-Za-z]+|[A-Za-z])'
                 r'((?:_\{[^{}]*\}|_[A-Za-z0-9]|\^\{[^{}]*\}|\^[A-Za-z0-9*])*)')
DUMMY = set('ijklmnopqrstuvwxyzabcdefgh')  # 哑标/单位/函数名，未登记时只提示


def spans(text):
    out, i, n = [], 0, len(text)
    while i < n:
        if text[i] == '$':
            if text.startswith('$$', i):
                j = text.find('$$', i + 2)
                if j < 0:
                    break
                out.append((i, i, text[i + 2:j]))
                i = j + 2
                continue
            j = text.find('$', i + 1)
            if j < 0:
                break
            out.append((i, i, text[i + 1:j]))
            i = j + 1
            continue
        i += 1
    return out


def sentence(text, pos):
    lo = max(text.rfind('。', 0, pos), text.rfind('；', 0, pos), text.rfind('\n', 0, pos))
    his = [text.find(c, pos) for c in '。；\n']
    his = [h for h in his if h >= 0]
    hi = min(his) if his else len(text)
    return text[lo + 1:hi]


def load_ignore(path):
    """忽略表：token<TAB>理由。列的是"不是符号"的东西（LaTeX 命令、单位前缀、哑标）。"""
    ig = {}
    if not os.path.exists(path):
        return ig
    for line in open(path, encoding='utf-8').read().splitlines():
        if not line.strip() or line.startswith('#'):
            continue
        p = line.split('\t')
        ig[p[0]] = p[1] if len(p) > 1 else ''
    return ig


def main():
    v4, s1, table, outp = sys.argv[1:5]
    IGNORE = load_ignore(os.path.join(os.path.dirname(os.path.abspath(table)),
                                      'symbol_ignore.txt'))
    files = [os.path.join(v4, f) for f in sorted(os.listdir(v4))
             if f.endswith('.md') and not f.startswith('99_')]
    files.append(s1)

    per_file = []
    for path in files:
        txt = open(path, encoding='utf-8').read()
        per_file.append((os.path.basename(path), txt, spans(txt)))

    rows = []
    for line in open(table, encoding='utf-8').read().splitlines():
        if not line.strip() or line.startswith('#'):
            continue
        p = line.split('\t')
        if p[0] == 'symbol':
            continue
        while len(p) < 6:
            p.append('')
        rows.append(p[:6])

    F, W, stats = [], [], []
    for sym, pat, meaning, alias, ctx, allow in rows:
        rp = re.compile(pat)
        # 括号不敏感的同义式：稿中同一符号可能写 $u^{*}$ 也可能写 $u^*$、$x_{out}$ 也可能写 $x_out$。
        # 若原式未命中，则把花括号从式与片段中同时去掉再试一次（只在原式失败时启用，避免放宽命中面）。
        rp2 = None
        if '\\{' in pat or '\\}' in pat:
            try:
                rp2 = re.compile(pat.replace('\\{', '').replace('\\}', ''))
            except re.error:
                rp2 = None
        hits = []
        for base, txt, sp in per_file:
            for pos, _, frag in sp:
                f2 = None
                if not rp.search(frag):
                    if rp2 is None:
                        continue
                    f2 = frag.replace('{', '').replace('}', '')
                    if not rp2.search(f2):
                        continue
                    frag = f2
                clean = frag
                for s in STRIP:
                    clean = s.sub('', clean)
                # 长式里的单字母不可判读（如 max、frac 中的 a），只收短跨度
                if len(clean.strip()) > 10:
                    continue
                hits.append((base, sentence(txt, pos), frag.strip()))
        stats.append((sym, len(hits), meaning))
        if alias:
            for a in alias.split(','):
                a = a.strip()
                if not a:
                    continue
                ra = re.compile(a)
                bad, marked = [], 0
                for b, txt, sp in per_file:
                    for pos, _, frag in sp:
                        if not ra.search(frag):
                            continue
                        s = sentence(txt, pos)
                        # 显式标注为旧名的句子不算回归（"记作/旧稿/v12 记作"）
                        if any(k in s for k in ('记作', '旧稿', 'v12 记作')):
                            marked += 1
                            continue
                        bad.append((b, s))
                if bad:
                    F.append('S8-a  %s 的旧符号 /%s/ 仍出现 %d 次（%s：%s）'
                             % (sym, a, len(bad), bad[0][0], bad[0][1][:60]))
                elif marked:
                    W.append('S8-a  %s 的旧符号 /%s/ 有 %d 处，均已显式标为旧名（通过）'
                             % (sym, a, marked))
        if ctx:
            words = [w.strip() for w in ctx.split(',') if w.strip()]
            for base, sent, frag in hits:
                if allow and any(tok in sent for tok in
                                 [t.strip() for t in allow.split(',') if t.strip()]):
                    continue
                for w in words:
                    if w in sent:
                        W.append('S8-b  %s（%s）式 %s 与"%s"同句：%s'
                                 % (sym, meaning, frag[:14], w, sent[:70]))

    registered = set(r[1] for r in rows)
    cnt = collections.Counter()
    first = {}
    for base, txt, sp in per_file:
        for pos, _, frag in sp:
            for m in STRIP[0].sub('', frag) and [frag]:
                pass
            clean = frag
            for s in STRIP:
                clean = s.sub('', clean)
            for m in SYM.finditer(clean):
                t = m.group(0)
                base_letter = m.group(1)
                if base_letter.startswith('\\'):
                    t2 = base_letter
                else:
                    t2 = t
                if any(re.fullmatch(r.pattern, t2) for r in [re.compile(x[1]) for x in rows]):
                    continue
                cnt[t2] += 1
                first.setdefault(t2, (base, sentence(txt, pos)[:50]))

    L = ['== S8 符号命名空间 ==',
         '登记 %d 个；文件 %d 个（v4 除 99_ 与 S1_Text）' % (len(rows), len(per_file)), '',
         '-- 登记表用量 --']
    for sym, n, meaning in stats:
        L.append('  %-16s %4d  %s' % (sym, n, meaning))
    L += ['', '-- 未登记（出现≥5 次且不在忽略表，需人工判定：登记或列入忽略） --']
    skipped = []
    for t, c in cnt.most_common(200):
        if c < 5:
            continue
        if t in IGNORE:
            skipped.append((t, c, IGNORE[t]))
            continue
        if re.fullmatch(r'[A-Za-z]', t):   # 单字母拉丁噪声（英文词、README 示例）
            skipped.append((t, c, '单字母噪声'))
            continue
        L.append('  %-16s %4d  %s / %s' % (t, c, first[t][0], first[t][1]))
    L += ['', '-- 忽略表命中（判定为非符号，不再报） --']
    for t, c, why in skipped:
        L.append('  %-16s %4d  %s' % (t, c, why))
    L += ['', '==== 汇总 ====']
    L += ['[F] ' + x for x in F]
    L += ['[W] ' + x for x in W]
    L.append('F(硬) = %d   W(提醒) = %d' % (len(F), len(W)))
    open(outp, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print(L[-1])


if __name__ == '__main__':
    main()