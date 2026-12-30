# -*- coding: utf-8 -*-
"""SN1(12-26) 카드를 넘기거나 누르면 바로 발음 · «어휘» 이름 시험 — 연습 서버 class-mock.js 만 · 운영 DB 0 · 헤드리스
Usage:
  py -3 _check/class_sn1_e2e.py [--engine chromium|webkit] [--part a,b,c,d,e] [--shots <폴더>]

a 어휘 카드: 열자마자 · 넘기자마자 · 누르자마자 들림 · 나오는 말은 안 끊음 · 자동 발음을 끄면 조용(🔊 만) · 다시 열어도 기억
b 구문: 문장이 나오면 저절로 · 카드(🔊) 누름 · 말 빠르기 · ② 영어가 가려져 있으면 조용 · 보이면 바로 · 열어만 보고 나가면 아무것도 안 적음
c 폰마다 다른 것: 누름 안에서만 열리는 말소리 · 아예 막힘 · 끊은 바로 뒤를 삼킴 · 줄에 선 채 멎음 · 끊김 소식이 새 말로 옴 · 목소리 없음 · 늦게 옴 · 화면을 숨김 · 더 좋은 목소리
d 자리: 폭 여덟 · 먹빛 · 영상 없는 반 · 긴 꼬리표 = 🔊 와 꼬리표가 안 겹침 · 스위치와 빠르기가 한 줄
e 이름: 학생 · 관리 화면에 보이는 글이 모두 «어휘»
"""
import argparse, functools, http.server, io, json, os, re, socketserver, sys, threading, time, traceback

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
from playwright.sync_api import sync_playwright   # noqa: E402

R = []


def ok(name, cond, info=''):
    R.append((bool(cond), name))
    print('%s %s%s' % ('통과' if cond else '실패', name, (' · ' + str(info)[:500]) if not cond or info else ''), flush=True)


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()


def serve(root):
    class S(socketserver.ThreadingTCPServer):
        daemon_threads = True
        request_queue_size = 64
    s = S(('127.0.0.1', int(os.environ.get('HIS_CLASS_PORT') or 0)), functools.partial(Q, directory=root))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s, 'http://127.0.0.1:%d/' % s.server_address[1]


# 가짜 폰 말소리: 줄을 서서 하나씩 · lag 뒤 시작 · dur 뒤 끝 · heard = 정말 난 소리(빈 말 빼고) · tapAt = 마지막 누름
#  mode: gesture 누름 안 speak 한 번으로 열림(아이폰) · block 아무 일도 안 일어남 · deny not-allowed · swallow 끊은 바로 뒤 speak 를 삼킴 · stuck 줄에 선 채 멎음 · wrong 끊김 소식이 새 말로 감
SAY = r"""(function (o) {
  var S = window.__say = { log: [], heard: [], mode: '', dur: 160, lag: 20, tap: false, tapAt: 0, open: false, cutAt: -1e9, voices: null, late: 0 }, k, cur = null, q = [], last = null, t0 = Date.now(), mc = new MessageChannel();
  for (k in o) S[k] = o[k];
  mc.port1.onmessage = function () { S.tap = false; };
  ['click', 'touchend', 'pointerup'].forEach(function (e) { document.addEventListener(e, function () { S.tap = true; S.tapAt = Date.now(); mc.port2.postMessage(0); }, true); });
  var V = [{ name: 'Samantha', lang: 'en-US', voiceURI: 'com.apple.voice.compact.en-US.Samantha', localService: true, 'default': true }];
  function U(t) { this.text = String(t == null ? '' : t); this.lang = ''; this.rate = 1; this.volume = 1; this.voice = null; }
  function err(u, e) { setTimeout(function () { if (u.onerror) u.onerror({ error: e }); }, 5); }
  function pump() {
    var x;
    if (!cur && q.length) {
      x = cur = q.shift();
      x.tm = setTimeout(function () {
        if (x.dead) return;
        x.on = true; ss.speaking = true; ss.pending = q.length > 0;
        if (x.u.text.trim()) S.heard.push(x.h = { t: x.u.text, at: Date.now(), tap: S.tapAt, rate: x.u.rate, voice: x.u.voice ? x.u.voice.name : '', end: 0, cut: false });
        if (x.u.onstart) x.u.onstart({});
        x.tm = setTimeout(function () {
          if (x.dead) return;
          if (x.h) x.h.end = Date.now();
          cur = null; ss.speaking = false;
          if (x.u.onend) x.u.onend({});
          pump();
        }, x.u.text.trim() ? S.dur : 10);
      }, S.lag);
    }
    ss.pending = q.length > 0 || !!(cur && !cur.on);
  }
  var ss = {
    speaking: false, pending: false, paused: false,
    getVoices: function () { return Date.now() - t0 < S.late ? [] : (S.voices || V); },
    speak: function (u) {
      var l = { t: u.text, at: Date.now(), tap: S.tap, lost: '' }, just = Date.now() - S.cutAt < 40;
      S.log.push(l);
      if (S.tap) S.open = true;
      if (S.mode === 'block' || (S.mode === 'gesture' && !S.open)) { l.lost = 'block'; return; }
      if (S.mode === 'deny') { l.lost = 'deny'; err(u, 'not-allowed'); return; }
      if (just && S.mode === 'swallow') { l.lost = 'swallow'; S.cutAt = -1e9; return; }
      if (just && S.mode === 'stuck') { l.lost = 'stuck'; S.cutAt = -1e9; ss.pending = true; return; }
      last = u; q.push({ u: u }); pump();
    },
    cancel: function () {
      var w = cur, old = q;
      q = []; cur = null; ss.speaking = false; ss.pending = false;
      if (w) { w.dead = true; clearTimeout(w.tm); S.cutAt = Date.now(); if (w.h) { w.h.end = Date.now(); w.h.cut = true; } }
      if (S.mode === 'wrong') { if (w) setTimeout(function () { if (last && last !== w.u && last.onerror) last.onerror({ error: 'canceled' }); }, 8); }
      else { if (w) err(w.u, 'interrupted'); old.forEach(function (x) { err(x.u, 'canceled'); }); }
    },
    pause: function () {}, resume: function () {}, addEventListener: function () {}, removeEventListener: function () {}
  };
  try { Object.defineProperty(window, 'speechSynthesis', { configurable: true, get: function () { return ss; } }); } catch (e) {}
  window.SpeechSynthesisUtterance = U;
})(%s);"""
WRAP = """() => { const M = LecMock, o = M.rpc; window.__calls = []; M.rpc = function (fn, a) { __calls.push({ fn, a: JSON.parse(JSON.stringify(a || {})) }); return o.apply(M, arguments); }; return 1; }"""
NOSR = "try { delete window.SpeechRecognition; delete window.webkitSpeechRecognition; Object.defineProperty(window, 'webkitSpeechRecognition', { configurable: true, get: () => undefined }); Object.defineProperty(window, 'SpeechRecognition', { configurable: true, get: () => undefined }); } catch (e) {}"


