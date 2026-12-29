# -*- coding: utf-8 -*-
"""학습 세트 화면(class-set.js · SP1 12-29) 학생 화면 검사 · 흉내 서버(?demo=1&fake=1&t=1) · 바깥 요청 0
python _check/class_sp_set_e2e.py             (전부 · 4분 안쪽)
python _check/class_sp_set_e2e.py 흐름 시간     (이름이 든 것만: 첫화면 흐름 자판 시험 시간 보냄 결과 구문 문법 판면 PC 옛길)
HIS_SP_SHOTS=폴더 면 그림 sp_*.png
"""
import json, os, re, sys, time, traceback

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import class_sn1_e2e as E
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding='utf-8')
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SV, SG, SM = ['5e710000-0000-4000-8000-00000000000%d' % i for i in (1, 2, 3)]
SHOTS = os.environ.get('HIS_SP_SHOTS') or ''
RES, CUR = [], ['']
URL = ''


def ok(n, v, d=''):
    RES.append((CUR[0], n, bool(v)))
    if not v:
        print('  실패 · %s · %s · %s' % (CUR[0], n, str(d)[:600]), flush=True)
    return bool(v)


def shot(p, n):
    if SHOTS:
        p.wait_for_timeout(150)
        p.screenshot(path=os.path.join(SHOTS, 'sp_%s.png' % n))


def setdb(p, js, *a):
    """세트 값을 바꿈(흉내 서버) · js = (s, D) => …"""
    p.evaluate("([id, a]) => { const D = LecMock.db(), s = D.set.filter(x => x.id === id)[0]; (%s)(s, D, a); LecMock.save(D); }" % js, [a[0] if a else SV, a[1] if len(a) > 1 else None])


def login(p, q=''):
    p.goto(URL + 'class.html?demo=1&fake=1&t=1' + q)
    p.wait_for_function("() => window.LecMock && window.Lec && (document.querySelector('#lgName') || document.querySelector('#setGrp .s1t'))")
    if p.locator('#lgName').count():
        p.fill('#lgName', '김하늘'); p.fill('#lgPin', '1234'); p.click('#lgBtn')
        p.wait_for_selector('.cons [data-act=agree], #setGrp .s1t')
        if p.locator('.cons [data-act=agree]').count():
            p.click('.cons [data-act=agree]')
    p.wait_for_selector('#setGrp .s1t')
    p.wait_for_timeout(250)


def again(p):
    p.reload()
    p.wait_for_selector('#setGrp .s1t')
    p.wait_for_timeout(250)


def opn(p, k='어휘', wait='.zr .s'):
    p.evaluate("(k) => { const e = [...document.querySelectorAll('#setGrp .srow')].filter(x => (x.getAttribute('aria-label') || '').indexOf(k) === 0)[0]; e.click(); }", k)
    if wait:
        p.wait_for_selector(wait)
    p.wait_for_timeout(120)


def start(br, q='', pre=None, k='어휘', wait='.zr .s', **kw):
    c, p = E.ctx(br, **kw)
    login(p, q)
    if pre:
        for x in pre:
            setdb(p, *x)
        again(p)
    if k:
        opn(p, k, wait)
    return c, p


def clean(c, p):
    ok('페이지 오류 0', not p._er, p._er)
    c.close()


ANS = """(id) => { const I = LecMock.db().set.filter(s => s.id === id)[0].items, w = document.querySelector('.zc .sqw'), m = document.querySelector('.zc .zm');
  if (w) { const it = I.filter(x => x.w === w.textContent)[0]; return ['c', [...document.querySelectorAll('.sopt')].map(e => e.textContent === it.m), it.k]; }
  if (m) { const it = I.filter(x => x.m === m.textContent)[0]; return ['w', it.w, it.k]; } return ['', '', '']; }"""


def ty(p, s):
    for ch in s:
        p.locator('#zPad [data-k="%s"]' % ch).tap()


def title(p):
    return p.evaluate("() => { const t = document.querySelector('.sht'); return t ? t.textContent : ''; }")


def big(p):
    return p.evaluate("() => { const b = [...document.querySelectorAll('.sw .btn-fill')].filter(e => e.offsetWidth); return b.map(e => e.textContent).join('|'); }")


def txt(p):
    return p.evaluate("() => document.querySelector('.sw').innerText.replace(/\\s+/g, ' ')")


def stry(p):
    return p.evaluate("() => { const t = LecMock.db().stry.slice(-1)[0]; return t || null; }")


def pre_ans(p, wr, sid=SV):
    """마지막 한 문제만 남기고 흉내 서버에 바로 답함 · wr = 틀릴 수"""
    return p.evaluate("""async ([id, wr]) => { const K = JSON.parse(localStorage.getItem('lec-key')), r = await Lec.setTest(K, id); if (!r.ok) return r; const o = Lec.setOrder(r.q, r.n), q = LecMock.db().stry.filter(t => t.id === r['try'])[0].qs; let c = 0;
      for (const i of o.slice(0, -1)) { c += 1; const a = q[i]; await Lec.setAns(K, r['try'], i, c <= wr ? (a.f === 'c' ? a.o.filter(x => x !== a.a)[0] : 'zz') : a.a); } const l = q[o[o.length - 1]]; return [l.f, l.a]; }""", [sid, wr])


def one(p, right=True):
    p.wait_for_timeout(280)   # 문제가 바뀐 바로 뒤의 누름은 앱이 안 받음(T_GAP)
    a = p.evaluate(ANS, SV)
    if a[0] == 'c':
        p.locator('.sopt').nth(a[1].index(right)).click()
    else:
        ty(p, a[1] if right else 'zz'); p.locator('#zPad .btn-fill').tap()
    return a


def finish(p):
    """남은 문제(끝 한 번 더까지)를 모두 맞게 답해 결과까지"""
    for _ in range(80):
        if p.locator('.zrs').count():
            return
        if p.evaluate("() => !!document.querySelector('.zc') && !document.querySelector('.sopts.fbin') && !document.querySelector('#zPad .btn-fill[disabled]') && !document.querySelector('.zx.h')"):
            one(p)
        p.wait_for_timeout(120)


def calls(p, fn):
    return p.evaluate("(f) => LecMock.callLog().filter(x => JSON.stringify(x).indexOf(f) >= 0).length", fn)


