# -*- coding: utf-8 -*-
# RX1 선생님 화면 «말하기 녹음 듣기 · 고르기» 시험(Playwright · Chromium · 흉내 서버 ?demo=1)
# 실행: python _check/class_rx_tea.py [calc media listen few edge voc put box table old hold wire post shots]   (안 쓰면 모두)
#   HIS_CLASS_PORT · HIS_CLASS_OUT = class_serve 와 같음 · 그림 = HIS_RX_SHOTS 폴더(없으면 OUT)의 tea_*.png
# 보는 것: calc 셈(구간 · 차례 · 골라 듣기 · 저장할 줄 · 글쇠) · media 진짜 MediaRecorder 파일(길이 모름)에서 자리 옮기기 · 빈틈 건너뛰기 ·
#   listen 열면 바로 재생 → 숫자 · Enter · Z · 끝 요약(마우스 0) · edge 못 받음 · 저장 실패 · 늦은 답 · 그 사이 새로 낸 녹음 · 닫기 ·
#   put 붙여 넣기 칩 · 저장 · 고치기 · 복사 · 다음 세트 · 공지 글 · box 보관함 «반에 올리기» · table 결과 표 · old 옛 서버(rx=0) 그대로 ·
#   hold 잇달아 누름 · 늦은 숫자 · 바깥에서 멈춤 · 이어 듣기 · wire 저장이 끊기거나 늦거나 많을 때 · post 종류 저장 실패 · 보관함 답 못 받음 · 첫 값
import sys, os, json, time, traceback
from playwright.sync_api import sync_playwright

sys.dont_write_bytecode = True
from class_serve import Serve, ORIGIN, OUT, out

sys.stdout.reconfigure(encoding='utf-8')
BASE = ORIGIN + '/class-admin.html'
SHOTS = os.environ.get('HIS_RX_SHOTS') or OUT
ONLY = [a for a in sys.argv[1:]]
SV = '5e710000-0000-4000-8000-000000000001'
SG = '5e710000-0000-4000-8000-000000000002'
T_SV, T_SG = '고1 11월 모의 18~24번', '11월 주요 구문'
RES = []

SPY = r"""
(function () {
  var v;
  window.__rpc = []; window.__url = []; window.__fail = {}; window.__play = [];
  var P = HTMLMediaElement.prototype.play;
  HTMLMediaElement.prototype.play = function () { window.__play.push(Date.now()); return P.apply(this, arguments); };
  Object.defineProperty(window, 'LecMock', { configurable: true, get: function () { return v; }, set: function (x) {
    v = x;
    setTimeout(hook, 0); hook();
    function hook() {
      var st = x && x.staff, f, g;
      if (st && st.rpc && !st.__spy) {
        f = st.rpc; st.__spy = 1;
        st.rpc = function (fn, args) {
          var m = window.__fail[fn], a = arguments, me = this, k;
          window.__rpc.push({ fn: fn, args: JSON.parse(JSON.stringify(args || {})) });
          if (m && m.length) {
            k = m.shift();
            if (k === 'net') return Promise.reject(new TypeError('Failed to fetch'));
            if (k === 'gate') return new Promise(function (ok) { (window.__gate = window.__gate || []).push(ok); }).then(function () { return f.apply(me, a); });
            if (k === 'lost') return Promise.resolve(f.apply(me, a)).then(function () { throw new TypeError('Failed to fetch'); });
            if (typeof k === 'number') return new Promise(function (ok) { setTimeout(ok, k); }).then(function () { return f.apply(me, a); });
          }
          return f.apply(me, a);
        };
      }
      if (st && st.recUrl && !st.__uspy) {
        g = st.recUrl; st.__uspy = 1;
        st.recUrl = function (p) {
          var bad = window.__badUrl && window.__badUrl(p);
          window.__url.push(p);
          if (bad === 'fail') return Promise.reject(new Error('404'));
          if (bad > 0) return new Promise(function (ok) { setTimeout(ok, bad); }).then(function () { return g(p); });
          return g(p);
        };
      }
    }
  } });
})();
"""


def check(tag, name, cond, detail=''):
    ok = bool(cond)
    RES.append((ok, tag, name, str(detail)[:500]))
    if not ok:
        print('FAIL [%s] %s :: %s' % (tag, name, str(detail)[:500]))
    return ok


def wait(page, js, arg=None, ms=8000):
    try:
        page.wait_for_function(js, arg=arg, timeout=ms)
        return True
    except Exception:
        return False


def goto(page, q=''):
    page.goto(BASE + '?demo=1' + q)
    page.wait_for_selector('nav.tabs', timeout=20000)
    page.evaluate("() => { LecMock.reset(); localStorage.removeItem('lec-rxt-rate'); localStorage.removeItem('lec-rxt-few'); localStorage.removeItem('lec-rxt-skip'); localStorage.removeItem('lec-rx-kinds'); localStorage.removeItem('lec-rx-miss');"
                  " var rm = function () { try { sessionStorage.removeItem('his-cla-draft'); sessionStorage.removeItem('his-cla-pvback'); } catch (e) {} }; window.addEventListener('pagehide', rm); document.addEventListener('visibilitychange', function () { if (document.hidden) rm(); }); }")
    page.goto(BASE + '?demo=1' + q)
    page.wait_for_selector('nav.tabs', timeout=20000)


def tab(page):
    page.click('nav.tabs [data-act=tab][data-v=set]')
    wait(page, "() => document.querySelectorAll('.sx-it').length > 0 && !!document.querySelector('.sxt')")


def pick(page, title):
    page.click('.sx-it:has-text("%s")' % title)
    return wait(page, "t => { var h = document.querySelector('.sx-r .sx-tt h2'); return !!h && h.textContent === t && !!document.querySelector('.sxt'); }", title)


def listen(page, title):
    tab(page)
    pick(page, title)
    page.click('[data-act=sxRec]')
    return wait(page, "() => !!document.querySelector('#sd.rxt .rxt-l.cur') || !!document.querySelector('.rxt-end')")


def one(page, sel):
    return page.evaluate("s => { var e = document.querySelector(s); return e ? e.innerText.replace(/\\s+/g, ' ').trim() : null; }", sel)


def alls(page, sel):
    return page.evaluate("s => Array.from(document.querySelectorAll(s)).map(function (e) { return e.innerText.replace(/\\s+/g, ' ').trim(); })", sel)


def rpc(page, fn):
    return page.evaluate("f => window.__rpc.filter(function (x) { return x.fn === f; }).map(function (x) { return x.args; })", fn)


def name(page):
    return one(page, '.rxt-mh h3')


def cur(page):
    return page.evaluate("() => { var e = document.querySelector('.rxt-l.cur'); return e ? +e.getAttribute('data-i') : -1; }")


def playing(page, ms=6000):
    return wait(page, "() => /^멈춤/.test((document.querySelector('[data-rx=sp]') || {}).textContent || '') && (function () { var z = document.querySelector('.rxt-l.cur .z'); return !!z && !/inset\\(0px 100(\\.00)?% 0px 0px\\)|inset\\(0 100(\\.00)?% 0 0\\)/.test(z.style.clipPath); })()", None, ms)


def db(page, fn, args):
    return page.evaluate("a => LecMock.staff.rpc(a[0], a[1]).then(function (r) { return r.data || r; })", [fn, args])


def rec(page, sid, t, i, sid_set=SG):
    r = db(page, 'lec_rx_staff', {'p_set': sid_set})
    for x in r['rows']:
        if x['sid'] == sid:
            return [y for y in x['r'] if y['t'] == t][i]
    return None


# ---------------------------------------------------------------- 셈
def t_calc(page, tag):
    C = lambda n, c, d='': check(tag, n, c, d)
    goto(page)
    page.add_script_tag(url=ORIGIN + '/class-rec-t.js')
    r = page.evaluate(r"""() => {
      var T = window.LecRecT, L = window.Lec, o = {}, st, i;
      o.pl = T.plan([[1400, 2000], [2500, 3000], [5000, 6000]], 7000);
      o.at = [T.planAt(o.pl, 0), T.planAt(o.pl, 1500), T.planAt(o.pl, 3500), T.planAt(o.pl, 6900)];
      o.nul = [T.plan(null, 5000), T.plan([], 5000), T.plan([['x', 3]], 5000), T.plan([[900, 900]], 5000)];
      o.edge = T.plan([[50, 900]], 1000);
      o.len = [T.planLen(o.pl, 7000), T.planLen(null, 7000)];
      o.est = [L.rxEst('ih', { t: '그는 / 갔다.' }), L.rxEst('sh', { e: 'He went / to school.' }), L.rxEst('vo', { m: '떠나다, 가다' })];
      function row(id, t, k, mark, more) { var r = { id: id, t: t, k: k, path: 'p' + id, mime: 'audio/webm', ms: 4000, mark: mark || '', why: 0, bad: [], seg: [[500, 3500]], wv: '' }, q; for (q in more || {}) r[q] = more[q]; return r; }
      var items = [1, 2, 3, 4, 5, 6, 7].map(function (n) { return { k: 'k' + n, no: n, e: 'I like / the tall tree.', t: '나는 / 큰 나무를 좋아한다.' }; });
      var d = { items: items, ks: [], rows: [
        { sid: 'a', sname: '가', r: [row('1', 'ih', 'k1', 'ok')] },
        { sid: 'b', sname: '나', r: [row('2', 'sh', 'k2', ''), row('3', 'ih', 'k2', ''), row('4', 'ih', 'k1', '')] },
        { sid: 'c', sname: '다', r: [row('5', 'ih', 'k1', 'again', { why: 2, bad: [1] })] },
        { sid: 'd', sname: '라', r: items.map(function (x, j) { return row('d' + j, 'ih', x.k, '', j === 5 ? { seg: [[500, 900]] } : (j === 1 ? { was: 'again' } : {})); }) },
        { sid: 'e', sname: '마', r: [] }] };
      var sts = T.build(d, { '#d': '라라' });
      o.order = sts.map(function (s) { return s.name; });
      o.lines = sts[0].lines.map(function (l) { return l.kind + l.k; });
      var D = sts[1];
      o.q = [T.queue(D, false), T.queue(D, true), D.lines.map(function (l) { return l.sh; })];
      var E = T.build({ items: items, rows: [{ sid: 'z', sname: 'z', r: items.map(function (x, j) { return row('z' + j, 'sh', x.k, ''); }) }] }, {})[0];
      o.few = T.queue(E, true);
      E.lines[0].bad = true; E.lines[1].fl = true; E.lines[1].why = 3; E.lines[2].live = false; E.lines[3].mk = 'ok';
      o.all = T.rowsOf(E, true).map(function (x) { return x.id + x.m + x.w; });
      o.part = T.rowsOf(E, false).map(function (x) { return x.id + x.m + x.w; });
      st = sts[2]; st.lines[0].fl = false;
      o.un = T.rowsOf(st, false).map(function (x) { return x.id + x.m; });
      st.lines[0].fl = true; st.lines[0].b = [1]; o.same = T.rowsOf(st, true).length; st.lines[0].b = [0]; o.diff = T.rowsOf(st, true).length;
      o.worst = T.worst(sts, 5).map(function (x) { return [x.kind, x.no, x.n, x.why, x.who.join()]; });
      function K(k, c, m) { var e = { key: k, code: c }, q; for (q in m || {}) e[q] = m[q]; return T.keyOf(e); }
      o.key = [K(' ', 'Space'), K('ArrowLeft', ''), K('Enter', 'Enter'), K('ㅋ', 'KeyZ'), K('3', 'Numpad3'), K('@', 'Digit2', { shiftKey: true }), K('Enter', 'Enter', { ctrlKey: true }), K('5', 'Digit5'), K('a', 'KeyA')];
      o.todo = [L.rxTodo('gu', [{ rx: ['ih', 'sh'], rxn: 5 }], function () { return '을'; }), L.rxTodo('gu', [{ rx: ['ih'], rxn: 0 }], function () { return '을'; }), L.rxTodo('gu', [{ rx: [], rxn: 5 }], String),
        L.rxTodo('voc', [{ rx: ['vo'], rxn: 20 }], String), L.rxTodo('gu', [{ rx: ['ih'], rxn: 5 }, { rx: [], rxn: 0 }], String)];
      var it = []; for (i = 0; i < 10; i += 1) it.push({ e: 'one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen', t: '가나다라마바사아자차카타파하 가나다라마바사아자차카타파하 가나다라마' });
      o.min = L.rxMins(['ih', 'sh'], it, 5, 10, 15);
      return o;
    }""")
    C('틀 구간: 1.2초 안 빈틈은 잇고 넘으면 나눔 · 앞뒤 여유', r['pl'] == [[1240, 3260], [4840, 6260]], r['pl'])
    C('틀 자리: 앞 조용함 건너뜀 · 그대로 · 빈틈 건너뜀 · 끝', [(x['t'], x['end']) for x in r['at']] == [(1240, False), (1500, False), (4840, False), (6900, True)], r['at'])
    C('구간을 모르면 통째', r['nul'] == [None] * 4 and r['len'] == [3440, 7000] and r['edge'] == [[0, 1000]], [r['nul'], r['len'], r['edge']])
    C('예상 시간 셈', r['est'] == [5 * 170, 4 * 380, 700 + 3 * 120], r['est'])
    C('학생 차례: 새 것 먼저 → 다시 → 확인함 · 낸 것 없는 학생 뺌 · 명단 이름', r['order'] == ['나', '라라', '다', '가'], r['order'])
    C('문장 차례: 종류 → 번호', r['lines'] == ['ihk1', 'ihk2', 'shk2'], r['lines'])
    C('골라 듣기: 짧음(6) → 지난번 다시(2) → 나머지 가운데', r['q'][0] == list(range(7)) and len(r['q'][1]) == 3 and 5 in r['q'][1] and 1 in r['q'][1] and r['q'][2][5] and sum(r['q'][2]) == 1, r['q'])
    C('골라 듣기: 걸린 것이 없으면 앞 · 가운데 · 뒤', r['few'] == [0, 3, 6], r['few'])
    C('Enter 로 저장할 줄: 못 받음 · 지워짐 · 이미 좋아요는 뺌', r['all'] == ['z1again3', 'z4ok0', 'z5ok0', 'z6ok0'], r['all'])
    C('옮길 때 저장할 줄 = 표시한 것만 · 다시를 지우면 좋아요', r['part'] == ['z1again3'] and r['un'] == ['5ok'], [r['part'], r['un']])
    C('안 바뀐 «다시»는 안 보냄 · 밑줄이 바뀌면 보냄', r['same'] == 0 and r['diff'] == 1)
    C('다시 말할 문장', r['worst'] == [['ih', 1, 1, 2, '다']], r['worst'])
    C('글쇠(한글 자판 포함)', r['key'] == ['sp', 'lt', 'en', 'z', '3', 'b2', '', '', ''], r['key'])
    C('공지 글', r['todo'] == ['입해석 · 쉐도잉을 5문장씩 녹음해 제출해 주세요.', '입해석을 모든 문장 녹음해 제출해 주세요.', '', '① 외우기 ② 시험 ③ 어휘 말하기(20개 녹음해 제출) 차례로 해 보세요.', '히즈클래스에 나오는 차례대로 녹음해 제출해 주세요.'], r['todo'])
    C('어림 분: 두 종류 5문장 = 6분쯤 · 15명 듣기 20~27분', 5 <= r['min']['s'] <= 7 and 18 <= r['min']['t'] <= 27, r['min'])


