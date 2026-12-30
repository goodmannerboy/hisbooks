# -*- coding: utf-8 -*-
"""shim.js 를 진짜 웹 코드와 맞대 보는 시험(플레이라이트 webkit · 이 컴퓨터 안 서버만 · 밖 요청은 모두 막음).

  python -X utf8 run.py            모두
  python -X utf8 run.py 로그인      이름에 그 글이 든 것만
  HC_WEB=<폴더> 를 주면 그 폴더에 있는 파일을 먼저 씀(고치는 중인 웹)

웹 파일은 고치지 않고 읽기만 함. 앱 쪽(다리)은 아래 Phone 이 흉내.
"""
import http.server
import json
import os
import re
import socketserver
import sys
import threading
import time
import traceback
import urllib.parse

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.normpath(os.path.join(HERE, '..', '..', 'base', 'site'))
SHIM = os.path.join(HERE, '..', 'Res', 'shim.js')
UA = ('Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) '
      'Version/18.5 Mobile/15E148 Safari/604.1 HisClass/1.0')
T1, T2 = 'ab' * 32, 'cd' * 32
L1, L2 = '5eed0000-0000-4000-8000-000000000001', '5eed0000-0000-4000-8000-000000000002'
EP = 'https://api.push.apple.com/3/device/'
Q = '?demo=1&push=on'
INIT = {'v': {}}
MISS = set()   # 서버가 못 준 파일


class Files(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=SITE, **k)

    def do_GET(self):
        if self.path == '/__init':
            b = json.dumps(INIT['v'], ensure_ascii=False).encode('utf-8')
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Content-Length', str(len(b)))
            self.send_header('Cache-Control', 'no-store')
            self.end_headers()
            self.wfile.write(b)
            return
        if self.path == '/hisbooks/app-favicon.ico':   # 받아 둔 웹에 없는 그림 하나
            self.send_response(204)
            self.end_headers()
            return
        if not self.path.startswith('/hisbooks/'):
            self.send_error(404)
            return
        self.path = self.path[len('/hisbooks'):]
        super().do_GET()

    def do_HEAD(self):   # 웹이 새 판이 나왔는지 묻는 부름
        if self.path.startswith('/hisbooks/'):
            self.path = self.path[len('/hisbooks'):]
        super().do_HEAD()

    def translate_path(self, path):
        p = super().translate_path(path)
        q = os.path.join(os.environ.get('HC_WEB') or SITE, os.path.relpath(p, SITE))
        return q if os.path.isfile(q) else p

    def send_error(self, code, *a, **k):
        MISS.add(self.path)
        super().send_error(code, *a, **k)

    def log_message(self, *a):
        pass


class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True