# ------------------------------------------------------------------ 첫 화면
def t_home(br):
    c, p = start(br)
    s = txt(p)
    ok('이름 · 개수 · 통과 기준', '42개 · 90점부터 통과' in s, s)
    ok('막대 셋', p.locator('.zst button').count() == 3 and p.locator('.zst .zbar b').count() == 1)
    ok('통과 자리 = 90%', p.evaluate("() => document.querySelector('.zst .zbar b').style.left") == '90%')
    ok('큰 단추 하나 = 1–10 외우기', big(p) == '1–10 외우기', big(p))
    ok('지금 외울 10개', p.locator('.zr li').count() == 10 and '지금 외울 10개' in s)
    p.click('[data-act=s1Zall]'); ok('모두 펼침', p.locator('.zr li').count() == 42)
    p.click('[data-act=s1Zall]'); ok('다시 접음', p.locator('.zr li').count() == 10)
    for v, f in (('m', 'm'), ('e', 'e')):
        p.click('[data-act=s1Zc][data-v=%s]' % v)
        ok('가림 %s = 열 줄' % v, p.locator('.zr button.%s .c' % f).count() == 10 and p.locator('[data-act=s1Zc][aria-pressed=true]').count() == 1)
        p.locator('.zr button.%s' % f).nth(2).click()
        ok('누른 줄만 보임', p.locator('.zr button.%s .c' % f).count() == 9 and p.locator('.zr button.%s' % f).nth(2).inner_text().strip() != '')
        p.locator('.zr button.%s' % f).nth(2).click(); ok('다시 누르면 가림', p.locator('.zr button.%s .c' % f).count() == 10)
    n = p.evaluate("() => __say.heard.length"); p.locator('.zr .s').first.click(); p.wait_for_timeout(250)
    ok('소리 단추 = 지금 소리 길', p.evaluate("() => __say.heard.slice(-1)[0].t") == 'abandon' and p.evaluate("() => __say.heard.length") > n)
    p.click('.zst [data-act=s1mem]'); p.wait_for_selector('#vCard'); ok('막대의 외우기 = 그것만(세 토막 없음)', p.locator('.zb3').count() == 0 and p.locator('.sbar').count() == 1)
    p.click('[data-act=s1back]'); p.wait_for_selector('.zst'); p.click('[data-act=s1back]'); p.wait_for_selector('#setGrp .s1t'); ok('첫 화면의 뒤로 = 목록', True)
    clean(c, p)
    c, p = start(br, pre=[('(s) => { s.pass_pc = 80; s.ans_t = 2; }',)])
    s = txt(p); ok('통과 기준 80 · 시간 안내', '80점부터 통과' in s and '고르기 10초 · 쓰기 25초 안에 답해요' in s and p.evaluate("() => document.querySelector('.zst .zbar b').style.left") == '80%', s)
    clean(c, p)
    c, p = start(br, q='&nosp=1')
    s = txt(p); ok('옛 서버 = 90점 · 시간 없음', '90점부터 통과' in s and '초 안에' not in s, s)
    p.click('.ztx'); p.wait_for_selector('.zc'); ok('옛 서버 시험 = 시간 줄 없음', p.locator('#zTm').count() == 0)
    clean(c, p)


# ------------------------------------------------------------------ 외우기 → 고르기 → 쓰기
def swipe(p, dx):
    b = p.locator('#vCard').bounding_box(); x, y = b['x'] + b['width'] / 2, b['y'] + b['height'] / 2
    s = p.context.new_cdp_session(p)
    s.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y}]})
    for i in range(1, 9):
        s.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x + dx * i / 8, 'y': y}]})
        p.wait_for_timeout(16)
    s.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})


def t_flow(br):
    c, p = E.ctx(br)
    pic = []; p.on('request', lambda r: pic.append(r.url) if 'class-pic' in r.url else None)   # 어휘 그림은 보류: im 이 와도 그리지도 받지도 않음
    login(p); setdb(p, "(s) => { s.items[0].im = 'pic_ok'; }"); again(p); opn(p)
    p.click('.zft .btn-fill'); p.wait_for_selector('#vCard')
    ok('세 토막 · 이름 · 셈', p.locator('.zb3 .zbar').count() == 3 and title(p) == '외우기' and '1 / 10' in txt(p))
    p.click('#vCard'); p.wait_for_timeout(450)
    ok('뒤 = 영어 · 뜻 · 예문', p.locator('#vCard .ve').inner_text() == 'abandon' and p.locator('#vCard .vm').inner_text() == '버리다' and p.locator('.zex b').inner_text() == 'abandon' and p.locator('.zex small').count() == 1)
    ok('뒷면에 그림이 없다 · class-pic 을 받지 않는다', p.locator('#vCard img').count() == 0 and not pic, pic)
    v = p.evaluate("() => { const r = q => document.querySelector('#vCard ' + q).getBoundingClientRect(), b = r('.vb'), s = getComputedStyle(document.querySelector('#vCard .vb')); return [r('.ve').top - b.top - parseFloat(s.paddingTop), b.bottom - parseFloat(s.paddingBottom) - r('.zex').bottom, r('.vm').top - r('.ve').bottom]; }")
    ok('그림이 있던 빈 높이가 없음 = 위아래 고르게', abs(v[0] - v[1]) < 3 and v[2] < 12, v)
    shot(p, 'card'); swipe(p, 170); p.wait_for_timeout(700)
    ok('오른쪽으로 밀기 = 다음 장', '2 / 10' in txt(p), txt(p)[:80])
    swipe(p, -170); p.wait_for_timeout(700); ok('왼쪽 = 다시(맨 뒤로)', '2 / 10' in txt(p) or '3 / 10' in txt(p), txt(p)[:80])
    p.click('[data-act=s1yes]'); p.wait_for_timeout(380)
    p.click('[data-act=s1back]'); p.wait_for_selector('.zst'); p.wait_for_timeout(500)
    m = p.evaluate("(id) => { const x = LecMock.db().sprog.filter(q => q.set_id === id && q.sid.indexOf('s1001') === 0)[0]; return x ? Object.keys(x.cards || {}).filter(k => x.cards[k].s === 1).length : 0; }", SV)
    ok('그만 = 여태 외운 것 저장', m >= 2 and '%d / 42' % m in txt(p), [m, txt(p)[:160]])
    p.click('.zft .btn-fill'); p.wait_for_selector('#vCard'); ok('이어 하기 = 오늘 안 것은 건너뜀', '/ 10' not in p.locator('.sc').inner_text(), p.locator('.sc').inner_text())
    n0 = calls(p, 'lec_set_answer')
    for _ in range(40):
        if title(p) != '외우기':
            break
        p.click('[data-act=s1yes]'); p.wait_for_timeout(380)
    ok('저절로 고르기', title(p) == '고르기' and p.locator('.sopt').count() == 4)
    p.wait_for_timeout(300); a = p.evaluate(ANS, SV); wk = a[2]; p.locator('.sopt').nth(a[1].index(False)).click(); p.wait_for_timeout(100)
    ok('틀림 = 바른 것과 고른 것 표시', p.locator('.sopt.ok').count() == 1 and p.locator('.sopt.no').count() == 1)
    p.wait_for_timeout(1700); seen = []
    for _ in range(16):
        if title(p) != '고르기':
            break
        p.wait_for_timeout(270); seen.append(one(p)[2]); p.wait_for_timeout(850)
    ok('틀린 것은 끝에 다시', len(seen) == 10 and seen[-1] == wk, [seen, wk])
    p.wait_for_selector('#zPad'); ok('저절로 쓰기', title(p) == '쓰기')
    p.wait_for_timeout(300); p.locator('#zPad .btn-fill').tap(); ok('빈칸 = 알려 줌', '먼저 영어를 써요' in p.locator('#sFb').inner_text())
    ty(p, 'zz'); p.locator('#zPad .btn-fill').tap(); p.wait_for_timeout(300); ok('틀리면 바른 답 · 다음', '바른 답' in txt(p) and big(p) == '다음', txt(p)[:200]); p.locator('#zPad .btn-fill').tap()
    for _ in range(16):
        p.wait_for_timeout(300)
        if not p.locator('#zPad').count():
            break
        one(p); p.wait_for_timeout(850)
    p.wait_for_selector('.zst'); p.wait_for_timeout(400)
    ok('다음 할 일 = 11–20 외우기', big(p) == '11–20 외우기' and '10 / 42' in txt(p), [big(p), txt(p)[:160]])
    ok('연습은 서버에 답을 안 보냄', calls(p, 'lec_set_answer') == n0 and not stry(p))
    clean(c, p)


