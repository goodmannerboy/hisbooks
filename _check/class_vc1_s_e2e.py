# -*- coding: utf-8 -*-
"""VC1 히즈톡 한 화면(12-30 원장님 «카카오톡처럼 한 화면에 대화가 나오는 게») 학생 앱 시험 — 연습 서버(class-mock.js)만
Usage:
  py -3 -B _check/class_vc1_s_e2e.py                      모두 차례로(chromium)
  py -3 -B _check/class_vc1_s_e2e.py 보내기 실패            그 무리만(한 무리 1분 안)
  … [--engine chromium|webkit] [--shots <폴더>] [--base 223e1e5d]

무리: 머리 · 입구 · 입구2(소식 없는 반 · 꺼짐 · 동의 전) · 알림(0004) · 줄기(때 차례 한 줄기 · 날짜 · 묶음 · 자물쇠 · 200줄) · 보내기 · 차례(한 번에 하나씩 · 그사이 마무리) ·
  실패 · 30초(답 없는 망) · 지우기 · 쓰던글 · 이폰은 · 스위치(원장 선생님께만의 시작 값) · 새답(보고 있는 동안) · 엔터(Enter 규칙 · 500자) · 막힘(막힘 · 꺼짐 · 열쇠 · 못 받음) · 나가기 ·
  폭밝게 · 폭다크(320~1360 · 가로 밀림 · 44px · 12px · 대비 4.5) · 예전서버(LecMock.voOld) · 미리보기 · 픽셀360 · 픽셀1280(첫 화면이 바탕과 같은지)
- 서버 약속 = class-setup.sql 의 VC1 · HT1 절(답을 기다리지 않고 이어 쓰기) · 이름과 글은 모두 지어낸 것
- WebKit 은 한 번에 한 세션(윗폴더의 .webkit.lock) · 포트 자리 = HIS_CLASS_PORT
"""
import argparse, datetime, io, os, re, shutil, subprocess, sys, tempfile, time
from urllib.parse import urlsplit

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import class_jn_delta_check as D   # noqa: E402

UA_IOS = ('Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) '
          'Version/18.1 Mobile/15E148 Safari/604.1')
PIN = {'최새봄': '4567', '나빈칸': '9090', '김하늘': '1234', '박구름': '3456'}
R = []
LOCK = os.path.join(os.path.dirname(os.path.dirname(HERE)), '.webkit.lock')


def ok(name, cond, info=''):
    R.append((bool(cond), name, info))
    print('%s %s%s' % ('통과' if cond else '실패', name, (' · ' + str(info)[:300]) if info not in ('', None) else ''))


def login(br, eng, url, w, who, mock, q, dark=False, clk='fix', agree=True):
    """clk: fix = 멈춘 시계(목록 그림) · run = 흐르는 시계(fast_forward 로 앞당길 수 있음)"""
    mob = w < 700
    kw = dict(viewport={'width': w, 'height': 800 if mob else 900}, device_scale_factor=2 if mob else 1,
              has_touch=mob, locale='ko-KR', timezone_id='Asia/Seoul', color_scheme='dark' if dark else 'light')
    if mob:
        kw['user_agent'] = UA_IOS if eng == 'webkit' else D.UA_AND
        kw['is_mobile'] = eng != 'firefox'
    c = br.new_context(**kw)
    if dark: c.add_init_script("try { localStorage.setItem('lec-scheme', '\"dark\"'); } catch (e) {}")   # 어둡게 = 앱에서 고른 폰만(12-30 · 기본은 늘 밝게)
    if clk == 'run':
        c.clock.install(time=D.FIXED)
    else:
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
    if agree and b and b.is_visible():
        b.click()
        pg.wait_for_timeout(1400)
    pg.wait_for_timeout(800)
    pg._errs = errs
    return c, pg


P = r'''() => {
  const q = s => document.querySelector(s), qa = s => [...document.querySelectorAll(s)], tx = e => e ? e.innerText.replace(/\s+/g, ' ').trim() : null;
  const vis = e => { const r = e.getBoundingClientRect(), cs = getComputedStyle(e); return r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' && cs.display !== 'none'; };
  const bar = q('#voBar'), ta = q('#voIn'), pv = q('#voWr .vo-pv'), dn = q('#voDn'), tw = q('#voTw');
  /* 대화 한 줄기 = 화면에 보이는 차례 그대로 */
  const row = r => ({b: r.querySelector('.vo-b').innerText, t: tx(r.querySelector('.vo-t')), p: r.classList.contains('vo-p'), f: r.classList.contains('vo-f'), one: r.classList.contains('vo-r1'), sr: r.querySelector('.sr').textContent});
  const line = [];
  if (tw) for (const e of tw.children) {
    if (e.classList.contains('vo-dt')) line.push({k: 'dt', x: tx(e)});
    else if (e.classList.contains('vo-g')) line.push({k: 'g', s: e.classList.contains('vo-a'), nm: e.querySelector('.vo-nm') ? e.querySelector('.vo-nm').childNodes[0].textContent : '', lo: tx(e.querySelector('.vo-lo')), rows: [...e.querySelectorAll('.vo-r')].map(row),
      dl: !!e.querySelector('.vo-dl'), ck: !!e.querySelector('.vo-ck')});
    else line.push({k: e.className, x: tx(e)});
  }
  return {hash: location.hash, st: window.__voSt ? window.__voSt() : null, head: tx(q('.vo-h')), back: tx(q('.vo-top .backb')), empty: q('#voCv') ? q('#voCv').classList.contains('vo-e') : null,
    line: line, rows: [].concat(...line.filter(e => e.k === 'g').map(e => e.rows.map(r => Object.assign({s: e.s, nm: e.nm, lo: e.lo}, r)))),
    fx: qa('.vo-fx').map(tx), fr: qa('.vo-fr').map(tx), dl: qa('.vo-dl').length, ck: qa('.vo-ck').length, er: tx(q('.vo-er')), em: tx(q('.vo-em')), sys: qa('.vo-sys').map(tx),
    k: bar ? bar.getAttribute('data-k') : null, barHid: bar ? bar.hidden : null, w: q('#voWr') ? q('#voWr').getAttribute('data-w') : null, to: tx(q('#voTo')), on: pv ? pv.getAttribute('aria-checked') : null, mu: tx(q('.vo-mu')),
    v: ta ? ta.value : null, be: q('#voBe') ? q('#voBe').textContent : null, dn: dn ? !dn.hidden : null, say: q('#voSr') ? q('#voSr').textContent : null, foc: document.activeElement ? document.activeElement.id : '',
    old: qa('#voF, #voTx, #voL, #voFw, .vo-c, .vo-tr, [data-act="vonew"], [data-act="vocat"], [data-act="vowhn"]').length,
    gap: Math.round(document.documentElement.scrollHeight - innerHeight - scrollY),
    hb: qa('.lth .vo-hb').length, hbd: qa('.lth .vo-hb .vo-nbd').length, hbAria: q('.lth .vo-hb') ? q('.lth .vo-hb').getAttribute('aria-label') : null,
    hbPos: /* 12-21 «한 집» 7번: 머리 «대화» · «소식» 누름 자리 위아래 -3px = 46 */ q('.lth .vo-hb') ? (() => { const a = q('.lth .vo-hb'), n = q('.lth .nwb') || q('.lth .av'), r = a.getBoundingClientRect(), af = getComputedStyle(a, '::after'), t = parseFloat(af.top) || 0;
      return Math.round(r.height) === 40 && Math.round(r.height - 2 * t) === 46 && r.width - 2 * t >= 44 && r.right <= n.getBoundingClientRect().left - 3.5 && Math.abs(r.top + r.height / 2 - (n.getBoundingClientRect().top + n.getBoundingClientRect().height / 2)) < 1
        && (!q('.lth .nwb') || (getComputedStyle(a).font === getComputedStyle(q('.lth .nwb')).font && getComputedStyle(a).backgroundColor === getComputedStyle(q('.lth .nwb')).backgroundColor && Math.round(q('.lth .nwb').getBoundingClientRect().height) === 40)); })() : null,
    hh: q('.lth') ? q('.lth').className : null, nb: qa('.vo-nb').length, nwd: qa('.nwd').length, rp: qa('.ntr.vo-rp').length, avd: qa('.vo-avd').length,
    txt: document.body.innerText, sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, dk: document.documentElement.classList.contains('dk')};
}'''
BAN = ('한마디', '입력 중', '읽음', '—', '새로 쓰기', '두 글자')

# 연습 대화 만들기: [{cat, who, ago(분), rows: [{b, by?(학원 답), gap(앞 줄과의 분)}]}] → 첫 글 id 들
SEED = r'''async (ts) => { const K = Lec.lsGet('lec-key', ''), ids = [];
  for (const t of ts) { let id = null;
    for (const r of t.rows) { if (id && r.gap) LecMock.voAge(id, r.gap * 60000);
      if (r.by) LecMock.voReply(id, r.b, r.by);
      else { const x = await Lec.voicePut(K, t.cat || 'ask', r.b, t.who || 's', '', id, null); if (!x.ok) throw new Error('연습 대화를 못 만듦 ' + JSON.stringify(x)); id = id || x.id; } }
    if (t.ago) LecMock.voAge(id, t.ago * 60000);
    ids.push(id); }
  LecMock.voCalls(true); return ids; }'''
# 보내기만 바꿔 끼움: {글 앞부분: 'net' | 'lost'(서버에는 들어갔는데 답이 안 옴) | 'hang'(답 없음) | 오류 이름} · ms = 답이 늦음 · __hung() = 멈춰 둔 것을 이제 보냄
HOOK = r'''(o) => { const L0 = window.__put0 = window.__put0 || Lec.voicePut; window.__held = [];
  Lec.voicePut = (...a) => { const m = o.by || {}, k = Object.keys(m).find(x => String(a[2]).startsWith(x)), v = k ? m[k] : '';
    if (k && !(o.keep || []).includes(k)) delete m[k];
    if (v === 'hang') return new Promise(r => window.__held.push(() => L0(...a).then(r)));
    if (v === 'lost') return L0(...a).then(() => ({ok: false, err: 'net'}));
    if (v) return Promise.resolve({ok: false, err: v});
    return o.ms ? new Promise(r => setTimeout(() => r(L0(...a)), o.ms)) : L0(...a); };
  window.__hung = () => Promise.all(window.__held.splice(0).map(f => f())); }'''


def p(pg):
    return pg.evaluate(P)


def wait(pg, ms):
    pg.wait_for_timeout(ms)


def until(pg, js, arg=None, ms=8000):
    try:
        pg.wait_for_function(js, arg=arg, timeout=ms)
        return True
    except Exception:
        return False


def adv(pg, sec=60):
    """고정 시계를 앞으로(서버 now 가 p_after 와 같으면 앱이 빈 답으로 보고 버림 · class_jn2_e2e 와 같은 꼴)"""
    t = getattr(pg, '_jt', D.FIXED) + datetime.timedelta(seconds=sec)
    pg._jt = t
    pg.context.clock.set_fixed_time(t)


def calls(pg, fn='put'):
    return [c for c in pg.evaluate("LecMock.voCalls()") if c['fn'] == fn]


def srv(pg):
    """서버에 남은 줄(지운 것 빼고)"""
    return [r for r in pg.evaluate("LecMock.voRows()") if not r.get('gone')]


def idle(pg, n=None):
    """보내는 것이 없고 다시 받기도 끝남 · n = 화면에 남아야 하는 «안 나간 글» 수"""
    r = until(pg, "() => { const s = window.__voSt(); return !s.put && !document.querySelector('.vo-p:not(.vo-f)'); }")
    wait(pg, 250)
    return r and (n is None or pg.evaluate("window.__voSt().pend") == n)


def write(pg, s):
    pg.fill('#voIn', s)


def send(pg, s, settle=True):
    write(pg, s)
    pg.click('[data-act="vosend"]')
    if settle:
        idle(pg)


def bodies(x):
    return [r['b'] for r in x['rows']]


def who(pg, v='s'):
    pg.evaluate("v => { Lec.lsSet('lec-who0', v); Lec.lsSet('lec-vo-who', v); }", v)


def leave(pg):
    pg.evaluate("if (location.hash) location.hash = ''")
    until(pg, "() => window.__voSt().view === 'list'")
    wait(pg, 200)


def enter(pg):
    """첫 화면 머리 «대화»로 들어감"""
    if pg.evaluate("window.__voSt().view") != 'list':
        leave(pg)
    pg.click('.lth .vo-hb')
    until(pg, "() => document.querySelector('#voTw') && (document.querySelector('#voTw .vo-g, .vo-em, .vo-er') || document.querySelector('#voBar').hidden)")
    wait(pg, 400)
    return p(pg)


def fresh(pg, ts=None, w='s', tn=('하늘',)):
    """대화를 비우고 새로 넣은 뒤 첫 화면에서 들어감 → (상태, id 들)"""
    leave(pg)
    pg.evaluate("tn => { LecMock.voReset(); LecMock.voCfg({tn: tn}); Lec.lsDel('lec-vo-draft'); Lec.lsDel('lec-vo-pend'); if (window.__put0) Lec.voicePut = window.__put0; }", list(tn))
    if w:
        who(pg, w)
    pg.reload(wait_until='load')   # 앱이 기억하던 앞 무리의 대화도 비움
    ready(pg)
    pg.evaluate("tn => { LecMock.voCfg({tn: tn}); LecMock.voCalls(true); }", list(tn))
    ids = pg.evaluate(SEED, ts) if ts else []
    return enter(pg), ids


def ready(pg):
    until(pg, "() => window.__voSt && window.__voSt().on", ms=20000)
    wait(pg, 300)


def load(pg):
    """20초 기다리지 않고 다시 받기"""
    pg.evaluate("window.__voLoad()")
    wait(pg, 500)


def clean(tag, x):
    ok(tag + ' «한마디» · 입력 중 · 읽음 · 줄표 · 새로 쓰기 0 · 예전 쓰는 칸과 대화 목록 0 · 가로 넘침 0', not any(b in x['txt'] for b in BAN) and x['old'] == 0 and x['sw'] <= x['cw'],
       ([b for b in BAN if b in x['txt']], x['old'], x['sw'], x['cw']))


def quiet(pg, tag):
    ok(tag + ' 콘솔 오류 0', not pg._errs, pg._errs[:3])


class Cx:
    """무리 하나가 쓰는 것"""
    def __init__(s, br, eng, url, mock, shots):
        s.br, s.eng, s.url, s.mock, s.shots, s.cs = br, eng, url, mock, shots, []

    def open(s, w=390, nm='최새봄', q='demo=1&fake=1&t=1&vo=1&nt=1', dark=False, clk='run', **k):
        c, pg = login(s.br, s.eng, s.url, w, nm, s.mock, q, dark, clk=clk, **k)
        s.cs.append(c)
        return pg

    def shot(s, pg, nm, **k):
        if s.shots:
            pg.screenshot(path=os.path.join(s.shots, 's_%s_%s.png' % (s.eng, nm)), animations='disabled', **k)

    def close(s):
        for c in s.cs:
            c.close()


