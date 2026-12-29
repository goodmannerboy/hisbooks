# -*- coding: utf-8 -*-
"""
히즈클래스 공지 올리기 검사 (his-notice) — JN2(12-08 · §8-JN2)
------------------------------------------------------------
«반 공지 카드» 창의 «누구에게 · 종류 · 히즈클래스에 올리기 · 올린 공지»를 가짜 서버로 본다.

클라우드는 흉내만 낸다 — supabase.co 로 가는 요청은 전부 이 파일이 가로채
lec_notice_list · put · del · reads 는 가짜 답을 주고, 나머지는 401 로 돌려보낸다(실제 서버에 아무것도 안 보냄).
가짜 학생 이름(김가람 · 박나래 · 자민)만 쓴다.

사용법
    py _check/his-notice.py                     # 검사(바탕 = git 955dafe 의 index.html)
    py _check/his-notice.py --base <index.html>  # 바탕 파일을 직접 줌
    py _check/his-notice.py --shots <폴더>       # 검사 + 창 그림(1280 · 360)을 그 폴더에
    py _check/his-notice.py --quick              # 15초 걸리는 «답 없음» 시험을 건너뜀
"""
import io, os, re, sys, json, time, threading, functools, subprocess, http.server, socketserver, datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace', line_buffering=True)
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BASE_REV = 'a1a0914'   # 1차 선생님 앱 3판(+ 바탕 흠) — 2판(12-08)부터


def _arg(k):
    if k in sys.argv:
        i = sys.argv.index(k)
        if i + 1 < len(sys.argv):
            return sys.argv[i + 1]
    return None


SHOTS = _arg('--shots')
QUICK = '--quick' in sys.argv
if _arg('--base'):
    BASE_BYTES = open(_arg('--base'), 'rb').read()
else:
    BASE_BYTES = subprocess.run(['git', '-C', ROOT, 'show', BASE_REV + ':index.html'], capture_output=True, check=True).stdout

from playwright.sync_api import sync_playwright
from PIL import Image, ImageChops


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        if self.path.split('?')[0] == '/index.base.html':
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', str(len(BASE_BYTES)))
            self.end_headers()
            self.wfile.write(BASE_BYTES)
            return
        return super().do_GET()


FIBER = '''() => { const seen=new Set();
  const walk=(n,d)=>{ if(!n||d>500||seen.has(n))return null; seen.add(n);
    const s=n.stateNode; if(s&&s.constructor&&s.constructor.name==="StreamableComponent"&&s.logic)return s.logic;
    return walk(n.child,d+1)||walk(n.sibling,d+1); };
  for(const el of document.querySelectorAll("*")){ const k=Object.keys(el).find(x=>x.startsWith("__reactFiber")); if(!k)continue;
    let f=el[k]; while(f.return)f=f.return; const L=walk(f,0); if(L){window.__L=L;return true;} } return false; }'''

SEED = r"""()=>{
  const L=window.__L; const td=L.today();
  const d=JSON.parse(JSON.stringify(L.state.data));
  d.staff={}; d.notices={}; d.reports=[]; d.records=[]; d.exams=[]; d.monthlyComments={}; d.examNotes={};
  d.checkins={}; d.noShowExcused={}; d.sessions={}; d.mkup={}; d.closedDays={}; d.sent={}; d.capSent={};
  d.leftStudents=[]; d.deletedStudents=[]; d.counsels=[]; d.alertBlock={}; d.examSets=[]; d.bulkDrafts={};
  const sch={days:['월','수','금'], times:{'월':{start:'18:00',end:'20:00'},'수':{start:'18:00',end:'20:00'},'금':{start:'18:00',end:'20:00'}}, start:'18:00', end:'20:00'};
  const S=(id,nm)=>({id:id,name:nm,registeredAt:'2025.03.02',school:'가상고',intake:{parentContact:'010-0000-'+id.slice(1).padStart(4,'0')}});
  d.classes=[
    {id:'C1',name:'가상 A반',owner:'관리자',schedule:sch,students:[S('s1','김가람'),S('s2','박나래')]},
    {id:'C2',name:'가상 B반',owner:'관리자',schedule:sch,students:[S('s3','자민')]}
  ];
  L.setState({data:d, currentUser:'관리자', schedTeacher:'', activeClassId:'C1', boardFilter:'all', view:'home', nc:null, ncOpen:false});
  L.persist(d);
  const g=document.getElementById('cloud-gate'); if(g)g.remove();
  try{localStorage.setItem('his-fix932','1');}catch(e){}
  return {today:td};
}"""

# 저장 길 셈(persist · _persistSoon · setState({data}))
COUNT = r"""()=>{ const L=window.__L; if (window.__cnt) return 1; window.__cnt={persist:0, soon:0, data:0};
  const p=L.persist; L.persist=function(){ window.__cnt.persist++; return p.apply(L, arguments); };
  const q=L._persistSoon; if (q) L._persistSoon=function(){ window.__cnt.soon++; return q.apply(L, arguments); };
  const ss=L.setState; L.setState=function(a, cb){ let f=a;
    if (typeof a==='function') { f=function(s, pp){ const r=a(s, pp); if (r && Object.prototype.hasOwnProperty.call(r,'data')) window.__cnt.data++; return r; }; }
    else if (a && Object.prototype.hasOwnProperty.call(a,'data')) window.__cnt.data++;
    return ss.call(L, f, cb); };
  return 1; }"""

CL2 = [['C1', '가상 A반'], ['C2', '가상 B반']]
RO_T = [['h', ['C1']], ['h', ['C1']], ['m', ['C2']], ['', ['C2']], ['mh', ['C1', 'C2']]]
CL_A = CL2 + [['C3', '가상 C반']]
RO_A = RO_T + [['e', ['C3']], ['e', ['C3']]]
AT0 = '2026-12-08T09:12:44.120Z'


def now_iso():
    return datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.') + '%03dZ' % (datetime.datetime.now().microsecond // 1000)


def base_items():
    return [
        {'id': 'n-1', 'kind': 'must', 'title': '12월 24일(목) 휴원', 'body': '이날 수업은 12월 26일(토) 같은 시간에 보강합니다.',
         'rows': [['대상', '가상 A반'], ['보강', '12.26(토) 18:00']], 'scope': 'cls', 'lv': [], 'cls': ['C1'], 'to': '가상 A반',
         'by': 'Joey', 'mine': True, 'at': AT0, 'up': AT0, 'ed': 0, 'n': 12, 'r': 9, 'push': 'sent'},
        {'id': 'n-2', 'kind': 'news', 'title': '겨울 방학 특강 안내', 'body': '1월 5일부터 열려요.', 'rows': [], 'scope': 'cls', 'lv': [],
         'cls': ['C1', 'C2'], 'to': '가상 A반 외 1', 'by': 'Joey', 'mine': True, 'at': AT0, 'up': AT0, 'ed': 1, 'n': 5, 'r': None, 'push': None},
        {'id': 'n-3', 'kind': 'info', 'title': '옛 반 공지', 'body': '', 'rows': [], 'scope': 'cls', 'lv': [], 'cls': ['C9'],
         'to': '(없어진 반)', 'by': 'Joey', 'mine': True, 'at': AT0, 'up': AT0, 'ed': 0, 'n': 0, 'r': None, 'push': 'wait'},
    ]


