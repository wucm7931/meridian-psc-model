# -*- coding: utf-8 -*-
"""run_gates.py —— 一条命令跑完整门禁套件，并给出可信的通过/失败判定。

为什么需要它：
    门禁有 13 个，argv 各不相同（有的要 v4、有的要 symbol_table.tsv、有的要 out.txt），
    手动逐个跑既慢又容易漏；更糟的是有几个脚本**总是返回 0**（只打印报告），
    靠 exit code 判断会把失败读成通过。本脚本按每个脚本自己的输出格式解析 F/W，
    并在"无法判定"时明确写出来，不冒充通过。

用法：
    python run_gates.py                # 重建稿件 + 全部门禁
    python run_gates.py --no-build     # 跳过重建（只跑门禁）
    python run_gates.py --only pipes xrefs
    python run_gates.py --list
退出码：有硬失败为 1，否则 0。
"""
import io
import os
import re
import subprocess
import sys
import time

_HERE = os.path.dirname(os.path.abspath(__file__))
_UP = os.path.dirname(os.path.dirname(_HERE))
# 稿件根：取含 v5_plos 的那一级（脚本可能在稿件目录的 py\ 下，也可能在仓库的 code\python\ 下）
ROOT = os.environ.get("PSC_ROOT") or (_UP if os.path.isdir(os.path.join(_UP, "v5_plos")) else os.path.dirname(_UP))
V4 = os.path.join(ROOT, 'v4')
V5 = os.path.join(ROOT, 'v5_plos')
MAN = os.path.join(V5, 'manuscript')
S1 = os.path.join(V5, 'S1_Text.md')
PY = os.path.join(ROOT, 'py')
SYM = os.path.join(PY, 'symbol_table.tsv')

# (短名, 脚本, argv, 类型)
# 类型：gate=可判负；report=只出报告，仅报告；build=前置重建
GATES = [
    ('build',   'build_plos.py',            [], 'build'),
    ('mainline', 'check_mainline.py',        [V4], 'gate'),
    ('nopy',    'check_nopy.py',            [MAN, S1], 'gate'),
    ('math',    'check_md_math_v3.py',       [V4, V5, MAN], 'gate'),
    ('pipes',   'check_pipes.py',            [V4, S1, '{OUT}'], 'gate'),
    ('xrefs',   'check_xrefs.py',            [V4, V5, '{OUT}'], 'gate'),
    ('units',   'check_units.py',            [SYM, V4, V5, '{OUT}'], 'gate'),
    ('symbols', 'check_symbols.py',          [V4, S1, SYM, '{OUT}'], 'gate'),
    ('eq',      'eq_checks.py',              [], 'gate'),
    ('audit',   'audit_strict.py',           [], 'gate'),
    ('refs',    'check_refs_fingerprint.py', [], 'gate'),
    ('ref_form', 'check_ref_form.py',        [], 'gate'),
    ('tables',  'check_tables.py',           [V4, S1, '{OUT}'], 'report'),
    ('abstract', 'check_abstract.py',        [V4, S1, '{OUT}'], 'report'),
    ('predict', 'score_predictions.py',      [os.path.join(V4, 'paper2_09_predictions.md'), '{OUT}'], 'report'),
]

PAT_F = [re.compile(r'F\(硬\)\s*=\s*(\d+)'),
         re.compile(r'F（硬失败）：\s*(\d+)'),
         re.compile(r'共\s*(\d+)\s*项未通过'),
         re.compile(r'(\d+)\s*file\(s\)\s*with\s*problems'),
         re.compile(r'失败\s*(\d+)\s*条')]
PAT_W = [re.compile(r'W\(提醒\)\s*=\s*(\d+)')]


def parse_counts(text):
    F = W = None
    for p in PAT_F:
        for m in p.finditer(text):
            v = int(m.group(1))
            F = v if F is None else max(F, v)
    for p in PAT_W:
        for m in p.finditer(text):
            v = int(m.group(1))
            W = v if W is None else max(W, v)
    if F is None:
        F = len([1 for ln in text.splitlines() if ln.strip().startswith('[F]')])
    return F, W


