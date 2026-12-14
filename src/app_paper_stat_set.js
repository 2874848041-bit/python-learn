/* ============ 章节测验（模拟试卷） ============ */
var PS=null;      // {ch, qs, idx, answers, score, deadline, timer}
var PAPER_TIMER=null;

function startPaper(ch){
  var P=(QUIZ.papers||[]).filter(function(x){return x.ch===ch;})[0];
  if(!P){ toast('暂无试卷'); return; }
  var mins=S.s.mins||20;
  PS={ch:ch, qs:P.qs, idx:0, answers:[], score:0, started:Date.now(),
      deadline:Date.now()+mins*60000, limit:mins};
  window._inPaper=true;
  renderPaperQ();
  document.getElementById('paperOv').classList.remove('hide');
  startPaperTimer();
}
function startPaperTimer(){
  stopPaperTimer();
  PAPER_TIMER=setInterval(function(){
    if(!PS) { stopPaperTimer(); return; }
    var left=Math.max(0, Math.round((PS.deadline-Date.now())/1000));
    var el=document.getElementById('paperClock');
    if(el){
      var m=Math.floor(left/60), s=left%60;
      el.textContent=(m<10?'0':'')+m+':'+(s<10?'0':'')+s;
      el.className='pill '+(left<=60?'bad':(left<=180?'warn':'gray'));
    }
    if(left<=0){
      stopPaperTimer();
      toast('时间到，已自动交卷');
      finishPaper();
    }
  },1000);
}
function stopPaperTimer(){ if(PAPER_TIMER){ clearInterval(PAPER_TIMER); PAPER_TIMER=null; } }
function closePaper(){
  stopPaperTimer();
  document.getElementById('paperOv').classList.add('hide');
  document.getElementById('paperOv').innerHTML='';  // 清空，避免残留 id 冲突
  PS=null; window._inPaper=false; window._progQ=null; renderRead();
}
function paperHead(){
  var name=CH_NAMES[PS.ch]||'';
  var pct=Math.round(PS.idx/PS.qs.length*100);
  return '<div class="top"><button class="x" onclick="closePaper()" aria-label="退出">'+ico('x')+'</button>'
    +'<div style="flex:1"><div class="prog">第'+PS.ch+'章 · '+esc(name)+' 测验</div>'
    +'<div class="bar" style="margin:6px 0 0"><i style="width:'+pct+'%"></i></div></div>'
    +'<span class="pill gray" id="paperClock">--:--</span></div>';
}
var TYPE_NAME={judge:'判断题',single:'单选题',multi:'多选题',cloze:'代码填空',program:'编程大题'};
function renderPaperQ(){
  if(!PS) return;
  if(PS.idx>=PS.qs.length){ finishPaper(); return; }
  var item=PS.qs[PS.idx], q=item.q, h='';
  h='<div class="card"><div class="row"><span class="pill">'+TYPE_NAME[item.type]+'</span><span class="prog">第 '+(PS.idx+1)+' / '+PS.qs.length+' 题</span></div>';
  if(item.type==='judge'){
    h+='<div class="qstem mt">'+esc(q.stem)+'</div>'
      +'<div class="optgrid mt">'
      +'<button class="opt" data-val="true" onclick="paperJudge(this)">'+ico('check','sm')+'<span>正确</span></button>'
      +'<button class="opt" data-val="false" onclick="paperJudge(this)">'+ico('x','sm')+'<span>错误</span></button></div>';
  }else if(item.type==='program'){
    window._progQ=q;
    h+=renderProgramQuestion(q);
  }else{
    if(q.sub) h+='<div class="muted mt">'+esc(q.sub)+'</div>';
    h+='<div class="mt">'+stemHTML(q.stem)+'</div>';
    // 试卷里的填空题同样要给出目标输出，否则用户没法判断该填什么
    if(item.type==='cloze' && q.targetOut && q.targetOut.indexOf('（概念')!==0){
      h+='<div class="mt"><div class="label-mini">目标输出（补全后整段代码的运行结果）</div>'
        +'<div class="codebox out">'+esc(q.targetOut)+'</div></div>';
    }
    h+='<div class="mt">';
    q.opts.forEach(function(o,i){
      var mono=(/\n/.test(o)||isCodeLike(o))?' mono':'';
      h+='<button class="opt'+mono+'" data-idx="'+i+'" onclick="paperChoice(this)">'
        +(item.type==='multi'?'<span class="ck">□</span>':'')
        +'<span class="ok">'+String.fromCharCode(65+i)+'</span>'
        +'<span class="ot">'+esc(o)+'</span></button>';
    });
    h+='</div>';
    if(item.type==='multi') h+='<button class="btn mt" id="paperSubmit" onclick="paperSubmitMulti()">'+ico('check','sm')+'提交本题</button>';
  }
  h+='<div id="paperQResult" class="mt"></div>'
    +'<div class="row mt" style="gap:8px"><button class="btn line" style="flex:1" onclick="paperSkip()">跳过本题</button>'
    +'<button class="btn" style="flex:2" id="paperNext" onclick="paperNext()">'+(PS.idx+1>=PS.qs.length?'交卷':'下一题')+'</button></div>'
    +'</div>';
  document.getElementById('paperOv').innerHTML=paperHead()+'<div class="body" id="paperOvBody">'+h+'</div>';
  var b=document.getElementById('paperOvBody'); if(b) b.scrollTop=0;
  window._paperItem=item; window._paperMultiSel={};
  // 立即刷新一次倒计时显示
  var el=document.getElementById('paperClock');
  if(el){ var left=Math.max(0,Math.round((PS.deadline-Date.now())/1000)); el.textContent=(Math.floor(left/60)<10?'0':'')+Math.floor(left/60)+':'+(left%60<10?'0':'')+(left%60); }
}
function paperRecord(ok, mine, q){
  var prev=PS.answers[PS.idx];
  if(prev===undefined){ if(ok) PS.score++; logPractice('pp', ok); }
  else if(prev.ok!==ok){ if(ok) PS.score++; else PS.score--; logPractice('pp', ok); }  // 重交后结果变化才补/扣分
  PS.answers[PS.idx]={ok:ok, why:q.why, mine:mine, item:window._paperItem};
  return ok;
}
function paperJudge(btn){
  var item=window._paperItem,q=item.q,val=btn.dataset.val==='true';
  var ok=val===q.ans;
  document.querySelectorAll('#paperOvBody .opt').forEach(function(b){b.disabled=true;});
  btn.classList.add(ok?'right':'wrong');
  if(!ok){ var el=document.querySelector('#paperOvBody .opt[data-val="'+q.ans+'"]'); if(el) el.classList.add('right'); }
  paperRecord(ok, val?'正确':'错误', q);
  document.getElementById('paperQResult').innerHTML=resultBox(ok, q.why||'');
}
function paperChoice(btn){
  var item=window._paperItem,q=item.q;
  if(item.type==='multi'){
    var i=+btn.dataset.idx; window._paperMultiSel[i]=!window._paperMultiSel[i];
    btn.classList.toggle('sel',!!window._paperMultiSel[i]);
    var ck=btn.querySelector('.ck'); if(ck) ck.textContent=window._paperMultiSel[i]?'☑':'□';
    return;
  }
  var idx=+btn.dataset.idx, ok=idx===q.ans;
  document.querySelectorAll('#paperOvBody .opt').forEach(function(b){b.disabled=true;});
  btn.classList.add(ok?'right':'wrong');
  if(!ok){ var list=document.querySelectorAll('#paperOvBody .opt'); if(list[q.ans]) list[q.ans].classList.add('right'); }
  paperRecord(ok, String.fromCharCode(65+idx), q);
  document.getElementById('paperQResult').innerHTML=resultBox(ok,q.why||'');
}
function paperSubmitMulti(){
  var item=window._paperItem,q=item.q;
  var sel=Object.keys(window._paperMultiSel).filter(function(k){return window._paperMultiSel[k];}).map(Number).sort();
  if(!sel.length){ toast('先选出你认为是正确的选项'); return; }
  var ok=sel.length===q.ans.length&&sel.every(function(x,i){return x===q.ans[i];});
  document.querySelectorAll('#paperOvBody .opt').forEach(function(b,i){
    b.disabled=true;
    if(q.ans.indexOf(i)>=0) b.classList.add('right');
    else if(sel.indexOf(i)>=0) b.classList.add('wrong');
  });
  var sb=document.getElementById('paperSubmit'); if(sb) sb.classList.add('hide');
  paperRecord(ok, sel.map(function(i){return String.fromCharCode(65+i);}).join(''), q);
  document.getElementById('paperQResult').innerHTML=resultBox(ok,q.why||'');
}
function paperAnswerResult(ok){
  // 编程大题判分回调（允许重交）
  if(!PS) return;
  var q=window._progQ||{};
  paperRecord(ok, ok?'已通过':'未通过', q);
}
function paperSkip(){
  if(!PS) return;
  if(PS.answers[PS.idx]===undefined){
    var item=window._paperItem;
    PS.answers[PS.idx]={ok:false, why:'（本题跳过，未作答）', mine:'跳过', item:item, skipped:true};
    logPractice('pp', false);
  }
  PS.idx++; renderPaperQ();
}
function paperNext(){
  if(PS.answers[PS.idx]===undefined){ toast('请先作答；不会可以点「跳过本题」'); return; }
  PS.idx++; renderPaperQ();
}
function ansText(item, mine){
  var q=item.q;
  if(item.type==='judge') return {mine:mine||'未作答', right:q.ans?'正确':'错误'};
  if(item.type==='multi') return {mine:mine||'未作答', right:(q.ans||[]).map(function(i){return String.fromCharCode(65+i);}).join('')};
  if(item.type==='program') return {mine:mine||'未作答', right:'见参考代码'};
  return {mine:mine||'未作答', right:String.fromCharCode(65+q.ans)};
}
function finishPaper(){
  stopPaperTimer();
  var total=PS.qs.length, score=PS.score;
  var pct=Math.round(score/total*100);
  var old=S.adv.papers[PS.ch];
  if(!old||score>old.score) S.adv.papers[PS.ch]={score:score,time:todayStr()};
  save();
  var h='<div class="card center"><div class="big">'+score+' / '+total+'</div>'
    +'<div class="muted mt">得分率 '+pct+'%</div>'
    +'<div class="mt"><span class="pill '+(pct>=60?'ok':'warn')+'">'+(pct>=60?'及格，继续保持':'再多练几遍就好')+'</span></div>'
    +'<button class="btn mt" onclick="closePaper()">完成</button></div>';
  var wrongs=[];
  PS.answers.forEach(function(a,i){ if(a && !a.ok) wrongs.push({i:i,a:a}); });
  if(wrongs.length){
    h+='<div class="card"><h2>错题回顾（'+wrongs.length+' 题）</h2>';
    wrongs.forEach(function(x){
      var a=x.a, item=a.item;
      if(!item){ h+='<div class="li"><div class="m"><div class="w" style="font-size:14px">第'+(x.i+1)+'题</div></div></div>'; return; }
      var at=ansText(item,a.mine);
      h+='<div class="wrongitem">'
        +'<div class="row"><b style="font-size:14px">第'+(x.i+1)+'题</b><span class="pill gray">'+TYPE_NAME[item.type]+'</span></div>'
        +'<div class="mt">'+stemHTML(item.q.stem)+'</div>'
        +'<div class="muted mt">你的答案：<b>'+esc(at.mine)+'</b>　正确答案：<b style="color:var(--ok)">'+esc(at.right)+'</b></div>'
        +(item.type==='program'&&item.q.ans?'<div class="label-mini mt">参考代码</div><div class="codebox">'+esc(item.q.ans)+'</div>':'')
        +(a.why?'<div class="muted mt" style="white-space:pre-wrap">'+esc(a.why)+'</div>':'')
        +'</div>';
    });
    h+='</div>';
  }
  document.getElementById('paperOv').innerHTML=paperHead()+'<div class="body" id="paperOvBody">'+h+'</div>';
  var b=document.getElementById('paperOvBody'); if(b) b.scrollTop=0;
  var ck=document.getElementById('paperClock'); if(ck){ ck.textContent='已交卷'; ck.className='pill gray'; }
  window._inPaper=false;
}

