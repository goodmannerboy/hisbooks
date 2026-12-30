# -*- coding: utf-8 -*-
"""히즈클래스 «화면»(밝게 · 어둡게 · 폰 따라) 시험 — 처음에는 늘 밝게, 어둡게는 고른 폰만(2026-12-30)
python _check/class_scheme_e2e.py            (전부 · 1분 안)
python _check/class_scheme_e2e.py 처음 고르기   (이름이 든 것만)
- 이름: 처음 · 고르기 · 옛기억 · 설치화면 · 미리보기
- 연습 서버(?demo=1)만 씀 · 바깥 요청은 막고 하나하나 적어 0 이어야 맞음
- HIS_SC_ENG=webkit 이면 사파리 쪽으로 · HIS_SC_ROOT=다른 폴더의 파일로 · HIS_SC_SHOTS=폴더 면 그림을 남김(연습 학생만) · 컴퓨터가 붐비면 HIS_SC_MS=25000
"""
import http.server, io, os, socketserver, sys, threading, urllib.parse
sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from PIL import Image
from playwright.sync_api import sync_playwright
REPO = os.environ.get('HIS_SC_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENG = os.environ.get('HIS_SC_ENG') or 'chromium'; SHOT = os.environ.get('HIS_SC_SHOTS') or ''; MS = int(os.environ.get('HIS_SC_MS') or 15000)
AND = 'Mozilla/5.0 (Linux; Android 16; SM-S921N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/149.0.0.0 Mobile Safari/537.36'
SAM = 'Mozilla/5.0 (Linux; Android 16; SM-S921N) AppleWebKit/537.36 (KHTML, like Gecko) SamsungBrowser/30.0 Chrome/143.0.0.0 Mobile Safari/537.36'
IOS = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_7 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/27.0 Mobile/15E148 Safari/604.1'
UA = IOS if ENG == 'webkit' else AND
CREAM, INK = '#F8F4E5', '#0E1311'
bad = []
# 첫 그림부터 <html> 의 모습이 바뀔 때마다 적음(번쩍임 = 한 번이라도 다른 색이 끼면 보임)
LOG = """(() => { const L = window.__dkLog = [], f = () => { const e = document.documentElement; if (e && document.body) { const d = e.classList.contains('dk'); if (L[L.length - 1] !== d) L.push(d); } };
  new MutationObserver(f).observe(document, {attributes: true, childList: true, subtree: true, attributeFilter: ['class']}); })()"""
ST = """() => { const e = document.documentElement, m = document.querySelector('meta[name="theme-color"]:not([media])'), b = [...document.querySelectorAll('[data-act="mescm"]')].filter(x => x.getAttribute('aria-pressed') === 'true').map(x => x.textContent);
  return {dk: e.classList.contains('dk'), tc: m && m.content.toUpperCase(), bg: getComputedStyle(e).getPropertyValue('--bg').trim().toUpperCase(), sh: !!document.querySelector('[data-act="mescm"]'), log: window.__dkLog || null, mem: localStorage.getItem('lec-scheme'), on: b.join()}; }"""


def ck(n, ok, more=''):
    print(('○ ' if ok else '✕ ') + n + ('' if ok else '  → ' + str(more)[:300]))
    if not ok: bad.append(n)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def translate_path(self, path): return os.path.join(REPO, urllib.parse.unquote(path.split('?')[0].split('#')[0]).lstrip('/'))
    def end_headers(self): self.send_header('Cache-Control', 'no-store'); super().end_headers()


class S(socketserver.ThreadingTCPServer):
    daemon_threads = True; request_queue_size = 64
    def handle_error(self, *a): pass


class Run:
    def __enter__(self):
        self.s = S(('127.0.0.1', 0), H); threading.Thread(target=self.s.serve_forever, daemon=True).start()
        self.url = 'http://127.0.0.1:%d/' % self.s.server_address[1]; self.pw = sync_playwright().start(); self.br = getattr(self.pw, ENG).launch(); return self
    def __exit__(self, *a): self.br.close(); self.pw.stop(); self.s.shutdown()
    def page(self, dark=True, ua=UA, mem=None, pre=''):   # dark = 폰이 다크 모드 · mem = 이 폰에 적혀 있던 값(처음 열 때 한 번만 넣음)
        c = self.br.new_context(viewport={'width': 390, 'height': 844}, locale='ko-KR', color_scheme='dark' if dark else 'light', user_agent=ua, has_touch=True, is_mobile=True, service_workers='block'); c._out = []; url = self.url
        def rt(r):
            if 'ytimg.com' not in r.request.url: c._out.append(r.request.url[:90])
            r.abort()
        c.route(lambda u: not u.startswith((url, 'data:', 'blob:')), rt); c.add_init_script(LOG)
        if mem is not None: c.add_init_script("try { if (!sessionStorage.getItem('t-m')) { sessionStorage.setItem('t-m', '1'); localStorage.setItem('lec-scheme', %r); } } catch (e) {}" % mem)
        if pre: c.add_init_script(pre)
        g = c.new_page(); g.set_default_timeout(MS); g._er = []; g.on('pageerror', lambda e: g._er.append(str(e)[:200])); g._c = c; return g


def st(g):   # px = 실제로 보이는 바탕 한 점(이름 판이 열려 있으면 뒤가 어두워지므로 재지 않음)
    x = g.evaluate(ST); x['px'] = None if x['sh'] else Image.open(io.BytesIO(g.screenshot(clip={'x': 3, 'y': 330, 'width': 4, 'height': 4}))).convert('RGB').getpixel((1, 1)); return x
def light(x): return not x['dk'] and x['tc'] == CREAM and x['bg'] != INK and (x['px'] is None or min(x['px']) > 205)
def ink(x): return x['dk'] and x['tc'] == INK and x['bg'] == INK and (x['px'] is None or max(x['px']) < 40)
def pic(g, n):
    if SHOT: os.makedirs(SHOT, exist_ok=True); g.screenshot(path=os.path.join(SHOT, ENG[:2] + '_' + n + '.png'))
def end(g, n): ck(n + ' · 오류 0 · 바깥 요청 0', not g._er and not g._c._out, (g._er, g._c._out[:3])); g._c.close()
def door(R, g): g.goto(R.url + 'class.html?demo=1&pwa=1', wait_until='load'); g.wait_for_selector('#lgName')
def login(g): g.fill('#lgName', '이바다'); g.fill('#lgPin', '2345'); g.keyboard.press('Enter'); g.wait_for_selector('[data-act="me"]'); g.wait_for_timeout(900)
def sheet(g): g.wait_for_selector('[data-act="me"]'); g.wait_for_timeout(600); g.locator('[data-act="me"]').first.click(); g.wait_for_selector('[data-act="mescm"]'); g.wait_for_timeout(500)
def pick(g, v): g.click('[data-act="mescm"][data-v="%s"]' % v); g.wait_for_timeout(250)
def again(g): g.reload(wait_until='load'); g.wait_for_selector('[data-act="me"]'); g.wait_for_timeout(900)


def 처음(R):   # 고른 적이 없는 폰
    for ua, dark, t in ((UA, True, '다크 모드 폰'), (UA, False, '밝은 폰'), (SAM, True, '삼성 인터넷 · 다크 모드 폰')):   # 삼성 인터넷이 화면을 스스로 어둡게 바꾸는 것은 여기서 못 봄(앱이 내는 색만)
        if ENG == 'webkit' and ua == SAM: continue
        g = R.page(dark, ua); door(R, g); x = st(g); ck(t + ' · 로그인 화면이 밝게', light(x) and x['log'] in ([False], []), x); pic(g, 'login_' + ('l' if not dark else 'd' if ua == UA else 'sd'))
        login(g); x = st(g); ck(t + ' · 첫 화면이 밝게 · 폰에 아무것도 안 적음', light(x) and x['mem'] is None, x); pic(g, 'home_' + ('l' if not dark else 'd' if ua == UA else 'sd'))
        g.emulate_media(color_scheme='light' if dark else 'dark'); g.wait_for_timeout(300); x = st(g); ck(t + ' · 켜 둔 채 폰의 밝기가 바뀌어도 밝게', light(x) and True not in x['log'], x)
        g.emulate_media(color_scheme='dark' if dark else 'light'); sheet(g); x = st(g); ck(t + ' · 이름 판 «화면»에서 고른 칸 = 밝게', x['on'] == '밝게', x); pic(g, 'sheet_' + ('l' if not dark else 'd' if ua == UA else 'sd')); end(g, t)


def 고르기(R):   # 어둡게 · 폰 따라 · 밝게 — 고른 대로, 다시 열어도
    g = R.page(True); door(R, g); login(g); sheet(g); pick(g, 'dark'); x = st(g); ck('«어둡게» = 바로 어둡게 · 폰에 적음', ink(x) and x['mem'] == '"dark"' and x['on'] == '어둡게', x); pic(g, 'dark')
    again(g); x = st(g); ck('다시 열어도 어둡게 · 밝은 색이 번쩍이지 않음', ink(x) and x['log'] == [True], x)
    g.emulate_media(color_scheme='light'); g.wait_for_timeout(300); x = st(g); ck('폰이 밝아져도 «어둡게»는 그대로', ink(x), x)
    sheet(g); pick(g, 'auto'); x = st(g); ck('«폰 따라» = 밝은 폰에서 밝게 · 폰에 적음', light(x) and x['mem'] == '"auto"' and x['on'] == '폰 따라', x)
    g.emulate_media(color_scheme='dark'); g.wait_for_timeout(300); x = st(g); ck('«폰 따라» = 폰이 어두워지면 바로 어둡게', ink(x), x)
    again(g); x = st(g); ck('다시 열어도 «폰 따라»가 남음', ink(x) and x['log'] == [True] and x['mem'] == '"auto"', x)
    sheet(g); x = st(g); ck('다시 연 뒤에도 고른 칸 = 폰 따라', x['on'] == '폰 따라', x)
    pick(g, 'light'); x = st(g); ck('«밝게» = 다크 모드 폰에서도 바로 밝게', light(x) and x['mem'] == '"light"' and x['on'] == '밝게', x)
    again(g); x = st(g); ck('다시 열어도 밝게 · 어두운 색이 번쩍이지 않음', light(x) and x['log'] == [False], x); end(g, '고르기')


def 옛기억(R):   # 전부터 골라 둔 폰은 그대로 · 못 읽는 값은 밝게
    for mem, want, t in (('"dark"', ink, '전에 «어둡게»를 고른 폰 = 어둡게'), ('dark', ink, '따옴표 없이 적힌 값도 읽음'), ('"light"', light, '전에 «밝게»를 고른 폰 = 밝게'), ('"zzz"', light, '모르는 값 = 밝게'), ('', light, '빈 값 = 밝게')):
        g = R.page(want is light, mem=mem); door(R, g); x = st(g); ck(t, want(x), x); end(g, t)


def 설치화면(R):   # class-app.html — 같은 기억, 같은 처음 값
    U = 'class-app.html?i=1'
    for ua, dark, mem, want, t in ((UA, True, None, False, '다크 모드 폰 = 밝게'), (UA, False, None, False, '밝은 폰 = 밝게'), (UA, False, '"dark"', True, '«어둡게»를 고른 폰 = 어둡게'), (UA, True, '"auto"', True, '«폰 따라» + 다크 모드 폰 = 어둡게'),
                                   (UA, False, '"auto"', False, '«폰 따라» + 밝은 폰 = 밝게'), (UA, True, '"light"', False, '«밝게»를 고른 폰 = 밝게'), (SAM, True, None, False, '삼성 인터넷 · 다크 모드 폰 = 밝게')):
        if ENG == 'webkit' and ua == SAM: continue
        g = R.page(dark, ua, mem); g.goto(R.url + U, wait_until='load'); g.wait_for_timeout(300); x = st(g); ck('설치 화면 · ' + t, (ink(x) if want else light(x)) and x['log'] in ([want], [] if not want else None), x)
        if mem is None and dark and ua != SAM: pic(g, 'inst_d')
        end(g, '설치 화면 · ' + t)


def 미리보기(R):   # 선생님이 여는 «학생으로 보기»: 골라 봐도 이 기기에 적지 않음(지어낸 선생님 세션)
    tok = """(() => { try { if (window.top === window && !sessionStorage.getItem('t-in')) { sessionStorage.setItem('t-in', '1'); localStorage.setItem('sb-vcfhttzbzgtszpuahibe-auth-token',
  JSON.stringify({ access_token: 'T', refresh_token: 'R', token_type: 'bearer', expires_in: 3600, expires_at: 4102444800, user: { id: 'u1', aud: 'authenticated', email: 'benjamin@his.kr' } })); } } catch (e) {} })()"""
    g = R.page(True, pre=tok); g.goto(R.url + 'class.html?preview=stu-try&w=p', wait_until='load'); g.wait_for_selector('iframe'); f = g.frame_locator('iframe').first
    f.locator('[data-act="me"]').first.wait_for(); g.wait_for_timeout(1200); q = g.frames[1]; ck('학생으로 보기 = 다크 모드 컴퓨터에서도 밝게', not q.evaluate("document.documentElement.classList.contains('dk')"))
    f.locator('[data-act="me"]').first.click(); f.locator('[data-act="mescm"]').first.wait_for(); g.wait_for_timeout(500)
    for k, want in (('dark', True), ('auto', True), ('light', False)):
        f.locator('[data-act="mescm"][data-v="%s"]' % k).click(); g.wait_for_timeout(250); d, m = q.evaluate("document.documentElement.classList.contains('dk')"), g.evaluate("localStorage.getItem('lec-scheme')")   # 안쪽 창의 저장 곳은 그 창의 메모리 → 바깥(이 기기)을 봄
        ck('미리 보기에서 «%s» = 보이기만 하고 적지 않음' % k, d is want and m is None, (d, m))
    ck('미리 보기 · 오류 0', not g._er, g._er); g._c.close()


ALL = [처음, 고르기, 옛기억, 설치화면, 미리보기]
if __name__ == '__main__':
    want = [f for f in ALL if not sys.argv[1:] or f.__name__ in sys.argv[1:]]
    with Run() as R:
        for f in want:
            print('—', f.__name__)
            try: f(R)
            except Exception as ex: ck(f.__name__ + ' 이(가) 끝까지 돌지 못함', False, repr(ex))
    print('모두 맞음' if not bad else '틀림 %d' % len(bad)); sys.exit(1 if bad else 0)
