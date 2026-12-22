# -*- coding: utf-8 -*-
"""check_nopy.py —— 稿件层面不许出现 .py 文件名。

规矩：正文与 S1 Text 只说「S1 Code」，不点名具体脚本；
「哪个数由哪个脚本算」的映射放在 S1 Code 的 README.txt（那里可以点名，也只有一份）。
本条门禁存在的理由：这条规矩靠人工记，历次改稿已复发过一次——改稿时顺手写了脚本名，
文字门禁（符号、单位、xref）都不管这件事。

用法：python check_nopy.py <目录或文件> [...]
判定：命中数 F（硬失败），0 为通过。代码围栏（```）内的内容不计（示例代码可以出现 .py）。
"""
import io
import os
import re
import sys

PAT = re.compile(r'[\w\-]+\.py\b')


def scan(path):
    hits = []
    files = []
    if os.path.isdir(path):
        for f in sorted(os.listdir(path)):
            if f.endswith('.md'):
                files.append(os.path.join(path, f))
    else:
        files.append(path)
    for f in files:
        raw = io.open(f, encoding='utf-8').read()
        body = re.sub(r'```.*?```', '', raw, flags=re.S)   # 去掉代码围栏
        for m in PAT.finditer(body):
            line = body.count('\n', 0, m.start()) + 1
            ctx = body[max(0, m.start() - 45):m.start() + 25].replace('\n', ' ')
            hits.append((os.path.basename(f), line, m.group(0), ctx))
    return hits


def main():
    targets = sys.argv[1:] or ['.']
    allhits = []
    for t in targets:
        allhits += scan(t)

    print('F（硬失败）：%d' % len(allhits))
    for f, line, tok, ctx in allhits:
        print('  [F] %s:%d  %s  | …%s…' % (f, line, tok, ctx.strip()))
    print('W（提示）：0')
    print('结果：%s' % ('PASS' if not allhits else 'FAIL'))
    return 1 if allhits else 0


if __name__ == '__main__':
    sys.exit(main())