# -*- coding: utf-8 -*-
"""끝낸 순간의 한 장면(CEL · 원장님 2026-12-30): 영상 · 세트 · 듣기 · 과제 · 구문(= 학생이 모두 내면 완료)
python -X utf8 _check/class_cel_e2e.py [vid vid2 lis hwk hw1 pic set gram gu rx drill saf]      갈래마다 1분 안쪽 · 둘씩 나란히 돌려도 됨(구문은 문 번호를 달리: HIS_CLASS_PORT)
연습 화면(demo)만 엶 · 실제 서버로는 아무것도 안 보냄"""
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(os.path.dirname(HERE))
sys.path.insert(0, HERE)
ONLY = [a for a in sys.argv[1:] if not a.startswith('-')]
sys.argv = sys.argv[:1]
import class_li_e2e as li
from playwright.sync_api import sync_playwright

BAD, N = [], [0]
L2, L5 = '5eed0000-0000-4000-8000-000000000002', '5eed0000-0000-4000-8000-000000000005'
# 거의 다 본 셈으로: 마지막 칸을 보면 처음으로 90%가 되게 앞 칸을 비움(miss 를 주면 그 수만큼 = 건너뛴 영상)
PROG = """([ids, miss]) => { const d = LecMock.db(), b = d.progress.filter(p => p.sname === '김하늘')[0];
  for (const id of ids) { const l = d.lecture.filter(x => x.id === id)[0]; l.dur += 4 - l.dur % 10; const n = Math.ceil(l.dur / 10), mk = (m, z) => { let s = ''; for (let i = 0; i < n; i++) s += i < m || i >= n - z ? '0' : '1'; return s; };
    let m = miss; if (!m) { m = 1; while (Lec.bmPct(mk(m, 1), l.dur) >= Lec.DONE) m++; } const s = mk(m, 1);
    let p = d.progress.filter(x => x.sname === '김하늘' && x.lecture_id === id)[0]; if (!p) { p = Object.assign({}, b, {lecture_id: id}); d.progress.push(p); }
    p.seen = s; p.pct = Lec.bmPct(s, l.dur); p.done_at = null; }
  LecMock.save(d); }"""
CE = "() => { const c = document.querySelector('.cel:not([hidden])'); return c ? c.className : ''; }"
# 장면이 한창인가 · 덧붙인 조각 수 · 물고기가 보이나
LV = """() => { const c = document.querySelector('.cel:not([hidden])'), q = '.celp,.celo,.celb,.celf.y'; const im = c && c.querySelector('.celf:not(.y) img'); const r = im && im.getBoundingClientRect();
  return { on: document.getAnimations().filter(a => a.effect && a.effect.target && a.effect.target.closest && (a.effect.target.closest('.cel') || a.effect.target.matches('.celo,.zbar u'))).length, x: document.querySelectorAll(q).length,
    fish: !!im && im.complete && im.naturalWidth > 0 && r.width > 40 && getComputedStyle(im).opacity === '1' && getComputedStyle(im).transform === 'none', ce: document.querySelectorAll('.ce').length }; }"""
MK = "() => localStorage.getItem('lec-cel') || ''"
OVER = "() => document.documentElement.scrollWidth - document.documentElement.clientWidth"


def ck(n, c, x=''):
    N[0] += 1
    print(('  ok  ' if c else '  BAD ') + n + ('' if c else '  → ' + str(x)[:420]), flush=True)
    if not c:
        BAD.append(n)


def quiet(p, nm):
    ck(nm + ' 화면 오류 없음', not p._er and not p._con, (p._er, p._con))


def shot(p, n):
    d = os.environ.get('HIS_CEL_SHOTS')
    if d:
        p.screenshot(path=os.path.join(d, n + '.png'))


# ---------------------------------------------------------------- 영상
def vopen(R, ids=(L2,), miss=0, q='&fake=1&jn=1', sect='', **kw):
    c, p = R.page(q=q, **kw)
    nopic(c, sect)
    p.goto(R.url + p._q); p.wait_for_function('() => window.LecMock && window.Lec'); p.evaluate(PROG, [list(ids), miss])
    R.login(p)
    return c, p


def go(p, i):
    p.evaluate("(id) => document.querySelector('[data-act=go][data-id=\"' + id + '\"]').click()", i)
    p.wait_for_selector('#g3End', state='attached'); p.wait_for_function("() => !!window.__fake"); p.wait_for_timeout(900)


def end(p, tail=4.6):
    p.evaluate("() => { __fake.play(); }"); p.wait_for_timeout(250); p.evaluate("(s) => { __fake.jump(__fake.dur() - s); }", tail)
    p.wait_for_function("() => { const e = document.querySelector('#g3End'); return e && !e.hidden; }", timeout=14000)


