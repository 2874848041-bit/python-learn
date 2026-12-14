# -*- coding: utf-8 -*-
"""为交互/文件/随机类知识点生成概念型单选题，并生成高质量多选题（按章关联）。
产出 single_concept.json / multi_concept.json
"""
import json, random

random.seed(20261214)
PTS = json.load(open('points.json', encoding='utf-8'))

# 概念型单选题库：pid -> [(题干, [选项], 正确答案索引, 解析), ...]
CONCEPT_SINGLE = {
 4: [('input() 读入的内容默认是什么类型？', ['整数','浮点数','字符串','布尔值'], 2, 'input() 读到的都是字符串，需要时用 int()/float() 转换。'),
     ('要让程序等待用户输入，应使用？', ['print()','input()','eval()','len()'], 1, 'input() 会暂停程序等待键盘输入。')],
 12: [('要把 input() 读到的内容当整数做加法，正确写法是？', ['a + 1','int(a) + 1','str(a) + 1','float(a) + 1'], 1, 'input() 返回字符串，必须先用 int() 转成整数。'),
      ('int("3.9") 会怎样？', ['得到 3','得到 3.9','报错 ValueError','得到 "3.9"'], 2, 'int() 不能直接转换带小数点的字符串，会报错；要先 float() 再 int()。')],
 140: [('open("a.txt","r") 中的 "r" 表示？', ['写入','只读','追加','二进制'], 1, 'r 是 read，只读模式，是默认模式。'),
       ('读取文件后应该做什么？', ['什么都不用做','close() 关闭文件','删除文件','重新打开'], 1, '读完要 close() 关闭文件，释放资源。')],
 141: [('with open(...) as f 的好处是？', ['运行更快','自动关闭文件','能读中文','不需要文件名'], 1, 'with 语句会在代码块结束后自动关闭文件。')],
 142: [('open("a.txt","w") 会怎样处理原文件内容？', ['保留并追加','覆盖清空','只读不改','报错'], 1, 'w 是写模式，会覆盖清空原文件；追加用 a 模式。'),
       ('要在文件末尾追加内容，模式应写？', ['r','w','a','x'], 2, 'a 是 append 追加模式。')],
 146: [('open() 不写模式参数时，默认是？', ['r','w','a','rb'], 0, '默认模式是 r（只读）。'),
       ('r+ 模式表示？', ['只读','只写','读写','追加'], 2, 'r+ 是可读可写模式。')],
 147: [('要获取当前工作目录，应使用 os 模块的？', ['os.getcwd()','os.exit()','os.print()','os.read()'], 0, 'os.getcwd() 返回当前工作目录。'),
       ('列出目录里所有文件用？', ['os.listdir()','os.getcwd()','os.remove()','os.mkdir()'], 0, 'os.listdir() 列出目录下的文件和文件夹。')],
 148: [('readlines() 的返回值是？', ['一个字符串','一个列表，每行是元素','一个字典','一个整数'], 1, 'readlines() 把文件每行读成列表中的一个字符串元素。')],
 149: [('f.write(123) 会怎样？', ['正常写入123','报错，需要字符串','写入"123"自动转换','写入二进制'], 1, 'write() 只接受字符串，写数字要先 str(123)。')],
 162: [('random.randint(1,6) 可能的结果是？', ['1到5','1到6（含6）','0到6','只有6'], 1, 'randint(a,b) 包含两端，可能产生 1~6。')],
 167: [('获取现在日期时间用？', ['datetime.now()','datetime.today() ','time.date()','date.now()'], 0, 'datetime.now() 返回当前日期时间对象。')],
 168: [('把日期时间转成指定格式字符串用？', ['strftime()','strptime()','format()','tostring()'], 0, 'strftime() 按格式把日期时间转成字符串。')],
 171: [('猜数字游戏通常用什么产生秘密数？', ['print()','random.randint()','input()','len()'], 1, '用 random.randint() 产生随机的秘密数。')],
 178: [('random.seed(1) 的作用是？', ['生成随机数','让随机数序列可复现','清空随机数','加快速度'], 1, '设置相同的种子后，随机数序列会重复，方便调试。')],
 184: [('升级版猜数字比基础版多了什么？', ['没有区别','限制猜测次数','不用随机数','不能输入'], 1, '升级版限制次数，猜完提示答案。')],
 190: [('做石头剪刀布游戏主要用到？', ['random 和条件判断','只有 print','只有文件','只有循环嵌套'], 0, '用 random 出拳，用条件判断胜负。')],
 195: [('文件词频统计的正确流程是？', ['读文件→分词→计数→排序','写文件→删除→读入','只计数不读文件','先排序再读'], 0, '先读文件，split 分词，用字典计数，最后排序输出。')],
}

