# -*- coding: utf-8 -*-
"""JN2 학생 앱 기능 시험 — 학원 공지 · 소식함(연습 서버 class-mock.js 만 · 운영 DB 안 씀 · 헤드리스 Chromium)
Usage:
  py -3 _check/class_jn2_e2e.py [--shots <폴더>]

스위치: (없음) 켜짐 0건 · ?nont=1 꺼짐 · ?nt=1 안 읽은 꼭 확인 + 안내 + 소식 · np 1 · ?nt=2 읽은 꼭 확인 + 안내 · ?nt=3 30건 · ?nt=4 본문 늘 빠짐 하나
같음 대조(픽셀)는 class_jn2s_delta_check.py 가 따로 함. WebKit 은 안 돌림.
"""
import argparse, datetime, json, os, re, subprocess, sys, time

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import class_jn_delta_check as D   # noqa: E402

R = []
V2 = '#v=00000000-0002-0000-0000-000000000000'


def ok(name, cond, info=''):
    R.append((bool(cond), name, info))
    print('%s %s%s' % ('통과' if cond else '실패', name, (' · ' + str(info)) if info not in ('', None) else ''))


PROBE = r'''() => {
  const vis = e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  const nwb = [...document.querySelectorAll('.lth .nwb')].filter(vis);
  const ntr = [...document.querySelectorAll('.ntr')];
  return {
    h: location.hash, nwb: nwb.length, nwbAll: document.querySelectorAll('.nwb').length,
    dot: [...document.querySelectorAll('.lth .nwd')].filter(vis).length,
    ntr: ntr.map(e => ({cls: e.className, t: e.innerText.split(String.fromCharCode(10)).join(' '),
      prev: e.previousElementSibling ? e.previousElementSibling.className : null, next: e.nextElementSibling ? e.nextElementSibling.className : null,
      par: e.parentElement ? e.parentElement.className : null})),
    nwi: document.querySelectorAll('.nwi').length, open: [...document.querySelectorAll('.nwi .nwh[aria-expanded=true]')].map(b => b.getAttribute('data-nid')),
    more: document.querySelectorAll('.nwm').length, sw: document.documentElement.scrollWidth, iw: innerWidth,
    jrc: document.querySelectorAll('.jrc').length, jrl: document.querySelectorAll('.jrl').length,
    txt: (document.querySelector('#app') || document.body).innerText,
    news0: localStorage.getItem('lec-news0')
  };
}'''

TAPS = r'''(sel) => [...document.querySelectorAll(sel)].filter(e => e.getBoundingClientRect().width).map(e => {
  const r = e.getBoundingClientRect(), af = getComputedStyle(e, '::after'), x = af.content !== 'none' && af.position === 'absolute' ? Math.max(0, -(parseFloat(af.top) || 0)) : 0;   /* 12-10 W2: 알약 40 + ::after -2px = 누름 자리 44 */
  return [Math.round(r.width + 2 * x), Math.round(r.height + 2 * x), e.className, e.innerText.slice(0, 10)]; })
  .filter(x => x[0] < 44 || x[1] < 44)'''

CONTRAST = r'''(sel) => {
  const rgb = s => { const m = s.match(/[0-9.]+/g); return m ? m.map(Number) : [0, 0, 0, 1]; };
  const lum = c => { const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]); };
  const bgOf = e => { for (let x = e; x; x = x.parentElement) { const c = rgb(getComputedStyle(x).backgroundColor); if ((c.length < 4 || c[3] > 0.5) && !(c[0] === 0 && c[1] === 0 && c[2] === 0 && c.length >= 4 && c[3] === 0)) return c; } return [250, 246, 236]; };
  const out = [];
  document.querySelectorAll(sel).forEach(e => { if (!e.getBoundingClientRect().width || !e.innerText.trim()) return;
    const f = rgb(getComputedStyle(e).color), b = bgOf(e); const a = lum(f), c = lum(b);
    const r = (Math.max(a, c) + 0.05) / (Math.min(a, c) + 0.05); out.push([e.className, Math.round(r * 100) / 100]); });
  return out;
}'''

CLAMP = r'''() => [...document.querySelectorAll('.nwt')].filter(e => e.getBoundingClientRect().width).map(e => {
  const c = getComputedStyle(e); return [Math.round(e.getBoundingClientRect().height), parseFloat(c.lineHeight)]; })'''

OVER = r'''() => { const W = document.documentElement.clientWidth, out = [];
  document.querySelectorAll('.nw *, .ntr, .ntr *, .nwb').forEach(e => { const r = e.getBoundingClientRect(); if (r.width && r.right > W + 0.5) out.push(e.className + ' ' + Math.round(r.right)); });
  return out; }'''


FAKE_PWA = r'''(() => {
  const mm = window.matchMedia.bind(window);
  window.matchMedia = (q) => (/display-mode:\s*standalone/.test(String(q)) ? {matches: true, media: q, onchange: null, addListener() {}, removeListener() {}, addEventListener() {}, removeEventListener() {}, dispatchEvent() { return false; }} : mm(q));
  const N = function () {}; N.permission = '__PERM__'; N.requestPermission = () => Promise.resolve('__PERM__');
  try { Object.defineProperty(window, 'Notification', {value: N, configurable: true, writable: true}); } catch (e) {}
})();'''   # 홈 화면 앱 + 알림 되는 폰 흉내(1차 2판 class_jn_e2e.py 와 같은 꼴)

V1 = '#v=00000000-0001-0000-0000-0000000000b1'
JRQ = "[location.hash, (document.querySelector('.jr-ttl')||{}).innerText||'', document.querySelectorAll('.jr-card').length, document.querySelectorAll('.nwi').length]"


def pr(pg):
    return pg.evaluate(PROBE)


def wait(pg, ms=1200):
    pg.wait_for_timeout(ms)


def adv(pg, sec=30):
    """고정 시계를 앞으로(서버 now 가 p_after 와 같으면 앱이 «속 오류 빈 답»으로 보고 버림 · 1차 규칙)"""
    t = getattr(pg, '_jt', D.FIXED) + datetime.timedelta(seconds=sec)
    pg._jt = t
    pg.context.clock.set_fixed_time(t)


def go(pg, h, ms=1600):
    if h.startswith('#v='):
        adv(pg)
    pg.evaluate("(h) => { location.hash = h; }", h)
    wait(pg, ms)


def back(pg, ms=1300):
    pg.evaluate("history.back()")
    wait(pg, ms)


def seen(pg):
    return pg.evaluate("LecMock.ntCalls()")


def feeds(pg):
    return pg.evaluate("LecMock.jnCalls()")


def ntid(pg, k):
    return pg.evaluate("(k) => (LecMock.ntList().filter(x => x.k === k && !x.del)[0] || {}).id", k)