/* ============ 统计页 ============ */
function renderStat(){
  var el=document.getElementById('v-stat');
  var days=Object.keys(S.log).sort().slice(-30);
  var lc=learnedCount();
  var totalOk=0,totalBad=0,totalLv=0,totalPp=0;
  days.forEach(function(d){ var l=S.log[d]; totalOk+=l.ok||0; totalBad+=l.bad||0; totalLv+=l.lv||0; totalPp+=l.pp||0; });
  var acc=(totalOk+totalBad)?Math.round(totalOk/(totalOk+totalBad)*100):0;
  var h='<div class="card"><div class="row"><div><div class="muted">已掌握知识点</div><div class="big">'+lc+'</div></div>'
    +'<div style="text-align:right"><div class="muted">总正确率</div><div class="big">'+acc+'%</div></div></div>'
    +'<div class="muted mt">近 30 天：答对 '+totalOk+' · 答错 '+totalBad+' · 闯关 '+totalLv+' 次 · 试卷 '+totalPp+' 题</div></div>';
  // 打卡日历
  h+='<div class="card"><h2>打卡日历（近 30 天）</h2><div class="cal">';
  var today=todayStr();
  for(var i=29;i>=0;i--){
    var day=addDays(today,-i);
    var on=dayActive(S.log[day]);
    h+='<div class="'+(on?'on':'')+' '+(day===today?'today':'')+'">'+(+day.slice(8))+'</div>';
  }
  h+='</div><div class="muted mt" style="font-size:12px">日常答题、闯关、试卷都会点亮打卡</div></div>';
  // 按章节掌握分布
  h+='<div class="card"><h2>各章掌握情况</h2>';
  (window.PY_CHAPTERS||[]).forEach(function(c){
    var arr=P_BY_CH[c[0]]||[], done=arr.filter(function(p){return ps(p.i).st===2;}).length;
    var pct=arr.length?Math.round(done/arr.length*100):0;
    h+='<div style="margin-bottom:8px"><div class="row"><span style="font-size:13px">'+c[0]+'.'+esc(c[1])+'</span><span class="muted">'+done+'/'+arr.length+'</span></div>'
      +'<div class="bar" style="margin:4px 0 0"><i style="width:'+pct+'%"></i></div></div>';
  });
  h+='</div>';
  // 闯关与试卷
  var doneLv=Object.keys(S.adv.levels||{}).length;
  var donePaper=Object.keys(S.adv.papers||{}).length;
  h+='<div class="card"><h2>实战统计</h2><div class="muted">已过关卡：'+doneLv+'</div>'
    +'<div class="muted mt">已完成试卷：'+donePaper+' 套</div></div>';
  el.innerHTML=h;
}