def t_vid():
    with li.Run() as R:
        c, p = vopen(R, (L2, L5)); go(p, L2)
        # 나온 지 60ms 에 단추를 누른 것(두 번 톡톡의 둘째)을 흉내
        p.evaluate("""() => { const e = document.querySelector('#g3End'); window.__h0 = location.hash; new MutationObserver((m, o) => { if (!e.hidden) { o.disconnect(); setTimeout(() => { const b = e.querySelector('button'); b.click(); window.__h1 = location.hash; }, 60); } }).observe(e, {attributes: true, attributeFilter: ['hidden']}); }""")
        end(p); a = p.evaluate(LV)
        ck('영상을 다 봄 = 헤드폰 물고기 · 금빛 줄', p.evaluate(CE) == 'cel cel-vid' and a['on'] > 2 and a['x'] > 2, [p.evaluate(CE), a])
        ck('글과 단추는 그대로', '끝까지 봤어요' in li.txt(p, '#g3End') and '다음 강의' in li.txt(p, '#g3End'), li.txt(p, '#g3End'))
        p.wait_for_timeout(300)
        ck('나온 순간의 단추 누름은 안 받음', p.evaluate("() => window.__h1 === window.__h0 && location.hash === window.__h0"), p.evaluate("() => [__h0, window.__h1, location.hash]"))
        p.wait_for_timeout(1900); a = p.evaluate(LV); shot(p, 'vid')
        ck('저절로 멈춤 · 덧붙인 조각 0 · 물고기는 남음', a['on'] == 0 and a['x'] == 0 and a['fish'], a)
        ck('그날 표시', '"v":1' in p.evaluate(MK), p.evaluate(MK))
        p.click('#g3End button'); p.wait_for_function("() => location.hash !== window.__h0", timeout=5000)
        ck('그 뒤 단추는 바로 됨', True)
        p.wait_for_function("() => { const e = document.querySelector('#g3End'); return window.__fake && e && e.hidden; }"); p.wait_for_timeout(1000); end(p); p.wait_for_timeout(200)
        ck('같은 날 두 번째 영상 = 체크와 글만', p.evaluate(CE) == '' and '끝까지 봤어요' in li.txt(p, '#g3End') and p.evaluate(LV)['ce'] == 0, [p.evaluate(CE), li.txt(p, '#g3End')])
        quiet(p, '영상'); c.close()

        c, p = vopen(R, (L2,), 400); go(p, L2); end(p); p.wait_for_timeout(200)
        ck('건너뛴 영상 = 장면 없음 · 표시도 안 씀', p.evaluate(CE) == '' and '"v"' not in p.evaluate(MK), [p.evaluate(CE), p.evaluate(MK)]); c.close()

        c, p = vopen(R, (L2,)); go(p, L2); end(p); p.wait_for_timeout(330); n0 = p.evaluate(LV); p.mouse.move(12, 700); p.mouse.down(); a = p.evaluate(LV); p.mouse.up()
        ck('아무 데나 누르면 곧바로 끝 그림', n0['on'] > 0 and a['on'] == 0 and a['x'] == 0 and a['fish'], [n0, a]); quiet(p, '누름'); c.close()


def t_vid2():
    with li.Run() as R:
        c, p = vopen(R, (L2,), reduced_motion='reduce'); go(p, L2); end(p); p.wait_for_timeout(120); a = p.evaluate(LV)
        ck('움직임 줄이기 = 멈춘 물고기', p.evaluate(CE) == 'cel cel-vid' and a['on'] == 0 and a['x'] == 0 and a['fish'], [p.evaluate(CE), a]); c.close()

        c, p = vopen(R, (L2,), sect='c-vid'); go(p, L2); end(p); p.wait_for_timeout(200)
        ck('그림을 못 받음 = 전 모양 · 표시도 안 씀', p.evaluate(CE) == '' and p.evaluate(LV)['ce'] == 0 and '끝까지 봤어요' in li.txt(p, '#g3End') and '"v"' not in p.evaluate(MK), [p.evaluate(CE), p.evaluate(LV), p.evaluate(MK)])
        quiet(p, '그림 없음'); c.close()

        c, p = vopen(R, (L2,)); go(p, L2); p.evaluate("() => Object.defineProperty(document, 'hidden', {configurable: true, get: () => true})"); end(p); p.wait_for_timeout(200)
        ck('화면이 꺼진 채 끝남 = 다음 영상에서', p.evaluate(CE) == '' and '"v"' not in p.evaluate(MK), [p.evaluate(CE), p.evaluate(MK)]); c.close()

        for w, h, dk in ((320, 568, False), (844, 390, True), (1366, 768, False)):
            c, p = vopen(R, (L2,), w=w, h=h, dark=dk); go(p, L2); end(p); p.wait_for_timeout(120)
            ck('%d×%d 넘침 0 · 물고기' % (w, h), p.evaluate(OVER) <= 0 and p.evaluate(CE) == 'cel cel-vid', [p.evaluate(OVER), p.evaluate(CE)]); quiet(p, '%d' % w); c.close()


# ---------------------------------------------------------------- 듣기
def lopen(R, two=False, block='', **kw):
    import class_nq_e2e as nq
    c, p = R.page(q='&lis=1', pre=nq.PRE, **kw); nopic(c, block)
    if two:   # 두 회차 모두 오늘 올라온 것 · 아직 안 푼 것으로
        p.goto(R.url + p._q); p.wait_for_function('() => window.LecMock && window.Lec')
        p.evaluate("() => { const d = LecMock.db(), a = d.li.lis.filter(x => x.demo); a[1].posted_on = a[0].posted_on; for (const k in d.li.tr) if (/김하늘/.test(k)) delete d.li.tr[k]; LecMock.save(d); }")
    R.login(p); p.click(nq.OPEN); p.wait_for_selector('.lisw #lsA'); p.wait_for_timeout(300)
    p._a = p.evaluate("() => { const d = LecMock.db(); let r = null; JSON.stringify(d, (k, v) => { if (k === 'ans' && Array.isArray(v) && v.length === 17) r = r || v; return v; }); return r; }")
    return c, p


