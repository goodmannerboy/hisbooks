# -*- coding: utf-8 -*-
"""
히즈북스 «이전 과제 확인» 줄의 학생 표시(HK1) 검사 (his-hk)
------------------------------------------------------------
학생이 히즈클래스에서 누른 «시작 · 완료»는 선생님 화면에 «보여 주기만» 합니다.
  · 선생님이 매긴 완료/일부/미완 · 적립 · 저장 기록 · 학부모 카드는 학생 표시가 있든 없든 같아야 하고
  · 뒤늦게 온 답이 쓰던 글(한글 조합 중 글자)을 끊거나 다른 반에 섞이면 안 되며
  · 서버에 함수가 없거나(404) 꺼져 있으면 화면이 지금과 같아야 합니다.
서버 답(lec_hk_cls)은 가짜로 끼워 넣습니다 — 운영 서버에 닿지 않음 · 학생 이름은 지어낸 것.

    py _check/his-hk.py [--base <고치기 전 저장소>] [--shots <폴더>] [--vec <vectors.json>] [--only 1,2,...]
"""
import argparse, datetime, functools, http.server, io, json, os, re, socketserver, sys, threading

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
from playwright.sync_api import sync_playwright

ap = argparse.ArgumentParser()
ap.add_argument('--base'); ap.add_argument('--shots'); ap.add_argument('--vec'); ap.add_argument('--only', default='1,2,3,4,5,6,7,8,9,10')
A = ap.parse_args()
ONLY = set(A.only.split(','))
if A.shots:
    os.makedirs(A.shots, exist_ok=True)
FIBER = re.search(r"FIBER = '''(.*?)'''", io.open(os.path.join(HERE, 'his-homework.py'), encoding='utf-8').read(), re.S).group(1)
R = []


def ck(name, cond, info=''):
    R.append(bool(cond))
    print(('  OK  ' if cond else '  실패 ') + name + ('' if cond else '   ' + str(info)[:700]), flush=True)


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve(root):
    for port in range(18650, 18950):   # 크롬이 막는 포트(6697 따위)를 피함
        try:
            s = socketserver.ThreadingTCPServer(('127.0.0.1', port), functools.partial(Q, directory=root)); break
        except OSError:
            continue
    s.daemon_threads = True; s.handle_error = lambda *a: None   # 창을 닫을 때 끊긴 연결 글은 안 찍음
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s.server_address[1]


SEED = '''()=>{const L=window.__L,d=JSON.parse(JSON.stringify(L.state.data)),NL=String.fromCharCode(10); d.staff={};
 const N=['김자민','이하은','박서준','최지우','정하윤','강도현','윤서아','임시우','한지안','오예준'];
 const sch={days:['화','금'],times:{'화':{start:'18:00',end:'20:00'},'금':{start:'18:00',end:'20:00'}}};
 d.classes=[{id:'C1',name:'고1 A반',owner:'관리자',schedule:sch,students:N.map((n,i)=>({id:'s'+(i+1),name:n,registeredAt:'2026.03.02',school:'한울고'}))},
  {id:'C2',name:'고1 B반',owner:'관리자',schedule:sch,students:[{id:'t1',name:'서다온',registeredAt:'2026.03.02',school:'한울고'},{id:'t2',name:'문하람',registeredAt:'2026.03.02',school:'한울고'}]}];
 const PR='1. 문법 4단원 1~20번 풀기'+NL+'2. 단어 13일차 외우기'+NL+'3. 워크북 08번 쓰기 칸 채우기';
 const LONG='모의고사 3회 29번부터 34번까지 다시 풀고 틀린 까닭과 근거 문장을 노트에 정리해 오기';
 const P={s3:PR+NL+'4. 3.5 단원 개념 정리',s8:'1.5배속으로 본문 듣기 제출'+NL+'2. 5 단원 복습 풀이'+NL+'3.5 단원 복습 풀이',s5:'1. 문법  4단원 1~20번 풀기'+NL+'2. '+LONG};
 const rec=(c,id,o)=>Object.assign({id:'r'+id,classId:c,studentId:id,date:'2026.12.18',attendance:'출석',homework:'완료',gS:'18',gT:'20',lesson:'1. 현재완료 계속 용법',nextPrep:P[id]||PR,mileageConfirmed:true,hwCheck:[{text:'문법 3단원 풀기',status:(id==='s3')?'미완':'완료'}]},o||{});
 d.records=N.map((n,i)=>rec('C1','s'+(i+1),i===9?{attendance:'결석',homework:'미완료'}:{})).concat([rec('C2','t1'),rec('C2','t2')]);
 d.exams=[];d.checkins={};d.counsels=[];d.reports=[];d.examSchool={};d.examSchoolG={};d.suneung={};
 N.forEach((n,i)=>{d.checkins['s'+(i+1)+'|2026.12.22']={in:'17:3'+(i%6),t:1};}); ['t1','t2'].forEach((x)=>{d.checkins[x+'|2026.12.22']={in:'17:31',t:1};});
 L.persist(d);try{localStorage.setItem('his-fix932','1');}catch(e){}return 1;}'''

G, W, V = '문법 4단원 1~20번 풀기', '워크북 08번 쓰기 칸 채우기', '단어 13일차 외우기'
LONG = '모의고사 3회 29번부터 34번까지 다시 풀고 틀린 까닭과 근거 문장을 노트에 정리해 오기'


def k(d, t):   # KST → 서버가 주는 꼴(UTC)
    x = datetime.datetime(2026, 12, d, int(t[:2]), int(t[3:])) - datetime.timedelta(hours=9)
    return x.strftime('%Y-%m-%dT%H:%M:07.123456+00:00')


def row(rid, nn, t, s=None, e=None):
    return {'rid': rid, 'nn': nn, 'dk': '2026-12-18', 't': t, 's': s, 'e': e}


ROWS = [
    row('s1', '김자민', G, k(20, '19:20'), k(20, '19:58')), row('s1', '김자민', V, None, k(19, '21:05')), row('s1', '김자민', W, k(20, '20:10')),
    row('s2', '이하은', G, None, k(19, '21:05')),                                        # 두 줄 가운데 하나만 완료 → 진행 중
    row('s3', '박서준', '3.5 단원 개념 정리', k(19, '23:50'), k(20, '00:10')), row('s3', '박서준', G, None, k(21, '00:00')), row('s3', '박서준', W, None, k(21, '09:03')),   # 셋 다 → 완료
    row('s4', '최지우', V, k(20, '18:00'), k(20, '18:30')),                              # 단어 줄만 → 맞는 줄 없음 · 셈에 안 듦
    row('s5', '정하윤', G, k(20, '20:10')), row('s5', '정하윤', LONG, k(20, '21:10'), k(20, '22:40')),
    row('s6', '강도현', G, None, k(20, '10:00')), row('s6', '강도현', W, None, k(20, '10:01')), row('s6', '강도현', V, None, k(20, '10:02')), row('s3', '박서준', V, None, k(21, '09:04')),                                    # 완료
    row('s8', '임시우', '1.5배속으로 본문 듣기 제출', k(20, '15:00')),                # 칸 글은 «5배속으로 …»
]
OK = {'ok': True, 'on': True, 'rows': ROWS}
XJS = """()=>Object.fromEntries([...document.querySelectorAll('[data-bulk-sid]')].map(c=>{const e=c.querySelector('[data-hk-x]');if(!e)return [c.dataset.bulkSid,null];const t=e.children[0],b=e.children[2],P=e.parentElement.getBoundingClientRect(),r=b.getBoundingClientRect(),nx=e.nextElementSibling.getBoundingClientRect();
  return [c.dataset.bulkSid,{t:t.textContent,m:e.children[1].textContent,p:b.textContent,tip:e.title,cut:t.scrollWidth>t.clientWidth,ok:t.clientWidth>30&&r.right<=nx.left-6&&t.getBoundingClientRect().left>=e.previousElementSibling.getBoundingClientRect().right+6}];}))"""
