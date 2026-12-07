# -*- coding: utf-8 -*-
"""JN1 학생 앱 기능 시험(연습 서버 class-mock.js 만 · 운영 DB 안 씀 · 헤드리스 Chromium)
Usage:
  py -3 _check/class_jn_e2e.py [--shots <폴더>]

?jn=1 일지(일간 7일 · 3일 전 두 반 · 9일 전 결석 · 월간 · 성적) / ?jn=2 띠 / ?jn=3 둘 다 + 알림 넓힘
--shots 를 주면 리포트 그림(360 · 1280 · 일간 · 월간 · 성적 · 결석)을 그 폴더에 찍음
"""
import argparse, io, os, subprocess, sys, time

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
            br = pw.chromium.launch(args=D.FLAGS)
            try:
                # ── 1. 영상 없는 학생 · 일지 · 360
                c, pg, _, pr, errs, reqs = login(br, base, 360, 'novid', 'demo=1&fake=1&jn=1', mock)
                jt = pg.evaluate("[...document.querySelectorAll('.jrc')].map(e => e.innerText)")
                ok('영상 없음 360 · 요약 한 장 1 · 띠 · 한 줄 0', pr['jrc'] == 1 and pr['nts'] == 0 and pr['jrl'] == 0, pr)
                t0 = jt[0] if jt else ''
                ok('요약 = 최근 일간 «성장일지 · 12.6(일)» · 반 · 한마디 · 과제 · «외 1개» · 리포트 보기',
                   all(s in t0 for s in ('성장일지 · 12.6(일)', '중1 C반', '선생님 한마디', '다음 수업 과제', '외 1개', '리포트 보기')), t0.replace('\n', ' / ')[:160])
                cl = pg.evaluate("(() => { const e = document.querySelector('.jrc-m'); if (!e) return null; const c = getComputedStyle(e); return [c.webkitLineClamp, e.getBoundingClientRect().height, parseFloat(c.lineHeight)]; })()")
                ok('한마디 두 줄로 자름', cl and str(cl[0]) == '2' and cl[1] <= cl[2] * 2 + 1, cl)
                k = calls(pg)
                ok('lec_feed_me 처음 1번 · after 없음 · n 6', len(k) == 1 and k[0]['after'] is None and k[0]['n'] == 6, k)
                ok('콘솔 오류 0 · class-jr.js 아직 안 받음', not errs and not any('class-jr.js' in u for u in reqs), errs[:3])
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
                # 나쁜 값
                pg.evaluate("""LecMock.jn({j:[{kind:'d', cls:'c-none', cn:'<img src=x onerror="window.__xss=1">반', dk:'2026-12-07', v:1, at:'2026-12-07T12:00:00+00:00', up:'2026-12-07T12:00:00+00:00',
                  body:{comment:'<b>굵게</b><script>window.__xss=2</script>', prepLines:[{t:'<img src=y onerror="window.__xss=3">'}], date:'<i>x</i>', className:'<svg onload="window.__xss=4">'}}]})""")
                pg.evaluate("location.hash = '#v=00000000-0001-0000-0000-000000000001'")
                pg.wait_for_timeout(2500)
                pg.evaluate("history.back()")
                pg.wait_for_timeout(1200)
                x = pg.evaluate("[window.__xss || 0, document.querySelectorAll('.jrc img, .jrc b, .jrc svg[onload], .jrc script, .jrc i').length, (document.querySelector('.jrc') || {}).innerText || '']")
                ok('나쁜 값 = 글로만 보임(실행 0 · 태그 0)', x[0] == 0 and x[1] == 0, x[:2])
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
                nt = pg.evaluate("[...document.querySelectorAll('.nts')].map(e => e.innerText)")
                ok('영상 있음 = 한 줄 1 · 요약 카드 0', pr['jrl'] == 1 and pr['jrc'] == 0, pr)
                ok('띠 1 · «외 4건»(나흘째 휴원은 안 셈)', len(nt) == 1 and '외 4건' in nt[0], nt)
                shot(pg, 'list_360_video')
                al = pg.evaluate("(document.body.innerText.match(/새 [^\\n]*알림[^\\n]*/g) || []).slice(0, 4)")
                ok('알림 안내 글 = 영상 · 일지(_VJ) 꼴', not any(s == '새 영상 알림' for s in al), al)
                pg.click('.jrl')
                pg.wait_for_timeout(1500)
                ti = pg.evaluate(T_INFO)
                ok('한 줄 누르면 #j · 카드 1', ti['h'] == '#j' and ti['cards'] == 1, ti['h'])
                ok('영상 학생 콘솔 오류 0', not errs, errs[:3])
                c.close()

                # ── 5. 띠만(?jn=2) · 영상 없는 학생
                c, pg, _, pr, errs, reqs = login(br, base, 360, 'novid', 'demo=1&fake=1&jn=2', mock)
                nt = pg.evaluate("[...document.querySelectorAll('.nts')].map(e => e.innerText)")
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
                ok('속 오류 빈 답 뒤 목록 요약 · 띠 그대로', pg.evaluate("[document.querySelectorAll('.jrc').length, document.querySelectorAll('.nts').length]") == [1, 1])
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

            finally:
                br.close()
    finally:
        srv.terminate()
    bad = sum(1 for r in R if not r[0])
    print('합계 %d · 통과 %d · 실패 %d' % (len(R), len(R) - bad, bad))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