def grade(p, wrong=()):
    import class_nq_e2e as nq
    for i in range(17):
        p.click('#lsN [data-l=n%d]' % i); nq.pick(p, p._a[i] % 5 + 1 if i in wrong else p._a[i])
    p.wait_for_timeout(250); p.evaluate("() => { document.querySelector('[data-l=end]').click(); }"); p.wait_for_selector('.lisw .big')


def t_lis():
    with li.Run() as R:
        c, p = lopen(R, True); grade(p, (5, 13)); p.wait_for_timeout(60); a = p.evaluate(LV)
        ck('처음 채점(15 / 17) = 헤드폰 물고기 작게', p.evaluate(CE) == 'cel cel-mini' and a['on'] > 0, [p.evaluate(CE), a])
        p.wait_for_timeout(2300); a = p.evaluate(LV); ck('저절로 멈춤', a['on'] == 0 and a['x'] == 0 and a['fish'], a)
        p.click('[data-l=rt]'); p.wait_for_timeout(350)
        for i in (5, 13):
            p.click('#lsA [data-l=p%d]' % p._a[i]); p.wait_for_timeout(450)
            if p.locator('[data-l=next]').count():
                p.click('[data-l=next]'); p.wait_for_timeout(400)
        if not p.locator('.lisw .big').count():
            p.go_back(); p.wait_for_selector('.lisw .big')
        ck('다시 풀어 모두 맞힘 = 전구', p.evaluate(CE) == 'cel cel-lis' and '다시 모두 맞혔어요' in li.txt(p, '.lisw'), [p.evaluate(CE), li.txt(p, '.lisw')[:200]])
        p.wait_for_timeout(1700); a = p.evaluate(LV); shot(p, 'lis'); ck('전구도 저절로 멈춤', a['on'] == 0 and a['x'] == 0 and a['fish'], a)
        quiet(p, '듣기')
        # 결과를 나갔다 다시 엶 = 장면 없음
        p.reload(wait_until='load'); p.wait_for_selector('#setGrp .srow[data-act=s1lis], .lisw'); p.wait_for_timeout(900)
        if not p.locator('.lisw').count():
            p.locator('#setGrp .srow[data-act=s1lis]').first.click()
        p.wait_for_selector('.lisw'); p.wait_for_timeout(500)
        ck('다시 열면 움직이지 않음', p.evaluate(LV)['on'] == 0 and p.evaluate(LV)['x'] == 0, p.evaluate(LV))
        p.click('.lisw [data-l=c5]'); p.wait_for_timeout(350); p.click('#lsA [data-l=p%d]' % p._a[5]); p.wait_for_timeout(700); p.go_back(); p.wait_for_selector('.lisw .big'); p.wait_for_timeout(80); a = p.evaluate(LV)
        ck('이미 고친 문항을 또 풀어도 장면 없음', p.evaluate(CE) == '' and a['ce'] == 0 and a['on'] == 0, [p.evaluate(CE), a])
        quiet(p, '듣기 다시'); c.close()

        c, p = lopen(R, True); p.evaluate("() => { const f = 1; }"); grade(p); p.wait_for_timeout(60)
        ck('한 번에 모두 맞힘 = 전구', p.evaluate(CE) == 'cel cel-lis' and '모두 맞았어요' in li.txt(p, '.lisw'), [p.evaluate(CE), li.txt(p, '.lisw')[:200]])
        p.wait_for_timeout(300); p.go_back(); p.wait_for_selector('#setGrp .srow[data-act=s1lis]'); p.wait_for_timeout(700)
        k = p.evaluate("() => { const a = [...document.querySelectorAll('#setGrp .srow[data-act=s1lis]')].filter(e => /시작 전/.test(e.innerText)); if (a[0]) a[0].click(); return a.length; }")
        if k:
            p.wait_for_selector('.lisw #lsA'); p.wait_for_timeout(300); grade(p); p.wait_for_timeout(100)
            ck('같은 날 두 번째 회차 = 체크와 글만', p.evaluate(CE) == '' and p.evaluate(LV)['ce'] == 0 and '모두 맞았어요' in li.txt(p, '.lisw'), [p.evaluate(CE), li.txt(p, '.lisw')[:120]])
        else:
            ck('두 번째 회차가 목록에 있음', False, li.txt(p, '#setGrp')[:300])
        quiet(p, '듣기 둘'); c.close()


# ---------------------------------------------------------------- 과제
HW = '.cel-hwk:not([hidden])'


OLDF = "() => { const i = document.querySelector('.k3f'); return i ? i.src.split('/').pop() : ''; }"


def nopic(c, n):
    if n:
        c.route('**/class-k3/' + n + '.webp', lambda r: r.abort())


def hopen(R, q='&fake=1&jn=1&hk=1', block='', **kw):
    c, p = R.page(q=q, **kw); nopic(c, block); R.login(p); jr(p); return c, p


def jr(p, ms=900):
    p.click('[data-act="jr"]'); p.wait_for_selector('.jr-rep .jr-card'); p.wait_for_timeout(ms)


def tapall(p, keep=0):
    n = p.locator('.hwk-r').count()
    for i in range(n - keep):
        p.evaluate("(i) => { const e = document.querySelector('.hwk-o[data-hk=\"' + i + '\"]'); e.scrollIntoView({block: 'center'}); e.click(); }", i); p.wait_for_timeout(850 if i < n - 1 else 60)
    return n


