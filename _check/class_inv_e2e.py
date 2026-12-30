# -*- coding: utf-8 -*-
"""히즈클래스 «학생마다 자기 설치 링크»(IV1 · §8-320) 화면 시험
python _check/class_inv_e2e.py             (전부 · 2분쯤)
python _check/class_inv_e2e.py 설치 보내기    (이름이 든 것만 · 한 가지씩은 20초 안)
- 이름: 설치갤럭시 · 설치아이폰 · 아이폰화살표 · 앱안안내 · 설치카톡 · 설치못씀 · 첫화면 · 첫화면둘째폰 · 첫화면끊김 · 첫화면시험링크 · 그대로 · 넘김 · 미리보기 · 보내기 · 내보내기 · 링크취소 · 보내기폰 · 권한
- 진짜 서버는 부르지 않음: 연습 서버(?demo=1)만 쓰고, 설치 화면이 묻는 lec_inv_peek 하나만 가짜 답 · 그 밖의 바깥 요청은 막고 하나하나 적어 0 이어야 맞음
- HIS_INV_SHOTS=폴더 면 그림을 남김(연습 학생만) · 컴퓨터가 붐비면 HIS_INV_MS=25000 · HIS_INV_ENG=webkit 이면 사파리 쪽으로 · HIS_INV_ROOT=다른 폴더의 파일로
"""
import http.server, json, os, re, socketserver, sys, threading, urllib.parse
sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
REPO = os.environ.get('HIS_INV_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOT = os.environ.get('HIS_INV_SHOTS') or ''
MS = int(os.environ.get('HIS_INV_MS') or 9000)
ENG = os.environ.get('HIS_INV_ENG') or 'chromium'
AND = 'Mozilla/5.0 (Linux; Android 14; SM-S921N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/149.0.0.0 Mobile Safari/537.36'
IOS = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_7 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/26.1 Mobile/15E148 Safari/604.1'
IOS18 = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.5 Mobile/15E148 Safari/604.1'
IOS27 = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_7 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/27.0 Mobile/15E148 Safari/604.1'   # iOS 27 도 «18_7»로 적힘 → 판은 Version 으로만
PAD = 'Mozilla/5.0 (iPad; CPU OS 18_7 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/27.0 Mobile/15E148 Safari/604.1'
CRI = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_7 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) CriOS/149.0.0.0 Mobile/15E148 Safari/604.1'
WAY = ('주소 왼쪽', '오른쪽 아래', '아래 가운데')   # 아이폰 사파리의 «공유» 자리: 27 부터 · 26 · 18 까지
KAK = 'Mozilla/5.0 (Linux; Android 14; SM-S918N Build/UP1A; wv) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/131.0.0.0 Mobile Safari/537.36;KAKAOTALK 2511700'
PC = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/149.0.0.0 Safari/537.36'
CODE = '0123456789abcdef0123456789abcdef'
HN, BD, GR = 's1001|김하늘', 's1002|이바다', 's1003|박구름'
CORS = {'access-control-allow-origin': '*', 'access-control-allow-headers': '*', 'access-control-allow-methods': '*'}
from playwright.sync_api import sync_playwright
bad = []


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


# 설치 화면: 크롬의 설치 물음 · 이미 깔렸는지 · 다른 앱으로 넘기기를 흉내
INST = "navigator.getInstalledRelatedApps=function(){return Promise.resolve(window.__inst?[{platform:'webapp'}]:[])};window.__appGo=function(u){(window.__gone=window.__gone||[]).push(u)}"
FAKE = "var e=new Event('beforeinstallprompt',{cancelable:true});e.prompt=function(){window.__asked=(window.__asked||0)+1;return Promise.resolve()};e.userChoice=new Promise(function(r){window.__choose=function(o){r({outcome:o})}});window.dispatchEvent(e)"
# 선생님 화면: 복사 · 공유 창 흉내
COPY = """window.__cp=[];window.__sh=[];window.__cpMode='ok';window.__shMode='ok';(function(){
  function er(n){var e=new Error(n);e.name=n;return e}
  var cb={writeText:function(t){if(window.__cpMode!=='ok')return Promise.reject(er('NotAllowedError'));window.__cp.push(t);return Promise.resolve()},
    write:function(a){return Promise.resolve(a[0].__d['text/plain']).then(function(b){return b.text()}).then(function(t){if(window.__cpMode!=='ok')throw er('NotAllowedError');window.__cp.push(t)})}};
  try{Object.defineProperty(navigator,'clipboard',{configurable:true,get:function(){return cb}})}catch(e){}
  window.ClipboardItem=function(d){this.__d=d};
  if(%s)navigator.share=function(o){if(window.__shMode!=='ok')return Promise.reject(er(window.__shMode));window.__sh.push(o);return Promise.resolve()};
  else{try{delete Navigator.prototype.share}catch(e){}}
})();"""
VIEW = "() => { var i = document.querySelector('.iv'); return i ? i.getAttribute('data-k') : document.querySelector('#lgName') ? 'login' : document.querySelector('.cons.ob') ? 'consent' : document.querySelector('.alst') ? 'alst' : document.querySelector('.hd, .tabs, .k3h, [data-act=s1more], .row') ? 'list' : '?'; }"
FIT = "() => { var b = document.querySelector('.iv'), g = b.querySelector('.iv-go'), r = g ? g.getBoundingClientRect() : { bottom: 0 }; return { over: document.documentElement.scrollWidth > innerWidth || document.documentElement.scrollHeight > innerHeight + 1, go: r.bottom <= innerHeight - 8, rows: Array.prototype.map.call(b.querySelectorAll('.iv-b li span'), function (x) { return x.textContent; }), h: (b.querySelector('.iv-h') || {}).textContent || '', btn: g ? g.textContent : '', rec: b.querySelectorAll('.cis li').length, t: b.querySelector('.iv-t').textContent, all: b.innerText }; }"


