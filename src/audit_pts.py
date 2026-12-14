# -*- coding: utf-8 -*-
"""全面审计知识点数据：结构、覆盖、空占位、代码实跑、输出一致性。"""
import json, subprocess, sys, os, tempfile, re
from collections import Counter

PTS = json.load(open('points.json', encoding='utf-8'))
print('知识点总数:', len(PTS))

# 1. 编号连续性与重复
ids = [p['i'] for p in PTS]
print('编号范围:', min(ids), '~', max(ids), ' 重复:', [k for k, v in Counter(ids).items() if v > 1])
missing_ids = [i for i in range(min(ids), max(ids) + 1) if i not in ids]
print('缺失编号:', missing_ids)

# 2. 章节覆盖
chcnt = Counter(p['ch'] for p in PTS)
print('章节分布:', dict(sorted(chcnt.items())))

# 3. 字段完整性 / 空占位
fields = ['i', 'n', 'd', 'c', 'o', 't', 'ch', 'lv', 'ex']
for f in fields:
    miss = [p['i'] for p in PTS if f not in p]
    if miss:
        print('缺字段', f, miss[:20])

placeholder = re.compile(r'略|待补|TODO|占位|xxx|XXX|TBD', re.I)
for f in ['n', 'd', 'c', 'o', 't', 'x']:
    hits = [p['i'] for p in PTS if placeholder.search(str(p.get(f, '')))]
    if hits:
        print('占位符出现于', f, hits[:20])

# 4. 难度分布
print('难度分布:', dict(Counter(p.get('lv') for p in PTS)))

# 5. 代码语法 + 输出实跑
ND = re.compile(r'\b(input|random|shuffle|randint|choice|datetime|now|today|time|sleep|open|os\.|Path|requests|urllib|uuid|exit)\b')


def norm(s):
    s = str(s).replace('\r\n', '\n')
    if s.strip() in ('(无输出)', '（无输出）', '无输出', '(交互过程)', '(略)'):
        return ''
    return '\n'.join(l.rstrip() for l in s.split('\n')).strip()


TMP = tempfile.mkdtemp(prefix='audit_')
syntax = []
mismatch = []
skipped = 0
checked = 0
for idx, p in enumerate(PTS):
    d = os.path.join(TMP, str(idx))
    os.makedirs(d, exist_ok=True)
    for fn, c in [('test.txt', 'hello'), ('a.txt', 'abc\n'), ('log.txt', ''), ('num.txt', ''), ('words.txt', '')]:
        open(os.path.join(d, fn), 'w', encoding='utf-8').write(c)
    blocks = [('主', p.get('c', ''), p.get('o', ''))]
    for k, e in enumerate(p.get('ex', []), 1):
        if len(e) >= 2:
            blocks.append(('例%d' % k, e[0], e[1]))
    for lab, code, out in blocks:
        if not code or not code.strip():
            continue
        try:
            compile(code, '<x>', 'exec')
        except SyntaxError as e:
            syntax.append((p['i'], lab, e.msg, code.strip().split('\n')[0][:50]))
            continue
        if ND.search(code) or '(交互过程)' in str(out):
            skipped += 1
            continue
        try:
            pr = subprocess.run([sys.executable, '-I', '-c', code], cwd=d,
                                capture_output=True, text=True, encoding='utf-8',
                                errors='replace', timeout=4, input='')
            checked += 1
            if pr.returncode != 0:
                syntax.append((p['i'], lab, 'RUNERR:' + pr.stderr.strip().split('\n')[-1][:50], ''))
            elif norm(pr.stdout) != norm(out):
                mismatch.append((p['i'], lab, norm(pr.stdout)[:60], norm(out)[:60]))
        except subprocess.TimeoutExpired:
            skipped += 1

print('--- 实跑结果 ---')
print('已校验代码块:', checked, ' 跳过(动态/交互):', skipped)
print('语法/运行错误:', len(syntax))
for x in syntax[:25]:
    print('   ', x)
print('输出不符:', len(mismatch))
for x in mismatch[:25]:
    print('   ', x)

# 6. 例句数量分布
print('例句数分布:', dict(Counter(len(p.get('ex', [])) for p in PTS)))