def ctx(br, w=390, h=844, dark=False, dsf=1, say=None, pre='', sr=False, files=False):   # files = 낱말 소리 파일(SF1)을 줌 · 아니면 폰 목소리 길만 봄(파일 길 = class_say_e2e)
    mob = w < 700
    c = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=dsf, has_touch=mob, is_mobile=mob, locale='ko-KR', color_scheme='dark' if dark else 'light', service_workers='block')
    if dark: c.add_init_script("try { localStorage.setItem('lec-scheme', '\"dark\"'); } catch (e) {}")   # 어둡게 = 앱에서 고른 폰만(12-30 · 기본은 늘 밝게)

    def rt(r):
        if '/class-say/' in r.request.url and not files:
            r.fulfill(status=404, body='')
        elif r.request.url.startswith(('http://127.0.0.1', 'data:', 'blob:')):
            r.continue_()
        else:
            r.abort()
    c.route('**/*', rt)
    c.add_init_script(SAY % json.dumps(say or {}))
    if not sr:
        c.add_init_script(NOSR)   # 폰 음성 인식 없이(② = «말해 본 뒤 영어 보기» 하나) · 인식 길은 class_set_student_e2e
    if pre:
        c.add_init_script(pre)
    p = c.new_page()
    p.set_default_timeout(30000)
    p._er = []
    p.on('pageerror', lambda e: p._er.append(str(e)[:300]))
    return c, p


def login(p, url, name='정단비', pin='5678'):
    p.goto(url + 'class.html?demo=1&fake=1&t=1&rx=0')   # 말하기 무대(RX1)가 없는 세트의 화면
    p.wait_for_function("() => window.LecMock && window.Lec && (document.querySelector('#lgName') || document.querySelector('#setGrp .s1t'))")
    if p.locator('#lgName').count():
        p.fill('#lgName', name)
        p.fill('#lgPin', pin)
        p.click('#lgBtn')
        p.wait_for_selector('.cons [data-act=agree], #setGrp .s1t')
        if p.locator('.cons [data-act=agree]').count():
            p.click('.cons [data-act=agree]')
    p.wait_for_selector('#setGrp .s1t')
    p.evaluate(WRAP)
    p.wait_for_timeout(250)


def opn(p, tile):
    i = p.evaluate("t => [...document.querySelectorAll('#setGrp .srow')].findIndex(r => { const x = r.querySelector('.tile b').textContent; return x === t || t === '어휘' && x === '단어'; })", tile)   # «단어» = 이름을 바꾸기 전 판
    if i < 0:
        raise AssertionError('줄 없음 ' + tile + ' ' + str(p.evaluate("() => [...document.querySelectorAll('#setGrp .srow .tile b')].map(e => e.textContent)")))
    p.locator('#setGrp .srow').nth(i).click()
    if tile == '어휘':
        p.wait_for_selector('#vCard, .sw [data-act=s1mem], .sw > .btn-fill')
        if not p.locator('#vCard').count():
            p.click('.sw [data-act=s1mem]' if p.locator('.sw [data-act=s1mem]').count() else '.sw > .btn-fill')
        p.wait_for_selector('#vCard')
    elif tile == '구문':   # SP1(12-29): 세트 첫 화면 → «따라 말하기»
        p.wait_for_selector('.zst')
        p.click('.zst button:first-child')