class Mock:
    def __init__(self, shape='teacher'):
        self.shape = shape          # teacher · admin · admin15 · teacher0 · 404 · off
        self.push = True
        self.put_mode = 'ok'        # ok · abort_saved · abort · hang_saved · dup · perm · many · gone · auth · off · bad · fail
        self.fail_lists = 0         # 다음 list 를 n번 끊음
        self.skew = 0               # 새 공지 at · up 을 n초 옮김(PC 시계와 다른 서버 시각)
        self.hold_list = False      # list 답을 붙잡아 둠(release 로 보냄)
        self.held = []
        self.items = base_items()
        self.lists = 0
        self.puts = []
        self.dels = []
        self.reads = []
        self.other = []
        self.k = 10
        self.hung = []

    def ro(self):
        return RO_A if self.shape.startswith('admin') else RO_T

    def count(self, p):
        n = 0
        for lv, cs in self.ro():
            if p.get('scope') == 'all':
                n += 1
            elif p.get('scope') == 'lv' and any(x in lv for x in p.get('lv') or []):
                n += 1
            elif p.get('scope') == 'cls' and any(c in cs for c in p.get('cls') or []):
                n += 1
        return n

    def release(self):
        h, self.held = self.held, []
        for r, obj in h:
            self.j(r, obj)

    def j(self, r, obj, status=200):
        return r.fulfill(status=status, content_type='application/json', body=json.dumps(obj, ensure_ascii=False))

    def route(self, r):
        u = r.request.url
        if 'supabase.co' not in u:
            return r.continue_()
        p = u.split('?')[0]
        try:
            body = json.loads(r.request.post_data or '{}')
        except Exception:
            body = {}
        if '/rpc/lec_notice_' in p and self.shape == '404':
            if p.endswith('/rpc/lec_notice_list'):
                self.lists += 1
            return self.j(r, {'code': 'PGRST202', 'message': 'Could not find the function public.lec_notice_list in the schema cache', 'details': None, 'hint': None}, 404)
        if p.endswith('/rpc/lec_notice_list'):
            self.lists += 1
            if self.fail_lists > 0:
                self.fail_lists -= 1
                return r.abort('failed')
            if self.shape == 'off':
                return self.j(r, {'ok': False, 'err': 'off'})
            if self.shape == 'admin15':
                cl = [['K%02d' % i, '가상 %02d반 고등 심화' % i] for i in range(1, 16)]
                obj = {'ok': True, 'v': 1, 'admin': True, 'name': '관리자', 'push': self.push, 'cl': cl, 'ro': [['h', ['K01']]], 'items': self.items}
            else:
                adm = self.shape.startswith('admin')
                cl = CL_A if adm else ([] if self.shape == 'teacher0' else CL2)
                obj = {'ok': True, 'v': 1, 'admin': adm, 'name': ('관리자' if adm else 'Joey'), 'push': self.push, 'cl': cl, 'ro': self.ro(), 'items': self.items}
            if self.hold_list:
                self.held.append((r, json.loads(json.dumps(obj))))
                return None
            return self.j(r, obj)
        if p.endswith('/rpc/lec_notice_put'):
            pp = body.get('p') or {}
            self.puts.append({'body': body, 'mode': self.put_mode, 't': time.time()})
            m = self.put_mode
            if m in ('perm', 'many', 'gone', 'auth', 'off', 'bad', 'fail'):
                return self.j(r, {'ok': False, 'err': m})
            if m == 'abort':
                return r.abort('failed')
            if m == 'dup':   # 서버(SQL 4판)가 10분 안 같은 글을 알아봄 → 새로 넣지 않고 그 공지를 돌려줌
                return self.j(r, {'ok': True, 'id': 'n-1', 'n': self.count(pp), 'at': AT0, 'push': 1, 'dup': True})
            nid = pp.get('id')
            t = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(seconds=self.skew)).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'
            if nid:
                it = next((x for x in self.items if x['id'] == nid), None)
                if it:
                    it.update({'title': pp.get('title'), 'body': pp.get('body'), 'rows': pp.get('rows'), 'scope': pp.get('scope'), 'lv': pp.get('lv'), 'cls': pp.get('cls'), 'up': t, 'ed': 1})
            else:
                self.k += 1
                nid = 'n-%d' % self.k
                must = pp.get('kind') == 'must'
                self.items.insert(0, {'id': nid, 'kind': pp.get('kind'), 'title': pp.get('title'), 'body': pp.get('body'), 'rows': pp.get('rows'),
                                      'scope': pp.get('scope'), 'lv': pp.get('lv'), 'cls': pp.get('cls'), 'to': '대상', 'by': 'Joey', 'mine': True,
                                      'at': t, 'up': t, 'ed': 0, 'n': self.count(pp), 'r': (0 if must else None),
                                      'push': ('wait' if (self.push and pp.get('kind') != 'news') else None)})
            if m == 'abort_saved':
                return r.abort('failed')
            if m == 'hang_saved':
                self.hung.append(r)   # 답 없음(멈춘 요청) — 끝날 때 끊음
                return None
            return self.j(r, {'ok': True, 'id': nid, 'n': self.count(pp), 'at': t, 'push': 1})
        if p.endswith('/rpc/lec_notice_del'):
            self.dels.append(body)
            self.items = [x for x in self.items if x['id'] != body.get('p_id')]
            return self.j(r, {'ok': True})
        if p.endswith('/rpc/lec_notice_reads'):
            self.reads.append(body)
            return self.j(r, {'ok': True, 'n': 12, 'r': 9, 'no': [['김가람', '가상 A반'], ['박나래', '가상 A반'], ['자민', '가상 A반']]})
        self.other.append((r.request.method, p.split('supabase.co')[-1]))
        return r.fulfill(status=401, content_type='application/json', body='{"message":"no session (mock)"}')


def open_app(br, port, mock, page='index.html', vw=1280, vh=900):
    ctx = br.new_context(viewport={'width': vw, 'height': vh}, timezone_id='Asia/Seoul', locale='ko-KR')
    try:
        ctx.grant_permissions(['clipboard-read', 'clipboard-write'], origin='http://127.0.0.1:%d' % port)
    except Exception:
        pass
    ctx.route('**/*', mock.route)
    pg = ctx.new_page()
    pg._errs = []
    pg._dlg = []
    pg._accept = True
    pg.on('pageerror', lambda e: pg._errs.append(str(e)))
    pg._fail = []
    pg.on('requestfailed', lambda q: pg._fail.append((q.url.split('?')[0].split('/')[-1], q.failure)))

    def on_dlg(d):
        pg._dlg.append(d.message)
        if pg._accept:
            d.accept()
        else:
            d.dismiss()
    pg.on('dialog', on_dlg)
    pg.goto('http://127.0.0.1:%d/%s' % (port, page), wait_until='networkidle')
    pg.wait_for_timeout(2400)
    for _ in range(15):
        if pg.evaluate(FIBER) and pg.evaluate("()=>!!(window.__L.state&&window.__L.state.data)"):
            break
        pg.wait_for_timeout(600)
    info = pg.evaluate(SEED)
    pg.wait_for_timeout(700)
    pg.evaluate(COUNT)
    return ctx, pg, info


def open_nc(pg, wait=900):
    pg.evaluate("()=>{ const L=window.__L; L.setState((s2)=>({ bulkToolsOpen:false, ncOpen:true, nc:(s2.nc || L._ncDef()) })); }")
    pg.wait_for_timeout(wait)


def close_nc(pg):
    pg.evaluate("()=>{ const b=[...document.querySelectorAll('[data-nc-modal] button')].find((x)=>(x.innerText||'').trim()==='닫기'); if(b) b.click(); }")
    pg.wait_for_timeout(500)


def nt_dom(pg):
    return pg.evaluate("()=>document.querySelectorAll('[class^=nt-],[class*=\" nt-\"],[data-nt],[data-nt-chip],[data-nt-id]').length")


def chips(pg):
    return pg.evaluate("()=>[...document.querySelectorAll('[data-nt-chip]')].map((b)=>[b.getAttribute('data-nt-chip'), (b.innerText||'').trim(), b.getAttribute('data-on'), b.getAttribute('data-lk')])")


def chip(pg, key, cid=None):
    sel = '[data-nt-chip=%s]' % key if not cid else '[data-nt-chip=cls][data-nt-cid=%s]' % cid
    pg.evaluate("(s)=>{ const b=document.querySelector(s); if(b) b.click(); }", sel)
    pg.wait_for_timeout(250)


def hint(pg):
    return pg.evaluate("()=>{ const e=document.querySelector('[data-nt=hint]'); return e ? (e.innerText||'').trim() : null; }")


def msg(pg):
    return pg.evaluate("()=>{ const e=document.querySelector('[data-nt=msg]'); return e ? (e.innerText||'').trim() : ''; }")


def send(pg, wait=900):
    pg.evaluate("()=>{ const b=document.querySelector('[data-nt=send]'); if(b) b.click(); }")
    pg.wait_for_timeout(wait)


def rows(pg):
    return pg.evaluate("""()=>[...document.querySelectorAll('[data-nt-id]')].map((r)=>({id:r.getAttribute('data-nt-id'),
      k:(r.querySelector('.nt-kind')||{}).innerText, t:(r.querySelector('.nt-title')||{}).innerText, l2:(r.querySelector('.nt-r2')||{}).innerText,
      acts:[...r.querySelectorAll('[data-nt-act]')].map((b)=>b.getAttribute('data-nt-act')), rm:((r.querySelector('[data-nt=rowmsg]')||{}).innerText||'')}))""")


def act(pg, nid, a, wait=700):
    pg.evaluate("([i,a])=>{ const b=document.querySelector('[data-nt-id=\"'+i+'\"] [data-nt-act='+a+']'); if(b) b.click(); }", [nid, a])
    pg.wait_for_timeout(wait)


def typ(pg, sel, val):
    pg.fill(sel, val)
    pg.wait_for_timeout(350)


def cnt(pg):
    return pg.evaluate("()=>Object.assign({}, window.__cnt)")


def modal_html(pg):   # data-dc-tpl = 런타임이 매기는 틀 번호(덧댄 만큼 밀림) → 빼고 견줌
    return pg.evaluate("()=>{ const e=document.querySelector('[data-nc-modal]'); return e ? e.outerHTML.replace(/ data-scp=\"[^\"]*\"/g,'').replace(/ data-dc-tpl=\"[^\"]*\"/g,'').replace(/ data-cardfont=\"[^\"]*\"/g,'') : ''; }")


