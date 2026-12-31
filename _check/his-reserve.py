# 주간 시간표의 시작 예약 학생(금색 점선 이름표 · «6명 +1») (v33.464 · CLAUDE.md §8-357)
#   python -X utf8 _check/his-reserve.py [앱 폴더] [--shot 폴더]      (약 30초 · 가짜 반과 이름만 · 서버로는 아무것도 안 보냄)
import sys, os, threading, functools, http.server, socketserver
from playwright.sync_api import sync_playwright
A = sys.argv[1:]; SHOT = A[A.index('--shot') + 1] if '--shot' in A else ''
ROOT = A[0] if A and not A[0].startswith('--') else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
FIBER = '''() => { const seen=new Set();
  const walk=(n,d)=>{ if(!n||d>500||seen.has(n))return null; seen.add(n);
    const s=n.stateNode; if(s&&s.constructor&&s.constructor.name==="StreamableComponent"&&s.logic)return s.logic;
    return walk(n.child,d+1)||walk(n.sibling,d+1); };
  for(const el of document.querySelectorAll("*")){ const k=Object.keys(el).find(x=>x.startsWith("__reactFiber")); if(!k)continue;
    let f=el[k]; while(f.return)f=f.return; const L=walk(f,0); if(L){window.__L=L;return true;} } return false; }'''
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
# 가반 = 혼자인 칸(월 17:00) · 나·다·라반 = 겹친 칸(화 18:00) · 마반 = 예약 학생만 · 바반 = 이름이 긴 반 · 사반 = 옮긴 수업(1/6)
SEED = """(st)=>{ const L=window.__L, d=JSON.parse(JSON.stringify(L.state.data)), T=(s,e)=>({start:s,end:e});
 d.staff={}; d.notices={}; d.reports=[]; d.records=[]; d.exams=[]; d.monthlyComments={}; d.checkins={}; d.sessions={}; d.mkup={}; d.closedDays={}; d.leftStudents=[]; d.deletedStudents=[]; d.counsels=[];
 const N=['김하나','이두리','박세찬','최네온','정다섯','한여름','오가을','윤겨울'], S=(p,n)=>N.slice(0,n).map((x,i)=>({ id:p+i, name:x, school:'가나중2', registeredAt:'2026.03.02', enrollConfirmed:true }));
 const R=(id,name,dt,x)=>Object.assign({ id, name, school:'가나중2', registeredAt:dt, startPlan:dt, enrollConfirmed:true }, x||{});
 const C=(id,name,day,s,e,students)=>({ id, name, owner:'관리자', schedule:{ days:[day], times:{ [day]:T(s,e) } }, students });
 d.classes=[ C('A','M2A','월','17:00','18:30',S('a',6).concat([R('ar1','송자민','2027.01.04'), R('ar2','문접수','2027.01.04',{ pending:true, enrollConfirmed:false }), R('ar3','나퇴원','2027.01.04',{ withdrawn:true })])),
  C('B','M3B','화','18:00','19:30',S('b',5)), C('C','M1C','화','18:00','19:30',S('c',6).concat([R('cr1','강새봄','2027-01-05')])), C('D','H1D','화','18:00','19:30',S('d',8).concat([R('dr2','임두리봄','2027.01.12'), R('dr1','서한결','2027.01.05')])),
  C('E','M2E','수','17:00','18:30',[R('er1','백로운','2027.01.06')]), C('F','가나다라마바사 심화반','목','17:00','18:30',S('f',4)), C('G','M2G','금','17:00','18:30',S('g',3).concat([R('gr1','조하늘','2027.01.08')])) ];
 d.sessions={ 'G|2026.12.30':{ start:'19:00', end:'20:30', from:'2027.01.01', t:1 } };
 const g=document.getElementById('cloud-gate'); if(g) g.remove(); L.setState(Object.assign({ data:d, currentUser:'관리자', schedTeacher:'', activeClassId:'A', status:'' }, st)); }"""
