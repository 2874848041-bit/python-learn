/* ============ Python 学习 App - 核心逻辑 ============ */
var KEY = 'py_learn_v1';
var TIERS = {1:[1,7,30], 2:[1,2,4,7,15,30], 3:[1,2,3,5,7,15,30], 4:[3,6,12,24,48,96]};
var TIER_NAME = {1:'轻松', 2:'标准·艾宾浩斯', 3:'强化', 4:'固定翻倍'};
var MAX_REVIEW = 60;
var POINTS = window.PY_POINTS || [];
var P_BY_ID = {};
POINTS.forEach(function(p){ P_BY_ID[p.i] = p; });
var QUIZ = window.PY_QUIZ || {};
var P_BY_CH = {};
POINTS.forEach(function(p){ (P_BY_CH[p.ch]=P_BY_CH[p.ch]||[]).push(p); });
var CH_NAMES = {};
(window.PY_CHAPTERS||[]).forEach(function(c){ CH_NAMES[c[0]] = c[1]; });

function defState(){
  return {
    v:1,
    s:{daily:5, types:{judge:true,single:true,multi:false,cloze:true},
       revOn:true, tier:2, stretch:true, start:'', exam:'', mins:30},
    p:{},  // 知识点掌握状态
    d:{date:'', newIds:[], doneIds:[], revIds:[], revDone:[], extraIds:[], extraDone:[]},
    log:{}, streak:{last:'', n:0}, cur:0, sess:null,
    ui:{theme:'sky', slots:{}, pages:{}, photo:{}, photoMeta:{}, icon:'', font:'', fs:'', radius:''},
    adv:{levels:{}, papers:{}},  // 闯关与试卷进度
    py:{ready:false}
  };
}
var S = load();
function load(){
  try{
    var raw=localStorage.getItem(KEY);
    if(!raw) return defState();
    var o=JSON.parse(raw), d=defState();
    for(var k in d) if(!(k in o)) o[k]=d[k];
    for(var k2 in d.s) if(!(k2 in o.s)) o.s[k2]=d.s[k2];
    for(var k3 in d.s.types) if(!(k3 in o.s.types)) o.s.types[k3]=d.s.types[k3];
    if(o.s.types && 'program' in o.s.types) delete o.s.types.program;  // 旧版遗留的无效开关
    if(!o.ui) o.ui=d.ui; else { for(var k4 in d.ui) if(!(k4 in o.ui)) o.ui[k4]=d.ui[k4]; }
    if(!o.adv) o.adv=d.adv;
    if(!o.py) o.py=d.py;
    return o;
  }catch(e){ return defState(); }
}
function save(){ try{ localStorage.setItem(KEY, JSON.stringify(S)); }catch(e){} }

/* ============ 日期工具 ============ */
function pad(n){return n<10?'0'+n:''+n;}
function todayStr(){ var d=new Date(); return d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate()); }
function addDays(str,n){ var p=str.split('-'); var d=new Date(+p[0],+p[1]-1,+p[2]); d.setDate(d.getDate()+n);
  return d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate()); }
function diffDays(a,b){ var p=a.split('-'),q=b.split('-'),d1=new Date(+p[0],+p[1]-1,+p[2]),d2=new Date(+q[0],+q[1]-1,+q[2]);
  return Math.round((d2-d1)/86400000); }

/* ============ 知识点状态 ============ */
function ps(i){
  var r=S.p[i];
  if(!r){ r=S.p[i]={st:0,need:0,step:0,next:'',run:0,grad:0,r:0,wr:0,last:''}; }
  return r;
}
function learnedCount(){ var n=0; for(var i in S.p) if(S.p[i].st===2) n++; return n; }
function dueReviews(date){
  var arr=[];
  for(var i in S.p){ var r=S.p[i];
    if(r.st===2 && !r.grad && r.next && r.next<=date) arr.push([+i, r.next]); }
  arr.sort(function(a,b){return a[1]<b[1]?-1:a[1]>b[1]?1:a[0]-b[0];});
  return arr.slice(0,MAX_REVIEW).map(function(x){return x[0];});
}
function pickNew(n){
  var out=[], c=S.cur;
  while(out.length<n && c<POINTS.length){
    var id=POINTS[c].i;
    if(!S.p[id] || S.p[id].st===0) out.push(id);
    c++;
  }
  var p=S.cur;
  while(p<POINTS.length && S.p[POINTS[p].i] && S.p[POINTS[p].i].st!==0) p++;
  S.cur=p;
  return out;
}

