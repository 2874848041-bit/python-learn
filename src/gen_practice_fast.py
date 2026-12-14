# -*- coding: utf-8 -*-
"""实战题库 v2（快速版）：单进程 exec 批量验证，从知识点派生 L1/L2 题。
每道题实跑验证：L1 输出==标注；L2 正确答案输出==目标、干扰项输出!=目标且能跑。
"""
import json, io, re, random, contextlib

random.seed(20261213)
PTS = json.load(open('points.json', encoding='utf-8'))
CH_NAMES = {1:'第一印象',2:'数据类型',3:'运算与表达式',4:'条件判断',5:'循环',6:'列表',
            7:'字典与集合',8:'字符串进阶',9:'函数',10:'文件与异常',11:'面向对象入门',
            12:'常用标准库',13:'综合小项目'}
DYN = re.compile(r'\b(input|random|shuffle|randint|choice|datetime|now|today|time|sleep|open|os\.|Path|requests|urllib|uuid|exit)\b')


def run(code):
    """单进程内 exec，捕获 stdout，返回 (ok, output)。"""
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            exec(compile(code, '<q>', 'exec'), {'__name__': '__main__'})
        return True, buf.getvalue().rstrip('\n')
    except Exception:
        return False, ''


def norm(s):
    return '\n'.join(l.rstrip() for l in str(s).replace('\r\n', '\n').split('\n')).strip()


def clean_lines(code):
    return [l for l in code.split('\n') if l.strip() and not l.strip().startswith('#')]


def main():
    # 1. 收集每个知识点的可跑代码片段
    snips = {}
    global_lines = set()
    for p in PTS:
        arr = []
        cands = [(p.get('c',''), p.get('o',''))] + [(e[0], e[1]) for e in p.get('ex',[]) if len(e) >= 2]
        for code, _ in cands:
            if not code or DYN.search(code):
                continue
            lines = clean_lines(code)
            if not (1 <= len(lines) <= 8):
                continue
            ok, out = run(code)
            if not ok or not out.strip():
                continue
            arr.append((norm(code), out))
            for ln in lines:
                if ln.strip():
                    global_lines.add(ln.strip())
        seen = set(); uniq = []
        for c, o in arr:
            if c not in seen:
                seen.add(c); uniq.append((c, o))
        snips[p['i']] = uniq
    global_lines = sorted(global_lines)
    covered = sum(1 for v in snips.values() if v)
    print('可跑片段覆盖知识点:', covered, '/', len(PTS), ' 全局候选行:', len(global_lines))

    # 2. 生成 L1/L2
    by_ch = {c:{'L1':[],'L2':[]} for c in CH_NAMES}
    for p in PTS:
        name = p['n']
        for code, out in snips.get(p['i'], []):
            # L1 照着敲：每知识点最多2条
            if len([x for x in by_ch[p['ch']]['L1'] if x['name']==name]) < 2:
                by_ch[p['ch']]['L1'].append({'code':code,'out':out,'name':name})
            # L2 补填空：每知识点最多2条
            l2n = len([x for x in by_ch[p['ch']]['L2'] if x['name']==name])
            if l2n >= 2:
                continue
            lines = code.split('\n')
            print_idx = [i for i,l in enumerate(lines) if l.strip().startswith('print')]
            order = print_idx if print_idx else list(range(len(lines)))
            random.shuffle(order)
            for idx in order:
                target = lines[idx]
                if not (4 <= len(target.strip()) <= 55) or target.strip().startswith('#'):
                    continue
                blanked = '\n'.join(lines[:idx]+['______']+lines[idx+1:])
                ok, real = run(blanked.replace('______', target))
                if not ok or norm(real) != norm(out):
                    continue
                want_print = target.strip().startswith('print')
                cands = [c for c in global_lines if 4<=len(c)<=55 and c!=target.strip()
                         and c.startswith('print')==want_print]
                random.shuffle(cands)
                wrongs = []
                for cand in cands:
                    tc = '\n'.join(lines[:idx]+[cand]+lines[idx+1:])
                    ok2, out2 = run(tc)
                    if ok2 and norm(out2) != norm(out) and cand not in wrongs:
                        wrongs.append(cand)
                    if len(wrongs) >= 3:
                        break
                if len(wrongs) < 2:
                    continue
                by_ch[p['ch']]['L2'].append({
                    'code':blanked,'ans':target,'out':out,'name':name,
                    'tip':p.get('t') or ('考察：'+name),'wrongs':wrongs[:3]})
                break

    levels = []
    for ch in sorted(CH_NAMES):
        levels.append({'ch':ch,'L1':by_ch[ch]['L1'],'L2':by_ch[ch]['L2'],'L3':[]})
        print('第%2d章 %-8s L1=%d L2=%d' % (ch,CH_NAMES[ch],len(by_ch[ch]['L1']),len(by_ch[ch]['L2'])))

    json.dump({'levels':levels},open('practice_bank.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
    print('L1总数:',sum(len(x['L1']) for x in levels),' L2总数:',sum(len(x['L2']) for x in levels))

if __name__=='__main__':
    main()
