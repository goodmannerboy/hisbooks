# -*- coding: utf-8 -*-
"""히즈클래스 선생님 «학생으로 보기»(SE1 · §8-319) 화면 시험
python _check/class_see_e2e.py            (전부 · 4분쯤)
python _check/class_see_e2e.py 우리학생 막힘   (이름이 든 것만 · 한 가지씩은 1분 안)
- 이름: 고르기 · 체험 · 우리학생 · 같은글 · 동의전 · 막힘 · 닫기 · 사파리 · 그대로 · 쉬는때
- 진짜 서버는 부르지 않음: 선생님 세션(지어낸 표) + 가짜 supabase(답 = 연습 서버 LecMock.see)로 «진짜 길»을 흉내 내고, 서버로 나간 물음을 하나하나 적어
  읽는 함수 스무 가지와 파일 주소 받기 말고는 하나도 없어야 맞음
- 여기는 해 보기 함수(lec_see_try)가 없는 서버 = 지금까지의 «보기만» 화면 그대로인지(window.__lecNoTry · 가짜 서버는 404) · 해 보기는 class_see_try_e2e.py
- HIS_SEE_SHOTS=폴더 면 그림을 남김(연습 학생만) · 컴퓨터가 붐비면 HIS_SEE_MS=25000
"""
import base64, http.server, json, os, re, socketserver, subprocess, sys, threading, urllib.parse
sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOT = os.environ.get('HIS_SEE_SHOTS') or ''
MS = int(os.environ.get('HIS_SEE_MS') or 9000)   # 한 가지를 기다리는 시간(컴퓨터가 붐비면 늘림)
UA = 'Mozilla/5.0 (Linux; Android 14; SM-S921N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Mobile Safari/537.36'
SU = 'https://vcfhttzbzgtszpuahibe.supabase.co'
READ = set(('lec_home lec_att lec_mark_me lec_views_me lec_hk_me lec_paper lec_pdf lec_qna_peek lec_qna_list lec_family lec_range_me lec_feed_me lec_more lec_lis_open lec_doc_open '
            'lec_set_home lec_set_home_v2 lec_set_items lec_set_more lec_set_open_v2 lec_omr_open lec_omr_chk_open').split())
CORS = {'access-control-allow-origin': '*', 'access-control-expose-headers': '*'}
NOTX = '보기만 하는 화면이에요.'
OUTX = '닫으려면 맨 위 ×를 눌러 주세요.'
AGTX = '아직 동의 전이에요. 학생이 자기 휴대폰에서 동의하면 볼 수 있어요.'
VOTX = '대화는 학생 휴대폰에서만 보여요.'
Q = '&lis=1&jn=1&hk=1&goal=1'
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


class Run:
    def __init__(self, eng='chromium'): self.eng = eng
    def __enter__(self):
        while 1:   # 크롬이 막는 문 번호가 걸리면 다시 고름
            self.s = S(('127.0.0.1', 0), H)
            if self.s.server_address[1] not in (1719, 1720, 1723, 2049, 3659, 4045, 4190, 5060, 5061, 6000, 6566, 6665, 6666, 6667, 6668, 6669, 6679, 6697, 10080): break
            self.s.server_close()
        threading.Thread(target=self.s.serve_forever, daemon=True).start()
        self.url = 'http://127.0.0.1:%d/' % self.s.server_address[1]; self.pw = sync_playwright().start()
        self.br = self.pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required', '--mute-audio']) if self.eng == 'chromium' else getattr(self.pw, self.eng).launch()
        return self
    def __exit__(self, *a):
        for c in list(self.br.contexts):
            try: c.unroute_all(behavior='ignoreErrors')
            except Exception: pass
        self.br.close(); self.pw.stop(); self.s.shutdown()
    def ctx(self, w=1280, h=900, pre='', net=None):
        mob = w < 1000
        c = self.br.new_context(viewport={'width': w, 'height': h}, has_touch=mob, is_mobile=mob, locale='ko-KR', color_scheme='light', service_workers='block', **({'user_agent': UA} if mob else {})); c._out = []
        def rt(r):
            u = r.request.url
            if u.startswith((self.url, 'data:', 'blob:')): r.continue_(); return
            c._out.append(r.request.method + ' ' + u)
            if net and net(r): return
            r.abort()
        c.route('**/*', rt)
        c.add_init_script("try { if (!localStorage.getItem('hc-set-cls')) localStorage.setItem('hc-set-cls', '*'); } catch (e) {}")   # FD1 «모든 세트»에서 시작
        c.add_init_script('window.__lecNoTry = 1;' + pre)
        return c
    def page(self, c):
        p = c.new_page(); p.set_default_timeout(MS); p._er = []; p.on('pageerror', lambda e: p._er.append(str(e)[:300])); return p


def tok(who):
    """지어낸 선생님 세션(맨 바깥 창에 한 번만)"""
    return """(() => { try { if (window.top === window && !sessionStorage.getItem('t-in')) { sessionStorage.setItem('t-in', '1'); localStorage.setItem('sb-vcfhttzbzgtszpuahibe-auth-token',
      JSON.stringify({ access_token: 'T-%s', refresh_token: 'R', token_type: 'bearer', expires_in: 3600, expires_at: 4102444800, user: { id: 'u1', aud: 'authenticated', email: '%s@his.kr' } })); } } catch (e) {} })()""" % (who, who)


