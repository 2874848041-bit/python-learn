# -*- coding: utf-8 -*-
"""知识点数据后处理：修复丢失的缩进、校正输出标注、标记不可用代码。
在 gen_points.py 生成 points.json 后调用。"""
import io, contextlib, ast

OPENERS = ('if ', 'elif ', 'else:', 'for ', 'while ', 'def ', 'class ',
           'try:', 'except', 'finally:', 'with ')


def reindent(code):
    raw = [l.rstrip() for l in code.split('\n') if l.strip()]
    out, level = [], 0
    for line in raw:
        s = line.strip()
        if s.startswith(('elif ', 'else:', 'except', 'finally:')):
            level = max(0, level - 1)
        out.append('    ' * level + s)
        if s.endswith(':'):
            level += 1
    return '\n'.join(out)


def run(code):
    """返回 (成功?, 输出 或 错误说明)"""
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            exec(compile(code, '<c>', 'exec'), {})
        return True, buf.getvalue().rstrip('\n')
    except Exception as e:
        return False, type(e).__name__ + ': ' + str(e)


def expand_inline_blocks(code):
    """把 `if x: stmt` / `else: stmt` 这种单行块展开成两行，便于 reindent 正确处理。"""
    import re
    out = []
    for line in code.split('\n'):
        m = re.match(r'^(\s*)(if|elif|else|for|while|try|except|finally|with)\b(.*?):\s*(\S.*)$', line.strip())
        if m:
            head, stmt = m.group(1) + m.group(2) + m.group(3) + ':', m.group(4)
            out.append(head)
            out.append(stmt)
        else:
            out.append(line)
    return '\n'.join(out)


def postprocess(pts):
    """就地修复：
    - 语法错的代码尝试 reindent
    - 能跑通的：把 out 校正为真实输出
    - 跑不通的（文件/input/特殊）：保留代码但确保是语法可读的（reindent 后），out 标为说明文字
    返回统计。"""
    stat = {'fixed_indent': 0, 'out_corrected': 0, 'unrunnable': 0}
    for p in pts:
        code = p.get('c', '')
        # 1) 语法检查
        try:
            ast.parse(code)
        except SyntaxError:
            # 先展开写在一行的 if x: stmt，再重新缩进
            code = expand_inline_blocks(code)
            fixed = reindent(code)
            try:
                ast.parse(fixed)
                p['c'] = fixed
                stat['fixed_indent'] += 1
            except SyntaxError:
                # 实在修不好，保留原样但加一行说明
                p['c'] = fixed
                stat['unrunnable'] = stat.get('unrunnable', 0) + 1
                continue
                # 2) 能跑通的：校正输出
        # 跳过需要 input/open 的题（无法安全执行）
        if 'input(' in p['c'] or 'open(' in p['c']:
            stat['unrunnable'] += 1
            continue
        ok, result = run(p['c'])
        if ok:
            if result != p.get('o', '').strip().rstrip('\n'):
                p['o'] = result if result else '(无输出)'
                stat['out_corrected'] += 1
        else:
            stat['unrunnable'] += 1
    return stat


if __name__ == '__main__':
    import json
    pts = json.load(open('points.json', encoding='utf-8'))
    s = postprocess(pts)
    print('后处理统计:', s)
    # 语法错误剩余
    bad = 0
    for p in pts:
        try:
            ast.parse(p['c'])
        except SyntaxError:
            bad += 1
    print('仍语法错:', bad)
    json.dump(pts, open('points.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