def t_hwk():
    with li.Run() as R:
        c, p = hopen(R); n = tapall(p); p.wait_for_selector(HW, state='attached'); p.wait_for_timeout(450); a = p.evaluate(LV)
        ck('마지막 과제를 누름 = 만세(금박)', n == 3 and p.evaluate(CE) == 'cel cel-hwk' and a['on'] > 20 and p.locator('.celf.y').count() == 1, [n, p.evaluate(CE), a])
        ck('글', '과제를 모두 했어요' in li.txt(p, '.hwk-e') and '선생님께도 보여요' in li.txt(p, '.hwk-e'), li.txt(p, '.hwk-e'))
        p.wait_for_timeout(4300); a = p.evaluate(LV); shot(p, 'hwk')
        ck('이불을 덮고 잠 · 조각 0', a['on'] == 0 and a['x'] == 0 and a['fish'], a)
        p.evaluate("() => { const e = document.querySelector('.hwk-o[data-hk=\"0\"]'); e.scrollIntoView({block: 'center'}); e.click(); }"); p.wait_for_timeout(900)
        ck('하나를 되돌리면 물고기도 사라짐', p.evaluate(CE) == '' and not p.locator('.hwk-e').is_visible(), p.evaluate(CE))
        p.evaluate("() => { const e = document.querySelector('.hwk-o[data-hk=\"0\"]'); e.scrollIntoView({block: 'center'}); e.click(); }"); p.wait_for_timeout(700); a = p.evaluate(LV)
        ck('다시 끝내면 자는 모습만(그날 한 번)', p.evaluate(CE) == 'cel cel-hwk' and a['x'] == 0 and a['on'] < 2 and a['fish'], [p.evaluate(CE), a])   # 1 = 조용히 나타남
        p.reload(wait_until='load'); p.wait_for_selector('[data-act="jr"], .jr-rep .jr-card'); p.wait_for_timeout(700)
        if not p.locator('.jr-rep .jr-card').count():
            jr(p)
        p.wait_for_timeout(700); a = p.evaluate(LV)
        ck('새로 켜도 자는 모습만', p.evaluate(CE) == 'cel cel-hwk' and a['x'] == 0 and a['on'] == 0 and a['fish'], [p.evaluate(CE), a])
        quiet(p, '과제'); c.close()

        c, p = hopen(R, reduced_motion='reduce'); tapall(p); p.wait_for_selector(HW, state='attached'); p.wait_for_timeout(300); a = p.evaluate(LV)
        ck('움직임 줄이기 = 자는 모습', p.evaluate(CE) == 'cel cel-hwk' and a['x'] == 0 and a['on'] == 0 and a['fish'], [p.evaluate(CE), a]); c.close()

        c, p = hopen(R, w=320, h=568); tapall(p); p.wait_for_selector(HW, state='attached'); p.wait_for_timeout(900)
        ck('320 넘침 0 · 끝 글이 화면 안', p.evaluate(OVER) <= 0 and p.evaluate("() => { const r = document.querySelector('.cel-hwk').getBoundingClientRect(); return r.bottom <= innerHeight + 1 && r.top >= 0; }"), [p.evaluate(OVER), p.evaluate("() => { const r = document.querySelector('.cel-hwk').getBoundingClientRect(); return [r.top, r.bottom, innerHeight]; }")]); quiet(p, '320'); c.close()


def last1(p):
    """하나만 남기고 끝냄 → 남은 하나를 «시작» → 첫 화면의 줄에서 «완료»"""
    if True:
        tapall(p, 1)
        k = p.evaluate("() => +[...document.querySelectorAll('.hwk-r')].filter(r => r.querySelector('.hwk-o').getAttribute('aria-checked') !== 'true')[0].querySelector('.hwk-t').getAttribute('data-hk')")
        if p.evaluate("(k) => !document.querySelector('.hwk-t[data-hk=\"' + k + '\"]').closest('.hwk-r').classList.contains('c')", k):
            p.click('.hwk-t[data-hk="%d"]' % k); p.wait_for_timeout(700)
        p.click('.hwk-p[data-hk="%d"]' % k); p.wait_for_timeout(900); p.go_back(); p.wait_for_selector('.hws'); p.wait_for_timeout(700)
        p.click('.hws [data-act="hky"]'); p.wait_for_timeout(1100)


def t_hw1():
    """첫 화면의 «완료»로 마지막 과제를 끝낸 날(두 반에 다녀 딴 반 과제가 남아 있어도 그 일지만 봄)"""
    with li.Run() as R:
        c, p = hopen(R); last1(p)
        ck('첫 화면 = 줄만 바뀜(물고기는 일지에서)', p.evaluate(CE) == '' and '"s":1' in p.evaluate(MK), [p.evaluate(CE), p.evaluate(MK)])
        jr(p, 850); a = p.evaluate(LV)
        ck('그 일지를 처음 열 때 한 번', p.evaluate(CE) == 'cel cel-hwk' and a['on'] > 20 and '"h":1' in p.evaluate(MK), [p.evaluate(CE), a])
        p.go_back(); p.wait_for_selector('[data-act="jr"]'); p.wait_for_timeout(700); jr(p, 1000); a = p.evaluate(LV)
        ck('다시 열면 자는 모습만', p.evaluate(CE) == 'cel cel-hwk' and a['x'] == 0 and a['on'] == 0 and a['fish'], [p.evaluate(CE), a])
        quiet(p, '첫 화면'); c.close()

        # 작은 폰 · 첫 화면에서 끝낸 뒤 앱을 새로 켬 = 그림을 미리 받고, 물고기 자리가 화면 아래면 보이는 데까지 내려가서
        c, p = hopen(R, w=320, h=568); last1(p); p.reload(wait_until='load'); p.wait_for_selector('[data-act="jr"]'); p.wait_for_timeout(900)
        ck('새로 켠 첫 화면 = 만세 그림을 미리 받음', p.evaluate("() => performance.getEntriesByType('resource').some(e => /c-yay/.test(e.name))")); jr(p, 60); p.wait_for_function("() => document.querySelectorAll('.celf.y').length === 1", timeout=4000); p.wait_for_timeout(700)
        r = p.evaluate("() => { const r = document.querySelector('.cel-hwk').getBoundingClientRect(); return [r.top, r.bottom, innerHeight]; }")
        ck('작은 폰 = 물고기가 화면 안에서 움직임', p.evaluate(LV)['on'] > 5 and r[0] >= 0 and r[1] <= r[2] + 1 and '"h":1' in p.evaluate(MK), [p.evaluate(LV), r, p.evaluate(MK)]); quiet(p, '작은 폰'); c.close()


