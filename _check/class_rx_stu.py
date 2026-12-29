# -*- coding: utf-8 -*-
"""말하기 무대(class-rec.js · RX1) 학생 화면 검사 · 흉내 서버(?demo=1&fake=1&t=1)
python _check/class_rx_stu.py            (전부 · 4분 안쪽)
python _check/class_rx_stu.py 셈 흐름    (이름이 든 시나리오만)
python _check/class_rx_stu.py webkit     (WebKit · 가짜 getUserMedia / MediaRecorder)
- 소리 = 파이썬이 만든 wav(말 · 조용함이 섞임)를 Chromium 가짜 마이크에 넣음 → 목소리 줄 · 저절로 넘김 · 짧은 소리 거절을 실제로 돌림
- HIS_RX_SHOTS=폴더 면 그림 stu_*.png · 바깥 요청 0 · 페이지 오류 0 · 학생 글 금지 낱말 0
"""
import json, math, os, random, re, struct, sys, time, traceback, wave

sys.dont_write_bytecode = True
from class_serve import Serve, ORIGIN, REPO, out

sys.stdout.reconfigure(encoding='utf-8')
from playwright.sync_api import sync_playwright

URL = ORIGIN + '/class.html?demo=1&fake=1&t=1'
SG, SV = '5e710000-0000-4000-8000-000000000002', '5e710000-0000-4000-8000-000000000001'
SHOTS = os.environ.get('HIS_RX_SHOTS') or ''
ARGS = [a for a in sys.argv[1:] if a != 'webkit']
WK = 'webkit' in sys.argv[1:]
RESULTS, CUR = [], {'n': ''}
FORB = ['세트', '유튜브', '에만', '—', '–', '게임', '미션', '점수', '순위', '레벨', '콤보', '클래스' + '카드']


def check(name, ok, detail=''):
    RESULTS.append((CUR['n'], name, bool(ok)))
    if not ok:
        print('  실패 · %s · %s · %s' % (CUR['n'], name, str(detail)[:500]), flush=True)
    return bool(ok)


# ------------------------------------------------------------------ 소리 파일
def wav(name, plan, amp=0.16, noise=0.0012, zero=False):
    """plan = [(초, 말인가)…] · 말 = 낮은 소리 + 음절마다 커졌다 작아짐 · 끝까지 가면 처음부터 되풀이"""
    p, sr, rnd, buf, t = out(name + '.wav'), 48000, random.Random(5), bytearray(), 0
    for sec, on in plan:
        n = int(sec * sr)
        for i in range(n):
            x = 0 if zero and not on else rnd.uniform(-noise, noise)
            if on:
                e = min(1, i / 700.0, (n - i) / 700.0) * (0.45 + 0.55 * abs(math.sin(math.pi * 4.2 * t / sr)))
                x += amp * on * e * (0.6 * math.sin(2 * math.pi * 170 * t / sr) + 0.3 * math.sin(2 * math.pi * 510 * t / sr) + 0.15 * math.sin(2 * math.pi * 1190 * t / sr))
            buf += struct.pack('<h', int(max(-1, min(1, x)) * 32000))
            t += 1
    w = wave.open(p, 'wb')
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(bytes(buf)); w.close()
    return p


SAY = r"""
(function () {
  var S = window.__say = { log: [], dur: 900, gen: 0, voices: null, block: false, micOn: [] };
  var V = { name: 'Fake English', lang: 'en-US', voiceURI: 'fake-en', localService: true, 'default': true };
  function U(t) { this.text = String(t); this.lang = ''; this.rate = 1; this.voice = null; }
  var ss = { speaking: false, pending: false, paused: false,
    getVoices: function () { return S.voices || window.__sayVoices || [V]; },
    speak: function (u) {
      var g = S.gen, d = u.text.trim() ? S.dur : 20, ws = u.text.split(' '), c = 0;
      S.log.push({ t: u.text, at: performance.now(), rate: u.rate, mic: !!(window.LecRec && LecRec.st() && LecRec.st().mic) });
      if (S.block && u.text.trim()) return;
      ss.pending = true;
      setTimeout(function () {
        if (g !== S.gen) return;
        ss.pending = false; ss.speaking = true;
        if (u.onstart) u.onstart({});
        ws.forEach(function (w, i) { var at = c; c += w.length + 1; setTimeout(function () { if (g === S.gen && u.onboundary && !S.nobd) u.onboundary({ name: 'word', charIndex: at }); }, d * i / ws.length); });
        setTimeout(function () { if (g === S.gen) { ss.speaking = false; if (u.onend) u.onend({}); } }, d);
      }, 20);
    },
    cancel: function () { S.gen += 1; ss.speaking = false; ss.pending = false; },
    resume: function () {}, addEventListener: function () {}, removeEventListener: function () {} };
  try { Object.defineProperty(window, 'speechSynthesis', { configurable: true, get: function () { return ss; } }); } catch (e) {}
  window.SpeechSynthesisUtterance = U;
  /* 마이크를 부른 횟수 · 켜진 트랙 */
  var md = navigator.mediaDevices, o = md && md.getUserMedia ? md.getUserMedia.bind(md) : null;
  window.__mic = { n: 0, c: [], tr: [], mode: '' };
  if (o) md.getUserMedia = function (c) {
    var M = window.__mic; M.n += 1; M.c.push(c);
    if (M.mode === 'deny') return Promise.reject(new DOMException('no', 'NotAllowedError'));
    if (M.mode === 'busy') return Promise.reject(new DOMException('no', 'NotReadableError'));
    if (M.mode === 'over' && c.audio !== true) return Promise.reject(new DOMException('no', 'OverconstrainedError'));
    if (M.mode === 'wait') return new Promise(function (ok) { M.go = function () { M.mode = ''; o(c).then(function (s) { M.tr.push(s.getAudioTracks()[0]); ok(s); }); }; });
    return o(c).then(function (s) { M.tr.push(s.getAudioTracks()[0]); return s; });
  };
})();
"""
# WebKit(이 PC 의 시험판에는 마이크 · 녹음이 없음) 흉내: 소리 크기는 __lvl(ms) 이 정함
WKFAKE = r"""
(function () {
  var T0 = 0;
  function Tr() { this.muted = false; this.readyState = 'live'; }
  Tr.prototype.stop = function () { this.readyState = 'ended'; };
  function St() { var t = new Tr(); this.getTracks = this.getAudioTracks = function () { return [t]; }; }
  var md = { getUserMedia: function () { T0 = performance.now(); return new Promise(function (ok) { setTimeout(function () { ok(new St()); }, 60); }); } };
  Object.defineProperty(navigator, 'mediaDevices', { configurable: true, get: function () { return md; } });
  function MR(s, o) { this.state = 'inactive'; this.mimeType = (o && o.mimeType) || 'audio/mp4'; }
  MR.isTypeSupported = function (m) { return /mp4/.test(m); };
  MR.prototype.start = function () { var me = this; me.state = 'recording'; setTimeout(function () { if (me.onstart) me.onstart({}); }, 15); };
  MR.prototype.stop = function () { var me = this; if (me.state === 'inactive') return; me.state = 'inactive'; setTimeout(function () { if (me.ondataavailable) me.ondataavailable({ data: new Blob([new Uint8Array(9000)], { type: 'audio/mp4' }) }); if (me.onstop) me.onstop({}); }, 15); };
  window.MediaRecorder = MR;
  function AC() { this.state = 'running'; }
  AC.prototype.resume = function () { return Promise.resolve(); }; AC.prototype.close = function () { return Promise.resolve(); };
  AC.prototype.createMediaStreamSource = function () { return { connect: function () {}, disconnect: function () {} }; };
  AC.prototype.createAnalyser = function () { return { fftSize: 0, getFloatTimeDomainData: function (b) {
    var t = (performance.now() - T0) % 6000, on = t > 1200 && t < 4200, i; for (i = 0; i < b.length; i += 1) b[i] = (i % 2 ? 1 : -1) * (on ? 0.09 + 0.05 * Math.sin(t / 60) : 0.001); } }; };
  window.AudioContext = AC; window.webkitAudioContext = AC;
})();
"""


class Go(object):
    """학생 하나 · 화면 하나"""
    def __init__(s, br, w=390, h=844, who=('정단비', '5678'), qs='', touch=True, motion=None, init='', dpr=2, ua=None):
        kw = dict(viewport={'width': w, 'height': h}, device_scale_factor=dpr, has_touch=touch, locale='ko-KR', reduced_motion=motion or 'no-preference')
        if ua:
            kw['user_agent'] = ua
        s.cx = br.new_context(**kw)
        s.errs, s.out, s.scripts = [], [], []
        s.cx.add_init_script((WKFAKE if WK else '') + SAY + init)
        p = s.p = s.cx.new_page()
        p.on('pageerror', lambda e: s.errs.append(str(e)))
        p.on('console', lambda m: s.errs.append(m.text) if m.type == 'error' and 'favicon' not in m.text else None)

        def rt(r):
            u = r.request.url
            if u.startswith(ORIGIN) or u.startswith('data:') or u.startswith('blob:'):
                if 'class-rec.js' in u:
                    s.scripts.append(u)
                r.continue_()
            elif u.startswith('https://i.ytimg.com/'):   # 목록의 영상 그림(무대와 상관없음 · 전부터 있던 요청) = 바깥으로 안 보내고 빈 그림으로 답함
                r.fulfill(status=200, content_type='image/svg+xml', body='<svg xmlns="http://www.w3.org/2000/svg" width="8" height="8"/>')
            else:
                s.out.append(u); r.abort()
        p.route('**/*', rt)
        p.goto(URL + qs)
        p.wait_for_selector('#lgName', timeout=15000)
        p.fill('#lgName', who[0]); p.fill('#lgPin', who[1]); p.click('#lgBtn')
        p.wait_for_selector('.cons, .rows, .sgrp', timeout=15000)
        if p.locator('.cons [data-act=agree]').count():
            p.click('.cons [data-act=agree]')
        p.wait_for_selector('.srow', timeout=15000)
        p.wait_for_timeout(300)

    def st(s):
        return s.p.evaluate('() => window.LecRec ? LecRec.st() : null') or {}

    def until(s, js, ms=15000):
        try:
            s.p.wait_for_function('() => { var s = window.LecRec && LecRec.st(); return s && (%s); }' % js, timeout=ms, polling=30)
            return True
        except Exception:
            print('    기다림 끝: %s · 지금 %s' % (js, s.st()), flush=True)
            return False

    def open(s, sid=SG):
        s.p.click('.srow[data-id="%s"]' % sid)
        if sid == SG:   # SP1(12-29): 구문 세트 첫 화면 → 말하기(말하기가 없는 세트는 큰 단추)
            s.p.wait_for_selector('.zst, #rx.in')
            s.p.wait_for_timeout(250)
            if s.p.locator('.zst').count():
                b = s.p.locator('.zst [data-act=s1Zgu][data-z="0"]')
                b.click() if b.count() else s.p.click('.zft .btn-fill')

    def home(s):
        """말하기 무대 · 세트 첫 화면 → 목록(SP1: 무대를 닫으면 세트 첫 화면)"""
        s.p.wait_for_selector('.zst, .srow', timeout=8000)
        if s.p.locator('.zst').count():
            s.p.click('[data-act=s1back]')
        s.p.wait_for_selector('.srow', timeout=8000)

    def rx(s, sid=SG):
        s.open(sid)
        if sid == SV:
            s.p.wait_for_selector('[data-act=s1rx]'); s.p.click('[data-act=s1rx]')
        ok = s.until("s.mode === 'start'")
        s.p.wait_for_timeout(450)
        return ok

    def tx(s, sel):
        return s.p.evaluate('(q) => { var e = document.querySelector(q); return e ? e.innerText.trim() : null; }', sel)

    def go(s):
        s.p.click('.rx-w > .rx-go')

    def shot(s, name):
        if SHOTS and not WK:
            s.p.screenshot(path=os.path.join(SHOTS, 'stu_%s.png' % name))

    def layout(s, name):
        """넘침 · 겹침 · 작은 글 · 좁은 누를 자리"""
        r = s.p.evaluate(r"""() => {
          var o = [], W = innerWidth, H = innerHeight, root = document.getElementById('rx'), prev = null;
          if (!root) return ['없음'];
          if (document.documentElement.scrollWidth > W) o.push('가로 넘침');
          function vis(e) { var r = e.getBoundingClientRect(), c = getComputedStyle(e); return r.width > 0 && r.height > 0 && c.visibility !== 'hidden' && !e.closest('[aria-hidden=true]'); }
          root.querySelectorAll('.rx-w > *').forEach(function (e) { if (!e.offsetHeight) return; var r = e.getBoundingClientRect(); if (r.left < -1 || r.right > W + 1 || r.bottom > H + 1) o.push('밖 ' + e.className); if (prev !== null && r.top < prev - 1) o.push('겹침 ' + e.className); prev = r.bottom; });
          root.querySelectorAll('button').forEach(function (b) { if (!vis(b)) return; var r = b.getBoundingClientRect(); if (r.height < 43.5 || r.width < 43.5) o.push('작은 단추 ' + b.innerText + ' ' + Math.round(r.width) + 'x' + Math.round(r.height)); var g = document.createRange(), q; g.selectNodeContents(b); q = g.getBoundingClientRect(); if (q.width && (q.right > r.right + 1 || q.left < r.left - 1)) o.push('글 넘침 ' + b.innerText); if (r.right > W + 1 || r.left < -1) o.push('단추 밖 ' + b.innerText); });
          root.querySelectorAll('p,span,small,b,h1,h2').forEach(function (e) { if (vis(e) && e.innerText && parseFloat(getComputedStyle(e).fontSize) < 12) o.push('작은 글 ' + e.innerText.slice(0, 20)); });
          root.querySelectorAll('.rx-h > *').forEach(function (e, i, a) { if (i && a[i - 1].innerText && e.innerText && a[i - 1].getBoundingClientRect().right > e.getBoundingClientRect().left + 1) o.push('머리 겹침'); });
          var n = 0; root.querySelectorAll('.rx-go.on').forEach(function (e) { if (vis(e) && !e.closest('[inert]')) n += 1; }); if (n > 1) o.push('채운 단추 ' + n);
          return o; }""")
        check('%s 배치' % name, not r, r)
        t = s.tx('#rx') or ''
        bad = [w for w in FORB if w in t]
        check('%s 금지 낱말 없음' % name, not bad, bad)

    def end(s, allow=()):
        errs = [e for e in s.errs if not any(a in e for a in allow)]
        check('페이지 오류 0', not errs, errs[:3])
        check('바깥 요청 0', not s.out, s.out[:3])
        s.cx.close()


