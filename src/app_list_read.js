/* ============ 知识点大纲 ============ */
var listKey='', listCh=0, listSt=0, chOpen=false;
function renderList(){
  var el=document.getElementById('v-list');
  var lc=learnedCount();
  var h='<div class="card"><div class="row"><div><div class="muted">已掌握</div><div class="big">'+lc+' <span class="muted" style="font-size:14px">个知识点</span></div></div>'
    +'<span class="pill ok">'+Math.round(lc/POINTS.length*100)+'%</span></div></div>';
  h+='<div class="card"><div class="searchwrap">'+ico('search')
    +'<input class="search" id="q" placeholder="搜索知识点名称、说明或代码" value="'+esc(listKey)+'"></div>'
    +'<div class="pgsel" style="margin-bottom:0"><button class="'+(chOpen?'on':'')+'" onclick="toggleChs()">'+ico('library','sm')+' 章节'+(listCh?'：'+listCh+'.'+esc(CH_NAMES[listCh]||''):'：全部')+'</button>'
    +'<button class="'+(listSt===0?'on':'')+'" onclick="setSt(0)">全部</button>'
    +'<button class="'+(listSt===1?'on':'')+'" onclick="setSt(1)">未掌握</button>'
    +'<button class="'+(listSt===2?'on':'')+'" onclick="setSt(2)">学习中</button>'
    +'<button class="'+(listSt===3?'on':'')+'" onclick="setSt(3)">已掌握</button>'
    +'<button class="'+(listSt===4?'on':'')+'" onclick="setSt(4)">需复习</button></div>';
  if(chOpen){
    h+='<div class="pgsel" style="margin-bottom:0"><button class="'+(listCh===0?'on':'')+'" onclick="setChKeep(0)">全部</button>';
    (window.PY_CHAPTERS||[]).forEach(function(c){ h+='<button class="'+(listCh===c[0]?'on':'')+'" onclick="setChKeep('+c[0]+')">'+c[0]+'.'+esc(c[1])+'</button>'; });
    h+='</div>';
  }
  h+='</div>';
  var list=filterPoints();
  h+='<div class="card"><div class="muted">共 '+list.length+' 个知识点 · 已掌握 '+lc+' 个</div><div class="mt" id="listBody">'+listRows(list)+'</div></div>';
  el.innerHTML=h;
  document.getElementById('q').addEventListener('input', function(e){ listKey=e.target.value.trim().toLowerCase(); fillList(); });
}
function toggleChs(){ chOpen=!chOpen; renderList(); }
function setChKeep(c){ listCh=c; renderList(); }
function setCh(c){ listCh=c; renderList(); }
function setSt(s){ listSt=s; renderList(); }
function filterPoints(){
  return POINTS.filter(function(p){
    if(listCh && p.ch!==listCh) return false;
    // 搜索覆盖名称/说明/要点/注意/代码，之前只搜名称+说明，搜 append 这类关键词搜不到
    if(listKey && (p.n+' '+p.d+' '+cleanText(p.x)+' '+cleanText(p.t)+' '+p.c).toLowerCase().indexOf(listKey)<0) return false;
    var st=ps(p.i).st, need=ps(p.i).need;
    if(listSt===1 && st!==0 && st!==1) return false;
    if(listSt===2 && st!==1) return false;
    if(listSt===3 && st!==2) return false;
    if(listSt===4 && !(st===2&&need)) return false;
    return true;
  });
}
function statusOf(p){
  var r=ps(p.i);
  if(r.st===2 && r.need) return ['需复习','warn'];
  if(r.st===2) return ['已掌握','ok'];
  if(r.st===1) return ['学习中',''];
  return ['未学','gray'];
}
function listRows(list){
  if(!list.length) return '<div class="muted center">没有符合条件的知识点</div>';
  return list.map(function(p){
    var st=statusOf(p);
    return '<div class="li tap" onclick="startOne('+p.i+')">'
      +'<div class="m"><div class="w" style="font-size:15px">'+esc(p.n)+'</div>'
      +'<div class="t">第'+p.ch+'章 · '+esc(p.d.slice(0,26))+'</div></div>'
      +'<span class="pill '+st[1]+'">'+st[0]+'</span></div>';
  }).join('');
}
function fillList(){ var b=document.getElementById('listBody'); if(b) b.innerHTML=listRows(filterPoints()); }

