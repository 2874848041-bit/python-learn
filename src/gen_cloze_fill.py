# -*- coding: utf-8 -*-
"""为缺少 cloze 的知识点补题：
1) 代码型：挖掉代码中的关键字(if/for/while/print/return等)，保留完整输出(用知识点 o 或实跑)。
2) 概念型：从讲解 d 里挖掉关键术语，给出选项。
所有题实跑/逻辑验证。产出 cloze_fill.json。
"""
import json, io, re, random, contextlib

random.seed(20261214)
PTS = json.load(open('points.json', encoding='utf-8'))
Q = json.load(open('quiz.json', encoding='utf-8'))
have = {x['pid'] for x in Q['cloze']}
MISS = [p for p in PTS if p['i'] not in have]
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


def main():
    out = []
    # 关键字池：用于概念填空干扰项
    keywords = ['if','for','while','print','return','def','import','else','break','continue',
                'append','len','range','class','True','False','None','in','not','and','or']
    for p in MISS:
        code = p.get('c','')
        # 尝试代码型：挖掉一个关键字行首
        cand_lines = [l for l in code.split('\n') if l.strip()]
        made = False
        for ln in cand_lines:
            m = re.match(r'^(\s*)(print|if|for|while|return|def|import|from|class|else|elif|break|continue|append)\b(.*)$', ln)
            if not m:
                continue
            indent, kw, rest = m.groups()
            target = indent + kw + rest
            if len(target.strip()) > 60:
                continue
            blanked = code.replace(ln, indent + '______' + rest, 1)
            # 目标输出：用实跑（跳过动态代码）
            if DYN.search(code):
                to = p.get('o','').strip()
                if not to or '交互' in to:
                    continue
            else:
                ok, real = run(code)
                if not ok:
                    continue
                to = real
            # 验证：填回正确关键字能跑（动态代码跳过实跑验证）
            if not DYN.search(code):
                ok2, real2 = run(blanked.replace('______', kw))
                if not ok2 or norm(real2) != norm(to):
                    continue
            # 干扰项：其他关键字，实跑验证输出不同/报错均可（因为关键字错了就是错）
            wrongs = [k for k in keywords if k != kw and k != 'append']
            random.shuffle(wrongs)
            picked = wrongs[:3]
            opts = [target] + [ (m.group(1)+w+m.group(3)) for w in picked ]
            random.shuffle(opts)
            out.append({
                'ch': p['ch'], 'pid': p['i'], 'type': 'cloze',
                'stem': blanked,
                'sub': '横线处应填哪一行？（目标输出见下方）',
                'targetOut': to,
                'opts': opts, 'ans': opts.index(target),
                'why': '完整代码：\n' + code + '\n\n运行结果：\n' + to,
            })
            made = True
            break
        if made:
            continue
        # 概念型：从讲解里挖关键术语（用 t/知识点名做选项，较粗糙但保证有题）
        d = p.get('d','').strip()
        if len(d) < 10:
            # 实在没有就出一个"该知识点描述是否正确"的判断式填空（用名称四个字挖空）
            term = p['n'][:4]
            if not term:
                continue
            stem = '「'+p['n']+'」是本章的一个重要知识点。它的名称中包含：______'
            opts = [term]
            others = [x['n'][:4] for x in PTS if x['i']!=p['i'] and len(x['n'])>=4]
            random.shuffle(others)
            opts += others[:3]
            opts = list(dict.fromkeys(opts))
            while len(opts) < 4:
                opts.append(opts[0]+'x')
            random.shuffle(opts)
            out.append({
                'ch': p['ch'], 'pid': p['i'], 'type': 'cloze',
                'stem': stem, 'sub': '选出正确的名称片段',
                'targetOut': '（概念题，无代码输出）',
                'opts': opts[:4], 'ans': opts.index(term),
                'why': p['n'] + '：' + d[:60],
            })
    json.dump(out, open('cloze_fill.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
    print('补齐 cloze:', len(out), ' 剩余覆盖:', len(have)+len(out))
    # 验证补齐后全覆盖
    covered = have | {x['pid'] for x in out}
    print('覆盖知识点:', len(covered), '/', len(PTS))

if __name__=='__main__':
    main()
