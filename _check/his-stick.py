# 스크롤해도 위에 붙어 있는 두 곳(v33.462 · CLAUDE.md §8-355) : «오늘» 초록 머리띠 · «학원일지» 탭 줄
#   python -X utf8 _check/his-stick.py [앱 폴더] [--shot 폴더] [--dump 파일]      (약 1분 · 가짜 반과 이름만 · 서버로는 아무것도 안 보냄)
import sys, os, json, threading, functools, http.server, socketserver
from playwright.sync_api import sync_playwright
A = sys.argv[1:]; opt = lambda k: (A[A.index(k) + 1] if k in A else '')
SHOT, DUMP = opt('--shot'), opt('--dump'); pos = [x for i, x in enumerate(A) if not x.startswith('--') and (i == 0 or A[i - 1] not in ('--shot', '--dump'))]
ROOT = pos[0] if pos else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
FIBER = '''() => { const seen=new Set();
  const walk=(n,d)=>{ if(!n||d>500||seen.has(n))return null; seen.add(n);
    const s=n.stateNode; if(s&&s.constructor&&s.constructor.name==="StreamableComponent"&&s.logic)return s.logic;
    return walk(n.child,d+1)||walk(n.sibling,d+1); };
  for(const el of document.querySelectorAll("*")){ const k=Object.keys(el).find(x=>x.startsWith("__reactFiber")); if(!k)continue;
    let f=el[k]; while(f.return)f=f.return; const L=walk(f,0); if(L){window.__L=L;return true;} } return false; }'''
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
SEED = """()=>{ const L=window.__L, d=JSON.parse(JSON.stringify(L.state.data)), T=(s,e)=>({start:s,end:e});
 d.staff={}; d.notices={}; d.reports=[]; d.records=[]; d.exams=[]; d.monthlyComments={}; d.checkins={}; d.sessions={}; d.mkup={}; d.closedDays={}; d.leftStudents=[]; d.deletedStudents=[]; d.counsels=[];
 const nm=['김가온','이나래','박다온','최라온','정마루','한바다','오사랑','윤아람'];
 d.classes=['가','나','다','라','마','바'].map((k,i)=>({ id:'K'+i, name:'시험 '+k+'반', owner:'관리자', schedule:{ days:['월','수','목','금'], times:{ '월':T('17:00','18:30'),'수':T('17:00','18:30'),'목':T('1'+(5+i%4)+':00','2'+(i%4)+':30'),'금':T('21:00','22:30') } }, students:nm.map((n,j)=>({ id:'s'+i+j, name:n, registeredAt:'2026.08.09' })) }));
 const g=document.getElementById('cloud-gate'); if(g) g.remove(); L.setState({ data:d, currentUser:'관리자', schedTeacher:'', view:'home', activeClassId:'K0', status:'' }); }"""
TOP = "()=>{ window.scrollTo(0,0); const m=document.querySelector('main.scroll-y'); if(m) m.scrollTop=0; }"
DOWN = "(y)=>{ window.scrollTo(0,y); const m=document.querySelector('main.scroll-y'); if(m) m.scrollTop=y; }"
BOX = """(s)=>{ const e=[...document.querySelectorAll(s)].find(x=>x.offsetWidth>0); if(!e) return null; const r=e.getBoundingClientRect(), hit=(x,y)=>{ const h=document.elementFromPoint(x,y); return !!(h&&e.contains(h)); };
 return { y:Math.round(r.top), b:Math.round(r.bottom), h:Math.round(r.height), sy:Math.round(scrollY), top:(r.top>=0&&hit(r.left+40,r.top+r.height/2)&&hit(r.right-60,r.top+r.height/2)) }; }"""
