/* ============ Pyodide 本地 Python 运行器 ============
 * 默认在 Web Worker 里跑：死循环可以被真正中断（terminate），不会卡死界面。
 * Worker 不可用（file:// 协议、个别 WebView）时自动回退到主线程执行。
 */
var PY = null;            // 主线程实例（仅回退时使用）
var PYW = null;           // Worker 实例
var PY_MODE = '';         // 'worker' | 'main' | ''
var PY_LOADING = false;
var PY_CALLBACKS = [];
var PY_SEQ = 0;
var PY_PENDING = {};      // id -> {done, timer}
var PY_LOCAL_BASE = './pyodide/';
var PY_CDN_BASE = 'https://registry.npmmirror.com/pyodide/0.26.4/files/';

function pyReady(){ return PY_MODE==='worker' ? !!PYW : (PY_MODE==='main' && !!PY); }

/* Worker 源码：只负责加载引擎 + 执行包装好的代码 */
var PY_WORKER_SRC = [
  'var PY=null;',
  'onmessage=function(ev){',
  '  var m=ev.data||{};',
  '  if(m.t==="load"){',
  '    try{ importScripts(m.base+"pyodide.js"); }catch(e){ postMessage({t:"loadfail",e:String(e)}); return; }',
  '    loadPyodide({indexURL:m.base}).then(function(py){ PY=py; postMessage({t:"ready"}); },',
  '      function(e){ postMessage({t:"loadfail",e:String(e)}); });',
  '    return;',
  '  }',
  '  if(m.t==="run"){',
  '    try{ var res=PY.runPython(m.wrapped); postMessage({t:"res",id:m.id,out:String(res)}); }',
  '    catch(e){ postMessage({t:"res",id:m.id,err:String(e)}); }',
  '  }',
  '};'
].join('\n');

/* 把用户代码包一层：预置 input、捕获 stdout、异常转成 __ERR__ 文本 */
function buildWrapped(code, inputs){
  var inputsJs = JSON.stringify(inputs||[]);
  return [
    'import sys, io, json',
    '_in = iter(' + inputsJs + ')',
    'def _input(prompt=""):',
    '    try:',
    '        return next(_in)',
    '    except StopIteration:',
    '        return ""',
    '__builtins__.input = _input',
    '_buf = io.StringIO()',
    'sys.stdout = _buf',
    'try:',
    '    ' + code.replace(/\n/g,'\n    '),
    'except BaseException as e:',
    '    print("__ERR__" + type(e).__name__ + ": " + str(e))',
    'sys.stdout = sys.__stdout__',
    '_buf.getvalue()'
  ].join('\n');
}

function pyStatusText(t){
  var st=document.getElementById('pyStatus');
  if(st) st.textContent=t;
}
function onEngineReady(){
  S.py.ready=true; save();
  pyStatusText('Python 引擎已就绪');
  var cbs=PY_CALLBACKS; PY_CALLBACKS=[]; PY_LOADING=false;
  cbs.forEach(function(f){ f&&f(true); });
  if(!PY_SILENT) toast('Python 环境已就绪');
  if(typeof render==='function') render();   // 让首页/设置页的引擎状态同步刷新
}
function onEngineFail(){
  PY_LOADING=false;
  var cbs=PY_CALLBACKS; PY_CALLBACKS=[];
  cbs.forEach(function(f){ f&&f(false); });
}
var PY_SILENT=false;

/* 首页「加载」按钮 */
function loadPyHome(){
  loadPy(function(ok){
    toast(ok?'Python 引擎已就绪':'加载失败，请检查网络后到设置页重试');
    if(curView==='home') renderHome(); else render();
  });
}

/* 依次尝试：Worker本地 → Worker CDN → 主线程本地 → 主线程 CDN */
function loadPy(cb, silent){
  if(pyReady()){ cb && cb(true); return; }
  // file:// 下浏览器禁止读取本地 wasm/zip，必然失败 —— 直接给可操作提示，不做徒劳尝试
  if(location.protocol==='file:'){
    pyStatusText('当前打开方式无法加载引擎：需要通过本地服务器或 APK 打开');
    if(!silent) toast('直接双击打开时无法加载 Python 引擎，请用本地服务器打开或使用 APK 版');
    if(cb) cb(false);
    return;
  }
  if(PY_LOADING){ if(cb) PY_CALLBACKS.push(cb); return; }
  PY_LOADING=true;
  PY_SILENT=!!silent;
  if(!silent) toast('正在准备 Python 环境，首次加载需要几秒…');
  pyStatusText('正在加载 Python 引擎…');
  if(cb) PY_CALLBACKS.push(cb);
  (function attempt(i){
    var base = (i%2===0) ? PY_LOCAL_BASE : PY_CDN_BASE;
    var fn = (i<2) ? startWorkerPy : startMainPy;
    fn(base, function(ok){
      if(ok){ onEngineReady(); return; }
      if(i<3) attempt(i+1); else onEngineFail();
    });
  })(0);
}