# ─────────────────────────────── 첫 화면 쪽(입구 · 머리 · 소식 없는 반 · 꺼짐)
def g_head(X):
    """12-10 W2 머리 · 폰 밝게 · PC · 폰 다크"""
    for w, dark in ((360, False), (1280, False), (360, True)):
        pg = X.open(w, dark=dark, clk='fix')
        tag = '%s %d%s' % (X.eng, w, ' 다크' if dark else '')
        pg.evaluate("LecMock.voReset()")
        x = p(pg)
        ok(tag + ' 첫 화면 머리 W2 «대화» 알약 1 · «소식» 왼쪽 같은 줄 · 높이 40 · 누름 자리 44 · 글꼴 · 바탕 = «소식» · 점 0 · aria «대화(히즈톡)»',
           x['hb'] == 1 and x['hbPos'] and x['hbd'] == 0 and x['hbAria'] == '대화(히즈톡)' and pg.evaluate("document.querySelector('.lth .vo-hb').textContent") == '대화' and 'vo-hd' in (x['hh'] or ''), (x['hb'], x['hbPos'], x['hbd'], x['hbAria'], x['hh']))
        hdr_w2(pg, tag, dark)
        # 답이 옴 → 점 · 답장 카드(«꼭 확인» 공지를 읽은 뒤에 그 자리에 나옴)
        pg.evaluate("location.hash = '#news'")
        wait(pg, 1000)
        pg.evaluate("location.hash = ''")
        wait(pg, 900)
        cv = pg.evaluate(SEED, [{'rows': [{'b': '13강 숙제 범위가 궁금해요.'}, {'b': '워크북 쓰기 칸까지예요.', 'by': '하늘'}]}])[0]
        adv(pg)
        pg.evaluate("window.__jnFeed()")
        wait(pg, 1300)
        x = p(pg)
        ok(tag + ' 답이 옴 → 머리 «대화» 점 1(알약 오른쪽 위) · aria «새 답장 있음» · 숫자 0 · 소식 점 · 목록 «답장 · 히즈톡에 답이 왔어요» 카드 1', x['hbd'] == 1 and x['hbAria'] == '대화(히즈톡) · 새 답장 있음' and dot_corner(pg)
           and pg.evaluate("document.querySelector('.lth .vo-hb').textContent") == '대화' and x['nwd'] >= 1 and x['rp'] == 1 and '히즈톡에 답이 왔어요' in x['txt'], (cv[:4], x['hbd'], x['hbAria'], x['nwd'], x['rp']))
        # 12-10 v33.415 점 = D-day 링과 같은 빨강 · 7px · 바탕색 2px 테 · 답장 카드 점은 그대로
        dc = pg.evaluate("""(() => { const bg = s => s ? getComputedStyle(s).backgroundColor : null;
          const r = document.querySelector('.rg56 .rgP'), d = document.querySelector('.lth .vo-hb .vo-nbd'), n = document.querySelector('.lth .nwd'), v = document.querySelector('.ntr.vo-rp .vo-dot');
          return {hb: bg(d), nw: bg(n), ring: r ? getComputedStyle(r).stroke : null, w: d ? Math.round(d.getBoundingClientRect().width) : 0, sh: d ? getComputedStyle(d).boxShadow : '', rp: bg(v)}; })()""")
        ok(tag + ' 머리 점 색 = D-day 링 빨강(대화 · 소식 둘 다) · 7px · 2px 테 · 답장 카드 점은 딥그린/샴페인',
           dc['hb'] == ('rgb(224, 86, 111)' if dark else 'rgb(196, 48, 79)') and dc['nw'] in (None, dc['hb']) and (dc['ring'] is None or dc['ring'] == dc['hb']) and dc['w'] == 7
           and ' 0px 0px 0px 2px' in dc['sh'] and ('rgb(248, 244, 229)' in dc['sh'] if not dark else 'rgb(14, 19, 17)' in dc['sh'])
           and dc['rp'] in (None, 'rgb(231, 211, 160)' if dark else 'rgb(12, 70, 49)'), dc)
        quiet(pg, tag)


def g_door(X):
    """들어가기와 나가기: 머리 단추 · 답장 카드 · 소식 · 예전 주소 · 기기 «뒤로» 한 번 = 들어온 곳"""
    pg = X.open(360)
    t = X.eng + ' 입구:'
    who(pg)
    pg.evaluate("LecMock.voReset()")
    x = p(pg)
    ok(t + ' 안 읽은 답 없음 = 답장 카드 0 · 점 0', x['rp'] == 0 and x['avd'] == 0 and x['hbd'] == 0, (x['rp'], x['avd'], x['hbd']))
    h0 = pg.evaluate("history.length")
    x = enter(pg)
    ok(t + ' 머리 «대화» → #say · 머리 «‹ 목록 | 히즈톡» · 그림 있음 · 기록 한 칸', x['hash'] == '#say' and x['head'] == '히즈톡' and x['back'] == '목록' and pg.evaluate("document.querySelectorAll('.vo-top img.vo-fi').length") == 1
       and pg.evaluate("history.length") - h0 == 1, (x['hash'], x['head'], x['back'], pg.evaluate("history.length") - h0))
    ok(t + ' 대화 없음 = 가운데 안내 하나 · 쓰는 줄 · 받는 사람 «담당 · 원장 선생님이 읽어요»', x['empty'] and x['em'] and '하고 싶은 말을 적어 주세요' in x['em'] and '이 대화는 이 폰에서만 보여요' in x['em'] and x['k'] == 'in' and x['to'] == '담당 · 원장 선생님이 읽어요' and x['on'] == 'false', (x['em'], x['k'], x['to'], x['on']))
    clean(t, x)
    pg.click('[data-act="voback"]')
    until(pg, "() => window.__voSt().view === 'list'")
    x = p(pg)
    ok(t + ' 머리 «‹ 목록» → 첫 화면 · 기록이 더 안 쌓임', x['hash'] == '' and x['st']['view'] == 'list' and x['hb'] == 1 and pg.evaluate("history.length") - h0 == 1, (x['hash'], x['st'], pg.evaluate("history.length") - h0))
    enter(pg)
    pg.go_back()
    ok(t + ' 기기 «뒤로» 한 번 → 첫 화면', until(pg, "() => window.__voSt().view === 'list' && !location.hash"), p(pg)['hash'])
    # 이름 판에는 줄 없음(12-10 원장님)
    pg.click('.top .av')
    wait(pg, 700)
    st = pg.evaluate("[...document.querySelectorAll('.msh .cell .ct')].map(e => e.textContent)")
    ok(t + ' 이름 판에 히즈톡 줄 없음 · «기록 안내»는 그대로', not any('히즈톡' in s or '학원과 대화' in s for s in st) and '기록 안내' in st, st)
    pg.keyboard.press('Escape')
    wait(pg, 500)
    # 답장 카드로(«꼭 확인» 공지를 읽은 뒤에 그 자리에 나옴)
    pg.evaluate("location.hash = '#news'")
    until(pg, "() => window.__voSt().view === 'news'")
    wait(pg, 700)
    leave(pg)
    a, b = pg.evaluate(SEED, [{'rows': [{'b': '첫 이야기예요.'}, {'b': '네, 확인했어요.', 'by': '하늘'}], 'ago': 60}, {'cat': 'idea', 'rows': [{'b': '둘째 이야기예요.'}]}])
    pg.context.clock.fast_forward(61000)
    pg.evaluate("window.__jnFeed()")
    ok(t + ' 답이 옴 → 목록에 «답장» 카드', until(pg, "() => document.querySelector('.ntr.vo-rp')"))
    pg.click('.ntr.vo-rp')
    until(pg, "() => document.querySelector('#voTw .vo-g')")
    wait(pg, 700)
    x = p(pg)
    ok(t + ' 답장 카드 → #say 한 줄기(두 이야기가 한 화면) · 열면 읽음(p_seen) → 안 읽은 답 0', x['hash'] == '#say' and bodies(x) == ['첫 이야기예요.', '네, 확인했어요.', '둘째 이야기예요.'] and x['st']['un'] == 0 and any(c.get('seen') for c in calls(pg, 'me')), (x['hash'], bodies(x), x['st']))
    pg.click('[data-act="voback"]')
    until(pg, "() => window.__voSt().view === 'list'")
    wait(pg, 300)
    x = p(pg)
    ok(t + ' 읽고 나오면 카드 · 점이 사라짐', x['rp'] == 0 and x['hbd'] == 0, (x['rp'], x['hbd']))
    # 예전 주소(대화 하나)
    h1 = pg.evaluate("history.length")
    for hs in ('#say=' + a, '#say=c:옛번호', '#say=없는대화'):
        pg.evaluate("h => { location.hash = h; }", hs)
        r = until(pg, "() => location.hash === '#say' && document.querySelector('#voTw .vo-g')")
        x = p(pg)
        pg.go_back()
        r2 = until(pg, "() => window.__voSt().view === 'list' && !location.hash")
        ok(t + ' 예전 주소 %s → 한 화면 · «뒤로» 한 번이면 목록' % hs[:9], r and len(x['rows']) == 3 and r2, (x['hash'], len(x['rows']), p(pg)['hash']))
    ok(t + ' 예전 주소로 들고 나도 기록이 안 불어남', pg.evaluate("history.length") - h1 <= 1, pg.evaluate("history.length") - h1)
    # 소식 → 히즈톡(알림이 온 때) → «뒤로» = 소식
    pg.evaluate("location.hash = '#news'")
    until(pg, "() => window.__voSt().view === 'news'")
    wait(pg, 600)
    x = p(pg)
    nh = pg.evaluate("(() => { const t = document.querySelector('.wrap > .top'); return t ? [...t.children].map(e => e.className.split(' ')[0] + ':' + e.textContent.trim()).join('|') : null; })()")
    ok(t + ' 소식 머리에 히즈톡 캡슐 없음 · 머리 = «‹ 목록»만', x['nb'] == 0 and nh == 'backb:‹목록|sp:', (x['nb'], nh))
    pg.evaluate("location.hash = '#say'")
    until(pg, "() => document.querySelector('#voTw .vo-g')")
    pg.go_back()
    ok(t + ' 소식에서 들어왔으면 기기 «뒤로» 한 번 = 소식', until(pg, "() => window.__voSt().view === 'news' && location.hash === '#news'"), p(pg)['hash'])
    # 소식을 보던 중 답장 알림을 누름 = 머리 단추의 글과 가는 곳이 같음
    if pg.evaluate("!!navigator.serviceWorker"):
        wait(pg, 500)
        pg.evaluate("navigator.serviceWorker.dispatchEvent(new MessageEvent('message', {data: {type: 'lec-open', ids: ['00000000-0004-0000-0000-0000000000c1']}}))")
        until(pg, "() => document.querySelector('#voTw .vo-g')")
        wait(pg, 600)
        a = p(pg)['back']
        pg.click('[data-act="voback"]')
        wait(pg, 900)
        b = pg.evaluate("window.__voSt().view")
        ok(t + ' 소식을 보던 중 답장 알림 → 머리 단추의 글과 가는 곳이 같음', (a, b) in (('소식', 'news'), ('목록', 'list')), (a, b))
    # 새로 고침 = 같은 화면
    leave(pg)
    enter(pg)
    pg.reload(wait_until='load')
    r = until(pg, "() => document.querySelector('#voTw .vo-g')", ms=20000)
    x = p(pg)
    ok(t + ' 새로 고침해도 그 화면 그대로', r and x['hash'] == '#say' and len(x['rows']) == 3, (x['hash'], len(x['rows'])))
    pg.click('[data-act="voback"]')
    ok(t + ' 새로 고침 뒤 «‹ 목록» = 목록', until(pg, "() => window.__voSt().view === 'list'"), p(pg)['hash'])
    quiet(pg, t)


def g_door2(X):
    """소식 없는 반 · 끄개 꺼짐 · 동의 전"""
    t = X.eng + ' 입구2:'
    pg = X.open(360, '나빈칸', 'demo=1&fake=1&t=1&vo=1&nont=1')
    pg.evaluate("LecMock.voReset()")
    pg.evaluate(SEED, [{'rows': [{'b': '단어 시험 범위 알려 주세요.'}, {'b': '50쪽까지예요.', 'by': 'Joey'}]}])
    pg.context.clock.fast_forward(61000)
    pg.evaluate("window.__jnFeed()")
    until(pg, "() => document.querySelector('.ntr.vo-rp')")
    wait(pg, 500)
    x = p(pg)
    ok(t + ' 소식 없는 반: 머리 «대화» 1 · 점 1 · 이름 동그라미 점 없음 · 답장 카드(solo) · 소식 단추 0', x['hb'] == 1 and x['hbd'] == 1 and x['avd'] == 0 and x['rp'] == 1 and pg.evaluate("document.querySelectorAll('.nwb').length") == 0
       and pg.evaluate("!!document.querySelector('.ntr.vo-rp.solo')") and pg.evaluate("(() => { const a = document.querySelector('.lth .av'), b = document.querySelector('.lth .vo-hb'); return / · 내 메뉴$/.test(a.getAttribute('aria-label') || '') && b.getBoundingClientRect().right <= a.getBoundingClientRect().left + 0.5; })()"),
       (x['hb'], x['hbd'], x['avd'], x['rp']))
    quiet(pg, t + ' 소식 없는 반')
    pg = X.open(360, q='demo=1&fake=1&t=1&nt=1')
    x = p(pg)
    ok(t + ' 꺼짐: 첫 화면 머리 «대화» 0 · «소식» 알약 + 이름만', x['hb'] == 0 and x['hh'] == 'top lth vo-hd' and pg.evaluate("[...document.querySelectorAll('.lth button, .lth .av')].map(e => e.className.split(' ')[0]).join(',')") == 'nwb,av', (x['hb'], x['hh']))
    pg.evaluate("location.hash = '#say'")
    wait(pg, 1200)
    x = p(pg)
    ok(t + ' 꺼짐: #say → 목록(히즈톡 화면 0)', x['head'] is None and x['st']['view'] == 'list' and pg.query_selector('#voBar') is None, x['st'])
    quiet(pg, t + ' 꺼짐')
    for nm, tx in (('김하늘', '아직 안 고름'), ('박구름', '동의 안 함')):   # 입구 0 · 주소로도 안 열림 · 부름 0
        pg = X.open(360, nm, agree=False)
        x = p(pg)
        a = x['hb'], x['st']['on']
        pg.evaluate("location.hash = '#say'")
        wait(pg, 1200)
        x = p(pg)
        ok(t + ' 동의 전(%s): 머리 «대화» 0 · #say 로도 안 열림 · 히즈톡 부름 0' % tx, a == (0, False) and x['head'] is None and not pg.query_selector('#voBar') and not pg.evaluate("LecMock.voCalls()"), (a, x['st'], x['txt'][:80]))
        quiet(pg, t + ' 동의 전')


