# -*- coding: utf-8 -*-
"""
반 휴강 · 학생 결석 한 칸 · 휴원일 (his-rest305) — §8-305 · §8-307
-----------------------------------------------------------------
  S 글   — 옛 «결석 미리 등록» 칸이 없음 · 새 칸 하나와 작은 창 하나 · 보강 창 셋과 작은 창은 <main> 밖
  C 반   — 이름 → 날 → 아직 저장 안 됨 → «휴강으로 정하기» → sessions {off:1} → 풀기 → 원래대로
  P 학생 — 이름(초성도) → 날 → 바로 결석 → 다시 누르면 풀림 · 사흘과 사유 · 휴원일은 안 들어감
  G 찾기 — 위쪽 찾기의 «결석 넣기» · «휴강 넣기» → 작은 창
  T 오늘 — 오늘 화면 수업 줄 «옮기기·보강»이 누른 반을 기억
  F 폰   — 390 에서 화면을 내린 채 열어도 보강 창과 작은 창이 화면 안
  H 휴원 — «미리 지정»에 글자판으로 쳐도 없는 날이 안 들어감(Enter 에 한 번만)
  N 공휴일 — «올해 남은 공휴일 한 번에»가 12월에는 다음 해 1월 1일까지 · 다른 달은 올해 것만 · 이미 넣은 날과 적은 이름은 그대로
             2027년 표 = 우주항공청 «2027년도 월력요항»의 24일 · 2026 · 2027 날마다 이름이 있음(다음 해 표를 넣을 때 여기에도 한 줄)

    py _check/his-rest305.py --static              # 브라우저 없이 글만
    py _check/his-rest305.py                       # 글 + 화면(1분쯤)
    py _check/his-rest305.py --file <index.html>   # 다른 판

실제 클라우드에는 아무것도 보내지 않는다(Supabase 요청은 가로채 막음). 이름은 모두 가짜.
"""
import argparse, functools, http.server, io, json, os, re, socketserver, sys, threading

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace', line_buffering=True)
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
ap = argparse.ArgumentParser(); ap.add_argument('--static', action='store_true'); ap.add_argument('--file', default=os.path.join(ROOT, 'index.html')); A = ap.parse_args()
NEW = open(A.file, 'rb').read(); R = []
Y27 = '01.01 02.06 02.07 02.08 02.09 03.01 05.01 05.03 05.05 05.13 06.06 07.17 07.19 08.15 08.16 09.14 09.15 09.16 10.03 10.04 10.09 10.11 12.25 12.27'.split()   # 우주항공청 2026.6.29 발표


def ck(name, cond, info=''):
    R.append(bool(cond)); print('  %s %s%s' % ('OK  ' if cond else '실패', name, '' if cond or info == '' else ' — ' + str(info)[:400]))


def tpl(b):
    s = b.decode('utf-8'); i = s.index('>', s.rindex('<script type="__bundler/template"')) + 1
    return json.JSONDecoder().raw_decode(s[i:].lstrip())[0]


def static():
    t = tpl(NEW); m0, m1 = t.index('<main class="scroll-y"'), t.index('</main>'); inm = lambda x: m0 < t.find(x) < m1
    ck('옛 칸 «결석 미리 등록» 없음', '결석 미리 등록' not in t and 'regSid' not in t)
    ck('새 칸 하나 · 작은 창 하나', t.count('data-pre-reg="1"') == 1 and t.count('data-rs-body="c"') == 1 and t.count('data-rs-body="w"') == 1 and t.count('data-rs-win="1"') == 1)
    ck('새 칸은 main 안 · 작은 창은 main 밖', inm('data-rs-body="c"') and t.count('data-rs-win="1"') == 1 and not inm('data-rs-win="1"'))
    ck('보강 창 셋은 main 밖(폰에서 화면 밖으로 밀리지 않게)', all(t.count('<sc-if value="{{ ' + k + ' }}"') == 1 and not inm('<sc-if value="{{ ' + k + ' }}"') for k in ('mkHubOn', 'mkOn', 'mvOn')))
    ck('찾기 줄 단추', t.count('data-gs-rs="1"') == 1)
    md = r"\d\d\.\d\d"; g = lambda y: re.findall(md, re.search(r"_pubHolT\(\)\{ return \{.*?'%s':\[([^\]]*)\]" % y, t).group(1)); h = t[t.index('_holName(ds){'):t.index('_cdName(data, ds){')]
    fx = re.findall(md, h[h.index('const FX='):h.index('const YR=')]); yr = lambda y: re.findall(md, re.search(r"'%s':\{([^}]*)\}" % y, h).group(1))
    ck('N 2027년 공휴일 = 월력요항 24일', g('2027') == Y27, sorted(set(g('2027')) ^ set(Y27))); ck('N 2026 · 2027 공휴일마다 이름이 있음', all(set(g(y)) <= set(fx + yr(y)) for y in ('2026', '2027')))


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

    def do_GET(self):
        if self.path.split('?')[0] != '/index.html': return super().do_GET()
        self.send_response(200); self.send_header('Content-Type', 'text/html; charset=utf-8'); self.send_header('Content-Length', str(len(NEW))); self.end_headers(); self.wfile.write(NEW)


