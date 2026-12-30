# -*- coding: utf-8 -*-
"""TP1 «선생님 폰 알림»(12-26 · CLAUDE.md «선생님 폰 알림» 절) 시험 — 관리 앱(class-admin.html) · 알림 일꾼(class-staff-sw.js) · 히즈어학원 앱의 일꾼 지우기.

실행: py -3 _check/class_tp1_e2e.py [demo] [open] [sw] [real] [wk] [wkopen] [idx] [shots=<폴더>]
  demo = ?demo=1 · 안드로이드 폰 흉내(Chromium 390) · 카드 · 켜기 · 설치 안내 / open = 눌러서 열기(흉내 서버 = 아래 FAKE_TP · 서버 함수 lec_tp_* 의 답 꼴 그대로)
  sw   = 진짜 알림 일꾼에 푸시를 넣어 뜨는 글 · 누르면 여는 주소
  real = 로그인 화면 있는 진짜 길(supabase 를 가짜로 바꿔 끼움) · 로그인 · 로그아웃 · 다른 선생님
  wk · wkopen = demo · open 의 아이폰 쪽(WebKit 390)
  idx  = index.html 이 켜질 때 학생 앱 · 선생님 폰 알림 일꾼을 남기는지(그 함수만 떼어 돌림)
실제 서버에는 아무것도 안 보냄 · 이름은 class-mock 의 시연 이름만.
"""
import sys, os, re, json

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding='utf-8')
from playwright.sync_api import sync_playwright
from class_serve import Serve, ORIGIN, REPO, out

ARGS = sys.argv[1:]
ONLY = set(a for a in ARGS if '=' not in a) or {'demo', 'open', 'sw', 'real', 'wk', 'wkopen', 'idx'}
SHOTS = next((a.split('=', 1)[1] for a in ARGS if a.startswith('shots=')), '')
BASE = ORIGIN + '/class-admin.html'
UA_A = 'Mozilla/5.0 (Linux; Android 15; SM-S931N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Mobile Safari/537.36'
UA_S = 'Mozilla/5.0 (Linux; Android 15; SM-S931N) AppleWebKit/537.36 (KHTML, like Gecko) SamsungBrowser/28.0 Chrome/130.0.0.0 Mobile Safari/537.36'
UA_K = UA_A + ' KAKAOTALK/25.10.0 (INAPP)'
UA_D = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36'
UA_P = 'Mozilla/5.0 (iPad; CPU OS 16_3 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.3 Mobile/15E148 Safari/604.1'
UA_I = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/26.0 Mobile/15E148 Safari/604.1'
UA_I27, UA_I18 = UA_I.replace('Version/26.0', 'Version/27.0'), UA_I.replace('Version/26.0', 'Version/18.6')   # iOS 27 도 «18_6»처럼 굳은 글자로 적힘 → 판은 Version 으로만
R1 = '00000000-0a01-4111-8111-1111111111%02d'
R2 = '00000000-0a02-4222-8222-2222222222%02d'
KEY = 'BNcRdreALRFXTkOOUHK1EtK2wtaz5Ry4YfYCA_0QTpQtUbVlUls0VJXg7A8u-Ts1XbjhazAkj7I99e8QcYP7DkM'
RES = []


def check(tag, name, cond, detail=''):
    ok = bool(cond)
    RES.append((ok, tag, name))
    print(('ok  ' if ok else 'FAIL') + ' [%s] %s' % (tag, name) + ('' if ok else '  · ' + str(detail)[:900]), flush=True)


def wait_js(pg, js, arg=None, timeout=6000):
    try:
        pg.wait_for_function(js, arg=arg, timeout=timeout)
        return True
    except Exception:
        return False


def shot(pg, name):
    if SHOTS:
        os.makedirs(SHOTS, exist_ok=True)
        pg.wait_for_timeout(350)
        pg.screenshot(path=os.path.join(SHOTS, name))


# 흉내 서버: SQL lec_tp_state · save · off · open · mode 와 같은 답 꼴
FAKE_TP = r"""
;(function () {
  var K = '__tpfake', T;
  try { T = JSON.parse(localStorage.getItem(K) || 'null'); } catch (e) { T = null; }
  T = T || { mode: 'test', off: false, gone: false, slow: 0, subs: {}, rings: {}, log: [] };
  window.__tp = T;
  function sv() { localStorage.setItem(K, JSON.stringify(T)); }
  function any(u) { for (var k in T.subs) { if (T.subs[k] === u) return true; } return false; }
  window.__tpRpc = function (fn, a, u, admin) {
    T.log.push([fn, a]); sv();
    var can = !T.off && (T.mode === 'on' || (T.mode === 'test' && admin)), r;
    if (T.gone) return Promise.reject({ code: 'PGRST202', status: 404, message: 'Could not find the function' });
    if (fn === 'lec_tp_state') { r = { ok: true, can: can, key: '%KEY%', admin: admin, mine: !!(a.p_ep && T.subs[a.p_ep] === u), any: any(u) }; if (admin) r.mode = T.mode; }
    else if (fn === 'lec_tp_save') { if (!can) r = { ok: false, err: 'off' }; else if (!/^[A-Za-z0-9_-]{87}$/.test(a.p_p256dh) || !/^[A-Za-z0-9_-]{22}$/.test(a.p_auth)) r = { ok: false, err: 'bad' }; else { T.subs[a.p_ep] = u; r = { ok: true, test: !a.p_quiet && !T.again }; if (!a.p_quiet && !T.manual) T.again = true; sv(); } }
    else if (fn === 'lec_tp_off') { delete T.subs[a.p_ep]; sv(); r = { ok: true, n: 1 }; }
    else if (fn === 'lec_tp_mode') { if (!admin) r = { ok: false, err: 'forbidden' }; else { T.mode = a.p_mode; sv(); r = { ok: true, mode: T.mode }; } }
    else if (fn === 'lec_tp_open') r = T.rings[a.p_id] || { ok: false, err: 'none' };
    return new Promise(function (res) {
      function out() { res(JSON.parse(JSON.stringify(r))); }
      function gate() { if (window.__tpgo) out(); else setTimeout(gate, 40); }
      if (fn === 'lec_tp_state' && T.hold) { window.__tpheld = (window.__tpheld || 0) + 1; gate(); } else setTimeout(out, T.slow || 0);
    });
  };
  if (window.LecMock && LecMock.staff) {
    var old = LecMock.staff.rpc, m = /[?&]as=(\w+)/.exec(location.search), u = m ? m[1] : 'benjamin';
    LecMock.staff.rpc = function (fn, a) { return fn.indexOf('lec_tp_') === 0 ? window.__tpRpc(fn, a || {}, u, u === 'benjamin') : old.apply(LecMock.staff, arguments); };
  }
})();
""".replace('%KEY%', KEY)

# 폰 흉내: 홈 화면 앱(display-mode) · 허락 상태 · 푸시 구독(헤드리스에는 푸시 서버가 없음)
PHONE = r"""
(function (o) {
  var mm = window.matchMedia.bind(window);
  window.matchMedia = function (q) { if (/display-mode: *standalone/.test(q)) { var r = mm('all'); return o.app ? r : mm('not all'); } return mm(q); };
  if (o.ios) { try { Object.defineProperty(navigator, 'standalone', { get: function () { return !!o.app; } }); Object.defineProperty(navigator, 'platform', { get: function () { return 'iPhone'; } }); } catch (e) {} }
  if (o.nopush) { try { delete window.PushManager; } catch (e) {} try { Object.defineProperty(window, 'PushManager', { value: undefined }); } catch (e) {} return; }
  function P() { return localStorage.getItem('__perm') || o.perm || 'default'; }
  var N = window.Notification || function () {};
  Object.defineProperty(N, 'permission', { configurable: true, get: P });
  window.__asked = 0;
  N.requestPermission = function (cb) { window.__asked += 1; if (P() === 'default') localStorage.setItem('__perm', o.answer || 'granted'); var p = P(); if (o.never) return new Promise(function () {}); if (o.cbonly) { setTimeout(function () { cb(p); }, 20); return undefined; } return new Promise(function (r) { setTimeout(function () { r(p); if (cb) cb(p); }, 20); }); };
  if (!window.Notification) window.Notification = N;
  var B = function (n) { var a = new Uint8Array(n), i; for (i = 0; i < n; i += 1) a[i] = (i * 7 + 4) & 255; if (n === 65) a[0] = 4; return a.buffer; };
  function S(ep) { return { endpoint: ep, options: {}, getKey: function (k) { return B(k === 'auth' ? 16 : 65); }, unsubscribe: function () { localStorage.removeItem('__sub'); return Promise.resolve(true); } }; }
  var pm = { getSubscription: function () { var e = localStorage.getItem('__sub'); return Promise.resolve(e ? S(e) : null); },
    subscribe: function (a) { if (localStorage.getItem('__subfail')) return Promise.reject(new Error('x')); if (!a || a.userVisibleOnly !== true || !(a.applicationServerKey && a.applicationServerKey.length === 65)) return Promise.reject(new Error('key')); var e = 'https://fcm.googleapis.com/fcm/send/p' + (+(localStorage.getItem('__subn') || 0) + 1); localStorage.setItem('__subn', +(localStorage.getItem('__subn') || 0) + 1); localStorage.setItem('__sub', e); return Promise.resolve(S(e)); } };
  if (!window.PushManager) window.PushManager = function () {};
  if (o.fakesw || !navigator.serviceWorker) {
    var reg = null, ls = [], c = { register: function (u, x) { reg = { active: {}, scope: new URL(x.scope, location.href).href, pushManager: pm, getNotifications: function () { return Promise.resolve([]); } }; localStorage.setItem('__reg', reg.scope); c.__u = u; return Promise.resolve(reg); },
      getRegistration: function () { var s = localStorage.getItem('__reg'); return Promise.resolve(reg || (s ? { active: {}, scope: s, pushManager: pm, getNotifications: function () { return Promise.resolve([]); } } : undefined)); },
      addEventListener: function (t, f) { ls.push(f); }, get ready() { return Promise.resolve(reg); } };
    window.__swmsg = function (d) { ls.forEach(function (f) { f({ data: d }); }); };
    Object.defineProperty(navigator, 'serviceWorker', { configurable: true, get: function () { return c; } });
  } else {
    Object.defineProperty(ServiceWorkerRegistration.prototype, 'pushManager', { configurable: true, get: function () { return pm; } });
    window.__swmsg = function (d) { navigator.serviceWorker.dispatchEvent(new MessageEvent('message', { data: d })); };
  }
})(%s);
"""