CORS = {'access-control-allow-origin': '*', 'access-control-allow-headers': '*', 'access-control-allow-methods': '*', 'content-type': 'application/json'}


class Srv:
    """lec_hk_cls 가짜 답 — mode: on · off · 404 · 500 / hold 면 놓아 줄 때까지 붙잡음"""
    def __init__(self):
        self.mode, self.calls, self.hold, self.held = 'on', [], False, []

    def answer(self, r, q):
        b = OK
        if q['p_cls'] == 'C2':
            b = {'ok': True, 'on': True, 'rows': [row('t1', '서다온', G, k(20, '12:00'))]}
        if self.mode == 'off':
            b = {'ok': True, 'on': False, 'rows': []}
        if self.mode == 'big':
            b = {'ok': True, 'on': True, 'rows': ROWS + [row('z%d' % i, '없음', G, k(20, '12:00')) for i in range(2500 - len(ROWS))]}
        if self.mode == '404':
            return r.fulfill(status=404, headers=CORS, body=json.dumps({'code': 'PGRST202', 'message': 'Could not find the function public.lec_hk_cls'}))
        if self.mode == '500':
            return r.fulfill(status=500, headers=CORS, body='{"message":"x"}')
        r.fulfill(status=200, headers=CORS, body=json.dumps(b))

    def route(self, r):
        if '/rpc/lec_hk_cls' not in r.request.url:
            return r.abort()
        if r.request.method == 'OPTIONS':
            return r.fulfill(status=204, headers=CORS)
        q = json.loads(r.request.post_data)
        self.calls.append(q)
        if self.hold:
            self.held.append((r, q))
            return
        self.answer(r, q)

    def release(self, cls=None):
        a = [h for h in self.held if not cls or h[1]['p_cls'] == cls]
        self.held = [h for h in self.held if h not in a]
        for r, q in a:
            self.answer(r, q)


def fib(p):
    for _ in range(14):
        if p.evaluate(FIBER):
            return True
        p.wait_for_timeout(500)
    return False


NOGATE = "()=>{const g=document.getElementById('cloud-gate'); if(g)g.remove();}"
GO = """(c)=>{const L=window.__L; L.setState({activeClassId:c}); const e=[...document.querySelectorAll('nav button')].filter(x=>x.offsetParent&&['학생일지','일지 쓰기','학생 일지'].includes(x.textContent.trim())); if(e.length)e[e.length-1].click(); else L.openBulk(); }"""


def boot(b, port, srv, w=1500, h=1000, dsf=1):
    c = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=dsf, locale='ko-KR', timezone_id='Asia/Seoul', service_workers='block')
    c.route(re.compile(r'https://[^/]*supabase\.co/.*'), srv.route)
    p = c.new_page(); p.set_default_timeout(15000); p.errs = []
    p.on('pageerror', lambda e: p.errs.append(str(e)[:200]))
    p.clock.install(time='2026-12-22T17:40:00+09:00')
    p.goto('http://127.0.0.1:%d/index.html' % port); p.wait_for_timeout(3000)
    fib(p); p.evaluate(SEED); p.wait_for_timeout(1200)
    p.reload(); p.wait_for_timeout(3500); p.evaluate(NOGATE); p.wait_for_timeout(400); fib(p)
    p.evaluate(GO, 'C1'); p.wait_for_timeout(1600)
    return p


ROWSJS = r"""()=>[...document.querySelectorAll('[data-bulk-sid]')].map(c=>({sid:c.getAttribute('data-bulk-sid'),
  rows:[...c.querySelectorAll('input[placeholder="과제 항목"]')].map(i=>{const w=i.parentElement,o=w.querySelector('[data-hk-row]');const cs=getComputedStyle(i);
    let tm='',pl='',tv=false,ov=0; if(o){const t=o.querySelector('[data-hk-tm]'),b=o.querySelector('[data-hk-pill]'); tm=t.textContent; pl=b.textContent;
      tv=t.getBoundingClientRect().top<t.parentElement.getBoundingClientRect().bottom-2;
      const cv=document.createElement('canvas').getContext('2d'); cv.font=cs.fontWeight+' 13px '+cs.fontFamily; const x1=i.getBoundingClientRect().left+10+cv.measureText(i.value).width;
      const lim=tv?t.getBoundingClientRect().left+12:b.getBoundingClientRect().left; ov=Math.round(x1-lim);
      const ib=i.getBoundingClientRect(); if(!tv&&b.getBoundingClientRect().bottom<=ib.top+(ib.height-13)/2)ov=-1; /* 폰: 알약이 글 위 테두리에 걸침 */}
    return {t:i.value,tm:tm,pl:pl,tv:tv,bg:cs.backgroundColor,bd:cs.borderTopColor,over:ov,sw:i.scrollWidth-i.clientWidth};})}))"""
CHIP = "()=>{const e=document.querySelector('[data-hk-chip]');return e?e.textContent:null;}"
NMARK = "()=>document.querySelectorAll('[data-hk-row],[data-hk-chip],[data-hk-x]').length"
FOCUS = "()=>window.dispatchEvent(new Event('focus'))"
STATE = """()=>{const L=window.__L,rv=L.renderVals();return (rv.bulkRows||[]).map(r=>({h:r.homework,m:r.mileDelta,c:(r.hwCheckItems||[]).map(x=>[x.text,x.doneBg,x.partialBg,x.noneBg])}));}"""
RECS = """()=>(window.__L.state.data.records||[]).filter(r=>r.date==='2026.12.22').map(r=>{const c=Object.assign({},r);delete c.id;delete c.editT;return c;})"""
CAPH = """(sid)=>new Promise((res)=>{const L=window.__L;L.setState({previewStudentId:sid,previewStudentName:''});setTimeout(()=>{const e=document.getElementById('cap-'+sid);res(e?e.outerHTML:null);},900);})"""
CAP2 = """()=>new Promise(async(res)=>{const L=window.__L,P=HTMLCanvasElement.prototype,T0=P.toBlob,U0=P.toDataURL;let got=null;
  const keep=(c)=>{if(c.width<600)return;const u=U0.call(c,'image/png');let h=0;for(let i=0;i<u.length;i++)h=(h*31+u.charCodeAt(i))|0;got=[c.width,c.height,h,u.length];};
  P.toBlob=function(f,...a){keep(this);return T0.call(this,f,...a);};P.toDataURL=function(...a){keep(this);return U0.apply(this,a);};
  try{L.captureEl('cap-s5','save','t');}catch(e){res('x '+e);return;} for(let i=0;i<100;i++){await new Promise(r=>setTimeout(r,150));if(got)break;} res(got);})"""
