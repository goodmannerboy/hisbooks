# -*- coding: utf-8 -*-
"""GM1(12-23) «보호자 한 장» 시험 — 연습 서버 class-mock.js 만 · 운영 DB 0 · 헤드리스 Chromium(틀 = class_hk1_e2e.py)
Usage: HIS_CLASS_PORT=8162 py -3 _check/class_fam_e2e.py [--part a,b,c,d,e] [--base <손대기 전 사본 뿌리>] [--shots <폴더>]
a 카드(되찾음 · 외움 · 영상 · 과제 · 없음 · 뜻 보기 · 이름 꼴 · 주가 바뀜 · 다시 열기) · 부름 수
b 한마디(넣기 · 바꾸기 · 거두기 · 31번째 · 실패 · 답만 잃음 · 빠르게 여러 번 · 받는 사이 누름)
c 누구 폰(고름 · 자녀 둘 · 히즈톡 · 자녀를 바꿔도 · 나가도) · 남의 것 · 자녀 바꾸기 · 나가기
d 학생 폰 한 줄(처음 본 날만 · 못 보면 7일 · 거둠 · 새 한마디 · 동의 전 · 열쇠 틀림) · 이름 바뀜 · 합침 · 지움(흉내 서버) · 옛 서버 · 미리 보기
e 폭 320 · 390 · 1280 · 먹빛 · 움직임 줄이기 · 큰 이름 · 누를 자리 · 대비
서버 셈(되찾은 단어 사례 · 월요일 0시 · 60일)은 class-setup.sql GM1 스스로 점검과 game1223/tools/fam_pg*.mjs 가 봄"""
import argparse, os, sys, traceback

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import class_hk1_e2e as H   # noqa: E402
from class_hk1_e2e import ok, home, login, R   # noqa: E402
from playwright.sync_api import sync_playwright   # noqa: E402

NOW = '2026-12-23T20:10:20+09:00'   # 수요일 → 한 주 = 12.14~12.20
Q = ''
P = "() => localStorage.setItem('lec-who0', JSON.stringify('p'))"
CARD = r"""() => { const c = document.querySelector('.fam'), q = document.querySelector('.fam-c'); if (!c) return q ? 'lone' : null;
  return {l: c.querySelector('.fam-l').textContent, p: c.querySelector('.fam-p').textContent, t: c.querySelector('.fam-t').textContent, q: (c.querySelector('.fam-q') || {}).textContent || '',
    a: [...c.querySelectorAll('.fam-w')].map(b => b.querySelector('b').textContent + '=' + b.querySelector('.fam-m').textContent + '|' + b.getAttribute('aria-expanded')),
    c: q.querySelector('p').textContent, b: [...q.querySelectorAll('.fam-b')].map(b => b.textContent + (b.getAttribute('aria-pressed') === 'true' ? '*' : '')).join(' '), n: q.querySelector('.fam-n').textContent}; }"""
LINE = "() => { const e = document.querySelector('.fam-y'); return e ? [...e.children].map(x => x.textContent).join('/') : null; }"
# 서버 답의 이름만 바꿈(부름은 그대로) · 일지에 적힌 제목은 지워 앱이 만드는 이름을 봄
NAMES = """(() => { let real; const NM = '%s', sw = (v) => { if (typeof v === 'string') return v.split('김하늘').join(NM); if (Array.isArray(v)) return v.map(sw); if (v && typeof v === 'object') { const o = {}; for (const k in v) if (k !== 'studentTitle') o[k] = sw(v[k]); return o; } return v; };
  Object.defineProperty(window, 'Lec', { configurable: true, get() { return real; }, set(x) { real = x; if (!x || x.__w) return; x.__w = 1; let cur = x.rpc; for (const f of ['home', 'feedMe']) if (typeof x[f] === 'function') { const h = x[f]; x[f] = function () { return Promise.resolve(h.apply(this, arguments)).then(sw); }; }
    Object.defineProperty(x, 'rpc', { configurable: true, set(f) { cur = f; }, get() { return function () { return Promise.resolve(cur.apply(this, arguments)).then(sw); }; } }); } }); })()"""
# lec_family 부름을 셈 · window.__ff 가 참이면 못 받은 것으로
FFAIL = """(() => { let real; window.__ff = true; window.__fc = 0; Object.defineProperty(window, 'Lec', { configurable: true, get() { return real; }, set(x) { real = x; if (!x || x.__w) return; x.__w = 1; let cur = x.rpc;
  Object.defineProperty(x, 'rpc', { configurable: true, set(f) { cur = f; }, get() { return function (fn) { if (fn !== 'lec_family') return cur.apply(this, arguments); window.__fc += 1; return window.__ff ? Promise.resolve({ ok: false, err: 'net' }) : cur.apply(this, arguments); }; } }); } }); })()"""
CALLS = "() => LecMock.famCalls().map(x => x.fn + (x.who || (x.w === undefined ? '' : x.w)))"