def ctx_of(br, ua=UA_A, w=390, h=844, mobile=True, **o):
    kw = dict(viewport={'width': w, 'height': h}, user_agent=ua, service_workers='allow')
    if mobile:
        kw.update(has_touch=True, is_mobile=True, device_scale_factor=2)
    c = br.new_context(**kw)
    c.add_init_script("try { if (!localStorage.getItem('hc-set-cls')) localStorage.setItem('hc-set-cls', '*'); } catch (e) {}")   # FD1 «모든 세트»에서 시작
    c.add_init_script(PHONE % json.dumps(o))

    def mock(rt):
        r = rt.fetch()
        rt.fulfill(response=r, body=r.text() + FAKE_TP)
    c.route('**/class-mock.js*', mock)
    c.route(re.compile(r'^https?://(?!127\.0\.0\.1)'), lambda rt: rt.abort())
    pg = c.new_page()
    pg._errs = []
    pg.on('pageerror', lambda e: pg._errs.append(str(e)[:300]))
    return c, pg


def goto(pg, q='?demo=1'):
    pg.goto('about:blank')
    pg.goto(BASE + q)
    pg.wait_for_selector('nav.tabs', timeout=20000)
    pg.wait_for_timeout(250)


def tp(pg, js):
    return pg.evaluate("(function(){ var T = window.__tp; %s; localStorage.setItem('__tpfake', JSON.stringify(T)); return T; })()" % js)


CARD = "() => { var c = document.querySelector('.tpc'); return c ? c.innerText.replace(/\\s+/g, ' ').trim() : ''; }"
TOAST = "() => { var t = document.getElementById('toast'); return t && /\\bon\\b/.test(t.className) ? t.textContent : ''; }"
WIDE = "() => document.documentElement.scrollWidth - document.documentElement.clientWidth"


def log_of(pg, fn):
    return [x for x in pg.evaluate("() => window.__tp.log") if x[0] == fn]


def toast_is(pg, t):
    return wait_js(pg, "(t) => { var e = document.getElementById('toast'); return !!e && /\\bon\\b/.test(e.className) && e.textContent.indexOf(t) >= 0; }", t)


