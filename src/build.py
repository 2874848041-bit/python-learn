# -*- coding: utf-8 -*-
"""组装单文件 HTML：Python学习App.html"""
import json, io, os

def read(p):
    with open(p, encoding='utf-8') as f:
        return f.read()

css = read('base.css')
icons = read('icons.js')
points = read('points.json')
quiz = read('quiz.json')

# 额外样式：代码块、编程题、主题切换
extra_css = r'''
.codebox{background:#0f172a;color:#d8e2f0;border-radius:10px;padding:12px;font:13px/1.55 var(--font-mono,monospace);white-space:pre-wrap;word-break:break-word;overflow-x:auto}
.codebox.out{background:var(--brand2);color:var(--fg);border-left:3px solid var(--brand);border-radius:8px}
body[data-theme=night] .codebox{background:#0b0e14}
textarea.fill{resize:vertical}
'''

chapters = [[1,"第一印象"],[2,"数据类型"],[3,"运算与表达式"],[4,"条件判断"],[5,"循环"],
            [6,"列表"],[7,"字典与集合"],[8,"字符串进阶"],[9,"函数"],[10,"文件与异常"],
            [11,"面向对象入门"],[12,"常用标准库"],[13,"综合小项目"]]

data_script = (
    'window.PY_CHAPTERS=' + json.dumps(chapters, ensure_ascii=False) + ';\n' +
    'window.PY_POINTS=' + points + ';\n' +
    'window.PY_QUIZ=' + quiz + ';\n'
)

js_files = ['app_core.js','app_study.js','app_list_read.js','app_pyodide.js','app_paper_stat_set.js']
app_js = '\n'.join(read(f) for f in js_files)

html = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no,viewport-fit=cover">
<meta name="theme-color" content="#3b6ef5">
<title>Python 学习</title>
<style>
''' + css + '\n' + extra_css + '''
</style>
</head>
<body>
<div id="bgphoto" class="hide"></div>
<div id="bgmask" class="hide"></div>
<div class="wrap">
  <header><h1><span>Python 学习</span><span id="hdCount" class="pill">已掌握 0 / 0</span></h1></header>
  <div id="v-home"></div>
  <div id="v-list" class="hide"></div>
  <div id="v-read" class="hide"></div>
  <div id="v-stat" class="hide"></div>
  <div id="v-set" class="hide"></div>
</div>
<nav class="tabs">
  <button class="on" data-v="home"><span class="navic" data-ic="house"></span>首页</button>
  <button data-v="list"><span class="navic" data-ic="library"></span>大纲</button>
  <button data-v="read"><span class="navic" data-ic="code"></span>实战</button>
  <button data-v="stat"><span class="navic" data-ic="chart-column"></span>统计</button>
  <button data-v="set"><span class="navic" data-ic="settings"></span>设置</button>
</nav>
<div id="study" class="overlay hide"></div>
<div id="levelOv" class="overlay hide"></div>
<div id="paperOv" class="overlay hide"></div>

<script>
''' + icons + '''
</script>
<script>
''' + data_script + '''
</script>
<script>
''' + app_js + '''
/* 启动 */
(function(){
  var ns=document.querySelectorAll('.navic');
  for(var i=0;i<ns.length;i++) ns[i].innerHTML=ico(ns[i].getAttribute('data-ic'),'lg');
  applyTheme();
  render();
  // 上次用过 Python 功能就后台悄悄预加载引擎（Worker 里跑，不阻塞界面）
  try{ if(S.py && S.py.ready) loadPy(null, true); }catch(e){}
})();
</script>
</body>
</html>
'''

out = os.path.join('..', 'web', 'index.html')
with open(out, 'w', encoding='utf-8') as f:
    f.write(html)
print('生成:', out)
print('大小:', round(len(html.encode('utf-8'))/1024, 1), 'KB')
