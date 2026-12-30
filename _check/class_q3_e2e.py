# -*- coding: utf-8 -*-
"""GM1(12-23) «지문 끝 세 문제» 시험 — 흉내 서버 class-mock.js 만 · 운영 DB 0 · 헤드리스 Chromium
Usage: py -3 _check/class_q3_e2e.py [--part a,b,c,d,e] [--base <손대기 전 사본 뿌리>] [--shots <폴더>]   (포트 = HIS_CLASS_PORT · 없으면 8163)

a 파서 · 다듬기 · 흉내 서버 답 · 관리 앱 저장/다시 읽기(q 가 살아남음)
b 문제 흐름: 맞음 · 놓침 · 셋째 뒤 · 두 단어 · 한 단어 · 계속 보기 · 10초 · 목차 · 화면 숨김 · 질문 쓰던 중 · 같은 지문 두 번 · 부름 0
c 문제가 없어야 하는 때: q 없는 지문(--base 와 DOM · 그림 같음) · 옛 서버 · 가로 · 모은 판 · 영상 끝
d 폭(390 · 360 · 320) · PC · 긴 낱말 · 먹빛 · 움직임 줄이기: [계속 보기]가 보임 · 누를 자리 44 · 영상과 안 겹침
e 그림(--shots)
"""
import argparse, functools, http.server, io, json, os, socketserver, sys, threading, traceback

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
os.environ.setdefault('HIS_CLASS_PORT', '8163')
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import class_student_e2e as E   # noqa: E402
from playwright.sync_api import sync_playwright   # noqa: E402

R = []


def ok(name, cond, info=''):
    R.append((bool(cond), name))
    print('%s %s%s' % ('통과' if cond else '실패', name, (' · ' + str(info)[:500]) if not cond else ''), flush=True)


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()


def serve(root, port):
    class S(socketserver.ThreadingTCPServer):
        daemon_threads = True
        allow_reuse_address = False
        request_queue_size = 64
    s = S(('127.0.0.1', port), functools.partial(Q, directory=root))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return 'http://127.0.0.1:%d/class.html' % port