READ = """()=>{ const vis=e=>e.offsetWidth>0; const btn=[...document.querySelectorAll('button[aria-label="이전 주"]')].find(vis); if(!btn) return null; const g=btn.parentElement.parentElement;
 const tx=e=>e.textContent.replace(/\\s+/g,' ').trim(), boxes=[...g.querySelectorAll('[data-wk-line]')].filter(vis).map(b=>{ const hd=b.querySelector('[data-wk-hd]')||b.firstElementChild, inn=[...hd.children].filter(x=>vis(x)&&!x.classList.contains('wk-cv')&&x.getBoundingClientRect().top<hd.getBoundingClientRect().bottom-2);
  const nm=inn.find(x=>x.scrollWidth>x.clientWidth+1&&x.clientWidth>0); const ns=b.querySelector('[data-wk-names]'), on=ns&&vis(ns);
  return { line:b.getAttribute('data-wk-line'), hd:inn.map(tx).join(' ').trim(), cut:!!nm, names:on?[...ns.querySelectorAll('button:not([data-wk-resv])')].map(tx):[], resv:on?[...ns.querySelectorAll('[data-wk-resv]')].map(e=>{ const r=e.getBoundingClientRect(), c=getComputedStyle(e), k=[...e.children]; return { t:k.map(tx).join('|'), st:c.borderTopStyle, over:k.some(x=>x.scrollWidth>x.clientWidth+1)||k.some(x=>x.getBoundingClientRect().right>r.right+.5), last:!e.nextElementSibling||e.nextElementSibling.hasAttribute('data-wk-resv') }; }):[] }; });
 return boxes; }"""
POP = """()=>{ const p=[...document.querySelectorAll('[data-wk-cellpop]')].find(e=>e.offsetWidth>0); if(!p) return null; const r=p.getBoundingClientRect(), T=e=>[...e.querySelectorAll('span')].filter(x=>x.offsetWidth>0&&!x.children.length&&x.textContent.trim()).map(x=>x.textContent.trim()).join('|');
 return { sub:p.children[0].children[0].children[1].textContent.trim(), h:[...p.querySelectorAll('[data-wk-pi=head]')].map(T), r:[...p.querySelectorAll('[data-wk-pi=resv]')].map(e=>[T(e),getComputedStyle(e).borderTopStyle]), n:p.querySelectorAll('[data-wk-pi=name]').length, inside:r.left>=0&&r.right<=innerWidth&&r.bottom<=innerHeight }; }"""
