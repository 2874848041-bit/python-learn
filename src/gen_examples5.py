# -*- coding: utf-8 -*-
"""把每个知识点的示例扩充到 5 个：种子去重 + 字面量变体 + 实跑校验 + 教学注释。
用法: python3 gen_examples5.py          # dry-run，打印覆盖率
      python3 gen_examples5.py --apply  # 写回 points.json
"""
import json, re, io, sys, ast, tokenize, subprocess, tempfile, os
from collections import defaultdict

PTS = 'points.json'
QUIZ = 'quiz.json'
OUT = 'points_ex5.json'

pts = json.load(open(PTS, encoding='utf-8'))
quiz = json.load(open(QUIZ, encoding='utf-8'))

# 题库里该知识点的纯代码（已验证过输出，作为额外种子）
code_by_pid = defaultdict(set)
for x in quiz.get('cloze', []):
    m = re.search(r'完整代码：\n(.*?)\n\n运行结果', x.get('why', ''), re.S)
    if m and x.get('pid', -1) >= 0:
        code_by_pid[x['pid']].add(m.group(1))
for x in quiz.get('single', []):
    s = x.get('stem', '')
    if x.get('pid', -1) >= 0 and '\n' not in s and re.match(r'^\s*(print|x\s*=|a\s*=|b\s*=|s\s*=|n\s*=|for\s|if\s)', s) and '?' not in s:
        code_by_pid[x['pid']].add(s)

ND = re.compile(r'\b(input|random|shuffle|randint|choice|datetime|now|today|time|sleep|open|os\.|Path|requests|urllib|uuid|exit|getcwd|listdir)\b')

TMP = tempfile.mkdtemp(prefix='ex5_')
for fn, content in [('test.txt', 'hello'), ('a.txt', 'abc\n'), ('log.txt', ''), ('num.txt', ''), ('words.txt', '')]:
    open(os.path.join(TMP, fn), 'w', encoding='utf-8').write(content)


def norm(c):
    return re.sub(r'\s+', '', c or '')


def run_code(code):
    """返回 stdout 字符串；失败返回 None。"""
    if ND.search(code):
        return None
    try:
        pr = subprocess.run([sys.executable, '-I', '-c', code], cwd=TMP,
                            capture_output=True, text=True, encoding='utf-8',
                            errors='replace', timeout=5, input='')
        if pr.returncode != 0:
            return None
        return pr.stdout.rstrip('\n')
    except Exception:
        return None


def literal_variants(code, maxn=12):
    """用 tokenize 替换数字/字符串字面量，生成候选代码。"""
    try:
        toks = list(tokenize.generate_tokens(io.StringIO(code + '\n').readline))
    except Exception:
        return []
    out = []
    lines = code.split('\n')
    for i, t in enumerate(toks):
        if t.type != tokenize.NUMBER and t.type != tokenize.STRING:
            continue
        if t.start[0] != t.end[0]:
            continue
        r = t.start[0] - 1
        c0, c1 = t.start[1], t.end[1]
        line = lines[r]
        news = []
        if t.type == tokenize.NUMBER:
            raw = t.string
            try:
                v = int(raw)
                for nv in [v + 1, v + 2, v - 1 if v > 1 else v + 3, 2, 3, 5]:
                    if nv != v and nv >= 0:
                        news.append(str(nv))
            except ValueError:
                pass
        else:
            try:
                val = ast.literal_eval(t.string)
                if isinstance(val, str):
                    for nv in ['Python', 'hello', '你好', 'abc', '123', 'Hi', 'world', '学习', 'Test']:
                        if nv != val:
                            news.append(repr(nv))
            except Exception:
                pass
        for ns in news[:6]:
            nl = line[:c0] + ns + line[c1:]
            nc = '\n'.join(lines[:r] + [nl] + lines[r + 1:])
            try:
                compile(nc, '<v>', 'exec')
                out.append(nc)
            except SyntaxError:
                pass
        if len(out) >= maxn:
            break
    # 去重
    seen, uniq = set(), []
    for c in out:
        k = norm(c)
        if k not in seen:
            seen.add(k)
            uniq.append(c)
    return uniq[:maxn]