# ---------------------------------------------------------------- 진짜 MediaRecorder 파일
def t_media(page, tag):
    C = lambda n, c, d='': check(tag, n, c, d)
    goto(page)
    page.add_script_tag(url=ORIGIN + '/class-rec-t.js')
    page.click('nav.tabs [data-act=tab][data-v=set]')
    r = page.evaluate(r"""() => new Promise(function (ok) {
      var cx = new AudioContext(), o = cx.createOscillator(), g = cx.createGain(), d = cx.createMediaStreamDestination(), a = [], m = new MediaRecorder(d.stream, { mimeType: 'audio/webm;codecs=opus' }), t0;
      o.connect(g); g.connect(d); g.gain.value = 0;
      m.ondataavailable = function (e) { a.push(e.data); };
      m.onstart = function () { t0 = cx.currentTime; g.gain.setValueAtTime(0.4, t0 + 1.5); g.gain.setValueAtTime(0, t0 + 2.0); g.gain.setValueAtTime(0.4, t0 + 4.0); g.gain.setValueAtTime(0, t0 + 4.5); };
      m.onstop = function () {
        var u = URL.createObjectURL(new Blob(a, { type: 'audio/webm' })), out = { ev: [], log: [] }, s0, P, el = new Audio(u);
        el.onloadedmetadata = function () { out.dur = String(el.duration); };
        P = LecRecT.Player({ tick: function (p, ms) { out.log.push(Math.round(ms)); }, play: function () { out.ev.push('play'); }, stop: function (w) { out.ev.push('stop ' + w); ok(out); },
          end: function () { out.ms = Date.now() - s0; out.no = P.noseek(); out.rate = P.au.playbackRate; out.pitch = P.au.preservesPitch; out.ev.push('end'); ok(out); } });
        P.rate(1.5); s0 = Date.now();
        P.load(u, LecRecT.plan([[1500, 2000], [4000, 4500]], 5500), 5500, 0);
      };
      o.start(); m.start(250);
      setTimeout(function () { m.stop(); }, 5500);
    })""")
    L = r['log']
    C('녹음 파일의 길이를 브라우저가 모름(Infinity) = 실제 폰과 같은 조건', r.get('dur') == 'Infinity', r.get('dur'))
    C('앞 조용함을 건너뛰고 1.3초쯤에서 시작', L and 1250 <= L[0] <= 1750, L[:3])
    C('빈틈(2초)을 건너뜀', not [x for x in L if 2400 < x < 3700] and [x for x in L if x > 3800], L)
    C('말이 끝나면 바로 끝남 · 1.5배 · 목소리 높이 그대로', r['ev'][-1] == 'end' and r['ms'] < 3200 and r['rate'] == 1.5 and r['pitch'] is True and not r['no'], [r['ev'], r.get('ms'), r.get('no')])


# ---------------------------------------------------------------- 듣기(글쇠만)
def t_listen(page, tag):
    C = lambda n, c, d='': check(tag, n, c, d)
    goto(page)
    ov = one(page, '[data-act=todoRec]')
    un = db(page, 'lec_rx_list', {})['un']
    old = page.evaluate("() => LecMock.staff.rpc('lec_set_list_staff', {}).then(function (r) { r = r.data || r; return +r.unheard || 0; })")
    C('오늘 «새 녹음» = 예전 새 녹음 + 말하기 새 녹음', ov and ' %d ›' % (un + old) in ov and un > 40, [ov, un, old])
    C('class-rec-t.js 는 열기 전에 안 부름', page.evaluate("() => !document.querySelector('script[src^=\"class-rec-t\"]') && !window.LecRecT"))
    C('서랍이 열림', listen(page, T_SG))
    C('누르지 않아도 첫 학생이 바로 재생', playing(page), one(page, '.rxt-f'))
    C('서버는 한 번만 부름', len(rpc(page, 'lec_rx_staff')) == 1)
    C('판 주소(?v=)를 붙여 부름', page.evaluate("() => { var s = document.querySelector('script[src^=\"class-rec-t\"]'); return !!s && (!window.__hcV || s.src.indexOf('?v=' + window.__hcV) > 0); }"))
    ls = alls(page, '.rxt-su')
    C('왼쪽: 새 것 있는 학생 먼저 · 맨 아래 안 낸 학생', ls and '새' in ls[0] and '안 낸 학생' in ls[-1], ls)
    C('머리: 새 녹음 수 · 걸릴 시간', '새 녹음' in one(page, '.rxt-sub') and '개 · 듣는 데 ' in one(page, '.rxt-sub') and '분' in one(page, '.rxt-sub'), one(page, '.rxt-sub'))
    n0, i0 = name(page), cur(page)
    C('다음 둘을 미리 받음(지금 것 + 둘)', wait(page, "() => window.__url.length === 3"), page.evaluate("() => window.__url.length"))
    C('저절로 다음 문장', wait(page, "i => { var e = document.querySelector('.rxt-l.cur'); return !!e && +e.getAttribute('data-i') > i; }", i0, 20000), cur(page))
    C('한 번 받은 녹음은 다시 안 받음', page.evaluate("() => window.__url.length === Array.from(new Set(window.__url)).length"))
    page.wait_for_timeout(700)
    i1 = cur(page)
    page.keyboard.press('2')
    C('숫자 2 = 듣는 문장에 다시 · 까닭', '다시' in one(page, '.rxt-l.cur .rxt-e') and page.get_attribute('.rxt-l.cur [data-rx=y][data-n="2"]', 'aria-pressed') == 'true', one(page, '.rxt-l.cur .rxt-e'))
    C('재생은 이어짐', one(page, '[data-rx=sp]').startswith('멈춤'))
    page.keyboard.press('Shift+Digit1')
    C('Shift+1 = 첫 덩어리 밑줄', page.locator('.rxt-l[data-i="%d"] .rxt-c.on' % i1).count() == 1)
    page.click('.rxt-l[data-i="%d"] .rxt-c >> nth=1' % i1)
    C('덩어리를 눌러도 밑줄', page.locator('.rxt-l[data-i="%d"] .rxt-c.on' % i1).count() == 2)
    page.keyboard.press('z')
    C('Z = 밑줄 하나 되돌림', page.locator('.rxt-l[data-i="%d"] .rxt-c.on' % i1).count() == 1)
    page.keyboard.press('Space')
    C('Space = 멈춤', one(page, '[data-rx=sp]').startswith('듣기') and page.evaluate("() => true"))
    i2 = cur(page)
    page.wait_for_timeout(900)
    C('멈춘 채 그대로', cur(page) == i2)
    page.keyboard.press('ArrowLeft'); page.keyboard.press('ArrowLeft')
    C('← = 앞 문장으로 가서 재생', cur(page) == max(0, i2 - 2) and playing(page), cur(page))
    page.keyboard.press('1')
    page.keyboard.press('1')
    C('같은 수를 한 번 더 = 취소', '다시' not in one(page, '.rxt-l.cur .rxt-e'), one(page, '.rxt-l.cur .rxt-e'))
    b0 = one(page, '[data-rx=go]')
    zt = one(page, '.rxt-zt')
    page.keyboard.press('Enter')
    C('되돌리기 단추에 무엇이 풀리는지', zt.endswith('번 되돌리기') and one(page, '.rxt-zt') == n0 + ' 되돌리기', [zt, one(page, '.rxt-zt')])
    C('Enter = 다음 학생이 바로 재생', b0.startswith('안 들은 ') and '개도 «좋아요»로 · 다음 학생' in b0 and wait(page, "n => (document.querySelector('.rxt-mh h3') || {}).textContent !== n", n0) and playing(page), [b0, name(page)])
    n1 = name(page)
    page.keyboard.press('Enter'); page.keyboard.press('Enter')
    C('Enter 를 바로 잇달아 눌러도 안 들은 학생이 안 넘어감', name(page) == n1, name(page))
    wait(page, "() => window.__rpc.filter(function (x) { return x.fn === 'lec_rx_mark'; }).length === 1")
    m = rpc(page, 'lec_rx_mark')
    rows = m[0]['p_rows'] if m else []
    C('저장은 한 번에 · 다시 하나(까닭 2 · 덩어리 0) · 나머지 좋아요', len(m) == 1 and [x for x in rows if x['m'] == 'again'] == [dict(id=[x for x in rows if x['m'] == 'again'][0]['id'], m='again', w=2, b=[0])] and len([x for x in rows if x['m'] == 'ok']) == len(rows) - 1, rows)
    wait(page, "n => !Array.from(document.querySelectorAll('.rxt-su')).some(function (e) { return e.textContent.indexOf(n) === 0 && /저장 중/.test(e.textContent); })", n0)
    C('저장한 학생 = 왼쪽 ✓', '✓' in [x for x in alls(page, '.rxt-su') if x.startswith(n0)][0], alls(page, '.rxt-su'))
    page.keyboard.press('z')
    C('Z = 방금 확인을 되돌리고 그 학생으로', wait(page, "n => (document.querySelector('.rxt-mh h3') || {}).textContent === n", n0) and '되돌렸어요' in one(page, '.rxt-nt'), one(page, '.rxt-nt'))
    wait(page, "() => window.__rpc.filter(function (x) { return x.fn === 'lec_rx_mark'; }).length === 2")
    m = rpc(page, 'lec_rx_mark')
    C('되돌리기 = 앞 표시 그대로 보냄', len(m) == 2 and {x['id'] for x in m[1]['p_rows']} == {x['id'] for x in rows} and all(x['m'] == '' for x in m[1]['p_rows']), m[1:])
    C('표시(까닭 · 밑줄)는 화면에 그대로 남음', page.locator('.rxt-l[data-i="%d"] .rxt-tag.o' % i1).count() == 1)
    # 끝까지 Enter 만
    k = 0
    while k < 12 and not page.query_selector('.rxt-end'):
        page.wait_for_timeout(750)
        page.keyboard.press('Enter')
        k += 1
    C('Enter 만으로 끝까지', page.query_selector('.rxt-end') is not None, k)
    e = one(page, '.rxt-end') or ''
    C('끝: N명 확인 · 다시 말할 문장(이름) · 안 낸 학생', '명 확인' in e and '다시 말할 문장' in e and n0 in e and '안 낸 학생' in e, e)
    page.wait_for_timeout(750)
    page.keyboard.press('Enter')
    C('끝에서 Enter = 닫힘 · 서랍 모양 지워짐', wait(page, "() => document.getElementById('sd').hidden && !/rxt/.test(document.getElementById('sd').className)"))
    C('닫힌 뒤 새 녹음 0', wait(page, "() => /^녹음 듣기$/.test(document.querySelector('[data-act=sxRec]').textContent)"), one(page, '[data-act=sxRec]'))
    C('서버에도 안 들은 것 0', db(page, 'lec_rx_list', {})['sets'][SG]['un'] == 0)
    page.wait_for_timeout(500)
    C('닫은 뒤 소리 없음', page.evaluate("() => { var n = window.__play.length; return new Promise(function (ok) { setTimeout(function () { ok(window.__play.length === n); }, 900); }); }"))