/* ============ 设置页 ============ */
var lookOpen=false;
function toggleLook(){ lookOpen=!lookOpen; renderSet(); }
function renderSet(){
  var el=document.getElementById('v-set'), s=S.s, h='';
  // Python 引擎放最前：这是新用户最容易漏掉、且直接决定编程功能能否用的关键项
  h+='<div class="card"><h2>Python 引擎</h2>'
    +'<div class="muted" id="pyStatus">'+(pyReady()?'<span class="pill ok">已就绪</span> 编程题、闯关第 3 层都能用':'<span class="pill warn">尚未加载</span> 编程题和闯关第 3 层需要它')+'</div>'
    +(pyReady()?'':'<button class="btn mt" onclick="loadPy()">'+ico('code','sm')+'加载 Python 引擎</button>')
    +'<div class="muted mt" style="font-size:12px">引擎文件已内置在应用里，加载不耗流量；之后可完全离线运行代码。</div></div>';

  h+='<div class="card"><h2>日常考核题型</h2><div class="muted" style="margin-bottom:8px">启用的题型全部答对，知识点才记为「已掌握」。编程大题在实战线考核。</div>';
  [['judge','判断题'],['single','单选题'],['multi','多选题'],['cloze','代码填空']].forEach(function(p){
    h+='<div class="li"><div class="m"><div class="w" style="font-size:15px">'+p[1]+'</div></div>'
      +'<label class="sw"><input type="checkbox" '+(s.types[p[0]]?'checked':'')+' onchange="setType(\''+p[0]+'\',this.checked)"><i></i></label></div>';
  });
  h+='</div>';

  h+='<div class="card"><h2>复习</h2>'
    +'<div class="li"><div class="m"><div class="w" style="font-size:15px">复习总开关</div><div class="t">关闭后进入「只记忆」模式</div></div>'
    +'<label class="sw"><input type="checkbox" '+(s.revOn?'checked':'')+' onchange="setRev(this.checked)"><i></i></label></div>';
  if(s.revOn){
    h+='<div class="muted mt">复习强度</div><div class="seg mt">';
    [1,2,3,4].forEach(function(k){ h+='<button class="'+(s.tier===k?'on':'')+'" onclick="setTier('+k+')">'+TIER_NAME[k]+'</button>'; });
    h+='</div><div class="muted mt">节点：'+TIERS[s.tier].join(' / ')+' 天'+(s.tier===4?'；超过 100 天毕业':'')+'</div>';
    if(s.tier===4){
      h+='<div class="li mt"><div class="m"><div class="w" style="font-size:15px">答对拉长间隔</div><div class="t">关闭则固定每 3 天复习，连续答对 15 次毕业</div></div>'
        +'<label class="sw"><input type="checkbox" '+(s.stretch?'checked':'')+' onchange="setStretch(this.checked)"><i></i></label></div>';
    }
  }
  h+='</div>';

  h+='<div class="card"><h2>每日安排</h2>'
    +'<div class="li"><div class="m"><div class="w" style="font-size:15px">每日新知识点</div></div>'
    +'<div class="seg">'+[3,5,8,10,15].map(function(n){return '<button class="'+(s.daily===n?'on':'')+'" onclick="setDaily('+n+')">'+n+'</button>';}).join('')+'</div></div>'
    +'<div class="li"><div class="m"><div class="w" style="font-size:15px">章节测验限时</div><div class="t">每套试卷的作答时间，到点自动交卷</div></div>'
    +'<div class="seg">'+[10,15,20,30,45].map(function(n){return '<button class="'+(s.mins===n?'on':'')+'" onclick="setMins('+n+')">'+n+'</button>';}).join('')+'</div></div>'
    +'<div class="li"><div class="m"><div class="w" style="font-size:15px">考试日期</div><div class="t">'+(s.exam?'首页会显示倒计时和进度提醒':'选填，用于首页倒计时')+'</div></div>'
    +'<input type="date" class="datein" value="'+esc(s.exam||'')+'" onchange="setExam(this.value)">'
    +(s.exam?'<button class="btn line sm" onclick="setExam(\'\')">清除</button>':'')+'</div>'
    +'</div>';

  h+='<div class="card"><h2>数据备份</h2><div class="stack">'
    +'<button class="btn line" onclick="exportData()">'+ico('download','sm')+'导出备份（JSON）</button>'
    +'<button class="btn line" onclick="document.getElementById(\'imp\').click()">'+ico('upload','sm')+'导入备份</button>'
    +'<input type="file" id="imp" accept=".json,application/json" class="hide" onchange="importData(this)"></div>'
    +'<div class="muted mt">换手机或清理浏览器数据前，先导出备份。</div></div>';

  // 外观自定义折叠收纳：内容与功能设置分开，页面不再被 8 个外观卡占满
  h+='<div class="card"><div class="row" style="cursor:pointer" onclick="toggleLook()"><h2 style="margin:0">外观自定义</h2>'
    +'<span class="pill gray">'+(lookOpen?'收起':'展开 · 主题/字号/配色/背景')+'</span></div>'
    +'<div class="muted mt" style="font-size:12px">主题、字号、圆角、字体、配色、背景照片</div></div>';
  if(lookOpen) h+=renderLookCard();

  h+='<div class="card"><h2>危险操作</h2><button class="btn line" onclick="resetAll()">'+ico('trash-2','sm')+'清空全部学习记录</button></div>';
  el.innerHTML=h;
}
function setType(k,v){
  var on=0; for(var x in S.s.types) if(S.s.types[x]) on++;
  if(!v && on<=1){ toast('至少保留一种题型'); renderSet(); return; }
  S.s.types[k]=v; save();
}
function setRev(v){
  S.s.revOn=v;
  if(v){
    var t=todayStr(), tier=S.s.tier;
    for(var i in S.p){ var r=S.p[i];
      if(r.st===2&&!r.next){ r.grad=0;r.step=0;r.run=0;
        r.next=addDays(t,(tier===4&&!S.s.stretch)?3:TIERS[tier][0]); }
    }
  }
  save(); renderSet();
}
function setTier(k){ S.s.tier=k; save(); renderSet(); }
function setStretch(v){ S.s.stretch=v; save(); renderSet(); }
function setDaily(n){ S.s.daily=n; save(); renderSet(); }
function setMins(n){ S.s.mins=n; save(); renderSet(); }
function setExam(v){ S.s.exam=v||''; save(); renderSet(); }
function exportData(){
  var blob=new Blob([JSON.stringify(S)],{type:'application/json'});
  var a=document.createElement('a'); a.href=URL.createObjectURL(blob);
  a.download='python-learn-backup-'+todayStr()+'.json';
  document.body.appendChild(a); a.click(); a.remove(); toast('备份已导出');
}
function importData(inp){
  var f=inp.files&&inp.files[0]; if(!f) return;
  var rd=new FileReader();
  rd.onload=function(){
    try{ var o=JSON.parse(rd.result); if(!o||!o.s||!o.p){toast('备份格式不对');return;}
      S=o; if(!S.ui) S.ui=defState().ui; if(!S.adv) S.adv=defState().adv;
      if(!S.s.types) S.s.types=defState().s.types;
      delete S.s.types.program;
      save(); applyTheme(); applyPhoto(); toast('导入成功'); render();
    }catch(e){ toast('导入失败'); }
  };
  rd.readAsText(f);
}
function resetAll(){
  if(!confirm('确定清空全部学习记录？不可恢复，建议先导出备份。')) return;
  localStorage.removeItem(KEY); S=defState(); save(); applyTheme(); applyPhoto(); toast('已清空'); render();
}

