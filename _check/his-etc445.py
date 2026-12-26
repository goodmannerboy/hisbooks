# -*- coding: utf-8 -*-
"""
키오스크 가로 · 멈춤 안내 · 뺀 선생님 · 견본 이름 · PDF · 초기화 단추 (his-etc445)
---------------------------------------------------------------------------------------------------------
  S 글   — 아래 여섯 가지의 자리가 그대로 있음(브라우저 없이)
  K 키오스크 — 손가락으로만 쓰는 태블릿은 가로로 새로 고쳐도 키오스크 · 마우스 PC 는 관리 화면(예전 그대로)
             나가기 암호가 비면 켜기 전에 네 자리를 받음 · 네 자리가 아닌 암호로도 안 갇힘 · 1분 잠금이 새로 고침에 안 풀림
  M 멈춤 — PC 는 안내와 «다시 열기» 단추만 · 키오스크는 저절로 다시 열림(10분에 3번까지) · 작은 오류 띠는 우리말
             빈 줄이 든 자료를 받아도 화면이 뜸
  G 뺀 아이디 — «뺐다»는 표시(del)가 있을 때만 막음 · 목록에 없는 것만으로는 안 막음 · 키오스크로 켜 둔 기기는 그대로
  N 견본 — 옛 견본 반은 걸러지고, 같은 이름이라도 등록일이나 기록이 있는 학생은 그대로

    py _check/his-etc445.py --static              # 브라우저 없이 글만
    py _check/his-etc445.py                       # 글 + 화면(1분쯤)
    py _check/his-etc445.py --file <index.html>   # 다른 판

실제 클라우드에는 아무것도 보내지 않는다(Supabase 요청은 가로채 막음). 이름은 모두 지어낸 것.
"""
import argparse, functools, http.server, io, json, os, re, socketserver, sys, threading

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace', line_buffering=True)
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
ap = argparse.ArgumentParser(); ap.add_argument('--static', action='store_true'); ap.add_argument('--file', default=os.path.join(ROOT, 'index.html')); A = ap.parse_args()
NEW = open(A.file, 'rb').read(); R = []


def ck(name, cond, info=''):
    R.append(bool(cond)); print('  %s %s%s' % ('OK  ' if cond else '실패', name, '' if cond or info == '' else ' — ' + str(info)[:400]))


def tpl(b):
    s = b.decode('utf-8'); i = s.index('>', s.rindex('<script type="__bundler/template"')) + 1
    return json.JSONDecoder().raw_decode(s[i:].lstrip())[0]


T = tpl(NEW); OUT = '\n'.join(l for i, l in enumerate(NEW.decode('utf-8').split('\n')) if i != 216)


def static():
    ck('S 217번째 줄이 묶음 줄(여는 스크립트를 더해도 줄 수는 그대로)', '__bundler/template' in NEW.decode('utf-8').split('\n')[216])
    ck('S K 키오스크로 돌아갈지는 한 곳(__hisKioCan)에서 봄 · 앱 안 세 자리', 'W.__hisKioCan=function' in OUT and T.count('window.__hisKioCan ? window.__hisKioCan() :') == 3 and '(hover:none) and (pointer:coarse)' in OUT)
    ck('S K 단추는 _kioskGo(암호 먼저)', T.count('startKiosk: (() => this._kioskGo())') == 1 and "const pin=(this._kPin() || '0000');" in T)
    ck('S M 지켜보는 시계 · 10분에 3번 · 우리말 안내', all(x in OUT for x in ('his-stop445', 'a.length>=3', '600000', '화면이 멈췄어요', '작은 오류가 났어요')))
    ck('S M 빈 줄 거르개가 두 곳에서 견본 거르개보다 먼저', T.count('_hisNoNil(d); var _nh=') == 1 and T.count('__hisNoNil(d); const _nh') == 1)
    i = T.find("_t.del && !_outKio()"); ck('S G 뺀 표시만 막음 · 이 기기에서만 로그아웃', 0 < i < T.find('_t && !_t.del && _t.name') and "sb.auth.signOut({ scope: 'local' })" in T)
    ck('S G 끊긴 채 내보내면 이어질 때 새로 엶 · 켤 때 못 올린 글이 있으면 다시 올린 뒤 내보냄', "else window.addEventListener('online', function(){ location.reload(); });" in T and T.count("if (_syn9 === false){ setSub(''); showMsg(OUT_MSG); bootRetry('out'); return; }") == 1)
    ck('S G 목록에서 뺄 때 앱 안의 묻는 창 · 로그인 계정 지우는 자리', '선생님을 목록에서 빼실까요?' not in T and 'Authentication › Users' in T)
    a = re.findall(r'var SEED=(\{[^}]*\});', T); b = re.findall(r'const SEED = (\{[^}]*\});', T); ck('S N 견본 표에 이름이 없음(숫자만) · 두 곳이 같음', len(a) == 1 and a == b and not re.search('[가-힣]', a[0]), len(a))
    h = open(os.path.join(ROOT, 'home.html'), encoding='utf-8').read() if os.path.exists(os.path.join(ROOT, 'home.html')) else ''
    ck('S N 관리 앱만 검색에서 빠짐 · 홈페이지는 그대로', OUT.count('<meta name="robots" content="noindex">') == 1 and 'noindex' not in h)
    g = [T[m.start():m.start() + 90].split('.promise')[0] for m in re.finditer(r'getDocument\(', T)]; ck('S P PDF 를 여는 곳마다 isEvalSupported:false', len(g) >= 8 and all('isEvalSupported:false' in x for x in g), g)
    ck('S R «모든 데이터 초기화» 없음 · «1~5월 기록 지우기»는 있음', '모든 데이터 초기화' not in T and 'resetData' not in T and '_feeWipeEarly' in T)


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

    def do_GET(self):
        if self.path.split('?')[0] != '/index.html': return super().do_GET()
        self.send_response(200); self.send_header('Content-Type', 'text/html; charset=utf-8'); self.send_header('Content-Length', str(len(NEW))); self.end_headers(); self.wfile.write(NEW)


