# -*- coding: utf-8 -*-
"""VC1 히즈톡(12-10 원장님 «히즈톡» · «서로 대화를 주고 받을 수 있도록» · 세부 디자인 «권하는 안대로») 학생 앱 시험 — 연습 서버(class-mock.js)만
Usage:
  py -3 -B _check/class_vc1_s_e2e.py [--engine chromium|webkit|all] [--shots <폴더>] [--base bfdc898] [--nopix]

- 흐름(폰 360 · PC 1280 · 먹빛 다크): 입구(소식함 머리 «히즈톡» · 이름 시트 줄) → #say 처음 쓰기(쓰는 사람 · 받는 사람 줄 · «원장 선생님께만 보내기» · 글자 수 — 종류와 편한 때는 12-29 에 뺌) →
  보내기(흐린 말풍선 → 대화 · 두 번 눌러도 한 줄 · 실패 = «보내지 못했어요 · 다시 보내기» · 같은 보냄 번호 = 한 줄) → 흉내 학원 답 →
  소식 점 · 목록 «답장» 카드 · (소식 없는 반) 이름 동그라미 점 → 대화(좌우 말풍선 · 서명) → 이어서 쓰기(Enter 규칙 · 한글 조합 중 Enter 무시) →
  마무리 → «마무리된 대화예요 · 새로 쓰기» → 지우기 · 오류 글(«한마디» 0) · 자판 높이 맞춤(visualViewport 흉내) · 누름 자리 44 · 가로 넘침 0 · 콘솔 오류 0
- 미리 보기(선생님 «학생 화면 ↗») = 입구 0 · #say = 목록
- 목록 화면 픽셀 대조(Chromium): 바탕(--base) ↔ 사본 · 끄개 꺼짐 / 켜짐(안 읽은 답 없음) × 영상 있는 반 · 없는 반 × 360 · 1280
- 답장 폰 알림(0004 → #say)은 2차(12-10 원장님) — 이 판에 없음을 확인
- WebKit 은 한 번에 한 세션(hisbooks-cdl\\.webkit.lock)
"""
import argparse, datetime, io, os, shutil, subprocess, sys, tempfile, time
from urllib.parse import urlsplit

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import class_jn_delta_check as D   # noqa: E402

UA_IOS = ('Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) '
          'Version/18.1 Mobile/15E148 Safari/604.1')
PIN = {'최새봄': '4567', '나빈칸': '9090', '김하늘': '1234'}
R = []
LOCK = os.path.join(os.path.dirname(os.path.dirname(HERE)), '.webkit.lock')


def ok(name, cond, info=''):
    R.append((bool(cond), name, info))
    print('%s %s%s' % ('통과' if cond else '실패', name, (' · ' + str(info)[:300]) if info not in ('', None) else ''))


def login(br, eng, url, w, who, mock, q, dark=False):
    mob = w < 700
    kw = dict(viewport={'width': w, 'height': 800 if mob else 900}, device_scale_factor=2 if mob else 1,
              has_touch=mob, locale='ko-KR', timezone_id='Asia/Seoul', color_scheme='dark' if dark else 'light')
    if mob:
        kw['user_agent'] = UA_IOS if eng == 'webkit' else D.UA_AND
        kw['is_mobile'] = eng != 'firefox'
    c = br.new_context(**kw)
    c.clock.set_fixed_time(D.FIXED)
    errs = []

    def rt(route):
        u = route.request.url
        hst = urlsplit(u).hostname
        if u.startswith(('data:', 'blob:')) or hst in (None, '127.0.0.1'):
            return route.continue_()
        return route.abort()
    c.route('**/*', rt)
    c.route('**/class-mock.js*', lambda r: r.fulfill(status=200, body=mock, headers={
        'content-type': 'application/javascript; charset=utf-8', 'cache-control': 'no-store'}))
    pg = c.new_page()
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:200]))
    pg.on('console', lambda m: errs.append('console: ' + m.text[:200])
          if m.type == 'error' and 'Failed to load resource' not in m.text else None)
    pg.on('dialog', lambda d: d.accept())
    pg.goto(url + 'class.html?' + q, wait_until='load')
    pg.wait_for_selector('#lgName', timeout=20000)
    pg.fill('#lgName', who)
    pg.fill('#lgPin', PIN[who])
    pg.wait_for_timeout(120)
    pg.click('#lgBtn')
    pg.wait_for_timeout(2000)
    b = pg.query_selector('[data-act="agree"], #consOk')
    if b and b.is_visible():
        b.click()
        pg.wait_for_timeout(1400)
    pg.wait_for_timeout(800)
    pg._errs = errs
    return c, pg


P = r'''() => {
  const q = s => document.querySelector(s), qa = s => [...document.querySelectorAll(s)];
  const vis = e => { const r = e.getBoundingClientRect(); const cs = getComputedStyle(e); return r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' && cs.display !== 'none'; };
  const small = qa('#app button, #app a[href], #voBar button, #voBar textarea').filter(vis).filter(e => !e.classList.contains('vo-chip') && !e.closest('.jrc-tb') && !e.closest('.cbar'))
    .filter(e => e.closest('.vo-w, .vo-top, #voBar, .ntr.vo-rp, .vo-nb')).filter(e => e.getBoundingClientRect().height < 43.5).map(e => (e.className || e.tagName) + ':' + Math.round(e.getBoundingClientRect().height));
  const bar = q('#voBar');
  return {hash: location.hash, view: window.__voSt ? window.__voSt() : null,
    head: q('.vo-h') ? q('.vo-h').textContent : null, back: q('.vo-top .backb') ? q('.vo-top .backb').innerText.replace(/\s+/g, ' ').trim() : null,
    newBtn: !!q('.vo-tr'), form: !!q('#voF'), cards: qa('.vo-c').map(e => e.innerText.replace(/\s+/g, ' ').trim()),
    listFirst: !!(q('#voL') && q('#voFw') && (q('#voL').compareDocumentPosition(q('#voFw')) & 4) && q('#voL').children.length),
    mine: qa('.vo-m').length, acad: qa('.vo-a').length, pend: qa('.vo-p').length, fail: qa('.vo-f').length,
    sign: qa('.vo-sg').map(e => e.textContent), meta: q('.vo-meta') ? q('.vo-meta').textContent : null,
    bar: bar ? bar.getAttribute('data-k') : null, barTx: bar ? bar.innerText.replace(/\s+/g, ' ').trim() : null,
    to: q('#voTo') ? q('#voTo').textContent : null, whn: q('#voWhn') ? !q('#voWhn').hidden : null, n: q('#voN') ? q('#voN').textContent : null,
    er: q('#voEr') ? q('#voEr').textContent : null, fx: qa('.vo-fx, .vo-fr').map(e => e.innerText.replace(/\s+/g, ' ').trim()),
    hb: qa('.lth .vo-hb').length, hbd: qa('.lth .vo-hb .vo-nbd').length, hbAria: q('.lth .vo-hb') ? q('.lth .vo-hb').getAttribute('aria-label') : null,
    hbPos: /* 12-21 «한 집» 7번: 머리 «대화» · «소식» 누름 자리 위아래 -3px = 46(옛 44) */ q('.lth .vo-hb') ? (() => { const a = q('.lth .vo-hb'), n = q('.lth .nwb') || q('.lth .av'), r = a.getBoundingClientRect(), af = getComputedStyle(a, '::after'), t = parseFloat(af.top) || 0;
      return Math.round(r.height) === 40 && Math.round(r.height - 2 * t) === 46 && r.width - 2 * t >= 44 && r.right <= n.getBoundingClientRect().left - 3.5 && Math.abs(r.top + r.height / 2 - (n.getBoundingClientRect().top + n.getBoundingClientRect().height / 2)) < 1
        && (!q('.lth .nwb') || (getComputedStyle(a).font === getComputedStyle(q('.lth .nwb')).font && getComputedStyle(a).backgroundColor === getComputedStyle(q('.lth .nwb')).backgroundColor && Math.round(q('.lth .nwb').getBoundingClientRect().height) === 40)); })() : null,
    hh: q('.lth') ? q('.lth').className : null,
    nb: qa('.vo-nb').length, nbd: qa('.vo-nbd').length, nwd: qa('.nwd').length, rp: qa('.ntr.vo-rp').length, avd: qa('.vo-avd').length,
    txt: document.body.innerText, sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, small: small,
    chipH: qa('.vo-chip').filter(vis).map(e => Math.round(e.getBoundingClientRect().height)),
    mR: (q('.vo-m .vo-b') && q('.vo-w')) ? Math.round(q('.vo-w').getBoundingClientRect().right - q('.vo-m .vo-b').getBoundingClientRect().right) : null,
    aL: (q('.vo-a .vo-b') && q('.vo-w')) ? Math.round(q('.vo-a .vo-b').getBoundingClientRect().left - q('.vo-w').getBoundingClientRect().left) : null,
    mBg: q('.vo-m .vo-b') ? getComputedStyle(q('.vo-m .vo-b')).backgroundColor : null,
    barB: bar ? Math.round(innerHeight - bar.getBoundingClientRect().bottom) : null, dk: document.documentElement.classList.contains('dk')};
}'''
BAN = ('한마디', '입력 중', '읽음 1', '—')


