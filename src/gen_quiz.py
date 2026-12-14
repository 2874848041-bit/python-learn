# -*- coding: utf-8 -*-
"""生成题库：判断题、单选题、多选题、代码填空题、编程大题（情境贴近大一学习，考 Python 本身）。
前几种题型从知识点数据派生，编程大题手工编写。
"""
import json, random, re

random.seed(20261210)

with open('points.json', encoding='utf-8') as f:
    PTS = json.load(f)


def clean_code(c):
    """去掉纯注释行，返回代码字符串"""
    lines = [l for l in c.split('\n') if not l.strip().startswith('#') and l.strip()]
    return '\n'.join(lines)


# ---------- 判断题 ----------
# 从知识点的"常见坑"派生判断题：一半正确陈述，一半错误陈述
TRUE_PREFIX = ['正确', '对', '是']
def gen_judge(pts):
    out = []
    # 手写一批"错误说法"判断题，考查真正的易错点
    FALSE_BANK = [
        (1, '在 Python 中，变量名可以以数字开头。', False, '变量名不能以数字开头，2name 会报错。'),
        (1, 'print() 输出的内容默认以换行结尾。', True, 'print 默认 end 是换行符。'),
        (2, '字符串可以用下标直接修改某个字符。', False, '字符串不可变，s[0]="x" 会报错。'),
        (2, 'True 和 False 的首字母必须大写。', True, '写成 true/false 会报 NameError。'),
        (2, 'int("3.9") 能把字符串转成整数 3。', False, '带小数点的字符串不能直接用 int()，会报错。'),
        (3, '在 Python 中，7 / 2 的结果是 3。', False, '/ 的结果是浮点数 3.5，整除要用 //。'),
        (3, '比较两个数是否相等要用 ==，而不是 =。', True, '= 是赋值，== 才是比较。'),
        (3, '2 ** 3 ** 2 的计算结果是 64。', False, '幂运算右结合，结果是 2**(3**2)=512。'),
        (4, 'if 语句的条件后面可以不写冒号。', False, '条件后必须写冒号。'),
        (4, 'elif 可以写成 else if。', False, 'Python 用 elif，不写 else if。'),
        (4, '空字符串 "" 在 if 判断中被当作 False。', True, '空字符串是假值。'),
        (5, 'range(5) 会产生 0 到 5 共 6 个数。', False, 'range(5) 产生 0~4 共 5 个数，不含 5。'),
        (5, 'while 循环里忘了改变条件变量会导致死循环。', True, '条件一直为真就会无限循环。'),
        (5, 'break 会跳过本次循环进入下一次。', False, 'break 是跳出整个循环，continue 才是跳过本次。'),
        (6, '列表的下标从 1 开始。', False, '列表下标从 0 开始。'),
        (6, 'append() 一次可以添加多个元素到列表。', False, 'append 一次只加一个，多个要用 extend。'),
        (6, 'list.sort() 会返回排序后的新列表。', False, 'sort() 原地排序，返回 None。'),
        (6, '切片 nums[1:3] 包含下标 3 的元素。', False, '切片不含结束位置，只取下标 1、2。'),
        (7, '字典里可以有两个相同的键。', False, '键必须唯一，重复定义会覆盖前面的。'),
        (7, '字典可以用下标数字访问元素。', False, '字典按键访问，不是按下标。'),
        (7, '集合 set 会自动去掉重复元素。', True, '集合的元素天然唯一。'),
        (8, '字符串方法 upper() 会修改原字符串。', False, '字符串不可变，upper() 返回新字符串。'),
        (8, 'f-string 的 f 要写在引号后面。', False, 'f 要写在引号前面，如 f"..." 。'),
        (8, '"abc".find("z") 返回 -1。', True, 'find 找不到返回 -1。'),
        (9, '函数不写 return 会报错。', False, '没有 return 时函数返回 None。'),
        (9, '函数体不需要缩进。', False, '函数体必须缩进。'),
        (9, '默认参数可以放在普通参数前面。', False, '默认参数必须放在普通参数后面。'),
        (10, 'open 的 w 模式会清空原文件内容。', True, 'w 模式是覆盖写入。'),
        (10, 'try 里出错而没有 except 捕获，程序会崩溃。', True, '没捕获的异常会导致程序终止。'),
        (10, 'finally 里的代码只有在没出错时才执行。', False, 'finally 无论是否出错都会执行。'),
        (11, '类的方法第一个参数通常写 self。', True, '实例方法第一个参数是 self。'),
        (11, '创建对象时要把 self 传进去。', False, 'self 由 Python 自动传入。'),
        (12, 'import math 后可以直接写 sqrt(4)。', False, '要用 math.sqrt(4)，除非 from math import sqrt。'),
        (12, 'random.randint(1,6) 的结果可能包含 6。', True, 'randint 包含两端。'),
        (13, '用 sum() 可以求一个数字列表的总和。', True, 'sum 就是求和函数。'),
        (13, 'sorted() 会修改原来的列表。', False, 'sorted() 返回新列表，不改原列表。'),
        (13, '用字典可以统计每个元素出现的次数。', True, '字典的键值对很适合做计数统计。'),
    ]
    for ch, stem, ans, why in FALSE_BANK:
        out.append({'ch': ch, 'pid': -1, 'type': 'judge', 'stem': stem, 'ans': ans, 'why': why})
    # 再从知识点解释生成一些正确的判断题
    for p in pts:
        d = p['d'].strip()
        if len(d) < 8 or len(d) > 80:
            continue
        out.append({
            'ch': p['ch'], 'pid': p['i'], 'type': 'judge',
            'stem': d, 'ans': True,
            'why': p['t'] or ('这是 ' + p['n'] + ' 的正确描述。'),
        })
    return out