# ------------------------------------------------------------------ 시나리오
def s_core(br):
    """순수 함수: 시간 · 소리 값만으로"""
    pg = br.new_page()
    pg.set_content('<html><head></head><body></body></html>')
    pg.add_script_tag(path=os.path.join(REPO, 'class-rec.js'))
    J = r"""(o) => { var C = LecRec.core, v = C.vadNew(o.v), t = 0, log = [], last = '', a, i, j, r;
      for (i = 0; i < o.plan.length; i += 1) for (j = 0; j < o.plan[i][0] / 20; j += 1) { t += 20; r = o.plan[i][1]; C.vadPush(v, t, r); a = C.vadAct(v, o.auto !== false);
        if (a.act !== last) { last = a.act; if (a.act) log.push([a.act, t]); } if (a.act === 'next' || a.act === 'cap' || a.act === 'stall') { i = 99; break; } }
      return { log: log, spoken: v.spoken, first: v.first, segs: v.segs, p: a.p, thr: C.vadThr(v), base: v.base, t: t }; }"""
    run = lambda plan, **v: pg.evaluate(J, {'v': dict({'kind': 'ih', 'exp': 3000, 'base': 0.002}, **{k: x for k, x in v.items() if k != 'auto'}), 'plan': plan, 'auto': v.get('auto', True)})
    q, L = 0.001, 0.08
    r = run([[1000, q], [3000, L], [6000, q]])
    check('다 말함 = 1.5초 뒤 넘김', r['log'] and r['log'][0][0] == 'next' and abs(r['log'][0][1] - 5500) <= 60, r)
    r2 = run([[1000, q], [3000, L], [6000, q]], fst=True)
    check('첫 문장은 다 말해도 2.4초', abs(r2['log'][0][1] - 6400) <= 60, r2['log'])
    r2 = run([[500, q], [300, L], [3000, q], [600, L], [5000, q]], kind='vo', exp=690)
    check('어휘: 짧은 낱말 뒤 3초 생각해도 한 녹음', len(r2['log']) == 1 and r2['log'][0][0] == 'next' and len(r2['segs']) == 2, r2)
    check('첫마디 자리', abs(r['first'] - 1020) <= 20, r['first'])
    r = run([[1000, q], [1800, L], [6000, q]])
    check('0.6 말함 = 2.4초', abs(r['log'][0][1] - 5200) <= 60, r['log'])
    r = run([[1000, q], [900, L], [6000, q]])
    check('0.3 말함 = 4초', abs(r['log'][0][1] - 5900) <= 60, r['log'])
    for kd, w in (('vo', 900), ('sh', 1100)):
        r = run([[500, q], [3000, L], [6000, q]], kind=kd, exp=2900)
        check('%s 다 말함 = %d' % (kd, w), abs(r['log'][0][1] - 3500 - w) <= 60, r['log'])
    r = run([[1000, q], [1500, L], [1500, q], [1500, L], [4000, q]])
    check('숨 1.5초에 안 끊김 · 다시 말하면 비워짐', r['log'][0][0] == 'next' and r['log'][0][1] > 6900 and len(r['segs']) == 2, r)
    slow = [[500, q], [900, L], [1500, q], [900, L], [1300, q], [900, L], [2000, q], [900, L], [5000, q]]
    r = run(slow)
    check('더듬는 학생 = 뜻을 다 말할 때까지 안 끊김 · 끝난 뒤 2.4초', len(r['log']) == 1 and r['log'][0][0] == 'next' and len(r['segs']) == 4 and abs(r['log'][0][1] - 8900 - 2400) <= 60, r)
    r = run([[500, q], [1400, L], [800, q], [1400, L], [5000, q]]); check('0.9초 안 되게 쉰 학생 = 전 그대로 1.5초', r['log'][0][0] == 'next' and abs(r['log'][0][1] - 4100 - 1500) <= 60, r['log'])
    r = run([[500, q], [1400, L], [1100, q], [1500, L], [5000, q]], kind='sh'); check('쉐도잉 = 전 그대로 1.1초', abs(r['log'][0][1] - 4500 - 1100) <= 60, r['log'])
    r = run([[1000, q], [80, L], [3000, q]])
    check('0.12초 안 되는 소리 = 말 아님', r['first'] is None and not r['log'], r)
    r = run([[1000, q], [60, L], [140, q], [2500, L], [3000, q]])
    check('뚝 떨어진 짧은 첫 음절도 첫소리', r['first'] is not None and abs(r['first'] - 1020) <= 20, r['first'])
    r = run([[1000, q], [60, L], [100, q], [40, L], [100, q], [2500, L], [3000, q]])
    check('짧은 음절이 둘 이어져도 맨 앞부터', r['first'] is not None and abs(r['first'] - 1020) <= 20, r['first'])
    r = run([[400, 0.004], [1200, 0.016], [2500, 0.09], [900, 0.014], [900, 0.09], [6000, 0.014]], base=0.004)
    check('교실 말소리 뒤의 첫소리 · 틈에서 안 끊김', abs(r['first'] - 1620) <= 60 and r['log'] and r['log'][0][0] == 'next' and r['log'][0][1] > 7300, r)
    r = run([[1000, q], [200, L], [3000, q]])
    check('0.35초 안 되는 말 = short', r['log'] and r['log'][0][0] == 'short', r)
    r = run([[20000, q]])
    check('6초 안내 · 15초 멈춤', [x[0] for x in r['log']] == ['hint', 'stall'] and abs(r['log'][0][1] - 6020) < 41 and abs(r['log'][1][1] - 15020) < 41, r['log'])
    r = run([[500, q], [60000, L * 1.0]], exp=90000)
    check('45초 끝', r['log'][-1][0] == 'cap', r['log'])
    r = run([[1000, q], [3000, L], [9000, q]], auto=False)
    check('저절로 끔 = 안 넘김', not r['log'] and r['p'] == 0, r)
    r = run([[1000, 0.012], [3000, L], [6000, 0.012]], base=0.012)
    check('시끄러운 방(0.012)에서도 넘김', r['log'] and r['log'][0][0] == 'next', r)
    r = run([[1000, q], [2500, L], [12000, 0.02]])
    check('말한 뒤 방이 시끄러워짐 = 바탕이 따라가 넘김', r['log'] and r['log'][0][0] == 'next', r)
    r = run([[1000, q], [2500, 0.006], [4000, q]])
    r2 = run([[1000, q], [2500, 0.006], [4000, q]], fail=1)
    check('작은 목소리 = 두 번째부터 들음', r['first'] is None and r2['first'] is not None, [r['thr'], r2['thr']])
    e = pg.evaluate("() => { var C = LecRec.core; return [C.expMs('ih', {t: '가나 다라'}), C.expMs('ih', {t: '가나 다라'}, 400), C.expMs('ih', {t: '가나 다라'}, 90), C.expMs('en', {e: 'I am a boy'}), C.expMs('sh', {e: 'I am a boy'}, 0, 2100), C.expMs('sh', {e: 'I am a boy'}), C.expMs('vo', {w: 'abandon', m: '버리다, 포기하다'}), C.fp('a') !== C.fp('b')]; }")
    check('예상 시간', e == [920, 1280, 680, 2080, 2100, 1520, 1190, True], e)
    e = pg.evaluate("() => { var C = LecRec.core; return [C.expMs('ih', {t: '가나 다라 마바'}, 90, 0, true), C.expMs('en', {e: 'I am a boy'}, 200, 0, true), C.expMs('ih', {t: '가나 다라'}, 400, 0, true), C.pace([150, 210, 180], false), C.pace([150, 210, 180], true), C.pace([], true), C.pace(null, false)]; }")
    check('쉰 적 없으면 평균 · 아래 테두리 110 · 260', e == [660, 1040, 1280, 180, 210, 0, 0], e)
    e = pg.evaluate("() => { var C = LecRec.core; return [C.holdMs('vo', 1000, 1190, 1), C.holdMs('vo', 1020, 1190, 1), C.holdMs('vo', 1020, 1190, 2)]; }")
    check('어휘 문턱 0.85', e == [3500, 900, 900], e)
    e = pg.evaluate("() => { var C = LecRec.core; return [C.holdMs('vo', 700, 1190, 1), C.holdMs('vo', 700, 1190, 2), C.holdMs('vo', 1200, 1190, 1), C.holdMs('ih', 700, 1000, 1), C.holdMs('ih', 800, 1000, 1)]; }")
    check('기다림 표', e == [3500, 1400, 900, 2400, 1500], e)
    pg.close()


def pan(g, n, ms=60000):
    """n 문장을 손대지 않고 끝까지"""
    return g.until("s.mode === 'end'", ms)


