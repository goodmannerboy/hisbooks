# -*- coding: utf-8 -*-
"""JN5(12-08 · 원장님 «성장일지도 영상처럼 썸네일 형태로» · «썸네일 한 장으로») 첫 화면 일지 카드 시험(연습 서버 class-mock.js 만)
Usage:
  py -3 _check/class_jn5_e2e.py [--engine chromium|webkit] [--shots <폴더>] [--json <파일>] [--base 0d35ded]

- 세 학생(김하늘 = 영상 있는 반 · 박구름 = 결석 카드가 뜬 영상 있는 반 · 나빈칸 = 영상 없는 반) · ?demo=1&fake=1&jn=3&nt=1&bl=6
- 두 반 같은 자리(띠 아래 · «오늘» 상자 / 강의 묶음 위) · 영상 있는 반에 .jrl 0 · 새 모양 ↔ 읽은 모양(열고 돌아오면 · 다시 켜도 · up 바뀌면 다시 새)
- 한마디 빈 일지(= 수업 내용 첫 줄) · 과제 없는 일지(= «리포트 보기 ›») · 일지 없는 학생 = 카드 0 · 다섯 폭 넘침 0 · 썸네일 안 초점 0 · id 겹침 0 · 콘솔 오류 0
- 누르면 리포트(#j · JN4 폭 맞춤 .jr-fit.on) · --engine chromium 일 때만: 바탕(--base) ↔ 사본 = 일지 없는 학생 375 그림 픽셀 같음 · 첫 화면 그리기 시간(375 · 다섯 번 가운데값)
- WebKit 은 한 번에 하나만 돌릴 것
"""
import io
import argparse, json, os, statistics, subprocess, sys, tempfile, shutil, time
from urllib.parse import urlsplit

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import class_jn_delta_check as D   # noqa: E402

UA_IOS = ('Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) '
          'Version/18.1 Mobile/15E148 Safari/604.1')
Q = 'demo=1&fake=1&jn=3&nt=1&bl=6'
WHO = {'김하늘': '1234', '박구름': '3456', '나빈칸': '9090'}
R = []


def ok(name, cond, info=''):
    R.append((bool(cond), name, info))
    print('%s %s%s' % ('통과' if cond else '실패', name, (' · ' + str(info)) if info not in ('', None) else ''))


def jtitle(who):
    """12-09 카드 머리 = 리포트 제목(선생님 앱 studentTitle 꼴 · class-mock jnTitle): 성 빼고 · 받침이면 «이의» — 김하늘 → «하늘이의 성장일지»"""
    n = who[1:] if len(who) >= 3 else who
    c = ord(n[-1]) - 0xAC00
    return n + ('이의' if 0 <= c < 11172 and c % 28 else '의') + ' 성장일지'


def login(br, eng, url, w, who, mock, q=Q, dsf=None, h=None):
    mob = w < 700
    kw = dict(viewport={'width': w, 'height': h or (812 if mob else 900)}, device_scale_factor=dsf or (2 if mob else 1),
              has_touch=mob, locale='ko-KR', timezone_id='Asia/Seoul')
    if mob:
        kw['user_agent'] = UA_IOS if eng == 'webkit' else D.UA_AND
        kw['is_mobile'] = True
    c = br.new_context(**kw)
    c.clock.set_fixed_time(D.FIXED)
    errs, reqs = [], []

    def rt(route):
        u = route.request.url
        hst = urlsplit(u).hostname
        if u.startswith(('data:', 'blob:')) or hst in (None, '127.0.0.1'):
            reqs.append(u)
            return route.continue_()
        return route.abort()
    c.route('**/*', rt)
    c.route('**/class-mock.js*', lambda r: r.fulfill(status=200, body=mock, headers={
        'content-type': 'application/javascript; charset=utf-8', 'cache-control': 'no-store'}))
    pg = c.new_page()
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:200]))
    pg.on('console', lambda m: errs.append('console: ' + m.text[:200])
          if m.type == 'error' and 'Failed to load resource' not in m.text else None)
    pg.goto(url + 'class.html?' + q, wait_until='load')
    pg.wait_for_selector('#lgName', timeout=20000)
    pg.fill('#lgName', who)
    pg.fill('#lgPin', WHO[who])
    pg.wait_for_timeout(120)
    pg.click('#lgBtn')
    pg.wait_for_timeout(2200)
    b = pg.query_selector('[data-act="agree"], #consOk')
    if b and b.is_visible():
        b.click()
        pg.wait_for_timeout(1500)
    pg.wait_for_timeout(900)
    pg._errs, pg._reqs = errs, reqs
    return c, pg