def go(br, url, pre=P, now=NOW, q='', **kw):
    H.T0 = now
    c, p = home(br, url, q=q, pre=pre, **kw)
    p.wait_for_timeout(700)
    return c, p


def again(p, ms=1500):
    p.reload(wait_until='load'); p.wait_for_selector('.top [data-act="me"]'); p.wait_for_timeout(ms)


def clean(p, n):
    ok('페이지 오류 0 · ' + n, not p._er, p._er[:3])


def sheet(p):
    p.click('.top [data-act="me"]'); p.wait_for_selector('#pwaSheet .msh'); p.wait_for_timeout(500)


def shut(p):
    p.click('#pwaSheet .xbtn'); p.wait_for_timeout(700)


def part_a(br, url, o):
    c, p = go(br, url)
    a = p.evaluate(CARD)
    ok('되찾은 단어 카드', a == {'l': '하늘이의 한 주 · 12.14~12.20', 'p': '보호자', 't': '놓쳤던 어휘 9개를 되찾았어요', 'q': '집에서 물어볼 어휘',
       'a': ['evident=뜻 보기|false', 'predation=뜻 보기|false', 'gaze=뜻 보기|false'], 'c': '하늘이에게 한마디', 'b': '애썼어 고마워 응원할게', 'n': ''}, a)
    ok('자리 = 성장일지 카드 바로 아래', p.evaluate("() => { const j = document.querySelector('.jrc'); return j.nextElementSibling.className.indexOf('fam') === 0 && j.nextElementSibling.nextElementSibling.className.indexOf('fam-c') === 0; }"))
    ok('부름 = 보호자 것 한 번', p.evaluate(CALLS) == ['mep'], p.evaluate(CALLS))
    p.click('.fam-w[data-i="0"]')
    a = p.evaluate(CARD)['a']
    ok('뜻 보기 = 그 자리에 뜻', a[0] == 'evident=분명히 나타나는|true' and a[1] == 'predation=뜻 보기|false', a)
    p.click('.jrc'); p.wait_for_selector('.jr-rep .jr-card'); p.wait_for_timeout(300); p.go_back(); p.wait_for_selector('.fam'); p.wait_for_timeout(900)
    a = p.evaluate(CARD)['a']
    ok('일지에 갔다 와도 연 뜻 그대로 · 다시 안 부름', a[0].startswith('evident=분명히') and p.evaluate(CALLS) == ['mep'], [a, p.evaluate(CALLS)])
    p.click('.fam-w[data-i="0"]'); ok('또 누르면 가려짐', p.evaluate(CARD)['a'][0] == 'evident=뜻 보기|false')
    p.evaluate("() => { window.__lecSlow = {}; }")
    p.reload(wait_until='load'); p.wait_for_selector('.fam', timeout=6000)
    ok('다시 열면 바로 그림(60초 안 = 안 부름)', p.evaluate(CALLS) == [], p.evaluate(CALLS))
    p.clock.run_for(70000); again(p)
    ok('60초 뒤 다시 열기 = 한 번 · 카드 그대로', p.evaluate(CALLS) == ['mep'] and p.evaluate(CARD)['t'].startswith('놓쳤던'), p.evaluate(CALLS))
    clean(p, 'a1'); c.close()
    for v, t in (({'kind': 'memo', 'n': 12, 'ask': [{'w': 'coast', 'm': '해안'}]}, '어휘 12개를 외웠어요'), ({'kind': 'lec', 'n': 2, 'ask': []}, '수업 영상 2편을 끝까지 봤어요'), ({'kind': 'hk', 'n': 3, 'ask': []}, '과제 3개를 마쳤어요')):
        import json
        c, p = go(br, url, pre="() => { localStorage.setItem('lec-who0', JSON.stringify('p')); LecMock.fam('김하늘', %s); }" % json.dumps(v, ensure_ascii=False))
        a = p.evaluate(CARD)
        ok('카드 · ' + t, a and a['t'] == t and len(a['a']) == len(v['ask']) and bool(a['q']) == bool(v['ask']) and a['b'] == '애썼어 고마워 응원할게', a)
        clean(p, v['kind']); c.close()
    c, p = go(br, url, pre="() => { localStorage.setItem('lec-who0', JSON.stringify('p')); LecMock.fam('김하늘', null); }")
    ok('아무것도 없음 = 카드도 한마디도 없음', p.evaluate(CARD) is None and p.evaluate(CALLS) == ['mep'], [p.evaluate(CARD), p.evaluate(CALLS)])
    clean(p, 'a5'); c.close()
    # 월요일 0시: 일요일 23:58 = 앞 주(12.7~12.13) → 월요일 = 12.14~12.20 · 옛 보관은 안 보임
    c, p = go(br, url, now='2026-12-20T23:58:00+09:00')
    a = p.evaluate(CARD); ok('일요일 밤 = 12.7~12.13', a and a['l'].endswith('12.7~12.13'), a)
    p.clock.run_for(180000)
    p.evaluate("() => { window.__lecSlow = {lec_family: 4000}; LecMock.famMeFail(true); }")
    p.evaluate("() => { sessionStorage.x = 1; }")
    p.click('.jrc'); p.wait_for_selector('.jr-rep .jr-card'); p.go_back(); p.wait_for_timeout(500)
    ok('월요일이 됨 = 지난 카드는 안 보임', p.evaluate(CARD) is None, p.evaluate(CARD))
    again(p)
    a = p.evaluate(CARD); ok('월요일에 다시 엶 = 12.14~12.20', a and a['l'].endswith('12.14~12.20'), a)
    clean(p, 'a6'); c.close()
    # A9 못 받음 = 60초 안에는 다시 안 부름 · 60초 뒤 · «이 폰은» · 자녀를 바꾸면 바로
    c, p = go(br, url)
    p.add_init_script(FFAIL); p.clock.run_for(70000); again(p)
    ok('못 받음 = 아는 카드 그대로 · 한 번 부름', p.evaluate(CARD) is not None and p.evaluate('() => window.__fc') == 1, [p.evaluate(CARD), p.evaluate('() => window.__fc')])

    def trip():
        p.click('.jrc'); p.wait_for_selector('.jr-rep .jr-card'); p.wait_for_timeout(200)
        p.go_back(); p.wait_for_selector('.jrc'); p.wait_for_timeout(500)
    for _ in range(4):
        trip()
    ok('60초 안에 네 번 드나들어도 그대로 한 번', p.evaluate('() => window.__fc') == 1, p.evaluate('() => window.__fc'))
    p.clock.run_for(61000); trip()
    ok('60초 뒤 드나듦 = 한 번 더', p.evaluate('() => window.__fc') == 2, p.evaluate('() => window.__fc'))
    trip()
    ok('두 번째도 못 받으면 다시 60초 쉼', p.evaluate('() => window.__fc') == 2, p.evaluate('() => window.__fc'))
    sheet(p); p.click('[data-act="mewho"][data-v="s"]'); p.wait_for_timeout(400); n = p.evaluate('() => window.__fc')
    p.evaluate('() => { window.__ff = false; }')
    p.click('[data-act="mewho"][data-v="p"]'); p.wait_for_timeout(900); shut(p)
    ok('«이 폰은» 을 바꾸면 바로 부름 · 카드', p.evaluate('() => window.__fc') == n + 1 and (p.evaluate(CARD) or {}).get('t') == '놓쳤던 어휘 9개를 되찾았어요', [n, p.evaluate('() => window.__fc'), p.evaluate(CARD)])
    clean(p, 'a9'); c.close()
    c, p = go(br, url)
    p.add_init_script(FFAIL); p.clock.run_for(70000); again(p)
    sheet(p); p.click('[data-act="kidadd"]'); login(p, '이바다', '2345'); p.wait_for_timeout(700)
    n = p.evaluate('() => window.__fc')
    sheet(p); p.click('[data-act="kid"]'); p.wait_for_timeout(1500)
    ok('자녀를 바꾸면 60초 안이라도 바로 부름', p.evaluate('() => window.__fc') == n + 1, [n, p.evaluate('() => window.__fc')])
    clean(p, 'a9 자녀'); c.close()


