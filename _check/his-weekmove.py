# 주간 시간표의 ‹ › 가 그 앞뒤 주로 가는지(v33.463 · CLAUDE.md §8-356)
#   python -X utf8 _check/his-weekmove.py [앱 폴더]      (약 20초 · 가짜 반과 이름만 · 서버로는 아무것도 안 보냄)
import sys, os, threading, functools, http.server, socketserver
from playwright.sync_api import sync_playwright
ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
FIBER = '''() => { const seen=new Set();
  const walk=(n,d)=>{ if(!n||d>500||seen.has(n))return null; seen.add(n);
    const s=n.stateNode; if(s&&s.constructor&&s.constructor.name==="StreamableComponent"&&s.logic)return s.logic;
    return walk(n.child,d+1)||walk(n.sibling,d+1); };
  for(const el of document.querySelectorAll("*")){ const k=Object.keys(el).find(x=>x.startsWith("__reactFiber")); if(!k)continue;
    let f=el[k]; while(f.return)f=f.return; const L=walk(f,0); if(L){window.__L=L;return true;} } return false; }'''
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
SEED = """(st)=>{ const L=window.__L, d=JSON.parse(JSON.stringify(L.state.data)), T=(s,e)=>({start:s,end:e});
 d.staff={}; d.notices={}; d.reports=[]; d.records=[]; d.exams=[]; d.monthlyComments={}; d.checkins={}; d.sessions={}; d.mkup={}; d.closedDays={}; d.leftStudents=[]; d.deletedStudents=[]; d.counsels=[];
 d.classes=[{ id:'K0', name:'시험 가반', owner:'관리자', schedule:{ days:['월','수'], times:{ '월':T('17:00','18:30'),'수':T('17:00','18:30') } }, students:[{ id:'s1', name:'김가온', school:'가나중2' }] }];
 const g=document.getElementById('cloud-gate'); if(g) g.remove(); L.setState(Object.assign({ data:d, currentUser:'관리자', schedTeacher:'', activeClassId:'K0', status:'' }, st)); }"""
READ = """()=>{ const vis=e=>e.offsetWidth>0; const p=[...document.querySelectorAll('button[aria-label="이전 주"]')].find(vis); if(!p) return null; const hd=p.parentElement, lb=hd.children[1].textContent.trim().replace(/ +/g,' ');
 const days=[...hd.parentElement.querySelectorAll('div')].filter(e=>vis(e)&&/^(월|화|수|목|금|토|일)?\\s*\\d+\\/\\d+$/.test(e.textContent.trim())).map(e=>e.textContent.trim().replace(/[^0-9/]/g,'')); return { lb, first:days[0]||'', cls:(hd.parentElement.textContent.match(/시험 가반/g)||[]).length }; }"""
GO = "(n)=>{ [...document.querySelectorAll('button[aria-label=\"'+n+'\"]')].find(e=>e.offsetWidth>0).click(); }"
socketserver.TCPServer.allow_reuse_address = True; srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=ROOT)); srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start(); URL = 'http://127.0.0.1:%d/index.html' % srv.server_address[1]
R = []
def ok(n, c, info=''): R.append(bool(c)); print(('통과 ' if c else '실패 ') + n + ('' if c else ' · ' + str(info)))
SCH = {'view': 'schedule', 'scheduleSeg': 'stu', 'schedTop': 'cal', 'schedTabView': 'week'}; ADM = {'view': 'admin', 'adminSeg': 'checkin', 'schedTabView': 'week'}
CASES = (  # 이름 · 지금 · 창 · 화면 · (맨 처음, ›, ››, 다시 ‹‹‹) 월요일
    ('한 해가 바뀌는 주', '2026-12-31T16:10:00+09:00', (1500, 800), SCH, ('2026년 12월 28일', '2027년 1월 4일', '2027년 1월 11일', '2026년 12월 21일')),
    ('학원일지에서도', '2026-12-31T16:10:00+09:00', (1500, 800), ADM, ('2026년 12월 28일', '2027년 1월 4일', '2027년 1월 11일', '2026년 12월 21일')),
    ('일요일에 열어도', '2027-01-31T10:00:00+09:00', (1500, 800), SCH, ('2027년 1월 25일', '2027년 2월 1일', '2027년 2월 8일', '2027년 1월 18일')),
    ('폰', '2027-03-03T10:00:00+09:00', (390, 844), SCH, ('2027년 3월 1일', '2027년 3월 8일', '2027년 3월 15일', '2027년 2월 22일')))
with sync_playwright() as p:
    b = p.chromium.launch(args=['--disable-audio-output'])
    for nm, now, (W, H), st, want in CASES:
        ctx = b.new_context(viewport={'width': W, 'height': H}, timezone_id='Asia/Seoul', locale='ko-KR'); ctx.route('**/*supabase.co/**', lambda r: r.abort()); pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
        pg.clock.install(time=now); pg.goto(URL, wait_until='load')
        for _ in range(100):
            if pg.evaluate(FIBER) and pg.evaluate("()=>!!(window.__L.state&&window.__L.state.data)"): break
            pg.wait_for_timeout(250)
        pg.evaluate(SEED, st); pg.wait_for_timeout(600); got = [pg.evaluate(READ)]
        for ks in (('다음 주',), ('다음 주',), ('이전 주',) * 3):
            for k in ks:
                if got[0]: pg.evaluate(GO, k); pg.wait_for_timeout(260)
            got.append(pg.evaluate(READ))
        for w, g, step in zip(want, got, ('처음', '› 한 번', '› 두 번', '‹ 세 번')):
            m = w.split('년 ')[1].replace('월 ', '/').replace('일', '')
            ok('%s · %s = %s 주' % (nm, step, w), g and g['lb'].startswith(w + ' –') and g['first'] == m and g['cls'] >= 2, g)
        ok('%s · 오류 없음' % nm, not errs, errs[:2]); ctx.close()
    b.close()
srv.shutdown(); print('모두 %d · 통과 %d · 실패 %d' % (len(R), sum(R), len(R) - sum(R))); sys.exit(0 if all(R) else 1)