class Real:
    """진짜 길 흉내. hp = 답을 만드는 연습 서버가 든 딴 창 · log = 서버로 나간 물음 · bad = 나가면 안 되는 것"""
    def __init__(self, R, who='benjamin', w=1280, h=900, flags=Q, pre=''):
        self.R = R; self.who = who; self.log = []; self.bad = []; self.mode = None; self.files = {}; self.nof = False
        self.hp = R.page(R.ctx(1100, 600)); self.hp.goto(R.url + 'class-admin.html?demo=1&as=' + who + flags); self.hp.wait_for_selector('[data-act=seeOpen]')
        self.hp.evaluate("w => LecMock.staff.setMe({ email: w + '@his.kr' })", who or 'benjamin'); a = ''
        t = n = 0   # 선생님 화면이 켜질 때 연습 서버가 스스로 치우는 묵은 녹음(두 번 저장)이 다 끝날 때까지: 1.5초 동안 그대로 · 두 번을 못 봤으면 적어도 6초
        while t < 60:
            self.hp.wait_for_timeout(250); t += 1; b = self.db(); n = 0 if a != b else n + 1; self.wr = getattr(self, 'wr', 0) + (a != b and a != ''); a = b
            if n >= 6 and (self.wr >= 2 or t >= 24): break
        self.c = R.ctx(w, h, pre=(tok(who) if who else '') + ';' + pre, net=self.net)
    def see(self, sid, fn, a): return self.hp.evaluate("([s, f, a]) => { try { return { v: LecMock.see(s, f, a) }; } catch (e) { return { st: e.status || 500 }; } }", [sid, fn, a])
    def db(self): return self.hp.evaluate("() => localStorage.getItem('lec-demo-v1')")
    def dif(self, b0):
        """연습 서버 자료에서 달라진 자리(맞으면 빈 목록)"""
        b1 = self.db()
        if b1 == b0: return []
        try: x, y = json.loads(b0 or '{}'), json.loads(b1 or '{}')
        except ValueError: return ['읽지 못함']
        return ['%s: %s → %s' % (k, json.dumps(x.get(k), ensure_ascii=False)[:160], json.dumps(y.get(k), ensure_ascii=False)[:160]) for k in sorted(set(x) | set(y)) if x.get(k) != y.get(k)] or ['차례만 다름']
    def net(self, r):
        q = r.request; u = q.url
        if not u.startswith(SU): return False
        path = u[len(SU):].split('?')[0]; b = q.post_data or ''
        if self.mode is None and path == '/rest/v1/rpc/lec_see_try':   # 옛 서버 = 함수 없음(첫 화면을 열 때 한 번만 물어야 맞음)
            self.tries = getattr(self, 'tries', 0) + 1; r.fulfill(status=404, headers=CORS, content_type='application/json', body=json.dumps({'code': 'PGRST202', 'message': 'no'})); return True
        rec = {'m': q.method, 'p': path, 'b': b[:300], 'see': q.headers.get('x-lec-see', ''), 'auth': q.headers.get('authorization', '')}; self.log.append(rec)
        def js(st, o): r.fulfill(status=st, headers=CORS, content_type='application/json', body=json.dumps(o)); return True
        if self.mode == 'net': r.abort('connectionfailed'); return True
        if isinstance(self.mode, int): return js(self.mode, {'code': 'X', 'message': 'x'})
        if q.method == 'POST' and path == '/rest/v1/rpc/lec_see':
            a = json.loads(b or '{}'); ar = a.get('p_args') or {}; rec['fn'] = a.get('p_fn')
            if sorted(a) != ['p_args', 'p_fn', 'p_sid'] or a['p_fn'] not in READ or 'p_key' in ar or 'p_box' in ar or rec['auth'] != 'Bearer T-' + self.who: self.bad.append(rec)
            v = self.see(a['p_sid'], a['p_fn'], ar); return js(200, v['v']) if 'v' in v else js(v['st'], {'code': 'PGRST202', 'message': 'no'})
        m = re.match(r'^/storage/v1/object/sign/(lec-aud|lec-doc)$', path)
        if q.method == 'POST' and m:
            a = json.loads(b or '{}'); sid = bytes.fromhex(rec['see']).decode('utf-8') if rec['see'] else ''; rec['fn'] = 'sign'
            if not sid or rec['auth'] != 'Bearer T-' + self.who: self.bad.append(rec)
            o = self.hp.evaluate("([s, b, p]) => LecMock.seeUrls(s, b, p)", [sid, m[1], a.get('paths') or []]) or {}; out = []
            for x in a.get('paths') or []:
                if x in o: self.files[m[1] + '/' + x] = o[x]
                out.append({'error': None if x in o else 'no', 'path': x, 'signedURL': '/object/sign/%s/%s?token=z' % (m[1], x) if x in o else None})
            return js(200, out)
        m = re.match(r'^/storage/v1/object/sign/((?:lec-aud|lec-doc)/.+)$', path)
        if q.method in ('GET', 'HEAD') and m and m[1] in self.files:
            v = self.hp.evaluate("""async u => { const x = await fetch(u), b = new Uint8Array(await x.arrayBuffer()); let s = ''; for (let i = 0; i < b.length; i += 32768) s += String.fromCharCode.apply(null, b.subarray(i, i + 32768)); return [x.headers.get('content-type') || '', btoa(s)]; }""", self.files[m[1]])
            r.fulfill(status=200, headers=CORS, content_type=v[0] or 'application/octet-stream', body=base64.b64decode(v[1])); return True
        if q.method in ('GET', 'HEAD') and path.startswith('/storage/v1/object/public/'): r.fulfill(status=404, headers=CORS, body='{}'); return True
        self.bad.append(rec); return js(200, {'ok': True})
    def open(self, sid='s1002|이바다', name='이바다', tk='0123456789abcdef01', ago=0, lab=True, wait=True, ls=None):
        p = self.R.page(self.c); p.goto(self.R.url + 'manifest.webmanifest')
        if lab: p.evaluate("([k, s, n, g]) => localStorage.setItem('his-class-see:' + k, JSON.stringify({ v: 1, at: Date.now() - g, s: s, n: n }))", [tk, sid, name, ago])
        if ls: p.evaluate("o => { for (const k in o) localStorage.setItem(k, o[k]); }", ls)
        p.goto(self.R.url + 'class.html?preview=stu-' + tk)
        if wait: p.wait_for_selector('iframe', timeout=15000); inner(p).wait_for_selector('#app *'); p.wait_for_timeout(900)
        return p