def p(pg):
    return pg.evaluate(P)


def wait(pg, ms):
    pg.wait_for_timeout(ms)


def adv(pg, sec=60):
    """고정 시계를 앞으로(서버 now 가 p_after 와 같으면 앱이 빈 답으로 보고 버림 · class_jn2_e2e 와 같은 꼴)"""
    t = getattr(pg, '_jt', D.FIXED) + datetime.timedelta(seconds=sec)
    pg._jt = t
    pg.context.clock.set_fixed_time(t)


def clean(tag, x):
    ok(tag + ' «한마디» · 입력 중 · 읽음 1 · 줄표 0 · 가로 넘침 0 · 누름 자리 44 미만 0', not any(b in x['txt'] for b in BAN) and x['sw'] <= x['cw'] and not x['small'],
       ([b for b in BAN if b in x['txt']], x['sw'], x['cw'], x['small'][:6]))


HD = r"""() => {
  const h = document.querySelector('.lth'), wm = h.querySelector('.wm'), cs = getComputedStyle(h), ws = getComputedStyle(wm);
  const pill = h.querySelector('.vo-hb') || h.querySelector('.nwb'), av = h.querySelector('.av > span');
  const p = pill ? getComputedStyle(pill) : null, a = av ? getComputedStyle(av) : null;
  const path = wm.querySelector('path'), pf = path ? getComputedStyle(path).fill : '';
  const W = document.documentElement.clientWidth, last = h.querySelector('.av') || pill;
  return {cls: h.className, pos: cs.position, top: cs.top, H: Math.round(h.getBoundingClientRect().height), hT: Math.round(h.getBoundingClientRect().top), hB: Math.round(h.getBoundingClientRect().bottom),
    bg: cs.backgroundColor, sh: cs.boxShadow, bdf: [cs.backdropFilter, cs.webkitBackdropFilter].filter(Boolean).join('|') || 'none', anyBdf: [...h.querySelectorAll('*')].concat([h]).some(e => { const c = getComputedStyle(e); return (c.backdropFilter && c.backdropFilter !== 'none') || (c.webkitBackdropFilter && c.webkitBackdropFilter !== 'none'); }),
    wmT: ws.transform, wmTr: ws.transitionDuration, wmF: ws.filter, wmW: Math.round(wm.getBoundingClientRect().width * 10) / 10, fill: pf,
    pBg: p ? p.backgroundColor : null, pBd: p ? p.borderTopColor : null, pFg: p ? p.color : null, pSh: p ? p.boxShadow : null,
    aBg: a ? a.backgroundColor : null, aSh: a ? a.boxShadow : null, aFg: a ? a.color : null,
    sw: document.documentElement.scrollWidth, cw: W, rGap: last ? Math.round((W - last.getBoundingClientRect().right) * 10) / 10 : null,
    oneRow: new Set([...h.querySelectorAll('.vo-hb, .nwb, .av')].map(e => Math.round(e.getBoundingClientRect().top + e.getBoundingClientRect().height / 2))).size === 1,
    cbar: document.querySelectorAll('#cbar').length, sy: Math.round(scrollY)};
}"""


def hdr_w2(pg, tag, dark):
    """12-10 W2 머리: 붙는 머리 · 내리면 선 + 워드마크 .78 · 흐림 없음 · 다크 색 · 첫 화면 작은 막대 없음"""
    pg.evaluate("window.scrollTo(0, 0)")
    wait(pg, 400)
    a = pg.evaluate(HD)
    pg.evaluate("window.scrollTo(0, 420)")
    wait(pg, 600)
    b = pg.evaluate(HD)
    pg.evaluate("window.scrollTo(0, 0)")
    wait(pg, 600)
    c = pg.evaluate(HD)
    ok(tag + ' W2 머리: 붙는 머리(sticky · top -12 · 높이 68) · 맨 위 = 선 없음 · 워드마크 그대로 · 한 줄 · 가로 넘침 0 · 오른쪽 여백 침범 0 · 첫 화면 작은 막대 0',
       a['pos'] == 'sticky' and a['top'] == '-12px' and a['H'] == 68 and 'vo-hk' not in a['cls'] and a['wmT'] == 'none' and a['oneRow'] and a['sw'] <= a['cw'] and a['rGap'] >= 19.5 and a['cbar'] == 0,
       {k: a[k] for k in ('pos', 'top', 'H', 'cls', 'wmT', 'oneRow', 'sw', 'cw', 'rGap', 'cbar')})
    ok(tag + ' W2 머리: 내리면 붙음(위 -12 · 아래 56) · 아래 가는 선 1px · 워드마크 .78 · 180ms · 다시 올리면 원래대로',
       b['hT'] == -12 and b['hB'] == 56 and 'vo-hk' in b['cls'] and ' 1px 0px' in b['sh'] and 'matrix(0.78, 0, 0, 0.78, 0, 0)' == b['wmT'] and b['wmTr'] in ('0.18s', '180ms')
       and 'vo-hk' not in c['cls'] and c['wmT'] == 'none',
       {k: b[k] for k in ('hT', 'hB', 'cls', 'sh', 'wmT', 'wmTr')})
    ok(tag + ' W2 머리: 유리 흐림(backdrop-filter) 없음 · 불투명 바탕', not a['anyBdf'] and a['bg'] in ('rgb(248, 244, 229)', 'rgb(14, 19, 17)'), (a['bdf'], a['bg']))
    if dark:
        ok(tag + ' W2 다크: 바탕 #0E1311 · 알약 #161C19 · 테 샴페인 .22 · 글 #F2ECDF · 그림자 없음 · 워드마크 샴페인 + 그림자 하나 · 이름 샴페인 테 · 내린 선 샴페인 .22',
           a['bg'] == 'rgb(14, 19, 17)' and a['pBg'] == 'rgb(22, 28, 25)' and a['pBd'] == 'rgba(231, 211, 160, 0.22)' and a['pFg'] == 'rgb(242, 236, 223)' and a['pSh'] == 'none'
           and a['fill'] == 'rgb(231, 211, 160)' and a['wmF'].count('drop-shadow') == 1 and a['aBg'] == 'rgb(22, 28, 25)' and 'rgba(231, 211, 160, 0.4)' in (a['aSh'] or '') and 'rgba(231, 211, 160, 0.22)' in b['sh'],
           {k: a[k] for k in ('bg', 'pBg', 'pBd', 'pFg', 'pSh', 'fill', 'wmF', 'aBg', 'aSh')})
    # 12-21 «한 집» 6번: 머리 알약 그림자 = 가는 그림자 하나(--e1-sh · 옛 두 겹 rgba(31,42,36,.06))
    else:
        ok(tag + ' W2 밝게: 바탕 #F8F4E5 · 알약 면 = 입체 층 · 대화 · 소식 · 이름의 테가 하나(12-29 황동 .78) · 글 딥그린 · 바깥 그림자 2겹 · 워드마크 그러데이션 + 돋을새김 그림자 2 · 내린 선 금선 .42',
           a['bg'] == 'rgb(248, 244, 229)' and a['pBg'] == 'rgb(253, 251, 243)' and a['pBd'] == 'rgba(0, 0, 0, 0)' and a['pFg'] == 'rgb(23, 71, 48)' and a['pSh'] == 'rgb(255, 255, 255) 0px 0.5px 0px 0px inset, rgba(176, 140, 66, 0.78) 0px 0px 0px 0.75px, rgba(88, 72, 36, 0.15) 1px 2px 3px 0px, rgba(88, 72, 36, 0.2) 2px 6px 11px -4px'
           and len(set(pg.evaluate("[...document.querySelectorAll('.lth.vo-hd .vo-hb, .lth.vo-hd .nwb, .lth.vo-hd .av>span')].map(e => getComputedStyle(e).boxShadow)"))) == 1
           and 'url(' in a['fill'] and 'k3Wm' in a['fill'] and a['wmF'].count('drop-shadow') == 2 and a['aBg'] == 'rgb(253, 251, 243)' and a['aSh'] == a['pSh'] and 'rgba(157, 129, 72, 0.42)' in b['sh'],
           {k: a[k] for k in ('bg', 'pBg', 'pBd', 'pFg', 'pSh', 'fill', 'wmF', 'aBg', 'aSh')})


