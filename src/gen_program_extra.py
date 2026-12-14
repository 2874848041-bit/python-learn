# -*- coding: utf-8 -*-
"""补充编程大题：手写一批贴近大一 Python 的编程题，每题参考代码实跑验证所有测试点。
产出 program_extra.json。
"""
import json, io, contextlib

PROGRAMS = [
    # (ch, 题目, 提示, [[stdin,expected],...], 参考代码)
    (1,'输出一句话','写程序输出一行：Hello Python',[['','Hello Python']],'print("Hello Python")'),
    (1,'格式化输出','读入一个整数n，输出 "n = " 接上n，如输入5输出 n = 5',[['5','n = 5'],['100','n = 100']],'n=int(input())\nprint("n =", n)'),
    (2,'整数加法','读入两个整数（一行一个），输出它们的和',[['3\n4','7'],['10\n20','30']],'a=int(input())\nb=int(input())\nprint(a+b)'),
    (2,'字符串重复','读入字符串s和整数n（两行），输出s重复n次',[['ab\n3','ababab'],['x\n5','xxxxx']],'s=input()\nn=int(input())\nprint(s*n)'),
    (2,'类型转换','读入一个整数，输出它乘以2.0的结果（浮点数）',[['3','6.0'],['10','20.0']],'n=int(input())\nprint(n*2.0)'),
    (3,'圆面积','读入半径r（浮点），输出圆面积（π=3.14159），保留两位小数',[['2','12.57'],['1','3.14']],'r=float(input())\nprint(f"{3.14159*r*r:.2f}")'),
    (3,'整除与余数','读入两个整数a b，输出商和余数，空格分隔',[['7\n2','3 1'],['10\n3','3 1']],'a=int(input())\nb=int(input())\nprint(a//b,a%b)'),
    (3,'绝对值','读入一个整数，输出它的绝对值',[['-5','5'],['8','8']],'n=int(input())\nprint(abs(n))'),
    (4,'奇偶判断','读入整数n，奇数输出 odd，偶数输出 even',[['3','odd'],['8','even']],'n=int(input())\nprint("odd" if n%2 else "even")'),
    (4,'比较大小','读入两个整数a b，输出较大的那个',[['3\n7','7'],['10\n2','10']],'a=int(input())\nb=int(input())\nprint(max(a,b))'),
    (4,'成绩等级','读入分数（整数），>=90输出A，>=60输出B，否则输出C',[['95','A'],['70','B'],['50','C']],'s=int(input())\nif s>=90: print("A")\nelif s>=60: print("B")\nelse: print("C")'),
    (5,'累加求和','读入整数n，输出1+2+...+n的和',[['5','15'],['10','55']],'n=int(input())\nprint(sum(range(1,n+1)))'),
    (5,'打印星号','读入整数n，输出n行，第i行输出i个星号',[['3','*\n**\n***'],['2','*\n**']],'n=int(input())\nfor i in range(1,n+1): print("*"*i)'),
    (5,'偶数求和','读入整数n，输出1到n之间所有偶数的和',[['10','30'],['5','6']],'n=int(input())\nprint(sum(range(2,n+1,2)))'),
    (6,'列表求和','读入一行用空格分隔的整数，输出它们的和',[['1 2 3','6'],['10 20','30']],'a=list(map(int,input().split()))\nprint(sum(a))'),
    (6,'列表最大值','读入一行用空格分隔的整数，输出最大值',[['3 9 2','9'],['10 4','10']],'a=list(map(int,input().split()))\nprint(max(a))'),
    (6,'去重计数','读入一行用空格分隔的整数，输出不同数字的个数',[['1 2 2 3','3'],['5 5 5','1']],'a=list(map(int,input().split()))\nprint(len(set(a)))'),
    (7,'字典计数','读入一行单词（空格分隔），输出每个单词出现的次数（按单词升序，格式：单词 次数，每行一个）',
     [['apple banana apple','apple 2\nbanana 1'],['x y x','x 2\ny 1']],
     'from collections import Counter\nw=input().split()\nfor k in sorted(Counter(w)): print(k,Counter(w)[k])'),
    (7,'字典查询','先读入n个 名字:分数 的条目（每行一个），再读入一个名字，输出其分数，找不到输出 None',
     [['2\nTom:90\nJerry:80\nTom','90'],['1\nTom:90\nBob','None']],
     'n=int(input())\nd={}\nfor _ in range(n):\n    k,v=input().split(":")\n    d[k]=v\nprint(d.get(input(),"None"))'),
    (8,'字符串反转','读入一个字符串，输出它的反转',[['abc','cba'],['hello','olleh']],'s=input()\nprint(s[::-1])'),
    (8,'统计字符','读入一个字符串，输出其中字母a出现的次数',[['banana','3'],['abc','1']],'s=input()\nprint(s.count("a"))'),
    (8,'首字母大写','读入一个字符串（单词），输出首字母大写、其余小写',[['hELLO','Hello'],['python','Python']],'s=input()\nprint(s.capitalize())'),
    (9,'求和函数','定义函数 sum2(a,b) 返回两数之和。读入两个整数，输出调用结果',
     [['3\n4','7'],['10\n20','30']],'def sum2(a,b):\n    return a+b\na=int(input())\nb=int(input())\nprint(sum2(a,b))'),
    (9,'阶乘','读入整数n，输出n的阶乘',[['5','120'],['3','6']],
     'n=int(input())\nr=1\nfor i in range(1,n+1): r*=i\nprint(r)'),
    (10,'除以零保护','读入两个整数a b，输出a/b的结果（保留2位小数）；若b为0输出 error',
     [['6\n3','2.00'],['5\n0','error']],
     'a=int(input())\nb=int(input())\nif b==0: print("error")\nelse: print(f"{a/b:.2f}")'),
    (11,'矩形面积','定义类 Rect，含构造 __init__(w,h) 与方法 area() 返回面积。读入w h，输出面积',
     [['3\n4','12'],['5\n5','25']],
     'class Rect:\n    def __init__(self,w,h):\n        self.w=w\n        self.h=h\n    def area(self):\n        return self.w*self.h\nw=int(input())\nh=int(input())\nprint(Rect(w,h).area())'),
    (12,'列表排序','读入一行空格分隔的整数，输出升序排序结果（空格分隔）',
     [['3 1 2','1 2 3'],['9 5','5 9']],
     'a=list(map(int,input().split()))\nprint(" ".join(map(str,sorted(a))))'),
    (13,'统计最高分','读入一行空格分隔的整数成绩，输出最高分和最低分（空格分隔）',
     [['80 90 70','90 70'],['100 60','100 60']],
     'a=list(map(int,input().split()))\nprint(max(a),min(a))'),
    (13,'平均成绩','读入一行空格分隔的整数成绩，输出平均值（保留1位小数）',
     [['80 90 100','90.0'],['70 80','75.0']],
     'a=list(map(int,input().split()))\nprint(f"{sum(a)/len(a):.1f}")'),
    (13,'奇数偶数和','读入一行空格分隔的整数，输出偶数和与奇数和（空格分隔）',
     [['1 2 3 4','6 4'],['5 6 7','6 12']],
     'a=list(map(int,input().split()))\ne=sum(x for x in a if x%2==0)\no=sum(x for x in a if x%2)\nprint(e,o)'),
]


def run(code, stdin):
    buf = io.StringIO()
    try:
        import sys
        old = sys.stdin
        sys.stdin = io.StringIO(stdin)
        try:
            with contextlib.redirect_stdout(buf):
                exec(compile(code, '<q>', 'exec'), {'__name__':'__main__'})
        finally:
            sys.stdin = old
        return True, buf.getvalue().rstrip('\n')
    except Exception:
        return False, ''


def main():
    out = []
    bad = []
    for idx, (ch, stem, hint, tests, ans) in enumerate(PROGRAMS):
        allok = True
        for stdin, expected in tests:
            ok, got = run(ans, stdin)
            if not ok or got.strip() != expected.strip():
                allok = False
                bad.append((idx, stem, stdin, repr(got), repr(expected)))
                break
        if allok:
            out.append({'i': 1000+idx,'ch':ch,'pid':-1,'type':'program',
                        'stem':stem,'hint':hint,'tests':tests,'ans':ans,'phys':False})
    json.dump(out, open('program_extra.json','w',encoding='utf-8'), ensure_ascii=False, indent=1)
    print('编程题生成:', len(out), ' 验证失败:', len(bad))
    for x in bad[:15]:
        print('  FAIL', x)


if __name__=='__main__':
    main()