class Run:
    def __enter__(self):
        while 1:   # 크롬이 막는 문 번호가 걸리면 다시 고름
            self.s = S(('127.0.0.1', 0), H)
            if self.s.server_address[1] not in (1719, 1720, 1723, 2049, 3659, 4045, 4190, 5060, 5061, 6000, 6566, 6665, 6666, 6667, 6668, 6669, 6679, 6697, 10080): break
            self.s.server_close()
        threading.Thread(target=self.s.serve_forever, daemon=True).start()
        self.url = 'http://127.0.0.1:%d/' % self.s.server_address[1]; self.pw = sync_playwright().start(); self.br = getattr(self.pw, ENG).launch(); return self
    def __exit__(self, *a): self.br.close(); self.pw.stop(); self.s.shutdown()
    def page(self, ua=AND, w=360, h=640, peek=None, pre=''):
        mob = ua != PC; k = dict(viewport={'width': w, 'height': h}, locale='ko-KR', color_scheme='light', user_agent=ua, has_touch=mob)
        if ENG != 'firefox': k['is_mobile'] = mob
        c = self.br.new_context(**k); c._out = []; url = self.url
        def rt(r):
            u = r.request.url
            if 'rpc/lec_inv_peek' in u and peek is not None:
                if r.request.method == 'OPTIONS': return r.fulfill(status=204, headers=CORS)
                return r.fulfill(status=200, content_type='application/json', headers=CORS, body=json.dumps(peek, ensure_ascii=False).encode('utf-8'))
            if 'ytimg.com' not in u: c._out.append(u[:90])   # 유튜브 작은 그림 = 원래 화면이 부르는 것(막음)
            r.abort()
        c.route(lambda u: not u.startswith((url, 'data:', 'blob:')), rt)
        if pre: c.add_init_script(pre)
        g = c.new_page(); g.set_default_timeout(MS); g._er = []; g.on('pageerror', lambda e: g._er.append(str(e)[:200])); g._c = c; return g


def end(g, n): ck(n + ' · 오류 0 · 바깥 요청 0', not g._er and not g._c._out, (g._er, g._c._out[:3])); g._c.close()
def pic(g, n):
    if SHOT: os.makedirs(SHOT, exist_ok=True); g.screenshot(path=os.path.join(SHOT, ENG[:2] + '_' + n + '.png'))
def until(g, js):
    try: g.wait_for_function(js, timeout=MS)
    except Exception: pass
def ls(g, k): return g.evaluate('k => JSON.parse(localStorage.getItem(k) || "null")', k)
def make(g, sid, t=False): return g.evaluate('([s, t]) => LecMock.inv.make(s, t)', [sid, t])
def app(R, g, q=''): g.goto(R.url + 'class.html?demo=1&pwa=1&push=on' + q, wait_until='load')
def start(R, ua=None):   # 홈 화면 앱으로 연 학생 앱(연습 서버)
    g = R.page(ua or (IOS if ENG == 'webkit' else AND)); app(R, g); g.wait_for_selector('#lgName'); return g
def iv(g, k): g.wait_for_selector('.iv[data-k=%s]' % k); g.wait_for_timeout(500)
def gone(g): g.wait_for_selector('.iv', state='detached'); g.wait_for_timeout(700)
def v(g): return g.evaluate(VIEW)
OKP = {'ok': True, 'name': '김하늘', 'v': True, 'f': ''}
def ins(R, g, q='', u='class-app.html?c=' + CODE): g.goto(R.url + u + q, wait_until='commit')
TOK = """(() => { try { if (window.top === window && !sessionStorage.getItem('t-in')) { sessionStorage.setItem('t-in', '1'); localStorage.setItem('sb-vcfhttzbzgtszpuahibe-auth-token',
  JSON.stringify({ access_token: 'T', refresh_token: 'R', token_type: 'bearer', expires_in: 3600, expires_at: 4102444800, user: { id: 'u1', aud: 'authenticated', email: 'benjamin@his.kr' } })); } } catch (e) {} })()"""
