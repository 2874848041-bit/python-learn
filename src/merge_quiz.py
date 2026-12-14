# -*- coding: utf-8 -*-
"""合并新题库进 quiz.json：
- levels 的 L1/L2 用 practice_bank.json（实跑验证）
- program 追加 program_extra.json（实跑验证），重新分配 i
- L3 每章 = 原引用 + 本章新增编程题引用
- cloze 用 cloze_v2.json（带 targetOut、干扰项实跑验证）
"""
import json, shutil, os

BASE = os.path.dirname(os.path.abspath(__file__))
def load(n): return json.load(open(os.path.join(BASE, n), encoding='utf-8'))

quiz = load('quiz.json')
practice = load('practice_bank.json')
extra = load('program_extra.json')
cloze2 = load('cloze_v2.json')

# 备份
shutil.copy(os.path.join(BASE,'quiz.json'), os.path.join(BASE,'quiz.json.bak_v2'))

# 1. program：追加新题，重新编号
old_program = quiz['program']
next_i = max(p['i'] for p in old_program) + 1
new_program = []
i = 0
for p in extra:
    q = dict(p)
    q['i'] = next_i + i
    new_program.append(q)
    i += 1
combined_program = old_program + new_program
by_ch_new = {}
for q in new_program:
    by_ch_new.setdefault(q['ch'], []).append(q['i'])

# 2. levels：L1/L2 替换，L3 追加新编程题引用
old_levels = {L['ch']: L for L in quiz['levels']}
new_levels = []
for L in practice['levels']:
    ch = L['ch']
    old_l3 = list(old_levels.get(ch, {}).get('L3', []))
    added = [{'qid': i} for i in by_ch_new.get(ch, [])]
    new_levels.append({
        'ch': ch, 'L1': L['L1'], 'L2': L['L2'], 'L3': old_l3 + added,
    })

# 3. cloze 替换
quiz['cloze'] = cloze2
quiz['program'] = combined_program
quiz['levels'] = new_levels

json.dump(quiz, open(os.path.join(BASE,'quiz.json'),'w',encoding='utf-8'), ensure_ascii=False, indent=1)

from collections import Counter
print('合并完成:')
print('  L1 总数:', sum(len(L['L1']) for L in new_levels))
print('  L2 总数:', sum(len(L['L2']) for L in new_levels))
print('  L3 总数:', sum(len(L['L3']) for L in new_levels))
print('  program 总数:', len(combined_program))
print('  cloze 总数:', len(cloze2), ' 带目标输出:', sum(1 for q in cloze2 if q.get('targetOut','').strip()))
print('  每章 L3:', {L['ch']: len(L['L3']) for L in new_levels})