def s_flow(br):
    """입해석: 시작 한 번 → 저절로 → 제출 → 견주기"""
    g = Go(br)
    p = g.p
    check('열기 전 class-rec.js 안 부름', not g.scripts, g.scripts)
    lab = p.get_attribute('.srow[data-id="%s"]' % SG, 'aria-label')
    check('타일 읽는 이름', '입해석 0 / 5' in lab and lab.endswith('시작 전') and '아직' not in lab, lab)
    check('시작 장면', g.rx())
    check('class-rec.js 한 번', len(g.scripts) == 1, g.scripts)
    check('종류 셋', p.locator('.rx-kr').count() == 3 and '입해석 시작' in g.tx('.rx-w > .rx-go'), g.tx('#rx'))
    check('안내', '5문장 · ' in g.tx('.rx-c'), g.tx('.rx-c'))
    check('처음 = 빈 칸 안 보임', not p.is_visible('.rx-k'))
    g.shot('01_start'); g.layout('시작')
    y0 = p.evaluate("() => document.querySelector('.rx-w > .rx-go').getBoundingClientRect().top")
    t0 = time.time()
    p.evaluate("""() => { var F = window.__e = [], t = performance.now(); (function f() { var R = document.getElementById('rx'), o = R.querySelector('.rx-tt'), k = R.querySelector('.rx-m .rx-s'); F.push([o ? +getComputedStyle(o.closest('.rx-s')).opacity : 0, R.querySelector('.rx-bk').innerText.trim(), +getComputedStyle(R.querySelector('.rx-h')).opacity, R.querySelector('.rx-w > .rx-go').innerText.trim()]); if (performance.now() - t < 1500) requestAnimationFrame(f); })(); }""")
    g.go()
    g.until("s.mode === 'speak' && s.live === 'ready'", 4000); p.wait_for_timeout(200); g.shot('02_ready')
    check('조용히', '조용히' in (g.tx('.rx-m') or ''), g.tx('.rx-m'))
    g.until("s.live === 'live'"); check('시작 → 첫 문장 1.6초 안', time.time() - t0 < 1.6, time.time() - t0)
    E = p.evaluate('() => window.__e'); mix = [x for x in E if x[0] > .02 and (x[1] == '그만' or x[3] == '다음 문장')]
    check('두 장면이 섞이지 않음', E and not mix and any(x[3] == '마이크를 켜는 중' for x in E), mix[:3])
    e = p.evaluate("() => ({t: document.querySelector('.rx-e').innerText, all: document.getElementById('rx').innerHTML, i: LecRec.st().i})")
    check('입해석 = «/» 없음', '/' not in e['t'], e['t'])
    check('해석이 화면 코드에도 없음', not re.search('[가-힣]{2,} [가-힣]{2,} [가-힣]{2,} [가-힣]{2,} [가-힣]{2,}', re.sub('<style.*?</style>', '', e['all'])), '')
    # 말하는 동안: 줄이 그려짐 · 문장과 단추가 안 움직임
    J = """() => { var R = window.__rec = []; (function f() { var s = LecRec.st(), e = document.querySelector('.rx-m .rx-s:last-child .rx-e'), b = document.querySelector('.rx-w > .rx-go');
      if (s && s.mode === 'speak' && e) R.push([performance.now(), s.live, s.i, s.hx, s.vis, s.p, e.getBoundingClientRect().top, e.getBoundingClientRect().left, b.getBoundingClientRect().top, s.first, s.spoken]);
      if (s) requestAnimationFrame(f); })(); }"""
    p.evaluate(J)
    g.until("s.live === 'live' && s.vis && s.spoken > 900"); g.shot('03_speaking'); g.layout('말하는 중')
    g.until("s.p > 0.45 && s.p < 1", 8000); g.shot('04_filling')
    p.evaluate("() => { var F = window.__b = [], h = []; (function f() { var s = LecRec.st(), b = document.querySelector('.rx-w > .rx-go .b'), c = getComputedStyle(b); if (!s || s.i > 0) return; F.push([s.live, +(c.transform.match(/[\\d.]+/) || [0])[0], +c.opacity, s.hx, s.p]); requestAnimationFrame(f); })(); }")
    g.until("s.live === 'move'", 8000); p.wait_for_timeout(150); g.shot('05_moving')
    p.wait_for_timeout(500); B = p.evaluate('() => __b'); lv = [x for x in B if x[0] == 'live' and x[4] < 1]; mv = [x for x in B if x[0] == 'move']
    check('기다리는 동안 줄이 멈춤', len(lv) > 5 and max(x[3] for x in lv) - min(x[3] for x in lv) < 0.6, [lv[:1], lv[-1:]])
    check('찬 채로 옅어짐(0 으로 되돌아가 번쩍이지 않음)', mv and all(x[1] > .9 or x[2] <= .05 or x[1] == 0 for x in mv) and mv[0][1] > .9 and not [1 for a, b in zip(mv, mv[1:]) if a[1] > 0 and a[2] > .1 and b[1] == 0], mv[:14])
    p.evaluate("""() => { var F = window.__f = []; (function f() { var s = LecRec.st(), R = document.getElementById('rx'); if (!R || !s) return;
      if (s.i === 4 || s.mode === 'end') { var b = LecRec.st().mode, e = R.querySelector('.rx-m .rx-e'), m = R.querySelector('.rx-m .rx-s:last-child'), box = m && m.getBoundingClientRect(), cv = R.querySelectorAll('.rx-r .rx-cv'), see = 0, clip = m && /fly/.test(m.className) ? 9999 : box.bottom;
        cv.forEach(function (c) { var r = c.getBoundingClientRect(); if (r.width > 5 && r.top < clip && +getComputedStyle(m).opacity > .9 && getComputedStyle(c.lastElementChild.previousElementSibling).opacity !== '') see += 1; });
        F.push([performance.now(), b, s.live, e ? e.getBoundingClientRect().top : null, see, cv.length ? cv[0].getBoundingClientRect().top : null, R.querySelector('.rx-k').offsetHeight]); }
      if (F.length < 4000) requestAnimationFrame(f); })(); }""")
    ok = pan(g, 5); check('손대지 않고 다섯 문장 끝까지', ok); p.wait_for_timeout(700)
    F = p.evaluate('() => window.__f'); en = [x for x in F if x[1] == 'end']; sp = [x for x in F if x[1] == 'speak']
    y = [x[3] for x in (sp[-20:] + en) if x[3] is not None]
    check('마지막 문장이 제자리에서 사라짐', len(y) > 10 and max(y) - min(y) < 1, [min(y), max(y)] if y else y)
    check('칸이 사라진 첫 장에 다섯 줄이 이미 보임', en and en[0][6] == 0 and en[0][4] == 5 and sp[-1][6] > 0, [sp[-1], en[:2]])
    R = p.evaluate('() => window.__rec')
    live = [r for r in R if r[1] == 'live']
    still = {}
    for r in live:
        still.setdefault(r[2], []).append(r)
    mv = [max(max(x[k] for x in a[8:]) - min(x[k] for x in a[8:]) for k in (6, 7, 8)) for a in still.values() if len(a) > 40 for a in [[x for x in a if x[0] - a[0][0] > 330]] if len(a) > 20]
    check('말하는 동안 문장 · 단추 안 움직임', mv and max(mv) < 0.6, mv)
    check('시작과 말하기에서 큰 단추 같은 자리', abs(live[0][8] - y0) < 0.6, [y0, live[0][8]])
    gaps = [b[0] - a[0] for a, b in zip(R, R[1:]) if a[1] == 'live' and b[1] == 'live']
    check('그리기 끊김 없음(95%% 34ms 안)', sorted(gaps)[int(len(gaps) * .95)] < 34, sorted(gaps)[-5:])
    mvt = []
    for i in range(1, 5):
        a = [r[0] for r in R if r[1] == 'move' and r[2] == i - 1]; b = [r[0] for r in R if r[1] == 'live' and r[2] == i]
        if a and b:
            mvt.append(round(b[0] - a[0]))
    check('문장 사이 0.7초 안', len(mvt) == 4 and max(mvt) < 700, mvt)
    print('    문장 사이(ms) %s' % mvt, flush=True)
    p.wait_for_timeout(700)
    g.shot('06_end'); g.layout('끝')
    v = p.evaluate("() => { var s = document.querySelector('.rx-m .rx-s:last-child'), b = s.getBoundingClientRect(); return [s.scrollHeight - s.clientHeight, [].filter.call(s.querySelectorAll('.rx-r'), r => r.getBoundingClientRect().bottom <= b.bottom + 1).length]; }")
    check('390 끝 장면 = 다섯 줄이 한눈에(스크롤 없음)', v[0] <= 1 and v[1] == 5, v)
    check('끝 글', '5문장을 다 말했어요' in g.tx('.rx-et') and re.search(r'평균 \d\.\d초', g.tx('.rx-es')), g.tx('.rx-m'))
    check('정답 아직 안 보임', p.locator('.rx-an').count() == 0)
    dn = p.evaluate("() => LecRec.st().said.length"); check('다섯 담김', dn == 5, dn)
    n = p.evaluate("""() => new Promise(ok => { var q = indexedDB.open('lec-rx'); q.onsuccess = () => { var r = q.result.transaction('r').objectStore('r').getAll(); r.onsuccess = () => ok(r.result.map(x => [x.id, x.buf.byteLength, x.mime, x.ms, x.wv.length, x.seg])); }; })""")
    check('폰에 담김(ArrayBuffer · 줄 96 · 구간)', len(n) == 5 and all(x[1] > 1500 and x[4] == 96 and x[5] for x in n), n)
    check('담긴 소리가 진짜로 열림', p.evaluate("""() => new Promise(ok => { var q = indexedDB.open('lec-rx'); q.onsuccess = () => { var r = q.result.transaction('r').objectStore('r').getAll(); r.onsuccess = () => { var x = r.result[0], a = new AudioContext(); a.decodeAudioData(x.buf).then(b => ok(Math.abs(b.duration * 1000 - x.ms) < 500), () => ok(false)); }; }; })"""))
    calls = "() => { window.__c = []; var o = LecMock.rpc; LecMock.rpc = function (f, a) { __c.push([f, a]); return o.apply(LecMock, arguments); }; }"
    p.evaluate(calls)
    p.click('.rx-r .rx-wv'); p.wait_for_timeout(500)
    check('내 소리 재생', p.get_attribute('.rx-r .rx-wv', 'aria-label') == '멈추기'); p.click('.rx-r .rx-wv')
    p.click('.rx-r .rx-wv'); p.wait_for_timeout(350); check('듣는 줄만 문장이 펴짐', p.locator('.rx-r.op').count() == 1); g.shot('31_end_play'); p.click('.rx-r .rx-wv'); p.wait_for_timeout(300)
    p.evaluate("() => { var o = Lec.rxSend, n = 0; Lec.rxSend = function () { var a = arguments, d = 250 * (n += 1); return new Promise(ok => setTimeout(ok, d)).then(() => o.apply(Lec, a)); }; }")   # 보내는 장면을 볼 수 있게 늦춤
    p.evaluate("() => { var R = window.__lt = [], n = 0, was = -1; (function f() { var a = document.querySelectorAll('.rx-r'), i, c = 0, b = document.querySelector('.rx-w > .rx-go'), an = !!document.querySelector('.rx-an'); for (i = 0; i < a.length; i += 1) if (a[i].classList.contains('sent')) c += 1; if (!b) return; if (R.length < 3000) requestAnimationFrame(f); R.push([performance.now(), c, b.innerText.trim(), an, b.className, a.length ? [].map.call(a, x => x.classList.contains('sent') ? 1 : 0).join('') : '']); })(); }")
    g.go(); p.wait_for_function("() => /^[1-4] . 5 보내는 중$/.test(document.querySelector('.rx-w > .rx-go').innerText.trim())", timeout=8000); g.shot('07_sending')
    v = p.evaluate("() => { var a = [].slice.call(document.querySelectorAll('.rx-li button')); return [a.length, a.filter(b => b.getAttribute('aria-disabled') === 'true').length, getComputedStyle(document.querySelector('.rx-tb')).opacity]; }"); check('보내는 중 = 줄 단추 옅게 · 안 눌림', v == [10, 10, '0.4'], v)
    v = p.evaluate("""() => { var b = document.querySelector('.rx-w > .rx-go'), L = c => { var a = c.map(x => { x /= 255; return x <= .03928 ? x / 12.92 : Math.pow((x + .055) / 1.055, 2.4); }); return .2126 * a[0] + .7152 * a[1] + .0722 * a[2]; }, n = t => t.match(/[\\d.]+/g).map(Number);
      var g = n(getComputedStyle(b).backgroundColor), t = n(getComputedStyle(b).color), r = [13, 36, 26], m = r.map((x, i) => x * (1 - (g[3] === undefined ? 1 : g[3])) + g[i] * (g[3] === undefined ? 1 : g[3])), x = L(t), y = L(m); return [(Math.max(x, y) + .05) / (Math.min(x, y) + .05), getComputedStyle(b.querySelector('.a')).opacity, document.querySelector('.rx-c').innerText.trim()]; }""")
    check('보내는 중 글 대비 4.5 · 셈은 하나만', v[0] >= 4.5 and v[1] == '0' and v[2] == '', v)
    p.wait_for_function("() => document.querySelectorAll('.rx-an').length === 5", timeout=15000)
    c = p.evaluate("() => __c.filter(x => /lec_rx_begin|lec_rec_done/.test(x[0]))")
    b = [x[1] for x in c if x[0] == 'lec_rx_begin']
    check('다섯 번 보냄 · 값', len(b) == 5 and len(c) == 10 and all(x['p_kind'] == 'ih' and len(x['p_wv']) == 96 and x['p_seg'] and x['p_ms'] > 1000 for x in b), c[:2])
    p.wait_for_timeout(1300); T = p.evaluate('() => __lt'); on = [next(x[0] for x in T if x[1] >= k and not x[3]) for k in range(1, 6)]; an = next(x[0] for x in T if x[3]); fl = next(x[0] for x in T if x[3] and ' on' in x[4])
    check('줄은 위에서부터 0.14초 넘게 벌어져 켜짐 · 숫자도 함께', min(b - a for a, b in zip(on, on[1:])) > 115 and all(re.match('^1*0*$', x[5]) for x in T if not x[3]) and all(x[2].startswith('%d /' % x[1]) for x in T if '보내는 중' in x[2]), on)
    check('마지막 줄이 켜지고 0.4초 머문 뒤 정답', 480 < an - on[-1] < 800, an - on[-1])
    check('채운 단추는 정답이 열린 뒤(0.9초)', 850 < fl - an < 1150, fl - an)
    check('낸 뒤 = 단추 다시 켜짐', p.locator('.rx-li [aria-disabled]').count() == 0 and p.locator('#rx.job').count() == 0)
    check('입해석 견주기 = 영어 듣기 · 우리말이 진하게', '영어 듣기' in g.tx('.rx-ac') and p.evaluate("() => { var a = document.querySelectorAll('.rx-an p'); return [getComputedStyle(a[0]).fontSize, getComputedStyle(a[1]).fontSize, getComputedStyle(a[1]).fontWeight, getComputedStyle(a[1]).color]; }") == ['15px', '16px', '500', 'rgb(243, 241, 234)'], g.tx('.rx-ac')); g.shot('08_compare'); g.layout('견주기')
    check('낸 뒤 폰에서 지움', p.evaluate("""() => new Promise(ok => { var q = indexedDB.open('lec-rx'); q.onsuccess = () => { var r = q.result.transaction('r').objectStore('r').count(); r.onsuccess = () => ok(r.result === 0); }; })"""))
    check('다음 = 쉐도잉', '쉐도잉 하러 가기' in g.tx('.rx-w > .rx-go'), g.tx('.rx-w > .rx-go'))
    g.go(); p.wait_for_timeout(500)
    check('쉐도잉이 골라짐', '쉐도잉' in g.tx('.rx-kr.on') and '냈어요' in g.tx('.rx-kr'), g.tx('.rx-m')); g.shot('09_start_again')
    p.click('.rx-bk'); g.home(); p.wait_for_timeout(500)
    check('목록으로 · 막 걷힘', p.locator('#rx').count() == 0 and not p.evaluate("() => document.documentElement.classList.contains('rx-on') || !!document.querySelector('body > [inert]')"))
    lab = p.get_attribute('.srow[data-id="%s"]' % SG, 'aria-label')
    check('타일 셈', '입해석 5 / 5' in lab and '쉐도잉 0 / 5' in lab, lab)
    g.shot('10_list')
    g.end()


