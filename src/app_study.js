/* ============ 首页 ============ */
function renderHome(){
  var d=S.d, s=S.s, el=document.getElementById('v-home');
  var lc=learnedCount(), total=POINTS.length, pct=total?Math.round(lc/total*100):0;
  var nd=d.newIds.length, ndn=d.doneIds.length;
  var rd=s.revOn?d.revIds.length:0, rdn=s.revOn?d.revDone.length:0;
  var newLeft=nd-ndn, revLeft=rd-rdn;
  var h='';

  // —— 主卡：今日任务。首页只给一个主动作，避免一堆卡片让人找半天 ——
  var allDone=(newLeft<=0 && revLeft<=0);
  var tot=nd+rd, don=ndn+rdn;
  h+='<div class="card">'
    +'<div class="row"><h2 style="margin:0">今日任务</h2>'
    +'<span class="pill '+(allDone&&tot>0?'ok':'gray')+'">'+(tot>0?don+' / '+tot:'暂无安排')+'</span></div>';
  if(tot>0){
    h+='<div class="tasks">';
    h+='<div class="tk"><div class="tk-h"><span>新知</span><b>'+ndn+'/'+nd+'</b></div>'
      +'<div class="bar" style="margin:6px 0 0"><i style="width:'+(nd?Math.round(ndn/nd*100):0)+'%"></i></div></div>';
    if(s.revOn){
      h+='<div class="tk"><div class="tk-h"><span>复习</span><b>'+rdn+'/'+rd+'</b></div>'
        +'<div class="bar" style="margin:6px 0 0"><i style="width:'+(rd?Math.round(rdn/rd*100):0)+'%"></i></div></div>';
    }
    h+='</div>';
  }
  if(newLeft>0){
    h+='<button class="btn mt" onclick="startNew(0)">'+ico('book-open','sm')+'开始学习（剩 '+newLeft+' 个新知识点）</button>';
  }else if(revLeft>0){
    h+='<button class="btn mt" onclick="startReview()">'+ico('rotate-ccw','sm')+'开始复习（剩 '+revLeft+' 个）</button>';
  }else if(tot>0){
    h+='<div class="donebox mt">'+ico('circle-check','sm')+' 今日任务已完成</div>';
  }else{
    h+='<div class="muted mt">今天没有安排，去大纲或实战自己挑着练</div>';
  }
  if(newLeft>0 && revLeft>0){
    h+='<button class="btn ghost mt" onclick="startReview()">'+ico('rotate-ccw','sm')+'先复习（剩 '+revLeft+' 个）</button>';
  }
  h+='</div>';

  // —— 进度卡 ——
  h+='<div class="card"><div class="row"><div><div class="muted">已掌握</div><div class="big">'+lc+' <span class="muted" style="font-size:14px">知识点</span></div></div>'
    +'<div style="text-align:right"><div class="muted">连续打卡</div><div class="big">'+S.streak.n+' <span class="muted" style="font-size:14px">天</span></div></div></div>'
    +'<div class="bar"><i style="width:'+pct+'%"></i></div>'
    +'<div class="muted">共 '+total+' 个知识点，已完成 '+pct+'%</div>';
  var pi=planInfo();
  if(pi.days!==null){
    if(pi.days<0){
      h+='<div class="muted mt">考试日期已过，可在设置里更新</div>';
    }else{
      var late=pi.needDays>pi.days;
      h+='<div class="muted mt">距考试还有 <b>'+pi.days+'</b> 天 · 按当前节奏还需 '+pi.needDays+' 天'
        +(late?' <span class="pill warn">偏慢，建议加量</span>':'')+'</div>';
    }
  }
  h+='</div>';

  // 首次使用引导：Python 引擎未就绪时给醒目提示，避免做编程题时才卡住
  if(!pyReady()){
    var isFile=(typeof location!=='undefined' && location.protocol==='file:');
    h+='<div class="card" style="border-left:3px solid var(--brand)">'
      +'<div class="w" style="font-size:15px">'+ico('code','sm')+' 先加载 Python 引擎</div>'
      +'<div class="muted mt" style="font-size:12px">'+(isFile
        ?'当前是直接双击打开的网页版，浏览器不允许读取本地引擎文件。请改用 APK，或在电脑上用「python3 -m http.server」打开本页。'
        :'编程题、闯关第 3 层判分需要它；引擎文件已内置，加载不耗流量')+'</div>'
      +(isFile?'':'<button class="btn mt" style="width:100%" onclick="loadPyHome()">'+ico('play','sm')+' 一键加载</button>')
      +'</div>';
  }

  if(S.sess && S.sess.ids && S.sess.ids.length){
    var sm=S.sess, nm={new:'新知',rev:'复习',one:'单点学习'}[sm.mode]||'学习';
    h+='<div class="card"><div class="row"><h2 style="margin:0">上次没学完</h2><span class="pill warn">'+nm+' · 第 '+(sm.ci+1)+' / '+sm.ids.length+'</span></div>'
      +'<div class="muted mt">'+(sm.phase==='exam'?'停在考核阶段':'停在记忆卡阶段')+'</div>'
      +'<div class="row mt" style="gap:8px"><button class="btn" style="flex:2" onclick="resumeSess()">'+ico('play','sm')+'继续</button>'
      +'<button class="btn line" style="flex:1" onclick="dropSess()">'+ico('x','sm')+'放弃</button></div></div>';
  }

  var remain=pi.remain;
  if(remain>0){
    h+='<div class="card"><div class="row"><h2 style="margin:0">加餐</h2><span class="pill gray">不影响每日节奏</span></div>'
      +'<div class="muted mt">想多学可以再解锁 '+Math.min(s.daily,remain)+' 个知识点</div>'
      +'<button class="btn ghost mt" onclick="addExtra()">'+ico('plus','sm')+'加餐 '+Math.min(s.daily,remain)+' 个</button></div>';
  }
  el.innerHTML=h;
}

