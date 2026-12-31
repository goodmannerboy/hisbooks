# -*- coding: utf-8 -*-
"""밤 12시에 끝나는 수업(§8-354) — 끝 시간 «24:00»
«22:30 ~ 24:00» 반: 수업 시간 칸 · 수업 이동 창(시간만 변경 · 다른 날로 보강)이 24:00 을 그대로 받고, 하원 칸은 23:59 로 채운다(서버가 23:59 까지만 읽음).
틀린 시간을 알리는 줄과 «오후 6:30인가요?»는 그대로여야 한다. 학생이 없는 반 아래에 초록 토막이 남지 않는다.
가짜 반만 쓰고 바깥 요청(서버)은 모두 막는다.   python _check/his-end24.py [앱 폴더] [화면을 담을 폴더]
"""
import io, os, sys, threading, functools, http.server, socketserver

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(HERE)
SHOT = sys.argv[2] if len(sys.argv) > 2 else ''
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

SEED = """()=>{ const L=window.__L, d=JSON.parse(JSON.stringify(L.state.data)), T=(s,e)=>({start:s,end:e});
  d.staff={}; d.notices={}; d.reports=[]; d.records=[]; d.exams=[]; d.monthlyComments={}; d.checkins={'a|2026.12.30':{in:'22:31',t:1}}; d.sessions={}; d.mkup={}; d.closedDays={}; d.leftStudents=[]; d.deletedStudents=[]; d.counsels=[];
  d.classes=[{ id:'K2', name:'시험 빈반', owner:'관리자', schedule:{ days:['수','금'], times:{ '수':T('22:30','24:00'), '금':T('21:00','22:30') } }, students:[] },
    { id:'K1', name:'시험 밤반', owner:'관리자', schedule:{ days:['수','금'], times:{ '수':T('22:30','24:00'), '금':T('21:00','22:30') } }, students:[{ id:'a', name:'김가온', registeredAt:'2026.08.09' }] }];
  const g=document.getElementById('cloud-gate'); if(g) g.remove();
  L.setState({ data:d, currentUser:'관리자', schedTeacher:'', view:'admin', adminSeg:'student', activeClassId:'K1', status:'', tmAsk:{}, schedCfgOpenId:'K2' }); }"""
END = "()=>window.__L.state.data.classes[0].schedule.times['수'].end"
BAR = """()=>[...document.querySelectorAll('div')].filter(e=>/^4px/.test(e.style.borderLeft||'') && e.style.marginBottom==='18px' && e.offsetWidth>0).map(e=>({ h:e.offsetHeight, n:e.querySelectorAll('[data-st-row]').length, c:getComputedStyle(e).borderLeftColor }))"""