# v33.428(§8-286)부터 창 머리 · 단추 · 덮개 모양이 바탕(a1a0914)과 다름 → 창은 «글 · 칸 · 단추 차례»로, 그림은 카드(#noticecap)로 견줌
def modal_text(pg):
    return pg.evaluate("()=>{ const e=document.querySelector('[data-nc-modal]'); if(!e) return ''; return JSON.stringify([...e.querySelectorAll('button,input,textarea,label')].map((x)=>[x.tagName,(x.innerText||'').trim(),x.getAttribute('placeholder')||'',x.value||'']))+'|'+e.innerText.replace(/\\s+/g,' ').trim(); }")


# v33.456(§8-333) 공지 카드가 새 모양이 됨 → 바탕의 카드가 옛 모양이면 그림 대신 «카드 밖의 글 · 칸 · 단추»만 견줌(카드 글자는 his-card3d.py 가 봄)
def out_text(pg):
    return pg.evaluate("()=>{ const e=document.querySelector('[data-nc-modal]'); if(!e) return ''; const c=e.cloneNode(true); const k=c.querySelector('#noticecap'); if(k) k.remove(); return JSON.stringify([...e.querySelectorAll('button,input,textarea,label')].map((x)=>[x.tagName,(x.innerText||'').trim(),x.getAttribute('placeholder')||'',x.value||'']))+'|'+c.textContent.replace(/\\s+/g,' ').trim(); }")


def is_new(pg):
    return pg.evaluate("()=>{ const c=document.querySelector('#noticecap'); return !!(c && c.hasAttribute('data-k3w')); }")


def card_shot(pg, path):
    pg.query_selector('#noticecap').screenshot(path=path, animations='disabled', caret='hide')
    return Image.open(path).convert('RGB')


# 카드 뒤(둥근 모서리 밖)는 덮개든 종이색 창이든 한 색으로 — 카드 그림만 견주게
SOLID = "()=>{ const s=document.createElement('style'); s.textContent='[data-nc-modal]{background:#00140d !important;}'; document.head.appendChild(s); for(let e=(document.querySelector('#noticecap')||{}).parentElement; e&&e!==document.body; e=e.parentElement) e.style.setProperty('background','#00140d','important'); }"


# v33.427(§8-285)부터 앱 화면 글꼴이 바탕(a1a0914)과 다름 → 창 그림을 견줄 때만 두 쪽을 같은 글꼴로
ONEFONT = "()=>{ const s=document.createElement('style'); s.textContent='[data-nc-modal],[data-nc-modal] *{font-family:\"Malgun Gothic\",sans-serif !important;}'; document.head.appendChild(s); }"


def shot(pg, path):
    pg.screenshot(path=path, animations='disabled', caret='hide')
    return Image.open(path).convert('RGB')


def pixdiff(a, b, tol=0):   # tol = 둥근 모서리 테두리의 섞임(255 가운데 4쯤)은 봐줌
    if a.size != b.size:
        return -1
    bb = ImageChops.difference(a, b).getbbox()
    if not bb:
        return 0
    d = ImageChops.difference(a, b).convert('L').point(lambda x: 255 if x > tol else 0)
    return sum(1 for v in d.getdata() if v)


def overflow(pg):
    return pg.evaluate("""()=>{ const W=document.documentElement.clientWidth; const m=document.querySelector('[data-nc-modal]'); if(!m) return {err:'no modal'};
      const over=[...m.querySelectorAll('[class^=nt-],[data-nt],[data-nt-chip],[data-nt-id] *,button,input,textarea,label')].filter((e)=>{ const r=e.getBoundingClientRect(); return r.width>0 && (r.right>W+0.5 || r.left<-0.5); }).length;
      const bs=[...m.querySelectorAll('.nt-chip,.nt-link,[data-nt=send]')].map((e)=>e.getBoundingClientRect()).filter((r)=>r.width>0);
      let ov=0; for(let i=0;i<bs.length;i++) for(let j=i+1;j<bs.length;j++){ const a=bs[i], b=bs[j]; if(a.left<b.right-0.5 && b.left<a.right-0.5 && a.top<b.bottom-0.5 && b.top<a.bottom-0.5) ov++; }
      const tops=new Set([...m.querySelectorAll('[data-nt-chip=cls]')].map((e)=>Math.round(e.getBoundingClientRect().top)));
      const ch=[...m.querySelectorAll('.nt-chip')].map((e)=>Math.round(e.getBoundingClientRect().height));
      const ln=[...m.querySelectorAll('.nt-link')].map((e)=>Math.round(e.getBoundingClientRect().height));
      const hit=(e, dy)=>{ e.scrollIntoView({block:'center'}); const r=e.getBoundingClientRect(); const x=document.elementFromPoint(r.left+r.width/2, r.top-dy); return !!(x && (x===e || e.contains(x))); };
      const c0=m.querySelector('[data-nt-chip=cls]'), l0=m.querySelector('.nt-link');
      const hc=[...m.querySelectorAll('.nt-chip')].map((e)=>{ const r=e.getBoundingClientRect(); return [r.left-4, r.top-4, r.right+4, r.bottom+4]; });
      let hov=0; for(let i=0;i<hc.length;i++) for(let j=i+1;j<hc.length;j++){ const a=hc[i], b=hc[j]; if(a[0]<b[2]-0.5 && b[0]<a[2]-0.5 && a[1]<b[3]-0.5 && b[1]<a[3]-0.5) hov++; }
      return {over:over, overlap:ov, chipRows:tops.size, scrollW:m.scrollWidth-m.clientWidth, chipH:[Math.min(...ch), Math.max(...ch)], linkH:(ln.length?[Math.min(...ln), Math.max(...ln)]:[]),
        hitChip3:(c0?hit(c0,3):null), hitLink5:(l0?hit(l0,5):null), hitOverlap:hov }; }""")


