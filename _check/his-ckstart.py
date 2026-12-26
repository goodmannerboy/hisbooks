# -*- coding: utf-8 -*-
"""
시작일 전 학생 등원 — 학원일지 «오늘 등하원» 판 (his-ckstart · §8-270)
-------------------------------------------------------------------
오늘 수업이 있는 반의 «시작일이 아직 안 온 학생»(또는 접수 대기)이 등원하면
예전 판은 «수업 없는 날 등원 · 오늘 수업이 없는 반» 카드에 넣었다(틀린 까닭).
이 검사는 가짜 이름 시드로 그 경우를 만들어 판을 확인한다.

    py _check/his-ckstart.py

실제 클라우드에는 아무것도 보내지 않는다(Supabase 요청은 가로채 막음).
"""
import io, os, re, sys, json, threading, functools, http.server, socketserver

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

try:
    from playwright.sync_api import sync_playwright
except Exception:
    raise SystemExit('playwright 가 필요합니다:  py -m pip install playwright  &&  py -m playwright install chromium')


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


FIBER = '''() => { const seen=new Set();
  const walk=(n,d)=>{ if(!n||d>500||seen.has(n))return null; seen.add(n);
    const s=n.stateNode; if(s&&s.constructor&&s.constructor.name==="StreamableComponent"&&s.logic)return s.logic;
    return walk(n.child,d+1)||walk(n.sibling,d+1); };
  for(const el of document.querySelectorAll("*")){ const k=Object.keys(el).find(x=>x.startsWith("__reactFiber")); if(!k)continue;
    let f=el[k]; while(f.return)f=f.return; const L=walk(f,0); if(L){window.__L=L;return true;} } return false; }'''

# 오늘 = 앱의 today() · 반 A 는 지금을 감싸는 수업(오늘) · 반 B 는 내일 요일만(오늘 수업 없음)
# 반 C 는 오늘 수업인데 학생이 접수 대기 한 명뿐
SEED = """()=>{
  const L=window.__L; const td=L.today(); const w=L._weekday(td);
  const KD=['일','월','화','수','목','금','토'];
  const shift=(n)=>{const p=td.split('.').map(Number); const t=new Date(p[0],p[1]-1,p[2]); t.setDate(t.getDate()+n);
    return t.getFullYear()+'.'+String(t.getMonth()+1).padStart(2,'0')+'.'+String(t.getDate()).padStart(2,'0');};
  const nowM=(new Date()).getHours()*60+(new Date()).getMinutes();
  const hm=(m)=>{m=Math.max(0,Math.min(m,1438)); return String(Math.floor(m/60)).padStart(2,'0')+':'+String(m%60).padStart(2,'0');};
  const S0=hm(nowM-30), E0=hm(nowM+60);
  const sch=(k,s,e)=>({days:[KD[k]], times:{[KD[k]]:{start:s,end:e}}, start:s, end:e});
  const d=JSON.parse(JSON.stringify(L.state.data));
  d.staff={}; d.notices={}; d.reports=[]; d.records=[]; d.exams=[]; d.monthlyComments={};
  d.checkins={}; d.noShowExcused={}; d.sessions={}; d.mkup={}; d.closedDays={};
  d.leftStudents=[]; d.deletedStudents=[]; d.counsels=[]; d.alertBlock={};
  const S=(id,nm,extra)=>Object.assign({id:id,name:nm,registeredAt:'2025.03.02',
    intake:{parentContact:'010-0000-'+id.slice(1).padStart(4,'0')}}, extra||{});
  const tm=shift(1);
  d.classes=[
    {id:'K1',name:'시험 가반',owner:'관리자',schedule:sch(w,S0,E0),students:[
      S('k1','정상재원'), S('k2','미등원생'),
      S('k3','내일시작', {startPlan: tm}),
      S('k4','시작전미등원', {startPlan: tm})
    ]},
    {id:'K2',name:'시험 나반',owner:'관리자',schedule:sch((w+1)%7,S0,E0),students:[ S('k5','다른날반학생'), S('k7','나반시작전', {startPlan: tm}) ]},
    {id:'K3',name:'시험 다반',owner:'관리자',schedule:sch(w,S0,E0),students:[ S('k6','접수중', {pending:true}) ]}
  ];
  d.checkins['k1|'+td]={in:S0, t:Date.now()};
  d.checkins['k3|'+td]={in:S0, t:Date.now()};
  d.checkins['k5|'+td]={in:S0, t:Date.now()};
  d.checkins['k6|'+td]={in:S0, t:Date.now()};
  d.checkins['k7|'+td]={in:S0, t:Date.now()};
  L.setState({data:d, currentUser:'관리자', schedTeacher:'', view:'admin', adminSeg:'checkin', status:''});
  const g=document.getElementById('cloud-gate'); if(g)g.remove();
  const p=tm.split('.'); return {today:td, tmMD:(parseInt(p[1],10)+'.'+parseInt(p[2],10)), nearMid:(nowM<40||nowM>1370)};
}"""

CARDS = """()=>{ const b=document.querySelector('[data-ck-board]'); if(!b) return null;
  const out={}; const seen=new Set();
  b.querySelectorAll('[data-ck-row]').forEach((r)=>{ const c=r.parentElement&&r.parentElement.parentElement; if(!c||seen.has(c)) return; seen.add(c);
    const head=(c.firstElementChild&&c.firstElementChild.innerText||'').replace(/\\s+/g,' ').trim();
    out[head]=c.innerText.replace(/\\s+/g,' '); });
  const k=b.querySelector('[data-ck-kpi]'); return {cards:out, kpi:(k?k.innerText.replace(/\\s+/g,' '):'')}; }"""


