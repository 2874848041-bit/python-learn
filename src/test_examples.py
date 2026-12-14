# -*- coding: utf-8 -*-
"""浏览器回归：验证示例洗牌顺序展示、不重复、题目去注释、JS 无错误。"""
import json, re, os
from playwright.sync_api import sync_playwright

HTML = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'web', 'index.html')

errors = []
with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page()
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto('file://' + HTML)
    page.wait_for_timeout(400)

    # 1) 数据层：每个知识点 5 个示例
    res = page.evaluate("""() => {
      const bad = POINTS.filter(p => !p.ex || p.ex.length !== 5);
      return {total: POINTS.length, bad: bad.map(p=>p.i)};
    }""")
    print('知识点总数:', res['total'], '示例数!=5:', len(res['bad']))

    # 2) 示例带注释
    cmt = page.evaluate("""() => {
      let n=0;
      POINTS.forEach(p => p.ex.forEach(e => { if(/^# 示例：/.test(e[0])) n++; }));
      return n;
    }""")
    print('带教学注释的示例:', cmt)

    # 3) 洗牌函数：一轮内不重复且覆盖全部
    sh = page.evaluate("""() => {
      const o = shuffleIdx(5);
      return {len:o.length, uniq:new Set(o).size, sorted:[...o].sort().join(',')};
    }""")
    print('洗牌一轮:', sh)

    # 4) 模拟直接进入学习卡，切换示例，验证顺序不重复
    seq = page.evaluate("""() => {
      startOne(0);
      const seen=[];
      for(let k=0;k<5;k++){
        const box=document.querySelector('#study .codebox');
        seen.push(box.textContent.trim().split('\\n').filter(l=>!l.trim().startsWith('#')).join('\\n'));
        toggleCardEx();
      }
      const r={count:seen.length, uniq:new Set(seen).size, first:seen[0].slice(0,30), exPos:SS.exPos};
      closeStudy();
      return r;
    }""")
    print('切换5次:', seq)

    # 5) 会话保存含示例状态
    sess = page.evaluate("""() => {
      startOne(1); toggleCardEx(); toggleCardEx(); saveSess();
      const s=JSON.parse(JSON.stringify(S.sess));
      closeStudy();
      return s;
    }""")
    print('会话示例状态:', {k: sess.get(k) for k in ['exFor','exOrder','exPos']})

    # 6) 题目里不再有代码行尾注释（考点题除外）
    q = page.evaluate("""() => {
      // 行尾注释：非井号代码 + 空白 + 单个# + 说明文字；排除 ## 输出与整行注释
      const hasTrail = s => s.split('\\n').some(l => /[^\\s#]\\s+#[^#]/.test(l));
      let trail=0, keep=0;
      QUIZ.single.concat(QUIZ.cloze).forEach(x=>{
        if(hasTrail(x.stem||'')) trail++;
        (x.opts||[]).forEach(o=>{ if(hasTrail(o)) trail++; });
      });
      QUIZ.multi.forEach(x=>{ (x.opts||[]).forEach(o=>{ if(o.trim().startsWith('#')) keep++; }); });
      return {trail, keep};
    }""")
    print('题目残留行尾注释:', q['trail'], ' 保留的注释写法选项:', q['keep'])

    browser.close()

print('JS 错误:', len(errors))
for e in errors[:10]:
    print('  ', e)

ok = (res['total'] == 196 and len(res['bad']) == 0 and cmt == 980
      and sh['len'] == 5 and sh['uniq'] == 5 and sh['sorted'] == '0,1,2,3,4'
      and seq['uniq'] == 5 and sess.get('exOrder') and q['trail'] == 0 and q['keep'] >= 2
      and len(errors) == 0)
print('== 回归结果:', 'PASS' if ok else 'FAIL', '==')