/* ============ 外观系统：主题 / 字号 / 图标 / 字体 / 圆角 / 配色 / 背景 ============ */
var THEMES={
  sky:{name:'晴空蓝',ds:'清爽默认',bg:'#f5f6f8',card:'#ffffff',fg:'#1c1f24',sub:'#6b7280',line:'#e5e7eb',brand:'#3b6ef5',brand2:'#eef3ff',icon:'line',fontId:'sys'},
  warm:{name:'暖阳橙',ds:'温柔护眼',bg:'#faf7f2',card:'#ffffff',fg:'#2b2320',sub:'#8a7d74',line:'#ece5dc',brand:'#c2673b',brand2:'#fbeee6',icon:'line',fontId:'sys'},
  green:{name:'青草绿',ds:'自然清新',bg:'#f3f8f4',card:'#ffffff',fg:'#1f2b22',sub:'#6b7d70',line:'#e1ece3',brand:'#2f9e5f',brand2:'#e8f6ed',icon:'line',fontId:'sys'},
  night:{name:'夜间黑',ds:'省电护眼',bg:'#141821',card:'#1e2430',fg:'#e8ecf2',sub:'#98a2b3',line:'#2e3644',brand:'#6b9dff',brand2:'#233154',icon:'line',fontId:'sys'}
};
var SLOTS=[['bg','背景色'],['card','卡片色'],['fg','文字色'],['brand','主题色'],['brand2','浅主题色']];
var PAGES=[['home','首页'],['list','大纲'],['read','实战'],['stat','统计'],['set','设置']];
var ICON_STYLES=[['thin','纤细','线条更轻'],['bold','加粗','线条更重'],['duo','双色','底色块'],['solid','实心','填充风格']];
var FONTS=[['sys','系统默认','跟随手机'],['song','宋体','衬线'],['kai','楷体','手写感'],['hei','黑体','无衬线']];
var FS_OPTS=[['','标准',''],['s','小字','更省屏'],['l','大字','更好读'],['xl','特大','最护眼']];
var RADIUS_OPTS=[['','默认',''],['s','小巧',''],['l','圆润','']];

