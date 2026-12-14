# -*- coding: utf-8 -*-
"""生成 Python 学习 App 的知识点数据 PY_POINTS。
数据用紧凑文本块书写，由本脚本解析成 JSON。
每个知识点格式：
## 名称|难度(1入门2核心3进阶)
解释(一行)
C: 代码行1 # 行讲解
   代码行2 # 行讲解
O: 输出行1
   输出行2
T: 常见坑
E: 代码示例||输出  (可多行，每行一条示例)
"""
import json, re, sys
from gen_points_extra import RAW_EXTRA

CHAPTERS = [
    (1, "第一印象", "认识 Python，写出第一行代码"),
    (2, "数据类型", "数字、字符串、布尔值与类型转换"),
    (3, "运算与表达式", "算术、比较、逻辑运算"),
    (4, "条件判断", "if / elif / else 让程序做选择"),
    (5, "循环", "for / while 重复做事"),
    (6, "列表", "有序的数据集合"),
    (7, "字典与集合", "键值对与去重"),
    (8, "字符串进阶", "常用的字符串处理方法"),
    (9, "函数", "把代码打包复用"),
    (10, "文件与异常", "读写文件与错误处理"),
    (11, "面向对象入门", "类与对象"),
    (12, "常用标准库", "random / datetime / os / json"),
    (13, "综合小项目", "把学到的串起来做点东西"),
]