# 教学注释：按行内容生成简短说明
def line_comment(line):
    s = line.strip()
    if not s or s.startswith('#'):
        return None
    if re.match(r'^print\(', s):
        return '打印输出到屏幕'
    if re.match(r'^import ', s):
        return '导入模块'
    if re.match(r'^from .+ import ', s):
        return '从模块导入'
    if re.match(r'^\w+\s*=\s*', s) and '==' not in s:
        return '定义变量并赋值'
    if re.match(r'^(if|elif)\b', s):
        return '条件判断'
    if s == 'else:':
        return '其它情况'
    if re.match(r'^for\b', s):
        return '循环遍历'
    if re.match(r'^while\b', s):
        return '循环执行'
    if re.match(r'^def\b', s):
        return '定义函数'
    if re.match(r'^return\b', s):
        return '返回结果'
    if re.match(r'^class\b', s):
        return '定义类'
    if re.match(r'^with\b', s):
        return '上下文管理'
    if re.match(r'^(try|except|finally)\b', s):
        return '异常处理'
    if re.match(r'^break\b', s):
        return '跳出循环'
    if re.match(r'^continue\b', s):
        return '进入下一轮'
    if re.match(r'^\w+\.(append|insert|pop|remove|sort|reverse|clear|add|update|get|split|join|replace|strip|upper|lower)\(', s):
        return '调用方法处理数据'
    return None


def annotate(code, p):
    """在代码里插入教学注释：开头两行说明 + 关键行行尾注释。用 tokenize 定位保证安全。"""
    code = code.rstrip('\n')
    try:
        toks = list(tokenize.generate_tokens(io.StringIO(code + '\n').readline))
    except Exception:
        return '# 示例：' + p['n'] + '\n# ' + p.get('d', '') + '\n' + code
    lines = code.split('\n')
    # 已有注释的行不再加
    comment_rows = {t.start[0] - 1 for t in toks if t.type == tokenize.COMMENT}
    inserts = defaultdict(list)  # row -> [(col, text)]
    for idx, line in enumerate(lines):
        if idx in comment_rows:
            continue
        cm = line_comment(line)
        if cm:
            # 行尾追加（去掉行尾空白后）
            inserts[idx].append((len(line.rstrip()), '  # ' + cm))
    out = []
    for idx, line in enumerate(lines):
        if inserts[idx]:
            col, txt = max(inserts[idx])
            line = line.rstrip() + txt
        out.append(line)
    header = ['# 示例：' + p['n'], '# ' + p.get('d', '')]
    return '\n'.join(header + out)