def run():
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=ROOT)); srv.daemon_threads = True
    port = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
    fails, n = [], 0

    def ck(desc, ok, extra=''):
        nonlocal n
        n += 1
        print('  %s %s%s' % ('OK ' if ok else '실패', desc, '' if ok else '  ← ' + str(extra)[:300]), flush=True)
        if not ok:
            fails.append(desc)

    with sync_playwright() as p:
        b = p.chromium.launch(args=['--disable-audio-output'])
        ctx = b.new_context(viewport={'width': 1500, 'height': 950}, timezone_id='Asia/Seoul', locale='ko-KR')
        ctx.route('**/*supabase.co/**', lambda r: r.abort())
        pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('dialog', lambda d: d.accept())
        pg.clock.install(time='2026-12-30T23:20:00+09:00')
        pg.goto('http://127.0.0.1:%d/index.html' % port, wait_until='load')
        for _ in range(60):
            if pg.evaluate(FIBER) and pg.evaluate("()=>!!(window.__L.state&&window.__L.state.data)"):
                break
            pg.wait_for_timeout(500)
        pg.add_style_tag(content='#his-splash{display:none!important}')
        pg.evaluate(SEED); pg.wait_for_timeout(900); J = pg.evaluate
        shot = lambda f: SHOT and pg.screenshot(path=os.path.join(SHOT, f))
        # 1) 수업 시간 칸
        E = pg.locator('input[placeholder="19:00"]:visible').first; Q = pg.locator('[data-tm-ask]:visible')

        def put(v):
            E.click(); E.press('Control+A'); pg.keyboard.type(v, delay=20); E.evaluate('e=>e.blur()'); pg.wait_for_timeout(350); return J(END), Q.count(), (Q.inner_text() if Q.count() else '')
        for v in ('24:00', '2400', '24시', '0:00', '00:00'):
            r = put(v); ck('수업 끝 칸 «%s» → 24:00 · 안내 없음' % v, r[:2] == ('24:00', 0), r)
            if v == '24:00':
                shot('1_끝칸.png')
        r = put('24:30'); ck('«24:30»은 여전히 알림', r[1] == 1 and '알아볼 수 없어요' in r[2], r)
        r = put('25:00'); ck('«25:00»도 여전히 알림', r[1] == 1 and '알아볼 수 없어요' in r[2], r)
        r = put('2230'); ck('«2230» → 22:30', r[:2] == ('22:30', 0), r)
        r = put('8:30'); ck('«8:30»은 여전히 «오후 8:30인가요?»', r[1] == 1 and '오후 8:30인가요?' in r[2], r)
        ck('시작 칸은 24:00 을 받지 않음', J("()=>[window.__L._mvTm('24:00'),window.__L._mvTm('0:00'),window.__L._mvTm('9:30')]") == [None, '00:00', '09:30'])
        put('24:00')
        # 2) 학생 없는 반의 초록 토막
        bar = J(BAR); e0 = [x for x in bar if x['n'] == 0]; e1 = [x for x in bar if x['n']]
        ck('학생이 없는 반 아래에 초록 토막 없음 · 학생이 있는 반은 선 그대로', bool(e0) and bool(e1) and all(x['c'] == 'rgba(0, 0, 0, 0)' for x in e0) and all(x['c'] != 'rgba(0, 0, 0, 0)' for x in e1), bar)
        # 3) 수업 이동 창
        MV = "()=>{ const m=window.__L.state.mv||{}; return [m.start,m.end,m.err||'',!!m.done]; }"; OV = "(d)=>{ const o=(window.__L.state.data.sessions||{})['K1|'+d]||{}; return [o.start||'',o.end||'',o.off||0,o.to||'']; }"
        go = lambda x: (J("()=>{ window.__L.%s }" % x), pg.wait_for_timeout(400))
        conf = lambda: (pg.locator('button.z3bg:visible').last.click(), pg.wait_for_timeout(500))
        go("openMove('K1','2027.01.06')"); pg.locator('[data-mv-time]').click(); pg.wait_for_timeout(300)
        S = pg.locator('[data-mv-ts]'); I = pg.locator('[data-mv-te]'); S.fill('22:00'); S.evaluate('e=>e.blur()'); I.fill('24:00'); I.evaluate('e=>e.blur()'); pg.wait_for_timeout(250); shot('2_시간만.png'); conf()
        ck('시간만 변경 22:00 ~ 24:00 이 저장됨', J(OV, '2027.01.06')[:2] == ['22:00', '24:00'], (J(MV), J(OV, '2027.01.06')))
        go("setState({ mv:null })"); go("openMove('K1','2027.01.08')"); pg.locator('[data-mv-time]').click(); pg.wait_for_timeout(300)
        for _ in range(3):
            pg.locator('[data-mv-shift="30"]').click(); pg.wait_for_timeout(200)
        ck('+30분 세 번 = 22:30 ~ 24:00', J(MV)[:2] == ['22:30', '24:00'], J(MV)); pg.locator('[data-mv-shift="30"]').click(); pg.wait_for_timeout(200)
        ck('자정을 넘기는 +30분은 멈춤', J(MV)[:2] == ['22:30', '24:00'], J(MV)); go("setState({ mv:null })")
        go("openMove('K1','2027.01.13')"); go("_mvSet('to','2027.01.14')"); conf()
        ck('24:00 에 끝나는 수업을 다른 날로 보강', J(OV, '2027.01.14')[:2] == ['22:30', '24:00'], (J(MV), J(OV, '2027.01.13'), J(OV, '2027.01.14'))); go("setState({ mv:null })")
        # 4) 하원 칸
        go("setState({ view:'admin', adminSeg:'checkin', activeClassId:'K1' })"); pg.wait_for_timeout(500)
        x = pg.evaluate("""()=>{ const b=[...document.querySelectorAll('button')].filter(b=>b.offsetWidth>0 && /하원/.test(b.textContent) && !/취소/.test(b.textContent)); return b.map(e=>e.textContent.trim()).slice(0,8); }""")
        bt = pg.locator('button:visible', has_text='하원').filter(has_not_text='취소')
        for k in range(bt.count()):
            bt.nth(k).click(); pg.wait_for_timeout(400)
            if pg.locator('[data-ck-out-in]').count():
                break
        O = pg.locator('[data-ck-out-in]'); ck('하원 창이 열리고 23:59 로 채워짐', O.count() == 1 and O.input_value() == '23:59', (x, O.count() and O.input_value())); shot('3_하원.png')
        if O.count():
            O.fill('24:00'); O.press('Enter'); pg.wait_for_timeout(500)
        o = J("()=>(window.__L.state.data.checkins['a|2026.12.30']||{}).out||''"); ck('«24:00»으로 쳐도 23:59 로 저장(서버가 읽는 값)', o == '23:59' and O.count() == 0, o)
        ck('화면 오류 없음', not errs, errs[:2]); b.close()
    srv.shutdown()
    print('%d개 가운데 실패 %d' % (n, len(fails)))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(run())