CARD = r'''() => {
  const c = document.querySelector('.jrc'); const app = document.querySelector('#app');
  const kids = app ? [...app.querySelectorAll('.wrap > *')] : [];
  const o = {jrc: document.querySelectorAll('.jrc').length, jrl: document.querySelectorAll('.jrl').length,
    sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth};
  if (!c) return o;
  const r = c.getBoundingClientRect(), tb = c.querySelector('.jrc-tb'), tr = tb ? tb.getBoundingClientRect() : null;
  o.rd = c.classList.contains('rd'); o.y = Math.round(r.top + scrollY); o.h = Math.round(r.height * 10) / 10; o.w = Math.round(r.width);
  o.tb = tr ? [Math.round(tr.width * 10) / 10, Math.round(tr.height * 10) / 10] : null;
  o.tbCard = tb ? tb.querySelectorAll('.jr-card').length : -1;
  o.tbAria = tb ? tb.getAttribute('aria-hidden') : null; o.tbInert = tb ? tb.hasAttribute('inert') : false;
  o.tbFocusable = tb ? tb.querySelectorAll('a,button,input,select,textarea,[tabindex],[contenteditable]').length : -1;
  o.tbIds = tb ? tb.querySelectorAll('[id]').length : -1;
  const ids = [...document.querySelectorAll('[id]')].map(e => e.id); o.dupIds = ids.filter((v, i) => ids.indexOf(v) !== i);
  o.txt = (c.querySelector('.jrc-x') || c).innerText.replace(/\n+/g, ' / ');
  const hn = c.querySelector('.jrc-n'), hd = c.querySelector('.jrc-d'), hh = c.querySelector('.jrc-h');   /* 12-09 이름 머리 «하늘이의 성장일지 · 12.6(일)» */
  o.nm = hn ? hn.textContent : null; o.nmCut = hn ? hn.scrollWidth > hn.clientWidth + 0.5 : false;
  o.dt = hd ? hd.innerText.replace(/\n/g, '') : null; o.hdOver = hh ? hh.scrollWidth > hh.clientWidth + 0.5 : false;
  o.hdOut = hh ? [...hh.children].filter(e => !e.classList.contains('sr') && !e.classList.contains('jrc-c') && getComputedStyle(e).display !== 'none').some(e => e.getBoundingClientRect().right > hh.getBoundingClientRect().right + 0.5) : false;
  o.idx = kids.indexOf(c);
  const k = s => { const e = document.querySelector(s); return e ? kids.indexOf(e.closest('.wrap > *')) : -1; };
  o.ntsIdx = k('.nts'); o.tdyIdx = k('.tdy'); o.grpIdx = k('section.grp, .rows'); o.ntrIdx = k('.ntr');
  const wr = c.closest('.wrap').getBoundingClientRect(); o.over = r.right > wr.right + 0.5 || r.left < wr.left - 0.5;
  const x = c.querySelector('.jrc-x'); o.xOver = x ? [...x.querySelectorAll('*')].filter(e => !e.closest('.jrc-c')).some(e => { const q = e.getBoundingClientRect(); return q.width && (q.right > r.right - 0.5); }) : false;
  const m = c.querySelector('.jrc-m'); o.mLines = m ? Math.round(m.getBoundingClientRect().height / parseFloat(getComputedStyle(m).lineHeight)) : 0;
  return o; }'''


