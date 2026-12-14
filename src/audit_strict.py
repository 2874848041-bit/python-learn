# -*- coding: utf-8 -*-
"""严格审计：把之前没覆盖的洞补上。
1. 试卷（13 套 169 题）从未被 verify_bank 验证过
2. 单选题里「答案是 (无输出)」的题被 verify_bank 直接跳过 —— 里面可能藏着缩进坏题
3. 重点识别 RecursionError（函数调用被缩进进函数体 → 无限递归 → 题面写"无输出"）
"""
import json, io, re, contextlib, sys

Q = json.load(open('quiz.json', encoding='utf-8'))
DYN = re.compile(r'\b(input\(|random\.|shuffle|randint|choice|datetime|now\(|today|time\.|sleep|open\(|os\.|Path|requests|urllib|uuid|exit\()')


def run(code, stdin=''):
    """返回 (状态, 输出)。状态: ok / RecursionError / 其它异常名"""
    buf = io.StringIO()
    old = sys.stdin
    sys.setrecursionlimit(300)
    try:
        sys.stdin = io.StringIO(stdin)
        with contextlib.redirect_stdout(buf):
            exec(compile(code, '<q>', 'exec'), {'__name__': '__main__'})
        return 'ok', buf.getvalue().rstrip('\n')
    except RecursionError:
        return 'RecursionError', buf.getvalue().rstrip('\n')
    except Exception as e:
        return type(e).__name__, buf.getvalue().rstrip('\n')
    finally:
        sys.stdin = old


def norm(s):
    return '\n'.join(l.rstrip() for l in str(s).replace('\r\n', '\n').split('\n')).strip()


def is_noout(s):
    return norm(s) in ('(无输出)', '（无输出）', '')


problems = []
stats = {}

# ================= 1. 试卷全量 =================
print('========== 试卷审计 ==========')
for P in Q['papers']:
    ch = P['ch']
    for idx, it in enumerate(P['qs']):
        t = it['type']; q = it['q']
        tag = 'ch%d 第%d题(%s)' % (ch, idx + 1, t)
        stats[t] = stats.get(t, 0) + 1
        if t == 'judge':
            if not isinstance(q.get('ans'), bool):
                problems.append((tag, '判断题 ans 不是布尔', repr(q.get('ans'))))
            if not str(q.get('why', '')).strip():
                problems.append((tag, '缺解析', q.get('stem', '')[:30]))
        elif t == 'single':
            code = q.get('stem', ''); opts = q.get('opts', []); ans = q.get('ans', -1)
            if not (0 <= ans < len(opts)):
                problems.append((tag, 'ans 越界', '')); continue
            if q.get('sub') == '概念辨析（单选）' or DYN.search(code):
                continue
            st, out = run(code)
            if st == 'RecursionError':
                problems.append((tag, '无限递归(缩进坏题)', repr(code[:70])))
            elif st != 'ok':
                problems.append((tag, '代码跑不通:' + st, repr(code[:60])))
            elif norm(out) != norm(opts[ans]):
                problems.append((tag, '答案!=实际输出', '实际[%s] 选项[%s]' % (norm(out)[:30], norm(opts[ans])[:30])))
        elif t == 'multi':
            ans = q.get('ans')
            if not isinstance(ans, list) or not ans or any(not (0 <= a < len(q.get('opts', []))) for a in ans):
                problems.append((tag, '多选 ans 非法', repr(ans)))
        elif t == 'cloze':
            stem = q.get('stem', ''); opts = q.get('opts', []); ans = q.get('ans', -1)
            if '______' not in stem:
                problems.append((tag, '题干无空位', repr(stem[:40]))); continue
            if not (0 <= ans < len(opts)):
                problems.append((tag, 'ans 越界', '')); continue
            tgt = q.get('targetOut', '')
            code = stem.replace('______', opts[ans], 1)
            if DYN.search(code) or DYN.search(stem):
                if not tgt:
                    problems.append((tag, '动态题缺 targetOut', repr(stem[:40])))
                continue
            st, out = run(code)
            if st == 'RecursionError':
                problems.append((tag, '无限递归(缩进坏题)', repr(code[:70])))
            elif st != 'ok':
                problems.append((tag, '答案跑不通:' + st, repr(code[:60])))
            elif is_noout(tgt):
                problems.append((tag, '目标写"(无输出)"但需人工确认', '实际输出[%s]' % norm(out)[:30]))
            elif norm(out) != norm(tgt):
                problems.append((tag, '答案输出!=目标', '实际[%s] 目标[%s]' % (norm(out)[:30], norm(tgt)[:30])))
            else:
                # 干扰项唯一性
                for i, o in enumerate(opts):
                    if i == ans: continue
                    st2, out2 = run(stem.replace('______', o, 1))
                    if st2 == 'ok' and norm(out2) == norm(tgt):
                        problems.append((tag, '干扰项输出也等于目标', repr(o[:40])))
                        break
        elif t == 'program':
            tests = q.get('tests', [])
            if not tests:
                problems.append((tag, '编程题无测试点', q.get('stem', '')[:30]))
            for stdin, expected in tests:
                st, out = run(q.get('ans', ''), stdin)
                if st != 'ok':
                    problems.append((tag, '参考代码跑不通:' + st, q.get('stem', '')[:30])); break
                if norm(out) != norm(expected):
                    problems.append((tag, '参考代码输出!=测试点', '%s vs %s' % (norm(out)[:25], norm(expected)[:25]))); break
        else:
            problems.append((tag, '未知题型', t))
print('题型分布:', stats)

# ================= 2. 单选题里 ans=='(无输出)' =================
print()
print('========== 单选 (无输出) 专项 ==========')
noout = [x for x in Q['single'] if 0 <= x.get('ans', -1) < len(x.get('opts', []))
         and is_noout(x['opts'][x['ans']])]
print('共', len(noout), '题')
for x in noout:
    code = x['stem']
    if DYN.search(code):
        print('  [动态跳过]', repr(code[:50])); continue
    st, out = run(code)
    if st == 'ok' and norm(out) == '':
        continue  # 真的无输出，题面正确
    problems.append(('single pid%s' % x.get('pid'), '标称无输出但实际:' + st, repr(code[:70]) + ' 输出[' + norm(out)[:20] + ']'))

# ================= 3. cloze 目标为 (无输出) =================
print()
print('========== cloze 目标(无输出) 专项 ==========')
cn = [x for x in Q['cloze'] if is_noout(x.get('targetOut', ''))]
print('共', len(cn), '题')
for x in cn:
    code = x['stem'].replace('______', x['opts'][x['ans']], 1)
    if DYN.search(code):
        print('  [动态跳过]', repr(code[:50])); continue
    st, out = run(code)
    if st == 'ok' and norm(out) == '':
        continue
    problems.append(('cloze pid%s' % x.get('pid'), '标称无输出但实际:' + st, repr(code[:70]) + ' 输出[' + norm(out)[:20] + ']'))

# ================= 汇总 =================
print()
print('========== 问题汇总：%d 条 ==========' % len(problems))
for p in problems:
    print(' -', p[0], '|', p[1], '|', p[2])