def go(br, url, tile, name='정단비', pin='5678', before=None, **kw):
    c, p = ctx(br, **kw)
    login(p, url, name, pin)
    if before:
        p.evaluate(before)
    p.evaluate("() => { __say.log = []; __say.heard = []; }")
    opn(p, tile)
    return c, p


H = lambda p: p.evaluate("() => __say.heard")
HT = lambda p: [x['t'] for x in H(p)]
word = lambda p: p.evaluate("() => document.querySelector('#vCard .vw').textContent.trim()")
flip = lambda p: p.evaluate("() => document.querySelector('#vCard').classList.contains('on')")
G = lambda p: p.evaluate("() => { const w = __lecDbg().W; return w && w.g; }")
cards = lambda p: p.evaluate("() => __calls.filter(c => c.fn === 'lec_set_card').map(c => c.a.p_marks)")
BT = lambda p: p.evaluate("() => [...document.querySelectorAll('.sw .btn-fill,.sw .btn-line')].map(b => b.textContent + (b.getAttribute('aria-disabled') === 'true' ? '(눌린 꼴)' : ''))")
LIT = lambda p: p.evaluate("() => [...document.querySelectorAll('.gq .gc')].map(e => e.classList.contains('on') ? 1 : 0)")


def heard(p, n, ms=6000):
    try:
        p.wait_for_function("n => __say.heard.length >= n", arg=n, timeout=ms)
    except Exception:
        return False
    return True


def quiet(p, ms=9000):
    p.wait_for_function("() => { const h = __say.heard; return !speechSynthesis.speaking && !speechSynthesis.pending && (!h.length || h[h.length - 1].end); }", timeout=ms)


def tapcard(p, sel):
    """단추가 아닌 카드 바탕을 누름(아래쪽 가운데)"""
    b = None
    for _ in range(20):   # 카드를 막 다시 그리는 중이면 자리가 없음
        b = p.locator(sel).first.bounding_box()
        if b:
            break
        p.wait_for_timeout(50)
    x, y = b['x'] + b['width'] / 2, b['y'] + b['height'] - 26
    if p.evaluate("() => 'ontouchstart' in window && navigator.maxTouchPoints > 0"):
        p.touchscreen.tap(x, y)
    else:
        p.mouse.click(x, y)


def soon(p, i=-1, ms=300):
    """누른 때부터 소리가 날 때까지(가짜 폰은 20ms 에 시작 · 혼자 돌리면 40ms 안팎 · PC 가 바쁘면 늘어남)"""
    h = H(p)[i]
    return h['at'] - h['tap'] <= ms


def done(p, ms=20000):
    p.wait_for_function("() => { const w = __lecDbg().W; return w && w.g && w.g.done; }", timeout=ms)


def pick(p, act):
    """단추가 바뀐 바로 뒤의 누름은 앱이 버림(두 번 누름 막기) → 사람 빠르기로"""
    p.wait_for_selector('[data-act=%s]' % act)
    p.wait_for_timeout(450)
    p.click('[data-act=%s]' % act)


def clean(p, tag):
    ok(tag + ' 페이지 오류 0', not p._er, p._er[:2])


