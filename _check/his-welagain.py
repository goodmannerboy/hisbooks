# -*- coding: utf-8 -*-
"""웰컴 카드 다시 열기(§8-352) — 상담 창 위쪽 «웰컴 카드» 단추
이미 등록한 학생의 웰컴 카드와 안내 글을 다시 받는다. 창만 열 뿐 등록일 · 반 · 명단은 그대로여야 한다.
가짜 학생만 쓰고 바깥 요청(서버)은 모두 막는다.   python _check/his-welagain.py [앱 폴더] [화면을 담을 폴더]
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

SEED = """()=>{ const L=window.__L, d=JSON.parse(JSON.stringify(L.state.data));
  d.staff={}; d.notices={}; d.reports=[]; d.records=[]; d.exams=[]; d.monthlyComments={}; d.checkins={}; d.sessions={}; d.mkup={}; d.closedDays={}; d.leftStudents=[]; d.deletedStudents=[]; d.counsels=[];
  const it={ parentContact:'010-0000-0001', date:'2026.08.05' };
  d.classes=[{ id:'K1', name:'시험 가반', owner:'관리자', schedule:{ days:['화','목'], times:{} }, students:[
    { id:'a', name:'김가온', registeredAt:'2026.08.09', enrollDate:'2026.08.07', enrollConfirmed:true, intake:it },
    { id:'b', name:'이나래', registeredAt:'2025.03.02' },
    { id:'c', name:'박다온', pending:true, intake:it },
    { id:'e', name:'최라온', registeredAt:'2025.01.02', enrollDate:'2025.01.02', enrollConfirmed:true, withdrawn:true, withdrawnAt:'2026.05.01' } ] }];
  const g=document.getElementById('cloud-gate'); if(g) g.remove();
  L.setState({ data:d, currentUser:'관리자', schedTeacher:'', view:'home', activeClassId:'K1', status:'' });
  window.__n=0; const p=L.persist; L.persist=function(){ window.__n++; return p.apply(this, arguments); };
  window.__img=[]; window.__txt=[];
  Object.defineProperty(navigator,'clipboard',{ configurable:true, value:{
    write:async(a)=>{ for(const it of a){ let b=await it.getType('image/png'); const m=await createImageBitmap(b); window.__img.push([m.width,m.height,b.size]); } },
    writeText:async(t)=>{ window.__txt.push(t); } } }); }"""

WIN = """()=>{ const w=document.querySelector('[data-welw]'); if(!w) return null; const T=(e)=>e.textContent.replace(/\\s+/g,' ').trim(), L=window.__L, k=L.__k3w||{};
  return { ttl:w.firstElementChild.getAttribute('aria-label'), txt:T(w), btn:[...w.querySelectorAll('button')].filter(b=>b.offsetWidth>0).map(T), date:L._welV(L.state.welcomeSid,'welcomecap').date, st:k.st||'' }; }"""
HEAD = """()=>{ const h=document.querySelector('[data-win-head="ik"]'); if(!h) return null; const T=(e)=>e.textContent.replace(/\\s+/g,' ').trim(), r=h.getBoundingClientRect(), v=[...h.querySelectorAll('button')].filter(b=>b.offsetWidth>0);
  return { btn:v.map(T), out:v.filter(b=>{ const q=b.getBoundingClientRect(); return q.right>r.right+1||q.left<r.left-1||q.right>innerWidth+1; }).map(T), y:v.map(b=>Math.round(b.getBoundingClientRect().top+b.offsetHeight/2)), wide:document.documentElement.scrollWidth-innerWidth }; }"""
GUIDE = '[히즈어학원] 히즈클래스 앱 설치 안내\n아래 링크를 누르신 뒤, 위 그림의 1 · 2 · 3 차례대로 하시면 됩니다.\nhttps://goodmannerboy.github.io/hisbooks/class.html?i=1'


def run():
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=ROOT)); srv.daemon_threads = True
    port = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
    fails, n = [], 0

    def ck(desc, ok, extra=''):
        nonlocal n
        n += 1
        print('  %s %s%s' % ('OK ' if ok else '실패', desc, '' if ok else '  ← ' + str(extra)[:400]), flush=True)
        if not ok:
            fails.append(desc)

    with sync_playwright() as p:
        b = p.chromium.launch(args=['--disable-audio-output'])
        ctx = b.new_context(viewport={'width': 1500, 'height': 950}, timezone_id='Asia/Seoul', locale='ko-KR')
        ctx.route('**/*supabase.co/**', lambda r: r.abort())
        pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('dialog', lambda d: d.accept())
        pg.clock.install(time='2026-12-31T20:10:00+09:00')
        pg.goto('http://127.0.0.1:%d/index.html' % port, wait_until='load')
        for _ in range(60):
            if pg.evaluate(FIBER) and pg.evaluate("()=>!!(window.__L.state&&window.__L.state.data)"):
                break
            pg.wait_for_timeout(500)
        pg.add_style_tag(content='#his-splash{display:none!important}')
        pg.evaluate(SEED); pg.wait_for_timeout(400)
        data = lambda: pg.evaluate("()=>JSON.stringify(window.__L.state.data)")
        saves = lambda: pg.evaluate("()=>window.__n")
        shot = lambda nm: SHOT and pg.screenshot(path=os.path.join(SHOT, nm + '.png'))
        done = "()=>['ok','no'].includes((window.__L.__k3w||{}).st)"

        def head(sid):
            pg.evaluate("(x)=>window.__L.openIntake(x)", sid); pg.wait_for_selector('[data-win-head="ik"]', timeout=15000); pg.wait_for_timeout(400)
            return pg.evaluate(HEAD)

        def shut():
            pg.evaluate("()=>window.__L.closeIntake()"); pg.wait_for_timeout(400)

        print('■ 등록 확정한 학생(8월에 등록)')
        h = head('a'); shot('1_머리')
        ck('«등록됨 ✓» 바로 옆에 «웰컴 카드»', h['btn'][-3:] == ['등록됨 ✓', '웰컴 카드', '닫기'], h)
        ck('한 줄에 나란히 · 넘치는 단추 없음', not h['out'] and max(h['y']) - min(h['y']) <= 3, h)
        d0, s0 = data(), saves()
        pg.click('[data-wel-re]'); pg.wait_for_selector('[data-welw]', timeout=8000); pg.wait_for_function(done, timeout=30000); pg.wait_for_timeout(400)
        w = pg.evaluate(WIN); shot('2_창')
        ck('제목 = «김가온 웰컴 카드»(«등록 확정»이라고 하지 않음)', w['ttl'] == '김가온 웰컴 카드' and '등록 확정' not in w['txt'], w)
        ck('단추 셋 = 그림 복사 · 안내 글 복사 · 닫기(«방금 등록 취소» 없음)', len(w['btn']) == 3 and '그림 복사' in w['btn'][0] and '안내 글 복사' in w['btn'][1] and w['btn'][2] == '닫기', w)
        ck('카드의 날짜 = 처음 등록한 날(오늘 아님)', w['date'] == '2026.08.07' and w['st'] == 'ok', w)
        pg.click('[data-welw] button[data-cp-btn="welcome"]'); pg.wait_for_function("()=>window.__img.length>0", timeout=30000)
        im = pg.evaluate("()=>window.__img"); ck('«그림 복사» = 1360 × 2120 그림 한 장', len(im) == 1 and im[0][:2] == [1360, 2120] and im[0][2] > 300000, im)
        pg.click('[data-welw] button[data-cp-btn="weltxt"]'); pg.wait_for_function("()=>window.__txt.length>0", timeout=8000)
        ck('«안내 글 복사» = 세 줄 그대로', pg.evaluate("()=>window.__txt") == [GUIDE], pg.evaluate("()=>window.__txt"))
        pg.locator('[data-welw] button', has_text='닫기').click(); pg.wait_for_timeout(400)
        ck('닫으면 상담 창으로 돌아옴', pg.evaluate(WIN) is None and pg.evaluate(HEAD) is not None)
        ck('학생 자료는 한 글자도 안 바뀌고 저장도 하지 않음', data() == d0 and saves() == s0, (saves(), s0))
        shut()

        print('■ 명단에서 바로 더한 학생(등록 확정을 누른 적 없음)')
        h = head('b'); ck('«웰컴 카드»가 있음', '웰컴 카드' in h['btn'], h)
        d0 = data(); pg.click('[data-wel-re]'); pg.wait_for_function(done, timeout=30000); pg.wait_for_timeout(300); w = pg.evaluate(WIN)
        ck('이름과 날짜가 그 학생의 것(명단에 적힌 등록일)', w['ttl'] == '이나래 웰컴 카드' and w['date'] == '2025.03.02' and w['st'] == 'ok', w)
        pg.locator('[data-welw] button', has_text='닫기').click(); pg.wait_for_timeout(300); ck('자료 그대로', data() == d0); shut()

        print('■ 퇴원생 · 접수 대기')
        h = head('e'); ck('퇴원생에게는 없음', '웰컴 카드' not in h['btn'], h); shut()
        h = head('c'); ck('접수 대기에는 없음(«✓ 등록 확정»만)', '웰컴 카드' not in h['btn'] and any('등록 확정' in x for x in h['btn']), h)
        pg.get_by_text('✓ 등록 확정', exact=True).last.click(); pg.wait_for_selector('[data-welw]', timeout=10000); pg.wait_for_function(done, timeout=30000); pg.wait_for_timeout(300); w = pg.evaluate(WIN)
        ck('처음 확정할 때는 전과 같음(제목 «등록 확정» · «방금 등록 취소» 있음 · 오늘 날짜)', w['ttl'] == '박다온 등록 확정' and '방금 등록 취소' in w['btn'] and len(w['btn']) == 4 and w['date'] == '2026.12.31', w)
        pg.locator('[data-welw] button', has_text='닫기').click(); pg.wait_for_timeout(300)
        h = pg.evaluate(HEAD); ck('확정하고 닫으면 그 자리에 «웰컴 카드»가 생김', h and '웰컴 카드' in h['btn'], h)
        pg.click('[data-wel-re]'); pg.wait_for_function(done, timeout=30000); pg.wait_for_timeout(200); w = pg.evaluate(WIN)
        ck('바로 다시 열어도 «방금 등록 취소»는 없음', w['ttl'] == '박다온 웰컴 카드' and len(w['btn']) == 3, w)
        pg.locator('[data-welw] button', has_text='닫기').click(); pg.wait_for_timeout(200); shut()

        print('■ 좁은 화면')
        for wd in (1280, 768, 390):
            pg.set_viewport_size({'width': wd, 'height': 844}); h = head('a'); shot('3_폭%d' % wd)
            ck('폭 %d : 단추가 창 밖으로 안 나감' % wd, not h['out'] and h['wide'] <= 1, h)
            if wd == 390:
                pg.click('[data-wel-re]'); pg.wait_for_function(done, timeout=30000); pg.wait_for_timeout(300); shot('4_폰창')
                ck('폰에서도 창이 화면 안에 들어옴', pg.evaluate("()=>{ const r=document.querySelector('[data-welw]>div').getBoundingClientRect(); return r.left>=0&&r.right<=innerWidth&&r.top>=0&&r.bottom<=innerHeight; }"))
                pg.locator('[data-welw] button', has_text='닫기').click(); pg.wait_for_timeout(200)
            shut()
        ck('화면 오류 없음', not errs, errs[:3]); b.close()
    print('\n%d개 가운데 실패 %d' % (n, len(fails))); return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(run())
