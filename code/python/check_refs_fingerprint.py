# -*- coding: utf-8 -*-
"""check_refs_fingerprint.py —— 题录指纹门禁（防"撞键静默改写题录"）

存在理由：
    build_plos.py 对同一个 key 取"最长题录"（cit = max(cand, key=len)）。
    因此若有人给一个**已被占用**的键追加一条更长的新题录，不会报错，
    而是把旧文献的题录覆盖掉；编号不变、refs 计数不变、其余门禁全绿。
    2026-12-15 真实发生过一次（n64/n65 撞键），全靠人工翻 refs_map 才发现。

本门禁做什么：
    1) 对照基线快照 refs_fingerprint.tsv，逐键比对题录指纹。
       任何键的题录变了 → F（硬失败），并打印旧/新题录前 60 字。
    2) 新出现的键 → W（提醒：新增引用属正常，但要求显式登记）。
    3) 消失的键 → F（删文献不该悄无声息）。
    4) 一条题录挂在两个键下（同文两号）→ W。

用法：
    python check_refs_fingerprint.py                      # 检查
    python check_refs_fingerprint.py --update             # 认可当前状态，重写基线
    python check_refs_fingerprint.py --update n70         # 只把指定新键并入基线
退出码：F 有则 1，否则 0。
"""
import hashlib
import io
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
_UP = os.path.dirname(os.path.dirname(_HERE))
# 稿件根：取含 v5_plos 的那一级（脚本可能在稿件目录的 py\ 下，也可能在仓库的 code\python\ 下）
ROOT = os.environ.get("PSC_ROOT") or (_UP if os.path.isdir(os.path.join(_UP, "v5_plos")) else os.path.dirname(_UP))
_BRO = os.path.dirname(ROOT)
SOURCES = [
    os.path.join(_BRO, 'v12_paper2', 'refs', '_paper2_refs_resolved.tsv'),
    os.path.join(_BRO, 'v12_paper2', 'refs', '_paper2_refs.tsv'),
    os.path.join(ROOT, 'refs', 'paper2_refs_new_20261212.tsv'),
    os.path.join(ROOT, 'refs', 'paper2_refs_cited.tsv'),
]
SNAP = os.path.join(ROOT, 'v5_plos', 'refs', 'refs_fingerprint.tsv')


def norm(s):
    return ' '.join(s.split())


def fp(s):
    return hashlib.sha256(norm(s).encode('utf-8')).hexdigest()[:12]


def load_db():
    """与 build_plos.py 同规则：同一 key 取最长题录。"""
    db = {}
    src_of = {}
    for src in SOURCES:
        if not os.path.exists(src):
            continue
        for ln in io.open(src, encoding='utf-8', errors='replace').read().splitlines():
            if not ln.strip():
                continue
            parts = ln.split('\t')
            if len(parts) < 2:
                continue
            k = parts[0].strip()
            if k.lower() in ('paper2_key', 'key', 'c_key'):
                continue
            cand = [p.strip() for p in parts[1:] if len(p.strip()) > 20]
            cit = max(cand, key=len) if cand else ''
            if cit and (k not in db or len(cit) > len(db[k])):
                db[k] = cit
                src_of[k] = os.path.basename(src)
    return db, src_of


def load_snap():
    snap = {}
    if not os.path.exists(SNAP):
        return snap
    for ln in io.open(SNAP, encoding='utf-8').read().splitlines():
        if not ln.strip() or ln.startswith('key\t'):
            continue
        p = ln.split('\t')
        if len(p) >= 2:
            snap[p[0]] = p[1]
    return snap


def write_snap(db, extra_keys=()):
    keys = set(db) | set(extra_keys)
    lines = ['key\tfingerprint\tcitation_60']
    for k in sorted(keys):
        lines.append('%s\t%s\t%s' % (k, fp(db[k]), norm(db[k])[:60])) if k in db else None
    os.makedirs(os.path.dirname(SNAP), exist_ok=True)
    io.open(SNAP, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    print('基线已写入 %s（%d 键）' % (SNAP, len(lines) - 1))


def main():
    argv = sys.argv[1:]
    db, src_of = load_db()
    if '--update' in argv:
        write_snap(db)
        return 0

    snap = load_snap()
    if not snap:
        print('[F] 基线快照不存在：%s' % SNAP)
        print('    首次使用请先跑：python check_refs_fingerprint.py --update')
        return 1

    F, W = [], []
    for k in sorted(db):
        if k not in snap:
            W.append('[W] 新键 %s（%s）：%s' % (k, src_of.get(k, '?'), norm(db[k])[:70]))
        elif fp(db[k]) != snap[k]:
            F.append('[F] 题录被改写 %s（%s）\n      新：%s' % (k, src_of.get(k, '?'), norm(db[k])[:90]))
    for k in sorted(snap):
        if k not in db:
            F.append('[F] 键消失 %s（基线有、当前库里没有；若是故意删除，请 --update）' % k)

    # 同文两号
    seen = {}
    for k, cit in db.items():
        h = fp(cit)
        if h in seen and seen[h] != k:
            W.append('[W] 同一条题录挂在两个键下：%s / %s' % (seen[h], k))
        seen.setdefault(h, k)

    for x in F:
        print(x)
    for x in W:
        print(x)
    print('\n键数 %d；F(硬) = %d   W(提醒) = %d' % (len(db), len(F), len(W)))
    return 1 if F else 0


if __name__ == '__main__':
    sys.exit(main())