# -*- coding: utf-8 -*-
"""实战题库 v2：从知识点派生大量 L1/L2/L3 题目，每道题实跑验证输出正确、干扰项唯一。
产出 practice_bank.json，供 build.py 合并进 quiz.json 的 levels / program。
"""
import json, subprocess, sys, os, tempfile, re, random

random.seed(20261213)
PTS = json.load(open('points.json', encoding='utf-8'))
CH_NAMES = {
    1: '第一印象', 2: '数据类型', 3: '运算与表达式', 4: '条件判断', 5: '循环',
    6: '列表', 7: '字典与集合', 8: '字符串进阶', 9: '函数', 10: '文件与异常',
    11: '面向对象入门', 12: '常用标准库', 13: '综合小项目',
}
TMP = tempfile.mkdtemp(prefix='practice_')

# 动态/交互类代码不用于派生选择题（无法稳定实跑比对）
DYN = re.compile(r'\b(input|random|shuffle|randint|choice|datetime|now|today|time|sleep|open|os\.|Path|requests|urllib|uuid|exit)\b')


def run(code, stdin=''):
    """实跑代码，返回 (ok, stdout)。ok=False 表示语法/运行错误。"""
    try:
        p = subprocess.run([sys.executable, '-I', '-c', code], cwd=TMP,
                           capture_output=True, text=True, encoding='utf-8',
                           errors='replace', timeout=5, input=stdin)
        return (p.returncode == 0, p.stdout.rstrip('\n'))
    except subprocess.TimeoutExpired:
        return (False, '')


def norm(s):
    return '\n'.join(l.rstrip() for l in str(s).replace('\r\n', '\n').split('\n')).strip()


def clean_lines(code):
    return [l for l in code.split('\n') if l.strip() and not l.strip().startswith('#')]


def collect_snippets():
    """从每个知识点收集可稳定实跑、输出非空的代码片段（主代码 + 例句）。"""
    pool = {}
    for p in PTS:
        snips = []
        cands = [(p.get('c', ''), p.get('o', ''))]
        for e in p.get('ex', []):
            if len(e) >= 2:
                cands.append((e[0], e[1]))
        for code, declared_out in cands:
            if not code or not code.strip():
                continue
            if DYN.search(code) or '交互' in str(declared_out):
                continue
            lines = clean_lines(code)
            if not (1 <= len(lines) <= 8):
                continue
            ok, real = run(code)
            if not ok:
                continue
            # 输出为空的跳过（填空题/照着敲都需要可见输出才有意义）
            if not real.strip():
                continue
            snips.append({'code': norm(code), 'out': real, 'lines': len(lines)})
        # 去重
        seen = set(); uniq = []
        for s in snips:
            if s['code'] not in seen:
                seen.add(s['code']); uniq.append(s)
        pool[p['i']] = uniq
    return pool


def build_l1_l2(pool):
    """从每个知识点的可跑代码片段生成 L1/L2 题。"""
    by_ch = {c: {'L1': [], 'L2': []} for c in CH_NAMES}
    for p in PTS:
        snips = pool.get(p['i'], [])
        if not snips:
            continue
        name = p['n']
        # L1：照着敲，取该知识点最多 2 个不同片段
        for s in snips[:2]:
            by_ch[p['ch']]['L1'].append({
                'code': s['code'], 'out': s['out'], 'name': name,
            })
        # L2：补填空。对片段的每一行尝试挖空，验证唯一性后收录（每知识点最多 2 题）
        l2_count = 0
        for s in snips:
            if l2_count >= 2:
                break
            lines = s['code'].split('\n')
            for idx in range(len(lines) - 1, -1, -1):
                target = lines[idx]
                if not (4 <= len(target.strip()) <= 55):
                    continue
                if target.strip().startswith('#'):
                    continue
                blanked = '\n'.join(lines[:idx] + ['______'] + lines[idx + 1:])
                if '______' not in blanked:
                    continue
                # 干扰项：从其他知识点的代码行里取同类（同为/非 print 行）且实跑后输出不同的
                # 先建立全局候选行索引（一次性），再随机抽样验证，避免重复实跑
                wrongs = []
                want_print = target.strip().startswith('print')
                candidates = [c for c in GLOBAL_LINES
                              if 4 <= len(c) <= 55 and c != target.strip()
                              and c.startswith('print') == want_print]
                random.shuffle(candidates)
                for cand in candidates[:40]:
                    test_code = '\n'.join(lines[:idx] + [cand] + lines[idx + 1:])
                    ok, out = run(test_code)
                    if not ok:
                        continue  # 干扰项要能跑，避免"明显报错"被秒排除
                    if norm(out) != norm(s['out']) and cand not in wrongs:
                        wrongs.append(cand)
                    if len(wrongs) >= 3:
                        break
                if len(wrongs) < 2:
                    continue
                # 验证正确答案填入后输出==目标
                ok, out = run(blanked.replace('______', target))
                if not ok or norm(out) != norm(s['out']):
                    continue
                by_ch[p['ch']]['L2'].append({
                    'code': blanked, 'ans': target, 'out': s['out'], 'name': name,
                    'tip': p.get('t') or ('考察：' + name),
                    'wrongs': wrongs[:3],
                })
                l2_count += 1
    return by_ch


def main():
    print('收集可跑代码片段...')
    pool = collect_snippets()
    total = sum(len(v) for v in pool.values())
    print('可稳定实跑片段总数:', total, ' 覆盖知识点:', sum(1 for v in pool.values() if v))

    # 全局候选代码行索引（去重），用于 L2 干扰项抽样
    global GLOBAL_LINES
    gset = set()
    for snips in pool.values():
        for s in snips:
            for ln in s['code'].split('\n'):
                st = ln.strip()
                if st:
                    gset.add(st)
    GLOBAL_LINES = sorted(gset)
    print('全局候选代码行:', len(GLOBAL_LINES))

    print('生成 L1/L2...')
    by_ch = build_l1_l2(pool)
    levels = []
    for ch in sorted(CH_NAMES):
        levels.append({
            'ch': ch,
            'L1': by_ch[ch]['L1'],
            'L2': by_ch[ch]['L2'],
            'L3': [],  # 稍后从现有 program 继承 + 补充
        })
        print('  第%2d章 %s: L1=%d L2=%d' % (ch, CH_NAMES[ch], len(by_ch[ch]['L1']), len(by_ch[ch]['L2'])))

    out = {'levels': levels, 'pool_stats': {'snippets': total}}
    json.dump(out, open('practice_bank.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('已写出 practice_bank.json')


if __name__ == '__main__':
    main()