def part_b(br, url, o):
    c, p = go(br, url)
    p.click('.fam-b[data-v="3"]')
    a = p.evaluate(CARD)
    ok('누르면 바로 칠함', a['b'] == '애썼어 고마워 응원할게*', a)
    p.wait_for_timeout(300); a = p.evaluate(CARD)
    ok('보낸 뒤 한 줄', a['n'] == '하늘이의 첫 화면에 보여요' and p.evaluate('() => LecMock.cheerRows().map(x => x.w + "|" + x.day)') == ['3|2026-12-23'], a)
    p.click('.fam-b[data-v="1"]'); p.wait_for_timeout(300); a = p.evaluate(CARD)
    ok('바꾸기 = 하나만', a['b'] == '애썼어* 고마워 응원할게' and p.evaluate('() => LecMock.cheerRows().length') == 1, a)
    p.reload(wait_until='load'); p.wait_for_selector('.fam-b'); p.wait_for_timeout(900)
    ok('다시 열어도 고른 채', p.evaluate(CARD)['b'] == '애썼어* 고마워 응원할게')
    p.click('.fam-b[data-v="1"]'); p.wait_for_timeout(300); a = p.evaluate(CARD)
    ok('또 누르면 거둠 · 글 없음', a['b'] == '애썼어 고마워 응원할게' and a['n'] == '' and p.evaluate('() => LecMock.cheerRows()[0].w') == 0, a)
    # 실패 = 되돌림
    p.click('.fam-b[data-v="2"]'); p.wait_for_timeout(300)
    p.evaluate("() => LecMock.famFail('net')"); p.click('.fam-b[data-v="3"]'); p.wait_for_timeout(400); a = p.evaluate(CARD)
    ok('실패 = 되돌리고 한 줄', a['b'] == '애썼어 고마워* 응원할게' and a['n'] == '보내지 못했어요. 다시 눌러 주세요', a)
    p.evaluate("() => LecMock.famFail(null)"); p.click('.fam-b[data-v="3"]'); p.wait_for_timeout(300)
    ok('다시 누르면 감', p.evaluate(CARD)['b'] == '애썼어 고마워 응원할게*')
    # 답이 늦는 사이 여러 번 = 마지막 것
    p.evaluate("() => { LecMock.famCalls(true); window.__lecSlow = {lec_cheer_put: 1500}; }")
    for v in (1, 2, 1, 2):
        p.click('.fam-b[data-v="%d"]' % v)
    p.wait_for_timeout(3600); a = p.evaluate(CARD)
    ok('빠르게 여러 번 = 마지막 것 · 부름 둘', a['b'] == '애썼어 고마워* 응원할게' and p.evaluate(CALLS) == ['put1', 'put2'] and p.evaluate('() => LecMock.cheerRows()[0].w') == 2, [a, p.evaluate(CALLS)])
    # 답이 안 옴(12초)
    p.evaluate("() => { window.__rpc = Lec.rpc; Lec.rpc = () => new Promise(() => 0); }"); p.click('.fam-b[data-v="3"]'); p.clock.run_for(12500); p.wait_for_timeout(200)
    a = p.evaluate(CARD); ok('12초 답 없음 = 되돌림', a['b'] == '애썼어 고마워* 응원할게' and a['n'].startswith('보내지'), a)
    p.evaluate("() => { Lec.rpc = window.__rpc; }")
    # 31번째
    p.evaluate("() => { const d = LecMock.db(); d.cheer[0].n = 30; LecMock.save(d); }"); p.click('.fam-b[data-v="1"]')
    p.wait_for_function("() => document.querySelector('.fam-n').textContent !== ''", timeout=6000)
    a = p.evaluate(CARD); ok('서른 번 넘음 = 그대로 두고 한 줄', a['b'] == '애썼어 고마워* 응원할게' and a['n'] == '오늘은 더 바꿀 수 없어요', a)
    # 다음 날 = 새로
    p.clock.run_for(5 * 3600000); again(p)
    ok('다음 날 = 아무것도 안 고른 채', p.evaluate(CARD)['b'] == '애썼어 고마워 응원할게', p.evaluate(CARD))
    clean(p, 'b1'); c.close()
    # A7 연 채로 날이 바뀜 = 어제 보낸 글이 안 남음
    c, p = go(br, url)
    p.click('.fam-b[data-v="3"]'); p.wait_for_timeout(300)
    ok('보낸 글이 있음', p.evaluate(CARD)['n'] == '하늘이의 첫 화면에 보여요')
    p.click('.jrc'); p.wait_for_selector('.jr-rep .jr-card'); p.wait_for_timeout(300)
    p.go_back(); p.wait_for_selector('.fam'); p.wait_for_timeout(600)
    ok('같은 날 드나듦 = 글 그대로', p.evaluate(CARD)['n'] == '하늘이의 첫 화면에 보여요')
    p.click('.jrc'); p.wait_for_selector('.jr-rep .jr-card'); p.wait_for_timeout(300)
    p.clock.run_for(5 * 3600000)
    p.go_back(); p.wait_for_selector('.fam'); p.wait_for_timeout(900)
    a = p.evaluate(CARD); ok('날이 바뀌면 글 · 고른 말 모두 새로', a['n'] == '' and '*' not in a['b'], a)
    clean(p, 'b3'); c.close()
    # A6 이름 꼴: 성장일지 카드와 보호자 카드가 같은 이름
    for nm, w in (('김솔', '솔이의'), ('박지', '지의'), ('김하늘', '하늘이의'), ('이바다', '바다의')):
        c, p = go(br, url)
        p.add_init_script(NAMES % nm); p.evaluate("() => localStorage.removeItem('lec-feed0')"); again(p, 2500)
        a = p.evaluate("() => [document.querySelector('.fam-l').textContent, document.querySelector('.jrc-n,.jrc-t').textContent, document.querySelector('.fam-c p').textContent]")
        ok('이름 %s = %s(두 카드 같음)' % (nm, w), a[0].startswith(w + ' 한 주') and a[1].startswith(w + ' 성장일지') and a[2] == w[:-1] + '에게 한마디', a)
        c.close()
    # 첫 답이 오는 사이 누름(보관 카드에서)
    c, p = go(br, url); p.clock.run_for(70000)
    p.add_init_script("window.__lecSlow = {lec_family: 2500}")
    p.reload(wait_until='load'); p.wait_for_selector('.fam-b'); p.wait_for_timeout(1500); p.click('.fam-b[data-v="2"]'); p.wait_for_timeout(3500)
    ok('받는 사이 누른 것이 늦은 답에 지워지지 않음', p.evaluate(CARD)['b'] == '애썼어 고마워* 응원할게', p.evaluate(CARD))
    clean(p, 'b2'); c.close()