FIBER = '''() => { const seen=new Set(); const walk=(n,d)=>{ if(!n||d>500||seen.has(n))return null; seen.add(n);
    const s=n.stateNode; if(s&&s.constructor&&s.constructor.name==="StreamableComponent"&&s.logic&&s.logic.state&&s.logic.state.data)return s.logic; return walk(n.child,d+1)||walk(n.sibling,d+1); };
  for(const el of document.querySelectorAll("*")){ const k=Object.keys(el).find(x=>x.startsWith("__reactFiber")); if(!k)continue; let f=el[k]; while(f.return)f=f.return; const L=walk(f,0); if(L){window.__L=L;return true;} } return false; }'''
# 2026.12.23(수) 13:10 — 가상 A반 = 월 · 수 · 금 / 가상 B반 = 화 · 목. 12.25(금)는 휴원일
SEED = r"""()=>{ const L=window.__L, d=JSON.parse(JSON.stringify(L.state.data)); const SC=(ds)=>{ const o={days:ds,times:{}}; ds.forEach(x=>o.times[x]={start:'16:00',end:'18:00'}); return o; };
  const S=(id,name)=>({id,name,registeredAt:'2025.01.02',school:'가온고',grade:'고2',intake:{}});
  Object.assign(d,{staff:{},notices:{},leftStudents:[],deletedStudents:[],alertBlock:{},examSets:[],records:[],exams:[],checkins:{},noShowExcused:{},closedDays:{'2026.12.25':{v:1,t:5}},sessions:{},mkup:{},
    classes:[{id:'c1',name:'가상 A반',owner:'Joey',schedule:SC(['월','수','금']),students:[S('s1','가온이'),S('s2','서새봄')]},{id:'c2',name:'가상 B반',owner:'Dana',schedule:SC(['화','목']),students:[S('s3','다온이')]}]});
  L.setState({data:d,currentUser:'관리자',view:'schedule',scheduleSeg:'stu',schedTop:'cal',activeClassId:'c1',ask:null,mk:null,mv:null,mkHub:false}); const g=document.getElementById('cloud-gate'); if(g)g.remove(); }"""
V = "(k)=>{ const d=window.__L.state.data; return ((d[k[0]]||{})[k[1]]||null); }"
IN = r"""()=>[...document.querySelectorAll('[data-ovl]')].filter(x=>getComputedStyle(x).position==='fixed'&&x.firstElementChild).map(x=>{ const r=x.firstElementChild.getBoundingClientRect(); return [Math.round(r.top),Math.round(r.bottom),innerHeight]; })"""


def boot(b, port, w=1500, h=900, touch=False):
    c = b.new_context(viewport={'width': w, 'height': h}, has_touch=touch, is_mobile=touch, locale='ko-KR', timezone_id='Asia/Seoul', service_workers='block')
    c.route(re.compile(r'https://[^/]*supabase\.co/.*'), lambda r: r.abort()); p = c.new_page(); p.set_default_timeout(8000); p.errs = []
    p.on('pageerror', lambda e: p.errs.append(str(e)[:200])); p.clock.install(time='2026-12-23T13:10:00+09:00')
    p.goto('http://127.0.0.1:%d/index.html' % port, timeout=60000); p.wait_for_timeout(3000)
    for _ in range(16):
        if p.evaluate(FIBER): break
        p.wait_for_timeout(500)
    p.evaluate(SEED); p.wait_for_timeout(900); return p