FIBER = '''() => { const seen=new Set(); const walk=(n,d)=>{ if(!n||d>500||seen.has(n))return null; seen.add(n);
    const s=n.stateNode; if(s&&s.constructor&&s.constructor.name==="StreamableComponent"&&s.logic&&s.logic.state&&s.logic.state.data)return s.logic; return walk(n.child,d+1)||walk(n.sibling,d+1); };
  for(const el of document.querySelectorAll("*")){ const k=Object.keys(el).find(x=>x.startsWith("__reactFiber")); if(!k)continue; let f=el[k]; while(f.return)f=f.return; const L=walk(f,0); if(L){window.__L=L;return true;} } return false; }'''
SEED = r"""(pin)=>{ const L=window.__L, d=JSON.parse(JSON.stringify(L.state.data)); const S=(id,name)=>({id,name,registeredAt:'2025.01.02',school:'가온고',intake:{}});
  Object.assign(d,{staff:{},leftStudents:[],deletedStudents:[],examSets:[],records:[],exams:[],counsels:[],checkins:{},adminPin:'',adminPinT:Date.now(),kioskPin:pin,kioskPinT:Date.now(),
    classes:[{id:'c1',name:'가상 A반',owner:'Joey',schedule:{days:['월'],times:{}},students:[S('s1','가온이'),S('s2','서새봄')]}]});
  L.setState({data:d,currentUser:'관리자',view:'home',ask:null}); L.persist(d); }"""
KEY = "async(t)=>{ const L=window.__L; L.kioskAskExit(); await new Promise(r=>setTimeout(r,150)); for(const c of t){ L._tsG=null; L.kioskKey(c); await new Promise(r=>setTimeout(r,60)); } await new Promise(r=>setTimeout(r,250)); return [!!L.state.kiosk,L.state.checkinMsg]; }"
STOP = "()=>{ window.__mk=1; const L=window.__L; L.renderVals=function(){ throw new Error('시험'); }; L.setState({zz:Math.random()}); }"


def ready(p):
    for _ in range(80):
        try:
            if p.evaluate(FIBER):
                p.wait_for_timeout(800); p.evaluate(FIBER); p.evaluate("()=>{ const g=document.getElementById('cloud-gate'); if(g) g.style.display='none'; }"); return
        except Exception as e:
            if 'destroyed' not in str(e): raise
        p.wait_for_timeout(250)
    raise SystemExit('앱이 안 뜸')


def boot(b, port, w, h, touch, pin='2468'):
    c = b.new_context(viewport={'width': w, 'height': h}, has_touch=touch, locale='ko-KR', timezone_id='Asia/Seoul', service_workers='block')
    c.route(re.compile(r'https://[^/]*supabase\.co/.*'), lambda r: r.abort()); p = c.new_page(); p.set_default_timeout(8000); p.goto('http://127.0.0.1:%d/index.html' % port, timeout=60000); ready(p); p.evaluate(SEED, pin); p.wait_for_timeout(500); return p