def suite_demo(br, tag, ios=False):
    ua = UA_I if ios else UA_A
    o = dict(ios=ios, fakesw=ios)
    # ── 1. PC = 그대로 · 서버에도 안 물음
    if not ios:
        c, pg = ctx_of(br, ua='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36', w=1280, h=900, mobile=False, app=True)
        goto(pg)
        check(tag, 'PC(설치한 앱이어도) = 카드 없음 · 서버에 안 물음', pg.evaluate(CARD) == '' and not log_of(pg, 'lec_tp_state'), pg.evaluate(CARD))
        check(tag, 'PC = 앱 정보 연결 없음(설치 단추가 안 생김)', pg.evaluate("() => document.querySelectorAll('link[rel=manifest]').length") == 0)
        check(tag, 'PC = 자바스크립트 오류 0', not pg._errs, pg._errs)
        c.close()
        c, pg = ctx_of(br, ua=UA_D, w=1180, h=820, app=True)
        goto(pg)
        check(tag, '안드로이드 태블릿의 «PC 화면» 꼴 = 카드 있음', '이 폰으로 알림 받기' in pg.evaluate(CARD), pg.evaluate(CARD))
        c.close()
        c, pg = ctx_of(br, ua=UA_D, w=1280, h=820, mobile=False, app=True)
        goto(pg)
        check(tag, '손가락이 없는 리눅스 PC = 카드 없음', pg.evaluate(CARD) == '', pg.evaluate(CARD))
        c.close()
    # ── 2. 홈 화면 앱 · 원장님: 카드 → 누름 → 저장 · 알림 → «선생님들도» → 끝
    c, pg = ctx_of(br, ua=ua, app=True, **o)
    goto(pg)
    t = pg.evaluate(CARD)
    check(tag, '앱 정보 연결 하나 · 이 앱의 것', pg.evaluate("() => { var a = document.querySelectorAll('link[rel=manifest]'); return a.length === 1 && /class-admin\\.webmanifest$/.test(a[0].href); }"))
    check(tag, '카드 글(원장님)', '영상 질문' in t and '와요. 알림을 켜지 않은 선생님 반의 질문과 대화도 와요.' in t and '원장님 반과' not in t and t.startswith('질문과 대화가 오면 이 폰으로 알려 드려요') and '원장님께 온 대화' in t and '이 폰으로 알림 받기' in t and '나중에' in t, t)
    check(tag, '카드 = 바탕 · 테두리 있는 칸 · 글은 왼쪽 맞춤', pg.evaluate("() => { var c = getComputedStyle(document.querySelector('.tpc')), p = getComputedStyle(document.querySelector('.tpx p')); return c.backgroundColor === 'rgb(254, 252, 246)' && c.borderTopWidth === '1px' && p.textAlign === 'left'; }"))
    check(tag, '카드 = «오늘» 맨 위(할 일 위)', pg.evaluate("() => { var a = document.querySelector('.tpc'), b = document.querySelector('.todo'); return !!a && !!b && a.getBoundingClientRect().top < b.getBoundingClientRect().top; }"))
    b = pg.evaluate("() => { var b = document.querySelector('.tpc [data-act=tpOn]').getBoundingClientRect(); return [b.height, b.width, document.querySelector('.tpc').getBoundingClientRect().width]; }")
    check(tag, '단추 높이 44 이상 · 옆 넘침 없음', b[0] >= 44 and pg.evaluate(WIDE) <= 0, (b, pg.evaluate(WIDE)))
    shot(pg, tag + '_1_card_boss.png')
    if not ios:   # 원장님이 맡은 반이 있을 때의 글(시연 자료의 Dana 반을 원장님 반으로)
        c2, p2 = ctx_of(br, ua=ua, app=True, **o)
        a = "{ id: 'c-g2b', name: '고2 B반', owner: 'Dana',"
        def mine(own):
            def h(rt):
                r = rt.fetch()
                assert r.text().count(a) == 1
                rt.fulfill(response=r, body=r.text().replace(a, a.replace("'Dana'", "'%s'" % own)) + FAKE_TP)
            return h
        for own in ('Benjamin', '관리자'):
            c2.unroute('**/class-mock.js*')
            c2.route('**/class-mock.js*', mine(own))
            goto(p2)
            t2 = p2.evaluate(CARD)
            check(tag, '카드 글(원장님 반이 있을 때 · 담임 칸 = %s)' % own, '원장님 반과 알림을 켜지 않은 선생님 반의 질문과 대화도 와요.' in t2, t2)
        c2.close()
    pg.click('[data-act=tpOn]')
    check(tag, '누름 → «이 폰으로 알림이 와요»', toast_is(pg, '이 폰으로 알림이 와요'), pg.evaluate(TOAST))
    sv = log_of(pg, 'lec_tp_save')
    check(tag, '저장 1번 · 시험 알림 있음(quiet 아님) · 열쇠 꼴', len(sv) == 1 and sv[0][1]['p_quiet'] is False and sv[0][1]['p_ep'].startswith('https://'), sv)
    t = pg.evaluate(CARD)
    check(tag, '켠 뒤 카드 = «알림이 잘 왔나요?» · 두 단추', t.startswith('알림이 잘 왔나요?') and '선생님들도 켜게 하기' in t and '알림 다시 받아 보기' in t, t)
    shot(pg, tag + '_2_card_all.png')
    pg.click('[data-act=tpOn]')
    check(tag, '1분 안에 또 누름 = «방금 보냈어요»', toast_is(pg, '방금 보냈어요. 1분 뒤에 다시 눌러 주세요'), pg.evaluate(TOAST))
    check(tag, '«알림 다시 받아 보기» = 다시 저장(같은 폰 주소)', wait_js(pg, "() => window.__tp.log.filter(function (x) { return x[0] === 'lec_tp_save'; }).length === 2") and len(tp(pg, '')['subs']) == 1, tp(pg, '')['subs'])
    wait_js(pg, "() => { var b = document.querySelector('[data-act=tpAll]'); return b && !b.disabled; }")
    pg.click('[data-act=tpAll]')
    check(tag, '«선생님들도 켜게 하기» → 모두 켤 수 있음 · 카드 사라짐', toast_is(pg, '이제 선생님들도 켤 수 있어요') and pg.evaluate(CARD) == '' and tp(pg, '')['mode'] == 'on', (pg.evaluate(CARD), pg.evaluate(TOAST)))
    goto(pg)
    check(tag, '다시 열어도 카드 없음 · 다시 저장 안 함', pg.evaluate(CARD) == '' and len(log_of(pg, 'lec_tp_save')) == 2, pg.evaluate(CARD))
    # 서버에서 지워짐 = 조용히 다시 등록
    tp(pg, 'T.subs = {}')
    goto(pg)
    ok = wait_js(pg, "() => window.__tp.log.filter(function (x) { return x[0] === 'lec_tp_save' && x[1].p_quiet === true; }).length === 1")
    check(tag, '서버에 주소가 없어졌으면 조용히 다시 등록(시험 알림 없이)', ok and pg.evaluate(CARD) == '', log_of(pg, 'lec_tp_save'))
    # 같은 폰에 다른 선생님(Joey) = 앞사람 구독을 풀고 카드부터
    goto(pg, '?demo=1&as=joey')
    wait_js(pg, "() => !localStorage.getItem('__sub')")
    t = pg.evaluate(CARD)
    check(tag, '다른 선생님이 들어옴 = 앞사람 구독 풂 · 카드(선생님 글)', pg.evaluate("() => localStorage.getItem('__sub')") is None and '우리 반 학생의 질문과 히즈톡, 원장님 전달 사항과 상담 기록이 와요.' in t, t)
    shot(pg, tag + '_3_card_teacher.png')
    pg.click('[data-act=tpLater]')
    check(tag, '«나중에» = 카드 접힘 · 다시 열어도 없음', pg.evaluate(CARD) == '', pg.evaluate(CARD))
    goto(pg, '?demo=1&as=joey')
    check(tag, '«나중에» 뒤 다시 열어도 없음', pg.evaluate(CARD) == '', pg.evaluate(CARD))
    pg.evaluate("() => localStorage.setItem('his-cla-tp-later', String(Date.now() - 8 * 86400000))")
    goto(pg, '?demo=1&as=joey')
    check(tag, '이레가 지나면 다시 보임', pg.evaluate(CARD) != '', '')
    # 구독 실패 = 한 줄 알림 · 단추 그대로
    pg.evaluate("() => localStorage.setItem('__subfail', '1')")
    pg.click('[data-act=tpOn]')
    check(tag, '구독 실패 = «켜지 못했어요» · 단추 다시 눌림', toast_is(pg, '알림을 켜지 못했어요') and wait_js(pg, "() => { var b = document.querySelector('[data-act=tpOn]'); return b && !b.disabled; }"), pg.evaluate(TOAST))
    pg.evaluate("() => localStorage.removeItem('__subfail')")
    # 시험 단계의 선생님 · 꺼짐 · 옛 서버 = 아무것도 없음
    tp(pg, "T.mode = 'test'")
    goto(pg, '?demo=1&as=joey')
    check(tag, '시험 단계 = 선생님께는 카드 없음', pg.evaluate(CARD) == '', pg.evaluate(CARD))
    # 서버 답이 1.5초보다 늦음 = 첫 화면은 카드 없이 · 늦은 답이 오면 카드 · 할 일이 있으면 뒷일도
    tp(pg, "T.mode = 'on'; T.hold = true; T.subs = {}")
    pg.evaluate("() => { localStorage.removeItem('his-cla-tp-later'); localStorage.setItem('his-cla-tp', 'x'); localStorage.setItem('__sub', 'https://fcm.googleapis.com/fcm/send/old'); }")
    goto(pg, '?demo=1&as=joey')
    ok = wait_js(pg, "() => window.__tpheld > 0 && !!document.querySelector('.todo, .tdc, .tds, #main h2, main h2')", timeout=20000)
    pg.wait_for_timeout(1900)
    a = pg.evaluate(CARD)
    pg.evaluate('() => { window.__tpgo = true; }')
    check(tag, '늦은 답 = 첫 화면에는 없다가 맨 위를 보고 있으면 카드', ok and a == '' and wait_js(pg, "() => !!document.querySelector('.tpc')"), (ok, a))
    check(tag, '늦은 답이어도 앞사람 구독을 풂', wait_js(pg, "() => !localStorage.getItem('__sub')"))
    goto(pg, '?demo=1&as=joey')
    wait_js(pg, "() => window.__tpheld > 0", timeout=20000)
    pg.wait_for_timeout(1900)
    pg.evaluate("() => { document.body.style.minHeight = '3000px'; window.scrollTo(0, 400); }")
    wait_js(pg, '() => window.scrollY > 200')
    pg.evaluate('() => { window.__tpgo = true; }')
    pg.wait_for_timeout(700)
    a = pg.evaluate(CARD)
    pg.evaluate("() => { var b = document.querySelector('[data-act=tab][data-v=lec]'); b.click(); b = document.querySelector('[data-act=tab][data-v=today]'); b.click(); }")
    check(tag, '늦은 답 · 아래를 보는 중 = 끼어들지 않고 다음에 그릴 때', a == '' and pg.evaluate(CARD) != '', a)
    tp(pg, 'T.hold = false')
    tp(pg, 'T.gone = true; T.log = []')
    goto(pg)
    pg.evaluate("() => { var b = document.querySelector('[data-act=reload]'); if (b) b.click(); }")
    pg.wait_for_timeout(500)
    check(tag, '옛 서버(함수 없음) = 카드 없음 · 한 번만 물음', pg.evaluate(CARD) == '' and len(log_of(pg, 'lec_tp_state')) == 1, log_of(pg, 'lec_tp_state'))
    check(tag, '오류 0', not pg._errs, pg._errs)
    c.close()
    # ── 3. 막아 둠 · 답을 안 함 · 부름 꼴
    c, pg = ctx_of(br, ua=ua, app=True, perm='denied', **o)
    goto(pg)
    t = pg.evaluate(CARD)
    check(tag, '막아 둔 폰 = 켜는 길(폰 설정)', '이 폰에서 알림이 막혀 있어요' in t and ('알림 허용' in t if ios else '앱 정보' in t) and '이 폰으로 알림 받기' not in t, t)
    shot(pg, tag + '_4_denied.png')
    c.close()
    c, pg = ctx_of(br, ua=ua, app=True, answer='denied', **o)
    goto(pg)
    pg.click('[data-act=tpOn]')
    check(tag, '허락 창에서 «허용 안 함» = 켜는 길로 바뀜 · 저장 안 함', wait_js(pg, "() => { var c = document.querySelector('.tpc'); return !!c && c.innerText.indexOf('막혀 있어요') >= 0; }") and not log_of(pg, 'lec_tp_save'), pg.evaluate(CARD))
    c.close()
    c, pg = ctx_of(br, ua=ua, app=True, cbonly=True, **o)
    goto(pg)
    pg.click('[data-act=tpOn]')
    check(tag, '옛 부름 꼴 허락 창도 됨', toast_is(pg, '이 폰으로 알림이 와요'), pg.evaluate(TOAST))
    c.close()
    if ios:
        c, pg = ctx_of(br, ua=ua, app=True, ios=True, nopush=True)
        goto(pg)
        t = pg.evaluate(CARD)
        check(tag, 'iOS 16.4 앞 = 소프트웨어 업데이트 안내', '아이폰은 iOS 16.4부터' in t, t)
        c.close()
        c, pg = ctx_of(br, ua=UA_P, w=820, h=1180, app=True, ios=True, nopush=True)
        goto(pg)
        t = pg.evaluate(CARD)
        check(tag, '아이패드 = «아이패드는 iPadOS 16.4부터»', '아이패드는 iPadOS 16.4부터' in t and '아이폰' not in t, t)
        c.close()
    # ── 4. 폰 브라우저 = 설치 안내
    cases = [('사파리 26', UA_I, ['오른쪽 아래', '공유', '홈 화면에 추가', '«더 보기»', '추가']), ('사파리 27', UA_I27, ['주소 왼쪽', '공유', '맨 아래', '더 보기', '홈 화면에 추가', '추가']), ('사파리 18', UA_I18, ['화면 아래 가운데', '공유', '홈 화면에 추가', '추가'])] if ios else [
        ('크롬', UA_A, ['홈 화면에 추가', '설치', '새 아이콘으로 열어', '메뉴에 «히즈어학원 열기»가 보이면']), ('삼성 인터넷', UA_S, ['크롬으로 열기']), ('카카오톡', UA_K, ['카카오톡 안에서는', '다른 브라우저로 열기'])]
    for nm, u, want in cases:
        c, pg = ctx_of(br, ua=u, app=False, **o)
        goto(pg)
        t = pg.evaluate(CARD)
        check(tag, '%s = 홈 화면 추가 안내' % nm, all(x in t for x in want) and (not ios or (('웹 앱으로 열기' in t) == (u != UA_I18) and ('⋯ 가 없으면 ≡ 또는 공유부터' in t) == (u == UA_I))) and '이 폰으로 알림 받기' not in t and pg.evaluate(WIDE) <= 0, t)
        shot(pg, tag + '_5_inst_%d.png' % cases.index((nm, u, want)))
        if nm == '크롬':
            pg.evaluate("() => { var e = new Event('beforeinstallprompt', { cancelable: true }); e.prompt = function () { window.__pr = 1; }; e.userChoice = Promise.resolve({ outcome: 'accepted' }); window.dispatchEvent(e); window.__pd = e.defaultPrevented; }")
            check(tag, '설치 창을 쓸 수 있으면 단추 하나로', wait_js(pg, "() => !!document.querySelector('[data-act=tpInst]') && !document.querySelector('.tpo')") and pg.evaluate('() => window.__pd') is True, pg.evaluate(CARD))
            pg.click('[data-act=tpInst]')
            check(tag, '누름 = 설치 창 → «추가했어요»', wait_js(pg, "() => window.__pr === 1 && document.querySelector('.tpc').innerText.indexOf('홈 화면에 추가했어요') >= 0"), pg.evaluate(CARD))
            tp(pg, "T.subs = { 'https://x/other': 'benjamin' }")
            goto(pg)
            check(tag, '이미 앱에서 켠 분 = 브라우저에 설치 안내 없음', pg.evaluate(CARD) == '', pg.evaluate(CARD))
        c.close()