def dot_corner(pg):
    return pg.evaluate("""(() => { const b = document.querySelector('.lth .vo-hb'), d = b && b.querySelector('.vo-nbd'); if (!d) return false;
      const r = b.getBoundingClientRect(), q = d.getBoundingClientRect(), cs = getComputedStyle(d);
      return Math.round(q.width) === 7 && Math.abs(q.top - (r.top - 1)) < 0.6 && Math.abs(q.right - r.right) < 0.6 && / 0px 0px 0px 2px/.test(cs.boxShadow); })()""")


def pv_sticky(pg, fr, shots):
    """미리 보기 틀 안: 같은 W2 머리 · 틀 안에서 내리면 틀 위에 붙음(틀 밖으로 안 새어 나감) · 그림"""
    a = fr.evaluate(HD)
    fe = pg.query_selector('iframe')
    box = fe.bounding_box() if fe else None
    fr.evaluate("window.scrollTo(0, 420)")
    wait(pg, 600)
    b = fr.evaluate(HD)
    hb = fr.evaluate("(() => { const r = document.querySelector('.lth').getBoundingClientRect(); return [r.top, r.bottom]; })()")
    ok('미리 보기: 같은 W2 머리(붙는 머리 · 대화 알약) · 틀 안에서 내리면 틀 위에 붙음 · 선 · 축소 · 흐림 없음',
       a['pos'] == 'sticky' and 'vo-hd' in a['cls'] and (b['sy'] == 0 or (b['hT'] == -12 and 'vo-hk' in b['cls'] and 'matrix(0.78' in b['wmT'])) and not a['anyBdf'] and a['sw'] <= a['cw'],
       (a['pos'], a['cls'], b['sy'], b['hT'], b['cls'], hb, box))
    fr.evaluate("window.scrollTo(0, 0)")
    wait(pg, 500)
    if shots or os.environ.get('W2_SHOTS'):
        d = os.environ.get('W2_SHOTS') or shots
        pg.screenshot(path=os.path.join(d, 'w2_live_preview.png'), animations='disabled')