NOSAY = ('허용하지 않아도', '않아도 앱은', '나중에 해도')


def 설치갤럭시(R):
    if ENG == 'webkit': return
    g = R.page(peek=OKP, pre=INST); ins(R, g); g.wait_for_selector('[data-k=who] .ch'); t = g.inner_text('body'); ck('누구 폰인지 묻는 화면: 이름 · 두 단추', '김하늘' in t and g.locator('.ch[data-a=s]').count() == 1 and g.locator('.ch[data-a=p]').count() == 1, t[:200])
    ck('보기만 해서는 폰에 아무것도 안 적음', ls(g, 'lec-inv') is None); g.evaluate(FAKE); g.tap('.ch[data-a=p]'); g.wait_for_selector('[data-k=hold]'); k = ls(g, 'lec-inv'); ck('누르면 바로 크롬의 설치 물음 · 링크를 폰에 적음', g.evaluate('window.__asked') == 1 and k and k['c'] == CODE and k['w'] == 'p', k)
    g.evaluate('window.__choose("accepted")'); g.wait_for_selector('[data-k=wait]'); g.evaluate('window.__inst=1'); g.wait_for_selector('[data-k=done]'); pic(g, 'done'); ck('다 깔리면 «앱 열기»', g.locator('[data-k=done] .go').count() == 1); end(g, '갤럭시 설치')
    g = R.page(peek=OKP, pre=INST); ins(R, g, '&w=s'); g.wait_for_selector('[data-k=one] .go'); g.evaluate(FAKE); g.tap('.go'); g.evaluate('window.__choose("dismissed")'); g.wait_for_selector('[data-k=one] .no'); ck('설치를 닫으면 다시 누를 수 있음', g.locator('[data-k=one] .go').count() == 1); end(g, '한쪽 링크')
    g = R.page(peek=OKP, pre=INST); ins(R, g, '&w=s'); g.wait_for_selector('[data-k=one] .go'); t = g.inner_text('body'); ck('한쪽 링크 = 누구 폰에 설치하는 것인지 적힘', '학생 폰에 설치하는 링크예요' in t, t[:200]); end(g, '한쪽 링크 글')
    g = R.page(peek=OKP, pre='window.__inst=1;' + INST); ins(R, g, '&w=s'); g.wait_for_selector('[data-k=who] .ch'); ck('앱이 이미 있는 폰 = 한쪽 링크라도 누구 폰인지 물음', ls(g, 'lec-inv') is None); g.tap('.ch[data-a=p]'); g.wait_for_url('**/class-app.html?o=1*'); g.wait_for_selector('[data-k=home]'); k = ls(g, 'lec-inv'); ck('  누르면 링크를 적고 앱 주소로 감(앱이 안 열리는 폰 = 홈 화면 안내)', bool(k) and k['w'] == 'p', k); end(g, '앱이 이미 있음')


def 설치아이폰(R):
    for ua, k, w, m in ((IOS27, 'ios27', WAY[0], '더 보기 → 홈 화면에 추가 안 보이면 아래로'), (IOS, 'ios26', WAY[1], '안 보이면 아래로 또는 ‘더 보기’'), (IOS18, 'ios18', WAY[2], '홈 화면에 추가 안 보이면 아래로')):
        g = R.page(ua, 375, 635, peek=OKP, pre=INST); ins(R, g); g.wait_for_selector('[data-k=who] .ch'); g.tap('.ch[data-a=p]'); g.wait_for_selector('[data-k=%s]' % k); g.wait_for_timeout(300); pic(g, k)
        ck(k + ': 그림 안내 · 주소가 앱 주소로 바뀜(홈 화면에 이 주소가 담김)', g.url.endswith('class.html?c=' + CODE + '&w=p'), g.url)
        t = ' '.join(g.inner_text('body').split()); ck(k + ': «공유»와 «홈 화면에 추가» 자리를 그 아이폰대로 적음', [x for x in WAY if x in t] == [w] and m in t and ('또는 ‘더 보기’' in t) == ('없으면 ≡ 또는 공유' in t) == (k == 'ios26') and '홈 화면에 추가' in t and '오른쪽 위 추가' in t, t[:400]); end(g, k)