BAR = """()=>{const v=[...document.querySelectorAll('[data-hk-chip],[data-hk-chip2]')].filter(e=>e.offsetWidth>0&&getComputedStyle(e).visibility==='visible');const r=v[0]&&v[0].getBoundingClientRect();
  return {n:v.length,at:v[0]?(v[0].hasAttribute('data-hk-chip')?'막대 안':'막대 아래'):'',in:!r||(r.left>=0&&r.right<=innerWidth),y:Math.round(document.querySelector('[data-bulk-sid]').getBoundingClientRect().top+scrollY)};}"""
HIT = """([sid,t,lb])=>{const i=[...document.querySelectorAll('[data-bulk-sid="'+sid+'"] input[placeholder="과제 항목"]')].find(x=>x.value===t);let r=i;while(r&&!r.querySelector('button.hwp'))r=r.parentElement;[...r.querySelectorAll('button.hwp')].find(x=>x.textContent.trim()===lb).click();}"""
PAIR = r"""(V)=>{const L=window.__L,J=window.__hisHk,g0=J.get;const bad=[];let n=0,amb=0;const NL=String.fromCharCode(10);
  V.concat([{in:['1. 1.5배속으로 듣기','2. 2.10쪽 풀기','3. 5 단원 복습','3.5 단원 복습','1.5배속으로 읽기','2.10쪽 쓰기']}]).forEach(v=>{const raw=(Array.isArray(v.in)?v.in:[]).map(x=>(x&&typeof x==='object')?x.t:x).filter(x=>typeof x==='string'&&!/[\n\r]/.test(x));
    L._hkI=null;L._hkPrev=()=>({date:'2026.12.18',nextPrep:raw.join(NL)});const cells=raw.map(x=>({t:L._hkNorm(x),c:L._prepItems(x)[0]})).filter(x=>x.c&&!'-=*#※—'.includes(x.t[0]));
    [...new Set(cells.map(x=>x.t))].forEach(t=>{const a=[{rid:'z',nn:'z',dk:'2026-12-18',t:t,s:'2026-12-20T10:00:00+00:00',e:null}];J.get=()=>a;L._hkC=null;n++;
      cells.forEach(y=>{const h=L._hkHit('z',y.c);const twin=cells.some(w=>L._hkSq(w.c)===L._hkSq(y.c)&&w.t!==y.t);if(twin){if(h)bad.push(['twin',y.c]);else if(y.t===t)amb++;return;}if(!!h!==(y.t===t))bad.push([t.slice(0,20),y.c.slice(0,20),!!h]);});});});
  J.get=g0;L._hkC=null;L._hkI=null;delete L._hkPrev;return [bad,n,amb];}"""
WHITE, CREAM = 'rgb(255, 255, 255)', 'rgb(255, 251, 240)'


def rowmap(p):
    return {x['sid']: x['rows'] for x in p.evaluate(ROWSJS)}


def get(rows, sid, t):
    return next((x for x in rows[sid] if x['t'] == t), {'tm': None, 'pl': None, 'tv': None, 'bg': None, 'bd': None})