def flow(br, eng, url, mock, w, dark, shots, full):
    mob = w < 700
    kind = 'dark' if dark else ('phone' if mob else 'pc')
    tag = '%s %d%s' % (eng, w, ' 다크' if dark else '')

    def shot(pg, nm, fullp=False):
        if shots:
            pg.screenshot(path=os.path.join(shots, 's_%s_%s.png' % (kind, nm)), full_page=fullp, animations='disabled')
    # ── 1. 입구(소식 켬 · 영상 있는 반)
    c, pg = login(br, eng, url, w, '최새봄', mock, 'demo=1&fake=1&t=1&vo=1&nt=1', dark)
    pg.evaluate("LecMock.voReset()")
    x = p(pg)
    ok(tag + ' 목록: 답장 카드 0 · 소식 점 0 · 이름 점 0(안 읽은 답 없음)', x['rp'] == 0 and x['avd'] == 0, (x['rp'], x['nwd'], x['avd']))
    # 12-10 첫 화면 머리 «히즈톡»(«소식» 왼쪽 · 같은 꼴 · 점 0) → #say → 뒤로 = 첫 화면
    ok(tag + ' 첫 화면 머리 W2 «대화» 흰 알약 1 · «소식» 왼쪽 같은 줄 · 높이 40 · 누름 자리 44 · 글꼴 · 바탕 = «소식» · 점 0 · aria «대화(히즈톡)»',
       x['hb'] == 1 and x['hbPos'] and x['hbd'] == 0 and x['hbAria'] == '대화(히즈톡)' and pg.evaluate("document.querySelector('.lth .vo-hb').textContent") == '대화' and 'vo-hd' in (x['hh'] or ''), (x['hb'], x['hbPos'], x['hbd'], x['hbAria'], x['hh']))
    hdr_w2(pg, tag, dark)
    shot(pg, 'home_top')
    pg.click('.lth .vo-hb')
    wait(pg, 900)
    x = p(pg)
    ok(tag + ' 머리 «히즈톡» → #say(머리 «목록 | 히즈톡» · 처음 쓰기)', x['hash'] == '#say' and x['head'] == '히즈톡' and x['back'] == '목록' and x['form'], (x['hash'], x['head'], x['back']))
    pg.click('[data-act="voback"]')
    wait(pg, 900)
    x = p(pg)
    ok(tag + ' 히즈톡 «‹ 목록» → 첫 화면(주소 빈칸 · 목록 화면 · 머리 «히즈톡» 다시 보임)', x['hash'] == '' and x['view']['view'] == 'list' and x['hb'] == 1, (x['hash'], x['view'], x['hb']))
    pg.click('.top .av')
    wait(pg, 700)
    st = pg.evaluate("[...document.querySelectorAll('.msh .cell .ct')].map(e => e.textContent)")
    # 12-10 v33.414: 머리 «대화» 알약으로 들어가므로 이름 시트의 히즈톡 줄은 뺐다(원장님 «여기에 왜 또 대화가 있어? 헤더로 올렸는데»)
    gx = pg.evaluate("(() => { const a = document.querySelector('.msh [data-act=\"merec\"]'), g = a && a.parentElement; return {n: g ? g.children.length : -1, say: document.querySelectorAll('.msh [data-act=\"mesay\"]').length}; })()")
    ok(tag + ' 이름 시트에 히즈톡 줄 없음 · «기록 안내» 혼자 한 묶음(히즈톡 넣기 전 모양)', not any('히즈톡' in t or '학원과 대화' in t for t in st) and '기록 안내' in st and gx['n'] == 1 and gx['say'] == 0, (st, gx))
    shot(pg, 'sheet')
    pg.keyboard.press('Escape')
    wait(pg, 500)
    pg.evaluate("location.hash = ''")
    wait(pg, 800)
    pg.evaluate("location.hash = '#news'")
    wait(pg, 900)
    x = p(pg)
    # 12-10 v33.414: 소식 머리 «히즈톡» 캡슐 뺌(원장님 «빼») — 머리 = «‹ 목록» 만(히즈톡 넣기 전 모양)
    nh = pg.evaluate("(() => { const t = document.querySelector('.wrap > .top'); return t ? [...t.children].map(e => e.className.split(' ')[0] + ':' + e.textContent.trim()).join('|') : null; })()")
    ok(tag + ' 소식 머리에 히즈톡 캡슐 없음 · 머리 = «‹ 목록» 만', x['nb'] == 0 and nh == 'backb:‹목록|sp:', (x['nb'], nh))
    shot(pg, 'news')
    pg.evaluate("location.hash = ''")
    wait(pg, 800)
    pg.click('.lth .vo-hb')
    wait(pg, 900)
    x = p(pg)
    ok(tag + ' 머리 «대화» → #say · «‹ 목록» · 고르는 칸 없이 바로 쓰기 · 받는 사람 줄이 처음부터 보임(12-29)', x['hash'] == '#say' and x['back'] == '목록' and x['to'] == '담당 선생님(Joey)과 원장 선생님이 읽어요' and not pg.query_selector('[data-act="vocat"],[data-act="vowhn"],#voWhn') and '어떤 이야기' not in x['txt'], (x['back'], x['to']))
    clean(tag + ' #say 처음', x)
    # ── 2. 처음 쓰기 칸
    pg.click('[data-act="vosend"]')
    x = p(pg)
    ok(tag + ' 아무것도 안 고르고 보내기 = «쓰는 사람을 골라 주세요.»', x['er'] == '쓰는 사람을 골라 주세요.', x['er'])
    pg.click('[data-act="vowho"][data-v="p"]')
    prv = lambda q: q.evaluate("(() => { const b = document.querySelector('[data-act=voprv]'), r = b.getBoundingClientRect(); return [b.getAttribute('role'), b.getAttribute('aria-checked'), Math.round(r.height) >= 44]; })()")
    for on, want in (('true', '원장 선생님만 읽어요'), ('false', '담당 선생님(Joey)과 원장 선생님이 읽어요')):
        pg.click('[data-act="voprv"]')
        ok(tag + ' «원장 선생님께만 보내기» %s → 받는 사람 줄 · 스위치 · 높이 44 이상' % on, p(pg)['to'] == want and prv(pg) == ['switch', on, True], (p(pg)['to'], prv(pg)))
    pg.fill('#voTx', '가')
    pg.click('[data-act="vosend"]')
    x = p(pg)
    ok(tag + ' 한 글자 = «두 글자 이상 써 주세요.» · 글자 수 1/500', x['er'] == '두 글자 이상 써 주세요.' and x['n'] == '1/500', (x['er'], x['n']))
    pg.fill('#voTx', '13강 숙제 범위가 어디까지인지 궁금해요.')
    shot(pg, 'say', True)
    # 쓰다 만 글 = 이 폰에 잠깐(다시 들어와도 그대로)
    pg.evaluate("location.hash = ''")
    wait(pg, 700)
    pg.evaluate("location.hash = '#say'")
    wait(pg, 900)
    ok(tag + ' 쓰다 만 글 · 받는 사람이 다시 들어와도 그대로', pg.evaluate("document.getElementById('voTx').value") == '13강 숙제 범위가 어디까지인지 궁금해요.' and
       prv(pg)[1] == 'false')
    # 12-29: 앞 판에서 쓰다 만 글(옛 종류 셋) = «원장 선생님께만 보내기»가 켜진 채로 되살아남(담당 선생님께 새어 나가지 않음)
    p2 = pg.context.new_page()   # 새로 여는 것은 딴 창에서(이 창의 연습 공지 상태를 안 건드림)
    p2.goto(pg.url, wait_until='load')
    p2.wait_for_selector('#voTx')
    for c0, on in (('thx', 'true'), ('talk', 'true'), ('idea', 'true'), ('ask', 'false')):
        p2.evaluate("c => { const o = JSON.parse(localStorage.getItem('lec-vo-draft')); o.c = c; localStorage.setItem('lec-vo-draft', JSON.stringify(o)); }", c0)
        p2.reload()
        p2.wait_for_selector('#voTx')
        ok(tag + ' 옛 쓰다 만 글 %s → «원장 선생님께만» %s · 글 그대로' % (c0, on), prv(p2)[1] == on and p2.evaluate("document.getElementById('voTx').value.length") > 10, prv(p2))
    p2.close()
    # ── 3. 보내기 · 두 번 눌러도 한 줄
    pg.evaluate("() => { const b = document.querySelector('[data-act=vosend]'); b.click(); b.click(); }")
    wait(pg, 1200)
    x = p(pg)
    rows = pg.evaluate("LecMock.voRows()")
    ok(tag + ' 보냄 → 대화(#say=<id>) · 내 말풍선 1 · 서버 줄 1(두 번 눌러도) · 보냄 번호 실림', x['hash'].startswith('#say=') and not x['hash'].startswith('#say=c:') and x['mine'] == 1 and len(rows) == 1 and rows[0]['cid'] and rows[0]['who'] == 'p',
       (x['hash'], x['mine'], len(rows)))
    ok(tag + ' 대화: 머리 «새로 쓰기» · 맨 위 «선생님께 · 12월 8일» · 기다림 줄', x['newBtn'] and x['meta'] == '선생님께 · 12월 8일' and x['bar'] == 'wait', (x['meta'], x['bar'], x['barTx']))
    cid = rows[0]['cid']
    again = pg.evaluate("(c) => Lec.voicePut(new URLSearchParams(location.search).get('x') || JSON.parse(localStorage.getItem('lec-key') || 'null'), 'ask', '13강 숙제 범위가 어디까지인지 궁금해요.', 'p', '', null, c)", cid)
    ok(tag + ' 같은 보냄 번호로 다시 = 같은 대화(again) · 줄 그대로 1', len(pg.evaluate("LecMock.voRows()")) == 1 and again.get('again') is True and again.get('id') == rows[0]['id'], again)
    cv = rows[0]['id']
    # ── 4. 보내지 못함 → 다시 보내기(같은 번호) · 고쳐 쓰기
    pg.evaluate("LecMock.voFail('net')")
    pg.evaluate("location.replace('#say')")
    wait(pg, 800)
    pg.click('[data-act="voprv"]')
    pg.fill('#voTx', '토요일 자습실을 열어 주시면 좋겠어요.')
    pg.click('[data-act="vosend"]')
    wait(pg, 1200)
    x = p(pg)
    ok(tag + ' 인터넷 실패 = 흐린 말풍선 + «보내지 못했어요 · 다시 보내기» · 글 남음', x['hash'].startswith('#say=c:') and x['fail'] == 1 and x['fx'] and x['fx'][0] == '보내지 못했어요 · 다시 보내기' and '토요일 자습실' in x['txt'], x['fx'])
    if full:
        shot(pg, 'fail')
    pg.evaluate("LecMock.voFail(null)")
    pg.click('[data-act="voretry"]')
    wait(pg, 1200)
    x = p(pg)
    rows = pg.evaluate("LecMock.voRows()")
    ok(tag + ' 다시 보내기 → 대화로 · 서버 줄 2(한 번만)', x['hash'].startswith('#say=') and not x['hash'].startswith('#say=c:') and len(rows) == 2 and x['fail'] == 0, (x['hash'], len(rows)))
    pg.evaluate("LecMock.voFail('day')")
    pg.evaluate("location.replace('#say')")
    wait(pg, 800)
    pg.click('[data-act="voprv"]')
    pg.fill('#voTx', '오늘 설명 정말 고마웠어요.')
    pg.click('[data-act="vosend"]')
    wait(pg, 1000)
    x = p(pg)
    ok(tag + ' 하루 셋 넘음 = «보내지 못했어요 · 고쳐 쓰기» + 까닭 글', x['fx'][:2] == ['보내지 못했어요 · 고쳐 쓰기', '새 대화는 하루 세 번까지 시작할 수 있어요. 내일 다시 써 주세요.'], x['fx'])
    pg.evaluate("LecMock.voFail(null)")
    pg.click('[data-act="voedit"]')
    wait(pg, 900)
    x = p(pg)
    ok(tag + ' 고쳐 쓰기 → 처음 쓰기 칸에 글 · «원장 선생님께만» 그대로', x['hash'] == '#say' and pg.evaluate("document.getElementById('voTx').value") == '오늘 설명 정말 고마웠어요.' and
       prv(pg)[1] == 'true', (x['hash'], prv(pg)))
    errs = pg.evaluate("Object.keys(Lec.VOICE_ERR).map(k => Lec.voiceErr(k)).concat([Lec.voiceErr('len', true), Lec.voiceErr('day', true)])")
    ok(tag + ' 오류 글 = 값마다 짧은 글 · «한마디» · 기한 약속 0', all(errs) and not any('한마디' in e or '까지 답' in e for e in errs), errs)
    # ── 5. 학원 답 → 점 · 답장 카드
    pg.evaluate("location.hash = ''")
    wait(pg, 700)
    pg.evaluate("(id) => LecMock.voReply(id, '범위는 13강 04~16번까지예요. 워크북 쓰기 칸도 함께 해 오세요.', 'Joey')", cv)
    adv(pg)
    pg.evaluate("window.__jnFeed()")
    wait(pg, 1300)
    x = p(pg)
    ok(tag + ' 답이 옴 → 소식 점 · 목록 «답장 · 히즈톡에 답이 왔어요 ›» 카드', x['nwd'] >= 1 and x['rp'] == 1 and '히즈톡에 답이 왔어요' in x['txt'], (x['nwd'], x['rp']))
    ok(tag + ' 답이 옴 → 첫 화면 머리 «대화» 점 1(알약 오른쪽 위 모서리) · aria «대화(히즈톡) · 새 답장 있음» · 숫자 배지 0', x['hbd'] == 1 and x['hbAria'] == '대화(히즈톡) · 새 답장 있음' and dot_corner(pg) and
       pg.evaluate("document.querySelector('.lth .vo-hb').textContent") == '대화', (x['hbd'], x['hbAria']))
    # 12-10 v33.415 원장님 «점은 D-day 표시와 같은 빨간색으로»: 머리 «대화» · «소식» 점 = D-day 링 진도 색(입체 K3 부터 밝게 #C4304F · 다크 #E0566F) · 7px · 바탕색 2px 테 그대로 · 답장 카드 점은 그대로
    dc = pg.evaluate("""(() => { const bg = s => s ? getComputedStyle(s).backgroundColor : null;
      const r = document.querySelector('.rg56 .rgP'), d = document.querySelector('.lth .vo-hb .vo-nbd'), n = document.querySelector('.lth .nwd'), v = document.querySelector('.ntr.vo-rp .vo-dot');
      return {hb: bg(d), nw: bg(n), ring: r ? getComputedStyle(r).stroke : null, w: d ? Math.round(d.getBoundingClientRect().width) : 0, sh: d ? getComputedStyle(d).boxShadow : '', rp: bg(v)}; })()""")
    ok(tag + ' 머리 점 색 = D-day 링 빨강(대화 · 소식 둘 다 · 링이 있으면 링과 같은 값) · 7px · 2px 테 · 답장 카드 점은 딥그린/샴페인 그대로',
       dc['hb'] == ('rgb(224, 86, 111)' if dark else 'rgb(196, 48, 79)') and dc['nw'] in (None, dc['hb']) and (dc['ring'] is None or dc['ring'] == dc['hb']) and dc['w'] == 7
       and ' 0px 0px 0px 2px' in dc['sh'] and ('rgb(248, 244, 229)' in dc['sh'] if not dark else 'rgb(14, 19, 17)' in dc['sh'])
       and dc['rp'] in (None, 'rgb(231, 211, 160)' if dark else 'rgb(12, 70, 49)'), dc)
    if full:
        shot(pg, 'home_top_dot')
    if full:
        shot(pg, 'list_reply')
    pg.click('.ntr.vo-rp')
    wait(pg, 1200)
    x = p(pg)
    ok(tag + ' 답장 카드 → #say · 목록이 쓰는 칸 위 · «답이 왔어요» 카드', x['hash'] == '#say' and x['listFirst'] and any('답이 왔어요' in t for t in x['cards']), (x['listFirst'], x['cards'][:2]))
    ok(tag + ' 열면 읽음(p_seen) → 안 읽은 답 0', pg.evaluate("window.__voSt().un") == 0 and any(cl.get('seen') for cl in pg.evaluate("LecMock.voCalls()") if cl['fn'] == 'me'))
    pg.click('.vo-c[data-vid="%s"]' % cv)
    wait(pg, 1000)
    x = p(pg)
    ok(tag + ' 대화: 내 글 오른쪽 · 학원 왼쪽 · 서명 «Joey 선생님 · 12월 8일 19:2x» · 입력 줄', x['mine'] == 1 and x['acad'] == 1 and len(x['sign']) == 1 and x['sign'][0].startswith('Joey 선생님 · 12월 8일 19:') and x['bar'] == 'in' and
       x['mR'] is not None and x['mR'] <= 1 and x['aL'] is not None and x['aL'] <= 1, (x['sign'], x['bar'], x['mR'], x['aL']))
    ok(tag + ' 내 말풍선 = 딥그린 채움' + (' (다크 #1F6F4F)' if dark else ''), x['mBg'] == ('rgb(31, 111, 79)' if dark else 'rgb(24, 73, 49)'), x['mBg'])
    clean(tag + ' 대화', x)
    shot(pg, 'talk')
    # 자판 높이 맞춤(visualViewport 흉내)
    vb = pg.evaluate("""() => { const vv = window.visualViewport; const h = innerHeight - 300;
      try { Object.defineProperty(window, 'visualViewport', {configurable: true, value: {height: h, offsetTop: 0, addEventListener() {}}}); } catch (e) { return 'x'; }
      const r = window.__voVV(); Object.defineProperty(window, 'visualViewport', {configurable: true, value: vv}); const r2 = window.__voVV(); return [r, r2]; }""")
    ok(tag + ' 자판이 올라오면 입력 줄도 자판 위(300px) · 내리면 제자리', vb == ['300px', ''], vb)
    # ── 6. 이어서 쓰기 · 한글 조합 중 Enter
    pg.fill('#voIn', '네, 알겠습니다')
    pg.evaluate("() => { const t = document.getElementById('voIn'); t.dispatchEvent(new KeyboardEvent('keydown', {key: 'Enter', keyCode: 229, isComposing: true, bubbles: true, cancelable: true})); }")
    wait(pg, 300)
    ok(tag + ' 한글 조합 중 Enter = 보내지 않음', p(pg)['pend'] == 0 and len(pg.evaluate("LecMock.voRows()")) == 3)
    pg.focus('#voIn')
    if mob:
        pg.keyboard.press('Enter')
        wait(pg, 300)
        ok(tag + ' 폰 Enter = 줄바꿈(보내지 않음)', len(pg.evaluate("LecMock.voRows()")) == 3 and '\n' in pg.evaluate("document.getElementById('voIn').value"))
        pg.fill('#voIn', '네, 알겠습니다. 감사합니다!')
        pg.keyboard.press('Control+Enter')
    else:
        pg.keyboard.press('Shift+Enter')
        ok(tag + ' PC Shift+Enter = 줄바꿈', len(pg.evaluate("LecMock.voRows()")) == 3)
        pg.fill('#voIn', '네, 알겠습니다. 감사합니다!')
        pg.keyboard.press('Enter')
    wait(pg, 1200)
    x = p(pg)
    ok(tag + ' 이어서 쓰기 보냄(%s) → 내 말풍선 2 · 기다림 줄 · 서버 줄 4' % ('Ctrl+Enter' if mob else 'Enter'), x['mine'] == 2 and x['bar'] == 'wait' and len(pg.evaluate("LecMock.voRows()")) == 4, (x['mine'], x['bar']))
    # 새 답 → 맨 아래로 · 마무리
    pg.evaluate("(id) => { LecMock.voReply(id, '좋아요. 수업 때 봐요.', '원장'); LecMock.voClose(id); }", cv)
    pg.evaluate("window.scrollTo(0, 0); window.__voLoad()")
    wait(pg, 1300)
    x = p(pg)
    at_bottom = pg.evaluate("Math.abs(document.documentElement.scrollHeight - innerHeight - scrollY) < 4 || document.documentElement.scrollHeight <= innerHeight + 2")
    ok(tag + ' 새 답 → 학원 말풍선 2 · 원장님 서명 «원장 선생님 · …» · 맨 아래로', x['acad'] == 2 and x['sign'][-1].startswith('원장 선생님 · ') and at_bottom, (x['sign'], at_bottom))
    ok(tag + ' 마무리 → 입력 줄 대신 «마무리된 대화예요 · 새로 쓰기»', x['bar'] == 'end' and x['barTx'] == '마무리된 대화예요 · 새로 쓰기', x['barTx'])
    if full:
        shot(pg, 'talk_end')
    pg.click('#voBar [data-act="vonew"]')
    wait(pg, 900)
    x = p(pg)
    ok(tag + ' 새로 쓰기 → #say 처음 쓰기(초점 = 글 칸)', x['hash'] == '#say' and pg.evaluate("document.activeElement && document.activeElement.id") == 'voTx', x['hash'])
    # ── 7. 지우기(학원이 보기 전)
    pg.click('[data-act="voprv"]')
    pg.fill('#voTx', '지울 글이에요. 시험용.')
    pg.click('[data-act="vosend"]')
    wait(pg, 1200)
    n0 = len([r for r in pg.evaluate("LecMock.voRows()") if not r.get('gone')])
    pg.click('[data-act="vodel"]')
    wait(pg, 1200)
    x = p(pg)
    n1 = len([r for r in pg.evaluate("LecMock.voRows()") if not r.get('gone')])
    ok(tag + ' 지우기(확인 뒤) → #say · 서버 줄 하나 빠짐', x['hash'] == '#say' and n1 == n0 - 1, (x['hash'], n0, n1))
    ok(tag + ' 내 대화 카드 = 종류 · 상태(마무리됨 · 보냈어요) · 숫자 배지 0', any(t.startswith('선생님께 마무리됨') for t in x['cards']) and any(t.startswith('원장 선생님께 보냈어요') for t in x['cards']), x['cards'])
    if full:
        shot(pg, 'say_list', True)
    ok(tag + ' 콘솔 오류 0', not pg._errs, pg._errs[:3])
    c.close()
    # ── 8. 소식 없는 반 = 이름 동그라미 점 · 영상 없는 반 답장 카드(solo)
    c, pg = login(br, eng, url, w, '나빈칸', mock, 'demo=1&fake=1&t=1&vo=1&nont=1', dark)
    pg.evaluate("LecMock.voReset()")
    pg.click('.lth .vo-hb')   # 12-10 v33.414: 이름 시트 히즈톡 줄을 뺐으므로 머리 «대화»로 들어감
    wait(pg, 900)
    pg.click('[data-act="vowho"][data-v="s"]')
    pg.fill('#voTx', '단어 시험 범위 알려 주세요.')
    pg.click('[data-act="vosend"]')
    wait(pg, 1200)
    cv2 = pg.evaluate("LecMock.voRows()")[0]['id']
    pg.click('[data-act="voback"]')
    wait(pg, 900)
    pg.evaluate("(id) => LecMock.voReply(id, '50쪽까지예요.', 'Joey')", cv2)
    adv(pg)
    pg.evaluate("window.__jnFeed()")
    wait(pg, 1300)
    x = p(pg)
    # 12-10 v33.415: 이름 동그라미 히즈톡 점 뺌(점은 머리 «대화» 알약에만 · 아래 줄이 hbd == 1 을 봄)
    ok(tag + ' 소식 없는 반: 이름 동그라미 점 없음 · 이름 단추 = 히즈톡 넣기 전 꼴(aria «이름 · 내 메뉴») · 답장 카드(solo) · 소식 단추 0', x['avd'] == 0 and x['rp'] == 1 and pg.evaluate("document.querySelectorAll('.nwb').length") == 0 and
       pg.evaluate("(() => { const a = document.querySelector('.lth .av'); return !!a && !a.classList.contains('vo-on') && / · 내 메뉴$/.test(a.getAttribute('aria-label') || ''); })()") and
       pg.evaluate("!!document.querySelector('.ntr.vo-rp.solo')"), (x['avd'], x['rp']))
    ok(tag + ' 소식 없는 반: 머리 «대화» 알약 1 · 점 1(이름 동그라미 왼쪽 · «소식» 없이 대화 + 이름)', x['hb'] == 1 and x['hbd'] == 1 and
       pg.evaluate("(() => { const a = document.querySelector('.lth .vo-hb'), b = document.querySelector('.lth .av'); return a.getBoundingClientRect().right <= b.getBoundingClientRect().left + 0.5; })()"), (x['hb'], x['hbd']))
    ok(tag + ' 소식 없는 반 콘솔 오류 0', not pg._errs, pg._errs[:3])
    c.close()
    # ── 9. 끄개 꺼짐 = 입구 0 · #say = 목록 · 답장 폰 알림(0004) 없음
    c, pg = login(br, eng, url, w, '최새봄', mock, 'demo=1&fake=1&t=1&nt=1', dark)
    x = p(pg)
    ok(tag + ' 꺼짐: 첫 화면 머리 «대화» 0 · «소식» 알약 + 이름만(머리 class top lth vo-hd)', x['hb'] == 0 and x['hh'] == 'top lth vo-hd' and pg.evaluate("[...document.querySelectorAll('.lth button, .lth .av')].map(e => e.className.split(' ')[0]).join(',')") == 'nwb,av', (x['hb'], x['hh']))
    pg.click('.top .av')
    wait(pg, 600)
    st = pg.evaluate("[...document.querySelectorAll('.msh .cell .ct')].map(e => e.textContent)")
    pg.keyboard.press('Escape')
    wait(pg, 500)
    pg.evaluate("location.hash = '#news'")
    wait(pg, 800)
    x = p(pg)
    ok(tag + ' 꺼짐: 시트 줄 0 · 소식함 «히즈톡» 0', '히즈톡 · 학원과 대화' not in st and x['nb'] == 0, (st, x['nb']))
    pg.evaluate("location.hash = '#say'")
    wait(pg, 1000)
    x = p(pg)
    ok(tag + ' 꺼짐: #say → 목록(히즈톡 화면 0)', x['head'] is None and x['view']['view'] == 'list', x['view'])
    ok(tag + ' 꺼짐 콘솔 오류 0', not pg._errs, pg._errs[:3])
    c.close()