# 화살표가 진짜 단추를 가리키는지 · 글을 가리지 않는지(iOS 27 ≡ 는 왼쪽에서 116px = 393px 폰의 실제 화면을 잰 값)
AT = """() => { var a = document.querySelector('.dr-fa').getBoundingClientRect(), n = document.querySelector('.fan').getBoundingClientRect(), l = Math.min(a.left, n.left), r = Math.max(a.right, n.right),
  h = Array.prototype.filter.call(document.querySelectorAll('.ct, .cs2, .nt, .cp svg'), function (e) { var b = e.getBoundingClientRect(); return b.bottom > a.top - 6 && b.top < a.bottom && b.right > l && b.left < r; }).map(function (e) { return e.textContent.slice(0, 20) || e.tagName; });
  return { x: Math.round(a.left + a.width / 2), hit: h, band: getComputedStyle(document.getElementById('ap'), '::after').content !== 'none', over: document.documentElement.scrollWidth > innerWidth, sc: document.documentElement.scrollHeight - innerHeight }; }"""


def 아이폰화살표(R):
    for w, h in ((393, 700), (375, 660), (375, 587), (320, 500)):
        g = R.page(IOS27, w, h, peek=OKP, pre=INST); ins(R, g); g.wait_for_selector('[data-k=who] .ch'); g.tap('.ch[data-a=s]'); g.wait_for_selector('[data-k=ios27] .dr-fa'); g.wait_for_timeout(300); f = g.evaluate(AT); pic(g, 'ios27_%d_%d' % (w, h))
        ck('iOS 27 화살표 %d×%d: 주소 왼쪽 ≡ 를 가리킴 · 글과 겹치지 않음' % (w, h), abs(f['x'] - 116) <= 1 and (not f['hit'] or (f['band'] and h < 560)) and not f['over'] and (f['sc'] <= 1 or h < 560), f); end(g, '%d×%d' % (w, h))


def 앱안안내(R):   # 로그인 화면의 «홈 화면에 앱으로 추가»(교실 QR · 주소 끝 i=1)
    for ua, n, w, h, m, e in ((IOS27, '아이폰 27', '주소 왼쪽', '목록을 아래로', 1, '는 켜 둔 채로'), (IOS, '아이폰 26', '오른쪽 아래', '«더 보기» → 아래로', 0, '는 켜 둔 채로'), (IOS18, '아이폰 18', '화면 아래 가운데', '목록을 아래로', 0, ''), (PAD, '아이패드', '오른쪽 위', '목록을 아래로', 1, '는 켜 둔 채로'), (CRI, '아이폰 크롬', '주소창 오른쪽', '«더 보기» → 아래로', 0, '가 보이면 켜 둔 채로')):   # e = «웹 앱으로 열기» 뒤의 말(이 스위치는 iOS 26 부터라 18 에는 없음) · m = 공유 창 맨 아래 «더 보기»를 먼저 누르는 폰(iOS 27 · 아이패드도)
        g = R.page(ua, 820 if ua == PAD else 375, 700); g.goto(R.url + 'class.html?demo=1&i=1', wait_until='load'); g.wait_for_selector('.pwol li'); g.wait_for_timeout(250); pic(g, 'in_' + n.replace(' ', ''))
        t = g.evaluate("Array.prototype.map.call(document.querySelectorAll('.pwol li'),function(e){return e.innerText.replace(/\\s+/g,' ').trim()})"); z = g.evaluate("Array.prototype.map.call(document.querySelectorAll('.pwol li'),function(e){return Math.round(e.getBoundingClientRect().height)})")
        ck('앱 안 안내 · ' + n + ': 차례와 자리 말이 맞고 줄이 안 넘침', len(t) == 3 + m and w in t[0] and '공유' in t[0] and (not m or (('맨 아래' in t[1]) == (ua != PAD) and '더 보기' in t[1])) and '홈 화면에 추가' in t[1 + m] and h in t[1 + m] and '추가' in t[2 + m] and (('«웹 앱으로 열기»' + e) in t[2 + m] if e else '웹 앱' not in t[2 + m]) and ('⋯ 가 없으면 ≡ 또는 공유부터' in t[0]) == (ua == IOS) and max(z) <= 56 and not g.evaluate('document.documentElement.scrollWidth > innerWidth'), (t, z)); end(g, n)


def 설치카톡(R):
    if ENG == 'webkit': return
    g = R.page(KAK, peek=OKP, pre=INST); ins(R, g); g.wait_for_selector('[data-k=kakao]'); g.wait_for_timeout(600); a = g.evaluate('window.__gone || []'); ck('카톡 안 = 크롬으로 한 번 저절로 넘김', len(a) == 1 and a[0].startswith('intent:') and 'com.android.chrome' in a[0], a); pic(g, 'kakao'); end(g, '카톡')
    g = R.page(PC, 1280, 720, peek=OKP, pre=INST); ins(R, g); g.wait_for_selector('[data-k=pc]'); ck('컴퓨터 = 폰에서 누르라고', '폰' in g.inner_text('body')); end(g, '컴퓨터')