# ---------------------------------------------------------------- 그림을 못 받음 = 전 모양 · 표시도 안 씀
def t_pic():
    with li.Run() as R:
        c, p = hopen(R, block='c-zz'); tapall(p); p.wait_for_timeout(1600); a = p.evaluate(LV)
        ck('과제 · 자는 그림 없음 = 전 물고기와 글', p.evaluate(CE) == '' and a['ce'] == 0 and a['x'] == 0 and p.evaluate(OLDF) == 'f1.webp' and p.evaluate("() => { const e = document.querySelector('.hwk-e'), i = e.querySelector('.k3f'); return getComputedStyle(e).opacity === '1' && getComputedStyle(i).opacity === '1' && i.naturalWidth > 0; }") and '과제를 모두 했어요' in li.txt(p, '.hwk-e'), [p.evaluate(CE), a, p.evaluate(OLDF), li.txt(p, '.hwk-e')]); shot(p, 'pic_hwk'); c.close()

        c, p = hopen(R, block='c-yay'); tapall(p); p.wait_for_timeout(600); a = p.evaluate(LV)
        ck('과제 · 만세 그림 없음 = 자는 모습만 · 다음에 다시', p.evaluate(CE) == 'cel cel-hwk' and a['x'] == 0 and a['fish'] and '"h":1' not in p.evaluate(MK), [p.evaluate(CE), a, p.evaluate(MK)]); c.close()

        for nm in ('c-lis', 'c-vid'):
            c, p = lopen(R, True, block=nm); grade(p, () if nm == 'c-lis' else (5,)); p.wait_for_timeout(250); a = p.evaluate(LV)
            ck('듣기 · %s 없음 = 전 모양' % nm, p.evaluate(CE) == '' and a['ce'] == 0 and ('모두 맞았어요' if nm == 'c-lis' else '틀린 문항 1개') in li.txt(p, '.lisw'), [p.evaluate(CE), a, li.txt(p, '.lisw')[:120]]); c.close()

        # 그려진 뒤에 그림이 깨짐(받아 둔 것이 사라진 드문 때) = 앞 종이까지 전 모양
        c, p = lopen(R, True); grade(p); p.wait_for_timeout(60); p.evaluate("() => document.querySelector('.cel-lis img').dispatchEvent(new Event('error'))"); a = p.evaluate(LV)
        ck('듣기 · 뒤늦게 깨짐 = 표시까지 거둠', p.evaluate(CE) == '' and a['ce'] == 0 and a['x'] == 0 and '모두 맞았어요' in li.txt(p, '.lisw'), [p.evaluate(CE), a]); quiet(p, '뒤늦게'); c.close()
        c, p = vopen(R, (L2,)); go(p, L2); end(p); p.wait_for_timeout(60); p.evaluate("() => document.querySelector('.cel-vid img').dispatchEvent(new Event('error'))"); a = p.evaluate(LV)
        ck('영상 · 뒤늦게 깨짐 = 표시까지 거둠', p.evaluate(CE) == '' and a['ce'] == 0 and a['x'] == 0 and '끝까지 봤어요' in li.txt(p, '#g3End'), [p.evaluate(CE), a]); c.close()