def main():
    single = []
    for pid, items in CONCEPT_SINGLE.items():
        p = next((x for x in PTS if x['i']==pid), None)
        if not p: continue
        for stem, opts, ans, why in items:
            single.append({'ch':p['ch'],'pid':pid,'type':'single','sub':'概念辨析（单选）',
                           'stem':stem,'opts':opts,'ans':ans,'why':why})
    json.dump(single,open('single_concept.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
    print('概念单选:',len(single),' 覆盖:',len(set(x['pid'] for x in single)))

    # 高质量多选题（通用概念题，ch=0 表示通用，任何考核都可随机抽到）
    MULTI = [
      ('下面哪些是 Python 的基本数据类型？', ['int','float','str','bool'], [0,1,2,3], '这四种都是基本数据类型。'),
      ('下面哪些是合法的 Python 变量名？', ['my_name','count2','2name','_hidden'], [0,1,3], '变量名不能以数字开头。'),
      ('下面哪些是 Python 的运算符？', ['+','//','**','&&'], [0,1,2], 'Python 没有 && 运算符，逻辑与是 and。'),
      ('下面哪些方法会修改原列表？', ['append()','sort()','reverse()','sorted()'], [0,1,2], 'sorted() 返回新列表，不改原列表。'),
      ('下面哪些说法正确？', ['True 首字母大写','None 表示空值','字符串可用下标修改','列表用方括号'], [0,1,3], '字符串不可变，不能用下标修改。'),
      ('下面哪些是循环语句？', ['for','while','do-while','loop'], [0,1], 'Python 只有 for 和 while。'),
      ('下面哪些函数与数值有关？', ['min()','max()','sum()','upper()'], [0,1,2], 'upper() 是字符串方法。'),
      ('下面哪些是合法的注释写法？', ['# 注释','x=1 # 注释','// 注释','/* 注释 */'], [0,1], 'Python 用 # 注释。'),
      ('关于函数，哪些说法正确？', ['用 def 定义','可有默认参数','必须有 return','函数体要缩进'], [0,1,3], '没有 return 时函数返回 None。'),
      ('关于字典，哪些说法正确？', ['用花括号创建','按键取值','键可重复','可用 get 取值'], [0,1,3], '字典的键必须唯一。'),
      ('下面哪些会返回布尔值？', ['x > 3','x == 5','len(x)','isinstance(x,int)'], [0,1,3], 'len() 返回整数。'),
      ('下面哪些是字符串方法？', ['upper()','split()','append()','strip()'], [0,1,3], 'append() 是列表方法。'),
      ('关于列表切片，哪些说法正确？', ['nums[1:3] 不含下标3','nums[:2] 从0开始','nums[2:] 到最后','切片会报错'], [0,1,2], '切片不会报错，越界会自动截断。'),
      ('下面哪些能创建新列表？', ['list(range(3))','[1,2,3]','"abc".split()','len([1,2])'], [0,1,2], 'len() 返回整数。'),
      ('关于异常，哪些说法正确？', ['try 捕获异常','except 处理异常','finally 总会执行','raise 抛异常'], [0,1,2,3], '四个说法都正确。'),
      ('下面哪些模块常用于随机数？', ['random','math','datetime','time'], [0], 'random 模块用于随机数。'),
      ('关于全局变量与局部变量，哪些正确？', ['函数内默认局部变量','global 声明全局','局部变量函数外可见','参数也是局部的'], [0,1,3], '局部变量只在函数内可见。'),
      ('下面哪些写法能在循环里跳出？', ['break','continue','pass','exit()'], [0,1], 'break 跳出循环，continue 跳过本次。'),
    ]
    multi = []
    for stem, opts, ans, why in MULTI:
        multi.append({'ch':0,'pid':-1,'type':'multi','stem':stem,'opts':opts,'ans':ans,'why':why})
    json.dump(multi,open('multi_concept.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
    print('高质量多选:',len(multi))

if __name__=='__main__':
    main()