/* ============ 实战页：闯关 + 章节测验 ============ */
var advTab='level', openCh=1;
function renderRead(){
  var el=document.getElementById('v-read');
  var levels=QUIZ.levels||[], papers=QUIZ.papers||[];
  var doneLv=0, totalLv=0, donePaper=0;
  levels.forEach(function(L){ ['L1','L2','L3'].forEach(function(k){ totalLv++; if(S.adv.levels[L.ch+'_'+k]) doneLv++; }); });
  papers.forEach(function(P){ if(S.adv.papers[P.ch]) donePaper++; });
  var h='<div class="card"><div class="row"><div><div class="muted">闯关进度</div><div class="big">'+doneLv+' <span class="muted" style="font-size:14px">/ '+totalLv+' 关</span></div></div>'
    +'<div style="text-align:right"><div class="muted">试卷完成</div><div class="big">'+donePaper+' <span class="muted" style="font-size:14px">套</span></div></div></div>'
    +'<div class="bar"><i style="width:'+(totalLv?Math.round(doneLv/totalLv*100):0)+'%"></i></div></div>';
  h+='<div class="seg" style="margin-bottom:10px">'
    +'<button class="'+(advTab==='level'?'on':'')+'" onclick="setAdvTab(\'level\')">代码闯关</button>'
    +'<button class="'+(advTab==='paper'?'on':'')+'" onclick="setAdvTab(\'paper\')">章节测验</button></div>';
  if(advTab==='level') h+=renderLevels(levels);
  else h+=renderPapers(papers);
  el.innerHTML=h;
}
function setAdvTab(t){ advTab=t; renderRead(); }
function toggleAdvCh(c){ openCh=(openCh===c?0:c); renderRead(); }
function chProgress(L){
  var d=0,t=0; ['L1','L2','L3'].forEach(function(k){ if((L[k]||[]).length){ t++; if(S.adv.levels[L.ch+'_'+k]) d++; } });
  return d+'/'+t;
}
function renderLevels(levels){
  var h='<div class="muted" style="margin-bottom:10px;font-size:12px">点章节展开三层：照着敲 → 补填空 → 自己写。第 3 层需要 Python 引擎。</div>';
  levels.forEach(function(L){
    var name=CH_NAMES[L.ch]||'', opened=(openCh===L.ch), pr=chProgress(L);
    var full=pr.split('/')[0]===pr.split('/')[1];
    h+='<div class="card"><div class="row" style="cursor:pointer" onclick="toggleAdvCh('+L.ch+')">'
      +'<div class="m"><div class="w" style="font-size:15px">第'+L.ch+'章 · '+esc(name)+'</div>'
      +'<div class="t">闯关 '+pr+'</div></div>'
      +'<span class="pill '+(full?'ok':'gray')+'">'+pr+'</span>'
      +'<span class="muted" style="font-size:18px">'+(opened?'⌃':'⌄')+'</span></div>';
    if(opened){
      h+='<div class="stack mt">';
      [['L1','照着敲','建立手感'],['L2','补填空','填对跑通'],['L3','自己写','多测试点判题']].forEach(function(t){
        var items=L[t[0]]||[];
        var done=S.adv.levels[L.ch+'_'+t[0]];
        if(!items.length){ h+='<div class="muted">'+t[1]+'：暂无</div>'; return; }
        h+='<div class="row"><div class="m"><div class="w" style="font-size:14px">'+t[1]+' <span class="muted">('+items.length+'题)</span></div>'
          +'<div class="t">'+t[2]+'</div></div>'
          +(done?'<span class="pill ok">已完成</span>':'')
          +'<button class="btn sm" onclick="openLevel('+L.ch+',\''+t[0]+'\')">'+(done?'重做':'开始')+'</button></div>';
      });
      h+='</div>';
    }
    h+='</div>';
  });
  return h;
}
function renderPapers(papers){
  var h='<div class="card"><div class="muted">每章一套模拟试卷，混合判断/选择/填空/编程大题，限时交卷给分。编程大题需要 Python 引擎。</div></div>';
  papers.forEach(function(P){
    var rec=S.adv.papers[P.ch];
    h+='<div class="card"><div class="row"><div class="m"><div class="w" style="font-size:15px">第'+P.ch+'章 · '+esc(CH_NAMES[P.ch]||'')+' 测验</div>'
      +'<div class="t">'+P.qs.length+' 题'+(rec?' · 最好成绩 '+rec.score+' 分':'')+'</div></div>'
      +'<button class="btn sm" onclick="startPaper('+P.ch+')">'+(rec?'重做':'开始')+'</button></div></div>';
  });
  return h;
}

