# -*- coding: utf-8 -*-
"""JN1 학생 앱 기능 시험(연습 서버 class-mock.js 만 · 운영 DB 안 씀 · 헤드리스 Chromium)
Usage:
  py -3 _check/class_jn_e2e.py [--shots <폴더>]

?jn=1 일지(일간 7일 · 3일 전 두 반 · 9일 전 결석 · 월간 · 성적) / ?jn=2 띠 / ?jn=3 둘 다 + 알림 넓힘
7절 = 2판(검수 S1~S5 · R2 · R3) — 1판 그림 견줌은 git 의 feb69ef:class-jr.js(없으면 그 항목만 건너뜀)
JN4(12-08): 폰도 두 단 680 을 폭에 맞춰 줄임 → S2(성적 폰 쌓기) · 1판 견줌 360 의 기대값을 바꿈(폭 맞춤 · 크게 보기 시험 = class_jn4_e2e.py)
--shots 를 주면 리포트 그림(360 · 1280 · 일간 · 월간 · 성적 · 결석)을 그 폴더에 찍음
"""
import argparse, copy, datetime, io, json, os, subprocess, sys, time

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import class_jn_delta_check as D   # noqa: E402

R = []


def ok(name, cond, info=''):
    R.append((bool(cond), name, info))
    print('%s %s%s' % ('통과' if cond else '실패', name, (' · ' + str(info)) if info not in ('', None) else ''))


def login(br, base, w, who, q, mock):
    return D.shoot(br, base, w, who, q, mock)


T_INFO = '''() => ({h: location.hash, cards: document.querySelectorAll('.jr-card').length, seg: document.querySelectorAll('.jr-seg button').length,
  days: document.querySelectorAll('.jr-days button').length, cn: [...document.querySelectorAll('.jr-cn')].map(e => e.innerText),
  sw: document.documentElement.scrollWidth, txt: (document.querySelector('#app') || document.body).innerText})'''

SMALL = '''() => { const out = []; const app = document.querySelector('#app') || document.body;
  const tw = document.createTreeWalker(app, NodeFilter.SHOW_TEXT); let n;
  while ((n = tw.nextNode())) { if (!n.nodeValue.trim()) continue; const e = n.parentElement; const r = e.getBoundingClientRect();
    if (!r.width || !r.height) continue; const c = getComputedStyle(e); if (c.visibility === 'hidden' || +c.opacity === 0) continue;
    const fs = parseFloat(c.fontSize), fw = +c.fontWeight || 400;
    if (fs < 12 || (fs <= 13 && fw < 600 && !e.closest('.jr-card'))) out.push(fs + '/' + fw + ' «' + n.nodeValue.trim().slice(0, 20) + '» ' + e.className); }
  return out; }'''

TAPS = '''(sel) => [...document.querySelectorAll(sel)].filter(e => e.getBoundingClientRect().width).map(e => {
  const r = e.getBoundingClientRect(); return [Math.round(r.width), Math.round(r.height), e.innerText.slice(0, 12)]; })
  .filter(x => x[0] < 44 || x[1] < 44)'''


FAKE_PWA = r'''(() => {
  const mm = window.matchMedia.bind(window);
  window.matchMedia = (q) => (/display-mode:\s*standalone/.test(String(q)) ? {matches: true, media: q, onchange: null, addListener() {}, removeListener() {}, addEventListener() {}, removeEventListener() {}, dispatchEvent() { return false; }} : mm(q));
  const N = function () {}; N.permission = '__PERM__'; N.requestPermission = () => Promise.resolve('__PERM__');
  try { Object.defineProperty(window, 'Notification', {value: N, configurable: true, writable: true}); } catch (e) {}
})();'''   # 홈 화면 앱 + 알림 되는 폰 흉내(2판 S4 · 검수 t5 와 같은 꼴)

MARK = '#v=00000000-0001-0000-0000-0000000000b1'
LEC_OPEN = "navigator.serviceWorker.dispatchEvent(new MessageEvent('message', {data: {type: 'lec-open', ids: ['00000000-0001-0000-0000-0000000000b2']}}))"
PRESSED = '''() => ({h: location.hash, seg: [...document.querySelectorAll('.jr-seg button[aria-pressed="true"]')].map(b => b.innerText.trim()),
  day: [...document.querySelectorAll('.jr-days button[aria-pressed="true"]')].map(b => b.getAttribute('data-dk')),
  txt: [...document.querySelectorAll('.jr-card')].map(e => e.innerText).join(' / ')})'''
# 리포트 카드 안 요소가 가장 가까운 테두리 상자(좌우 테두리 있는 것) 밖으로 나가는가 · 취약유형 막대 폭 · 쪽 넘침(그래프 상자 안 가로 밀기 · 넘침 숨긴 장식은 뺌)
BOX = '''() => { const card = document.querySelector('.jr-card'); if (!card) return null; const out = [];
  for (const e of card.querySelectorAll('*')) { if (e.closest('.jr-gx')) continue; const r = e.getBoundingClientRect(); if (!r.width || !r.height) continue;
    let a = e.parentElement, clip = false;
    while (a && a !== card) { const cs = getComputedStyle(a); if (cs.overflowX !== 'visible') clip = true; if (parseFloat(cs.borderLeftWidth) > 0 && parseFloat(cs.borderRightWidth) > 0) break; a = a.parentElement; }
    if (clip) continue; const ar = (a || card).getBoundingClientRect();
    if (r.right > ar.right + 0.5 || r.left < ar.left - 0.5) out.push((e.innerText || e.tagName).slice(0, 14) + ' ' + Math.round(Math.max(r.right - ar.right, ar.left - r.left))); }
  return {n: out.length, out: out.slice(0, 6), sc: Math.round(card.getBoundingClientRect().width / 680 * 1000) / 1000,
    sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth}; }'''