# ------------------------------------------------------------------ 자판
def t_keys(br):
    c, p = start(br, pre=[("(s) => { s.items = s.items.slice(0, 10); s.items[0].w = 'well-known'; s.items[1].w = 'give up'; }",)])
    p.click('.zft .btn-fill'); p.wait_for_selector('#vCard')
    for _ in range(12):
        if title(p) != '외우기':
            break
        p.click('[data-act=s1yes]'); p.wait_for_timeout(380)
    for _ in range(12):
        if title(p) != '고르기':
            break
        p.wait_for_timeout(280); one(p); p.wait_for_timeout(850)
    p.wait_for_selector('#zPad'); p.wait_for_timeout(300)
    ok('기기 자판 안 올라옴 = 실제 입력 칸 없음', p.locator('.sw input:not([type=hidden])').count() == 0)
    ok('붙임표가 든 세트 = 붙임표 글쇠', p.locator('#zPad [data-k="-"]').count() == 1)
    ty(p, "ab c'"); ok('친 글자', p.locator('#zX span').inner_text() == "ab c'", p.locator('#zX').inner_text())
    ty(p, '<<'); ok('지우기', p.locator('#zX span').text_content() == 'ab ')
    p.keyboard.press('d'); p.keyboard.press('Backspace'); p.keyboard.press('Backspace'); ok('붙인 자판도 됨', p.locator('#zX span').text_content() == 'ab')
    p.evaluate("() => document.dispatchEvent(new KeyboardEvent('keydown', { key: 'ㅂ', code: 'KeyQ', bubbles: true }))"); ok('한글 상태 = 글쇠 자리', p.locator('#zX span').text_content() == 'abq')
    p.evaluate("() => { document.querySelector('#zPad [data-k=s]').click(); }"); ok('읽어 주기 누름(닿음 소식 없음)', p.locator('#zX span').text_content() == 'abqs')
    ty(p, '<<<<'); s = c.new_cdp_session(p); s.send('Emulation.setCPUThrottlingRate', {'rate': 8}); ty(p, 'accommodate'); s.send('Emulation.setCPUThrottlingRate', {'rate': 1}); p.wait_for_timeout(300)
    ok('느린 폰 = 두 번 안 쳐짐', p.locator('#zX span').text_content() == 'accommodate', p.locator('#zX').inner_text())
    clean(c, p)
    c, p = start(br, pre=[("(s) => { s.items = s.items.slice(0, 5); s.items[0].w = 'covid 19'; }",)])
    p.click('.ztx'); p.wait_for_selector('.zc')
    for _ in range(8):
        if p.locator('#sIn').count():
            break
        p.wait_for_timeout(280); one(p); p.wait_for_timeout(950)
    ok('자판에 없는 글자가 든 세트 = 기기 자판', p.locator('#zPad').count() == 0 and p.locator('input#sIn[type=text]').count() == 1)
    clean(c, p)


# ------------------------------------------------------------------ 시험 · 답 시간
PC80 = ('(s) => { s.pass_pc = 80; s.ans_t = 2; }',)


def t_test(br):
    c, p = start(br)
    p.click('.ztx'); p.wait_for_selector('.zc'); ok('시간 없는 세트 = 줄 없음 · 막대 있음', p.locator('#zTm').count() == 0 and p.locator('.sbar').count() == 1 and title(p) == '어휘 시험')
    one(p); p.wait_for_timeout(300); t = stry(p); ok('답이 서버에 감', len([a for a in t['ans'] if a]) == 1, t['ans'][:4])
    p.wait_for_timeout(900); p.click('[data-act=s1back]'); p.wait_for_selector('.zst')
    ok('그만 = 첫 화면 · 목록 닫힘', big(p) == '이어서 시험 보기' and p.locator('.zr').count() == 0 and '보는 중' in txt(p), txt(p))
    p.wait_for_timeout(600); ok('새로 읽은 뒤에도 그대로', big(p) == '이어서 시험 보기' and p.locator('.zr').count() == 0)
    p.click('.zft .btn-fill'); p.wait_for_selector('.zc'); ok('이어서 2번부터', '2 / 42' in txt(p), txt(p)[:60])
    p.go_back(); p.wait_for_selector('.zst'); ok('기기 «뒤로» = 첫 화면', big(p) == '이어서 시험 보기')
    clean(c, p)


SCALE = "() => { const e = document.querySelector('#zTm'), m = e && /scaleX\\(([\\d.]+)/.exec(e.style.transform); return m ? +m[1] : -1; }"


def t_time(br):
    c, p = start(br, pre=[PC80])
    p.click('.ztx'); p.wait_for_selector('#zTm'); p.wait_for_timeout(1500); a = p.evaluate(SCALE)
    ok('줄이 줄어듦', 0.7 < a < 0.95, a)
    p.click('[data-act=s1back]'); p.wait_for_selector('.zst'); p.wait_for_timeout(1000); p.click('.zft .btn-fill'); p.wait_for_selector('#zTm'); b = p.evaluate(SCALE)
    ok('나갔다 와도 이어서', b < a - 0.08, [a, b])
    p.reload(); p.wait_for_selector('#setGrp .s1t'); opn(p, wait='.zst'); p.click('.zft .btn-fill'); p.wait_for_selector('#zTm'); d = p.evaluate(SCALE)
    ok('앱을 다시 켜도 이어서', 0 < d < b, [b, d])
    p.evaluate("() => { const o = JSON.parse(localStorage.getItem('lec-set-tm')); Object.values(o.r).forEach(x => { x.at -= 60000; }); localStorage.setItem('lec-set-tm', JSON.stringify(o)); }")
    p.click('[data-act=s1back]'); p.wait_for_selector('.zst'); p.click('.zft .btn-fill'); p.wait_for_selector('.sopts.fbin')
    ok('다 된 문제 = 답 없음으로 보냄', '시간이 다 됐어요' in txt(p) and '"-"' in json.dumps(stry(p)), txt(p)[-80:])
    p.wait_for_function("() => !document.querySelector('.sopts.fbin')")
    ok('다음 문제 = 새 시간', p.evaluate(SCALE) > 0.85, p.evaluate(SCALE))
    clean(c, p)
    # 쓰기: 친 데까지
    c, p = start(br, k=None, pre=[PC80]); f = pre_ans(p, 0); again(p); opn(p, wait='.zst'); p.click('.zft .btn-fill'); p.wait_for_selector('#zPad')
    ty(p, 'abc'); p.click('[data-act=s1back]'); p.wait_for_selector('.zst'); p.click('.zft .btn-fill'); p.wait_for_selector('#zPad')
    ok('나갔다 와도 친 글자 그대로', p.locator('#zX span').text_content() == 'abc')
    p.evaluate("() => { const o = JSON.parse(localStorage.getItem('lec-set-tm')); Object.values(o.r).forEach(x => { x.at -= 24000; }); localStorage.setItem('lec-set-tm', JSON.stringify(o)); }")
    p.click('[data-act=s1back]'); p.wait_for_selector('.zst'); p.click('.zft .btn-fill'); p.wait_for_selector('.zx.no')
    ok('다 되면 친 데까지 보냄', '"abc"' in json.dumps(stry(p)) and '내 답' in txt(p) and '시간이 다 됐어요' in txt(p), txt(p)[:200])
    clean(c, p)
    # 화면이 숨은 동안 다 됨 → 돌아온 바로 그때
    c, p = start(br, pre=[PC80]); p.click('.ztx'); p.wait_for_selector('#zTm'); p.wait_for_timeout(200)
    p.evaluate("() => { const D = Date.now; Date.now = () => D() + 30000; document.dispatchEvent(new Event('visibilitychange')); }"); p.wait_for_selector('.sopts.fbin')
    ok('숨었다 돌아옴 = 바로 셈', '"-"' in json.dumps(stry(p)))
    clean(c, p)