# 交互/文件/随机/时间类知识点的手写补充示例（标明输入→输出或可实跑）
EXTRA = {
4: [
 ('name = "小明"\nprint("你好，" + name)', '你好，小明'),
 ('x = input("请输入数字：")\nprint("你输入了", x)', '（输入 5 → 你输入了 5）'),
 ('s = input()\nprint(len(s))', '（输入 abc → 3）'),
 ('answer = input("继续吗(y/n):")\nprint(answer == "y")', '（输入 y → True）'),
],
12: [
 ('s = "42"\nn = int(s)\nprint(n + 8)', '50'),
 ('a, b = int("3"), int("4")\nprint(a * b)', '12'),
 ('x = int(input("数字:"))\nprint(x * 2)', '（输入 6 → 12）'),
 ('s = "3.5"\nprint(int(float(s)))', '3'),
],
14: [
 ('print(2.5 + 3.5)', '6.0'),
 ('print(float("3.14"))', '3.14'),
 ('x = 1.0\nprint(type(x))', "<class 'float'>"),
 ('print(round(3.14159, 2))', '3.14'),
],
23: [
 ('print(bool(None))', 'False'),
 ('x = None\nprint(x is None)', 'True'),
 ('print(None == 0)', 'False'),
 ('def f():\n    return\nprint(f())', 'None'),
],
103: [
 ('d = {"a": {"b": 2}}\nprint(d["a"]["b"])', '2'),
 ('d = {"user": {"name": "Tom", "age": 20}}\nprint(d["user"]["name"])', 'Tom'),
 ('d = {1: {2: 3}}\nprint(d[1][2] * 2)', '6'),
],
140: [
 ('with open("test.txt", encoding="utf-8") as f:\n    print(f.read())', 'hello'),
 ('with open("a.txt", encoding="utf-8") as f:\n    s = f.read()\n    print(len(s))', '4'),
 ('with open("test.txt", encoding="utf-8") as f:\n    print(f.read().upper())', 'HELLO'),
 ('with open("test.txt", encoding="utf-8") as f:\n    print(len(f.read()))', '5'),
],
141: [
 ('with open("test.txt", encoding="utf-8") as f:\n    s = f.read()\n    print(len(s))', '5'),
 ('with open("a.txt", encoding="utf-8") as f:\n    print(f.read())', 'abc'),
 ('with open("test.txt", encoding="utf-8") as f:\n    for line in f:\n        print(line)', 'hello'),
 ('with open("a.txt", encoding="utf-8") as f:\n    print(f.read().strip())', 'abc'),
],
142: [
 ('with open("out.txt", "w", encoding="utf-8") as f:\n    f.write("ok")\n    print("done")', 'done'),
 ('with open("o.txt", "w", encoding="utf-8") as f:\n    n = f.write("hello")\n    print(n)', '5'),
 ('with open("o.txt", "w", encoding="utf-8") as f:\n    f.write("你好")\nprint("saved")', 'saved'),
 ('with open("o2.txt", "w", encoding="utf-8") as f:\n    f.writelines(["a\\n", "b\\n"])\nprint(2)', '2'),
],
146: [
 ('with open("log.txt", "w", encoding="utf-8") as f:\n    f.write("A")\nwith open("log.txt", "r", encoding="utf-8") as f:\n    print(f.read())', 'A'),
 ('with open("log.txt", "w", encoding="utf-8") as f:\n    f.write("x")\nwith open("log.txt", "a", encoding="utf-8") as f:\n    f.write("y")\nwith open("log.txt") as f:\n    print(f.read())', 'xy'),
 ('with open("log.txt", "w+", encoding="utf-8") as f:\n    f.write("hi")\n    f.seek(0)\n    print(f.read())', 'hi'),
],
147: [
 ('import os\nprint(os.path.exists("a.txt"))', '（若当前目录有 a.txt 则为 True）'),
 ('import os\nprint(os.sep in "a/b")', 'False'),
 ('import os\nprint(os.path.basename("a/b/c.txt"))', 'c.txt'),
 ('import os\nprint(os.path.splitext("note.txt")[1])', '.txt'),
],
148: [
 ('with open("a.txt", encoding="utf-8") as f:\n    print(f.readline().strip())', 'abc'),
 ('with open("a.txt", encoding="utf-8") as f:\n    lines = f.readlines()\n    print(len(lines))', '1'),
 ('with open("test.txt", encoding="utf-8") as f:\n    print(f.readline())', 'hello'),
 ('with open("test.txt", encoding="utf-8") as f:\n    print([line.strip() for line in f])', "['hello']"),
],
162: [
 ('import random\nrandom.seed(0)\nprint(random.randint(1, 10))', '（输出由种子决定，可复现）'),
 ('import random\nnums = [1, 2, 3]\nprint(random.choice(nums))', '（随机选一个：1/2/3 都可能）'),
 ('import random\nrandom.seed(5)\nprint(random.random() < 1)', 'True'),
],
165: [
 ('import math as m\nprint(m.sqrt(16))', '4.0'),
 ('import math as m\nprint(round(m.pi, 2))', '3.14'),
 ('import math as m\nprint(m.floor(2.9))', '2'),
],
167: [
 ('from datetime import datetime\nd = datetime(2026, 1, 1)\nprint(d.year)', '2026'),
 ('from datetime import datetime\nd = datetime(2026, 1, 1)\nprint(d.month)', '1'),
 ('from datetime import datetime\nd = datetime(2026, 1, 1)\nprint(d.day)', '1'),
 ('from datetime import datetime\nd = datetime(2026, 1, 1)\nprint(d.weekday())', '3'),
],
168: [
 ('from datetime import datetime\nd = datetime(2026, 12, 25)\nprint(d.strftime("%Y/%m/%d"))', '2026/12/25'),
 ('from datetime import datetime\nd = datetime(2026, 12, 25)\nprint(d.strftime("%m-%d"))', '12-25'),
 ('from datetime import datetime\nd = datetime(2026, 1, 2, 3, 4)\nprint(d.strftime("%H:%M"))', '03:04'),
 ('from datetime import datetime\nd = datetime(2026, 6, 7)\nprint(d.strftime("%Y年%m月%d日"))', '2026年06月07日'),
],
170: [
 ('import json\nd = json.loads(\'{"x": 5}\')\nprint(d["x"])', '5'),
 ('import json\nd = json.loads(\'[1, 2, 3]\')\nprint(d[1])', '2'),
 ('import json\nd = json.loads(\'true\')\nprint(d)', 'True'),
 ('import json\nd = json.loads(\'{"a": 1, "b": 2}\')\nprint(d.keys())', "dict_keys(['a', 'b'])"),
],
171: [
 ('secret = 7\nguess = 7\nprint("对了!" if guess == secret else "继续猜")', '对了!'),
 ('secret = 7\nguess = 3\nprint("大" if guess > secret else "小")', '小'),
 ('secret = 3\nfor g in [2, 3]:\n    print("命中" if g == secret else "再试")', '再试\n命中'),
 ('secret = 5\nprint("猜中了" if 5 == secret else "没中")', '猜中了'),
],
177: [
 ('print(1 if None else 0)', '0'),
 ('d = {}\nprint(d.get("k"))', 'None'),
 ('x = None\nprint(bool(x))', 'False'),
],
178: [
 ('import random\nrandom.seed(2)\nprint(random.randint(1, 100))', '（输出由种子决定，可复现）'),
 ('import random\nrandom.seed(2)\na = random.randint(1, 10)\nrandom.seed(2)\nb = random.randint(1, 10)\nprint(a == b)', 'True'),
 ('import random\nrandom.seed(1)\nprint(random.choice([1, 2, 3]))', '（输出由种子决定，可复现）'),
 ('import random\nrandom.seed(0)\nprint(random.sample([1, 2, 3], 2))', '（输出由种子决定，可复现）'),
],
184: [
 ('secret = 5\nfor g in [5]:\n    print("对了!" if g == secret else "不对")\n    break', '对了!'),
 ('secret = 5\nfor g in [3, 5]:\n    print("大" if g > secret else ("小" if g < secret else "中"))', '小\n中'),
 ('secret = 8\nprint("猜" * 3)', '猜猜猜'),
],
186: [
 ('data = [2, 4, 6]\nprint(sum(data) / len(data))', '4.0'),
 ('data = [1, 2, 3, 4]\nprint(f"{sum(data)/len(data):.1f}")', '2.5'),
 ('data = [10, 20]\nprint(round(sum(data)/len(data), 2))', '15.0'),
],
190: [
 ('choices = ["石头", "剪刀", "布"]\nme = choices[0]\nprint("我:", me)', '我: 石头'),
 ('choices = ["石头", "剪刀", "布"]\ncpu = choices[2]\nprint("电脑:", cpu)', '电脑: 布'),
 ('choices = ["石头", "剪刀", "布"]\nprint(len(choices))', '3'),
 ('choices = ["石头", "剪刀", "布"]\na, b = 0, 1\nprint(choices[a], "赢", choices[b])', '石头 赢 剪刀'),
],
195: [
 ('from collections import Counter\nc = Counter(["a", "b", "a"])\nprint(c["a"])', '2'),
 ('words = "a b a".split()\nfor w in dict.fromkeys(words):\n    print(w, words.count(w))', 'a 2\nb 1'),
 ('words = "x y x".split()\nprint(len(set(words)))', '2'),
],
}