def alert_lines(txt):
    return [l for l in txt.split('\n') if re.search(r'^새 .*알림', l) or re.search(r'도착하면 (이 폰으로 바로 )?알려', l)]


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

    def login(br, w, who, q):
        return D.shoot(br, base, w, who, q, mock if who == 'novid' else None)

    def shot(pg, nm, full=True):
        if o.shots:
            pg.screenshot(path=os.path.join(o.shots, nm + '.png'), full_page=full, animations='disabled')

    try:
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=D.FLAGS)
            try:
                # ── 1. 기본(켜짐 · 0건) · 영상 없는 반 · 360
                c, pg, _, p0, errs, _r = login(br, 360, 'novid', 'demo=1&fake=1')
                p = pr(pg)
                ok('기본(켜짐 0건) = 머리 «소식» 단추만 · 점 0 · 한 줄 0', p['nwb'] == 1 and p['dot'] == 0 and not p['ntr'], (p['nwb'], p['dot'], p['ntr']))
                ok('목록 한 번 열기 = lec_feed_me 1번(1차와 같음 +0)', len(feeds(pg)) == 1, len(feeds(pg)))
                shot(pg, 'list_360_novid_default', False)
                pg.click('.lth .nwb')
                wait(pg)
                p = pr(pg)
                ok('0건 소식함 = «아직 도착한 소식이 없어요.» · #news', p['h'] == '#news' and '아직 도착한 소식이 없어요.' in p['txt'] and p['nwi'] == 0, p['h'])
                ok('0건 소식함 · lec_feed_seen 0 · 콘솔 오류 0', not seen(pg) and not errs, (seen(pg), errs[:3]))
                shot(pg, 'news_360_empty', False)
                c.close()

                # ── 2. ?nt=1 · 영상 없는 반(띠 + 일지 + 공지) · 360
                c, pg, _, p0, errs, _r = login(br, 360, 'novid', 'demo=1&fake=1&jn=3&nt=1')
                p = pr(pg)
                t = p['ntr'][0] if p['ntr'] else {}
                ok('nt=1 머리 점 1 · 한 줄 1', p['dot'] == 1 and len(p['ntr']) == 1, (p['dot'], len(p['ntr'])))
                ok('영상 없는 반 한 줄 = solo · 띠(.nts) 아래 · 일지(.jrc) 위', 'solo' in t.get('cls', '') and t.get('prev') in ('nts', 'ntsg') and 'jrc' in (t.get('next') or ''), t)
                ok('한 줄 글 = «꼭 확인» + 최근 제목', t.get('t', '').startswith('꼭 확인') and '12월 24일(목) 휴원 안내' in t.get('t', ''), t.get('t'))
                tp = pg.evaluate(TAPS, '.nwb, .ntr')
                ok('누를 곳 44 이상(.nwb · .ntr)', not tp, tp)
                ct = [x for x in pg.evaluate(CONTRAST, '.ntr-p, .ntr-m, .nwb') if x[1] < 4.5]
                ok('대비 4.5 이상(한 줄 · 단추)', not ct, ct)
                ok('목록 lec_feed_me 1번 · 360 넘침 0', len(feeds(pg)) == 1 and p['sw'] <= 360, (len(feeds(pg)), p['sw']))
                shot(pg, 'list_360_novid_nt1', False)
                must = ntid(pg, 'must')
                pg.click('.ntr')
                wait(pg, 1500)
                p = pr(pg)
                ok('한 줄 누름 → #news · 꼭 확인만 펼쳐짐', p['h'] == '#news' and p['open'] == [must] and p['nwi'] == 3, (p['h'], p['open'], p['nwi']))
                s = seen(pg)
                ok('lec_feed_seen 한 번 · 그 id 만', len(s) == 1 and s[0]['ids'] == [must], s)
                tp = pg.evaluate(TAPS, '.nwh, .backb')
                ok('누를 곳 44 이상(카드 머리 · 목록)', not tp, tp)
                ct = [x for x in pg.evaluate(CONTRAST, '.nwk, .nwd2, .nwt, .nwp, .nwb2, .nwrk, .nwrv, .nws') if x[1] < 4.5]
                ok('대비 4.5 이상(알약 · 날짜 · 제목 · 본문 · 표 · 서명)', not ct, ct)
                ok('소식함 360 넘침 0', not pg.evaluate(OVER) and p['sw'] <= 360, pg.evaluate(OVER)[:4])
                shot(pg, 'news_360_novid_nt1')
                back(pg)
                p = pr(pg)
                ok('목록으로 = 점 · 한 줄 사라짐', p['h'] in ('', '#') and p['dot'] == 0 and not p['ntr'], (p['h'], p['dot'], p['ntr']))
                pg.click('.lth .nwb')
                wait(pg)
                ok('다시 들어가도 lec_feed_seen 0번 더', len(seen(pg)) == 1, seen(pg))
                # 안내 카드 펼침 · 접음(그 장만 · 열어 봄 안 감)
                info = ntid(pg, 'info')
                pg.click('.nwh[data-nid="%s"]' % info)
                wait(pg, 600)
                p = pr(pg)
                ok('안내 펼침 = 표 · «· 고침» · lec_feed_seen 안 감', info in p['open'] and '· 고침' in p['txt'] and '12.29 ~ 2.27' in p['txt'] and len(seen(pg)) == 1, p['open'])
                pg.click('.nwh[data-nid="%s"]' % info)
                wait(pg, 600)
                ok('다시 누르면 접힘', info not in pr(pg)['open'])
                # 글 안전
                pg.evaluate("""LecMock.ntPut({k: 'must', t: '<img src=x onerror="window.__xss=1">제목', b: '<script>window.__xss=2</scr' + 'ipt>https://example.com/a?b=1 본문',
                  r: [['<b>굵게</b>', '<svg onload="window.__xss=3">']], by: '<i>나쁨</i> 선생님'})""")
                go(pg, V2, 2200)
                p = pr(pg)
                x = pg.evaluate("[window.__xss || 0, document.querySelectorAll('.nw img, .nw script, .nw svg, .nw a, .nw b, .nw i:not(.nwn), .ntr img').length]")
                ok('나쁜 글 = 글자 그대로 · 실행 0 · 태그 0 · 링크 0', x == [0, 0] and '<img src=x onerror=' in p['txt'] and 'https://example.com/a?b=1' in p['txt'], (x, p['h']))
                ok('#v=…0002 (앱 안) → #news · 새 꼭 확인 펼쳐짐 · 열어 봄 한 번 더', p['h'] == '#news' and len(p['open']) == 1 and len(seen(pg)) == 2, (p['h'], p['open'], len(seen(pg))))
                # 고침 · 내림 → 다시 받기
                news = ntid(pg, 'news')
                pg.evaluate("(a) => { LecMock.ntEdit(a[0], {t: '겨울방학 시간표 안내(바뀜)'}); LecMock.ntDel(a[1]); }", [info, news])
                go(pg, V2, 2200)
                p = pr(pg)
                n0 = json.loads(p['news0'] or '{}')
                ids = [q['id'] for q in n0.get('n', [])]
                ok('고침 = 새 제목 · 내림 = 사라짐 · 보관(lec-news0)도 같음', '겨울방학 시간표 안내(바뀜)' in p['txt'] and news not in ids and p['nwi'] == 3 and info in ids and len(ids) == 3,
                   (p['nwi'], len(ids)))
                ok('소식함을 보는 중 받은 답 = 펼침 그대로 · 콘솔 오류 0', len(p['open']) >= 1 and not errs, errs[:3])
                # 나가기 = 보관 지움
                for _ in range(4):   # 알림 주소를 두 번 열어 #news 기록이 여럿(1차 #j 와 같은 꼴) → 목록까지
                    if pg.evaluate("location.hash") != '#news':
                        break
                    pg.click('.backb')
                    wait(pg, 1200)
                had =pg.evaluate("localStorage.getItem('lec-news0') !== null")
                pg.evaluate("(() => { const b = [...document.querySelectorAll('[data-act=me]')].find(e => e.getBoundingClientRect().width > 0); if (b) b.click(); })()")
                wait(pg, 1500)
                hit = pg.evaluate("""(() => { window.confirm = () => true; const b = [...document.querySelectorAll('[data-act=logout]')].find(e => e.getBoundingClientRect().width > 0);
                  if (!b) return false; b.click(); return true; })()""")
                adv(pg, 1)   # 12-22 A8-8: 두 번 눌러야 나감(시계가 멈춘 시험이라 1초 넘김 · 옛 판은 한 번)
                wait(pg, 300)
                pg.evaluate("(() => { const b = [...document.querySelectorAll('[data-act=logout]')].find(e => e.getBoundingClientRect().width > 0); if (b) b.click(); })()")
                wait(pg, 1500)
                ok('나가기 = lec-news0 없음(나가기 전엔 있었음)', had and hit and pg.evaluate("localStorage.getItem('lec-news0')") is None, (had, hit, pg.evaluate('location.hash')))
                c.close()

                # ── 3. ?nt=1 · 영상 있는 반 · 360 · 알림 카드 글
                c, pg, _, p0, errs, _r = login(br, 360, 'main', 'demo=1&fake=1&jn=3&nt=1')
                p = pr(pg)
                t = p['ntr'][0] if p['ntr'] else {}
                ok('영상 있는 반 한 줄 = «오늘» 상자 안 · 일지 한 줄 없이(solo 아님)', t.get('prev') != 'jrl' and 'solo' not in t.get('cls', ''), t)   # JN5(§8-263): .jrl 없어짐 → 앞은 «오늘» 카드 · .ntr 기본 간격 16 · 윗선
                hd = pg.evaluate("""(() => { const R = e => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; };
                  const b = document.querySelector('.lth .nwb'), w = document.querySelector('.lth .wmt'), a = document.querySelector('.lth .nwb + *');
                  return {b: b && R(b), w: w && R(w), a: a && R(a)}; })()""")

                def cross(p1, p2):
                    return p1 and p2 and not (p1[2] <= p2[0] or p2[2] <= p1[0] or p1[3] <= p2[1] or p2[3] <= p1[1])
                ok('머리 단추가 워드마크 · 이름 단추와 안 겹침', hd['b'] and not cross(hd['b'], hd['w']) and not cross(hd['b'], hd['a']), hd)
                shot(pg, 'list_360_main_nt1')
                c.close()
                # 알림 카드 화면(1차 2판 시험의 홈 화면 앱 흉내 · ?push=on) — 단계 글 'st' · 켜는 법 'how' 는 np 와 상관없이 1차 그대로 · 카드는 np 1 일 때만 공지 꼴
                ALQ = "[(document.querySelector('.alT')||{}).innerText||'', (document.querySelector('.nt-b')||{}).innerText||'', [...document.querySelectorAll('#alHow, .alhc-t, .ct')].map(e=>e.innerText).join('|')]"
                for who in ('novid', 'main'):
                    got = {}
                    for q in ('nt=1', 'nt=2', 'nont=1'):
                        res = []
                        for perm in ('default', 'denied'):
                            c, pg, _, p0, errs, _r = D.shoot(br, base, 360, who, 'demo=1&fake=1&push=on&jn=3&' + q, mock if who == 'novid' else None,
                                                            init=FAKE_PWA.replace('__PERM__', perm))
                            res.append(pg.evaluate(ALQ))
                            if perm == 'default':
                                pg.click('[data-act=alstep]')
                                wait(pg, 2500)
                                res.append(pg.evaluate("(document.querySelector('#alCard')||{}).innerText||''"))
                                if q == 'nt=1':
                                    shot(pg, 'alcard_360_%s_np1' % who, False)
                            res.append(errs[:2])
                            c.close()
                        got[q] = res
                    tag = '영상 없는 반' if who == 'novid' else '영상 있는 반'
                    # CK1(12-09): np 1 = 단계 글 · 켜는 법 이름에 «등하원»(np 0 · 꺼짐 = 1차 글 그대로)
                    _st1, _hw1 = ('성장일지 · 공지 · 등하원을 바로 알려 드려요', '일지 · 공지 · 등하원 알림 켜는 법') if who == 'novid' else \
                                 ('새 영상 · 일지 · 공지 · 등하원을 바로 알려 드려요', '영상 · 일지 · 공지 · 등하원 알림 켜는 법')
                    ok('알림 단계 · 켜는 법 글(%s) = np 0 · 꺼짐 1차 글 그대로 · np 1 = «… · 등하원»' % tag,
                       got['nt=2'][0] == got['nont=1'][0] and got['nt=2'][3] == got['nont=1'][3] and got['nt=2'][0][0] and got['nt=2'][3][2]
                       and got['nt=1'][0][0] == _st1 and _hw1 in got['nt=1'][3][2].split('|') and '등하원' not in got['nt=2'][0][0] + got['nt=2'][3][2],
                       (got['nt=1'][0], got['nt=1'][3], got['nt=2'][0][0]))
                    ok('알림 카드(%s) · np 0 = 꺼짐(1차)과 글자까지 같음' % tag, got['nt=2'][1] == got['nont=1'][1] and got['nt=2'][1] and '공지' not in got['nt=2'][1], got['nt=2'][1][:40])
                    ok('알림 카드(%s) · np 1 = «… · 공지 · 등하원 알림» · 글에 «학원 공지» · «등하원»' % tag, got['nt=1'][1].startswith('일지 · 공지 · 등하원 알림' if who == 'novid' else '영상 · 일지 · 공지 · 등하원 알림') and '학원 공지' in got['nt=1'][1] and '등하원을' in got['nt=1'][1],
                       got['nt=1'][1][:60])
                    ok('알림 화면(%s) 콘솔 오류 0' % tag, not any(got[q][2] or got[q][4] for q in got), [got[q][2] for q in got])
                # 함수 글 직접(np 1 · 영상 없음/있음)
                fx = None
                c, pg, _, p0, errs, _r = login(br, 360, 'novid', 'demo=1&fake=1&jn=3&nt=1')
                fx = pg.evaluate("[Lec.PUSH_TITLE_JN, Lec.PUSH_TITLE_VJN, Lec.pushCardTextJN('8시'), Lec.pushCardTextVJN('7시 30분'), Lec.pushCardTextJN('<b>'), Lec.PUSH_ON_TOAST_JN, Lec.PUSH_ON_TOAST_VJN]")
                ok('알림 글 여섯 = 설계서 글자 그대로(CK1 12-09 등하원) · 이상한 시각 = 8시', fx == ['일지 · 공지 · 등하원 알림', '영상 · 일지 · 공지 · 등하원 알림',
                    '성장일지와 학원 공지, 등하원을 이 폰으로 바로 알려 드려요. 새벽에 올라온 일지 · 공지는 아침 8시에 알려 드려요.',
                    '수업 영상과 성장일지, 학원 공지, 등하원을 이 폰으로 바로 알려 드려요. 새벽에 올라온 일지 · 공지는 아침 7시 30분에 알려 드려요.',
                    '성장일지와 학원 공지, 등하원을 이 폰으로 바로 알려 드려요. 새벽에 올라온 일지 · 공지는 아침 8시에 알려 드려요.',
                    '일지 · 공지 · 등하원이 오면 알려 드릴게요.', '영상 · 일지 · 공지 · 등하원이 오면 알려 드릴게요.'], fx)
                al2 = alert_lines(pr(pg)['txt'])
                print('   (참고) 영상 없는 반 jn=3 nt=1 알림 글:', al2)
                # 일꾼 lec-open(공지 표식) → #news
                go(pg, '', 600)
                adv(pg)
                pg.evaluate("navigator.serviceWorker.dispatchEvent(new MessageEvent('message', {data: {type: 'lec-open', ids: ['00000000-0002-0000-0000-0000000000a1']}}))")
                wait(pg, 2000)
                ok('일꾼 lec-open(공지 표식) → #news · 바로 받음', pr(pg)['h'] == '#news' and feeds(pg)[-1]['after'], (pr(pg)['h'], feeds(pg)[-1:]))
                c.close()

                # ── 4b. 1차 2판과 겹치는 길 — ⓑ 0001(일지 · FD.top) ↔ 0002(공지) · ⓐ 일지 «없는 열쇠 버림» 뒤 공지 · ⓓ 두 보관 따로
                c, pg, _, p0, errs, _r = login(br, 360, 'novid', 'demo=1&fake=1&jn=3&nt=1&t=1')
                go(pg, V1, 2200)
                a = pg.evaluate(JRQ)
                ok('ⓑ 0001 → #j 리포트(소식함 0)', a[0] == '#j' and re.match(r'[^ ]+의 성장일지$', a[1]) and a[2] >= 1 and a[3] == 0, a)
                go(pg, V2, 2200)
                b = pg.evaluate(JRQ)
                ok('ⓑ 이어서 0002 → #news 소식함 3장(리포트 0)', b[0] == '#news' and b[3] == 3 and b[2] == 0, b)
                adv(pg)
                pg.evaluate("window.__jnFeed()")   # 소식함에서 늦은 일지 답 · 1차 알림 표시(FD.top)가 화면을 리포트로 바꾸면 안 됨
                wait(pg, 1500)
                b2 = pg.evaluate(JRQ)
                ok('ⓑ 소식함에서 일지 다시 받기 = 소식함 그대로', b2[0] == '#news' and b2[3] == 3 and b2[2] == 0, b2)
                go(pg, V1, 2200)
                d = pg.evaluate(JRQ)
                ok('ⓑ 다시 0001 → #j 리포트', d[0] == '#j' and d[2] >= 1 and d[3] == 0, d)
                go(pg, '', 800)
                adv(pg)
                pg.evaluate("navigator.serviceWorker.dispatchEvent(new MessageEvent('message', {data: {type: 'lec-open', ids: ['00000000-0002-0000-0000-0000000000a1', '00000000-0001-0000-0000-0000000000b2']}}))")
                wait(pg, 2200)
                ok('ⓑ lec-open 두 표식(공지 · 일지 같이) = #j(일지가 이김)', pg.evaluate('location.hash') == '#j', pg.evaluate('location.hash'))
                # ⓐ 서버 일지가 모두 사라짐 → 1차 2판이 일지 열쇠를 버려도 공지(본문 · 읽음 · 보관)는 그대로
                n0a = json.loads(pg.evaluate("localStorage.getItem('lec-news0')") or '{}')
                pg.evaluate("LecMock.jn({j: [], c: []})")
                adv(pg)
                pg.evaluate("window.__jnFeed()")
                wait(pg, 1500)
                go(pg, '#news', 1500)
                p = pr(pg)
                n0b = json.loads(p['news0'] or '{}')
                f0 = json.loads(pg.evaluate("localStorage.getItem('lec-feed0')") or '{}')
                fj = (f0.get('f') or {}).get('j') or {}
                ok('ⓐ 일지가 다 빠진 답 뒤 = 일지 0 · 공지 3장 · 보관 n · nid · 읽음 그대로', len(fj) == 0 and p['nwi'] == 3 and len(n0b.get('n', [])) == 3 and n0b.get('nid') == n0a.get('nid'),
                   (len(fj), p['nwi'], len(n0b.get('n', [])), n0b.get('nid') == n0a.get('nid')))
                ok('ⓐ · ⓑ 콘솔 오류 0', not errs, errs[:3])
                c.close()
                # ⓓ 큰 공지(30건 · 본문 1000자) + 일지 · 띠 = 두 보관이 따로 · 각자 상한 · lec-feed0 에 공지 칸 없음
                c, pg, _, p0, errs, _r = login(br, 360, 'novid', 'demo=1&fake=1&jn=3&nt=3')
                go(pg, '#news', 1500)
                sz = pg.evaluate("[(localStorage.getItem('lec-feed0') || '').length, (localStorage.getItem('lec-news0') || '').length]")
                f0 = json.loads(pg.evaluate("localStorage.getItem('lec-feed0')") or '{}')
                n0 = json.loads(pg.evaluate("localStorage.getItem('lec-news0')") or '{}')
                fk = sorted((f0.get('f') or {}).keys())
                unr = pg.evaluate("LecMock.ntList().filter(x => x.k === 'must' && !x.del).length")
                ok('ⓓ 두 보관 따로 · lec-feed0 ≤ 60KB · lec-news0 ≤ 60,000자 · lec-feed0 에 공지 칸(n · nid · un · np) 없음',
                   0 < sz[0] <= 61440 and 0 < sz[1] <= 60000 + 2000 and not (set(fk) & {'n', 'nid', 'un', 'np', 'non'}), (sz, fk))
                ok('R3 큰 공지 30건(본문 1000자)도 자르지 않음(n 30 · nid 30)', len(n0.get('n', [])) == 30 and len(n0.get('nid', [])) == 30, (len(n0.get('n', [])), len(n0.get('nid', []))))
                adv(pg)
                pg.reload(wait_until='load')
                wait(pg, 4000)
                ok('R3 식은 시작(보관 30건) = 받기 1번(빠진 본문 메우기 안 탐)', len(feeds(pg)) == 1, feeds(pg))
                ok('ⓓ 잘라도 안 읽은 꼭 확인은 남김', len([x for x in n0.get('n', []) if x.get('k') == 'must']) >= min(unr, 10), (len(n0.get('n', [])), unr))
                c.close()

                # ── 4. 첫 화면을 공지 알림 주소로 엶 · 뒤로 한 칸
                c, pg, _, p0, errs, _r = login(br, 360, 'novid', 'demo=1&fake=1&nt=1')
                h0 = pg.evaluate("history.length")
                go(pg, V2, 2000)
                p = pr(pg)
                h1 = pg.evaluate("history.length")
                ok('#v=00000000-0002-… → #news · 기록 한 칸만 늚', p['h'] == '#news' and h1 - h0 == 1, (p['h'], h1 - h0))
                back(pg)
                ok('뒤로 = 목록', pr(pg)['h'] in ('', '#') and pg.query_selector('.lth') is not None, pr(pg)['h'])
                # 열어 봄 실패(net) → 그대로 · 다음에 다시
                pg.evaluate("LecMock.ntCalls(true); LecMock.ntReset(1); LecMock.ntSeenFail('net')")
                go(pg, V2, 2000)
                back(pg)
                p = pr(pg)
                ok('열어 봄 실패(503) = 점 · 한 줄 그대로', len(seen(pg)) == 1 and p['dot'] == 1 and len(p['ntr']) == 1, (seen(pg), p['dot'], len(p['ntr'])))
                pg.evaluate("LecMock.ntSeenFail('')")
                pg.click('.ntr')
                wait(pg, 1500)
                back(pg)
                p = pr(pg)
                ok('다시 열면 다시 보냄 → 점 · 한 줄 사라짐', len(seen(pg)) == 2 and p['dot'] == 0 and not p['ntr'], (len(seen(pg)), p['dot'], len(p['ntr'])))
                # 열어 봄 함수 없음(old) = 한 번 뒤 안 부름
                pg.evaluate("LecMock.ntCalls(true); LecMock.ntReset(1); LecMock.ntSeenFail('old')")
                go(pg, V2, 2000)
                back(pg)
                pg.click('.ntr')
                wait(pg, 1500)
                ok('열어 봄 함수 없음(404) = 한 번 뒤 다시 안 부름 · 앱 그대로', len(seen(pg)) == 1 and pr(pg)['h'] == '#news', seen(pg))
                pg.evaluate("LecMock.ntSeenFail('')")
                back(pg)
                # 서버 속 오류 빈 답 · 503 = 가진 공지 그대로
                n1 = pr(pg)['txt']
                pg.evaluate("LecMock.jnErr(true)")
                go(pg, V2, 2000)
                p = pr(pg)
                ok('속 오류 빈 답 = 소식함 그대로(3장)', p['h'] == '#news' and p['nwi'] == 3, p['nwi'])
                pg.evaluate("LecMock.jnErr(false); window.__lec503 = true")
                back(pg)
                go(pg, V2, 2000)
                p = pr(pg)
                pg.evaluate("window.__lec503 = false")
                ok('서버 503 = 소식함 그대로(3장) · 연결 글 없음', p['nwi'] == 3 and '연결' not in p['txt'] and '오프라인' not in p['txt'], p['nwi'])
                # n:null 두 뜻(꺼짐 = 공지 쪽 속 오류) — null 한 번 · 5분 안 두 번 = 그대로 / 5분 지나 또 null = 꺼짐 / 배열 답 = 다시 켜짐
                back(pg)
                pg.evaluate("LecMock.ntCalls(true); LecMock.ntReset(1)")
                go(pg, V2, 2000)
                back(pg)
                b0 = pr(pg)
                pg.evaluate("LecMock.ntErr(2)")
                go(pg, V2, 2000)
                p1 = pr(pg)
                back(pg)
                go(pg, V2, 2000)
                back(pg)
                p2 = pr(pg)
                ok('공지 쪽 속 오류 n:null 한 번 = 단추 · 점 · 한 줄 · 소식함 그대로', b0['nwb'] == 1 and p1['h'] == '#news' and p1['nwi'] == 3,
                   (b0['nwb'], p1['h'], p1['nwi']))
                ok('n:null 두 번(5분 안) = 그대로', p2['nwb'] == 1 and p2['dot'] == b0['dot'] and len(p2['ntr']) == len(b0['ntr']) and json.loads(p2['news0'] or '{}').get('non') == 1,
                   (p2['nwb'], p2['dot'], len(p2['ntr'])))
                pg.evaluate("LecMock.ntErr(true)")
                adv(pg, 400)
                go(pg, V2, 2000)
                p3 = pr(pg)
                ok('5분 지나 또 n:null = 꺼짐(단추 0 · #news → 목록 · 보관 지움)', p3['nwbAll'] == 0 and p3['h'] in ('', '#') and p3['news0'] is None, (p3['nwbAll'], p3['h'], p3['news0']))
                pg.evaluate("LecMock.ntErr(0)")
                go(pg, V2, 2400)
                p4 = pr(pg)
                ok('다시 배열 답 = 켜짐 · 소식함', p4['h'] == '#news' and p4['nwi'] == 3, (p4['h'], p4['nwi']))
                ok('오류 길에서도 콘솔 오류 0', not [e for e in errs if 'pageerror' in e], errs[:3])
                c.close()

                # ── 5. ?nt=2 · 읽은 꼭 확인 + 안내 · 새로 고침
                c, pg, _, p0, errs, _r = login(br, 360, 'novid', 'demo=1&fake=1&nt=2')
                p = pr(pg)
                ok('nt=2 = 점 뜸(안내가 새 글) · 한 줄 없음', p['dot'] == 1 and not p['ntr'], (p['dot'], p['ntr']))
                shot(pg, 'list_360_novid_nt2', False)
                pg.click('.lth .nwb')
                wait(pg)
                p = pr(pg)
                ok('nt=2 소식함 = 새 글(안내) 하나만 펼침 · 열어 봄 0', len(p['open']) == 1 and not seen(pg), (p['open'], seen(pg)))
                back(pg)
                ok('나오면 점 사라짐', pr(pg)['dot'] == 0)
                adv(pg)
                pg.reload(wait_until='load')
                wait(pg, 4000)
                p = pr(pg)
                ok('새로 고쳐도 점 안 뜸(본 때를 보관)', p['nwb'] == 1 and p['dot'] == 0, (p['nwb'], p['dot']))
                c.close()

                # ── 6. ?nt=3 · 30건 · 넘침
                for w in (320, 360, 1280):
                    c, pg, _, p0, errs, _r = login(br, w, 'novid', 'demo=1&fake=1&nt=3')
                    pg.click('.lth .nwb')
                    wait(pg, 1500)
                    p = pr(pg)
                    ok('nt=3 %d = 다섯 + 여섯째 뒤 안 읽은 꼭 확인 8 = 13 · 더 보기(2판 · 검수 문제 2 (가))' % w, p['nwi'] == 13 and p['more'] == 1 and len(p['open']) == 10, (p['nwi'], p['more'], len(p['open'])))
                    cl = pg.evaluate(CLAMP)
                    ok('nt=3 %d 제목 세 줄 이하' % w, cl and all(h <= lh * 3 + 1 for h, lh in cl), cl[:3])
                    ov = pg.evaluate(OVER)
                    ok('nt=3 %d 가로 넘침 0(긴 낱말 · 긴 주소 펼침)' % w, not ov and p['sw'] <= w, (ov[:3], p['sw']))
                    if w == 360:
                        shot(pg, 'news_360_nt3')
                        tp = pg.evaluate(TAPS, '.nwm')
                        ok('더 보기 누를 곳 44 이상', not tp, tp)
                    s0 = seen(pg)
                    pg.click('.nwm')
                    wait(pg, 900)
                    p = pr(pg)
                    s1 = seen(pg)
                    ok('nt=3 %d 더 보기 → 30 · 넘침 0' % w, p['nwi'] == 30 and p['more'] == 0 and not pg.evaluate(OVER), (p['nwi'], p['more']))
                    ok('nt=3 %d 열어 봄: 처음 = 안 읽은 꼭 확인 10 모두 · 더 보기 뒤 = 더 안 보냄' % w,
                       len(s0) == 1 and len(s0[0]['ids']) == 10 and len(s1) == 1,
                       [len(x['ids']) for x in s1])
                    if w == 1280:
                        wv = pg.evaluate("Math.round(document.querySelector('.nw').getBoundingClientRect().width)")
                        ok('1280 소식함 폭 ≤ 680', 0 < wv <= 680, wv)
                        shot(pg, 'news_1280_nt3', False)
                    ok('nt=3 %d 콘솔 오류 0' % w, not errs, errs[:3])
                    c.close()

                # ── 7. ?nt=4 · 빠진 본문 메우기 한 번만
                c, pg, _, p0, errs, _r = login(br, 360, 'novid', 'demo=1&fake=1&nt=4')
                wait(pg, 1500)
                k = feeds(pg)
                ok('nt=4 = 처음 받기 + 메우기 한 번(after 없이) = 2번', len(k) == 2 and k[1]['after'] is None, k)
                pg.click('.lth .nwb')
                wait(pg)
                back(pg)
                go(pg, V2, 2200)
                back(pg)
                wait(pg, 1500)
                k = feeds(pg)
                ok('그 뒤 되풀이 없음(알림 주소 다시 받기 1번만 더 = 3)', len(k) == 3, len(k))
                p = pr(pg)
                ok('본문이 끝내 안 온 공지는 안 보임 · 나머지 셋 · 오류 0', not errs, errs[:3])
                c.close()

                # ── 8. 꺼짐 · 옛 서버
                for q, nm in (('demo=1&fake=1&nt=1&nont=1', '꺼짐(nont)'), ('demo=1&fake=1&nt=1&nojn=1', '옛 서버(nojn)')):
                    c, pg, _, p0, errs, _r = login(br, 360, 'novid', q)
                    p = pr(pg)
                    ok('%s = 단추 · 한 줄 0 · 보관 없음' % nm, p['nwbAll'] == 0 and not p['ntr'] and p['news0'] is None, (p['nwbAll'], p['ntr'], p['news0']))
                    go(pg, '#news', 1500)
                    p = pr(pg)
                    ok('%s #news 를 쳐도 목록 · 열어 봄 0 · 오류 0' % nm, p['h'] in ('', '#') and p['nwi'] == 0 and not seen(pg) and not errs, (p['h'], errs[:3]))
                    c.close()

                # ── 9. 1280 목록 · 머리
                c, pg, _, p0, errs, _r = login(br, 1280, 'main', 'demo=1&fake=1&jn=3&nt=1')
                shot(pg, 'list_1280_main_nt1', False)
                pg.click('.ntr')
                wait(pg, 1500)
                shot(pg, 'news_1280_main_nt1', False)
                ok('1280 영상 있는 반 = 한 줄 → 소식함 · 오류 0', pr(pg)['h'] == '#news' and not errs, errs[:3])
                c.close()

                # ── 11. 2판(검수 jn2_review-s) — 문제 1 · 문제 2 · R1 · R5 · R6 · R7
                DELAY = """(ms) => { if (!window.__rpc0) window.__rpc0 = Lec.rpc; Lec.rpc = function (fn, a) { var p = window.__rpc0.call(Lec, fn, a);
  if (fn !== 'lec_feed_me' || !ms) return p; return Promise.resolve(p).then(function (r) { return new Promise(function (res) { setTimeout(function () { res(r); }, ms); }); }); }; }"""
                # 문제 1(검수 c_seen 2번): 보관이 있는 폰이 알림 길로 들어옴 · 받기 답(읽음 0 으로 셈)이 열어 봄 답보다 2.5초 늦게 옴
                c, pg, _, p0, errs, _r = login(br, 360, 'novid', 'demo=1&fake=1&nt=1')
                adv(pg, 60)
                pg.evaluate(DELAY, 2500)
                go(pg, V2, 900)
                s1 = len(seen(pg))
                wait(pg, 2600)
                back(pg, 900)
                p = pr(pg)
                ok('문제 1 늦은 받기 답 뒤에도 목록 점 0 · «꼭 확인» 한 줄 0 · 열어 봄 1번', s1 == 1 and len(seen(pg)) == 1 and p['dot'] == 0 and not p['ntr'], (s1, len(seen(pg)), p['dot'], p['ntr']))
                n0 = json.loads(p['news0'] or '{}')
                ok('문제 1 보관(lec-news0)도 읽음 1 · un 0', n0.get('un') == 0 and all(x[1] == 1 for x in n0.get('nid', []) if x[0] == ntid(pg, 'must')), (n0.get('un'), n0.get('nid')))
                pg.evaluate(DELAY, 0)
                pg.click('.lth .nwb')
                wait(pg, 900)
                back(pg, 900)
                p = pr(pg)
                ok('문제 1 다시 드나듦 = 열어 봄 더 안 보냄 · 점 · 한 줄 0', len(seen(pg)) == 1 and p['dot'] == 0 and not p['ntr'], (len(seen(pg)), p['dot'], p['ntr']))
                ok('문제 1 콘솔 오류 0', not errs, errs[:3])
                c.close()

                # 문제 2(검수 n_six): 안 읽은 꼭 확인(3일 전) 뒤에 새 글 다섯 → 꼭 확인이 여섯째
                PUT6 = """(() => { LecMock.ntPut({k: 'must', t: '12월 수강료 납부일 안내', b: '꼭 읽어 주세요.', ago: 3 * 86400000});
                  for (let i = 0; i < 5; i++) LecMock.ntPut({k: i % 2 ? 'news' : 'info', t: '그 뒤에 올라온 글 ' + (i + 1), b: '본문', ago: (2 - i * 0.4) * 86400000}); })()"""
                for way in ('한 줄', '알림'):
                    c, pg, _, p0, errs, _r = login(br, 360, 'novid', 'demo=1&fake=1&t=1')
                    pg.evaluate(PUT6)
                    mid = ntid(pg, 'must')
                    if way == '한 줄':
                        adv(pg, 60)
                        pg.evaluate("window.__jnFeed()")
                        wait(pg, 1500)
                        p = pr(pg)
                        ok('문제 2 목록 한 줄 = 그 꼭 확인 제목', len(p['ntr']) == 1 and '12월 수강료 납부일 안내' in p['ntr'][0]['t'], p['ntr'])
                        pg.click('.ntr')
                        wait(pg, 1200)
                    else:
                        go(pg, V2, 1800)
                    p = pr(pg)
                    tt = pg.evaluate("[...document.querySelectorAll('.nwi .nwt')].map(e => e.innerText)")
                    ok('문제 2 (%s) 들어온 화면 = 다섯 + 여섯째 꼭 확인(펼침) · 열어 봄 1번(그 id)' % way,
                       p['nwi'] == 6 and tt[-1] == '12월 수강료 납부일 안내' and mid in p['open'] and len(seen(pg)) == 1 and seen(pg)[0]['ids'] == [mid],
                       (p['nwi'], tt[-1:], p['open'], seen(pg)))
                    ok('문제 2 (%s) 더 숨은 글 없음 = «더 보기» 없음 · 가로 넘침 0' % way, p['more'] == 0 and not pg.evaluate(OVER), (p['more'],))
                    back(pg, 900)
                    p = pr(pg)
                    ok('문제 2 (%s) 돌아온 목록 = 점 0 · 한 줄 0' % way, p['dot'] == 0 and not p['ntr'], (p['dot'], p['ntr']))
                    ok('문제 2 (%s) 콘솔 오류 0' % way, not errs, errs[:3])
                    c.close()
                # 문제 2 · 숨은 글이 남으면 «더 보기» 그대로: 꼭 확인(읽음) 하나 + 새 글 여섯 + 안 읽은 꼭 확인(맨 뒤)
                c, pg, _, p0, errs, _r = login(br, 360, 'novid', 'demo=1&fake=1&t=1')
                pg.evaluate("""(() => { LecMock.ntPut({k: 'must', t: '맨 뒤 꼭 확인', b: '본문', ago: 4 * 86400000});
                  LecMock.ntPut({k: 'info', t: '가운데 안내', b: '본문', ago: 3.5 * 86400000});
                  for (let i = 0; i < 5; i++) LecMock.ntPut({k: 'news', t: '새 소식 ' + (i + 1), b: '본문', ago: (2 - i * 0.4) * 86400000}); })()""")
                go(pg, V2, 1800)
                p = pr(pg)
                tt = pg.evaluate("[...document.querySelectorAll('.nwi .nwt')].map(e => e.innerText)")
                ok('문제 2 가운데 글은 건너뜀(다섯 + 맨 뒤 꼭 확인 = 6) · «더 보기» 1', p['nwi'] == 6 and '가운데 안내' not in tt and tt[-1] == '맨 뒤 꼭 확인' and p['more'] == 1, (p['nwi'], tt, p['more']))
                pg.click('.nwm')
                wait(pg, 900)
                p = pr(pg)
                tt = pg.evaluate("[...document.querySelectorAll('.nwi .nwt')].map(e => e.innerText)")
                ok('문제 2 «더 보기» = 7장 제 차례(가운데 안내가 꼭 확인 앞) · 열어 봄 되풀이 0', p['nwi'] == 7 and tt[5] == '가운데 안내' and tt[6] == '맨 뒤 꼭 확인' and p['more'] == 0 and len(seen(pg)) == 1,
                   (tt, len(seen(pg))))
                c.close()

                # R5: 보관 있는 폰(꼭 확인 읽음) · 새 «안내»가 알림으로 옴 → 그 글이 펼쳐짐 / 단추로 들어오면 전과 같음
                c, pg, _, p0, errs, _r = login(br, 360, 'novid', 'demo=1&fake=1&nt=1')
                pg.click('.lth .nwb')
                wait(pg, 900)
                back(pg, 900)
                adv(pg, 5)
                nid5 = pg.evaluate("LecMock.ntPut({k: 'info', t: '새로 올라온 안내', b: '알림으로 온 글이에요.'})")
                go(pg, V2, 2200)
                p = pr(pg)
                tt = pg.evaluate("[...document.querySelectorAll('.nwi .nwt')].map(e => e.innerText)")
                ok('R5 알림으로 온 새 안내 = 맨 위 · 펼침', tt[:1] == ['새로 올라온 안내'] and nid5 in p['open'], (tt[:1], p['open']))
                ok('R5 콘솔 오류 0', not errs, errs[:3])
                c.close()

                # R1: 꺼짐 답(nid 열쇠 있고 null) = 한 번에 꺼짐 · 속 오류(nid 열쇠 없음)는 4절처럼 그대로
                c, pg, _, p0, errs, _r = login(br, 360, 'novid', 'demo=1&fake=1&nt=1')
                go(pg, V2, 1800)
                back(pg, 900)
                pg.evaluate("LecMock.noNt(true)")
                go(pg, V2, 2200)
                p = pr(pg)
                ok('R1 끄개 끔 = 다음 받기 한 번에 꺼짐(단추 0 · #news → 목록 · 보관 지움)', p['nwbAll'] == 0 and p['h'] in ('', '#') and p['news0'] is None and not p['ntr'], (p['nwbAll'], p['h'], p['news0']))
                pg.evaluate("LecMock.noNt(false)")
                go(pg, V2, 2200)
                p = pr(pg)
                ok('R1 다시 켬 = 소식함 3장', p['h'] == '#news' and p['nwi'] == 3, (p['h'], p['nwi']))
                ok('R1 콘솔 오류 0', not errs, errs[:3])
                c.close()

                # R6 · R7: 종류 이름이 Object 기본 이름 = 버림 / 소식함에 머문 채 열어 봄 실패 → 연결이 돌아온 받기 뒤 다시 보냄
                c, pg, _, p0, errs, _r = login(br, 360, 'novid', 'demo=1&fake=1&nt=1')
                pg.evaluate("LecMock.ntPut({k: 'constructor', t: '이상한 종류', b: '본문'})")
                go(pg, V2, 2000)
                p = pr(pg)
                ok('R6 종류 constructor = 카드 안 그림 · 글자 0', p['nwi'] == 3 and '이상한 종류' not in p['txt'] and 'native code' not in p['txt'], (p['nwi'],))
                ok('R6 콘솔 오류 0', not errs, errs[:3])
                c.close()
                c, pg, _, p0, errs, _r = login(br, 360, 'novid', 'demo=1&fake=1&nt=1')
                pg.evaluate("LecMock.ntSeenFail('net')")
                go(pg, V2, 2000)
                s1 = len(seen(pg))
                pg.evaluate("LecMock.ntSeenFail('')")
                adv(pg, 60)
                pg.evaluate("navigator.serviceWorker.dispatchEvent(new MessageEvent('message', {data: {type: 'lec-open', ids: ['00000000-0002-0000-0000-0000000000a1']}}))")
                wait(pg, 1800)
                s2 = len(seen(pg))
                back(pg, 900)
                p = pr(pg)
                ok('R7 소식함에 머문 채 실패(들어온 때 + 첫 받기 답 뒤 = 두 번 다 실패) → 연결이 돌아온 받기 뒤 한 번 더 보냄 · 목록 점 · 한 줄 0', s1 >= 1 and s2 == s1 + 1 and p['dot'] == 0 and not p['ntr'], (s1, s2, p['dot'], p['ntr']))
                ok('R7 콘솔 오류 0', not errs, errs[:3])
                c.close()

                # ── 10. 선생님 «학생 화면 미리 보기» = 부품 0 · 부름 0
                c = br.new_context(viewport={'width': 1280, 'height': 900}, locale='ko-KR', timezone_id='Asia/Seoul')
                c.clock.set_fixed_time(D.FIXED)
                pg = c.new_page()
                pg.goto(base + 'class.html?demo=1&fake=1&nt=1', wait_until='load')
                wait(pg, 1500)
                lid = pg.evaluate("() => { const d = LecMock.db(); const l = d.lecture.find(x => !x.hidden) || d.lecture[0]; return l.id; }")
                pg.goto(base + 'class.html?preview=' + lid + '&demo=1&fake=1&t=1&nt=1', wait_until='load')
                fr = None
                for _ in range(60):
                    fr = [f for f in pg.frames if 'in=1' in f.url]
                    if fr:
                        fr = fr[0]
                        break
                    wait(pg, 250)
                if fr:
                    fr.wait_for_function("() => document.querySelector('#app') && document.querySelector('#app').children.length > 0 && window.__lecPvIn", timeout=15000)
                    wait(pg, 1500)
                    fr.evaluate("""(() => { window.__fs = 0; window.__fm = 0; const L = window.Lec;
                      if (L && L.feedSeen) { const f = L.feedSeen; L.feedSeen = function () { window.__fs += 1; return f.apply(this, arguments); }; }
                      if (L && L.feedMe) { const g = L.feedMe; L.feedMe = function () { window.__fm += 1; return g.apply(this, arguments); }; }
                      location.hash = '#news'; })()""")
                    wait(pg, 900)
                    fr.evaluate("location.hash = '#v=00000000-0002-0000-0000-000000000000'")
                    wait(pg, 1200)
                    pv = fr.evaluate("[document.querySelectorAll('.nwb').length, document.querySelectorAll('.ntr').length, document.querySelectorAll('.nw').length, window.__fs, window.__fm, document.querySelectorAll('.ntr.vo-rp').length, document.querySelectorAll('.nwi').length, location.hash, Object.keys(localStorage).filter(k => /news/.test(k)).length]")
                    pvon = 'PVN(12-14' in open(os.path.join(D.REPO, 'class-preview.js'), encoding='utf-8').read()
                    # 12-08 미리 보기 예시 성장일지: feedMe 는 class-preview.js 갈음(서버 0 · 공지 n = null) — 부름 수는 보지 않음 · 공지 부품 · feedSeen 0 은 그대로
                    # 12-10 히즈톡 2차(원장님 «선생님 미리보기용에서도»): 미리 보기 첫 화면에 히즈톡 «답장» 카드(.ntr.vo-rp) 하나 = 의도한 변화 → .ntr 1(그 하나가 히즈톡 카드) · 공지 .ntr 은 여전히 0
                    # 12-14 PVN(§8-277 · 원장님 «네, 보이게»): 미리 보기도 학생과 같은 소식함(공지 알림 주소 → #news · 카드 3 · 머리 단추 · 한 줄은 소식함 화면에 없음) · feedSeen 0 · 보관 0
                    if pvon:
                        ok('미리 보기(PVN) = 공지 알림 주소 → 소식함(.nw 1 · 카드 3) · .nwb · .ntr 0(소식함 화면) · feedSeen 부름 0 · 기기 보관 0', pv[7] == '#news' and pv[2] == 1 and pv[6] == 3 and pv[0] == 0 and pv[1] == 0 and pv[3] == 0 and pv[8] == 0, pv)
                    else:
                        ok('미리 보기 = .nwb · 소식함 0 · .ntr 는 히즈톡 답장 카드 1 뿐 · #news · 공지 알림 주소에도 feedSeen 부름 0', pv[0] == 0 and pv[1] == 1 and pv[5] == 1 and pv[2] == 0 and pv[3] == 0, pv)
                else:
                    ok('미리 보기 = 부품 0', False, '안쪽 화면 없음')
                c.close()

                # ── 12. 2판 재검수(jn2_review-s-2 고쳐야 함 1 · q_new 4번): 펼쳐 읽던 꼭 확인이 새 글이 온 뒤 다시 그릴 때 사라지지 않음
                TT = "[...document.querySelectorAll('.nwi')].map(e => [e.querySelector('.nwt').textContent, e.querySelector('.nwh').getAttribute('aria-expanded') === 'true'])"
                MSG = "navigator.serviceWorker.dispatchEvent(new MessageEvent('message', {data: {type: 'lec-open', ids: ['00000000-0002-0000-0000-000000000000']}}))"
                for nm, newer in (('다섯째', 4), ('여섯째', 5)):
                    c, pg, _, p0, errs, _r = login(br, 360, 'novid', 'demo=1&fake=1&t=1')
                    pg.evaluate("""(n) => { LecMock.ntPut({k: 'must', t: '읽던 꼭 확인', b: '본문을 읽는 중', ago: 3 * 86400000});
                      for (let i = 0; i < n; i++) LecMock.ntPut({k: 'info', t: '그 뒤 글 ' + (i + 1), b: '본문', ago: (2 - i * 0.3) * 86400000}); }""", newer)
                    adv(pg, 60)
                    pg.evaluate("window.__jnFeed()")
                    wait(pg, 1300)
                    pg.evaluate("LecMock.ntPut({k: 'info', t: '알림으로 온 새 안내', b: '방금'})")
                    adv(pg, 60)
                    pg.evaluate(DELAY, 2000)
                    pg.evaluate(MSG)
                    wait(pg, 600)
                    ta = pg.evaluate(TT)
                    wait(pg, 2200)
                    tb = pg.evaluate(TT)
                    pg.evaluate(DELAY, 0)
                    had = ['읽던 꼭 확인', True] in ta
                    still = [x for x in tb if x[0] == '읽던 꼭 확인']
                    ok('재검수 %s 꼭 확인: 옛 보관으로 펼쳐 읽던 카드가 새 글이 온 뒤에도 남음(펼침 그대로)' % nm, had and still and still[0][1] and tb[0][0] == '알림으로 온 새 안내',
                       (ta, tb))
                    ok('재검수 %s: 열어 봄 1번 · 다시 그린 카드 = 먼저 그린 %d장 그대로 + 새 글 1 · 콘솔 오류 0' % (nm, len(ta)), len(seen(pg)) == 1 and len(ta) == newer + 1 and len(tb) == newer + 2 and not errs, (len(seen(pg)), len(tb), errs[:2]))
                    back(pg, 900)
                    pg.click('.lth .nwb')
                    wait(pg, 1000)
                    tc = pg.evaluate(TT)
                    ok('재검수 %s: 떠났다 다시 들어오면 처음 다섯 장(+ 더 보기) — 한 번 본 글이 계속 남지 않음' % nm, len(tc) == 5 and pg.evaluate("document.querySelectorAll('.nwm').length") == 1, (len(tc), tc[-1:]))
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