def inner(p):
    for _ in range(80):
        for f in p.frames:
            if 'in=1' in f.url: return f
        p.wait_for_timeout(50)
    raise RuntimeError('안쪽 창 없음')


def again(p):
    p.evaluate("() => { const i = document.querySelector('iframe'); i.src = i.getAttribute('src'); }"); p.wait_for_timeout(250); f = inner(p); f.wait_for_selector('[data-act=s1more]'); p.wait_for_timeout(300); return f


def band(p): return p.evaluate("() => { const e = document.querySelector('.pvt'); return e ? e.innerText.replace(/\\s*\\n+\\s*/g, ' | ') : ''; }")
def body(p): return p.evaluate("() => document.body.innerText.replace(/\\s*\\n+\\s*/g, ' | ')")
def toast(f): return f.evaluate("() => { const t = document.getElementById('pvToast'); return t && / on/.test(' ' + t.className) ? t.textContent : ''; }")
def keys(p): return p.evaluate("() => { const o = {}; for (const s of [localStorage, sessionStorage]) for (let i = 0; i < s.length; i++) { const k = s.key(i); if (k.indexOf('his-class-see:') && k !== 't-in') o[k] = s.getItem(k); } return o; }")
def dwt(p): return p.evaluate("() => document.getElementById('dw').innerText")
def names(p): return p.evaluate("() => [].map.call(document.querySelectorAll('#dw [data-act=seeGo] b'), e => e.textContent)")
def pick(p, n=0): p.click('#dw [data-act=seeCls] >> nth=%d' % n); p.wait_for_timeout(200)   # 반을 눌러야 이름이 나옴
def shot(p, n):
    if SHOT: os.makedirs(SHOT, exist_ok=True); p.screenshot(path=os.path.join(SHOT, 'see_' + n + '.png'))