# ---------------------------------------------------------------- a 어휘
def part_a(br, url, o):
    c, p = go(br, url, '어휘')
    w0 = word(p)
    heard(p, 1)
    ok('어휘 열자마자 첫 낱말이 저절로', HT(p) == [w0], HT(p))
    quiet(p)
    tapcard(p, '#vCard')
    heard(p, 2)
    ok('카드를 누름 = 뒤집히고 바로 발음', HT(p) == [w0, w0] and flip(p) and soon(p), [HT(p), flip(p)])
    quiet(p)
    p.wait_for_timeout(150)
    tapcard(p, '#vCard')
    heard(p, 3)
    ok('다시 누름 = 앞면으로 · 또 바로 발음', HT(p) == [w0] * 3 and not flip(p) and soon(p), [HT(p), flip(p)])
    quiet(p)
    # 나오는 중에 누름 = 안 끊음 · 두 번 안 말함
    p.evaluate("() => { __say.dur = 1200; }")
    tapcard(p, '#vCard')
    heard(p, 4)
    p.wait_for_timeout(300)
    tapcard(p, '#vCard')
    p.wait_for_timeout(250)
    ok('그 낱말이 나오는 중에 누름 = 뒤집히기만(안 끊고 두 번 안 말함)', len(H(p)) == 4 and not H(p)[3]['cut'] and not flip(p), [len(H(p)), H(p)[3]['cut'], flip(p)])
    # 나오는 중에 다음 카드 = 바로 다음 낱말
    p.wait_for_timeout(360); p.click('[data-act=s1yes]')
    heard(p, 5)
    w1 = word(p)
    ok('나오는 중에 «알아요» = 앞말을 끊고 다음 낱말을 바로 한 번', H(p)[3]['cut'] and HT(p)[4:] == [w1] and w1 != w0 and soon(p), [HT(p), w1, H(p)[3]['cut'], H(p)[-1]['at'] - H(p)[-1]['tap']])
    p.evaluate("() => { __say.dur = 160; }")
    quiet(p)
    p.wait_for_timeout(500)
    ok('저절로 한 번만', len(H(p)) == 5, HT(p))
    p.wait_for_timeout(360); p.click('[data-act=s1no]')
    heard(p, 6)
    w2 = word(p)
    ok('«다시» = 다음 낱말을 바로', HT(p)[5:] == [w2] and w2 != w1 and soon(p), [HT(p)[5:], w2, H(p)[-1]['at'] - H(p)[-1]['tap']])
    quiet(p)
    if o.engine == 'chromium':
        d = c.new_cdp_session(p)
        b = p.locator('#vCard').bounding_box()
        x, y, at = b['x'] + b['width'] / 2, b['y'] + b['height'] * .6, time.time()
        T = lambda k, dx=0, s=0: d.send('Input.dispatchTouchEvent', {'type': k, 'touchPoints': [] if k == 'touchEnd' else [{'x': x + dx, 'y': y}], 'timestamp': at + s})
        T('touchStart')
        for i, v in enumerate((14, 34, 58, 80)):
            T('touchMove', v, .09 * (i + 1) / 4)
        T('touchEnd', 0, .094)
        heard(p, 7)
        w3 = word(p)
        ok('손가락으로 넘김 = 다음 낱말을 바로', HT(p)[6:] == [w3] and w3 != w2, [HT(p)[6:], w3, w2])
        quiet(p)
        p.wait_for_timeout(500)
    # 자동 발음 끔
    n = len(H(p))
    p.click('#vAuto')
    p.wait_for_timeout(150)
    tapcard(p, '#vCard')
    p.wait_for_timeout(400)
    ok('자동 발음 끔 = 눌러도 조용(뒤집히기만)', len(H(p)) == n and flip(p), [len(H(p)) - n, flip(p)])
    p.wait_for_timeout(360); p.click('[data-act=s1yes]')
    p.wait_for_timeout(400)
    ok('자동 발음 끔 = 넘겨도 조용', len(H(p)) == n, HT(p)[n:])
    p.click('#vSay')
    heard(p, n + 1)
    ok('🔊 는 언제나 들림 · 안 뒤집힘', HT(p)[n:] == [word(p)] and not flip(p), HT(p)[n:])
    quiet(p)
    p.reload()
    login(p, url)
    p.evaluate("() => { __say.heard = []; }")
    opn(p, '어휘')
    p.wait_for_timeout(500)
    ok('다시 열어도 꺼진 채(이 폰에 기억)', not H(p) and p.locator('#vAuto').get_attribute('aria-pressed') == 'false', HT(p))
    p.click('#vAuto')
    heard(p, 1)
    ok('다시 켬 = 지금 낱말을 바로', HT(p) == [word(p)] and soon(p), HT(p))
    clean(p, '어휘')
    c.close()