# ---------------------------------------------------------------- 골라 듣기
def t_few(page, tag):
    C = lambda n, c, d='': check(tag, n, c, d)
    goto(page)
    page.evaluate("() => localStorage.setItem('lec-rxt-rate', '2')")
    listen(page, T_SG)
    C('처음 = 모두 · 머리 오른쪽 칩', alls(page, '.rxt-hd .rxt-seg button') == ['모두', '3문장씩'] and page.get_attribute('.rxt-hd [data-n="0"]', 'aria-pressed') == 'true')
    s0 = one(page, '.rxt-sub')
    page.click('.rxt-hd [data-rx=few][data-n="1"]')
    C('걸릴 시간이 줄어듦', one(page, '.rxt-sub') != s0, [s0, one(page, '.rxt-sub')])
    page.click('.rxt-su:has-text("윤가람")')
    C('셋만 이음 · 나머지 줄도 보임(윤가람 15줄)', page.locator('.rxt-l.q').count() == 3 and page.locator('.rxt-l').count() == 15 and playing(page), [page.locator('.rxt-l.q').count(), page.locator('.rxt-l').count()])
    C('지난번 «다시»였던 문장 = 고르는 차례에 들고 «고쳐서 냄»', page.evaluate("() => Array.from(document.querySelectorAll('.rxt-l.q')).some(function (e) { return /고쳐서 냄/.test(e.textContent); })"), alls(page, '.rxt-l.q'))
    n = name(page)
    C('셋만 듣고 멈춤 · Enter 를 기다림', wait(page, "() => /다 들었어요/.test((document.querySelector('.rxt-nt') || {}).textContent || '')", None, 45000), one(page, '.rxt-nt'))
    tot = page.locator('.rxt-l:not(.gone)').count()
    q = page.evaluate("() => Array.from(document.querySelectorAll('.rxt-l')).filter(function (e) { return !e.classList.contains('q'); }).map(function (e) { return +e.getAttribute('data-i'); })")
    page.click('.rxt-l[data-i="%d"] .rxt-no' % q[0])
    C('안 튼 줄도 누르면 들림', cur(page) == q[0] and playing(page), cur(page))
    page.keyboard.press('Enter')
    wait(page, "() => window.__rpc.filter(function (x) { return x.fn === 'lec_rx_mark'; }).length === 1")
    m = rpc(page, 'lec_rx_mark')
    C('Enter = 그 학생의 새 녹음을 모두 확인', len(m) == 1 and len(m[0]['p_rows']) >= 5 and len(m[0]['p_rows']) <= tot and all(x['m'] == 'ok' for x in m[0]['p_rows']), [tot, len(m[0]['p_rows']) if m else 0])
    page.keyboard.press('Escape')
    wait(page, "() => document.getElementById('sd').hidden")
    page.click('[data-act=sxRec]')
    wait(page, "() => !!document.querySelector('.rxt-hd [data-rx=few]')")
    C('기억함', page.get_attribute('.rxt-hd [data-n="1"]', 'aria-pressed') == 'true')


# ---------------------------------------------------------------- 끊김 · 겹침
def t_edge(page, tag):
    C = lambda n, c, d='': check(tag, n, c, d)
    goto(page)
    page.evaluate("() => localStorage.setItem('lec-rxt-rate', '2')")
    # 두 번째 녹음을 못 받음
    page.evaluate("() => { var seen = {}; window.__badUrl = function (p) { if (window.__url.length === 1 && !window.__bp) window.__bp = p; return window.__bp === p ? 'fail' : 0; }; }")
    listen(page, T_SG)
    C('못 받은 녹음은 «못 받음 · 다시 받기» · 다음 문장은 이어 재생', wait(page, "() => !!document.querySelector('.rxt-l [data-rx=re]') && /^멈춤/.test(document.querySelector('[data-rx=sp]').textContent)", None, 20000), one(page, '.rxt-nt'))
    n0 = name(page)
    page.evaluate("() => { window.__badUrl = null; }")
    page.click('[data-rx=re]')
    C('«다시»를 누르면 받아서 들림', wait(page, "() => !document.querySelector('[data-rx=re]')") and playing(page))
    # 못 받은 채 Enter → 그 줄은 새 녹음으로 남음
    page.evaluate("() => { var c = 0; window.__badUrl = function (p) { return p !== window.__bp ? 'fail' : 0; }; }")
    page.keyboard.press('Enter')
    C('다음 학생으로', wait(page, "n => (document.querySelector('.rxt-mh h3') || {}).textContent !== n", n0))
    page.evaluate("() => { window.__badUrl = null; }")
    # 저장이 끊김: 두 번 더 해 보고 → 저장 못 함 → 다시 하기
    page.wait_for_timeout(800)
    n1 = name(page)
    page.evaluate("() => { window.__fail.lec_rx_mark = ['net', 'net', 'net']; }")
    k0 = len(rpc(page, 'lec_rx_mark'))
    page.keyboard.press('Enter')
    C('저장이 끊겨도 다음 학생은 바로', wait(page, "n => (document.querySelector('.rxt-mh h3') || {}).textContent !== n", n1, 1500), name(page))
    C('세 번 해 보고 «저장 못 함»', wait(page, "() => !!document.querySelector('.rxt-su .ng')", None, 12000) and len(rpc(page, 'lec_rx_mark')) == k0 + 3, alls(page, '.rxt-su'))
    page.click('[data-rx=sv]')
    C('«저장 다시 하기» → 저장됨', wait(page, "() => !document.querySelector('.rxt-su .ng') && !document.querySelector('[data-rx=sv]')") and wait(page, "n => Array.from(document.querySelectorAll('.rxt-su')).some(function (e) { return e.textContent.indexOf(n) === 0 && /✓/.test(e.textContent); })", n1), alls(page, '.rxt-su'))
    # 저장이 늦는 동안 되돌리기 = 차례대로
    page.wait_for_timeout(800)
    n2 = name(page)
    page.evaluate("() => { window.__fail.lec_rx_mark = [1500]; }")
    k0 = len(rpc(page, 'lec_rx_mark'))
    page.keyboard.press('Enter'); page.keyboard.press('z')
    C('늦은 저장 뒤 되돌리기가 차례로 닿음', wait(page, "k => window.__rpc.filter(function (x) { return x.fn === 'lec_rx_mark'; }).length === k", k0 + 2) and name(page) == n2)
    page.wait_for_timeout(300)
    ids = [x['id'] for x in rpc(page, 'lec_rx_mark')[-1]['p_rows']]
    r = db(page, 'lec_rx_staff', {'p_set': SG})
    C('서버 = 되돌린 뒤 값(듣기 전)', all(y['mark'] == '' for x in r['rows'] for y in x['r'] if y['id'] in ids) and len(ids) > 0, ids)
    # 늦게 온 소리가 다른 학생 화면에 안 붙음
    page.evaluate("() => { window.__badUrl = function () { return 700; }; window.__play = []; }")
    page.keyboard.press('ArrowDown')
    page.keyboard.press('ArrowUp')
    page.wait_for_timeout(200)
    page.evaluate("() => { window.__badUrl = null; }")
    nm, ci = name(page), cur(page)
    page.wait_for_timeout(1100)
    C('학생을 바로 옮기면 늦게 온 앞 소리는 버림', name(page) == nm, [nm, name(page)])
    # 듣는 사이 학생이 새로 냄: 그 줄만 빼고 저장
    page.keyboard.press('Space')
    x = page.evaluate("""() => { var e = document.querySelector('.rxt-l.cur'); return e ? +e.getAttribute('data-i') : -1; }""")
    page.evaluate(r"""() => { var f = LecMock.staff.rpc, n = 0; LecMock.staff.rpc = function (fn, a) {
      if (fn === 'lec_rx_mark' && !n) { n = 1; window.__gone = a.p_rows[1].id; return f.call(LecMock.staff, fn, { p_rows: a.p_rows.map(function (y, i) { return i === 1 ? { id: '00000000-0000-4000-8000-000000000000', m: y.m, w: y.w, b: y.b } : y; }) }); }
      return f.apply(LecMock.staff, arguments); }; }""")
    n3 = name(page)
    page.wait_for_timeout(700)
    page.keyboard.press('Enter')
    C('그 사이 바뀐 녹음은 그 줄만 빼고 저장', wait(page, "() => /그 사이 바뀐 녹음/.test(document.getElementById('toast').textContent)") and wait(page, "n => Array.from(document.querySelectorAll('.rxt-su')).some(function (e) { return e.textContent.indexOf(n) === 0 && !e.querySelector('.ng') && /✓/.test(e.textContent); })", n3), alls(page, '.rxt-su'))
    # 표시만 하고 닫기 → 표시한 것만 저장
    page.wait_for_timeout(300)
    k0 = len(rpc(page, 'lec_rx_mark'))
    if page.query_selector('.rxt-l.cur [data-rx=y]'):
        page.keyboard.press('3')
        page.keyboard.press('Escape')
        C('닫으면 표시한 것만 저장(나머지는 새 녹음)', wait(page, "k => window.__rpc.filter(function (x) { return x.fn === 'lec_rx_mark'; }).length === k", k0 + 1) and [(y['m'], y['w']) for y in rpc(page, 'lec_rx_mark')[-1]['p_rows']] == [('again', 3)], rpc(page, 'lec_rx_mark')[-1:])
    C('Esc 뒤 초점 = 녹음 듣기 단추', wait(page, "() => document.getElementById('sd').hidden") and wait(page, "() => document.activeElement && document.activeElement.getAttribute('data-act') === 'sxRec'"), page.evaluate("() => document.activeElement.outerHTML.slice(0, 120)"))
    # 부르기 실패
    page.evaluate("() => { window.__fail.lec_rx_staff = ['net']; }")
    page.wait_for_timeout(600)
    page.click('[data-act=sxRec]')
    C('못 부르면 알림 · 다시 불러오기', wait(page, "() => !!document.querySelector('#sd [data-rx=ld]')"), one(page, '#sd'))
    page.click('#sd [data-rx=ld]')
    C('다시 부르면 열림', wait(page, "() => !!document.querySelector('.rxt-l.cur') || !!document.querySelector('.rxt-end')"))
    page.click('#sd .x')
    C('× 로 닫힘', wait(page, "() => document.getElementById('sd').hidden"))


# ---------------------------------------------------------------- 어휘 · 다 들은 세트 · 안 낸 학생
def t_voc(page, tag):
    C = lambda n, c, d='': check(tag, n, c, d)
    goto(page)
    listen(page, T_SV)
    C('어휘: 낱말과 뜻 · 까닭 넷', playing(page) and alls(page, '.rxt-l.cur .rxt-y .chip') and '발음' in ''.join(alls(page, '.rxt-l.cur .rxt-y .chip')), alls(page, '.rxt-l.cur .rxt-y .chip'))
    C('어휘 세트에는 «문장»이라는 말이 없음', alls(page, '.rxt-hd .rxt-seg button') == ['모두', '3개씩'] and '문장' not in one(page, '#sd') and '듣는 어휘 «다시»' in one(page, '.rxt-nt'), one(page, '.rxt-nt'))
    page.click('.rxt-hd [data-rx=few][data-n="1"]')
    C('골라 듣기 = «3개만 골라 들어요»', '3개만 골라 들어요' in one(page, '.rxt-mh') and '문장' not in one(page, '#sd'), one(page, '.rxt-mh'))
    page.click('.rxt-hd [data-rx=few][data-n="0"]')
    page.click('[data-rx=none]')
    C('안 낸 학생 이름', '안 낸 학생' in one(page, '.rxt-end') and '정단비' in one(page, '.rxt-end'), one(page, '.rxt-end'))
    page.click('[data-rx=bk]')
    C('듣던 학생으로 돌아옴(멈춘 채)', page.query_selector('.rxt-l.cur') is not None and one(page, '[data-rx=sp]').startswith('듣기'))
    page.click('.rxt-w >> nth=1')
    C('목소리 줄을 누르면 그 자리부터', playing(page) and page.evaluate("() => document.activeElement.id") == 'sd')
    page.click('[data-rx=r][data-n="2"]')
    C('속도 2배 · 기억', page.evaluate("() => localStorage.getItem('lec-rxt-rate')") == '2')
    page.click('.rxt-sk')
    C('조용한 데 건너뛰기를 끔 · 이어 재생', page.evaluate("() => localStorage.getItem('lec-rxt-skip')") == '0' and playing(page))
    page.keyboard.press('1')
    k = 0
    while k < 10 and not page.query_selector('.rxt-end h4'):
        page.wait_for_timeout(760); page.keyboard.press('Enter'); page.wait_for_timeout(60); k += 1
    C('끝 = «다시 말할 어휘»', '다시 말할 어휘' in one(page, '.rxt-end') and '문장' not in one(page, '#sd'), one(page, '.rxt-end'))


# ---------------------------------------------------------------- 고르기
GU3 = "He knows that she / left early.\t그는 안다 / 그녀가 일찍 떠난 것을.\nWhat matters most / is your effort.\t가장 중요한 것은 / 너의 노력이다.\nThe man who called me / is my uncle.\t나에게 전화한 남자는 / 내 삼촌이다."


