# -*- coding: utf-8 -*-
"""逐题实跑验证题库：不只是跑通，而是验证答案正确性、干扰项唯一性。"""
import json, io, re, contextlib, sys

Q = json.load(open('quiz.json', encoding='utf-8'))
DYN = re.compile(r'\b(input\(|random\.|shuffle|randint|choice|datetime|now\(|today|time\.|sleep|open\(|os\.|Path|requests|urllib|uuid|exit\()')


def run(code, stdin=''):
    buf = io.StringIO()
    old = sys.stdin
    try:
        sys.stdin = io.StringIO(stdin)
        with contextlib.redirect_stdout(buf):
            exec(compile(code, '<q>', 'exec'), {'__name__':'__main__'})
        return True, buf.getvalue().rstrip('\n')
    except Exception:
        return False, ''
    finally:
        sys.stdin = old


def norm(s):
    return '\n'.join(l.rstrip() for l in str(s).replace('\r\n','\n').split('\n')).strip()


def check_cloze(arr, label):
    bad = []
    checked = 0
    for q in arr:
        stem = q.get('stem','')
        if '______' not in stem or q.get('targetOut','').startswith('（概念'):
            continue
        ans = q['ans']; opts = q['opts']
        if not (0 <= ans < len(opts)):
            bad.append((label,'ans越界',stem[:40])); continue
        target = q['targetOut']
        # 正确答案填入后输出必须==targetOut
        correct_code = stem.replace('______', opts[ans])
        if DYN.search(correct_code) or DYN.search(stem):
            continue
        ok, out = run(correct_code)
        if not ok:
            bad.append((label,'正确答案跑不通',opts[ans][:40])); continue
        if norm(out) != norm(target):
            bad.append((label,'答案输出!=目标',repr(out[:30])+' vs '+repr(target[:30]))); continue
        # 干扰项填入后输出必须 != target
        for i,o in enumerate(opts):
            if i==ans: continue
            ok2, out2 = run(stem.replace('______', o))
            if ok2 and norm(out2)==norm(target):
                bad.append((label,'干扰项输出也等于目标',o[:40])); break
        checked += 1
    return checked, bad


def check_single(arr, label):
    bad=[]; checked=0
    for q in arr:
        code=q.get('stem',''); opts=q.get('opts',[]); ans=q.get('ans',-1)
        if not (0<=ans<len(opts)) or len(opts)<2:
            continue  # 概念单选跳过实跑
        if q.get('sub')=='概念辨析（单选）' or DYN.search(code):
            continue
        if opts[ans].strip()=='(无输出)':
            continue  # 旧题无输出语义题，已单独处理
        ok,out=run(code)
        if not ok:
            bad.append((label,'代码跑不通',code[:40])); continue
        if norm(out)!=norm(opts[ans]):
            bad.append((label,'正确答案!=实际输出',repr(norm(out)[:30])+' vs '+repr(norm(opts[ans])[:30]))); continue
        checked+=1
    return checked,bad


def check_l2(levels):
    bad=[];checked=0
    for L in levels:
        for item in L.get('L2',[]):
            code=item['code']; ans=item['ans']; out=item['out']
            if '______' not in code or DYN.search(code):
                continue
            ok,real=run(code.replace('______',ans))
            if not ok:
                bad.append(('L2','答案跑不通',ans[:40]));continue
            if norm(real)!=norm(out):
                bad.append(('L2','答案输出!=目标',repr(real[:30])+' vs '+repr(out[:30])));continue
            for w in item.get('wrongs',[]):
                ok2,out2=run(code.replace('______',w))
                if ok2 and norm(out2)==norm(out):
                    bad.append(('L2','干扰项也正确',w[:40]));break
            checked+=1
    return checked,bad


def check_program(arr):
    bad=[];checked=0
    for q in arr:
        ans=q.get('ans','')
        for stdin,expected in q.get('tests',[]):
            ok,out=run(ans,stdin)
            if not ok:
                bad.append(('program','参考代码跑不通',q['stem'][:30]));break
            if norm(out)!=norm(expected):
                bad.append(('program','输出!=预期',q['stem'][:30]+' '+repr(out[:20])+' vs '+repr(expected[:20])));break
        checked+=1
    return checked,bad


def main():
    total_bad=[]
    c,b=check_single(Q['single'],'single'); total_bad+=b; print('single 实跑校验:',c,' 问题:',len(b))
    c,b=check_cloze(Q['cloze'],'cloze'); total_bad+=b; print('cloze 实跑校验:',c,' 问题:',len(b))
    c,b=check_l2(Q['levels']); total_bad+=b; print('L2 实跑校验:',c,' 问题:',len(b))
    c,b=check_program(Q['program']); total_bad+=b; print('program 实跑校验:',c,' 问题:',len(b))
    print('=== 总问题数:',len(total_bad),'===')
    for x in total_bad[:30]: print(' ',x)

if __name__=='__main__':
    main()