def kst(m):
    from datetime import datetime, timedelta, timezone
    return (datetime.now(timezone(timedelta(hours=9))) + timedelta(minutes=m)).strftime('%Y.%m.%d %H:%M')


def suite_open(br, tag, ios=False):
    ua, o = (UA_I if ios else UA_A), dict(ios=ios, fakesw=ios)
    # ── 5. 알림을 눌러 들어옴
    c, pg = ctx_of(br, ua=ua, app=True, perm='granted', **o)
    goto(pg)
    pg.evaluate("() => LecMock.reset()")
    goto(pg)
    pg.evaluate("() => document.querySelector('.side [data-act=tab][data-v=qna], [data-act=tab][data-v=qna]').click()")
    wait_js(pg, "() => !!document.querySelector('[data-th]')")
    qs = pg.evaluate("() => Array.prototype.map.call(document.querySelectorAll('[data-th]'), function (a) { return a.getAttribute('data-th'); })")
    pg.evaluate("() => { var b = document.querySelector('[data-act=voSeg][data-v=v]'); if (b) b.click(); }")
    wait_js(pg, "() => !!document.querySelector('.vlist .vi')")
    vs = pg.evaluate("() => Array.prototype.map.call(document.querySelectorAll('.vlist .vi'), function (a) { return [a.getAttribute('data-q'), a.querySelector('.vi-2') ? a.querySelector('.vi-2').innerText : a.innerText]; })")
    check(tag, '시연 자료: 질문 2 · 대화 3 이상', len(qs) >= 2 and len(vs) >= 3, (len(qs), len(vs)))
    tx = '이번 주 금요일은 «단어 시험»을 먼저 봅니다.\n<b>교재 3과</b>까지 준비해 주세요.\n고맙습니다.'
    rings = {
        R1 % 1: {'ok': True, 'kind': 'new', 'items': [{'k': 'q', 'id': qs[-1], 'lecture': 'x'}]},
        R1 % 2: {'ok': True, 'kind': 'new', 'items': [{'k': 'v', 'id': vs[-1][0]}]},
        R1 % 3: {'ok': True, 'kind': 'new', 'items': [{'k': 'q', 'id': qs[0], 'lecture': 'x'}, {'k': 'q', 'id': qs[1], 'lecture': 'x'}]},
        R1 % 4: {'ok': True, 'kind': 'new', 'items': [{'k': 'v', 'id': vs[0][0]}, {'k': 'v', 'id': vs[1][0]}]},
        R1 % 5: {'ok': True, 'kind': 'test', 'items': []},
        R1 % 6: {'ok': True, 'kind': 'new', 'items': []},
        R1 % 7: {'ok': True, 'kind': 'new', 'items': [{'k': 'q', 'id': '11111111-1111-4111-8111-111111111111', 'lecture': 'x'}]},
        R1 % 8: {'ok': True, 'kind': 'new', 'items': [{'k': 'q', 'id': qs[0], 'lecture': 'x'}, {'k': 'v', 'id': vs[0][0]}]},
        R2 % 1: {'ok': True, 'kind': 'new', 'items': [{'k': 'n', 'tx': tx, 'at': '2026.12.05'}]},
        R2 % 3: {'ok': True, 'kind': 'new', 'items': [{'k': 'n', 'tx': tx, 'at': kst(-3)}, {'k': 'c', 'tx': tx, 'at': '2026.1.5 09:07', 'who': '관리자', 'nm': ''}, {'k': 'n', 'tx': tx, 'at': ''}, {'k': 'n', 'tx': tx, 'at': '엉뚱한 값'}]},
        R2 % 2: {'ok': True, 'kind': 'new', 'items': [{'k': 'q', 'id': qs[0], 'lecture': 'x'}, {'k': 'v', 'id': vs[0][0]}, {'k': 'n', 'tx': tx, 'at': '2026.12.04'},
                                                      {'k': 'c', 'tx': '어머니와 통화함. 숙제 양을 줄이기로.', 'at': '2026.12.03 14:05', 'who': '관리자', 'nm': '이바다'},
                                                      {'k': 'r', 'by': 'Joey', 'cat': '건의', 'tx': '긴 글 ' * 120, 'at': '2026-12-24T01:00:00Z'}]},
    }
    tp(pg, 'T.rings = %s' % json.dumps(rings, ensure_ascii=False))
    foc = "(id) => { var a = document.querySelector('[data-th=\"' + id + '\"]'); if (!a) return false; var r = a.getBoundingClientRect(); return r.bottom > 40 && r.top < innerHeight - 40; }"
    goto(pg, '?demo=1#t=' + R1 % 1)
    check(tag, '새로 연 창 #t= → 그 질문이 화면에', wait_js(pg, foc, qs[-1]) and pg.evaluate('() => location.hash') == '', pg.evaluate('() => location.href'))
    shot(pg, tag + '_6_open_q.png')
    goto(pg, '?demo=1#t=' + R1 % 2)
    vsel = "(id) => { var a = document.querySelector('.vdet article'); if (!a || a.getAttribute('data-vo') !== id) return false; var r = a.getBoundingClientRect(); return r.top < innerHeight * 0.6 && r.bottom > 0; }"
    check(tag, '대화 하나 → 그 대화가 화면에(폰 = 목록을 지나 바로)', wait_js(pg, vsel, vs[-1][0]), pg.evaluate("() => { var a = document.querySelector('.vdet article'); return a && [a.getAttribute('data-vo'), a.getBoundingClientRect().top]; }"))
    shot(pg, tag + '_7_open_v.png')
    goto(pg, '?demo=1#t=' + R1 % 3)
    check(tag, '질문 여럿 → 답변 대기 목록', wait_js(pg, "() => { var c = document.querySelector('[data-act=qf][data-v=wait]'); return !!c && c.getAttribute('aria-pressed') === 'true'; }"))
    goto(pg, '?demo=1#t=' + R1 % 4)
    check(tag, '대화 여럿 → 히즈톡 목록', wait_js(pg, "() => !!document.querySelector('.vsg.on[data-v=v]') && !!document.querySelector('.vlist')"))
    # 열려 있던 창 = 알림 일꾼의 글(새로 받은 뒤 엶) · 서랍은 닫힘
    goto(pg)
    pg.evaluate("(id) => window.__swmsg({ type: 'tp-open', id: id })", R1 % 1)
    check(tag, '열린 창에 알림 → 자료를 새로 받고 그 질문', wait_js(pg, foc, qs[-1]))
    pg.evaluate("(id) => window.__swmsg({ type: 'tp-open', id: id })", R1 % 5)
    check(tag, '시험 알림을 누름 = «알림이 잘 와요» · 보던 화면 그대로', toast_is(pg, '알림이 잘 와요') and wait_js(pg, foc, qs[-1]), pg.evaluate(TOAST))
    pg.evaluate("(id) => window.__swmsg({ type: 'tp-open', id: id })", R1 % 6)
    check(tag, '지운 글 = 한 줄', toast_is(pg, '지운 글이에요'), pg.evaluate(TOAST))
    pg.evaluate("(id) => window.__swmsg({ type: 'tp-open', id: id })", R1 % 9)
    check(tag, '남의 알림 · 오래된 알림 = 한 줄', toast_is(pg, '지난 알림이에요'), pg.evaluate(TOAST))
    pg.evaluate("(id) => window.__swmsg({ type: 'tp-open', id: id })", R1 % 7)
    check(tag, '못 찾은 질문 = 목록 + 한 줄', toast_is(pg, '그 질문을 찾지 못했어요'), pg.evaluate(TOAST))
    n0 = len(log_of(pg, 'lec_tp_open'))
    pg.evaluate("() => { window.__swmsg({ type: 'tp-open', id: 'javascript:1' }); window.__swmsg({ type: 'lec-open', ids: ['x'] }); window.__swmsg(null); location.hash = '#t=<img src=x>'; }")
    pg.wait_for_timeout(500)
    check(tag, '이상한 표식 = 서버에 안 물음', len(log_of(pg, 'lec_tp_open')) == n0, n0)
    pg.evaluate("(id) => window.__swmsg({ type: 'tp-open', id: id })", R1 % 8)
    check(tag, '질문 + 대화 섞임 = 판에 줄 둘', wait_js(pg, "() => document.querySelectorAll('#tps .tpg').length === 2 && !document.querySelector('.tpwf')"), '')
    pg.click('#tps [data-act=tpGoV]')
    check(tag, '판의 대화 줄 → 그 대화 · 판 닫힘', wait_js(pg, vsel, vs[0][0]) and pg.locator('#tps').count() == 0)
    # 전달 사항 하나 = 읽기 판(글 그대로 · 줄바꿈 · 꺾쇠)
    goto(pg, '?demo=1#t=' + R2 % 1)
    ok = wait_js(pg, "() => !!document.querySelector('#tps .tpa')")
    d = pg.evaluate("() => { var p = document.querySelector('#tps .tpa p'), w = document.querySelector('.tpw'), r = w.getBoundingClientRect(); return { t: p.textContent, b: p.querySelectorAll('*').length, h: document.querySelector('#tps h3').innerText, f: document.querySelector('.tpwf').textContent, a: w.contains(document.activeElement), bt: Math.round(innerHeight - r.bottom), n: document.getElementById('tps-t').textContent }; }") if ok else {}
    check(tag, '전달 사항의 날짜(히즈어학원 앱 꼴) = 12.5(토) · 시각 없음', d['h'].replace('\n', ' ').strip().endswith('12.5(토)'), d['h'])
    check(tag, '전달 사항 = 글 그대로(꺾쇠는 글자로) · «읽음 표시는 히즈어학원 앱에서 해요.»', ok and d['t'] == tx and d['b'] == 0 and d['h'].startswith('원장님 전달 사항') and d['f'] == '읽음 표시는 히즈어학원 앱에서 해요.' and d['n'] == '새로 온 글', d)
    check(tag, '판 = 아래에 붙음 · 초점이 판 안', ok and d['a'] and d['bt'] == 0, d)
    shot(pg, tag + '_8_sheet_n.png')
    pg.keyboard.press('Escape')
    check(tag, 'Esc = 닫힘', pg.locator('#tps').count() == 0)
    goto(pg, '?demo=1#t=' + R2 % 2)
    wait_js(pg, "() => !!document.querySelector('#tps .tpa')")
    d = pg.evaluate("() => { var w = document.querySelector('.tpw'); return { h: w.getBoundingClientRect().height / innerHeight, x: w.scrollWidth - w.clientWidth, t: Array.prototype.map.call(w.querySelectorAll('h3, .tpg'), function (e) { return e.innerText.replace(/\\s+/g, ' ').trim(); }), n: document.getElementById('tps-t').textContent, s: document.querySelector('.tpwb').scrollHeight > document.querySelector('.tpwb').clientHeight }; }")
    check(tag, '여럿 = 줄 둘 + 글 셋 · 높이 86% 안 · 안에서 스크롤', len(d['t']) == 5 and d['n'] == '새로 온 글 5' and d['h'] <= 0.87 and d['x'] <= 0 and '상담 기록 · 이바다' in d['t'][3] and '12.3(목) 14:05' in d['t'][3] and '12.4(금)' in d['t'][2] and 'Joey 선생님 · 건의' in d['t'][4], d)
    shot(pg, tag + '_9_sheet_all.png')
    # Tab = 판 안에서만 돎(×에서 Shift+Tab = 마지막 줄 · 마지막에서 Tab = ×)
    f = "() => { var a = document.activeElement; return a.closest('#tps') ? (a.className || '') + '/' + (a.getAttribute('data-act') || '') : 'out'; }"
    pg.focus('#tps .x')
    pg.keyboard.press('Shift+Tab')
    a = pg.evaluate(f)
    pg.keyboard.press('Tab')
    check(tag, 'Tab = 판 안에서만 돎', a == 'tpg/tpGoV' and pg.evaluate(f) == 'x/tpShut', (a, pg.evaluate(f)))
    pg.click('#tps [data-act=tpShut] >> nth=1')
    check(tag, '× = 닫힘 · 오늘 그대로', pg.locator('#tps').count() == 0 and pg.evaluate("() => !!document.querySelector('.todo')"))
    goto(pg, '?demo=1#t=' + R2 % 3)
    wait_js(pg, "() => !!document.querySelector('#tps .tpa')")
    d = pg.evaluate("() => Array.prototype.map.call(document.querySelectorAll('#tps h3 span'), function (e) { return e.textContent; })")
    check(tag, '때: 몇 분 전 · 지난 1월 = 날짜와 시각 · 빈 값과 엉뚱한 값 = 안 적음', len(d) == 2 and d[0] in ('3분 전', '4분 전', '5분 전', '6분 전', '7분 전') and d[1] == '1.5(월) 09:07', d)
    pg.keyboard.press('Escape')
    # 열려 있던 창의 주소로 옴(hashchange) = 자료부터 새로 받고 그 질문
    goto(pg)
    pg.evaluate("() => { var o = LecMock.staff.rpc; window.__ord = []; var f = LecMock.staff.fetchQna || null; LecMock.staff.rpc = function (fn) { window.__ord.push(fn); return o.apply(LecMock.staff, arguments); }; }")
    pg.evaluate("(id) => { location.hash = '#t=' + id; }", R1 % 1)
    ok = wait_js(pg, foc, qs[-1])
    o = pg.evaluate('() => window.__ord')
    check(tag, '열려 있던 창에 주소 표식 → 새로 받은 뒤 그 질문 · 표식은 지움', ok and 'lec_tp_open' in o and 'lec_tp_state' in o and o.index('lec_tp_state') < o.index('lec_tp_open') and pg.evaluate('() => location.hash') == '', o)
    # 있던 강의를 고치는 중 = 바로 옮기지 않고 물음 · 읽기 판은 그 위에
    goto(pg)
    pg.evaluate("() => { var b = document.querySelector('[data-act=tab][data-v=lec]'); if (b) b.click(); }")
    ok = wait_js(pg, "() => !!document.querySelector('[data-act=editLec], [data-act=mnEdit], [data-act=menu], [data-act=rowMenu], [data-act=more]')")
    pg.evaluate("() => { var b = document.querySelector('[data-act=editLec], [data-act=mnEdit]'); if (!b) { b = document.querySelector('[data-act=menu], [data-act=rowMenu], [data-act=more]'); if (b) b.click(); b = document.querySelector('[data-act=editLec], [data-act=mnEdit]'); } if (b) b.click(); }")
    ok = ok and wait_js(pg, "() => { var e = document.getElementById('ed'); return !!e && !e.hidden && e.innerText.indexOf('강의 고치기') >= 0; }")
    check(tag, '강의 고치기 칸을 엶(준비)', ok, pg.evaluate("() => Array.prototype.map.call(document.querySelectorAll('[data-act]'), function (b) { return b.getAttribute('data-act'); }).filter(function (x, i, a) { return a.indexOf(x) === i; }).join(' ')"))
    if ok:
        pg.fill('#ed-title', '고치던 제목')
        pg.evaluate("(id) => window.__swmsg({ type: 'tp-open', id: id })", R1 % 1)
        ED = "() => { var e = document.getElementById('ed'), i = document.getElementById('ed-title'); return !!e && !e.hidden && !!i && i.value === '고치던 제목'; }"
        check(tag, '고치는 중에 알림을 누름 = 물어봄 · 고치던 글 그대로', toast_is(pg, '강의를 고치는 중이에요. 열면 저장하지 않은 것은 사라져요') and pg.evaluate(ED), pg.evaluate(TOAST))
        shot(pg, tag + '_10_held.png')
        pg.evaluate("(id) => window.__swmsg({ type: 'tp-open', id: id })", R2 % 1)
        check(tag, '전달 사항 = 고치던 칸 위에 읽기 판 · 칸은 그대로', wait_js(pg, "() => { var w = document.querySelector('#tps .tpw'); if (!w) return false; var r = w.getBoundingClientRect(), e = document.elementFromPoint(r.left + r.width / 2, r.top + 20); return !!e && w.contains(e); }") and pg.evaluate(ED))
        pg.keyboard.press('Escape')
        check(tag, 'Esc = 읽기 판만 닫힘', pg.locator('#tps').count() == 0 and pg.evaluate(ED))
        pg.evaluate("(id) => window.__swmsg({ type: 'tp-open', id: id })", R1 % 1)
        toast_is(pg, '강의를 고치는 중이에요')
        pg.click('#toast [data-act=tpGoHeld]')
        check(tag, '«열기» = 칸을 닫고 그 질문', wait_js(pg, foc, qs[-1]) and pg.evaluate("() => document.getElementById('ed').hidden"))
        TAB = "() => { var b = document.querySelector('[data-act=tab].on, [data-act=tab][aria-current]'); return b ? b.getAttribute('data-v') : ''; }"
        MSG = "(id) => window.__swmsg({ type: 'tp-open', id: id })"
        def edit():
            goto(pg)
            pg.evaluate("() => { var b = document.querySelector('[data-act=tab][data-v=lec]'); if (b) b.click(); }")
            pg.evaluate("() => { var b = document.querySelector('[data-act=editLec], [data-act=mnEdit]'); if (!b) { b = document.querySelector('[data-act=menu], [data-act=rowMenu], [data-act=more]'); if (b) b.click(); b = document.querySelector('[data-act=editLec], [data-act=mnEdit]'); } if (b) b.click(); }")
            pg.fill('#ed-title', '고치던 제목')
            pg.evaluate(MSG, R1 % 1)
            return toast_is(pg, '강의를 고치는 중이에요')
        ok = edit()
        pg.evaluate("() => document.querySelector('[data-act=edClose]').click()")
        pg.keyboard.press('Escape')
        pg.wait_for_timeout(250)
        check(tag, '칸을 닫은 뒤 Esc = 보던 탭 그대로(«오늘»로 안 감)', ok and pg.evaluate(TAB) == 'lec', pg.evaluate(TAB))
        if pg.locator('#toast.on [data-act=tpGoHeld]').count():
            pg.click('#toast [data-act=tpGoHeld]')
        check(tag, '  줄이 남아 있는 동안 «열기» = 그 질문', wait_js(pg, foc, qs[-1]))
        ok = edit()
        pg.hover('#toast', position={'x': 4, 'y': 4})
        ok = ok and wait_js(pg, "() => !/ on( |$)/.test(document.getElementById('toast').className)", timeout=14000)
        pg.evaluate("() => { var b = document.querySelector('#toast [data-act=tpGoHeld]'); if (b) b.focus(); }")
        pg.keyboard.press('Enter')
        pg.wait_for_timeout(300)
        check(tag, '사라진 «열기»를 키보드로 눌러도 고치던 글 그대로 · 손을 올려 두어도 10초 뒤 사라짐', ok and pg.evaluate(ED) and pg.evaluate(TAB) == 'lec', (ok, pg.evaluate(TAB)))
        # 읽기 판 위에 알림 줄이 보임
        goto(pg, '?demo=1#t=' + R2 % 2)
        wait_js(pg, "() => !!document.querySelector('#tps .tpa')")
        pg.evaluate(MSG, R1 % 5)
        ok = toast_is(pg, '알림이 잘 와요')
        d = pg.evaluate("() => { var t = document.getElementById('toast'), w = document.querySelector('.tpw'), o = t.style.pointerEvents, r = t.getBoundingClientRect(), e; t.style.pointerEvents = 'auto'; e = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); t.style.pointerEvents = o; return { on: e === t || t.contains(e), over: !!w && r.bottom > w.getBoundingClientRect().top }; }")
        check(tag, '읽기 판이 떠 있어도 알림 줄이 그 위에 보임', ok and d['on'] and d['over'], d)
        # 복사한 세트에 쓴 글(먼저 쓰던 새 세트 글이 남아 있을 때) = 물어봄 · 남길 자리가 있으면 조용히 남기고 옮김
        def copyset(first):
            goto(pg)
            pg.evaluate("() => { try { Object.keys(localStorage).filter(function (k) { return /sxd|draft/i.test(k); }).forEach(function (k) { localStorage.removeItem(k); }); } catch (e) {} }")
            goto(pg)
            pg.evaluate("() => document.querySelector('[data-act=tab][data-v=set]').click()")
            wait_js(pg, "() => !!document.querySelector('#main [data-act=sxCopy]')")
            if first:
                pg.evaluate("() => document.querySelector('#main [data-act=sxNew]').click()")
                pg.wait_for_selector('#sd-txt', state='attached')
                if not pg.is_visible('#sd-txt'):
                    pg.click('#sd-txb')   # SP1: 쓰던 글이 되살아나면 표로 열림 → «다시 붙여 넣기»
                pg.fill('#sd-txt', 'apple 사과\nbook 책')
                pg.evaluate("() => document.querySelector('[data-act=sdClose]').click()")
            pg.evaluate("() => document.querySelector('#main [data-act=sxCopy]').click()")
            r = wait_js(pg, "() => { var t = document.getElementById('sd-txt'); return !!t && t.value.length > 10 && t.value.indexOf('apple 사과') < 0; }")
            return r
        ok = copyset(True)
        pg.evaluate("() => { var t = document.getElementById('sd-txt'); t.value += '\\n고친줄 zzz'; t.dispatchEvent(new Event('input', { bubbles: true })); }")
        pg.evaluate(MSG, R1 % 1)
        check(tag, '복사해 고치던 세트 글이 사라질 때 = 물어봄 · 글 그대로', ok and toast_is(pg, '쓰던 세트가 있어요. 열면 저장하지 않은 것은 사라져요') and pg.evaluate("() => { var t = document.getElementById('sd-txt'); return !!t && t.value.indexOf('고친줄 zzz') > 0; }"), pg.evaluate(TOAST))
        ok = copyset(True)
        pg.evaluate(MSG, R1 % 1)
        check(tag, '  복사한 그대로(고친 것 없음) = 안 묻고 그 질문', ok and wait_js(pg, foc, qs[-1]))
        # 닫으면 사라지는 자리는 모두 먼저 물음 · 남는 자리는 안 물음
        TYP = "(a) => { var t = document.querySelector(a[0]); t.value = a[1]; t.dispatchEvent(new Event('input', { bubbles: true })); }"
        VAL = "(a) => { var t = document.querySelector(a[0]); return !!t && t.value === a[1]; }"
        def asks(name, ready, sel, val, say, write=True):
            if ready and write:
                pg.evaluate(TYP, [sel, val])
            pg.evaluate(MSG, R1 % 1)
            a = ready and toast_is(pg, say + '. 열면 저장하지 않은 것은 사라져요') and pg.evaluate(VAL, [sel, val])
            t = pg.evaluate(TOAST)
            if pg.locator('#toast.on [data-act=tpGoHeld]').count():
                pg.click('#toast [data-act=tpGoHeld]')
            check(tag, name, a and wait_js(pg, foc, qs[-1]), (ready, a, t))
        def newset(box=False):
            goto(pg)
            pg.evaluate("() => { try { Object.keys(localStorage).filter(function (k) { return /sxd|draft/i.test(k); }).forEach(function (k) { localStorage.removeItem(k); }); } catch (e) {} }")
            goto(pg)
            pg.evaluate("() => document.querySelector('[data-act=tab][data-v=set]').click()")
            wait_js(pg, "() => !!document.querySelector('#main [data-act=sxNew]')")
            if box:
                pg.evaluate("() => document.querySelector('[data-act=bxSeg][data-v=box]').click()")
                wait_js(pg, "() => !!document.querySelector('#main [data-act=bxNew]')")
            pg.evaluate("(a) => document.querySelector('#main [data-act=' + a + ']').click()", 'bxNew' if box else 'sxNew')
            r = wait_js(pg, "() => !!document.getElementById('sd-title')")
            pg.evaluate(TYP, ['#sd-txt', ''])   # 앞에서 남긴 글이 되살아나 있으면 비움
            return r
        def memo():
            goto(pg)
            pg.evaluate("() => document.querySelector('[data-act=tab][data-v=stat]').click()")
            wait_js(pg, "() => !!document.querySelector('#main [data-act=cellOpen]')")
            for i in range(24):
                pg.evaluate("(i) => { var e = document.querySelectorAll('#main [data-act=cellOpen]')[i]; if (e) e.click(); }", i)
                if wait_js(pg, "() => !!document.querySelector('#dw [data-act=cfOpen]')", timeout=250):
                    pg.evaluate("() => document.querySelector('#dw [data-act=cfOpen]').click()")
                    return wait_js(pg, "() => !!document.querySelector('#dw [data-k=cfnote]')")
                pg.evaluate("() => { var b = document.querySelector('#dw [data-act=dClose]'); if (b) b.click(); }")
            return False
        asks('확인 메모를 쓰던 중 = 물어봄 · 메모 그대로 → «열기» = 그 질문', memo(), '#dw [data-k=cfnote]', '쓰던 메모', '쓰던 메모가 있어요')
        ok = memo()
        pg.evaluate(MSG, R1 % 1)
        check(tag, '  메모 칸만 열어 둠 = 안 묻고 그 질문', ok and wait_js(pg, foc, qs[-1]), pg.evaluate(TOAST))
        ok = memo()
        pg.evaluate("() => document.querySelector('#dw [data-act=cfChip]').click()")
        pg.evaluate(MSG, R1 % 1)
        check(tag, '  고른 메모 낱말만 있어도 물어봄', ok and toast_is(pg, '쓰던 메모가 있어요') and pg.locator('#dw [data-act=cfChip].on').count() == 1, pg.evaluate(TOAST))
        asks('새 세트에 이름만 씀 = 물어봄', newset(), '#sd-title', '이름만 쓴 세트', '쓰던 세트가 있어요')
        asks('복사한 세트의 이름만 고침 = 물어봄', copyset(False), '#sd-title', '이름만 고친 세트', '쓰던 세트가 있어요')
        asks('보관함 새 세트에 이름만 씀 = 물어봄', newset(True), '#sd-title', '보관함 이름만', '쓰던 세트가 있어요')
        # 복사한 세트의 이름을 고치고 «학생 화면으로 보기»에 갔다 돌아와도 물어봄
        ok = copyset(False)
        pg.evaluate(TYP, ['#sd-title', '보고 온 세트'])
        n = len(pg.context.pages)
        pg.evaluate("() => document.querySelector('#sd [data-act=sxPv]').click()")
        try:
            pg.wait_for_url(lambda u: 'class.html' in u, timeout=15000)
        except Exception:
            ok = False
        ok = ok and len(pg.context.pages) == n
        pg.go_back()
        pg.wait_for_selector('nav.tabs', timeout=20000)
        ok = ok and wait_js(pg, VAL, ['#sd-title', '보고 온 세트'])
        asks('복사한 세트의 이름을 고치고 학생 화면으로 보고 온 뒤 = 물어봄', ok, '#sd-title', '보고 온 세트', '쓰던 세트가 있어요', write=False)
        for nm, box in (('새 세트', False), ('보관함 새 세트', True)):
            ok = newset(box)
            for a in (['#sd-title', '가'], ['#sd-txt', '나'], ['#sd-title', ''], ['#sd-txt', ' ']):
                pg.evaluate(TYP, a)
            pg.evaluate(MSG, R1 % 1)
            check(tag, nm + '에 썼다가 다 지움 = 안 묻고 그 질문', ok and wait_js(pg, foc, qs[-1]) and not pg.locator('#toast.on [data-act=tpGoHeld]').count(), pg.evaluate(TOAST))
            ok = newset(box)
            pg.evaluate(TYP, ['#sd-title', '남는 이름'])
            pg.evaluate(TYP, ['#sd-txt', 'pear 배\nplum 자두'])
            pg.evaluate(MSG, R1 % 1)
            ok = ok and wait_js(pg, foc, qs[-1]) and not pg.locator('#toast.on [data-act=tpGoHeld]').count()
            pg.evaluate("() => document.querySelector('[data-act=tab][data-v=set]').click()")
            pg.evaluate("(a) => document.querySelector('#main [data-act=' + a + ']').click()", 'bxNew' if box else 'sxNew')
            ok = ok and wait_js(pg, "() => !!document.getElementById('sd-txt')")
            check(tag, nm + '에 글을 씀 = 안 묻고 옮김 · 다시 열면 글과 이름 그대로', ok and pg.evaluate(VAL, ['#sd-txt', 'pear 배\nplum 자두']) and pg.evaluate(VAL, ['#sd-title', '남는 이름']), pg.evaluate(TOAST))
    check(tag, '오류 0(열기)', not pg._errs, pg._errs)
    c.close()