RAW = r'''
## print 输出|1
print 把括号里的东西显示在屏幕上，是最常用的输出命令。
C: print("你好，Python")   # 输出一行文字
   print(123)              # 输出数字，不用加引号
   print(3 + 5)            # 输出表达式的结果
O: 你好，Python
   123
   8
T: 文字要加引号，数字不用加；引号要用英文的。
E: print("Hello")||Hello
   print(100)||100

## 注释|1
注释是写给人看的说明，Python 运行时会跳过它，用 # 开头。
C: # 这是一行注释，程序不会执行
   print("看我")  # 这行后面的也是注释
O: 看我
T: # 只对当前行有效，换行后要重新写 #。
E: # 注释示例||(无输出)
   print(1) # 输出1||1

## 变量|1
变量像一个贴了标签的盒子，用来存放数据，之后用标签名取出来。
C: name = "小明"   # 把"小明"存进 name 这个盒子
   age = 18        # 存一个数字
   print(name)     # 取出 name 打印
   print(age)
O: 小明
   18
T: 变量名不要用中文开头，也别用 Python 关键字（如 if、for）。
E: x = 5|print(x)||5
   a = "hi"|print(a)||hi

## 变量命名规则|1
变量名只能用字母、数字、下划线，不能以数字开头，区分大小写。
C: my_name = "A"    # 下划线可以用
   count2 = 10      # 数字可以放后面
   print(my_name, count2)
O: A 10
T: 2name 这样以数字开头会报错；My 和 my 是两个不同变量。
E: user1 = "Tom"|print(user1)||Tom

## input 输入|1
input 让程序暂停，等用户在键盘上输入内容，输入完按回车继续。
C: name = input("请输入名字：")  # 接收用户输入
   print("你好，" + name)        # 拼接到一起输出
O: 请输入名字：小明
   你好，小明
T: input 读到的永远是字符串，想当数字用要转换。
E: x = input()|print(x)||(取决于输入)

## 多个值输出|1
print 里用逗号隔开多个值，默认用空格连接。
C: print("苹果", 3, "元")       # 默认空格分隔
   print("A", "B", sep="-")     # 指定分隔符
   print("不换行", end="!")     # 指定结尾
O: 苹果 3 元
   A-B
   不换行!
T: sep 控制中间，end 控制结尾，别写反。
E: print(1,2,3,sep=",")||1,2,3

## 换行与转义|1
字符串里 \n 表示换行，\t 表示制表符，这类以反斜杠开头的是转义字符。
C: print("第一行\n第二行")   # \n 换行
   print("A\tB")             # \t 制表
   print("他说\"你好\"")     # \" 表示引号本身
O: 第一行
   第二行
   A	B
   他说"你好"
T: 引号嵌套时，内层引号要加反斜杠转义，或换另一种引号。
E: print("a\nb")||a\nb

## 字符串拼接与重复|2
用 + 把字符串接起来，用 * 把字符串重复若干次。
C: print("abc" + "def")   # 拼接
   print("哈" * 3)        # 重复 3 次
   print("a" + str(5))    # 数字要先转成字符串
O: abcdef
   哈哈哈
   a5
T: 字符串不能直接用 + 加数字，必须用 str() 转一下。
E: print("hi"*2)||hihi

## 整数 int|2
不带小数点的数字叫整数，类型名是 int，可以是正数、负数或 0。
C: a = 10        # 正整数
   b = -3        # 负整数
   print(a, b, type(a))
O: 10 -3 <class 'int'>
T: 10 和 10.0 不一样，后者是浮点数。
E: x = -5|print(type(x))||<class 'int'>

## 浮点数 float|2
带小数点的数字叫浮点数，类型名是 float。
C: pi = 3.14
   price = 9.9
   print(pi + price, type(pi))
O: 13.04 <class 'float'>
T: 浮点数运算可能有精度误差，比如 0.1+0.2 不等于 0.3。
E: print(1.5+2.5)||4.0

## 字符串 str|2
用引号包起来的文本叫字符串，类型名是 str，单双引号都行。
C: s1 = 'hello'
   s2 = "世界"
   print(s1, s2, type(s1))
O: hello 世界 <class 'str'>
T: 引号必须成对，且不能混用一半单一半双。
E: s="abc"|print(len(s))||3

## 布尔 bool|2
布尔值只有 True（真）和 False（假）两种，常用来表示判断结果。
C: print(3 > 2)      # 比较的结果是布尔值
   print(3 == 2)
   print(type(True))
O: True
   False
   <class 'bool'>
T: True 和 False 首字母必须大写，写成 true 会报错。
E: print(5<3)||False

## type 查看类型|2
type() 告诉你一个值是什么类型，调试时很有用。
C: print(type(10))
   print(type(3.5))
   print(type("abc"))
   print(type(True))
O: <class 'int'>
   <class 'float'>
   <class 'str'>
   <class 'bool'>
T: type 的结果本身也是个对象，直接打印会带 <class ...>。
E: print(type("x"))||<class 'str'>

## int 转整数|2
int() 把字符串或浮点数转成整数，浮点数会直接去掉小数部分。
C: a = int("18")     # 字符串转整数
   b = int(3.9)      # 浮点数转整数，截断不是四舍五入
   print(a, b)
O: 18 3
T: int("3.9") 会报错，因为字符串里带小数点转不了。
E: print(int("7")+1)||8

## float 转小数|2
float() 把字符串或整数转成浮点数。
C: a = float("3.14")
   b = float(5)
   print(a, b)
O: 3.14 5.0
T: 转整数会得到 x.0 的形式，因为浮点类型必须带小数。
E: print(float("2.5"))||2.5

## str 转字符串|2
str() 把任何值变成字符串，常用于拼接或输出。
C: a = str(123)
   print(a + "个")
   print(type(a))
O: 123个
   <class 'str'>
T: 想和数字拼接时，先把数字 str() 一下。
E: print("n="+str(9))||n=9

## 算术运算|2
+ - * / 是加减乘除，注意 / 的结果一定是浮点数。
C: print(7 + 3)
   print(7 - 3)
   print(7 * 3)
   print(7 / 2)
O: 10
   4
   21
   3.5
T: 7/2 结果是 3.5 不是 3，想要整除要用 //。
E: print(10/4)||2.5

## 整除与取余|2
// 是整除（向下取整），% 是取余数，常用来判断奇偶。
C: print(7 // 2)   # 整除
   print(7 % 2)    # 取余
   print(8 % 2)    # 余数为 0 说明是偶数
O: 3
   1
   0
T: 负数整除是向下取整，比如 -7//2 得 -4。
E: print(9//2, 9%2)||4 1

## 幂运算与优先级|2
** 表示乘方，运算优先级和数学一致：括号 > 乘方 > 乘除 > 加减。
C: print(2 ** 3)      # 2 的 3 次方
   print(2 + 3 * 4)   # 先乘后加
   print((2 + 3) * 4) # 括号优先
O: 8
   14
   20
T: 不确定优先级时，老老实实加括号最保险。
E: print(3**2)||9

## 比较运算|2
> < >= <= == != 用来比较两个值，结果是 True 或 False。
C: print(3 > 2)
   print(3 <= 3)
   print(3 == 3)
   print(3 != 3)
O: True
   True
   True
   False
T: 判断是否相等用两个等号 ==，一个等号是赋值。
E: print(2>=2)||True

## 逻辑运算 and|3
and 表示"并且"，两边都为 True 时结果才是 True。
C: print(3 > 2 and 5 > 4)   # 都成立
   print(3 > 2 and 5 < 4)   # 有一个不成立
O: True
   False
T: and 要求所有条件都满足，一个不满足整体就是 False。
E: print(1<2 and 2<3)||True

## 逻辑运算 or|3
or 表示"或者"，只要有一边为 True 结果就是 True。
C: print(3 > 5 or 2 < 4)   # 有一个成立即可
   print(3 > 5 or 2 > 4)   # 都不成立
O: True
   False
T: or 只要一个满足就成立，别和 and 弄混。
E: print(1>2 or 3>2)||True

## 逻辑运算 not|3
not 表示"取反"，把 True 变 False，False 变 True。
C: print(not True)
   print(not (3 > 5))
O: False
   True
T: not 后面跟一个条件，注意加括号让意思清楚。
E: print(not False)||True

## if 基本|2
if 表示"如果"，条件成立时执行它下面缩进的代码。
C: age = 18
   if age >= 18:      # 条件后面要有冒号
       print("成年了")  # 缩进的代码属于 if
O: 成年了
T: 冒号不能漏；缩进不能省，一般是 4 个空格。
E: x=5|if x>3:|    print("大")||大

## if else|2
if else 表示"如果…否则…"，条件不成立时走 else。
C: age = 15
   if age >= 18:
       print("成年")
   else:
       print("未成年")
O: 未成年
T: else 后面也有冒号，且要和对应的 if 对齐。
E: x=1|if x>3:|    print("大")|else:|    print("小")||小

## if elif else|2
elif 可以有多个，从上往下判断，哪个先成立就执行哪个。
C: score = 85
   if score >= 90:
       print("优秀")
   elif score >= 60:
       print("及格")
   else:
       print("不及格")
O: 及格
T: elif 不能写成 else if；条件要按范围从小到大或从大到小排列。
E: x=70|if x>=90:|    print("A")|elif x>=60:|    print("B")|else:|    print("C")||B

## 条件嵌套|3
if 里面还能再写 if，处理更复杂的判断。
C: x = 5
   if x > 0:
       if x % 2 == 0:
           print("正偶数")
       else:
           print("正奇数")
O: 正奇数
T: 嵌套时缩进层级要清楚，每层多缩进 4 个空格。
E: x=4|if x>0:|    if x%2==0:|        print("偶")||偶

## in 判断包含|2
in 用来判断一个值是否在字符串、列表等里面，结果是布尔值。
C: s = "hello"
   print("h" in s)
   print("z" in s)
   print("z" not in s)
O: True
   False
   True
T: in 区分大小写，"H" in "hello" 是 False。
E: print(2 in [1,2,3])||True

## 三元表达式|3
三元表达式是一行版的 if else，格式是"结果A if 条件 else 结果B"。
C: age = 20
   msg = "成年" if age >= 18 else "未成年"
   print(msg)
O: 成年
T: 别滥用，太复杂的判断写普通 if 更清楚。
E: x=3|print("奇" if x%2 else "偶")||奇

## for 循环|2
for 循环用来把一串东西逐个取出来处理，常配合 range。
C: for i in range(3):   # i 依次取 0,1,2
       print(i)
O: 0
   1
   2
T: range(3) 是从 0 开始到 2 结束，不含 3。
E: for i in range(2):|    print(i)||0|1

## range 用法|2
range(a,b) 产生 a 到 b-1 的整数；range(a,b,step) 可以指定步长。
C: print(list(range(5)))
   print(list(range(2,6)))
   print(list(range(1,10,2)))
O: [0, 1, 2, 3, 4]
   [2, 3, 4, 5]
   [1, 3, 5, 7, 9]
T: range 本身不直接显示，用 list() 包起来才能看到内容。
E: print(list(range(3)))||[0, 1, 2]

## for 遍历字符串|2
for 可以直接遍历字符串里的每个字符。
C: for ch in "abc":
       print(ch)
O: a
   b
   c
T: 每次取出的是一个字符（长度为 1 的字符串）。
E: for c in "Hi":|    print(c)||H|i

## while 循环|2
while 表示"只要条件成立就一直做"，条件写在 while 后面。
C: n = 3
   while n > 0:       # 条件成立就继续
       print(n)
       n = n - 1      # 记得改变条件，否则死循环
O: 3
   2
   1
T: 一定要在循环里改变条件变量，否则会无限循环卡死。
E: n=2|while n:|    print(n)|    n-=1||2|1

## break|3
break 用来提前跳出循环，不再执行剩下的次数。
C: for i in range(10):
       if i == 3:
           break      # 到 3 就跳出
       print(i)
O: 0
   1
   2
T: break 只跳出最近的一层循环。
E: for i in range(5):|    if i==2: break|    print(i)||0|1

## continue|3
continue 用来跳过本次循环剩下的代码，直接进入下一次。
C: for i in range(5):
       if i == 2:
           continue   # 跳过 2
       print(i)
O: 0
   1
   3
   4
T: continue 是跳过这一次，不是结束整个循环，别和 break 混。
E: for i in range(3):|    if i==1: continue|    print(i)||0|2

## 累加求和|2
用一个变量在循环里不断加，可以求 1 到 n 的和。
C: total = 0
   for i in range(1, 5):
       total = total + i
   print(total)
O: 10
T: 累加变量要在循环外先初始化为 0。
E: s=0|for i in range(1,4):|    s+=i|print(s)||6

## 嵌套循环|3
循环里还能套循环，常用来打印二维图形。
C: for i in range(3):
       for j in range(3):
           print("*", end="")
       print()
O: ***
   ***
   ***
T: 内层循环每次都会完整跑一遍，注意 end="" 防止换行。
E: for i in range(2):|    for j in range(2):|        print("#",end="")|    print()||##|##

## 列表创建|2
列表用方括号 [] 表示，可以存放多个值，每个值叫元素。
C: nums = [1, 2, 3]
   names = ["小明", "小红"]
   empty = []
   print(nums)
O: [1, 2, 3]
T: 列表里可以放不同类型的数据，但一般建议放同一类。
E: a=[1,2]|print(a)||[1, 2]

## 列表索引|2
用下标访问列表元素，下标从 0 开始；-1 表示最后一个。
C: nums = [10, 20, 30]
   print(nums[0])
   print(nums[2])
   print(nums[-1])
O: 10
   30
   30
T: nums[3] 会越界报错，因为只有 3 个元素，下标最大是 2。
E: a=[5,6,7]|print(a[1])||6

## 列表修改|2
通过下标可以直接修改列表里的元素。
C: nums = [1, 2, 3]
   nums[1] = 99
   print(nums)
O: [1, 99, 3]
T: 只能改已存在的下标，不能给不存在的下标赋值。
E: a=[1,2]|a[0]=9|print(a)||[9, 2]

## append 追加|2
append 在列表末尾添加一个新元素。
C: nums = [1, 2]
   nums.append(3)
   nums.append(4)
   print(nums)
O: [1, 2, 3, 4]
T: append 一次只能加一个元素，加列表会变成嵌套列表。
E: a=[]|a.append(1)|a.append(2)|print(a)||[1, 2]

## insert 插入|3
insert(位置, 值) 在指定位置插入元素。
C: nums = [1, 3]
   nums.insert(1, 2)   # 在下标 1 处插入
   print(nums)
O: [1, 2, 3]
T: 插入位置超出范围时会自动放到末尾，不会报错。
E: a=[2,3]|a.insert(0,1)|print(a)||[1, 2, 3]

## pop 删除|2
pop() 删除并返回最后一个元素，pop(i) 删除指定下标的。
C: nums = [1, 2, 3]
   x = nums.pop()
   print(x, nums)
   nums.pop(0)
   print(nums)
O: 3 [1, 2]
   [2]
T: pop 会返回被删的值，不接返回值也没关系。
E: a=[1,2]|a.pop()|print(a)||[1]

## remove 删除值|2
remove(值) 删除列表中第一个匹配的元素。
C: nums = [1, 2, 2, 3]
   nums.remove(2)
   print(nums)
O: [1, 2, 3]
T: 值不存在会报错；有多个相同值时只删第一个。
E: a=["a","b"]|a.remove("a")|print(a)||['b']

## len 长度|2
len() 返回列表（或字符串等）的元素个数。
C: nums = [1, 2, 3, 4]
   print(len(nums))
   print(len("hello"))
O: 4
   5
T: len 对空列表返回 0。
E: print(len([1,2,3]))||3

## 列表切片|3
切片 [a:b] 取出从下标 a 到 b-1 的一段，不改原列表。
C: nums = [0, 1, 2, 3, 4]
   print(nums[1:3])
   print(nums[:2])
   print(nums[3:])
O: [1, 2]
   [0, 1]
   [3, 4]
T: 切片不含结束位置；冒号前省略是从 0 开始，后省略是到最后。
E: a=[1,2,3,4]|print(a[1:3])||[2, 3]

## 遍历列表|2
for 循环可以直接遍历列表里的每个元素。
C: fruits = ["苹果", "香蕉"]
   for f in fruits:
       print(f)
O: 苹果
   香蕉
T: 想同时要下标用 enumerate()。
E: for x in [1,2]:|    print(x)||1|2

## 列表推导式|3
列表推导式用一行代码生成列表，写法简洁。
C: squares = [x*x for x in range(5)]
   print(squares)
   evens = [x for x in range(10) if x%2==0]
   print(evens)
O: [0, 1, 4, 9, 16]
   [0, 2, 4, 6, 8]
T: 太复杂的逻辑别硬塞进推导式，普通循环更好读。
E: print([x for x in range(3)])||[0, 1, 2]

## sort 排序|2
sort() 把列表原地从小到大排序，没有返回值。
C: nums = [3, 1, 2]
   nums.sort()
   print(nums)
   nums.sort(reverse=True)
   print(nums)
O: [1, 2, 3]
   [3, 2, 1]
T: sort() 直接改原列表，返回 None；想要新列表用 sorted()。
E: a=[2,1]|a.sort()|print(a)||[1, 2]

## 字典创建|2
字典用花括号 {} 表示，存的是"键:值"对，按键取值。
C: d = {"name": "小明", "age": 18}
   print(d["name"])
   print(d["age"])
O: 小明
   18
T: 键要用引号（字符串时），取值用方括号加键名。
E: d={"a":1}|print(d["a"])||1

## 字典增删改|2
字典按键赋值：键存在就改值，不存在就新增。
C: d = {"a": 1}
   d["b"] = 2       # 新增
   d["a"] = 9       # 修改
   print(d)
   del d["b"]       # 删除
   print(d)
O: {'a': 9, 'b': 2}
   {'a': 9}
T: 取不存在的键会报错，安全地取用 get()。
E: d={}|d["x"]=1|print(d)||{'x': 1}

## get 安全取值|3
get(键, 默认值) 取键对应的值，键不存在时返回默认值而不报错。
C: d = {"a": 1}
   print(d.get("a"))
   print(d.get("b", 0))
   print(d.get("b"))
O: 1
   0
   None
T: get 不传默认值时，键不存在返回 None。
E: d={}|print(d.get("x","无"))||无

## 遍历字典|3
用 items() 可以同时拿到键和值。
C: d = {"a": 1, "b": 2}
   for k, v in d.items():
       print(k, v)
O: a 1
   b 2
T: 只遍历键用 for k in d，只遍历值用 d.values()。
E: d={"x":1}|for k,v in d.items():|    print(k,v)||x 1

## 集合去重|2
集合用 set() 或花括号表示，自动去掉重复元素，且无序。
C: s = set([1, 2, 2, 3])
   print(s)
   print(len(s))
O: {1, 2, 3}
   3
T: 集合不能用下标访问，因为它是无序的。
E: print(set([1,1,2]))||{1, 2}

## 集合运算|3
集合支持交集 &、并集 |、差集 -。
C: a = {1, 2, 3}
   b = {2, 3, 4}
   print(a & b)
   print(a | b)
   print(a - b)
O: {2, 3}
   {1, 2, 3, 4}
   {1}
T: 交集是共同部分，并集是全部，差集是 a 有 b 没有的。
E: print({1,2}&{2,3})||{2}

## upper lower|2
upper() 转大写，lower() 转小写，返回新字符串不改原字符串。
C: s = "Hello"
   print(s.upper())
   print(s.lower())
   print(s)
O: HELLO
   hello
   Hello
T: 字符串是不可变的，方法返回新串，原串不变。
E: print("AbC".lower())||abc

## split 分割|2
split() 按指定字符把字符串切成列表，默认按空白切。
C: s = "a,b,c"
   print(s.split(","))
   print("a b c".split())
O: ['a', 'b', 'c']
   ['a', 'b', 'c']
T: 不传参数时按任意空白字符分割，连续空白会合并。
E: print("1 2".split())||['1', '2']

## join 连接|3
join 把列表里的字符串用指定符号连成一个字符串，注意写法。
C: words = ["a", "b", "c"]
   print("-".join(words))
O: a-b-c
T: join 是分隔符调用的方法，不是列表调用，写成 ",".join(list)。
E: print("/".join(["x","y"]))||x/y

## replace 替换|2
replace(旧, 新) 把字符串里的旧内容替换成新内容。
C: s = "hello world"
   print(s.replace("world", "Python"))
   print(s)
O: hello Python
   hello world
T: 默认替换所有匹配项，原字符串不变。
E: print("a-a".replace("-","+"))||a+a

## strip 去空白|2
strip() 去掉字符串首尾的空白字符。
C: s = "  hello  "
   print(s.strip())
   print(s)
O: hello
     hello  
T: strip 只去首尾，不去中间；lstrip/rstrip 只去一边。
E: print(" x ".strip())||x

## f-string 格式化|3
f-string 在字符串前加 f，用 {} 嵌入变量，是最推荐的格式化方式。
C: name = "小明"
   age = 18
   print(f"{name}今年{age}岁")
   print(f"{3+5}=8")
O: 小明今年18岁
   8=8
T: f 要在引号前面，花括号里可以写表达式。
E: x=5|print(f"x={x}")||x=5

## 字符串索引切片|2
字符串也支持下标和切片，用法和列表一样。
C: s = "hello"
   print(s[0])
   print(s[1:4])
   print(s[-1])
O: h
   ell
   o
T: 字符串不能像列表那样按下标修改，s[0]="H" 会报错。
E: print("abc"[1:])||bc

## 函数定义|2
函数用 def 定义，把一段代码打包起来，起个名字反复使用。
C: def greet():
       print("你好")   # 函数体要缩进
   greet()             # 调用函数
   greet()
O: 你好
   你好
T: def 后面有括号和冒号；函数体必须缩进；不调用不会执行。
E: def f():|    print("hi")|f()||hi

## 函数参数|2
定义函数时可以声明参数，调用时传入具体的值。
C: def greet(name):
       print("你好，" + name)
   greet("小明")
   greet("小红")
O: 你好，小明
   你好，小红
T: 参数名在定义时写，调用时传的是实参，位置要对应。
E: def f(x):|    print(x)|f(3)||3

## 返回值 return|2
return 把函数的结果返回给调用者，函数遇到 return 就结束。
C: def add(a, b):
       return a + b
   result = add(3, 5)
   print(result)
O: 8
T: 没有 return 的函数返回 None；return 之后的代码不会执行。
E: def f(x):|    return x*2|print(f(4))||8

## 默认参数|3
定义函数时给参数默认值，调用时不传就用默认值。
C: def greet(name, msg="你好"):
       print(msg + "，" + name)
   greet("小明")
   greet("小红", "早上好")
O: 你好，小明
   早上好，小红
T: 默认参数要放在普通参数后面，否则语法错误。
E: def f(x=1):|    print(x)|f()||1

## 多返回值|3
return 后面写多个值，会用元组的形式返回。
C: def calc(a, b):
       return a+b, a-b
   x, y = calc(5, 3)
   print(x, y)
O: 8 2
T: 多个返回值本质是元组，可以用两个变量接收。
E: def f():|    return 1,2|print(f())||(1, 2)

## 变量作用域|3
函数内部定义的变量是局部变量，只在函数内有效；函数外的是全局变量。
C: x = 10         # 全局变量
   def f():
       x = 5      # 局部变量
       print(x)
   f()
   print(x)
O: 5
   10
T: 想在函数里改全局变量要用 global 声明。
E: x=1|def f():|    global x|    x=2|f()|print(x)||2

## 文件读取|3
open() 打开文件，用 r 模式读取，读完记得 close()。
C: # 假设有文件 test.txt 内容是 hello
   f = open("test.txt", "r", encoding="utf-8")
   content = f.read()
   f.close()
   print(content)
O: hello
T: 文件不存在会报错；指定 encoding="utf-8" 避免中文乱码。
E: (略：演示文本文件读取)||(略)

## with 打开文件|3
with 语句会自动关闭文件，推荐用它，不用手动 close。
C: # 假设 test.txt 内容为 hi
   with open("test.txt", "r", encoding="utf-8") as f:
       content = f.read()
   print(content)
O: hi
T: with 代码块结束后文件自动关闭，即使出错也会关。
E: (略：with 自动关闭)||(略)

## 文件写入|3
用 w 模式打开文件写入，会覆盖原内容；a 模式是追加。
C: with open("out.txt", "w", encoding="utf-8") as f:
       f.write("第一行\n")
       f.write("第二行\n")
   print("写入完成")
O: 写入完成
T: w 模式会清空原文件；想追加用 "a"。
E: (略：演示写入文件)||(略)

## try except|3
try except 用来捕获错误，让程序出错时不崩溃。
C: try:
       x = int("abc")   # 这里会出错
   except ValueError:
       print("转换失败，请输入数字")
O: 转换失败，请输入数字
T: except 后面写要捕获的错误类型；不写类型会捕获所有错误。
E: try:|    1/0|except ZeroDivisionError:|    print("除数不能为0")||除数不能为0

## 类与对象|3
类(class)是模板，对象是根据模板创建的具体实例。
C: class Dog:
       def bark(self):
           print("汪汪")
   d = Dog()          # 创建对象
   d.bark()           # 调用对象的方法
O: 汪汪
T: 类方法第一个参数必须是 self；创建对象时不用传 self。
E: class A:|    def hi(self):|        print("hi")|A().hi()||hi

## __init__ 构造|3
__init__ 是初始化方法，创建对象时自动调用，用来设置属性。
C: class Student:
       def __init__(self, name):
           self.name = name    # 定义属性
   s = Student("小明")
   print(s.name)
O: 小明
T: __init__ 前后各两个下划线；self.name 是对象属性。
E: class P:|    def __init__(self,x):|        self.x=x|P(3).x||3

## import 导入|2
import 用来导入标准库或其他模块，导入后才能用里面的功能。
C: import math
   print(math.sqrt(16))
   print(math.pi)
O: 4.0
   3.141592653589793
T: 导入后的功能要用 模块名.功能名 的形式调用。
E: import math|print(math.floor(2.9))||2

## random 随机数|2
random 模块可以生成随机数，randint(a,b) 产生 a 到 b 的整数（含两端）。
C: import random
   print(random.randint(1, 6))
   print(random.choice(["石头", "剪刀", "布"]))
O: (随机数)
   (随机选一个)
T: randint 包含两端；每次运行结果不同，这是正常的。
E: import random|random.randint(1,10)||(随机数)

## 猜数字项目|3
综合运用：随机出一个数，玩家反复猜，直到猜对。
C: import random
   secret = random.randint(1, 10)
   while True:
       guess = int(input("猜(1-10):"))
       if guess > secret:
           print("大了")
       elif guess < secret:
           print("小了")
       else:
           print("猜对了!")
           break
O: 猜(1-10):5
   小了
   ...
T: 要先把 input 的结果 int() 转成数字才能比较。
E: (略：猜数字完整流程)||(略)

## 列表求最大值|2
不用 max()，也能用循环找出列表里最大的数。
C: nums = [3, 9, 2, 7]
   biggest = nums[0]
   for n in nums:
       if n > biggest:
           biggest = n
   print(biggest)
O: 9
T: 初始最大值要设为列表第一个元素，不能设为 0（有负数时会错）。
E: a=[1,5,3]|m=a[0]|[m:=x for x in a] if False else None|print(max(a))||5

## 判断素数|3
素数只能被 1 和自身整除，用循环试除来判断。
C: def is_prime(n):
       if n < 2:
           return False
       for i in range(2, int(n**0.5)+1):
           if n % i == 0:
               return False
       return True
   print(is_prime(7), is_prime(8))
O: True False
T: 只需试除到平方根即可，不用除到 n-1；别忘记处理小于 2 的数。
E: (略：素数判断)||(略)

## 计算平均分|2
用 sum 和 len 求一组成绩的平均分，期末考试统计常用。
C: scores = [85, 92, 76, 88]
   avg = sum(scores) / len(scores)
   print(f"平均分 {avg:.1f}")
O: 平均分 85.2
T: sum 求和、len 求个数；:.1f 让结果保留一位小数。
E: a=[1,2,3]|print(sum(a)/len(a))||2.0

## 求最高分|2
用 max 找出一列成绩里的最高分。
C: scores = [85, 92, 76, 88]
   print("最高分", max(scores))
   print("最低分", min(scores))
O: 最高分 92
   最低分 76
T: max/min 直接接收列表，返回最大/最小元素。
E: print(max([3,9,2]))||9

## 统计及格人数|3
用循环和条件统计一列成绩里及格（>=60）的人数。
C: scores = [85, 56, 92, 48, 70]
   passed = 0
   for s in scores:
       if s >= 60:
           passed += 1
   print("及格", passed, "人")
O: 及格 3 人
T: 计数变量要在循环外初始化为 0。
E: a=[50,60,70]|print(sum(1 for x in a if x>=60))||2

## 字典统计词频|3
用字典统计一段文字里每个词出现的次数，是经典小项目。
C: text = "apple banana apple"
   counts = {}
   for word in text.split():
       counts[word] = counts.get(word, 0) + 1
   print(counts)
O: {'apple': 2, 'banana': 1}
T: get(word,0) 让不存在的键从 0 开始计数，避免报错。
E: (略：词频统计)||(略)

## 待办清单项目|3
综合列表和方法，做一个简单的待办清单。
C: todos = []
   todos.append("买菜")
   todos.append("写代码")
   print("待办：", todos)
   done = todos.pop(0)
   print("完成：", done)
   print("剩余：", todos)
O: 待办： ['买菜', '写代码']
   完成： 买菜
   剩余： ['写代码']
T: pop(0) 删除第一个；pop() 删除最后一个，注意区别。
E: (略：待办清单)||(略)

## enumerate 带下标遍历|3
enumerate() 遍历时同时拿到下标和元素。
C: fruits = ["苹果", "香蕉"]
   for i, f in enumerate(fruits):
       print(i, f)
O: 0 苹果
   1 香蕉
T: enumerate 默认从 0 开始，可传参数指定起始值。
E: for i,x in enumerate(["a"]):|    print(i,x)||0 a

## 列表 count|2
count() 统计某个元素在列表中出现的次数。
C: nums = [1, 2, 2, 3, 2]
   print(nums.count(2))
O: 3
T: count 只统计完全相等的元素。
E: print([1,1,2].count(1))||2

## 字符串 isdigit|2
isdigit() 判断字符串是否全是数字，常用于校验输入。
C: print("123".isdigit())
   print("12a".isdigit())
O: True
   False
T: isdigit 判断的是字符串，整数 123 没有这个方法。
E: print("42".isdigit())||True

## abs 绝对值|2
abs() 返回一个数的绝对值。
C: print(abs(-5))
   print(abs(3))
O: 5
   3
T: abs 对浮点数也可用，返回类型不变。
E: print(abs(-2.5))||2.5

## round 四舍五入|2
round() 对数字四舍五入，可指定保留几位小数。
C: print(round(3.6))
   print(round(3.14159, 2))
O: 4
   3.14
T: Python 的 round 对 .5 采用"奇进偶不进"，和你学的四舍五入略有不同。
E: print(round(2.5))||2

## min max|2
min() 和 max() 返回一组数中的最小值和最大值。
C: nums = [3, 1, 4, 2]
   print(min(nums))
   print(max(nums))
O: 1
   4
T: min/max 也能直接接收多个参数，如 max(1,2,3)。
E: print(max(1,9,3))||9

## sum 求和|2
sum() 直接求一个数字列表的总和。
C: nums = [1, 2, 3, 4]
   print(sum(nums))
O: 10
T: sum 只能对数字列表用，对字符串列表会报错。
E: print(sum([1,2,3]))||6

## 列表 reverse|2
reverse() 把列表原地倒序。
C: nums = [1, 2, 3]
   nums.reverse()
   print(nums)
O: [3, 2, 1]
T: reverse() 改原列表，返回 None；想要新列表用 reversed() 或切片 [::-1]。
E: a=[1,2]|a.reverse()|print(a)||[2, 1]

## 字符串格式化 format|2
format() 是另一种格式化方法，用 {} 作占位符。
C: print("{}岁".format(18))
   print("{}-{}".format("a", "b"))
O: 18岁
   a-b
T: 新代码更推荐 f-string，format 在老代码里常见，要看得懂。
E: print("{}!".format("hi"))||hi!

## 成员运算 in 字典|3
用 in 判断键是否存在于字典中，判断的是键不是值。
C: d = {"a": 1, "b": 2}
   print("a" in d)
   print(1 in d)
O: True
   False
T: in 检查的是键；想检查值要用 "值" in d.values()。
E: d={"x":1}|print("x" in d)||True

## 空值 None|2
None 表示"没有值"，常作为函数默认返回值。
C: x = None
   print(x)
   print(x is None)
O: None
   True
T: 判断 None 用 is，不用 ==，这是 Python 的习惯写法。
E: print(None is None)||True

## 赋值运算 +=|2
+= 是简写，a += 1 等价于 a = a + 1。
C: n = 5
   n += 3
   n *= 2
   print(n)
O: 16
T: 先算 n=8，再 n=16；这些运算符要贴在等号前面。
E: x=1|x+=2|print(x)||3

## 字符串比较|3
字符串也能比较大小，按字符的编码顺序逐位比较。
C: print("a" < "b")
   print("abc" < "abd")
O: True
   True
T: 比较的是字典序；"10" < "2" 是 True，因为先比字符 '1' 和 '2'。
E: print("a"<"b")||True

## 列表 clear|2
clear() 清空列表里的所有元素。
C: nums = [1, 2, 3]
   nums.clear()
   print(nums)
O: []
T: clear 改的是原列表，不是新建一个空列表。
E: a=[1,2]|a.clear()|print(a)||[]

## 字典 keys values|2
keys() 返回所有键，values() 返回所有值。
C: d = {"a": 1, "b": 2}
   print(list(d.keys()))
   print(list(d.values()))
O: ['a', 'b']
   [1, 2]
T: keys/values 返回的是视图对象，要看到内容用 list() 包起来。
E: d={"x":1}|print(list(d.keys()))||['x']

## 异常处理 除零|3
捕获除零错误，让程序更健壮。
C: try:
       print(10 / 0)
   except ZeroDivisionError:
       print("除数不能为 0")
O: 除数不能为 0
T: 除数为 0 会抛 ZeroDivisionError，要捕获这个类型。
E: (略：除零处理)||(略)

## 随机种子|3
random.seed() 设置随机种子，让随机数可复现，方便调试。
C: import random
   random.seed(1)
   print(random.randint(1, 100))
   random.seed(1)
   print(random.randint(1, 100))
O: 3
   3
T: 相同种子产生相同随机序列，测试时很有用。
E: (略：随机种子)||(略)

## 字符串 find|2
find() 查找子串的位置，找到返回下标，找不到返回 -1。
C: s = "hello"
   print(s.find("ll"))
   print(s.find("z"))
O: 2
   -1
T: find 找不到返回 -1 不报错；index() 找不到会报错。
E: print("abc".find("b"))||1

## 字符串 startswith|2
startswith() 判断字符串是否以某段开头。
C: s = "hello.py"
   print(s.startswith("hello"))
   print(s.endswith(".py"))
O: True
   True
T: startswith 判断开头，endswith 判断结尾，常用来判断文件类型。
E: print("test.txt".endswith(".txt"))||True

## 列表 in 判断|2
用 in 判断元素是否在列表中。
C: nums = [1, 2, 3]
   print(2 in nums)
   print(9 in nums)
O: True
   False
T: in 对列表是逐个比较，对大列表效率较低，集合更适合频繁查找。
E: print(3 in [1,2,3])||True

## 函数递归|3
函数调用自己叫递归，要有明确的结束条件。
C: def factorial(n):
       if n <= 1:
           return 1
       return n * factorial(n-1)
   print(factorial(5))
O: 120
T: 递归必须有终止条件，否则会无限递归导致栈溢出。
E: (略：递归阶乘)||(略)

## lambda 匿名函数|3
lambda 定义简单的匿名函数，常用于排序等场景。
C: f = lambda x: x * 2
   print(f(5))
   nums = [3, 1, 2]
   nums.sort(key=lambda x: -x)
   print(nums)
O: 10
   [3, 2, 1]
T: lambda 只能写一行表达式，复杂逻辑用 def。
E: print((lambda x:x+1)(4))||5

## 列表 max 带 key|3
max/min 可以加 key 参数，按指定规则比较。
C: words = ["apple", "hi", "banana"]
   print(max(words, key=len))
O: banana
T: key 接收一个函数，max 用这个函数的返回值来比较。
E: print(max([1,5,2]))||5

## 字符串乘法应用|2
字符串乘以整数可以重复，常用于打印分隔线。
C: print("-" * 20)
   print("★" * 5)
O: --------------------
   ★★★★★
T: 只能乘以整数，乘以字符串会报错。
E: print("="*3)||===

## 多重赋值|2
Python 支持一行给多个变量赋值。
C: a, b = 1, 2
   print(a, b)
   a, b = b, a   # 交换两个变量
   print(a, b)
O: 1 2
   2 1
T: 右边的值个数要和左边变量个数一致，否则报错。
E: x,y=3,4|print(x+y)||7

## 字符串大小写判断|3
isupper/islower 判断字符串是否全大写或全小写。
C: print("ABC".isupper())
   print("abc".islower())
   print("Abc".islower())
O: True
   True
   False
T: 必须所有字母都满足才算，混合大小写返回 False。
E: print("A".isupper())||True

## 列表嵌套|3
列表里还能放列表，形成二维结构，比如表格。
C: matrix = [[1, 2], [3, 4]]
   print(matrix[0][1])
   for row in matrix:
       print(row)
O: 2
   [1, 2]
   [3, 4]
T: matrix[0][1] 先取第 0 行，再取该行第 1 个元素。
E: m=[[1,2]]|print(m[0][0])||1

## 打印九九乘法表|3
用嵌套循环打印九九乘法表，是经典练习。
C: for i in range(1, 3):
       for j in range(1, i+1):
           print(f"{j}x{i}={i*j}", end="\t")
       print()
O: 1x1=1
   1x2=2	2x2=4
T: end="\t" 让结果在同一行，内层结束后 print() 换行。
E: (略：九九乘法表)||(略)

## 字典推导式|3
像列表推导式一样，也能用推导式创建字典。
C: squares = {x: x*x for x in range(4)}
   print(squares)
O: {0: 0, 1: 1, 2: 4, 3: 9}
T: 左边是键的表达式，右边是值的表达式，中间用冒号。
E: print({x:x for x in range(2)})||{0: 0, 1: 1}

## sorted 排序|3
sorted() 返回一个新的排序列表，不改动原列表。
C: nums = [3, 1, 2]
   s = sorted(nums)
   print(s)
   print(nums)
O: [1, 2, 3]
   [3, 1, 2]
T: sorted 返回新列表；list.sort() 改原列表，注意区分。
E: print(sorted([2,1]))||[1, 2]

## 字符串 rjust 对齐|3
rjust/ljust 让字符串按指定宽度对齐，常用于打印表格。
C: print("5".rjust(3))
   print("hi".ljust(5, "-"))
O: '  5'
   hi---
T: 第一个参数是总宽度，第二个参数是填充字符。
E: print("7".zfill(3))||007

## 异常 else finally|3
try 还可以配 else（没出错时执行）和 finally（总会执行）。
C: try:
       x = 1
   except:
       print("出错")
   else:
       print("没出错")
   finally:
       print("一定执行")
O: 没出错
   一定执行
T: finally 无论是否出错都会执行，常用来做清理工作。
E: (略：else finally)||(略)

## open 文件模式|3
open 的模式：r 读、w 写（覆盖）、a 追加、r+ 读写。
C: # f = open("a.txt", "a", encoding="utf-8")  追加模式
   # f.write("新内容")  在文件末尾添加
   print("记住：w 覆盖，a 追加")
O: 记住：w 覆盖，a 追加
T: 用 w 模式打开已存在文件会清空原内容，务必小心。
E: (略：文件模式)||(略)

## os 模块基础|3
os 模块可以和操作系统打交道，比如获取当前目录、列出文件。
C: import os
   print(os.getcwd())       # 当前工作目录
   print(os.path.exists("a.txt"))  # 文件是否存在
O: (当前目录路径)
   True 或 False
T: os.path.exists 返回布尔值，常用来判断文件是否存在。
E: (略：os 基础)||(略)

## 综合 成绩统计|3
综合应用：算平均分并统计及格人数。
C: scores = [85, 92, 56, 78]
   avg = sum(scores) / len(scores)
   passed = sum(1 for s in scores if s >= 60)
   print(f"平均分{avg:.1f}，及格{passed}人")
O: 平均分77.8，及格3人
T: 生成器表达式配合 sum 可以简洁地计数。
E: (略：成绩统计)||(略)

## 综合 猜数字升级|3
升级版猜数字：限制次数，猜完提示答案。
C: import random
   secret = random.randint(1, 20)
   for attempt in range(1, 6):
       g = int(input("猜:"))
       if g == secret:
           print("对了!"); break
       print("大" if g > secret else "小")
   else:
       print("答案是", secret)
O: (交互过程)
T: for...else 中，只有循环正常结束（没 break）才执行 else。
E: (略：猜数字升级)||(略)

## 综合 列表去重|3
用集合或循环给列表去重。
C: nums = [1, 2, 2, 3, 3, 3]
   unique = list(set(nums))
   print(unique)
O: [1, 2, 3]
T: set 去重会打乱顺序；想保持原顺序要用循环加判断。
E: print(list(set([1,1,2])))||[1, 2]

## 综合 字符串反转|2
用切片 [::-1] 快速反转字符串。
C: s = "hello"
   print(s[::-1])
O: olleh
T: [::-1] 是步长为 -1 的切片，从后往前取，是反转的常用写法。
E: print("abc"[::-1])||cba

## 综合 判断闰年|3
闰年规则：能被 4 整除但不能被 100 整除，或能被 400 整除。
C: def is_leap(y):
       return y % 4 == 0 and y % 100 != 0 or y % 400 == 0
   print(is_leap(2024), is_leap(1900))
O: True False
T: and 优先级高于 or，这里不用加括号也能对，但加上更清楚。
E: (略：闰年判断)||(略)
'''