# ---------------------------------------------------------------- 세트
def t_set():
    import class_sp_round_e2e as E
    from class_serve import Serve
    with Serve(), sync_playwright() as pw:
        b = pw.chromium.launch(); c, t, s, errs, out = E.pair(b); nm = '끝낸 순간 어휘'; E.put(t, E.VOC, nm, ['pc:80', 'tm:1']); sid = t.evaluate(E.SID, nm); n2 = '그림 없는 날 어휘'; E.put(t, E.VOC, n2, ['pc:80', 'tm:1']); sid2 = t.evaluate(E.SID, n2); t.close()
        E.login(s, '이바다', '2345'); E.sopen(s, nm); s.click('.ztx'); s.wait_for_selector('.zc'); E.exam(s, sid, 4); a = s.evaluate(LV)
        ck('통과 못 함 = 장면 없음', s.evaluate(CE) == '' and a['ce'] == 0 and '통과까지' in li.txt(s, '.zrs'), [s.evaluate(CE), li.txt(s, '.zrs')]); s.wait_for_timeout(300)
        s.click('[data-act=s1retake]'); s.wait_for_selector('.zc'); E.exam(s, sid, 0); a = s.evaluate(LV)
        ck('처음 통과 = 확인표 물고기 · 금박', s.evaluate(CE) == 'cel cel-set' and a['on'] > 10 and a['ce'] == 1 and '통과' in li.txt(s, '.zrs'), [s.evaluate(CE), a, li.txt(s, '.zrs')])
        s.wait_for_timeout(3000); a = s.evaluate(LV); shot(s, 'set'); ck('저절로 멈춤', a['on'] == 0 and a['x'] == 0 and a['fish'], a)
        ck('넘침 0 · 오류 0', s.evaluate(OVER) <= 0 and not errs, [s.evaluate(OVER), errs[:3]])
        nopic(s.context, 'c-set'); s.reload(wait_until='load'); s.wait_for_selector('.srow, .zft', timeout=15000); s.wait_for_timeout(500)
        if s.locator('.zft [data-act=s1back]').count():
            s.click('.zft [data-act=s1back]'); s.wait_for_selector('.srow')
        E.sopen(s, n2); s.click('.ztx'); s.wait_for_selector('.zc'); E.exam(s, sid2, 0); s.wait_for_timeout(200); a = s.evaluate(LV)
        ck('그림을 못 받음 = 전 통과 화면과 물고기', s.evaluate(CE) == '' and a['ce'] == 0 and s.evaluate(OLDF) == 'f2.webp' and '통과' in li.txt(s, '.zrs'), [s.evaluate(CE), a, s.evaluate(OLDF), li.txt(s, '.zrs')]); b.close()


QT = "() => ((document.querySelector('.shd .sc') || {}).textContent || '') + '|' + [...((document.querySelector('.zc .sqg') || document.querySelector('.zc') || {}).childNodes || [])].filter(e => e.nodeType === 3).map(e => e.data).join('_')"
GR = """(id) => { const I = LecMock.db().set.filter(s => s.id === id)[0].items, z = document.querySelector('.zc'); if (!z || document.querySelector('.sopts.fbin,.sopt[disabled],#zPad .btn-fill[disabled],.zx.h,[data-act=s1next]')) return null;
  const k = s => s.toLowerCase().replace(/[^a-z]/g, ''), body = k(z.innerText), o = [...document.querySelectorAll('.sopt')];
  const it = I.filter(x => { const p = x.s.split(/[(\\[][^)\\]]*[)\\]]/).map(k).filter(Boolean); return p.length && p.every(q => body.indexOf(q) >= 0) && (!o.length || o.some(e => e.textContent.trim() === x.a)); })[0];
  if (!it) return ['?', z.innerText]; if (o.length) { o.filter(e => e.textContent.trim() === it.a)[0].click(); return ['c', it.k]; } return ['w', it.a, it.k]; }"""


def t_gram():
    import class_sp_round_e2e as E
    from class_serve import Serve
    with Serve(), sync_playwright() as pw:
        b = pw.chromium.launch(); c, t, s, errs, out = E.pair(b); t.close(); E.login(s, '이바다', '2345')
        sid, nm = s.evaluate("() => { const x = LecMock.db().set.filter(x => x.kind === 'gram' && !x.hidden)[0]; return [x.id, x.title]; }")
        E.sopen(s, nm, '.zc'); n = 0
        for _ in range(60):
            if s.locator('.zrs').count():
                break
            s.wait_for_timeout(450); a = s.evaluate(GR, sid)   # 막 나온 문제의 누름은 잠깐 안 받음(두 번 누름 막이)
            if a and a[0] == '?':
                ck('문법 문제를 찾음', False, a); break
            if a:
                n += 1; q = s.evaluate(QT)   # 지금 문제의 글(밑줄 · 고른 말은 빼고) = 바뀌면 다음 문제
                if a[0] == 'w':
                    for ch in a[1].lower():
                        s.locator('#zPad [data-k="%s"]' % ch).tap()
                    s.locator('#zPad .btn-fill').tap()
                s.wait_for_function("(q) => document.querySelector('.zrs') || ((%s)() !== q)" % QT, arg=q, timeout=9000)
            s.wait_for_timeout(140)
        a = s.evaluate(LV); ck('문법 첫 통과 = 같은 장면(%d문제)' % n, s.evaluate(CE) == 'cel cel-set' and a['ce'] == 1 and '통과' in li.txt(s, '.zrs'), [s.evaluate(CE), a, li.txt(s, '.zrs')]); s.wait_for_timeout(2900); a = s.evaluate(LV); shot(s, 'gram')
        ck('저절로 멈춤 · 오류 0', a['on'] == 0 and a['x'] == 0 and a['fish'] and not errs, [a, errs[:3]]); b.close()


# ---------------------------------------------------------------- 구문 = 학생이 모두 내면 완료
def lab(p, X):
    return p.evaluate("(id) => { const e = document.querySelector('.srow[data-id=\"' + id + '\"]'); return e ? (e.querySelector('.rs') || e).innerText : ''; }", X.SG)


FD = """(id) => { const e = document.querySelector('.fdi[data-id="' + id + '"]'); if (!e) return null; const v = e.querySelector('.v'); return { v: v.innerText.trim(), ok: v.classList.contains('ok') && !!v.querySelector('svg'), h: e.closest('.fdb').querySelector('.bkc').innerText.trim() }; }"""