def t_send(br):
    c, p = start(br, pre=[PC80]); p.click('.ztx'); p.wait_for_selector('#zTm')
    p.evaluate("() => { const f = Lec.setAns; window.__n = 0; Lec.setAns = function () { window.__v = arguments[3]; if (window.__n++ < 1) return Promise.reject(new Error('net')); return f.apply(Lec, arguments); }; }")
    p.wait_for_timeout(300); a = p.evaluate(ANS, SV); p.locator('.sopt').nth(a[1].index(True)).click(); p.wait_for_selector('[data-act=s1Zre]')
    s0 = p.evaluate(SCALE); p.wait_for_timeout(900); ok('못 보냄 = 시간이 멈춤 · 다시 보내기 하나', p.evaluate(SCALE) == s0 and big(p) == '다시 보내기' and p.locator('.sopt:not([disabled])').count() == 0)
    r = p.locator('[data-act=s1Zre]').bounding_box(); ok('다시 보내기가 화면 안', r['y'] + r['height'] <= 844, r)
    p.evaluate("() => { const D = Date.now; Date.now = () => D() + 60000; }"); p.click('[data-act=s1Zre]'); p.wait_for_selector('.sopts.fbin')
    ok('늦게 다시 보내도 고른 답 그대로 = 맞음', '맞아요' in txt(p))
    clean(c, p)
    # 보냈는데 답을 못 받은 채 나감 → 다시 열면 그 답을 그대로 보냄
    c, p = start(br, pre=[PC80]); p.click('.ztx'); p.wait_for_selector('#zTm')
    p.evaluate("() => { const f = Lec.setAns; let n = 0; Lec.setAns = function () { if (n++ < 1) return new Promise(() => {}); return f.apply(Lec, arguments); }; }")
    p.wait_for_timeout(300); a = p.evaluate(ANS, SV); p.locator('.sopt').nth(a[1].index(True)).click(); p.wait_for_timeout(300); p.reload(); p.wait_for_selector('#setGrp .s1t'); opn(p, wait='.zst')
    p.evaluate("() => { const D = Date.now; Date.now = () => D() + 60000; }"); p.click('.zft .btn-fill'); p.wait_for_selector('.zc'); p.wait_for_selector('.sopts.fbin')
    ok('나갔다 와도 보낸 답 그대로 = 맞음', '맞아요' in txt(p) and '"-"' not in json.dumps(stry(p)), txt(p)[-60:])
    clean(c, p)
    # 시간 없는 세트 = 지금처럼 다시 고름
    c, p = start(br); p.click('.ztx'); p.wait_for_selector('.zc'); p.evaluate("() => { const f = Lec.setAns; let n = 0; Lec.setAns = function () { if (n++ < 1) return Promise.reject(new Error('net')); return f.apply(Lec, arguments); }; }")
    one(p); p.wait_for_function("() => /못했어요/.test((document.querySelector('#sFb') || {}).textContent || '')"); ok('시간 없는 세트 = 다시 고를 수 있음', p.locator('.sopt:not([disabled])').count() == 4 and p.locator('[data-act=s1Zre]').count() == 0)
    one(p); p.wait_for_selector('.sopts.fbin'); clean(c, p)


# ------------------------------------------------------------------ 결과
def t_res(br):
    c, p = start(br, k=None, pre=[PC80]); pre_ans(p, 12); again(p); opn(p, wait='.zst'); p.click('.zft .btn-fill'); p.wait_for_selector('.zc'); p.wait_for_timeout(200); one(p); p.wait_for_timeout(1100)
    ok('끝 한 번 더 = 시간 없음', '틀린 문제 한 번 더' in txt(p) and p.locator('#zTm').count() == 0, txt(p)[:120])
    p.click('[data-act=s1back]'); p.wait_for_selector('.zrs'); p.wait_for_timeout(500); s = txt(p)
    ok('점수 · 통과까지', '71점 · 통과까지 9점' in s and '42개 가운데 30개 맞았어요' in s, s[:160]); ok('틀린 어휘 12', p.locator('.zr li').count() == 12 and '내 답' in s)
    ok('단추 하나', big(p) == '틀린 12개 외우고 시험 보기', big(p)); shot(p, 'res'); p.click('[data-act=s1back]'); p.wait_for_selector('#setGrp .s1t'); p.wait_for_timeout(500); opn(p)
    ok('첫 화면 = 점수 · 틀린 어휘', '71점' in txt(p) and '틀린 어휘 12' in txt(p) and big(p) == '틀린 12개 외우고 시험 보기', txt(p)[:200])
    p.evaluate("() => { const D = LecMock.db(), t = D.stry.slice(-1)[0]; for (let i = 0; i < 4; i++) D.stry.push(Object.assign({}, t, { id: Lec.uuid(), tmpx: 1 })); LecMock.save(D); }"); again(p); opn(p)
    ok('하루 횟수를 다 씀 = 시험 단추 없이 외우기', big(p) == '틀린 12개 외우기' and '시험은 내일 다시 볼 수 있어요' in txt(p) and p.locator('.ztx').count() == 0, [big(p), txt(p)[-120:]])
    p.evaluate("() => { const D = LecMock.db(); D.stry = D.stry.filter(t => !t.tmpx); LecMock.save(D); }"); again(p); opn(p)
    p.click('.zft .btn-fill'); p.wait_for_selector('#vCard'); ok('틀린 것만 한 묶음', '1 / 12' in txt(p))
    for _ in range(14):
        if title(p) != '외우기':
            break
        p.click('[data-act=s1yes]'); p.wait_for_timeout(380)
    for _ in range(26):
        if not p.locator('.zc').count():
            break
        p.wait_for_timeout(280); one(p); p.wait_for_timeout(870)
    p.wait_for_selector('.zst'); p.wait_for_timeout(300); ok('외운 뒤 = 다시 시험 보기', big(p) == '다시 시험 보기', big(p))
    p.click('.zft .btn-fill'); p.wait_for_selector('.zc'); ok('다시 보기', '다시 보기' in txt(p) or p.locator('.sopt').count() == 4)
    p.click('[data-act=s1back]'); p.wait_for_selector('.zst'); pre_ans(p, 99); again(p); opn(p, wait='.zst'); p.click('.zft .btn-fill'); p.wait_for_selector('.zc'); p.wait_for_timeout(200); one(p, False); p.wait_for_timeout(1500)
    p.click('[data-act=s1back]')
    ok('또 못 통과 = 외웠음 표시를 지움', p.evaluate("(id) => !(id in JSON.parse(localStorage.getItem('lec-set-wd') || '{}'))", SV)); p.wait_for_selector('#setGrp .s1t'); p.wait_for_timeout(500); opn(p)
    ok('같은 어휘를 또 틀림 = 다시 외우기부터', '외우고 시험 보기' in big(p), big(p))
    pre_ans(p, 0); again(p); opn(p, wait='.zst'); p.click('.zft .btn-fill'); p.wait_for_selector('.zc'); p.wait_for_timeout(200); finish(p); s = txt(p)
    ok('통과', '통과' in s and '통과까지' not in s and big(p) == '말하기', [s[:120], big(p)])
    p.wait_for_timeout(700); f = p.evaluate("() => { const e = document.querySelector('.cel-set img'); if (!e) return null; const r = e.getBoundingClientRect(), c = document.querySelector('.zrs').getBoundingClientRect(), h = document.querySelector('.zrs h1').getBoundingClientRect(); return [e.naturalWidth > 0, Math.abs(r.left + r.right - c.left - c.right) <= 4, r.bottom <= h.top + 1, getComputedStyle(e).opacity, document.querySelectorAll('.k3f').length]; }"); ok('어휘 첫 통과 = 카드 위에 선 캐릭터 하나(§8-338)', f == [True, True, True, '1', 0], f); shot(p, 'pass')
    t = p.evaluate("(id) => { const x = LecMock.db().sprog.filter(q => q.set_id === id && q.sid.indexOf('s1001') === 0)[0]; return x.pass_at != null; }", SV); ok('서버도 통과', t)
    p.click('[data-act=s1back]'); p.wait_for_selector('#setGrp .s1t'); p.wait_for_timeout(500); opn(p); ok('첫 화면 = 말하기 · 학생 앱에는 «시험 다시 보기» 없음', big(p) == '말하기' and not p.locator('.ztx').count(), [big(p), p.locator('.ztx').count()])
    clean(c, p)