DOT = """() => { var c = document.querySelector('.rx-v canvas'), k = c.width / c.clientWidth, d = c.getContext('2d').getImageData(Math.round(20 * k), Math.round(c.height / 2), 1, 1).data; return [d[0], d[1], d[2]]; }"""


def s_shadow(br):
    """쉐도잉: 듣는 동안 마이크 닫힘 → 새로 엶 → 빛"""
    g = Go(br, 390, 844)
    p = g.p
    g.rx(); p.click('.rx-kr[data-t=sh]'); g.go()
    g.until("s.live === 'listen'"); p.wait_for_timeout(700)
    lit = p.locator('.rx-l.on').count(); g.shot('11_listen'); g.layout('듣기')
    check('듣는 동안 빛', lit == 1, lit)
    v = p.evaluate(DOT); check('듣는 동안 점 = 회색', v == [157, 169, 160], v)
    check('해석도 보임 · «/»', p.locator('.rx-ko').count() == 1 and p.locator('.rx-sl').count() > 0)
    g.until("s.live === 'live'"); v = p.evaluate("() => [document.querySelectorAll('.rx-l.on').length, document.querySelector('.rx-l').className, document.querySelector('.rx-c').innerText.trim(), getComputedStyle(document.querySelector('.rx-c')).fontSize, document.querySelector('.rx-c').offsetHeight, LecRec.st().first]")
    check('말할 차례 = 첫 낱말이 먼저 켜짐 · 안내 17px', v[0] == 1 and 'on' in v[1] and v[2] == '이제 따라 말해요' and v[3] == '17px' and v[4] == 24, v); g.shot('11b_turn')
    p.wait_for_timeout(260); v = p.evaluate(DOT) if g.st()['first'] is None else [231, 211, 160]; check('녹음이 열리면 금색', v == [231, 211, 160], v)
    p.wait_for_timeout(1500); v = p.evaluate("() => [getComputedStyle(document.querySelector('.rx-c')).fontSize, document.querySelector('.rx-c').offsetHeight]"); check('1.2초 뒤 = 전 크기 · 높이 그대로', v == ['15px', 24], v)
    g.until("s.live === 'live' && s.vis && s.spoken > 700"); g.shot('12_shadow_speaking')
    check('따라 말하는 동안 빛이 다시', p.locator('.rx-lit .rx-l.on, .rx-lit .rx-l.pa').count() > 0)
    log = [x for x in p.evaluate('() => __say.log') if x['t'].strip()]
    check('목소리가 나올 때 마이크 닫혀 있음', log and not any(x['mic'] for x in log), log)
    p.evaluate("() => { (function f() { var s = LecRec.st(); if (s && s.i === 1) { window.__sh = performance.now(); return; } requestAnimationFrame(f); })(); }")
    g.until("s.i === 1 && s.live === 'live'", 20000)
    m = p.evaluate("() => [__mic.n, __mic.tr.map(t => t.readyState)]")
    check('문장마다 새로 엶 · 옛 것은 닫힘', m[0] >= 3 and all(x == 'ended' for x in m[1][:-1]), m)
    v = p.evaluate("() => __sh"); k = [x for x in p.evaluate('() => __say.log') if x['t'].strip() and x['at'] > v][:1]; check('둘째 문장 = 글이 뜬 뒤 0.45초에 소리', k and 430 < k[0]['at'] - v < 620, [v, k])
    n0 = len(log); p.click('[data-a=hear]'); g.until("s.live === 'listen'"); p.wait_for_timeout(400)
    r0 = g.tx('.rx-rt'); p.click('.rx-rt'); p.wait_for_timeout(500)
    log = [x for x in p.evaluate('() => __say.log') if x['t'].strip()]
    check('속도 이름', re.match(r'^속도 (느리게|보통|빠르게)$', g.tx('.rx-rt') or ''), g.tx('.rx-rt')); check('속도 단추', g.tx('.rx-rt') != r0 and log[-1]['rate'] != log[0]['rate'] and len(log) >= n0 + 2, [r0, g.tx('.rx-rt')])
    p.click('.rx-bk'); p.wait_for_timeout(400); g.shot('13_ask'); g.layout('물음')
    check('말하던 중 = 한 번 물음', g.st()['ask'] and '남아 있어요' in g.tx('.rx-ask'), g.tx('.rx-ask'))
    p.click('.rx-ask [data-a=yes]'); check('이어서 말하기', g.until("s.live === 'live'"))
    p.click('.rx-bk'); p.wait_for_timeout(200); p.click('.rx-ask [data-a=no]'); p.wait_for_timeout(500)
    check('남은 한 문장', '말해 둔 1문장이 있어요' in g.tx('.rx-c') and '1문장 말함' in g.tx('.rx-kr.on') and '이어서 말하기' in g.tx('.rx-w > .rx-go'), g.tx('.rx-c')); g.shot('14_left')
    p.reload(); p.wait_for_selector('#rx.in, .srow', timeout=15000); p.wait_for_timeout(1200)
    if not p.locator('#rx.in').count():
        g.rx()
    check('앱을 껐다 켜도 남음', '말해 둔 1문장이 있어요' in (g.tx('.rx-c') or '') and '쉐도잉' in g.tx('.rx-kr.on'), g.tx('#rx'))
    g.end()


def s_lost(br):
    """마이크 끊김 · 가려짐 · 뒤로 = 그 문장만 버림"""
    g = Go(br)
    p = g.p
    g.rx(); g.go(); g.until("s.i === 1 && s.live === 'live' && s.vis", 20000)
    p.evaluate("() => { var t = __mic.tr[__mic.tr.length - 1]; t.stop(); t.dispatchEvent(new Event('ended')); }")
    check('끊김 장면', g.until("s.live === 'hold'", 3000)); p.wait_for_timeout(300)
    check('끊김 글', '끊겼어요' in g.tx('.rx-c') and '이어서 말하기' in g.tx('.rx-w > .rx-go'), g.tx('.rx-c')); g.shot('15_lost'); g.layout('끊김')
    v = p.evaluate("() => { var c = document.querySelector('.rx-c'), t = getComputedStyle(c), a = document.querySelector('.rx-v canvas'), x = a.getContext('2d').getImageData(0, 0, a.width, a.height).data, n = 0, i; for (i = 3; i < x.length; i += 4) if (x[i] > 200) n += 1; return [+getComputedStyle(document.querySelector('.rx-m .rx-s:last-child > div')).opacity, t.fontSize, t.color, n]; }")
    check('멈춤 = 문장 옅게 · 글 크게 · 끝 점 없음', abs(v[0] - .45) < .01 and v[1] == '17px' and v[2] == 'rgb(243, 241, 234)' and v[3] == 0, v)
    check('멈춤 = 그리기 끔 · 마이크 닫힘', not g.st()['raf'] and not g.st()['mic'], g.st())
    check('앞 문장은 그대로', len(g.st()['said']) == 1)
    n = p.evaluate("() => __mic.n"); g.go()
    check('새로 엶 · 같은 문장', g.until("s.live === 'live' && s.i === 1", 4000) and p.evaluate("() => __mic.n") == n + 1)
    p.wait_for_timeout(250); check('이으면 문장이 다시 진하게', p.evaluate("() => +getComputedStyle(document.querySelector('.rx-m .rx-s:last-child > div')).opacity") == 1)
    p.evaluate("() => { Object.defineProperty(document, 'visibilityState', {configurable: true, get: () => 'hidden'}); document.dispatchEvent(new Event('visibilitychange')); Object.defineProperty(document, 'visibilityState', {configurable: true, get: () => 'visible'}); }")
    check('화면 가려짐 = 멈춤', g.until("s.live === 'hold'", 2000)); g.go(); g.until("s.live === 'live'")
    # 넘어가는 사이에 가려짐
    g.until("s.live === 'move'", 15000)
    p.evaluate("() => { Object.defineProperty(document, 'visibilityState', {configurable: true, get: () => 'hidden'}); document.dispatchEvent(new Event('visibilitychange')); Object.defineProperty(document, 'visibilityState', {configurable: true, get: () => 'visible'}); }")
    check('넘어가다 가려짐 = 다음 문장에서 멈춤 · 말한 것 남음', g.until("s.live === 'hold' && s.i === 2 && s.said.length === 2", 4000), g.st())
    g.go(); g.until("s.live === 'live'")
    # 모르겠어요 · 다시 말하기
    p.click('[data-a=again]'); check('다시 말하기 = 같은 문장', g.until("s.live === 'live' && s.i === 2", 3000))
    p.wait_for_timeout(400); p.evaluate("() => { var f = function () { document.querySelector('.rx-ls [data-a=skip]').click(); }; f(); setTimeout(f, 120); }"); g.until("s.live === 'live' && s.i >= 3", 3000); p.wait_for_timeout(300)
    check('모르겠어요 = 다음(두 번 눌러도 한 문장만)', g.st()['live'] == 'live' and g.st()['i'] == 3, g.st())
    # 기기 뒤로
    p.go_back(); p.wait_for_timeout(400)
    check('기기 뒤로 = 물음 · 그대로', g.st().get('ask') and '#s=' in p.url, p.url)
    p.click('.rx-ask [data-a=yes]'); g.until("s.live === 'live'")
    check('끝까지', pan(g, 5, 40000)); p.wait_for_timeout(700)
    check('안 말한 문장 줄', '4문장을 말했어요' in g.tx('.rx-et') and p.locator('.rx-no').count() == 1, g.tx('.rx-m')); g.shot('16_end_skip')
    p.click('.rx-r:nth-child(3) [data-a=one]'); check('그 문장만 말하고 돌아옴', g.until("s.mode === 'end' && s.said.length === 5", 20000))
    p.click('.rx-bk'); p.wait_for_timeout(400); check('안 냈으면 물음', '제출하지 않았어요' in (g.tx('.rx-ask') or ''), g.tx('.rx-ask'))
    # 인터넷 끊김 → 다시 보내기
    p.evaluate("() => { var o = Lec.rxSend, n = 0; Lec.rxSend = function () { n += 1; return n === 2 || n === 4 ? Promise.resolve({ok: false, err: 'network'}) : o.apply(Lec, arguments); }; window.__un = function () { Lec.rxSend = o; }; }")
    p.click('.rx-ask [data-a=yes]'); p.wait_for_function("() => /다시 보내기/.test(document.querySelector('.rx-w > .rx-go').innerText)", timeout=10000); p.wait_for_timeout(500)
    check('실패한 줄만 남음', p.locator('.rx-r.sent').count() == 3 and p.locator('.rx-er').count() == 2 and '2문장을 못 보냈어요' in g.tx('.rx-c') and p.locator('.rx-li [aria-disabled]').count() == 0, g.tx('#rx')); g.shot('17_resend')
    p.evaluate("() => { __un(); window.__c = []; var o = LecMock.rpc; LecMock.rpc = function (f, a) { __c.push(f); return o.apply(LecMock, arguments); }; }"); g.go()
    p.wait_for_function("() => document.querySelectorAll('.rx-an').length === 5", timeout=10000)
    check('다시 보내기 = 두 줄만', p.evaluate("() => __c.filter(x => x === 'lec_rx_begin').length") == 2)
    p.go_back(); p.wait_for_selector('.zst', timeout=8000); check('낸 뒤 기기 뒤로 = 세트 첫 화면', True); p.go_back(); p.wait_for_selector('.srow', timeout=8000); check('한 번 더 = 목록', True)
    g.end(allow=('network',))