def s1(b, port):
    s = Srv(); p = boot(b, port, s); rows = rowmap(p); g = lambda sid, t: get(rows, sid, t)
    ck('반을 열 때 한 번만 물음 · 인자 이름 그대로', s.calls == [{'p_cls': 'C1', 'p_dk': '2026-12-22'}], s.calls)
    x = g('s1', G); ck('완료 줄 = 시간 + «학생 완료»', (x['tm'], x['pl'], x['tv']) == ('12.20 19:20 – 19:58', '학생 완료', True), rows['s1'])
    x = g('s1', W); ck('진행 중 줄 = «12.20 20:10 시작» + «학생 진행 중» · 크림 바탕', (x['tm'], x['pl'], x['bg'], x['bd']) == ('12.20 20:10 시작', '학생 진행 중', CREAM, 'rgb(220, 191, 115)'), x)
    ck('바로 완료 · 날 넘김 글 · «3.5 단원»도 맞음', g('s2', G)['tm'] == '12.19 21:05 완료' and g('s3', '3.5 단원 개념 정리')['tm'] == '12.19 23:50 – 12.20 00:10', [rows['s2'], rows['s3']])
    ck('안 누른 줄 · 학생 = 아무것도 안 보임', g('s2', W)['pl'] == '' and all(y['pl'] == '' for y in rows['s4'] + rows['s7']) and '표시 없음' not in p.evaluate("()=>document.body.innerText"), rows['s4'])
    ck('안쪽 공백이 다른 글(«문법  4단원»)도 맞음', any(y['t'] == '문법  4단원 1~20번 풀기' and y['pl'] == '학생 진행 중' for y in rows['s5']), rows['s5'])
    ck('«1.5배속»(칸 글 «5배속») 줄에 표시가 서고 다른 줄엔 안 섬', [(y['t'], y['pl']) for y in rows['s8']] == [('5배속으로 본문 듣기 제출', '학생 진행 중'), ('5 단원 복습 풀이', ''), ('5 단원 복습 풀이', '')], rows['s8'])
    ck('진행 중이 아닌 줄은 보통 바탕', g('s1', G)['bg'] == WHITE and g('s2', W)['bg'] == WHITE)
    ck('맨 위 알약 = 완료 2 · 진행 중 5 (단어 줄까지 모두 완료해야 완료 · 단어만 누른 학생도 진행 중)', p.evaluate(CHIP) == '학생 표시 완료 2 · 진행 중 5', p.evaluate(CHIP))
    X = p.evaluate(XJS)
    ck('단어 줄 표시 = 제목 줄 가운데에 글 + 알약 · title 에 시각', X['s1'] and (X['s1']['t'], X['s1']['m'], X['s1']['p'], X['s1']['tip']) == (V, '', '학생 완료', '학생이 히즈클래스에서 누름 · 단어 13일차 외우기 (학생 완료 · 12.19 21:05 완료)') and X['s4']['t'] == V, X['s1'])
    ck('줄에 짝이 있는 표시는 제목 줄에 안 나옴 · 안 누른 학생도 없음', all(X[i] is None for i in ('s2', 's5', 's7', 's8')), X)
    if A.shots:
        p.screenshot(path=os.path.join(A.shots, 'on_1500.png'))
        p.evaluate("()=>document.querySelector('[data-bulk-sid=\"s3\"]').scrollIntoView({block:'center'})"); p.wait_for_timeout(300)
        p.screenshot(path=os.path.join(A.shots, 'on_1500_b.png'))
    p.evaluate(HIT, ['s1', W, '완료']); p.wait_for_timeout(500); rows = rowmap(p)
    ck('선생님이 «완료»를 한 번 누르면 보통 바탕 · 알약은 그대로', (g('s1', W)['bg'], g('s1', W)['pl']) == (WHITE, '학생 진행 중'), g('s1', W))
    ck('다른 학생의 안 누른 줄은 크림 그대로', g('s5', '문법  4단원 1~20번 풀기')['bg'] == CREAM)
    p.evaluate(HIT, ['s5', '문법  4단원 1~20번 풀기', '미완']); p.wait_for_timeout(500); rows = rowmap(p)
    ck('«미완»을 눌러도 보통 바탕', g('s5', '문법  4단원 1~20번 풀기')['bg'] == WHITE)
    p.evaluate("()=>{const L=window.__L;const c=L.getDraftBulk('s6','hwCheck').concat([{text:'프린트 한 장 풀기',status:'미완'}]);L.setBulk('s6','hwCheck',c);}"); p.wait_for_timeout(300)
    ck('선생님이 손으로 더한 줄은 셈을 안 바꿈(완료 2 그대로)', p.evaluate(CHIP) == '학생 표시 완료 2 · 진행 중 5', p.evaluate(CHIP))
    n0 = len(s.calls)
    p.evaluate("()=>{const L=window.__L;L.setState({status:'a'});L.setState({status:''});}"); p.wait_for_timeout(300)
    p.evaluate(GO, 'C2'); p.wait_for_timeout(700); r2 = rowmap(p); c2 = p.evaluate(CHIP)
    for c in ('C1', 'C2', 'C1'):
        p.evaluate(GO, c); p.wait_for_timeout(500)
    ck('같은 반 · 날짜는 2분 안 다시 안 물음(왔다 갔다 해도 새 반 한 번만)', len(s.calls) == n0 + 1, s.calls)
    ck('B반은 B반 표시만', r2['t1'][0]['pl'] == '학생 진행 중' and all(y['pl'] == '' for y in r2['t2']) and c2 == '학생 표시 완료 0 · 진행 중 1', [r2, c2])
    p.clock.run_for(61000); n1 = len(s.calls); p.evaluate(FOCUS); p.wait_for_timeout(500)
    ck('창에 돌아오면 새로 물음', len(s.calls) == n1 + 1 and s.calls[-1]['p_cls'] == 'C1', s.calls[n1:])
    s.mode = '500'; p.clock.run_for(61000); p.evaluate(FOCUS); p.wait_for_timeout(700)
    ck('한 번 실패해도 보이던 표시는 그대로', p.evaluate(NMARK) > 0)
    s.mode = 'off'; p.clock.run_for(121000); p.evaluate(FOCUS); p.wait_for_timeout(700)
    ck('쓰는 중에 꺼지면 조용히 사라짐', p.evaluate(NMARK) == 0)
    ck('저장소에 학생 표시를 안 씀', p.evaluate("()=>{let n=0;for(let i=0;i<localStorage.length;i++){const v=localStorage.getItem(localStorage.key(i))||'';if(v.indexOf('lec_hk')>=0||v.indexOf('2026-12-20T1')>=0||v.indexOf('hkV')>=0)n++;}return n;}") == 0)
    ck('오류 0', not p.errs, p.errs); p.context.close()


def s2(b, port):
    s = Srv(); s.hold = True; p = boot(b, port, s)
    ck('답이 오기 전 = 표시 없음 · 일지는 그대로 씀', p.evaluate(NMARK) == 0 and len(s.held) == 1, len(s.held))
    p.evaluate("""()=>{const e=[...document.querySelectorAll('[data-bulk-sid="s1"] input[placeholder="과제 항목"]')][1];e.scrollIntoView({block:'center'});e.focus();e.setSelectionRange(3,3);window.__EL=e;window.__BL=0;e.addEventListener('blur',()=>window.__BL++);}""")
    cdp = p.context.new_cdp_session(p)
    cdp.send('Input.imeSetComposition', {'text': '하', 'selectionStart': 1, 'selectionEnd': 1})
    y0 = p.evaluate("()=>window.__EL.getBoundingClientRect().top")
    s.hold = False; s.release(); p.wait_for_timeout(120)
    st = p.evaluate("()=>({v:window.__EL.value,a:document.activeElement===window.__EL,c:window.__EL.isConnected,b:window.__BL,s:window.__EL.selectionStart,n:document.querySelectorAll('[data-hk-row]').length,y:window.__EL.getBoundingClientRect().top})")
    ck('한글 조합 중에 답이 와도 같은 칸 · 초점 · 글자 · 커서 그대로', st['v'] == '워크북하 08번 쓰기 칸 채우기' and st['a'] and st['c'] and st['b'] == 0 and st['s'] == 4 and st['n'] > 0, st)
    ck('답이 와도 줄이 밀리지 않음', abs(st['y'] - y0) < 0.6, [y0, st['y']])
    cdp.send('Input.imeSetComposition', {'text': '한', 'selectionStart': 1, 'selectionEnd': 1}); p.wait_for_timeout(400)
    cdp.send('Input.insertText', {'text': '한'}); p.keyboard.type('a'); p.wait_for_timeout(700)
    st = p.evaluate("()=>({v:window.__EL.value,a:document.activeElement===window.__EL,b:window.__BL,d:window.__L.getDraftBulk('s1','hwCheck').map(x=>x.text)})")
    ck('이어서 조합을 끝내도 글이 온전함 · 저장될 글도 같음', st['v'] == '워크북한a 08번 쓰기 칸 채우기' and st['a'] and st['b'] == 0 and st['d'][1] == st['v'], st)
    x = p.evaluate(XJS)['s1']; ck('글을 고쳐 달라진 줄은 표시가 사라지고 제목 줄에 남음(진행 중인 그 줄이 앞 + 외 1)', rowmap(p)['s1'][1]['pl'] == '' and (x['t'], x['m'], x['p']) == (W, '외 1', '학생 진행 중'), x)
    ck('오류 0(늦은 답)', not p.errs, p.errs); p.context.close()
    # 표시가 설 바로 그 줄의 칸에 초점만 둔 채 답이 옴 → 그다음 글자도 이어짐
    s = Srv(); s.hold = True; p = boot(b, port, s)
    p.evaluate("""()=>{const e=[...document.querySelectorAll('[data-bulk-sid="s1"] input[placeholder="과제 항목"]')][0];e.focus();e.setSelectionRange(2,2);window.__EL=e;window.__BL=0;e.addEventListener('blur',()=>window.__BL++);}""")
    s.hold = False; s.release(); p.wait_for_timeout(300)
    st = p.evaluate("()=>({a:document.activeElement===window.__EL,b:window.__BL,s:window.__EL.selectionStart,m:!!window.__EL.parentElement.querySelector('[data-hk-pill]')})")
    p.keyboard.type('x'); p.wait_for_timeout(100); v = p.evaluate("()=>window.__EL.value")
    ck('초점이 있는 줄에 알약이 서도 칸이 안 바뀜', st == {'a': True, 'b': 0, 's': 2, 'm': True} and v == '문법x 4단원 1~20번 풀기', [st, v]); p.context.close()
    s = Srv(); s.hold = True; p = boot(b, port, s)
    p.evaluate("""()=>{const e=document.querySelector('[data-bulk-sid="s2"] textarea');e.scrollIntoView({block:'center'});e.focus();window.__EL=e;window.__BL=0;e.addEventListener('blur',()=>window.__BL++);}""")
    p.wait_for_timeout(200); p.keyboard.type('abc'); cdp = p.context.new_cdp_session(p); cdp.send('Input.imeSetComposition', {'text': '가', 'selectionStart': 1, 'selectionEnd': 1})
    v0 = p.evaluate("()=>window.__EL.value"); s.hold = False; s.release(); p.wait_for_timeout(120)
    st = p.evaluate("()=>({v:window.__EL.value,a:document.activeElement===window.__EL,b:window.__BL,n:document.querySelectorAll('[data-hk-row]').length})")
    ck('수업 내용 칸에서 조합 중에 답이 와도 그대로', st['v'] == v0 and v0.startswith('abc가') and st['a'] and st['b'] == 0 and st['n'] > 0, [v0, st]); p.context.close()