SEG = '[data-seg2="admin"]'; NAMES = (('overview', '한눈에'), ('student', '학생관리'), ('checkin', '일정·등하원'), ('fee', '학원장부'), ('data', '데이터'))
socketserver.TCPServer.allow_reuse_address = True; srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=ROOT)); srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start(); URL = 'http://127.0.0.1:%d/index.html' % srv.server_address[1]
R = []; dump = {}
def ok(n, c, info=''): R.append(bool(c)); print(('통과 ' if c else '실패 ') + n + ('' if c else ' · ' + str(info)))
with sync_playwright() as p:
    b = p.chromium.launch(args=['--disable-audio-output'])
    def page(W, H):
        ctx = b.new_context(viewport={'width': W, 'height': H}, timezone_id='Asia/Seoul', locale='ko-KR'); ctx.route('**/*supabase.co/**', lambda r: r.abort()); pg = ctx.new_page(); pg.errs = []; pg.on('pageerror', lambda e: pg.errs.append(str(e)[:160]))
        pg.clock.install(time='2026-12-31T16:10:00+09:00'); pg.goto(URL, wait_until='load')
        for _ in range(100):
            if pg.evaluate(FIBER) and pg.evaluate("()=>!!(window.__L.state&&window.__L.state.data)"): break
            pg.wait_for_timeout(250)
        pg.add_style_tag(content='#his-splash,#cloud-diag{display:none!important}html,body{overflow:visible!important}'); pg.evaluate(SEED); pg.wait_for_timeout(700)
        pg.evaluate("()=>{ [...document.querySelectorAll('body>*')].forEach(e=>{ if(/클라우드 진단/.test(e.textContent||'')&&getComputedStyle(e).position==='fixed') e.style.display='none'; }); }"); return pg
    def go(pg, st): pg.evaluate("(s)=>window.__L.setState(s)", st); pg.wait_for_timeout(260); pg.evaluate(TOP); pg.wait_for_timeout(120)
    def rest(pg, key):      # 멈춰 있을 때 배치(옛 판과 견줌)
        if DUMP: dump[key] = pg.evaluate("()=>[...document.querySelectorAll('main.scroll-y *, header *')].filter(e=>e.offsetWidth>0&&e.children.length===0&&(e.textContent||'').trim()).map(e=>{ const r=e.getBoundingClientRect(); return (e.textContent||'').trim().slice(0,24)+'|'+[r.left,r.top,r.width,r.height].map(v=>Math.round(v)).join(','); })")
    def shot(pg, n):
        if SHOT: pg.screenshot(path=os.path.join(SHOT, n + '.png'))
    # ── PC
    pg = page(1500, 800); go(pg, {'view': 'home'}); rest(pg, 'pc-home'); a = pg.evaluate(BOX, '.z3hd'); pg.evaluate(DOWN, 340); pg.wait_for_timeout(200); q = pg.evaluate(BOX, '.z3hd'); shot(pg, 'pc-home')
    ok('오늘 · 맨 위에서는 전과 같은 자리(65 · 104)', a and (a['y'], a['h']) == (65, 104), a); ok('오늘 · 내려도 초록 머리띠가 위 머리 바로 아래(53)에 붙음', q and q['sy'] > 200 and q['y'] == 53 and q['h'] == 104, q); ok('오늘 · 붙은 머리띠를 다른 것이 덮지 않음', q and q['top'], q)
    hc = pg.evaluate("()=>{ const e=[...document.querySelectorAll('.z3hd a.hc-pill')].find(x=>x.offsetWidth>0); if(!e) return 'none'; const r=e.getBoundingClientRect(), h=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2); return !!(h&&e.contains(h)); }"); ok('오늘 · 붙은 채로 «히즈클래스» 단추가 눌림', hc in (True, 'none'), hc)
    rl = pg.evaluate("()=>{ const e=document.querySelector('.home-rail'), r=e.getBoundingClientRect(), z=document.querySelector('.z3hd').getBoundingClientRect(); return { t:Math.round(r.top), b:Math.round(r.bottom), h:Math.round(r.height), z:Math.round(z.bottom), vh:innerHeight }; }"); fit = rl['h'] + 171 + 14 <= rl['vh']; ok('오늘 · 오른쪽 «오늘 할 일» 칸이 머리띠 아래에서 멈춤(긴 칸은 바닥이 화면 바닥에 맞음)', (rl['t'] >= rl['z']) if fit else (rl['b'] <= rl['vh'] + 60), rl)
    fc = pg.evaluate("()=>{ window.scrollTo(0,99999); const z=document.querySelector('.z3hd'), e=[...document.querySelectorAll('.home-col button,.home-col textarea')].filter(x=>x.offsetWidth>0)[0]; if(!e) return null; e.focus(); return { y:Math.round(e.getBoundingClientRect().top), z:Math.round(z.getBoundingClientRect().bottom) }; }"); ok('오늘 · 자판(Tab)으로 옮겨 간 칸이 머리띠 뒤에 숨지 않음', fc and fc['y'] >= fc['z'], fc)
    for k, n in NAMES:
        go(pg, {'view': 'admin', 'adminSeg': k}); rest(pg, 'pc-' + k); a = pg.evaluate(BOX, SEG); pg.evaluate(DOWN, 420); pg.wait_for_timeout(150); q = pg.evaluate(BOX, SEG)
        ok('학원일지 · %s · 맨 위에서는 전과 같은 자리(65 · 37)' % n, a and (a['y'], a['h']) == (65, 37), a); ok('학원일지 · %s · 내려도 탭 줄이 53 에 붙고 덮이지 않음' % n, q and q['sy'] > 200 and q['y'] == 53 and q['top'], q)
        if k in ('student', 'overview'): shot(pg, 'pc-' + k)
    go(pg, {'view': 'admin', 'adminSeg': 'student'}); pg.evaluate(DOWN, 600); pg.wait_for_timeout(120); s0 = pg.evaluate("()=>scrollY"); pg.evaluate("(s)=>[...document.querySelectorAll(s+' button')].filter(x=>x.offsetWidth>0)[4].click()", SEG); pg.wait_for_timeout(500); q = pg.evaluate("()=>[window.__L.state.adminSeg, scrollY]"); ok('학원일지 · 내려간 채 다른 탭을 누르면 새 화면이 맨 위부터 열림', s0 > 300 and q == ['data', 0], (s0, q))
    go(pg, {'view': 'admin', 'adminSeg': 'fee'}); pg.evaluate(DOWN, 300); pg.wait_for_timeout(120); s0 = pg.evaluate("()=>scrollY"); pg.evaluate("()=>window.__L.setState({feeFilter:'미납'})"); pg.wait_for_timeout(300); s1 = pg.evaluate("()=>[scrollY, document.documentElement.scrollHeight-innerHeight]"); ok('학원장부 · 같은 탭 안에서 거르기를 바꿔도 맨 위로 튀지 않음', s1[0] >= min(s0, s1[1]) - 2, (s0, s1))
    go(pg, {'view': 'admin', 'adminSeg': 'checkin'}); q = pg.evaluate("()=>['ops-ns','ops-checkin','ops-cal'].map(i=>{ const e=document.getElementById(i); if(!e) return null; window.scrollTo(0,0); e.scrollIntoView({block:'start'}); return Math.round(e.getBoundingClientRect().top); })"); ok('일정·등하원 · «그 자리로 가기»로 간 칸이 탭 줄(98) 뒤에 숨지 않음', any(v is not None for v in q) and all(v is None or v >= 98 for v in q), q)
    go(pg, {'view': 'bulk'}); pg.evaluate(DOWN, 420); pg.wait_for_timeout(150); q = pg.evaluate("()=>[...document.querySelectorAll('[style*=sticky]:not(header)')].filter(e=>e.offsetWidth>0).slice(0,2).map(e=>Math.round(e.getBoundingClientRect().top))"); ok('학생일지 · 붙는 줄은 전과 같음(53 · 101)', q == [53, 101], q)
    go(pg, {'view': 'manage', 'schedSeg': 'adminEntry', 'adminSeg': 'student', 'activeClassId': 'K0'}); a = pg.evaluate(BOX, SEG); pg.evaluate(DOWN, 420); pg.wait_for_timeout(150); q = pg.evaluate(BOX, SEG); ok('반 관리 · 같은 탭 줄도 53 에 붙음', a is None or (q and (q['sy'] < 60 or (q['y'] == 53 and q['top']))), (a, q)); ok('PC · 오류 없음', not pg.errs, pg.errs[:2]); pg.context.close()
    # ── 낮은 창 · 태블릿 · 폰
    pg = page(1366, 540); go(pg, {'view': 'home'}); pg.evaluate(DOWN, 400); pg.wait_for_timeout(150); q = pg.evaluate(BOX, '.z3hd'); ok('아주 낮은 창(540) · 머리띠는 붙지 않아 일할 자리가 남음', q and q['b'] < 53, q); pg.context.close()
    pg = page(1024, 768); go(pg, {'view': 'home'}); rest(pg, 'tab-home'); pg.evaluate(DOWN, 500); pg.wait_for_timeout(150); q = pg.evaluate(BOX, '.z3hd'); ok('태블릿 세로 짜임 · 키 큰 머리띠는 붙지 않음', q and q['b'] < 53, q)
    go(pg, {'view': 'admin', 'adminSeg': 'student'}); rest(pg, 'tab-student'); pg.evaluate(DOWN, 420); pg.wait_for_timeout(150); q = pg.evaluate(BOX, SEG); ok('태블릿 · 학원일지 탭 줄이 53 에 붙음', q and q['y'] == 53 and q['top'], q); w = pg.evaluate("()=>{ const e=[...document.querySelectorAll('.hisadm-head')].find(x=>x.offsetWidth>0), r=e.getBoundingClientRect(), m=[...getComputedStyle(e).boxShadow.matchAll(/(-?\\d+)px 0px 0px 0px/g)].map(x=>+x[1]); return [r.left+Math.min(0,...m), innerWidth-r.right-Math.max(0,...m), document.documentElement.scrollWidth-innerWidth]; }"); ok('태블릿 · 탭 줄 양옆으로 아래 글자가 비치지 않음 · 옆으로 밀리지도 않음', w[0] <= 0 and w[1] <= 0 and w[2] <= 0, w); shot(pg, 'tab-student'); pg.context.close()
    pg = page(390, 844)
    for k in ('overview', 'student', 'checkin'):
        go(pg, {'view': 'admin', 'adminSeg': k}); rest(pg, 'ph-' + k); a = pg.evaluate(BOX, SEG); pg.evaluate(DOWN, 420); pg.wait_for_timeout(150); q = pg.evaluate(BOX, SEG); ok('폰 · %s · 전과 같음(함께 올라감)' % k, a and q and a['y'] == 63 and q['b'] < 0, (a, q))
    ok('폰 · 오류 없음', not pg.errs, pg.errs[:2]); b.close()
srv.shutdown()
if DUMP: json.dump(dump, open(DUMP, 'w', encoding='utf-8'), ensure_ascii=False)
print('모두 %d · 통과 %d · 실패 %d' % (len(R), sum(R), len(R) - sum(R))); sys.exit(0 if all(R) else 1)