def opn(br, base, w=390, h=844, dark=False, reduce=False, lid='L5', name='김하늘', pin='1234', pre=None, qs='?demo=1&fake=1&t=1', mob=None, dsf=2):
    mob = w < 700 if mob is None else mob
    c = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=dsf, has_touch=mob, is_mobile=mob, locale='ko-KR',
                       color_scheme='dark' if dark else 'light', reduced_motion='reduce' if reduce else 'no-preference', service_workers='block')
    E.ORIGIN = base.rsplit('/', 1)[0]   # 바깥 막기가 이 주소만 지나가게(바탕 사본 = 다른 포트)
    c.add_init_script(E.CLOCK)
    if dark: c.add_init_script("try { localStorage.setItem('lec-scheme', '\"dark\"'); } catch (e) {}")   # 어둡게 = 앱에서 고른 폰만(12-30 · 기본은 늘 밝게)
    E.guard_outside(c)
    p = c.new_page()
    p.set_default_timeout(12000)
    p._er = []
    p.on('pageerror', lambda e: p._er.append(str(e)[:300]))
    p.on('console', lambda m: p._er.append(m.text[:300]) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
    E.BASE = base
    E.open_fresh(p, qs)
    ids = p.evaluate('() => window.LecMock.ids')
    if pre:
        p.evaluate(pre, ids[lid])
    E.login(p, name, pin)
    p.wait_for_selector('.cons')
    p.click('.cons [data-act=agree]')
    p.wait_for_selector('.bkw')
    p.wait_for_timeout(500)
    E.go_lecture(p, ids[lid])
    p.wait_for_selector('#fkB')
    p.wait_for_function("() => { const p = document.querySelector('#paperL'); return p && !p.hidden; }")
    p.wait_for_timeout(300)
    if p.locator('#resume [data-act=restart]').count() and p.is_visible('#resume [data-act=restart]'):
        p.click('#resume [data-act=restart]')
        p.wait_for_timeout(300)
    return c, p


def stop(p, at, wait=600):
    """at(멈춤 초) 바로 앞에서 틀어 멈출 때까지"""
    E.play_from(p, at - 4, 5, step=1000)
    p.wait_for_timeout(wait)


S_JS = r"""() => { const z = document.querySelector('#g3Qz'), v = s => { const e = document.querySelector(s); return !!e && e.getClientRects().length > 0; }, tx = s => { const e = document.querySelector(s); return e ? e.textContent : ''; };
  const pl = document.querySelector('.pl');
  return { on: !!z, ask: !!document.querySelector('#g3Qz .qo'), w: tx('#g3Qw'), cells: z ? [...z.querySelectorAll('.qs i')].map(i => i.className) : [], lab: z ? [...z.querySelectorAll('.ql span')].map(x => x.textContent) : [],
    op: z ? [...z.querySelectorAll('.qo button')].map(b => [b.textContent, b.className, b.querySelector('svg') ? 1 : 0, b.getAttribute('aria-disabled')]) : [], fb: tx('#g3Qf'), band: v('#band'), nw: v('#g3Nw'), pl: pl.className,
    now: tx('#nowCh') + ' / ' + tx('#g3Sm'), miss: [...document.querySelectorAll('#g3Qm li')].map(l => l.textContent), act: document.activeElement ? (document.activeElement.id || document.activeElement.className || document.activeElement.tagName) : '',
    st: window.__fake ? window.__fake.state() : null, stopOn: window.__g3().stopOn, sr: tx('#g3Sr') }; }"""


def st(p):
    return p.evaluate(S_JS)


def ans(p):
    """{영어: 바른 뜻} — 흉내 자료에서"""
    return p.evaluate("() => { const o = {}; LecMock.db().lecture.forEach(l => ((l.runner || {}).items || []).forEach(i => (i.q || []).forEach(q => { o[q[0]] = q[1]; }))); return o; }")


def tap(p, right=True, wait=100):
    s, a = st(p), ans(p)
    i = [k for k, x in enumerate(s['op']) if (x[0] == a[s['w']]) == right][0]
    p.click('#g3Qz .qo button[data-i="%d"]' % i)
    if wait:
        p.wait_for_timeout(wait)
    return s['w'], a[s['w']]


def ncalls(p):
    return len([c for c in E.calls(p) if c['fn'] not in E.BEAT_FNS])


def clean(p, tag):
    ok(tag + ' · 페이지 오류 0', not p._er, p._er)


SETQ = """([lid, no, q]) => { const d = LecMock.db(), l = d.lecture.find(x => x.id === lid), it = l.runner.items.find(x => x.no === no); if (q === null) delete it.q; else it.q = q; LecMock.save(d); }"""
NOQ = "(lid) => { const d = LecMock.db(); d.lecture.forEach(l => ((l.runner || {}).items || []).forEach(i => { delete i.q; })); LecMock.save(d); }"


# ---------------------------------------------------------------- a
def part_a(br, url, o):
    c, p = opn(br, url)
    r = p.evaluate(r"""() => { const L = window.Lec, o = {}, H = '[히즈 온라인]\n수업일 | 2026-12-22\n';
      const ln = '23 | 시작 6:47 | 멈춤 12:08 | 판서 3 | 워크북 23', Q = ' | 낱말 evident=분명히 나타나는;포괄적인;현대의;중추적인 / predation=포식;활용;피난처;착각 / insecurity=불안;주인공;결핍;먹을 것';
      const it = x => L.parseOnline(H + ln + x).items[0];
      o.none = JSON.stringify(it('')); o.full = it(Q);
      o.other = JSON.stringify(Object.assign({}, it(Q), { q: undefined })) === o.none;
      o.four = it(Q + ' / a=ㄱ;ㄴ;ㄷ;ㄹ').q.length;
      o.bad = it(' | 낱말 a=;나;다;라 / b=가;가;다;라 / c=가;나;다 / d=가;나;다;라;마 / =가;나;다;라 / e / f = 가 ; 나 ; 다 ; 라 ').q;
      o.allbad = 'q' in it(' | 낱말 a=가;나'); o.empty = 'q' in it(' | 낱말');
      o.old = JSON.stringify(it(' | 모르는칸 x=1;2 / y')) === o.none;
      const P = v => L.paperItems([{ no: '23', at: 1, stop: 90, wb: '23', q: v }])[0];
      o.pi = P([['a', '가', '나', '다', '라']]); o.pn = JSON.stringify(P(undefined));
      o.pbad = [P('x'), P([]), P([['a', '가', '나', '다']]), P([['a', '가', '나', '다', 5]]), P([null, 3, ['a', '가', '나', '가 ', '라']]), P({ 0: 1 })].map(x => 'q' in x);
      o.long = P([['a'.repeat(60), '가', '나', '다', '라'.repeat(60)]]).q[0].map(x => x.length);
      return o; }""")
    ok('파서 · 낱말 칸 없음 = 전과 글자까지 같은 줄', r['none'] == '{"no":"23","at":407,"stop":728,"board":3,"wb":"23"}', r['none'])
    ok('파서 · 낱말 셋 = 다섯 칸씩', r['full'].get('q') == [['evident', '분명히 나타나는', '포괄적인', '현대의', '중추적인'], ['predation', '포식', '활용', '피난처', '착각'], ['insecurity', '불안', '주인공', '결핍', '먹을 것']], r['full'])
    ok('파서 · 다른 칸은 그대로', r['other'])
    ok('파서 · 넷 이상 = 셋까지', r['four'] == 3)
    ok('파서 · 이상한 낱말만 빠짐', r['bad'] == [['f', '가', '나', '다', '라']], r['bad'])
    ok('파서 · 모두 이상 · 빈 칸 = q 없음', not r['allbad'] and not r['empty'])
    ok('파서 · 모르는 칸은 전처럼 넘김(옛 앱이 새 줄을 읽는 길)', r['old'])
    ok('다듬기 · q 살아남음', r['pi'] == {'no': '23', 'at': 1, 'stop': 90, 'wb': '23', 'q': [['a', '가', '나', '다', '라']]}, r['pi'])
    ok('다듬기 · q 없음 = 전과 같은 줄', r['pn'] == '{"no":"23","at":1,"stop":90,"wb":"23"}', r['pn'])
    ok('다듬기 · 이상한 q = 없음', not any(r['pbad']), r['pbad'])
    ok('다듬기 · 40자까지', r['long'] == [40, 1, 1, 1, 40], r['long'])
    m = p.evaluate("""async () => { const k = Object.keys(localStorage).map(x => localStorage.getItem(x)).find(v => /dede0+1/.test(v || '')); const key = 'dede' + '0'.repeat(59) + '1';
      const r = await Lec.rpc('lec_paper', { p_key: key }), a = r.items.find(x => x.id === LecMock.ids.L5).p, b = r.items.find(x => x.id === LecMock.ids.L1).p;
      return { n: a.map(x => (x.q || []).length), keys: b.map(x => Object.keys(x).join()), board: JSON.stringify(r).includes('board') }; }""")
    ok('흉내 서버 · L5 = 낱말 0 · 3 · 3 · 2 · 1 · 0 · 0 · L1 = 칸 자체 없음 · 판서 쪽 없음', m['n'] == [0, 3, 3, 2, 1, 0, 0] and set(m['keys']) == {'no,at,stop,wb'} and not m['board'], m)
    # 관리 앱: 읽은 묶음 → 저장할 모양(runBuild) → 다시 열기(runCopy) — 모르는 칸을 남기는 길 그대로
    s = open(os.path.join(REPO, 'class-admin.html'), encoding='utf-8').read()

    def fn(name):   # 관리 앱 안의 함수 글을 그대로 뽑음(들여쓰기 두 칸)
        a = s.index('\n  function %s(' % name) + 1
        one = s[a:s.index('\n', a)]
        return one if one.rstrip().endswith('}') else s[a:s.index('\n  }', a) + 4]
    src = '\n'.join(fn(n) for n in ('isArr', 'str', 'trim', 'has', 'parseT', 'runCopy', 'runNum', 'runLink', 'runNo', 'runBuild'))
    w = p.evaluate("""(src) => { const F = new Function('L', 'S', src + '; return { runCopy: runCopy, runLink: runLink, runBuild: runBuild };');
      const H = '[히즈 온라인]\\n수업일 | 2026-12-22\\n01 | 시작 0:25 | 멈춤 10:25 | 판서 2 | 워크북 01 | 낱말 evident=분명히 나타나는;포괄적인;현대의;중추적인\\n02 | 시작 10:34 | 멈춤 18:02 | 판서 3 | 워크북 02\\n03 | 시작 18:11 | 멈춤 28:23 | 판서 4 | 워크북 03 | 낱말 exceed=넘다;줄이다;막다;고르다';
      const items = Lec.parseOnline(H).items, S = { ed: { chs: [['0:25', '01번 · 가'], ['10:34', '02번 · 나'], ['18:11', '03번 · 다']].map(x => ({ t: x[0], title: x[1] })), run: null } }, A = F(Lec, S), o = {};
      S.ed.run = A.runCopy(items); A.runLink(); const a = A.runBuild(3000); o.same = JSON.stringify(a.items) === JSON.stringify(items); o.bad = a.bad;
      S.ed.run = A.runCopy(JSON.parse(JSON.stringify(a.items))); A.runLink(); S.ed.chs[0].rb = '9'; S.ed.chs[2].rs = '28:20'; const b = A.runBuild(3000).items;
      o.q = b.map(x => x.q || null); o.board = b[0].board; o.stop = b[2].stop; o.pub = Lec.paperItems(b).map(x => (x.q || []).length); return o; }""", src)
    ok('관리 앱 · 읽은 묶음 → 저장할 줄이 글자까지 같음(q 포함)', w['same'] and not w['bad'], w)
    ok('관리 앱 · 다시 열어 판서 쪽 · 멈춤을 고쳐 저장해도 q 가 남음', w['q'] == [[['evident', '분명히 나타나는', '포괄적인', '현대의', '중추적인']], None, [['exceed', '넘다', '줄이다', '막다', '고르다']]] and w['board'] == 9 and w['stop'] == 1700 and w['pub'] == [1, 0, 1], w)
    c.close()


# ---------------------------------------------------------------- b
def part_b(br, url, o):
    c, p = opn(br, url)
    n0 = ncalls(p)
    stop(p, 625)
    s = st(p)
    ok('멈춤 = 문제 하나 · 영상 멈춤', s['ask'] and s['st'] == 2 and s['stopOn'], s)
    ok('띠 셋(지금 · 빈 둘) · «01번 단어» · «1 / 3»', s['cells'] == ['n', '', ''] and s['lab'] == ['01번 단어', '1 / 3'], [s['cells'], s['lab']])
    ok('낱말 = evident · 보기 넷 = 그 낱말의 뜻 넷', s['w'] == 'evident' and sorted(x[0] for x in s['op']) == sorted(['분명히 나타나는', '포괄적인', '현대의', '중추적인']), s['op'])
    ok('지문 띠 · «지금» 줄 숨김', not s['band'] and not s['nw'])
    ok('초점 = 낱말 제목', s['act'] == 'g3Qw', s['act'])
    ok('[계속 보기] · 10초 보임 · 채운 단추 하나', p.is_visible('#g3Ctl [data-act=stopGo]') and p.is_visible('#g3Ctl .b10') and not p.is_visible('#g3Ctl .g3lt'))
    p.wait_for_timeout(1500)
    ok('기다려도 보기 차례 그대로', [x[0] for x in st(p)['op']] == [x[0] for x in s['op']])
    tap(p, True)
    s1 = st(p)
    ok('맞음 = 바른 보기에 체크 · 다른 보기 그대로 · «맞았어요» 읽어 줌', [x[1:3] for x in s1['op'] if x[0] == '분명히 나타나는'] == [['ok', 1]] and sum(1 for x in s1['op'] if x[1]) == 1 and s1['fb'] == '맞았어요' and s1['cells'][0] == 'w', s1)
    ok('맞음 · 보이는 한 줄은 없음', p.evaluate("() => document.querySelector('#g3Qf .sr').getBoundingClientRect().width <= 1"))
    p.wait_for_timeout(250)
    ok('맞음 · 0.35초엔 아직 그 문제', st(p)['w'] == 'evident')
    p.wait_for_timeout(700)
    s = st(p)
    ok('맞음 → 다음 문제(2 / 3) · 초점 = 낱말', s['w'] == 'predation' and s['lab'][1] == '2 / 3' and s['cells'] == ['k', 'n', ''] and s['act'] == 'g3Qw', s)
    TOP = "() => document.querySelector('#g3Ctl').getBoundingClientRect().top"
    y0 = p.evaluate(TOP)
    w, k = tap(p, False)
    s = st(p)
    y1 = p.evaluate(TOP)
    ok('놓침 · 뜻 한 줄이 떠도 [계속 보기] 자리는 그대로', abs(y1 - y0) < 0.6, [y0, y1])
    ok('놓침 = 내 보기 × · 바른 보기 체크 · 나머지 흐림', sorted(x[1] for x in s['op']) == ['no', 'of', 'of', 'ok'] and [x[1:3] for x in s['op'] if x[0] == k] == [['ok', 1]] and s['cells'] == ['k', 'x', ''], s['op'])
    ok('놓침 · 한 줄 «predation = 포식»', s['fb'] == 'predation = 포식', s['fb'])
    p.click('#g3Qz .qw')
    p.wait_for_timeout(60)
    ok('놓침 · 0.5초 안의 누름은 안 넘어감', st(p)['w'] == 'predation')
    p.wait_for_timeout(450)
    p.click('#g3Qz .qo button.no', force=True)   # 끝난 보기는 aria-disabled(누름은 받음)
    p.wait_for_timeout(120)
    s = st(p)
    ok('놓침 · 0.5초 뒤 누르면 바로 다음 · 새 보기는 안 눌림', s['w'] == 'insecurity' and all(not x[1] for x in s['op']), s)
    tap(p, False)
    p.wait_for_timeout(1000)
    ok('놓침 · 1.1초엔 아직 뜻이 보임', st(p)['fb'] == 'insecurity = 불안')
    p.wait_for_timeout(1000)
    s = st(p)
    ok('셋째 뒤 = 띠만(샴페인 · 흐림 둘) · 보기 없음', s['on'] and not s['ask'] and s['cells'] == ['k', 'x', 'x'], s)
    ok('셋째 뒤 = 지금 멈춤 글 «01번 워크북 / 풀어 보고 계속 봐요»', s['nw'] and s['now'] == '01번 워크북 / 풀어 보고 계속 봐요' and not s['band'], s['now'])
    ok('셋째 뒤 = 놓친 낱말과 뜻 한 줄씩', s['miss'] == ['predation포식', 'insecurity불안'], s['miss'])
    ok('셋째 뒤 · 영상은 멈춘 채 · 읽어 주는 글', s['st'] == 2 and s['sr'] == '01번 워크북 풀어 보고 계속 봐요', [s['st'], s['sr']])
    txt = p.inner_text('.pl')
    ok('점수 · 축하 글 없음', not any(x in txt for x in ('맞혔', '점', '축하', '문제 가운데', '/ 3')), txt[:200])
    p.click('#g3Ctl [data-act=stopGo]')
    p.wait_for_timeout(400)
    s = st(p)
    ok('[계속 보기] = 문제 칸 지움 · 띠 · «지금» 줄 돌아옴 · 정답(다음 지문 3초 전)부터', not s['on'] and not s['miss'] and s['band'] and s['nw'] and s['st'] == 1 and s['pl'] == 'pl' and 630.5 <= E.ftime(p) < 633, [s, E.ftime(p)])
    ok('서버 부름 0(진도 기록 빼고)', ncalls(p) == n0, [ncalls(p), n0])
    ok('저장한 것 없음', not p.evaluate("() => Object.keys(localStorage).some(k => /q3|qz/i.test(k))"))
    # 같은 지문 다시 = 안 멈춤(전 규칙)
    stop(p, 625, 100)
    s = st(p)
    ok('같은 지문 두 번째 = 문제 없음', not s['on'] and s['st'] == 1, s)
    # 둘째 지문: 한 문제 풀다 [계속 보기]
    stop(p, 1082)
    tap(p, True, 0)
    p.click('#g3Ctl [data-act=stopGo]')
    p.wait_for_timeout(1300)
    s = st(p)
    ok('문제 도중 [계속 보기] = 바로 닫힘 · 늦은 시계가 아무것도 안 함', not s['on'] and s['st'] == 1 and s['band'] and s['nw'], s)
    # 두 낱말 · 목차 누름
    stop(p, 1703)
    s = st(p)
    ok('두 낱말 = «1 / 2» · 띠 둘', s['lab'][1] == '1 / 2' and len(s['cells']) == 2, s)
    p.click('.toc [data-act=seek] >> nth=1')
    p.wait_for_timeout(500)
    s = st(p)
    ok('목차 누름 = 닫히고 그 자리로', not s['on'] and s['st'] == 1 and s['band'], s)
    # 한 낱말 · 화면 숨김 · 10초
    stop(p, 2225)
    s = st(p)
    ok('한 낱말 = «1 / 1»', s['lab'][1] == '1 / 1' and s['w'] == 'take advantage of', s)
    tap(p, False, 50)
    p.evaluate("() => { Object.defineProperty(document, 'hidden', {configurable: true, get: () => true}); document.dispatchEvent(new Event('visibilitychange')); }")
    p.wait_for_timeout(2600)
    ok('화면을 숨긴 동안 = 그 문제에 머묾', st(p)['ask'])
    p.evaluate("() => { delete document.hidden; document.dispatchEvent(new Event('visibilitychange')); }")
    p.wait_for_timeout(1300)
    s = st(p)
    ok('돌아오면 이어서 끝', s['on'] and not s['ask'] and s['miss'] == ['take advantage of이용하다'], s)
    p.click('#g3Ctl .b10')
    p.wait_for_timeout(400)
    s = st(p)
    ok('↺ 10초 = 닫히고 10초 앞에서 재생(전과 같음)', not s['on'] and s['st'] == 1 and 2210 < E.ftime(p) < 2219, [s, E.ftime(p)])
    clean(p, 'b 흐름')
    c.close()
    # 문제 도중: 10초 · 재생기 단추 · 질문 쓰던 중 · 나가기
    c, p = opn(br, url)
    stop(p, 625)
    p.click('#g3Ctl .b10')
    p.wait_for_timeout(500)
    s = st(p)
    ok('문제 도중 ↺ 10초 = 닫힘', not s['on'] and s['st'] == 1 and s['pl'] == 'pl', s)
    p.click('#tabQna')
    p.wait_for_selector('#qBody')
    p.evaluate("() => { document.querySelector('#qBody').focus(); }")
    stop(p, 1082)
    s = st(p)
    ok('질문을 쓰던 중 = 문제는 뜨고 초점은 그대로', s['ask'] and s['act'] == 'qBody', s['act'])
    p.evaluate("() => window.__fake.play()")
    p.wait_for_timeout(2200)
    s = st(p)
    ok('재생기 단추로 다시 틀기 = 닫힘', not s['on'] and s['st'] == 1, s)
    stop(p, 1703)
    tap(p, False, 0)
    p.click('.ptop [data-act=list]')
    p.wait_for_selector('.bkw')
    p.wait_for_timeout(2000)
    clean(p, '문제 도중 «목록» · 늦은 시계')
    c.close()


# ---------------------------------------------------------------- c
DOM = """() => { const pg = document.querySelector('#pgrid').cloneNode(true); pg.querySelectorAll('#ytbox,#resume,#tbody').forEach(e => e.remove()); return pg.outerHTML; }"""


def part_c(br, url, o):
    from PIL import Image, ImageChops
    # q 없는 지문(05 · 2683) — 손대기 전 판과 같음
    if o.base:
        burl = serve(os.path.abspath(o.base), int(os.environ['HIS_CLASS_PORT']) + 1)
        for tag, kw, pre in (('q 없는 지문', dict(), None), ('q 없는 지문 · 먹빛', dict(dark=True), None), ('옛 서버(q 없음) 01', dict(), NOQ), ('q 없는 지문 · PC', dict(w=1366, h=900), None)):
            sh = []
            for u in (burl, url):
                c, p = opn(br, u, pre=pre, **kw)
                stop(p, 625 if pre else 2683, 900)
                p.add_style_tag(content='#ytbox,#ytbox *{visibility:hidden!important}')
                p.wait_for_timeout(200)
                sh.append((p.evaluate(DOM), Image.open(io.BytesIO(p.screenshot())).convert('RGB')))
                clean(p, tag)
                c.close()
            ok(tag + ' · DOM 이 전과 글자까지 같음', sh[0][0] == sh[1][0], [len(sh[0][0]), len(sh[1][0])])
            bb = ImageChops.difference(sh[0][1], sh[1][1]).getbbox()
            ok(tag + ' · 그림이 한 픽셀도 같음', bb is None, bb)
    # 가로(높이 500 아래) = 안 멈춤 → 세로로 오면 지나간 하나 = 문제
    c, p = opn(br, url)
    p.set_viewport_size({'width': 844, 'height': 390})
    p.wait_for_timeout(300)
    E.play_from(p, 621, 6, step=1000)
    s = st(p)
    ok('가로 전체 화면 = 안 멈춤 · 문제 없음', not s['on'] and s['st'] == 1, s)
    p.set_viewport_size({'width': 390, 'height': 844})
    p.wait_for_timeout(600)
    s = st(p)
    ok('세로로 오면 지나간 지문 하나 = 문제', s['ask'] and s['w'] == 'evident' and s['st'] == 2, s)
    p.set_viewport_size({'width': 844, 'height': 390})
    p.wait_for_timeout(500)
    tap(p, True, 900)
    p.set_viewport_size({'width': 390, 'height': 844})
    p.wait_for_timeout(500)
    s = st(p)
    ok('문제 도중 가로 ↔ 세로 = 이어짐', s['w'] == 'predation' and s['st'] == 2, s)
    p.click('#g3Ctl [data-act=stopGo]')
    # 모은 판 둘
    p.set_viewport_size({'width': 844, 'height': 390})
    p.wait_for_timeout(300)
    E.play_from(p, 1078, 6, step=1000)
    E.play_from(p, 1699, 6, step=1000)
    p.set_viewport_size({'width': 390, 'height': 844})
    p.wait_for_timeout(900)
    s = st(p)
    ok('모은 판 둘 = 문제 없이 지금 그대로', not s['on'] and s['stopOn'] and s['now'].startswith('02 · 03번 워크북') and s['band'], s)
    clean(p, 'c 가로')
    c.close()
    # 시험지 수업(§8-288 · wb = '시험지' · '시험지 초록 밑줄 13문장') = 낱말이 있어도 문제 없음 · 저쪽 멈춤 글 그대로
    for wb, tx in (('시험지', '시험지 01번 / 답과 근거 말해 보고 계속 봐요'), ('시험지 초록 밑줄 13문장', '시험지 초록 밑줄 13문장 / 해석해 보고 계속 봐요')):
        c, p = opn(br, url, pre="(lid) => { const d = LecMock.db(), l = d.lecture.find(x => x.id === lid); l.runner.items.forEach(i => { i.wb = '%s'; }); LecMock.save(d); }" % wb)
        stop(p, 625)
        s = st(p)
        ok('시험지 수업(%s) = 문제 없음 · 멈춤 글 그대로' % wb, not s['on'] and s['stopOn'] and s['st'] == 2 and s['now'] == tx and s['band'] and s['nw'], s)
        p.click('#g3Ctl [data-act=stopGo]')
        p.wait_for_timeout(400)
        ok('시험지 수업(%s) · [계속 보기] = 두 쪽 값이 모두 지워짐' % wb, not st(p)['on'] and st(p)['st'] == 1 and '계속 봐요' not in st(p)['now'], st(p)['now'])
        clean(p, '시험지 수업')
        c.close()
    # 영상 끝 · 마지막 지문
    pre = "(lid) => { const d = LecMock.db(), l = d.lecture.find(x => x.id === lid), it = l.runner.items[6]; it.q = [['a', '가', '나', '다', '라']]; it.stop = l.dur - 1; LecMock.save(d); }"
    c, p = opn(br, url, pre=pre)
    d5 = p.evaluate("() => LecMock.db().lecture.find(y => y.id === LecMock.ids.L5).dur")
    E.play_from(p, d5 - 5, 9)
    ok('영상 끝 · 자료(재생기 길이 = 강의 길이 · 마지막 멈춤 = 끝 1초 앞)', p.evaluate('() => window.__fake.dur()') == d5, d5)
    s = st(p)
    ok('영상 끝에서 지난 멈춤 = 문제 없음', not s['on'] and s['st'] == 0, s)
    clean(p, 'c 끝')
    c.close()


# ---------------------------------------------------------------- d
GEO = """() => { const r = s => { const e = document.querySelector(s); if (!e || !e.getClientRects().length) return null; const b = e.getBoundingClientRect(); return [b.left, b.top, b.right, b.bottom].map(x => Math.round(x * 10) / 10); };
  return { v: r('#vid'), q: r('#g3Qz'), w: r('#g3Qw'), go: r('#g3Ctl [data-act=stopGo]'), b10: r('#g3Ctl .b10'), op: [...document.querySelectorAll('#g3Qz .qo button')].map(b => { const x = b.getBoundingClientRect(); return [x.left, x.top, x.right, x.bottom, b.offsetHeight, b.scrollWidth <= b.clientWidth + 1]; }),
    H: innerHeight, W: innerWidth, ow: document.documentElement.scrollWidth <= innerWidth }; }"""
LONG = "(lid) => { const d = LecMock.db(), l = d.lecture.find(x => x.id === lid); l.runner.items[1].q = [['be incompatible with something', '함께 지내기 어려운 관계의', '포괄적인', '현대의', '아주 오래된']]; LecMock.save(d); }"


YGO = "() => document.querySelector('#g3Ctl [data-act=stopGo]').getBoundingClientRect().top"


def geo(p, tag, strict=True):
    g = p.evaluate(GEO)
    ok(tag + ' · [계속 보기]가 화면 안', g['go'] and g['go'][3] <= g['H'] + 0.5 and g['go'][1] >= g['v'][3], g)
    if strict:
        ok(tag + ' · 낱말 · 보기가 영상과 안 겹침', g['w'] and g['w'][1] >= g['v'][3] - 0.5 and all(x[1] >= g['v'][3] for x in g['op']), g)
    ok(tag + ' · 보기 44 이상 · 글 안 넘침 · 옆으로 안 밀림', len(g['op']) == 4 and all(x[4] >= 44 and x[5] for x in g['op']) and g['ow'], g)
    ok(tag + ' · 보기끼리 · 단추 줄과 안 겹침', all(g['op'][i][3] <= g['op'][i + 1][1] or g['op'][i][2] <= g['op'][i + 1][0] for i in range(3)) and g['op'][3][3] <= g['go'][1], g)


def part_d(br, url, o):
    for w, h in ((390, 844), (360, 640), (320, 640), (320, 568)):
        c, p = opn(br, url, w=w, h=h)
        stop(p, 625)
        geo(p, '%d×%d' % (w, h))
        ys = [p.evaluate(YGO)]
        tap(p, True, 200)
        ys.append(p.evaluate(YGO))
        p.wait_for_timeout(1000)
        ys.append(p.evaluate(YGO))
        tap(p, False, 200)
        ys.append(p.evaluate(YGO))
        ok('%d×%d · 문제 · 맞음 · 다음 문제 · 놓침 = [계속 보기] 자리 0px' % (w, h), len(set(ys)) == 1, ys)
        geo(p, '%d×%d 놓침' % (w, h))
        if o.shots:
            p.screenshot(path=os.path.join(o.shots, '%dx%d_놓침.png' % (w, h)))
        clean(p, '%d×%d' % (w, h))
        c.close()
    c, p = opn(br, url, w=320, h=568, pre=LONG)
    stop(p, 625)
    geo(p, '320×568 긴 낱말', strict=False)
    y0 = p.evaluate(YGO)
    tap(p, False, 200)
    ok('320×568 긴 낱말 · 놓쳐도 [계속 보기] 자리 0px', p.evaluate(YGO) == y0, [y0, p.evaluate(YGO)])
    ok('보기 밑 가로 실선 없음', p.evaluate("() => { const s = getComputedStyle(document.querySelector('#g3Qf')); return s.borderTopWidth === '0px' && s.paddingTop === '0px'; }"))
    if o.shots:
        p.screenshot(path=os.path.join(o.shots, '320x568_긴낱말.png'))
    c.close()
    # 목차를 보던 중(아래로 내린 채) = 문제 칸이 영상 아래로 옴
    c, p = opn(br, url)
    E.play_from(p, 621, 1, step=1000)
    p.evaluate('() => window.scrollTo(0, 9999)')
    E.adv(p, 4000)
    p.wait_for_timeout(1900)
    geo(p, '아래로 내린 채 멈춤')
    c.close()
    c, p = opn(br, url, w=1366, h=768)
    stop(p, 625)
    geo(p, 'PC 1366×768', strict=False)
    p.keyboard.press('Tab')
    p.keyboard.press('Enter')
    p.wait_for_timeout(150)
    ok('PC · 자판(Tab · Enter)으로 고름', any(x[1] == 'ok' for x in st(p)['op']), st(p))
    if o.shots:
        p.screenshot(path=os.path.join(o.shots, 'pc_1366x768.png'))
    c.close()
    c, p = opn(br, url, reduce=True)
    stop(p, 625)
    tap(p, True, 100)
    n = p.evaluate("() => document.getAnimations().filter(a => { const e = a.effect && a.effect.target; return e && e.closest && e.closest('#g3Qz') && a.playState === 'running' && a.effect.getKeyframes().some(k => k.transform); }).length")
    ok('움직임 줄이기 = 자리 움직임 없음', n == 0, n)
    p.wait_for_timeout(900)
    ok('움직임 줄이기 · 흐름은 같음', st(p)['w'] == 'predation')
    clean(p, '움직임 줄이기')
    c.close()


# ---------------------------------------------------------------- e
def part_e(br, url, o):
    if not o.shots:
        return
    for tag, kw in (('밝게', {}), ('먹빛', dict(dark=True))):
        c, p = opn(br, url, **kw)
        stop(p, 625)
        def sh(n):
            p.screenshot(path=os.path.join(o.shots, '390_%s_%s.png' % (tag, n)))
        sh('1문제')
        tap(p, True, 350)
        sh('2맞음')
        p.wait_for_timeout(800)
        tap(p, False, 400)
        sh('3놓침')
        p.wait_for_timeout(2000)
        tap(p, True, 1500)
        sh('4끝')
        clean(p, '그림 ' + tag)
        c.close()


def main():
    a = argparse.ArgumentParser()
    a.add_argument('--part', default='a,b,c,d,e')
    a.add_argument('--base', default='')
    a.add_argument('--shots', default='')
    o = a.parse_args()
    url = serve(REPO, int(os.environ['HIS_CLASS_PORT']))
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--disable-gpu', '--disable-extensions'])
        for k in o.part.split(','):
            try:
                globals()['part_' + k](br, url, o)
            except Exception:
                ok('부분 %s 이 끝까지 감' % k, False, traceback.format_exc()[-900:])
        br.close()
    bad = [n for g, n in R if not g]
    print('\n통과 %d · 실패 %d%s' % (len(R) - len(bad), len(bad), '' if not bad else '\n  ' + '\n  '.join(bad)))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