def part_c(br, url, o):
    c, p = go(br, url, pre=None)
    ok('고른 적 없음 · 자녀 하나 = 학생(카드 없음 · 가벼운 부름 하나)', p.evaluate(CARD) is None and p.evaluate(LINE) is None and p.evaluate(CALLS) == ['mes'], p.evaluate(CALLS))
    sheet(p)
    a = p.evaluate("() => { const r = [...document.querySelectorAll('#pwaSheet .mscm')]; return r.map(x => x.getAttribute('aria-label') + ':' + [...x.querySelectorAll('button')].map(b => b.textContent + (b.getAttribute('aria-pressed') === 'true' ? '*' : '')).join(' ')); }")
    ok('이름 판 = «이 폰은» 이 «화면» 바로 위 · 맨 아래 «단추 소리»', a[0] == '이 폰은:학생* 보호자' and a[1].startswith('화면:') and a[2] == '단추 소리:켬* 끔' and len(a) == 3, a)
    if o.shots:
        p.screenshot(path=os.path.join(o.shots, '이름판_390.png'))
    p.click('[data-act="mewho"][data-v="p"]'); p.wait_for_timeout(1500)
    ok('보호자를 고르면 뒤에서 바로 카드', (p.evaluate(CARD) or {}).get('t') == '놓쳤던 어휘 9개를 되찾았어요' and p.evaluate("() => localStorage.getItem('lec-who0')") == '"p"', p.evaluate(CARD))
    ok('판은 열린 채 · 고른 표시', p.evaluate("() => !!document.querySelector('#pwaSheet [data-act=\"mewho\"][data-v=\"p\"][aria-pressed=\"true\"]')"))
    p.click('[data-act="mewho"][data-v="s"]'); p.wait_for_timeout(900)
    ok('다시 학생 = 카드 없음 · 더 부르지 않음', p.evaluate(CARD) is None and p.evaluate(CALLS) == ['mes', 'mep'], p.evaluate(CALLS))
    p.click('[data-act="mewho"][data-v="p"]'); p.wait_for_timeout(600); shut(p)
    # 나가기 → 남김
    sheet(p); p.click('[data-act="logout"]'); p.wait_for_timeout(600); p.click('[data-act="logout"]'); p.wait_for_selector('#lgName'); p.wait_for_timeout(400)
    a = p.evaluate("() => Object.keys(localStorage).filter(k => /^lec-(who0|fam0|cheer0)$/.test(k))")
    ok('나가기 = «이 폰은»만 남고 카드 · 한마디 보관은 지움', a == ['lec-who0'], a)
    login(p); p.wait_for_timeout(700)
    ok('다시 들어와도 보호자', p.evaluate(CARD) is not None)
    clean(p, 'c1'); c.close()
    # 자녀 둘
    c, p = go(br, url, pre=None)
    p.click('.top [data-act="me"]'); p.wait_for_selector('#pwaSheet .msh'); p.wait_for_timeout(500)
    p.click('[data-act="kidadd"]'); login(p, '이바다', '2345'); p.wait_for_timeout(900)
    ok('자녀 둘 = 보호자로 봄 · 이바다는 아무것도 없어 카드 없음', p.evaluate(CARD) is None and p.evaluate(LINE) is None and p.evaluate(CALLS)[-1] == 'mep', p.evaluate(CALLS))
    p.evaluate("() => LecMock.fam('이바다', {kind: 'hk', n: 2, ask: []})")
    sheet(p); p.click('[data-act="kid"]'); p.wait_for_selector('.fam', timeout=8000); p.wait_for_timeout(500)
    a = p.evaluate(CARD); ok('첫째로 바꿈 = 첫째 카드', a and a['l'].startswith('하늘이의') and a['a'], a)
    p.click('.fam-b[data-v="3"]'); p.wait_for_timeout(300); p.click('.fam-w[data-i="1"]')
    n = p.evaluate('() => LecMock.cheerRows().length')
    ok('한마디는 그 자녀에게만', n == 1 and p.evaluate("() => { const d = LecMock.db(), k = d.key.find(x => x.sname === '김하늘'); return LecMock.cheerRows()[0].sid === k.sid; }"), n)
    p.clock.run_for(3700000)
    sheet(p); p.click('[data-act="kid"]'); p.wait_for_timeout(1800)
    a = p.evaluate(CARD); ok('둘째로 바꿈 = 둘째 것만(첫째 카드 · 한마디 안 섞임)', a is None or (a['l'].startswith('이바다의') is False and a['l'].startswith('바다의') and '*' not in a['b']), a)
    sheet(p); p.click('[data-act="kid"]'); p.wait_for_timeout(1500)
    a = p.evaluate(CARD); ok('첫째로 돌아오면 고른 말 그대로', a and a['b'].endswith('응원할게*'), a)
    sheet(p); p.click('[data-act="kidout"]'); p.wait_for_timeout(600); p.click('[data-act="kidout"]'); p.wait_for_timeout(1800)
    a = p.evaluate("() => Object.keys(JSON.parse(localStorage.getItem('lec-fam0') || '{}')).length")
    ok('이 폰에서 빼기 = 그 자녀 보관만 지움', a <= 1, a)
    clean(p, 'c2'); c.close()
    # 히즈톡에서 보호자
    c, p = go(br, url, pre="() => localStorage.setItem('lec-vo-who', JSON.stringify('p'))")
    ok('히즈톡에서 «보호자»로 쓴 폰 = 보호자', p.evaluate(CARD) is not None)
    clean(p, 'c3'); c.close()
    c, p = go(br, url, pre="() => { localStorage.setItem('lec-vo-who', JSON.stringify('p')); localStorage.setItem('lec-who0', JSON.stringify('s')); }")
    ok('직접 고른 «학생»이 먼저', p.evaluate(CARD) is None)
    c.close()