# ---------------------------------------------------------------- b 구문
def part_b(br, url, o):
    c, p = go(br, url, '구문')
    heard(p, 1)
    ok('구문 = 열자마자 첫 덩어리가 저절로 · 단추는 «듣는 중»', BT(p) == ['듣는 중(눌린 꼴)'] and LIT(p)[0] == 1 and sum(LIT(p)) == 1, [BT(p), LIT(p)])
    ck = p.evaluate("() => [...document.querySelectorAll('.gq .gc')].map(e => e.textContent)")
    done(p)
    wh = HT(p)[-1]
    ok('덩어리마다 → 문장 통째로 · 그 뒤 «한 번 더» · «다음 단계»', HT(p) == ck + [' '.join(ck)] and BT(p) == ['한 번 더', '다음 단계'], [HT(p), BT(p)])
    ok('여기까지 서버에 적은 것 없음(문장이 끝난 뒤에만 «들어 봄»)', not cards(p) and G(p)['marks'] and list(G(p)['marks'].values()) == [0], [cards(p), G(p)['marks']])
    # 다 들은 뒤 카드를 누름
    n = len(H(p))
    p.evaluate("() => { __say.dur = 400; }")
    tapcard(p, '.gq')
    heard(p, n + 1)
    ok('다 들은 뒤 카드를 누름 = 문장 통째로 바로 · 칠해짐 · 단추 그대로', HT(p)[n:] == [wh] and soon(p) and all(LIT(p)) and BT(p) == ['한 번 더', '다음 단계'], [HT(p)[n:], LIT(p), BT(p)])
    quiet(p)
    p.wait_for_timeout(120)
    ok('읽고 나면 칠을 거둠', not any(LIT(p)), LIT(p))
    p.click('.gq .vsay')
    heard(p, n + 2)
    p.wait_for_timeout(60)
    ok('🔊 = 한 번만(카드 누름과 겹쳐 두 번 안 말함)', HT(p)[n + 1:] == [wh], HT(p)[n + 1:])
    quiet(p)
    # ② 가려져 있을 때
    p.evaluate("() => { __say.dur = 160; }")
    pick(p, 's1toB')
    n = len(H(p))
    p.wait_for_timeout(200)
    tapcard(p, '.gq')
    p.wait_for_timeout(350)
    ok('② 영어가 가려져 있음 = 저절로도 눌러도 조용 · 🔊 없음', len(H(p)) == n and not p.locator('.gq .vsay').count() and not p.locator('.gq[data-act]').count(), HT(p)[n:])
    pick(p, 's1reveal')
    heard(p, n + 1)
    ok('«말해 본 뒤 영어 보기» = 영어가 나오자마자 문장 발음 · 🔊 나옴', HT(p)[n:] == [wh] and soon(p) and p.locator('.gq .vsay').count() == 1, HT(p)[n:])
    quiet(p)
    tapcard(p, '.gq')
    heard(p, n + 2)
    ok('영어가 보일 때 카드를 누름 = 또 바로', HT(p)[n + 1:] == [wh] and soon(p), HT(p)[n + 1:])
    quiet(p)
    # 다음 문장
    n = len(H(p))
    p.evaluate("() => { __say.dur = 700; }")
    pick(p, 's1know')
    heard(p, n + 1)
    ck2 = p.evaluate("() => [...document.querySelectorAll('.gq .gc')].map(e => e.textContent)")
    ok('«알아요» = 다음 문장의 첫 덩어리를 바로', HT(p)[n:] == [ck2[0]] and ck2 != ck and soon(p) and G(p)['i'] == 1, [HT(p)[n:], ck2])
    # 읽는 중에 카드 · 빠르기
    p.wait_for_timeout(200)
    tapcard(p, '.gq')
    heard(p, n + 2)
    ok('읽는 중에 카드를 누름 = 그 덩어리를 처음부터', HT(p)[n:] == [ck2[0]] * 2 and H(p)[n]['cut'] and soon(p), HT(p)[n:])
    p.wait_for_timeout(200)
    p.click('.srate [data-r="0.7"]')
    heard(p, n + 3)
    h = H(p)
    ok('읽는 중에 «느리게» = 그 덩어리를 느리게 바로 다시', HT(p)[n:] == [ck2[0]] * 3 and h[-1]['rate'] < h[-2]['rate'], [HT(p)[n:], h[-1]['rate'], h[-2]['rate']])
    p.evaluate("() => { __say.dur = 160; }")
    p.wait_for_function("() => document.querySelector('#gCue').textContent.indexOf('따라') >= 0")
    n = len(H(p))
    tapcard(p, '.gq')
    heard(p, n + 1)
    ok('따라 말하는 틈에 카드를 누름 = 방금 덩어리를 다시', HT(p)[n:] == [ck2[0]] and soon(p), HT(p)[n:])
    done(p)
    ok('그다음은 이어서 끝까지 한 번씩', HT(p)[n:] == ck2 + [' '.join(ck2)], HT(p)[n:])
    p.click('.srate [data-r="0.9"]')
    p.wait_for_timeout(200)
    ok('다 들은 뒤의 빠르기 = 고르기만(소리 없음)', len(H(p)) == n + len(ck2) + 1, HT(p)[n:])
    # 다시
    pick(p, 's1toB')
    pick(p, 's1reveal')
    heard(p, n + len(ck2) + 2)
    quiet(p)
    n = len(H(p))
    pick(p, 's1redo')
    heard(p, n + 1)
    ok('«다시» = ①로 돌아가 바로 들려줌', HT(p)[n:] == [ck2[0]] and G(p)['ph'] == 'a', HT(p)[n:])
    # 스위치
    p.click('#vAuto')
    p.wait_for_timeout(500)
    ok('듣는 중에 자동 발음 끔 = 멈추고 «듣기» 앞으로', BT(p) == ['듣기'] and H(p)[-1]['end'] and len(H(p)) == n + 1 and not any(LIT(p)), [BT(p), HT(p)[n:]])
    tapcard(p, '.gq')
    heard(p, n + 2)
    ok('꺼져 있어도 카드를 누르면 들려줌', HT(p)[n + 1:] == [ck2[0]] and soon(p), HT(p)[n + 1:])
    done(p)
    pick(p, 's1toB')
    n = len(H(p))
    pick(p, 's1reveal')
    p.wait_for_timeout(350)
    ok('꺼짐 = 영어가 나와도 조용', len(H(p)) == n, HT(p)[n:])
    pick(p, 's1know')
    p.wait_for_timeout(400)
    ok('꺼짐 = 다음 문장도 조용 · «듣기»를 기다림', len(H(p)) == n and BT(p) == ['듣기'], [HT(p)[n:], BT(p)])
    p.click('#vAuto')
    heard(p, n + 1)
    ok('다시 켬 = 지금 문장을 바로', len(H(p)) == n + 1 and soon(p) and BT(p) == ['듣는 중(눌린 꼴)'], [HT(p)[n:], BT(p)])
    clean(p, '구문')
    c.close()
    # 열어만 보고 나감
    c, p = go(br, url, '구문', say={'dur': 900})
    heard(p, 1)
    p.click('.shd [data-act=s1back]')
    p.wait_for_selector('.zst'); p.wait_for_timeout(300); p.click('.shd [data-act=s1back]')   # SP1: 세트 첫 화면 → 목록
    p.wait_for_selector('#setGrp .s1t')
    p.wait_for_timeout(500)
    ok('열어만 보고 나감 = 소리 멎음 · 서버에 아무것도 안 보냄', H(p)[-1]['cut'] and len(H(p)) == 1 and not cards(p), [cards(p), HT(p)])
    opn(p, '구문')
    heard(p, 2)
    p.wait_for_timeout(150)
    tapcard(p, '.gq')
    p.evaluate("() => { __say.dur = 120; }")
    done(p)
    p.click('.shd [data-act=s1back]')
    p.wait_for_selector('.zst'); p.wait_for_timeout(300); p.click('.shd [data-act=s1back]')   # SP1: 세트 첫 화면 → 목록
    p.wait_for_selector('#setGrp .s1t')
    p.wait_for_timeout(400)
    ok('끝까지 듣고 나감 = 그 문장만 «들어 봄»(0)', [list(x.values()) for x in cards(p)] == [[0]], cards(p))
    clean(p, '열고 나감')
    c.close()