def run():
    Handler = functools.partial(Quiet, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(('127.0.0.1', 0), Handler)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    fails, n = [], 0
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--disable-audio-output'])
        ctx = b.new_context(viewport={'width': 1500, 'height': 1100})
        ctx.route('**/*supabase.co/**', lambda r: r.abort())
        pg = ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.clock.install(time='2026-12-22T17:10:00+09:00')   # 새벽·아침에 돌려도 수업 시간으로
        pg.goto('http://127.0.0.1:%d/index.html' % port, wait_until='networkidle')
        pg.wait_for_timeout(2400)
        for _ in range(10):
            if pg.evaluate(FIBER) and pg.evaluate("()=>!!(window.__L.state&&window.__L.state.data)"):
                break
            pg.wait_for_timeout(600)
        ver = pg.evaluate("()=>{const m=document.body.innerText.match(/v3[0-9][.][0-9]+/);return m?m[0]:'?'}")
        info = pg.evaluate(SEED)
        pg.wait_for_timeout(1800)
        got = pg.evaluate(CARDS) or {'cards': {}, 'kpi': ''}
        cards, kpi = got['cards'], got['kpi']
        if '--shot' in sys.argv:   # py _check/his-ckstart.py --shot 그림.png
            el = pg.query_selector('[data-ck-board]')
            if el:
                el.screenshot(path=sys.argv[sys.argv.index('--shot') + 1])
        print('=' * 60)
        print(' 시작일 전 등원 판 검사 (앱 %s · 기준일 %s)' % (ver, info['today']))
        print('=' * 60)
        if info.get('nearMid'):
            print('  주의: 자정 근처라 «지금 수업 중» 시드가 어긋날 수 있음')

        def card(key):
            for h, t in cards.items():
                if h.startswith(key):
                    return t
            return ''
        ex = card('수업 없는 날 등원')
        ga = card('시험 가반')
        da = card('시험 다반')
        L_noshow = pg.evaluate("()=>{const L=window.__L; return (L.noShowList(L.state.data)||[]).map(x=>x.name);}")
        L_tch = pg.evaluate("()=>{const L=window.__L; const r=L.checkinTodayByTeacher(L.state.data); const o=[]; (r.teachers||[]).forEach(t=>(t.students||[]).forEach(s=>o.push(s.name+'@'+s.className))); return o;}")
        checks = [
            ('«수업 없는 날 등원»에 시작일 전 학생(내일시작)이 없음', ('내일시작' not in ex)),
            ('«수업 없는 날 등원»에 접수 대기 학생(접수중)이 없음', ('접수중' not in ex)),
            ('«수업 없는 날 등원»에 정말 수업 없는 반 학생은 그대로(다른날반학생 · 시험 나반)', ('다른날반학생' in ex and '시험 나반' in ex)),
            ('시험 가반 카드에 내일시작 · «시작일 %s»' % info['tmMD'], ('내일시작' in ga and ('시작일 ' + info['tmMD']) in ga)),
            ('시험 가반 카드에 등원 안 한 시작 전 학생(시작전미등원)은 없음', ('시작전미등원' not in ga and '시작전미등원' not in ex)),
            ('시험 가반 등원 수는 수업 대상만 «1/2»(시작 전 1명 따로)', ('등원 1/2' in ga)),
            ('시험 다반(접수 대기 한 명뿐) 카드에 접수중 · «등록 전»', ('접수중' in da and '등록 전' in da)),
            ('정말 수업 없는 반의 시작 전 학생은 «수업 없는 날 등원»에 · «시작일 %s» 덧붙음' % info['tmMD'], ('나반시작전 · 시험 나반 등원' in ex and ('시작일 ' + info['tmMD']) in ex)),
            ('위 알약: 수업 대상 2 · 등원 1(시작 전 · 수업 없는 날 학생은 안 셈)', (re.search(r'수업 대상 2(\D|$)', kpi) is not None and re.search(r'(^|[^미])등원 1(\D|$)', kpi) is not None)),
            ('수업 중 미등원 목록에 시작 전 학생 없음(미등원생만)', (L_noshow == ['미등원생'])),
            ('선생님 «오늘 등하원 현황»: 내일시작은 시험 가반 아래', ('내일시작@시험 가반' in L_tch)),
            ('자바스크립트 오류 0', (len(errs) == 0)),
        ]
        # 시작 전 학생 줄에도 «하원 입력» 단추
        has_out = pg.evaluate("""()=>{ const b=document.querySelector('[data-ck-board]'); if(!b) return false;
          const r=[...b.querySelectorAll('[data-ck-row]')].find(x=>x.innerText.indexOf('내일시작')>=0); if(!r) return false;
          const c=r.parentElement&&r.parentElement.parentElement; if(!c||c.innerText.indexOf('시험 가반')!==0) return false;
          const o=r.querySelector('[data-ck-out]'); if(!(o && o.getBoundingClientRect().width>2)) return false; o.click(); return true; }""")
        pg.wait_for_timeout(500)
        ek = pg.evaluate("()=>window.__L.state.ckEditKey||''")
        checks.append(('시험 가반의 내일시작 줄 «하원 입력» 단추 → 하원 창(ckEditKey)', bool(has_out) and ek == ('k3|' + info['today'])))
        for desc, ok in checks:
            n += 1
            print('  %s %s' % ('OK ' if ok else '실패', desc))
            if not ok:
                fails.append(desc)
        if fails:
            print()
            print('  카드:', json.dumps(cards, ensure_ascii=False)[:1500])
            print('  알약:', kpi)
            print('  미등원:', L_noshow, ' 현황:', L_tch, ' 오류:', errs[:3])
        b.close()
    srv.shutdown()
    print()
    print('  %d항목 중 실패 %d' % (n, len(fails)))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(run())