def dom(p):
    return p.evaluate("() => document.getElementById('app').innerHTML")


def part_d(br, url, o):
    S = "() => LecMock.cheerSeed('김하늘', %d, '%s')"
    c, p = go(br, url, pre=None); p.evaluate(S % (3, '2026-12-23')); p.clock.run_for(70000); again(p)
    ok('학생 폰 = 한 줄', p.evaluate(LINE) == '보호자의 한마디/응원할게' and p.evaluate(CARD) is None, p.evaluate(LINE))
    ok('자리 = 머리 바로 아래 · 누르는 것 아님', p.evaluate("() => { const e = document.querySelector('.fam-y'), b = e.previousElementSibling; return /top|nts/.test(b.className) && !e.closest('[data-act]') && !e.querySelector('button,a'); }"))
    if o.shots:
        p.screenshot(path=os.path.join(o.shots, '학생폰_한줄_390.png'))
    again(p); ok('같은 날 다시 엶 = 그대로 보임', p.evaluate(LINE) == '보호자의 한마디/응원할게')
    p.clock.run_for(5 * 3600000); again(p); ok('다음 날 = 없음(본 날까지만)', p.evaluate(LINE) is None, p.evaluate(LINE))
    p.evaluate(S % (1, '2026-12-24')); p.clock.run_for(70000); again(p); ok('새 한마디 = 다시 보임', p.evaluate(LINE) == '보호자의 한마디/애썼어', p.evaluate(LINE))
    p.evaluate(S % (0, '2026-12-24')); p.clock.run_for(70000); again(p); ok('거두면 사라짐 · 이미 본 옛 한마디가 다시 나오지 않음', p.evaluate(LINE) is None, p.evaluate(LINE))
    clean(p, 'd1'); c.close()
    for d, w in (('2026-12-17', True), ('2026-12-16', False)):
        c, p = go(br, url, pre=None); p.evaluate(S % (2, d)); p.clock.run_for(70000); again(p)
        ok('못 본 채 · 보낸 날 %s · 오늘 12-23 = %s' % (d, '보임' if w else '없음'), (p.evaluate(LINE) == '보호자의 한마디/고마워') == w, p.evaluate(LINE)); c.close()
    c, p = go(br, url); p.evaluate(S % (2, '2026-12-22')); again(p)
    ok('보호자 폰에는 한 줄 없음', p.evaluate(LINE) is None and p.evaluate(CARD) is not None); c.close()
    # 흉내 서버: 열쇠 틀림 · 동의 전 · 남의 것 · 이름 바뀜 · 합침 · 지움
    c, p = go(br, url, pre=None)
    a = p.evaluate("""async () => { const f = LecMock.rpc, d0 = LecMock.db(), k = d0.key.find(x => x.sname === '김하늘'), out = {};
      out.bad = [await Lec.famMe('nope', 'p'), await Lec.cheerPut('nope', 1)];
      const key = Lec.lsGet('lec-key', ''); await Lec.cheerPut(key, 3);
      let d = LecMock.db(); d.consent = d.consent.filter(x => x.sid !== k.sid); LecMock.save(d); out.con = [await Lec.famMe(key, 's'), await Lec.cheerPut(key, 1)]; return out; }""")
    ok('틀린 열쇠 · 동의 전 = err 그대로', [x['err'] for x in a['bad'] + a['con']] == ['key', 'key', 'consent', 'consent'], a)
    c.close()
    # 옛 서버 = 손대기 전 앱과 한 글자도 같은 화면 · 부름 한 번
    if o.base:
        s2, u2 = H.serve(o.base)
        for nm, q, who in (('학생', 'nofam=1', None), ('보호자로 고른 폰', 'nofam=1', P), ('새 서버의 학생 폰(한마디 없음)', '', None)):
            c, p = go(br, url, pre=who, q=q); a = dom(p); er = p._er
            sheet(p); a2 = p.evaluate("() => document.querySelector('#pwaSheet').innerHTML"); c.close()
            c, p = go(br, u2, pre=who, q=''); b = dom(p); sheet(p); b2 = p.evaluate("() => document.querySelector('#pwaSheet').innerHTML"); c.close()
            ok('옛 화면과 같음 · ' + nm, a == b and (a2 == b2 or q == '') and not er, [len(a), len(b), len(a2), len(b2), er[:2]])
        s2.shutdown()
    c, p = go(br, url, q='nofam=1'); n = p.evaluate("() => LecMock.callLog ? LecMock.callLog().filter(x => /family|cheer/.test(x.fn || x)).length : -1"); again(p)
    ok('함수 없는 서버 = 카드 · «이 폰은» 줄 없음', p.evaluate(CARD) is None and p.evaluate(LINE) is None, n); clean(p, 'd4'); c.close()
    # 넣었다가 되돌린 서버: 보관한 카드도 사라짐
    c, p = go(br, url); p.clock.run_for(70000); p.add_init_script("document.addEventListener('DOMContentLoaded', () => 0); Object.defineProperty(window, '__x', {value: 1});")
    p.goto(url + 'class.html?demo=1&fake=1&t=1&jn=1&nofam=1', wait_until='load'); p.wait_for_selector('.top [data-act="me"]'); p.wait_for_timeout(1800)
    ok('되돌린 서버 = 보관한 카드도 사라짐', p.evaluate(CARD) is None and p.evaluate("() => localStorage.getItem('lec-fam0')") is None, p.evaluate(CARD)); clean(p, 'd5'); c.close()
    # 미리 보기 = 부름 0 · 새 것 0
    c, p, fr = H.pv(br, url, 'hk=0')
    fr.evaluate("() => { localStorage.setItem('lec-who0', JSON.stringify('p')); location.replace('#'); }"); p.wait_for_timeout(1500)
    n = p.evaluate('() => LecMock.famCalls().length') + (fr.evaluate('() => (window.LecMock ? LecMock.famCalls().length : 0)'))
    ok('미리 보기 = 부름 0 · 카드 0', n == 0 and fr.evaluate(CARD) is None and fr.evaluate(LINE) is None, n); clean(p, 'd6'); c.close()