def 설치못씀(R):
    for e in ('code', 'off', 'old', 'gone', 'full'):
        g = R.page(peek={'ok': False, 'err': e}, pre=INST); ins(R, g); g.wait_for_selector('[data-k=err]'); t = g.inner_text('body'); ck('못 쓰는 링크(%s) = 까닭 · 이름과 번호로 가는 길' % e, len(t) > 20 and '김하늘' not in t and g.locator('[data-k=err] a, [data-k=err] button').count() >= 1, t[:200]); end(g, e)
    g = R.page(pre=INST); g.goto(R.url + 'class-app.html', wait_until='commit'); g.wait_for_url('**/class.html*'); ck('코드 없는 주소 = 여느 로그인', 'c=' not in g.url, g.url); g._c.close()


def 첫화면(R):
    g = start(R); c = make(g, HN); app(R, g, '&c=%s&w=p' % c); iv(g, 'inv'); f = g.evaluate(FIT); pic(g, 'first_p')
    ck('학부모님 첫 화면: 이름 · 얻는 것 셋 · 기록 안내 넷 · 단추 하나', f['t'].startswith('김하늘 학생의') and len(f['rows']) == 3 and '성장일지' in f['rows'][1] and f['rec'] == 4 and f['btn'] == '동의하고 시작하기' and '허용' in f['h'], f)
    ck('이름과 번호를 묻지 않음 · 화면 안에 다 들어옴 · 주소에서 코드가 사라짐', g.locator('#lgName').count() == 0 and f['go'] and not f['over'] and c not in g.url, (f, g.url)); ck('«안 해도 된다»는 말 없음', not [x for x in NOSAY if x in f['all']], f['all'])
    g.tap('[data-act=ivgo]'); gone(g); ck('한 번 눌러 동의 · 허락 창 · 목록', v(g) == 'list' and g.evaluate('LecMock.pwa.asked()') == 1 and g.evaluate('!!LecMock.pwa.sub()'), v(g)); app(R, g, '&c=%s&w=p' % c); g.wait_for_timeout(1500); ck('다음에 열면(아이폰은 늘 같은 주소) 바로 목록', v(g) == 'list', v(g)); end(g, '학부모님 첫 화면')
    g = start(R); c = make(g, HN); app(R, g, '&ask=deny&c=%s&w=s' % c); iv(g, 'inv'); f = g.evaluate(FIT); ck('학생 첫 화면 = 학생 글', '수업을' in f['rows'][0] and '물어봐요' in f['rows'][2], f); g.tap('[data-act=ivgo]'); gone(g); ck('알림을 거절해도 목록', v(g) == 'list', v(g)); end(g, '학생 첫 화면')


def 첫화면둘째폰(R):
    g = start(R); c = make(g, BD); app(R, g, '&c=%s&w=p' % c); iv(g, 'inv'); f = g.evaluate(FIT); ck('이미 동의한 학생의 둘째 폰 = 기록 안내 없이 «시작하기»', f['rec'] == 0 and f['btn'] == '시작하기', f); g.tap('[data-act=ivgo]'); gone(g); k1 = ls(g, 'lec-key')
    c = make(g, HN); app(R, g, '&c=%s&w=p' % c); g.wait_for_timeout(1800); ck('한 폰에 자녀 둘 = 둘 다 기억 · 첫째도 그대로', len(ls(g, 'lec-kids') or []) == 2 and any(x['k'] == k1 for x in ls(g, 'lec-kids')), ls(g, 'lec-kids')); end(g, '둘째 폰')


def 첫화면끊김(R):
    g = start(R); c = make(g, HN); g.add_init_script("if (!sessionStorage.getItem('net-ok')) window.__lecOffline = true;"); app(R, g, '&c=%s&w=p' % c); iv(g, 'net'); k = ls(g, 'lec-inv'); ck('인터넷이 끊김 = 링크와 열쇠를 남겨 둠', k and k['c'] == c and len(k['k']) == 64, k)
    g.evaluate("window.__lecOffline = false; sessionStorage.setItem('net-ok', '1')"); g.tap('[data-act=ivre]'); iv(g, 'inv'); ck('다시 해 보기 = 같은 열쇠로 들어감', ls(g, 'lec-key') == k['k']); end(g, '끊김')
    g = start(R); c = make(g, HN); g.evaluate('LecMock.inv.age(20)'); app(R, g, '&c=%s&w=p' % c); g.wait_for_selector('#lgName'); g.wait_for_timeout(600); t = g.evaluate("(document.querySelector('#lgErr') || {}).textContent || ''"); ck('날짜가 지난 링크 = 이름과 번호 + 한 줄', '날짜가 지난 링크' in t, t); end(g, '지난 링크')
    g = start(R); c = make(g, HN); app(R, g, '&inv=0&c=%s&w=p' % c); g.wait_for_selector('#lgName'); ck('서버에 아직 없는 기능 = 여느 로그인', v(g) == 'login'); end(g, '옛 서버')