def s3(b, port):
    s = Srv(); s.hold = True; p = boot(b, port, s)
    p.evaluate(GO, 'C2'); p.wait_for_timeout(500); n = len(s.held)
    s.hold = False; s.release('C1'); p.wait_for_timeout(400)
    ck('A반 늦은 답이 B반 화면에 안 섞임', p.evaluate(NMARK) == 0 and n == 2, n)
    s.release('C2'); p.wait_for_timeout(400)
    ck('B반 답은 B반에', p.evaluate(CHIP) == '학생 표시 완료 0 · 진행 중 1', p.evaluate(CHIP))
    p.evaluate(GO, 'C1'); p.wait_for_timeout(500)
    ck('A반으로 돌아가면 아까 온 A반 답이 보임(다시 안 물음)', p.evaluate(CHIP) == '학생 표시 완료 2 · 진행 중 5' and len(s.calls) == 2, [p.evaluate(CHIP), s.calls])
    p.evaluate("()=>{const L=window.__L;L.setState({bulk:Object.assign({},L.state.bulk,{date:'2026.12.18',rows:{},skip:{}})});}")
    for _ in range(40):   # PC 가 바쁘면 0.5초로는 늦을 때가 있음 → 물음이 올 때까지(최대 4초)
        p.wait_for_timeout(100)
        if len(s.calls) > 2:
            break
    ck('날짜를 바꾸면 그 날짜로 물음', s.calls[-1] == {'p_cls': 'C1', 'p_dk': '2026-12-18'}, s.calls); p.context.close()


def imgdiff(x, y):
    from PIL import Image, ImageChops
    i, j = [Image.open(io.BytesIO(v)).convert('RGB') for v in (x, y)]
    return max(e[1] for e in ImageChops.difference(i, j).getextrema()) if i.size == j.size else 999


def s4(b, port):
    out = {}
    for mode in ('on', 'off'):
        s = Srv(); s.mode = mode; p = boot(b, port, s)
        o = out[mode] = {'state': p.evaluate(STATE), 'n': p.evaluate(NMARK)}
        p.evaluate("()=>window.__L.saveBulk(false)"); p.wait_for_timeout(1500)
        o['recs'] = p.evaluate(RECS); o['cap'] = [p.evaluate(CAPH, x) for x in ('s1', 's3', 's5')]
        p.wait_for_timeout(600); o['png'] = p.locator('#cap-s5').first.screenshot()
        if A.shots and mode == 'on':
            p.screenshot(path=os.path.join(A.shots, 'preview_s5.png'))
        o['cap2'] = p.evaluate(CAP2)
        p.evaluate("()=>window.__L.setState({previewStudentId:null})"); p.wait_for_timeout(300)
        p.evaluate("()=>window.__L.confirmMileage()"); p.wait_for_timeout(700)
        o['conf'] = p.evaluate(RECS); o['status'] = p.evaluate("()=>window.__L.state.status")
        p.evaluate("()=>window.__L.confirmMileage()"); p.wait_for_timeout(300); o['again'] = p.evaluate("()=>window.__L.state.status")
        o['mile'] = p.evaluate("()=>['s1','s2','s3','s5'].map(x=>window.__L.studentMileage(window.__L.state.data,'C1',x))")
        ck('오류 0(%s)' % mode, not p.errs, p.errs); p.context.close()
    a, z = out['on'], out['off']
    ck('(견줄 것이 맞음 — 켜짐엔 표시 있음 · 꺼짐엔 없음)', a['n'] > 5 and z['n'] == 0)
    ck('완료/일부/미완 값 · 과제 칩 · 이번 마일리지 같음', a['state'] == z['state'])
    ck('저장 기록 같음(10명)', a['recs'] == z['recs'] and len(a['recs']) == 10, len(a['recs']))
    ck('적립 뒤 기록 · 누계 같음', a['conf'] == z['conf'] and a['mile'] == z['mile'], [a['mile'], z['mile']])
    ck('학부모 카드 글 · 꼴 같음(학생 셋) · 표시 글자 없음', a['cap'] == z['cap'] and all(a['cap']) and not any('학생 완료' in x or '학생 진행' in x for x in a['cap']))
    # 같은 화면을 두 번 찍어도 1/255 만큼은 흔들림(꺼짐끼리 견줘도 그럼) → 그만큼만 봐줌
    df = imgdiff(a['png'], z['png']); ck('미리보기 그림 같음(픽셀 차이 %s/255)' % df, df <= 1 and len(a['png']) > 5000, df)
    ck('보내는 그림(html2canvas) 같음', a['cap2'] == z['cap2'] and isinstance(a['cap2'], list), [a['cap2'], z['cap2']])
    ck('확정 글의 한 줄은 켜짐 · 꺼짐이 같음(끄개와 상관없음)', a['status'] == z['status'] and '같은 학생' in a['status'], [a['status'], z['status']])
    ck('다시 누르면 예전 글 그대로', a['again'] == z['again'] == '이미 마일리지가 적립되어 있습니다', [a['again'], z['again']])


