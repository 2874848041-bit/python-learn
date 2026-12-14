# -*- coding: utf-8 -*-
"""手工编写并实测验证的代码闯关 L1/L2 题库，按章节组织。
每题结构：
  L1: name, code(完整可跑), out(实测输出)
  L2: name, code(挖空,最后一行为______), ans(填的答案行), out(整段跑通的实测输出), tip(思路提示)
"""
import io, contextlib

# L2：(章, 考点名, 挖空代码, 答案行, 思路提示)
# 挖空代码最后一行为 ______；out 由「挖空代码替换答案后实跑」自动生成，保证一致。
L2_BANK = [
    # 第1章 初识
    (1, 'print 输出', 'print("你好")\n______', 'print(3 + 5)', 'print() 会把括号里的内容打印到屏幕；这里要打印一个算式的结果。'),
    (1, '变量赋值', 'name = "小明"\n______', 'print(name)', '变量 name 存了字符串，用 print() 把它显示出来。'),
    (1, '注释', 'x = 5\n______\nprint(x)', '# 这是一行注释', '注释以 # 开头，不会被 Python 执行，写什么都行。'),
    # 第2章 数据类型
    (2, '整数运算', 'a = 10\nb = 3\n______', 'print(a + b)', '把两个整数相加后用 print 输出。'),
    (2, '字符串拼接', 's = "Hi"\n______', 'print(s + "!")', '字符串用 + 号拼接，注意引号。'),
    (2, '类型转换', 'x = "123"\n______', 'print(int(x) + 1)', 'int() 把字符串转成整数，再参与加法。'),
    # 第3章 运算
    (3, '算术运算', 'a, b = 7, 2\n______', 'print(a / b)', '斜杠 / 做普通除法，结果是浮点数。'),
    (3, '整除取余', 'a, b = 7, 2\n______', 'print(a // b, a % b)', '// 是整除，% 是取余数，用逗号一起打印。'),
    (3, '比较运算', 'x = 5\n______', 'print(x > 3)', '比较运算结果是布尔值 True 或 False。'),
    # 第4章 条件
    (4, 'if 判断', 'age = 18\nif age >= 18:\n    ______', 'print("成年")', 'if 条件成立时执行缩进块；这里满足条件，打印一句话。注意答案要带 4 个空格缩进。'),
    (4, 'if else', 'score = 55\nif score >= 60:\n    print("及格")\nelse:\n    ______', 'print("不及格")', 'else 分支在条件不成立时执行，55 分走else。答案要带 4 个空格缩进。'),
    (4, '多重条件', 'x = 0\nif x > 0:\n    print("正")\nelif x < 0:\n    print("负")\nelse:\n    ______', 'print("零")', 'x 等于 0，前两个条件都不满足，走 else。答案带 4 空格缩进。'),
    # 第5章 循环
    (5, 'for 循环', 'for i in range(3):\n    ______', 'print(i)', 'for 循环里缩进的语句会重复执行，i 依次取 0、1、2。答案带 4 空格缩进。'),
    (5, 'while 循环', 'n = 3\nwhile n > 0:\n    print(n)\n    ______', 'n = n - 1', 'while 循环里要让 n 变小，否则死循环。答案带 4 空格缩进。'),
    (5, '累加求和', 'total = 0\nfor i in range(1, 5):\n    ______\nprint(total)', 'total = total + i', '循环里把 i 累加到 total，最后打印总和。答案带 4 空格缩进。'),
    # 第6章 列表
    (6, '列表索引', 'nums = [10, 20, 30]\n______', 'print(nums[1])', '列表下标从 0 开始，第 2 个元素下标是 1。'),
    (6, '列表 append', 'nums = [1, 2]\nnums.append(3)\n______', 'print(nums)', 'append() 在列表末尾加一个元素，然后打印整个列表。'),
    (6, '列表长度', 'nums = [1, 2, 3, 4]\n______', 'print(len(nums))', 'len() 返回元素个数。'),
    # 第7章 字典与集合
    (7, '字典取值', 'd = {"a": 1, "b": 2}\n______', 'print(d["b"])', '字典用键取值，键 "b" 对应 2。'),
    (7, '字典新增', 'd = {"a": 1}\nd["b"] = 2\n______', 'print(d)', '给字典不存在的键赋值就是新增，然后打印字典。'),
    (7, '集合去重', 's = {1, 2, 2, 3}\n______', 'print(s)', '集合自动去重，重复的 2 只保留一个。'),
    # 第8章 字符串进阶
    (8, '字符串切片', 's = "hello"\n______', 'print(s[1:3])', '切片 [起点:终点]，终点不包含，取下标 1 和 2 的字符。'),
    (8, '字符串方法', 's = "  hi  "\n______', 'print(s.strip())', 'strip() 去掉字符串首尾空白。'),
    (8, '字符串格式化', 'name = "小明"\n______', 'print(f"你好，{name}")', 'f-string 用花括号把变量嵌进字符串。'),
    # 第9章 函数
    (9, '定义函数', 'def greet():\n    print("你好")\n______', 'greet()', '定义函数后要调用它才会执行。注意调用行顶格，不要缩进。'),
    (9, '函数参数', 'def add(a, b):\n    print(a + b)\n______', 'add(3, 4)', '调用函数时传入两个参数。调用行顶格。'),
    (9, '返回值', 'def square(x):\n    return x * x\n______', 'print(square(5))', 'return 把结果返回，用 print 包住调用才能看到结果。调用行顶格。'),
    # 第10章 文件与异常
    (10, '异常捕获', 'try:\n    x = 1 / 0\nexcept ZeroDivisionError:\n    ______', 'print("出错了")', '除零会抛异常，被 except 捕获后执行这里的语句。答案带 4 空格缩进。'),
    (10, 'finally', 'try:\n    x = 10\nfinally:\n    ______', 'print("一定执行")', 'finally 块无论是否出错都会执行。答案带 4 空格缩进。'),
    (10, '字符串转数字', 's = "abc"\ntry:\n    n = int(s)\nexcept ValueError:\n    ______', 'print("不是数字")', 'int("abc") 会抛 ValueError，被 except 捕获。答案带 4 空格缩进。'),
    # 第11章 面向对象
    (11, '定义类', 'class Dog:\n    def bark(self):\n        print("汪汪")\nd = Dog()\n______', 'd.bark()', '创建对象后，用对象名.方法名() 调用方法。调用行顶格。'),
    (11, '实例属性', 'class Student:\n    pass\ns = Student()\ns.name = "小明"\n______', 'print(s.name)', '可以动态给对象加属性，再用 对象.属性 读取。顶格。'),
    (11, '构造方法', 'class P:\n    def __init__(self, n):\n        self.name = n\np = P("小红")\n______', 'print(p.name)', '构造时传入的参数存进了 self.name，创建对象后读出来。顶格。'),
    # 第12章 标准库
    (12, 'math 开方', 'import math\n______', 'print(math.sqrt(16))', 'math.sqrt() 计算平方根。'),
    (12, 'random 范围', 'import random\nrandom.seed(1)\n______', 'print(random.randint(1, 10))', '固定种子后随机结果确定，randint 含两端。'),
    (12, 'time 格式化', 'import time\nt = 0\n______', 'print(time.strftime("%H:%M", time.localtime(t)))', '用 strftime 把时间戳格式化成时间字符串。'),
    # 第13章 综合
    (13, '列表求和', 'scores = [88, 92, 75]\n______', 'print(sum(scores))', '内置 sum() 直接对列表求和。'),
    (13, '找最大值', 'scores = [88, 92, 75]\n______', 'print(max(scores))', '内置 max() 返回最大值。'),
    (13, '统计个数', 'words = ["a", "b", "a", "c"]\n______', 'print(words.count("a"))', '列表的 count() 统计某元素出现次数。'),
]

