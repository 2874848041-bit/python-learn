# -*- coding: utf-8 -*-
"""v2.4.0 浏览器回归：覆盖渲染修复、答题流、首页、闯关、试卷、Worker 超时。
用 http 服务跑（file:// 下 Worker 会被浏览器禁用，走的是主线程回退路径，另测）。
"""
import json, os, subprocess, sys, time, socket
from playwright.sync_api import sync_playwright

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'web')
PORT = 8767
URL = 'http://127.0.0.1:%d/index.html' % PORT

def port_free(p):
    s = socket.socket()
    try:
        s.connect(('127.0.0.1', p)); s.close(); return False
    except Exception:
        return True

if not port_free(PORT):
    print('端口被占用，换一个'); sys.exit(1)

srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                       cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.2)

results = []
def check(name, ok, detail=''):
    results.append((name, bool(ok), detail))
    print(('  PASS  ' if ok else '  FAIL  ') + name + (('  | ' + str(detail)) if detail else ''))

errors = []
try:
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        page = browser.new_page(viewport={'width': 390, 'height': 844})
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('console', lambda m: errors.append('console:' + m.text) if m.type == 'error' else None)
        page.goto(URL)
        page.wait_for_timeout(600)

        print('—— A. 数据与渲染 ——')
        r = page.evaluate("""() => {
          const none = POINTS.filter(p => String(p.x||'').trim().toLowerCase()==='none').length;
          return {total:POINTS.length, noneX:none};
        }""")
        check('知识点 x 字段无字面量 None', r['total'] == 196 and r['noneX'] == 0, r)

        r = page.evaluate("""() => {
          startOne(56);   // 之前 x 是 "None" 的知识点
          const html = document.getElementById('study').innerHTML;
          const hasNone = /要点\\s*None/.test(html);
          const hasBox = /class="notebox"/.test(html);
          closeStudy();
          return {hasNone, hasBox};
        }""")
        check('学习卡不再显示「要点：None」', not r['hasNone'], r)

        r = page.evaluate("""() => {
          // 造一道含多行选项的题，检查渲染
          SS = {mode:'one', extra:false, ids:[0], phase:'exam', ci:0, qi:0, wrong:0};
          SS.quiz = [{kind:'choice', tp:'single', title:'单选题', stem:'print("a")\\nprint("b")',
                      opts:['0.30000000000000004\\n0.3','x','y','z'], ans:0, why:'解析全文应该完整显示出来而不是被截断成六十个字'+
                      '这段解析故意写得很长很长很长很长很长很长很长很长很长很长很长很长很长很长很长很长很长很长'}];
          renderStudy();
          const opt = document.querySelector('#study .opt .ot');
          const cs = getComputedStyle(opt);
          const stemBox = !!document.querySelector('#study .codebox');
          const letter = document.querySelector('#study .opt .ok').textContent;
          const res = {ws:cs.whiteSpace, mono:cs.fontFamily, stemBox, letter, text:opt.textContent};
          closeStudy();
          return res;
        }""")
        check('多行选项保留换行(pre-wrap)', r['ws'] == 'pre-wrap', r['ws'])
        check('选项是等宽字体', 'mono' in r['mono'].lower() or 'Menlo' in r['mono'], r['mono'][:40])
        check('代码题干用代码块渲染', r['stemBox'])
        check('选项带 A/B/C/D 标签', r['letter'] == 'A', r['letter'])

        print('—— B. 答题流 ——')
        r = page.evaluate("""() => {
          SS = {mode:'one', extra:false, ids:[0], phase:'exam', ci:0, qi:0, wrong:0};
          SS.quiz = [{kind:'choice', tp:'single', title:'单选题', stem:'print(1)', opts:['1','2','3','4'],
                      ans:0, why:'解析全文'+'很长'.repeat(60)}];
          renderStudy();
          const btn = document.querySelectorAll('#study .opt')[0];
          pickChoice(btn);
          const why = document.querySelector('#study .why-b');
          const foot = document.getElementById('qFoot');
          return {whyLen: why?why.textContent.length:0, hasBtn: !!foot.querySelector('.btn'),
                  btnText: foot.querySelector('.btn')?foot.querySelector('.btn').textContent.trim():'',
                  give: document.getElementById('qGive').classList.contains('hide')};
        }""")
        check('解析内联完整显示(不截断)', r['whyLen'] > 100, r['whyLen'])
        check('答题后出现「继续」按钮', r['hasBtn'], r['btnText'])
        check('答题后「不会看解析」按钮隐藏', r['give'])
        page.wait_for_timeout(1600)
        r2 = page.evaluate("() => ({qi: SS.qi, phase: SS.phase})")
        check('不再自动跳题(手动继续)', r2['qi'] == 0, r2)

        r = page.evaluate("""() => {
          SS = {mode:'one', extra:false, ids:[0], phase:'exam', ci:0, qi:0, wrong:0};
          SS.quiz = [{kind:'choice', tp:'single', title:'单选题', stem:'print(1)', opts:['1','2','3','4'],
                      ans:0, why:'因为 1'}];
          renderStudy();
          giveUp();
          const right = document.querySelectorAll('#study .opt')[0].classList.contains('right');
          const foot = document.getElementById('qFoot').textContent;
          return {right, foot:foot.slice(0,40), gaveUp:SS.gaveUp};
        }""")
        check('「不会看解析」标出正确项', r['right'])
        check('放弃后标记需复习', r['gaveUp'] is True, r['foot'])

        r = page.evaluate("""() => {
          SS = {mode:'new', extra:false, ids:[0,1], phase:'exam', ci:0, qi:0, wrong:0};
          SS.quiz = [{kind:'choice', tp:'single', title:'单选题', stem:'print(1)', opts:['1','2','3','4'], ans:0, why:'x'},
                     {kind:'judge', tp:'judge', title:'判断题', stem:'s', ans:true, why:'y'}];
          renderStudy();
          pickChoice(document.querySelectorAll('#study .opt')[1]);  // 答错
          const before = SS.quiz.length;
          qRetry();
          return {len:SS.quiz.length, same:SS.quiz[0].tp, idx:SS.qi};
        }""")
        check('答错只重出同题型(不整套重考)', r['len'] == 2 and r['same'] == 'single' and r['idx'] == 0, r)

        r = page.evaluate("""() => {
          SS = {mode:'one', extra:false, ids:[0], phase:'exam', ci:0, qi:0, wrong:0};
          SS.quiz = [{kind:'choice', tp:'multi', title:'多选题', stem:'s',
                      opts:['int（整数）','float（浮点数）','str（字符串）','bool（布尔）'],
                      ans:[0,1], why:'w', multi:true}];
          renderStudy();
          const btn = document.querySelectorAll('#study .opt')[0];
          const before = btn.querySelector('.ot').textContent;
          pickChoice(btn);
          const after = btn.querySelector('.ot').textContent;
          const ck = btn.querySelector('.ck').textContent;
          return {before, after, ck, same: before===after};
        }""")
        check('多选选项文字不被吃掉(修复 slice(2))', r['same'], r)
        check('多选勾选框正常切换', r['ck'] == '☑', r['ck'])

        print('—— C. 首页与视图 ——')
        page.evaluate("() => { endStudy(); }")
        page.wait_for_timeout(200)
        r = page.evaluate("""() => {
          const h = document.getElementById('v-home').innerHTML;
          return {hasTask: /今日任务/.test(h), hasTwoLines: /两条学习线/.test(h),
                  btnCount: (h.match(/class="btn[^"]*"/g)||[]).length,
                  cards: (h.match(/class="card"/g)||[]).length};
        }""")
        check('首页有「今日任务」主卡', r['hasTask'])
        check('首页去掉重复的「两条学习线」', not r['hasTwoLines'])
        check('首页卡片数精简', r['cards'] <= 5, r['cards'])

        r = page.evaluate("""() => {
          document.body.style.height='3000px';
          window.scrollTo(0, 1200);
          const before = window.scrollY;
          show('list');
          const after = window.scrollY;
          document.body.style.height='';
          show('home');
          return {before, after};
        }""")
        check('切换 Tab 回到顶部', r['after'] == 0, r)

        print('—— D. 设置 ——')
        r = page.evaluate("""() => {
          show('set');
          const h = document.getElementById('v-set').innerHTML;
          return {exam: /type="date"/.test(h), mins: /章节测验限时/.test(h),
                  oldMins: /每日学习时长/.test(h), progType: 'program' in S.s.types};
        }""")
        check('设置里有考试日期', r['exam'])
        check('「每日学习时长」改为真实生效的「章节测验限时」', r['mins'] and not r['oldMins'])
        check('清掉无效的编程题型开关', not r['progType'])
        page.evaluate("() => show('home')")

        print('—— E. 实战：闯关 ——')
        r = page.evaluate("""() => {
          openLevel(1,'L1');
          const ta = document.getElementById('lvCode');
          const ev = new Event('paste', {cancelable:true});
          ta.dispatchEvent(ev);
          const blocked = ev.defaultPrevented;
          const head = document.querySelector('#levelOv .prog').textContent;
          closeLevel();
          return {blocked, head};
        }""")
        check('L1 禁止粘贴', r['blocked'])
        check('闯关顶栏显示章节名', '第1章' in r['head'], r['head'])

        r = page.evaluate("""() => {
          openLevel(1,'L2');
          const item = window._levelItem;
          const inp = document.getElementById('lvIn');
          inp.value = 'print("错的")';
          window._l2code = item.code;
          return {hasBlank: item.code.indexOf('______')>=0, hasAns: !!item.ans};
        }""")
        check('L2 题目结构正常', r['hasBlank'] and r['hasAns'], r)
        page.evaluate("() => closeLevel()")

        print('—— F. 试卷 ——')
        r = page.evaluate("""() => {
          startPaper(1);
          const clock = document.getElementById('paperClock').textContent;
          const head = document.querySelector('#paperOv .prog').textContent;
          // 找到填空题，检查目标输出
          let found=false;
          for(let i=0;i<PS.qs.length;i++){
            if(PS.qs[i].type==='cloze'){ found = !!PS.qs[i].q.targetOut; break; }
          }
          const hasSkip = !!document.querySelector('#paperOv button[onclick="paperSkip()"]');
          const res = {clock, head, clozeTarget:found, hasSkip};
          closePaper();
          return res;
        }""")
        check('试卷有倒计时', r['clock'] != '--:--', r['clock'])
        check('试卷填空题带目标输出', r['clozeTarget'])
        check('试卷可跳过题目', r['hasSkip'])

        r = page.evaluate("""() => {
          const before = Object.assign({}, logToday());
          startPaper(1);
          paperJudge(document.querySelector('#paperOvBody .opt[data-val="true"]'));
          const rec = PS.answers[0];
          const scored = PS.score;
          const lg = logToday();
          closePaper();
          return {ok:rec?rec.ok:null, scored, pp: lg.pp||0, ok2: lg.ok, bad: lg.bad};
        }""")
        check('试卷作答计入统计', r['pp'] >= 1, r)

        print('—— G. Python Worker ——')
        r = page.evaluate("""async () => {
          return await new Promise(res => {
            loadPy(function(ok){
              res({ok:ok, mode:PY_MODE, ready:pyReady()});
            });
          });
        }""")
        check('引擎加载成功', r['ok'] and r['ready'], r)
        check('使用 Worker 模式', r['mode'] == 'worker', r['mode'])

        r = page.evaluate("""async () => {
          return await new Promise(res => {
            runPython('print(1+1)', [], 4000, function(out, err){ res({out:out, err:err}); });
          });
        }""")
        check('Worker 执行代码正确', r['err'] is None and (r['out'] or '').strip() == '2', r)

        r = page.evaluate("""async () => {
          return await new Promise(res => {
            runPython('while True:\\n    pass', [], 2500, function(out, err){ res({out:out, err:err}); });
          });
        }""")
        check('死循环被真正中断(不卡死)', r['err'] is not None and '超时' in str(r['err']), r)

        r = page.evaluate("""() => ({alive: !!document.getElementById('v-home'), mode: PY_MODE, ready: pyReady()})""")
        check('超时后界面仍可响应', r['alive'], r)

        r = page.evaluate("""async () => {
          return await new Promise(res => {
            runPython('print("after")', [], 8000, function(out, err){ res({out:out, err:err}); });
          });
        }""")
        check('中断后自动重载并可继续运行', r['err'] is None and (r['out'] or '').strip() == 'after', r)

        browser.close()
finally:
    srv.terminate()

print()
print('JS 错误:', len(errors))
for e in errors[:8]:
    print('  ', e)
bad = [n for n, ok, _ in results if not ok]
print('== 回归结果: %s （%d/%d 通过）==' % ('PASS' if not bad and not errors else 'FAIL', len(results) - len(bad), len(results)))
if bad:
    print('未通过:', bad)