def pc(b, port):
    p = boot(b, port); c = p.locator('[data-pre-reg]:visible').first; f = c.locator('[data-rs-in=c]'); day = lambda w, d: w.locator('.rsd[data-d="%s"]' % d)
    v = lambda *k: p.evaluate(V, list(k)); say = lambda x: (f.fill(x), p.wait_for_timeout(350))
    # 반
    say('a반'); day(c, '2026.12.28').click(); p.wait_for_timeout(250)
    ck('C 날을 눌러도 아직 저장 안 됨 · 묻는 줄', v('sessions', 'c1|2026.12.28') is None and '휴강할까요' in c.locator('[data-rs-strip=ask]').inner_text())
    c.locator('[data-rs-act=go]').click(); p.wait_for_timeout(350); ck('C «휴강으로 정하기» → 저장', (v('sessions', 'c1|2026.12.28') or {}).get('off') == 1, v('sessions', 'c1|2026.12.28'))
    c.locator('[data-rs-act=back]').click(); p.wait_for_timeout(400); p.locator('[data-ask-go]').click(); p.wait_for_timeout(400); o = v('sessions', 'c1|2026.12.28'); ck('C «휴강 풀기» → 원래대로', not (o and o.get('off') and not o.get('del')), o)
    # 학생
    say('ㄱㅇㅇ'); ck('P 초성으로 찾음 · 오는 날만 나옴', c.locator('[data-rs-row=s]').count() == 1 and c.locator('.rsd[data-d]:not([data-d=""])').first.get_attribute('data-d') == '2026.12.23' and day(c, '2026.12.24').count() == 0, c.inner_text()[:200])
    day(c, '2026.12.25').click(); p.wait_for_timeout(250); ck('P 휴원일은 안 들어감', v('noShowExcused', 's1|2026.12.25') is None)
    day(c, '2026.12.28').click(); p.wait_for_timeout(300); ck('P 한 번 누르면 바로 결석', (v('noShowExcused', 's1|2026.12.28') or {}).get('v') == 1)
    day(c, '2026.12.28').click(); p.wait_for_timeout(300); ck('P 다시 누르면 풀림', (v('noShowExcused', 's1|2026.12.28') or {}).get('del') == 1)
    for d in ('2026.12.28', '2026.12.30', '2027.01.01'): day(c, d).click(); p.wait_for_timeout(200)
    c.locator('.rsv', has_text='병결').click(); p.wait_for_timeout(300); ck('P 사흘 + 사유', all((v('noShowExcused', 's1|' + d) or {}).get('reason') == '병결' for d in ('2026.12.28', '2026.12.30', '2027.01.01')))
    ck('P 아래 목록에 세 줄', c.locator('[data-rs-list] .rsl').count() == 3, c.locator('[data-rs-list]').inner_text()[:200])
    # 휴원일 자판
    I = p.locator('[data-hol-card]:visible input[type=date]').first; bx = I.bounding_box(); p.mouse.click(bx['x'] + 16, bx['y'] + bx['height'] / 2)
    p.keyboard.type('2026', delay=50); p.keyboard.press('ArrowRight'); p.keyboard.type('1231', delay=50)
    p.wait_for_timeout(200); mid = p.evaluate("()=>Object.keys(window.__L.state.data.closedDays)"); p.keyboard.press('Enter'); p.wait_for_timeout(350); K = p.evaluate("()=>Object.keys(window.__L.state.data.closedDays)")
    ck('H 치는 동안에는 저장 안 됨 · 없는 날이 안 생김', mid == ['2026.12.25'] and all(re.match(r'^20\d\d\.(0[1-9]|1[0-2])\.[0-3]\d$', k) for k in K), [mid, K])
    # 위쪽 찾기
    for q, bt, r in (('서새봄', '결석 넣기', 's'), ('b반', '휴강 넣기', 'c')):
        p.evaluate("()=>window.__L.openGlobalSearch()"); p.wait_for_timeout(300); p.locator('#gs-input').fill(q); p.wait_for_timeout(400); x = p.locator('[data-gs-rs]', has_text=bt); n = x.count()
        if n: x.first.click(); p.wait_for_timeout(450)
        w = p.locator('[data-rs-win]'); ck('G 찾기 «%s» → 작은 창에 그 이름이 펼쳐짐' % bt, n == 1 and w.locator('[data-rs-row=%s][data-rs-open=y] .rsd' % r).count() >= 6, n); p.keyboard.press('Escape'); p.wait_for_timeout(300); ck('G Esc 로 닫힘', w.count() == 0)
    # 오늘 화면
    p.evaluate("()=>window.__L.openMkHub('c1')"); p.wait_for_timeout(300); p.evaluate("()=>window.__L.renderVals().mkHubClass()"); p.wait_for_timeout(300); m = p.evaluate("()=>window.__L.state.mv"); ck('T 누른 반을 기억(반 · 오늘 날짜를 다시 안 고름)', bool(m) and m.get('cid') == 'c1' and m.get('from') == '2026.12.23', m)
    ck('화면 오류 없음', not p.errs, p.errs); p.context.close()