# ---------- 单选题 ----------
def gen_single(pts):
    out = []
    # 题型1：看代码选输出
    for p in pts:
        c = clean_code(p['c'])
        o = p['o'].strip()
        if not o or '(略' in o or '(随机' in o or '当前目录' in o:
            continue
        if len(o) > 120:
            continue
        # 干扰项：取其他知识点的输出
        pool = [q['o'].strip() for q in pts
                if q['i'] != p['i'] and q['o'].strip() and '(略' not in q['o']
                and '(随机' not in q['o'] and '当前' not in q['o']
                and 0 < len(q['o'].strip()) < 120]
        pool = list(dict.fromkeys(pool))
        random.shuffle(pool)
        wrongs = [x for x in pool if x != o][:3]
        if len(wrongs) < 3:
            continue
        opts = [o] + wrongs
        random.shuffle(opts)
        ans_idx = opts.index(o)
        out.append({
            'ch': p['ch'], 'pid': p['i'], 'type': 'single',
            'sub': '看代码，选输出结果',
            'stem': c,
            'opts': opts, 'ans': ans_idx,
            'why': p['x'] or ('正确答案是 ' + o.replace('\n', ' / ')),
        })
    return out


# ---------- 多选题 ----------
MULTI_BANK = [
    {'stem': '下面哪些是 Python 的基本数据类型？（选所有正确的）',
     'opts': ['int（整数）', 'float（浮点数）', 'str（字符串）', 'bool（布尔）'], 'ans': [0,1,2,3],
     'why': '这四种都是 Python 的基本数据类型。'},
    {'stem': '下面哪些是合法的 Python 变量名？（选所有正确的）',
     'opts': ['my_name', 'count2', '2name', '_hidden'], 'ans': [0,1,3],
     'why': '变量名不能以数字开头，所以 2name 不合法；其余都合法。'},
    {'stem': '下面哪些符号是 Python 的运算符？（选所有正确的）',
     'opts': ['+', '//', '**', '&&'], 'ans': [0,1,2],
     'why': 'Python 的逻辑与是 and，没有 && 这个运算符。'},
    {'stem': '下面哪些方法会修改原列表？（选所有正确的）',
     'opts': ['append()', 'sort()', 'reverse()', 'sorted()'], 'ans': [0,1,2],
     'why': 'sorted() 返回新列表，不改原列表；其余三个都是原地修改。'},
    {'stem': '下面哪些说法是正确的？（选所有正确的）',
     'opts': ['True 首字母要大写', 'None 表示空值', '字符串可以用下标修改', '列表用方括号表示'], 'ans': [0,1,3],
     'why': '字符串是不可变的，不能用下标修改元素。'},
    {'stem': '下面哪些是循环语句？（选所有正确的）',
     'opts': ['for', 'while', 'do-while', 'loop'], 'ans': [0,1],
     'why': 'Python 只有 for 和 while 两种循环，没有 do-while 和 loop。'},
    {'stem': '下面哪些函数可以求最小值或最大值？（选所有正确的）',
     'opts': ['min()', 'max()', 'sum()', 'len()'], 'ans': [0,1],
     'why': 'min 求最小，max 求最大；sum 求和，len 求长度。'},
    {'stem': '下面哪些是合法的注释写法？（选所有正确的）',
     'opts': ['# 注释', 'x = 1  # 注释', '// 注释', '/* 注释 */'], 'ans': [0,1],
     'why': 'Python 用 # 注释，// 和 /* */ 是其他语言的注释写法。'},
    {'stem': '关于函数，下面哪些说法正确？（选所有正确的）',
     'opts': ['函数用 def 定义', '可以有默认参数', '必须有 return 才有效', '函数体要缩进'], 'ans': [0,1,3],
     'why': '函数不一定要 return，没有 return 时返回 None。'},
    {'stem': '关于字典，下面哪些说法正确？（选所有正确的）',
     'opts': ['用花括号创建', '按键取值', '键可以重复', '可以用 get 安全取值'], 'ans': [0,1,3],
     'why': '字典的键必须唯一，重复定义后面的会覆盖前面的。'},
]
def gen_multi():
    out = []
    for i, m in enumerate(MULTI_BANK):
        out.append({
            'ch': 0, 'pid': -1, 'type': 'multi',
            'stem': m['stem'], 'opts': m['opts'], 'ans': m['ans'],
            'why': m['why'],
        })
    return out