def problem_lines(text, limit=6):
    """只挑真正像"问题"的行；排除 '0 file(s) with problems'、'失败 0 条' 这类零值摘要。"""
    zero = re.compile(r'(\b0\s*file\(s\)\s*with\s*problems|失败\s*0\s*条|共\s*0\s*项未通过|F\(硬\)\s*=\s*0)')
    out = []
    for ln in text.splitlines():
        s = ln.strip()
        if not s or zero.search(s):
            continue
        if s.startswith('[F]') or s.startswith('[FAIL]') or 'FAIL' in s:
            out.append(s)
    return out[:limit]


def run(script, argv, logdir, tag):
    os.makedirs(logdir, exist_ok=True)
    out_path = os.path.join(logdir, tag + '_out.txt')
    args = [out_path if str(a) == '{OUT}' else str(a) for a in argv]
    cmd = [sys.executable, os.path.join(PY, script)] + args
    env = dict(os.environ)
    env['PYTHONIOENCODING'] = 'utf-8'
    t0 = time.time()
    r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8',
                       errors='replace', cwd=PY, env=env)
    dt = time.time() - t0
    text = (r.stdout or '') + (('\n[stderr]\n' + r.stderr) if r.stderr and r.stderr.strip() else '')
    io.open(os.path.join(logdir, tag + '.log'), 'w', encoding='utf-8').write(text)
    return r.returncode, text, dt


def main():
    argv = sys.argv[1:]
    if '--list' in argv:
        for g in GATES:
            print('%-10s %-28s %s' % (g[0], g[1], g[3]))
        return 0
    only = None
    if '--only' in argv:
        i = argv.index('--only')
        only = set(argv[i + 1:])
    no_build = '--no-build' in argv

    logdir = os.path.join(ROOT, '_gates', time.strftime('%Y%m%d_%H%M%S'))
    rows = []
    hard_fail = 0

    for tag, script, gargv, kind in GATES:
        if only and tag not in only:
            continue
        if tag == 'build' and (no_build or only):
            continue
        if not os.path.exists(os.path.join(PY, script)):
            rows.append((tag, '缺失', '缺失', '-', '脚本不存在'))
            if kind != 'report':
                hard_fail += 1
            continue
        code, text, dt = run(script, gargv, logdir, tag)
        F, W = parse_counts(text)
        if kind == 'build':
            m = re.search(r'refs=(\d+),\s*无题录=(\d+)', text)
            noent = re.search(r'NOENTRY:\s*(.*)', text)
            note = ''
            if m:
                note = 'refs=%s 缺题录=%s' % (m.group(1), m.group(2))
                if int(m.group(2)) > 0:
                    hard_fail += 1
                    note += ' [FAIL]'
            if noent and noent.group(1).strip():
                hard_fail += 1
                note += ' NOENTRY=%s' % noent.group(1).strip()[:40]
            if code != 0:
                hard_fail += 1
                note += ' exit=%d' % code
            rows.append((tag, str(code), '-', '%.1fs' % dt, note))
            if code != 0:
                print('[ABORT] 重建失败，后续门禁不应被相信；看 %s\\build.log' % logdir)
                break
            continue

        if kind == 'report':
            verdict = '报告型（仅报告）'
            rows.append((tag, str(code), '-', '%.1fs' % dt, verdict))
            continue

        Fs = '?' if F is None else str(F)
        Ws = '-' if W is None else str(W)
        if F is None:
            # 无法解析 F：只信 exit code，并明确标出"未判定"
            verdict = '未判定（脚本无 F 输出，仅按 exit）'
            if code != 0:
                hard_fail += 1
                verdict = 'exit=%d' % code
        elif F > 0 or code != 0:
            hard_fail += 1
            verdict = 'FAIL'
        else:
            verdict = 'ok' + ('（%d 提醒）' % W if W else '')
        rows.append((tag, str(code), Fs, '%.1fs' % dt, verdict))
        if verdict.startswith('FAIL') or verdict.startswith('exit='):
            for p in problem_lines(text):
                rows.append(('', '', '', '', '   ' + p[:150]))

    print('\n== 门禁汇总 ==')
    print('%-10s %-5s %-3s %-7s %s' % ('门禁', 'exit', 'F', '耗时', '结论'))
    for r in rows:
        print('%-10s %-5s %-3s %-7s %s' % r)
    print('\n日志目录：%s' % logdir)
    print('硬失败：%d' % hard_fail)
    return 1 if hard_fail else 0


if __name__ == '__main__':
    sys.exit(main())