CONTRAST = r"""() => { const lum = c => { const v = c.map(x => { x /= 255; return x <= .03928 ? x / 12.92 : Math.pow((x + .055) / 1.055, 2.4); }); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; };
  const px = s => { const m = s.match(/[\d.]+/g).map(Number); return m.length > 3 && m[3] === 0 ? null : m.slice(0, 3); };
  const bg = e => { while (e) { const b = px(getComputedStyle(e).backgroundColor); if (b) return b; e = e.parentElement; } return [255, 255, 255]; };
  return [...document.querySelectorAll('.fam-l,.fam-p,.fam-t,.fam-q,.fam-w>b,.fam-m,.fam-c>p:first-child,.fam-b,.fam-y>*')].map(e => { const a = lum(px(getComputedStyle(e).color)), b = lum(bg(e)); return [e.className || e.tagName, Math.round((Math.max(a, b) + .05) / (Math.min(a, b) + .05) * 10) / 10]; }).filter(x => x[1] < 4.5); }"""


def part_e(br, url, o):
    for w, h, dark in ((390, 844, False), (390, 844, True), (320, 640, False), (320, 640, True), (1280, 900, False), (1280, 900, True)):
        tag = '%d%s' % (w, '_먹빛' if dark else '')
        c, p = go(br, url, w=w, h=h, fonts=True, pre="() => { localStorage.setItem('lec-who0', JSON.stringify('p')); localStorage.setItem('lec-scheme', JSON.stringify('%s')); }" % ('dark' if dark else 'light'))
        again(p, 1800)
        p.click('.fam-w[data-i="0"]'); p.click('.fam-b[data-v="3"]'); p.wait_for_timeout(500)
        a = p.evaluate("""() => { const r = s => [...document.querySelectorAll(s)].map(e => e.getBoundingClientRect()); const d = document.documentElement;
          return {ov: d.scrollWidth - innerWidth, w: r('.fam-w').map(x => x.height), b: r('.fam-b').map(x => [x.height, x.width]), clip: [...document.querySelectorAll('.fam-b,.fam-l,.fam-m,.fam-t')].filter(e => e.scrollWidth > e.clientWidth + 1).map(e => e.textContent),
            l: [document.querySelector('.fam').getBoundingClientRect().left, document.querySelector('.jrc').getBoundingClientRect().left, document.querySelector('.fam').getBoundingClientRect().width, document.querySelector('.jrc').getBoundingClientRect().width], dk: document.documentElement.classList.contains('dk')}; }""")
        ok('%s 넘침 0 · 누를 자리 44 이상 · 잘린 글 0 · 일지 카드와 같은 선' % tag, a['ov'] <= 0 and min(a['w']) >= 48 and all(x[0] >= 44 and x[1] >= 44 for x in a['b']) and not a['clip'] and abs(a['l'][0] - a['l'][1]) < 1 and abs(a['l'][2] - a['l'][3]) < 1 and a['dk'] == dark, a)
        b = p.evaluate(CONTRAST); ok('%s 대비 4.5 이상' % tag, not b, b)
        if o.shots:
            y = p.evaluate("() => { const e = document.querySelector('.fam'); scrollTo(0, Math.max(0, e.getBoundingClientRect().top + scrollY - 190)); return 1; }"); p.wait_for_timeout(500)
            p.screenshot(path=os.path.join(o.shots, '보호자폰_%s.png' % tag))
        clean(p, tag); c.close()
    # 학생 한 줄 · 이름 판 — 먹빛 · 320
    for w, dark in ((320, False), (390, True)):
        c, p = go(br, url, w=w, h=700, fonts=True, pre="() => localStorage.setItem('lec-scheme', JSON.stringify('%s'))" % ('dark' if dark else 'light'))
        p.evaluate("() => LecMock.cheerSeed('김하늘', 3, '2026-12-23')"); p.clock.run_for(70000); again(p, 1800)
        a = p.evaluate("() => [document.documentElement.scrollWidth - innerWidth, document.querySelector('.fam-y').getBoundingClientRect().height]")
        b = p.evaluate(CONTRAST); ok('학생 한 줄 %d%s = 한 줄 · 대비' % (w, ' 먹빛' if dark else ''), a[0] <= 0 and a[1] <= 26 and not b, [a, b])
        if o.shots:
            p.screenshot(path=os.path.join(o.shots, '학생폰_한줄_%d%s.png' % (w, '_먹빛' if dark else '')))
        sheet(p)
        a = p.evaluate("() => [...document.querySelectorAll('#pwaSheet .mscm')].map(x => [x.scrollWidth - x.clientWidth, x.getBoundingClientRect().height])")
        ok('이름 판 %d 넘침 0' % w, all(x[0] <= 0 and x[1] >= 44 for x in a) and len(a) == 3, a)
        if o.shots:
            p.screenshot(path=os.path.join(o.shots, '이름판_%d%s.png' % (w, '_먹빛' if dark else '')))
        clean(p, 'line%d' % w); c.close()
    # 움직임 줄이기 = 불투명도만
    c, p = go(br, url, reduce=True)
    a = p.evaluate("() => { const e = document.createElement('div'); e.className = 'fam in'; document.body.appendChild(e); const n = getComputedStyle(e).animationName; e.remove(); return n; }")
    ok('움직임 줄이기 = 움직임 없음(앱 전체 규칙)', a == 'none', a); clean(p, 'reduce'); c.close()
    # 긴 뜻 · 긴 단어 · 긴 이름
    c, p = go(br, url, w=320, h=640, pre="() => { localStorage.setItem('lec-who0', JSON.stringify('p')); LecMock.fam('김하늘', {kind: 'back', n: 128, ask: [{w: 'counterrevolutionary movement', m: '가나다라마 바사아자차 카타파하 가나다라'}, {w: 'a', m: '하나'}]}); }")
    p.click('.fam-w[data-i="0"]'); p.wait_for_timeout(200)
    a = p.evaluate("() => { const b = document.querySelector('.fam-w'), x = b.children[0].getBoundingClientRect(), y = b.children[1].getBoundingClientRect(); return [document.documentElement.scrollWidth - innerWidth, x.right <= y.left + 1, b.getBoundingClientRect().height]; }")
    ok('320 긴 단어 · 긴 뜻 = 안 겹침 · 안 넘침', a[0] <= 0 and a[1], a); clean(p, 'long'); c.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--part', default='a,b,c,d,e'); ap.add_argument('--base', default=''); ap.add_argument('--shots', default='')
    o = ap.parse_args()
    if o.shots:
        os.makedirs(o.shots, exist_ok=True)
    os.environ.setdefault('HIS_CLASS_PORT', '8162')
    s, url = H.serve(H.REPO)
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--disable-gpu', '--disable-extensions'])
        for k in o.part.split(','):
            try:
                {'a': part_a, 'b': part_b, 'c': part_c, 'd': part_d, 'e': part_e}[k](br, url, o)
            except Exception:
                ok('묶음 %s 끝까지' % k, False, traceback.format_exc()[-500:])
        br.close()
    bad = [n for t, n in R if not t]
    print('합계 %d · 통과 %d · 실패 %d' % (len(R), len(R) - len(bad), len(bad)))
    for n in bad:
        print('  실패 ' + n)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