# ---------- 代码填空 ----------
def gen_cloze(pts):
    out = []
    for p in pts:
        c = clean_code(p['c'])
        o = p['o'].strip()
        if not o or '(略' in o or '(随机' in o:
            continue
        lines = [l for l in c.split('\n') if l.strip()]
        if len(lines) < 2:
            continue
        # 挖掉最后一行有内容的
        idx = len(lines) - 1
        target = lines[idx]
        if len(target) < 4 or len(target) > 60:
            continue
        blanked = '\n'.join(lines[:idx] + ['______'])
        # 选项：正确答案 + 干扰
        pool = []
        for q in pts:
            ql = [l for l in clean_code(q['c']).split('\n') if l.strip()]
            if ql and q['i'] != p['i']:
                cand = ql[-1]
                if 4 <= len(cand) <= 60 and cand != target:
                    pool.append(cand)
        pool = list(dict.fromkeys(pool))
        random.shuffle(pool)
        wrongs = pool[:3]
        if len(wrongs) < 3:
            continue
        opts = [target] + wrongs
        random.shuffle(opts)
        out.append({
            'ch': p['ch'], 'pid': p['i'], 'type': 'cloze',
            'stem': blanked,
            'sub': '横线处应该填哪一行？',
            'opts': opts, 'ans': opts.index(target),
            'why': '完整代码是：\n' + c + '\n\n运行结果：\n' + o,
        })
    return out