def parse(raw):
    blocks = re.split(r'(?m)^## ', raw.strip())
    points = []
    pid = 0
    for b in blocks:
        if not b.strip():
            continue
        lines = b.split('\n')
        head = lines[0].strip()
        if '|' not in head:
            continue
        parts = head.rsplit('|', 2)
        explicit_ch = 0
        if len(parts) == 3 and parts[-1].strip().isdigit():
            name = parts[0]
            level = parts[1]
            explicit_ch = int(parts[2])
        else:
            name, level = head.rsplit('|', 1)
        desc = ''
        code_lines, out_lines, examples = [], [], []
        tip = ''
        section = None
        for ln in lines[1:]:
            s = ln.strip()
            if s.startswith('C:'):
                section = 'c'
                rest = s[2:].strip()
                if rest:
                    code_lines.append(rest)
            elif s.startswith('O:'):
                section = 'o'
                rest = s[2:].strip()
                if rest:
                    out_lines.append(rest)
            elif s.startswith('T:'):
                section = 't'
                tip = s[2:].strip()
            elif s.startswith('E:'):
                section = 'e'
                rest = s[2:].strip()
                if rest and '||' in rest:
                    examples.append(rest)
            elif s.startswith('#'):
                continue
            else:
                if not s:
                    continue
                if section == 'c':
                    code_lines.append(s)
                elif section == 'o':
                    out_lines.append(s)
                elif section == 'e' and '||' in s:
                    examples.append(s)
                elif section is None:
                    desc = s
        # 清理代码行里的行内注释，作为讲解保留
        code_full, explains = [], []
        for cl in code_lines:
            if '#' in cl and not cl.strip().startswith('#'):
                code_part, note = cl.split('#', 1)
                code_full.append(code_part.rstrip())
                explains.append(note.strip())
            elif cl.strip().startswith('#'):
                continue
            else:
                code_full.append(cl)
                explains.append('')
        code = '\n'.join(code_full)
        explain = '；'.join([x for x in explains if x])
        out = '\n'.join(out_lines)
        if not code:
            continue
        # 示例库：至少 1 条，来自主代码；再加自定义示例
        ex_list = [[code, out]]
        for e in examples:
            parts = e.split('||', 1)
            c, o = parts[0], parts[1] if len(parts) > 1 else ''
            if c.strip().startswith('(略') or o.strip().startswith('(略'):
                continue
            # 把 | 还原成换行
            cc = c.replace('|', '\n')
            oo = o.replace('|', '\n')
            ex_list.append([cc, oo])
        pid += 1
        points.append({
            'i': pid - 1,
            'n': name,
            'd': desc,
            'c': code,
            'x': explain,
            'o': out,
            't': tip,
            'ch': explicit_ch,
            'lv': level,
            'ex': ex_list,
        })
    return points


