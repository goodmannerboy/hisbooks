# -*- coding: utf-8 -*-
"""
일간 성장일지 — «다음 수업»은 과제 칸 맨 아래, «연속 출석»은 출결 칸 (his-nextcls · §8-334)
----------------------------------------------------------------------------------
«RECENT N» 줄(점 다섯 · 연속 출석 · 다음 수업)을 뺀 뒤의 약속을 지킨다.

  N1  카드에 RECENT 줄과 점이 없다
  N2  다음 수업 날짜와 시간은 «다음 수업 과제» 칸 맨 아래 · 가는 줄이 왼쪽 칸의 줄과 같은 높이
  N3  연속 출석은 다섯 번부터 · 네 번이나 결석한 날에는 안 보인다
  N4  첫 수업 날에도 다음 수업이 나간다
  N5  휴원 안내 · 보강 이름표 · 시간 변경 · 시간표가 없는 반
  N6  히즈클래스에 올라간 일지(class-jr.js)도 글자까지 같다 · 예전에 올린 일지도 그대로 그려진다
  N7  자바스크립트 오류 0

    py _check/his-nextcls.py            (약 40초 · 가짜 이름 · 서버에는 아무것도 보내지 않음)
"""
import io, os, sys, threading, functools, http.server, socketserver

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

# 화요일(12.22) 저녁 · 화목 20:30 반 · 지난 수업은 화목마다
SEED = """(o)=>{
  const L=window.__L, td=L.today(); const d=JSON.parse(JSON.stringify(L.state.data));
  d.staff={}; d.notices={}; d.reports=[]; d.records=[]; d.exams=[]; d.monthlyComments={}; d.checkins={}; d.noShowExcused={};
  d.sessions={}; d.mkup={}; d.closedDays={}; d.leftStudents=[]; d.deletedStudents=[]; d.counsels=[]; d.alertBlock={};
  const KD=['일','월','화','수','목','금','토'], f=(t)=>t.getFullYear()+'.'+String(t.getMonth()+1).padStart(2,'0')+'.'+String(t.getDate()).padStart(2,'0');
  const sch=o.nosch?{}:{ days:['화','목'], times:{ '화':{start:'20:30',end:'22:00'}, '목':{start:'20:30',end:'22:00'} } };
  d.classes=[{ id:'K1', name:'시험 가반', owner:'관리자', schedule:sch, students:[{ id:'k1', name:'김가온', registeredAt:'2025.03.02', intake:{ parentContact:'010-0000-0001' } }] }];
  const p=td.split('.').map(Number); let t=new Date(p[0],p[1]-1,p[2]), n=0;
  const rec=(ds,i)=>({ id:'r'+i, studentId:'k1', studentName:'김가온', classId:'K1', className:'시험 가반', date:ds, attendance:(o.miss===i?'결석':'출석'), homework:'완료', lesson:'어휘 1강', homeworkNext:'오답노트 정리', ts:Date.now()-i*1000 });
  while(n<o.past){ t=new Date(t.getTime()-86400000); if([2,4].indexOf(t.getDay())<0) continue; n++; d.records.push(rec(f(t),n)); }
  const today=rec(td,0); today.attendance=o.att||'출석'; d.records.push(today);
  (o.closed||[]).forEach((x)=>{ d.closedDays[x]={ v:1, t:1, nm:'겨울방학' }; });
  Object.assign(d.sessions, o.sess||{}); Object.assign(d.mkup, o.mk||{});
  const g=document.getElementById('cloud-gate'); if(g) g.remove();
  L.setState({ data:d, currentUser:'관리자', schedTeacher:'', view:'home', activeClassId:'K1', status:'' });
  window.__o=o; return { td:td, dow:KD[new Date(p[0],p[1]-1,p[2]).getDay()] };
}"""

# 카드 한 장(선생님 카드 틀 · 히즈클래스 일지 틀)에서 글자와 자리를 읽는다
READ = """(root)=>{ const c=typeof root==='string'?document.querySelector(root):root; if(!c) return null;
  const T=(e)=>e?e.textContent.replace(/\\s+/g,' ').trim():''; const R=c.getBoundingClientRect(), k=680/R.width, Y=(e)=>(e.getBoundingClientRect().top-R.top)*k, B=(e)=>(e.getBoundingClientRect().bottom-R.top)*k;
  const lab=[...c.querySelectorAll('span')].filter((s)=>T(s)==='다음 수업'&&!s.children.length), foot=lab.length?lab[0].parentElement.parentElement:null;
  const left=[...c.querySelectorAll('div')].filter((e)=>T(e)==='오늘 배운 것은 오늘 복습할 때 남습니다.').pop(), att=[...c.querySelectorAll('span')].find((s)=>T(s)==='출결'&&!s.children.length).parentElement;
  return { txt:T(c), n:lab.length, next:foot?T(foot):'', att:T(att), inBox:foot?/다음 수업 과제/.test(T(foot.parentElement.firstElementChild)):false, last:foot?foot.parentElement.lastElementChild===foot:false,
    dy:foot?Math.abs(Y(foot)-Y(left)):0, db:foot?Math.abs(B(foot.parentElement)-B(left.parentElement)):0, over:att.scrollWidth-att.clientWidth, w:Math.round(c.offsetWidth) }; }"""