def 첫화면시험링크(R):
    g = start(R); c = make(g, '', True); app(R, g, '&c=%s&w=p' % c); iv(g, 'inv'); f = g.evaluate(FIT); ck('시험 링크 = 연습 이름 · 같은 화면', '김하늘' in f['t'] and f['btn'] == '동의하고 시작하기', f)
    ck('폰에도 서버에도 안 적음', ls(g, 'lec-key') is None and ls(g, 'lec-inv-f') is None); g.evaluate("() => navigator.serviceWorker ? navigator.serviceWorker.register('class-sw.js', { scope: './class.html' }).then(function (x) { x.showNotification = function (t) { window.__noti = t; return Promise.resolve(); }; }) : 0")
    g.tap('[data-act=ivgo]'); iv(g, 'end'); ck('알림 하나 · 끝 화면', g.evaluate('window.__noti') == '알림이 이렇게 와요', g.evaluate('window.__noti')); g.tap('[data-act=ivend]'); g.wait_for_selector('#lgName'); ck('끝내면 로그인', v(g) == 'login'); end(g, '시험 링크')


def 그대로(R):   # 이름과 번호로 들어오는 길은 전과 같음(링크가 없으면 새 화면이 나오지 않음)
    g = start(R); g.type('#lgName', '김하늘'); g.type('#lgPin', '1234'); g.wait_for_selector('[data-act=agree]'); ck('이름과 번호 = 전과 같은 기록 안내', g.locator('.iv').count() == 0 and g.locator('.cis li').count() == 4); g.tap('[data-act=agree]'); g.wait_for_selector('[data-act=alstep]'); g.tap('[data-act=alstep]'); g.wait_for_timeout(1500); ck('알림 단계 → 목록', v(g) == 'list' and g.evaluate('!!LecMock.pwa.sub()'), v(g)); end(g, '이름과 번호')


def 넘김(R):
    g = R.page(peek=OKP, pre=INST); g.goto(R.url + 'class.html?c=' + CODE + '&w=p', wait_until='commit'); g.wait_for_url('**/class-app.html*'); ck('브라우저로 연 링크 주소 = 설치 화면으로', 'c=' + CODE in g.url and 'w=p' in g.url, g.url); g.goto(R.url + 'class.html?o=1', wait_until='commit'); g.wait_for_url('**/class-app.html*'); ck('«앱 열기» 주소를 브라우저로 열면 설치 화면으로', 'o=1' in g.url, g.url); end(g, '넘김')


def 미리보기(R):   # 선생님의 «학생으로 보기» · 미리 보기 주소에서는 링크를 쓰지 않음(이 기기에 링크가 적혀 있어도) · 지어낸 선생님 세션
    g = R.page(IOS if ENG == 'webkit' else AND, pre=TOK); app(R, g); g.wait_for_selector('#lgName'); c = make(g, HN); g.evaluate("c => localStorage.setItem('lec-inv', JSON.stringify({ c: c, w: 'p', t: Date.now() }))", c); g._c._out.clear()
    g.goto(R.url + 'class.html?preview=stu-try&c=%s&w=p' % c, wait_until='load'); g.wait_for_selector('iframe'); g.wait_for_timeout(3000)
    L = [f.evaluate("() => document.querySelectorAll('.iv').length") for f in g.frames]
    ck('학생으로 보기 = 첫 화면이 안 나옴 · 링크가 그대로 남음', len(L) > 1 and not sum(L) and '/class.html' in g.url and (ls(g, 'lec-inv') or {}).get('c') == c, (L, g.url, ls(g, 'lec-inv'))); pic(g, 'pv'); end(g, '학생으로 보기')


def adm(R, phone=False, q=''):
    g = R.page(AND if phone else PC, 390 if phone else 1280, 800 if phone else 860, pre=COPY % ('true' if phone else 'false')); g.goto(R.url + 'class-admin.html?demo=1' + q, wait_until='load'); g.wait_for_selector('.side [data-act=copyAddr]', state='attached'); g.wait_for_timeout(900); return g
def op(g): g.locator('.side [data-act=ivOpen]').click(); g.wait_for_selector('#dw .iv-c'); g.wait_for_timeout(300)
def row(g, nm): return g.locator('#dw .iv-l li', has_text=nm).first
def dw(g): return g.evaluate("document.getElementById('dw').innerText.replace(/\\s*\\n\\s*/g, ' | ')")
def toast(g): return g.evaluate("(document.getElementById('toast') || {}).textContent || ''")
def cod(t): return re.search(r'[?&]c=([0-9a-f]{32})', t).group(1)
def take(g, c, w, d, k): return g.evaluate("([c, w, d, k]) => LecMock.rpc('lec_inv_take', { p_code: c, p_key: k, p_dev: d, p_who: w })", [c, w, d, (k * 64)[:64]])
def again(g, w): g.evaluate("document.querySelector('[data-act=reload]').click()"); until(g, "document.getElementById('dw').innerText.indexOf('%s') >= 0" % w)