def suite_sw(br, tag):
    c, pg = ctx_of(br, app=True, perm='granted')
    c.grant_permissions(['notifications'], origin=ORIGIN)
    goto(pg)
    pg.click('[data-act=tpOn]')
    toast_is(pg, '이 폰으로 알림이 와요')
    reg = pg.evaluate("() => navigator.serviceWorker.getRegistrations().then(function (a) { return a.map(function (r) { return [r.scope, r.active && r.active.scriptURL]; }); })")
    check(tag, '알림 일꾼 하나 · 범위 = class-admin.html', len(reg) == 1 and reg[0][0].endswith('/class-admin.html') and reg[0][1].endswith('/class-staff-sw.js'), reg)
    cdp = c.new_cdp_session(pg)
    ids = []
    cdp.on('ServiceWorker.workerRegistrationUpdated', lambda e: ids.extend(r['registrationId'] for r in e['registrations']))
    cdp.send('ServiceWorker.enable')
    pg.wait_for_timeout(400)
    sw = c.service_workers[0]

    NOTI = "() => self.registration.getNotifications().then(a => a.map(n => ({ t: n.title, b: n.body, g: n.tag, d: n.data })))"

    def push(d, want=None):
        t = want or (d['t'] if isinstance(d, dict) else '')
        for k in range(3):   # 컴퓨터가 바쁘면 뜨는 데 오래 걸림 → 안 보이면 더 기다리며 다시(같은 꼬리표 = 하나로 덮임)
            cdp.send('ServiceWorker.deliverPushMessage', {'origin': ORIGIN, 'registrationId': ids[0], 'data': d if isinstance(d, str) else json.dumps(d, ensure_ascii=False)})
            pg.wait_for_timeout(600 + 1500 * k)   # 뜨는 도중에 getNotifications 를 부르면 크로미움이 그 알림을 «닫힘»으로 침 → 넉넉히 기다린 뒤 봄
            for _ in range(5):
                if any(x['t'] == t for x in sw.evaluate(NOTI)):
                    return
                pg.wait_for_timeout(500)
    push({'t': '이바다 · 수업 질문이 왔어요', 'b': '', 'ids': [R1 % 1]})
    push({'t': '새 질문 2 · 전달 사항 1', 'b': '', 'ids': [R2 % 1]})
    a = sw.evaluate(NOTI)
    check(tag, '알림 둘이 따로 뜸(덮지 않음) · 글 · 꼬리표', [x['t'] for x in a] == ['이바다 · 수업 질문이 왔어요', '새 질문 2 · 전달 사항 1'] and a[0]['g'] == 'tp-' + R1 % 1 and a[0]['d'] == {'id': R1 % 1}, a)
    push('깨진 글', '확인할 글이 있어요')
    a = sw.evaluate(NOTI)
    check(tag, '깨진 글이 와도 기본 제목으로 뜸', any(x['t'] == '확인할 글이 있어요' and x['d'] == {'id': ''} for x in a), a)
    push({'t': 'x' * 300, 'ids': ['<script>', 1]}, 'x' * 80)
    a = sw.evaluate(NOTI)
    check(tag, '긴 제목은 80자 · 이상한 표식은 버림', any(x['t'] == 'x' * 80 for x in a) and all(x['g'] in ('tp-new', 'tp-' + R1 % 1, 'tp-' + R2 % 1) for x in a), a)
    # 누르기: 열린 관리 창이 있으면 그 창에 글 + 앞으로
    CLICK = """(id) => { self.__o = []; self.clients.openWindow = u => { self.__o.push(u); return Promise.resolve(null); }; WindowClient.prototype.focus = function () { self.__o.push('focus ' + this.url); return self.__rej ? Promise.reject(new Error('x')) : Promise.resolve(this); };
      return self.registration.getNotifications().then(a => { const n = a.filter(x => x.tag === 'tp-' + id)[0]; const e = new NotificationEvent('notificationclick', { notification: n }); self.dispatchEvent(e); return new Promise(r => setTimeout(() => r(self.__o), 500)); }); }"""
    pg.evaluate("() => { window.__m = []; navigator.serviceWorker.addEventListener('message', function (e) { window.__m.push(e.data); }); }")
    o = sw.evaluate(CLICK, R1 % 1)
    check(tag, '누름 + 열린 창 = 그 창을 앞으로 · 새 창 안 엶 · 글이 감', len(o) == 1 and o[0].startswith('focus ') and pg.evaluate('() => window.__m') == [{'type': 'tp-open', 'id': R1 % 1}], (o, pg.evaluate('() => window.__m')))
    sw.evaluate('() => { self.__rej = true; }')
    o = sw.evaluate(CLICK, R2 % 1)
    check(tag, '앞으로 못 가져오면 새로 엶 #t=', len(o) == 2 and o[1].endswith('/class-admin.html#t=' + R2 % 1), o)
    # 관리 창이 없음(학생 화면만) = 새로 엶
    push({'t': '김하늘 보호자 · 대화가 왔어요', 'ids': [R1 % 2]})
    pg.goto(ORIGIN + '/class-badge.png')
    o = sw.evaluate(CLICK, R1 % 2)
    check(tag, '관리 창이 없음 = class-admin.html#t= 를 엶', o == [ORIGIN + '/class-admin.html#t=' + R1 % 2], o)
    # 앱을 열면 질문 · 대화 알림은 걷고, 전달 사항이 든 것은 남김
    push({'t': 'a', 'ids': [R1 % 3]}); push({'t': 'b', 'ids': [R2 % 3]})
    goto(pg)
    pg.wait_for_timeout(500)
    g = [x['g'] for x in sw.evaluate(NOTI)]
    check(tag, '앱을 열면 질문 · 대화 알림만 걷힘', 'tp-' + R1 % 3 not in g and 'tp-' + R2 % 3 in g, g)
    check(tag, '오류 0', not pg._errs, pg._errs)
    c.close()