JR = """()=>{ const L=window.__L, el=document.getElementById('cap-k1'); if(!el) return null;
  const card=((L._jrD||{}).list||[]).find((x)=>x.studentId==='k1'); if(!card) return { err:'카드 값 없음' };
  const b=JSON.parse(JSON.stringify(L._jrPickD(card))); const w=document.createElement('div'); w.id='jr-t'; w.style.cssText='position:absolute;left:0;top:0;width:680px;z-index:-1'; document.querySelectorAll('#jr-t').forEach((e)=>e.remove());
  w.innerHTML=window.LecJr.html('d',{ v:1, kind:'d', body:b }); document.body.appendChild(w); return { wk:b.wk }; }"""

OLD = """(wk)=>{ const L=window.__L, card=((L._jrD||{}).list||[]).find((x)=>x.studentId==='k1'); const b=JSON.parse(JSON.stringify(L._jrPickD(card))); b.wk=wk; const w=document.getElementById('jr-t'); w.innerHTML=window.LecJr.html('d',{ v:1, kind:'d', body:b }); return !!w.querySelector('.jr-card'); }"""


def run():
    Handler = functools.partial(Quiet, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), Handler)
    srv.daemon_threads = True
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    fails, n = [], 0

    def ck(desc, ok, extra=''):
        nonlocal n
        n += 1
        print('  %s %s%s' % ('OK ' if ok else '실패', desc, '' if ok else '  ← ' + str(extra)[:400]), flush=True)
        if not ok:
            fails.append(desc)

    with sync_playwright() as p:
        b = p.chromium.launch(args=['--disable-audio-output'])
        ctx = b.new_context(viewport={'width': 1500, 'height': 1000}, timezone_id='Asia/Seoul', locale='ko-KR')
        ctx.route('**/*supabase.co/**', lambda r: r.abort())
        pg = ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.clock.install(time='2026-12-22T22:10:00+09:00')
        pg.goto('http://127.0.0.1:%d/index.html' % port, wait_until='load')
        for _ in range(40):
            if pg.evaluate(FIBER) and pg.evaluate("()=>!!(window.__L.state&&window.__L.state.data)"):
                break
            pg.wait_for_timeout(500)
        pg.add_script_tag(url='http://127.0.0.1:%d/class-jr.js' % port)
        pg.add_style_tag(content='#his-splash{display:none!important}')
        pg.evaluate("()=>{ const s=document.createElement('style'); s.textContent=window.LecJr.css; document.head.appendChild(s); }")

        def day(**o):
            """그날의 카드를 열어 선생님 카드와 히즈클래스 일지를 함께 읽는다"""
            pg.evaluate("()=>{ document.querySelectorAll('#jr-t').forEach((e)=>e.remove()); const L=window.__L; L._jrD=null; }")
            pg.evaluate(SEED, dict({'past': 9}, **o))
            pg.wait_for_timeout(250)
            pg.evaluate("()=>{ window.__L.openBulkFor('K1'); }")
            pg.wait_for_function("()=>{ const s=window.__L.state; return s.bulk && s.bulk.date; }", timeout=15000)
            pg.evaluate("()=>{ window.__L.saveBulkAndPreview('k1','미리보기'); }")
            pg.wait_for_function("()=>{ const e=document.getElementById('cap-k1'); return e && e.offsetWidth>50 && ((window.__L._jrD||{}).list||[]).length; }", timeout=20000)
            pg.wait_for_timeout(250)
            c = pg.evaluate(READ, '#cap-k1')
            w = pg.evaluate(JR)
            return c, pg.evaluate(READ, '#jr-t .jr-card'), (w or {}).get('wk')

        same = []
        c, j, w = day()
        ck('N1 RECENT 줄과 점이 없음', 'RECENT' not in c['txt'], c['txt'][:200])
        ck('N2 다음 수업은 한 곳뿐 · «다음 수업 과제» 칸 맨 아래', c['n'] == 1 and c['inBox'] and c['last'], c)
        ck('N2 날짜와 시간 «12.24(목) 20:30»', c['next'].replace(' ', '') == '다음수업12.24(목)20:30', c['next'])
        ck('N2 두 칸의 아래 줄과 바닥이 같은 높이', c['dy'] < 0.6 and c['db'] < 0.6, (c['dy'], c['db']))
        ck('N3 열 번째 수업 → «연속 출석 10회»', '연속 출석 10회' in c['att'] and c['over'] <= 0, c['att'])
        same.append((c, j))
        c, j, w = day(past=3)
        ck('N3 네 번째 → 연속 출석은 안 보임', '연속' not in c['txt'], c['att'])
        same.append((c, j))
        c, j, w = day(past=4)
        ck('N3 다섯 번째 → «연속 출석 5회»', '연속 출석 5회' in c['att'], c['att'])
        same.append((c, j))
        c, j, w = day(att='결석')
        ck('N3 결석한 날 → 연속 출석은 안 보이고 다음 수업은 그대로', '연속' not in c['txt'] and '결석' in c['att'] and '12.24(목)' in c['next'], (c['att'], c['next']))
        same.append((c, j))
        c, j, w = day(past=0)
        ck('N4 첫 수업 날에도 다음 수업이 나감', c['next'].replace(' ', '') == '다음수업12.24(목)20:30' and '연속' not in c['txt'], c['next'])
        ck('N4 첫 수업 날에 히즈클래스로 가는 값에도 다음 수업', bool(w) and w.get('nD') == '12.24(목)' and w.get('hasNext') is True and not w.get('has'), w)
        same.append((c, j))
        c, j, w = day(closed=['2026.12.24', '2026.12.25', '2026.12.29'])
        ck('N5 휴원 → 다음 수업 12.31(목) + 휴원 안내 한 줄', '12.31(목)' in c['next'] and '12.24(목) ~ 12.29(화) 수업은 겨울방학으로 휴원이에요' in c['next'] and c['db'] < 0.6, c['next'])
        same.append((c, j))
        c, j, w = day(mk={'k1|2026.12.23': {'start': '19:00', 't': 1}})
        ck('N5 보강 → «보강» 이름표 + 12.23(수) 19:00', c['next'].replace(' ', '') == '다음수업보강12.23(수)19:00', c['next'])
        same.append((c, j))
        c, j, w = day(sess={'K1|2026.12.24': {'start': '19:00', 'end': '20:30', 'chg': 1, 't': 1}})
        ck('N5 시간 변경 → 바뀐 시간 + 안내', '19:00' in c['next'] and '수업 시간이 바뀌었어요' in c['next'], c['next'])
        same.append((c, j))
        c, j, w = day(nosch=1)
        ck('N5 시간표가 없는 반 → 다음 수업 자리가 통째로 없음(빈 줄 없음)', c['n'] == 0 and '다음 수업 과제' in c['txt'], c['next'])
        same.append((c, j))
        bad = [(a['att'], a['next'], (x or {}).get('att'), (x or {}).get('next')) for a, x in same if not x or a['att'] != x['att'] or a['next'] != x['next'] or 'RECENT' in x['txt'] or x['dy'] > 0.6 and '휴원' not in x['next'] and '바뀌었' not in x['next']]
        ck('N6 히즈클래스 일지도 아홉 날 모두 글자까지 같음', not bad, bad[:2])
        old = dict(n=5, streak=25, nD='12.24(목)', nT='20:30', nNote='', has=True, hasNext=True, nHasT=True, nMk=False, dots=[dict(lb='12/22', a='출석', td=True)])
        pg.evaluate(OLD, old)
        x = pg.evaluate(READ, '#jr-t .jr-card')
        ck('N6 예전에 올린 일지(점이 든 값)도 새 자리에 그려짐', bool(x) and '연속 출석 25회' in x['att'] and '12.24(목)' in x['next'], x)
        pg.evaluate(OLD, dict(has=False))
        x = pg.evaluate(READ, '#jr-t .jr-card')
        ck('N6 예전 첫 수업 일지(값 없음) → 자리가 없을 뿐 깨지지 않음', bool(x) and x['n'] == 0 and '연속' not in x['txt'], x)
        ck('N7 자바스크립트 오류 0', not errs, errs[:2])
        b.close()
    srv.shutdown()
    print()
    print('  %d항목 중 실패 %d' % (n, len(fails)))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(run())