def preview(br, url, mock, shots=''):
    """12-10 2차: 선생님 «학생 화면» 미리 보기 = 예시 대화(자민 · 보호자 · Joey) · 입구 · 보내기는 그 자리에만(서버 0)"""
    c = br.new_context(viewport={'width': 1280, 'height': 900}, locale='ko-KR', timezone_id='Asia/Seoul')
    c.clock.set_fixed_time(D.FIXED)
    c.route('**/class-mock.js*', lambda r: r.fulfill(status=200, body=mock, headers={'content-type': 'application/javascript; charset=utf-8'}))
    net = []
    c.on('request', lambda rq: net.append(rq.url) if ('/rest/v1/' in rq.url or 'supabase' in rq.url) else None)
    pg = c.new_page()
    pg.goto(url + 'class.html?demo=1&fake=1&vo=1&nt=1', wait_until='load')
    wait(pg, 1500)
    lid = pg.evaluate("() => { const d = LecMock.db(); const l = d.lecture.find(x => !x.hidden) || d.lecture[0]; return l.id; }")
    # 12-14 PVN(§8-277): 미리 보기도 학생과 같은 소식을 그림 → 이 시험(히즈톡 예시 · «원래 소식함 꺼짐» 첫 화면)은 학원 공지 꺼짐(nont)으로 엶 · 소식 쪽은 class_pvn_e2e.py
    _pvn = 'PVN(12-14' in io.open(os.path.join(os.path.dirname(HERE), 'class-preview.js'), encoding='utf-8').read()
    pg.goto(url + 'class.html?preview=' + lid + '&demo=1&fake=1&t=1&nt=1&vo=1' + ('&nont=1' if _pvn else ''), wait_until='load')
    fr = None
    for _ in range(60):
        fr = [f for f in pg.frames if 'in=1' in f.url]
        if fr:
            fr = fr[0]
            break
        wait(pg, 250)
    if not fr:
        ok('미리 보기 = 히즈톡 예시', False, '안쪽 화면 없음')
        c.close()
        return
    fr.wait_for_function("() => document.querySelector('#app') && document.querySelector('#app').children.length > 0 && window.__lecPvIn", timeout=15000)
    wait(pg, 2000)
    fr.evaluate("location.hash = ''")   # 미리 보기는 강의 보기로 열림 → 목록
    wait(pg, 1200)
    puts0 = fr.evaluate("window.LecMock && LecMock.voCalls ? LecMock.voCalls().filter(c => c.fn === 'put' || c.fn === 'del').length : 0")
    x = p(fr)
    ok('미리 보기 첫 화면: «답장 · 히즈톡에 답이 왔어요» 카드 1(입구 · 미리 보기는 원래 소식함 꺼짐 · 이름 단추 없음 → 알약 · 점 0)', x['rp'] == 1 and x['avd'] == 0 and x['nb'] == 0, (x['rp'], x['avd'], x['nb']))
    ok('미리 보기 첫 화면: 머리 «대화» 알약 1 · 점 1(예시 답장) · 이름 동그라미 왼쪽', x['hb'] == 1 and x['hbd'] == 1 and x['hbAria'] == '대화(히즈톡) · 새 답장 있음', (x['hb'], x['hbd'], x['hbAria']))
    pv_sticky(pg, fr, shots)
    if shots:
        pg.screenshot(path=os.path.join(shots, 's_preview_list.png'), animations='disabled')
    fr.click('.ntr.vo-rp')
    wait(pg, 900)
    x = p(fr)
    ok('미리 보기 #say: 예시 대화 카드 1(선생님께) · 처음 쓰기 칸', x['hash'] == '#say' and len(x['cards']) == 1 and '선생님께' in x['cards'][0] and (x['newBtn'] or x['form']), (x['hash'], x['cards']))
    fr.click('.vo-c')
    wait(pg, 900)
    x = p(fr)
    ok('미리 보기 대화: 가정 글 → Joey 답 → 가정 이어 쓰기(내 2 · 학원 1 · Joey 선생님 서명)', x['mine'] == 2 and x['acad'] == 1 and any('Joey' in s for s in x['sign']) and '자민이 엄마예요' in x['txt'], (x['mine'], x['acad'], x['sign']))
    clean('미리 보기 대화', x)
    if shots:
        pg.screenshot(path=os.path.join(shots, 's_preview_thread.png'), animations='disabled')
    fr.evaluate("location.hash = ''")
    wait(pg, 900)
    x = p(fr)
    ok('미리 보기: 대화를 연 뒤 «답장» 카드 · 이름 점 사라짐', x['rp'] == 0 and x['avd'] == 0, (x['rp'], x['avd']))
    fr.evaluate("location.hash = '#say'")
    wait(pg, 900)
    x = p(fr)
    ok('미리 보기 쓰는 사람 = 보호자로(예시가 보호자 글)', '보호자로' in x['txt'], '')
    fr.fill('#voTx', '선생님 감사합니다. 미리 보기 시험 글이에요.')
    fr.click('[data-act="vosend"]')
    wait(pg, 1200)
    x = p(fr)
    puts1 = fr.evaluate("window.LecMock && LecMock.voCalls ? LecMock.voCalls().filter(c => c.fn === 'put' || c.fn === 'del').length : 0")
    ok('미리 보기 보내기 = 그 자리 말풍선 + «미리 보기라 학원에 보내지 않아요» · 흉내 서버 put 0 · 바깥 요청 0',
       '미리 보기 시험 글이에요' in x['txt'] and '미리 보기라 학원에 보내지 않아요' in x['txt'] and puts1 == puts0 == 0 and not net and x['pend'] == 0,
       (x['hash'], puts0, puts1, net[:2], x['pend']))
    if shots:
        pg.screenshot(path=os.path.join(shots, 's_preview_sent.png'), animations='disabled')
    fr.evaluate("location.hash = '#say'")
    wait(pg, 900)
    x = p(fr)
    ok('미리 보기 목록: 새 글 카드 + 예시 카드 = 2', len(x['cards']) == 2, x['cards'])
    fr.evaluate("location.hash = ''")
    wait(pg, 900)
    fr.click('.lth .vo-hb')
    wait(pg, 900)
    x = p(fr)
    puts2 = fr.evaluate("window.LecMock && LecMock.voCalls ? LecMock.voCalls().filter(c => c.fn === 'put' || c.fn === 'del').length : 0")
    ok('미리 보기 머리 «대화» → #say 예시 목록(카드 2) · 흉내 서버 put 0 · 바깥 요청 0', x['hash'] == '#say' and len(x['cards']) == 2 and puts2 == 0 and not net, (x['hash'], len(x['cards']), puts2, net[:2]))
    ls = fr.evaluate("Object.keys(localStorage).filter(k => /^lec-vo/.test(k))")
    ok('미리 보기: 이 기기 localStorage 에 히즈톡 글 0', not ls, ls)
    c.close()


