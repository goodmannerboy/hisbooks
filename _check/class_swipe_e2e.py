# -*- coding: utf-8 -*-
"""단어 카드 밀기 · 누르기(DH1-3 · 12-23) 시험 — 크롬의 진짜 터치 신호(CDP)로 · 연습 자료만 · 운영 DB 0
Usage:
  py -3 _check/class_swipe_e2e.py

여태 다른 시험은 누름만 흉내 내 «휙 튕긴 바로 뒤의 누름이 안 먹는 것»을 못 봤음(크롬이 튕김 뒤 0.5~1초의 누름을 «멈춤»으로 삼킴 → click 없음).
본 것: 손가락을 바로 따라옴 · 덜 밀면 제자리 · 크게 밀거나 튕기면 다음 단어 · 세로 = 쪽만 움직임 · 화면 끝 24px = 안 받음 ·
       튕김 · 크게 밀기 · 조금 밀기 뒤 0.45~1.5초에 누르면 늘 뒤집힘(민 뒤 0.4초 안의 누름은 일부러 삼킴)
"""
import os, sys, time

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.argv = sys.argv[:1]
from playwright.sync_api import sync_playwright   # noqa: E402
import class_set_student_e2e as S   # noqa: E402  (띄우기 · 로그인 틀)

N = [0, 0]
SEE = """() => { const c = document.getElementById('vCard'), m = new DOMMatrix(getComputedStyle(c).transform);
  return { w: c.querySelector('.vw').textContent, x: Math.round(m.e * 10) / 10, on: c.classList.contains('on'), g: document.querySelectorAll('.vghost').length }; }"""
MID = "() => { window.scrollTo(0, 0); const r = document.getElementById('vCard').getBoundingClientRect(); return [r.left + r.width / 2, Math.min(innerHeight - 50, r.top + r.height * .6), document.scrollingElement.scrollHeight - innerHeight]; }"
FLICK, FAR, LITTLE = (.09, (14, 34, 58, 80)), (.2, (30, 70, 110, 140)), (.26, (8, 14, 18, 20))   # (걸린 초, 간 px)


def ok(name, good, got=''):
    N[0 if good else 1] += 1
    print('  ' + ('통과' if good else '실패'), name, '' if good else '· %s' % (got,), flush=True)


def main():
    err = []
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--disable-gpu'])
        with S.Serve():
            for w, h in ((390, 844), (320, 568)):
                c = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2, has_touch=True, is_mobile=True, locale='ko-KR')
                c.add_init_script(S.FAKE_SAY); S.guard_outside(c)
                p = c.new_page(); p.on('pageerror', lambda e: err.append(str(e)))
                S.open_page(p); S.login(p, '김하늘', '1234'); S.wait_grp(p); p.wait_for_timeout(300)
                S.open_kind(p, '어휘'); p.click('.sw > .btn-fill, .zft .btn-fill'); p.wait_for_selector('#vCard'); p.wait_for_timeout(500)
                d = c.new_cdp_session(p); x, y, _ = p.evaluate(MID); see = lambda: p.evaluate(SEE)

                def t(kind, px=0, py=0, at=None):
                    d.send('Input.dispatchTouchEvent', dict({'type': kind, 'touchPoints': [] if kind == 'touchEnd' else [{'x': px, 'y': py}]}, **({'timestamp': at} if at else {})))

                def move(sec, ds, sign=1):   # 신호에 시각을 붙임 = 시험 PC 가 느려도 늘 같은 빠르기
                    at = time.time(); t('touchStart', x, y, at)
                    for i, v in enumerate(ds): t('touchMove', x + v * sign, y, at + sec * (i + 1) / len(ds))
                    t('touchEnd', at=at + sec + .004)

                T = '%d ' % w
                # 손가락을 바로 따라옴 · 60px 에서 멈췄다 놓음 = 제자리
                a0 = see(); late = 0; t('touchStart', x, y)
                for v in (14, 30, 46, 60):
                    t('touchMove', x + v, y); p.evaluate('() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))'); late = max(late, abs(see()['x'] - v))
                p.wait_for_timeout(180); t('touchEnd'); p.wait_for_timeout(420); a = see()
                ok(T + '손가락을 바로 따라옴', late <= 1.5, late)
                ok(T + '60px 밀고 멈췄다 놓음 = 제자리 · 안 뒤집힘', a == a0, [a0, a])
                # 화면 끝 24px = 안 받음
                t('touchStart', 20, y)
                for v in (60, 110, 160): t('touchMove', 20 + v, y); p.wait_for_timeout(20)
                t('touchEnd'); p.wait_for_timeout(420); ok(T + '화면 끝에서 시작한 밀기 = 안 받음', see() == a0, see())
                # 민 뒤 쉬었다가 누름
                bad = []
                for i, (how, rest) in enumerate(((FLICK, 450), (FAR, 450), (LITTLE, 450), (FLICK, 600), (FAR, 600), (FLICK, 750), (LITTLE, 700), (FLICK, 900), (FAR, 900), (FLICK, 1100), (FLICK, 1500))):
                    a = see(); move(*how, sign=-1 if i % 4 == 3 else 1); p.wait_for_timeout(rest); b = see()
                    p.touchscreen.tap(x, y); p.wait_for_timeout(450); e = see()
                    if (a['w'] != b['w']) != (how is not LITTLE) or b['on'] or not e['on'] or e['w'] != b['w'] or b['x'] or b['g']: bad.append((i, rest, a, b, e))
                    if e['on']: p.touchscreen.tap(x, y); p.wait_for_timeout(450)   # 다시 앞면
                ok(T + '튕김 · 크게 · 조금 민 뒤 0.45~1.5초에 누름 = 늘 뒤집힘(11번)', not bad, bad[:3])
                # 뒷면에서 밀어도 다음 단어 · 앞면
                p.touchscreen.tap(x, y); p.wait_for_timeout(450); a = see(); move(*FLICK); p.wait_for_timeout(600); b = see()
                ok(T + '뒷면에서 튕겨도 다음 단어 · 앞면', a['on'] and b['w'] != a['w'] and not b['on'], [a, b])
                # 세로 = 쪽만 움직임(화면을 낮춰 카드가 다 안 들어오게)
                p.set_viewport_size({'width': w, 'height': 380}); p.wait_for_timeout(500); x2, y2, more = p.evaluate(MID); a = see(); t('touchStart', x2, y2)
                for v in (20, 50, 90, 130): p.wait_for_timeout(16); t('touchMove', x2, y2 - v)
                t('touchEnd'); p.wait_for_timeout(500); top = p.evaluate('() => document.scrollingElement.scrollTop')
                ok(T + '세로로 밀기 = 쪽이 움직이고 카드는 그대로', more < 20 or (top > 20 and see()['w'] == a['w'] and see()['x'] == 0), [more, top, see()])
                c.close()
        br.close()
    ok('쪽 오류 0', not err, err[:3])
    print('합계 %d · 통과 %d · 실패 %d' % (sum(N), N[0], N[1]))
    return 1 if N[1] else 0


if __name__ == '__main__':
    sys.exit(main())