# ─────────────────────────────── 대화 한 줄기
def g_stream(X):
    pg = X.open(390)
    t = X.eng + ' 한 줄기:'
    DAY = 1440
    x, ids = fresh(pg, [
        {'cat': 'thx', 'who': 's', 'rows': [{'b': '옛 고마운 말이에요.'}], 'ago': 9 * DAY},
        {'cat': 'talk', 'who': 's', 'rows': [{'b': '옛 상담 부탁이에요.'}, {'b': '저녁에 전화드릴게요.', 'by': '원장', 'gap': 30}], 'ago': 5 * DAY},
        {'cat': 'ask', 'who': 's', 'rows': [{'b': '숙제 범위가 궁금해요.'}, {'b': '몇 쪽인지도요.'}, {'b': '50쪽까지예요.', 'by': '하늘', 'gap': 3 * DAY - 60}, {'b': '천천히 해 오세요.', 'by': '하늘'}, {'b': '필요하면 저에게 물어보세요.', 'by': '원장'}]},
        {'cat': 'idea', 'who': 's', 'rows': [{'b': '자습실을 열어 주세요.'}], 'ago': DAY + 5},
    ])
    want = ['옛 고마운 말이에요.', '옛 상담 부탁이에요.', '저녁에 전화드릴게요.', '숙제 범위가 궁금해요.', '몇 쪽인지도요.', '자습실을 열어 주세요.', '50쪽까지예요.', '천천히 해 오세요.', '필요하면 저에게 물어보세요.']
    ok(t + ' 이야기 넷이 때 차례로 한 줄기(이야기 사이에 끼어들어도)', bodies(x) == want, bodies(x))
    L = [e for e in x['line']]
    ok(t + ' 맨 위 한 줄 «이 대화는 이 폰에서만 보여요»', L[0]['k'] == 'vo-no' and L[0]['x'] == '이 대화는 이 폰에서만 보여요', L[0])
    dts = [e['x'] for e in L if e['k'] == 'dt']
    ok(t + ' 날짜 줄 = 날마다 한 번(11월 29일 · 12월 3일 · 5일 · 7일 · 8일)', dts == ['11월 29일', '12월 3일', '12월 5일', '12월 7일', '12월 8일'], dts)
    G = [e for e in L if e['k'] == 'g']
    ok(t + ' 묶음 = 같은 사람 · 같은 곳이 이어지면 하나 · 이름은 묶음에 한 번', [(g['s'], g['nm'], len(g['rows'])) for g in G] ==
       [(False, '', 1), (False, '', 1), (True, '원장 선생님', 1), (False, '', 2), (False, '', 1), (True, '하늘 선생님', 2), (True, '원장 선생님', 1)], [(g['s'], g['nm'], len(g['rows'])) for g in G])
    ok(t + ' 자물쇠: 원장께만 글(옛 thx · talk · idea) = «원장 선생님께만» · 그 답 = «나에게만» · 담당 이야기 = 없음', [g['lo'] for g in G] == ['원장 선생님께만', '원장 선생님께만', '나에게만', None, '원장 선생님께만', None, None]
       and pg.evaluate("[...document.querySelectorAll('.vo-lo')].every(e => e.querySelector('svg.vo-lki'))"), [g['lo'] for g in G])
    tm = [(r['b'][:4], r['t'], r['one']) for r in x['rows']]
    ok(t + ' 시각 = 같은 사람 · 같은 분이면 끝 줄에만 · 꼴 «오후 7:20» · 묶음 첫 줄만 뾰족한 모서리', [bool(a[1]) for a in tm] == [True, True, True, False, True, True, False, True, True] and all(re.match(r'^오[전후] \d{1,2}:\d\d$', a[1]) for a in tm if a[1])
       and [a[2] for a in tm] == [True, True, True, True, False, True, True, False, True], tm)
    ps = pg.evaluate("""() => { const w = document.querySelector('.vo-w').getBoundingClientRect(), r = s => document.querySelector(s).getBoundingClientRect();
      return {m: Math.round(w.right - r('.vo-m .vo-b').right), a: Math.round(r('.vo-a .vo-b').left - w.left), h: document.documentElement.scrollHeight - innerHeight - scrollY,
        sr: [...document.querySelectorAll('.vo-r > .sr')].map(e => e.textContent)}; }""")
    ok(t + ' 내 글 = 오른쪽 끝 · 학원 글 = 왼쪽 끝 · 열면 맨 아래 · 읽어 주는 이름표', ps['m'] <= 1 and ps['a'] <= 1 and ps['h'] <= 2 and ps['sr'][0] == '내 글: ' and ps['sr'][-1] == '원장 선생님: ', ps)
    ok(t + ' 지우기 단추 0(마지막 글이 학원 글)', x['dl'] == 0, x['dl'])
    clean(t, x)
    X.shot(pg, 'stream', full_page=True)
    # 확인했어요 표시
    x, ids = fresh(pg, [{'rows': [{'b': '내일 조금 늦어요.'}]}])
    pg.evaluate("i => LecMock.voOk(i)", ids[0])
    load(pg)
    x = p(pg)
    ok(t + ' 학원이 «확인했어요» = 내 글 아래 한 줄 · 지우기 단추 없음', x['ck'] == 1 and x['dl'] == 0 and '학원에서 확인했어요' in x['txt'], (x['ck'], x['dl']))
    # 200줄 · 두 해에 걸침
    x, ids = fresh(pg, [{'rows': [{'b': '긴 이야기 첫 줄'}]}])
    pg.evaluate("i => { for (let n = 0; n < 230; n += 1) LecMock.voReply(i, '답 ' + n, '하늘'); }", ids[0])
    load(pg)
    x = p(pg)
    b = bodies(x)
    ok(t + ' 긴 대화 = 새것 200줄(차례 그대로)', len(b) == 200 and b[0] == '답 30' and b[-1] == '답 229', (len(b), b[:1], b[-1:]))
    x, ids = fresh(pg, [{'rows': [{'b': '지난해 글이에요.'}], 'ago': 400 * DAY}, {'rows': [{'b': '올해 글이에요.'}]}])
    dts = [e['x'] for e in x['line'] if e['k'] == 'dt']
    ok(t + ' 지난해 날짜에는 해를 붙임', dts == ['2025년 11월 3일', '12월 8일'], dts)
    # 글자 그대로(태그 · 줄바꿈 · 긴 낱말)
    x, ids = fresh(pg, [{'rows': [{'b': '<b>굵게</b> & "따옴표"\n둘째 줄 ' + 'a' * 120}]}])
    ok(t + ' 글은 글자 그대로 · 줄바꿈 살림 · 긴 낱말도 가로 넘침 0', bodies(x)[0].startswith('<b>굵게</b> & "따옴표"\n둘째 줄') and x['sw'] <= x['cw'], bodies(x)[0][:40])
    quiet(pg, t)


# ─────────────────────────────── 보내기
def g_send(X):
    pg = X.open(390)
    t = X.eng + ' 보내기:'
    x, _ = fresh(pg)
    pg.evaluate(HOOK, {'ms': 1200})
    write(pg, '  13강 숙제 범위가 궁금해요.  ')
    pg.click('[data-act="vosend"]')
    x = p(pg)
    r = x['rows'][-1] if x['rows'] else {}
    ok(t + ' 누르면 그 자리에 바로(보내는 중 · 흐림 · 시각 없음) · 칸은 빈칸 · 빈 화면 안내 사라짐', bodies(x) == ['13강 숙제 범위가 궁금해요.'] and r['p'] and not r['f'] and r['t'] is None and '보내는 중' in r['sr'] and x['v'] == '' and x['em'] is None and not x['empty'], (x['rows'], x['v']))
    X.shot(pg, 'sending')
    ok(t + ' 답이 오면 됨(흐림 풀림 · 시각)', idle(pg, 0))
    x = p(pg)
    c = calls(pg)
    s0 = srv(pg)
    ok(t + ' 서버 줄 1 · cat ask · 보냄 번호 · 쓴 사람 s · 앞뒤 빈칸 정리', len(s0) == 1 and s0[0]['cat'] == 'ask' and s0[0]['parent'] is None and s0[0]['cid'] and s0[0]['who'] == 's' and s0[0]['body'] == '13강 숙제 범위가 궁금해요.' and not x['rows'][0]['p'] and x['rows'][0]['t'], (s0, c))
    ok(t + ' 화면 주소는 그대로 #say(대화마다 다른 화면 없음)', x['hash'] == '#say', x['hash'])
    # 답을 안 기다리고 다섯 줄
    pg.evaluate("Lec.voicePut = window.__put0")
    for n in range(2, 7):
        send(pg, '이어 쓴 %d째 줄' % n)
    x, s0 = p(pg), srv(pg)
    root = s0[0]['id']
    ok(t + ' 답을 안 기다리고 다섯 줄 더 = 같은 이야기에 이어 붙음(parent 같음) · 화면 여섯 줄 한 묶음', len(s0) == 6 and all(r['parent'] == root for r in s0[1:]) and len(x['rows']) == 6 and len([e for e in x['line'] if e['k'] == 'g']) == 1 and not x['fx'], (len(s0), [r['parent'] == root for r in s0[1:]], x['fx']))
    send(pg, '네')
    ok(t + ' 한 글자도 보내짐', srv(pg)[-1]['body'] == '네' and not p(pg)['fx'], p(pg)['fx'])
    # 스위치
    pg.click('[data-act="voprv"]')
    x = p(pg)
    ok(t + ' 스위치를 켬 → «원장 선생님만 읽어요» + 자물쇠', x['on'] == 'true' and x['to'] == '원장 선생님만 읽어요' and pg.evaluate("!!document.querySelector('#voTo svg')"), (x['on'], x['to']))
    send(pg, '원장 선생님께만 드리는 글')
    a = srv(pg)[-1]
    x = p(pg)
    ok(t + ' 켠 채로 보냄 = 다른 이야기(cat idea · tgt b · parent 없음) · 그 묶음에 자물쇠', a['cat'] == 'idea' and a['tgt'] == 'b' and a['parent'] is None and x['line'][-2 if x['line'][-1]['k'] != 'g' else -1]['lo'] == '원장 선생님께만' and x['on'] == 'true', (a, x['on']))
    send(pg, '이것도 원장 선생님께만')
    b = srv(pg)[-1]
    ok(t + ' 다음 글도 켜진 채 = 그 이야기에 이어 붙음', b['parent'] == a['id'] and b['tgt'] == 'b', b)
    pg.click('[data-act="voprv"]')
    send(pg, '다시 담당 선생님께')
    b = srv(pg)[-1]
    ok(t + ' 끄고 보내면 처음 이야기로 돌아감(원장께만 글과 안 섞임)', b['parent'] == root and b['cat'] == 'ask' and b['tgt'] == 't' and p(pg)['on'] == 'false', b)
    # 쓰는 사람이 다름 = 새 이야기
    who(pg, 'p')
    leave(pg)
    enter(pg)
    send(pg, '보호자가 쓰는 글이에요.')
    b = srv(pg)[-1]
    ok(t + ' 쓰는 사람이 보호자로 바뀜 = 새 이야기(who p)', b['parent'] is None and b['who'] == 'p' and b['cat'] == 'ask', b)
    # 두 번 눌러도 한 줄 · 빈 글
    n = len(srv(pg))
    write(pg, '두 번 눌러도 한 줄')
    pg.evaluate("() => { const b = document.querySelector('[data-act=vosend]'); b.click(); b.click(); }")
    idle(pg)
    ok(t + ' 두 번 눌러도 한 줄', len(srv(pg)) == n + 1, len(srv(pg)) - n)
    write(pg, ' \n  ')
    pg.click('[data-act="vosend"]')
    wait(pg, 300)
    ok(t + ' 빈 글은 안 나감 · 초점은 글 칸', len(srv(pg)) == n + 1 and p(pg)['foc'] == 'voIn', p(pg)['foc'])
    # 다시 받아도 두 번 안 보임
    load(pg)
    x = p(pg)
    ok(t + ' 다시 받아도 화면 줄 = 서버 줄', len(x['rows']) == len(srv(pg)) and len(set(bodies(x))) == len(x['rows']), (len(x['rows']), len(srv(pg))))
    clean(t, x)
    quiet(pg, t)


def g_queue(X):
    pg = X.open(390)
    t = X.eng + ' 차례:'
    x, _ = fresh(pg)
    pg.evaluate(HOOK, {'ms': 700})
    for s in ('첫째 줄', '둘째 줄', '셋째 줄'):
        write(pg, s)
        pg.click('[data-act="vosend"]')
    x = p(pg)
    ok(t + ' 빨리 세 줄 = 셋 다 바로 보임 · 셋 다 보내는 중', bodies(x) == ['첫째 줄', '둘째 줄', '셋째 줄'] and all(r['p'] for r in x['rows']), x['rows'])
    n1 = len(calls(pg))
    until(pg, "() => LecMock.voCalls().filter(c => c.fn === 'put').length === 1")
    x1 = p(pg)
    ok(t + ' 한 번에 하나씩(첫 줄의 답이 오기 전에는 둘째가 안 나감)', n1 == 0 and len(calls(pg)) == 1 and x1['st']['put'], (n1, len(calls(pg))))
    idle(pg, 0)
    c, s0, x = calls(pg), srv(pg), p(pg)
    ok(t + ' 쓴 차례대로 서버에 · 보냄 번호 셋이 다름 · 둘째부터 첫 이야기에 이음', [r['body'] for r in s0] == ['첫째 줄', '둘째 줄', '셋째 줄'] and len(set(k['cid'] for k in c)) == 3 and len(c) == 3 and [k['parent'] for k in c] == [None, s0[0]['id'], s0[0]['id']], c)
    ok(t + ' 화면 차례도 그대로 · 세 줄', bodies(x) == ['첫째 줄', '둘째 줄', '셋째 줄'] and not any(r['p'] for r in x['rows']), x['rows'])
    # 그사이 마무리 = 같은 번호로 새 이야기
    root = s0[0]['id']
    pg.evaluate("Lec.voicePut = window.__put0")
    pg.evaluate("i => { LecMock.voReply(i, '네, 알겠어요.', '하늘'); LecMock.voCalls(true); LecMock.voClose(i); }", root)
    send(pg, '마무리된 줄 모르고 쓴 글')
    c, s0, x = calls(pg), srv(pg), p(pg)
    ok(t + ' 그사이 마무리 = 같은 번호로 한 번 더 · 새 이야기로 들어감', len(c) == 2 and c[0]['parent'] == root and c[1]['parent'] is None and c[0]['cid'] == c[1]['cid'] and s0[-1]['parent'] is None and s0[-1]['body'] == '마무리된 줄 모르고 쓴 글', c)
    ok(t + ' 화면에는 한 번만 · 실패 글 0 · 마무리됐다는 말 0', bodies(x).count('마무리된 줄 모르고 쓴 글') == 1 and not x['fx'] and '마무리' not in x['txt'].replace('마무리된 줄 모르고 쓴 글', ''), (bodies(x), x['fx']))
    send(pg, '그 다음 글')
    ok(t + ' 그 다음 글은 새 이야기에 이음', srv(pg)[-1]['parent'] == s0[-1]['id'], srv(pg)[-1])
    # 14일 지난 이야기 = 새 이야기
    x, ids = fresh(pg, [{'rows': [{'b': '오래된 글'}, {'b': '오래된 답', 'by': '하늘'}], 'ago': 15 * 1440}])
    send(pg, '보름 만에 쓰는 글')
    c = calls(pg)
    ok(t + ' 14일 지난 이야기에는 안 이음 = 처음부터 새 이야기로(헛걸음 없음)', len(c) == 1 and c[0]['parent'] is None and bodies(p(pg)) == ['오래된 글', '오래된 답', '보름 만에 쓰는 글'], c)
    # 보내는 중에 나갔다 와도
    x, _ = fresh(pg)
    pg.evaluate(HOOK, {'ms': 1500})
    write(pg, '보내고 바로 나감')
    pg.click('[data-act="vosend"]')
    leave(pg)
    wait(pg, 2000)
    x = enter(pg)
    ok(t + ' 보내는 중에 목록으로 나갔다 와도 한 줄 · 남은 것 0', bodies(x) == ['보내고 바로 나감'] and x['st']['pend'] == 0 and len(srv(pg)) == 1, (bodies(x), x['st']))
    quiet(pg, t)