# ---------------------------------------------------------------- c 폰마다 다른 것
SLOW = "() => { const o = Lec.setItems; Lec.setItems = function () { const a = arguments; return new Promise(r => setTimeout(r, %d)).then(() => o.apply(Lec, a)); }; }"


def part_c(br, url, o):
    # 아이폰: 누름 안에서 말해야 열림 · 서버가 늦어도 첫 소리가 남
    for tile, ms in (('구문', 300), ('구문', 1900), ('어휘', 1900)):
        c, p = go(br, url, tile, say={'mode': 'gesture'}, before=SLOW % ms)
        g = heard(p, 1, 5000)
        ok('누름 안에서만 열리는 폰 · 서버 %.1f초 · %s = 첫 소리가 저절로 남' % (ms / 1000.0, tile), g, p.evaluate("() => __say.log"))
        clean(p, '아이폰 꼴 ' + tile)
        c.close()
    # 아예 막힘
    for md in ('block', 'deny'):
        c, p = go(br, url, '구문', say={'mode': md})
        p.wait_for_function("() => { const w = __lecDbg().W; return w && w.g && !w.g.busy; }", timeout=6000)
        ok('말소리가 막힌 폰(%s) = 조용히 «듣기» 앞으로 · 적은 것 없음' % md, BT(p) == ['듣기'] and not any(LIT(p)) and not G(p)['marks'] and not G(p)['man'], [BT(p), G(p)])
        p.evaluate("() => { __say.mode = ''; }")
        p.click('[data-act=s1play]')
        ok('그 뒤 «듣기»를 누름 = 들림(%s)' % md, heard(p, 1) and soon(p), HT(p))
        clean(p, md)
        c.close()
    # 끊은 바로 뒤
    for md, lim in (('swallow', 700), ('stuck', 1500), ('wrong', 200)):
        c, p = go(br, url, '어휘', say={'mode': md, 'dur': 900})
        heard(p, 1)
        p.wait_for_timeout(150)
        n = len(H(p))
        p.wait_for_timeout(360); p.click('[data-act=s1yes]')
        w = word(p)
        g = heard(p, n + 1, 4000)
        h = H(p)
        ok('%s: 나오는 중에 넘김 = 다음 낱말이 %.1f초 안에 들림' % (md, lim / 1000.0), g and HT(p)[n:] == [w] and h[-1]['at'] - h[-1]['tap'] <= lim, [HT(p), h[-1]['at'] - h[-1]['tap']])
        p.wait_for_timeout(1500)
        ok('%s: 한 번만 · 안 끊김' % md, len(H(p)) == n + 1 and not H(p)[-1]['cut'], [(x['t'], x['cut']) for x in H(p)])
        clean(p, md)
        c.close()
    for md in ('swallow', 'wrong'):
        c, p = go(br, url, '구문', say={'mode': md, 'dur': 700})
        heard(p, 1)
        p.wait_for_timeout(200)
        tapcard(p, '.gq')
        heard(p, 2, 4000)
        a = HT(p)
        p.evaluate("() => { __say.dur = 120; }")
        done(p)
        ck = p.evaluate("() => [...document.querySelectorAll('.gq .gc')].map(e => e.textContent)")
        ok('%s: 구문 읽는 중에 누름 = 다시 들리고 끝까지 이어짐' % md, a == [ck[0]] * 2 and HT(p) == [ck[0]] + ck + [' '.join(ck)], HT(p))
        clean(p, '구문 ' + md)
        c.close()
    # 빠르게 넘김
    c, p = go(br, url, '어휘', say={'dur': 500})
    heard(p, 1)
    for _ in range(4):
        p.wait_for_timeout(360); p.click('[data-act=s1yes]')
        p.wait_for_timeout(90)
    p.wait_for_timeout(1300)
    ok('빠르게 네 장 넘김 = 마지막 낱말이 온전히 한 번', HT(p)[-1] == word(p) and not H(p)[-1]['cut'] and HT(p).count(word(p)) == 1 and not p.evaluate("() => speechSynthesis.speaking"), HT(p))
    clean(p, '빠르게')
    c.close()
    # 목소리 없음 · 늦게 옴 · 좋은 목소리
    c, p = go(br, url, '구문', say={'voices': [{'name': 'Yuna', 'lang': 'ko-KR', 'voiceURI': 'y', 'localService': True, 'default': True}]})
    p.wait_for_timeout(2200)
    ok('영어 목소리가 없는 폰 = 전처럼 글로 읽기(소리 · 🔊 · 스위치 없음)', not H(p) and not p.locator('.gq .vsay').count() and not p.locator('#vAuto').count() and BT(p) == ['시작'] and not G(p)['marks'], [HT(p), BT(p), G(p)])
    clean(p, '목소리 없음')
    c.close()
    c, p = ctx(br, say={'late': 1e9})
    login(p, url)
    p.evaluate("() => { setTimeout(() => { __say.late = 0; }, 700); }")
    opn(p, '구문')
    ok('목소리 목록이 늦게 옴 = 오자마자 저절로', heard(p, 1, 4000), HT(p))
    clean(p, '늦은 목소리')
    c.close()
    VO = [{'name': 'Samantha', 'lang': 'en-US', 'voiceURI': 'com.apple.voice.compact.en-US.Samantha', 'localService': True, 'default': True},
          {'name': 'Ava (Premium)', 'lang': 'en-US', 'voiceURI': 'com.apple.voice.premium.en-US.Ava', 'localService': True, 'default': False},
          {'name': 'Daniel', 'lang': 'en-GB', 'voiceURI': 'd', 'localService': True, 'default': False}, {'name': 'Yuna', 'lang': 'ko-KR', 'voiceURI': 'y', 'localService': True, 'default': False}]
    c, p = go(br, url, '어휘', say={'voices': VO})
    heard(p, 1)
    ok('더 사람 같은 미국 영어 목소리가 폰에 있으면 그것으로', H(p)[0]['voice'] == 'Ava (Premium)', H(p)[0])
    c.close()
    # 화면을 숨김
    c, p = go(br, url, '구문', say={'dur': 1500})
    heard(p, 1)
    p.evaluate("() => { Object.defineProperty(document, 'hidden', { configurable: true, get: () => true }); Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => 'hidden' }); document.dispatchEvent(new Event('visibilitychange')); }")
    p.wait_for_timeout(300)
    ok('다른 앱으로 감 = 바로 조용 · «듣기» 앞으로', H(p)[-1]['cut'] and BT(p) == ['듣기'] and not cards(p), [BT(p), cards(p)])
    clean(p, '숨김')
    c.close()