/* ============ 学习会话 ============ */
var SS=null;
function startNew(extra){
  ensureDay();
  var d=S.d;
  var ids=extra?d.extraIds.filter(function(x){return d.extraDone.indexOf(x)<0;}):d.newIds.filter(function(x){return d.doneIds.indexOf(x)<0;});
  if(!ids.length){ toast('没有待学的知识点'); return; }
  SS={mode:'new', extra:!!extra, ids:ids, phase:'card', ci:0, quiz:null, qi:0, wrong:0};
  openStudy();
}
function addExtra(){
  ensureDay();
  var ids=pickNew(S.s.daily);
  if(!ids.length){ toast('没有更多可学的了'); return; }
  S.d.extraIds=S.d.extraIds.concat(ids);
  ids.forEach(function(id){ var r=ps(id); if(r.st===0) r.st=1; });
  save(); startNew(1);
}
function startReview(){
  ensureDay();
  var d=S.d, ids=d.revIds.filter(function(x){return d.revDone.indexOf(x)<0;});
  if(!ids.length){ toast('今天没有待复习的'); return; }
  SS={mode:'rev', extra:false, ids:ids, phase:'card', ci:0, quiz:null, qi:0, wrong:0};
  openStudy();
}
function startOne(id){
  SS={mode:'one', extra:false, ids:[id], phase:'card', ci:0, quiz:null, qi:0, wrong:0};
  openStudy();
}
function saveSess(){
  S.sess = SS ? {mode:SS.mode, extra:SS.extra, ids:SS.ids, phase:SS.phase, ci:SS.ci,
                 exFor:SS.exFor, exOrder:SS.exOrder, exPos:SS.exPos} : null;
  save();
}
function dropSess(){ S.sess=null; save(); render(); }
function resumeSess(){
  var s=S.sess; if(!s||!s.ids||!s.ids.length) return;
  SS={mode:s.mode, extra:s.extra, ids:s.ids, phase:s.phase, ci:s.ci, quiz:null, qi:0, wrong:0,
      exFor:s.exFor, exOrder:s.exOrder, exPos:s.exPos};
  if(SS.phase==='exam') SS.quiz=makeQuiz(SS.ids[SS.ci]);
  openStudy();
}
function openStudy(){
  document.getElementById('study').classList.remove('hide');
  applyPhoto(); renderStudy();
}
function closeStudy(){ saveSess(); SS=null; document.getElementById('study').classList.add('hide'); applyPhoto(); render(); }
function endStudy(msg){
  SS=null; S.sess=null; save();
  document.getElementById('study').classList.add('hide');
  applyPhoto(); render();
  if(msg) toast(msg);
}
function curP(){ return P_BY_ID[SS.ids[SS.ci]]; }
function scrollTopOf(box){
  var b=box&&box.querySelector('.body'); if(b) b.scrollTop=0;
  window.scrollTo(0,0);
}
function renderStudy(){
  var box=document.getElementById('study');
  if(!SS){ box.innerHTML=''; return; }
  var p=curP(), n=SS.ids.length, title, pct;
  if(SS.phase==='card'){ title=(SS.mode==='rev'?'复习 ':'记忆 ')+(SS.ci+1)+' / '+n; pct=Math.round(SS.ci/n*100); }
  else { title='考核 '+(SS.ci+1)+' / '+n; pct=Math.round((SS.ci+(SS.quiz?SS.qi/SS.quiz.length:0))/n*100); }
  var head='<div class="top"><button class="x" onclick="closeStudy()" aria-label="退出">'+ico('x')+'</button>'
    +'<div style="flex:1"><div class="prog">'+title+'</div>'
    +'<div class="bar" style="margin:6px 0 0"><i style="width:'+pct+'%"></i></div></div></div>';
  var body='';
  if(SS.phase==='card'){
    // 进入每个知识点时，把全部示例洗牌后按顺序展示：一轮内不重复，走完再重洗
    var exs=(p.ex&&p.ex.length)?p.ex:[[p.c,p.o]];
    var exN=exs.length;
    if(SS.exFor!==p.i || !SS.exOrder || SS.exOrder.length!==exN){
      SS.exFor=p.i; SS.exOrder=shuffleIdx(exN); SS.exPos=0;
    }
    if(SS.exPos===undefined || SS.exPos<0 || SS.exPos>=exN) SS.exPos=0;
    var ex=exs[SS.exOrder[SS.exPos]];
    var last=SS.ci+1>=n;
    var moreEx=exN>1;
    var px=cleanText(p.x), pt=cleanText(p.t);
    body='<div class="card"><div class="center"><span class="pill">第'+p.ch+'章 · '+esc(CH_NAMES[p.ch]||'')+'</span></div>'
      +'<div class="word" style="font-size:24px;margin-top:10px">'+esc(p.n)+'</div>'
      +'<div class="tr" style="font-size:15px">'+esc(p.d)+'</div>'
      +'<div class="mt"><div class="label-mini">示例代码 '+(moreEx?'（'+(SS.exPos+1)+'/'+exN+'）':'')+'</div>'
      +'<div class="codebox">'+esc(ex[0])+'</div></div>'
      +'<div class="mt"><div class="label-mini">运行结果</div>'
      +'<div class="codebox out">'+esc(ex[1]||'(无输出)')+'</div></div>'
      +(px?'<div class="notebox mt"><b>要点</b>'+esc(px)+'</div>':'')
      +(pt?'<div class="warnbox mt"><b>注意</b>'+esc(pt)+'</div>':'')
      +(moreEx?'<button class="btn line sm mt" style="width:100%" onclick="toggleCardEx()">'+ico('code','sm')+' 再看一个例子（'+(SS.exPos+1)+'/'+exN+'）</button>':'')
      +'<div class="row" style="gap:8px;margin-top:12px">'
      +(SS.ci>0?'<button class="btn line" style="flex:1" onclick="prevCard()">'+ico('chevron-left','sm')+'上一个</button>':'')
      +'<button class="btn" style="flex:2" onclick="nextCard()">'+(last?ico('circle-check','sm')+'看完去考核':'下一个'+ico('chevron-right','sm'))+'</button>'
      +'</div>'
      +'<div class="muted center mt">'+(last?'这 '+n+' 个都看过了，下面统一考核':'先把这 '+n+' 个都看一遍，看完统一考核')+'</div>'
      +'</div>';
  }else{
    SS.answered=null;
    var q=SS.quiz[SS.qi];
    body=renderQuestion(q);
  }
  box.innerHTML=head+'<div class="body">'+body+'</div>';
  bindQuestion();
  scrollTopOf(box);
}
/* 防御数据里的字面量 None/null —— 之前 162 个知识点的 x 是字符串 "None"，会直接显示「要点：None」 */
function cleanText(s){
  var t=String(s==null?'':s).trim();
  if(!t || t.toLowerCase()==='none' || t.toLowerCase()==='null' || t.toLowerCase()==='nan') return '';
  return t;
}
function shuffleIdx(n){
  var a=[]; for(var i=0;i<n;i++) a.push(i);
  for(var i=n-1;i>0;i--){ var j=Math.floor(Math.random()*(i+1)); var t=a[i]; a[i]=a[j]; a[j]=t; }
  return a;
}
function nextCard(){
  if(SS.ci+1<SS.ids.length){ SS.ci++; saveSess(); renderStudy(); }
  else beginExam();
}
function prevCard(){ if(SS.ci>0){ SS.ci--; saveSess(); renderStudy(); } }
function toggleCardEx(){
  var p=curP(), exs=(p.ex&&p.ex.length)?p.ex:[[p.c,p.o]], n=exs.length;
  if(n<=1) return;
  SS.exPos=(SS.exPos||0)+1;
  if(SS.exPos>=n){ SS.exOrder=shuffleIdx(n); SS.exPos=0; }  // 一轮结束，重新洗牌
  saveSess(); renderStudy();
}
function beginExam(){
  SS.phase='exam'; SS.ci=0; SS.qi=0; SS.gaveUp=false; SS.quiz=makeQuiz(SS.ids[0]);
  saveSess(); renderStudy();
}