def alert0004(br, eng, url, mock):
    """12-10 2차: 답장 폰 알림 표식 00000000-0004-… → #say(주소 바꿔치기 · SW 메시지 두 길)"""
    tag = eng + ' 0004'
    c, pg = login(br, eng, url, 360, '최새봄', mock, 'demo=1&fake=1&t=1&vo=1&nt=1', False)
    pg.evaluate("LecMock.voReset()")
    h0 = pg.evaluate("history.length")
    pg.evaluate("location.hash = '#v=00000000-0004-0000-0000-000000000001'")
    wait(pg, 1300)
    x = p(pg)
    h1 = pg.evaluate("history.length")
    ok(tag + ' #v=00000000-0004-… → #say(히즈톡) · 기록 한 칸만 늚', x['hash'] == '#say' and x['head'] == '히즈톡' and h1 - h0 == 1, (x['hash'], x['head'], h1 - h0))
    pg.evaluate("location.hash = ''")
    wait(pg, 900)
    has_sw = pg.evaluate("!!navigator.serviceWorker")
    if has_sw:
        pg.evaluate("navigator.serviceWorker.dispatchEvent(new MessageEvent('message', {data: {type: 'lec-open', ids: ['00000000-0004-0000-0000-0000000000c1']}}))")
        wait(pg, 1300)
        x = p(pg)
        ok(tag + ' SW lec-open 0004 → #say', x['hash'] == '#say' and x['head'] == '히즈톡', (x['hash'], x['head']))
        n0 = pg.evaluate("LecMock.voCalls().filter(c => c.fn === 'me').length")
        pg.evaluate("navigator.serviceWorker.dispatchEvent(new MessageEvent('message', {data: {type: 'lec-open', ids: ['00000000-0004-0000-0000-0000000000c2']}}))")
        wait(pg, 1300)
        x = p(pg)
        n1 = pg.evaluate("LecMock.voCalls().filter(c => c.fn === 'me').length")
        ok(tag + ' 히즈톡 보던 중 0004 = 그 자리 · 다시 받기', x['hash'] == '#say' and n1 > n0, (x['hash'], n0, n1))
        pg.evaluate("location.hash = ''")
        wait(pg, 900)
        pg.evaluate("navigator.serviceWorker.dispatchEvent(new MessageEvent('message', {data: {type: 'lec-open', ids: ['00000000-0002-0000-0000-0000000000a1']}}))")
        wait(pg, 1300)
        ok(tag + ' 0002(공지) 길은 그대로 #news', p(pg)['hash'] == '#news', p(pg)['hash'])
    else:
        ok(tag + ' (SW 없음 · 메시지 길 건너뜀)', True)
    c.close()


