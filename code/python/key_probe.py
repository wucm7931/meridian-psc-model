# -*- coding: utf-8 -*-
"""检查引用键是否已被占用 / 是否与既有题录冲突。

用途：新增引用前先跑一次，避免"撞键"。撞键的后果不是报错而是**静默**：
build_plos.py 对同一 key 取"最长题录"，撞键会把已有文献的题录替换掉，
编号不变、门禁全绿，只有翻 refs_map 才看得见。

用法：
    python key_probe.py n68 n69
    python key_probe.py --list n       # 列出所有以 n 开头的已占用键
"""
import io, os, sys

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


def load():
    db = {}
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
            cit = max([p.strip() for p in parts[1:] if len(p.strip()) > 20] or [''], key=len)
            if k not in db or len(cit) > len(db[k]):
                db[k] = (cit, os.path.basename(src))
    return db


def main():
    db = load()
    args = sys.argv[1:]
    if not args:
        print('用法: key_probe.py <key> [<key> ...]   或   key_probe.py --list <前缀>')
        return
    if args[0] == '--list':
        pre = args[1] if len(args) > 1 else ''
        for k in sorted(db):
            if k.startswith(pre):
                print(k, '|', db[k][0][:80])
        print('共', sum(1 for k in db if k.startswith(pre)))
        return
    bad = 0
    for k in args:
        if k in db:
            bad += 1
            print('[占用]', k, '→', db[k][1], '|', db[k][0][:100])
        else:
            print('[空闲]', k)
    print('占用 %d / %d；占用数必须为 0 才能新增' % (bad, len(args)))


if __name__ == '__main__':
    main()