def s5(b, port):
    s = Srv(); s.mode = 'off'; p = boot(b, port, s)
    same = '1. ' + G + '\n2. ' + V + '\n3. ' + W
    p.evaluate("""(x)=>{const L=window.__L;['s1','s2','s4','s7','s10'].forEach(i=>L.setBulk(i,'nextPrep',x)); L.setBulk('s3','nextPrep','1. 새 과제'); L.setBulk('s5','nextPrep','—'); L.setBulk('s7','attendance','결석'); L.setBulk('s6','nextPrep',x.replace('2. ','2.  '));}""", same)
    p.wait_for_timeout(400); p.evaluate("()=>window.__L.saveBulk(false)"); p.wait_for_timeout(1200)
    p.evaluate("()=>{[...document.querySelectorAll('button')].filter(x=>x.offsetParent&&x.textContent.trim()==='2 적립 확정')[0].click();}"); p.wait_for_timeout(500)
    t = p.evaluate("()=>window.__L.state.status")
    ck('같은 과제 6명(안 고친 둘 = 앱이 지난 과제를 미리 채운 줄 · 결석 · 지난번 결석 · «—» · 새 과제는 뺌) · 이름 셋까지 · 확정은 됨', t == '✓ 10명 마일리지 적립 완료 · 다음 과제가 지난번과 같은 학생 6명 · 자민·하은·지우 외 3명' and p.evaluate(RECS)[0]['mileageConfirmed'] is True, t)
    if A.shots:
        p.evaluate("()=>window.scrollTo(0,0)"); p.wait_for_timeout(200); p.screenshot(path=os.path.join(A.shots, 'confirm_1500.png'), clip={'x': 0, 'y': 0, 'width': 1500, 'height': 420})
    ck('오류 0(확정)', not p.errs, p.errs); p.context.close()


def s6(b, port, bport):
    from PIL import Image, ImageChops

    def shot(pt, mode, w):
        s = Srv(); s.mode = mode; p = boot(b, pt, s, w=w, h=1400); p.wait_for_timeout(800)
        im = p.screenshot(full_page=True, animations='disabled'); tx = p.evaluate("()=>document.body.innerText"); n = len(s.calls)
        p.clock.run_for(8000); p.evaluate(FOCUS); p.wait_for_timeout(300); n2 = len(s.calls); e = p.errs; p.context.close()
        return im, tx, n, n2, e
    for w in (1500, 1280, 820, 390):
        b0 = shot(bport, 'off', w)
        for mode in (('off', '404', '500') if w == 1500 else ('off',)):
            n0 = shot(port, mode, w)
            i1, i2 = [Image.open(io.BytesIO(x)).convert('RGB') for x in (n0[0], b0[0])]
            df = max(x[1] for x in ImageChops.difference(i1, i2).getextrema()) if i1.size == i2.size else 999
            if df and A.shots:
                i1.save(os.path.join(A.shots, 'diff_n_%d.png' % w)); i2.save(os.path.join(A.shots, 'diff_b_%d.png' % w))
            ck('%s · 폭 %d = 고치기 전 화면과 픽셀 · 글 같음' % (mode, w), df == 0 and n0[1] == b0[1] and not n0[4], [df, i1.size, i2.size, n0[1] == b0[1], n0[4]])
            if mode == '404':
                ck('함수가 없으면 10분 동안 다시 안 물음', (n0[2], n0[3]) == (1, 1), n0[2:4])


def s7(b, port):
    for w, h in ((1500, 1000), (1280, 900), (1024, 900), (820, 1180), (768, 1024), (390, 844)):
        s = Srv(); p = boot(b, port, s, w=w, h=h, dsf=2 if w < 1000 else 1.5)
        rows = [y for x in p.evaluate(ROWSJS) for y in x['rows'] if y['pl']]
        # 칸보다 긴 글은 원래처럼 칸 안에서 밀려 읽힘(알약 자리는 비워 둠) → 시간만 숨었으면 됨
        bad = [y for y in rows if y['over'] > 0 and (y['tv'] or y['sw'] <= 0)]
        ck('폭 %d: 시간 · 알약이 과제 글을 안 가림 · 알약은 늘 남음 (시간 보이는 줄 %d/%d)' % (w, sum(y['tv'] for y in rows), len(rows)), not bad and len(rows) == 11, bad or len(rows))
        ck('폭 %d: 가로 넘침 없음 · 오류 0' % w, p.evaluate("()=>document.documentElement.scrollWidth<=innerWidth") and not p.errs, p.errs)
        if A.shots:
            p.evaluate("()=>window.scrollTo(0,0)"); p.screenshot(path=os.path.join(A.shots, 'w%d.png' % w))
            for sid in ('s1', 's5'):
                p.locator('[data-bulk-sid="%s"]' % sid).screenshot(path=os.path.join(A.shots, 'w%d_%s.png' % (w, sid)))
        c = p.evaluate(BAR); s.mode = 'off'; p.clock.run_for(61000); p.evaluate(FOCUS); p.wait_for_timeout(600); z = p.evaluate(BAR)
        s.mode = 'on'; p.clock.run_for(601000); p.evaluate(FOCUS); p.wait_for_timeout(600); c2 = p.evaluate(BAR)
        ck('폭 %d: 맨 위 알약은 하나만 보임(%s)' % (w, c['at']), c['n'] == 1 and z['n'] == 0 and c2['n'] == 1 and c['in'], [c, z, c2])
        ck('폭 %d: 알약이 서고 사라져도 카드 자리 그대로' % w, c['y'] == z['y'] == c2['y'], [c, z, c2])
        if w == 1500 and A.vec:
            V8 = json.load(io.open(A.vec, encoding='utf-8'))
            r = p.evaluate("""(V)=>{const L=window.__L;return V.filter(v=>{const o=[];const a=Array.isArray(v.in)?v.in:[];for(const x0 of a){if(o.length>=12)break;const x=(x0&&typeof x0==='object')?x0.t:x0;if(typeof x!=='string')continue;const t=L._hkNorm(x);if(!t||'-=*#※—'.includes(t[0])||o.includes(t))continue;o.push(t);}return JSON.stringify(o)!==JSON.stringify(v.out);}).map(v=>v.name);}""", V8)
            ck('§1 줄 규칙 벡터 %d개' % len(V8), not r, r)
            # 과제 확인 줄(_prepItems)이 만든 글을 서버 글에 맞춰 봄 — 진짜 맞추기 함수(_hkHit)로
            r = p.evaluate(r"""(V)=>{const L=window.__L,J=window.__hisHk,g0=J.get;const bad=[];let n=0;V.forEach(v=>{const a=(v.out||[]).map(t=>({rid:'z',nn:'z',t:t,s:'2026-12-20T10:00:00+00:00',e:null}));J.get=()=>a;L._hkC=null;L._hkItems=()=>({dk:'',m:new Map()});
              (Array.isArray(v.in)?v.in:[]).map(x=>(x&&typeof x==='object')?x.t:x).filter(x=>typeof x==='string'&&x.indexOf('\n')<0).forEach(x=>{const t=L._hkNorm(x);if(!(v.out||[]).includes(t)||v.in.map(w=>(w&&typeof w==='object')?w.t:w).some(w=>typeof w==='string'&&L._hkNorm(w)!==t&&L._hkSq(L._prepItems(w)[0])===L._hkSq(L._prepItems(x)[0])))return;L._prepItems(x).forEach(y=>{n++;const h=L._hkHit('z',y);if(!h||h.t!==t)bad.push([y.slice(0,30),h&&h.t.slice(0,30)]);});});});J.get=g0;L._hkC=null;delete L._hkItems;return [bad,n];}""", V8)
            ck('과제 확인 줄(_prepItems) %d개가 서버 글과 맞음(글만 보고)' % r[1], not r[0] and r[1] > 15, r)
            # 바로 앞 일지를 알 때 — 벡터의 줄마다 «그 줄 하나만 누름» → 그 줄의 칸에만 서고 다른 칸엔 안 섬
            r = p.evaluate(PAIR, V8); ck('벡터 %d줄을 하나씩만 눌러도 제 칸에만 섬(모르는 짝은 안 보임 %d)' % (r[1], r[2]), not r[0] and r[1] > 40, r)
        p.context.close()