def wait_thumb(pg, ms=4000):
    t0 = time.time()
    while time.time() - t0 < ms / 1000:
        if pg.evaluate("(() => { const t = document.querySelector('.jrc-tb'); return !t || !!t.querySelector('.jr-card'); })()"):
            return True
        pg.wait_for_timeout(100)
    return False


def tab_into_thumb(pg, n=40):
    hit = 0
    pg.evaluate("document.activeElement && document.activeElement.blur && document.activeElement.blur()")
    for _ in range(n):
        pg.keyboard.press('Tab')
        if pg.evaluate("!!(document.activeElement && document.activeElement.closest && document.activeElement.closest('.jrc-tb'))"):
            hit += 1
    return hit


EDIT_FEED = r'''(fix) => { const o = JSON.parse(localStorage.getItem('lec-feed0') || 'null'); if (!o) return 'no feed';
  let best = null; for (const k in o.f.j) { const x = o.f.j[k]; if (x.kind === 'd' && x.body && (!best || x.dk > best.dk || (x.dk === best.dk && x.up > best.up))) best = x; }
  if (!best) return 'no d'; if (fix.up) best.up = fix.up; if (fix.body) Object.assign(best.body, fix.body);
  localStorage.setItem('lec-feed0', JSON.stringify(o)); return best.dk; }'''