def build(p):
    seeds = []
    # 主示例 + 现有 ex + 题库派生代码
    seeds.append(p.get('c', ''))
    for e in p.get('ex', []):
        if len(e) >= 2:
            seeds.append(e[0])
    seeds += list(code_by_pid.get(p['i'], []))
    # 已有输出映射（不可实跑的种子沿用其标注输出）
    outmap = {}
    if p.get('c'):
        outmap[norm(p['c'])] = p.get('o', '')
    for e in p.get('ex', []):
        if len(e) >= 2:
            outmap[norm(e[0])] = e[1]

    pool = []       # [(code, out)]
    seen = set()
    declared = 0    # 使用说明性输出的个数
    for seed in seeds:
        if len(pool) >= 5:
            break
        if not seed or not seed.strip():
            continue
        k = norm(seed)
        if k in seen:
            continue
        seen.add(k)
        real = run_code(seed)
        if real is not None:
            pool.append([seed, real])
        else:
            # 不可实跑：沿用标注输出或说明性文字
            out = outmap.get(k, '')
            if not out:
                out = '(交互示例：输入不同，输出不同)'
            pool.append([seed, out])
            declared += 1
    # 交互类：用手写补充（能实跑的实跑，否则用标注输出）
    for code, declared_out in EXTRA.get(p['i'], []):
        if len(pool) >= 5:
            break
        k = norm(code)
        if k in seen:
            continue
        seen.add(k)
        real = run_code(code)
        pool.append([code, real if real is not None else declared_out])
    # 不足则用字面量变体补
    if len(pool) < 5:
        for seed in list(seeds)[:3]:
            if len(pool) >= 5:
                break
            for nc in literal_variants(seed):
                if len(pool) >= 5:
                    break
                k = norm(nc)
                if k in seen:
                    continue
                real = run_code(nc)
                if real is None:
                    continue
                seen.add(k)
                pool.append([nc, real])
    return pool[:5], declared


def main():
    dist = defaultdict(int)
    bad = []
    total_ex = 0
    declared_total = 0
    for p in pts:
        pool, declared = build(p)
        dist[len(pool)] += 1
        total_ex += len(pool)
        declared_total += declared
        if len(pool) < 5:
            bad.append((p['i'], p['n'], len(pool)))
        # 注释并复跑校验
        newpool = []
        for code, out in pool:
            annotated = annotate(code, p)
            real = run_code(annotated)
            if real is not None and norm(real) != norm(out):
                # 注释不该改变输出；若改变了以实跑为准
                out = real
            newpool.append([annotated, out])
        p['ex'] = newpool
    print('示例数分布:', dict(sorted(dist.items())))
    print('示例总数:', total_ex, ' 说明性输出:', declared_total)
    print('不足5个:', len(bad))
    for x in bad[:40]:
        print('  ', x)
    if '--apply' in sys.argv:
        json.dump(pts, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('已写出', OUT)


if __name__ == '__main__':
    main()