class Phone:
    """앱 쪽 흉내: 약속 3-2 의 부름에 답하고 무엇이 불렸는지 적어 둠"""

    def __init__(self, br, port, perm='default', ask='granted', tok=T1, env='prod', keep=None):
        self.perm, self.answer, self.tok, self.env = perm, ask, tok, env
        self.keep = dict(keep or {})
        self.on, self.calls, self.errors, self.outside = False, [], [], []
        self.base = 'http://127.0.0.1:%d/hisbooks/' % port
        self.ctx = br.new_context(user_agent=UA, viewport={'width': 393, 'height': 793}, device_scale_factor=1,
                                  is_mobile=True, has_touch=True, locale='ko-KR', timezone_id='Asia/Seoul')
        self.ctx.route('**/*', self.gate)
        self.page = self.ctx.new_page()
        self.page.expose_function('__nat', self.native)
        self.sync()
        with open(SHIM, encoding='utf-8') as f:
            shim = f.read()
        self.page.add_init_script(
            "if (window.top === window && location.pathname.indexOf('/hisbooks/') === 0) {"
            "var x = new XMLHttpRequest(); x.open('GET', '/__init', false); x.send(); window.__hcInit = JSON.parse(x.responseText);"
            "window.__rm = window.__rm || {}; Object.defineProperty(window, 'webkit', {configurable: true, value: {messageHandlers: {hc: {postMessage: function (m) {"
            "return window.__nat(JSON.stringify(m)).then(function (s) { return JSON.parse(s); }); }}}}}); }\n" + shim)
        self.page.on('pageerror', lambda e: self.errors.append('pageerror ' + str(e)[:300]))
        self.page.on('console', lambda m: self.errors.append('console ' + m.text[:300]) if m.type == 'error' and not self.mine(m.text) else None)

    def mine(self, text):
        """밖 요청을 막아서 난 말은 뺌"""
        return any(h in text for h in ('ytimg', 'youtube', 'supabase', 'due to access control', 'Blocked by', 'ERR_'))

    def gate(self, route):
        u = route.request.url
        if u.startswith(self.base) or u.startswith(self.base.replace('/hisbooks/', '/__init')) or u.startswith(('data:', 'blob:')):
            route.continue_()
        else:
            self.outside.append(u)
            route.abort()

    def sync(self):
        INIT['v'] = {'perm': self.perm, 'keep': self.keep, 'env': self.env, 'ver': '1.0'}

    def native(self, raw):
        m = json.loads(raw)
        f = m['f']
        self.calls.append(m)
        r = True
        if f == 'perm':
            r = self.perm
        elif f == 'ask':
            if self.perm == 'default':
                self.perm = self.answer
            r = self.perm
        elif f == 'sub':
            self.on = bool(self.tok) and self.perm == 'granted'
            r = {'tok': self.tok if self.on else '', 'env': self.env}
        elif f == 'cur':
            r = {'tok': self.tok if self.on and self.perm == 'granted' else '', 'env': self.env}
        elif f == 'unsub':
            self.on = False
        elif f == 'keep':
            v = {k: s for k, s in m['v'].items() if isinstance(s, str)}
            self.keep = v if 'lec-key' in v else {}
            if 'lec-key' not in v:
                self.on = False
        self.sync()
        return json.dumps(r)

    # ---- 자주 쓰는 것
    def n(self, f):
        return sum(1 for c in self.calls if c['f'] == f)

    def last(self, f):
        a = [c for c in self.calls if c['f'] == f]
        return a[-1] if a else None

    def go(self, path='class.html' + Q):
        self.page.goto('about:blank')
        self.page.goto(self.base + path, wait_until='load')

    def js(self, s, *a):
        return self.page.evaluate(s, *a)

    def wait(self, what, ms=12000):
        self.page.wait_for_function(what, timeout=ms)

    def settle(self, ms=700):
        self.page.wait_for_timeout(ms)

    def login(self, name='김하늘', pin='1234'):
        self.page.wait_for_selector('#lgName')
        self.page.fill('#lgName', name)
        self.page.fill('#lgPin', pin)
        if self.page.locator('#lgBtn').count():
            try:
                self.page.click('#lgBtn', timeout=2500)
            except Exception:
                pass
        self.wait("() => !!localStorage.getItem('lec-key')")
        self.settle()
        if self.page.locator('[data-act=agree]').count():   # 처음 한 번 기록 안내
            self.page.click('[data-act=agree]')
            self.page.wait_for_selector('[data-act=agree]', state='detached')
            self.settle()

    def rows(self):
        return self.js('() => LecMock.push.subs()')

    def mine_rows(self):
        return self.js("() => { var h = LecMock.kh(JSON.parse(localStorage.getItem('lec-key'))); return LecMock.push.subs().filter(function (s) { return s.kh === h; }).map(function (s) { return s.ep.split('#')[0]; }); }")

    def spy(self):
        """웹이 서버로 보내는 알림 저장 값을 적어 둠"""
        self.js("() => { window.__sv = []; var r = LecMock.rpc; LecMock.rpc = function (f, a) { if (/^lec_push_(save|off)$/.test(f)) window.__sv.push([f, JSON.parse(JSON.stringify(a))]); return r.apply(this, arguments); }; }")

    def close(self):
        self.ctx.close()


def eq(a, b, why=''):
    assert a == b, '%s: %r ≠ %r' % (why, a, b)


TESTS = []


def case(f):
    TESTS.append(f)
    return f