def g_fail(X):
    """실패: 망 · 값마다 고쳐 쓰기 · 다시 열어도 남음 · 다른 글은 계속"""
    pg = X.open(390)
    t = X.eng + ' 실패:'
    x, _ = fresh(pg, [{'rows': [{'b': '앞 글'}, {'b': '앞 답', 'by': '하늘'}]}])
    pg.evaluate("LecMock.voFail('net')")
    send(pg, '토요일 자습실을 열어 주세요.')
    x = p(pg)
    ok(t + ' 망 = «보내지 못했어요 · 다시 보내기» + 까닭 · 글은 남음 · 읽어 주는 이름표', x['fx'] == ['보내지 못했어요 · 다시 보내기'] and len(x['fr']) == 1 and x['fr'][0] and x['rows'][-1]['f'] and '보내지 못함' in x['rows'][-1]['sr'] and bodies(x)[-1] == '토요일 자습실을 열어 주세요.', (x['fx'], x['fr']))
    X.shot(pg, 'fail')
    cid = calls(pg)[-1]['cid']
    pg.evaluate("LecMock.voFail(null)")
    # 다른 글은 계속 나감
    send(pg, '다른 글은 나가요.')
    x = p(pg)
    ok(t + ' 실패한 글이 있어도 다른 글은 나감 · 실패한 글은 맨 끝에 남음', srv(pg)[-1]['body'] == '다른 글은 나가요.' and bodies(x)[-2:] == ['다른 글은 나가요.', '토요일 자습실을 열어 주세요.'] and x['st']['pend'] == 1, bodies(x))
    # 앱을 다시 열어도 남음
    pg.reload(wait_until='load')
    until(pg, "() => document.querySelector('#voTw .vo-f')", ms=20000)
    wait(pg, 500)
    x = p(pg)
    ok(t + ' 앱을 다시 열어도 남음(저절로 보내지는 않음)', bodies(x)[-1] == '토요일 자습실을 열어 주세요.' and x['fx'] == ['보내지 못했어요 · 다시 보내기'] and '토요일' not in srv(pg)[-1]['body'], (bodies(x), x['fx']))
    pg.evaluate("LecMock.voCalls(true)")
    pg.click('[data-act="voretry"]')
    idle(pg, 0)
    c, x = calls(pg), p(pg)
    ok(t + ' 다시 보내기 = 같은 번호로 · 서버에 한 줄 · 화면에 한 줄 · 이 기기 보관도 비움', len(c) == 1 and c[0]['cid'] == cid and [r['body'] for r in srv(pg)].count('토요일 자습실을 열어 주세요.') == 1 and bodies(x).count('토요일 자습실을 열어 주세요.') == 1 and pg.evaluate("Lec.lsGet('lec-vo-pend', null)") is None, c)
    # 서버에는 들어갔는데 답이 끊김
    pg.evaluate(HOOK, {'by': {'답이 끊긴': 'lost'}})
    send(pg, '답이 끊긴 글')
    a = [r['body'] for r in srv(pg)].count('답이 끊긴 글')
    load(pg)
    x = p(pg)
    ok(t + ' 서버에는 들어갔는데 답만 끊김 → 다시 받으면 «보내지 못했어요»가 저절로 걷힘 · 서버 한 줄 · 화면 한 줄', a == 1 and bodies(x).count('답이 끊긴 글') == 1 and not x['fx'] and x['st']['pend'] == 0, (a, bodies(x), x['fx']))
    # 같은 글을 앞에 쓴 적이 있어도, 정말 못 나간 글은 걷히지 않음
    send(pg, '네, 알겠어요')
    pg.context.clock.fast_forward(15000)
    pg.evaluate("LecMock.voFail('net')")
    send(pg, '네, 알겠어요')
    pg.evaluate("LecMock.voFail(null)")
    load(pg)
    x = p(pg)
    n = [r['body'] for r in srv(pg)].count('네, 알겠어요')
    if x['fx']:
        pg.click('[data-act="voretry"]')
        idle(pg, 0)
    y = p(pg)
    ok(t + ' 앞에 같은 글을 쓴 적이 있어도 못 나간 글은 그대로 남음 → 다시 보내면 두 줄', n == 1 and x['fx'] == ['보내지 못했어요 · 다시 보내기'] and bodies(y).count('네, 알겠어요') == 2 and not y['fx'] and [r['body'] for r in srv(pg)].count('네, 알겠어요') == 2, (n, x['fx'], y['fx'], bodies(y)[-3:]))
    # 값마다
    tx = {'day': '오늘은 더 보낼 수 없어요. 내일 다시 써 주세요.', 'open': '답을 기다리는 이야기가 많아요. 답이 온 뒤에 다시 써 주세요.', 'dup': '같은 글을 방금 보냈어요.'}
    for i, e in enumerate(tx):
        pg.evaluate("e => LecMock.voFail(e)", e)
        send(pg, '고쳐 쓸 글 %d' % i)
        x = p(pg)
        pg.evaluate("LecMock.voFail(null)")
        n = len(srv(pg))
        pg.click('[data-act="voedit"]')
        wait(pg, 300)
        y = p(pg)
        ok(t + ' %s = «고쳐 쓰기» + 까닭 → 누르면 글이 칸으로 · 그 줄은 사라짐' % e, x['fx'] == ['보내지 못했어요 · 고쳐 쓰기'] and x['fr'] == [tx[e]] and y['v'] == '고쳐 쓸 글 %d' % i and y['foc'] == 'voIn' and not y['fx'] and y['st']['pend'] == 0 and len(srv(pg)) == n, (x['fx'], x['fr'], y['v'], y['foc']))
        write(pg, '')
    # 고쳐 쓰기: 원장께만이던 글은 스위치가 켜진 채로 · 쓰던 글이 있으면 앞에 붙음
    pg.click('[data-act="voprv"]')
    pg.evaluate("LecMock.voFail('day')")
    send(pg, '원장께만 가던 글')
    pg.click('[data-act="voprv"]')
    write(pg, '쓰던 글')
    pg.evaluate("LecMock.voFail(null)")
    pg.click('[data-act="voedit"]')
    wait(pg, 300)
    x = p(pg)
    ok(t + ' 고쳐 쓰기: 원장께만이던 글 = 스위치 켜짐(담당께 새지 않음) · 쓰던 글은 뒤에 남음', x['v'] == '원장께만 가던 글\n쓰던 글' and x['on'] == 'true', (x['v'], x['on']))
    # 합치면 500자가 넘음 = 자르지 않고 안내 · 두 글 다 그대로
    pg.evaluate("LecMock.voFail('day')")
    write(pg, '나' * 300)
    pg.click('[data-act="vosend"]')
    idle(pg)
    pg.evaluate("LecMock.voFail(null)")
    write(pg, '다' * 200)
    a = p(pg)
    pg.click('.vo-fx [data-act="voedit"]')
    wait(pg, 300)
    x = p(pg)
    ok(t + ' 고쳐 쓰기: 합쳐 500자가 넘으면 자르지 않고 안내 · 못 보낸 글도 쓰던 글도 그대로', len(a['fx']) == 1 and x['be'] == '쓰던 글을 먼저 보내 주세요. 함께 넣으면 500자가 넘어요.' and x['v'] == '다' * 200 and x['fx'] == a['fx'] and bodies(x)[-1] == '나' * 300, (a['fx'], x['be'], len(x['v'] or ''), x['fx']))
    write(pg, '다' * 199)
    pg.click('.vo-fx [data-act="voedit"]')
    wait(pg, 300)
    x = p(pg)
    ok(t + ' 고쳐 쓰기: 딱 500자는 됨', x['v'] == '나' * 300 + '\n' + '다' * 199 and not x['fx'], (len(x['v'] or ''), x['fx'], x['be']))
    quiet(pg, t)


def g_fail30(X):
    """답 없는 망 30초(시계를 앞당김) · 늦게 온 답 · 이 폰에 사흘 넘은 글"""
    pg = X.open(390)
    t = X.eng + ' 30초:'
    x, _ = fresh(pg)
    pg.evaluate(HOOK, {'by': {'멈춘': 'hang'}})
    send(pg, '멈춘 글', settle=False)
    send(pg, '뒤에 쓴 글', settle=False)
    wait(pg, 600)
    x = p(pg)
    ok(t + ' 답이 없는 동안 = 둘 다 보내는 중 · 뒤의 글은 기다림', [r['p'] and not r['f'] for r in x['rows']] == [True, True] and not calls(pg), x['rows'])
    pg.context.clock.fast_forward(26500)
    wait(pg, 300)
    a = p(pg)['fx']
    pg.context.clock.fast_forward(4000)
    wait(pg, 900)
    x = p(pg)
    ok(t + ' 27초까지 기다림 → 30초에 «보내지 못했어요 · 다시 보내기» · 뒤의 글은 나감', a == [] and x['fx'] == ['보내지 못했어요 · 다시 보내기'] and [r['body'] for r in srv(pg)] == ['뒤에 쓴 글'] and x['st']['pend'] == 1, (a, x['fx'], [r['body'] for r in srv(pg)]))
    pg.evaluate("window.__hung()")
    wait(pg, 900)
    load(pg)
    x = p(pg)
    ok(t + ' 늦게 온 «됨» = 그대로 받음(실패 줄이 사라지고 한 줄)', not x['fx'] and x['st']['pend'] == 0 and sorted(bodies(x)) == sorted(['뒤에 쓴 글', '멈춘 글']) and len(srv(pg)) == 2, (x['fx'], bodies(x)))
    # 다시 보낸 뒤에 처음 것이 늦게 옴
    x, _ = fresh(pg)
    pg.evaluate(HOOK, {'by': {'멈춘': 'hang'}})
    send(pg, '멈춘 글', settle=False)
    pg.context.clock.fast_forward(30500)
    until(pg, "() => document.querySelector('[data-act=voretry]')")
    pg.click('[data-act="voretry"]')
    idle(pg, 0)
    pg.evaluate("window.__hung()")
    wait(pg, 700)
    x = p(pg)
    ok(t + ' 다시 보낸 뒤 처음 것이 늦게 와도 서버 한 줄 · 화면 한 줄', bodies(x) == ['멈춘 글'] and len(srv(pg)) == 1 and not x['fx'], (bodies(x), len(srv(pg)), x['fx']))
    # 이 기기에 남은 글: 사흘 안 = 보임 · 넘으면 버림
    for dd, n in ((2, 1), (4, 0)):
        pg.evaluate("LecMock.voFail('net')")
        send(pg, '남은 글 %d' % dd)
        pg.evaluate("d => { const o = Lec.lsGet('lec-vo-pend', null); o.p.forEach(p => { p.at -= d * 86400000; }); Lec.lsSet('lec-vo-pend', o); }", dd)
        pg.reload(wait_until='load')
        until(pg, "() => document.querySelector('#voTw .vo-g')", ms=20000)
        wait(pg, 500)
        x = p(pg)
        ok(t + ' 못 보낸 글이 %d일 지남 = %s' % (dd, '남아 있음' if n else '버림'), bodies(x).count('남은 글 %d' % dd) == n, bodies(x))
        if n:
            pg.click('[data-act="voretry"]')
            idle(pg, 0)
    quiet(pg, t)


def g_del(X):
    pg = X.open(390)
    t = X.eng + ' 지우기:'
    dlg = []
    pg.on('dialog', lambda d: dlg.append(d.message))
    x, ids = fresh(pg, [{'rows': [{'b': '앞 이야기'}, {'b': '앞 답', 'by': '하늘'}], 'ago': 60}])
    pg.click('[data-act="voprv"]')
    send(pg, '지울 글이에요.')
    x = p(pg)
    ok(t + ' 맨 끝 · 첫 글 하나 · 학원이 읽기 전 = 단추 1', x['dl'] == 1 and x['line'][-1]['k'] == 'g' and x['line'][-1]['dl'], x['dl'])
    pg.click('[data-act="vodel"]')
    until(pg, "() => !document.querySelector('.vo-dl')")
    wait(pg, 400)
    x = p(pg)
    ok(t + ' 확인 뒤 지움 → 화면 · 서버에서 빠짐 · 앞 이야기는 그대로', bodies(x) == ['앞 이야기', '앞 답'] and len(srv(pg)) == 2 and dlg == ['이 글을 지울까요? 학원이 읽기 전에만 지울 수 있어요.'], (bodies(x), dlg))
    # 학원이 읽은 뒤
    ok(t + ' 원장께만 글을 지운 뒤에도 스위치는 켜진 그대로(저절로 꺼지지 않음)', x['on'] == 'true', x['on'])
    send(pg, '읽힌 뒤 지우려는 글')
    pg.evaluate("i => LecMock.voSeen(i)", srv(pg)[-1]['id'])
    pg.click('[data-act="vodel"]')
    until(pg, "() => document.querySelector('#voBe').textContent")
    wait(pg, 400)
    x = p(pg)
    ok(t + ' 그사이 학원이 읽음 = 안내 한 줄 · 단추 사라짐 · 글은 남음', x['be'] == '학원이 이미 읽은 글은 지울 수 없어요.' and x['dl'] == 0 and bodies(x)[-1] == '읽힌 뒤 지우려는 글', (x['be'], x['dl']))
    load(pg)
    ok(t + ' 다시 받아도 단추가 되살아나지 않음', p(pg)['dl'] == 0)
    # 이어 쓴 뒤
    x, _ = fresh(pg)
    send(pg, '첫 글')
    a = p(pg)['dl']
    send(pg, '이어 쓴 글')
    x = p(pg)
    ok(t + ' 이어 쓴 뒤 = 단추 없음', a == 1 and x['dl'] == 0, (a, x['dl']))
    # 답이 온 뒤
    x, ids = fresh(pg, [{'rows': [{'b': '첫 글'}]}])
    a = x['dl']
    pg.evaluate("i => LecMock.voReply(i, '답이에요.', '하늘')", ids[0])
    load(pg)
    ok(t + ' 답이 온 뒤 = 단추 없음', a == 1 and p(pg)['dl'] == 0, a)
    quiet(pg, t)