def seg(pg, lab):
    for b in pg.query_selector_all('.jr-seg button'):
        if b.inner_text().strip() == lab:
            b.click()
            pg.wait_for_timeout(1000)
            return True
    return False


def fulfill(src):
    return lambda r: r.fulfill(status=200, body=src, headers={'content-type': 'application/javascript; charset=utf-8', 'cache-control': 'no-store'})


def pick_day(pg, label):
    for b in pg.query_selector_all('.jr-days button'):
        if b.inner_text().replace('\n', ' ').startswith(label):
            b.click()
            pg.wait_for_timeout(900)
            return True
    return False


def calls(pg):
    return pg.evaluate("LecMock.jnCalls()")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--shots', default='')
    ap.add_argument('--engine', default='chromium')   # 12-21 «한 집»: 아이폰 쪽(webkit)도 같은 줄로
    o = ap.parse_args()
    from playwright.sync_api import sync_playwright
    port = D.free_port()
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(port), '--bind', '127.0.0.1', '-d', D.REPO],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.2)
    base = 'http://127.0.0.1:%d/' % port
    mock = D.novid_src(D.REPO)

    def shot(pg, nm):
        if o.shots:
            pg.screenshot(path=os.path.join(o.shots, nm + '.png'), full_page=True, animations='disabled')
    try:
        with sync_playwright() as pw:
            br = getattr(pw, o.engine).launch(args=D.FLAGS if o.engine == 'chromium' else [])
            try:
                # ── 1. 영상 없는 학생 · 일지 · 360
                c, pg, _, pr, errs, reqs = login(br, base, 360, 'novid', 'demo=1&fake=1&jn=1', mock)
                jt = pg.evaluate("[...document.querySelectorAll('.jrc')].map(e => e.innerText)")
                ok('영상 없음 360 · 요약 한 장 1 · 띠 · 한 줄 0', pr['jrc'] == 1 and pr['nts'] == 0 and pr['jrl'] == 0, pr)
                t0 = jt[0] if jt else ''
                # JN5(§8-263): 카드 = 썸네일 + «새 성장일지 · 12.6(일)» · 반 · 한마디 · «다음 수업 …까지» 과제 첫 줄 «외 2개»(옛 «선생님 한마디» · «외 1개» · «리포트 보기» 꼴은 없어짐)
                ok('요약 = 최근 일간 «○○이의 성장일지 · 12.6(일)»(12-09 이름 머리) · 반 · 한마디 · 다음 수업 과제 «외 2개»',
                   all(s in t0.replace('\n', '') for s in ('의 성장일지', '12.6(일)', '중1 C반', '다음 수업', '외 2개')) and '새 성장일지' not in t0, t0.replace('\n', ' / ')[:160])
                cl = pg.evaluate("(() => { const e = document.querySelector('.jrc-m'); if (!e) return null; const c = getComputedStyle(e); return [c.webkitLineClamp, e.getBoundingClientRect().height, parseFloat(c.lineHeight)]; })()")
                ok('한마디 세 줄로 자름', cl and str(cl[0]) == '3' and cl[1] <= cl[2] * 3 + 1, cl)   # JN5: 두 줄 → 세 줄(원장님 결론안 «최대 3줄»)
                k = calls(pg)
                ok('lec_feed_me 처음 1번 · after 없음 · n 6', len(k) == 1 and k[0]['after'] is None and k[0]['n'] == 6, k)
                ok('콘솔 오류 0 · class-jr.js = 썸네일 때문에 받음', not errs and any('class-jr.js' in u for u in reqs), errs[:3])   # JN5: 첫 화면 썸네일이 같은 부품으로 그려 목록에서도 받음(일지 없는 학생은 여전히 안 받음 = class_jn_delta_check)
                ok('요약 카드 아래 간격', pg.evaluate("(() => { const a = document.querySelector('.jrc'), b = a && a.nextElementSibling; return b ? Math.round(b.getBoundingClientRect().top - a.getBoundingClientRect().bottom) : -1; })()") >= 12)
                ok('요약 카드 누름 칸 ≥ 44', pg.evaluate("document.querySelector('.jrc').getBoundingClientRect().height") >= 44)
                shot(pg, 'list_360_novid')
                # ── 2. 리포트 화면
                pg.click('.jrc')
                pg.wait_for_timeout(1500)
                ti = pg.evaluate(T_INFO)
                ok('누르면 #j · 카드 1 · 일간/월간/성적 3 · 날짜 7', ti['h'] == '#j' and ti['cards'] == 1 and ti['seg'] == 3 and ti['days'] == 7, {k2: ti[k2] for k2 in ('h', 'cards', 'seg', 'days')})
                ok('360 가로 넘침 0', ti['sw'] <= 360, ti['sw'])
                sm = pg.evaluate(SMALL)
                ok('글 12px 미만 0 · 카드 밖(앱 부품) 13px 이하 가는 글 0', not sm, sm[:6])
                tp = pg.evaluate(TAPS, '.jr-seg button, .jr-days button, .jr-v, [data-act="list"], .back')
                ok('누름 칸 44 미만 0(구간 · 날짜 · 영상 · 목록)', not tp, tp[:6])
                ok('undefined · NaN · null 글 없음', not any(s in ti['txt'] for s in ('undefined', 'NaN', 'null')))
                shot(pg, 'jr_360_daily')
                # 두 반 날(12.5)
                pick_day(pg, '12.5')
                ti = pg.evaluate(T_INFO)
                ok('12.5 두 반 = 카드 2 · 반 이름표 2', ti['cards'] == 2 and len(ti['cn']) == 2, ti['cn'])
                # 결석 날(11.29)
                pick_day(pg, '11.29')
                ti = pg.evaluate(T_INFO)
                ok('결석 날 11.29 카드 1 · «결석» · 과제 보임 · 빈 값 깨짐 없음',
                   ti['cards'] == 1 and '결석' in ti['txt'] and '다음 수업 과제' in ti['txt'] and not any(s in ti['txt'] for s in ('undefined', 'NaN')), ti['cards'])
                shot(pg, 'jr_360_absent')
                # 결석 + 빈 값(한마디 · 적립 · 과제 비움)
                pg.evaluate("LecMock.jnTouch({kind:'d', dk:'2026-11-29'}, {body:{comment:'', mileageTotal:'', mileageDelta:'', prepLines:[], lessonLines:[], teacherSign:''}})")
                pg.evaluate("window.__jnK = LecMock.jnCalls().length")
                pg.evaluate("location.hash = '#v=00000000-0001-0000-0000-000000000000'")
                pg.wait_for_timeout(1800)
                if not pg.evaluate("location.hash") == '#j':
                    pg.wait_for_timeout(800)
                k = calls(pg)
                ok('알림(일지) 주소 → #j · 바로 부름(p_after 있음)', pg.evaluate("location.hash") == '#j' and len(k) >= 2 and k[-1]['after'], k[-1:] if k else k)
                pick_day(pg, '11.29')
                ti = pg.evaluate(T_INFO)
                ok('결석 + 빈 값 = 깨짐 없음(undefined · NaN 0)', ti['cards'] == 1 and not any(s in ti['txt'] for s in ('undefined', 'NaN')), ti['cards'])
                shot(pg, 'jr_360_absent_empty')
                # 7번째 날(11.24) = 본문이 처음 6일 밖 → p_pick
                n0 = len(calls(pg))
                pick_day(pg, '11.24')
                pg.wait_for_timeout(600)
                k = calls(pg)[n0:]
                ti = pg.evaluate(T_INFO)
                ok('11.24 = p_pick 로 한 장 받아 그림', any(x['pick'] for x in k) and ti['cards'] == 1, k)
                # 월간 · 성적
                for lab, nm in (('월간', 'monthly'), ('성적', 'exam')):
                    for b in pg.query_selector_all('.jr-seg button'):
                        if b.inner_text().strip() == lab:
                            b.click()
                    pg.wait_for_timeout(1200)
                    ti = pg.evaluate(T_INFO)
                    ok('%s 카드 1 · 넘침 0' % lab, ti['cards'] == 1 and ti['sw'] <= 360, (ti['cards'], ti['sw']))
                    shot(pg, 'jr_360_' + nm)
                # 뒤로
                for _ in range(3):   # 알림 주소(#v=…0001 → #j 바꿔치기)가 #j 를 한 칸 더 남김
                    if pg.evaluate("location.hash") != '#j':
                        break
                    pg.evaluate("history.back()")
                    pg.wait_for_timeout(1200)
                ok('뒤로 = 목록 · 요약 카드 그대로', pg.evaluate("location.hash") in ('', '#') and pg.evaluate("document.querySelectorAll('.jrc').length") == 1, pg.evaluate("location.hash"))
                # 나쁜 값(12-23: up 이 12-07 로 굳어 연습 서버가 안 내주던 것 = 빈 확인 → up = 지금 · 카드와 일지 화면에 정말 뜬 것을 먼저 보고 태그를 셈 · 이름 칸도)
                pg.evaluate("""(() => { const t = new Date(Date.now() + 60000).toISOString(); LecMock.jn({j:[{kind:'d', cls:'c-none', cn:'<img src=x onerror="window.__xss=1">반', dk:'2026-12-07', v:1, at:t, up:t,
                  body:{comment:'<b>굵게</b><script>window.__xss=2</script>', prepLines:[{t:'<img src=y onerror="window.__xss=3">'}], date:'<i>x</i>', className:'<svg onload="window.__xss=4">', studentTitle:'<img src=z onerror="window.__xss=5">'}}]}); })()""")
                pg.evaluate("location.hash = '#v=00000000-0001-0000-0000-000000000001'")
                pg.wait_for_timeout(2500)
                x = pg.evaluate("[window.__xss || 0, document.querySelectorAll('.jr-hd img, .jr-hd script, .jr-card script, .jr-card [onerror], .jr-card [onload]').length, (document.querySelector('.jr-ttl') || {}).textContent || '', (document.querySelector('.jr-card') || {}).innerText || '']")
                ok('나쁜 값 · 일지 화면 = 정말 떴고 글로만 보임(제목 · 한마디)', x[0] == 0 and x[1] == 0 and x[2].startswith('<img src=z') and '<b>굵게</b>' in x[3], [x[0], x[1], x[2][:40], x[3][:80]])
                pg.evaluate("history.back()")
                pg.wait_for_timeout(1200)
                x = pg.evaluate("[window.__xss || 0, document.querySelectorAll('.jrc-x img, .jrc-x b, .jrc-x svg[onload], .jrc-x script, .jrc-x i:not(.jrc-o)').length, (document.querySelector('.jrc-x') || {}).textContent || '']")
                ok('나쁜 값 = 글로만 보임(실행 0 · 태그 0)', x[0] == 0 and x[1] == 0 and '<img src=z' in x[2], [x[0], x[1], x[2][:120]])
                c.close()

                # ── 3. 1280 리포트
                c, pg, _, pr, errs, reqs = login(br, base, 1280, 'novid', 'demo=1&fake=1&jn=1', mock)
                shot(pg, 'list_1280_novid')
                pg.click('.jrc')
                pg.wait_for_timeout(1500)
                wv = pg.evaluate("(() => { const e = document.querySelector('.jr-card'); return e ? Math.round(e.getBoundingClientRect().width) : 0; })()")
                ok('1280 리포트 카드 폭 ≤ 680', 0 < wv <= 680, wv)
                shot(pg, 'jr_1280_daily')
                for lab, nm in (('월간', 'monthly'), ('성적', 'exam')):
                    for b in pg.query_selector_all('.jr-seg button'):
                        if b.inner_text().strip() == lab:
                            b.click()
                    pg.wait_for_timeout(1200)
                    shot(pg, 'jr_1280_' + nm)
                for b in pg.query_selector_all('.jr-seg button'):
                    if b.inner_text().strip() == '일간':
                        b.click()
                pg.wait_for_timeout(900)
                pick_day(pg, '11.29')
                shot(pg, 'jr_1280_absent')
                ok('1280 콘솔 오류 0', not errs, errs[:3])
                c.close()

                # ── 4. 영상 있는 학생 · ?jn=3(띠 + 일지 + 알림 넓힘)
                c, pg, _, pr, errs, reqs = login(br, base, 360, 'main', 'demo=1&fake=1&jn=3', None)
                nt = pg.evaluate("[...document.querySelectorAll('.nts')].filter(e => e.getClientRects().length).map(e => e.innerText)")
                ok('영상 있음 = 한 줄 0 · 요약 카드 1', pr['jrl'] == 0 and pr['jrc'] == 1, pr)   # JN5: 영상 있는 반도 맨 위 썸네일 카드(아래 한 줄 없앰)
                ok('띠 1 · «외 4건»(나흘째 휴원은 안 셈)', len(nt) == 1 and '외 4건' in nt[0], nt)
                pg.click('.nts-h')   # 12-22 A8-5: 띠를 누르면 나머지가 펼쳐지고 다시 누르면 접힘
                pg.wait_for_timeout(300)
                nx = pg.evaluate("[[...document.querySelectorAll('.nts')].filter(e => e.getClientRects().length).length, document.querySelector('.nts-h').getAttribute('aria-expanded'), document.querySelector('.nts-h').innerText.indexOf('외 ')]")
                pg.click('.nts-h')
                pg.wait_for_timeout(300)
                nc = pg.evaluate("[[...document.querySelectorAll('.nts')].filter(e => e.getClientRects().length).length, document.querySelector('.nts-h').getAttribute('aria-expanded')]")
                ok('띠 누르면 다섯 줄 · «외 n건» 없어짐 · 다시 누르면 한 줄', nx == [5, 'true', -1] and nc == [1, 'false'], (nx, nc))
                shot(pg, 'list_360_video')
                al = pg.evaluate("(document.body.innerText.match(/새 [^\\n]*알림[^\\n]*/g) || []).slice(0, 4)")
                ok('알림 안내 글 = 영상 · 일지(_VJ) 꼴', not any(s == '새 영상 알림' for s in al), al)
                pg.click('.jrc')   # JN5: 한 줄(.jrl) 없음 → 카드
                pg.wait_for_timeout(1500)
                ti = pg.evaluate(T_INFO)
                ok('카드 누르면 #j · 카드 1', ti['h'] == '#j' and ti['cards'] == 1, ti['h'])
                ok('영상 학생 콘솔 오류 0', not errs, errs[:3])
                c.close()

                # ── 5. 띠만(?jn=2) · 영상 없는 학생
                c, pg, _, pr, errs, reqs = login(br, base, 360, 'novid', 'demo=1&fake=1&jn=2', mock)
                nt = pg.evaluate("[...document.querySelectorAll('.nts')].filter(e => e.getClientRects().length).map(e => e.innerText)")
                ok('jn=2 띠 1 · 요약 0 · 닫기 단추 없음', len(nt) == 1 and pr['jrc'] == 0 and not pg.query_selector('.nts button'), nt)
                ok('jn=2 띠 = «외 4건» · 오늘 수업 시간 바뀜', bool(nt) and '외 4건' in nt[0] and '19:00~21:00' in nt[0], nt)
                c.close()

                # ── 5b. 서버 속 오류 빈 답(now = p_after) = 가진 일지 · 날 띠를 지우지 않음 · 일꾼 lec-open(일지 id) → #j
                c, pg, _, pr, errs, reqs = login(br, base, 360, 'novid', 'demo=1&fake=1&jn=3', mock)
                pg.evaluate("LecMock.jnErr(true)")
                n0 = len(calls(pg))
                pg.evaluate("navigator.serviceWorker.dispatchEvent(new MessageEvent('message', {data: {type: 'lec-open', ids: ['00000000-0001-0000-0000-0000000000a1']}}))")
                pg.wait_for_timeout(2000)
                k = calls(pg)[n0:]
                ti = pg.evaluate(T_INFO)
                ok('일꾼 lec-open(일지 id) → #j · 바로 부름', ti['h'] == '#j' and len(k) == 1 and k[0]['after'], (ti['h'], k))
                ok('속 오류 빈 답 뒤에도 리포트 · 날 7 그대로', ti['cards'] == 1 and ti['days'] == 7, (ti['cards'], ti['days']))
                pg.evaluate("history.back()")
                pg.wait_for_timeout(1200)
                ok('속 오류 빈 답 뒤 목록 요약 · 띠 그대로', pg.evaluate("[document.querySelectorAll('.jrc').length, [...document.querySelectorAll('.nts')].filter(e => e.getClientRects().length).length]") == [1, 1])
                alc = pg.evaluate("(document.body.innerText.match(/새 [^\\n]*(알림|알려)[^\\n]*/g) || []).slice(0, 4)")
                print('   (참고) jn=3 영상 없는 반 알림 글:', alc)
                c.close()

                # ── 6. 다른 학생으로 바꿔 들어오면 앞 학생 일지가 안 비침
                c, pg, _, pr, errs, reqs = login(br, base, 360, 'novid', 'demo=1&fake=1&jn=1', mock)
                pg.evaluate("LecMock.jn({j:[], c:[]})")
                pg.evaluate("(() => { const b = [...document.querySelectorAll('[data-act=me]')].find(e => e.getBoundingClientRect().width > 0) || document.querySelector('[data-act=me]'); if (b) b.click(); })()")
                pg.wait_for_timeout(900)
                lo = pg.query_selector('[data-act="logout"]')
                seen = -1
                if lo:
                    lo = lo if lo.is_visible() else None
                if lo:
                    pg.evaluate("window.confirm = () => true")
                    lo.click()   # 12-22 A8-8: 나가기 = 두 번 눌러야 나감(시계가 멈춘 시험이라 1초 넘김)
                    c.clock.set_fixed_time(D.FIXED + datetime.timedelta(seconds=1))
                    pg.wait_for_timeout(100)
                    lo.click()
                    pg.wait_for_timeout(1200)
                    if pg.query_selector('#lgName'):
                        pg.click('button.dchip[data-n="최새봄"]')
                        pg.wait_for_timeout(100)
                        pg.evaluate("window.__seen = 0; window.__mo = new MutationObserver(() => { if (document.querySelector('.jrc,.jrl')) window.__seen = 1; }); __mo.observe(document.body, {subtree:true, childList:true});")
                        pg.click('#lgBtn')
                        pg.wait_for_timeout(3500)
                        seen = pg.evaluate("window.__seen")
                ok('나가고 다른 학생 = 앞 학생 일지 한 번도 안 보임', seen == 0, '로그아웃 단추 없음' if seen == -1 else seen)
                c.close()

                # ══ 7. 2판(검수 jn1_review-s.md) ══
                F0 = D.FIXED

                def clk(c_, mins):
                    c_.clock.set_fixed_time(F0 + datetime.timedelta(minutes=mins))

                def pv(p):
                    return {k2: p[k2] for k2 in ('h', 'seg', 'day')}
                # ── S1 알림을 누르면 새로 온 일지(앱이 열려 있음)
                c, pg, _, pr, errs, reqs = login(br, base, 360, 'novid', 'demo=1&fake=1&jn=1&t=1', mock)
                rows = pg.evaluate("LecMock.jnRows()")
                clk(c, 2)
                pg.evaluate("LecMock.jnAdd({kind:'d', dk:'2026-12-08', fix:{comment:'새로 온 한마디 1'}})")
                pg.evaluate(LEC_OPEN)
                pg.wait_for_timeout(1800)
                p = pg.evaluate(PRESSED)
                ok('S1 목록에서 알림 → #j · 새로 온 날 12.8 · 그 한마디', p['h'] == '#j' and p['day'] == ['2026-12-08'] and '새로 온 한마디 1' in p['txt'], pv(p))
                pick_day(pg, '11.29')
                clk(c, 4)
                pg.evaluate("LecMock.jnAdd({kind:'m', dk:'2026-12'})")
                pg.evaluate(LEC_OPEN)
                pg.wait_for_timeout(1800)
                p = pg.evaluate(PRESSED)
                ok('S1 #j 지난 날(11.29) 보던 중 새 월간 알림 → 월간 · 12월(알림이 가리킨 종류)', p['seg'] == ['월간'] and p['day'] == ['2026-12'], pv(p))
                # 늦은 답(1.5초) 사이에 학생이 날을 고름 = 답이 와도 고른 날 그대로
                pg.evaluate("window.__lecSlow = {lec_feed_me: 1500}")
                clk(c, 6)
                pg.evaluate("LecMock.jnAdd({kind:'d', dk:'2026-12-07', fix:{comment:'늦은 답 한마디'}})")
                pg.evaluate(LEC_OPEN)
                pg.wait_for_timeout(250)
                seg(pg, '일간')
                pick_day(pg, '11.29')
                pg.wait_for_timeout(3600)
                p = pg.evaluate(PRESSED)
                ok('S1 늦은 답 사이에 학생이 일간 · 11.29 를 누름 → 답 뒤에도 그대로', p['seg'] == ['일간'] and p['day'] == ['2026-11-29'], pv(p))
                pg.evaluate("window.__lecSlow = null")
                # R3 내용이 그대로인 답 = 다시 안 그림(받은 때 now 만 바뀜) / 내용이 바뀐 답 = 다시 그림(서버가 body 를 보내는 앞 6날 가운데 12.6)
                pick_day(pg, '12.6')
                pg.evaluate("document.querySelector('.jr-card').__mk = 7")
                clk(c, 20)
                pg.evaluate("__jnFeed()")
                pg.wait_for_timeout(1200)
                k = calls(pg)
                ok('R3 내용 그대로인 답(now 만 다름) = 카드를 다시 만들지 않음', pg.evaluate("document.querySelector('.jr-card').__mk") == 7 and k[-1]['after'], k[-1:])
                clk(c, 22)
                pg.evaluate("LecMock.jnTouch({kind:'d', dk:'2026-12-06'}, {body:{comment:'고친 한마디'}})")
                pg.evaluate("__jnFeed()")
                pg.wait_for_timeout(1500)
                ok('R3 내용이 바뀐 답 = 다시 그림 · 고른 날 그대로', pg.evaluate("document.querySelector('.jr-card').__mk") is None and pg.evaluate(PRESSED)['day'] == ['2026-12-06']
                   and '고친 한마디' in pg.evaluate(PRESSED)['txt'], pv(pg.evaluate(PRESSED)))
                ok('S1 · R3 콘솔 오류 0', not errs, errs[:3])
                c.close()
                # 식은 시작(앱이 꺼져 있던 폰 · 보관에 옛 것) + 표식 주소 + 답이 1.5초 늦음(곁 기다림 0.6초보다 늦음)
                rows_a = [r for r in rows if not (r['kind'] == 'd' and r['dk'] == '2026-12-08')]
                mock_a = mock + '\n;window.LecMock.jn(' + json.dumps({'j': rows_a}, ensure_ascii=False) + ');\n'
                nd = copy.deepcopy(max((r for r in rows_a if r['kind'] == 'd'), key=lambda r: r['dk']))
                nd['dk'] = '2026-12-08'
                nd['body']['comment'] = '새로 온 한마디 2'
                nd['up'] = nd['at'] = '2026-12-08T10:24:00.000000+00:00'
                mock_b = mock + '\n;window.LecMock.jn(' + json.dumps({'j': rows_a + [nd]}, ensure_ascii=False) + ');\n'
                c, pg, _, pr, errs, reqs = login(br, base, 360, 'novid', 'demo=1&fake=1&t=1', mock_a)
                c.route('**/class-mock.js*', fulfill(mock_b))
                c.add_init_script("window.__lecSlow = {lec_feed_me: 1500}")
                clk(c, 5)
                pg.goto('about:blank')
                pg.goto(base + 'class.html?demo=1&fake=1&t=1' + MARK, wait_until='load')
                pg.wait_for_timeout(1100)
                p1 = pg.evaluate(PRESSED)
                pg.wait_for_timeout(3200)
                p2 = pg.evaluate(PRESSED)
                ok('S1 식은 시작 · 답 늦음 → 먼저 보관(%s) → 답 뒤 새 날 12.8 · 그 한마디' % (p1['day'],),
                   p2['h'] == '#j' and p2['day'] == ['2026-12-08'] and '새로 온 한마디 2' in p2['txt'], {'앞': pv(p1), '뒤': pv(p2)})
                ok('S1 식은 시작 콘솔 오류 0', not errs, errs[:3])
                c.close()

                # ── S2 · R2 성적 일지 폰 쌓기 · 긴 낱말
                c, pg, _, pr, errs, reqs = login(br, base, 360, 'novid', 'demo=1&fake=1&jn=1&t=1', mock)
                pg.click('.jrc')
                pg.wait_for_timeout(1500)
                seg(pg, '성적')
                for w in (360, 390, 412):
                    pg.set_viewport_size({'width': w, 'height': 780})
                    pg.wait_for_timeout(400)
                    m = pg.evaluate(BOX)
                    # JN4(12-08): 폰도 두 단 680 그대로 · 폭에 맞춰 줄임(옛 기대 = 한 단 · 취약유형 막대 ≥ 폭-160 은 폰 한 단을 전제로 한 줄이라 바꿈)
                    ok('S2 성적 %d · 두 단 그대로 폭 맞춤(배율 %s < 1) · 상자 밖 0 · 쪽 넘침 0' % (w, m['sc']),
                       m['sc'] < 1 and m['n'] == 0 and m['sw'] <= m['cw'], m)
                    if w == 360:
                        shot(pg, 'jr2_360_exam')
                pg.set_viewport_size({'width': 360, 'height': 780})
                seg(pg, '일간')
                clk(c, 3)
                pg.evaluate("LecMock.jnTouch({kind:'d', dk:'2026-12-06'}, {body:{prepLines:[{t:'%s'}], lessonLines:['%s']}})" % ('A' * 87, 'https://example.com/' + 'b' * 70))
                pg.evaluate("__jnFeed()")
                pg.wait_for_timeout(1500)
                m = pg.evaluate(BOX)
                ok('R2 끊을 곳 없는 긴 낱말(87자 · 주소 90자) 360 쪽 넘침 0 · 상자 밖 0', m['sw'] <= m['cw'] and m['n'] == 0 and 'A' * 20 in pg.evaluate("document.querySelector('.jr-card').innerText"), m)
                shot(pg, 'jr2_360_longword')
                ok('S2 · R2 콘솔 오류 0', not errs, errs[:3])
                c.close()
                # 1판(feb69ef) class-jr.js 와 그림 견줌: 1280 = 일간 · 월간 · 성적 모두 같음 / 360 = 일간 · 월간 같음 · 성적만 다름(쌓음)
                try:
                    old_jr = subprocess.check_output(['git', '-C', D.REPO, 'show', 'feb69ef:class-jr.js']).decode('utf-8')
                except Exception as e_:
                    old_jr = None
                    print('   (건너뜀) 1판 class-jr.js 를 못 읽음:', e_)
                if old_jr:
                    for w in (1280, 360):
                        pics = {}
                        for side in ('old', 'new'):
                            c, pg, _, pr, errs, reqs = login(br, base, w, 'novid', 'demo=1&fake=1&jn=1', mock)
                            if side == 'old':
                                c.route('**/class-jr.js*', fulfill(old_jr))
                                # JN5(§8-263): 목록 썸네일이 class-jr.js 를 먼저 받으므로, 1판으로 바꿔 끼운 뒤 다시 열어야 1판이 쓰인다
                                pg.reload()
                                pg.wait_for_selector('.jrc', timeout=15000)
                                pg.wait_for_timeout(600)
                            pg.click('.jrc')
                            pg.wait_for_timeout(1500)
                            for lab in ('일간', '월간', '성적'):
                                seg(pg, lab)
                                pg.wait_for_timeout(300)
                                pics[(side, lab)] = pg.query_selector('.jr-card').screenshot(animations='disabled')
                            c.close()
                        for lab in ('일간', '월간', '성적'):
                            same, why = D.same_png(pics[('old', lab)], pics[('new', lab)])
                            want = w != 360   # JN4(12-08): 360 = 두 단 폭 맞춤이라 1판(한 단)과 셋 다 다름 · 1280 = 셋 다 같음
                            ok('1판과 견줌 %d %s = %s' % (w, lab, '같음' if want else '다름(폰 = 두 단 폭 맞춤)'), same == want, why)

                # ── S3 앞당긴 옮김도 띠
                for nm, ev, want in (('앞당김 +5→+1 · +7→+3', [{'k': 'move', 'dk': '2026-12-13', 'to': '2026-12-09', 'cls': 'c-none', 'cn': '중1 C반', 'st': '19:00', 'en': '21:00', 'why': ''},
                                                              {'k': 'move', 'dk': '2026-12-15', 'to': '2026-12-11', 'cls': 'c-none', 'cn': '중1 C반', 'st': '', 'en': '', 'why': ''}], '외 1건'),
                                     ('앞당김 +9→+5(창 밖)', [{'k': 'move', 'dk': '2026-12-17', 'to': '2026-12-13', 'cls': 'c-none', 'cn': '중1 C반', 'st': '', 'en': '', 'why': ''}], None),
                                     ('뒤로 +1→+6(1판과 같음)', [{'k': 'move', 'dk': '2026-12-09', 'to': '2026-12-14', 'cls': 'c-none', 'cn': '중1 C반', 'st': '', 'en': '', 'why': ''}], '12.9')):
                    c, pg, _, pr, errs, reqs = login(br, base, 360, 'novid', 'demo=1&fake=1', mock + '\n;window.LecMock.jn(' + json.dumps({'c': ev}, ensure_ascii=False) + ');\n')
                    nt = pg.evaluate("[...document.querySelectorAll('.nts')].filter(e => e.getClientRects().length).map(e => e.innerText.replace(/\\n/g, ' / '))")
                    ok('S3 띠 · %s → %s' % (nm, '보임' if want else '안 보임'), (len(nt) == 1 and want in nt[0]) if want else not nt, nt)
                    c.close()

                # ── S4 알림 단계 · 켜는 법 글(news 참) — news 거짓은 바탕과 그림 같음(class_jn_delta_check.py 의 알림 흉내 칸)
                for who, q, perm, want in (('novid', 'jn=3', 'default', ('새 성장일지가 올라오면 바로 알려 드려요', '오늘 일지가 도착했어요')),
                                           ('main', 'jn=3', 'default', ('새 영상 · 일지가 올라오면 바로 알려 드려요', '새 수업 영상이 올라왔어요')),
                                           ('novid', 'jn=1', 'default', None),
                                           ('novid', 'jn=3', 'denied', ('새 일지 알림 켜는 법',))):
                    c, pg, _, pr, errs, reqs = D.shoot(br, base, 360, who, 'demo=1&fake=1&push=on&' + q, mock if who == 'novid' else None, init=FAKE_PWA.replace('__PERM__', perm))
                    tx = pg.evaluate("(document.querySelector('#app') || document.body).innerText")
                    tag = '%s · %s · 알림 %s' % ('영상 없는 반' if who == 'novid' else '영상 있는 반', q, perm)
                    if want is None:
                        ok('S4 %s(news 거짓) = 알림 단계 없음 · «새 영상» 글 없음' % tag, not pg.query_selector('.alT') and '새 영상' not in tx, tx[:80].replace('\n', ' / '))
                    elif perm == 'denied':
                        ok('S4 %s = «%s»' % (tag, want[0]), want[0] in tx and '새 영상 알림 켜는 법' not in tx, tx[:120].replace('\n', ' / '))
                    else:
                        st = pg.evaluate("[(document.querySelector('.alT') || {}).innerText || '', (document.querySelector('.nt-b') || {}).innerText || '', (document.querySelector('.nt-t') || {}).innerText || '']")
                        ok('S4 %s = 단계 «%s» · 그림 «%s»' % (tag, want[0], want[1]), st[0] == want[0] and st[1] == want[1], st)
                        if who == 'novid':
                            shot(pg, 'al2_360_novid_news')
                    ok('S4 %s 콘솔 오류 0' % tag, not errs, errs[:3])
                    c.close()

                # ── S5 · R1 · R5 오래 쓴 폰(보관에 옛 껍데기 · 지운 성적 · 옛 반)
                rows_c = [r for r in rows if r['cls'] == rows[0]['cls'] and not (r['kind'] == 'd' and r['dk'] in ('2026-12-07', '2026-12-08')) and not (r['kind'] == 'm' and r['dk'] == '2026-12')]
                mock_c = mock + '\n;window.LecMock.jn(' + json.dumps({'j': rows_c}, ensure_ascii=False) + ');\n'
                c, pg, _, pr, errs, reqs = login(br, base, 360, 'novid', 'demo=1&fake=1&t=1', mock_c)
                h0 = pg.evaluate("((document.querySelector('.jrc-t, .jrc-d') || {}).innerText || '').replace(/\\n/g, '').replace(/^.*·\\s*/, '')")   # JN5: 새 · 읽은 모양 둘 다 날짜 꼴만
                cn0 = pg.evaluate("document.querySelectorAll('.jrc-c').length")
                # 보관에 껍데기 400개(옛 반 c-old · 60날 밖) + 서버에서 지운 성적(x) 를 남겨 둠 → 서버에서 성적을 지움 → 다시 엶
                st = pg.evaluate('''() => { const o = JSON.parse(localStorage.getItem('lec-feed0')); const j = o.f.j; const d0 = Date.UTC(2025, 0, 1);
                  for (let i = 0; i < 400; i++) { const dk = new Date(d0 + i * 86400000).toISOString().slice(0, 10);
                    j['d|c-old-class-id-0000|' + dk] = {kind: 'd', cls: 'c-old-class-id-0000', cn: '옛 반 이름', dk: dk, v: 1, at: '2025-01-01T09:00:00.000000+00:00', up: '2025-01-01T09:00:00.000000+00:00'}; }
                  localStorage.setItem('lec-feed0', JSON.stringify(o)); return [JSON.stringify(o).length, Object.keys(j).length]; }''')
                mock_d = mock + '\n;window.LecMock.jn(' + json.dumps({'j': [r for r in rows_c if r['kind'] != 'x']}, ensure_ascii=False) + ');\n'
                c.route('**/class-mock.js*', fulfill(mock_d))
                clk(c, 5)
                pg.goto('about:blank')
                pg.goto(base + 'class.html?demo=1&fake=1&t=1', wait_until='load')
                pg.wait_for_timeout(3200)
                h1 = pg.evaluate("((document.querySelector('.jrc-t, .jrc-d') || {}).innerText || '').replace(/\\n/g, '').replace(/^.*·\\s*/, '')")   # JN5: 새 · 읽은 모양 둘 다 날짜 꼴만
                cn1 = pg.evaluate("document.querySelectorAll('.jrc-c').length")
                sv = pg.evaluate("(() => { const s = localStorage.getItem('lec-feed0') || ''; const o = JSON.parse(s || 'null'); return o ? [s.length, Object.keys(o.f.j).length, Object.keys(o.f.j).filter(k => k.indexOf('c-old') >= 0).length, 'x' in o.f.j] : null; })()")
                ok('S5 보관 %d자 · 열쇠 %d → 다시 연 뒤 %s(옛 껍데기 0 · 60KB 아래)' % (st[0], st[1], sv), sv and sv[2] == 0 and sv[0] < 60000, sv)
                ok('S5 목록 한 장 = 그대로 가장 최근 일간(«%s» → «%s»)' % (h0, h1), h1 == h0 and '성적' not in h1, (h0, h1))
                ok('R5 옛 반 껍데기가 있어도 반 이름 안 붙음(%d → %d)' % (cn0, cn1), cn1 == 0, cn1)
                if pg.query_selector('.jrc'):   # 1판처럼 목록 한 장이 비면 R1 은 실패로만 적고 이어 감
                    pg.click('.jrc')
                pg.wait_for_timeout(1500)
                ti = pg.evaluate(T_INFO)
                ok('R1 서버에서 지운 성적 = 보관 · 가름에서 빠짐(%d 가름)' % ti['seg'], ti['seg'] == 2 and '성적' not in [b.inner_text().strip() for b in pg.query_selector_all('.jr-seg button')] and not sv[3], ti['seg'])
                # 보관이 60KB 를 넘는 큰 일지(한마디 1.2만 자 × 6날) = 보관 사본에서만 body 를 뺌 · 메모리의 최근 날은 그대로(p_pick 없이 그림)
                big = '가' * 12000
                for dk in [r['dk'] for r in rows_c if r['kind'] == 'd'][:6]:
                    pg.evaluate("LecMock.jnTouch({kind:'d', dk:'%s'}, {body:{comment:'%s'}})" % (dk, big))
                clk(c, 9)
                n0 = len(calls(pg))
                pg.evaluate("__jnFeed()")
                pg.wait_for_timeout(1500)
                sv = pg.evaluate("(() => { const s = localStorage.getItem('lec-feed0') || ''; const o = JSON.parse(s || 'null'); return o ? [s.length, Object.values(o.f.j).filter(x => x.body).length] : null; })()")
                d6 = [r['dk'] for r in rows_c if r['kind'] == 'd'][:6]
                for dk in d6[1:]:
                    pick_day(pg, '%d.%d' % (int(dk[5:7]), int(dk[8:10])))
                k = calls(pg)[n0:]
                ok('S5 큰 일지: 보관 %s자(60KB 아래 · body %s개) · 메모리 6날은 p_pick 없이 그림(%d번)' % (sv[0] if sv else '?', sv[1] if sv else '?', len([x for x in k if x['pick']])),
                   sv and sv[0] <= 60000 and not any(x['pick'] for x in k) and pg.evaluate(T_INFO)['cards'] >= 1, k)
                pg.evaluate("history.back()")
                pg.wait_for_timeout(1200)
                h2 = pg.evaluate("((document.querySelector('.jrc-t, .jrc-d') || {}).innerText || '').replace(/\\n/g, '').replace(/^.*·\\s*/, '')")   # JN5: 새 · 읽은 모양 둘 다 날짜 꼴만
                ok('S5 큰 일지 뒤에도 목록 한 장 = 가장 최근 일간(«%s»)' % h2, h2 == h0, h2)
                ok('S5 · R1 · R5 콘솔 오류 0', not errs, errs[:3])
                c.close()

            finally:
                br.close()
    finally:
        srv.terminate()
    bad = sum(1 for r in R if not r[0])
    print('합계 %d · 통과 %d · 실패 %d' % (len(R), len(R) - bad, bad))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