@case
def 첫_화면(br, port):
    p = Phone(br, port)
    p.go()
    p.page.wait_for_selector('#lgName')
    p.settle()
    eq(p.js("() => [navigator.standalone, Notification.permission, typeof PushManager, 'serviceWorker' in navigator, 'PushManager' in window]"),
       [True, 'default', 'function', True, True])
    eq(p.n('up'), 1, '시작 화면 걷기')
    eq(p.js("() => 'keep' in window.__hcInit"), False, '열쇠를 창에 남기지 않음')
    eq(p.js("() => { try { new Notification('x'); return 'made'; } catch (e) { return e.name; } }"), 'TypeError')
    return p


@case
def 켜기_허락_저장_다시켜기_토큰바뀜_로그아웃(br, port):
    p = Phone(br, port)
    p.go()
    p.spy()
    p.login()
    p.page.wait_for_selector('[data-act=alstep],[data-act=alon]')   # 웹의 alCan() 이 참이어야 나오는 화면
    p.page.click('[data-act=alstep],[data-act=alon]')
    p.wait('() => window.__sv.length > 0')
    p.settle()
    sv = [x for x in p.js('() => window.__sv') if x[0] == 'lec_push_save']
    eq(len(sv), 1, '저장 한 번')
    a = sv[0][1]
    eq(a['p_ep'], EP + T1)
    assert re.fullmatch(r'[A-Za-z0-9_-]{87}', a['p_p256dh']), a
    assert re.fullmatch(r'[A-Za-z0-9_-]{22}', a['p_auth']), a
    eq(p.mine_rows(), [EP + T1], '서버(연습) 줄')
    eq((p.n('ask'), p.n('sub')), (1, 1))
    p.page.wait_for_selector('.row[data-id]')

    # 다시 켬: 같은 값이면 다시 저장하지 않음
    n = p.n('sub')
    p.go()
    p.spy()
    p.page.wait_for_selector('.row[data-id]')
    p.settle(1500)
    eq([x for x in p.js('() => window.__sv') if x[0] == 'lec_push_save'], [], '같은 토큰 = 저장 없음')
    eq(p.n('sub'), n)
    assert p.n('cur') > 0

    # 켜 둔 채 토큰이 바뀜: 앱이 알리면 웹이 다시 저장
    p.tok = T2
    p.sync()
    p.js("() => __hcPerm('granted', true)")
    p.wait('() => window.__sv.length > 0')
    p.settle()
    eq(p.mine_rows(), [EP + T2], '새 토큰')

    # 꺼진 사이 토큰이 바뀜: 켜면 다시 저장
    p.tok = T1
    p.go()
    p.page.wait_for_selector('.row[data-id]')
    p.wait("() => LecMock.push.subs().some(function (s) { return s.ep.indexOf('%s') >= 0; })" % T1)
    eq(p.mine_rows(), [EP + T1], '켤 때 새 토큰')

    # 나가기
    key = p.js("() => localStorage.getItem('lec-key')")
    assert p.keep.get('lec-key') == key, '지킴이에 열쇠'
    h = p.js("() => LecMock.kh(JSON.parse(localStorage.getItem('lec-key')))")
    logout(p)
    p.page.wait_for_selector('#lgName')
    p.settle()
    eq(p.on, False, '구독 거둠')
    eq(p.keep, {}, '지킴이 지움')
    eq([s for s in p.rows() if s['kh'] == h], [], '서버(연습) 줄도 지움')
    # 다시 들어오면 묻지 않고 다시 구독
    p.login()
    p.wait("() => LecMock.push.subs().some(function (s) { return s.ep.indexOf('%s') >= 0; })" % T1)
    eq(p.on, True)
    eq(p.n('ask'), 1, '허락은 한 번만 물음')
    return p


def logout(p):
    """이름 시트의 «나가기»(한 번 더 누르기까지) — 웹 단추 그대로"""
    p.page.locator('[data-act=me]').first.click()
    p.page.locator('[data-act=logout]').first.click()
    p.settle(300)
    if p.js("() => !!localStorage.getItem('lec-key')"):
        p.page.locator('[data-act=logout]').first.click()
    p.wait("() => !localStorage.getItem('lec-key')")