def g_draft(X):
    pg = X.open(390)
    t = X.eng + ' 쓰던 글:'
    x, _ = fresh(pg, [{'rows': [{'b': '앞 글'}, {'b': '앞 답', 'by': '하늘'}]}])
    pg.click('[data-act="voprv"]')
    write(pg, '쓰다 만 글\n둘째 줄')
    leave(pg)
    x = enter(pg)
    ok(t + ' 나갔다 와도 그대로 · 스위치도 · 칸 높이도 두 줄', x['v'] == '쓰다 만 글\n둘째 줄' and x['on'] == 'true' and pg.evaluate("document.getElementById('voIn').offsetHeight") > 60, (x['v'], x['on']))
    pg.reload(wait_until='load')
    until(pg, "() => document.querySelector('#voIn')", ms=20000)
    wait(pg, 700)
    x = p(pg)
    ok(t + ' 앱을 다시 열어도 그대로', x['v'] == '쓰다 만 글\n둘째 줄' and x['on'] == 'true', (x['v'], x['on']))
    d = pg.evaluate("Lec.lsGet('lec-vo-draft', null)")
    ok(t + ' 이 기기 보관 꼴 {h, t, c, u, at} · 스위치에 손댐 u 1 · 열쇠는 지문만', sorted(d) == ['at', 'c', 'h', 't', 'u'] and d['c'] == 'idea' and d['u'] == 1 and pg.evaluate("h => h !== Lec.lsGet('lec-key', '')", d['h']), d)
    # 앞 판에서 쓰던 글(옛 종류) = 원장께만이 켜진 채로
    for c0, on in (('thx', 'true'), ('talk', 'true'), ('ask', 'false')):
        pg.evaluate("c => { const o = Lec.lsGet('lec-vo-draft', null); o.c = c; Lec.lsSet('lec-vo-draft', o); }", c0)
        pg.reload(wait_until='load')
        until(pg, "() => document.querySelector('#voIn')", ms=20000)
        wait(pg, 500)
        x = p(pg)
        ok(t + ' 앞 판의 쓰던 글 %s → 스위치 %s · 글 그대로' % (c0, on), x['on'] == on and x['v'].startswith('쓰다 만 글'), (x['on'], x['v']))
    send(pg, '쓰다 만 글 보냄')
    ok(t + ' 보낸 뒤 = 보관 없음', pg.evaluate("Lec.lsGet('lec-vo-draft', null)") is None)
    leave(pg)
    x = enter(pg)
    ok(t + ' 보낸 뒤 다시 들어오면 빈칸', x['v'] == '', x['v'])
    # 하루 넘으면 없음 · 다른 열쇠의 글도 안 나옴
    for nm, js in (('하루 넘음', "o => { o.at -= 86400001; }"), ('다른 학생의 글', "o => { o.h = 'zz'; }")):
        write(pg, '묵은 글')
        pg.evaluate("() => { const o = Lec.lsGet('lec-vo-draft', null); (%s)(o); Lec.lsSet('lec-vo-draft', o); }" % js)
        pg.reload(wait_until='load')
        until(pg, "() => document.querySelector('#voIn')", ms=20000)
        wait(pg, 500)
        x = p(pg)
        ok(t + ' %s = 안 나옴 · 보관도 지움' % nm, x['v'] == '' and pg.evaluate("Lec.lsGet('lec-vo-draft', null)") is None, x['v'])
    quiet(pg, t)


def g_who(X):
    pg = X.open(390)
    t = X.eng + ' 이 폰은:'
    ls = lambda: pg.evaluate("[Lec.lsGet('lec-who0', null), Lec.lsGet('lec-vo-who', null)]")
    pg.evaluate("Lec.lsDel('lec-who0'); Lec.lsDel('lec-vo-who')")
    x, _ = fresh(pg, w=None)
    ok(t + ' 고른 적 없음 = 쓰는 줄 위에 한 번 물음(학생 · 보호자) · 스위치 자리', x['w'] == '0' and x['on'] is None and pg.evaluate("[...document.querySelectorAll('#voWr .vo-chip')].map(e => e.textContent + e.dataset.v).join()") == '학생s,보호자p', (x['w'], x['on']))
    write(pg, '먼저 쓴 글')
    pg.click('[data-act="vosend"]')
    wait(pg, 300)
    x = p(pg)
    ok(t + ' 안 고르고 보내기 = 안내 한 줄 · 글은 칸에 그대로 · 안 나감', x['be'] == '학생인지 보호자인지 먼저 골라 주세요.' and x['v'] == '먼저 쓴 글' and not x['rows'] and not srv(pg), (x['be'], x['v']))
    pg.click('[data-act="vowho"][data-v="p"]')
    x = p(pg)
    ok(t + ' 고르면 물음이 사라지고 스위치가 나옴 · 안내도 사라짐 · 두 기억이 같은 값', x['w'] == '1' and x['on'] == 'false' and x['be'] == '' and ls() == ['p', 'p'] and x['v'] == '먼저 쓴 글', (x['w'], x['on'], x['be'], ls()))
    pg.click('[data-act="vosend"]')
    idle(pg, 0)
    ok(t + ' 보호자로 보냄', srv(pg)[-1]['who'] == 'p', srv(pg)[-1]['who'])
    leave(pg)
    ok(t + ' 다시 들어와도 안 물음', enter(pg)['w'] == '1')
    # 이름 판에서 바꿈
    leave(pg)
    pg.click('.top .av')
    until(pg, "() => document.querySelector('[data-act=mewho]')")
    wait(pg, 500)
    a = pg.evaluate("[...document.querySelectorAll('[data-act=mewho]')].map(e => e.getAttribute('data-v') + e.getAttribute('aria-pressed')).join()")
    pg.click('[data-act="mewho"][data-v="s"]')
    wait(pg, 300)
    ok(t + ' 이름 판 «이 폰은» = 보호자로 보임 → 학생으로 바꾸면 두 기억 모두 학생', a == 'sfalse,ptrue' and ls() == ['s', 's'], (a, ls()))
    pg.keyboard.press('Escape')
    wait(pg, 500)
    enter(pg)
    send(pg, '학생이 쓰는 글')
    ok(t + ' 바꾼 뒤 보내면 학생으로', srv(pg)[-1]['who'] == 's' and srv(pg)[-1]['parent'] is None, srv(pg)[-1])
    # 두 기억이 서로 다름 = 다시 물음 · 하나만 있음 = 그 값
    pg.evaluate("Lec.lsSet('lec-who0', 's'); Lec.lsSet('lec-vo-who', 'p')")
    leave(pg)
    a = enter(pg)['w']
    pg.click('[data-act="vowho"][data-v="s"]') if a == '0' else None
    ok(t + ' 두 기억이 서로 다름 = 다시 한 번 물음 → 고르면 같아짐', a == '0' and ls() == ['s', 's'], (a, ls()))
    pg.evaluate("Lec.lsDel('lec-who0'); Lec.lsSet('lec-vo-who', 'p')")
    leave(pg)
    x = enter(pg)
    ok(t + ' 예전 히즈톡에서만 고른 폰 = 안 물음(그 값)', x['w'] == '1' and x['st']['who'] == 'p', (x['w'], x['st']['who']))
    quiet(pg, t)


def g_switch(X):
    pg = X.open(390)
    t = X.eng + ' 스위치:'
    A = {'rows': [{'b': '담당께 쓴 글'}, {'b': '담당 답', 'by': '하늘'}]}
    I = {'cat': 'idea', 'rows': [{'b': '원장께만 쓴 글'}, {'b': '원장 답', 'by': '원장'}]}
    x, _ = fresh(pg, [dict(A, ago=60), I])
    ok(t + ' 마지막 글이 원장께만 = 켜진 채 시작', x['on'] == 'true' and x['to'] == '원장 선생님만 읽어요', (x['on'], x['to']))
    x, _ = fresh(pg, [dict(I, ago=60), A])
    ok(t + ' 마지막 글이 담당께 = 꺼진 채 시작', x['on'] == 'false' and x['to'] == '담당 · 원장 선생님이 읽어요', (x['on'], x['to']))
    x, _ = fresh(pg, [dict(A, ago=20 * 1440), dict(I, ago=15 * 1440)])
    ok(t + ' 원장께만 글이 14일 넘게 지남 = 꺼진 채', x['on'] == 'false', x['on'])
    x, ids = fresh(pg, [dict(I, ago=60), A])
    pg.evaluate("i => LecMock.voReply(i, '원장 선생님이 따로 드리는 답', '원장')", ids[0])
    load(pg)
    x = p(pg)
    ok(t + ' 보고 있는데 원장께만 이야기의 답이 옴(손대지 않음 · 빈칸) = 따라 켜짐', x['on'] == 'true', x['on'])
    write(pg, '원장께 답하는 중')
    pg.evaluate("i => LecMock.voReply(i, '담당의 새 답', '하늘')", ids[1])
    load(pg)
    x = p(pg)
    ok(t + ' 쓰는 중에 다른 곳의 답이 와도 스위치 그대로', x['on'] == 'true' and x['v'] == '원장께 답하는 중', (x['on'], x['v']))
    pg.click('[data-act="vosend"]')
    idle(pg, 0)
    ok(t + ' 그대로 보내면 원장께만', srv(pg)[-1]['tgt'] == 'b' and srv(pg)[-1]['parent'] == ids[0], srv(pg)[-1])
    # 저절로는 켜기만 함(손대지 않았고 빈칸이어도 담당의 답에 꺼지지 않음)
    x, ids = fresh(pg, [dict(A, ago=60), I])
    a = x['on']
    pg.evaluate("i => LecMock.voReply(i, '담당의 새 답이에요', '하늘')", ids[0])
    load(pg)
    x = p(pg)
    ok(t + ' 켜진 채 담당의 답이 옴(손대지 않음 · 빈칸) = 저절로 꺼지지 않음', a == 'true' and x['on'] == 'true' and bodies(x)[-1] == '담당의 새 답이에요', (a, x['on'], bodies(x)[-1:]))
    # 원장이 나에게만 답한 뒤 담당께 쓴 글이 더 있음 = 내가 마지막으로 보낸 곳
    x, ids = fresh(pg, [dict(I, ago=60), {'rows': [{'b': '담당께 마지막으로 쓴 글'}]}])
    ok(t + ' 내가 마지막으로 보낸 곳이 담당께 = 꺼진 채 시작', x['on'] == 'false', x['on'])
    # 못 보낸 담당 글은 «마지막 글»이 아님
    x, ids = fresh(pg, [I])
    pg.click('[data-act="voprv"]')
    pg.evaluate("LecMock.voFail('net')")
    send(pg, '담당께 보내려다 못 나간 글')
    pg.evaluate("LecMock.voFail(null)")
    a = p(pg)
    pg.reload(wait_until='load')
    until(pg, "() => document.querySelectorAll('#voTw .vo-r').length === 3", ms=20000)
    wait(pg, 500)
    x = p(pg)
    ok(t + ' 못 보낸 담당 글은 마지막 글로 치지 않음 = 다시 들어오면 켜짐', a['on'] == 'false' and len(a['fx']) == 1 and x['on'] == 'true' and len(x['fx']) == 1, (a['on'], a['fx'], x['on'], x['fx']))
    # 지난 대화를 받기 전에 쓰기 시작함 = 받고 나서 켜짐(원장께만 이어 가던 사람의 글이 담당께 가지 않게)
    fresh(pg, [I])
    leave(pg)
    pg.reload(wait_until='load')
    ready(pg)
    pg.evaluate("() => { const f = Lec.voiceMe; Lec.voiceMe = (...a) => new Promise(r => setTimeout(() => r(f(...a)), 1500)); }")
    pg.click('.lth .vo-hb')
    until(pg, "() => document.querySelector('#voIn')")
    write(pg, '받기 전에 쓰기 시작한 글')
    a = p(pg)['on']
    wait(pg, 2200)
    x = p(pg)
    ok(t + ' 지난 대화를 받기 전에 쓰기 시작 → 받으면 켜짐 · 쓰던 글 그대로', a == 'false' and x['on'] == 'true' and x['v'] == '받기 전에 쓰기 시작한 글' and x['st']['pend'] == 0, (a, x['on'], x['v']))
    # 손댐 = 그대로
    x, ids = fresh(pg, [I])
    pg.click('[data-act="voprv"]')
    a = p(pg)['on']
    pg.evaluate("i => LecMock.voReply(i, '원장의 답 하나 더', '원장')", ids[0])
    load(pg)
    x = p(pg)
    ok(t + ' 손으로 끈 뒤에는 원장께만 답이 와도 꺼진 그대로', a == 'false' and x['on'] == 'false', (a, x['on']))
    # 담당 없는 반
    x, _ = fresh(pg, tn=())
    ok(t + ' 담당 선생님이 없는 반 = «원장 선생님이 읽어요»', x['to'] == '원장 선생님이 읽어요' and '원장 선생님이 읽어요.' in (x['em'] or ''), (x['to'], x['em']))
    quiet(pg, t)


def g_new(X):
    """보고 있는 동안 온 답"""
    pg = X.open(390)
    t = X.eng + ' 새 답:'
    rows = []
    for n in range(14):
        rows += [{'b': '긴 대화를 만드는 %d째 글이에요. 두 줄쯤 되도록 조금 길게 씁니다.' % n}, {'b': '%d째 답이에요.' % n, 'by': '하늘'}]
    x, ids = fresh(pg, [{'rows': rows}])
    ok(t + ' 들어오면 맨 아래 · 새 답 단추 숨김 · 읽어 주는 글 없음', x['gap'] <= 2 and x['dn'] is False and x['say'] == '', (x['gap'], x['dn'], x['say']))
    pg.evaluate("i => LecMock.voReply(i, '맨 아래에서 받은 답', '하늘')", ids[0])
    n0 = len(calls(pg, 'me'))
    pg.context.clock.fast_forward(20500)
    ok(t + ' 20초마다 저절로 다시 받음', until(pg, "() => document.querySelector('#voTw').innerText.includes('맨 아래에서 받은 답')") and len(calls(pg, 'me')) > n0)
    wait(pg, 900)
    x = p(pg)
    ok(t + ' 맨 아래를 보고 있었음 = 따라 내려감 · 단추 없음 · «새 답 · 하늘 선생님: …» 읽어 줌', x['gap'] <= 2 and x['dn'] is False and x['say'] == '새 답 · 하늘 선생님: 맨 아래에서 받은 답', (x['gap'], x['dn'], x['say']))
    pg.evaluate("window.scrollTo(0, 100)")
    wait(pg, 900)
    y0 = pg.evaluate("scrollY")
    pg.evaluate("i => LecMock.voReply(i, '위를 볼 때 온 답', '원장')", ids[0])
    load(pg)
    x = p(pg)
    ok(t + ' 위를 보고 있었음 = 자리 그대로 · «새 답 보기» 나옴 · 읽어 줌', abs(pg.evaluate("scrollY") - y0) <= 2 and x['dn'] is True and x['say'] == '새 답 · 원장 선생님: 위를 볼 때 온 답', (y0, pg.evaluate("scrollY"), x['dn'], x['say']))
    X.shot(pg, 'newdown')
    pg.click('[data-act="vodn"]')
    r = until(pg, "() => document.documentElement.scrollHeight - innerHeight - scrollY <= 2")
    x = p(pg)
    ok(t + ' 누르면 맨 아래로 · 단추 사라짐', r and x['dn'] is False, (x['gap'], x['dn']))
    # 손으로 내려도 사라짐
    wait(pg, 800)
    pg.evaluate("window.scrollTo(0, 100)")
    wait(pg, 400)
    pg.evaluate("i => LecMock.voReply(i, '또 온 답', '하늘')", ids[0])
    load(pg)
    a = p(pg)['dn']
    pg.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)")
    wait(pg, 400)
    ok(t + ' 손으로 맨 아래까지 내려도 단추 사라짐', a is True and p(pg)['dn'] is False, a)
    # 위를 보다가 내가 보냄 = 맨 아래
    pg.evaluate("window.scrollTo(0, 100)")
    wait(pg, 400)
    send(pg, '위를 보다가 보낸 글')
    r = until(pg, "() => document.documentElement.scrollHeight - innerHeight - scrollY <= 2")
    ok(t + ' 위를 보다가 내가 보내면 맨 아래로', r, p(pg)['gap'])
    # 새 것이 없으면 화면을 안 건드림 · 가려져 있으면 쉼
    wait(pg, 800)
    pg.evaluate("window.scrollTo(0, 200); window.__el = document.querySelector('#voTw .vo-g')")
    wait(pg, 300)
    load(pg)
    ok(t + ' 새것이 없으면 다시 안 그림 · 자리 그대로', pg.evaluate("window.__el.isConnected && scrollY === 200"))
    n0 = len(calls(pg, 'me'))
    pg.evaluate("Object.defineProperty(document, 'visibilityState', {configurable: true, get: () => 'hidden'})")
    pg.context.clock.fast_forward(20500)
    wait(pg, 500)
    a = len(calls(pg, 'me')) - n0
    pg.evaluate("Object.defineProperty(document, 'visibilityState', {configurable: true, get: () => 'visible'}); document.dispatchEvent(new Event('visibilitychange'))")
    wait(pg, 500)
    ok(t + ' 가려져 있으면 안 물음 · 돌아오면 바로 물음', a == 0 and len(calls(pg, 'me')) - n0 >= 1, (a, len(calls(pg, 'me')) - n0))
    leave(pg)
    n0 = len(calls(pg, 'me'))
    pg.context.clock.fast_forward(41000)
    wait(pg, 500)
    ok(t + ' 화면을 나가면 더 안 물음', len(calls(pg, 'me')) == n0, len(calls(pg, 'me')) - n0)
    quiet(pg, t)