def 보내기(R):
    g = adm(R); op(g); b = row(g, '박구름').locator('[data-act=ivSend]'); b.click(); until(g, '__cp.length > 0'); t = g.evaluate('__cp[0] || ""'); pic(g, 'send'); ck('카톡 글: 이름 · 얻는 것 · 학부모님과 학생 모두 · 링크', '박구름 학생의 히즈클래스' in t and '학부모님과 학생 모두 설치해 주세요.' in t and '이 학생만 쓰는 링크이며' in t and re.search(r'/class-app\.html\?demo=1&c=[0-9a-f]{32}$', t), t); ck('  «안 해도 된다»는 말 없음', not [x for x in NOSAY if x in t], t)
    b.click(); until(g, '__cp.length > 1'); ck('또 눌러도 같은 링크', g.evaluate('__cp[0] === __cp[1]')); ck('폰이 들어옴', take(g, cod(t), 'p', '갤럭시', 'a')['ok']); again(g, '새로 들어온 폰'); ck('줄 = 한쪽만 들어옴 · 새로 들어온 폰', '학부모님 알림 꺼짐 · 학생 아직' in dw(g) and '박구름 · 학부모님 폰' in dw(g), dw(g))
    row(g, '박구름').locator('[data-act=ivSend]').click(); until(g, '__cp.length > 2'); t = g.evaluate('__cp[2] || ""'); ck('다음 글 = 남은 쪽만 · 학생 글', '학생 폰에도 설치해 주세요.' in t and '과제 · 시험 날짜를' in t and t.endswith('&w=s') and '학생 카톡에' in toast(g) and '학부모님' not in toast(g), (t, toast(g)))
    ck('  학생 폰도 들어옴', take(g, cod(t), 's', '아이폰', 'b')['ok']); again(g, '박구름 · 학생 폰'); row(g, '박구름').locator('[data-act=ivSend]').click(); until(g, '__cp.length > 3'); t = g.evaluate('__cp[3] || ""'); ck('둘 다 들어왔고 알림만 꺼짐 = 링크 없이 «알림 켜기» 글', '알림만 꺼져 있습니다' in t and '‘알림 받기’' in t and 'http' not in t, t)
    g.locator('#dw .iv-try [data-act=ivSend]').click(); until(g, '__cp.length > 4'); t = g.evaluate('__cp[4] || ""'); ck('내 폰으로 먼저 열어 보기 = 시험 링크', '시험 링크' in t, t); take(g, cod(t), 's', '갤럭시', 'c'); again(g, '들어왔어요'); ck('  들어오면 보임', '들어왔어요: 갤럭시' in dw(g), dw(g)[:300]); end(g, '보내기')


def 내보내기(R):
    g = adm(R); op(g); row(g, '김하늘').locator('[data-act=ivSend]').click(); until(g, '__cp.length > 0'); c = cod(g.evaluate('__cp[0]')); take(g, c, 'p', '갤럭시', 'a'); take(g, c, 's', '아이폰', 'b'); again(g, '새로 들어온 폰'); row(g, '김하늘').locator('.iv-n').click(); g.wait_for_selector('#dw .iv-s'); g.wait_for_timeout(300); pic(g, 'stu')
    ck('학생 서랍: 들어온 폰 둘 · 링크 취소', '학부모님 폰 · 갤럭시' in dw(g) and '학생 폰 · 아이폰' in dw(g) and '링크 취소' in dw(g), dw(g)[:400]); g.locator('#dw [data-act=ivOut]').first.click(); g.locator('#dw [data-act=ivOutYes]').click(); until(g, "(document.getElementById('toast') || {}).textContent.indexOf('내보냈어요') >= 0 && !document.querySelector('#dw [data-act=ivOutYes]')"); g.wait_for_timeout(200)
    L = g.evaluate('LecMock.inv.list()')['ph']; p = g.evaluate("c => LecMock.rpc('lec_inv_peek', { p_code: c })", c); ck('내보내기 = 그 폰만 · 보낸 링크도 닫힘 · 화면에서도 빠짐', len([x for x in L if x['sid'] == HN]) == 1 and p.get('err') == 'off' and g.evaluate("document.querySelector('#dw .iv-s').innerText.split('폰 · ').length") == 2, (L, p)); end(g, '내보내기')
    g = adm(R); op(g); row(g, '김하늘').locator('[data-act=ivSend]').click(); until(g, '__cp.length > 0'); c = cod(g.evaluate('__cp[0]')); row(g, '김하늘').locator('.iv-n').click(); g.wait_for_selector('#dw [data-act=outAsk]'); g.locator('#dw [data-act=outAsk]').click(); g.locator('#dw [data-act=outYes]').click(); until(g, "(document.getElementById('toast') || {}).textContent.indexOf('로그아웃했어요') >= 0"); ck('모든 기기 로그아웃 = 링크도 닫힘', g.evaluate("c => LecMock.rpc('lec_inv_peek', { p_code: c })", c).get('err') == 'off'); end(g, '모든 기기 로그아웃')