/* ============ 出题：日常考核用 判断/单选/多选/填空（编程大题在实战线考核） ============ */
function enabledDailyTypes(){
  var t=S.s.types, a=[];
  if(t.judge) a.push('judge');
  if(t.single) a.push('single');
  if(t.cloze) a.push('cloze');
  if(t.multi) a.push('multi');
  return a.length?a:['judge'];
}
/* onlyTp：只出指定题型（答错后只重出同题型，不必整套重来） */
function makeQuiz(pid, onlyTp){
  var types=enabledDailyTypes(), p=P_BY_ID[pid], qs=[];
  if(onlyTp) types=[onlyTp];
  types.forEach(function(tp){
    if(tp==='judge'){
      var bank=(QUIZ.judge||[]).filter(function(x){return x.pid===pid;});
      var q = bank.length ? bank[Math.floor(Math.random()*bank.length)]
                          : {stem:p.d, ans:true, why:p.t||('这是'+p.n+'的正确描述。')};
      qs.push({kind:'judge', tp:'judge', title:'判断题', stem:q.stem, ans:q.ans, why:q.why});
    }else if(tp==='single'){
      var bank2=(QUIZ.single||[]).filter(function(x){return x.pid===pid;});
      if(bank2.length){
        var s=bank2[Math.floor(Math.random()*bank2.length)];
        qs.push({kind:'choice', tp:'single', title:'单选题', stem:s.stem, sub:s.sub, opts:s.opts, ans:s.ans, why:s.why, multi:false});
      }
    }else if(tp==='cloze'){
      var bank3=(QUIZ.cloze||[]).filter(function(x){return x.pid===pid;});
      if(bank3.length){
        var c=bank3[Math.floor(Math.random()*bank3.length)];
        qs.push({kind:'choice', tp:'cloze', title:'代码填空', stem:c.stem, sub:c.sub, targetOut:c.targetOut||'', opts:c.opts, ans:c.ans, why:c.why, multi:false});
      }
    }else if(tp==='multi'){
      // 多选题为通用概念题，从全部题池随机取1条
      var bank4=(QUIZ.multi||[]);
      if(bank4.length){
        var m=bank4[Math.floor(Math.random()*bank4.length)];
        qs.push({kind:'choice', tp:'multi', title:'多选题', stem:m.stem, opts:m.opts, ans:m.ans, why:m.why, multi:true});
      }
    }
  });
  if(!qs.length) qs.push({kind:'judge', tp:'judge', title:'判断题', stem:p.d, ans:true, why:p.t||'记住这个知识点。'});
  return qs;
}