def run():
    Handler = functools.partial(Quiet, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), Handler)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    res = []
    if SHOTS:
        os.makedirs(SHOTS, exist_ok=True)

    def ck(no, name, ok, extra=''):
        res.append((no, name, bool(ok)))
        print('  %s [%s] %s%s' % ('OK ' if ok else '실패', no, name, (' — ' + str(extra)) if extra != '' else ''))

    def sp(name):
        if SHOTS:
            return os.path.join(SHOTS, name)
        import tempfile
        return os.path.join(tempfile.gettempdir(), 'his-notice-' + name)

    print('=' * 62)
    print(' 히즈클래스 공지 올리기 검사 (가짜 서버 · 바탕 %s)' % ('파일' if _arg('--base') else BASE_REV))
    print('=' * 62)
    with sync_playwright() as p:
        br = p.chromium.launch(args=['--disable-audio-output'])

        # ── 1. 404 · off · 반 0개 → 묶음 DOM 0 · 카드 그림은 바탕과 픽셀 차 0 ──
        for vw, vh in ((1280, 900), (360, 780)):
            M = Mock('404')
            Mb = Mock('404')
            ca, a, _ = open_app(br, port, M, vw=vw, vh=vh)
            cb, b, _ = open_app(br, port, Mb, page='index.base.html', vw=vw, vh=vh)
            open_nc(a)
            open_nc(b)
            for x in (a, b):
                x.evaluate(SOLID)
                x.evaluate(ONEFONT)
                x.wait_for_timeout(200)
            d1 = pixdiff(card_shot(a, sp('404_%d_new.png' % vw)), card_shot(b, sp('404_%d_base.png' % vw)), 5)
            same_txt = modal_text(a) == modal_text(b)
            ND = is_new(a) and not is_new(b)
            if ND:
                d1 = 0 if a.evaluate("()=>document.querySelector('#noticecap').getBoundingClientRect().width") == b.evaluate("()=>document.querySelector('#noticecap').getBoundingClientRect().width") else -1
                same_txt = out_text(a) == out_text(b)
            ck(1, '404 · %d: .nt DOM 0 · 카드 그림 바탕과 픽셀 차 0 · 창의 글 · 칸 · 단추 차례 같음 · list 1번' % vw,
               nt_dom(a) == 0 and d1 == 0 and same_txt and M.lists == 1, (nt_dom(a), d1, same_txt, M.lists))
            if vw == 1280:
                close_nc(a)
                open_nc(a)
                ck(1, '404 뒤 10분 안에 다시 열면 서버를 부르지 않음(두드림 없음)', M.lists == 1 and nt_dom(a) == 0, M.lists)
                ck(1, '404 · 화면 오류 0', not a._errs, a._errs[:2])
            ca.close()
            cb.close()
        for shape in ('off', 'teacher0'):
            M = Mock(shape)
            c, pg, _ = open_app(br, port, M)
            open_nc(pg)
            ck(1, '%s 꼴 → 묶음 DOM 0 · list 1번' % shape, nt_dom(pg) == 0 and M.lists == 1, (nt_dom(pg), M.lists))
            c.close()

        # ── 2 · 4 · 5 · 6 · 8 선생님 꼴 ──
        M = Mock('teacher')
        c, pg, info = open_app(br, port, M)
        open_nc(pg)
        ch = chips(pg)
        ck(2, '선생님 꼴: 반 칩 둘(서버 cl 차례) · «전체/초등/중등/고등» 없음',
           [x[1] for x in ch if x[0] == 'cls'] == ['가상 A반', '가상 B반'] and not [x for x in ch if x[0] in ('all', 'e', 'm', 'h')], ch)
        ck(2, '지금 연 반(C1)이 골라짐 · «안내»가 골라짐', [x[1] for x in ch if x[2] == '1'] == ['가상 A반', '안내'], ch)
        lbl = pg.evaluate("()=>[...document.querySelectorAll('[data-nc-modal] label')].map((l)=>l.innerText.trim())")
        note = pg.evaluate("()=>{ const e=document.querySelector('[data-nt=note]'); return e?e.innerText.trim():''; }")
        ck(2, '머리 «누구에게 · 종류 · 올린 공지» · ③ 안내 글자 그대로', lbl[:2] == ['누구에게', '종류'] and '올린 공지' in lbl and
           note == '미납 · 개별 성적 · 학생 이름이 든 글은 올리지 않아요. 그런 글은 그 가정에 따로 보내 주세요.', (lbl, note))
        ck(4, '받는 학생 수 · 안내 + C1 = 3', hint(pg) == '알림이 가요 · 받는 학생 3명', hint(pg))
        chip(pg, 'cls', 'C2')
        ck(4, 'C1 + C2 = 5(반 id 가 하나라도 겹치는 줄)', hint(pg) == '알림이 가요 · 받는 학생 5명', hint(pg))
        chip(pg, 'must')
        h1 = hint(pg)
        chip(pg, 'news')
        h2 = hint(pg)
        chip(pg, 'info')
        ck(4, '종류별 한 줄(꼭 확인 · 소식)', h1 == '알림이 가고, 열어 본 가정을 세요 · 받는 학생 5명' and h2 == '알림 없이 소식함에만 올라가요 · 받는 학생 5명', (h1, h2))
        chip(pg, 'cls', 'C1')
        chip(pg, 'cls', 'C2')
        ck(4, '고른 칩을 다시 누르면 풀림 → «누구에게 보낼지 골라 주세요»', hint(pg) == '누구에게 보낼지 골라 주세요', hint(pg))
        typ(pg, '[data-nc=title]', '1월 2일(금) 휴원')
        send(pg, 500)
        ck(4, '대상 없이 누름 → put 0 · «누구에게 보낼지 골라 주세요»', len(M.puts) == 0 and msg(pg) == '누구에게 보낼지 골라 주세요', (len(M.puts), msg(pg)))
        chip(pg, 'cls', 'C1')
        ck(4, '칩을 고르면 오류 글이 사라짐', msg(pg) == '', msg(pg))
        # 빈 제목
        typ(pg, '[data-nc=title]', '   ')
        send(pg, 400)
        foc = pg.evaluate("()=>document.activeElement && document.activeElement.getAttribute('data-nc')")
        ck(5, '제목이 빈칸이면 올리지 않고 제목 칸에 초점만(글 없음)', len(M.puts) == 0 and foc == 'title' and msg(pg) == '', (len(M.puts), foc, msg(pg)))
        typ(pg, '[data-nc=title]', '가' * 61)
        send(pg, 400)
        ck(5, '61자 → «제목은 60자 · 내용은 1000자까지예요» · put 0', len(M.puts) == 0 and msg(pg) == '제목은 60자 · 내용은 1000자까지예요', msg(pg))
        # 올리기 — 입력은 실제 타자(260ms 묶음 버퍼)로, 버퍼가 다 들어가기 전에 바로 누름
        pg.fill('[data-nc=title]', '1월 2일(금) 휴원')
        pg.fill('[data-nc=body]', '이날 수업은 1월 3일(토)에 보강합니다.')
        vs = pg.query_selector_all('[data-nc=v]')
        v0 = vs[0].input_value()   # 표 첫 줄 «대상»은 손대지 않음(창이 채운 기본값 그대로 — 2판 · 검수 2)
        vs[1].fill('')
        vs[2].fill('1월 3일(토) 18:00')
        ks = pg.query_selector_all('[data-nc=k]')
        ks[2].fill('')
        c0 = cnt(pg)
        other0 = len(M.other)
        send(pg, 1200)
        c1 = cnt(pg)
        exp = {'kind': 'info', 'title': '1월 2일(금) 휴원', 'body': '이날 수업은 1월 3일(토)에 보강합니다.',
               'rows': [['대상', '가상 A반'], ['·', '1월 3일(토) 18:00']], 'scope': 'cls', 'lv': [], 'cls': ['C1']}
        got = M.puts[-1]['body'] if M.puts else None
        ck(5, 'put 한 번 · 인자가 2-4 꼴과 글자까지 같음(date 없음 · 빈 표 줄 빠짐 · 이름 빈 줄 = 카드처럼 «·» · 기본 «대상» 줄 = 고른 그 반)',
           v0 == '가상 A반' and len(M.puts) == 1 and got == {'p': exp}, (v0, json.dumps(got, ensure_ascii=False)))
        ck(5, '올린 뒤 «✓ 히즈클래스에 올렸어요 · 3명» · 목록 다시 받음 · 쓴 글 그대로',
           msg(pg) == '✓ 히즈클래스에 올렸어요 · 3명' and M.lists == 2 and pg.input_value('[data-nc=title]') == '1월 2일(금) 휴원', (msg(pg), M.lists))
        ck(6, '올리는 동안 persist · _persistSoon · setState({data}) 0 · 저장 요청 0',
           c1 == c0 and len(M.other) == other0, (c0, c1, M.other[other0:]))
        typ(pg, '[data-nc=title]', '1월 2일(금) 휴원 ')
        pg.wait_for_timeout(300)
        ck(5, '제목을 고치면 상태 글이 사라짐', msg(pg) == '', msg(pg))
        # 실패 → 다시 받은 목록에 있으면 올린 것으로(두 번째 put 없음)
        M.put_mode = 'abort_saved'
        typ(pg, '[data-nc=title]', '끊겨도 한 번만')
        n0 = len(M.puts)
        send(pg, 1500)
        ck(8, '끊김(서버엔 들어감) → 목록 다시 받아 올린 것으로 봄 · put 한 번',
           len(M.puts) == n0 + 1 and msg(pg) == '✓ 히즈클래스에 올렸어요 · 3명', (len(M.puts) - n0, msg(pg)))
        M.put_mode = 'abort'
        typ(pg, '[data-nc=title]', '정말 끊김')
        send(pg, 1500)
        ck(8, '끊김(서버에 없음) → «못 올렸어요 · 다시 눌러 주세요» · 단추 다시 눌림', msg(pg) == '못 올렸어요 · 다시 눌러 주세요' and
           pg.evaluate("()=>document.querySelector('[data-nt=send]').innerText.trim()") == '히즈클래스에 올리기', msg(pg))
        for m, t in (('perm', '이 반에는 올릴 수 없어요'), ('many', '오늘은 더 올릴 수 없어요'), ('auth', '다시 로그인한 뒤 올려 주세요'),
                     ('off', '지금은 공지를 올릴 수 없어요'), ('bad', '보낼 수 없는 글이 있어요 · 제목 · 표 · 대상을 다시 확인해 주세요'),
                     ('fail', '못 올렸어요 · 다시 눌러 주세요')):
            M.put_mode = m
            send(pg, 700)
            ck(8, 'err %s → «%s»' % (m, t), msg(pg) == t, msg(pg))
        # 2판 · 검수 1: 올라갔는지 «모름»이면 다시 누르라고 하지 않음 · 다음 누름은 목록부터 → 두 번 올라가지 않음
        UNK = '올라갔는지 확인하지 못했어요 · 잠시 뒤 아래 «올린 공지»에 없을 때만 다시 올려 주세요'
        M.put_mode = 'abort_saved'
        M.fail_lists = 1
        typ(pg, '[data-nc=title]', '답도 목록도 끊김')
        n0 = len(M.puts)
        send(pg, 1500)
        ck(8, 'put 답 · 목록 둘 다 못 받음(서버엔 들어감) → «올라갔는지 확인하지 못했어요 …»', msg(pg) == UNK and len(M.puts) == n0 + 1, (msg(pg), len(M.puts) - n0))
        M.put_mode = 'ok'
        l0 = M.lists
        send(pg, 1200)
        same = len([x for x in M.items if x['title'] == '답도 목록도 끊김'])
        ck(8, '… 다시 누름 → 목록부터 봄 · 이미 있으니 put 안 함 · «✓ 이미 올라가 있어요» · 서버에 1건',
           len(M.puts) == n0 + 1 and M.lists > l0 and msg(pg) == '✓ 이미 올라가 있어요' and same == 1, (len(M.puts) - n0, msg(pg), same))
        M.put_mode = 'abort_saved'
        M.skew = -600
        typ(pg, '[data-nc=title]', '서버 시각이 10분 앞서도')
        n0 = len(M.puts)
        send(pg, 1500)
        ck(8, '답을 잃어도 시각이 아닌 내용으로 알아봄(서버 시각 −10분) → 올린 것 · put 한 번',
           len(M.puts) == n0 + 1 and msg(pg) == '✓ 히즈클래스에 올렸어요 · 3명', (len(M.puts) - n0, msg(pg)))
        M.skew = 0
        M.put_mode = 'dup'
        typ(pg, '[data-nc=title]', '서버가 같은 글을 알아봄')
        send(pg, 900)
        ck(8, '서버 답 dup:true → «✓ 이미 올라가 있어요»', msg(pg) == '✓ 이미 올라가 있어요', msg(pg))
        M.put_mode = 'ok'
        typ(pg, '[data-nc=title]', '한 번 더 눌러도 한 번')
        send(pg, 900)
        n0 = len(M.puts)
        m1 = msg(pg)
        send(pg, 700)
        ck(8, '올린 뒤 그대로 다시 누름 → put 0 · «✓ 이미 올라가 있어요»(글이 바뀌어 구별됨)',
           m1 == '✓ 히즈클래스에 올렸어요 · 3명' and len(M.puts) == n0 and msg(pg) == '✓ 이미 올라가 있어요', (m1, len(M.puts) - n0, msg(pg)))
        # 2판 · 검수 8 · 13: 표 이름 12자 · 값 60자 · 이모지 제목
        ks = pg.query_selector_all('[data-nc=k]')
        ks[2].fill('가' * 13)
        pg.wait_for_timeout(350)
        n0 = len(M.puts)
        send(pg, 500)
        ck(8, '표 이름 13자 → «표 이름은 12자 · 값은 60자까지예요» · put 0', len(M.puts) == n0 and msg(pg) == '표 이름은 12자 · 값은 60자까지예요', msg(pg))
        ks[2].fill('')
        pg.wait_for_timeout(350)
        typ(pg, '[data-nc=title]', '😀' * 40)
        send(pg, 900)
        ck(5, '이모지 40개 제목(글자 40 · JS 길이 80) → 막지 않고 올림', len(M.puts) == n0 + 1 and M.puts[-1]['body']['p']['title'] == '😀' * 40, msg(pg))
        # 연달아 두 반
        typ(pg, '[data-nc=title]', '두 반에 차례로')
        send(pg, 900)
        chip(pg, 'cls', 'C1')
        chip(pg, 'cls', 'C2')
        send(pg, 900)
        last2 = [x['body']['p']['cls'] for x in M.puts[-2:]]
        ck(8, '같은 창에서 연달아 두 반에 올림(쓴 글 그대로 · 대상만 바꿈)', last2 == [['C1'], ['C2']], last2)
        r2 = [x['body']['p']['rows'] for x in M.puts[-2:]]
        ck(5, '표 «대상 · 가상 A반» 줄은 A반 공지에만 · B반 공지에는 안 실림(카드는 그대로)',
           r2[0][:1] == [['대상', '가상 A반']] and not [r for r in r2[1] if r[0] == '대상'] and pg.query_selector_all('[data-nc=v]')[0].input_value() == '가상 A반', r2)
        # 다른 반에서 다시 열면: 카드 «대상»이 앞 반이면 반 칩을 미리 고르지 않음 · 새 카드면 그 반을 고름
        close_nc(pg)
        pg.evaluate("()=>window.__L.setState({activeClassId:'C2'})")
        pg.wait_for_timeout(200)
        open_nc(pg)
        ck(5, 'B반에서 다시 열었는데 카드 «대상»이 A반 → 반 칩 안 골라짐 · «누구에게 보낼지 골라 주세요»',
           [x[1] for x in chips(pg) if x[0] == 'cls' and x[2] == '1'] == [] and hint(pg) == '누구에게 보낼지 골라 주세요', (chips(pg), hint(pg)))
        close_nc(pg)
        pg.evaluate("()=>window.__L.setState({nc:null})")
        pg.wait_for_timeout(200)
        open_nc(pg)
        ck(5, '새 카드(대상 = B반)로 열면 B반이 골라짐', [x[1] for x in chips(pg) if x[0] == 'cls' and x[2] == '1'] == ['가상 B반'], chips(pg))
        # 이미지 복사 · PNG 저장은 언제나
        pg.evaluate("()=>{ const L=window.__L; window.__cap=[]; L.captureEl=function(){ window.__cap.push([].slice.call(arguments)); }; }")
        pg.evaluate("()=>{ document.querySelector('[data-cp-btn=notice]').click(); }")
        pg.wait_for_timeout(400)
        pg.evaluate("()=>{ const b=[...document.querySelectorAll('[data-nc-modal] button')].find((x)=>(x.innerText||'').trim()==='PNG 저장'); b.click(); }")
        pg.wait_for_timeout(400)
        cap = pg.evaluate("()=>window.__cap")
        ck(12, '이미지 복사 · PNG 저장이 지금처럼 captureEl(noticecap) 을 부름', len(cap) == 2 and cap[0][:2] == ['noticecap', 'copy'] and cap[1][:2] == ['noticecap', 'save'], cap)
        ck(6, '선생님 꼴 · 화면 오류 0', not pg._errs, pg._errs[:2])
        c.close()

        # ── 3 · 4 원장님 꼴 · 9 고치기 · 10 내리기 · 11 복사 · 7 전체 ──
        M = Mock('admin')
        M.items.append({'id': 'n-4', 'kind': 'info', 'title': '다른 선생님 공지', 'body': '', 'rows': [], 'scope': 'cls', 'lv': [], 'cls': ['C2'],
                        'to': '가상 B반', 'by': 'Dana', 'mine': False, 'at': AT0, 'up': AT0, 'ed': 0, 'n': 2, 'r': None, 'push': 'sent'})
        c, pg, info = open_app(br, port, M)
        open_nc(pg)
        ch = chips(pg)
        for _ in range(40):   # PC 가 바쁘면 서버 답(반 목록)이 늦게 옴 — 10초까지 기다림
            if ch:
                break
            pg.wait_for_timeout(250)
            ch = chips(pg)
        ck(3, '원장님 꼴: «전체 · 초등 · 중등 · 고등» + 모든 반(cl 차례)',
           [x[1] for x in ch][:7] == ['전체', '초등', '중등', '고등', '가상 A반', '가상 B반', '가상 C반'], [x[1] for x in ch])
        chip(pg, 'all')
        ch = chips(pg)
        ck(3, '«전체»를 누르면 나머지가 풀림', [x[1] for x in ch if x[2] == '1'] == ['전체', '안내'], ch)
        ck(4, '전체 = ro 줄 수 7', hint(pg) == '알림이 가요 · 받는 학생 7명', hint(pg))
        chip(pg, 'e')
        chip(pg, 'm')
        ch = chips(pg)
        ck(3, '학교급 둘 고름 가능 · «전체» 풀림', [x[1] for x in ch if x[2] == '1'] == ['초등', '중등', '안내'], ch)
        ck(4, '초등 + 중등 = 4 · 학교 빈칸 1명 덧붙임', hint(pg) == '알림이 가요 · 받는 학생 4명 · 학교 칸이 빈 1명은 빠져요', hint(pg))
        chip(pg, 'cls', 'C3')
        ck(4, '반 칩을 누르면 학교급이 풀림 · C3 = 2', [x[1] for x in chips(pg) if x[2] == '1'] == ['가상 C반', '안내'] and hint(pg) == '알림이 가요 · 받는 학생 2명', hint(pg))
        # 7. 전체 확인 창
        chip(pg, 'all')
        typ(pg, '[data-nc=title]', '전체 공지')
        pg._accept = False
        n0, d0 = len(M.puts), len(pg._dlg)
        send(pg, 600)
        ck(7, '전체: 확인 창 한 번(«전체 학생 7명에게 올릴까요?») · 취소면 put 0',
           len(pg._dlg) == d0 + 1 and pg._dlg[-1] == '전체 학생 7명에게 올릴까요?' and len(M.puts) == n0, (pg._dlg[d0:], len(M.puts) - n0))
        pg._accept = True
        send(pg, 900)
        ck(7, '확인하면 put 한 번 · scope all · lv · cls 빈 목록', len(M.puts) == n0 + 1 and M.puts[-1]['body']['p']['scope'] == 'all' and
           M.puts[-1]['body']['p']['lv'] == [] and M.puts[-1]['body']['p']['cls'] == [], M.puts[-1]['body'] if M.puts else None)
        ck(5, '전체 공지에는 카드의 «대상 · 가상 A반» 줄이 안 실림', M.puts[-1]['body']['p']['rows'] == [], M.puts[-1]['body']['p']['rows'])
        chip(pg, 'h')
        typ(pg, '[data-nc=title]', '고등 공지')
        send(pg, 800)
        ck(5, '학교급(고등) 공지에도 «대상» 줄이 안 실림', M.puts[-1]['body']['p']['scope'] == 'lv' and M.puts[-1]['body']['p']['rows'] == [], M.puts[-1]['body']['p'])
        chip(pg, 'cls', 'C1')
        typ(pg, '[data-nc=title]', '전체 공지')
        d0 = len(pg._dlg)
        send(pg, 800)
        ck(7, '반 공지는 확인 창 없음', len(pg._dlg) == d0, pg._dlg[d0:])
        ck(5, 'A반 하나 공지에는 «대상 · 가상 A반» 줄이 실림', M.puts[-1]['body']['p']['rows'] == [['대상', '가상 A반']], M.puts[-1]['body']['p']['rows'])
        # 목록 줄
        rs = rows(pg)
        r1 = next((x for x in rs if x['id'] == 'n-1'), {})
        r2 = next((x for x in rs if x['id'] == 'n-2'), {})
        r3 = next((x for x in rs if x['id'] == 'n-3'), {})
        r4 = next((x for x in rs if x['id'] == 'n-4'), {})
        ck(11, '다른 선생님 공지 줄 앞에 올린 사람 이름', r4.get('l2') == 'Dana · 가상 B반 · 12.8(화) · 알림 보냄', r4.get('l2'))
        ck(11, '목록 줄: 종류 · 제목 · 대상 · 날짜 · 열어 본 가정 · 알림 상태', r1.get('k') == '꼭 확인' and r1.get('t') == '12월 24일(목) 휴원' and
           r1.get('l2') == '가상 A반 · 12.8(화) · 열어 본 가정 9/12 · 알림 보냄' and r2.get('l2') == '가상 A반 외 1 · 12.8(화) · 고침' and
           r3.get('l2') == '(없어진 반) · 12.8(화) · 알림 대기', [r1.get('l2'), r2.get('l2'), r3.get('l2')])
        ck(11, '«안 연 가정 복사»는 꼭 확인 줄에만', r1.get('acts') == ['copy', 'edit', 'del'] and r2.get('acts') == ['edit', 'del'] and r3.get('acts') == ['edit', 'del'],
           [r1.get('acts'), r2.get('acts')])
        # 11. 복사
        act(pg, 'n-1', 'copy', 900)
        clip = pg.evaluate("()=>navigator.clipboard.readText().catch((e)=>'ERR '+e)")
        clip = clip.replace(chr(13) + chr(10), chr(10))   # 윈도 클립보드는 줄 끝을 CRLF 로 바꿔 돌려줌
        want = '[꼭 확인] 12월 24일(목) 휴원 — 안 연 가정 3 / 12\n김가람(가상 A반)\n박나래(가상 A반)\n자민(가상 A반)'
        r1 = next((x for x in rows(pg) if x['id'] == 'n-1'), {})
        ck(11, 'reads 한 번 · 클립보드 글이 2-5 꼴 · 줄 아래 «안 연 가정 3명 이름을 복사했어요»',
           len(M.reads) == 1 and M.reads[0] == {'p_id': 'n-1'} and clip == want and r1.get('rm') == '안 연 가정 3명 이름을 복사했어요', (clip, r1.get('rm')))
        pg.wait_for_timeout(4200)
        r1 = next((x for x in rows(pg) if x['id'] == 'n-1'), {})
        ck(11, '4초 뒤 줄 아래 글이 사라짐', r1.get('rm') == '', r1.get('rm'))
        # 9. 고치기
        act(pg, 'n-1', 'edit', 600)
        tv = pg.input_value('[data-nc=title]')
        bv = pg.input_value('[data-nc=body]')
        vv = [e.input_value() for e in pg.query_selector_all('[data-nc=v]')]
        ch = chips(pg)
        ed = pg.evaluate("()=>{ const e=document.querySelector('[data-nt=editing]'); return e?e.innerText.trim():''; }")
        ck(9, '고치기: 칸이 채워짐(제목 · 내용 · 표 3줄) · 대상 = 그 공지 반 · «고치는 중» 줄',
           tv == '12월 24일(목) 휴원' and bv.startswith('이날 수업은') and vv == ['가상 A반', '12.26(토) 18:00', ''] and
           [x[1] for x in ch if x[2] == '1'] == ['가상 A반', '꼭 확인'] and ed.startswith('올린 공지를 고치는 중 —') and '새 공지로 쓰기' in ed, (tv, vv, ed))
        ck(9, '종류 칩 잠김(흐리게 0.5)', [x[3] for x in ch if x[0] in ('must', 'info', 'news')] == ['1', '1', '1'] and
           pg.evaluate("()=>getComputedStyle(document.querySelector('[data-nt-chip=info]')).opacity") == '0.5', ch)
        chip(pg, 'info')
        ck(9, '고치는 중 종류 칩을 눌러도 안 바뀜', [x[1] for x in chips(pg) if x[2] == '1'] == ['가상 A반', '꼭 확인'], chips(pg))
        ck(9, '단추 글 «고친 내용 올리기»', pg.evaluate("()=>document.querySelector('[data-nt=send]').innerText.trim()") == '고친 내용 올리기')
        ck(9, '고치는 중 안내(꼭 확인) = «고쳐도 알림은 다시 가지 않아요 · 이미 열어 본 가정은 그대로 «열어 봄» · 받는 학생 3명»',
           hint(pg) == '고쳐도 알림은 다시 가지 않아요 · 이미 열어 본 가정은 그대로 «열어 봄» · 받는 학생 3명', hint(pg))
        typ(pg, '[data-nc=title]', '12월 24일(목) 휴원 · 시간 바뀜')
        send(pg, 900)
        pb = M.puts[-1]['body']['p'] if M.puts else {}
        ck(9, 'put 인자에 id · 상태 글 «✓ 고쳤어요 · 알림은 다시 가지 않아요»', pb.get('id') == 'n-1' and pb.get('kind') == 'must' and
           msg(pg) == '✓ 고쳤어요 · 알림은 다시 가지 않아요', (pb.get('id'), msg(pg)))
        # 2판 · 검수 3: 곧바로 다시 고쳤는데 그 고침이 안 들어감 → «✓ 고쳤어요» 가 아니라 «고치지 못했어요»
        typ(pg, '[data-nc=body]', '보강은 12월 27일(일) 18:00 로 바뀌었어요.')
        M.put_mode = 'abort'
        send(pg, 1500)
        it1 = next((x for x in M.items if x['id'] == 'n-1'), {})
        ck(9, '고침 put 이 서버에 안 닿음(목록은 옴) → «고치지 못했어요 · 다시 눌러 주세요» · 서버 내용 그대로',
           msg(pg) == '고치지 못했어요 · 다시 눌러 주세요' and '27일' not in (it1.get('body') or ''), (msg(pg), it1.get('body')))
        M.put_mode = 'abort_saved'
        send(pg, 1500)
        it1 = next((x for x in M.items if x['id'] == 'n-1'), {})
        ck(9, '… 다시 누름(서버엔 들어가고 답만 잃음) → 목록의 up 이 새로워지고 내용이 같아 «✓ 고쳤어요»',
           msg(pg) == '✓ 고쳤어요 · 알림은 다시 가지 않아요' and '27일' in (it1.get('body') or ''), (msg(pg), it1.get('body')))
        M.put_mode = 'ok'
        pg.evaluate("()=>{ const b=document.querySelector('[data-nt=editing] .nt-link'); if(b) b.click(); }")
        pg.wait_for_timeout(300)
        ck(9, '«새 공지로 쓰기» → 고치는 중이 풀림 · 쓴 글 그대로 · 종류 칩 풀림',
           pg.evaluate("()=>!document.querySelector('[data-nt=editing]')") and pg.input_value('[data-nc=title]') == '12월 24일(목) 휴원 · 시간 바뀜' and
           [x[3] for x in chips(pg) if x[0] == 'info'] == ['0'])
        act(pg, 'n-3', 'edit', 600)
        ck(9, '대상 반이 없어진 공지 → 칩이 비어 보임 · 단추를 눌러도 put 0', [x[1] for x in chips(pg) if x[2] == '1'] == ['안내'], chips(pg))
        n0 = len(M.puts)
        send(pg, 500)
        ck(9, '… 대상을 다시 골라야 올릴 수 있음', len(M.puts) == n0 and msg(pg) == '누구에게 보낼지 골라 주세요', msg(pg))
        # 10. 내리기
        d0 = len(pg._dlg)
        act(pg, 'n-3', 'del', 1000)
        ck(10, '내리기: 확인 창(«이 공지를 내릴까요? 학생 화면에서 사라져요.») → del 한 번 → 목록에서 사라짐 · 고치는 중 풀림',
           pg._dlg[d0:] == ['이 공지를 내릴까요? 학생 화면에서 사라져요.'] and M.dels == [{'p_id': 'n-3'}] and
           not [x for x in rows(pg) if x['id'] == 'n-3'] and pg.evaluate("()=>!document.querySelector('[data-nt=editing]')"), (M.dels, pg._dlg[d0:]))
        pg._accept = False
        act(pg, 'n-2', 'del', 600)
        pg._accept = True
        ck(10, '확인 창 취소 → del 0', len(M.dels) == 1)
        # 알림 끄개 꺼짐
        close_nc(pg)
        ck(1, '창을 닫으면 상태가 사라짐(S.nt = null)', pg.evaluate("()=>window.__L.state.nt === null"))
        M.push = False
        open_nc(pg)
        ck(4, '알림 끄개가 꺼졌을 때 한 줄', hint(pg) == '알림은 아직 꺼져 있어요 · 소식함에 올라갑니다 · 받는 학생 3명', hint(pg))
        # 12. 카드 그림 = 바탕과 같음(묶음이 보일 때)
        Mb = Mock('404')
        cb_, b, _ = open_app(br, port, Mb, **({} if ND else {'page': 'index.base.html'}))      # 바탕의 카드가 옛 모양이면 «묶음이 안 보이는 새 앱»과 견줌
        open_nc(b)
        for x in (pg, b):
            x.evaluate("()=>{ const L=window.__L; L.setState({ nc: { title:'카드 그림 비교', body:'둘 다 같은 카드여야 해요.', rows:[{k:'대상',v:'가상 A반'},{k:'',v:''},{k:'',v:''}], date:'2026.12.08' } }); }")
            x.evaluate(SOLID)
            x.wait_for_timeout(500)
        ea = pg.query_selector('#noticecap')
        eb = b.query_selector('#noticecap')
        ea.screenshot(path=sp('card_new.png'), animations='disabled')
        eb.screenshot(path=sp('card_base.png'), animations='disabled')
        dcard = pixdiff(Image.open(sp('card_new.png')).convert('RGB'), Image.open(sp('card_base.png')).convert('RGB'), 5)
        hcard = pg.evaluate("()=>document.querySelector('#noticecap').outerHTML.replace(/ data-scp=\"[^\"]*\"/g,'').replace(/ data-dc-tpl=\"[^\"]*\"/g,'').replace(/ data-cardfont=\"[^\"]*\"/g,'')") == \
            b.evaluate("()=>document.querySelector('#noticecap').outerHTML.replace(/ data-scp=\"[^\"]*\"/g,'').replace(/ data-dc-tpl=\"[^\"]*\"/g,'').replace(/ data-cardfont=\"[^\"]*\"/g,'')")
        ck(12, '묶음이 보일 때도 카드(#noticecap) 그림 · HTML 이 바탕과 같음', dcard == 0 and hcard, (dcard, hcard))
        if SHOTS:
            pg.screenshot(path=os.path.join(SHOTS, 'admin_1280.png'), animations='disabled', caret='hide')
        cb_.close()
        ck(3, '원장님 꼴 · 화면 오류 0', not pg._errs, pg._errs[:2])
        c.close()

        # ── 16. 3판(재검수): 고친 공지의 처음 글을 새로 올림 · «모름» 15분 · 고쳐 쓴 «대상» 줄 ──
        M = Mock('teacher')
        c, pg, _ = open_app(br, port, M)
        open_nc(pg)
        def newest():
            return M.items[0]['id'] if M.items else ''
        typ(pg, '[data-nc=title]', 'A반 모임 안내')
        send(pg, 900)
        x1 = newest()
        act(pg, x1, 'edit', 600)
        chip(pg, 'cls', 'C1')
        chip(pg, 'cls', 'C2')
        send(pg, 900)
        it = next((x for x in M.items if x['id'] == x1), {})
        pg.evaluate("()=>{ const b=document.querySelector('[data-nt=editing] .nt-link'); if(b) b.click(); }")
        pg.wait_for_timeout(300)
        chip(pg, 'cls', 'C2')
        chip(pg, 'cls', 'C1')
        n0 = len(M.puts)
        send(pg, 900)
        ck(16, 'A반에 올림 → 고치기로 B반 → «새 공지로 쓰기» → A반에 다시 올림 = put 1 · 새 공지(«이미 올라가 있어요» 아님)',
           it.get('cls') == ['C2'] and len(M.puts) == n0 + 1 and 'id' not in M.puts[-1]['body']['p'] and newest() != x1 and
           msg(pg) == '✓ 히즈클래스에 올렸어요 · 3명', (it.get('cls'), len(M.puts) - n0, newest(), msg(pg)))
        typ(pg, '[data-nc=title]', '보강 18시')
        send(pg, 900)
        x2 = newest()
        act(pg, x2, 'edit', 600)
        typ(pg, '[data-nc=title]', '보강 19시')
        send(pg, 900)
        pg.evaluate("()=>{ const b=document.querySelector('[data-nt=editing] .nt-link'); if(b) b.click(); }")
        pg.wait_for_timeout(300)
        typ(pg, '[data-nc=title]', '보강 18시')
        n0 = len(M.puts)
        send(pg, 900)
        ck(16, '«18시» 올림 → «19시»로 고침 → «18시» 새 공지 = put 1 · 새 공지',
           len(M.puts) == n0 + 1 and newest() != x2 and [x['title'] for x in M.items[:2]] == ['보강 18시', '보강 19시'] and
           msg(pg) == '✓ 히즈클래스에 올렸어요 · 3명', (len(M.puts) - n0, [x['title'] for x in M.items[:2]], msg(pg)))
        # «모름»은 몇 분이 지나도 버리지 않음(4판) — put 은 들어갔는데 답 · 목록을 잃고 20분 뒤 다시 누름 → 목록부터 · put 0 · 서버 1건
        M.put_mode = 'abort_saved'
        M.fail_lists = 1
        T20 = '20분 뒤 다시 눌러도 한 건'
        typ(pg, '[data-nc=title]', T20)
        send(pg, 1500)
        unk = msg(pg)
        M.put_mode = 'ok'
        pg.evaluate("()=>{ const L=window.__L; L._ntLastOk = null; const n=Date.now()+20*60000; window.__realNow=window.__realNow||Date.now; Date.now=function(){ return n; }; }")
        n0, l0 = len(M.puts), M.lists
        send(pg, 900)
        pg.evaluate("()=>{ if (window.__realNow) { Date.now=window.__realNow; } }")
        ck(16, '«모름» 뒤 20분 지나 다시 눌러도 목록부터 → 그 공지가 이미 있으면 put 0 · «이미 올라가 있어요» · 서버 1건(알림 한 번)',
           unk.startswith('올라갔는지 확인하지 못했어요') and len(M.puts) == n0 and M.lists > l0 and msg(pg) == '✓ 이미 올라가 있어요' and
           len([x for x in M.items if x['title'] == T20]) == 1,
           (unk, len(M.puts) - n0, M.lists - l0, msg(pg), len([x for x in M.items if x['title'] == T20])))
        # 고쳐 쓴 «대상» 줄은 그대로 보냄 · 기본값(반 이름)만 뺌
        pg.query_selector_all('[data-nc=v]')[0].fill('1월 신입생')
        pg.wait_for_timeout(350)
        chip(pg, 'cls', 'C2')
        typ(pg, '[data-nc=title]', '신입생 안내')
        send(pg, 900)
        r1 = M.puts[-1]['body']['p']['rows']
        pg.query_selector_all('[data-nc=v]')[0].fill('가상 B반')
        pg.wait_for_timeout(350)
        typ(pg, '[data-nc=title]', '두 반 안내')
        send(pg, 900)
        r2 = M.puts[-1]['body']['p']['rows']
        ck(16, '선생님이 고쳐 쓴 «대상 · 1월 신입생»은 두 반 공지에도 그대로 · 반 이름 그대로(가상 B반)인 줄은 두 반 공지에서 빠짐',
           M.puts[-2]['body']['p']['cls'] == ['C1', 'C2'] and r1[:1] == [['대상', '1월 신입생']] and not [r for r in r2 if r[0] == '대상'], (r1, r2))
        # 4판: 다른 반(내 반 목록 cl 에 없는 반)을 연 채 만든 카드의 «대상 = 그 반 이름»도 기본값 → 내 반 공지에서 빠짐
        pg.evaluate("""()=>{ const L=window.__L; const d=JSON.parse(JSON.stringify(L.state.data)); d.classes.push({id:'C9',name:'가상 다른반',owner:'관리자',schedule:{},students:[]}); L.setState({data:d}); }""")
        pg.wait_for_timeout(300)
        pg.query_selector_all('[data-nc=v]')[0].fill('가상 다른반')
        pg.wait_for_timeout(350)
        chip(pg, 'cls', 'C2')
        typ(pg, '[data-nc=title]', '다른 반 카드로 A반 안내')
        n0 = len(M.puts)
        send(pg, 900)
        r3 = M.puts[-1]['body']['p'] if len(M.puts) > n0 else {}
        ck(16, '다른 반 이름이 «대상»으로 남은 카드로 A반에 올림 → 대상 줄 빠짐(앱 데이터의 모든 반 이름 = 기본값)',
           len(M.puts) == n0 + 1 and r3.get('cls') == ['C1'] and not [r for r in r3.get('rows', []) if r[0] == '대상'], r3)
        ck(16, '3판 묶음 · 화면 오류 0', not pg._errs, pg._errs[:2])
        c.close()

        # ── 13. 넘침 ──
        for vw, vh in ((1280, 900), (1024, 800), (360, 780)):
            M = Mock('admin15')
            c, pg, _ = open_app(br, port, M, vw=vw, vh=vh)
            open_nc(pg)
            o = overflow(pg)
            good = o.get('over') == 0 and o.get('overlap') == 0 and o.get('chipRows', 0) >= 2 and o.get('scrollW', 1) <= 0
            good = good and o.get('chipH') == [32, 32] and o.get('linkH') == [32, 32]
            if vw == 360:   # DESIGN.md §6 «폰 누르는 영역»(I2): 보이는 크기는 그대로 · 누르는 영역만 넓힘(칩 40 · 글 단추 44)
                good = good and o.get('hitChip3') is True and o.get('hitLink5') is True and o.get('hitOverlap') == 0
            else:
                good = good and o.get('hitChip3') is False
            ck(13, '%d: 가로 넘침 0 · 칩 · 단추 겹침 0 · 반 칩 15개 줄 바꿈 · 보이는 칩 · 글 단추 32%s' % (vw, ' · 누르는 영역 칩 40 · 글 단추 44(서로 안 겹침)' if vw == 360 else ''), good, o)
            if SHOTS:
                pg.screenshot(path=os.path.join(SHOTS, 'admin15_%d.png' % vw), animations='disabled', caret='hide')
                pg.evaluate("()=>{ const m=document.querySelector('[data-nc-modal]'); if(m) m.scrollTop=m.scrollHeight; }")
                pg.wait_for_timeout(200)
                pg.screenshot(path=os.path.join(SHOTS, 'admin15_%d_b.png' % vw), animations='disabled', caret='hide')
            if vw == 1280:   # 2판 · 검수 7: 서버가 받는 반 수(12)를 넘겨 고를 수 없음
                for i in range(1, 14):
                    chip(pg, 'cls', 'K%02d' % i)
                on = [x for x in chips(pg) if x[0] == 'cls' and x[2] == '1']
                ck(13, '반 칩 13개째는 안 골라짐 · «반은 12개까지 고를 수 있어요 · 더 많으면 «전체»나 학교급으로»',
                   len(on) == 12 and msg(pg) == '반은 12개까지 고를 수 있어요 · 더 많으면 «전체»나 학교급으로', (len(on), msg(pg)))
            c.close()

        # ── 15. 목록 답이 와도 지금 단추(이미지 복사 · PNG 저장 · 닫기) 자리가 그대로(2판 · 검수 5) ──
        HDR = """()=>[...document.querySelectorAll('[data-nc-modal] button')].filter((b)=>!b.closest('[data-nt]') && ['이미지 복사','PNG 저장','닫기'].some((t)=>(b.innerText||'').indexOf(t)>=0)).map((b)=>{ const r=b.getBoundingClientRect(); return [Math.round(r.left*10)/10, Math.round(r.top*10)/10, Math.round(r.width*10)/10]; })"""
        for vw, vh in ((360, 780), (768, 900), (1280, 900)):
            M = Mock('teacher')
            c, pg, _ = open_app(br, port, M, vw=vw, vh=vh)
            M.hold_list = True
            open_nc(pg, 700)
            h0, d0 = pg.evaluate(HDR), nt_dom(pg)
            M.release()
            pg.wait_for_timeout(700)
            h1, d1 = pg.evaluate(HDR), nt_dom(pg)
            sb = pg.evaluate("()=>{ const b=document.querySelector('[data-nt=send]'); if(!b) return null; const r=b.getBoundingClientRect(); return [r.top, r.right]; }")
            hb = pg.evaluate("()=>Math.max(...[...document.querySelectorAll('[data-nc-modal] button')].filter((b)=>!b.closest('[data-nt]')).slice(0,3).map((b)=>b.getBoundingClientRect().bottom))")
            ck(15, '%d: 답 전 DOM 0 → 답 뒤 묶음이 생겨도 지금 단추 셋 자리 같음 · 올리기 단추는 그 줄 아래나 왼쪽' % vw,
               d0 == 0 and d1 > 0 and len(h0) == 3 and h0 == h1 and sb is not None and (sb[0] >= hb or sb[1] <= min(x[0] for x in h0)), (h0, h1, sb, hb))
            M.hold_list = False
            c.close()

        # ── 8′ 답 없음(15초) · 올리는 중 창 닫기 ──
        if not QUICK:
            M = Mock('teacher')
            c, pg, _ = open_app(br, port, M)
            open_nc(pg)
            M.put_mode = 'hang_saved'
            typ(pg, '[data-nc=title]', '답이 늦어도 한 번만')
            send(pg, 600)
            busy = pg.evaluate("()=>document.querySelector('[data-nt=send]').innerText.trim()")
            send(pg, 300)
            ck(8, '올리는 동안 단추 글 «올리는 중…» · 다시 눌러도 put 0', busy == '올리는 중…' and len(M.puts) == 1, (busy, len(M.puts)))
            pg.wait_for_timeout(15600)
            ck(8, '15초 답 없음 → 목록 다시 받아 올린 것으로 봄(두 번째 put 없음)', len(M.puts) == 1 and msg(pg) == '✓ 히즈클래스에 올렸어요 · 3명', msg(pg))
            ab = [f for f in pg._fail if f[0] == 'lec_notice_put']
            ck(8, '15초가 지나면 그 요청을 실제로 끊음(AbortController)', len(ab) >= 1, pg._fail[-3:])
            M.put_mode = 'hang_saved'
            typ(pg, '[data-nc=title]', '닫았다 다시 열어도 한 번만')
            n0 = len(M.puts)
            send(pg, 400)
            close_nc(pg)
            open_nc(pg, 900)
            send(pg, 1200)
            same = len([x for x in M.items if x['title'] == '닫았다 다시 열어도 한 번만'])
            ck(8, '올리는 중 창을 닫았다 바로 다시 열어 누름 → 목록부터 봄 · put 한 번 · «✓ 이미 올라가 있어요»',
               len(M.puts) == n0 + 1 and same == 1 and msg(pg) == '✓ 이미 올라가 있어요', (len(M.puts) - n0, same, msg(pg)))
            M.put_mode = 'hang_saved'
            typ(pg, '[data-nc=title]', '닫아도 조용히')
            send(pg, 400)
            close_nc(pg)
            pg.wait_for_timeout(15600)
            ck(8, '올리는 중에 창을 닫음 → 답이 와도 조용히(S.nt null · 오류 0)', pg.evaluate("()=>window.__L.state.nt === null && !window.__L.state.ncOpen") and not pg._errs, pg._errs[:2])
            try:
                for hr in M.hung:   # 멈춰 둔 가짜 요청을 끊고 닫음(닫을 때 CancelledError 글 안 나오게)
                    try:
                        hr.abort('failed')
                    except Exception:
                        pass
                pg.wait_for_timeout(300)
            except Exception:
                pass
            c.close()
        else:
            print('  (건너뜀) 15초 답 없음 시험 — --quick')
        br.close()

    # ── 14. 금지 문법 · 인라인 화살표 onclick — 바탕과 견주어 늘지 않음 ──
    def tpl(b):
        L = b.decode('utf-8').split('\n')[216]
        return json.JSONDecoder().raw_decode(L[len('  <script type="__bundler/template">'):])[0]
    tn = tpl(open(os.path.join(ROOT, 'index.html'), 'rb').read())
    tb = tpl(BASE_BYTES)
    pats = {'?.': r'\?\.(?![0-9])', '??': r'\?\?', '||=': r'\|\|=', 'onclick 인라인 화살표': r'onclick="\{\{\s*\(', 'onclick =>': r'onclick="\{\{[^}]*=>'}
    diff = {k: (len(re.findall(v, tn)) - len(re.findall(v, tb))) for k, v in pats.items()}
    ck(14, '금지 문법 · 인라인 화살표 onclick 새로 0', all(v == 0 for v in diff.values()), diff)
    ck(14, '이중 sc-for 없음(올린 공지 sc-for 는 nt.items 하나)', tn.count('<sc-for list="{{ nt.items }}"') == 1 and tn.count('<sc-for list="{{ nt.chips }}"') == 1)

    bad = [r for r in res if not r[2]]
    print('-' * 62)
    print(' 결과: %d/%d 통과' % (len(res) - len(bad), len(res)))
    for r in bad:
        print('   실패 [%s] %s' % (r[0], r[1]))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(run())