def gu(kind):
    rx = kind != 'old'
    import class_rx_stu as X
    with X.Serve(), sync_playwright() as pw:
        f = X.wav('rx_cel_' + kind, X.TALK)
        br = pw.chromium.launch(args=['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream', '--autoplay-policy=no-user-gesture-required', '--use-file-for-fake-audio-capture=' + f])
        cx = br.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, locale='ko-KR'); cx.add_init_script(X.SAY); p = cx.new_page(); p._er = []; p._con = []
        p.on('pageerror', lambda e: p._er.append(str(e)[:300])); p.on('console', lambda m: p._con.append(m.text[:200]) if m.type == 'error' and 'ERR_FAILED' not in m.text and 'favicon' not in m.text else None)
        p.route('**/*', lambda r: r.continue_() if r.request.url.startswith(X.ORIGIN) or r.request.url[:5] in ('data:', 'blob:') else r.abort())
        p.goto(X.URL); p.wait_for_selector('#lgName', timeout=15000)
        p.evaluate("([id, rx]) => { const d = LecMock.db(); d.set.forEach(s => { if (s.id === id) { s.rx = rx; s.rec_n = 1; } }); LecMock.save(d); }", [X.SG, ['ih'] if rx else None])

        def login():
            p.goto(X.URL); p.wait_for_function("() => document.querySelector('#lgName') || document.querySelector('.srow')", timeout=15000)
            if p.locator('#lgName').count():
                p.fill('#lgName', '정단비'); p.fill('#lgPin', '5678'); p.click('#lgBtn'); p.wait_for_selector('.cons, .rows, .sgrp', timeout=15000)
                if p.locator('.cons [data-act=agree]').count():
                    p.click('.cons [data-act=agree]')
            p.wait_for_selector('.srow', timeout=15000); p.wait_for_timeout(400)

        def say():
            p.click('.srow[data-id="%s"]' % X.SG); p.wait_for_selector('.zst', timeout=8000); p.wait_for_timeout(300)
            if rx:
                p.click('.zst [data-act=s1Zgu][data-z="0"]'); p.wait_for_function("() => window.LecRec && LecRec.st() && LecRec.st().mode === 'start'", timeout=9000); p.wait_for_timeout(450)
                p.click('.rx-w > .rx-go'); p.wait_for_function("() => LecRec.st().mode === 'end'", timeout=40000); p.wait_for_timeout(700); p.click('.rx-w > .rx-go')
                p.wait_for_function("() => document.querySelectorAll('.rx-an').length === 1", timeout=15000); p.wait_for_timeout(1300)
                if kind == 'drill':
                    return
                p.click('.rx-w > .rx-go'); p.wait_for_timeout(250)
            else:
                p.click('.zst [data-act=s1Zgu][data-z="2"]' if p.locator('.zst [data-act=s1Zgu][data-z="2"]').count() else '.zft .btn-fill'); p.wait_for_timeout(500)
                p.wait_for_selector('[data-act=s1mic], [data-act=s1rec]', timeout=6000)
                if p.locator('[data-act=s1mic]').count():
                    p.click('[data-act=s1mic]')
                p.wait_for_selector('[data-act=s1rec]:not([disabled])', timeout=5000)
                p.click('[data-act=s1rec]'); p.wait_for_selector('[data-act=s1stop]', timeout=5000); p.wait_for_timeout(4800)   # 가짜 소리의 조용한 토막(3.9초)보다 길게
                p.click('[data-act=s1stop]')
                p.wait_for_selector('[data-act=s1send]:not([disabled])', timeout=8000); p.wait_for_timeout(200); p.click('[data-act=s1send]'); p.wait_for_function("() => document.querySelector('.zrs, .sres')", timeout=12000); p.wait_for_timeout(120)

        login(); ck('내기 전 = 시작 전', '완료' not in lab(p, X), lab(p, X)); say(); a = p.evaluate(LV)
        if kind == 'drill':   # 모두 낸 뒤 무대의 첫 화면 → «연습하기»로 나갔다가 다시 무대 → 닫을 때 한 번
            p.evaluate("() => { const b = document.createElement('button'); b.setAttribute('data-a', 'home'); document.querySelector('#rx .rx-w').appendChild(b); b.click(); }"); p.wait_for_selector('#rx [data-a=drill]'); p.wait_for_timeout(500)
            p.click('#rx [data-a=drill]'); p.wait_for_timeout(900); ck('연습하기 = 장면 없이 연습으로', p.evaluate(CE) == '' and '연습' in li.txt(p, 'body'), li.txt(p, 'body')[:120])
            p.go_back(); p.wait_for_selector('.zst [data-act=s1Zgu][data-z="0"]'); p.click('.zst [data-act=s1Zgu][data-z="0"]'); p.wait_for_function("() => window.LecRec && LecRec.st() && LecRec.st().mode === 'start'", timeout=9000); p.wait_for_timeout(600)
            p.click('#rx [data-a=back]'); p.wait_for_timeout(200); a = p.evaluate(LV)
            ck('무대를 닫을 때 완료 카드 한 번', p.evaluate(CE) == 'cel cel-set' and a['on'] > 5 and li.txt(p, '.zrs').startswith('완료'), [p.evaluate(CE), a, li.txt(p, '.zrs')])
            p.click('.zft [data-act=s1back]'); p.wait_for_selector('.srow', timeout=8000); p.wait_for_timeout(400); ck('목록 = 완료', lab(p, X).strip() == '완료', lab(p, X)); quiet(p, '연습'); br.close(); return
        ck('마지막 녹음을 냄 = 완료 카드 · 물고기', p.evaluate(CE) == 'cel cel-set' and a['on'] > 5 and a['ce'] == 1 and li.txt(p, '.zrs').startswith('완료') and '듣기 전' not in li.txt(p, 'body'), [p.evaluate(CE), a, li.txt(p, '.zrs')])
        p.wait_for_timeout(2900); a = p.evaluate(LV); shot(p, 'gu_' + kind); ck('저절로 멈춤', a['on'] == 0 and a['x'] == 0 and a['fish'], a)
        p.click('.zft [data-act=s1back]'); p.wait_for_selector('.srow', timeout=8000); p.wait_for_timeout(500)
        ck('목록 = 완료(선생님이 듣지 않아도)', lab(p, X).strip() == '완료', lab(p, X))
        # 선생님이 «다시»를 보냄 → 다시 할 것 · 다시 내면 완료(장면은 처음 한 번만)
        p.evaluate("(id) => { const d = LecMock.db(); d.srec.forEach(r => { if (r.set_id === id && /정단비/.test(r.sid)) r.mark = 'again'; }); LecMock.save(d); }", X.SG)
        login(); ck('«다시»가 오면 다시 할 것', '다시' in lab(p, X) and '완료' not in lab(p, X), lab(p, X)); say(); p.wait_for_timeout(200)
        ck('다시 낸 때는 장면 없음', p.evaluate(CE) == '', p.evaluate(CE)); login(); ck('다시 내면 완료', lab(p, X).strip() == '완료', lab(p, X))
        # 연 폴더 안에서도 «완료»(§8-338 의 폴더 줄)
        p.evaluate("(id) => { const d = LecMock.db(), t = new Date().toISOString(), s = d.set.filter(x => x.id === id)[0]; d.box.push({ id: 'bcel', folder: '축하 폴더', title: s.title, kind: 'gu', n: s.items.length, ord: 0, items: s.items, set_ids: [id], created_at: t, updated_at: t }); d.fold.push({ folder: '축하 폴더', class_ids: s.class_ids.slice(), sids: [], opt: {}, created_at: t, updated_at: t }); LecMock.save(d); }", X.SG)
        login(); a = p.evaluate(FD, X.SG); ck('폴더 줄 = 완료 ✓ · 폴더도 모두 한 것으로', a and a['v'] == '완료' and a['ok'] and '모두 통과' in a['h'], a)
        p.evaluate("(id) => { const d = LecMock.db(); d.srec.forEach(r => { if (r.set_id === id && /정단비/.test(r.sid)) r.mark = 'ok'; }); LecMock.save(d); }", X.SG)
        login(); a = p.evaluate(FD, X.SG); ck('폴더 줄 = 모두 «좋아요»면 좋아요', a and a['v'] == '좋아요' and a['ok'], a)
        p.evaluate("(id) => { const d = LecMock.db(); d.fold = d.fold.filter(f => f.folder !== '축하 폴더'); d.box = d.box.filter(b => b.id !== 'bcel'); LecMock.save(d); }", X.SG)
        # 선생님이 모두 «좋아요»
        p.evaluate("(id) => { const d = LecMock.db(); d.srec.forEach(r => { if (r.set_id === id && /정단비/.test(r.sid)) r.mark = 'ok'; }); LecMock.save(d); }", X.SG)
        login(); ck('모두 «좋아요»를 받으면 좋아요', lab(p, X).strip() == '좋아요', lab(p, X)); quiet(p, '구문'); br.close()