@case
def 허락을_거절(br, port):
    p = Phone(br, port, ask='denied')
    p.go()
    p.spy()
    p.login()
    p.page.click('[data-act=alstep],[data-act=alon]')
    p.page.wait_for_selector('#alHow')   # «켜는 법» 줄
    eq(p.js('() => window.__sv.filter(function (x) { return x[0] === "lec_push_save"; }).length'), 0)
    eq(p.n('sub'), 0)
    eq(p.js("() => navigator.serviceWorker.register('x').then(function (r) { return r.pushManager.subscribe({}); }).then(function () { return 'ok'; }, function (e) { return e.name; })"), 'NotAllowedError')
    # 설정에서 켜고 돌아옴 → 카드가 사라지고 구독
    p.perm = 'granted'
    p.sync()
    p.js("() => { __hcPerm('granted'); }")
    p.wait('() => window.__sv.some(function (x) { return x[0] === "lec_push_save"; })')
    p.page.wait_for_selector('#alHow', state='detached')
    eq(p.mine_rows(), [EP + T1])
    # 설정에서 끄고 돌아옴 → 서버 줄을 거둠
    p.perm = 'denied'
    p.sync()
    p.js("() => { __hcPerm('denied'); }")
    p.wait('() => window.__sv.some(function (x) { return x[0] === "lec_push_off"; })')
    p.page.wait_for_selector('#alHow')
    eq(p.mine_rows(), [])
    return p


@case
def 토큰을_못_받음(br, port):
    p = Phone(br, port, tok='')
    p.go()
    p.spy()
    p.login()
    p.page.click('[data-act=alstep],[data-act=alon]')
    p.page.wait_for_selector('.row[data-id]')
    p.settle()
    eq(p.js('() => window.__sv.length'), 0, '빈 주소를 저장하지 않음')
    # 다음에 켤 때 토큰을 받으면 그때 저장
    p.tok = T1
    p.go()
    p.wait("() => window.LecMock && LecMock.push.subs().some(function (s) { return s.ep.indexOf('%s') >= 0; })" % T1)
    return p


@case
def 시험_판_주소(br, port):
    p = Phone(br, port, env='dev')
    p.go()
    p.login()
    p.page.click('[data-act=alstep],[data-act=alon]')
    p.wait("() => LecMock.push.subs().some(function (s) { return s.ep.indexOf('https://api.sandbox.push.apple.com/3/device/%s') === 0; })" % T1)
    return p


@case
def 알림을_누름(br, port):
    p = Phone(br, port, perm='granted')
    p.go()
    p.login()
    p.page.wait_for_selector('.row[data-id]')
    # 켜져 있을 때
    eq(p.js("(id) => __hcOpen([id, 'X', id.toUpperCase(), 3])", L1), True)
    p.wait("() => location.hash.indexOf('v=%s') >= 0" % L1)
    p.settle(500)
    # 여럿 = 목록
    eq(p.js('(a) => __hcOpen(a)', [L1, L2]), True)
    p.page.wait_for_selector('.row[data-id]')
    # 꺼져 있을 때 = 주소
    p.go('class.html' + Q + '&n=1#v=' + L1)
    p.wait("() => location.hash.indexOf('v=%s') >= 0 && !document.querySelector('.row[data-id]') && document.getElementById('app').firstChild" % L1)
    p.go('class.html' + Q + '&n=1#n=' + L1 + ',' + L2)
    p.page.wait_for_selector('.row[data-id]')
    p.settle(400)
    # 들을 화면이 아님 = 거짓(앱이 주소로 엶)
    p.go('class-privacy.html')
    eq(p.js('(a) => __hcOpen(a)', [L1]), False)
    return p


@case
def 열쇠가_사라짐(br, port):
    p = Phone(br, port)
    p.go()
    p.login()
    k = p.js("() => localStorage.getItem('lec-key')")
    eq(p.keep.get('lec-key'), k)
    db = p.js("() => localStorage.getItem('lec-demo-v1')")
    keep = dict(p.keep)
    # 저장이 통째로 지워진 채 다시 켬(웹의 clear 가 아니라 바깥에서 사라진 것 = 표식이 없음)
    p.go('class-privacy.html')
    p.js("(db) => { localStorage.clear(); localStorage.removeItem('hc-out'); localStorage.setItem('lec-demo-v1', db); }", db)
    p.settle(300)
    p.keep = keep
    p.sync()
    p.go()
    p.wait("() => document.querySelector('.row[data-id]') || document.querySelector('[data-act=alstep]')")
    eq(p.js("() => localStorage.getItem('lec-key')"), k, '되돌림')
    eq(p.keep, keep, '지킴이 그대로')
    return p