# ---------------------------------------------------------------- d 자리
BOX = r"""() => { const r = e => { const b = e.getBoundingClientRect(); return { l: b.left, t: b.top, r: b.right, b: b.bottom, w: b.width, h: b.height }; }, hit = (a, b) => a.l < b.r - .5 && b.l < a.r - .5 && a.t < b.b - .5 && b.t < a.b - .5;
  const q = document.querySelector('.gq'), v = q.querySelector('.vsay'), tg = [...q.querySelectorAll('.tag')].map(r), ge = r(q.querySelector('.ge')), au = document.querySelector('.srate .vauto'), ch = [...document.querySelectorAll('.srate .schip')].map(r), c = r(q);
  return { v: v ? r(v) : null, inn: v ? r(v).r <= c.r + .5 && r(v).t >= c.t - .5 : null, tag: v ? tg.some(t => hit(t, r(v))) : false, txt: v ? hit(ge, r(v.querySelector('svg'))) : false, tt: tg.some(t => hit(t, ge)), line: au ? Math.abs((r(au).t + r(au).b) / 2 - (ch[0].t + ch[0].b) / 2) < 2 : null,
    lap: au ? ch.some(x => hit(x, r(au))) : null, ch: ch.map(x => Math.round(x.h)), au: au ? Math.round(r(au).h) : 0, wide: document.documentElement.scrollWidth - innerWidth, tagr: Math.max(...tg.map(t => t.r)) <= c.r }; }"""
TGT = "() => [...document.querySelectorAll('.gq .tag')].map(e => { const b = e.getBoundingClientRect(); return [Math.round(b.left), Math.round(b.top), Math.round(b.width), Math.round(b.height)]; })"
TAGS = "() => { const o = Lec.setItems; Lec.setItems = function () { return o.apply(Lec, arguments).then(r => { if (r && r.items) r.items.forEach((x, i) => { x.p = ['관계대명사 계속적 용법', '관계대명사 what · 5형식 · 분사구문 · 가정법 과거완료'][i % 2]; }); return r; }); }; }"
NOHV = "(() => { const C = DOMTokenList.prototype, a = C.add; C.add = function () { const v = [...arguments].filter(x => x !== 'hv'); return a.apply(this, v); }; new MutationObserver(() => { const e = document.documentElement; if (e && / hv /.test(' ' + e.className + ' ')) e.classList.remove('hv'); }).observe(document, { subtree: true, attributes: true, childList: false, attributeFilter: ['class'] }); })();"