# ------------------------------------------------------------------ 화면 검수에서 나온 것(12-29)
HRS = ("(s) => { s.pass_pc = 80; s.ans_t = 2; s.items = s.items.slice(0, 5); s.items.forEach((x, i) => { x.w = (24 + i) + ' hours'; }); }",)
PE = "([q, t]) => document.querySelector(q).dispatchEvent(new PointerEvent(t, { bubbles: true, pointerType: 'touch' }))"
NOKY = "() => localStorage.removeItem('lec-set-ky')"


def last1(p, wr=0):
    """마지막 한 문제(쓰기)만 남긴 시험을 엶"""
    pre_ans(p, wr); p.evaluate(NOKY); again(p); opn(p, wait='.zst'); p.click('.zft .btn-fill'); p.wait_for_selector('.zc'); p.wait_for_timeout(300)


def t_rev(br):
    for wd in (320, 360, 390):
        c, p = start(br, k=None, w=wd, h=700, pre=[HRS]); last1(p)
        ok('%d 모르는 세트 = «폰 자판»과 붙임표 글쇠' % wd, p.locator('#zPad .kb').count() == 1 and p.locator('#zPad .hy').count() == 1)
        a = p.evaluate("() => { const g = document.querySelector('#zPad .g'), r = g.getBoundingClientRect(); return [...g.children].map(b => { const q = b.getBoundingClientRect(); return [b.textContent, Math.round(q.width), q.left >= r.left - .5 && q.right <= r.right + .5 && q.right <= innerWidth && b.scrollWidth <= b.clientWidth + 1 && q.height >= 44 && q.width >= 41.5]; }); }")
        ok('%d 아랫줄이 안 넘침' % wd, all(x[2] for x in a), a); geo(p, '%d 폰 자판' % wd); shot(p, '%d_kb' % wd)
        ty(p, 'ho'); s0 = p.evaluate(SCALE); p.locator('.kb').tap()
        ok('%d 누른 그 자리에서 기기 자판 칸 · 친 데까지 그대로' % wd, p.evaluate("() => [document.activeElement.id, (document.querySelector('input#sIn[type=text]') || {}).value, !!document.querySelector('#zPad')]") == ['sIn', 'ho', False])
        p.wait_for_timeout(700); s1 = p.evaluate(SCALE); ok('%d 답 시간은 이어서 감' % wd, 0 < s1 < s0, [s0, s1]); geo(p, '%d 기기 자판' % wd); shot(p, '%d_kb2' % wd)
        if wd == 360:
            p.click('[data-act=s1back]'); p.wait_for_selector('.zst'); p.click('.zft .btn-fill'); p.wait_for_selector('#zPad'); ok('나갔다 오면 화면 속 자판 · 친 데까지 그대로', p.locator('#zX span').text_content() == 'ho')
        elif wd == 390:
            p.fill('#sIn', 'zz'); p.click('.zft .btn-fill'); p.wait_for_selector('.zx.no'); p.wait_for_timeout(300); p.click('[data-act=s1next]'); p.wait_for_timeout(500)
            ok('다음 쓰기도 기기 자판', p.locator('#zPad').count() == 0 and p.locator('input#sIn[type=text]').count() == 1, txt(p)[:120])
        else:
            w = p.evaluate(ANS, SV)[1]; p.fill('#sIn', w); p.click('.zft .btn-fill'); p.wait_for_selector('.zrs'); ok('숫자가 든 어휘를 침 = 통과', '통과' in txt(p))
        clean(c, p)
    # 0점 · 답이 가는 중에 나옴
    c, p = start(br, k=None, pre=[PC80]); last1(p, 99); one(p, False); p.wait_for_selector('.zx.no'); p.click('[data-act=s1back]'); p.wait_for_selector('#setGrp .s1t'); p.wait_for_timeout(500); opn(p)
    ok('0점도 점수로', p.locator('.zst [data-act=s1test] .v').inner_text() == '0점' and '0점' in p.locator('.zst [data-act=s1test]').get_attribute('aria-label'), txt(p)[:160]); clean(c, p)
    for way in ('늦게 옴', '못 보냄'):
        c, p = start(br, k=None, pre=[PC80]); last1(p)
        p.evaluate("(bad) => { const f = Lec.setAns; Lec.setAns = function () { const a = arguments; return new Promise((o, x) => setTimeout(() => bad ? x(new Error('net')) : f.apply(Lec, a).then(o, x), 1200)); }; }", way == '못 보냄')
        one(p); p.wait_for_timeout(100); p.click('[data-act=s1back]'); p.wait_for_selector('.zst')
        ok(way + ': 가는 중 = 새 판을 못 엶', p.locator('.zft .btn-fill').is_disabled()); n0 = calls(p, 'lec_set_test'); p.click('.zst [data-act=s1test]'); p.wait_for_timeout(100); ok(way + ': 막대를 눌러도 안 열림', p.locator('.zst').count() == 1 and calls(p, 'lec_set_test') == n0)
        p.wait_for_timeout(1900); b = big(p)
        ok(way + (': 그 결과로 첫 화면' if way == '늦게 옴' else ': 다시 이어서 볼 수 있음'), (b == '말하기' and p.locator('.zr li').count() > 0) if way == '늦게 옴' else (b == '이어서 시험 보기' and p.locator('.zft .btn-fill').is_enabled()), [b, txt(p)[:160]]); clean(c, p)
    c, p = start(br, k=None, pre=[PC80]); pre_ans(p, 0); again(p); opn(p, wait='.zst'); p.click('.zft .btn-fill'); p.wait_for_selector('.zc'); finish(p); again(p); opn(p, wait='.zst')
    for wd in (320, 360, 390):
        p.set_viewport_size({'width': wd, 'height': 700}); p.wait_for_timeout(200)
        a = p.evaluate("() => { const b = [...document.querySelectorAll('.zst button')], v = b[1].querySelector('.v'); b[0].querySelector('.v').textContent = '41 / 42'; b[2].querySelector('.v').textContent = '10 / 12'; return [b.length, v.textContent, !!v.querySelector('svg'), b[1].getAttribute('aria-label'), b.every(x => { const t = x.querySelector('.t'), q = x.getBoundingClientRect(); return t.offsetHeight <= 21 && [...t.children].every(e => { const r = e.getBoundingClientRect(); return r.left >= q.left - .5 && r.right <= q.right + .5; }); })]; }")
        ok('%d 통과 = 100점 + 체크 · 막대 셋이 한 줄' % wd, a[:3] == [3, '100점', True] and '통과' in a[3] and a[4], a); shot(p, '%d_pass' % wd)
    clean(c, p)
    # 외우기 첫 카드 · 짝 없는 { · 가린 줄의 이름 · 못 연 채 돌아옴
    c, p = start(br, k=None, pre=[("(s) => { s.items[0].ex = 'He said {go now.\\n그는 지금 가라고 했다.'; s.items[1].ex = 'We {adapt} to a }new place.'; }",)]); opn(p)
    p.click('[data-act=s1Zc][data-v=e]'); a = p.evaluate("() => [...document.querySelectorAll('.zr .s')].map(e => e.getAttribute('aria-label'))"); ok('영어를 가림 = 소리 단추 이름에 영어 없음', set(a) == {'발음 듣기'}, a[:3])
    p.locator('.zr button.e').first.click(); a = p.locator('.zr .s').first.get_attribute('aria-label'); ok('연 줄 = 영어까지', re.search('[a-z]', a), a)
    p.click('[data-act=s1Zc][data-v=m]'); ok('뜻을 가림 = 이름에 뜻 없음', not p.evaluate("() => [...document.querySelectorAll('.zr li button')].some(b => { const it = LecMock.db().set.filter(s => s.id === '%s')[0].items.filter(x => x.k === b.getAttribute('data-k'))[0]; return (b.getAttribute('aria-label') || '').indexOf(it.m) >= 0; })" % SV))
    p.evaluate("() => { document.querySelector('.zft .btn-fill').click(); document.querySelector('[data-act=s1yes]').click(); }"); ok('큰 단추 두 번 = 첫 어휘가 안 넘어감', '1 / 10' in txt(p), txt(p)[:60])
    p.wait_for_timeout(500); p.click('#vCard'); p.wait_for_timeout(400); ok('짝 없는 { = 굵게 안 함', p.locator('.zex b').count() == 0 and '{' not in p.locator('.zex').inner_text(), p.locator('.zex').inner_text())
    p.click('[data-act=s1yes]'); p.wait_for_timeout(450); ok('그다음 누름은 넘어감', '2 / 10' in txt(p)); p.click('#vCard'); p.wait_for_timeout(400); ok('짝이 맞는 것만 굵게', p.locator('.zex b').all_inner_texts() == ['adapt'] and '}' not in p.locator('.zex').inner_text())
    p.click('[data-act=s1back]'); p.wait_for_selector('.zst'); p.wait_for_timeout(900)
    p.evaluate("() => { Lec.setTest = () => Promise.resolve({ ok: false, err: 'x' }); }"); n0 = calls(p, 'lec_set_home'); p.click('.zst [data-act=s1test]'); p.wait_for_timeout(900)
    ok('못 연 채 돌아옴 = 새로 받음 · 까닭은 남음', calls(p, 'lec_set_home') == n0 + 1 and p.locator('#sErr').inner_text() != '', [n0, calls(p, 'lec_set_home'), p.locator('#sErr').inner_text()]); clean(c, p)
    # 두 손가락 · 길게 지우기 · 판마다 따로
    c, p = start(br, k=None, pre=[PC80]); p.evaluate("() => { const f = { r: {} }; for (let i = 0; i < 6; i++) f.r['old' + i] = { i: 0, at: 1, z: i }; localStorage.setItem('lec-set-tm', JSON.stringify(f)); }"); last1(p); K = '#zPad [data-k=%s]'
    for q, t in ((K % 'a', 'pointerdown'), (K % 'b', 'pointerdown')):
        p.evaluate(PE, [q, t])
    p.evaluate("() => { document.querySelector('#zPad [data-k=a]').click(); document.querySelector('#zPad [data-k=b]').click(); }"); ok('두 손가락 = ab', p.locator('#zX span').text_content() == 'ab', p.locator('#zX span').text_content())
    p.evaluate(PE, [K % 'a', 'pointerup']); ty(p, 'cdefghijklmnopqrst'); n = len(p.locator('#zX span').text_content()); D = '#zPad [data-k="<"]'; p.evaluate(PE, [D, 'pointerdown']); p.wait_for_timeout(200); m = len(p.locator('#zX span').text_content()); p.wait_for_timeout(600); k = len(p.locator('#zX span').text_content())
    p.evaluate(PE, [D, 'pointerup']); p.wait_for_timeout(60); e = len(p.locator('#zX span').text_content()); p.wait_for_timeout(400); ok('지우기를 길게 = 이어서 · 떼면 멈춤', m == n - 1 and k <= n - 4 and len(p.locator('#zX span').text_content()) == e, [n, m, k, e])
    a = p.evaluate("(id) => { const o = JSON.parse(localStorage.getItem('lec-set-tm')); return [Object.keys(o.r).length, id in o.r]; }", stry(p)['id']); ok('답 시간 = 판마다 따로 · 네 판까지', a[0] <= 4 and a[1], a); clean(c, p)