@case
def 로그아웃_뒤에는_되돌리지_않음(br, port):
    p = Phone(br, port)
    p.go()
    p.login()
    keep = dict(p.keep)
    if p.page.locator('[data-act=alstep]').count():
        p.page.click('[data-act=alstep]')
        p.page.wait_for_selector('.row[data-id]')
    logout(p)
    # 앱이 지우라는 말을 못 받은 채(꺼짐) 다시 켬
    p.keep = keep
    p.sync()
    p.go()
    p.page.wait_for_selector('#lgName')
    p.settle()
    eq(p.js("() => localStorage.getItem('lec-key')"), None)
    eq(p.keep, {}, '앱 것도 지움')
    return p


@case
def 화면_켜_둠(br, port):
    p = Phone(br, port)
    p.go()
    p.page.wait_for_selector('#lgName')
    r = p.js("() => navigator.wakeLock.request('screen').then(function (s) { window.__s = s; var n = 0; s.addEventListener('release', function () { n += 1; window.__n = n; }); return [s.released, s.type]; })")
    eq(r, [False, 'screen'])
    own = p.last('awake')
    p.js('() => window.__s.release()')
    p.settle(200)
    eq(p.js('() => [window.__s.released, window.__n]'), [True, 1])
    if own:
        eq((own['on'], p.last('awake')['on']), (True, False))
    return p


@case
def 폰_안_알림(br, port):
    p = Phone(br, port, perm='granted')
    p.go()
    p.page.wait_for_selector('#lgName')
    p.js("(id) => navigator.serviceWorker.ready.then(function (r) { return r.showNotification('알림이 왔어요', {body: '이렇게 와요', icon: 'x.png', data: {ids: [id, 'bad']}}); })", L1)
    m = p.last('note')
    eq((m['t'], m['b'], m['ids']), ('알림이 왔어요', '이렇게 와요', [L1]))
    return p


@case
def 코드로_들어감(br, port):
    """화면 시험이 쓰는 서버(ci/serve.py)로: 설치 링크 → 초대 화면 → 동의 · 허락 → 목록"""
    import socket
    sys.path.insert(0, os.path.join(HERE, '..', 'ci'))
    sys.dont_write_bytecode = True
    import serve
    import shutil
    import tempfile
    site, box = SITE, None
    if os.environ.get('HC_WEB'):   # 조립 기계와 같은 꼴: 받아 둔 웹 위에 고친 파일을 덧입힘
        box = tempfile.TemporaryDirectory()
        site = os.path.join(box.name, 'site')
        shutil.copytree(SITE, site)
        for n in os.listdir(os.environ['HC_WEB']):
            q = os.path.join(os.environ['HC_WEB'], n)
            if os.path.isfile(q) and n.endswith(('.html', '.js')):
                shutil.copy(q, site)
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        n = s.getsockname()[1]
    srv = serve.make(site, '', n)
    get = srv.RequestHandlerClass.do_GET

    def do(self):
        if self.path == '/__init':
            self.put(200, json.dumps(INIT['v'], ensure_ascii=False).encode('utf-8'), 'application/json')
        elif self.path == '/hisbooks/app-favicon.ico':
            self.put(204)
        else:
            get(self)
    srv.RequestHandlerClass.do_GET = do
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    p = Phone(br, n)
    p.go('class-app.html?c=' + serve.CODE + '&w=s')
    b = p.page.locator('[data-act=ivgo]')
    b.wait_for()
    p.settle()
    assert '김하늘' in p.js('() => document.body.innerText')
    b.click()
    p.page.wait_for_selector('.row[data-id]')
    # 조립 기계의 화면 시험이 목록 · 강의를 가려 보는 글자
    menu, back = p.page.get_by_role('button', name='내 메뉴'), p.page.get_by_role('button', name='10초 뒤로')
    menu.first.wait_for()
    eq((back.count(), p.page.locator('input').count()), (0, 0), '목록')
    p.wait("() => LecMock.push.subs().some(function (s) { return s.ep.indexOf('%s') >= 0; })" % T1)
    p.settle()
    eq(p.n('ask'), 1)
    eq(sorted(p.keep), ['lec-inv-x', 'lec-key'] if 'lec-kids' not in p.keep else ['lec-inv-x', 'lec-key', 'lec-kids'], '지킴이 칸')
    # 꺼져 있을 때 알림 = 그 강의(demo 는 서버가 붙임 · # 뒤는 그대로)
    p.go('class.html?n=1#v=' + L1)
    p.wait("() => location.hash.indexOf('v=%s') >= 0 && document.getElementById('app').firstChild" % L1)
    p.settle(1200)
    assert not p.page.locator('.row[data-id]').count(), '강의 화면'
    back.first.wait_for()
    # 누구 폰인지 없는 링크 = 웹이 물음
    q = Phone(br, n)
    q.go('class-app.html?c=' + serve.CODE)
    q.settle(1500)
    q.errors = [e for e in q.errors if 'load resource' not in e.lower()]   # 연습 자료가 없는 쪽이라 서버에 묻는 부름은 막혀 있음
    eq(q.errors, [])
    srv.shutdown()
    return p


