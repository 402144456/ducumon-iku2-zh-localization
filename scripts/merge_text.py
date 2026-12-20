# -*- coding: utf-8 -*-
"""把起航汉化组《宝可梦 X》的文本 JSON 合并进 Iku 2 的文本 JSON。

用法：
    python merge_text.py <iku2_text_dir> <qx_text_dir> <out_dir>

- iku2_text_dir：PCTRGen6Tools export-text 对 Iku 2 导出的目录（a\0\7\2\0000.json ...）
- qx_text_dir  ：起航 X 导出目录（同样结构）
- out_dir      ：合并结果（给 import-text 用）

规则：按同相对路径、按行号，把 Iku 2 每行的 translation 换成起航的中文。
起航在部分文件末尾多一行 "Ver. 1.5 21/9/6"，按 Iku 2 的行数截断即可对齐。
"""
import json
import os
import sys

if len(sys.argv) < 4:
    print(__doc__)
    sys.exit(1)

A, B, OUT = sys.argv[1], sys.argv[2], sys.argv[3]

n = 0
missing = 0
shorter = 0

for dp, dn, fn in os.walk(A):
    for f in fn:
        if not f.endswith('.json'):
            continue
        p = os.path.join(dp, f)
        rel = os.path.relpath(p, A)
        q = os.path.join(B, rel)
        ja = json.load(open(p, encoding='utf-8'))
        if not os.path.exists(q):
            missing += 1
            continue
        cn = json.load(open(q, encoding='utf-8'))
        if len(cn) < len(ja):
            shorter += 1
        out = []
        for i, it in enumerate(ja):
            z = cn[i].get('translation') if i < len(cn) else None
            out.append({
                'index': it['index'],
                'key': it['key'],
                'original': it.get('original'),
                'translation': z if z is not None else it.get('translation'),
                'trash': False,          # 全部写回，不要 trash
            })
        op = os.path.join(OUT, rel)
        os.makedirs(os.path.dirname(op), exist_ok=True)
        json.dump(out, open(op, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        n += 1

print('done', n, 'missing', missing, 'cn_shorter', shorter)