def new_set(page, txt, title):
    page.click('[data-act=sxNew]')
    page.wait_for_selector('#sd-txt')
    page.fill('#sd-txt', txt)
    page.fill('#sd-title', title)


def on_chips(page, box='#sd'):
    return page.evaluate("b => Array.from(document.querySelectorAll(b + ' [data-act=rxKind].on')).map(function (e) { return e.textContent; })", box)


def save(page):
    page.click('[data-act=sxSave]')
    return wait(page, "() => !!document.getElementById('sd-nt') || document.getElementById('sd').hidden")


def t_put(page, tag):
    C = lambda n, c, d='': check(tag, n, c, d)
    goto(page)
    tab(page)
    page.click('[data-act=sxNew]')
    page.wait_for_selector('#sd-txt')
    C('붙여 넣기 전에는 칩 없음', page.locator('#sd [data-act=rxKind]').count() == 0)
    page.fill('#sd-txt', GU3)
    C('구문 = 칩 셋 · 처음 입해석 · 쉐도잉', alls(page, '#sd [data-act=rxKind]') == ['입해석', '쉐도잉', '영어로 말하기'] and on_chips(page) == ['입해석', '쉐도잉'], on_chips(page))
    C('칸 이름 «녹음할 문장 수»', one(page, '#sd-rnl') == '녹음할 문장 수')
    w = page.evaluate("() => ['sd-rn'].map(function (i) { var e = document.getElementById(i), h = e.nextElementSibling, b = e.getBoundingClientRect(), c = h.getBoundingClientRect(); return [Math.round(b.width), e.placeholder, c.left >= b.right && c.top < b.bottom]; })")
    C('수 칸 = 88px · 흐린 글 «전부» · 안내는 오른쪽', w == [[88, '전부', True]], w)   # 종이 문항 수 칸은 시험 카드 «바꾸기» 안(SP1 · class_sp_put_e2e)
    C('10문장까지는 첫 값이 빈칸(전부)', page.input_value('#sd-rn') == '')
    page.fill('#sd-txt', '\n'.join([GU3] * 4))
    C('10문장을 넘으면 첫 값 10', page.input_value('#sd-rn') == '10', page.input_value('#sd-rn'))
    page.click('#sd [data-act=rxKind][data-v=ih]'); page.click('#sd [data-act=rxKind][data-v=sh]')
    C('칩을 모두 끄면 빈칸(예전 그대로)', page.input_value('#sd-rn') == '')
    page.click('#sd [data-act=rxKind][data-v=ih]'); page.click('#sd [data-act=rxKind][data-v=sh]')
    C('다시 켜면 10', page.input_value('#sd-rn') == '10')
    page.fill('#sd-txt', GU3)
    C('짧은 글로 바꾸면 다시 빈칸', page.input_value('#sd-rn') == '')
    h0 = one(page, '#sd-rxh')
    C('어림 한 줄(반을 안 고르면 15명)', h0 and h0.startswith('학생 한 명 녹음 ') and ' · 15명 듣는 데 ' in h0 and h0.endswith('(1.5배속)'), h0)
    page.click('#sd [data-act=sxCls] >> nth=0')
    C('반을 고르면 그 반 인원', '15명' not in one(page, '#sd-rxh') and '명 듣는 데 ' in one(page, '#sd-rxh'), one(page, '#sd-rxh'))
    page.click('#sd [data-act=rxKind][data-v=en]')
    C('칩을 누르면 초점 그대로 · 시간 늘어남', page.evaluate("() => document.activeElement.getAttribute('data-v')") == 'en' and on_chips(page) == ['입해석', '쉐도잉', '영어로 말하기'])
    page.click('#sd [data-act=rxKind][data-v=en]')
    page.fill('#sd-title', '구문 1강')
    page.fill('#sd-rn', '2')
    C('저장', save(page))
    a = rpc(page, 'lec_rx_set')
    C('저장 뒤 rxSet 한 번(수까지) · 옛 수 부름 없음', len(a) == 1 and a[0]['p_kinds'] == ['ih', 'sh'] and a[0]['p_n'] == 2 and len(a[0]['p_sets']) == 1 and not rpc(page, 'lec_set_recn'), a)
    nt = page.input_value('#sd-nt')
    C('공지 글에 고른 종류', '입해석 · 쉐도잉을 2문장씩 녹음해 제출해 주세요.' in nt, nt)
    page.click('[data-act=sxNext]')
    page.wait_for_selector('#sd-txt')
    page.fill('#sd-txt', GU3)
    C('다음 세트로 이어짐', on_chips(page) == ['입해석', '쉐도잉'] and page.input_value('#sd-rn') == '2' and page.input_value('#sd-title') == '구문 2강', [on_chips(page), page.input_value('#sd-title')])
    page.click('#sd [data-act=rxKind][data-v=sh]'); page.click('#sd [data-act=rxKind][data-v=ih]')
    C('모두 끄면 «예전처럼 영어로 말하기만»', one(page, '#sd-rxh') == '하나도 안 고르면 예전처럼 영어로 말하기만 녹음해요' and one(page, '#sd-rnh') == '비우면 전부 · 반 모두 같은 문장이에요', one(page, '#sd-rxh'))
    k = len(rpc(page, 'lec_rx_set'))
    save(page)
    C('모두 끄면 rxSet 없음 · 예전 수 부름', len(rpc(page, 'lec_rx_set')) == k and len(rpc(page, 'lec_set_recn')) == 1, rpc(page, 'lec_set_recn'))
    C('공지: 세트끼리 다르면 두루 쓰는 글', '히즈클래스에 나오는 차례대로 녹음해 제출해 주세요.' in page.input_value('#sd-nt'), page.input_value('#sd-nt'))
    page.click('#sd .ntf [data-act=sdClose]')
    wait(page, "() => document.getElementById('sd').hidden")
    page.wait_for_timeout(500)
    new_set(page, '\n'.join([GU3] * 4), '구문 9강')
    if not on_chips(page):
        page.click('#sd [data-act=rxKind][data-v=ih]')
    C('첫 값 = 이 PC 에서 마지막으로 적은 수(2)', page.input_value('#sd-rn') == '2', page.input_value('#sd-rn'))
    page.fill('#sd-txt', '')
    page.keyboard.press('Escape')
    # 어휘
    wait(page, "() => document.getElementById('sd').hidden")
    new_set(page, '\n'.join('word%s\t뜻%s' % (chr(97 + i), '가나다라마바사아'[i % 8]) for i in range(8)), '어휘 1강')
    C('어휘: 스위치 하나 · 처음 끔 · 수 칸 없음', alls(page, '#sd .sxw b') == ['어휘 말하기 녹음'] and page.evaluate("() => Array.from(document.querySelectorAll('#sd [data-act=rxKind]')).map(e => e.getAttribute('data-v') + e.getAttribute('role') + e.getAttribute('aria-checked')).join()") == 'voswitchfalse' and not page.is_visible('#sd-vn'))
    page.click('#sd [data-act=rxKind]')
    C('켜면 녹음할 어휘 수 20', page.is_visible('#sd-vn') and page.input_value('#sd-vn') == '20')
    page.fill('#sd-vn', 'abc')
    page.click('#sd [data-act=sxCls] >> nth=0')
    page.click('[data-act=sxSave]')
    C('숫자가 아니면 막음', '녹음할 어휘 수' in one(page, '#sd-msg'), one(page, '#sd-msg'))
    page.fill('#sd-vn', '5')
    page.evaluate("() => { window.__fail.lec_rx_set = ['net']; }")
    save(page)
    C('rxSet 이 실패하면 알림(세트는 저장됨) · 공지 글은 예전 글', wait(page, "() => /말하기 녹음 종류를 저장하지 못했어요/.test(document.getElementById('toast').textContent)") and '말하기' not in page.input_value('#sd-nt'), [one(page, '#toast'), page.input_value('#sd-nt')])
    page.click('#sd .ntf [data-act=sdClose]')
    page.wait_for_timeout(600)
    # 나눠 올리기: 세트마다 한 번씩 고른 대로
    new_set(page, '\n'.join('w%s%s%s\t뜻%d' % (chr(97 + i // 26 // 26), chr(97 + i // 26 % 26), chr(97 + i % 26), i) for i in range(301)), '긴 어휘')
    if not page.locator('#sd [data-act=rxKind].on').count():
        page.click('#sd [data-act=rxKind]')
    page.fill('#sd-vn', '7')
    page.click('#sd [data-act=sxCls] >> nth=0')
    k = len(rpc(page, 'lec_rx_set'))
    page.click('[data-act=sxSave]')
    C('나눠 올려도 두 세트 모두 고른 대로', wait(page, "() => !!document.getElementById('sd-nt')", None, 15000) and [(x['p_kinds'], x['p_n'], len(x['p_sets'])) for x in rpc(page, 'lec_rx_set')[k:]] == [(['vo'], 7, 1)] * 2, rpc(page, 'lec_rx_set')[k:])
    C('공지: 세트마다 7개', '어휘 말하기(세트마다 7개 녹음해 제출)' in page.input_value('#sd-nt'), page.input_value('#sd-nt'))
    page.click('#sd .ntf [data-act=sdClose]')
    page.wait_for_timeout(600)
    # 고치기
    pick(page, T_SG)
    page.click('[data-act=sxEdit]')
    wait(page, "() => !!document.querySelector('#sd-txt') && document.getElementById('sd-txt').value.length > 10")
    C('고치기 = 그 세트가 고른 것', on_chips(page) == ['입해석', '쉐도잉', '영어로 말하기'] and page.input_value('#sd-rn') == '5', [on_chips(page), page.input_value('#sd-rn')])
    k = len(rpc(page, 'lec_rx_set'))
    page.click('[data-act=sxSave]')
    wait(page, "() => document.getElementById('sd').hidden")
    C('안 바꾸고 저장 = rxSet 안 부름', len(rpc(page, 'lec_rx_set')) == k)
    page.wait_for_timeout(600)
    page.click('[data-act=sxEdit]')
    wait(page, "() => !!document.querySelector('#sd-txt') && document.getElementById('sd-txt').value.length > 10")
    page.click('#sd [data-act=rxKind][data-v=en]')
    C('이미 낸 종류를 빼면 알려 줌', '다시 고르면 돌아와요' in one(page, '#sd-rxh'), one(page, '#sd-rxh'))
    page.click('[data-act=sxSave]')
    wait(page, "() => document.getElementById('sd').hidden")
    a = rpc(page, 'lec_rx_set')
    C('뺀 종류로 rxSet 한 번', len(a) == k + 1 and a[-1]['p_kinds'] == ['ih', 'sh'] and a[-1]['p_n'] == 5, a[-1:])
    page.wait_for_timeout(600)
    C('결과 표에서도 그 칸이 빠짐', wait(page, "() => !/영어로 말하기/.test(document.querySelector('.sxt thead').textContent) && /입해석/.test(document.querySelector('.sxt thead').textContent)"))
    page.click('[data-act=sxCopy]')
    wait(page, "() => !!document.querySelector('#sd-txt') && document.getElementById('sd-txt').value.length > 10")
    C('복사해 새 세트 = 그대로', on_chips(page) == ['입해석', '쉐도잉'] and page.input_value('#sd-rn') == '5')
    page.keyboard.press('Escape')


def t_box(page, tag):
    C = lambda n, c, d='': check(tag, n, c, d)
    goto(page)
    tab(page)
    page.click('[data-act=bxSeg][data-v=box]')
    wait(page, "() => !!document.querySelector('#bx-fl .sx-it')")
    fs = page.evaluate("() => Array.from(document.querySelectorAll('[data-act=bxF]')).map(function (e) { return e.getAttribute('data-v'); })")
    kinds = page.evaluate("() => LecMock.staff.rpc('lec_box_list', {}).then(function (r) { r = r.data || r; return r.items.map(function (x) { return [x.id, x.kind, x.folder, x.title, x.n, x.up.length]; }); })")
    gu = [x for x in kinds if x[1] == 'gu']
    mix = [f for f in fs if {'gu', 'voc'} <= {x[1] for x in kinds if x[2] == f}]
    f = mix[0] if mix else gu[0][2]
    page.click('[data-act=bxF][data-v="%s"]' % f)
    ids = [x for x in kinds if x[2] == f and x[1] in ('gu', 'voc')]
    pk = [[x for x in ids if x[1] == 'gu'][0]] + [x for x in ids if x[1] == 'voc'][:1]
    for x in pk:
        page.check('#bx-r tbody tr:has-text("%s") input' % x[3])
    page.click('[data-act=bxUp]')
    wait(page, "() => !!document.getElementById('bx-rxw')")
    C('올리기 창에도 같은 칩', on_chips(page) == ['입해석', '쉐도잉'] and page.is_visible('#sd-rn'), alls(page, '#bx-rxw .chip'))
    both = len(pk) == 2
    C('칸 이름: 둘 다 = 구문 녹음 · 어휘 녹음', alls(page, '#bx-rxw .fl') == (['구문 녹음', '어휘 녹음'] if both else ['녹음']) and both, alls(page, '#bx-rxw .fl'))
    if both:
        page.click('#sd [data-act=rxKind][data-v=vo]')
        C('어휘 말하기를 켜면 수 칸 20', page.input_value('#sd-vn') == '20')
    page.fill('#sd-rn', '4')
    C('어림 한 줄', '학생 한 명 녹음 ' in one(page, '#sd-rxh'), one(page, '#sd-rxh'))
    page.click('#sd [data-act=bxCls]:not([disabled]) >> nth=0')
    page.click('[data-act=bxPost]')
    C('공지 카드', wait(page, "() => !!document.getElementById('sd-nt')", None, 12000), one(page, '#sd'))
    a = rpc(page, 'lec_rx_set')
    C('올린 뒤 rxSet(구문 · 어휘 하나씩)', len(a) == len(pk) and a[0]['p_kinds'] == ['ih', 'sh'] and a[0]['p_n'] == 4 and (not both or (a[1]['p_kinds'] == ['vo'] and a[1]['p_n'] == 20)), a)
    t = page.input_value('#sd-nt')
    C('공지 글', '입해석 · 쉐도잉을 %s 녹음해 제출해 주세요.' % ('4문장씩' if pk[0][4] > 4 else '모든 문장') in t and (not both or ('어휘 말하기(%s 녹음해 제출)' % ('20개' if pk[1][4] > 20 else '모두')) in t), [t, pk])
    page.click('#sd .ntf [data-act=sdClose]')
    # 답을 못 받음 → 다시 눌러도 겹치지 않고 종류가 들어감
    page.wait_for_timeout(600)
    x = [y for y in gu if y[0] != pk[0][0]] or [pk[0]]
    page.click('[data-act=bxF][data-v="%s"]' % x[0][2])
    page.evaluate("() => document.querySelectorAll('#bx-r tbody input:checked').forEach(function (e) { e.click(); })")
    page.check('#bx-r tbody tr:has-text("%s") input' % x[0][3])
    page.click('[data-act=bxUp]')
    wait(page, "() => !!document.getElementById('bx-rxw')")
    C('구문만 = «녹음»', alls(page, '#bx-rxw .fl') == ['녹음'], alls(page, '#bx-rxw .fl'))
    C('앞서 고른 것을 기억', on_chips(page)[:2] == ['입해석', '쉐도잉'], on_chips(page))
    page.click('#sd [data-act=bxCls]:not([disabled]) >> nth=0')
    page.evaluate("() => { window.__fail.lec_box_post = ['lost']; }")
    k = len(rpc(page, 'lec_rx_set'))
    page.click('[data-act=bxPost]')
    page.wait_for_timeout(700)
    if not page.query_selector('#sd-nt'):
        page.evaluate("() => { var r = document.querySelector('[data-act=reload]'); if (r) r.click(); }")
    C('답을 못 받고 올라간 것도 목록에서 찾아 종류를 넣음', wait(page, "() => !!document.getElementById('sd-nt')", None, 9000) and len(rpc(page, 'lec_rx_set')) == k + 1 and len(rpc(page, 'lec_rx_set')[-1]['p_sets']) == 1, [one(page, '#sd-msg'), rpc(page, 'lec_rx_set')[k:]])


def t_table(page, tag):
    C = lambda n, c, d='': check(tag, n, c, d)
    goto(page)
    tab(page)
    un = db(page, 'lec_rx_list', {})['sets'][SG]['un']
    C('목록 한 줄 = 고른 말하기의 새 녹음 · 예전 녹음은 따로', any('새 녹음 %d · 지난 녹음 1' % un in x and T_SG in x for x in alls(page, '.sx-it')), alls(page, '.sx-it')[:3])
    C('목록 한 줄 = 낸 학생 · 새 녹음', any('낸 학생 4 / 5 · 새 녹음' in x and T_SG in x for x in alls(page, '.sx-it')), alls(page, '.sx-it')[:3])
    pick(page, T_SG)
    th = alls(page, '.sxt thead th')
    C('구문 표 = 고른 종류마다 한 칸', th == ['학생', '입해석', '쉐도잉', '영어로 말하기', '마지막'], th)
    rows = {r[0].split()[0]: r for r in page.evaluate("() => Array.from(document.querySelectorAll('.sxt tbody tr')).map(function (t) { return Array.from(t.cells).map(function (c) { return c.innerText.replace(/\\s+/g, ' ').trim(); }); })")}
    b = [v for k, v in rows.items() if '이바다' in k]
    C('이바다: 5/5 다시 1 · 5/5 새 5 · 안 냄', b and b[0][1] == '5/5 · 다시 1' and b[0][2] == '5/5 · 새 5' and b[0][3] == '안 냄', b)
    btn = one(page, '[data-act=sxRec]')
    un = db(page, 'lec_rx_list', {})['sets'][SG]['un']
    C('머리 단추 «녹음 듣기 N» = 서버 셈', btn == '녹음 듣기 %d' % un, [btn, un])
    sm = one(page, '.sx-sum .s3w')
    C('큰 수 띠: 다 낸 학생 · 덜 냄 · 안 냄 · 새 녹음(단추와 같은 수)', sm == '1/5 다 낸 학생 3 덜 냄 1 안 냄 %d 새 녹음' % un, sm)
    C('덜 냄 · 안 냄 = 주황 · «다시 N» = 주황 600', page.evaluate("() => { var b = document.querySelectorAll('.sx-sum .s3 b.o'), i = document.querySelector('.sx-rq i'), c = getComputedStyle(i); return b.length === 2 && c.fontWeight === '600' && c.fontStyle === 'normal' && c.color !== getComputedStyle(i.parentNode).color; }"))
    # 안 들은 채 30일이 지난 녹음(표시를 비워 만듦) = 낸 수에는 들고 새 녹음에는 안 듦
    ids = page.evaluate("s => LecMock.staff.rpc('lec_rx_staff', { p_set: s }).then(function (r) { r = r.data || r; var o = []; r.rows.forEach(function (x) { x.r.forEach(function (y) { if (!y.path) o.push(y.id); }); }); return o; })", SG)
    db(page, 'lec_rx_mark', {'p_rows': [{'id': x, 'm': '', 'w': 0, 'b': []} for x in ids]})
    page.click('[data-act=reload]')
    C('30일이 지난 것 = «5/5 · 30일 지남 5» · 새 녹음 수는 그대로', len(ids) == 5 and wait(page, "() => Array.from(document.querySelectorAll('.sxt tbody tr')).some(function (t) { return /강노을/.test(t.textContent) && /5\\/5 · ?30일 지남 5/.test(t.cells[1].innerText.replace(/\\s+/g, ' ')); })") and one(page, '[data-act=sxRec]') == btn, [len(ids), alls(page, '.sxt tbody tr'), one(page, '[data-act=sxRec]')])
    page.click('[data-act=sxRec]')
    wait(page, "() => !!document.querySelector('.rxt-l.cur')")
    C('듣기 서랍에서도 새 녹음에 안 듦', any(x.startswith('강노을') and '새' not in x for x in alls(page, '.rxt-su')), alls(page, '.rxt-su'))
    page.keyboard.press('Escape')
    wait(page, "() => document.getElementById('sd').hidden")
    pick(page, T_SV)
    th = alls(page, '.sxt thead th')
    C('어휘도 띠의 새 녹음 = 단추 수', (one(page, '.sx-sum .s3w') or '').endswith(' %s 새 녹음' % one(page, '[data-act=sxRec]').split()[-1]), [one(page, '.sx-sum .s3w'), one(page, '[data-act=sxRec]')])
    C('목록 글: 말하기 낸 학생 · 구문은 «5문장씩»', any('말하기 낸 학생 2' in x and T_SV in x for x in alls(page, '.sx-it')) and any('영어로 말하기 5문장씩' in x for x in alls(page, '.sx-it')), alls(page, '.sx-it'))
    C('어휘 표 = «말하기 12개» 한 칸 더 · 녹음 듣기 단추', '말하기 12개' in th and page.query_selector('[data-act=sxRec]') is not None, th)
    C('가로로 넘치지 않음', page.evaluate("() => { var t = document.querySelector('.sxt'); return document.documentElement.scrollWidth <= innerWidth + 1 && Array.from(t.querySelectorAll('td')).every(function (d) { return d.scrollWidth <= d.clientWidth + 1; }); }"), page.evaluate("() => [document.documentElement.scrollWidth, innerWidth].concat(Array.from(document.querySelectorAll('.sxt td')).filter(function (d) { return d.scrollWidth > d.clientWidth + 1; }).map(function (d) { return [d.className, d.innerText, d.scrollWidth, d.clientWidth]; }).slice(0, 5))"))
    page.click('[data-act=todoRec]') if page.query_selector('[data-act=todoRec]') else None


# ---------------------------------------------------------------- 옛 서버
def t_old(page, tag):
    C = lambda n, c, d='': check(tag, n, c, d)
    goto(page, '&rx=0')
    tab(page)
    pick(page, T_SG)
    C('옛 표 그대로(따라 말하기 · 녹음)', alls(page, '.sxt thead th')[:2] == ['학생', '따라 말하기'], alls(page, '.sxt thead th'))
    page.click('[data-act=sxRec]')
    C('옛 듣기 서랍', wait(page, "() => !!document.querySelector('#sd .rv-top')") and not page.query_selector('#sd.rxt') and page.evaluate("() => !window.LecRecT"))
    page.keyboard.press('Escape')
    page.click('[data-act=sxNew]')
    page.wait_for_selector('#sd-txt')
    page.fill('#sd-txt', GU3)
    C('붙여 넣기: 칩 없음 · «스피킹 문장 수»', page.locator('[data-act=rxKind]').count() == 0 and one(page, '#sd-rnl') == '스피킹 문장 수' and page.is_visible('#sd-rn'))
    page.fill('#sd-title', '옛 구문')
    page.click('#sd [data-act=sxCls] >> nth=0')
    save(page)
    C('저장: rx 부름은 목록 한 번뿐 · 공지 글 예전 그대로', not rpc(page, 'lec_rx_set') and len(rpc(page, 'lec_rx_list')) == 1 and '듣고 따라 말한 뒤 모든 문장을 녹음해서 내 주세요.' in page.input_value('#sd-nt'), [len(rpc(page, 'lec_rx_list')), page.input_value('#sd-nt')])


# ---------------------------------------------------------------- 고친 뒤 다시 안 일어나는지(검수 2)
def fast(page):
    page.evaluate("() => localStorage.setItem('lec-rxt-rate', '2')")


def marks(page, sid, sset=SG):
    for x in db(page, 'lec_rx_staff', {'p_set': sset})['rows']:
        if x['sid'] == sid:
            return [(y['t'], y['k'], y['mark'], y['why']) for y in x['r']]
    return None


def sid_of(page, nm):
    return [x['sid'] for x in db(page, 'lec_rx_staff', {'p_set': SG})['rows'] if x['sid'].endswith(nm)][0]


def ag(a):
    return [x for x in a if x[2] == 'again']


def saved(page, k, ms=9000):
    return wait(page, "k => window.__rpc.filter(function (x) { return x.fn === 'lec_rx_mark'; }).length >= k", k, ms)


def flags(page):
    return page.evaluate("() => Array.from(document.querySelectorAll('.rxt-l.fl')).map(function (e) { return +e.getAttribute('data-i'); })")


def t_hold(page, tag):
    C = lambda n, c, d='': check(tag, n, c, d)
    snd = "() => window.__au.some(function (x) { return !x.paused; })"
    page.add_init_script("(function () { var A = window.Audio; window.__au = []; window.Audio = function (s) { var a = s ? new A(s) : new A(); window.__au.push(a); return a; }; })();")
    goto(page)
    # 단추 자리: 되돌리기가 생겨도 · 글이 바뀌어도 초록 단추는 그대로
    listen(page, T_SG); playing(page)
    box = "() => { var r = document.querySelector('[data-rx=go]').getBoundingClientRect(); return [Math.round(r.left), Math.round(r.right), Math.round(r.top)]; }"
    b0 = page.evaluate(box)
    # C3 두드리기
    n0 = name(page)
    page.wait_for_timeout(800)
    page.keyboard.press('Enter')
    n1 = name(page)
    for i in range(14):
        page.wait_for_timeout(85)
        page.keyboard.press('Enter')
    C('Enter 를 0.1초마다 두드려도 한 학생만 넘어감', n1 != n0 and name(page) == n1 and len(rpc(page, 'lec_rx_mark')) == 1, [n0, n1, name(page), len(rpc(page, 'lec_rx_mark'))])
    C('막혔으면 알려 줌', '한 번 더 Enter' in one(page, '.rxt-nt'), one(page, '.rxt-nt'))
    page.wait_for_timeout(800)
    page.keyboard.press('Enter')
    C('쉬었다 누르면 넘어감', name(page) != n1)
    C('초록 단추 자리 · 너비 그대로', page.evaluate(box) == b0, [b0, page.evaluate(box)])
    # D10 빠른 되돌리기
    n2 = name(page)
    page.wait_for_timeout(800)
    page.keyboard.press('Enter'); page.wait_for_timeout(90); page.keyboard.press('z'); page.wait_for_timeout(90); page.keyboard.press('1'); page.keyboard.press('Enter')
    C('Enter · Z · 1 · Enter 를 바로 이어 눌러 막히면 알려 줌', name(page) == n2 and '한 번 더 Enter' in one(page, '.rxt-nt'), [name(page), n2, one(page, '.rxt-nt')])
    page.wait_for_timeout(800)
    page.keyboard.press('Enter')
    k = len(rpc(page, 'lec_rx_mark'))
    page.wait_for_timeout(400)
    m = rpc(page, 'lec_rx_mark')[-1]['p_rows']
    C('한 번 더 누르면 그대로 저장(다시 1개)', len([x for x in m if x['m'] == 'again']) == 1, m)
    # D3 늦은 숫자
    page.keyboard.press('Escape')
    wait(page, "() => document.getElementById('sd').hidden")
    goto(page)
    listen(page, T_SG); playing(page)
    c = cur(page)
    wait(page, "i => { var e = document.querySelector('.rxt-l.cur'); return !!e && +e.getAttribute('data-i') > i; }", c, 20000)
    page.wait_for_timeout(120)
    page.keyboard.press('2')
    t = one(page, '.rxt-nt')
    C('저절로 넘어간 바로 뒤의 숫자 = 방금 들은 문장', flags(page) == [c] and '번 다시' in t and page.evaluate("() => !!document.querySelector('.rxt-nt b')"), [flags(page), c, t])
    C('덩어리 안내 «Shift+숫자» · 번호는 ⇧1', 'Shift+숫자' in t and (alls(page, '.rxt-l[data-i="%d"] sup' % c) or [''])[0] == '⇧1', [t, alls(page, '.rxt-l[data-i="%d"] sup' % c)])
    page.keyboard.press('Shift+Digit1')
    C('Shift+1 도 그 문장', page.locator('.rxt-l[data-i="%d"] .rxt-c.on' % c).count() == 1 and page.locator('.rxt-c.on').count() == 1)
    c2 = cur(page)
    page.wait_for_timeout(700)
    page.keyboard.press('3')
    C('0.6초가 지나면 지금 문장', c2 in flags(page), [flags(page), c2])
    C('«말 꺼내기까지 N초»', '말 꺼내기까지' in one(page, '.rxt-t'), one(page, '.rxt-t'))
    # D4 바깥에서 멈춤
    page.keyboard.press('z')
    page.keyboard.press('ArrowRight'); playing(page)
    page.wait_for_timeout(250)
    page.evaluate("() => window.__au.forEach(function (x) { x.pause(); })")
    C('바깥에서 소리가 멈추면 단추가 «듣기»로', wait(page, "() => /^듣기/.test(document.querySelector('[data-rx=sp]').textContent)", None, 1500) and '소리가 멈췄어요' in one(page, '.rxt-nt'), one(page, '.rxt-nt'))
    page.keyboard.press('Space'); page.wait_for_timeout(250)
    C('Space 한 번이면 이어 들림', page.evaluate(snd) and one(page, '[data-rx=sp]').startswith('멈춤'))
    # D6 멈춘 자리
    page.wait_for_timeout(1000)
    page.keyboard.press('Space')
    a = one(page, '.rxt-ti')
    page.click('.rxt-sk'); page.wait_for_timeout(100)
    b = one(page, '.rxt-ti')
    page.keyboard.press('Space'); page.wait_for_timeout(250)
    d = one(page, '.rxt-ti')
    C('멈춘 채 «조용한 데 건너뛰기»를 바꿔도 자리 그대로', a == b and int(a[2:4]) >= 1 and int(d[2:4]) >= int(a[2:4]), [a, b, d])
    # D5 골라 듣기 → 모두
    page.keyboard.press('Escape')
    wait(page, "() => document.getElementById('sd').hidden")
    goto(page); fast(page)
    page.evaluate("() => localStorage.setItem('lec-rxt-few', '1')")
    listen(page, T_SG)
    page.click('.rxt-su:has-text("윤가람")')
    q = page.evaluate("() => Array.from(document.querySelectorAll('.rxt-l.q')).map(function (e) { return +e.getAttribute('data-i'); })")
    wait(page, "() => /다 들었어요/.test((document.querySelector('.rxt-nt') || {}).textContent || '')", None, 60000)
    go = one(page, '[data-rx=go]')
    C('안 들은 것이 남으면 단추가 말해 줌', go.startswith('안 들은 ') and '개도 «좋아요»로' in go, go)
    C('들은 줄 번호 = 보통 굵기 · 안 들은 줄 = 굵게', page.evaluate("() => { var w = function (s) { return Array.from(document.querySelectorAll(s)).map(function (e) { return getComputedStyle(e).fontWeight; }); }; return w('.rxt-l.hd:not(.cur) .rxt-no').every(function (x) { return x === '400'; }); }") and page.locator('.rxt-l.hd').count() == 3)
    page.click('.rxt-hd [data-rx=few][data-n="0"]')
    left = [i for i in range(page.locator('.rxt-l').count()) if i not in q]
    C('«모두»로 바꾸면 안 들은 첫 줄부터 바로', cur(page) == left[0] and playing(page), [cur(page), q])
    C('이어서 안 들은 다음 줄로', wait(page, "i => +document.querySelector('.rxt-l.cur').getAttribute('data-i') === i", left[1], 20000), [cur(page), left[:3]])
    # 12 들을 것이 하나도 없는 학생
    page.click('.rxt-su:has-text("강노을")')
    C('들을 것이 없는 학생 = «다음 학생»만', not page.query_selector('[data-rx=sp]') and not page.query_selector('[data-rx=r]') and one(page, '[data-rx=go]').startswith('다음 학생') and not one(page, '.rxt-nt'), one(page, '.rxt-f'))


def t_wire(page, tag):
    C = lambda n, c, d='': check(tag, n, c, d)
    goto(page); fast(page)
    listen(page, T_SG); playing(page)
    # C1 저장 실패 → 다시 가서 고쳐 저장 → 닫기
    n0 = name(page); sid = sid_of(page, n0)
    page.wait_for_timeout(800)
    page.evaluate("() => { window.__fail.lec_rx_mark = ['net', 'net', 'net']; }")
    page.keyboard.press('Enter')
    C('저장 중 = «저장 중»(✓ 아님)', wait(page, "n => Array.from(document.querySelectorAll('.rxt-su')).some(function (e) { return e.textContent.indexOf(n) === 0 && /저장 중/.test(e.textContent) && !/✓/.test(e.textContent); })", n0, 1000), alls(page, '.rxt-su'))
    wait(page, "() => !!document.querySelector('.rxt-su .ng')", None, 15000)
    page.click('.rxt-su:has-text("%s")' % n0)
    page.keyboard.press('2')
    page.wait_for_timeout(800)
    page.keyboard.press('Enter')
    saved(page, 4); page.wait_for_timeout(300)
    a = marks(page, sid)
    C('고쳐 저장하면 «저장 못 함»이 사라짐', len(ag(a)) == 1 and ag(a)[0][3] == 2 and not page.query_selector('.rxt-su .ng'), [ag(a), alls(page, '.rxt-su')])
    k = len(rpc(page, 'lec_rx_mark'))
    page.keyboard.press('Escape')
    page.wait_for_timeout(1200)
    C('닫을 때 옛 «모두 좋아요»가 다시 안 나감', marks(page, sid) == a and len(rpc(page, 'lec_rx_mark')) == k, [ag(marks(page, sid)), k, len(rpc(page, 'lec_rx_mark'))])
    # C2 Enter(끊기는 중) → Z → 닫기
    goto(page); fast(page)
    listen(page, T_SG); playing(page)
    n0 = name(page); sid = sid_of(page, n0); b0 = marks(page, sid)
    page.wait_for_timeout(800)
    page.evaluate("() => { window.__fail.lec_rx_mark = ['net', 'net', 'net']; }")
    page.keyboard.press('Enter'); page.wait_for_timeout(300); page.keyboard.press('z')
    saved(page, 4, 15000); page.wait_for_timeout(400)
    page.keyboard.press('Escape'); page.wait_for_timeout(1200)
    C('끊기는 중 되돌리고 닫으면 처음 그대로', marks(page, sid) == b0, [x for x in marks(page, sid) if x[2] != ''])
    # 못 받은 녹음 + 저장도 끊김 → 다시 열어 잠깐 틀고 옮겨도 «좋아요»가 안 됨
    goto(page); fast(page)
    page.evaluate("() => { window.__badUrl = function () { return 'fail'; }; }")
    listen(page, T_SG)
    n0 = name(page); sid = sid_of(page, n0)
    wait(page, "() => document.querySelectorAll('.rxt-l [data-rx=re]').length >= 3", None, 20000)
    page.wait_for_timeout(800)
    page.keyboard.press('2')
    page.evaluate("() => { window.__fail.lec_rx_mark = ['net', 'net', 'net']; }")
    page.keyboard.press('Enter')
    wait(page, "() => !!document.querySelector('.rxt-su .ng')", None, 15000)
    page.evaluate("() => { window.__badUrl = null; }")
    page.click('.rxt-su:has-text("%s")' % n0); page.wait_for_timeout(350)
    page.keyboard.press('ArrowDown'); page.wait_for_timeout(900)
    a = marks(page, sid)
    C('못 받은 줄은 잠깐 틀고 옮겨도 «좋아요»가 안 됨 · 단 «다시»만 저장', not [x for x in a if x[2] == 'ok'] and len(ag(a)) == 1, a)
    page.click('.rxt-su:has-text("%s")' % n0); page.wait_for_timeout(800)
    page.keyboard.press('Enter'); page.wait_for_timeout(700)
    a = marks(page, sid)
    C('다시 연 뒤 Enter = 튼 줄만 좋아요 · 아직 못 받은 줄은 새 녹음으로', [x[2] for x in a] == ['ok', '', 'again'], a)
    page.click('.rxt-su:has-text("%s")' % n0); page.wait_for_timeout(300)
    page.click('.rxt-l [data-rx=re]'); page.wait_for_timeout(800)
    page.keyboard.press('Enter'); page.wait_for_timeout(700)
    a = marks(page, sid)
    C('«못 받음 · 다시 받기»로 받은 뒤 Enter = 좋아요', [x[2] for x in a] == ['ok', 'ok', 'again'], a)
    page.keyboard.press('Escape')
    wait(page, "() => document.getElementById('sd').hidden")
    # 되돌리기까지 끊김 → «저장 다시 하기»가 되돌린 값을 보냄(서버에는 닿았는데 답만 못 받은 것)
    goto(page); fast(page)
    listen(page, T_SG); playing(page)
    n0 = name(page); sid = sid_of(page, n0); b0 = marks(page, sid)
    page.wait_for_timeout(800)
    page.evaluate("() => { window.__fail.lec_rx_mark = ['lost', 'net', 'net', 'net', 'net', 'net']; }")
    page.keyboard.press('Enter'); page.wait_for_timeout(300); page.keyboard.press('z')
    C('되돌리기도 끊기면 «저장 다시 하기»가 남음', wait(page, "() => !!document.querySelector('[data-rx=sv]')", None, 20000))
    page.click('[data-rx=sv]')
    page.wait_for_timeout(700)
    C('다시 하면 되돌린 값이 닿음', marks(page, sid) == b0 and not page.query_selector('[data-rx=sv]'), marks(page, sid)[:3])
    page.keyboard.press('Escape')
    # D2 저장이 늦는 사이 닫고 다시 엶
    wait(page, "() => document.getElementById('sd').hidden")
    goto(page); fast(page)
    listen(page, T_SG); playing(page)
    n0 = name(page); sid = sid_of(page, n0)
    page.keyboard.press('2')
    page.evaluate("() => { window.__fail.lec_rx_mark = [1800]; }")
    page.keyboard.press('Escape'); page.wait_for_timeout(250)
    page.click('[data-act=sxRec]')
    wait(page, "() => !!document.querySelector('#sd.rxt .rxt-l.cur')")
    C('저장이 끝난 뒤에 불러 «다시»가 그대로 보임', page.locator('.rxt-l.fl').count() == 1, page.locator('.rxt-l.fl').count())
    page.wait_for_timeout(800)
    page.keyboard.press('Enter'); page.wait_for_timeout(700)
    C('Enter 뒤에도 «다시»가 남음', [x[3] for x in ag(marks(page, sid))] == [2], ag(marks(page, sid)))
    # C4 201줄
    page.keyboard.press('Escape')
    goto(page); fast(page)
    page.evaluate(r"""() => { var f = LecMock.staff.rpc; window.__big = []; LecMock.staff.rpc = function (fn, a) {
      if (fn === 'lec_rx_mark') { window.__big.push(a.p_rows.length); return Promise.resolve(a.p_rows.length > 200 || window.__inp ? { ok: false, err: 'input', at: 0 } : { ok: true, n: a.p_rows.length }); }
      return f.apply(LecMock.staff, arguments).then(function (r) {
      var d = r && r.data ? r.data : r, x, i, y, it;
      if (fn === 'lec_rx_staff' && d && d.ok) { x = d.rows.filter(function (q) { return /윤가람/.test(q.sid); })[0]; y = x.r[0]; it = d.items[0]; d.rows = [x]; x.r = []; d.items = []; d.ks = [];
        for (i = 0; i < 201; i += 1) { d.items.push({ k: 'k' + (i + 1), no: i + 1, e: it.e, t: it.t }); d.ks.push('k' + (i + 1)); x.r.push(Object.assign({}, y, { k: 'k' + (i + 1), mark: '', id: '5e740000-0000-4000-8000-' + ('000000000000' + (i + 5000)).slice(-12) })); } }
      return r; }); }; }""")
    listen(page, T_SG); playing(page)
    page.wait_for_timeout(800)
    page.evaluate("() => { window.__inp = true; }")
    page.keyboard.press('Enter'); page.wait_for_timeout(700)
    t = one(page, '#toast')
    C('200줄씩 나눠 보냄 · 서버가 거절하면 연결 탓으로 말하지 않음', page.evaluate("() => window.__big") == [200, 1] and '저장하지 못했어요' in t and '인터넷' not in t, [page.evaluate("() => window.__big"), t])
    page.evaluate("() => { window.__inp = false; window.__big = []; }")
    page.click('[data-rx=sv]'); page.wait_for_timeout(500)
    C('«저장 다시 하기» = 됨', page.evaluate("() => window.__big") == [200, 1] and not page.query_selector('.rxt-end .ng') and not page.query_selector('[data-rx=sv]'), [page.evaluate("() => window.__big"), one(page, '.rxt-end'), one(page, '#toast'), one(page, '.rxt-f')])
    # D1 새로 고침 물음
    goto(page); fast(page)
    listen(page, T_SG); playing(page)
    dl = []
    ask = "() => { var e = new Event('beforeunload', { cancelable: true }); window.dispatchEvent(e); return e.defaultPrevented; }"
    C('표시가 없으면 묻지 않음', not page.evaluate(ask))
    page.keyboard.press('2')
    C('표시만 하고 새로 고치면 물음', page.evaluate(ask))
    page.wait_for_timeout(800)
    page.evaluate("() => { window.__fail.lec_rx_mark = [1500]; }")
    page.keyboard.press('Enter')
    C('저장 중에도 물음', page.evaluate(ask))
    saved(page, 1); page.wait_for_timeout(1900)
    C('저장이 끝나면 묻지 않음', not page.evaluate(ask))
    page.on('dialog', lambda d: (dl.append(d.type), d.accept()))
    page.keyboard.press('3')
    page.reload(); page.wait_for_selector('nav.tabs', timeout=20000)
    C('진짜 새로 고침에서 묻는 창', dl == ['beforeunload'], dl)


BOX = "() => LecMock.staff.rpc('lec_box_list', {}).then(function (r) { r = r.data || r; return r.items.map(function (x) { return [x.id, x.kind, x.folder, x.title, x.n, x.up.length]; }); })"


def box_pick(page, a):
    page.click('[data-act=bxF][data-v="%s"]' % a[0][2])
    for y in a:
        page.check('#bx-r tbody tr:has-text("%s") input' % y[3])
    page.click('[data-act=bxUp]')
    return wait(page, "() => !!document.getElementById('bx-rxw')")


def box_tab(page):
    page.click('[data-act=bxSeg][data-v=box]')
    wait(page, "() => !!document.querySelector('#bx-fl .sx-it')")


def t_post(page, tag):
    C = lambda n, c, d='': check(tag, n, c, d)
    nosave = "() => /말하기 녹음 종류를 저장하지 못했어요/.test((document.getElementById('sd-rxm') || {}).textContent || '')"
    edit = "() => !!document.querySelector('#sd-txt') && document.getElementById('sd-txt').value.length > 10"
    # C5 새 세트 저장 뒤 종류 저장 실패
    goto(page); tab(page)
    new_set(page, GU3, '구문 1강')
    page.click('#sd [data-act=sxCls] >> nth=0')
    page.fill('#sd-rn', '2')
    page.evaluate("() => { window.__fail.lec_rx_set = ['net', 'net']; }")
    save(page)
    t = page.input_value('#sd-nt')
    C('카드에 «녹음 종류 다시 저장» · 공지에 못 넣은 종류와 수 없음', page.evaluate(nosave) and '입해석' not in t and '2문장' not in t and page.evaluate("() => document.activeElement.getAttribute('data-act')") == 'rxRe' and page.locator('#sd .btn.fill').count() == 1, t)
    page.click('[data-act=rxRe]'); page.wait_for_timeout(400)
    C('또 안 되면 단추가 남음', page.evaluate(nosave) and '다시 눌러' in one(page, '#toast'), one(page, '#toast'))
    page.click('[data-act=rxRe]')
    C('되면 알림이 사라지고 공지 글에 들어감', wait(page, "() => !document.getElementById('sd-rxm')") and '입해석 · 쉐도잉을 2문장씩' in page.input_value('#sd-nt'), page.input_value('#sd-nt'))
    page.click('#sd .ntf [data-act=sdClose]'); page.wait_for_timeout(500)
    new_set(page, GU3, '구문 2강')
    page.click('#sd [data-act=sxCls] >> nth=0')
    page.fill('#sd-rn', '2')
    page.evaluate("() => { window.__fail.lec_rx_set = ['net']; }")
    save(page)
    page.click('#sd .ntf [data-act=sdClose]'); page.wait_for_timeout(700)
    page.click('[data-act=sxEdit]'); wait(page, edit)
    C('그냥 닫고 고치기를 열면 고른 그대로', on_chips(page) == ['입해석', '쉐도잉'] and page.input_value('#sd-rn') == '2', [on_chips(page), page.input_value('#sd-rn')])
    k = len(rpc(page, 'lec_rx_set'))
    page.click('[data-act=sxSave]'); wait(page, "() => document.getElementById('sd').hidden"); page.wait_for_timeout(600)
    a = rpc(page, 'lec_rx_set')
    C('저장을 누르면 들어감', len(a) == k + 1 and a[-1]['p_kinds'] == ['ih', 'sh'] and a[-1]['p_n'] == 2 and page.evaluate("() => localStorage.getItem('lec-rx-miss')") is None, a[k:])
    # 못 저장한 종류를 고치기에서 모두 끄고 저장 → 기록도 지움
    new_set(page, GU3, '구문 3강')
    page.click('#sd [data-act=sxCls] >> nth=0')
    page.evaluate("() => { window.__fail.lec_rx_set = ['net']; }")
    save(page)
    page.click('#sd .ntf [data-act=sdClose]'); page.wait_for_timeout(700)
    page.click('[data-act=sxEdit]'); wait(page, edit)
    for v in on_chips(page):
        page.click('#sd [data-act=rxKind]:has-text("%s")' % v)
    page.click('[data-act=sxSave]'); wait(page, "() => document.getElementById('sd').hidden"); page.wait_for_timeout(600)
    k = len(rpc(page, 'lec_rx_set'))
    page.click('[data-act=sxEdit]'); wait(page, edit)
    C('모두 끄고 저장한 뒤 다시 열면 꺼진 그대로', on_chips(page) == [] and page.evaluate("() => localStorage.getItem('lec-rx-miss')") is None, on_chips(page))
    page.fill('#sd-title', '구문 3강 고침')
    page.click('[data-act=sxSave]'); wait(page, "() => document.getElementById('sd').hidden"); page.wait_for_timeout(500)
    C('이름만 고치면 종류를 안 보냄', len(rpc(page, 'lec_rx_set')) == k, rpc(page, 'lec_rx_set')[k:])
    # C6 나눠 올리기
    new_set(page, '\n'.join('w%s%s%s\t뜻%d' % (chr(97 + i // 26 // 26), chr(97 + i // 26 % 26), chr(97 + i % 26), i) for i in range(301)), '긴 어휘')
    page.click('#sd [data-act=rxKind]')
    page.fill('#sd-vn', '7')
    page.click('#sd [data-act=sxCls] >> nth=0')
    page.evaluate("() => { window.__fail.lec_rx_set = ['net', 'net']; }")
    page.click('[data-act=sxSave]')
    wait(page, "() => !!document.getElementById('sd-nt')", None, 15000)
    C('나눠 올리기에서 못 넣으면 공지에 «어휘 말하기» 없음 · 다시 저장 단추', page.evaluate(nosave) and '말하기' not in page.input_value('#sd-nt'), page.input_value('#sd-nt'))
    page.click('[data-act=rxRe]')
    C('다시 저장 = 두 세트 한 번에', wait(page, "() => !document.getElementById('sd-rxm')") and len(rpc(page, 'lec_rx_set')[-1]['p_sets']) == 2 and '세트마다 7개' in page.input_value('#sd-nt'), rpc(page, 'lec_rx_set')[-1:])
    # 저장하는 사이 종류 목록이 늦게 옴 → 안 보인 칩을 기억하지도 보내지도 않음
    page.click('#sd .ntf [data-act=sdClose]')
    page.add_init_script("window.addEventListener('DOMContentLoaded', function () { if (localStorage.getItem('t-late')) window.__fail.lec_rx_list = ['net', 'gate', 'gate', 'gate', 'gate', 'gate', 'gate']; });")
    for box in (False, True):
        page.evaluate("() => localStorage.setItem('t-late', '1')")
        goto(page); tab(page)
        if box:
            y = [z for z in page.evaluate(BOX) if z[1] == 'gu' and not z[5]][:1]
            box_tab(page)
            page.click('[data-act=bxF][data-v="%s"]' % y[0][2])
            page.check('#bx-r tbody tr:has-text("%s") input' % y[0][3])
            page.click('[data-act=bxUp]')
            page.wait_for_selector('#sd [data-act=bxPost]')
            page.click('#sd [data-act=bxCls]:not([disabled]) >> nth=0')
        else:
            new_set(page, GU3, '구문 5강')
            page.click('#sd [data-act=sxCls] >> nth=0')
        no = page.locator('#sd [data-act=rxKind]').count() == 0
        page.evaluate("f => { window.__fail[f] = [1500]; }", 'lec_box_post' if box else 'lec_set_put')
        page.click('[data-act=bxPost]' if box else '[data-act=sxSave]')
        page.wait_for_timeout(300)
        page.evaluate("() => { window.__fail.lec_rx_list = []; window.__gate.forEach(function (f) { f(); }); }")
        done = wait(page, "() => !!document.getElementById('sd-nt')", None, 9000)
        t = page.input_value('#sd-nt') if done else one(page, '#sd-msg')
        C(('보관함 · ' if box else '') + '저장하는 사이 목록이 늦게 와도 기억 · 보냄 · 공지에 없음', no and done and not rpc(page, 'lec_rx_set') and page.evaluate("() => localStorage.getItem('lec-rx-kinds')") is None and '입해석' not in t, [no, done, rpc(page, 'lec_rx_set'), page.evaluate("() => localStorage.getItem('lec-rx-kinds')"), t])
        page.evaluate("() => localStorage.removeItem('t-late')")
        page.click('#sd .ntf [data-act=sdClose]'); page.wait_for_timeout(500)
        if not box:
            new_set(page, GU3, '구문 6강')
            C('다음 새 세트의 칩 = 처음 값(입해석 · 쉐도잉)', on_chips(page) == ['입해석', '쉐도잉'], on_chips(page))
            page.fill('#sd-txt', ''); page.keyboard.press('Escape')
            wait(page, "() => document.getElementById('sd').hidden")
    # D7 목록을 처음에 못 받음
    page.add_init_script("window.addEventListener('DOMContentLoaded', function () { if (localStorage.getItem('t-nolist')) window.__fail.lec_rx_list = ['net', 'net']; });")
    page.evaluate("() => localStorage.setItem('t-nolist', '1')")
    goto(page); tab(page)
    new_set(page, GU3, '구문 1강')
    C('종류를 못 받으면 한 줄 알림 · 다시 불러오기', wait(page, "() => !!document.getElementById('sd-rxe')", None, 3000) and page.locator('#sd [data-act=rxKind]').count() == 0, one(page, '#sd-rxw'))
    page.click('[data-act=rxRl]')
    C('다시 불러오면 칩이 나옴', wait(page, "() => document.querySelectorAll('#sd [data-act=rxKind]').length === 3 && !document.getElementById('sd-rxe')"), one(page, '#sd-rxw'))
    page.evaluate("() => localStorage.removeItem('t-nolist')")
    page.fill('#sd-txt', ''); page.keyboard.press('Escape')
    # C7 예전에 올려 둔 세트 + 새 세트 · 답 못 받고 다시
    goto(page); tab(page)
    x = page.evaluate(BOX)
    gu = [y for y in x if y[1] == 'gu' and not y[5]]
    fo = [gu[0]] + [w for w in x if w[2] == gu[0][2] and w[0] != gu[0][0] and w[1] in ('gu', 'voc') and not w[5]][:1]
    cid = page.evaluate("() => LecMock.staff.rpc('lec_set_list_staff', {}).then(function (r) { r = r.data || r; return r.items[0].class_ids[0]; })")
    old = db(page, 'lec_box_post', {'p_ids': [fo[0][0]], 'p_cls': [cid], 'p_on': None, 'p_test_n': None})['made'][0]['set']
    page.click('[data-act=reload]'); page.wait_for_timeout(800)
    box_tab(page); box_pick(page, fo)
    if fo[1][1] == 'voc':
        page.click('#sd [data-act=rxKind][data-v=vo]')
    page.click('#sd [data-act=bxCls][data-c="%s"]' % cid)
    page.evaluate("() => { window.__fail.lec_box_post = ['lost']; }")
    page.click('[data-act=bxPost]')
    wait(page, "() => /확인하지 못했어요/.test((document.getElementById('sd-msg') || {}).textContent || '')")
    page.click('[data-act=bxPost]')
    C('다시 누르면 공지 카드', wait(page, "() => !!document.getElementById('sd-nt')", None, 9000), one(page, '#sd-msg'))
    page.wait_for_timeout(400)
    ss = db(page, 'lec_rx_list', {})['sets']
    got = [y for z in rpc(page, 'lec_rx_set') for y in z['p_sets']]
    C('예전 세트에는 말하기가 안 켜지고 새 세트에만', old not in ss and old not in got and len(got) == 1, [old, got])
    t = page.input_value('#sd-nt')
    C('공지에도 이번에 올린 것만', fo[1][3] in t and fo[0][3] not in t, t)
    # D9 세트보다 큰 수 = «모두»
    vo = [y for y in x if y[1] == 'voc' and y[4] < 20]
    page.click('#sd .ntf [data-act=sdClose]'); page.wait_for_timeout(500)
    if fo[1][1] == 'voc' and fo[1][4] < 20:
        C('녹음할 수가 세트 수 이상이면 공지에 «모두»', '어휘 말하기(모두 녹음해 제출)' in t, t)
    elif vo:
        page.evaluate("() => document.querySelectorAll('#bx-r tbody input:checked').forEach(function (e) { e.click(); })")
        box_pick(page, vo[:1])
        if not on_chips(page):
            page.click('#sd [data-act=rxKind][data-v=vo]')
        page.click('#sd [data-act=bxCls]:not([disabled]) >> nth=0')
        page.click('[data-act=bxPost]')
        wait(page, "() => !!document.getElementById('sd-nt')", None, 9000)
        C('녹음할 수가 세트 수 이상이면 공지에 «모두»', '어휘 말하기(모두 녹음해 제출)' in page.input_value('#sd-nt'), page.input_value('#sd-nt'))
        page.click('#sd .ntf [data-act=sdClose]')
    else:
        C('20개보다 적은 어휘가 시연 보관함에 있음', False)
    # 13 보관함의 첫 값 · D8 답을 못 받고 닫음
    goto(page); tab(page); box_tab(page)
    big = [y for y in x if y[1] == 'gu' and y[4] > 10 and not y[5]]
    if big:
        box_pick(page, big[:1])
        C('보관함도 10문장을 넘으면 첫 값 10', page.input_value('#sd-rn') == '10', page.input_value('#sd-rn'))
        page.keyboard.press('Escape'); wait(page, "() => document.getElementById('sd').hidden")
        page.evaluate("() => document.querySelectorAll('#bx-r tbody input:checked').forEach(function (e) { e.click(); })")
    box_pick(page, gu[:1])
    page.click('#sd [data-act=bxCls]:not([disabled]) >> nth=0')
    page.evaluate("() => { window.__fail.lec_box_post = ['lost']; }")
    page.click('[data-act=bxPost]')
    wait(page, "() => /확인하지 못했어요/.test((document.getElementById('sd-msg') || {}).textContent || '')")
    page.keyboard.press('Escape')
    C('답을 못 받고 닫아도 종류를 마저 넣고 알림', wait(page, "() => /올라가 있어요 · 말하기 녹음도 넣었어요/.test(document.getElementById('toast').textContent)", None, 5000) and len(rpc(page, 'lec_rx_set')) == 1, [one(page, '#toast'), rpc(page, 'lec_rx_set')])


# ---------------------------------------------------------------- 판면 · 그림
LAY = r"""() => { var h = document.getElementById('sd'), o = [], r = h.getBoundingClientRect();
  if (r.left < -1 || r.right > innerWidth + 1 || r.bottom > innerHeight + 1) o.push(['서랍', Math.round(r.left), Math.round(r.right), Math.round(r.bottom)]);
  h.querySelectorAll('*').forEach(function (e) {
    var c = getComputedStyle(e), b = e.getBoundingClientRect(), t = Array.from(e.childNodes).some(function (n) { return n.nodeType === 3 && n.textContent.trim(); });
    if (!b.width || c.visibility === 'hidden') return;
    if (t && parseFloat(c.fontSize) < 12) o.push(['글자', e.className, c.fontSize]);
    if (t && !e.closest('.rxt-s') && b.right > r.right + 1) o.push(['넘침', e.className, Math.round(b.right - r.right)]);
    if (e.tagName === 'BUTTON' && innerWidth <= 760 && b.height < 43.5 && !/rxt-(c|w)\b/.test(e.className)) o.push(['누를 자리', e.className, Math.round(b.height)]);
  });
  return o; }"""


def t_shots(page, tag):
    C = lambda n, c, d='': check(tag, n, c, d)
    vw = page.viewport_size['width']
    shot = lambda n: page.screenshot(path=os.path.join(SHOTS, 'tea_%s_%d.png' % (n, vw)))
    goto(page, '&rxal=1')
    tab(page)
    pick(page, T_SG)
    if vw < 760:
        page.evaluate("() => { document.querySelector('.sx-r').scrollIntoView(); }")
        page.wait_for_timeout(200)
    shot('table_gu')
    page.click('[data-act=sxRec]')
    playing(page)
    page.wait_for_timeout(1200)
    shot('listen')
    C('닫기 = 오른쪽 위', page.evaluate("() => { var x = document.querySelector('.rxt-hd .x').getBoundingClientRect(), h = document.querySelector('.rxt-hd').getBoundingClientRect(), t = document.querySelector('.rxt-hd .dt').getBoundingClientRect(), s = document.querySelector('.rxt-hd .rxt-seg').getBoundingClientRect(); return h.right - x.right < 30 && x.top - h.top < 24 && (innerWidth > 760 || (x.width === 44 && x.height === 44 && s.top >= t.bottom)); }"))
    C('듣는 중 판면', not page.evaluate(LAY), page.evaluate(LAY)[:8])
    page.wait_for_timeout(700)
    page.keyboard.press('ArrowRight'); page.keyboard.press('2')
    tip = one(page, '.rxt-nt')
    page.keyboard.press('Shift+Digit2')
    page.wait_for_timeout(500)
    shot('again')
    C('«다시»를 달아 길어진 카드가 안 잘림', page.evaluate("() => { var a = document.querySelector('.rxt-l.cur').getBoundingClientRect(), m = document.querySelector('.rxt-m').getBoundingClientRect(); return a.bottom <= m.bottom + 1 && a.top >= m.top - 1; }"))
    C('덩어리 숫자는 넓은 화면만 · 좁은 화면은 누르기 안내', (vw > 760) == page.evaluate("() => { var e = document.querySelector('.rxt-c sup'); return !!e && getComputedStyle(e).display !== 'none'; }") and (vw > 760 or '틀린 덩어리를 누르면 밑줄' in tip), tip)
    if vw < 760:
        g = "() => { var r = document.querySelector('[data-rx=go]').getBoundingClientRect(), f = document.querySelector('.rxt-f').getBoundingClientRect(); return [Math.round(r.width), Math.round(r.top), Math.round(f.width)]; }"
        g0 = page.evaluate(g)
        for i in range(6):
            page.keyboard.press('z')
        C('되돌리기가 사라져도 초록 단추는 그 자리 · 한 줄 전체', page.evaluate(g) == g0 and g0[0] >= g0[2] - 30, [g0, page.evaluate(g)])
        page.keyboard.press('2')
    C('다시 표시 판면', not page.evaluate(LAY), page.evaluate(LAY)[:8])
    page.click('[data-rx=s] >> nth=-1')
    page.wait_for_timeout(500)
    shot('checked')
    page.click('[data-rx=none]')
    shot('none')
    C('안 낸 학생 판면', not page.evaluate(LAY), page.evaluate(LAY)[:8])
    page.click('[data-rx=s] >> nth=0')
    k = 0
    while k < 10 and not page.query_selector('.rxt-end'):
        page.wait_for_timeout(720)
        if k < 2:
            page.keyboard.press('ArrowRight'); page.keyboard.press('3')
        page.click('[data-rx=go]')
        page.wait_for_timeout(60)
        k += 1
    page.wait_for_timeout(300)
    shot('end')
    C('끝 판면', page.query_selector('.rxt-end') and not page.evaluate(LAY), page.evaluate(LAY)[:8])
    page.click('#sd .x')
    wait(page, "() => document.getElementById('sd').hidden")
    pick(page, T_SV)
    if vw < 760:
        page.evaluate("() => { document.querySelector('.sx-r').scrollIntoView(); }")
    page.wait_for_timeout(200)
    shot('table_voc')
    page.click('[data-act=sxRec]')
    playing(page)
    page.wait_for_timeout(900)
    page.keyboard.press('2')
    page.wait_for_timeout(200)
    shot('listen_voc')
    C('어휘 듣기 판면', not page.evaluate(LAY), page.evaluate(LAY)[:8])
    page.keyboard.press('z')
    page.click('#sd .x')
    wait(page, "() => document.getElementById('sd').hidden")
    page.click('[data-act=sxNew]')
    page.wait_for_selector('#sd-txt')
    page.fill('#sd-txt', GU3)
    page.fill('#sd-title', '구문 1강')
    page.click('#sd [data-act=sxCls] >> nth=0')
    page.evaluate("() => { document.getElementById('sd-rxw').scrollIntoView({ block: 'center' }); }")
    page.wait_for_timeout(200)
    shot('put')
    C('새 세트 판면', not [x for x in page.evaluate(LAY) if x[0] == '넘침'], page.evaluate(LAY)[:8])
    page.fill('#sd-txt', '')
    page.keyboard.press('Escape')
    # 보관함 «반에 올리기»
    x = page.evaluate(BOX)
    f = [y for y in x if y[1] == 'gu' and any(z[1] == 'voc' and z[2] == y[2] for z in x)][0]
    box_tab(page)
    box_pick(page, [f, [z for z in x if z[1] == 'voc' and z[2] == f[2]][0]])
    page.click('#sd [data-act=rxKind][data-v=vo]')
    page.click('#sd [data-act=bxCls]:not([disabled]) >> nth=0')
    page.evaluate("() => { document.getElementById('bx-rxw').scrollIntoView({ block: 'center' }); }")
    page.wait_for_timeout(200)
    shot('box')
    C('보관함 창 판면', not [y for y in page.evaluate(LAY) if y[0] == '넘침'], page.evaluate(LAY)[:8])
    page.keyboard.press('Escape')


PARTS = dict(calc=t_calc, media=t_media, listen=t_listen, few=t_few, edge=t_edge, voc=t_voc, put=t_put, box=t_box, table=t_table, old=t_old, hold=t_hold, wire=t_wire, post=t_post, shots=t_shots)
WANT = dict(calc=[(1366, 768)], media=[(1366, 768)], listen=[(1366, 768)], few=[(1366, 768)], edge=[(1366, 768)], voc=[(1366, 768)], put=[(1366, 768)], box=[(1366, 768)], table=[(1280, 800), (390, 844)], old=[(1366, 768)], hold=[(1366, 768)], wire=[(1366, 768)], post=[(1366, 768)], shots=[(1366, 768), (1920, 1080), (390, 844)])


def main():
    names = [n for n in PARTS if not ONLY or n in ONLY]
    with Serve():
        with sync_playwright() as pw:
            b = pw.chromium.launch(args=['--disable-gpu', '--disable-extensions', '--autoplay-policy=document-user-activation-required', '--mute-audio'])
            try:
                for n in names:
                    for vw, vh in WANT[n]:
                        tag, t0 = '%d %s' % (vw, n), time.time()
                        errs, outside = [], []
                        ctx = b.new_context(viewport={'width': vw, 'height': vh}, locale='ko-KR', timezone_id='Asia/Seoul', has_touch=vw < 760, is_mobile=vw < 760)
                        ctx.add_init_script("try { if (!localStorage.getItem('hc-set-cls')) localStorage.setItem('hc-set-cls', '*'); } catch (e) {}")   # FD1 «모든 세트»에서 시작
                        ctx.add_init_script(SPY)
                        page = ctx.new_page()
                        page.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'i.ytimg.com' not in str((m.location or {}).get('url') or '') else None)
                        page.on('pageerror', lambda e: errs.append('pageerror ' + str(e)))
                        page.on('request', lambda r: outside.append(r.url) if not r.url.startswith((ORIGIN + '/', 'about:', 'data:', 'blob:', 'https://i.ytimg.com/')) else None)
                        try:
                            PARTS[n](page, tag)
                        except Exception:
                            check(tag, '끝까지 돎', False, traceback.format_exc()[-900:])
                        check(tag, '콘솔 오류 0 · 바깥 요청 0', not errs and not outside, errs[:4] + outside[:4])
                        ctx.close()
                        print('[%s] %.1f초' % (tag, time.time() - t0))
            finally:
                b.close()
    bad = [r for r in RES if not r[0]]
    print('통과 %d / %d' % (len(RES) - len(bad), len(RES)))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