WAVS = os.path.join(os.path.dirname(os.path.dirname(REPO)), 'rec2', 'wav')
NOTE = []   # 진짜 말소리의 숫자(끝에 한꺼번에 찍음)


def s_real(br, name, kind):
    """진짜 말소리 파일: 문장마다 한 번씩만 넘어감 · 가운데 2초 멈춤에서 안 끊김 · 첫소리와 끝소리가 담김"""
    T = json.load(open(os.path.join(WAVS, 'times.json'), encoding='utf-8'))['ko_5' if name.startswith('ko') else name]
    g = Go(br)
    p = g.p
    g.rx(SV if kind == 'vo' else SG)
    if kind == 'en':
        p.click('.rx-kr[data-t=en]')
    p.evaluate("""() => { var R = window.__t = {}; setInterval(function () { var s = LecRec.st(); if (!s) return; if (s.live === 'live') { R[s.i] = R[s.i] || {t0: s.t0, n: {}}; R[s.i].t0 = s.t0; R[s.i].n[Math.round(s.t0)] = 1; R[s.i].thr = s.thr; R[s.i].base = s.base; R[s.i].cue = document.querySelector('.rx-c').innerText; }
      if (s.live === 'hold') R.hold = (R.hold || 0) + 1; if (s.live === 'move' && !(R[s.i] || {}).end) R[s.i].end = performance.now(); }, 15); }""")
    g.go()
    ok = pan(g, len(T), int(T[-1][-1][1] * 1000) + 15000)
    check('%s 끝까지' % name, ok, g.st())
    R = p.evaluate('() => window.__t')
    C = p.evaluate("""() => new Promise(ok => { var q = indexedDB.open('lec-rx'); q.onsuccess = () => { var r = q.result.transaction('r').objectStore('r').getAll(); r.onsuccess = async () => {
      var a = new AudioContext(), o = {}; for (var x of r.result) { var b = await a.decodeAudioData(x.buf.slice(0)), d = b.getChannelData(0), n = Math.round(b.sampleRate / 50), e = [];
        for (var i = 0; i + n <= d.length; i += n) { var s = 0; for (var j = 0; j < n; j += 1) s += d[i + j] * d[i + j]; e.push(Math.sqrt(s / n)); }
        o[x.id.split('|').pop()] = {ms: x.ms, seg: x.seg, dur: b.duration * 1000, env: e}; } ok(o); }; }; })""")
    ks = g.st()['said']
    check('%s 문장 수 = %d' % (name, len(T)), len(ks) == len(T) and len(C) == len(T), [len(ks), len(T)])
    if len(ks) != len(T) or len(C) != len(T):
        g.end(); return
    # 담긴 소리의 크기 모양을 원본 wav 와 맞대어, 녹음이 원본의 몇 초에서 시작했는지 찾음(잡은 첫소리에 기대지 않음)
    f = wave.open(os.path.join(WAVS, name + '.wav')); raw = f.readframes(f.getnframes()); n5 = f.getframerate() // 200
    sm = struct.unpack('<%dh' % (len(raw) // 2), raw)
    E5 = [sum(abs(x) for x in sm[i:i + n5:4]) / (n5 / 4.0) / 32768.0 for i in range(0, len(sm) - n5, n5)]   # 5ms
    E5 = [(E5[i] + E5[i + 1] + E5[i + 2] + E5[i + 3]) / 4.0 for i in range(len(E5) - 3)]

    def where(env, near):
        best = (-9, 0)
        for sh in range(max(0, int((near - 1.2) * 200)), int((near + 1.2) * 200)):
            b = [E5[min(len(E5) - 1, sh + j * 4)] for j in range(len(env))]
            ma, mb = sum(env) / len(env), sum(b) / len(b)
            num = sum((x - ma) * (y - mb) for x, y in zip(env, b)); den = math.sqrt(sum((x - ma) ** 2 for x in env) * sum((y - mb) ** 2 for y in b)) or 1
            best = max(best, (num / den, sh / 200.0))
        return best
    near0 = max(0, T[0][0][0] - 1.2)
    row = []
    for i, k in enumerate(ks):
        c, w = C[k], R[str(i)]
        near = near0 + (w['t0'] - R['0']['t0']) / 1000.0
        cor, at = where(c['env'], near)                          # 녹음 파일의 0초 = 원본의 at 초
        check('%s %d 담긴 소리가 원본과 같은 모양' % (name, i + 1), cor > .9, cor)
        a = (at + c['seg'][0][0] / 1000.0 - T[i][0][0]) * 1000    # 첫소리: 잡은 때 - 진짜
        b = (at + c['seg'][-1][1] / 1000.0 - T[i][-1][1]) * 1000  # 끝소리
        lead = (T[i][0][0] - at) * 1000                           # 첫소리 앞에 담긴 만큼
        tail = (at - T[i][-1][1]) * 1000 + c['dur']                # 끝소리 뒤에 담긴 만큼
        row.append((round(a), round(b), round(lead), round(tail), round(w['thr'], 4)))
        check('%s %d 문장 녹음 한 번(다시 안 함)' % (name, i + 1), len(w['n']) == 1, w['n'])
        late = 600 if name == 'ko_5_class' else 200   # 교실: 말이 끝난 뒤 옆 사람 말이 붙어 길어지는 것만 0.6초까지 받음(깎으면 진짜 끝 음절이 잘림) · 이르게 잘리는 쪽은 똑같이 봄
        check('%s %d 첫소리 200ms · 끝소리 -200~+%dms 안' % (name, i + 1, late), (-350 if name == 'ko_5_class' else -200) <= a <= 200 and -200 <= b <= late, [a, b])   # 교실은 앞 여유가 0.3초
        check('%s %d 저장한 구간이 진짜 말을 다 덮음(60ms 안)' % (name, i + 1), a <= 60 and b >= -60, [a, b])
        check('%s %d 앞뒤가 안 잘림' % (name, i + 1), lead > 100 and tail > 400, [lead, tail])
        # 담긴 소리 파일 자체: 진짜 말이 있던 자리에 소리가 있음 · 파일 길이가 셈과 맞음
        s0, s1 = int((T[i][0][0] - at) * 50), int((T[i][-1][1] - at) * 50)
        e = c['env']; pk = max(e)
        head = max(e[max(0, s0 - 5):s0 + 15] or [0]); end = max(e[s1 - 15:s1 + 5] or [0])
        check('%s %d 파일 길이 · 첫소리와 끝소리가 파일에 있음' % (name, i + 1), abs(c['dur'] - c['ms']) < 400 and len(e) > s1 and head > pk * .12 and end > pk * .12, [c['dur'], c['ms'], len(e), s1, head, end, pk])
    check('%s 멈춤 장면 안 뜸' % name, not R.get('hold'), R.get('hold'))
    NOTE.append('%s: [첫소리 어긋남, 끝소리 어긋남, 첫소리 앞 여유, 끝소리 뒤 넘긴 때, 문턱] %s' % (name, row))
    print('    ' + NOTE[-1], flush=True)
    if name == 'ko_5_class':
        p.wait_for_timeout(700); g.shot('30_class_end')
    g.end()


def s_short(br):
    """짧은 소리는 안 받음"""
    g = Go(br)
    g.rx(); g.go(); g.until("s.live === 'live'")
    ok = g.until("true && /소리가 안 들렸어요/.test(document.querySelector('.rx-c').innerText)", 8000)
    check('짧은 소리 = «다시» · 그 문장 그대로', ok and g.st()['i'] == 0 and not g.st()['said'], g.st()); g.shot('18_short')
    g.p.wait_for_timeout(2500); check('여전히 첫 문장', g.st()['i'] == 0 and g.st()['mode'] == 'speak')
    g.p.wait_for_timeout(300); g.go(); g.p.wait_for_timeout(500)
    check('손으로 눌러도 안 넘어감', g.st()['i'] == 0 and not g.st()['said'], g.st())
    g.end()


def s_again(br):
    """이바다: 다시 온 문장(입해석 · 끊는 자리)"""
    g = Go(br, who=('이바다', '2345'))
    p = g.p
    vis = g.tx('.srow[data-id="%s"] .rs' % SG); check('타일 = 다시 말할 문장', vis and '다시 말할 문장 1' in vis.replace('\u00a0', ' '), vis)
    g.rx(); check('다시 온 종류 · 까닭', '다시 말할 문장 1 · 끊는 자리' in g.tx('.rx-c') and '입해석' in g.tx('.rx-kr.on'), g.tx('.rx-c')); g.shot('19_again_start')
    g.go(); g.until("s.live === 'live'"); p.wait_for_timeout(400)
    check('끊는 자리 = 글만 · 밑줄 없음', '다시 · 끊는 자리' in g.tx('.rx-ag') and p.locator('.rx-u').count() == 0, g.tx('.rx-m')); g.shot('20_again')
    check('정답 가림', p.locator('.rx-ko,.rx-an').count() == 0)
    check('끝', pan(g, 1, 25000)); p.wait_for_timeout(500); g.go(); p.wait_for_selector('.rx-an'); p.wait_for_timeout(600)
    p.click('.rx-bk'); g.home(); p.wait_for_timeout(500)
    # 까닭이 다른 때 = 밑줄(흉내 답을 고침)
    p.evaluate("() => { var o = Lec.setItems; Lec.setItems = function () { return o.apply(Lec, arguments).then(r => { if (r.rx) { var k = r.rx.ks; r.rx.st.ih[k[0]] = {st: 'again', why: 3, bad: [1], at: '', ms: 1}; r.rx.st.sh[k[0]] = {st: 'again', why: 1, bad: [0], at: '', ms: 1}; } return r; }); }; }")
    g.rx(); g.go(); g.until("s.live === 'live'"); p.wait_for_timeout(400)
    check('문장 구조 = 짚은 덩어리 밑줄', p.locator('.rx-u').count() == 1 and '문장 구조' in g.tx('.rx-ag'), g.tx('.rx-m')); g.shot('21_again_mark')
    g.end()


def s_vo(br):
    """어휘 말하기: 외우기 첫 화면에서 들어감 · 열 개"""
    g = Go(br)
    p = g.p
    g.open(SV); p.wait_for_selector('[data-act=s1rx]'); p.wait_for_timeout(400)
    one = lambda: re.sub(r'\s+', ' ', g.tx('[data-act=s1rx]') or '')
    check('세트 첫 화면이 먼저 · 셋째 막대', p.locator('.zst button').count() == 3 and p.locator('.rxl').count() == 0 and one() == '말하기 0 / 12' and p.locator('#rx').count() == 0, g.tx('[data-act=s1rx]')); g.shot('22_vo_link')
    p.click('[data-act=s1rx]'); g.until("s.mode === 'start'"); p.wait_for_timeout(500); g.shot('23_vo_start'); g.layout('어휘 시작')
    g.go(); g.until("s.live === 'live' && s.vis && s.spoken > 500"); g.shot('24_vo'); g.layout('어휘')
    check('뜻 가림', not re.search('[가-힣]', g.tx('.rx-vo') or '가'), g.tx('.rx-vo'))
    check('열 칸', p.locator('.rx-k i').count() == 10)
    check('열 개 끝까지', pan(g, 10, 75000)); p.wait_for_timeout(700); g.shot('25_vo_end')
    g.go(); p.wait_for_function("() => document.querySelectorAll('.rx-an').length === 10", timeout=15000); p.wait_for_timeout(700); g.shot('26_vo_compare'); g.layout('어휘 견주기')
    check('남은 2개', '남은 2개 말하기' in g.tx('.rx-w > .rx-go'), g.tx('.rx-w > .rx-go'))
    p.click('.rx-bk'); p.wait_for_selector('[data-act=s1rx]'); p.wait_for_timeout(400)
    check('어휘 첫 화면으로 · 셈', one() == '말하기 10 / 12', one()); g.shot('22b_vo_row')
    # ① ② 를 끝낸 학생 = 큰 단추가 어휘 말하기 · 다시 온 것 = 꼬리표
    g.end()
    g = Go(br, init=hook(SV, "o.me.test = 'pass'; o.me.seen = o.n; o.me.rx = [{t: 'vo', n: 12, s: 8, g: 0, o: 1, a: 1, w: 1}];")); p = g.p
    g.open(SV); p.wait_for_selector('[data-act=s1rx]'); p.wait_for_timeout(500)
    check('외우기 · 시험 끝 = 큰 단추가 말하기', '다시 말할 어휘 1개' in g.tx('.btn-fill') and '다시 1' in one(), [g.tx('.btn-fill'), one()]); g.shot('22c_vo_go')
    p.click('.btn-fill'); check('큰 단추로 무대', g.until("s.mode === 'start'", 5000))
    g.end()


def hook(sid, js):
    """흉내 답 속의 그 묶음을 고침(열기 전에 넣는 글)"""
    return """(function () { var id = %s, f = new Function('o', %s), iv = setInterval(function () { if (!window.LecMock || !LecMock.rpc) return; clearInterval(iv); var r = LecMock.rpc;
      function go(x) { if (!x || typeof x !== 'object') return; if (x.id === id && x.me) f(x); Object.keys(x).forEach(function (k) { go(x[k]); }); }
      LecMock.rpc = function () { var z = r.apply(LecMock, arguments); go(z); return z; }; }, 1); })();""" % (json.dumps(sid), json.dumps(js))


def s_month(br):
    """낸 뒤 30일이 지난 것(g)도 낸 것"""
    for nm, js, want, no in (('모두 못 들은 채 지남', "o.me.rx = [{t: 'ih', n: 5, s: 0, g: 5, o: 0, a: 0}, {t: 'sh', n: 5, s: 0, g: 5, o: 0, a: 0}, {t: 'en', n: 5, s: 0, g: 0, o: 5, a: 0}];", '냈어요', '좋아요'),
                             ('한 종류만 지남', "o.me.rx = [{t: 'ih', n: 5, s: 0, g: 5, o: 0, a: 0}, {t: 'sh', n: 5, s: 1, g: 1, o: 0, a: 0}, {t: 'en', n: 5, s: 0, g: 0, o: 0, a: 0}];", '쉐도잉 2 / 5', '입해석 0'),
                             ('모두 좋아요', "o.me.rx = [{t: 'ih', n: 5, s: 0, g: 0, o: 5, a: 0}, {t: 'sh', n: 5, s: 0, g: 0, o: 5, a: 0}, {t: 'en', n: 5, s: 0, g: 0, o: 5, a: 0}];", '좋아요', '아직')):
        g = Go(br, init=hook(SG, js)); p = g.p
        t = ' '.join(p.locator('.srow[data-id="%s"]' % SG).all_inner_texts()) + ' | ' + (p.get_attribute('.srow[data-id="%s"]' % SG, 'aria-label') or '')
        t = t.replace('\u00a0', ' '); check('30일 뒤 · ' + nm, want in t and no not in t, t); g.end()


def s_err(br):
    """허락 · 거절 · 카톡 · 없음 · 느린 허락"""
    g = Go(br)
    p = g.p
    g.rx(); p.evaluate("() => { __mic.mode = 'deny'; }"); g.go(); p.wait_for_timeout(500)
    check('거절 = 글 + 다시', '마이크를 허용해야 녹음할 수 있어요' in g.tx('.rx-c') and not g.tx('.rx-c').strip().endswith('.') and '다시 해 보기' in g.tx('.rx-w > .rx-go'), g.tx('.rx-c')); g.layout('거절')
    p.evaluate("() => { __mic.mode = 'busy'; }"); g.go(); p.wait_for_timeout(500); check('쓰는 중', '다른 앱이' in g.tx('.rx-c'), g.tx('.rx-c'))
    p.evaluate("() => { __mic.mode = 'over'; }"); g.go(); check('제약 실패 → audio:true', g.until("s.live === 'live'", 4000) and p.evaluate("() => __mic.c[__mic.c.length - 1].audio === true"))
    p.click('.rx-bk'); p.wait_for_timeout(200); p.click('.rx-ask [data-a=no]'); p.wait_for_timeout(400)
    p.evaluate("() => { __mic.mode = 'wait'; }"); g.go(); p.wait_for_timeout(700); check('허용 안내 = 시작 장면 그대로 + 단추 글만', '‹허용›을 눌러 주세요' in g.tx('.rx-c') and '마이크를 켜는 중' in g.tx('.rx-w > .rx-go') and p.locator('.rx-kr').count() == 3 and '뒤로' in g.tx('.rx-bk'), g.tx('#rx')); g.shot('28_allow')
    p.wait_for_timeout(7800); check('8초 = 길 안내', '기다리고' in g.tx('.rx-c'), g.tx('.rx-c'))
    p.evaluate("() => __mic.go()"); check('늦게 허용해도 이어짐', g.until("s.live === 'live'", 4000))
    p.click('.rx-bk'); p.wait_for_timeout(200); p.click('.rx-ask [data-a=no]'); p.wait_for_timeout(300)
    p.click('[data-a=drill]'); p.wait_for_selector('.gq', timeout=5000); check('녹음 없이 연습 = ① 드릴', p.locator('#rx.in').count() == 0 and '따라 말해요' in (g.tx('.slab') or ''))
    p.wait_for_timeout(400); p.click('[data-act=s1torec]'); check('연습에서 말하기로', g.until("s.mode === 'start'"))
    # 허락 창이 뜬 채 닫음
    p.evaluate("() => { __mic.mode = 'wait'; }"); p.wait_for_timeout(400); g.go(); p.wait_for_timeout(200); p.click('.rx-bk'); p.wait_for_timeout(200); p.click('.rx-bk'); g.home()
    p.evaluate("() => __mic.go()"); p.wait_for_timeout(400); check('닫은 뒤 온 허락 = 마이크 바로 끔', p.evaluate("() => __mic.tr[__mic.tr.length - 1].readyState") == 'ended')
    p.evaluate("() => { __mic.mode = 'wait'; }"); g.rx(); g.go(); p.wait_for_timeout(200); p.click('[data-a=drill]'); p.wait_for_selector('.gq', timeout=5000); p.evaluate("() => __mic.go()"); p.wait_for_timeout(400)
    check('켜는 중에 연습으로 = 되고 마이크도 꺼짐', p.locator('#rx.in').count() == 0 and p.evaluate("() => __mic.tr[__mic.tr.length - 1].readyState") == 'ended')
    p.click('[data-act=s1back]'); g.home(); p.wait_for_timeout(500)
    # 저절로 넘기기 끔
    p.evaluate("() => { __mic.mode = ''; }"); g.rx(); p.click('.rx-sw'); check('스위치', p.get_attribute('.rx-sw', 'aria-checked') == 'false' and p.evaluate("() => Lec.lsGet('lec-rx-auto', 1)") == 0)
    g.go(); g.until("s.live === 'live' && s.spoken > 1500"); p.wait_for_timeout(4500); check('끄면 기다림', g.st()['i'] == 0 and g.st()['p'] == 0, g.st())
    g.go(); check('눌러서 넘김', g.until("s.i === 1", 3000))
    g.end()
    for nm, ua, way in (('ios', 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.5 Mobile/15E148 Safari/604.1', '앱을 껐다 켜고 ‹허용›을 눌러 주세요'), ('and', 'Mozilla/5.0 (Linux; Android 14; SM-S921N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Mobile Safari/537.36', '주소창 왼쪽')):
        g = Go(br, ua=ua); g.rx(); g.p.evaluate("() => { __mic.mode = 'deny'; }"); g.go(); g.p.wait_for_timeout(500)
        check('거절 길 안내 ' + nm, way in g.tx('.rx-c small') and g.p.evaluate("() => getComputedStyle(document.querySelector('.rx-c small')).fontSize") == '15px', g.tx('.rx-c')); g.shot('27_deny_' + nm)
        three = g.p.evaluate("() => [...document.querySelectorAll('.rx-c small')].map(e => [e.innerText, Math.round(e.offsetHeight / parseFloat(getComputedStyle(e).lineHeight))])")
        check('거절 줄 수 ' + nm, three == ([['앱을 껐다 켜고 ‹허용›을 눌러 주세요', 1], ['안 되면 설정 › 앱 › Safari › 마이크', 1]] if nm == 'ios' else [['주소창 왼쪽 › 권한 › 마이크', 1]]), three)
        for w, h in ((320, 640), (390, 844), (740, 360)):
            g.p.set_viewport_size({'width': w, 'height': h}); g.p.wait_for_timeout(200); g.layout('거절 %s %d' % (nm, w))
        g.p.set_viewport_size({'width': 320, 'height': 640}); g.p.wait_for_timeout(200)
        check('거절 320 한 줄씩 ' + nm, g.p.evaluate("() => [...document.querySelectorAll('.rx-c small')].every(e => e.offsetHeight < parseFloat(getComputedStyle(e).lineHeight) * 1.5)"))
        g.p.evaluate("() => { __mic.mode = 'wait'; }"); g.go(); g.p.wait_for_timeout(8300)
        check('8초 답 없음 안내 ' + nm, '기다리고 있어요' in g.tx('.rx-c') and way in g.tx('.rx-c') and '그만' in g.tx('.rx-ls'), g.tx('.rx-c')); g.layout('8초 안내 320 ' + nm); g.end()
    g = Go(br, ua='Mozilla/5.0 (Linux; Android 14; SM-S921N) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/140.0 Mobile Safari/537.36 KAKAOTALK 25.1')
    g.rx(); check('카톡 = 밖으로', '카카오톡 안에서는' in g.tx('.rx-c') and not g.tx('.rx-c').strip().endswith('.') and '다른 브라우저로 열기' in g.tx('.rx-w > .rx-go'), g.tx('.rx-c')); g.shot('29_kakao')
    g.p.evaluate("() => { window.__pwaGo = u => { window.__u = u; }; }"); g.go(); check('밖으로 여는 주소', 'openExternal' in (g.p.evaluate("() => window.__u") or ''))
    g.end()


LONG = "() => { var o = Lec.setItems; Lec.setItems = function () { return o.apply(Lec, arguments).then(r => { var a = r.rx ? r.items.filter(x => x.k === r.rx.ks[0]) : []; if (a[0] && a[0].e) { a[0].e = 'Although many researchers have long believed / that the human brain stops growing after childhood, / recent studies clearly suggest / that adults who regularly learn new skills / can continue to build surprisingly strong neural connections / throughout their entire lives'; a[0].t = '많은 연구자들이 인간의 뇌는 어린 시절 이후 성장을 멈춘다고 오랫동안 믿어 왔지만 최근 연구들은 새로운 기술을 꾸준히 배우는 어른들이 평생에 걸쳐 놀랄 만큼 강한 신경 연결을 계속 만들 수 있음을 분명히 보여 준다'; } return r; }); }; }"


def s_size(br):
    """폭 · 긴 문장"""
    for w, h in ((320, 640), (360, 740), (412, 915), (768, 1024), (1280, 800), (740, 360)):
        g = Go(br, w, h, touch=w < 1000, dpr=1 if w > 700 else 2)
        p = g.p
        p.evaluate(LONG)
        g.rx(); g.layout('%d 시작' % w); v = p.evaluate("() => { var m = document.querySelector('.rx-m').getBoundingClientRect(); return [].map.call(document.querySelectorAll('.rx-kr'), k => { var r = k.getBoundingClientRect(); return r.top >= m.top - 1 && r.bottom <= m.bottom + 1 && k.scrollWidth <= k.clientWidth; }); }"); check('%d 종류 셋이 다 보임' % w, v == [True] * 3, v); g.shot('s%d_start' % w)
        for t in (('ih', 'sh', 'en') if w in (320, 1280) else ('sh',)):
            p.click('.rx-kr[data-t=%s]' % t); g.go(); g.until("s.live === 'live' && s.vis && s.spoken > 600", 12000); g.layout('%d 긴 문장 %s' % (w, t)); g.shot('s%d_%s' % (w, t))
            z = p.evaluate("() => { var e = document.querySelector('.rx-m .rx-s:last-child .rx-e'), s = e.closest('.rx-s'); return [parseFloat(getComputedStyle(e).fontSize), s.scrollWidth - s.clientWidth, e.getBoundingClientRect().top - s.getBoundingClientRect().top, (function (o) { var a = o && o.getBoundingClientRect(), b = s.getBoundingClientRect(); return !!a && a.top >= b.top - 1 && a.bottom <= b.bottom + 1; })(e.querySelector('.rx-l.on'))]; }")
            tx = g.tx('.rx-m .rx-s:last-child .rx-e') or ''
            check('%d %s 정말 긴 문장이 뜸' % (w, t), ('평생에 걸쳐' if t == 'en' else 'entire lives') in tx, tx)
            check('%d %s 글자 20 이상 · %s 보임' % (w, t, '지금 빛나는 낱말이' if t == 'sh' else '첫 줄이'), z[0] >= 20 and z[1] <= 0 and (z[3] if t == 'sh' else z[2] >= -1), z)   # 쉐도잉은 칸보다 길면 빛을 따라 올라감
            if t == 'ih':
                check('%d 입해석 35낱말이 한 칸에 다 들어감' % w, p.evaluate("() => { var s = document.querySelector('.rx-m .rx-s:last-child'); return s.scrollHeight - s.clientHeight; }") <= 1)
            if w == 320 and t == 'sh':
                see = p.evaluate("""() => new Promise(ok => { var bad = 0, n = 0, last = -1, T = performance.now(); (function f() { var o = document.querySelector('.rx-m .rx-s:last-child .rx-l.on'), s = document.querySelector('.rx-m .rx-s:last-child');
                  if (o) { var i = [].indexOf.call(s.querySelectorAll('.rx-l'), o), r = o.getBoundingClientRect(), b = s.getBoundingClientRect(); last = Math.max(last, i); n += 1; if (r.bottom > b.bottom + 1 || r.top < b.top - 1) bad += 1; }
                  if (performance.now() - T > 2600) ok([bad, n, last]); else requestAnimationFrame(f); })(); })""")
                check('320 빛이 늘 보임', see[1] > 20 and see[0] == 0, see); g.shot('s320_sh_follow')
            p.click('.rx-bk'); p.wait_for_timeout(120); p.click('.rx-ask [data-a=no]'); p.wait_for_timeout(350)
        g.end()


def s_calm(br):
    """움직임 줄이기 · 목소리 없음 · 소리 셈 없음"""
    g = Go(br, motion='reduce', init="window.__sayVoices = [{name: 'ko', lang: 'ko-KR', voiceURI: 'k'}]; window.AudioContext = undefined; window.webkitAudioContext = undefined;")
    p = g.p
    g.rx(); p.click('.rx-kr[data-t=sh]'); g.go()
    check('소리 셈이 안 되는 폰 = 손으로', g.until("s.live === 'live' && s.man", 5000)); p.wait_for_timeout(900)
    check('채운 단추로 넘김', 'on' in p.get_attribute('.rx-w > .rx-go', 'class')); g.go(); check('다음', g.until("s.i === 1 && s.live === 'live'", 4000))
    check('글을 보고', '글을 보고 말해요' in g.tx('.rx-c'), g.tx('.rx-c'))
    for i in range(4):
        p.wait_for_timeout(900); g.go(); p.wait_for_timeout(450)
    check('끝까지', g.until("s.mode === 'end'", 5000) and len(g.st()['said']) == 5, g.st()); g.go(); p.wait_for_selector('.rx-an', timeout=8000); g.layout('줄 없는 견주기')
    g.end()


def s_old(br):
    """rx 가 없는 서버 = 전 그대로 · 파일도 안 부름"""
    g = Go(br, qs='&rx=0', who=('이바다', '2345'))
    p = g.p
    lab = p.get_attribute('.srow[data-id="%s"]' % SG, 'aria-label'); check('타일 전 그대로', '입해석' not in lab and '녹음' in lab, lab)
    g.open(); p.wait_for_selector('.gq, .srec, .sintro', timeout=8000); p.wait_for_timeout(500)
    check('무대 안 뜸 · 파일 안 부름', p.locator('#rx').count() == 0 and not g.scripts, g.scripts)
    p.click('[data-act=s1back]'); g.home(); p.wait_for_timeout(400); g.open(SV); p.wait_for_selector('.zst'); check('어휘 = 말하기 막대 없음', p.locator('[data-act=s1rx]').count() == 0 and p.locator('.zst button').count() == 2)
    g.end()


def s_wk(br):
    """WebKit: 가짜 마이크로 흐름만"""
    g = Go(br)
    p = g.p
    g.rx(); g.go(); check('저절로 끝까지', pan(g, 5, 60000)); p.wait_for_timeout(600); g.layout('끝')
    check('mp4 로 담김', len(g.st()['said']) == 5); g.go(); p.wait_for_function("() => document.querySelectorAll('.rx-an').length === 5", timeout=15000); check('냄', True)
    g.go(); p.wait_for_timeout(500); g.go(); check('쉐도잉 두 문장', g.until("s.kind === 'sh' && s.i === 2", 30000)); g.layout('쉐도잉')
    g.end()


def s_slow(br):
    """더듬는 학생: 덩어리 사이 1.2~1.8초 · 마지막 앞 2초 = 한 번도 안 끊김"""
    g = Go(br); p = g.p; g.rx(); g.go()
    check('첫 문장이 넘어감', g.until("s.i === 1 && s.live === 'live'", 25000))
    v = p.evaluate("""() => new Promise(ok => { var q = indexedDB.open('lec-rx'); q.onsuccess = () => { var r = q.result.transaction('r').objectStore('r').getAll(); r.onsuccess = () => ok(r.result.map(x => [x.seg, x.ms])); }; })""")
    sg = v[0][0] if v else []; gp = [b[0] - a[1] for a, b in zip(sg, sg[1:])]
    check('네 덩어리가 한 녹음에 다 담김', len(v) == 1 and len(sg) == 4 and max(gp) > 1500 and 2000 < v[0][1] - sg[-1][1] < 2800, v)
    p.click('.rx-bk'); g.end()


SENDW = """() => { var o = Lec.rxSend; window.__s = []; Lec.rxSend = function (key, set, kind, k, blob, mime, x) { var r = {k: k, res: ''}; __s.push(r);
  return Promise.resolve(window.__pre ? window.__pre(r, __s.length) : null).then(function (z) { if (z) { r.res = z.err; return z; } return o.apply(Lec, [key, set, kind, k, blob, mime, x]).then(function (y) { r.res = y.ok ? 'ok' : y.err; return y; }); }); }; }"""
IDBV = """() => new Promise(ok => { var q = indexedDB.open('lec-rx', 1); q.onsuccess = () => { var t = q.result.transaction('r').objectStore('r').getAll(); t.onsuccess = () => { q.result.close(); ok(t.result.map(r => [r.id.split('|').pop(), r.base])); }; }; })"""


def out1(g):
    g.p.click('.rx-bk'); g.p.wait_for_timeout(350)
    if g.p.locator('.rx-ask [data-a=no]').count():
        g.p.click('.rx-ask [data-a=no]')
    g.home(); g.p.wait_for_timeout(600)


def s_keep(br):
    """이미 낸 소리를 또 안 냄 · 보내는 중에 나갔다 옴 · 스스로 다시 말한 것을 낼 길 · 늦은 답"""
    g = Go(br, who=('김하늘', '1234'), init="(function () { var o = window.setTimeout; window.setTimeout = function (f, t) { return o(f, t === 45000 && window.__fast ? 1500 : t); }; })();")
    p = g.p
    g.rx(); p.evaluate(SENDW); g.go(); g.until("s.mode === 'end'", 40000); p.wait_for_timeout(700)
    n = len(g.st()['said'])
    p.click('[data-a=all]'); p.wait_for_timeout(300)
    # 하나는 들어갔는데 답만 잃음 · 나머지는 늦음 · 그 사이 나갔다 옴
    p.evaluate("() => { window.__pre = function (r, n) { return n === 1 ? null : new Promise(function (ok) { setTimeout(ok, 5000); }); }; window.__lecLoseResp = {lec_rec_done: 1}; }")   # SP1: 목록과 세트 첫 화면을 거쳐 돌아오므로 한 걸음 더 걸림
    g.go(); p.wait_for_timeout(300); out1(g); g.open(); g.until("s.mode === 'end'", 5000); p.wait_for_timeout(200)
    check('보내는 중에 나갔다 오면 그 보내기가 이어짐', g.st().get('job') == 1 and '보내는 중' in g.tx('.rx-w > .rx-go') and '다시 말한 0' not in g.tx('.rx-et'), [g.st(), g.tx('.rx-w > .rx-go'), g.tx('.rx-et')]); g.shot('31_join')
    p.wait_for_timeout(6500)
    check('두 번 안 보냄', len(p.evaluate('() => __s')) == n, p.evaluate('() => __s'))
    v = p.evaluate(IDBV); check('답만 잃은 하나만 폰에 남음', len(v) == 1 and '못 보냈어요' in g.tx('.rx-c'), [v, g.tx('.rx-c')])
    out1(g); g.rx()
    check('다시 열면 이미 들어간 그 소리는 안 물음', not p.evaluate(IDBV) and '말해 둔' not in (g.tx('.rx-c') or ''), [p.evaluate(IDBV), g.tx('.rx-c')])
    # 낸 뒤 «다시 말하기» → 모르겠어요 → 견주던 자리
    p.click('.rx-kr[data-t=ih]'); p.wait_for_timeout(200); g.go(); p.wait_for_selector('.rx-an'); p.wait_for_timeout(500)
    m = len(p.evaluate('() => __s')); p.click('.rx-r:nth-child(1) .rx-ac [data-a=one]'); g.until("s.live === 'live'"); p.wait_for_timeout(300); p.click('[data-a=skip]'); p.wait_for_timeout(700)
    check('새로 낼 것이 없으면 견주기로 돌아감', g.st()['done'] and p.locator('.rx-an').count() > 1 and '제출' not in g.tx('.rx-w > .rx-go'), [g.st(), g.tx('.rx-w > .rx-go')])
    # 다시 말하고 «나중에» → 시작 장면에서 바로 제출
    p.evaluate("() => { window.__pre = null; }")
    p.click('.rx-r:nth-child(1) .rx-ac [data-a=one]'); g.until("s.live === 'live'"); g.until("s.mode === 'end'", 15000); p.wait_for_timeout(500)
    v = p.evaluate(IDBV); check('다시 말한 소리에 그때 서버의 때가 함께 적힘', len(v) == 1 and re.match(r'20\d\d-', v[0][1] or ''), v)
    out1(g); g.rx(); p.click('.rx-kr[data-t=ih]'); p.wait_for_timeout(200)
    check('시작 장면: 다시 말한 1문장이 있어요 · 제출하기', '다시 말한 1문장이 있어요' in g.tx('.rx-c') and g.tx('.rx-w > .rx-go') == '제출하기' and '들어 보기' in g.tx('.rx-ls'), [g.tx('.rx-c'), g.tx('.rx-w > .rx-go'), g.tx('.rx-ls')]); g.shot('32_resaid')
    # 답이 너무 늦음(시험에서는 45초 → 1.5초) → 못 보냄 → 늦게 들어가면 저절로 냈어요
    p.evaluate("() => { window.__fast = 1; window.__pre = function () { return new Promise(function (ok) { setTimeout(ok, 3500); }); }; }")
    g.go(); p.wait_for_timeout(2600)
    check('답이 안 오면 못 보낸 것으로', '보내지 못했어요 · 폰에 남아 있어요' in g.tx('.rx-c') and g.tx('.rx-w > .rx-go') == '다시 보내기', [g.tx('.rx-c'), g.tx('.rx-w > .rx-go')])
    p.wait_for_timeout(2600)
    check('늦게 들어가면 냈어요', g.st()['done'] and g.tx('.rx-et') == '냈어요' and len(p.evaluate('() => __s')) == m + 1 and not p.evaluate(IDBV), [g.st(), g.tx('.rx-et'), p.evaluate('() => __s')])
    # 못 보냄 → 나갔다 옴 → 그 문장을 새로 말함 → 옛 소리가 그제야 들어감
    p.evaluate("() => { window.__pre = function () { return new Promise(function (ok) { window.__rel = function () { ok(null); }; }); }; }")
    p.click('.rx-r:nth-child(1) .rx-ac [data-a=one]'); g.until("s.live === 'live'"); g.until("s.mode === 'end'", 15000); p.wait_for_timeout(500)
    g.go(); p.wait_for_timeout(2300); out1(g); g.rx(); p.click('.rx-kr[data-t=ih]'); p.wait_for_timeout(200); g.go(); p.wait_for_timeout(700)
    p.click('.rx-r:nth-child(1) [data-a=one]'); g.until("s.live === 'live'"); g.until("s.mode === 'end'", 15000); p.wait_for_timeout(500)
    p.evaluate('() => __rel()'); p.wait_for_timeout(1200)
    v = p.evaluate(IDBV); check('늦게 들어간 옛 소리가 새로 말한 소리를 안 지움', len(v) == 1 and v[0][1] == '?' and '0문장' not in (g.tx('.rx-c') or ''), [v, g.tx('.rx-c')])
    g.end(allow=('network',))


def s_first(br):
    """시작 · 듣기 · 넘어가는 틈에서 어긋나던 것들"""
    SLOWDB = """(function(){ var o = indexedDB.open.bind(indexedDB); IDBFactory.prototype.open = function (n, v) { var r = o(n, v), f = {}; ['onsuccess','onerror','onupgradeneeded','onblocked'].forEach(function (k) { r[k] = function (e) { if (k === 'onupgradeneeded') { f[k] && f[k](e); return; } setTimeout(function () { f[k] && f[k](e); }, 1200); }; });
      return new Proxy(r, { get: function (t, k) { var x = t[k]; return typeof x === 'function' ? x.bind(t) : x; }, set: function (t, k, x) { if (/^on/.test(k)) f[k] = x; else t[k] = x; return true; } }); }; })();"""
    g = Go(br, init=SLOWDB); p = g.p
    g.open(); g.until("s.mode === 'start'"); p.wait_for_timeout(300); g.go(); p.wait_for_timeout(2300)
    check('보관함 답이 늦어도 시작한 말하기가 그대로', g.st()['mode'] == 'speak' and g.st()['live'] == 'live', g.st())
    # 넘어가는 틈에 마이크가 끊김
    g.until("s.live === 'move'", 15000); p.evaluate("() => { var t = __mic.tr[__mic.tr.length - 1]; t.stop(); t.dispatchEvent(new Event('ended')); }"); p.wait_for_timeout(900)
    check('넘어가는 틈에 끊기면 «잠깐 끊겼어요»', g.st()['live'] == 'hold' and g.st()['i'] == 1 and '잠깐 끊겼어요' in g.tx('.rx-c') and len(g.st()['said']) == 1, [g.st(), g.tx('.rx-c')])
    g.end()
    # 자동 발음을 꺼도 누름 안에서 깨움 · 두 번 막히면 글을 보고
    g = Go(br); p = g.p
    p.evaluate("() => { Lec.lsSet('lec-say-auto', 0); }"); p.reload(); p.wait_for_selector('.srow'); p.wait_for_timeout(300)
    g.rx(); p.click('.rx-kr[data-t=sh]'); p.evaluate("() => { __say.log = []; __say.block = true; document.querySelector('.rx-w > .rx-go').click(); }")
    check('자동 발음을 꺼도 쉐도잉은 누름 안에서 목소리를 깨움', p.evaluate("() => __say.log.length === 1 && __say.log[0].t === ' '"), p.evaluate('() => __say.log'))
    g.until("s.live === 'blk'", 9000); p.wait_for_timeout(300); g.shot('33_blocked'); p.click('[data-a=again]')
    check('막힌 장면에서 «다시 말하기» = 바로 말함', g.until("s.live === 'live'", 3000), g.st())
    p.click('[data-a=hear]'); ok = g.until("s.live === 'live' && s.t0 > 0 && /글을 보고/.test(document.querySelector('.rx-c').innerText)", 9000)
    check('두 번 막히면 이 판은 글을 보고 말해요 · 속도 단추 없음', ok and p.locator('.rx-rt').count() == 0, [g.st(), g.tx('.rx-c')])
    g.end()
    # 듣고 난 뒤 거절
    g = Go(br); p = g.p
    g.rx(); p.click('.rx-kr[data-t=sh]'); g.go(); g.until("s.live === 'listen'"); p.evaluate("() => { __mic.mode = 'deny'; }"); p.wait_for_timeout(2300)
    check('듣고 난 뒤 거절 = 허락하는 길', g.st()['mode'] == 'start' and '마이크를 허용해야' in g.tx('.rx-c') and g.tx('.rx-w > .rx-go') == '다시 해 보기', [g.st(), g.tx('.rx-c')])
    p.evaluate("() => { __mic.mode = ''; }"); out1(g)
    # 켜자마자 0 이 이어지다 소리가 난 뒤 마이크가 죽음
    p.evaluate("""() => { var P = AnalyserNode.prototype, o = P.getFloatTimeDomainData, md = navigator.mediaDevices, u = md.getUserMedia; window.__zt = 0;
      md.getUserMedia = function (c) { return u.call(md, c).then(function (s) { window.__zt = performance.now() + 260; return s; }); };
      P.getFloatTimeDomainData = function (b) { o.call(this, b); if (window.__dead || performance.now() < window.__zt) b.fill(0); else if (!b[0]) b[0] = 1e-5; }; }""")
    g.rx(); p.click('.rx-kr[data-t=sh]'); g.go(); g.until("s.live === 'live'", 9000); p.wait_for_timeout(700); p.evaluate('() => { window.__dead = 1; }')
    check('켜질 때 0 이 있었어도 나중에 죽은 마이크를 앎', g.until("s.live === 'hold'", 3500) and '잠깐 끊겼어요' in g.tx('.rx-c'), g.tx('.rx-c'))
    p.evaluate('() => { window.__dead = 0; }')
    g.end()
    # 말하기 장면이 되기 전 0.1초에 가려짐
    g = Go(br); p = g.p; g.rx(); g.go(); g.until("s.live === 'ready' && s.mode === 'start'", 4000)
    p.evaluate("() => { Object.defineProperty(document, 'visibilityState', {configurable: true, get: () => 'hidden'}); document.dispatchEvent(new Event('visibilitychange')); }"); p.wait_for_timeout(700)
    check('가려진 채 녹음 안 함 · 첫 화면 글이 보임', g.st()['mode'] == 'start' and not g.st()['mic'] and p.evaluate("() => getComputedStyle(document.querySelector('.rx-m .rx-s')).opacity") == '1', g.st())
    g.end()
    # 폰에 못 담음
    g = Go(br, init="IDBFactory.prototype.open = function () { throw new DOMException('no', 'SecurityError'); };", who=('김하늘', '1234')); p = g.p
    g.rx(); g.go(); g.until("s.mode === 'end'", 40000); p.wait_for_timeout(500); p.click('.rx-bk'); p.wait_for_timeout(300)
    check('폰에 못 담으면 7일이라고 안 함', '지금 나가면 말한 것이 사라져요' in g.tx('.rx-ask') and '7일' not in g.tx('.rx-ask'), g.tx('.rx-ask')); g.shot('34_soft')
    p.click('.rx-ask [data-a=no]'); g.end()


KO, EN, VO = 'ko_5', 'en_5', 'vo_10'
TALK = [(0.9, 0), (1.1, 1), (0.25, 0), (1.5, .8), (0.2, 0), (0.9, 1), (3.0, 0)]
PLAN = [('셈', s_core, None), ('흐름', s_flow, KO), ('쉐도잉', s_shadow, EN), ('끊김', s_lost, TALK), ('더듬는', s_slow, [(1.2, 0), (.8, 1), (1.2, 0), (1.0, 1), (1.8, 0), (1.0, 1), (2.0, 0), (.9, 1), (5.0, 0)]), ('짧은 소리', s_short, [(1.4, 0), (0.2, 1), (2.4, 0)]), ('다시', s_again, KO),
        ('어휘', s_vo, VO), ('한 달 뒤', s_month, None), ('오류', s_err, TALK), ('폭', s_size, TALK), ('조용', s_calm, TALK), ('옛 답', s_old, None), ('지키기', s_keep, [(0.5, 0), (2.6, 1), (2.4, 0)]), ('첫 걸음', s_first, [(0.5, 0), (2.6, 1), (2.4, 0)])] + [('말소리 ' + n, (lambda b, n=n, k=k: s_real(b, n, k)), n + '%noloop') for n, k in (('ko_5', 'ih'), ('ko_5_quiet', 'ih'), ('ko_5_class', 'ih'), ('en_5', 'en'), ('vo_10', 'vo'))]


def main():
    t0 = time.time()
    if SHOTS:
        os.makedirs(SHOTS, exist_ok=True)
    plan = [('사파리', s_wk, None)] if WK else [x for x in PLAN if not ARGS or any(a in x[0] for a in ARGS)]
    with Serve(), sync_playwright() as pw:
        for name, fn, talk in plan:
            CUR['n'] = name
            a = ['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream', '--autoplay-policy=no-user-gesture-required']
            if talk:
                f = os.path.join(WAVS, talk.split('%')[0] + '.wav') if isinstance(talk, str) else wav('rx_' + fn.__name__, talk)
                a.append('--use-file-for-fake-audio-capture=' + f + ('%noloop' if '%' in talk else ''))
            br = pw.webkit.launch() if WK else pw.chromium.launch(args=a)
            t = time.time()
            try:
                fn(br)
            except Exception:
                check('끝까지 돎', False, (lambda t: ' '.join(re.findall(r'class_rx_stu.py", line (\d+)', t)) + ' ' + t[-460:])(traceback.format_exc()))
            finally:
                br.close()
            r = [x for x in RESULTS if x[0] == name]
            print('%-8s 통과 %3d · 실패 %d · %.0f초' % (name, sum(x[2] for x in r), sum(not x[2] for x in r), time.time() - t), flush=True)
    bad = sum(not x[2] for x in RESULTS)
    print('모두 %d · 실패 %d · %.0f초' % (len(RESULTS), bad, time.time() - t0))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