/* ============ 每日结算 ============ */
function ensureDay(){
  var t=todayStr(), d=S.d;
  if(d.date===t) return;
  var first=!d.date;
  var prevAllDone=d.newIds.length>0 && d.doneIds.length>=d.newIds.length && d.revDone.length>=d.revIds.length;
  var carryNew=d.newIds.filter(function(id){return d.doneIds.indexOf(id)<0;});
  var carryRev=d.revIds.filter(function(id){return d.revDone.indexOf(id)<0;});
  d.date=t;
  var due=dueReviews(t);
  carryRev.forEach(function(id){ if(due.indexOf(id)<0) due.push(id); });
  d.revIds=due; d.revDone=[];
  if(first || prevAllDone){ d.newIds=pickNew(S.s.daily); d.doneIds=[]; }
  else { d.newIds=carryNew; d.doneIds=[]; }
  d.newIds.forEach(function(id){ var r=ps(id); if(r.st===0) r.st=1; });
  if(!S.log[t]) S.log[t]={n:0,rv:0,ok:0,bad:0};
  save();
}
function touchStreak(){
  var t=todayStr();
  if(S.streak.last===t) return;
  S.streak.n = (S.streak.last===addDays(t,-1)) ? S.streak.n+1 : 1;
  S.streak.last=t;
}
function logToday(){ var t=todayStr(); if(!S.log[t]) S.log[t]={n:0,rv:0,ok:0,bad:0}; return S.log[t]; }
/* 实战（闯关/试卷）也计入打卡与统计 —— 之前只记日常答题，练实战不算打卡 */
function logPractice(kind, ok){
  var lg=logToday();
  if(kind) lg[kind]=(lg[kind]||0)+1;
  if(ok===true) lg.ok++; else if(ok===false) lg.bad++;
  touchStreak(); save();
}
function dayActive(l){ return !!(l && ((l.n||0)+(l.rv||0)+(l.lv||0)+(l.pp||0))>0); }

/* ============ 复习调度 ============ */
function scheduleNext(i, correct){
  var r=ps(i), t=todayStr(), tier=S.s.tier;
  if(correct){
    r.need=0; r.r+=1;
    if(tier===4 && !S.s.stretch){
      r.run=(r.run||0)+1;
      if(r.run>=15){ r.grad=1; r.next=''; }
      else r.next=addDays(t,3);
    }else{
      var seq=TIERS[tier];
      r.step=(r.step||0)+1;
      if(r.step>=seq.length){ r.grad=1; r.next=''; }
      else r.next=addDays(t, seq[r.step]);
      r.run=0;
    }
  }else{
    r.need=1; r.wr+=1; r.run=0;
    r.next=addDays(t,1);
  }
  r.last=t;
}
function firstReview(i){
  var r=ps(i), t=todayStr(), tier=S.s.tier;
  r.st=2; r.step=0; r.run=0; r.grad=0;
  if(!S.s.revOn){ r.next=''; r.grad=1; return; }
  if(tier===4 && !S.s.stretch){ r.next=addDays(t,3); return; }
  r.next=addDays(t, TIERS[tier][0]);
}

/* ============ 提示 ============ */
function toast(msg){
  var el=document.createElement('div'); el.className='toast'; el.textContent=msg;
  document.body.appendChild(el); setTimeout(function(){ el.remove(); },1800);
}
function ico(name, cls){
  var b=(window.ICONS||{})[name];
  if(!b) return '';
  return '<svg class="ico'+(cls?' '+cls:'')+'" viewBox="0 0 24 24" aria-hidden="true">'+b+'</svg>';
}
function esc(s){ return String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;'); }
function shuffle(a){ for(var j=a.length-1;j>0;j--){ var k=Math.floor(Math.random()*(j+1)); var t=a[j];a[j]=a[k];a[k]=t; } return a; }

/* ============ 视图切换 ============ */
var curView='home';
function show(v){
  if(curView===v) return;
  curView=v;
  applyPhoto();
  ['home','list','read','stat','set'].forEach(function(x){
    var el=document.getElementById('v-'+x); if(el) el.classList.toggle('hide', x!==v);
  });
  document.querySelectorAll('.tabs button').forEach(function(b){ b.classList.toggle('on', b.dataset.v===v); });
  window.scrollTo(0,0);   // 换页回到顶部，否则上一页的滚动位置会带到新页面
  render();
}
document.querySelectorAll('.tabs button').forEach(function(b){
  b.addEventListener('click', function(){ show(b.dataset.v); });
});
function planInfo(){
  var remain=POINTS.length-learnedCount();
  var today=todayStr(), s=S.s;
  var days=s.exam?diffDays(today,s.exam):null;
  var needDays=s.daily>0?Math.ceil(remain/s.daily):0;
  return {remain:remain, days:days, needDays:needDays};
}

/* ============ 渲染入口 ============ */
function render(){
  ensureDay();
  document.getElementById('hdCount').textContent='已掌握 '+learnedCount()+' / '+POINTS.length;
  if(curView==='home') renderHome();
  else if(curView==='list') renderList();
  else if(curView==='read') renderRead();
  else if(curView==='stat') renderStat();
  else if(curView==='set') renderSet();
}