def assign_chapters(points):
    # 按每章知识点数量分配：根据名称关键词粗略归类
    kw = [
        (1, ['print', '注释', '变量', 'input', '多个值', '换行', '字符串拼接']),
        (2, ['整数', '浮点数', '字符串 str', '布尔', 'type', 'int 转', 'float 转', 'str 转']),
        (3, ['算术', '整除', '幂运算', '比较', '逻辑', '赋值运算', '字符串比较']),
        (4, ['if', '条件嵌套', 'in 判断', '三元']),
        (5, ['for', 'range', 'while', 'break', 'continue', '累加', '嵌套循环']),
        (6, ['列表', 'append', 'insert', 'pop', 'remove', 'len', 'count', 'sort', 'reverse', 'enumerate', 'min max', 'sum', 'sorted']),
        (7, ['字典', 'get', '集合', '成员运算']),
        (8, ['upper', 'split', 'join', 'replace', 'strip', 'f-string', '字符串索引', 'isdigit', 'find', 'startswith', 'rjust', 'format', '字符串反转']),
        (9, ['函数', '返回值', '默认参数', '多返回值', '作用域', '递归', 'lambda', '多返回值']),
        (10, ['文件', 'with', 'try', '异常', 'os 模块']),
        (11, ['类', '__init__', '对象']),
        (12, ['import', 'random', 'abs', 'round']),
        (13, ['项目', '猜数字', '素数', '物理', '词频', '待办', '成绩', '闰年', '去重', '乘法表']),
    ]
    for p in points:
        name = p['n']
        if p['ch']:  # 已显式指定章节
            continue
        ch = 0
        for num, words in kw:
            if any(w in name for w in words):
                ch = num
                break
        p['ch'] = ch or 13
    # 按章节排序
    points.sort(key=lambda p: (p['ch'], p['i']))
    for idx, p in enumerate(points):
        p['i'] = idx
    return points


if __name__ == '__main__':
    pts = parse(RAW + '\n' + RAW_EXTRA)
    pts = assign_chapters(pts)
    # 后处理：修复解析时丢失的缩进、校正输出标注（保证代码示例能跑、输出自洽）
    try:
        import point_postprocess
        stat = point_postprocess.postprocess(pts)
        print('代码后处理:', stat)
    except Exception as e:
        print('后处理跳过:', e)
    with open('points.json', 'w', encoding='utf-8') as f:
        json.dump(pts, f, ensure_ascii=False, indent=1)
    print('知识点总数:', len(pts))
    from collections import Counter
    print('各章数量:', dict(sorted(Counter(p['ch'] for p in pts).items())))