def hol(b, port):
    p = boot(b, port); K = "()=>{ const L=window.__L, m=L._cdNorm(L.state.data.closedDays); return Object.keys(m).filter(k=>m[k].v===1).sort(); }"; own = {'2026.12.25': {'v': 1, 't': 7, 'nm': '성탄 휴원'}, '2027.01.01': {'v': 1, 't': 7, 'nm': '새해 휴원'}}
    put = "(h)=>{ const L=window.__L, d=JSON.parse(JSON.stringify(L.state.data)); d.closedDays=h; L.setState({data:d,view:'schedule',scheduleSeg:'stu',schedTop:'cal'}); }"
    for now, had, want in (('2026-12-23', own, ['2026.12.25', '2027.01.01']), ('2026-12-26', {'2026.12.25': {'v': 1, 't': 5}}, ['2026.12.25', '2027.01.01']), ('2026-12-31', {}, ['2027.01.01']),
                           ('2027-01-04', {}, ['2027.' + x for x in Y27[1:]]), ('2027-11-20', {}, ['2027.12.25', '2027.12.27']), ('2027-12-03', {}, ['2027.12.25', '2027.12.27', '2028.01.01'])):
        p.clock.set_system_time(now + 'T13:10:00+09:00'); p.evaluate(put, had); p.wait_for_timeout(500); c = p.locator('[data-hol-card]:visible').first; dec = now[5:7] == '12'
        ck('N %s 귀띔' % now, ('내년 1월 1일을 넣습니다' in c.inner_text()) == dec and ('법정공휴일(대체휴일 포함)' in c.inner_text()) != dec, c.inner_text()[:300])
        c.get_by_text('올해 남은 공휴일 한 번에').click(); p.wait_for_timeout(400)   # 앱의 «오늘»은 잠깐 기억하는 값이라 날짜는 앞으로만 돌린다
        if had is own: ck('N 이미 넣은 날과 적은 이름은 그대로', p.evaluate("()=>window.__L.state.data.closedDays") == own, p.evaluate("()=>window.__L.state.data.closedDays"))
        ck('N %s 에 누르면 %d일' % (now, len(want)), p.evaluate(K) == want, p.evaluate(K))
    ck('N 넣은 날이 «신정»으로 보임', '2028.01.01' in c.inner_text() and '신정' in c.inner_text(), c.inner_text()[:300])
    ck('화면 오류 없음(공휴일)', not p.errs, p.errs); p.context.close()


def phone(b, port):
    p = boot(b, port, 390, 844, True); p.evaluate("()=>{ const m=document.querySelector('main'); if(m.scrollHeight>m.clientHeight+50) m.scrollTop=1200; window.scrollTo(0,1200); }"); p.wait_for_timeout(300)
    for nm, js in (('보강 창', "()=>window.__L.openMove('c1','2026.12.28')"), ('작은 창', "()=>{ window.__L.setState({mv:null}); window.__L._rsGo('s','s2','서새봄'); }")):
        p.evaluate(js); p.wait_for_timeout(500); L = p.evaluate(IN); ck('F 폰: %s이 화면 안' % nm, len(L) == 1 and L[0][0] >= 0 and L[0][1] <= L[0][2], L)
    s = p.locator('[data-rs-win] .rsd').evaluate_all("L=>L.map(e=>{const r=e.getBoundingClientRect();return [Math.round(r.width),Math.round(r.height)]})"); ck('F 폰: 날짜 단추 44 이상', len(s) >= 6 and all(min(x) >= 44 for x in s), s)
    ck('화면 오류 없음(폰)', not p.errs, p.errs); p.context.close()


static()
if not A.static:
    from playwright.sync_api import sync_playwright
    os.chdir(ROOT); sv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=ROOT)); sv.daemon_threads = True; threading.Thread(target=sv.serve_forever, daemon=True).start()
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for fn in (pc, hol, phone):
            try: fn(b, sv.server_address[1])
            except Exception as e: ck(fn.__name__ + ' 끝까지 돎', False, e)
        b.close()
print('\n%s — 통과 %d · 실패 %d' % ('전부 통과' if all(R) else '실패 있음', sum(R), len(R) - sum(R))); sys.exit(0 if all(R) else 1)