/* 题干 97% 是代码 —— 必须用等宽代码块渲染，否则缩进和对齐全乱 */
function isCodeLike(s){
  return /^\s*(print\s*\(|import\s|from\s+\w+\s+import|def\s|class\s|for\s|while\s|if\s|elif\s|else\s*:|return\b|[\w\.\[\]]+\s*=[^=]|#|\w+\s*\()/m.test(String(s||''));
}
function stemHTML(stem){
  if(isCodeLike(stem)) return '<div class="codebox">'+esc(stem)+'</div>';
  return '<div class="qstem">'+esc(stem)+'</div>';
}
function optHTML(o,i,multi){
  var mono=(/\n/.test(o)||isCodeLike(o))?' mono':'';
  return '<button class="opt'+mono+'" data-idx="'+i+'" onclick="pickChoice(this)">'
    +(multi?'<span class="ck">□</span>':'')
    +'<span class="ok">'+String.fromCharCode(65+i)+'</span>'
    +'<span class="ot">'+esc(o)+'</span></button>';
}
function renderQuestion(q){
  var h='<div class="card"><div class="row"><h2 style="margin:0">'+esc(q.title)+'</h2><span class="pill gray">'+(SS.qi+1)+' / '+SS.quiz.length+'</span></div>';
  if(q.kind==='judge'){
    h+='<div class="qstem mt">'+esc(q.stem)+'</div>'
      +'<div class="optgrid mt">'
      +'<button class="opt" data-val="true" onclick="pickJudge(this)">'+ico('check','sm')+'<span>正确</span></button>'
      +'<button class="opt" data-val="false" onclick="pickJudge(this)">'+ico('x','sm')+'<span>错误</span></button>'
      +'</div>';
  }else{
    if(q.sub) h+='<div class="muted mt">'+esc(q.sub)+'</div>';
    h+='<div class="mt">'+stemHTML(q.stem)+'</div>';
    // 代码填空题显示目标输出，让用户知道要填什么（避免瞎猜）；概念题没有代码输出，不显示
    if(q.tp==='cloze' && q.targetOut && q.targetOut.indexOf('（概念')!==0){
      h+='<div class="mt"><div class="label-mini">目标输出（补全后整段代码的运行结果）</div>'
        +'<div class="codebox out">'+esc(q.targetOut)+'</div></div>';
    }
    h+='<div class="mt">';
    q.opts.forEach(function(o,i){ h+=optHTML(o,i,q.multi); });
    h+='</div>';
    if(q.multi) h+='<button class="btn mt" id="qSubmit" onclick="submitMulti()">'+ico('check','sm')+'提交答案</button>';
  }
  h+='<div id="qFoot" class="mt"></div>'
    +'<div class="center mt"><button class="linkbtn" id="qGive" onclick="giveUp()">不会，看解析</button></div>'
    +'</div>';
  return h;
}
var judgeSel=null, multiSel={};
function bindQuestion(){
  judgeSel=null; multiSel={};
  var q=SS&&SS.quiz?SS.quiz[SS.qi]:null;
  window._curQ=q;
}
function lockOpts(){
  var list=document.querySelectorAll('#study .opt');
  for(var i=0;i<list.length;i++) list[i].disabled=true;
  return list;
}
function markAnswer(q){
  // 标出正确项（答错/放弃时用）
  var list=document.querySelectorAll('#study .opt');
  if(q.kind==='judge'){
    var el=document.querySelector('#study .opt[data-val="'+q.ans+'"]');
    if(el) el.classList.add('right');
  }else{
    var ans=q.multi?q.ans:[q.ans];
    for(var i=0;i<list.length;i++){
      if(ans.indexOf(+list[i].dataset.idx)>=0) list[i].classList.add('right');
    }
  }
}
function pickJudge(btn){
  var q=window._curQ; if(SS.answered) return;
  SS.answered=true;
  var val=btn.dataset.val==='true';
  lockOpts();
  btn.classList.add(val===q.ans?'right':'wrong');
  if(val!==q.ans) markAnswer(q);
  afterAnswer(val===q.ans);
}
function pickChoice(btn){
  var q=window._curQ; if(SS.answered) return;
  if(q.multi){
    var i=+btn.dataset.idx;
    multiSel[i]=!multiSel[i];
    btn.classList.toggle('sel', !!multiSel[i]);
    var ck=btn.querySelector('.ck'); if(ck) ck.textContent=multiSel[i]?'☑':'□';
    return;
  }
  SS.answered=true;
  var idx=+btn.dataset.idx;
  lockOpts();
  btn.classList.add(idx===q.ans?'right':'wrong');
  if(idx!==q.ans) markAnswer(q);
  afterAnswer(idx===q.ans);
}
function submitMulti(){
  var q=window._curQ; if(SS.answered) return;
  var sel=Object.keys(multiSel).filter(function(k){return multiSel[k];}).map(Number).sort();
  if(!sel.length){ toast('先选出你认为是正确的选项'); return; }
  SS.answered=true;
  var ok=sel.length===q.ans.length && sel.every(function(x,i){return x===q.ans[i];});
  lockOpts();
  document.querySelectorAll('#study .opt').forEach(function(b,i){
    var isAns=q.ans.indexOf(i)>=0;
    if(isAns) b.classList.add('right');
    else if(sel.indexOf(i)>=0) b.classList.add('wrong');
  });
  afterAnswer(ok);
}
/* 逃生口：真不会时看解析。记为「需复习」，不算掌握，也不会卡在这里 */
function giveUp(){
  var q=window._curQ; if(!q || SS.answered) return;
  SS.answered='giveup';
  lockOpts(); markAnswer(q);
  var sb=document.getElementById('qSubmit'); if(sb) sb.classList.add('hide');
  var lg=logToday(); lg.bad++;
  if(SS.mode==='rev'){
    var id=curP().i;
    scheduleNext(id, false);
    if(S.d.revDone.indexOf(id)<0) S.d.revDone.push(id);
    lg.rv++; touchStreak();
  }else{
    SS.wrong++; SS.gaveUp=true;
  }
  save();
  renderFoot(false, true);
}
function renderFoot(ok, gaveUp){
  var q=window._curQ, f=document.getElementById('qFoot');
  if(!f) return;
  var g=document.getElementById('qGive'); if(g) g.classList.add('hide');
  var sb=document.getElementById('qSubmit'); if(sb) sb.classList.add('hide');
  var lastQ=SS.qi+1>=SS.quiz.length, lastP=SS.ci+1>=SS.ids.length;
  var head=gaveUp?'解析':(ok?'答对了':'答错了');
  var h='<div class="why '+(gaveUp?'':(ok?'ok':'bad'))+'"><div class="why-h">'+head+'</div>'
    +'<div class="why-b">'+esc(q.why||'暂无解析')+'</div></div>';
  if(SS.mode==='rev'){
    h+='<button class="btn mt" onclick="qNext()">'+(lastP?'完成复习':'下一个')+ico('chevron-right','sm')+'</button>';
  }else if(gaveUp){
    h+='<button class="btn mt" onclick="qSkip()">记为需复习，'+(lastQ?'结束这个知识点':'继续下一题')+'</button>';
  }else if(ok){
    h+='<button class="btn mt" onclick="qNext()">'+(lastQ?(lastP?'全部完成':'下一个知识点'):'下一题')+ico('chevron-right','sm')+'</button>';
  }else{
    h+='<button class="btn mt" onclick="qRetry()">'+ico('rotate-ccw','sm')+'换一道同类型题再考一次</button>'
      +'<button class="btn line mt" onclick="qSkip()">记为需复习，'+(lastQ?'结束这个知识点':'先跳过')+'</button>';
  }
  f.innerHTML=h;
}
function afterAnswer(ok){
  if(!SS) return;
  var lg=logToday(); if(ok) lg.ok++; else lg.bad++;
  if(SS.mode==='rev'){
    var id=curP().i;
    scheduleNext(id, ok);
    if(S.d.revDone.indexOf(id)<0) S.d.revDone.push(id);
    lg.rv++; touchStreak();
  }else if(!ok){
    SS.wrong++;
  }
  save();
  renderFoot(ok, false);
}
/* 答对后前进 */
function qNext(){
  if(!SS) return;
  if(SS.mode==='rev'){ afterWord(); return; }
  if(SS.qi+1<SS.quiz.length){ SS.qi++; saveSess(); renderStudy(); }
  else finishPoint();
}
/* 答错后只重出同题型（不再整套重考） */
function qRetry(){
  if(!SS) return;
  var q=SS.quiz[SS.qi];
  var nq=makeQuiz(curP().i, q.tp);
  SS.quiz[SS.qi]=nq[0]||q;
  saveSess(); renderStudy();
}
/* 放弃本题：标记需复习后继续 */
function qSkip(){
  if(!SS) return;
  if(SS.mode==='rev'){ afterWord(); return; }
  SS.gaveUp=true;
  if(SS.qi+1<SS.quiz.length){ SS.qi++; saveSess(); renderStudy(); }
  else finishPoint();
}
function finishPoint(){
  var id=curP().i, d=S.d, lg=logToday(), r=ps(id);
  var wasMastered=(r.st===2);
  if(SS.mode==='one' && wasMastered && !SS.gaveUp) scheduleNext(id, true);
  else firstReview(id);
  if(SS.gaveUp){
    // 看解析/跳过：不算掌握，标记需复习并让它尽快再考一次
    var rr=ps(id); rr.need=1; rr.wr+=1; rr.grad=0; rr.next=todayStr();
  }
  if(SS.mode!=='one'){
    if(SS.extra){ if(d.extraDone.indexOf(id)<0) d.extraDone.push(id); }
    else { if(d.doneIds.indexOf(id)<0) d.doneIds.push(id); }
  }
  lg.n++; touchStreak(); save(); afterWord();
}
function afterWord(){
  if(SS.ci+1<SS.ids.length){
    SS.ci++; SS.qi=0; SS.gaveUp=false; SS.quiz=makeQuiz(SS.ids[SS.ci]);
    saveSess(); renderStudy();
  }else{
    var m=SS.mode, ex=SS.extra;
    endStudy(m==='rev'?'复习完成':(m==='one'?'这个知识点已学完':(ex?'加餐完成':'今日新知完成')));
  }
}