def again(p, ms):
    for _ in range(ms // 250):
        try:
            if not p.evaluate("()=>window.__mk||0"): ready(p); return True
        except Exception as e:
            if 'destroyed' not in str(e): raise
        p.wait_for_timeout(250)
    return False


KS = "()=>!!window.__L.state.kiosk"


def tablet(b, port):
    p = boot(b, port, 1280, 800, True); p.evaluate("()=>window.__L.startKiosk()"); p.wait_for_timeout(300); p.reload(); ready(p); ck('K 태블릿 가로 새로 고침 → 키오스크', p.evaluate(KS))
    for _ in range(4): p.evaluate(KEY, '1357')
    p.reload(); ready(p); a = p.evaluate(KEY, '1357'); p.reload(); ready(p); x = p.evaluate(KEY, '2468'); ck('K 다섯 번 틀린 잠금이 새로 고침에 안 풀림', '5회 틀렸' in a[1] and x[0] and '잠시 후' in x[1], [a, x])
    p.evaluate("()=>{ localStorage.removeItem('his-kpin-lock'); window.__L._kExitLock=0; }"); p.wait_for_timeout(100)
    for i in range(3): p.evaluate(STOP); ck('M 키오스크는 저절로 다시 열림 %d' % (i + 1), again(p, 14000) and p.evaluate(KS))
    p.evaluate(STOP); ck('M 네 번째는 안내만', not again(p, 8000) and p.locator('#__hisStop').count() == 1); p.context.close()


def pc(b, port):
    p = boot(b, port, 1440, 900, False); p.evaluate("()=>window.__L.startKiosk()"); p.wait_for_timeout(300); p.reload(); ready(p); ck('K 마우스 PC 는 새로 고치면 관리 화면(예전 그대로)', not p.evaluate(KS))
    for a, k in (('12', '0000'), ('', '0000'), ('4321', '4321')): p.evaluate(SEED, a); p.evaluate("()=>window.__L.startKiosk()"); p.wait_for_timeout(200); x = p.evaluate(KEY, k); ck('K 암호 «%s»일 때 %s 로 나가짐' % (a, k), not x[0], x)
    p.evaluate(SEED, ''); p.wait_for_timeout(200); p.evaluate("()=>{ window.__L.renderVals().startKiosk(); }"); p.wait_for_timeout(300); f = p.locator('[data-ask-in]')
    f.fill('12'); p.locator('[data-ask-go]').click(); p.wait_for_timeout(300); n = p.evaluate(KS); f.fill('8642'); p.locator('[data-ask-go]').click(); p.wait_for_timeout(500)
    ck('K 빈 암호면 켜기 전에 네 자리를 받음', not n and p.evaluate(KS) and p.evaluate("()=>window.__L.state.data.kioskPin") == '8642'); p.evaluate("()=>{ window.__hisKBack=1; }"); p.evaluate(KEY, '8642'); ck('K 암호로 나오면 «멈춰서 다시 열림» 표식도 지움', not p.evaluate(KS) and p.evaluate("()=>window.__hisKBack") == 0)
    # 빈 줄
    r = p.evaluate("()=>{ const L=window.__L; const d=JSON.parse(JSON.stringify(L.state.data)); d.classes[0].students.push(null); d.classes.push(null); d.records.push(null); d.exams.push(null); try{ L._absorbFresh(d); return 'ok'; }catch(e){ return String(e); } }"); p.wait_for_timeout(300)
    for v in ('home', 'manage', 'schedule', 'exams'): p.evaluate("(v)=>window.__L.setState({view:v,currentUser:'관리자'})", v); p.wait_for_timeout(300)
    ck('M 빈 줄이 든 자료를 받아도 화면이 뜸', r == 'ok' and p.locator('.sc-has-error').count() == 0 and p.evaluate("()=>window.__L.state.data.classes.length") == 1, r)
    # 견본
    o = p.evaluate(r"""()=>{ const L=window.__L, h=(s)=>{ let x=7; for(const c of s) x=(x*131+c.charCodeAt(0))%4093; return x; };
      const T=JSON.parse(String(L._stripSeed).match(/const SEED = (\{[^}]*\})/)[1].replace(/(\d+):/g,'"$1":')), P='가나다라마바사아자차카타파하고노도로모보소오조초코토포호구누두루무부수우주추쿠투푸후그느드르므브스으즈츠크트프흐기니디리미비시이지치키티피히람온빛솔봄별들꽃물결숲샘달돌산강길눈밤낮풀콩밭논섬';
      const nm=Object.keys(T).map(k=>{ for(const a of P) for(const c of P) if(h('견본'+a+c)===+k) return ['견본'+a+c,T[k]]; return null; }); if(nm.some(x=>!x)) return nm;
      const C=(ex)=>({classes:[{id:'K1',name:'포항동지여고 2학년',students:nm.map((x,i)=>Object.assign({id:'k'+i,name:x[0],school:'포항동지여고',startMileage:x[1]},ex))}],records:[],exams:[],counsels:[]}); const M=window.__hisMergeAppData;
      const n=(d)=>(d.classes||[]).length, w=C({}); w.records=[{classId:'K1',studentId:'k0',date:'2026.09.01'}]; const z=C({}); z.classes[0].students[0].name='가온이'; const y=C({}); y.classes[0].name='가상 B반';
      return [n(L._stripSeed(C({}))), n(M(C({}),C({}))), n(L._stripSeed(C({registeredAt:'2026.09.01'}))), n(L._stripSeed(w)), n(L._stripSeed(z)), n(L._stripSeed(y)), n(M(w,w))]; }""")
    ck('N 견본 반만 걸러짐(앱 · 합치기) · 등록일 · 기록 · 다른 이름 · 다른 반은 그대로', o == [0, 0, 1, 1, 1, 1, 1], o)
    # 뺀 아이디 — 문의 판단 함수만 꺼내어
    i = T.index('  function identityForUser(user, appData){'); f = T[i:T.index('\n  }\n', i) + 4]; a = T.index('  var ACCOUNTS'); acc = T[a:T.index('};', a) + 2]; dom = re.search(r"var LOGIN_DOMAIN\s*=\s*[^;]+;", T).group(0)
    g = p.evaluate("(x)=>{ const f=new Function('k','localStorage',x.dom+x.acc+'function _outKio(){return k;}'+x.f+';return identityForUser;'); const d={teacherAccounts:{gone1:{del:1,t:5},back1:{name:'다시온',t:6}}}; const q=(u,k)=>f(k,window.localStorage)({email:u+'@his.kr',user_metadata:{}},d).user; return [q('gone1',false),q('gone1',true)!=='__no_access__',q('back1',false),q('nolist1',false)!=='__no_access__']; }", {'f': f, 'acc': acc, 'dom': dom})
    ck('G 뺀 표시만 막음 · 키오스크 · 다시 넣은 아이디 · 목록에 없는 아이디는 그대로', g == ['__no_access__', True, '다시온', True], g)
    g = p.evaluate("""async()=>{ const L=window.__L, d=JSON.parse(JSON.stringify(L.state.data)), old={gone1:{del:1,t:Date.now()+300000}}; d.teacherAccounts=JSON.parse(JSON.stringify(old)); L.setState({data:d}); await new Promise(r=>setTimeout(r,200));
      const a=['gone1','다시온'], pr=window.prompt; window.prompt=()=>a.shift(); try{ L.renderVals().onAddTeacher(); }finally{ window.prompt=pr; } await new Promise(r=>setTimeout(r,300)); const n=L.state.data, o=Object.assign({},JSON.parse(JSON.stringify(n)),{teacherAccounts:old}), M=window.__hisMergeAppData; return [M(n,o),M(o,n)].map(x=>{ const y=x.teacherAccounts.gone1; return [y.name,!!y.del]; }); }""")
    ck('G 시계가 5분 빠른 PC 에서 뺀 아이디도 다시 넣으면 넣은 것이 이김', g == [['다시온', False], ['다시온', False]], g)
    p.add_script_tag(content='setTimeout(function(){ null.foo; },0)'); p.wait_for_timeout(300); e = p.locator('#__bundler_err'); ck('M 작은 오류 띠는 우리말 · 닫힘', '작은 오류' in e.inner_text() and '[bundle]' not in e.inner_text()); e.get_by_text('닫기').click(); ck('M 띠를 닫으면 사라짐', e.count() == 0)
    p.evaluate(STOP); ck('M PC 는 안내와 단추만', not again(p, 7000) and '화면이 멈췄어요' in p.locator('#__hisStop').inner_text()); p.locator('[data-st-go]').click(); ck('M «다시 열기» → 돌아옴', again(p, 9000) and p.locator('#__hisStop').count() == 0); p.context.close()


static()
if not A.static:
    from playwright.sync_api import sync_playwright
    os.chdir(ROOT); socketserver.ThreadingTCPServer.daemon_threads = True; sv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=ROOT)); threading.Thread(target=sv.serve_forever, daemon=True).start()
    with sync_playwright() as pw:
        b = pw.chromium.launch(args=['--disable-audio-output'])
        for fn in (tablet, pc):
            try: fn(b, sv.server_address[1])
            except Exception as e: ck('%s 시험이 끝까지 감' % fn.__name__, False, e)
        b.close()
    sv.shutdown()
print('\n %d / %d' % (sum(R), len(R)))
sys.exit(0 if all(R) else 1)