def g_enter(X):
    for w in (1280, 390):
        pg = X.open(w)
        mob = w < 700
        t = '%s Enter(%s):' % (X.eng, '폰' if mob else 'PC')
        x, _ = fresh(pg, [{'rows': [{'b': '앞 글'}, {'b': '앞 답', 'by': '하늘'}]}])
        if not mob:
            ok(t + ' 들어오면 초점이 글 칸에 · 맨 위 한 줄은 «이 컴퓨터에서만»', x['foc'] == 'voIn' and x['line'][0]['x'] == '이 대화는 이 컴퓨터에서만 보여요', (x['foc'], x['line'][0]))
        n = len(srv(pg))
        write(pg, '조합 중인 글')
        pg.evaluate("() => { const t = document.getElementById('voIn'); for (const o of [{isComposing: true}, {keyCode: 229}]) t.dispatchEvent(new KeyboardEvent('keydown', Object.assign({key: 'Enter', keyCode: 13, bubbles: true, cancelable: true}, o))); }")
        wait(pg, 300)
        ok(t + ' 한글 조합 중 Enter(isComposing · 229) = 안 보냄', len(srv(pg)) == n and p(pg)['v'] == '조합 중인 글')
        pg.focus('#voIn')
        pg.keyboard.press('End')
        pg.keyboard.press('Enter' if mob else 'Shift+Enter')
        wait(pg, 300)
        ok(t + (' Enter = 줄바꿈' if mob else ' Shift+Enter = 줄바꿈'), len(srv(pg)) == n and p(pg)['v'] == '조합 중인 글\n', repr(p(pg)['v']))
        pg.keyboard.type('two')
        pg.keyboard.press('Control+Enter' if mob else 'Enter')
        idle(pg, 0)
        x = p(pg)
        ok(t + (' Ctrl+Enter' if mob else ' Enter') + ' = 보냄 · 초점은 글 칸에 그대로', srv(pg)[-1]['body'] == '조합 중인 글\ntwo' and x['v'] == '' and x['foc'] == 'voIn', (srv(pg)[-1]['body'], x['foc']))
        if not mob:
            write(pg, 'Ctrl 로도')
            pg.focus('#voIn')
            pg.keyboard.press('Control+Enter')
            idle(pg, 0)
            ok(t + ' Ctrl+Enter 도 보냄', srv(pg)[-1]['body'] == 'Ctrl 로도')
        # 보내기 · 스위치를 눌러도 자판이 안 내려감
        pg.focus('#voIn')
        pg.click('[data-act="voprv"]')
        a = p(pg)['foc']
        pg.click('[data-act="voprv"]')
        write(pg, '단추로 보냄')
        pg.click('[data-act="vosend"]')
        idle(pg, 0)
        ok(t + ' 스위치 · 보내기 단추를 눌러도 초점은 글 칸에', a == 'voIn' and p(pg)['foc'] == 'voIn', (a, p(pg)['foc']))
        # 500자
        write(pg, '가' * 499)
        a = p(pg)['be']
        pg.focus('#voIn')
        pg.keyboard.press('End')
        pg.keyboard.type('나다라')
        x = p(pg)
        ok(t + ' 499자 = 안내 없음 · 500자에서 멈춤 · «500자까지 쓸 수 있어요.»', a == '' and x['v'] == '가' * 499 + '나' and x['be'] == '500자까지 쓸 수 있어요.', (a, len(x['v']), x['be']))
        pg.click('[data-act="vosend"]')
        idle(pg, 0)
        x = p(pg)
        ok(t + ' 500자 보내짐 · 안내 사라짐', len(srv(pg)[-1]['body']) == 500 and x['be'] == '' and not x['fx'], (len(srv(pg)[-1]['body']), x['be'], x['fx']))
        quiet(pg, t)


def g_focus(X):
    """초점 · 읽어 주는 줄 · 아주 좁은 곳 · 가로로 쥔 폰"""
    SR = "() => document.querySelector('#voSr').textContent"
    AC = "() => { const a = document.activeElement; return a && a !== document.body ? a.id || a.getAttribute('data-act') : ''; }"
    for w in (390, 1280):
        pg = X.open(w)
        t = '%s 초점 %s:' % (X.eng, '폰' if w < 700 else 'PC')
        x, ids = fresh(pg, [{'rows': [{'b': '앞 글'}, {'b': '앞 답', 'by': '하늘'}]}])
        pg.evaluate("LecMock.voFail('net')")
        send(pg, '못 나간 글')
        pg.evaluate("LecMock.voFail(null)")
        wait(pg, 200)
        a = pg.evaluate(SR)
        ok(t + ' 못 보냄을 읽어 주는 줄에도 까닭과 함께', a.startswith('보내지 못했어요 · ') and len(a) > 14, a)
        # 다시 그려도 그 단추에
        pg.focus('.vo-fx [data-act="voretry"]')
        pg.evaluate("i => LecMock.voReply(i, '그사이 온 답', '하늘')", ids[0])
        load(pg)
        a, b = pg.evaluate(AC), pg.evaluate(SR)
        ok(t + ' 새 답이 와서 다시 그려도 초점은 그 단추에 · 새 답도 읽어 줌', a == 'voretry' and '그사이 온 답' in b, (a, b))
        # 누른 단추가 없어짐
        pg.evaluate("document.querySelector('.vo-fx [data-act=voretry]').click()")
        idle(pg, 0)
        a = pg.evaluate(AC)
        ok(t + (' 다시 보낸 뒤 단추가 없어지면 글 칸으로(마우스가 있는 기기)' if w > 700 else ' 다시 보낸 뒤 단추가 없어져도 글 칸으로 안 감(자판이 불쑥 안 뜸)'), (a == 'voIn') == (w > 700) and not p(pg)['fx'], a)
        quiet(pg, t)
    t = X.eng + ' 좁은 곳:'
    pg = X.open(390)
    fresh(pg, [{'rows': [{'b': '글 %d' % i} for i in range(12)]}])
    IM = "() => { const i = document.querySelector('.vo-top .vo-fi'), h = document.querySelector('.vo-h'); return {im: !!i && i.getBoundingClientRect().width > 0, h: h.getBoundingClientRect().width > 0, sw: document.documentElement.scrollWidth - innerWidth}; }"
    pg.set_viewport_size({'width': 250, 'height': 560})
    wait(pg, 300)
    a = pg.evaluate(IM)
    pg.set_viewport_size({'width': 320, 'height': 560})
    wait(pg, 300)
    b = pg.evaluate(IM)
    ok(t + ' 폭 250 = 머리의 그림만 빠지고 넘침 0 · 320 = 그림 있음', a == {'im': False, 'h': True, 'sw': 0} and b['im'] and b['sw'] <= 0, (a, b))
    # 가로로 쥐고 자판까지: 머리는 붙어 있지 않음 · 쓰는 줄은 아래에
    pg.set_viewport_size({'width': 740, 'height': 280})
    wait(pg, 300)
    pg.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)")
    wait(pg, 300)
    a = pg.evaluate(END)
    ok(t + ' 가로로 쥐고 자판(보이는 높이 280) = 머리는 글과 함께 올라감 · 쓰는 줄은 아래 · 끝이 보임', a['top'] < 0 and a['bar'] == 0 and a['end'] >= 0, a)
    quiet(pg, t)


def g_late(X):
    """지난 대화가 늦게 오는 망 = 원장께만 이어 가던 집의 글이 담당께 가지 않음"""
    t = X.eng + ' 늦은 목록:'
    I = [{'cat': 'idea', 'rows': [{'b': '원장 선생님께만 상담드려요'}]}]
    A = [{'cat': 'ask', 'rows': [{'b': '담당께 쓴 글'}]}]
    pg = X.open(390)

    def reopen(seed):
        fresh(pg, seed)
        leave(pg)
        pg.reload(wait_until='load')
        ready(pg)
        pg.evaluate("window.__lecSlow = {lec_voice_me: 1500}")
        pg.click('.lth .vo-hb')
        until(pg, "() => document.querySelector('#voIn')")
        return p(pg)
    GOT = "() => document.querySelectorAll('#voTw .vo-r:not(.vo-p)').length >= 1"

    def mine(b):
        r = [r for r in srv(pg) if r['body'] == b]
        return [x['cat'] for x in r]
    # 받는 동안 씀 → 켜짐 → 더 치지 않고 나갔다 와도 켜진 채
    x = reopen(I)
    write(pg, '받는 동안 쓴 글')
    r = until(pg, GOT)
    wait(pg, 300)
    y = p(pg)
    ok(t + ' 받는 동안 글을 씀 → 받은 뒤 스위치가 켜짐 · 글 그대로', x['on'] == 'false' and not x['rows'] and r and y['on'] == 'true' and y['v'] == '받는 동안 쓴 글', (x['on'], len(x['rows']), y['on'], y['v']))
    pg.evaluate("window.__lecSlow = {}")
    pg.click('[data-act="voback"]')
    until(pg, "() => window.__voSt().view === 'list'")
    z = enter(pg)
    ok(t + ' 더 치지 않고 «목록»에 나갔다 와도 켜진 채 · 글 그대로', z['on'] == 'true' and z['v'] == '받는 동안 쓴 글', (z['on'], z['v']))
    pg.click('[data-act="vosend"]')
    idle(pg, 0)
    ok(t + ' 보내면 원장께만(cat idea)', mine('받는 동안 쓴 글') == ['idea'], mine('받는 동안 쓴 글'))
    # 받기 전에 보내기까지
    x = reopen(I)
    write(pg, '받기 전에 보낸 글')
    pg.click('[data-act="vosend"]')
    wait(pg, 200)
    a = len(srv(pg))
    r = until(pg, GOT) and idle(pg, 0)
    y = p(pg)
    g = [e for e in y['line'] if e['k'] == 'g']
    ok(t + ' 받기 전에 «보내기»까지 → 받은 뒤 원장께만으로 들어감 · 자물쇠 «원장 선생님께만»', x['on'] == 'false' and a == 1 and r and mine('받기 전에 보낸 글') == ['idea'] and bodies(y)[-1] == '받기 전에 보낸 글' and g and g[-1]['lo'] == '원장 선생님께만' and not y['fx'], (a, mine('받기 전에 보낸 글'), g[-1:], y['fx']))
    # 손으로 켰다 끔 = 사람이 고른 것
    reopen(I)
    pg.click('[data-act="voprv"]')
    pg.click('[data-act="voprv"]')
    write(pg, '손으로 끄고 보낸 글')
    pg.click('[data-act="vosend"]')
    until(pg, GOT)
    idle(pg, 0)
    ok(t + ' 받기 전에 손으로 켰다 끄고 보냄 = 담당께(고른 것을 안 바꿈)', mine('손으로 끄고 보낸 글') == ['ask'] and p(pg)['on'] == 'false', (mine('손으로 끄고 보낸 글'), p(pg)['on']))
    # 담당께 쓰던 집
    reopen(A)
    write(pg, '담당께 이어 쓴 글')
    pg.click('[data-act="vosend"]')
    until(pg, GOT)
    idle(pg, 0)
    s0 = srv(pg)
    ok(t + ' 마지막 글이 담당께 간 집 = 받기 전에 보내도 담당께 · 같은 이야기에', mine('담당께 이어 쓴 글') == ['ask'] and s0[-1]['parent'] == s0[0]['id'] and p(pg)['on'] == 'false', (mine('담당께 이어 쓴 글'), p(pg)['on']))
    quiet(pg, t)