BARS = """()=>{const bar=document.querySelector('.bulk-actions').parentElement;const q=bar.querySelector('[data-wq-fit]');const Q=q&&q.getBoundingClientRect();const out=[];
  bar.querySelectorAll('button').forEach(b=>{const r=b.getBoundingClientRect();if(!r.width)return;let v=true;if(q&&q.contains(b))v=r.top>=Q.top-1&&r.bottom<=Q.bottom+1&&r.right<=Q.right+1;if(v)out.push([b.innerText.trim(),Math.round(r.width),Math.round(r.top-bar.getBoundingClientRect().top)]);});
  return {b:out,h:Math.round(bar.getBoundingClientRect().height),cards:[...document.querySelectorAll('[data-bulk-sid]')].map(c=>c.getBoundingClientRect().height),y:Math.round(document.querySelector('[data-bulk-sid]').getBoundingClientRect().top+scrollY)};}"""
WQ = """()=>{const L=window.__L;L._wqStu=(d,sid)=>(['s1','s2','s3'].includes(sid)?{on:true,mode:'print',es:{id:'e1',name:'12월 모의'}}:null);L.setState({status:L.state.status||''});}"""
STUB = """(rows)=>{const J=window.__hisHk,L=window.__L;if(!window.__G0)window.__G0=J.get;J.get=(rows===1)?window.__G0:()=>rows;L._hkC=null;L.setState({hkV:Math.random()});}"""


def s8(b, port):
    """독립 검수에서 나온 것(12-21) — 줄 · 묻는 간격"""
    s = Srv(); p = boot(b, port, s)
    def put(rows):
        p.evaluate(STUB, rows); p.wait_for_timeout(250); return rowmap(p)
    old = [dict(x, dk='2026-12-15') for x in ROWS]
    put(old); ck('앞 일지 날(dk)이 다른 줄은 버림', p.evaluate(NMARK) == 0, p.evaluate(NMARK))
    r = put(old + ROWS); ck('다른 날 줄이 섞여 와도 바로 앞 일지 것만', get(r, 's1', G)['tm'] == '12.20 19:20 – 19:58' and p.evaluate(CHIP) == '학생 표시 완료 2 · 진행 중 5', [r['s1'], p.evaluate(CHIP)])
    T = lambda **o: put([dict(row('s1', '김자민', G), **o)])
    for nm, o in (('완료가 읽히지 않는 글', dict(s=k(20, '10:00'), e='엉뚱')), ('시작이 숫자', dict(s=5)), ('완료가 시작보다 앞', dict(s=k(20, '10:00'), e=k(19, '10:00')))):
        T(**o); ck('깨진 시각(%s) = 표시 없음' % nm, p.evaluate(NMARK) == 0, p.evaluate(ROWSJS)[:1])
    r = T(s='2026-12-20T12:04:05+00:00', e='2026-12-20T12:04:50+00:00'); ck('시작과 완료가 같은 분 = «12.20 21:04 완료»', get(r, 's1', G)['tm'] == '12.20 21:04 완료', r['s1'])
    x, y = row('s1', '옛이름', G, k(20, '19:20')), row('s1', '김자민', G, k(20, '19:00'), k(20, '19:58'))
    a = [get(put(v), 's1', G)['pl'] for v in ([x, y], [y, x])]; ck('같은 줄이 둘이면 차례와 상관없이 완료가 있는 쪽', a == ['학생 완료'] * 2, a)
    put(1)
    p.evaluate("()=>{const e=document.querySelector('[data-bulk-sid=\"s1\"] [data-hk-pill]');e.scrollIntoView({block:'center'});document.activeElement.blur();}"); p.wait_for_timeout(200)
    q = p.evaluate("()=>{const r=document.querySelector('[data-bulk-sid=\"s1\"] [data-hk-pill]').getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2];}"); p.mouse.click(*q)
    ck('알약 자리를 눌러도 그 글 칸에 초점 · 칸에 시간 설명(title)', p.evaluate("()=>{const e=document.activeElement,t=e.closest('[title]');return [e.value,t&&t.title];}") == [G, '학생이 히즈클래스에서 누름 · 12.20 19:20 – 19:58'])
    put([row('s1', '김자민', V, k(20, '20:00'), k(20, '20:30')), row('s1', '김자민', '숙어 외우기', k(20, '21:00'))]); x = p.evaluate(XJS)['s1']
    ck('상태가 섞이면 진행 중인 줄이 맨 앞(알약 «학생 진행 중») · title 은 전체 그대로', (x['t'], x['m'], x['p']) == ('숙어 외우기', '외 1', '학생 진행 중') and V + ' (학생 완료' in x['tip'], x)
    # 짝 없는 표시가 여럿 · 긴 글
    lg = '영단어 숙어 어휘 ' + '하나 둘 셋 ' * 14 + '외우기'
    put([row('s1', '김자민', V, k(20, '20:00')), row('s1', '김자민', lg, None, k(20, '21:00'))])
    for w in (1500, 1280, 1024, 390):
        p.set_viewport_size({'width': w, 'height': 900}); p.wait_for_timeout(350); x = p.evaluate(XJS)['s1']
        ck('폭 %d: 짝 없는 표시 둘 = 첫 것 + «외 1» · 단추와 안 겹침' % w, (x['t'], x['m'], x['p'], x['ok']) == (V, '외 1', '학생 진행 중', True) and '학생 완료 · 12.20 21:00 완료' in x['tip'], x)
        put([row('s1', '김자민', lg.strip(), None, k(20, '21:00'))]); x = p.evaluate(XJS)['s1']
        ck('폭 %d: 긴 글은 …로 줄고 알약은 남음' % w, x['cut'] and x['ok'] and x['p'] == '학생 완료', x)
        if A.shots:
            p.locator('[data-bulk-sid="s1"]').screenshot(path=os.path.join(A.shots, 'x%d_long.png' % w))
        put([row('s1', '김자민', V, k(20, '20:00')), row('s1', '김자민', lg, None, k(20, '21:00'))])
        if A.shots:
            p.locator('[data-bulk-sid="s1"]').screenshot(path=os.path.join(A.shots, 'x%d.png' % w))
    p.set_viewport_size({'width': 1500, 'height': 1000}); put(1)
    # 확정한 기록 = 크림 없음
    c0 = get(rowmap(p), 's1', W)['bg']; p.evaluate("()=>window.__L.saveBulk(false)"); p.wait_for_timeout(1000); c1 = get(rowmap(p), 's1', W)['bg']
    p.evaluate("()=>window.__L.confirmMileage()"); p.wait_for_timeout(600); z = get(rowmap(p), 's1', W)
    ck('확정 앞(저장만 함) = 크림 · 적립 확정한 기록 = 보통 바탕(알약은 그대로)', [c0, c1, z['bg'], z['pl']] == [CREAM, CREAM, WHITE, '학생 진행 중'], [c0, c1, z])
    ck('오류 0(검수 줄)', not p.errs, p.errs); p.context.close()
    s = Srv(); s.mode = 'big'; p = boot(b, port, s)
    n = p.evaluate("()=>(window.__hisHk.get('C1|2026-12-22')||[]).length"); ck('서버 답이 2,500줄이어도 2,000줄까지만 받음 · 앞줄 표시는 그대로', n == 2000 and p.evaluate(NMARK) > 0, n); p.context.close()
    # 묻는 간격
    for mode, cap, nm in (('on', 3, '켜짐'), ('500', 2, '실패가 이어짐'), ('off', 1, '꺼짐'), ('404', 1, '함수 없음')):
        s = Srv(); s.mode = mode; p = boot(b, port, s)
        for _ in range(25):
            p.clock.run_for(6000); p.evaluate(FOCUS); p.evaluate("()=>document.dispatchEvent(new Event('visibilitychange'))"); p.wait_for_timeout(30)
        n = len(s.calls); ck('6초마다 창에 25번 돌아와도(2분 반) %s = 물음 %d번 이하' % (nm, cap), 1 <= n <= cap, n)
        if mode == 'off':
            s.mode = 'on'; p.clock.run_for(480000); p.evaluate(FOCUS); p.wait_for_timeout(500)
            ck('꺼짐 답 뒤 10분이 지나면 다시 물어 켜짐을 앎', len(s.calls) == 2 and p.evaluate(NMARK) > 0, len(s.calls))
        p.context.close()