function applyTheme(){
  var t=THEMES[S.ui.theme]||THEMES.sky, r=document.documentElement.style;
  var vals={bg:t.bg,card:t.card,fg:t.fg,sub:t.sub,line:t.line,brand:t.brand,brand2:t.brand2};
  for(var k in vals){ var v=(S.ui.slots&&S.ui.slots[k])||vals[k]; r.setProperty('--'+k,v); }
  document.body.setAttribute('data-icon', S.ui.icon||t.icon||'');
  document.body.setAttribute('data-font', S.ui.font||t.fontId||'sys');
  document.body.setAttribute('data-fs', S.ui.fs||'');
  var rr={s:8,l:22}; r.setProperty('--r', ((S.ui.radius&&rr[S.ui.radius])||14)+'px');
  var meta=document.querySelector('meta[name=theme-color]');
  if(meta) meta.setAttribute('content',(S.ui.slots&&S.ui.slots.brand)||t.brand);
  applyPageColors();
}
function setTheme(k){ S.ui.theme=k; save(); applyTheme(); renderSet(); }
function setIconStyle(id){ S.ui.icon=id||''; save(); applyTheme(); renderSet(); }
function setFontId(id){ S.ui.font=id||''; save(); applyTheme(); renderSet(); }
function setFs(id){ S.ui.fs=id||''; save(); applyTheme(); renderSet(); }
function setRadius(id){ S.ui.radius=id||''; save(); applyTheme(); renderSet(); }
function setSlot(k,val){ if(val) S.ui.slots[k]=val; else delete S.ui.slots[k]; save(); applyTheme(); }
function setPageColor(page,k,val){
  if(!S.ui.pages[page]) S.ui.pages[page]={};
  if(val) S.ui.pages[page][k]=val; else delete S.ui.pages[page][k];
  if(!S.ui.pages[page].bg && !S.ui.pages[page].card) delete S.ui.pages[page];
  save(); applyPageColors();
}
function applyPageColors(){
  var map={home:'v-home',list:'v-list',stat:'v-stat',set:'v-set',read:'v-read',study:'study'};
  for(var p in map){
    var el=document.getElementById(map[p]); if(!el) continue;
    var c=S.ui.pages[p];
    if(c && c.bg) el.style.setProperty('--bg', c.bg); else el.style.removeProperty('--bg');
    if(c && c.card) el.style.setProperty('--card', c.card); else el.style.removeProperty('--card');
  }
}
/* 背景照片：单独存 localStorage，避免主状态变大 */
var PHOTO_KEY='py_photo_v1';
function getPhoto(){ try{ return JSON.parse(localStorage.getItem(PHOTO_KEY)); }catch(e){ return null; } }
function setPhotoData(o){ try{ localStorage.setItem(PHOTO_KEY, JSON.stringify(o)); }catch(e){ toast('存储空间不足，照片未保存'); } }
function delPhotoStore(){ try{ localStorage.removeItem(PHOTO_KEY); }catch(e){} }
function applyPhoto(){
  var layer=document.getElementById('bgphoto'), mask=document.getElementById('bgmask');
  if(!layer) return;
  var p=getPhoto();
  if(!p||!p.data){ layer.classList.add('hide'); if(mask)mask.classList.add('hide'); document.body.classList.remove('hasphoto'); return; }
  layer.style.backgroundImage='url('+p.data+')';
  layer.style.filter=(p.blur?'blur('+p.blur+'px)':'none');
  document.documentElement.style.setProperty('--phmask','rgba(0,0,0,'+(p.mask==null?0.35:p.mask)+')');
  document.documentElement.style.setProperty('--carda', p.carda==null?92:p.carda);
  layer.classList.remove('hide'); if(mask)mask.classList.remove('hide');
  document.body.classList.add('hasphoto');
}
function onPhotoFile(inp){
  var f=inp.files && inp.files[0]; if(!f) return;
  var rd=new FileReader();
  rd.onload=function(){
    var img=new Image();
    img.onload=function(){
      var max=1280, w=img.width, h=img.height;
      if(w>max||h>max){ if(w>h){ h=Math.round(h*max/w); w=max; } else { w=Math.round(w*max/h); h=max; } }
      var cv=document.createElement('canvas'); cv.width=w; cv.height=h;
      cv.getContext('2d').drawImage(img,0,0,w,h);
      var data=cv.toDataURL('image/jpeg',0.72);
      setPhotoData({data:data,blur:0,mask:0.35,carda:92});
      applyPhoto(); renderSet(); toast('背景已更新');
    };
    img.src=rd.result;
  };
  rd.readAsDataURL(f);
}
function setPhotoProp(k,val){ var p=getPhoto(); if(!p) return; p[k]=+val; setPhotoData(p); applyPhoto(); }
function removePhoto(){ delPhotoStore(); applyPhoto(); renderSet(); toast('背景已移除'); }
function resetLook(){
  S.ui={theme:'sky', slots:{}, pages:{}, photo:{}, photoMeta:{}, icon:'', font:'', fs:'', radius:''};
  delPhotoStore(); save(); applyTheme(); applyPhoto(); renderSet(); toast('外观已恢复默认');
}
var lookPage='home';
function renderLookCard(){
  var ui=S.ui, t=THEMES[ui.theme]||THEMES.sky, h='';
  h+='<div class="card"><h2>外观 · 风格</h2><div class="themes">';
  for(var key in THEMES){ (function(x){
    var th=THEMES[x];
    h+='<button class="'+(x===ui.theme?'on':'')+'" onclick="setTheme(\''+x+'\')">'
      +'<span class="sw2" style="background:'+th.bg+'"><i style="background:'+th.brand+'"></i></span>'
      +'<span><div class="nm">'+th.name+'</div><div class="ds">'+th.ds+'</div></span></button>';
  })(key); }
  h+='</div></div>';

  // 字号
  h+='<div class="card"><h2>外观 · 字号</h2><div class="muted" style="margin-bottom:8px">嫌字太小或太大，在这里调</div><div class="pgsel">';
  FS_OPTS.forEach(function(o){ h+='<button class="'+((ui.fs||'')===o[0]?'on':'')+'" onclick="setFs(\''+o[0]+'\')">'+o[1]+'</button>'; });
  h+='</div></div>';

  // 圆角
  h+='<div class="card"><h2>外观 · 卡片圆角</h2><div class="pgsel">';
  RADIUS_OPTS.forEach(function(o){ h+='<button class="'+((ui.radius||'')===o[0]?'on':'')+'" onclick="setRadius(\''+o[0]+'\')">'+o[1]+'</button>'; });
  h+='</div></div>';

  // 图标样式
  h+='<div class="card"><h2>外观 · 图标样式</h2><div class="optgrid">';
  h+='<button class="'+(ui.icon===''?'on':'')+'" onclick="setIconStyle(\'\')"><span class="og-ic">'+ico('star','lg')+'</span><span class="og-t">跟随风格<small>默认</small></span></button>';
  ICON_STYLES.forEach(function(st){
    h+='<button class="'+(ui.icon===st[0]?'on':'')+'" onclick="setIconStyle(\''+st[0]+'\')"><span class="og-ic" data-icon="'+st[0]+'">'+ico('star','lg')+'</span><span class="og-t">'+st[1]+'<small>'+st[2]+'</small></span></button>';
  });
  h+='</div></div>';

  // 字体
  h+='<div class="card"><h2>外观 · 字体</h2><div class="muted" style="margin-bottom:8px">均用手机自带字体，不联网下载</div><div class="optgrid">';
  h+='<button class="'+(ui.font===''?'on':'')+'" onclick="setFontId(\'\')"><span class="og-f">字</span><span class="og-t">跟随风格<small>默认</small></span></button>';
  FONTS.forEach(function(f){
    h+='<button class="'+(ui.font===f[0]?'on':'')+'" onclick="setFontId(\''+f[0]+'\')"><span class="og-f" data-font="'+f[0]+'">字</span><span class="og-t">'+f[1]+'<small>'+f[2]+'</small></span></button>';
  });
  h+='</div></div>';

  // 自定义配色
  h+='<div class="card"><h2>外观 · 自定义配色</h2><div class="muted" style="margin-bottom:6px">在风格基础上单独改色，点还原回到默认</div>';
  SLOTS.forEach(function(p){
    var v=(ui.slots&&ui.slots[p[0]])||t[p[0]];
    h+='<div class="cslot"><div class="m"><div class="w" style="font-size:14px">'+p[1]+'</div></div>'
      +'<input type="color" value="'+v+'" onchange="setSlot(\''+p[0]+'\',this.value)">'
      +((ui.slots&&ui.slots[p[0]])?'<button class="btn line sm" onclick="setSlot(\''+p[0]+'\',\'\')">还原</button>':'')+'</div>';
  });
  h+='</div>';

  // 页面单独配色
  h+='<div class="card"><h2>外观 · 单页配色</h2><div class="muted" style="margin-bottom:6px">只让某一页换色</div><div class="pgsel">';
  PAGES.forEach(function(p){ h+='<button class="'+(lookPage===p[0]?'on':'')+'" onclick="lookPage=\''+p[0]+'\';renderSet()">'+p[1]+'</button>'; });
  h+='</div>';
  var pc=ui.pages[lookPage]||{};
  [['bg','该页底色'],['card','该页卡片色']].forEach(function(p){
    var v=pc[p[0]]||t[p[0]];
    h+='<div class="cslot"><div class="m"><div class="w" style="font-size:14px">'+p[1]+'</div></div>'
      +'<input type="color" value="'+v+'" onchange="setPageColor(\''+lookPage+'\',\''+p[0]+'\',this.value)">'
      +(pc[p[0]]?'<button class="btn line sm" onclick="setPageColor(\''+lookPage+'\',\''+p[0]+'\',\'\')">还原</button>':'')+'</div>';
  });
  h+='</div>';

  // 背景照片
  var p=getPhoto();
  h+='<div class="card"><h2>外观 · 背景照片</h2><div class="muted" style="margin-bottom:8px">上传后可模糊、调遮罩，保证文字看得清</div>';
  h+='<input type="file" id="phFile" accept="image/*" class="hide" onchange="onPhotoFile(this)">';
  h+='<div class="row" style="gap:8px"><button class="btn line" style="flex:1" onclick="document.getElementById(\'phFile\').click()">'+ico('upload','sm')+(p?'更换照片':'上传照片')+'</button>'
    +(p?'<button class="btn line" style="flex:1" onclick="removePhoto()">'+ico('trash-2','sm')+'移除</button>':'')+'</div>';
  if(p){
    h+='<div class="muted mt">模糊 '+p.blur+'px</div><input class="rng" type="range" min="0" max="20" step="1" value="'+p.blur+'" oninput="setPhotoProp(\'blur\',this.value)">';
    h+='<div class="muted mt">遮罩深浅 '+Math.round(p.mask*100)+'%</div><input class="rng" type="range" min="0" max="0.85" step="0.05" value="'+p.mask+'" oninput="setPhotoProp(\'mask\',this.value)">';
    h+='<div class="muted mt">卡片不透明度 '+p.carda+'%</div><input class="rng" type="range" min="40" max="100" step="2" value="'+p.carda+'" oninput="setPhotoProp(\'carda\',this.value)">';
  }
  h+='<button class="btn line mt" onclick="resetLook()">'+ico('rotate-ccw','sm')+'外观全部恢复默认</button></div>';
  return h;
}
