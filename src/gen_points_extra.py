# -*- coding: utf-8 -*-
"""补充知识点，头部格式：## 名称|难度|章节号"""
RAW_EXTRA = r'''
## 转义字符基础|1|1
反斜杠开头的字符序列表示特殊含义，比如 \n 换行、\t 制表。
C: print("a\\nb")   # 换行
   print("a\\tb")   # 制表符
O: a
   b
   a	b
T: 在字符串里写反斜杠本身要用 \\\\。
E: print("a\\nb")||a\nb

## print 的 end 参数|1|1
end 参数改变 print 的结尾，默认是换行，设为空就不换行。
C: print("A", end="")
   print("B")
O: AB
T: end 只影响当前这次 print。
E: print(1,end="")|print(2)||12

## 变量赋值顺序|1|1
Python 从右往左赋值，先算右边再存到左边。
C: a = 1
   b = a
   a = 2
   print(a, b)
O: 2 1
T: b=a 是把当时 a 的值复制给 b，之后 a 变了 b 不变。
E: x=3|y=x|x=9|print(y)||3

## input 转数字|1|1
input 读到的是字符串，做数学运算前要先转成数字。
C: a = int(input("输入a:"))
   b = int(input("输入b:"))
   print(a + b)
O: 输入a:3
   输入b:4
   7
T: 输入非数字内容时 int() 会报错，可以用 try 捕获。
E: (略：输入转数字)||(略)

## 字符串不可变|2|2
字符串一旦创建就不能修改内部字符，所有"修改"其实都是生成新字符串。
C: s = "abc"
   s2 = s.replace("a", "x")
   print(s, s2)
O: abc xbc
T: 想逐个字符修改，先转成列表，改完再 join 回去。
E: s="hi"|print(s.upper())||HI

## 布尔运算短路|3|2
and 和 or 会"短路"：and 前面为 False 就不算后面，or 前面为 True 就不算后面。
C: print(False and 1/0)
   print(True or 1/0)
O: False
   True
T: 短路特性可以用来避免错误，比如判断分母不为 0 再相除。
E: print(0 and 5)||0

## None 与 False 区别|3|2
None 表示"没有值"，False 是布尔假，两者不一样但都为假值。
C: print(None == False)
   print(bool(None), bool(False))
O: False
   False False
T: 判断一个值到底是不是 None 要用 is None。
E: print(None is False)||False

## 数字转字符串拼接|2|2
数字和字符串不能直接用 + 连接，要先转类型或用 f-string。
C: age = 20
   print("我" + str(age) + "岁")
   print(f"我{age}岁")
O: 我20岁
   我20岁
T: 推荐用 f-string，更简洁也不容易出错。
E: print("n"+str(1))||n1

## 整除判断奇偶|2|3
用取余 %2 判断奇偶：余 0 是偶数，余 1 是奇数。
C: for n in [2, 3]:
       if n % 2 == 0:
           print(n, "偶数")
       else:
           print(n, "奇数")
O: 2 偶数
   3 奇数
T: == 是比较，= 是赋值，别写错。
E: print(4%2==0)||True

## 浮点数精度问题|3|3
浮点数在电脑里用二进制表示，某些小数算出来会有微小误差。
C: print(0.1 + 0.2)
   print(round(0.1 + 0.2, 2))
O: 0.30000000000000004
   0.3
T: 比较浮点数是否相等时，不要用 ==，应判断差值是否小于很小的数。
E: print(0.1+0.2==0.3)||False

## 运算优先级练习|2|3
括号优先级最高，不确定时加括号最稳妥。
C: print((1 + 2) * 3)
   print(1 + 2 * 3)
   print(2 ** 3 ** 2)
O: 9
   7
   512
T: 幂运算 ** 是从右往左结合的，2**3**2 等于 2**(3**2)。
E: print(2+3*2)||8

## 比较运算链式|3|3
Python 支持链式比较，a < b < c 等价于 a<b 且 b<c。
C: x = 5
   print(1 < x < 10)
   print(1 < x < 3)
O: True
   False
T: 链式比较比写 and 更简洁，数学上也更直观。
E: print(2<3<4)||True

## if 判断字符串|2|4
if 后面可以是比较表达式，也可以是字符串（非空为真）。
C: name = "小明"
   if name:
       print("有名字")
   if name == "小明":
       print("是小明")
O: 有名字
   是小明
T: 空字符串 "" 为假，非空字符串为真。
E: if "":|    print("a")|else:|    print("b")||b

## 多重条件判断|3|4
用 and/or 组合多个条件，注意逻辑顺序。
C: score = 75
   if 60 <= score < 100:
       print("及格区间")
   if score > 90 or score < 60:
       print("优秀或不及格")
O: 及格区间
T: 60<=score<100 这种链式写法很 Pythonic。
E: x=5|if x>0 and x<10:|    print("ok")||ok

## 判断能否构成三角形|3|4
经典练习题：任意两边之和大于第三边。
C: a, b, c = 3, 4, 5
   if a+b>c and a+c>b and b+c>a:
       print("可以构成三角形")
   else:
       print("不行")
O: 可以构成三角形
T: 三个条件必须同时满足，用 and 连接。
E: (略：三角形判断)||(略)

## while 求累加|2|5
用 while 也能累加，注意循环条件的设计。
C: total = 0
   i = 1
   while i <= 5:
       total += i
       i += 1
   print(total)
O: 15
T: while 循环要手动更新计数变量，忘了会死循环。
E: n=3|s=0|while n:|    s+=n|    n-=1|print(s)||6

## for 遍历字典 keys|2|5
直接 for 遍历字典，遍历的是键。
C: d = {"a": 1, "b": 2}
   for k in d:
       print(k, d[k])
O: a 1
   b 2
T: 遍历时不要修改字典，否则可能出错；要改就先 list(d.items())。
E: d={"x":1}|for k in d:|    print(k)||x

## range 反向遍历|3|5
range(a, b, -1) 可以从 a 递减到 b+1。
C: for i in range(3, 0, -1):
       print(i)
O: 3
   2
   1
T: 步长为负数时，起始值要大于结束值，否则循环不执行。
E: print(list(range(3,0,-1)))||[3, 2, 1]

## 循环中的 else|3|5
循环也可以带 else，循环正常结束（没 break）时执行。
C: for i in range(3):
       print(i)
   else:
       print("循环自然结束")
O: 0
   1
   2
   循环自然结束
T: 一旦循环里执行了 break，else 就不执行。
E: (略：循环else)||(略)

## 打印菱形图案|3|5
综合循环打印图形，练习嵌套循环控制。
C: n = 3
   for i in range(1, n+1):
       print("*" * i)
O: *
   **
   ***
T: 字符串乘法配合循环能快速生成重复字符。
E: print("*"*3)||***

## 求阶乘|3|5
用循环计算阶乘 n! = 1*2*...*n。
C: n = 5
   result = 1
   for i in range(1, n+1):
       result *= i
   print(result)
O: 120
T: 累乘变量初始值必须是 1，不是 0。
E: (略：阶乘)||(略)

## 列表 append 循环|2|6
在循环里不断 append 可以构建列表。
C: squares = []
   for i in range(4):
       squares.append(i*i)
   print(squares)
O: [0, 1, 4, 9]
T: 空列表要先在循环外创建，否则每次都被重置。
E: a=[]|[a.append(i) for i in range(2)]|print(a)||[0, 1]

## 列表成员判断效率|3|6
列表查找是线性的，元素越多越慢；频繁查找用集合。
C: nums = list(range(10000))
   print(9999 in nums)
   s = set(nums)
   print(9999 in s)
O: True
   True
T: 集合查找是常数时间，数据量大时差别明显。
E: print(2 in {1,2,3})||True

## 列表排序 key|3|6
sort 的 key 参数指定排序依据。
C: words = ["aaa", "a", "aa"]
   words.sort(key=len)
   print(words)
O: ['a', 'aa', 'aaa']
T: key 是一个函数，sort 用它处理后的值来排序。
E: print(sorted(["bb","a"],key=len))||['a', 'bb']

## 列表 pop 栈|3|6
列表可以当栈用：append 入栈，pop 出栈，后进先出。
C: stack = []
   stack.append(1)
   stack.append(2)
   print(stack.pop())
   print(stack.pop())
O: 2
   1
T: 栈是后进先出（LIFO），和队列的先进先出不同。
E: s=[]|s.append(1)|s.append(2)|print(s.pop())||2

## 列表 del 删除|2|6
del 可以按位置删除列表元素。
C: nums = [1, 2, 3, 4]
   del nums[1]
   print(nums)
   del nums[1:3]
   print(nums)
O: [1, 3, 4]
   [1]
T: del 也能删除变量，del nums 整个列表就没了。
E: a=[1,2]|del a[0]|print(a)||[2]

## 列表复制陷阱|3|6
直接赋值是两个变量指向同一个列表，改一个另一个也变。
C: a = [1, 2]
   b = a
   b.append(3)
   print(a)
   c = a.copy()
   c.append(4)
   print(a)
O: [1, 2, 3]
   [1, 2, 3]
T: 想复制一份独立的列表，用 a.copy() 或 a[:]。
E: a=[1]|b=a.copy()|b.append(2)|print(a)||[1]

## 列表切片反转|2|6
切片 [::-1] 可以反转列表，生成一个新列表。
C: nums = [1, 2, 3]
   print(nums[::-1])
   print(nums)
O: [3, 2, 1]
   [1, 2, 3]
T: 切片生成新列表；reverse() 是原地反转，两者不同。
E: print([1,2,3][::-1])||[3, 2, 1]

## 字典嵌套|3|7
字典的值可以是另一个字典，形成嵌套结构。
C: data = {"小明": {"语文": 90, "数学": 85}}
   print(data["小明"]["语文"])
   data["小明"]["英语"] = 88
   print(data)
O: 90
   {'小明': {'语文': 90, '数学': 85, '英语': 88}}
T: 多层取值要一层一层用方括号。
E: d={"a":{"b":1}}|print(d["a"]["b"])||1

## 字典 setdefault|3|7
setdefault 在键不存在时设置默认值并返回。
C: d = {}
   d.setdefault("count", 0)
   d["count"] += 1
   print(d)
O: {'count': 1}
T: 键已存在时 setdefault 不修改，返回原值。
E: d={}|d.setdefault("x",5)|print(d["x"])||5

## 集合添加删除|2|7
集合用 add 添加元素，remove/discard 删除。
C: s = {1, 2}
   s.add(3)
   s.discard(9)
   print(s)
O: {1, 2, 3}
T: remove 删除不存在的元素会报错，discard 不会。
E: s={1}|s.add(2)|print(s)||{1, 2}

## 集合对称差|3|7
对称差 ^ 取两个集合各自独有的部分。
C: a = {1, 2, 3}
   b = {2, 3, 4}
   print(a ^ b)
O: {1, 4}
T: 对称差 = 并集 - 交集，即两边不重复的部分。
E: print({1,2}^{2,3})||{1, 3}

## 字典有序性|3|7
Python 3.7 起字典保持插入顺序，可以按顺序遍历。
C: d = {}
   d["z"] = 1
   d["a"] = 2
   print(list(d.keys()))
O: ['z', 'a']
T: 老版本 Python 字典无序，写代码时不要依赖顺序。
E: d={"b":1,"a":2}|print(list(d))||['b', 'a']

## 字符串 capitalize|2|8
capitalize() 让字符串首字母大写，其余小写。
C: print("hello WORLD".capitalize())
   print("hello world".title())
O: Hello world
   Hello World
T: title 让每个单词首字母大写，capitalize 只管第一个字母。
E: print("abc".capitalize())||Abc

## 字符串 partition|3|8
partition(分隔符) 把字符串分成三段：前、分隔符、后。
C: s = "a:b:c"
   print(s.partition(":"))
O: ('a', ':', 'b:c')
T: 返回的是元组，即使找不到分隔符也会返回三段。
E: print("a-b".partition("-"))||('a', '-', 'b')

## 字符串 count|2|8
count() 统计子串出现的次数。
C: s = "banana"
   print(s.count("a"))
   print(s.count("na"))
O: 3
   2
T: count 不重叠统计，比如 "aaa".count("aa") 是 1 不是 2。
E: print("aa".count("a"))||2

## 字符串 isspace|2|8
isspace() 判断字符串是否全是空白字符。
C: print("   ".isspace())
   print("a b".isspace())
O: True
   False
T: 空字符串 "" 的 isspace() 是 False。
E: print(" ".isspace())||True

## 字符串 startswith 元组|3|8
startswith 可以接收元组，判断是否以其中任意一个开头。
C: s = "test.py"
   print(s.endswith((".py", ".txt")))
O: True
T: 传元组可以一次判断多种后缀，比多次调用方便。
E: print("a.py".endswith((".py",".js")))||True

## 函数文档字符串|3|9
函数开头的三引号字符串是文档字符串，说明函数用途。
C: def add(a, b):
       """返回两个数的和"""
       return a + b
   print(add.__doc__)
O: 返回两个数的和
T: 文档字符串用三引号，紧跟着 def 的下一行。
E: def f():|    """说明"""|print(f.__doc__)||说明

## 函数返回多个值本质|3|9
函数 return a, b 返回的是元组。
C: def f():
       return 1, 2
   r = f()
   print(r, type(r))
O: (1, 2) <class 'tuple'>
T: 可以用元组解包接收，也可以直接当元组用。
E: print((lambda: (1,2))())||(1, 2)

## 参数位置与关键字|3|9
调用时可以用 参数名=值 的方式，按名字传参。
C: def info(name, age):
       print(name, age)
   info("小明", 18)
   info(age=18, name="小红")
O: 小明 18
   小红 18
T: 关键字参数要放在位置参数后面。
E: def f(a,b):|    print(a,b)|f(b=2,a=1)||1 2

## 可变参数 args|3|9
*args 接收任意多个位置参数，存成元组。
C: def add_all(*nums):
       return sum(nums)
   print(add_all(1, 2, 3))
   print(add_all(1, 2, 3, 4))
O: 6
   10
T: *args 要放在普通参数后面。
E: def f(*a):|    print(a)|f(1,2)||(1, 2)

## 关键字参数 kwargs|3|9
**kwargs 接收任意多个关键字参数，存成字典。
C: def show(**info):
       print(info)
   show(name="小明", age=18)
O: {'name': '小明', 'age': 18}
T: **kwargs 要放在参数列表最后。
E: def f(**kw):|    print(kw)|f(a=1)||{'a': 1}

## 函数打印与返回区别|2|9
print 是显示出来，return 是把值交回给调用者，两者不同。
C: def f1():
       print(1)
   def f2():
       return 2
   a = f1()
   b = f2()
   print(a, b)
O: 1
   None 2
T: 没有 return 的函数返回 None；别把 print 当 return 用。
E: def f():|    return 3|print(f())||3

## 全局变量 global|3|9
函数内想修改全局变量，要用 global 声明。
C: count = 0
   def add():
       global count
       count += 1
   add()
   print(count)
O: 1
T: 不声明 global 时，函数内的赋值会创建局部变量。
E: (略：global)||(略)

## 高阶函数|3|9
函数可以作为参数传给另一个函数。
C: def apply(f, x):
       return f(x)
   print(apply(lambda n: n*2, 5))
O: 10
T: 能接收函数作为参数的函数叫高阶函数。
E: print(apply(abs, -3)) if False else print(abs(-3))||3

## 文件逐行读取|3|10
readlines() 把文件每行读成一个列表元素。
C: # 假设 a.txt 有两行：abc / def
   with open("a.txt", encoding="utf-8") as f:
       lines = f.readlines()
   print(lines[0].strip())
O: abc
T: 读出来的行带换行符 \n，用 strip() 去掉。
E: (略：逐行读取)||(略)

## 文件写入数字|3|10
写入文件时数字要先转成字符串。
C: # with open("n.txt","w") as f:
   #     f.write(str(100))
   print("数字写入要 str() 转换")
O: 数字写入要 str() 转换
T: f.write() 只接受字符串，传数字会报错。
E: (略：写数字)||(略)

## 捕获多个异常|3|10
except 可以同时捕获多种错误类型。
C: try:
       x = int("abc")
   except (ValueError, TypeError) as e:
       print("出错了:", type(e).__name__)
O: 出错了: ValueError
T: 用括号把多个异常类型包起来；as e 可以拿到异常对象。
E: (略：多异常)||(略)

## raise 主动抛错|3|10
raise 用来主动抛出一个错误。
C: def check(n):
       if n < 0:
           raise ValueError("不能是负数")
       return n
   print(check(5))
O: 5
T: 主动抛错用于参数校验，让调用者知道哪里不对。
E: (略：raise)||(略)

## finally 清理|3|10
finally 里的代码无论是否出错都会执行，适合做清理。
C: try:
       print("尝试")
   finally:
       print("清理")
O: 尝试
   清理
T: 即使 try 里有 return，finally 也会执行。
E: (略：finally)||(略)

## 类属性与实例属性|3|11
类属性属于类，所有对象共享；实例属性每个对象独有。
C: class Student:
       school = "一中"   # 类属性
   a = Student()
   b = Student()
   a.name = "小明"       # 实例属性
   print(a.school, b.school)
O: 一中 一中
T: 改类属性影响所有对象；改实例属性只影响自己。
E: class A:|    x=1|print(A().x)||1

## 类方法 self|3|11
self 代表对象自己，通过它访问对象的属性和方法。
C: class Counter:
       def __init__(self):
           self.n = 0
       def add(self):
           self.n += 1
   c = Counter()
   c.add()
   print(c.n)
O: 1
T: 调用方法时不用传 self，Python 自动传。
E: class C:|    def f(self):|        return 1|print(C().f())||1

## 继承基础|3|11
子类继承父类的属性和方法，用 class 子类(父类)。
C: class Animal:
       def speak(self):
           print("叫")
   class Dog(Animal):
       pass
   d = Dog()
   d.speak()
O: 叫
T: 子类自动拥有父类的方法，不用重新写。
E: class A:|    def f(self):|        print(1)|class B(A):|    pass|B().f()||1

## 方法重写|3|11
子类可以定义和父类同名的方法，覆盖父类行为。
C: class Animal:
       def speak(self):
           print("叫")
   class Dog(Animal):
       def speak(self):
           print("汪汪")
   Dog().speak()
O: 汪汪
T: 重写时方法名要完全一样。
E: (略：方法重写)||(略)

## super 调用父类|3|11
super() 可以在子类里调用父类的方法。
C: class A:
       def f(self):
           print("A")
   class B(A):
       def f(self):
           super().f()
           print("B")
   B().f()
O: A
   B
T: super() 常用于先执行父类逻辑再加自己的逻辑。
E: (略：super)||(略)

## __str__ 方法|3|11
__str__ 定义对象的字符串表示，print 对象时调用。
C: class Point:
       def __init__(self, x, y):
           self.x, self.y = x, y
       def __str__(self):
           return f"({self.x},{self.y})"
   print(Point(1, 2))
O: (1,2)
T: __str__ 必须返回字符串。
E: (略：str方法)||(略)

## import as 别名|2|12
import ... as ... 给模块起别名，写起来更短。
C: import math as m
   print(m.sqrt(9))
   import random as r
   print(r.randint(1, 1))
O: 3.0
   1
T: 别名只在当前文件有效，是常用写法。
E: import math as m|print(m.pi)||3.141592653589793

## from import|2|12
from 模块 import 功能 可以直接使用功能名，不用加模块前缀。
C: from math import sqrt, pi
   print(sqrt(16))
   print(pi)
O: 4.0
   3.141592653589793
T: from 导入后直接用名字，但可能和自己的变量重名，要小心。
E: from math import sqrt|print(sqrt(4))||2.0

## datetime 当前时间|3|12
datetime.now() 获取当前的日期和时间。
C: from datetime import datetime
   now = datetime.now()
   print(now.year, now.month, now.day)
O: (当前年月日)
T: 需要用 from datetime import datetime，注意名字重复。
E: (略：当前时间)||(略)

## datetime 格式化|3|12
strftime 把日期时间格式化成字符串。
C: from datetime import datetime
   d = datetime(2026, 1, 1)
   print(d.strftime("%Y-%m-%d"))
O: 2026-01-01
T: %Y 四位年，%m 两位月，%d 两位日。
E: (略：日期格式化)||(略)

## json dumps|3|12
json.dumps 把 Python 对象转成 JSON 字符串。
C: import json
   d = {"name": "小明", "age": 18}
   s = json.dumps(d, ensure_ascii=False)
   print(s)
O: {"name": "小明", "age": 18}
T: ensure_ascii=False 让中文正常显示，否则会变成 \u 编码。
E: (略：json.dumps)||(略)

## json loads|3|12
json.loads 把 JSON 字符串转回 Python 对象。
C: import json
   s = '{"a": 1}'
   d = json.loads(s)
   print(d["a"])
O: 1
T: JSON 的键和字符串必须用双引号。
E: (略：json.loads)||(略)

## 统计实验数据平均值|2|13
把一组测量值放进列表，求平均值——实验报告里最常用的数据处理。
C: data = [1.02, 0.98, 1.01, 0.99]
   avg = sum(data) / len(data)
   print(f"平均值 {avg:.3f}")
O: 平均值 1.000
T: 测量值是浮点数，sum 和 len 一样能用。
E: a=[1.0,2.0]|print(sum(a)/len(a))||1.5

## 找出异常数据|3|13
用循环找出一组数据里超出正常范围的值，实验数据清洗的常见操作。
C: data = [10, 11, 99, 12]
   for x in data:
       if x > 50:
           print("异常值", x)
O: 异常值 99
T: 判断条件按实际需求定，这里是大于 50 算异常。
E: for x in [1,9,2]:|    if x>5: print(x)||9

## 统计成绩等级|3|13
用字典统计各等级的人数：优秀/及格/不及格。
C: scores = [92, 58, 85, 45, 90]
   stat = {"优秀":0, "及格":0, "不及格":0}
   for s in scores:
       if s >= 90: stat["优秀"] += 1
       elif s >= 60: stat["及格"] += 1
       else: stat["不及格"] += 1
   print(stat)
O: {'优秀': 2, '及格': 1, '不及格': 2}
T: 字典计数要先给每个键设初始值 0。
E: d={"a":0}|d["a"]+=1|print(d)||{'a': 1}

## 课程表查询|2|13
用字典存星期到课程的映射，输入星期查课程。
C: schedule = {"周一":"高数", "周二":"力学", "周三":"Python"}
   day = "周二"
   print(schedule.get(day, "没课"))
O: 力学
T: get 带默认值，查不到时不会报错。
E: d={"Mon":"A"}|print(d.get("Sun","无"))||无

## 综合 石头剪刀布|3|13
综合 random 和条件判断做小游戏。
C: import random
   choices = ["石头", "剪刀", "布"]
   me = choices[0]
   cpu = random.choice(choices)
   print("我:", me, "电脑:", cpu)
O: 我: 石头 电脑: (随机)
T: 判断胜负要考虑三种情况的循环关系。
E: (略：猜拳)||(略)

## 综合 计算器|3|13
用函数封装加减乘除，做一个简单计算器。
C: def calc(a, b, op):
       if op == "+":
           return a + b
       elif op == "-":
           return a - b
       return None
   print(calc(3, 2, "+"))
O: 5
T: 实际项目要考虑除数为 0 等异常情况。
E: (略：计算器)||(略)

## 综合 统计字符|3|13
统计字符串中每个字符出现的次数。
C: s = "aabbc"
   d = {}
   for c in s:
       d[c] = d.get(c, 0) + 1
   print(d)
O: {'a': 2, 'b': 2, 'c': 1}
T: get 的默认值让计数逻辑很简洁。
E: (略：字符统计)||(略)

## 综合 冒泡排序|3|13
经典排序算法，相邻元素两两比较交换。
C: nums = [3, 1, 2]
   for i in range(len(nums)):
       for j in range(len(nums)-1-i):
           if nums[j] > nums[j+1]:
               nums[j], nums[j+1] = nums[j+1], nums[j]
   print(nums)
O: [1, 2, 3]
T: 内层循环次数随 i 递减，因为大的数已经"浮"到后面了。
E: (略：冒泡排序)||(略)

## 综合 二分查找|3|13
在有序列表里用二分法查找，效率比逐个找高。
C: nums = [1, 3, 5, 7, 9]
   target = 7
   left, right = 0, len(nums)-1
   while left <= right:
       mid = (left + right) // 2
       if nums[mid] == target:
           print("找到位置", mid)
           break
       elif nums[mid] < target:
           left = mid + 1
       else:
           right = mid - 1
O: 找到位置 3
T: 二分查找要求列表必须先排序好。
E: (略：二分查找)||(略)

## 综合 文件词频统计|3|13
读文件并统计词频，是综合实战的好练习。
C: # 假设 words.txt 有若干单词，空格分隔
   # with open("words.txt", encoding="utf-8") as f:
   #     words = f.read().split()
   print("思路：读文件 → split → 字典计数 → 排序输出")
O: 思路：读文件 → split → 字典计数 → 排序输出
T: 处理大文件时考虑逐行读，别一次性全读进内存。
E: (略：文件词频)||(略)
'''