/* ============ 闯关会话 ============ */
var LS=null; // {ch, level, items, idx, done, fails}
function openLevel(ch, level){
  var L=(QUIZ.levels||[]).filter(function(x){return x.ch===ch;})[0];
  if(!L) return;
  var items=L[level]||[];
  if(!items.length){ toast('暂无题目'); return; }
  LS={ch:ch, level:level, items:items, idx:0, done:0, fails:0};
  var b=document.getElementById('levelOvBody'); if(b) b.innerHTML='';
  renderLevelItem();
  document.getElementById('levelOv').classList.remove('hide');
}
function closeLevel(){
  document.getElementById('levelOv').classList.add('hide');
  var b=document.getElementById('levelOvBody'); if(b) b.innerHTML='';  // 清空，避免残留 id 冲突
  LS=null; window._progQ=null; renderRead();
}
function levelHead(){
  var name=CH_NAMES[LS.ch]||'';
  var pct=Math.round(LS.idx/LS.items.length*100);
  return '<div class="top"><button class="x" onclick="closeLevel()" aria-label="退出">'+ico('x')+'</button>'
    +'<div style="flex:1"><div class="prog">第'+LS.ch+'章 · '+esc(name)+' · '+LS.level+'</div>'
    +'<div class="bar" style="margin:6px 0 0"><i style="width:'+pct+'%"></i></div></div></div>';
}
function renderLevelItem(){
  var box=document.getElementById('levelOvBody');
  var item=LS.items[LS.idx];
  LS.fails=0; window._progFails=0;
  var h='<div class="card"><div class="row"><span class="pill">第'+LS.ch+'章 '+LS.level+'</span><span class="prog">'+(LS.idx+1)+' / '+LS.items.length+'</span></div>';
  if(LS.level==='L3'){
    var qid=item.qid;
    var q=(QUIZ.program||[]).filter(function(x){return x.i===qid;})[0];
    h+=renderProgramQuestion(q);
  }else if(LS.level==='L2'){
    h+='<div class="row"><span class="pill">考点：'+esc(item.name||'补填空')+'</span><span class="prog">补全最后一行</span></div>'
      +'<div class="muted mt">下面代码的最后一行被挖掉了。请补全它，让整段代码的<b>运行结果</b>等于下面的目标输出：</div>'
      +'<div class="label-mini mt">目标输出</div>'
      +'<div class="codebox out">'+esc(item.out||'(无输出)')+'</div>'
      +'<div class="label-mini mt">现有代码（缺最后一行）</div>'
      +'<div class="codebox mt">'+esc(item.code)+'</div>'
      +'<input class="fill mono mt" id="lvIn" autocomplete="off" spellcheck="false" autocapitalize="off" placeholder="输入要填的那一整行代码" onkeydown="if(event.key===\'Enter\')submitL2()">'
      +'<div class="row mt" style="gap:8px">'
      +'<button class="btn line" style="flex:1" onclick="toggleL2Tip()">'+ico('eye','sm')+'看思路</button>'
      +'<button class="btn" style="flex:1" onclick="submitL2()">'+ico('check','sm')+'运行检验</button></div>'
      +'<div id="l2tip" class="sent mt hide">'+esc(item.tip||('提示：本题考察 '+item.name))+'</div>'
      +'<button class="btn line sm mt hide" id="lvAnsBtn" style="width:100%" onclick="revealL2Ans()">'+ico('eye','sm')+' 试了两次还不对，看参考答案</button>'
      +'<div id="lvAnsBox" class="mt hide"></div>';
  }else{
    h+='<div class="muted mt">照着下面的代码，自己在框里敲一遍，跑通才算过关：</div>'
      +'<div class="codebox mt">'+esc(item.code)+'</div>'
      +'<div class="label-mini mt">期待输出</div><div class="codebox out">'+esc(item.out||'(无输出)')+'</div>'
      +'<textarea class="fill mono codearea mt" id="lvCode" rows="4" spellcheck="false" autocomplete="off" autocapitalize="off" onpaste="blockPaste(event)" placeholder="在这里亲手敲一遍（这一关不许粘贴）"></textarea>'
      +'<button class="btn mt" onclick="runL1()">'+ico('play','sm')+'运行代码</button>';
  }
  h+='<div id="lvResult" class="mt"></div></div>';
  document.getElementById('levelOv').innerHTML=levelHead()+'<div class="body" id="levelOvBody">'+h+'</div>';
  box=document.getElementById('levelOvBody');
  box.scrollTop=0;
  window._levelItem=item;
}
function blockPaste(e){
  if(e) e.preventDefault();
  toast('这一关是练手感，照着敲一遍');
}
function toggleL2Tip(){ var el=document.getElementById('l2tip'); if(el) el.classList.toggle('hide'); }
function revealL2Ans(){
  var item=window._levelItem, el=document.getElementById('lvAnsBox');
  if(!el||!item) return;
  el.innerHTML='<div class="label-mini">参考答案（自己再敲一遍并跑通）</div><div class="codebox">'+esc(item.ans||'')+'</div>';
  el.classList.remove('hide');
}
function levelFail(){
  LS.fails=(LS.fails||0)+1;
  if(LS.fails>=2){ var b=document.getElementById('lvAnsBtn'); if(b) b.classList.remove('hide'); }
}
function submitL2(){
  var item=window._levelItem, v=(document.getElementById('lvIn').value||'').trim();
  if(!v){ toast('先写一行代码再检验'); return; }
  var code=item.code.replace('______', v);
  runCodeAndCheck(code, item.out, function(ok, detail){
    document.getElementById('lvResult').innerHTML=resultBox(ok, detail);
    if(ok) levelPassed(); else levelFail();
  });
}
function runL1(){
  var code=document.getElementById('lvCode').value;
  var item=window._levelItem;
  if(!String(code).trim()){ toast('先把代码敲进去'); return; }
  runCodeAndCheck(code, item.out, function(ok, detail){
    document.getElementById('lvResult').innerHTML=resultBox(ok, detail);
    if(ok) levelPassed();
  });
}
function levelPassed(){
  S.adv.levels[LS.ch+'_'+LS.level]=true;
  logPractice('lv', true);   // 闯关也算打卡
  toast('过关！');
  setTimeout(function(){
    if(!LS) return;
    if(LS.idx+1<LS.items.length){ LS.idx++; renderLevelItem(); }
    else { document.getElementById('levelOv').classList.add('hide'); document.getElementById('levelOv').innerHTML=''; LS=null; renderRead(); toast('本关全部完成'); }
  }, 900);
}
function resultBox(ok, detail){
  return '<div class="pill '+(ok?'ok':'bad')+'" style="display:block;white-space:pre-wrap;text-align:left;line-height:1.6;padding:10px 12px;border-radius:12px">'+esc(detail)+'</div>';
}