def 링크취소(R):
    g = adm(R); op(g); row(g, '박구름').locator('[data-act=ivSend]').click(); until(g, '__cp.length > 0'); c = cod(g.evaluate('__cp[0]')); row(g, '박구름').locator('.iv-n').click(); g.wait_for_selector('#dw [data-act=ivCut]'); g.locator('#dw [data-act=ivCut]').click(); g.wait_for_selector('#dw [data-act=ivCutYes]')
    ck('들어온 폰이 없어도 한 번 물음', g.locator('#dw [data-act=ivCutYes]').count() == 1 and '새 링크를 보내 주세요' in dw(g), dw(g)[:300]); g.wait_for_timeout(400); take(g, c, 'p', '모르는 폰', 'd'); g.locator('#dw [data-act=ivNo]').click(); g.locator('#dw [data-act=ivCut]').click(); until(g, "document.querySelectorAll('#dw [data-act=ivCutYes]').length === 2")
    ck('묻는 사이 들어온 폰도 보임', '링크로 들어온 폰 1대도 내보낼까요?' in dw(g), dw(g)[:300]); take(g, c, 's', '모르는 폰 둘', 'e'); g.locator('#dw [data-act=ivCutYes][data-v=all]').click(); until(g, "(document.getElementById('toast') || {}).textContent.indexOf('폰도 내보냈어요') >= 0"); g.wait_for_timeout(300)
    ck('폰도 내보내기 = 그 뒤에 들어온 폰까지 · 링크도 닫힘', not [x for x in g.evaluate('LecMock.inv.list()')['ph'] if x['sid'] == GR] and g.evaluate("c => LecMock.rpc('lec_inv_peek', { p_code: c })", c).get('err') == 'off', g.evaluate('LecMock.inv.list()')['ph']); end(g, '링크 취소')


def 보내기폰(R):
    g = adm(R, True); op(g); b = row(g, '김하늘').locator('[data-act=ivSend]'); ck('폰 = «카톡으로 보내기»', b.inner_text() == '카톡으로 보내기'); b.click(); until(g, '__sh.length > 0'); ck('폰의 보내기 창이 열림', '김하늘 학생의' in g.evaluate('(__sh[0] || {}).text || ""')); pic(g, 'phone')
    f = g.evaluate("(function(){var a=[];Array.prototype.forEach.call(document.querySelectorAll('#dw button'),function(b){var r=b.getBoundingClientRect();if(r.width&&(r.height<43.5||r.right>innerWidth+1))a.push([b.textContent.slice(0,16),Math.round(r.height)])});return [a,document.documentElement.scrollWidth]})()"); ck('누르는 곳 44 이상 · 넘침 없음', not f[0] and f[1] <= 391, f); end(g, '선생님 폰')


def 권한(R):
    for q, want, n in (('', 1, '원장님'), ('&as=joey', 0, '다른 선생님(켜기 전)'), ('&inv=0', 0, '서버에 없을 때')):
        g = adm(R, q=q); ck('메뉴 «설치 링크 보내기» · ' + n, g.locator('.side [data-act=ivOpen]').count() == want); end(g, n)
    g = adm(R, q='&as=joey'); g.evaluate("LecMock.inv.mode('all')"); g.evaluate("document.querySelector('[data-act=reload]').click()"); until(g, "document.querySelector('.side [data-act=ivOpen]')"); op(g); ck('켠 뒤 다른 선생님 = 시험 링크 칸 없음', '내 폰으로 먼저' not in dw(g), dw(g)[:200]); end(g, '켠 뒤')


ALL = [설치갤럭시, 설치아이폰, 아이폰화살표, 앱안안내, 설치카톡, 설치못씀, 첫화면, 첫화면둘째폰, 첫화면끊김, 첫화면시험링크, 그대로, 넘김, 미리보기, 보내기, 내보내기, 링크취소, 보내기폰, 권한]
if __name__ == '__main__':
    pick = sys.argv[1:]
    with Run() as R:
        for f in ALL:
            if pick and not any(x in f.__name__ for x in pick): continue
            print('— ' + f.__name__, flush=True)
            try: f(R)
            except Exception as e: ck(f.__name__ + ' 끝까지 감', False, repr(e)[:300])
    print('끝:', '모두 맞음' if not bad else bad)
    sys.exit(1 if bad else 0)