# ---------- 编程大题（手工编写，情境贴近大一学习，考的是 Python 本身） ----------
PROGRAM_BANK = [
    # ch, 题目, 提示, 测试点[[stdin, expected],...], 参考代码
    (1, '输出Hello', '写程序输出一行：Hello', [['', 'Hello']], 'print("Hello")', False),
    (1, '两数之和', '读入两个整数（一行一个），输出它们的和。', [['3\n4', '7'], ['10\n20', '30']],
     'a=int(input())\nb=int(input())\nprint(a+b)', False),
    (2, '整数转字符串拼接', '读入一个整数n，输出 "n=" 接上n，如输入5输出 n=5。', [['5', 'n=5'], ['100', 'n=100']],
     'n=int(input())\nprint("n="+str(n))', False),
    (3, '计算圆面积', '读入半径r（浮点数），输出圆面积（π取3.14159），保留两位小数。',
     [['2', '12.57'], ['1', '3.14']], 'r=float(input())\nprint(f"{3.14159*r*r:.2f}")', False),
    (3, '整除与余数', '读入两个整数a b，输出a除以b的商和余数，空格分隔。',
     [['7\n2', '3 1'], ['10\n3', '3 1']], 'a=int(input())\nb=int(input())\nprint(a//b,a%b)', False),
    (4, '判断奇偶', '读入整数n，偶数输出"even"，奇数输出"odd"。',
     [['4', 'even'], ['7', 'odd']], 'n=int(input())\nprint("even" if n%2==0 else "odd")', False),
    (4, '成绩等级', '读入分数（0-100），>=90输出A，>=60输出B，否则输出C。',
     [['95', 'A'], ['70', 'B'], ['50', 'C']],
     's=int(input())\nif s>=90: print("A")\nelif s>=60: print("B")\nelse: print("C")', False),
    (4, '判断成绩正负差', '读入一个整数d（实际分与目标分的差），若d>=0输出"达标"，否则输出"未达标"。',
     [['5', '达标'], ['-3', '未达标']], 'd=int(input())\nprint("达标" if d>=0 else "未达标")', False),
    (5, '累加求和', '读入整数n，输出1+2+...+n的和。',
     [['5', '15'], ['10', '55']], 'n=int(input())\nprint(sum(range(1,n+1)))', False),
    (5, '打印星星', '读入整数n，输出n行星号，第i行i个星号。',
     [['3', '*\n**\n***'], ['2', '*\n**']], 'n=int(input())\nfor i in range(1,n+1):\n    print("*"*i)', False),
    (5, '求1到n的奇数', '读入n，输出1到n之间所有奇数，空格分隔。',
     [['5', '1 3 5'], ['6', '1 3 5']], 'n=int(input())\nprint(" ".join(str(i) for i in range(1,n+1) if i%2))', False),
    (6, '列表求和平均', '读入一行用空格分隔的整数，输出它们的和和平均值（保留1位小数），空格分隔。',
     [['1 2 3', '6 2.0'], ['10 20', '30 15.0']],
     'a=list(map(int,input().split()))\nprint(sum(a),f"{sum(a)/len(a):.1f}")', False),
    (6, '找出最大值', '读入一行空格分隔的整数，输出最大值。',
     [['3 9 2', '9'], ['1 5 3 7', '7']], 'a=list(map(int,input().split()))\nprint(max(a))', False),
    (6, '列表反转输出', '读入一行空格分隔的整数，反向输出，空格分隔。',
     [['1 2 3', '3 2 1'], ['5 6', '6 5']], 'a=input().split()\nprint(" ".join(a[::-1]))', False),
    (7, '词频统计', '读入一行单词（空格分隔），输出每个单词出现次数，格式：单词:次数，按首次出现顺序，空格分隔。',
     [['apple banana apple', 'apple:2 banana:1'], ['a b a a', 'a:3 b:1']],
     'w=input().split()\nd={}\nfor x in w: d[x]=d.get(x,0)+1\nprint(" ".join(f"{k}:{v}" for k,v in d.items()))', False),
    (7, '字典查询', '输入姓名，查对应年龄。预置字典{"Tom":18,"Jerry":17}，找到输出年龄，否则输出"not found"。',
     [['Tom', '18'], ['Lucy', 'not found']],
     'd={"Tom":18,"Jerry":17}\nn=input()\nprint(d.get(n,"not found"))', False),
    (8, '字符串反转', '读入一个字符串，输出它的反转。',
     [['hello', 'olleh'], ['abc', 'cba']], 'print(input()[::-1])', False),
    (8, '统计字母个数', '读入一个只含字母的字符串，输出其中元音字母(a,e,i,o,u,不区分大小写)的个数。',
     [['hello', '2'], ['Apple', '2']],
     's=input().lower()\nprint(sum(1 for c in s if c in "aeiou"))', False),
    (9, '函数求阶乘', '定义函数factorial(n)返回n的阶乘，读入n输出结果。',
     [['5', '120'], ['3', '6']],
     'def factorial(n):\n    r=1\n    for i in range(1,n+1): r*=i\n    return r\nprint(factorial(int(input())))', False),
    (9, '判断素数', '读入整数n，是素数输出"yes"否则输出"no"。',
     [['7', 'yes'], ['8', 'no'], ['2', 'yes']],
     'n=int(input())\nif n<2: print("no")\nelse:\n    for i in range(2,int(n**0.5)+1):\n        if n%i==0: print("no"); break\n    else: print("yes")', False),
    (10, '异常保护除法', '读入两个整数a b，输出a/b（保留2位小数）。若b为0，输出"error"而不是崩溃。',
     [['10\n4', '2.50'], ['5\n0', 'error']],
     'a,b=map(int,input().split())\ntry: print(f"{a/b:.2f}")\nexcept ZeroDivisionError: print("error")', False),
    (11, '定义学生类', '定义Student类，有name属性和say方法（输出"我是"+name）。读入名字创建对象并调用say。',
     [['小明', '我是小明'], ['Tom', '我是Tom']],
     'class Student:\n    def __init__(self,n): self.name=n\n    def say(self): print("我是"+self.name)\nStudent(input()).say()', False),
    (12, '随机数与种子', '读入整数种子n，先执行 random.seed(n)，再输出 random.randint(1,100) 的结果。',
     [['42', '82'], ['1', '18']],
     'import random\nn=int(input())\nrandom.seed(n)\nprint(random.randint(1,100))', False),
    (13, '统计实验数据', '读入一行空格分隔的测量值（浮点数），输出平均值和最大值（平均值保留2位小数），空格分隔。',
     [['1.0 2.0 3.0', '2.00 3.0'], ['10 20 30 40', '25.00 40.0']],
     'a=list(map(float,input().split()))\nprint(f"{sum(a)/len(a):.2f}",max(a))', False),
    (13, '成绩等级统计', '读入一行空格分隔的整数成绩，输出优秀(>=90)和及格(>=60)的人数，空格分隔。',
     [['95 70 88 45 92', '2 3'], ['60 59 100', '1 2']],
     'a=list(map(int,input().split()))\nex=sum(1 for x in a if x>=90)\npa=sum(1 for x in a if x>=60)\nprint(ex,pa)', False),
    (13, '课程表查询', '读入星期几（如"周一"），查课程表输出课程名。预置：周一高数、周二力学、周三Python、周四英语。查不到输出"没课"。',
     [['周一', '高数'], ['周三', 'Python'], ['周日', '没课']],
     'd={"周一":"高数","周二":"力学","周三":"Python","周四":"英语"}\nprint(d.get(input(),"没课"))', False),
    (13, '统计单词数', '读入一句话（单词用空格分隔），输出单词的总个数。',
     [['hello world', '2'], ['I love python very much', '5']],
     'print(len(input().split()))', False),
    (13, '找出最高分姓名', '读入若干行"姓名 分数"（空格分隔），以空行结束，输出分数最高者的姓名。',
     [['Tom 90\nJerry 85\n', 'Tom'], ['A 70\nB 95\nC 80\n', 'B']],
     'best=("" ,-1)\nwhile True:\n    s=input()\n    if not s: break\n    n,v=s.split()\n    if int(v)>best[1]: best=(n,int(v))\nprint(best[0])', False),
]