function startWorkerPy(base, cb){
  var w=null;
  try{
    var abs=new URL(base, location.href).href;
    var url=URL.createObjectURL(new Blob([PY_WORKER_SRC],{type:'text/javascript'}));
    w=new Worker(url);
  }catch(e){ cb(false); return; }
  var settled=false;
  function fail(){
    if(settled) return; settled=true; clearTimeout(to);
    try{ w.terminate(); }catch(e){}
    if(PYW===w){ PYW=null; PY_MODE=''; }
    cb(false);
  }
  var to=setTimeout(fail, 60000);
  w.onerror=function(){ fail(); };
  w.onmessage=function(ev){
    var m=ev.data||{};
    if(m.t==='ready'){
      if(settled) return; settled=true; clearTimeout(to);
      PYW=w; PY_MODE='worker'; cb(true);
    }else if(m.t==='loadfail'){ fail(); }
    else if(m.t==='res'){ onWorkerRes(m); }
  };
  w.postMessage({t:'load', base:abs});
}
function onWorkerRes(m){
  var p=PY_PENDING[m.id]; if(!p) return;
  clearTimeout(p.timer); delete PY_PENDING[m.id];
  if(m.err) p.done(null, String(m.err));
  else p.done(String(m.out), null);
}
function killWorker(){
  if(PYW){ try{ PYW.terminate(); }catch(e){} }
  PYW=null; PY_MODE='';
  for(var id in PY_PENDING){ clearTimeout(PY_PENDING[id].timer); delete PY_PENDING[id]; }
  S.py.ready=false; save();
  pyStatusText('Python 引擎已被中断，下次运行会自动重新加载');
}

function startMainPy(base, cb){
  var script=document.createElement('script');
  script.src=base+'pyodide.js';
  var settled=false;
  function fail(){ if(settled) return; settled=true; cb(false); }
  script.onload=function(){
    try{
      loadPyodide({indexURL:base}).then(function(py){
        if(settled) return; settled=true;
        PY=py; PY_MODE='main'; cb(true);
      }).catch(fail);
    }catch(e){ fail(); }
  };
  script.onerror=fail;
  document.head.appendChild(script);
}

/* 运行一段 Python 代码，捕获 stdout 和错误。stdin 通过预置 input 实现。 */
function runPython(code, inputs, timeoutMs, done){
  var ms=timeoutMs||4000;
  if(PY_MODE==='worker' && PYW){
    var id=++PY_SEQ;
    var timer=setTimeout(function(){
      if(!PY_PENDING[id]) return;
      var p=PY_PENDING[id]; delete PY_PENDING[id];
      killWorker();
      p.done(null, '运行超时（可能死循环），已中断。\nPython 环境会在下次运行时自动重新加载');
    }, ms);
    PY_PENDING[id]={done:done, timer:timer};
    try{ PYW.postMessage({t:'run', id:id, wrapped:buildWrapped(code, inputs)}); }
    catch(e){
      clearTimeout(timer); delete PY_PENDING[id];
      done(null, String(e));
    }
    return;
  }
  if(!PY || PY_MODE!=='main'){
    loadPy(function(ok){
      if(!ok){ done(null, 'Python 环境未就绪'); return; }
      runPython(code, inputs, timeoutMs, done);
    });
    return;
  }
  // 主线程回退：无法真正中断，只能提示
  var finished=false;
  var timer2=setTimeout(function(){
    if(finished) return; finished=true;
    done(null, '运行超时（可能死循环）。当前环境无法中断，请检查代码后重试');
  }, ms);
  try{
    var res=PY.runPython(buildWrapped(code, inputs));
    finished=true; clearTimeout(timer2);
    done(String(res), null);
  }catch(e){
    finished=true; clearTimeout(timer2);
    done(null, String(e));
  }
}

/* 运行代码并对比输出。expected 是字符串。 */
function runCodeAndCheck(code, expected, cb){
  var exp=(expected||'').replace(/\r/g,'').trim();
  runPython(code, [], 4000, function(out, err){
    if(err){ cb(false, '运行出错：'+err); return; }
    var got=(out||'').replace(/\r/g,'').trim();
    if(got.indexOf('__ERR__')>=0){ cb(false, '代码报错：'+got.replace('__ERR__','')); return; }
    if(got===exp){ cb(true, '运行正确，输出符合预期'); }
    else cb(false, '输出不符\n你的输出：'+(got||'(空)')+'\n期望输出：'+(exp||'(空)'));
  });
}