SUPA = r"""
window.supabase = { createClient: function () {
  var U = { joey: 'joey@his.kr', benjamin: 'benjamin@his.kr' };
  function ses() { var e = localStorage.getItem('__ses'); return e ? { user: { email: e, user_metadata: {} } } : null; }
  function q(t) { var o = {}; ['select', 'in', 'eq', 'order', 'limit', 'range', 'gte', 'lte', 'is', 'not', 'neq'].forEach(function (k) { o[k] = function () { return o; }; });
    o.then = function (a, b) { var d = t === 'app_state' ? [{ id: 'main', ta: null, classes: [] }] : []; return Promise.resolve({ data: d, error: null }).then(a, b); }; return o; }
  function L(x) { var a = JSON.parse(localStorage.getItem('__ord') || '[]'); a.push(x); localStorage.setItem('__ord', JSON.stringify(a)); }
  return { from: q, storage: { from: function () { return {}; } },
    rpc: function (fn, a) { if (fn.indexOf('lec_tp_') === 0) { L(fn); var s = ses(), u = s ? s.user.email.split('@')[0] : ''; if (!s) return Promise.resolve({ data: null, error: { code: '42501', message: 'permission denied' } });
        return window.__tpRpc(fn, a || {}, u, u === 'benjamin').then(function (d) { return { data: d, error: null }; }, function (e) { return { data: null, error: e }; }); }
      if (fn === 'lec_todo') return Promise.resolve({ data: { ok: true, waiting: { count: 0, items: [] }, behind: [] }, error: null });
      return Promise.resolve({ data: { ok: true, rows: [], items: [] }, error: null }); },
    auth: { getSession: function () { return Promise.resolve(localStorage.getItem('__seserr') ? { data: { session: null }, error: { message: 'fetch' } } : { data: { session: ses() }, error: null }); },
      signInWithPassword: function (x) { localStorage.setItem('__ses', x.email); return Promise.resolve({ data: { user: { email: x.email, user_metadata: {} } }, error: null }); },
      signOut: function () { L('signOut'); localStorage.removeItem('__ses'); return Promise.resolve({ error: null }); } } }; } };
"""