def gen_program():
    out = []
    idx = 0
    for ch, stem, hint, tests, code, is_phys in PROGRAM_BANK:
        out.append({
            'i': idx, 'ch': ch, 'pid': -1, 'type': 'program',
            'stem': stem, 'hint': hint,
            'tests': tests,
            'ans': code,
            'phys': is_phys,
        })
        idx += 1
    return out


# ---------- 闯关题（三层） ----------
def gen_levels(pts, program):
    """每章三层：照着敲(L1)、补填空(L2)、自己写(L3)。
    L1/L2 用手工编写、本地实跑验证过的题库(level_bank)，保证填对就能过；
    L3 用编程大题（多测试点判题）。"""
    import level_bank
    bank = level_bank.build_levels()   # {ch: {L1,L2,L3(空)}}
    out = []
    for ch in range(1, 14):
        b = bank.get(ch, {'L1': [], 'L2': []})
        # L3 自己写：该章编程题
        l3 = [{'qid': p['i']} for p in program if p['ch'] == ch][:3]
        out.append({
            'ch': ch,
            'L1': b['L1'], 'L2': b['L2'], 'L3': l3,
        })
    return out


# ---------- 章节试卷 ----------
def gen_papers(pts, judge, single, multi, cloze, program):
    papers = []
    for ch in range(1, 14):
        j = [x for x in judge if x['ch'] == ch]
        s = [x for x in single if x['ch'] == ch]
        c = [x for x in cloze if x['ch'] == ch]
        p = [x for x in program if x['ch'] == ch]
        # 多选从公共题库随机取2道
        m = random.sample(multi, min(2, len(multi)))
        questions = []
        for x in j[:3]:
            questions.append({'type': 'judge', 'q': x})
        for x in s[:4]:
            questions.append({'type': 'single', 'q': x})
        for x in m:
            questions.append({'type': 'multi', 'q': x})
        for x in c[:2]:
            questions.append({'type': 'cloze', 'q': x})
        for x in p[:2]:
            questions.append({'type': 'program', 'q': x})
        if len(questions) < 5:
            continue
        papers.append({'ch': ch, 'qs': questions})
    return papers


if __name__ == '__main__':
    judge = gen_judge(PTS)
    single = gen_single(PTS)
    multi = gen_multi()
    cloze = gen_cloze(PTS)
    program = gen_program()
    levels = gen_levels(PTS, program)
    papers = gen_papers(PTS, judge, single, multi, cloze, program)

    data = {
        'judge': judge, 'single': single, 'multi': multi,
        'cloze': cloze, 'program': program,
        'levels': levels, 'papers': papers,
    }
    with open('quiz.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print('判断题', len(judge), '单选题', len(single), '多选题', len(multi),
          '填空', len(cloze), '编程大题', len(program))
    print('闯关章节', len(levels), '试卷', len(papers))
    print('编程题(物理)', sum(1 for p in program if p['phys']))
