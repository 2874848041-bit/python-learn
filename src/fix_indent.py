# -*- coding: utf-8 -*-
"""修复知识点代码里丢失的缩进：基于冒号缩进规则的启发式重排，并用本地 Python 实跑校验。"""

KEYWORDS_OPEN = ('if ', 'elif ', 'else:', 'for ', 'while ', 'def ', 'class ',
                 'try:', 'except', 'finally:', 'with ')


def reindent(code):
    """把被拍平的代码按冒号规则重新缩进。输入每行顶格，输出带 4 空格缩进。"""
    raw = [l.rstrip() for l in code.split('\n') if l.strip()]
    out = []
    level = 0
    for line in raw:
        s = line.strip()
        # 这些行先回退一级（属于上一层块）
        if s.startswith(('elif ', 'else:', 'except', 'finally:')):
            level = max(0, level - 1)
        out.append('    ' * level + s)
        # 以冒号结尾的行，其后续内容缩进一级
        if s.endswith(':'):
            level += 1
    return '\n'.join(out)


def check_runs(code):
    """实跑代码，返回 (是否成功, 标准输出)"""
    import io, contextlib
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            exec(compile(code, '<c>', 'exec'), {})
        return True, buf.getvalue().rstrip('\n')
    except Exception as e:
        return False, type(e).__name__ + ': ' + str(e)


if __name__ == '__main__':
    import json, ast
    pts = json.load(open('points.json', encoding='utf-8'))
    fixed = 0
    still_bad = []
    for p in pts:
        c = p['c']
        try:
            ast.parse(c)
            continue  # 本来就对
        except SyntaxError:
            pass
        r = reindent(c)
        try:
            ast.parse(r)
            # 尝试运行验证（无 input / 无文件依赖的）
            ok, _ = check_runs(r)
            if ok:
                p['c'] = r
                fixed += 1
            else:
                still_bad.append((p['n'], '运行失败'))
        except SyntaxError as e:
            still_bad.append((p['n'], '仍语法错: ' + e.msg))
    print('修复成功:', fixed)
    print('仍有问题:', len(still_bad))
    for n, why in still_bad[:40]:
        print('  ', n, '-', why)
    json.dump(pts, open('points_fixed.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