@case
def 다크(br, port):
    p = Phone(br, port)
    p.page.emulate_media(color_scheme='dark')
    p.go()
    p.page.wait_for_selector('#lgName')
    top = "() => document.querySelector('meta[name=theme-color]:not([media])').content"
    eq(p.js(top), '#F8F4E5', '어두운 폰이어도 밝게')
    p.js("() => localStorage.setItem('lec-scheme', '\"dark\"')")
    p.page.reload()
    p.page.wait_for_selector('#lgName')
    eq(p.js(top), '#0E1311', '«어둡게»를 고른 폰')
    return p


@case
def 앱이_아니면_아무것도_안_함(br, port):
    p = Phone(br, port)
    ctx = br.new_context()
    pg = ctx.new_page()
    ctx.route('**/*', p.gate)
    with open(SHIM, encoding='utf-8') as f:
        pg.add_init_script(f.read())
    pg.goto(p.base + 'class-privacy.html')
    eq(pg.evaluate("() => [typeof window.__hcOpen, navigator.standalone === true, localStorage.length]"), ['undefined', False, 0])
    ctx.close()
    return p


def main():
    only = sys.argv[1:]
    srv = Server(('127.0.0.1', 0), Files)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    good = bad = 0
    with sync_playwright() as pw:
        br = pw.webkit.launch()
        for f in TESTS:
            if only and not any(o in f.__name__ for o in only):
                continue
            t, p = time.time(), None
            PH.clear()
            try:
                p = f(br, port)
                eq(p.errors, [], '콘솔 오류')
                good += 1
                print('통과  %-32s %.1f초' % (f.__name__, time.time() - t))
            except Exception as e:
                bad += 1
                print('실패  %s — %s' % (f.__name__, str(e).split('\n')[0][:400]))
                print('      ' + ' | '.join(x.strip() for x in traceback.format_exc().split('\n') if 'run.py' in x)[-300:])
                for q in PH:
                    print('      오류 %s · 부름 %s' % (q.errors[:3], [c['f'] for c in q.calls][-12:]))
                    try:
                        print('      화면 ' + q.js("() => location.href + ' ' + document.body.innerText.slice(0, 200)").replace('\n', ' / '))
                    except Exception:
                        pass
            for q in PH:
                q.close()
        br.close()
    srv.shutdown()
    if MISS:
        print('없는 파일 ' + ' '.join(sorted(MISS)))
    print('모두 %d · 통과 %d · 실패 %d' % (good + bad, good, bad))
    return 1 if bad else 0


PH = []
_init = Phone.__init__


def _keep(self, *a, **k):
    _init(self, *a, **k)
    PH.append(self)


Phone.__init__ = _keep

if __name__ == '__main__':
    sys.exit(main())