def pixels(br, base_dir, url, base_url):
    mock_c, mock_b = D.novid_src(D.REPO), D.novid_src(base_dir)
    for w in (360, 1280):
        for who in ('main', 'novid'):
            for nm, qc in (('꺼짐', 'demo=1&fake=1'), ('켜짐(안 읽은 답 없음)', 'demo=1&fake=1&vo=1')):
                cb, pb_pg, pb, _, eb, _ = D.shoot(br, base_url, w, who, 'demo=1&fake=1', mock_b)
                cc, pgc, pc, _, ec, _ = D.shoot(br, url, w, who, qc, mock_c)
                # 12-10 W2 머리(의도한 변화 · 켜짐 · 꺼짐 모두) = 머리 줄 안만 다르고 그 아래는 바탕과 같아야(머리 높이 64 → 68 · 아래 끝끼리 맞대어 봄)
                hb_b = pb_pg.evaluate("() => { const h = document.querySelector('.lth'); return [h.getBoundingClientRect().bottom + scrollY, devicePixelRatio]; }")
                hb_c = pgc.evaluate("() => { const h = document.querySelector('.lth'); return [h.getBoundingClientRect().bottom + scrollY, devicePixelRatio, !!h.querySelector('.vo-hb'), h.className]; }")
                from PIL import Image, ImageChops
                ia, ib = Image.open(io.BytesIO(pb)).convert('RGB'), Image.open(io.BytesIO(pc)).convert('RGB')
                # 알약 그림자(0 4px 10px)가 머리 아래로 몇 px 번짐 = 머리 몫 · 영상 있는 반 바탕(실크 층)은 화면에 붙어 있어 내용이 4px 내려가면 바탕 색이 1단계 안쪽만 달라짐 → 8 이하 차는 같음으로
                ya, yb = int(round((hb_b[0] + 8) * hb_b[1])), int(round((hb_c[0] + 8) * hb_c[1]))
                hh = min(ia.size[1] - ya, ib.size[1] - yb)
                ca, cb2 = ia.crop((0, ya, ia.size[0], ya + hh)), ib.crop((0, yb, ib.size[0], yb + hh))
                # (영상 있는 반 폰: 둥근 단추 모서리 몇 점이 실크 바탕 위 반올림으로 흔들림 = 30점 아래 · 내용이 바뀌면 수천 점)
                dm = ImageChops.difference(ca, cb2).convert('L').point(lambda v: 255 if v > 8 else 0) if ca.size == cb2.size else None
                ndiff = dm.histogram()[255] if dm else 10 ** 9
                box = dm.getbbox() if dm else (0, 0, 9999, 9999)
                same = ndiff <= 30 and ('vo=1' not in qc or hb_c[2]) and 'vo-hd' in hb_c[3]
                info = ('머리 아래 끝 %s → %s' % (round(hb_b[0]), round(hb_c[0])), '다른 점 %d · 곳 %s' % (ndiff, box), '높이 %s / %s' % (ia.size[1] - ya, ib.size[1] - yb), hb_c[2])
                ok('목록 픽셀 바탕 = 사본 · %d · %s · 끄개 %s' % (w, '영상 있는 반' if who == 'main' else '영상 없는 반', nm) +
                   ' (W2 머리 줄만 다름 · 그 아래 같음)', same and not ec, (info, ec[:2]))
                cb.close()
                cc.close()