BARS = """() => { const w = document.querySelector('.wrap'), d = document.createElement('div'); d.id = 'zzb'; d.innerHTML = '<div><span class="hwk-b"><i class="d"></i><i class="g"></i><i></i></span></div><div class="hwk"><div class="hwk-s"><span class="hwk-b"><i class="d"></i><i class="g"></i><i></i></span></div></div><span class="bnb"><i class="d"></i><i class="h"></i><i></i></span><span class="bnb z"></span><span class="bnf-b"><i><b style="width:50%"></b></i></span><span class="hvb"><i class="d"></i><i><em></em></i></span>'; w.appendChild(d);
  const c = (q, s) => { const e = getComputedStyle(d.querySelector(q), s || null); return (e.backgroundImage !== 'none' ? e.backgroundImage : e.backgroundColor).replace(/ /g, ''); };
  const o = [c('div:not(.hwk-s)>.hwk-b .d'), c('div:not(.hwk-s)>.hwk-b .g'), c('.hwk-s .d', '::after'), c('.hwk-s .g', '::before'), c('.bnb .d'), c('.bnb .h'), c('.bnb.z'), c('.bnf-b b'), c('.hvb .d'), c('.hvb em')]; d.remove(); return o; }"""


def t_bars(br):
    """진행 막대 = 샴페인 골드 한 가지(밝은 화면) · 어두운 화면은 전 색"""
    G, H = 'rgb(201,163,97)', 'rgba(201,163,97,0.45)'
    c, p = start(br, k=None); a = p.evaluate(BARS)
    ok('과제 띠 · 시험까지 띠 · 마침 · 지문 띠 = 골드', [a[0], a[1], a[2], a[3], a[5], a[8], a[9]] == [G, H, G, H, H, G, G] and all('210,176,116' in a[i] for i in (4, 6, 7)), a)
    p.evaluate("() => document.documentElement.classList.add('dk')"); p.wait_for_timeout(300); a = p.evaluate(BARS); ok('어두운 화면 = 전 색', a[0] == a[2] == a[4] == a[6] == a[7] == a[8] == 'rgb(231,211,160)', a); clean(c, p)


# ------------------------------------------------------------------ 구문 · 문법
def t_gu(br):
    c, p = start(br, k='구문'); s = txt(p)
    ok('막대 둘 · 시험 없음', p.locator('.zst button').count() == 2 and '점부터' not in s and '따라 말하기' in s, s[:160]); ok('목록 = 영어 · 우리말', p.locator('.zr.gu li').count() == 8 and '우리말 가림' in s)
    p.locator('.zr .s').first.click(); p.wait_for_timeout(250); ok('문장 소리', p.evaluate("() => (__say.heard.slice(-1)[0] || {}).t || ''").startswith('Reading'))
    p.click('.zst button:first-child'); p.wait_for_function("() => /구문 연습/.test(document.querySelector('.sw').innerText)"); p.click('[data-act=s1back]'); p.wait_for_selector('.zst'); ok('따라 말하기 → 그만 = 첫 화면', True)
    p.click('.zft .btn-fill'); p.wait_for_selector('#rx.in'); p.wait_for_timeout(300); p.locator('#rx button', has_text='뒤로').first.click(); p.wait_for_selector('.zst'); ok('말하기 → 뒤로 = 첫 화면', True)
    clean(c, p)