/* 编程大题：多组测试点判分 */
function runProgramTests(q, cb){
  loadPy(function(ok){
    if(!ok){ cb(false, 'Python 环境未就绪，无法判分'); return; }
    var code=(window._progCode||'');
    if(!code.trim()){ cb(false, '请先写代码'); return; }
    var tests=q.tests||[];
    var passed=0, details=[];
    var i=0;
    function next(){
      if(i>=tests.length){
        var all = passed===tests.length;
        cb(all, (all?'全部通过 '+passed+'/'+tests.length+' 组测试':'通过 '+passed+'/'+tests.length+' 组\n'+details.join('\n')));
        return;
      }
      var t=tests[i], inputs=(t[0]||'').split('\n').filter(function(x){return x!=='';});
      var expected=String(t[1]).replace(/\r/g,'').trim();
      runPython(code, inputs, 4000, function(out, err){
        var got=(out||'').replace(/\r/g,'').trim();
        var ok = !err && got.indexOf('__ERR__')<0 && got===expected;
        if(ok) passed++;
        else details.push('第'+(i+1)+'组：输入['+String(t[0]).replace(/\n/g,',')+'] 期望['+expected+'] 得到['+(err?err:got)+']');
        i++; next();
      });
    }
    next();
  });
}

/* ============ 编程大题渲染（闯关L3 与 试卷共用） ============ */
function renderProgramQuestion(q){
  if(!q) return '<div class="muted">题目不存在</div>';
  window._progQ=q;        // 记住当前题目，判分时用
  window._progFails=0;
  var h='<div class="mt"><div class="qstem">'+esc(q.stem)+'</div>'
    +(q.hint?'<div class="muted mt" style="white-space:pre-wrap">'+esc(q.hint)+'</div>':'')
    +'<div class="label-mini mt">示例测试</div>'
    +'<div class="codebox">'+(q.tests||[]).slice(0,2).map(function(t){return '输入：'+(t[0]||'(无)')+'\n输出：'+t[1];}).join('\n\n')+'</div>'
    +'<textarea id="progCode" class="fill mono codearea mt" rows="6" spellcheck="false" autocomplete="off" autocapitalize="off" placeholder="在这里写 Python 代码"></textarea>'
    +'<div class="row mt" style="gap:8px">'
    +(q.hint?'<button class="btn ghost" style="flex:1" onclick="toggleProgHint()">'+ico('lightbulb','sm')+'看思路</button>':'')
    +'<button class="btn" style="flex:2" onclick="runProgTest()">'+ico('play','sm')+'提交判分</button></div>'
    +(q.hint?'<div class="sent hide mt" id="progHint">思路：'+esc(q.hint)+'</div>':'')
    +'<button class="btn line sm mt hide" id="progAnsBtn" style="width:100%" onclick="revealProgAns()">'+ico('eye','sm')+' 试了两次还不对，看参考代码</button>'
    +'<div id="progAnsBox" class="mt hide"></div>'
    +'<div id="progResult" class="mt"></div></div>';
  return h;
}
function toggleProgHint(){
  var el=document.getElementById('progHint');
  if(el) el.classList.toggle('hide');
}
function revealProgAns(){
  var q=window._progQ, el=document.getElementById('progAnsBox');
  if(!el||!q) return;
  el.innerHTML='<div class="label-mini">参考代码（看懂后自己重写一遍再提交）</div><div class="codebox">'+esc(q.ans||'')+'</div>';
  el.classList.remove('hide');
}
function runProgTest(){
  var ta=document.getElementById('progCode');
  window._progCode=ta?ta.value:'';
  var q=window._progQ;
  var box=document.getElementById('progResult')||document.getElementById('lvResult');
  if(!q){ if(box) box.innerHTML=resultBox(false,'题目未就绪，请退出重进'); return; }
  if(!String(window._progCode).trim()){ if(box) box.innerHTML=resultBox(false,'请先写代码再提交'); return; }
  if(box) box.innerHTML='<div class="muted">正在运行测试点…</div>';
  runProgramTests(q, function(ok, detail){
    if(box) box.innerHTML=resultBox(ok, detail);
    if(!ok){
      window._progFails=(window._progFails||0)+1;
      // 只有闯关才给看参考代码；试卷是考试，不给
      if(window._progFails>=2 && !window._inPaper){
        var b=document.getElementById('progAnsBtn'); if(b) b.classList.remove('hide');
      }
    }
    // 试卷：记录本题结果（允许重交，答对后补分）
    if(window._inPaper) paperAnswerResult(ok);
    // 闯关：只有真正通过才过关；没通过就留在本题继续改
    if(!window._inPaper && window.LS && ok) levelPassed();
  });
}