def g_block(X):
    """막힘 · 꺼짐 · 열쇠 · 못 받음 · 나가기"""
    pg = X.open(390)
    t = X.eng + ' 막힘:'
    sid = pg.evaluate("LecMock.db().key.slice(-1)[0].sid")
    one = [{'rows': [{'b': '앞 글'}, {'b': '앞 답', 'by': '하늘'}]}]
    x, _ = fresh(pg, one)
    MU = "s => LecMock.voCfg({mute: {[s]: new Date(Date.now() + 7 * 86400000).toISOString()}})"
    pg.evaluate(MU, sid)
    load(pg)
    x = p(pg)
    ok(t + ' 말 막기 = 쓰는 줄 대신 안내 한 줄 · 지난 대화는 보임', x['k'] == 'mute' and x['mu'] == '지금은 히즈톡을 쓸 수 없어요. 급한 일은 전화 주세요.' and x['v'] is None and bodies(x) == ['앞 글', '앞 답'], (x['k'], x['mu']))
    X.shot(pg, 'mute')
    pg.evaluate("LecMock.voCfg({mute: {}})")
    load(pg)
    x = p(pg)
    ok(t + ' 풀리면 쓰는 줄이 돌아옴', x['k'] == 'in' and x['v'] == '', x['k'])
    # 쓰는 사이 막힘 = 보낸 글에 까닭
    pg.evaluate(MU, sid)
    send(pg, '막힌 줄 모르고 쓴 글')
    x = p(pg)
    ok(t + ' 막힌 줄 모르고 보냄 = 보내지 못했어요 + 까닭 · 쓰는 줄은 안내로', x['fr'] == ['지금은 히즈톡을 쓸 수 없어요. 급한 일은 전화 주세요.'] and x['k'] == 'mute' and bodies(x)[-1] == '막힌 줄 모르고 쓴 글', (x['fx'], x['fr'], x['k']))
    ok(t + ' 막힌 동안에는 «보내지 못했어요»와 까닭만 · 단추 0', x['fx'] == ['보내지 못했어요'] and not pg.query_selector('.vo-fx button') and x['st']['pend'] == 1, (x['fx'], x['st']['pend']))
    pg.evaluate("LecMock.voCfg({mute: {}})")
    load(pg)
    x = p(pg)
    b = pg.query_selector('.vo-fx [data-act="voedit"]')
    if b:
        b.click()
        wait(pg, 400)
    y = p(pg)
    ok(t + ' 풀리면 «고쳐 쓰기»가 다시 나옴 → 누르면 글이 칸으로', x['fx'] == ['보내지 못했어요 · 고쳐 쓰기'] and y['v'] == '막힌 줄 모르고 쓴 글' and not y['fx'] and y['st']['pend'] == 0, (x['fx'], y['v'], y['fx']))
    # 대화 없이 막힘
    x, _ = fresh(pg)
    pg.evaluate(MU, sid)
    load(pg)
    x = p(pg)
    ok(t + ' 대화 없이 막힘 = «적어 주세요» 없음 · 안내 한 줄', x['k'] == 'mute' and '하고 싶은 말을 적어 주세요' not in x['txt'], (x['k'], x['em']))
    # 못 받음 → 다시 불러오기
    x, _ = fresh(pg, one)
    leave(pg)
    pg.reload(wait_until='load')
    ready(pg)
    pg.evaluate("LecMock.voFail('net')")
    x = enter(pg)
    ok(t + ' 못 받음 = 까닭 한 줄 · «다시 불러오기»', x['er'] and '다시 불러오기' in x['er'] and x['em'] is None, x['er'])
    pg.evaluate("LecMock.voFail(null)")
    pg.click('[data-act="voagain"]')
    ok(t + ' 다시 불러오기 → 대화', until(pg, "() => document.querySelectorAll('#voTw .vo-r').length === 2") and p(pg)['er'] is None, p(pg)['er'])
    # 받은 뒤의 실패 = 화면 그대로
    pg.evaluate("LecMock.voFail('net')")
    load(pg)
    x = p(pg)
    ok(t + ' 이미 받은 뒤 다시 받기 실패 = 대화 그대로 · 오류 줄 0', bodies(x) == ['앞 글', '앞 답'] and x['er'] is None, x['er'])
    # 열쇠(#say 에서 다시 열면 지난 대화를 먼저 받으므로 첫 화면에서 다시 엶)
    leave(pg)
    pg.reload(wait_until='load')
    ready(pg)
    pg.evaluate("window.__me0 = Lec.voiceMe; Lec.voiceMe = () => Promise.resolve({ok: false, err: 'key'})")
    x = enter(pg)
    ok(t + ' 열쇠 오류 = «다시 들어와 주세요.» · 꺼짐으로 안 봄', x['er'] and x['er'].startswith('다시 들어와 주세요.') and x['k'] == 'in', (x['er'], x['k']))
    # 보는 중에 꺼짐
    pg.evaluate("Lec.voiceMe = window.__me0")
    pg.click('[data-act="voagain"]')
    until(pg, "() => document.querySelectorAll('#voTw .vo-r').length === 2")
    pg.evaluate("LecMock.vo(0)")
    load(pg)
    x = p(pg)
    ok(t + ' 보는 중에 학원이 끔 = 안내 한 줄 · 쓰는 줄 숨김', x['k'] == 'off' and x['barHid'] and '히즈톡을 쓸 수 없어요' in x['txt'] and not x['rows'], (x['k'], x['barHid'], x['txt'][:80]))
    pg.click('[data-act="voback"]')
    until(pg, "() => window.__voSt().view === 'list'")
    wait(pg, 300)
    ok(t + ' 꺼진 뒤 나오면 첫 화면 입구도 없음', p(pg)['hb'] == 0, p(pg)['hb'])
    quiet(pg, t)


def g_out(X):
    """나가기 = 이 기기 보관(쓰던 글 · 못 보낸 글)이 지워짐"""
    pg = X.open(390)
    t = X.eng + ' 나가기:'
    x, _ = fresh(pg, [{'rows': [{'b': '앞 글'}, {'b': '앞 답', 'by': '하늘'}]}], w='p')
    pg.evaluate("LecMock.voFail('net')")
    send(pg, '못 보낸 글')
    write(pg, '쓰던 글')
    KS = "() => ['lec-vo-draft', 'lec-vo-pend', 'lec-vo-who', 'lec-who0'].map(k => Lec.lsGet(k, null) !== null)"
    a = pg.evaluate(KS)
    leave(pg)
    pg.click('.top .av')
    until(pg, "() => document.querySelector('[data-act=logout]')")
    wait(pg, 500)
    for _ in range(3):   # 한 번 더 누르라고 물음
        b = pg.query_selector('[data-act="logout"]')
        if not b or not b.is_visible():
            break
        b.click()
        wait(pg, 500)
    until(pg, "() => document.querySelector('#lgName')", ms=10000)
    wait(pg, 500)
    b = pg.evaluate(KS)
    ok(t + ' 쓰던 글 · 못 보낸 글이 지워짐 · «이 폰은»은 남음', a == [True] * 4 and b == [False, False, True, True], (a, b))
    raw = pg.evaluate("Object.keys(localStorage).filter(k => /^lec-/.test(k)).map(k => k + localStorage.getItem(k)).join('|')")
    ok(t + ' 이 기기 앱 보관 어디에도 그 글이 없음', '못 보낸 글' not in raw and '쓰던 글' not in raw)
    pg.fill('#lgName', '나빈칸')
    pg.fill('#lgPin', PIN['나빈칸'])
    wait(pg, 150)
    pg.click('#lgBtn')
    until(pg, "() => window.__voSt && window.__voSt().on", ms=15000)
    wait(pg, 800)
    x = enter(pg)
    ok(t + ' 같은 폰에 다른 학생이 들어옴 = 앞 학생의 대화 · 못 보낸 글 0', not x['rows'] and x['v'] == '' and x['st']['pend'] == 0, (bodies(x), x['v']))
    quiet(pg, t)


# ─────────────────────────────── 폭 · 다크
AUD = r'''() => {
  const bad = {tap: [], font: [], con: []}, vis = e => { const r = e.getBoundingClientRect(), cs = getComputedStyle(e); return r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' && !e.closest('.sr, [hidden]'); };
  const nm = e => (e.className || e.id || e.tagName) + '«' + (e.textContent || '').trim().slice(0, 10) + '»';
  const R = '.vo-cv, .vo-bar', all = [...document.querySelectorAll('.vo-cv *, .vo-bar *')];
  for (const e of all) if (/^(BUTTON|A|TEXTAREA)$/.test(e.tagName) && vis(e)) { const r = e.getBoundingClientRect(), a = getComputedStyle(e, '::after'), up = a.content !== 'none' && a.position === 'absolute' ? -(parseFloat(a.top) || 0) - (parseFloat(a.bottom) || 0) : 0;
    if (r.height + Math.max(0, up) < 43.5 || r.width < 43.5) bad.tap.push(nm(e) + Math.round(r.width) + 'x' + Math.round(r.height)); }
  const num = c => { const m = /rgba?\(([^)]+)\)/.exec(c); if (!m) return null; const a = m[1].split(/[ ,\/]+/).map(Number); return [a[0], a[1], a[2], a.length > 3 ? a[3] : 1]; };
  const over = (f, b) => [0, 1, 2].map(i => f[i] * f[3] + b[i] * (1 - f[3])).concat(1);
  const lum = c => { const f = v => { v /= 255; return v <= .03928 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); }; return .2126 * f(c[0]) + .7152 * f(c[1]) + .0722 * f(c[2]); };
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + .05) / (Math.min(x, y) + .05); };
  const wall = num(getComputedStyle(document.documentElement).getPropertyValue('--voWall')) || (document.documentElement.classList.contains('dk') ? [14, 19, 17, 1] : [248, 244, 229, 1]);
  const bgs = e => { /* 글 뒤에 깔린 색들(그러데이션 = 색마다) */
    for (let n = e; n && n !== document.documentElement; n = n.parentElement) { const cs = getComputedStyle(n), im = cs.backgroundImage, c = num(cs.backgroundColor);
      const bf = getComputedStyle(n, '::before');   /* 뒤에 깔아 그린 알약(«‹ 목록») = 가장 넓게 칠한 색 */
      if (bf.position === 'absolute' && bf.zIndex === '-1' && /gradient/.test(bf.backgroundImage)) { const q = []; for (const m of bf.backgroundImage.matchAll(/(rgba?\([^)]+\))((?: [\d.]+px)+)/g)) for (const v of m[2].trim().split(' ')) q.push([m[1], parseFloat(v)]);
        const st = q.slice(1).map((v, k) => [v[0] === q[k][0] ? v[1] - q[k][1] : 0, v[0]]).sort((x, y) => y[0] - x[0])[0]; if (st) return [num(st[1])]; }
      if (/gradient/.test(im)) { const g = (im.match(/rgba?\([^)]+\)/g) || []).map(num).filter(x => x[3] > .9); if (g.length) return g; }
      if (c && c[3] > .9) return [over(c, wall)]; }
    return [wall]; };
  const seen = new Set();
  for (const e of all.concat([...document.querySelectorAll(R)])) { if (!vis(e)) continue;
    const own = [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim()), ph = e.tagName === 'TEXTAREA'; if (!own && !ph) continue;
    const cs = getComputedStyle(e, ph && !e.value ? '::placeholder' : null), fs = parseFloat(getComputedStyle(e).fontSize), col = num(cs.color); let op = 1;
    for (let n = e; n; n = n.parentElement) op *= parseFloat(getComputedStyle(n).opacity);
    const c = Math.min(...bgs(e).map(b => { const bb = over([b[0], b[1], b[2], op], wall), f = over([col[0], col[1], col[2], col[3] * op], op < 1 ? wall : b); return ratio(op < 1 ? over([col[0], col[1], col[2], op], wall) : f, bb); }));
    if (fs < 12) bad.font.push(nm(e) + fs); if (c < 4.5) { const k = nm(e) + c.toFixed(2); if (!seen.has(k)) { seen.add(k); bad.con.push(k); } } }
  const cs = [...document.querySelectorAll('.vo-go')].filter(vis).map(e => Math.min(...bgs(e).map(b => ratio(num(getComputedStyle(e).color), b))));   /* 보내기 그림 3:1 */
  if (cs.some(c => c < 3)) bad.con.push('보내기 그림' + cs);
  const over1 = all.filter(vis).filter(e => { const r = e.getBoundingClientRect(); return r.right > innerWidth + .5 || r.left < -.5; }).map(nm).slice(0, 4);
  return {bad, sw: document.documentElement.scrollWidth - document.documentElement.clientWidth, over: over1}; }'''
END = r'''() => { const t = document.querySelector('.vo-top').getBoundingClientRect(), b = document.querySelector('#voBar').getBoundingClientRect(), w = document.querySelector('#voTw'), l = w.lastElementChild.getBoundingClientRect();
  return {top: Math.round(t.top), bar: Math.round(innerHeight - b.bottom), end: Math.round(b.top - l.bottom), ta: document.querySelector('#voIn') ? document.querySelector('#voIn').offsetHeight : 0, gap: Math.round(document.documentElement.scrollHeight - innerHeight - scrollY)}; }'''


def widths(X, dark):
    pg = X.open(390, dark=dark)
    t = X.eng + (' 다크' if dark else ' 밝게')
    rows = []
    for n in range(8):
        rows += [{'b': '긴 대화를 만드는 %d째 글이에요. 두 줄쯤 되도록 조금 길게 씁니다.' % n}, {'b': '%d째 답이에요. 안녕하세요, 천천히 해 오세요.' % n, 'by': '하늘'}]
    W = (320, 360, 390, 430, 768, 1360)
    H = {320: 568, 360: 640, 390: 760, 430: 860, 768: 1024, 1360: 800}

    def audit(nm):
        for w in W:
            pg.set_viewport_size({'width': w, 'height': H[w]})
            wait(pg, 120)
            a = pg.evaluate(AUD)
            ok('%s %d %s: 가로 밀림 0 · 누르는 곳 44 이상 · 글자 12 이상 · 대비 4.5 이상' % (t, w, nm), a['sw'] <= 0 and not a['over'] and not any(a['bad'].values()), (a['sw'], a['over'], a['bad']))
            X.shot(pg, '%s_%s_%d' % ('dark' if dark else 'light', nm, w))
    x, ids = fresh(pg, [{'cat': 'idea', 'rows': rows}])
    ok(t + ' 화면 색', x['dk'] == dark, x['dk'])
    # 못 보낸 글(원장께만) + 지우기까지 한 화면에
    pg.evaluate("i => LecMock.voClose(i)", ids[0])
    load(pg)
    send(pg, '지울 수 있는 글')
    a = p(pg)
    pg.evaluate(HOOK, {'by': {'못 나간': 'net', '한도': 'day'}})
    audit('지우기')
    send(pg, '못 나간 글')
    send(pg, '한도에 걸린 글')
    write(pg, '가' * 500)
    x = p(pg)
    ok(t + ' (살펴볼 것이 화면에 있음: 자물쇠 · 지우기 · 다시 보내기 · 고쳐 쓰기 · 안내 줄)', a['dl'] == 1 and len(x['fx']) == 2 and x['be'], (a['dl'], x['fx'], x['be']))
    audit('대화')
    for w in W:
        pg.set_viewport_size({'width': w, 'height': H[w]})
        write(pg, '')
        pg.evaluate("window.scrollTo(0, 150)")
        wait(pg, 200)
        a = pg.evaluate(END)
        pg.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)")
        wait(pg, 200)
        b = pg.evaluate(END)
        hs = []
        for k in (1, 2, 4, 9):
            write(pg, '\n'.join('줄%d' % i for i in range(k)))
            wait(pg, 120)
            hs.append(pg.evaluate(END))
        ok('%s %d 머리는 위에 · 쓰는 줄은 아래에 붙음 · 대화 끝이 안 가림' % (t, w), a['top'] == 0 and a['bar'] == 0 and b['top'] == 0 and b['bar'] == 0 and b['end'] >= 0, (a, b))
        ok('%s %d 글 칸이 네 줄까지 늘어도 끝이 보임(44 → 116)' % (t, w), hs[0]['ta'] == 44 and hs[1]['ta'] > 60 and hs[2]['ta'] > hs[1]['ta'] and hs[2]['ta'] <= 116 and hs[3]['ta'] == 116 and all(h['end'] >= 0 and h['gap'] <= 2 and h['bar'] == 0 for h in hs), hs)
    # 보내는 중(흐린 말풍선)
    pg.set_viewport_size({'width': 390, 'height': 760})
    pg.evaluate(HOOK, {'by': {'가는': 'hang'}})
    send(pg, '가는 중인 글', settle=False)
    wait(pg, 400)
    x, a = p(pg), pg.evaluate(AUD)
    ok(t + ' 보내는 중인 글도 대비 4.5 이상', x['rows'][-1]['p'] and not x['rows'][-1]['f'] and not any(a['bad'].values()), (x['rows'][-1:], a['bad']))
    pg.evaluate("window.__hung()")
    idle(pg)
    # 자판
    write(pg, '')
    pg.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)")
    wait(pg, 200)
    vb = pg.evaluate("""() => { const vv = Object.getOwnPropertyDescriptor(window, 'visualViewport'), h = innerHeight - 300;
      Object.defineProperty(window, 'visualViewport', {configurable: true, value: {height: h, offsetTop: 0, scale: 1, addEventListener() {}}}); const r = window.__voVV(), k = document.querySelector('#voBar').className, e = (%s)();
      if (vv) Object.defineProperty(window, 'visualViewport', vv); else delete window.visualViewport; const r2 = window.__voVV(); return {r, k, e, r2, k2: document.querySelector('#voBar').className}; }""" % END)
    ok(t + ' 자판이 올라오면 쓰는 줄도 자판 위 · 대화 끝도 보임 · 내리면 제자리', vb['r'] == '300px' and 'kb' in vb['k'] and vb['e']['bar'] == 300 and vb['e']['end'] >= 0 and vb['r2'] == '' and 'kb' not in vb['k2'], vb)
    # 화면이 통째로 밀리는 폰: 보이는 창이 안에서 자판만큼 밀림 → 쓰는 줄은 더 올리지 않음
    vb = pg.evaluate("""() => { const vv = Object.getOwnPropertyDescriptor(window, 'visualViewport'), h = innerHeight - 300, f = (t, s) => { Object.defineProperty(window, 'visualViewport', {configurable: true, value: {height: h, offsetTop: t, scale: s, addEventListener() {}}}); return window.__voVV(); };
      const a = f(300, 1), b = f(120, 1), c = f(0, 1.6); if (vv) Object.defineProperty(window, 'visualViewport', vv); else delete window.visualViewport; return {a, b, c, d: window.__voVV()}; }""")
    ok(t + ' 자판: 창이 안에서 밀린 만큼 덜 올림 · 두 손가락으로 키워 볼 때는 안 움직임', vb == {'a': '', 'b': '180px', 'c': '', 'd': ''}, vb)
    # 다른 모습들
    fresh(pg)
    audit('빈 화면')
    pg.evaluate("Lec.lsDel('lec-who0'); Lec.lsDel('lec-vo-who')")
    leave(pg)
    x = enter(pg)
    ok(t + ' (이 폰은 물음이 보임)', x['w'] == '0', x['w'])
    audit('이 폰은')
    pg.evaluate("LecMock.voCfg({mute: {[LecMock.db().key.slice(-1)[0].sid]: new Date(Date.now() + 86400000).toISOString()}})")
    load(pg)
    ok(t + ' (막힘이 보임)', p(pg)['k'] == 'mute')
    audit('막힘')
    quiet(pg, t)