def t_gram(br):
    c, p = start(br, k='문법', wait='.zc'); ok('문법 = 바로 문제', title(p) == '문법 연습' and p.locator('.sqg').count() == 1 and p.locator('#zTm').count() == 0)
    p.wait_for_timeout(300); p.locator('.sopt').first.click(); p.wait_for_selector('.sopts.fbin'); right(p, '괄호 고르기'); shot(p, 'gram_pick'); clean(c, p)
    c, p = start(br, k='문법', wait='[data-act=s1test]', pre=[('(s) => { s.ans_t = 1; s.pass_pc = 70; }', SM)]); s = txt(p)
    ok('시간 있는 문법 = 시작 장', '12문제 · 70점부터 통과' in s and '고르기 15초 · 쓰기 40초' in s and big(p) == '시작', s); p.click('[data-act=s1test]'); p.wait_for_selector('#zTm'); shot(p, 'gram'); p.wait_for_timeout(300)
    ok('문법도 시간 줄', p.evaluate(SCALE) > 0.8); clean(c, p)
    # 이미 통과한 문법 = 답 시간이 있어도 없어도 같은 통과 화면
    o = []
    for t in (0, 1):
        c, p = start(br, k=None, pre=[('(s, D, a) => { s.ans_t = a || null; }', SM, t)]); pre_ans(p, 0, SM)
        p.evaluate("async (id) => { const K = JSON.parse(localStorage.getItem('lec-key')), r = await Lec.setTest(K, id), q = LecMock.db().stry.filter(t => t.id === r['try'])[0]; for (let i = 0; i < r.n; i++) if (!q.ans[i]) await Lec.setAns(K, r['try'], i, q.qs[i].a); }", SM)
        again(p); opn(p, '문법', None); p.wait_for_timeout(700); o.append(txt(p)); clean(c, p)
    ok('이미 통과한 문법 = 시작 장이 아니라 전과 같은 화면', o[0] == o[1] and '시작' not in o[1], o)
    # 고쳐 쓰기 · 해설 · 결과
    c, p = start(br, k=None); pre_ans(p, 3, SM); again(p); opn(p, '문법', '.zc'); ok('고쳐 쓰기 = 화면 속 자판 · 붙임표', p.locator('#zPad [data-k="-"]').count() == 1 and p.locator('.sund').count() == 1)
    ty(p, 'zz'); p.locator('#zPad .btn-fill').tap(); p.wait_for_selector('.sfix'); r = p.locator('#zPad .btn-fill').bounding_box(); ok('틀림 = 바른 말 · 해설 · 다음이 화면 안', p.locator('.sx').count() == 1 and r['y'] + r['height'] <= 844 and big(p) == '다음'); right(p, '고쳐 쓰기'); shot(p, 'gram_no')
    p.wait_for_timeout(400); p.locator('#zPad .btn-fill').tap(); p.wait_for_function("() => !!document.querySelector('.zrs') || !document.querySelector('.sfix')"); p.wait_for_timeout(500)
    if not p.locator('.zrs').count():
        p.click('[data-act=s1back]'); p.wait_for_selector('.zrs')
    s = txt(p); ok('문법 결과', '66점 · 통과까지 24점' in s and '목록으로' in big(p) and '내 답 zz' in s, s[:300]); right(p, '문법 결과'); shot(p, 'gram_res')
    clean(c, p)


# ------------------------------------------------------------------ 판면
GEO = r"""() => { const W = innerWidth, H = innerHeight, o = { sw: document.documentElement.scrollWidth, W: W, f12: [], tap: [], cut: [], hit: [], low: [], con: [] };
  const vis = e => { const r = e.getBoundingClientRect(), s = getComputedStyle(e); return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && !e.closest('.sr') && !e.closest('[hidden]'); };
  const back = document.querySelector('#vCard'), on = back && back.classList.contains('on');
  const T = [...document.querySelectorAll('.sw *')].filter(e => vis(e) && !(back && e.closest(on ? '.vf' : '.vb')) && [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim()));
  const R = e => { const g = document.createRange(); g.selectNodeContents(e); return g.getBoundingClientRect(); };
  T.forEach(e => { const r = R(e), n = e.textContent.trim().slice(0, 24); if (parseFloat(getComputedStyle(e).fontSize) < 12) o.f12.push(n); if (r.left < -1 || r.right > W + 1) o.cut.push(n);
    let q = e.parentElement; while (q && !q.classList.contains('sw')) { const c = getComputedStyle(q); if (/hidden|clip/.test(c.overflowX + c.overflowY) && !/auto|scroll/.test(c.overflowY)) { const b = q.getBoundingClientRect(); if (r.right > b.right + 1 || r.left < b.left - 1 || r.bottom > b.bottom + 2 || r.top < b.top - 2) o.cut.push(n); } q = q.parentElement; } });
  const ft = document.querySelector('.zft.st');
  for (let i = 0; i < T.length; i++) for (let j = i + 1; j < T.length; j++) { if (T[i].contains(T[j]) || T[j].contains(T[i]) || (T[i].closest('.sdf') && T[i].closest('.sdf') === T[j].closest('.sdf')) || (ft && ft.contains(T[i]) !== ft.contains(T[j]))) continue; const a = R(T[i]), b = R(T[j]); if (Math.min(a.right, b.right) - Math.max(a.left, b.left) > 1.5 && Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 3) o.hit.push(T[i].textContent.slice(0, 14) + ' × ' + T[j].textContent.slice(0, 14)); }
  document.querySelectorAll('.sw button, .sw [role=button]').forEach(e => { if (!vis(e)) return; const r = e.getBoundingClientRect(), k = !!e.closest('#zPad'), y = e.id === 'vAuto' || e.id === 'vSay'; if (r.height < (y ? 28 : 43.5) || (!k && r.width < 43.5 && !y)) o.tap.push(e.textContent.trim().slice(0, 12) + ' ' + Math.round(r.width) + '×' + Math.round(r.height)); });
  document.querySelectorAll('.zft .btn-fill, #zPad button, .vbtns button, .sopt').forEach(e => { if (vis(e) && e.getBoundingClientRect().bottom > H + 1) o.low.push(e.textContent.trim().slice(0, 12)); });
  const P = c => (c.match(/[\d.]+/g) || []).map(Number), lum = c => { const f = c.slice(0, 3).map(v => { v /= 255; return v <= .03928 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); }); return .2126 * f[0] + .7152 * f[1] + .0722 * f[2]; }, dk = document.documentElement.classList.contains('dk');
  document.querySelectorAll('.zst .t span, .zr .e, .zr .m, .zr small, .zhh h2, .zhh button, .zsg button, .ztx, .zq1, .zs, .zm, .sqw, .zx span, .zex, .zex small, .ve, .vm, .zrs h1, .zrs p, .zpad button:not(.btn-fill)').forEach(e => { if (!vis(e) || !e.textContent.trim()) return; const a = lum(P(getComputedStyle(e).color)), b = lum(dk ? [42, 47, 44] : [239, 232, 213]), k = (Math.max(a, b) + .05) / (Math.min(a, b) + .05); if (k < 4.5) o.con.push(e.className + ' ' + e.textContent.slice(0, 10) + ' ' + k.toFixed(1)); });
  return o; }"""
BIG = r"(k) => { const a = [...document.querySelectorAll('.sw, .sw *')], v = a.map(e => { const s = getComputedStyle(e); return [parseFloat(s.fontSize) * k, parseFloat(s.lineHeight) * k]; }); a.forEach((e, i) => { e.style.fontSize = v[i][0] + 'px'; if (v[i][1]) e.style.lineHeight = v[i][1] + 'px'; }); }"
LONGW = [("(s) => { const a = s.items; a[0].w = 'counterproductiveness'; a[0].m = '도리어 나쁜 결과를 부르는 성질, 역효과를 냄'; a[1].w = 'take something into consideration'; a[1].m = '어떤 일을 정할 때 다른 것까지 함께 헤아려 생각에 넣다'; a[1].ex = 'You should {take} your friends\\' feelings {into consideration} before you answer the question in class.\\n수업 시간에 질문에 답하기 전에 친구들의 마음을 헤아려야 한다.'; a[2].w = 'internationalization'; a[2].m = '국제화'; }",)]


# 낱말 가운데서 끊긴 줄(영어) · 낱말마다 한 줄이어야 함
SPLIT = r"""() => { const o = []; document.querySelectorAll('.zr:not(.gu) .e').forEach(e => { const n = [...e.childNodes].filter(x => x.nodeType === 3)[0]; if (!n) return; const re = /[^\s-]+/g; let m; while ((m = re.exec(n.data))) { const g = document.createRange(); g.setStart(n, m.index); g.setEnd(n, m.index + m[0].length); if (new Set([...g.getClientRects()].map(r => Math.round(r.top))).size > 1) o.push(m[0]); } }); return o; }"""
STACK = "() => [...document.querySelectorAll('.zr li')].slice(0, 4).map(l => { const e = l.querySelector('.e').getBoundingClientRect(), m = l.querySelector('.m').getBoundingClientRect(), s = l.querySelector('.s').getBoundingClientRect(), r = l.getBoundingClientRect(); return [l.classList.contains('lg'), m.top >= e.bottom - 1, Math.abs((s.top + s.bottom) / 2 - (r.top + r.bottom) / 2) < 3, Math.round(s.right)]; })"


