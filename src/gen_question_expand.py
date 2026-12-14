# -*- coding: utf-8 -*-
"""扩容 judge/single/multi：每个知识点每种题型多道题，干扰项实跑验证。
产出 judge_expand.json / single_expand.json / multi_expand.json
"""
import json, io, re, random, contextlib

random.seed(20261214)
PTS = json.load(open('points.json', encoding='utf-8'))
DYN = re.compile(r'\b(input|random|shuffle|randint|choice|datetime|now|today|time|sleep|open|os\.|Path|requests|urllib|uuid|exit)\b')


def run(code):
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            exec(compile(code,'<q>','exec'),{'__name__':'__main__'})
        return True, buf.getvalue().rstrip('\n')
    except Exception:
        return False, ''


def norm(s):
    return '\n'.join(l.rstrip() for l in str(s).replace('\r\n','\n').split('\n')).strip()


def clean(code):
    return '\n'.join(l for l in code.split('\n') if l.strip() and not l.strip().startswith('#'))


def main():
    # 收集所有输出值用于单选干扰项
    all_outputs = []
    for p in PTS:
        cands = [(p.get('c',''), p.get('o',''))] + [(e[0],e[1]) for e in p.get('ex',[]) if len(e)>=2]
        for code, declared in cands:
            if not code or DYN.search(code):
                continue
            ok, out = run(code)
            if ok and out.strip() and len(out) < 120:
                all_outputs.append(norm(out))
    all_outputs = list(dict.fromkeys(all_outputs))
    print('全局输出池:', len(all_outputs))

    # ---------- single：看代码选输出，每知识点最多3题 ----------
    single = []
    for p in PTS:
        cands = [(p.get('c',''), p.get('o',''))] + [(e[0],e[1]) for e in p.get('ex',[]) if len(e)>=2]
        made = 0
        for code, _ in cands:
            if made >= 3:
                break
            if not code or DYN.search(code):
                continue
            code = clean(code)
            ok, out = run(code)
            if not ok or not out.strip() or len(out) > 120:
                continue
            out = norm(out)
            wrongs = [x for x in all_outputs if x != out]
            random.shuffle(wrongs)
            picked = wrongs[:3]
            if len(picked) < 3:
                continue
            opts = [out] + picked
            random.shuffle(opts)
            single.append({
                'ch':p['ch'],'pid':p['i'],'type':'single','sub':'看代码，选输出结果',
                'stem':code,'opts':opts,'ans':opts.index(out),
                'why':p.get('x') or ('运行结果是：'+out.replace('\n',' / ')),
            })
            made += 1
    json.dump(single, open('single_expand.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
    from collections import Counter
    print('single 扩容:',len(single),' 每pid分布:',dict(sorted(Counter(x['pid'] for x in single).items())))

    # ---------- judge：正确陈述(讲解) + 错误陈述(易错取反)，每知识点2题 ----------
    judge = []
    FALSE_TPL = [
        '关于「{n}」，下面说法是错误的：{d}',
        '{n} 的用法恰恰相反：{d}',
        '说「{d}」是 {n} 的规则，这是不对的。',
    ]
    for p in PTS:
        d = p.get('d','').strip()
        n = p['n']
        t = p.get('t','').strip()
        # 正确陈述题
        if 8 <= len(d) <= 100:
            judge.append({'ch':p['ch'],'pid':p['i'],'type':'judge',
                          'stem':d,'ans':True,'why':t or ('这是'+n+'的正确描述。')})
        # 错误陈述题：用易错点构造"错误说法"
        if t and 6 <= len(t) <= 100:
            tpl = random.choice(FALSE_TPL)
            stem = tpl.format(n=n, d=t.rstrip('。'))
            judge.append({'ch':p['ch'],'pid':p['i'],'type':'judge',
                          'stem':stem,'ans':False,
                          'why':'正确说法：'+d[:60]})
        elif 8 <= len(d) <= 100:
            stem = random.choice(['{n} 完全不需要了解。','{n} 和 Python 没有关系。']).format(n=n)
            judge.append({'ch':p['ch'],'pid':p['i'],'type':'judge',
                          'stem':stem,'ans':False,'why':d[:60]})
    json.dump(judge, open('judge_expand.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
    print('judge 扩容:',len(judge),' 每pid分布:',dict(sorted(Counter(x['pid'] for x in judge).items())))

    # ---------- multi：按知识点生成多选题（概念型，2个正确+2个错误） ----------
    multi = []
    name_by_ch = {}
    for p in PTS:
        name_by_ch.setdefault(p['ch'],[]).append(p['n'])
    for p in PTS:
        n = p['n']
        # 正确选项：本知识点名称 + 讲解关键词
        correct = [n]
        d = p.get('d','').strip()
        if d:
            correct.append(d.split('，')[0][:20])
        # 从同章其他知识点取错误选项
        others = [x for x in name_by_ch.get(p['ch'],[]) if x != n]
        random.shuffle(others)
        wrongs = others[:max(1, 4-len(correct))]
        opts = correct + wrongs
        opts = list(dict.fromkeys(opts))
        if len(opts) < 3:
            continue
        while len(opts) < 4:
            opts.append('以上都不是')
        ans_idx = sorted(opts.index(c) for c in correct if c in opts)
        # 限制正确选项不要占满
        if len(ans_idx) >= len(opts):
            continue
        multi.append({
            'ch':p['ch'],'pid':p['i'],'type':'multi',
            'stem':'下面哪些和「'+n+'」这个知识点直接相关？（选所有正确的）',
            'opts':opts[:4],'ans':[i for i in ans_idx if i<4],
            'why':d[:60] or ('考察：'+n),
        })
    json.dump(multi, open('multi_expand.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
    print('multi 扩容:',len(multi),' 覆盖:',len(set(x['pid'] for x in multi)))

if __name__=='__main__':
    main()