def g_wide(X):
    widths(X, False)


def g_dark(X):
    widths(X, True)


# ─────────────────────────────── 예전 서버 · 미리 보기 · 목록 픽셀
def g_old(X):
    pg = X.open(390)
    t = X.eng + ' 예전 서버:'
    x, _ = fresh(pg)
    pg.evaluate("LecMock.voOld(true)")
    load(pg)
    send(pg, '첫 글이에요.')
    send(pg, '답 전에 둘째 글')
    s0, x, c = srv(pg), p(pg), calls(pg)
    ok(t + ' 답 전에 쓴 둘째 글 = 새 이야기로 나감 · 화면은 한 줄기 · 실패 0', [r['body'] for r in s0] == ['첫 글이에요.', '답 전에 둘째 글'] and all(r['parent'] is None for r in s0) and bodies(x) == ['첫 글이에요.', '답 전에 둘째 글'] and not x['fx'], (s0, x['fx'], c))
    pg.evaluate("i => LecMock.voReply(i, '예전 서버의 답', '하늘')", s0[0]['id'])
    load(pg)
    send(pg, '답 뒤에 이어 쓴 글')
    s0 = srv(pg)
    ok(t + ' 답이 온 뒤 = 그 이야기에 이음', s0[-1]['parent'] == s0[0]['id'], s0[-1])
    send(pg, '셋째 이야기')
    send(pg, '넷째 이야기')
    x = p(pg)
    ok(t + ' 한도(하루 셋)에 걸림 = 고쳐 쓰기 + 까닭 · 앞의 글은 그대로', x['fx'] == ['보내지 못했어요 · 고쳐 쓰기'] and x['fr'] == ['오늘은 더 보낼 수 없어요. 내일 다시 써 주세요.'] and bodies(x)[-1] == '넷째 이야기' and len(srv(pg)) == 5, (x['fx'], x['fr'], bodies(x)))
    pg.click('[data-act="voedit"]')
    wait(pg, 300)
    ok(t + ' 고쳐 쓰기 → 글 칸으로', p(pg)['v'] == '넷째 이야기')
    ok(t + ' voReset 이 새 서버로 되돌림', pg.evaluate("(LecMock.voReset(), LecMock.voOld())") is False)
    quiet(pg, t)


def g_preview(X):
    """선생님 «학생 화면» 미리 보기 = 예시 대화 · 보내기는 그 자리에만(서버 0)"""
    c = X.br.new_context(viewport={'width': 1280, 'height': 900}, locale='ko-KR', timezone_id='Asia/Seoul')
    X.cs.append(c)
    c.clock.set_fixed_time(D.FIXED)
    c.route('**/*', lambda r: r.continue_() if r.request.url.startswith(('data:', 'blob:', 'http://127.0.0.1')) else r.abort())
    c.route('**/class-mock.js*', lambda r: r.fulfill(status=200, body=X.mock, headers={'content-type': 'application/javascript; charset=utf-8'}))
    net, errs = [], []
    c.on('request', lambda rq: net.append(rq.url) if ('/rest/v1/' in rq.url or 'supabase' in rq.url) else None)
    pg = c.new_page()
    pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    pg.goto(X.url + 'class.html?demo=1&fake=1&vo=1&nt=1', wait_until='load')
    wait(pg, 1500)
    lid = pg.evaluate("() => { const d = LecMock.db(); const l = d.lecture.find(x => !x.hidden) || d.lecture[0]; return l.id; }")
    # 12-14 PVN(§8-277): 히즈톡 예시는 학원 공지를 끄고(nont) 봄 · 소식 쪽은 class_pvn_e2e.py
    pg.goto(X.url + 'class.html?preview=' + lid + '&demo=1&fake=1&t=1&nt=1&vo=1&nont=1', wait_until='load')
    fr = None
    for _ in range(60):
        fr = [f for f in pg.frames if 'in=1' in f.url]
        if fr:
            fr = fr[0]
            break
        wait(pg, 250)
    if not fr:
        ok('미리 보기 = 히즈톡 예시', False, '안쪽 화면 없음')
        return
    fr.wait_for_function("() => document.querySelector('#app') && document.querySelector('#app').children.length > 0 && window.__lecPvIn", timeout=15000)
    wait(pg, 2000)
    fr.evaluate("location.hash = ''")   # 미리 보기는 강의 보기로 열림 → 목록
    wait(pg, 1200)
    N = "window.LecMock && LecMock.voCalls ? LecMock.voCalls().length : 0"
    n0 = fr.evaluate(N)
    x = p(fr)
    ok('미리 보기 첫 화면: «답장» 카드 1 · 머리 «대화» 알약 1 · 점 1(예시 답장)', x['rp'] == 1 and x['avd'] == 0 and x['nb'] == 0 and x['hb'] == 1 and x['hbd'] == 1 and x['hbAria'] == '대화(히즈톡) · 새 답장 있음', (x['rp'], x['hb'], x['hbd'], x['hbAria']))
    pv_sticky(pg, fr, X.shots)
    fr.click('.ntr.vo-rp')
    until(fr, "() => document.querySelector('#voTw .vo-g')")
    wait(pg, 700)
    x = p(fr)
    ok('미리 보기 #say: 예시 대화 한 줄기(가정 글 → Joey 답 → 이어 쓴 글) · 쓰는 줄 · 묻지 않음', x['hash'] == '#say' and [(r['s'], r['nm']) for r in x['rows']] == [(False, ''), (True, 'Joey 선생님'), (False, '')] and x['k'] == 'in' and x['w'] == '1' and x['st']['who'] == 'p' and not x['sys'],
       (x['hash'], [(r['s'], r['nm']) for r in x['rows']], x['k'], x['w'], x['sys']))
    clean('미리 보기 대화', x)
    if X.shots:
        pg.screenshot(path=os.path.join(X.shots, 's_preview_talk.png'), animations='disabled')
    fr.fill('#voIn', '선생님 감사합니다. 미리 보기 시험 글이에요.')
    fr.click('[data-act="vosend"]')
    idle(fr, 0)
    x = p(fr)
    ok('미리 보기 보내기 = 그 자리에만 · «미리 보기라 학원에 보내지 않아요» 한 줄 · 실패 0', bodies(x)[-1] == '선생님 감사합니다. 미리 보기 시험 글이에요.' and x['sys'] == ['미리 보기라 학원에 보내지 않아요'] and not x['fx'] and x['st']['pend'] == 0, (bodies(x)[-1], x['sys'], x['fx']))
    fr.click('[data-act="voprv"]')
    fr.fill('#voIn', '원장께만 보내 보기')
    fr.click('[data-act="vosend"]')
    idle(fr, 0)
    x = p(fr)
    ok('미리 보기에서 «원장 선생님께만»도 해 볼 수 있음 · 안내는 여전히 한 줄', bodies(x)[-1] == '원장께만 보내 보기' and x['rows'][-1]['lo'] == '원장 선생님께만' and len(x['sys']) == 1, (bodies(x), x['sys']))
    fr.click('[data-act="voback"]')
    until(fr, "() => window.__voSt().view === 'list'")
    wait(pg, 500)
    y = p(fr)
    fr.click('.lth .vo-hb')
    until(fr, "() => document.querySelector('#voTw .vo-g')")
    wait(pg, 500)
    x = p(fr)
    ok('미리 보기: 나오면 카드 · 점이 사라짐 · 다시 들어가면 쓴 글 두 줄이 그대로', y['rp'] == 0 and y['hbd'] == 0 and len(x['rows']) == 5, (y['rp'], y['hbd'], bodies(x)))
    ls = fr.evaluate("Object.keys(localStorage).filter(k => /^lec-vo|^lec-who/.test(k))")
    ok('미리 보기: 서버 부름 0 · 바깥 요청 0 · 이 기기 보관에 히즈톡 글 0 · 오류 0', fr.evaluate(N) == n0 == 0 and not net and not ls and not errs, (n0, fr.evaluate(N), net[:2], ls, errs[:2]))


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


def pixels(X, w, base):
    """첫 화면은 이번 판에서 한 점도 안 바뀜: 바탕(--base) ↔ 사본 · 끄개 꺼짐 / 켜짐 × 영상 있는 반 · 없는 반"""
    tmp = tempfile.mkdtemp(prefix='vc1s_base_')
    srv0 = None
    try:
        D.extract_base(base, tmp)
        # 글꼴 · 바탕 그림(assets)도 그 판의 것으로(없으면 글자 모양이 달라 온 화면이 다르다고 나옴)
        for n in subprocess.check_output(['git', '-C', D.REPO, 'ls-tree', '-r', '--name-only', base, 'assets'], text=True, encoding='utf-8').splitlines():
            if n.startswith(('assets/lg/', 'assets/pretendard')):
                os.makedirs(os.path.dirname(os.path.join(tmp, n)), exist_ok=True)
                with open(os.path.join(tmp, n), 'wb') as f:
                    f.write(subprocess.check_output(['git', '-C', D.REPO, 'show', '%s:%s' % (base, n)]))
        port = D.free_port()
        srv0 = subprocess.Popen([sys.executable, '-m', 'http.server', str(port), '--bind', '127.0.0.1', '-d', tmp], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1.2)
        mock = D.novid_src(D.REPO)   # 자료(연습 서버)는 두 쪽 같은 것
        for nm in ('main', 'novid'):
            for tx, q in (('꺼짐', 'demo=1&fake=1'), ('켜짐', 'demo=1&fake=1&vo=1&nt=1')):
                a = D.shoot(X.br, 'http://127.0.0.1:%d/' % port, w, nm, q, mock)
                b = D.shoot(X.br, X.url, w, nm, q, mock)
                same, info = D.same_png(a[2], b[2])
                ok('첫 화면 픽셀 바탕 = 사본 · %d · %s · 끄개 %s' % (w, '영상 있는 반' if nm == 'main' else '영상 없는 반', tx), same and not b[4], (info, b[4][:2]))
                a[0].close()
                b[0].close()
    finally:
        if srv0:
            srv0.terminate()
            srv0.wait()
        shutil.rmtree(tmp, ignore_errors=True)


GROUPS = {'머리': g_head, '입구': g_door, '입구2': g_door2, '알림': lambda X: alert0004(X.br, X.eng, X.url, X.mock), '줄기': g_stream, '보내기': g_send, '차례': g_queue, '실패': g_fail, '30초': g_fail30,
          '지우기': g_del, '쓰던글': g_draft, '이폰은': g_who, '스위치': g_switch, '새답': g_new, '엔터': g_enter, '초점': g_focus, '늦은목록': g_late, '막힘': g_block, '나가기': g_out, '폭밝게': g_wide, '폭다크': g_dark,
          '예전서버': g_old, '미리보기': g_preview, '픽셀360': 360, '픽셀1280': 1280}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('groups', nargs='*')
    ap.add_argument('--engine', default='chromium', choices=('chromium', 'webkit'))
    ap.add_argument('--shots', default='')
    ap.add_argument('--base', default='223e1e5d')
    o = ap.parse_args()
    no = [g for g in o.groups if g not in GROUPS]
    if no:
        sys.exit('없는 무리: %s · 있는 무리: %s' % (', '.join(no), ' · '.join(GROUPS)))
    from playwright.sync_api import sync_playwright
    port = D.free_port()
    srv0 = subprocess.Popen([sys.executable, '-m', 'http.server', str(port), '--bind', '127.0.0.1', '-d', D.REPO], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if o.shots:
        os.makedirs(o.shots, exist_ok=True)
    wk = o.engine == 'webkit'
    if wk:
        lock_take()
    try:
        time.sleep(1.2)
        with sync_playwright() as pw:
            br = pw.webkit.launch() if wk else pw.chromium.launch(args=D.FLAGS)
            for g in o.groups or [k for k in GROUPS if not (wk and k.startswith('픽셀'))]:
                X, f, t0, n0 = Cx(br, o.engine, 'http://127.0.0.1:%d/' % port, D.novid_src(D.REPO), o.shots), GROUPS[g], time.time(), len(R)
                try:
                    pixels(X, f, o.base) if isinstance(f, int) else f(X)
                except Exception as e:   # 한 무리가 멈춰도 다음 무리는 돌림
                    ok('%s 무리가 끝까지 돎' % g, False, re.sub(r'\s+', ' ', str(e))[:300])
                X.close()
                a = R[n0:]
                print('-- %s · %d 가운데 %d 통과 · %d초' % (g, len(a), sum(1 for r in a if r[0]), time.time() - t0), flush=True)
            br.close()
    finally:
        srv0.terminate()
        if wk:
            try:
                os.remove(LOCK)
            except OSError:
                pass
    bad = [r for r in R if not r[0]]
    print('== %d 통과 · %d 실패' % (len(R) - len(bad), len(bad)))
    for b in bad:
        print('  실패:', b[1], str(b[2])[:600])
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
