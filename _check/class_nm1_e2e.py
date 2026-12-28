# -*- coding: utf-8 -*-
"""NM1(12-26) 학생 앱 긴 세트 이름 = 끝(«1~215»)까지 보임 시험 — 연습 서버 class-mock.js 만 · 운영 DB 0 · 헤드리스
Usage:
  py -3 _check/class_nm1_e2e.py [--engine chromium|webkit] [--part a,b,c] [--shots <폴더>]

a 첫 화면 세트 칸: 폭 일곱에서 끝이 안 잘림 · 서로 다른 이름의 그림이 다 다름 · 글자(textContent · 읽어 주는 이름)는 온전 · 짧은 이름은 전 그대로 · 칸 높이
b 다시 그리기: 더 보기 · 폰 돌림 · 높이만 바뀜 = 안 만짐 · 늦게 온 글꼴 · 지난 목록(첫 그림부터 넘친 이름 0) · 세트를 열고 돌아온 자리
c 시험까지 화면: 한 줄 · 끝이 보임 · 줄 높이 · 수 칸은 그 자리
"""
import argparse, hashlib, io, os, sys, traceback

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from PIL import Image   # noqa: E402
from playwright.sync_api import sync_playwright   # noqa: E402
import class_hk1_e2e as H   # noqa: E402
import class_band_e2e as B   # noqa: E402  (자료 심기 SEED · 시험까지 화면 열기 go)

ok = H.ok
G = '히즈 고1 전국연합학력평가'
FAM = [G + '_어휘 2510 1~215', G + '_어휘 2510 216~429', G + '_어휘 2510 430~643', G + '_어휘 2610 1~300', G + '_어휘 2610 301~511', G + ' 어휘 2406 (1)', G + ' 어휘 2406 (2)']
ODD = ['겨울방학 특강 교재 1과 본문 단어 모음 (예습용)', '겨울방학 특강 교재 2과 본문 단어 모음 (예습용)', '표제어파생어핵심표현어원으로줄줄이외우는해커스보카 1', '표제어파생어핵심표현어원으로줄줄이외우는해커스보카 2',
       '어휘리스트(표제어, 파생어, 핵심표현, 어원으로 줄줄이) 4631~4919', '어휘리스트(표제어, 파생어, 핵심표현, 어원으로 줄줄이) 631~4919', '<b>굵게</b> & "따옴표" \'작은\' 이름 3강 단어 시험 대비', '\U0001F600' * 24]