def lock_take():
    while True:
        try:
            fd = os.open(LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, b'vc1-s')
            os.close(fd)
            return
        except FileExistsError:
            print('웹킷 자물쇠 기다림 · 1분')
            time.sleep(60)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--engine', default='all')
    ap.add_argument('--shots', default='')
    ap.add_argument('--base', default='bfdc898')
    ap.add_argument('--nopix', action='store_true')
    o = ap.parse_args()
    from playwright.sync_api import sync_playwright
    port = D.free_port()
    srvs = [subprocess.Popen([sys.executable, '-m', 'http.server', str(port), '--bind', '127.0.0.1', '-d', D.REPO],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)]
    url = 'http://127.0.0.1:%d/' % port
    tmp = None
    if o.shots:
        os.makedirs(o.shots, exist_ok=True)
    mock = D.novid_src(D.REPO)
    try:
        time.sleep(1.2)
        with sync_playwright() as pw:
            if o.engine in ('chromium', 'all'):
                br = pw.chromium.launch(args=D.FLAGS)
                try:
                    flow(br, 'chromium', url, mock, 360, False, o.shots, True)
                    flow(br, 'chromium', url, mock, 1280, False, o.shots, False)
                    flow(br, 'chromium', url, mock, 360, True, o.shots, False)
                    preview(br, url, mock, o.shots)
                    alert0004(br, 'chromium', url, mock)
                    if not o.nopix:
                        tmp = tempfile.mkdtemp(prefix='vc1s_base_')
                        D.extract_base(o.base, tmp)
                        bport = D.free_port()
                        srvs.append(subprocess.Popen([sys.executable, '-m', 'http.server', str(bport), '--bind', '127.0.0.1', '-d', tmp],
                                                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
                        time.sleep(1.2)
                        pixels(br, tmp, url, 'http://127.0.0.1:%d/' % bport)
                finally:
                    br.close()
            if o.engine in ('webkit', 'all'):
                lock_take()
                try:
                    br = pw.webkit.launch()
                    try:
                        flow(br, 'webkit', url, mock, 360, False, '', False)
                        flow(br, 'webkit', url, mock, 360, True, '', False)
                        alert0004(br, 'webkit', url, mock)
                    finally:
                        br.close()
                finally:
                    try:
                        os.remove(LOCK)
                    except OSError:
                        pass
    finally:
        for s in srvs:
            s.terminate()
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)
    bad = [r for r in R if not r[0]]
    print('== %d 통과 · %d 실패' % (len(R) - len(bad), len(bad)))
    for b in bad:
        print('  실패:', b[1], b[2])
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