def suite_real(br, tag):
    c, pg = ctx_of(br, app=True)
    c.route('**/vendor-supabase*', lambda rt: rt.fulfill(content_type='text/javascript', body=SUPA + FAKE_TP))
    c.route('**/*supabase-js*', lambda rt: rt.fulfill(content_type='text/javascript', body=SUPA + FAKE_TP))
    ring = R1 % 5
    pg.goto(BASE + '#t=' + ring)
    ok = wait_js(pg, "() => !!document.getElementById('lg-form')", timeout=15000)
    check(tag, '로그인 화면(가짜 supabase)', ok, pg.evaluate("() => document.body.innerText.slice(0, 200)"))
    if not ok:
        c.close()
        return
    tp(pg, "T.mode = 'on'; T.rings = %s" % json.dumps({ring: {'ok': True, 'kind': 'test', 'items': []}}))

    def login(u):
        pg.fill('#lg-id', u)
        pg.fill('#lg-pw', 'test-only')
        pg.click('#lg-btn')
        pg.wait_for_selector('nav.tabs', timeout=15000)
    login('joey')
    check(tag, '로그인을 거쳐도 누른 알림이 열림', toast_is(pg, '알림이 잘 와요'), pg.evaluate(TOAST))
    wait_js(pg, "() => !!document.querySelector('[data-act=tpOn]')")
    pg.click('[data-act=tpOn]')
    check(tag, '선생님이 켬 → 저장 · 카드 사라짐', toast_is(pg, '이 폰으로 알림이 와요') and pg.evaluate(CARD) == '' and list(tp(pg, '')['subs'].values()) == ['joey'], tp(pg, '')['subs'])
    pg.evaluate("() => localStorage.setItem('__ord', '[]')")
    with pg.expect_navigation():
        pg.evaluate("() => { var b = document.querySelectorAll('[data-act=logout]'); b[b.length - 1].click(); }")
    wait_js(pg, "() => !!document.getElementById('lg-form')", timeout=15000)
    o = pg.evaluate("() => [JSON.parse(localStorage.getItem('__ord')), localStorage.getItem('__sub'), localStorage.getItem('his-cla-tp')]")
    check(tag, '로그아웃 = 서버에서 이 폰부터 지우고(lec_tp_off) → 나감 · 구독 풂', o[0][:2] == ['lec_tp_off', 'signOut'] and o[1] is None and not o[2] and tp(pg, '')['subs'] == {}, (o, tp(pg, '')['subs']))
    # 로그인이 풀린 폰(다른 앱에서 로그아웃) = 열면 구독을 풂 · 인터넷이 안 될 때는 그대로
    login('joey')
    wait_js(pg, "() => !!document.querySelector('[data-act=tpOn]')")
    pg.click('[data-act=tpOn]')
    toast_is(pg, '이 폰으로 알림이 와요')
    pg.evaluate("() => { localStorage.removeItem('__ses'); localStorage.setItem('__seserr', '1'); }")
    pg.reload()
    wait_js(pg, "() => !!document.getElementById('lg-form')", timeout=15000)
    pg.wait_for_timeout(300)
    check(tag, '서버에 못 닿아 로그인 화면 = 구독 그대로', pg.evaluate("() => localStorage.getItem('__sub')") is not None)
    pg.evaluate("() => localStorage.removeItem('__seserr')")
    pg.reload()
    wait_js(pg, "() => !!document.getElementById('lg-form')", timeout=15000)
    check(tag, '정말 나간 폰 = 구독 풂', wait_js(pg, "() => localStorage.getItem('__sub') === null"))
    login('joey')
    check(tag, '같은 선생님이 다시 들어오면 조용히 다시 켜짐(카드 · 시험 알림 없이)', wait_js(pg, "() => window.__tp.log.some(function (x) { return x[0] === 'lec_tp_save' && x[1].p_quiet === true; })") and pg.evaluate(CARD) == '', (pg.evaluate(CARD), log_of(pg, 'lec_tp_save')))
    check(tag, '오류 0', not pg._errs, pg._errs)
    c.close()