def part_d(br, url, o):
    for w, h, dark, hv in ((320, 568, False, True), (340, 640, True, True), (360, 740, False, True), (375, 667, True, True), (390, 844, False, False), (430, 932, True, True), (768, 1024, False, True), (1280, 800, True, True), (320, 568, True, False)):
        c, p = go(br, url, '구문', before=TAGS, w=w, h=h, dark=dark, pre='' if hv else NOHV)
        tag = '%d%s%s' % (w, ' 먹빛' if dark else '', '' if hv else ' 영상 없는 반')
        done(p)
        ok(tag + (' 큰 화면 꼴' if hv else ' 예전 꼴'), p.evaluate("() => document.documentElement.classList.contains('hv')") == hv)
        for i in (0, 1):
            b = p.evaluate(BOX)
            ok('%s ① %d번: 🔊 44칸 · 카드 안 · 꼬리표와 글에 안 겹침' % (tag, i + 1), b['v'] and b['v']['w'] >= 44 and b['v']['h'] >= 44 and b['inn'] and not b['tag'] and not b['txt'] and not b['tt'] and b['tagr'], b)
            ok('%s ① %d번: 꼬리표 높이 22(한 줄)' % (tag, i + 1), p.evaluate(TGT)[0][3] == 22 and (i or p.evaluate(TGT)[1][3] == 22), p.evaluate(TGT))
            ok('%s ① %d번: 스위치와 빠르기가 한 줄 · 44칸 · 가로로 안 넘침' % (tag, i + 1), b['line'] and not b['lap'] and min(b['ch']) >= 44 and b['au'] >= 44 and b['wide'] <= 0, b)
            if o.shots:
                p.screenshot(path=os.path.join(o.shots, 'sn_d_%s_%d%s%s_%d.png' % (o.engine, w, 'd' if dark else '', '' if hv else 'n', i + 1)))
            if not i:
                pick(p, 's1toB')
                g0 = p.evaluate(TGT)
                pick(p, 's1reveal')
                p.wait_for_timeout(120)
                e = p.evaluate(BOX)
                ok('%s ② 영어가 나와도 꼬리표가 안 움직임' % tag, p.evaluate(TGT) == g0, [g0, p.evaluate(TGT)])
                ok('%s ② 영어가 보임: 🔊 자리' % tag, e['v'] and e['inn'] and not e['tag'] and not e['txt'] and not e['tt'] and e['wide'] <= 0, e)
                pick(p, 's1know')
                done(p)
        clean(p, tag)
        c.close()


# ---------------------------------------------------------------- e 이름
KEEP = (r"'포인트 핵심 point points 단어 어휘", r"n: '번호 순번 번 no num number #', w: '단어 어휘")   # 붙여 넣은 표의 칸 이름 알아보기(둘 다 받음)


def visible(f):
    """주석을 뺀 줄에 남은 «단어»"""
    s = io.open(os.path.join(REPO, f), encoding='utf-8').read()
    s = re.sub(r'<!--.*?-->', lambda m: re.sub(r'[^\n]', ' ', m.group(0)), s, flags=re.S)
    s = re.sub(r'(?<![:\w"\'*])/\*.*?\*/', lambda m: re.sub(r'[^\n]', ' ', m.group(0)), s, flags=re.S)
    out = []
    for i, l in enumerate(s.split('\n'), 1):
        t = re.sub(r'(^|\s)//(?!["\']).*$', '', l)
        if '단어' in t and not any(k in t for k in KEEP):
            out.append((i, t.strip()[:120]))
    return out


def part_e(br, url, o):
    for f in ('class.html', 'class-learn.js', 'class-put.js', 'class-admin.html'):
        a = visible(f)
        ok(f + ' 화면 글에 «단어» 0', not a, a[:6])
    c, p = ctx(br)
    login(p, url)
    SEE = "() => document.querySelector('#app').innerText + ' ' + [...document.querySelectorAll('#app [aria-label]')].map(e => e.getAttribute('aria-label')).join(' ')"
    t = p.evaluate(SEE)
    ok('첫 화면: «학습 세트» · 칸 이름 «어휘»', '학습 세트' in t and p.evaluate("() => [...document.querySelectorAll('#setGrp .srow .tile b')].map(e => e.textContent)").count('어휘') >= 1, t[:80])
    opn(p, '어휘')
    t2 = p.evaluate(SEE)
    ok('어휘 화면에 «단어» 0', '단어' not in t2, [x for x in t2.split('\n') if '단어' in x][:4])
    clean(p, '이름')
    c.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--engine', default='chromium')
    ap.add_argument('--part', default='a,b,c,d,e')
    ap.add_argument('--shots', default='')
    o = ap.parse_args()
    if o.shots:
        os.makedirs(o.shots, exist_ok=True)
    s, url = serve(REPO)
    with sync_playwright() as pw:
        br = getattr(pw, o.engine).launch()
        for k in o.part.split(','):
            try:
                globals()['part_' + k](br, url, o)
            except Exception:
                traceback.print_exc()
                ok('%s 끝까지 돎' % k, False, traceback.format_exc()[-300:])
        br.close()
    s.shutdown()
    bad = [n for g, n in R if not g]
    print('\n합계 %d · 실패 %d' % (len(R), len(bad)) + (' · ' + ' / '.join(bad[:8]) if bad else ''))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