RIGHT = "() => { const dk = document.documentElement.classList.contains('dk'); return [...document.querySelectorAll('.lx .sdr, .lx .sfix, .lx .sslot.ok')].map(e => { const s = getComputedStyle(e); return [e.textContent, s.color === (dk ? 'rgb(242, 239, 230)' : 'rgb(26, 26, 24)') && s.textDecorationLine === 'underline' && s.textDecorationColor === 'rgb(176, 138, 72)' && s.backgroundImage === 'none' && s.backgroundColor === 'rgba(0, 0, 0, 0)' && +s.fontWeight === 600]; }); }"


def right(p, n):
    a = p.evaluate(RIGHT); ok(n + ' 바른 답 = 검정 굵게 + 골드 밑줄 · 바탕 없음', a and all(x[1] for x in a), a)


def geo(p, n, low=True):
    g = p.evaluate(GEO); bad = {k: g[k][:6] for k in ('f12', 'tap', 'cut', 'hit', 'con') + (('low',) if low else ()) if g[k]}
    ok('%s = 가로 넘침 · 잘림 · 겹침 · 12px · 44px · 단추 화면 안 · 대비' % n, g['sw'] <= g['W'] and not bad, [g['sw'], bad])


def t_geo(br):
    for w, h, dark in ((390, 844, False), (360, 640, False), (360, 640, True), (390, 844, True), (820, 1180, False), (1280, 800, False), (1280, 800, True)):
        n = '%d×%d%s' % (w, h, ' 먹빛' if dark else ''); f = '%d%s' % (w, 'd' if dark else '')
        c, p = start(br, w=w, h=h, dark=dark, pre=LONGW + [PC80]); geo(p, n + ' 첫 화면'); shot(p, f + '_home')
        ok(n + ' 목록 = 낱말 가운데서 안 끊김', not p.evaluate(SPLIT), p.evaluate(SPLIT))
        ok(n + ' 목록의 뜻과 영어 = 줄을 고르게', p.evaluate("() => [...document.querySelectorAll('.zr .e, .zr .m')].every(e => /balance/.test(getComputedStyle(e).textWrap || getComputedStyle(e).textWrapStyle))"))
        for v in ('a', 'm', 'e'):
            p.click('[data-act=s1Zc][data-v=%s]' % v); a = p.evaluate(STACK)
            ok(n + ' 긴 낱말 줄만 쌓음 · 소리 단추 자리(%s)' % v, all(r[0] == r[1] and r[2] and r[3] == a[3][3] for r in a) and not a[1][0] and not a[3][0] and (w > 390 or a[0][0]), a); geo(p, n + ' 가림 ' + v); shot(p, f + '_list_' + v)
        p.locator('.zr button.e').first.click(); ok(n + ' 가린 긴 낱말을 열어도 안 끊김', not p.evaluate(SPLIT)); geo(p, n + ' 연 줄')
        p.click('.zft .btn-fill'); p.wait_for_selector('#vCard'); p.wait_for_timeout(200)
        for i in range(3):
            geo(p, n + ' 카드 앞 %d' % (i + 1)); p.click('#vCard'); p.wait_for_timeout(450); geo(p, n + ' 카드 뒤 %d' % (i + 1)); shot(p, f + '_card%d' % (i + 1)); p.click('[data-act=s1yes]'); p.wait_for_timeout(380)
        for _ in range(9):
            if title(p) != '외우기':
                break
            p.click('[data-act=s1yes]'); p.wait_for_timeout(380)
        for i in range(12):
            if title(p) != '고르기':
                break
            geo(p, n + ' 고르기'); shot(p, f + '_pick') if i == 0 else None
            p.wait_for_timeout(280); a = p.evaluate(ANS, SV); p.locator('.sopt').nth(a[1].index(True)).click(); p.wait_for_timeout(850)
        geo(p, n + ' 쓰기'); shot(p, f + '_write')
        if p.locator('#zPad').count():
            ty(p, 'inte'); p.wait_for_timeout(200); p.locator('#zPad .btn-fill').tap()
        else:
            p.wait_for_timeout(300); p.keyboard.type('inte'); p.keyboard.press('Enter')
        p.wait_for_timeout(200); ok(n + ' 틀림 = 답 줄이 빨강', p.evaluate("() => { const c = getComputedStyle(document.querySelector('.zx')).borderBottomColor.match(/\\d+/g); return +c[0] > 150 && +c[1] < 170; }"), p.evaluate("() => getComputedStyle(document.querySelector('.zx')).borderBottomColor")); right(p, n + ' 쓰기'); geo(p, n + ' 쓰기 틀림'); shot(p, f + '_write_no')
        p.click('[data-act=s1back]'); p.wait_for_selector('.zst'); clean(c, p)
    for k in (1.3,):
        c, p = start(br, w=360, h=740); p.evaluate(BIG, k); geo(p, '큰 글씨 %s 첫 화면' % k); shot(p, 'big_home'); clean(c, p)
        c, p = start(br, w=360, h=740, k='구문'); p.evaluate(BIG, k); geo(p, '큰 글씨 %s 구문' % k); shot(p, 'big_gu'); clean(c, p)


def t_pc(br):
    c, p = start(br, w=1280, h=800, k=None, pre=[PC80]); pre_ans(p, 0); again(p); opn(p, wait='.zst'); p.click('.zft .btn-fill'); p.wait_for_selector('input#sIn')
    ok('PC = 실제 입력 칸 · 바로 칠 수 있음', p.evaluate("() => document.activeElement.id") == 'sIn' and p.locator('#zPad').count() == 0)
    a = p.evaluate(ANS, SV); p.keyboard.type(a[1]); p.wait_for_timeout(300); p.keyboard.press('Enter'); p.wait_for_selector('.zrs'); ok('Enter = 확인 → 통과', '통과' in txt(p)); shot(p, '1280_pass'); clean(c, p)


def t_old(br):
    c, p = E.ctx(br); p.route('**/class-set.js*', lambda r: r.abort()); login(p); opn(p, wait='.sst'); ok('부품을 못 읽으면 지금 화면', p.locator('.zst').count() == 0 and p.locator('[data-act=s1mem]').count() >= 1, txt(p))
    p.click('.sw > .btn-fill') if p.locator('.sw > .btn-fill').count() else p.click('[data-act=s1mem]'); p.wait_for_selector('#vCard'); clean(c, p)


ALL = [('첫화면', t_home), ('흐름', t_flow), ('자판', t_keys), ('시험', t_test), ('시간', t_time), ('보냄', t_send), ('결과', t_res), ('검수', t_rev), ('막대', t_bars), ('구문', t_gu), ('문법', t_gram), ('판면', t_geo), ('PC', t_pc), ('옛길', t_old)]


def main():
    global URL
    want = sys.argv[1:]; srv, URL = E.serve(REPO)
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        for n, f in ALL:
            if want and n not in want:
                continue
            CUR[0] = n; t = time.time()
            try:
                f(br)
            except Exception:
                ok('끝까지 감', False, ' / '.join(x.strip() for x in traceback.format_exc().splitlines() if 'class_sp_set' in x or 'Error' in x or 'waiting for' in x))
            print('%s · %d초' % (n, time.time() - t), flush=True)
        br.close()
    srv.shutdown()
    g = sum(1 for x in RES if x[2]); print('%d / %d' % (g, len(RES)))
    sys.exit(0 if g == len(RES) else 1)


if __name__ == '__main__':
    main()
