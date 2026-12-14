# -*- coding: utf-8 -*-
"""v2.4.0 数据层修复（保持内容意图不变，只修错误）：

1. points.json：162 个知识点 x 字段是字符串 "None" → 学习卡和 DOCX 会渲染成「要点：None」
2. 试卷（13 套 169 题）此前从未被任何校验脚本覆盖，审计出真实错题：
   a. 9 道 single/cloze 因生成变体时把函数/类体之后的调用语句也缩进了 4 空格，
      调用跑进函数体 → 无限递归 / NameError，题面却写「(无输出)」
   b. 2 道编程大题的测试点与参考代码不匹配（试卷副本与题库原题漂移）
   c. 26 道 cloze 全部缺 targetOut —— 用户明确抱怨过「填空题不给输出没法判断」
3. 1 道单选题 why 写「正确答案是 AB」，加上选项字母标签后会产生歧义

所有修复都实跑校验：正确答案输出 == 目标输出，且干扰项输出 != 目标输出。
"""
import json, re, subprocess, sys, os

APPLY = '--apply' in sys.argv
BASE = os.path.dirname(os.path.abspath(__file__))


def load(name):
    with open(os.path.join(BASE, name), encoding='utf-8') as f:
        return json.load(f)


def dump(name, obj):
    with open(os.path.join(BASE, name), 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, separators=(',', ':'))


def run_py(code, stdin=''):
    try:
        r = subprocess.run([sys.executable, '-c', code], input=stdin,
                           capture_output=True, text=True, timeout=8)
        if r.returncode != 0:
            return None, (r.stderr or '').strip().splitlines()[-1:] or ['err']
        return r.stdout.replace('\r', ''), None
    except subprocess.TimeoutExpired:
        return None, ['timeout']
    except Exception as e:
        return None, [str(e)]


def norm(s):
    return '\n'.join(l.rstrip() for l in str(s).replace('\r\n', '\n').split('\n')).strip()


def dedent4(s):
    """空位改到模块级（顶格）后，选项里的缩进必须全部去掉，否则会 IndentationError。"""
    return '\n'.join(l.lstrip() for l in str(s).split('\n'))


log = []
errors = []

# ============================================================ 1. points.json
pts = load('points.json')
n_x = 0
for p in pts:
    if p.get('x') == 'None':
        p['x'] = ''
        n_x += 1
log.append('points.json：x=="None" 清空 %d 条' % n_x)

# ============================================================ 2. 试卷修复
quiz = load('quiz.json')
papers = {P['ch']: P for P in quiz['papers']}


def getq(ch, idx):
    return papers[ch]['qs'][idx - 1]['q']


# ---- 2a. 缩进坏题：手工给出正确代码 ----
SINGLE_FIX = {
    # (ch, 第几题): (新题干, 正确输出, 新解析)
    (9, 4): ('def greet():\n    print("你好")\ngreet()\ngreet()', '你好\n你好',
             'def 只是定义函数，函数体要缩进；函数体外的两次 greet() 才是调用，各打印一次「你好」。'),
    (9, 5): ('def greet(name):\n    print("你好，" + name)\ngreet("小明")\ngreet("小红")',
             '你好，小明\n你好，小红',
             '两次调用分别传入「小明」「小红」，函数体各执行一次，所以打印两行。'),
    (9, 6): ('def add(a, b):\n    return a + b\nresult = add(3, 5)\nprint(result)', '8',
             'add(3, 5) 返回 8，赋给 result，print 把它打印出来。'),
    (9, 7): ('def greet(name, msg="你好"):\n    print(msg + "，" + name)\ngreet("小明")\ngreet("小红", "早上好")',
             '你好，小明\n早上好，小红',
             'msg 有默认值「你好」，第一次不传就用默认值；第二次传了「早上好」就覆盖默认值。'),
    (11, 4): ('class Dog:\n    def bark(self):\n        print("汪汪")\nd = Dog()\nd.bark()', '汪汪',
              '先创建对象 d，再调用它的 bark() 方法，打印一次「汪汪」。'),
    (11, 5): ('class Student:\n    def __init__(self, name):\n        self.name = name\ns = Student("小明")\nprint(s.name)',
              '小明',
              '创建对象时 __init__ 把参数存进 self.name，print(s.name) 读出来就是「小明」。'),
    (11, 6): ('class Student:\n    school = "一中"\na = Student()\nb = Student()\na.name = "小明"\nprint(a.school, b.school)',
              '一中 一中',
              'school 是类属性，所有实例共享，所以 a 和 b 读到的都是「一中」。'),
    (11, 7): ('class Counter:\n    def __init__(self):\n        self.n = 0\n    def add(self):\n        self.n += 1\nc = Counter()\nc.add()\nprint(c.n)',
              '1',
              '__init__ 把 n 设为 0，add() 让它加 1，所以最后打印 1。'),
    (13, 5): ('def is_prime(n):\n    if n < 2:\n        return False\n    for i in range(2, int(n**0.5)+1):\n        if n % i == 0:\n            return False\n    return True\nprint(is_prime(7), is_prime(8))',
              'True False',
              '7 是素数返回 True；8 能被 2 整除，返回 False。'),
}