def t_gu():
    gu('old')


def t_rx():
    gu('rx')


def t_drill():
    gu('drill')


# ---------------------------------------------------------------- 사파리 엔진
def t_saf():
    with li.Run() as R:
        R.br.close(); R.br = R.pw.webkit.launch()
        c, p = vopen(R, (L2,)); go(p, L2); end(p); p.wait_for_timeout(150); a = p.evaluate(LV)
        ck('사파리 영상', p.evaluate(CE) == 'cel cel-vid' and a['on'] > 0, [p.evaluate(CE), a]); p.wait_for_timeout(2300); a = p.evaluate(LV); ck('사파리 영상 · 저절로 멈춤', a['on'] == 0 and a['x'] == 0 and a['fish'], a); quiet(p, '사파리'); c.close()
        c, p = hopen(R); tapall(p); p.wait_for_selector(HW, state='attached'); p.wait_for_timeout(450); a = p.evaluate(LV); ck('사파리 과제', p.evaluate(CE) == 'cel cel-hwk' and a['on'] > 20, [p.evaluate(CE), a]); p.wait_for_timeout(4200); a = p.evaluate(LV); shot(p, 'saf_hwk')
        ck('사파리 과제 · 저절로 멈춤', a['on'] == 0 and a['x'] == 0 and a['fish'], a); quiet(p, '사파리 과제'); c.close()


if __name__ == '__main__':
    ALL = [('vid', t_vid), ('vid2', t_vid2), ('lis', t_lis), ('hwk', t_hwk), ('hw1', t_hw1), ('pic', t_pic), ('set', t_set), ('gram', t_gram), ('gu', t_gu), ('rx', t_rx), ('drill', t_drill), ('saf', t_saf)]
    for nm, f in ALL:
        if ONLY and nm not in ONLY:
            continue
        print('·', nm, flush=True)
        try:
            f()
        except Exception as e:
            ck(nm + ' 끝까지 돎', False, str(e)[:600])
    print('%d / %d' % (N[0] - len(BAD), N[0]), 'ALL PASS' if not BAD else '실패: ' + ' · '.join(BAD))
    sys.exit(1 if BAD else 0)