# L1：(章, 考点名, 完整代码)  —— 输出由实跑生成
L1_BANK = [
    (1, 'print 输出', 'print("你好，Python")\nprint(123)'),
    (1, '变量', 'x = 10\nprint(x)'),
    (2, '整数与字符串', 'a = 5\ns = "个"\nprint(a, s)'),
    (2, '类型转换', 'print(int("3") + 2)'),
    (3, '四则运算', 'print(7 + 3)\nprint(7 * 3)\nprint(7 / 2)'),
    (3, '整除取余', 'print(7 // 2)\nprint(7 % 2)'),
    (4, '条件判断', 'score = 85\nif score >= 60:\n    print("及格")'),
    (5, 'for 循环', 'for i in range(3):\n    print(i)'),
    (5, 'while 循环', 'n = 3\nwhile n > 0:\n    print(n)\n    n = n - 1'),
    (6, '列表', 'nums = [1, 2, 3]\nprint(nums)\nprint(nums[0])'),
    (6, '列表操作', 'nums = [1, 2]\nnums.append(3)\nprint(nums)'),
    (7, '字典', 'd = {"a": 1}\nd["b"] = 2\nprint(d)'),
    (7, '集合去重', 'print({1, 2, 2, 3})'),
    (8, '切片', 's = "hello"\nprint(s[1:3])'),
    (8, 'strip', 'print("  hi  ".strip())'),
    (9, '函数', 'def add(a, b):\n    return a + b\nprint(add(2, 3))'),
    (10, '异常捕获', 'try:\n    x = int("abc")\nexcept ValueError:\n    print("转换失败")'),
    (11, '类', 'class Dog:\n    def bark(self):\n        print("汪汪")\nd = Dog()\nd.bark()'),
    (12, 'math', 'import math\nprint(round(math.sqrt(2), 3))'),
    (13, '综合', 'scores = [88, 92, 75]\nprint(sum(scores))\nprint(max(scores))'),
]