for (ch, idx), (stem, out, why) in SINGLE_FIX.items():
    q = getq(ch, idx)
    q['stem'] = stem
    q['opts'][q['ans']] = out
    q['why'] = why
    got, err = run_py(stem)
    if err or got is None:
        errors.append('single ch%d-%d 修复后跑不通: %s' % (ch, idx, err))
    elif norm(got) != norm(out):
        errors.append('single ch%d-%d 修复后输出不符: 实际[%s] 期望[%s]' % (ch, idx, norm(got), norm(out)))
    # 干扰项唯一性
    for i, o in enumerate(q['opts']):
        if i == q['ans']:
            continue
        if norm(o) == norm(out):
            errors.append('single ch%d-%d 存在重复选项' % (ch, idx))
log.append('试卷 single 缩进坏题修复 %d 道' % len(SINGLE_FIX))

CLOZE_FIX = {
    # (ch, 第几题): (新题干, 选项是否整体去缩进, 新解析, 目标输出)
    (9, 10): ('def greet():\n    print("你好")\ngreet()\n______', True,
              '完整代码：\ndef greet():\n    print("你好")\ngreet()\ngreet()\n\n运行结果：\n你好\n你好',
              '你好\n你好'),
    (9, 11): ('def greet(name):\n    print("你好，" + name)\ngreet("小明")\n______', True,
              '完整代码：\ndef greet(name):\n    print("你好，" + name)\ngreet("小明")\ngreet("小红")\n\n运行结果：\n你好，小明\n你好，小红',
              '你好，小明\n你好，小红'),
    (11, 10): ('class Dog:\n    def bark(self):\n        print("汪汪")\nd = Dog()\n______', True,
               '完整代码：\nclass Dog:\n    def bark(self):\n        print("汪汪")\nd = Dog()\nd.bark()\n\n运行结果：\n汪汪',
               '汪汪'),
    (11, 11): ('class Student:\n    def __init__(self, name):\n        self.name = name\ns = Student("小明")\n______', True,
               '完整代码：\nclass Student:\n    def __init__(self, name):\n        self.name = name\ns = Student("小明")\nprint(s.name)\n\n运行结果：\n小明',
               '小明'),
    (13, 11): ('def is_prime(n):\n    if n < 2:\n        return False\n    for i in range(2, int(n**0.5)+1):\n        if n % i == 0:\n            return False\n    return True\n______', True,
               '完整代码：\ndef is_prime(n):\n    if n < 2:\n        return False\n    for i in range(2, int(n**0.5)+1):\n        if n % i == 0:\n            return False\n    return True\nprint(is_prime(7), is_prime(8))\n\n运行结果：\nTrue False',
               'True False'),
}

for (ch, idx), (stem, do_dedent, why, target) in CLOZE_FIX.items():
    q = getq(ch, idx)
    q['stem'] = stem
    if do_dedent:
        q['opts'] = [dedent4(o) for o in q['opts']]
    q['why'] = why
    q['targetOut'] = target
    q['sub'] = '横线处应填哪一行？（目标输出见下方）'
    code = stem.replace('______', q['opts'][q['ans']], 1)
    got, err = run_py(code)
    if err or got is None:
        errors.append('cloze ch%d-%d 修复后跑不通: %s' % (ch, idx, err))
    elif norm(got) != norm(target):
        errors.append('cloze ch%d-%d 输出不符: 实际[%s] 目标[%s]' % (ch, idx, norm(got), norm(target)))
    for i, o in enumerate(q['opts']):
        if i == q['ans']:
            continue
        g2, e2 = run_py(stem.replace('______', o, 1))
        if not e2 and g2 is not None and norm(g2) == norm(target):
            errors.append('cloze ch%d-%d 干扰项也等于目标: %r' % (ch, idx, o))
