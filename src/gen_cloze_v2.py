# -*- coding: utf-8 -*-
"""重建日常考核代码填空题库：题干显示目标输出(targetOut)，干扰项同类且实跑验证输出不同。
产出 cloze_v2.json。
"""
import json, subprocess, sys, tempfile, re, random

random.seed(20261213)
PTS = json.load(open('points.json', encoding='utf-8'))
TMP = tempfile.mkdtemp(prefix='cloze_')
DYN = re.compile(r'\b(input|random|shuffle|randint|choice|datetime|now|today|time|sleep|open|os\.|Path|requests|urllib|uuid|exit)\b')


def run(code):
    try:
        p = subprocess.run([sys.executable, '-I', '-c', code], cwd=TMP,
                           capture_output=True, text=True, encoding='utf-8',
                           errors='replace', timeout=5, input='')
        return (p.returncode == 0, p.stdout.rstrip('\n'))
    except subprocess.TimeoutExpired:
        return (False, '')


def norm(s):
    return '\n'.join(l.rstrip() for l in str(s).replace('\r\n', '\n').split('\n')).strip()


def clean_lines(code):
    return [l for l in code.split('\n') if l.strip() and not l.strip().startswith('#')]


def main():
    # 收集每个知识点可稳定实跑、输出非空的代码
    snips = {}
    global_lines = set()
    for p in PTS:
        arr = []
        cands = [(p.get('c', ''), p.get('o', ''))] + [(e[0], e[1]) for e in p.get('ex', []) if len(e) >= 2]
        for code, _ in cands:
            if not code or DYN.search(code):
                continue
            lines = clean_lines(code)
            if not (2 <= len(lines) <= 8):
                continue
            ok, out = run(code)
            if not ok or not out.strip():
                continue
            arr.append((norm(code), out))
            for ln in lines:
                if ln.strip():
                    global_lines.add(ln.strip())
        # 去重
        seen = set(); uniq = []
        for c, o in arr:
            if c not in seen:
                seen.add(c); uniq.append((c, o))
        snips[p['i']] = uniq
    global_lines = sorted(global_lines)
    print('可跑片段覆盖知识点:', sum(1 for v in snips.values() if v), ' 全局行:', len(global_lines))

    out_all = []
    for p in PTS:
        made = 0
        for code, target_out in snips.get(p['i'], []):
            if made >= 3:  # 每知识点最多3道填空
                break
            lines = code.split('\n')
            # 随机挑一个可挖的行（优先 print 行）
            print_idx = [i for i, l in enumerate(lines) if l.strip().startswith('print')]
            order = print_idx if print_idx else list(range(len(lines)))
            random.shuffle(order)
            for idx in order:
                target = lines[idx]
                if not (4 <= len(target.strip()) <= 55) or target.strip().startswith('#'):
                    continue
                blanked = '\n'.join(lines[:idx] + ['______'] + lines[idx + 1:])
                # 验证正确答案
                ok, real = run(blanked.replace('______', target))
                if not ok or norm(real) != norm(target_out):
                    continue
                # 干扰项：同类行，实跑验证输出不同（或结构不同但能跑）
                want_print = target.strip().startswith('print')
                cands = [c for c in global_lines
                         if 4 <= len(c) <= 55 and c != target.strip()
                         and c.startswith('print') == want_print]
                random.shuffle(cands)
                wrongs = []
                for cand in cands[:40]:
                    tc = '\n'.join(lines[:idx] + [cand] + lines[idx + 1:])
                    ok2, out2 = run(tc)
                    if not ok2:
                        continue
                    if norm(out2) != norm(target_out) and cand not in wrongs:
                        wrongs.append(cand)
                    if len(wrongs) >= 3:
                        break
                if len(wrongs) < 2:
                    continue
                opts = [target] + wrongs[:3]
                random.shuffle(opts)
                out_all.append({
                    'ch': p['ch'], 'pid': p['i'], 'type': 'cloze',
                    'stem': blanked,
                    'sub': '横线处应填哪一行？（目标输出见下方）',
                    'targetOut': target_out,
                    'opts': opts, 'ans': opts.index(target),
                    'why': '完整代码：\n' + code + '\n\n运行结果：\n' + target_out,
                })
                made += 1
                break
    json.dump(out_all, open('cloze_v2.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    from collections import Counter
    print('生成 cloze 题数:', len(out_all))
    print('每知识点题数分布:', dict(sorted(Counter(q['pid'] for q in out_all).items())))
    print('targetOut 非空:', sum(1 for q in out_all if q.get('targetOut', '').strip()))


if __name__ == '__main__':
    main()