socketserver.TCPServer.allow_reuse_address = True; srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=ROOT)); srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start(); URL = 'http://127.0.0.1:%d/index.html' % srv.server_address[1]
R = []
def ok(n, c, info=''): R.append(bool(c)); print(('통과 ' if c else '실패 ') + n + ('' if c else ' · ' + str(info)[:300]))
SCH = {'view': 'schedule', 'scheduleSeg': 'stu', 'schedTop': 'cal', 'schedTabView': 'week'}; ADM = {'view': 'admin', 'adminSeg': 'checkin', 'schedTabView': 'week'}
with sync_playwright() as p:
    b = p.chromium.launch(args=['--disable-audio-output'])
    def page(now, W, H, st):
        ctx = b.new_context(viewport={'width': W, 'height': H}, timezone_id='Asia/Seoul', locale='ko-KR'); ctx.route('**/*supabase.co/**', lambda r: r.abort()); pg = ctx.new_page(); pg.errs = []; pg.on('pageerror', lambda e: pg.errs.append(str(e)[:160]))
        pg.clock.install(time=now); pg.goto(URL, wait_until='load')
        for _ in range(100):
            if pg.evaluate(FIBER) and pg.evaluate("()=>!!(window.__L.state&&window.__L.state.data)"): break
            pg.wait_for_timeout(250)
        pg.add_style_tag(content='#his-splash,#cloud-diag{display:none!important}html,body{overflow:visible!important}'); pg.evaluate(SEED, st); pg.wait_for_timeout(700); return pg
    def shot(pg, n):
        if SHOT and n == 'r-pop': pg.screenshot(path=os.path.join(SHOT, n + '.png'))
        elif SHOT: h = pg.evaluate_handle("()=>[...document.querySelectorAll('button[aria-label=\"이전 주\"]')].find(e=>e.offsetWidth>0).parentElement.parentElement"); h.as_element().screenshot(path=os.path.join(SHOT, n + '.png'))
    def box(bs, k): return next((x for x in (bs or []) if x['hd'].startswith(k)), {'hd': '', 'names': [], 'resv': [], 'line': '', 'cut': None})
    for nm, W, H, st in (('선생일지 PC', 1500, 900, SCH), ('학원일지 PC', 1500, 900, ADM), ('넓은 PC', 1920, 1000, SCH), ('폰', 390, 844, SCH)):
        pg = page('2026-12-31T16:10:00+09:00', W, H, st); bs = pg.evaluate(READ); shot(pg, 'r-%s' % nm.replace(' ', ''))
        a = box(bs, 'M2A'); ok(nm + ' · 혼자인 칸 = 6명 +1', a['hd'] == 'M2A 6명+1' and not a['cut'], a)
        ok(nm + ' · 예약 학생은 이름 맨 아래 점선 «1.4 시작»', [x['t'] for x in a['resv']] == ['송자민|1.4 시작'] and a['resv'][0]['st'] == 'dashed' and a['resv'][0]['last'] and not a['resv'][0]['over'], a['resv'])
        ok(nm + ' · 확정 전 접수 · 퇴원 학생은 안 나옴', len(a['names']) == 6 and '문접수' not in str(a) and '나퇴원' not in str(a), a)
        q = [box(bs, k) for k in ('M3B', 'M1C', 'H1D')]; ok(nm + ' · 겹친 칸 = 5명 · 6명 +1 · 8명 +2', [x['hd'] for x in q] == ['M3B 5명', 'M1C 6명+1', 'H1D 8명+2'] and all(x['line'] == '1' and not x['cut'] for x in q), q)
        e = box(bs, 'M2E'); ok(nm + ' · 예약 학생만 있는 새 반도 보임', e['hd'] == 'M2E 0명+1' and e['resv'] and e['resv'][0]['t'] == '백로운|1.6 시작', e)
        f = box(bs, '가나다라'); ok(nm + ' · 이름이 긴 반은 인원이 이름을 밀어내지 않음', f['hd'].startswith('가나다라마바사 심화반') and len(f['names']) == 4, f)
        ok(nm + ' · 오류 없음', not pg.errs, pg.errs[:2])
        if nm != '선생일지 PC': pg.context.close(); continue
        g = [x for x in bs if x['hd'].startswith('M2G')]; ok('옮긴 수업에도 예약 학생', any(x['resv'] and x['resv'][0]['t'] == '조하늘|1.8 시작' for x in g), g)
        pg.evaluate("()=>[...document.querySelectorAll('[data-wk-line=\"1\"]')].find(e=>e.offsetWidth>0&&/H1D/.test(e.textContent)).click()"); pg.wait_for_timeout(300); c = pg.evaluate(POP); shot(pg, 'r-pop')
        ok('눌렀을 때 · 머리 «H1D · 8명 +2»', c and c['h'][0].startswith('H1D · 8명|+2') and c['sub'] == '3개 반 · 19명 · 시작 예약 3명' and c['inside'], c)
        ok('눌렀을 때 · 먼저 시작하는 학생부터 점선으로', c and c['r'] == [['서한결|1.5 시작', 'dashed'], ['임두리봄|1.12 시작', 'dashed'], ['강새봄|1.5 시작', 'dashed']] and c['n'] == 19, c)
        pg.evaluate("()=>[...document.querySelectorAll('[data-wk-pi=resv]')][0].click()"); pg.wait_for_timeout(300); v = pg.evaluate("()=>[window.__L.state.profileStudentId, window.__L.state.activeClassId, window.__L.state.wkCell]"); ok('점선 이름을 누르면 그 학생 창', v[0] == 'dr1' and v[1] == 'D' and not v[2], v)
        pg.evaluate("()=>window.__L.setState({ profileStudentId:null })"); pg.wait_for_timeout(200); pg.evaluate("()=>[...document.querySelectorAll('[data-wk-resv]')].find(e=>e.offsetWidth>0&&/송자민/.test(e.textContent)).click()"); pg.wait_for_timeout(300); v = pg.evaluate("()=>window.__L.state.profileStudentId"); ok('혼자인 칸의 점선 이름도 그 학생 창', v == 'ar1', v)
        pg.evaluate("()=>window.__L.setState({ profileStudentId:null, wkPop:{ cid:'G', date:'2026.12.30', off:false, x:300, y:300 } })"); pg.wait_for_timeout(300); v = pg.evaluate("()=>document.body.innerText.includes('시작 예약')&&document.body.innerText.includes('조하늘(1.8)')"); ok('옮긴 수업을 눌러도 «시작 예약 조하늘(1.8)»', v); pg.evaluate("()=>window.__L.setState({ wkPop:null })")
        pg.evaluate("()=>[...document.querySelectorAll('button[aria-label=\"다음 주\"]')].find(e=>e.offsetWidth>0).click()"); pg.wait_for_timeout(300); a = box(pg.evaluate(READ), 'M2A'); ok('시작하는 주로 넘겨도 그날이 오기 전에는 점선', a['hd'] == 'M2A 6명+1' and len(a['resv']) == 1, a); pg.context.close()
    pg = page('2027-01-04T10:00:00+09:00', 1500, 900, SCH); a = box(pg.evaluate(READ), 'M2A'); shot(pg, 'r-day'); ok('시작하는 날 = 보통 이름 · 7명', a['hd'] == 'M2A 7명' and '송자민' in a['names'] and not a['resv'], a)
    b.close()
srv.shutdown(); print('모두 %d · 통과 %d · 실패 %d' % (len(R), sum(R), len(R) - sum(R))); sys.exit(0 if all(R) else 1)