log.append('试卷 cloze 缩进坏题修复 %d 道' % len(CLOZE_FIX))

# ---- 2b. 编程大题测试点与题库原题对齐（题库版本才是验证过的） ----
prog_bank = {x['i']: x for x in quiz['program']}
synced = 0
for P in quiz['papers']:
    for it in P['qs']:
        if it['type'] != 'program':
            continue
        q = it['q']
        b = prog_bank.get(q.get('i'))
        if b and (b.get('tests') != q.get('tests') or b.get('ans') != q.get('ans')):
            q['tests'] = b['tests']
            q['ans'] = b['ans']
            synced += 1
            for stdin, expected in q['tests']:
                got, err = run_py(q['ans'], stdin + '\n')
                if err or got is None or norm(got) != norm(expected):
                    errors.append('program ch%d i=%s 对齐题库后仍不符: %s' % (P['ch'], q['i'], err or norm(got or '')))
log.append('试卷 program 与题库对齐 %d 道' % synced)

# ---- 2c. 其余 cloze 补 targetOut ----
OUT_RE = re.compile(r'运行结果[：:]\s*\n(.*)\Z', re.S)
DYN = re.compile(r'\b(input\(|random\.|shuffle|randint|choice|datetime|now\(|today|time\.|sleep|open\(|os\.|Path|requests|urllib|uuid|exit\()')
# 动态/文件题：给出说明型目标输出（与题库风格一致），并把前提写进 sub
DYN_NOTE = {
    'open(': '（文件题：读取 test.txt 的内容并输出）',
    'input(': '（交互题：运行时需要输入，输出与输入有关）',
    'random.': '（随机题：输出由随机数决定，每次可能不同）',
}
added = 0
for P in quiz['papers']:
    for it in P['qs']:
        if it['type'] != 'cloze':
            continue
        q = it['q']
        if q.get('targetOut'):
            continue
        code = q['stem'].replace('______', q['opts'][q['ans']], 1)
        if DYN.search(code):
            note = None
            for k, v in DYN_NOTE.items():
                if k in code:
                    note = v
                    break
            q['targetOut'] = note or '（动态题：输出不固定）'
            if 'open(' in code and 'test.txt' in code:
                q['sub'] = '假设 test.txt 里只有一行 hello，横线处应填哪一行？'
            else:
                q['sub'] = '横线处应填哪一行？（目标输出见下方）'
            added += 1
            continue
        m = OUT_RE.search(str(q.get('why', '')))
        if not m:
            errors.append('cloze ch%d 无法从 why 提取运行结果: %r' % (P['ch'], q['stem'][:40]))
            continue
        target = m.group(1).replace('\r', '').strip()
        got, err = run_py(code)
        if err or got is None:
            errors.append('cloze ch%d 跑不通: %s' % (P['ch'], err))
            continue
        if norm(got) != norm(target):
            errors.append('cloze ch%d 输出与 why 不符: 实际[%s] why[%s]' % (P['ch'], norm(got), norm(target)))
            continue
        q['targetOut'] = target
        q['sub'] = '横线处应填哪一行？（目标输出见下方）'
        added += 1
        for i, o in enumerate(q['opts']):
            if i == q['ans']:
                continue
            g2, e2 = run_py(q['stem'].replace('______', o, 1))
            if not e2 and g2 is not None and norm(g2) == norm(target):
                errors.append('cloze ch%d 干扰项也等于目标: %r' % (P['ch'], o))
log.append('试卷 cloze 补 targetOut %d 道' % added)

# ============================================================ 3. 歧义 why
fix_why = 0
for x in quiz['single']:
    if re.fullmatch(r'正确答案是\s*[A-D]{1,4}\s*。?', str(x.get('why', ''))):
        x['why'] = 'print 默认在末尾换行；end="" 让这一行不换行，所以两次输出连在一起变成 AB。'
        fix_why += 1
log.append('single 歧义 why 修复 %d 条' % fix_why)

# ============================================================ 汇总
print('\n'.join(log))
print()
if errors:
    print('!! 校验未通过 %d 条：' % len(errors))
    for e in errors:
        print('  -', e)
    sys.exit(1)
print('全部实跑校验通过')
if APPLY:
    dump('points.json', pts)
    dump('quiz.json', quiz)
    print('已写回 points.json / quiz.json')
else:
    print('（dry-run，加 --apply 写回）')