def t_pick():
    with Run() as R:
        for w, h in ((1280, 860), (820, 1100), (390, 844)):
            c = R.ctx(w, h); p = R.page(c); p.goto(R.url + 'class-admin.html?demo=1' + Q); p.wait_for_selector('[data-act=seeOpen]')
            b = p.evaluate("() => ['seeOpen', 'copyAddr'].map(a => { const r = document.querySelector('.side [data-act=' + a + ']').getBoundingClientRect(); return [Math.round(r.top), Math.round(r.left)]; })")
            ck('%d 단추 자리(860 아래 = 한 줄)' % w, (b[0][0] == b[1][0] and b[0][1] < b[1][1]) if w < 861 else b[0][0] < b[1][0], b)
            p.click('[data-act=seeOpen]'); p.wait_for_timeout(400); t = dwt(p)
            ck('%d 칸: 체험 학생 먼저 · 우리 학생 «기록에 남지 않아요»' % w, '누구로 볼까요?' in t and t.index('체험 학생') < t.index('우리 학생') and '기록에 남지 않아요' in t, t[:200])
            ck('%d 처음엔 이름이 안 보임(반을 누르거나 이름을 적기 전)' % w, not names(p) and '반을 누르거나 이름을 적어 주세요.' in t and not any(x in t for x in ('김하늘', '이바다', '한겨울')), t[:200]); shot(p, 'pick0_%d' % w); pick(p); t = dwt(p)
            ck('%d 반을 누르면 그 반 이름 · 동의 전인지는 안 적음' % w, names(p) == ['김하늘', '박구름', '이바다', '정단비', '최새봄'] and '동의 전' not in t and '기록 안 함' not in t, (names(p), t[:200]))
            ck('%d 가로 넘침 없음' % w, p.evaluate("() => document.documentElement.scrollWidth <= innerWidth && document.getElementById('dw').scrollWidth <= document.getElementById('dw').clientWidth"))
            ck('%d 단추 크기 44 이상' % w, p.evaluate("() => [].every.call(document.querySelectorAll('#dw .see-r'), e => e.getBoundingClientRect().height >= 44)")); shot(p, 'pick_%d' % w)
            n0 = p.locator('.see-r[data-act=seeGo]').count(); p.click('#dw [data-act=seeCls] >> nth=1'); p.wait_for_timeout(250)
            ck('%d 반을 바꾸면 그 반 학생' % w, '한겨울' in names(p) and '이바다' not in names(p), n0); q = '#dw [data-k=seeq]'
            for x, want in (('이바', ['이바다']), ('ㅇ', None), ('김한', ['김하늘']), ('없는이', [])):
                p.fill(q, x); p.wait_for_timeout(120); g = names(p); ck('%d 이름 찾기 «%s»' % (w, x), (g == want if want is not None else '이바다' in g and '윤가람' in g) and p.locator('#dw .see-c .on').count() == 0 and ('찾는 학생이 없어요' in dwt(p)) == (want == []), g)
            p.fill(q, '이바다'); p.wait_for_timeout(120); ck('%d 이름 찾기 = 글 칸 초점 그대로 · 이름 아래 반' % w, p.evaluate("() => document.activeElement.getAttribute('data-k')") == 'seeq' and '고1 A반' in p.locator('#dw [data-act=seeGo]').inner_text()); shot(p, 'find_%d' % w)
            pick(p); ck('%d 반을 누르면 적은 이름은 지워짐' % w, p.input_value(q) == '' and len(names(p)) == 5, (p.input_value(q), names(p))); pick(p); ck('%d 한 번 더 누르면 이름이 접힘' % w, not names(p)); pick(p)
            if w == 1280:
                p.keyboard.press('Escape'); p.wait_for_timeout(300); ck('Esc = 닫히고 초점은 단추로', p.evaluate("() => document.getElementById('dw').hidden && document.activeElement.getAttribute('data-act')") == 'seeOpen', p.evaluate("() => document.activeElement.outerHTML.slice(0, 90)")); p.click('[data-act=seeOpen]'); p.wait_for_timeout(250); ck('다시 열면 처음 모습(이름 없음)', not names(p))
            ck('%d 화면 오류 없음' % w, not p._er, p._er); c.close()
        # 다른 선생님 = 자기 반만
        c = R.ctx(1280, 860); p = R.page(c); p.goto(R.url + 'class-admin.html?demo=1&as=joey' + Q); p.wait_for_selector('[data-act=seeOpen]'); p.click('[data-act=seeOpen]'); p.wait_for_timeout(400); p.fill('#dw [data-k=seeq]', '한겨울'); p.wait_for_timeout(150); g = names(p); pick(p); t = dwt(p)
        ck('다른 선생님 = 자기 반 학생만(이름 찾기도)', not g and '이바다' in t and '한겨울' not in t and '고2 B반' not in t, (g, t[:200])); pops = []; c.on('page', lambda q: pops.append(q))
        a = p.locator('.see-r:has-text("이바다")'); ck('누르기 전 주소에 이름 · 열쇠말 없음', '이바다' not in a.get_attribute('href') and '%' not in a.get_attribute('href'), a.get_attribute('href')); a.click(); lab = p.evaluate("() => { const k = Object.keys(localStorage).filter(k => k.indexOf('his-class-see:') === 0)[0]; return k ? Object.keys(JSON.parse(localStorage.getItem(k))).join() : ''; }"); ck('이름표 = 누구인지만', lab in ('', 'v,at,s,n'), lab)
        for _ in range(MS // 300):   # 새 탭이 뜰 때까지(붐비면 늦음)
            if pops and 'preview=' in pops[0].url: break
            p.wait_for_timeout(300)
        p.wait_for_timeout(600)
        ck('PC = 새 탭으로 열림', len(pops) == 1 and 'preview=stu-' in pops[0].url and '%' not in pops[0].url, [x.url for x in pops]); q = pops[0]; q.wait_for_selector('iframe'); q.wait_for_timeout(900)
        ck('띠 = 이름 + 보기만', band(q).startswith('이바다 학생 앱 | 보기만 해요 · 이 학생 기록에 남지 않아요'), band(q)); ck('창 제목에 이름 없음', '이바다' not in q.title(), q.title()); shot(q, 'pc')
        ck('이름표를 치움', not q.evaluate("() => Object.keys(localStorage).filter(k => k.indexOf('his-class-see:') === 0).length"))
        ck('새 탭을 연 뒤 = 선생님 화면의 고르는 칸은 처음 모습(이름이 안 보임)', p.evaluate("() => !document.getElementById('dw').hidden") and not names(p) and '이바다' not in dwt(p) and p.locator('#dw [data-act=seeCls].on').count() == 0, dwt(p)[:160])
        p.evaluate("() => document.querySelector('[data-act=tab][data-v=stat]').click()"); p.wait_for_timeout(600); p.evaluate("() => [].filter.call(document.querySelectorAll('[data-act=stuOpen]'), e => /이바다/.test(e.innerText))[0].click()"); p.wait_for_timeout(500)
        ck('학생 서랍에도 «학생으로 보기»', p.locator('#dw .see-lk').count() == 1); p.click('#dw .see-lk'); p.wait_for_timeout(1500); ck('서랍 지름길도 열림', len(pops) == 2 and band(pops[1]).startswith('이바다 학생 앱'), len(pops))


def t_try():
    with Run() as R:
        c = R.ctx(430, 932, pre=tok('benjamin')); p = R.page(c); p.goto(R.url + 'class.html?preview=stu-try'); p.wait_for_selector('iframe'); f = inner(p); f.wait_for_selector('[data-act=s1more]'); p.wait_for_timeout(600); k0 = keys(p)
        ck('체험 띠', band(p) == '체험 학생 앱 | 무엇이든 눌러 보세요 · 기록은 남지 않아요', band(p)); t = body(f); shot(p, 'try')
        ck('체험에 다 보임: 성장일지 · 과제 · 마일리지 · 공지 · 듣기 · 자료 · 히즈톡', all(x in t for x in ('성장일지', '과제', '장학마일리지', '토요일 보강 안내', '듣기', '수업 자료')) and f.locator('[data-act=say]').count() == 1, t[:300])
        ck('저장 곳 = 이 창 메모리', f.evaluate("() => { localStorage.setItem('t-x', '1'); return window.__lecSeeMem === 1 && localStorage.getItem('t-x') === '1' && window.top.localStorage.getItem('t-x') === null; }"))
        f.locator('[data-act=s1lis]').first.click(); f.wait_for_selector('[data-l=p1]')
        for i in range(17):
            f.locator('#lsN button').nth(i).click(); f.locator('[data-l=p%d]' % (i % 5 + 1)).click()
        f.locator('[data-l=end]').click(); p.wait_for_timeout(1500); ck('듣기 = 풀고 채점까지', '채점 끝' in body(f), body(f)[:160])
        f = again(p); f.locator('[data-act=say]').click(); f.locator('[data-act=vowho]').first.click(); f.fill('textarea', '시험이에요'); f.locator('[data-act=vosend]').click(); p.wait_for_timeout(900)
        ck('히즈톡 = 보내기까지(지어낸 서버로) · 한 화면 그대로(12-30)', '시험이에요' in body(f) and f.locator('.vo-m .vo-r:not(.vo-p)').count() == 1 and not f.locator('.vo-fx').count(), body(f)[:200])
        f.fill('textarea', '답 전에 하나 더'); f.locator('[data-act=vosend]').click(); p.wait_for_timeout(900); ck('히즈톡 = 답을 기다리지 않고 이어 쓰기까지', f.evaluate("() => [...document.querySelectorAll('.vo-m .vo-r:not(.vo-p) .vo-b')].map(e => e.textContent).join('|')") == '시험이에요|답 전에 하나 더' and not f.locator('.vo-fx').count(), body(f)[:200])
        f = again(p); f.locator('[data-act=jr]').click(); f.locator('[data-act=hkg]').first.click(); p.wait_for_timeout(700); ck('과제 시작 = 진행 중', '진행 중' in body(f), body(f)[:200])
        f = again(p); f.locator('[data-act=me]').click(); f.locator('[data-act=logout]').first.click(); p.wait_for_timeout(300); ck('나가기 = 안내 한 줄', toast(f) == '체험에서는 쓰지 않는 단추예요. 닫으려면 맨 위 ×를 눌러 주세요.', toast(f))
        ck('이 기기 저장 곳 그대로', keys(p) == k0, keys(p).keys()); ck('진짜 서버로 간 것 0', not [u for u in c._out if 'supabase' in u], c._out[:4]); ck('화면 오류 없음', not p._er, p._er)


STEPS = {'어휘': ['[data-act=s1more]', '[data-act=s1open]:has-text("어휘") >> nth=0'], '구문': ['[data-act=s1open]:has-text("구문") >> nth=0'], '듣기': ['[data-act=s1lis] >> nth=0'], '성장일지': ['[data-act=jr]'], '소식': ['[data-act=news]'],
         '시험 범위': ['a[href="#rng"]'], '강의': ['a[data-act=go][href^="#v="] >> nth=0'], '문서': ['[data-act=s1doc] >> nth=0']}
def go(p, f, n):
    for s in STEPS.get(n, []): f.locator(s).first.click(); p.wait_for_timeout(350)
    if n in ('듣기', '문서'): f.wait_for_selector({'듣기': '.big', '문서': '[data-l=sv]'}[n], timeout=15000)
    p.wait_for_timeout(600)


def t_stu():
    with Run() as R:
        mine = {'lec-key': 'MINE', 'lec-demo-v1': '{"x":1}', 'lec-name': '다른 학생'}; X = Real(R, w=390, h=844, flags=Q + '&vo=1'); b0 = X.db(); p = X.open(ls=mine); f = inner(p); f.wait_for_selector('[data-act=s1more]'); k0 = keys(p)
        ck('띠', band(p) == '이바다 학생 앱 | 보기만 해요 · 이 학생 기록에 남지 않아요', band(p)); ck('첫 화면', '바다의 성장일지' in body(f)); shot(p, 'stu')
        ck('안쪽은 메모리 저장', f.evaluate("() => window.__lecSeeMem === 1 && !!window.__lecPvSee")); PRESS = {
            '쌓인 오답': ([], '[data-act=s1due]'), '문법 바로 시작': ([], '[data-act=s1open]:has-text("문법") >> nth=0'), '어휘 시험': (STEPS['어휘'], '[data-act=s1test]'), '말하기 시작': (STEPS['구문'] + ['.btn-fill[data-act=s1Zgu]'], '[data-a=go]'),
            '과제 시작': (['[data-act=jr]'], '[data-act=hkg] >> nth=0'), '과제 체크': (['[data-act=jr]'], '[data-act=hkc] >> nth=0'), '장면 담기': (STEPS['강의'], '[data-act=mark] >> nth=0'), '나가기': (['[data-act=me]'], '[data-act=logout] >> nth=0'),
            '대화': ([], '[data-act=say]'), '질문 쓰기': (STEPS['강의'] + ['[data-act=tab]:has-text("질문")'], '[data-act=post], [data-act=mark] >> nth=0'), '듣기 답 고르기': (['[data-act=s1more]', '[data-act=s1lis] >> nth=1'], '[data-l=p1]')}
        for n, (st, last) in PRESS.items():
            f = again(p)
            try:
                for s in st: f.locator(s).first.click(); p.wait_for_timeout(400)
                f.locator(last).first.click(timeout=15000); p.wait_for_timeout(250); ck(n + ' = 안내 한 줄', toast(f) == {'나가기': OUTX, '대화': VOTX}.get(n, NOTX), toast(f) or body(f)[:120] or 'BLANK ' + str(f.evaluate("() => [document.readyState, location.hash, document.body.innerHTML.length, !!window.LecSet]")))
            except Exception as e: ck(n + ' = 안내 한 줄', False, str(e)[:160])
        f = again(p); go(p, f, '어휘'); f.locator('[data-act=s1mem]').click(); p.wait_for_timeout(500); a = body(f); f.locator('[data-act=s1flip]').click(); p.wait_for_timeout(500); b = body(f); f.locator('[data-act=s1yes]').click(); p.wait_for_timeout(700); ck('외우기 = 뒤집고 넘겨 볼 수 있음', a != b and '2 / ' in body(f) and not toast(f), body(f)[:100])
        ck('해 보기를 받는지는 한 번만 물음', getattr(X, 'tries', 0) == 1, getattr(X, 'tries', 0)); ck('서버로 나간 것 = 읽기만', not X.bad and {x.get('fn') for x in X.log if x['m'] == 'POST'} <= READ | {'sign'}, X.bad[:3]); ck('그 학생 자료 그대로', X.db() == b0, X.dif(b0)); ck('이 기기에 있던 것 그대로', keys(p) == k0 and k0.get('lec-key') == 'MINE', set(keys(p)) ^ set(k0)); ck('화면 오류 없음', not p._er, p._er)


def t_same():
    with Run() as R:
        X = Real(R, w=390, h=844); p = X.open(); L = "() => document.body.innerText.split('\\n').map(x => x.trim()).filter(Boolean)"; a = {}; b = {}
        for n in ['첫 화면'] + list(STEPS): f = again(p); go(p, f, n); a[n] = f.evaluate(L)
        c = R.ctx(390, 844, pre="try { if (!localStorage.getItem('lec-demo-v1')) localStorage.setItem('lec-demo-v1', %s); } catch (e) {}" % json.dumps(X.db())); q = R.page(c); q.goto(R.url + 'class.html?demo=1' + Q)
        q.fill('#lgName', '이바다'); q.fill('#lgPin', '2345'); q.click('#lgBtn'); q.wait_for_selector('[data-act=s1more]')
        for n in ['첫 화면'] + list(STEPS): q.goto('about:blank'); q.goto(R.url + 'class.html?demo=1' + Q); q.wait_for_selector('[data-act=s1more]'); q.wait_for_timeout(400); go(q, q, n); b[n] = [x for x in q.evaluate(L) if x != '홈 화면에 앱으로 추가']   # 폰에 까는 단추만 다름
        for n in a: ck(n + ' = 그 학생이 보는 글과 같음', a[n] == b[n], [x for x in a[n] if x not in b[n]][:4] + ['/'] + [x for x in b[n] if x not in a[n]][:4])


def t_cons():
    with Run() as R:
        X = Real(R, w=390, h=844); b0 = X.db()
        for sid, nm in (('s1001|김하늘', '김하늘'), ('s1003|박구름', '박구름')):
            p = X.open(sid, nm); f = inner(p); ck(nm + ' = 그 학생이 보는 «기록 안내»', '동의하고 들어가기' in body(f) and band(p).startswith(nm), body(f)[:120]); f.locator('[data-act=agree]').click(); p.wait_for_timeout(500)
            ck(nm + ' 동의 = 대신 눌러 주지 않음 · 까닭', toast(f) == AGTX and '동의하고 들어가기' in body(f), toast(f)); p.close()
        ck('쓰기 0 · 자료 그대로', not X.bad and X.db() == b0, X.bad[:2] + X.dif(b0))


def t_stop():
    with Run() as R:
        def one(n, want, who='joey', mode=None, flags=Q, log=1, **k):
            X = Real(R, who, flags=flags); X.mode = mode; p = X.open(wait=False, **k); p.wait_for_function("() => /주세요|열지 못했어요|닿지 않아요|풀렸어요|명단에 없는|맡은 반|들어와요/.test(document.body.innerText)", timeout=15000); p.wait_for_timeout(300); t = body(p); ck(n, want in t and not p.locator('iframe').count() and len(X.log) <= log and not X.bad, (t[:200], len(X.log))); return X, p
        one('남의 반 학생', '맡은 반 학생만 볼 수 있어요.', sid='s2001|한겨울', name='한겨울'); one('명단에 없는 학생', '명단에 없는 학생이에요.', who='benjamin', sid='s9|없는이', name='없는이')
        one('이름표 없음 = 서버에 안 물음', '선생님 화면의 ‘학생으로 보기’에서 다시 골라 주세요.', lab=False, log=0); one('11분 지난 이름표', '선생님 화면의 ‘학생으로 보기’에서 다시 골라 주세요.', ago=660000, log=0)
        one('선생님 로그인 없음 = 학생 앱 들어가기', '이름과 등원 번호로 들어와요', who='', log=0)
        one('옛 서버(기능 없음)', '학생 앱을 열지 못했어요.', flags='&lis=1&nosee=1'); one('로그인 풀림(401)', '선생님 로그인이 풀렸어요.', mode=401); one('꺼 둠(403)', '학생 앱을 열지 못했어요.', mode=403); one('서버 아픔(500)', '학생 앱을 열지 못했어요.', mode=500)
        X, p = one('인터넷 끊김', '지금 서버에 닿지 않아요.', mode='net'); X.mode = None; p.locator('button:has-text("다시 시도")').click(); p.wait_for_selector('iframe'); ck('다시 시도 = 열림', True)
        f = inner(p); f.wait_for_selector('[data-act=s1more]'); p.wait_for_timeout(400); X.mode = 'net'; f.locator('[data-act=s1lis]').first.click(); p.wait_for_timeout(1800); t = body(f); print('   보는 중 끊김:', t[:120]); ck('보는 중 끊김 = 학생 앱의 안내 글(멈추지 않음)', re.search('연결|닿지|다시', t) and not p._er, (t[:160], p._er))
        p.evaluate("() => { const i = document.querySelector('iframe'); i.src = i.getAttribute('src'); }"); p.wait_for_timeout(3500); t = body(inner(p)); print('   끊긴 채 처음부터:', t[:160]); ck('끊긴 채 처음부터 = 안내 글', re.search('연결|닿지|다시', t) and not p._er, (t[:160], p._er))


def t_close(eng='chromium'):
    with Run(eng) as R:
        for w, h in ((390, 844), (820, 1180)):
            c = R.ctx(w, h); p = R.page(c); p.goto(R.url + 'class-admin.html?demo=1' + Q); p.wait_for_selector('[data-act=seeOpen]'); p.click('[data-act=seeOpen]'); p.wait_for_timeout(300); pick(p); p.locator('.see-r:has-text("이바다")').click(); p.wait_for_selector('iframe'); p.wait_for_timeout(700); n = '%s %d ' % (eng, w)
            ck(n + '같은 창에서 열림', len(c.pages) == 1 and band(p).startswith('이바다 학생 앱'), band(p)); ck(n + '넘침 없음', p.evaluate("() => document.documentElement.scrollWidth <= innerWidth")); shot(p, eng[0] + str(w))
            p.reload(); p.wait_for_selector('iframe'); ck(n + '새로 고침 = 그대로', band(p).startswith('이바다 학생 앱')); p.go_back(); p.wait_for_selector('#dw .see-b'); p.wait_for_timeout(300); ck(n + '뒤로 = 선생님 화면 · 고르는 칸은 처음 모습(이름 없음)', 'class-admin' in p.url and not names(p) and '누구로 볼까요?' in dwt(p), (p.url[-40:], names(p)))
            ck(n + '뒤로 = 이름표도 치움', not p.evaluate("() => Object.keys(sessionStorage).filter(k => k.indexOf('his-class-see:') === 0).length")); pick(p); p.locator('.see-r:has-text("이바다")').click(); p.wait_for_selector('iframe'); p.wait_for_timeout(500); p.locator('.pvx').first.click(); p.wait_for_selector('#dw .see-b'); p.wait_for_timeout(300); ck(n + '닫아도 다른 학생 이름이 안 보임', not names(p), names(p)); ck(n + '닫기 = 선생님 화면 · 이름표 치움', not p.evaluate("() => Object.keys(localStorage).concat(Object.keys(sessionStorage)).filter(k => k.indexOf('his-class-see:') === 0).length")); ck(n + '오류 없음', not p._er, p._er); c.close()


def t_sf():
    t_close('webkit')
    with Run('webkit') as R:
        X = Real(R, w=390, h=844); b0 = X.db(); p = X.open(); f = inner(p); f.wait_for_selector('[data-act=s1more]'); ck('사파리: 진짜 길로 열림', '바다의 성장일지' in body(f)); f.locator('[data-act=s1due]').click(); p.wait_for_timeout(250); ck('사파리: 안내 한 줄', toast(f) == NOTX, toast(f))
        ck('사파리: 읽기만 · 자료 그대로', not X.bad and X.db() == b0, X.bad[:2] + X.dif(b0)); c = R.ctx(390, 844, pre=tok('benjamin')); q = R.page(c); q.goto(R.url + 'class.html?preview=stu-try'); q.wait_for_selector('iframe'); inner(q).wait_for_selector('[data-act=s1more]'); ck('사파리: 체험 열림', band(q).startswith('체험 학생 앱')); ck('사파리: 오류 없음', not p._er and not q._er, p._er + q._er)


def t_keep():
    with Run() as R:
        c = R.ctx(390, 844); p = R.page(c); got = []; p.on('request', lambda r: got.append(r.url.split('/')[-1].split('?')[0])); p.goto(R.url + 'class.html?demo=1' + Q); p.wait_for_selector('#lgName')
        ck('학생 앱은 class-see.js 를 안 읽음', 'class-see.js' not in got and 'class-preview.js' not in got); p.fill('#lgName', '이바다'); p.fill('#lgPin', '2345'); p.click('#lgBtn'); p.wait_for_selector('[data-act=s1more]')
        ck('학생 앱 저장 곳 = 이 기기', p.evaluate("() => !window.__lecSeeMem && !!localStorage.getItem('lec-demo-v1')")); p.locator('[data-act=s1due]').click(); p.wait_for_timeout(700); ck('학생 앱 = 오답 풀기가 열림', not toast(p) and '쌓인 오답' in body(p) or p.locator('[data-act=s1opt], #sIn').count() > 0, body(p)[:120])
        c = R.ctx(1280, 860); a = R.page(c); a.goto(R.url + 'class-admin.html?demo=1' + Q); a.wait_for_selector('[data-act=seeOpen]'); lid = a.evaluate("() => JSON.parse(localStorage.getItem('lec-demo-v1')).lecture[0].id"); a.goto(R.url + 'class.html?demo=1&preview=' + lid); a.wait_for_selector('iframe'); f = inner(a); f.wait_for_selector('#app *'); a.wait_for_timeout(900)
        ck('원래 있던 «미리 보기»(옛 이름 «학생 화면») 창 그대로', '미리 보기' in band(a) and len(body(f)) > 40 and not f.evaluate("() => window.__lecSeeMem || 0"), (band(a), body(f)[:100])); a.goto(R.url + 'class-admin.html?demo=1&lis=1' + Q); a.wait_for_selector('[data-act=tab][data-v=lec]'); a.wait_for_timeout(700); a.click('[data-act=tab][data-v=lec]'); a.wait_for_selector('tr.lr .stu.stv')
        # 12-28 원장님 «바꾸기»: 이름이 비슷한 «학생으로 보기»와 헷갈리지 않게 옛 단추 이름은 «미리 보기» 하나(강의 줄 · 문서 줄 · 고른 강의 칸 · 새 세트)
        nm = "(s) => [].filter.call(document.querySelectorAll(s), e => e.offsetWidth).map(e => e.innerText.trim() + (/미리 보기/.test(e.getAttribute('aria-label')) && !/학생 화면/.test(e.getAttribute('aria-label')) ? '' : ' ✕ ' + e.getAttribute('aria-label')))"
        try: a.wait_for_selector('tr.lr [data-act=ltDvw]')   # 문서 줄은 나중에 읽는 파일이 그림
        except Exception: pass
        g = a.evaluate(nm, 'tr.lr .stu'); ck('강의 · 문서 줄 단추 %d개 이름 = «미리 보기»' % len(g), len(g) > 5 and set(g) == {'미리 보기'}, sorted(set(g))[:3]); ck('문서 줄도 있음', a.locator('tr.lr [data-act=ltDvw]').count() > 0)
        with c.expect_page() as pop: a.locator('tr.lr .stu.stv').first.click()
        b = pop.value; b.wait_for_selector('iframe'); ck('누르면 새 탭에서 그 강의 미리 보기', 'preview=' in b.url and '미리 보기' in band(b) and 'stu-' not in b.url, (b.url[-60:], band(b))); b.close()
        a.locator('tr.lr [data-act=colOpen]').first.click(); a.wait_for_selector('#dw .in-act a.btn'); g = a.evaluate(nm, '#dw .in-act a.btn'); ck('고른 강의 칸 = «미리 보기»', g == ['미리 보기'], g); a.keyboard.press('Escape'); a.wait_for_timeout(300)
        a.click('[data-act=tab][data-v=set]'); a.wait_for_selector('[data-act=sxNew]'); a.click('[data-act=sxNew]'); a.wait_for_selector('.sx-pvl'); g = a.evaluate(nm, '.sx-pvl'); ck('새 세트 = «미리 보기»', g == ['미리 보기'], g)
        # 12-28 원장님 «바꾸기»(두 번째): 남이 올린 강의의 «보기»는 «미리 보기»와 나란히 놓여 헷갈림 → «강의 정보»(«…» 메뉴 · 고른 강의 칸 · 학생별 진도 창 · 열리는 창 제목) · 내가 올린 강의는 «고치기» 그대로
        j = R.page(R.ctx(1680, 900)); j.goto(R.url + 'class-admin.html?demo=1&as=joey' + Q); j.wait_for_selector('[data-act=tab][data-v=lec]'); j.wait_for_timeout(700); j.click('[data-act=tab][data-v=lec]'); j.wait_for_selector('tr.lr [data-act=rowMenu]')
        own = j.evaluate("() => { const by = {}; JSON.parse(localStorage.getItem('lec-demo-v1')).lecture.forEach(l => { by[l.id] = l.created_by; }); return [].map.call(document.querySelectorAll('tr.lr [data-act=colOpen]'), e => e.getAttribute('data-l')).filter(id => by[id]).map(id => [id, by[id]]); }")
        for who, name, ttl in (('Benjamin', '강의 정보', '강의 정보'), ('Joey', '고치기', '강의 고치기')):
            q = '[data-l="%s"]' % [x[0] for x in own if x[1] == who][0]; one = lambda s: j.locator(s).first.inner_text().strip()
            j.locator('tr.lr [data-act=rowMenu]' + q).click(); g = [one('tr.lr .menu [data-act=mnEdit] span')]; j.keyboard.press('Escape')
            j.locator('tr.lr:has([data-act=rowMenu]%s) td' % q).first.click(); j.wait_for_selector('#dw .in-act [data-act=mnEdit]' + q); g += [one('aside.ia .in-act [data-act=mnEdit]' + q), one('#dw .in-act [data-act=mnEdit]')]   # 줄 누름 = 0.26초 뒤 진도 창(두 번 누름을 기다림)
            j.locator('#dw .in-act [data-act=mnEdit]').click(); j.wait_for_selector('#ed-t'); t = one('#ed-t'); no = '올린 선생님과 원장님만' in j.locator('#ed').inner_text()
            ck('Joey가 보는 %s의 강의 = «%s» 세 곳 · 창 제목 «%s»' % (who, name, ttl), g == [name] * 3 and t == ttl and no == (who != 'Joey'), (g, t, no)); j.locator('#ed [data-act=edClose]').first.click(); j.wait_for_timeout(300); j.keyboard.press('Escape'); j.wait_for_timeout(300)
        ck('오류 없음', not p._er and not a._er and not j._er, p._er + a._er + j._er)


def t_idle():
    with Run() as R:
        X = Real(R, w=390, h=844); p = R.page(X.c); p.clock.install(); p.goto(R.url + 'manifest.webmanifest'); p.evaluate("() => localStorage.setItem('his-class-see:0123456789abcdef01', JSON.stringify({ v: 1, at: Date.now(), s: 's1002|이바다', n: '이바다' }))"); p.goto(R.url + 'class.html?preview=stu-0123456789abcdef01')
        p.wait_for_selector('iframe'); f = inner(p); f.wait_for_selector('[data-act=s1more]'); p.wait_for_timeout(500); n = len(X.log); p.clock.fast_forward('30:00'); p.wait_for_timeout(1500); m = len(X.log) - n
        ck('30분 켜 두어도 서버에 거의 안 물음(%d번)' % m, m <= 12, [x.get('fn') for x in X.log[n:]][:14]); ck('쓰기 0', not X.bad, X.bad[:2])


ALL = {'고르기': t_pick, '체험': t_try, '우리학생': t_stu, '같은글': t_same, '동의전': t_cons, '막힘': t_stop, '닫기': t_close, '사파리': t_sf, '그대로': t_keep, '쉬는때': t_idle}

if __name__ == '__main__':
    want = [a for a in sys.argv[1:] if a in ALL]
    if len(want) == 1: ALL[want[0]](); print('\n끝:', '모두 맞음' if not bad else '✕ %d' % len(bad), bad)
    else:   # 하나씩 따로 켜서 돌림(서로 물들지 않게) · 둘씩 함께
        fail = []; todo = list(want or ALL); run = []
        while todo or run:
            while todo and len(run) < 2: n = todo.pop(0); run.append((n, subprocess.Popen([sys.executable, '-X', 'utf8', os.path.abspath(__file__), n], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding='utf-8', errors='replace')))
            n, r = run.pop(0); o, e = r.communicate(); no = [x for x in o.split('\n') if x.startswith('✕')]
            print(('○ ' if not no and r.returncode == 0 else '✕ ') + n, '· 맞음 %d' % o.count('○ '), '' if r.returncode == 0 else (e or '')[-300:]); [print('   ', x[:300]) for x in no]
            if no or r.returncode: fail.append(n)
        print('끝:', '모두 맞음' if not fail else fail); sys.exit(1 if fail else 0)