def s9(b, port):
    """켜짐/꺼짐에 막대 단추 · 막대 높이 · 카드 자리가 같은가 (오답 단추 있을 때/없을 때 · 저장 전/확정 뒤)"""
    for grp in ((1500, 1366, 1280, 1100, 1024), (900, 820, 768, 390)):
        s = Srv(); p = boot(b, port, s, w=grp[0], h=900)
        for st in ('저장 전', '저장 전 · 오답 단추', '확정 뒤 · 오답 단추'):
            if '오답' in st:
                p.evaluate(WQ)
            if '확정' in st:
                p.evaluate("()=>window.__L.saveBulk(false)"); p.wait_for_timeout(1000); p.evaluate("()=>window.__L.confirmMileage()")
            for w in grp:
                p.set_viewport_size({'width': w, 'height': 900}); p.evaluate(STUB, 1); p.wait_for_timeout(350)
                on = p.evaluate(BARS); c = p.evaluate(BAR)
                if A.shots and '오답' in st:
                    p.evaluate("()=>window.scrollTo(0,0)"); p.screenshot(path=os.path.join(A.shots, 'bar_%d_%s.png' % (w, '2' if '확정' in st else '1')), clip={'x': 0, 'y': 0, 'width': w, 'height': min(900, 420 if w > 900 else 620)})
                p.evaluate(STUB, None); p.wait_for_timeout(350); off = p.evaluate(BARS)
                ck('폭 %d · %s: 막대 단추 %d개 · 높이 · 카드 자리 · 카드 높이가 꺼짐과 같음 (알약 %s)' % (w, st, len(on['b']), c['at'] or '숨김(상태 글과 겹침)'), on == off and c['in'] and (c['n'] == 1 or (w <= 900 and '확정' in st)), [on, off, c])
                if '오답' in st and w > 900:
                    ck('폭 %d · %s: 오답 단추가 보임' % (w, st), any('오답' in x[0] for x in on['b']) == any('오답' in x[0] for x in off['b']) and (w != 1280 or '확정' in st or any('오답' in x[0] for x in on['b'])), on)
        ck('오류 0(막대 %d~%d)' % (grp[0], grp[-1]), not p.errs, p.errs); p.context.close()


GROW = """()=>{const L=window.__L,d=JSON.parse(JSON.stringify(L.state.data)),base=d.records[0];
 for(let i=0;i<20000;i++){const day=String(1+(i%28)).padStart(2,'0'),mo=String(3+(i%8)).padStart(2,'0');d.records.push(Object.assign({},base,{id:'x'+i,classId:(i%40===0)?'C1':'Z'+(i%30),studentId:(i%40===0)?('s'+(1+(i%10))):('z'+(i%300)),date:'2026.'+mo+'.'+day}));}
 L.persist(d);L.setState({data:d});return d.records.length;}"""
MEAS = """()=>{const L=window.__L,f=L.loadDraft;let n=0;L.loadDraft=function(){n++;return f.apply(this,arguments);};L.renderVals();const c=n;L.loadDraft=f;const a=[];for(let i=0;i<30;i++){const t=performance.now();L.renderVals();a.push(performance.now()-t);}a.sort((x,y)=>x-y);return [c,a[15]];}"""


def s10(b, port):
    s = Srv(); p = boot(b, port, s); n = p.evaluate(GROW); p.wait_for_timeout(1500); on, off = [], []
    for _ in range(5):
        p.evaluate(STUB, 1); p.wait_for_timeout(250); on.append(p.evaluate(MEAS)); p.evaluate(STUB, None); p.wait_for_timeout(250); off.append(p.evaluate(MEAS))
    m = lambda a: sorted(x[1] for x in a)[2]
    ck('기록 %d줄: 그릴 때 loadDraft 부름 수가 켜짐 = 꺼짐(%d번) · 그리기 켜짐 %.1fms ↔ 꺼짐 %.1fms' % (n, on[0][0], m(on), m(off)), on[0][0] == off[0][0] and m(on) < m(off) + 5, [on, off]); p.context.close()


def run():
    port = serve(ROOT); bport = serve(A.base) if A.base else None
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        try:
            for n, f in (('1', s1), ('2', s2), ('3', s3), ('4', s4), ('5', s5), ('7', s7), ('8', s8), ('9', s9), ('10', s10)):
                if n in ONLY:
                    f(b, port)
            if '6' in ONLY and bport:
                s6(b, port, bport)
        finally:
            b.close()
    print('\n%s — %d개 중 실패 %d개' % ('통과' if all(R) else '실패', len(R), R.count(False)))
    return 0 if all(R) else 1


if __name__ == '__main__':
    sys.exit(run())