def list_ms(pg, n=5):
    """리포트(#j) → «‹ 목록» 누름 → 리포트 화면이 걷히고 첫 화면이 들어선 순간(누른 단추가 DOM 에서 빠짐 · 영상 없는 반은 «오늘» 상자가 없어서) + 배치 강제까지 ms · n번 가운데값
    (누름은 뒤로 가기를 거쳐 다음 일감에서 그리므로 누른 직후 재면 0 이 나옴 — 처음 판이 그랬음 · MutationObserver 로 그린 순간을 잡음)"""
    out = []
    for _ in range(n):
        pg.evaluate("location.hash = '#j'")
        pg.wait_for_timeout(700)
        v = pg.evaluate("""() => new Promise(res => { const b = document.querySelector('[data-act="list"]'); if (!b) return res(-1);
          let done = false; const fin = () => { if (done || b.isConnected) return; done = true; mo.disconnect(); document.body.offsetHeight; res(performance.now() - t0); };
          const mo = new MutationObserver(fin); mo.observe(document.body, {childList: true, subtree: true});
          const t0 = performance.now(); b.click(); setTimeout(() => { if (!done) { done = true; mo.disconnect(); res(-1); } }, 3000); })""")
        pg.wait_for_timeout(500)
        if v >= 0:
            out.append(v)
    return round(statistics.median(out), 1) if out else -1, [round(x, 1) for x in out]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--engine', default='chromium')
    ap.add_argument('--shots', default='')
    ap.add_argument('--json', default='')
    ap.add_argument('--base', default='0d35ded')
    o = ap.parse_args()
    from playwright.sync_api import sync_playwright
    eng = o.engine
    port = D.free_port()
    srv = [subprocess.Popen([sys.executable, '-m', 'http.server', str(port), '--bind', '127.0.0.1', '-d', D.REPO],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)]
    tmp = None
    time.sleep(1.2)
    url = 'http://127.0.0.1:%d/' % port
    mock = D.novid_src(D.REPO)
    meas = {'eng': eng, 'card': {}, 'ys': {}}

    def shot(pg, nm, full=False):
        if o.shots:
            pg.screenshot(path=os.path.join(o.shots, nm + '.png'), full_page=full, animations='disabled')
    try:
        with sync_playwright() as pw:
            br = getattr(pw, eng).launch(args=D.FLAGS if eng == 'chromium' else [])
            try:
                # ── 1. 세 학생 · 375 · 새 모양
                for who in ('김하늘', '박구름', '나빈칸'):
                    c, pg = login(br, eng, url, 375, who, mock, dsf=3 if o.shots else None)
                    th = wait_thumb(pg)
                    m = pg.evaluate(CARD)
                    tag = '%s 375 %s' % (eng, who)
                    ok(tag + ' 카드 1 · 한 줄(.jrl) 0 · 새 모양', m['jrc'] == 1 and m['jrl'] == 0 and m.get('rd') is False, {k: m.get(k) for k in ('jrc', 'jrl', 'rd')})
                    ok(tag + ' 썸네일 = 실제 리포트 카드 1(class-jr.js 뒤 채움)', th and m.get('tbCard') == 1, m.get('tbCard'))
                    ok(tag + ' 썸네일 aria-hidden · inert · 안 초점 거리 0 · id 0 · 문서 id 겹침 0',
                       m.get('tbAria') == 'true' and m.get('tbInert') and m.get('tbFocusable') == 0 and m.get('tbIds') == 0 and not m.get('dupIds'),
                       {k: m.get(k) for k in ('tbAria', 'tbInert', 'tbFocusable', 'tbIds', 'dupIds')})
                    hv = m.get('tdyIdx', -1) >= 0
                    pos = m['idx'] > m.get('ntsIdx', -1) and (m['idx'] < m['tdyIdx'] if hv else (m.get('grpIdx', -1) < 0 or m['idx'] < m['grpIdx']))
                    ok(tag + ' 자리 = 띠 아래 · «오늘» 상자(영상 없는 반 = 강의 묶음) 위', pos, {k: m.get(k) for k in ('idx', 'ntsIdx', 'tdyIdx', 'grpIdx', 'ntrIdx')})
                    ok(tag + ' 새 카드 높이 215~245(티어 한 줄 65 까지) · 썸네일 보이는 폭 ≈92', 215 <= m['h'] <= 245 and m['tb'] and 90 <= m['tb'][0] <= 94, (m['h'], m['tb']))
                    ok(tag + ' 한마디 ≤ 3줄 · 글 칸 넘침 0 · 가로 넘침 0', m['mLines'] <= 3 and not m['xOver'] and not m['over'] and m['sw'] <= m['cw'], (m['mLines'], m['xOver'], m['sw'], m['cw']))
                    ok(tag + ' 글 = «%s · 12.6(일)»(12-09 이름 머리 · 옛 «새 성장일지» 없음) · 다음 수업 …까지 · 외 N개 · 출결 · 통과 · 재시험 낱말 0' % jtitle(who),
                       m.get('nm') == jtitle(who) and not m.get('nmCut') and '12.6(일)' in (m.get('dt') or '') and '새 성장일지' not in m['txt'] and
                       '다음 수업' in m['txt'] and '외 2개' in m['txt'] and
                       not any(s in m['txt'] for s in ('출석', '결석', '지각', '통과', '재시험')), (m.get('nm'), m.get('dt'), m['txt'][:120]))
                    meas['card'][who] = {'new_h': m['h'], 'tb_new': m['tb'], 'y': m['y']}
                    pg.evaluate("scrollTo(0, 0)")
                    if who == '김하늘':
                        shot(pg, '375_김하늘_새_한화면')
                        shot(pg, '375_김하늘_새_끝까지', True)
                    elif o.shots:
                        shot(pg, '375_%s_새' % who, True)
                    ok(tag + ' 썸네일 안 Tab 초점 0', tab_into_thumb(pg) == 0)
                    pg.evaluate("document.activeElement && document.activeElement.blur && document.activeElement.blur(); scrollTo(0, 0)")
                    # 누르면 리포트(JN4 폭 맞춤)
                    pg.click('.jrc')
                    pg.wait_for_timeout(1500)
                    j = pg.evaluate("[location.hash, document.querySelectorAll('.jr-rep .jr-card').length, document.querySelectorAll('.jr-fit.on').length, document.querySelectorAll('.jrc').length]")
                    ok(tag + ' 누르면 #j · 리포트 카드 1 · 폭 맞춤(.jr-fit.on) · 첫 화면 카드 사라짐', j[0] == '#j' and j[1] == 1 and j[2] == 1 and j[3] == 0, j)
                    ok(tag + ' 일지 화면 제목 = 카드와 같은 «%s»(12-23)' % jtitle(who), pg.inner_text('.jr-ttl') == jtitle(who), pg.inner_text('.jr-ttl'))
                    sv = pg.evaluate("localStorage.getItem('lec-jrseen0')")
                    ok(tag + ' 기기 보관 lec-jrseen0 = {h, z:1, s:«d|반|날@up»}', bool(sv) and '"z":1' in sv and '"s":"d|' in sv, (sv or '')[:90])
                    pg.click('[data-act="list"]')
                    pg.wait_for_timeout(900)
                    wait_thumb(pg)
                    m2 = pg.evaluate(CARD)
                    ok(tag + ' «‹ 목록» = 읽은 모양 · 같은 자리(띠 아래 · «오늘» 위 — 첫날 인사는 목록을 떠나면 사라져 y 는 다를 수 있음) · 높이 129~150(티어 한 줄 65 까지) · 썸네일 ≈44×56', m2.get('rd') is True and (m2['idx'] < m2['tdyIdx'] if m2.get('tdyIdx', -1) >= 0 else m2['idx'] == m['idx']) and 129 <= m2['h'] <= 150 and m2['tb'] and 42 <= m2['tb'][0] <= 46 and 54 <= m2['tb'][1] <= 58,
                       (m2.get('rd'), m2['y'], m['y'], m2['h'], m2['tb']))
                    ok(tag + ' 읽은 모양 글 = «%s · 12.6(일)» · 다음 수업 · 과제 첫 줄 · 넘침 0' % jtitle(who), jtitle(who) + ' · 12.6(일)' in m2['txt'] and '다음 수업' in m2['txt'] and not m2['xOver'] and m2['sw'] <= m2['cw'], m2['txt'][:100])
                    meas['card'][who].update({'rd_h': m2['h'], 'tb_rd': m2['tb']})
                    if who == '김하늘':
                        pg.evaluate("scrollTo(0, 0)")
                        shot(pg, '375_김하늘_읽은뒤_한화면')
                        shot(pg, '375_김하늘_읽은뒤_끝까지', True)
                        # 다시 켜도 읽음
                        pg.reload(wait_until='load')
                        pg.wait_for_timeout(2600)
                        m3 = pg.evaluate(CARD)
                        ok(tag + ' 다시 켜도 읽은 모양 유지', m3.get('rd') is True, m3.get('rd'))
                        # up 바뀜 = 다시 새
                        dk = pg.evaluate(EDIT_FEED, {'up': '2026-12-08T10:00:00+00:00'})
                        pg.reload(wait_until='load')
                        pg.wait_for_timeout(2600)
                        m4 = pg.evaluate(CARD)
                        ok(tag + ' 선생님이 고쳐 올림(up 바뀜) = 다시 새 모양', m4.get('rd') is False, (dk, m4.get('rd')))
                        # 한마디 빈 일지 = 수업 내용 첫 줄
                        pg.evaluate(EDIT_FEED, {'body': {'comment': ''}})
                        pg.reload(wait_until='load')
                        pg.wait_for_timeout(2600)
                        m5 = pg.evaluate(CARD)
                        ok(tag + ' 한마디 빈 일지 = 수업 내용 첫 줄', '현재완료 계속 용법' in m5.get('txt', ''), m5.get('txt', '')[:90])
                        # 과제 없는 일지 = «리포트 보기 ›»
                        pg.evaluate(EDIT_FEED, {'body': {'prepLines': []}})
                        pg.reload(wait_until='load')
                        pg.wait_for_timeout(2600)
                        m6 = pg.evaluate(CARD)
                        ok(tag + ' 과제 없는 일지 = «다음 수업» 칸 없음 · «리포트 보기 ›» · 높이 215~245(티어 한 줄 65 까지)', '다음 수업' not in m6.get('txt', '') and '리포트 보기' in m6.get('txt', '') and 215 <= m6.get('h', 0) <= 245, (m6.get('txt', '')[:90], m6.get('h')))
                        shot(pg, '375_김하늘_과제없음')
                        pg.evaluate(EDIT_FEED, {'body': {'lessonLines': []}})
                        pg.reload(wait_until='load')
                        pg.wait_for_timeout(2600)
                        m7 = pg.evaluate(CARD)
                        ok(tag + ' 한마디 · 수업 내용 · 과제 다 빈 일지 = «리포트 보기» · 넘침 0', '리포트 보기' in m7.get('txt', '') and m7['sw'] <= m7['cw'], m7.get('txt', '')[:90])
                        # 12-08 운영(성적 리포트 x 는 한마디가 빔): «리포트 보기»는 한 번만
                        ok(tag + ' 다 빈 일지 «리포트 보기» 한 번', m7.get('txt', '').count('리포트 보기') == 1, m7.get('txt', '')[:90])
                        shot(pg, tag.replace(' ', '_') + '_빈일지')
                    ok(tag + ' 콘솔 오류 0', not pg._errs, pg._errs[:3])
                    c.close()

                # ── 2. 다섯 폭 × 세 학생 · 넘침 0 · 카드 y
                for w in (320, 360, 375, 412, 1280):
                    for who in ('김하늘', '박구름', '나빈칸'):
                        c, pg = login(br, eng, url, w, who, mock, dsf=3 if (o.shots and who == '김하늘' and w in (320, 1280)) else None)
                        wait_thumb(pg)
                        m = pg.evaluate(CARD)
                        tag = '%s %d %s' % (eng, w, who)
                        ok(tag + ' 카드 1 · 가로 넘침 0 · 글 칸 넘침 0 · 썸네일 채움', m['jrc'] == 1 and m['sw'] <= m['cw'] and not m['xOver'] and not m['over'] and m.get('tbCard') == 1,
                           (m['sw'], m['cw'], m.get('xOver'), m.get('tbCard')))
                        ok(tag + ' 이름 머리 «%s» 다 보임 · 날짜 남음 · 머리 넘침 0(12-09)' % jtitle(who),
                           m.get('nm') == jtitle(who) and not m.get('nmCut') and not m.get('hdOut') and (m.get('dt') or '').startswith('· 12.6') and
                           (('(일)' not in m['dt']) if w < 360 else ('(일)' in m['dt'])), (m.get('nm'), m.get('nmCut'), m.get('dt'), m.get('hdOut')))
                        if w == 1280:
                            ok(tag + ' PC 카드 폭 = 아래 카드와 같은 오른쪽 끝(시험 카드가 옆에 서면 739 · 없으면 1120 · 영상 없는 반 720)', abs(m['w'] - {'김하늘': 739, '박구름': 1120, '나빈칸': 720}[who]) <= 1, m['w'])
                        meas['ys']['%d %s' % (w, who)] = [m['y'], m['h'], m['tb']]
                        if o.shots and who == '김하늘' and w in (320, 1280):
                            shot(pg, '%d_김하늘_새' % w, True)
                        ok(tag + ' 콘솔 오류 0', not pg._errs, pg._errs[:3])
                        c.close()

                # ── 3. 일지 없는 학생 = 카드 0 · class-jr.js 안 받음
                for who in ('김하늘', '나빈칸'):
                    c, pg = login(br, eng, url, 375, who, mock, q='demo=1&fake=1&jn=2&nt=1&bl=6')
                    m = pg.evaluate(CARD)
                    ok('%s 375 %s 일지 없음 = 카드 0 · 한 줄 0 · class-jr.js 안 받음' % (eng, who),
                       m['jrc'] == 0 and m['jrl'] == 0 and not any('class-jr.js' in u for u in pg._reqs), (m['jrc'], m['jrl']))
                    c.close()

                # ── 4. 바탕 ↔ 사본(Chromium 만): 일지 없는 학생 375 픽셀 · 그리기 시간
                if eng == 'chromium' and o.base:
                    tmp = tempfile.mkdtemp(prefix='jn5_base_')
                    D.extract_base(o.base, tmp)
                    oh = D.onehouse_css(tmp)   # 12-21 «한 집»: 일부러 바꾼 겉모양(모서리 · 단추 글 · 틈)은 바탕에도 입혀 «일지 없는 학생 = 그리는 것이 그대로»만 봄
                    pb = D.free_port()
                    srv.append(subprocess.Popen([sys.executable, '-m', 'http.server', str(pb), '--bind', '127.0.0.1', '-d', tmp],
                                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
                    time.sleep(1.2)
                    burl = 'http://127.0.0.1:%d/' % pb
                    bmock = D.novid_src(tmp)
                    for who in ('김하늘', '나빈칸'):
                        for q in ('demo=1&fake=1&jn=2&nt=1&bl=6', 'demo=1&fake=1'):
                            pngs, hbs = [], []
                            for u, mk in ((burl, bmock), (url, mock)):
                                c, pg = login(br, eng, u, 375, who, mk, q=q)
                                pg.add_style_tag(content='.nts-c{visibility:hidden}')   # 12-22 A8-5: 변경 띠의 펼치기 화살표(일부러 넣은 것)만 가리고 나머지가 그대로인지 봄
                                pngs.append(pg.screenshot(full_page=True, animations='disabled'))
                                hbs.append(pg.evaluate("() => { const h = document.querySelector('.lth'); return [h.getBoundingClientRect().bottom + scrollY, devicePixelRatio, h.className]; }"))
                                c.close()
                            # 12-10 W2 첫 화면 머리(의도한 변화 · 높이 64 → 68) = 머리 아래 끝 + 8px(알약 그림자 번짐)부터 맞대어 봄 · 8 이하 차 · 30점 이하는 같음(실크 바탕 반올림)
                            from PIL import Image, ImageChops
                            ia, ib = Image.open(io.BytesIO(pngs[0])).convert('RGB'), Image.open(io.BytesIO(pngs[1])).convert('RGB')
                            ya, yb = int(round((hbs[0][0] + 8) * hbs[0][1])), int(round((hbs[1][0] + 8) * hbs[1][1]))
                            hh = min(ia.size[1] - ya, ib.size[1] - yb)
                            dm = ImageChops.difference(ia.crop((0, ya, ia.size[0], ya + hh)), ib.crop((0, yb, ib.size[0], yb + hh))).convert('L').point(lambda v: 255 if v > 8 else 0) if ia.size[0] == ib.size[0] else None
                            nd = dm.histogram()[255] if dm else 10 ** 9
                            same, why = nd <= 30 and 'vo-hd' in hbs[1][2], ('머리 아래 끝 %s → %s · 다른 점 %d · 곳 %s' % (round(hbs[0][0]), round(hbs[1][0]), nd, dm.getbbox() if dm else None))
                            ok('바탕 %s%s ↔ 사본 · 375 %s 일지 없음(%s) 그림 같음(W2 머리 줄 아래)' % (o.base, ' + 한 집 CSS' if oh else '', who, q), same, why)
                    tm = {}
                    for side, u, mk in (('before', burl, bmock), ('after', url, mock)):
                        for who in ('김하늘', '나빈칸'):
                            c, pg = login(br, eng, u, 375, who, mk)
                            wait_thumb(pg)
                            tm['%s %s' % (side, who)] = list_ms(pg)
                            c.close()
                    meas['ms'] = tm
                    for who in ('김하늘', '나빈칸'):
                        b0, a0 = tm['before ' + who][0], tm['after ' + who][0]
                        ok('375 %s 첫 화면 그리기 시간 전 %.1f → 뒤 %.1f ms(늘어남 30ms 안)' % (who, b0, a0), a0 >= 0 and b0 >= 0 and a0 - b0 <= 30, (tm['before ' + who][1], tm['after ' + who][1]))
            finally:
                br.close()
    finally:
        for p in srv:
            p.terminate()
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)
    bad = [r for r in R if not r[0]]
    print('\n%s · 통과 %d · 실패 %d' % (eng, len(R) - len(bad), len(bad)))
    for r in bad:
        print('  실패: %s · %s' % (r[1], r[2]))
    if o.json:
        json.dump({'meas': meas, 'pass': len(R) - len(bad), 'fail': len(bad), 'fails': [[r[1], str(r[2])] for r in bad]},
                  open(o.json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