def run(code):
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            exec(compile(code, '<c>', 'exec'), {})
        return True, buf.getvalue().rstrip('\n')
    except Exception as e:
        return False, type(e).__name__ + ': ' + str(e)


def build_levels():
    """生成 levels 数据：L1/L2 都用实测输出，保证填对就能过。
    挖空行的缩进放进题面骨架，ans 只存去掉缩进的核心代码，用户无需手输空格。"""
    levels = {}
    for ch in range(1, 14):
        L1, L2 = [], []
        for c, name, code in L1_BANK:
            if c != ch:
                continue
            ok, out = run(code)
            if ok:
                L1.append({'code': code, 'out': out, 'name': name})
        for c, name, blank, ans, tip in L2_BANK:
            if c != ch:
                continue
            full = blank.replace('______', ans)
            ok, out = run(full)
            if ok:
                # 把答案行的前导缩进移到题面占位符前，ans 存去缩进核心
                indent = ans[:len(ans) - len(ans.lstrip())]
                core = ans.strip()
                # blank 里占位符前补上缩进（若占位符行本身没带缩进）
                blank_lines = blank.split('\n')
                for i, ln in enumerate(blank_lines):
                    if '______' in ln and not ln.startswith((' ', '\t')) and indent:
                        blank_lines[i] = indent + ln
                blank2 = '\n'.join(blank_lines)
                L2.append({'code': blank2, 'ans': core, 'out': out, 'name': name, 'tip': tip})
        levels[ch] = {'ch': ch, 'L1': L1, 'L2': L2, 'L3': []}
    return levels


if __name__ == '__main__':
    levels = build_levels()
    for ch in range(1, 14):
        L = levels[ch]
        print(f'第{ch:2d}章: L1={len(L["L1"])} L2={len(L["L2"])}')
    import json
    json.dump(levels, open('levels_bank.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