def suite_idx(br, tag):
    s = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    m = s.index('<script type="__bundler/template">') + len('<script type="__bundler/template">')
    t = json.loads(s[m:s.index('</script>', m)])
    i = t.index("try { if (typeof navigator !== 'undefined' && navigator.serviceWorker && navigator.serviceWorker.getRegistrations)")
    code = t[i:t.index('catch (e0s) {}', i) + len('catch (e0s) {}')]
    pg = br.new_page()
    run = """([code, tok]) => new Promise(function (res) { var un = [], mk = function (s) { return { scope: s, unregister: function () { un.push(s); return Promise.resolve(true); } }; };
      var L = [mk('https://x.io/hisbooks/'), mk('https://x.io/hisbooks/class.html'), mk('https://x.io/hisbooks/class-admin.html')];
      var ls = tok ? { 'sb-abc-auth-token': '{}' } : { other: '1' };
      new Function('navigator', 'window', 'localStorage', 'setTimeout', code)({ serviceWorker: { getRegistrations: function () { return Promise.resolve(L); } } }, {}, ls, function (f) { f(); }); window.setTimeout(function () { res(un.map(function (x) { return x.slice(21); })); }, 60); })"""
    a = pg.evaluate(run, [code, True])
    check(tag, '로그인된 폰 = 옛 일꾼만 지움(학생 앱 · 선생님 폰 알림은 그대로)', a == ['/'] or a == [''], a)
    b = pg.evaluate(run, [code, False])
    check(tag, '나간 폰 = 선생님 폰 알림 일꾼도 지움(학생 앱은 그대로)', len(b) == 2 and b[1].endswith('class-admin.html'), b)
    pg.close()


def main():
    with Serve(), sync_playwright() as pw:
        if ONLY & {'demo', 'open', 'sw', 'real', 'idx'}:
            br = pw.chromium.launch()
            if 'demo' in ONLY:
                suite_demo(br, 'and')
            if 'open' in ONLY:
                suite_open(br, 'and')
            if 'sw' in ONLY:   # 알림은 껍데기 없는 헤드리스에서만 막힘 → 온전한 크로미움으로
                b2 = pw.chromium.launch(channel='chromium')
                suite_sw(b2, 'sw')
                b2.close()
            if 'real' in ONLY:
                suite_real(br, 'real')
            if 'idx' in ONLY:
                suite_idx(br, 'idx')
            br.close()
        if ONLY & {'wk', 'wkopen'}:
            br = pw.webkit.launch()
            if 'wk' in ONLY:
                suite_demo(br, 'ios', ios=True)
            if 'wkopen' in ONLY:
                suite_open(br, 'ios', ios=True)
            br.close()
    bad = [r for r in RES if not r[0]]
    print('\n합계 %d · 통과 %d · 실패 %d' % (len(RES), len(RES) - len(bad), len(bad)))
    with open(out('tp1_e2e.log'), 'w', encoding='utf-8') as f:
        for r in RES:
            f.write(('ok  ' if r[0] else 'FAIL') + ' [%s] %s\n' % (r[1], r[2]))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