SHORT = ['7과 본문', '올림포스 3강 단어', '교재 1과 본문 구문']
DAY = lambda i: '2026-12-%02d' % (19 - i // 3)
SETS = lambda a: [[i + 1, 'voc', t, DAY(i), 12, 3, 1] for i, t in enumerate(a)]
VIS = r"""(sel) => [...document.querySelectorAll(sel)].map(e => { const one = e.classList.contains('bnr-t'), c = e.classList.contains('cut'), b = [...e.querySelectorAll('.b')], t = e.closest('button'), W = e.getBoundingClientRect().width;
  const g = document.createRange(), wide = (x) => { g.selectNodeContents(x); return g.getBoundingClientRect().width; };
  return { t: e.textContent.replace(/\u00A0/g, ' '), c: e.className, n: e.childElementCount, p: [...e.childNodes].map(x => x.textContent), h: Math.round(t.getBoundingClientRect().height), top: Math.round(t.getBoundingClientRect().top + scrollY), al: t.getAttribute('aria-label') || '',
    bad: c ? b.some(x => wide(x) > (one ? W : x.getBoundingClientRect().width) + 0.6) || b.some(x => !x.textContent.trim()) || !e.querySelector('.a').textContent.trim() || (one && e.querySelector('.a').getBoundingClientRect().width < W * 0.4)
      : (one && !e.classList.contains('all') ? e.scrollWidth > e.clientWidth + 1 : e.scrollHeight > e.clientHeight + 1), w: e.getBoundingClientRect().width }; })"""
TT, BN = '#setGrp .s1t .tt', '.bnr .bnr-t'
FRM = r"""window.__nm = { fr: 0, bad: 0, vw: {} }; (function f() { const a = document.querySelectorAll('#app .s1t .tt,#app .bnr-t'); if (a.length) { const v = window.__lecDbg ? (window.__lecDbg().view || '?') : '?'; window.__nm.fr += 1; window.__nm.vw[v] = (window.__nm.vw[v] || 0) + 1;
  if ([...a].some(e => !/ (cut|all)$/.test(e.className) && (e.scrollHeight > e.clientHeight + 1 || e.scrollWidth > e.clientWidth + 1))) window.__nm.bad += 1; } requestAnimationFrame(f); })();"""


# 시험 도구로 창 크기를 바꾸면 Chromium 이 이미 받은 글꼴의 loadingdone 을 다시 보냄(진짜 폰의 주소 줄 접힘과 다름) → __mute 동안은 안 전함
MUTE = "(() => { const f = document.fonts, a = f.addEventListener.bind(f); f.addEventListener = (k, fn, o) => a(k, e => { if (!window.__mute) fn(e); }, o); })();"


def home(br, url, seed, pre=None, until='load', **kw):
    H.T0 = B.T0
    c, p = H.ctx(br, **kw)
    if pre:
        pre(p)
    p.goto(url + 'class.html?demo=1&fake=1&t=1', wait_until=until)
    p.wait_for_function("() => window.LecMock && document.querySelector('#lgName')")
    p.evaluate(B.SEED, seed)
    H.login(p)
    p.wait_for_selector('#setGrp .s1t')
    B.settle(p)
    p.wait_for_timeout(500)
    return c, p


def more(p):
    if p.locator('#setGrp [data-act=s1more]').count():
        p.click('#setGrp [data-act=s1more]')
        p.wait_for_function("(n) => document.querySelectorAll('#setGrp .s1t').length > n", arg=4)
        p.wait_for_timeout(150)


def pics(p, sel):
    """이름 칸의 그림이 똑같은 서로 다른 이름(모두 첫 칸에 세워 소수 자리 차이를 없앰)"""
    p.add_style_tag(content='#setGrp .k22>.s1t{grid-column:1}')
    im = Image.open(io.BytesIO(p.screenshot(full_page=True, animations='disabled', scale='css'))).convert('L')
    d = {}
    for t, x, y, w, h in p.evaluate("(s) => [...document.querySelectorAll(s)].map(e => { const r = e.getBoundingClientRect(); return [e.textContent, r.left + scrollX, r.top + scrollY, r.width, r.height]; })", sel):
        k = im.crop((round(x), round(y), round(x + w), round(y + h)))
        d.setdefault((k.size, hashlib.md5(k.tobytes()).hexdigest()), set()).add(t)
    return [sorted(v) for v in d.values() if len(v) > 1]


# ---------------------------------------------------------------- a
def part_a(br, url, o):
    names = FAM + ODD + SHORT
    for w in (390, 360, 320, 412, 430, 768, 1280):
        c, p = home(br, url, {'sets': SETS(names)}, w=w, h=900 if w > 700 else 844, dsf=1)
        a3 = p.evaluate(VIS, TT)
        ok('%d 첫 네 칸: 넘친 이름 0' % w, len(a3) == 4 and not [x for x in a3 if x['bad']], [x['p'] for x in a3 if x['bad']])
        more(p)
        a = p.evaluate(VIS, TT)
        ok('%d 칸 %d개 · 끝이 잘린 이름 0' % (w, len(names)), len(a) == len(names) and not [x for x in a if x['bad']], [(x['c'], x['p']) for x in a if x['bad']] or [x['c'] for x in a])
        ok('%d 글자는 온전(칸 · 읽어 주는 이름)' % w, sorted(x['t'] for x in a) == sorted(names) and all(x['t'] in x['al'] for x in a), [x['t'] for x in a if x['t'] not in names or x['t'] not in x['al']])
        by = {x['t']: x for x in a}
        ok('%d 짧은 이름 = 전 그대로(나눔 없음)' % w, all(by[t]['c'] == 'tt' and by[t]['n'] == 0 for t in SHORT), [by[t] for t in SHORT if by[t]['n']])
        ok('%d 한 가로줄의 칸 높이 같음' % w, all(len({x['h'] for x in a if x['top'] == t}) == 1 for t in {x['top'] for x in a}))
        fam = [by[t] for t in FAM]
        if w <= 430:
            ok('%d 묶음 이름 = 마지막 줄이 범위' % w, all(x['c'] == 'tt' or x['t'].endswith(''.join(x['p'][1:])) and x['t'].split(' ')[-1] in (x['p'][-1] if w > 320 else ''.join(x['p'][1:])) for x in fam), [x['p'] for x in fam])
            ok('%d 숫자를 가르지 않음' % w, not [x for x in a if len(x['p']) == 2 and any(q[-1:].isdigit() and r[:1].isdigit() for q, r in zip(x['p'], x['p'][1:]))], [x['p'] for x in a if len(x['p']) == 2])
        if w == 390:
            ok('390 «히즈 고1 전국연합… / 어휘 2510 1~215»', [by[t]['p'] for t in FAM[:3]] == [[G + '_', '어휘 2510 ' + r] for r in ('1~215', '216~429', '430~643')], [by[t]['p'] for t in FAM[:3]])
            ok('390 가운데만 다른 두 이름 = 두 줄에 다 들어감', [by[t]['c'] for t in ODD[:2]] == ['tt', 'tt'], [by[t]['p'] for t in ODD[:2]])
        if w == 320:
            ok('320 가운데만 다른 두 이름 = 다른 곳이 숨으므로 다 펼침', [by[t]['c'] for t in ODD[:2]] == ['tt all', 'tt all'], [by[t]['c'] for t in ODD[:2]])
        if o.shots and w in (390, 360, 768):
            p.locator('#setGrp').screenshot(path=os.path.join(o.shots, 'nm_a_%s_%d.png' % (o.engine, w)))
        d = pics(p, TT)
        ok('%d 똑같아 보이는 이름 0' % w, not d, d)
        H.clean(p, '%d 세트 칸' % w)
        c.close()


# ---------------------------------------------------------------- b
def part_b(br, url, o):
    HT = "() => document.querySelector('#setGrp').innerHTML"
    c, p = home(br, url, {'sets': SETS(FAM + ODD[6:7] + SHORT)}, pre=lambda q: q.add_init_script(MUTE))
    more(p)
    h0 = p.evaluate(HT)
    p.wait_for_function("() => document.fonts.status === 'loaded'")
    p.wait_for_timeout(500)
    ok('더 본 뒤 글꼴이 마저 옴 = 글자는 그대로', p.evaluate(HT) == h0)
    p.evaluate("() => { window.__mute = true; document.querySelector('.tt.cut').firstChild.__k = 1; }")
    p.set_viewport_size({'width': 390, 'height': 700})
    p.wait_for_timeout(250)
    ok('높이만 바뀜(주소 줄이 접힘) = 다시 안 나눔', p.evaluate("() => document.querySelector('.tt.cut').firstChild.__k") == 1)
    p.evaluate("() => { window.__mute = false; document.fonts.dispatchEvent(new Event('loadingdone')); }")
    ok('글꼴 신호가 다시 옴 = 다시 재도 글자는 그대로', p.evaluate(HT) == h0 and (o.engine != 'chromium' or not p.evaluate("() => document.querySelector('.tt.cut').firstChild.__k")))
    p.set_viewport_size({'width': 844, 'height': 390})
    p.wait_for_timeout(300)
    a = p.evaluate(VIS, TT)
    ok('폰을 눕힘 = 넘친 이름 0', not [x for x in a if x['bad']], [x['p'] for x in a if x['bad']])
    p.set_viewport_size({'width': 390, 'height': 844})
    p.wait_for_timeout(300)
    ok('다시 세움 = 처음과 한 글자도 같음', p.evaluate(HT) == h0)
    # 세트를 열고 돌아옴 = 보던 자리
    t = p.locator('#setGrp .s1t').nth(7)
    t.scroll_into_view_if_needed()
    p.wait_for_timeout(500)
    POS = "(id) => { const g = document.querySelector('#setGrp'), e = g.querySelector('.s1t[data-id=\"' + id + '\"]'); return e && [Math.round((e.getBoundingClientRect().top - g.getBoundingClientRect().top) * 10) / 10, Math.round(scrollY)]; }"
    idn = t.get_attribute('data-id')
    y0 = p.evaluate(POS, idn)
    t.click()
    p.wait_for_selector('.sst, [data-act=s1mem]')
    B.settle(p)
    p.click('[data-act=s1back]')
    p.wait_for_selector('#setGrp .s1t')
    B.settle(p)
    p.wait_for_timeout(700)
    a = p.evaluate(VIS, TT)
    b = p.evaluate(POS, idn)
    ok('열고 돌아옴 = 넘친 이름 0', len(a) >= 3 and not [x for x in a if x['bad']], (len(a), [x['p'] for x in a if x['bad']]))
    ok('열고 돌아옴 = 누른 칸이 목록의 그 자리에 · 스크롤 그대로', b and abs(b[0] - y0[0]) <= 1 and abs(b[1] - y0[1]) <= 2 and y0[1] > 50, (y0, b))
    H.clean(p, '다시 그리기')
    # 지난 목록: 다시 켬 = 첫 그림부터 끝까지 넘친 이름 0
    p.reload(wait_until='load')   # 처음 켠 때 적어 두고(lec-home0) 다음 번부터 먼저 그림
    p.wait_for_function("() => window.__lecDbg && window.__lecDbg().view === 'list' && localStorage.getItem('lec-home0') && JSON.parse(localStorage.getItem('lec-home0')).d")
    p.wait_for_timeout(300)
    p.add_init_script('window.__lecSlow = { lec_home: 1200 };')
    p.add_init_script(FRM)
    p.reload(wait_until='load')
    p.wait_for_function("() => window.__lecDbg && window.__lecDbg().view === 'snap' && document.querySelector('#setGrp .s1t .tt')")
    p.wait_for_function("() => document.fonts.status === 'loaded'")
    p.wait_for_timeout(350)
    KEEP = "() => [...document.querySelectorAll('#setGrp .s1t')].slice(0, 3).map(e => [e.getAttribute('data-id'), e.querySelector('.tt').outerHTML, e.querySelector('.tt').__k || 0, window.__lecDbg().view])"
    p.evaluate("() => document.querySelectorAll('#setGrp .s1t .tt').forEach(e => { e.__k = 1; })")
    k0 = p.evaluate(KEEP)
    p.wait_for_function("() => window.__lecDbg().view === 'list'")
    p.wait_for_timeout(900)
    k1 = p.evaluate(KEEP)
    ok('지난 목록 → 진짜 목록 = 이름 칸도 글자도 그대로', len(k0) == 3 and k0[0][3] == 'snap' and k1[0][3] == 'list' and [x[:3] for x in k0] == [x[:3] for x in k1] and all(x[2] == 1 for x in k1), (k0[0], k1[0]))
    r = p.evaluate("() => window.__nm")
    ok('다시 켬 = 그려진 모든 장면에서 넘친 이름 0', r['fr'] > 5 and r['bad'] == 0, r)
    ok('그 가운데 지난 목록 장면이 있음', r['vw'].get('snap', 0) > 5 and r['vw'].get('list', 0) > 5, r['vw'])
    H.clean(p, '지난 목록')
    c.close()
    # 늦게 온 글꼴
    held = []
    c, p = home(br, url, {'sets': SETS(FAM + ODD[6:7] + SHORT)}, pre=lambda q: q.route('**/pretendard*', lambda r: held.append(r)), until='domcontentloaded')
    n0 = p.evaluate("() => [...document.fonts].filter(f => f.status === 'loaded').length")
    more(p)
    a = p.evaluate(VIS, TT)
    ok('글꼴이 아직 = 넘친 이름 0', held and not [x for x in a if x['bad']], (n0, len(held), [x['p'] for x in a if x['bad']]))
    for r in held:
        r.continue_()
    p.wait_for_function("() => document.fonts.status === 'loaded'")
    p.wait_for_timeout(500)
    a = p.evaluate(VIS, TT)
    ok('글꼴이 늦게 옴 = 다시 나눔(처음부터 온 것과 같음)', p.evaluate(HT) == h0 and not [x for x in a if x['bad']], [x['p'] for x in a][:3])
    H.clean(p, '늦은 글꼴')
    # 켜 둔 채 다시 엶 · 지난 목록 없음 · 이름 굵기(600)만 늦음 = 목록이 대신 글꼴로 먼저 그려지고 fonts.ready 는 벌써 지나감(아이폰은 그 뒤 신호도 없음)
    p.unroute('**/pretendard*')
    p.evaluate("() => localStorage.removeItem('lec-home0')")
    late = []
    p.route('**/pretendard-400*', lambda r: late.append(r))
    p.reload(wait_until='domcontentloaded')
    p.wait_for_function("() => window.__lecDbg && window.__lecDbg().view === 'list' && document.querySelector('#setGrp .s1t')")
    more(p)
    p.wait_for_timeout(400)
    a, h1 = p.evaluate(VIS, TT), p.evaluate(HT)
    ok('이름 글꼴만 아직 = 넘친 이름 0', late and not [x for x in a if x['bad']], (len(late), [x['p'] for x in a if x['bad']]))
    for r in late:
        r.continue_()
    p.wait_for_function("() => document.fonts.check('400 15px Pretendard', '가')")
    p.wait_for_timeout(500)
    ok('이름 글꼴이 늦게 옴 = 다시 나눔(처음부터 온 것과 같음)', p.evaluate(HT) == h0, [x['p'] for x in p.evaluate(VIS, TT)][:6])
    ok('대신 글꼴과 진짜 글꼴의 나눔이 다름(이 시험이 뜻이 있음)', h1 != h0)
    H.clean(p, '굵은 글꼴만 늦음')
    c.close()


# ---------------------------------------------------------------- c
def part_c(br, url, o):
    names = FAM[:5] + ODD[:2] + SHORT[:2]
    for w, dark in ((390, False), (360, False), (320, False), (390, True), (768, False), (1280, False)):
        c, p = home(br, url, {'exam': B.EX, 'sets': SETS(names)}, w=w, h=900 if w > 700 else 844, dark=dark, dsf=1)
        B.go(p)
        if p.locator('[data-act=s1bmore]').count():
            p.click('[data-act=s1bmore]')
            p.wait_for_timeout(200)
        a = p.evaluate(VIS, BN)
        tag = '%d%s 시험까지' % (w, ' 먹빛' if dark else '')
        ok(tag + ' 줄 %d · 끝이 잘린 이름 0' % len(a), len(a) == len(names) and not [x for x in a if x['bad']], [(x['c'], x['p']) for x in a if x['bad']] or [x['p'] for x in a][:2])
        ok(tag + ' 글자는 온전', sorted(x['t'].split(' ', 1)[1] for x in a) == sorted(names), [x['t'] for x in a][:3])
        ok(tag + ' 줄 높이 60 이하(다 펼친 이름만 더 큼)', all(x['h'] <= 60 for x in a if x['c'] != 'bnr-t all'), [x['h'] for x in a])
        ok(tag + ' 수 칸 = 오른쪽 끝 · 안 잘림', p.evaluate("() => [...document.querySelectorAll('.bnr-n')].every(e => { const h = e.parentElement.getBoundingClientRect(), r = e.getBoundingClientRect(); return Math.abs(h.right - r.right) < 1 && r.height < 24; })"))
        if o.shots and (w in (390, 360)):
            p.locator('.bnl').screenshot(path=os.path.join(o.shots, 'nm_c_%s_%d%s.png' % (o.engine, w, 'd' if dark else '')))
        d = pics(p, BN)
        ok(tag + ' 똑같아 보이는 이름 0', not d, d)
        H.clean(p, tag)
        c.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--engine', default='chromium')
    ap.add_argument('--part', default='a,b,c')
    ap.add_argument('--shots', default='')
    o = ap.parse_args()
    if o.shots:
        os.makedirs(o.shots, exist_ok=True)
    s, url = H.serve(REPO)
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
    bad = [n for g, n in H.R if not g]
    print('\n합계 %d · 실패 %d' % (len(H.R), len(bad)) + (' · ' + ' / '.join(bad[:8]) if bad else ''))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
