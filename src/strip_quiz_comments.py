# -*- coding: utf-8 -*-
"""去掉考核题目代码里的『行尾注释』（保留整行注释、保留字符串中的 #）。
只处理代码题；注释考点题（multi 合法写法）与判断题文字不碰。
用 tokenize 精确识别 COMMENT token。
"""
import json, io, tokenize, sys

QUIZ = 'quiz.json'
q = json.load(open(QUIZ, encoding='utf-8'))


def strip_trailing_comments(code):
    """仅删除行尾注释：# 之前该行有非空白代码才删；整行注释保留。字符串内 # 由 tokenize 排除。"""
    try:
        toks = list(tokenize.generate_tokens(io.StringIO(code + '\n').readline))
    except Exception:
        return code
    lines = code.split('\n')
    dels = []
    for t in toks:
        if t.type != tokenize.COMMENT:
            continue
        r = t.start[0] - 1
        if r >= len(lines):
            continue
        c0, c1 = t.start[1], t.end[1]
        line = lines[r]
        # 行尾注释判定：# 之前有非空白字符
        if not line[:c0].strip():
            continue  # 整行注释 → 保留
        while c0 > 0 and line[c0 - 1] in ' \t':
            c0 -= 1
        dels.append((r, c0, c1))
    if not dels:
        return code
    byrow = {}
    for r, c0, c1 in dels:
        byrow.setdefault(r, []).append((c0, c1))
    for r, spans in byrow.items():
        line = lines[r]
        for c0, c1 in sorted(spans, reverse=True):
            line = line[:c0] + line[c1:]
        lines[r] = line.rstrip()
    return '\n'.join(lines)


def is_comment_topic(x):
    stem = str(x.get('stem', ''))
    opts = x.get('opts', [])
    if '合法的注释' in stem or '注释写法' in stem:
        return True
    if any(isinstance(o, str) and o.strip().startswith('#') for o in opts):
        return True
    return False


changed = []
for kind in ['single', 'multi', 'cloze', 'program']:
    for x in q.get(kind, []):
        if is_comment_topic(x):
            continue
        # stem：代码题才处理；multi 题干多为文字，含合法注释判断已是考点跳过
        stem = x.get('stem', '')
        if stem and '#' in stem:
            ns = strip_trailing_comments(stem)
            if ns != stem:
                changed.append((kind, x.get('pid'), 'stem', stem[:60], ns[:60]))
                x['stem'] = ns
        # opts：tokenize 会排除字符串里的 #，安全
        opts = x.get('opts', [])
        if opts:
            newopts = [strip_trailing_comments(o) if isinstance(o, str) and '#' in o else o for o in opts]
            if newopts != opts:
                changed.append((kind, x.get('pid'), 'opts', str(opts)[:55], str(newopts)[:55]))
                x['opts'] = newopts

print('改动条目数:', len(changed))
for c in changed[:40]:
    print(' ', c[0], 'pid', c[1], c[2], '\n    旧:', repr(c[3]), '\n    新:', repr(c[4]))

if '--apply' in sys.argv:
    json.dump(q, open(QUIZ, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('已写回', QUIZ)
