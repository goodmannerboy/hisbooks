# -*- coding: utf-8 -*-
"""HK1(12-20) 학생 앱 «과제 칸» 시험 — 연습 서버 class-mock.js 만 · 운영 DB 0 · 헤드리스 Chromium
Usage:
  py -3 _check/class_hk1_e2e.py [--part a,b,c,d] [--base <손대기 전 사본 뿌리>] [--shots <폴더>] [--vec <vectors.json>]

a 규칙 벡터 · 누름(세 상태 · 되돌림 · 두 번 누름 · 늦은 답 중 여러 번 · 실패 · 답만 잃음 · old · line · off · 404)
b 그리는 때(꺼짐 · 404 = 바탕과 DOM 같음 · 보관 · 첫 화면에서 안 부름 · 늦게 끼움 · 스크롤 · 자녀 바꾸기 · 나가기 · 두 반 · 옛 날 · 월간)
c 폭 · 먹빛 · 큰 글씨 · 긴 글 · 12줄 · 누르는 자리 · 대비 · 키보드 · 초점 · 움직임 줄임
d 미리 보기(켜짐 · 꺼짐 · 404 = 안 보냄) · 알림으로 열기(0006) · 기록 안내 글
"""
import argparse, functools, http.server, json, os, socketserver, sys, threading, traceback

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from playwright.sync_api import sync_playwright   # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
T0 = '2026-12-20T20:10:20+09:00'
R = []


def ok(name, cond, info=''):
    R.append((bool(cond), name))
    print('%s %s%s' % ('통과' if cond else '실패', name, (' · ' + str(info)[:400]) if not cond or info else ''), flush=True)


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()


def serve(root):
    class S(socketserver.ThreadingTCPServer):
        daemon_threads = True
        request_queue_size = 64
    s = S(('127.0.0.1', 0), functools.partial(Q, directory=root))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s, 'http://127.0.0.1:%d/' % s.server_address[1]


def ctx(br, w=390, h=844, dark=False, reduce=False, mob=None, fonts=False, dsf=2):
    mob = w < 700 if mob is None else mob
    c = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=dsf, has_touch=mob, is_mobile=mob, locale='ko-KR', timezone_id='America/New_York',
                       color_scheme='dark' if dark else 'light', reduced_motion='reduce' if reduce else 'no-preference', service_workers='block')

    def rt(r):
        u = r.request.url
        if u.startswith(('http://127.0.0.1', 'data:', 'blob:')) or (fonts and 'supabase' not in u):
            r.continue_()
        else:
            r.abort()
    c.route('**/*', rt)
    p = c.new_page()
    p.set_default_timeout(12000)
    p._er = []
    p.on('pageerror', lambda e: p._er.append(str(e)[:300]))
    p.on('console', lambda m: p._er.append(m.text[:300]) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
    p.clock.install(time=T0)
    return c, p


def login(p, name='김하늘', pin='1234'):
    p.wait_for_selector('#lgName')
    p.fill('#lgName', name)
    p.fill('#lgPin', pin)
    p.wait_for_timeout(100)
    p.click('#lgBtn')
    for _ in range(80):
        if p.query_selector('[data-act="agree"]'):
            p.click('[data-act="agree"]')
            p.wait_for_timeout(300)
        if p.query_selector('.top [data-act="me"]') and p.query_selector('[data-act="jr"]'):
            break
        p.wait_for_timeout(100)
    p.wait_for_timeout(700)


def home(br, url, q='hk=1', name='김하늘', pin='1234', pre=None, **kw):
    c, p = ctx(br, **kw)
    p.goto(url + 'class.html?demo=1&fake=1&t=1&jn=1' + ('&' + q if q else ''), wait_until='load')
    if pre:
        p.evaluate(pre)
    login(p, name, pin)
    return c, p


def opn(p, ms=900):
    p.click('[data-act="jr"]')
    p.wait_for_selector('.jr-rep .jr-card')
    p.wait_for_timeout(ms)


ST = r'''() => [...document.querySelectorAll('.hwk-r')].map(r => { const o = r.querySelector('.hwk-o'), p = r.querySelector('.hwk-p'), s = r.querySelector('small');
  return [r.querySelector('span').textContent, o.getAttribute('aria-checked') === 'true' ? 2 : p.className.indexOf(' go') > 0 ? 1 : 0, s.hidden ? '' : s.textContent, getComputedStyle(p).visibility === 'hidden' ? '' : p.textContent]; })'''


def st(p):
    return p.evaluate(ST)


def v(p):
    return [x[1] for x in st(p)]


def calls(p, fn='tap', clear=False):
    return [x for x in p.evaluate('(c) => LecMock.hkCalls(c)', clear) if x['fn'] == fn]


def tap(p, i, k='o', wait=750):
    p.click('.hwk-%s[data-hk="%d"]' % (k, i))
    if wait:
        p.wait_for_timeout(wait)


OPA = "() => [...document.querySelectorAll('.hwk button')].map(b => Math.round(getComputedStyle(b).opacity * 100) / 100)"


def toast(p):
    return p.evaluate("() => { const e = document.getElementById('alToast'); return e ? e.textContent : ''; }")


def clean(p, tag):
    ok(tag + ' 콘솔 오류 0', not p._er, p._er)


# ---------------------------------------------------------------- a
def part_a(br, url, o):
    vec = json.load(open(o.vec, encoding='utf-8')) if os.path.exists(o.vec) else []
    c, p = home(br, url)
    bad = p.evaluate("(v) => v.filter(x => JSON.stringify(Lec.hkLines(x.in)) !== JSON.stringify(x.out)).map(x => x.name)", vec)
    ok('벡터 %d개 = class-api.js hkLines' % len(vec), len(vec) >= 20 and not bad, bad)
    ok('첫 화면 · 앱 시작 때 부름 0', not p.evaluate('() => LecMock.hkCalls()'))
    opn(p)
    s = st(p)
    ok('처음 세 줄 · 글(번호 뗌) · 모두 처음 · «시작»', [x[0] for x in s] == ['문법 4단원 1~20번 풀기', '단어 13일차 외우기', '워크북 08번 쓰기 칸 채우기'] and all(x[1:] == [0, '', '시작'] for x in s), s)
    ok('열 때 읽기 한 번', len(calls(p, 'me')) == 1, calls(p, 'me'))
    ok('제목 «12.22(화) 18:00까지»', p.inner_text('.hwk-h') == '과제12.22(화) 18:00까지' or p.text_content('.hwk-h') == '과제12.22(화) 18:00까지', p.text_content('.hwk-h'))
    ok('아무 줄도 안 눌렀을 때 «선생님께도 보여요»', p.is_visible('.hwk-f') and p.text_content('.hwk-f') == '선생님께도 보여요')
    ok('자리 = 날 알약 바로 아래 · 리포트 바로 앞', p.evaluate("() => { const e = document.querySelector('.hwk'); return e.previousElementSibling.className + '|' + e.nextElementSibling.className; }") == 'jr-days|jr-rep')
    # 리포트가 다시 그려지지 않음(같은 노드) · 스크롤 그대로
    p.evaluate("() => { window.__c0 = document.querySelector('.jr-rep .jr-card'); window.__r0 = document.querySelector('.hwk-r'); window.scrollTo(0, 60); }")
    p.evaluate("() => { window.__t = []; const b = document.querySelector('.hwk-p[data-hk=\"0\"]'); b.click(); window.__t.push(document.querySelector('.hwk-r small').textContent, b.textContent); }")
    ok('시작 누름 = 그 자리에서 바로 «진행 중» · 서울 시각(폰 시간대와 상관없음)', p.evaluate('() => window.__t') == ['12.20 20:10 시작', '진행 중'], p.evaluate('() => window.__t'))
    p.wait_for_timeout(700)
    ok('«선생님께도 보여요» 사라짐', not p.is_visible('.hwk-f'))
    p.clock.run_for(48 * 60000)
    tap(p, 0)
    ok('완료 = «12.20 20:10 – 20:58» · 오른쪽 비움', st(p)[0][1:3] == [2, '12.20 20:10 – 20:58'] and st(p)[0][3] == '', st(p)[0])
    tap(p, 0)
    ok('완료를 다시 누름 = 진행 중(시작 시각 그대로)', st(p)[0][1:] == [1, '12.20 20:10 시작', '진행 중'], st(p)[0])
    tap(p, 0, 'p')
    ok('진행 중을 다시 누름 = 처음으로', st(p)[0][1:] == [0, '', '시작'] and p.is_visible('.hwk-f'), st(p)[0])
    tap(p, 1)
    ok('바로 완료 = «12.20 20:58 완료»', st(p)[1][1:3] == [2, '12.20 20:58 완료'], st(p)[1])
    tap(p, 1)
    ok('바로 완료를 다시 누름 = 처음으로', v(p) == [0, 0, 0] and p.evaluate('() => LecMock.hkRows().length') == 0, st(p))
    ok('누른 차례대로 보냄', [x['v'] for x in calls(p)] == [1, 2, 1, 0, 2, 0], [x['v'] for x in calls(p)])
    ok('리포트 · 줄 노드 그대로(다시 안 그림) · 스크롤 그대로', p.evaluate("() => window.__c0 === document.querySelector('.jr-rep .jr-card') && window.__r0 === document.querySelector('.hwk-r')") and p.evaluate('() => scrollY') == 60, p.evaluate('() => scrollY'))
    # 날을 넘김
    p.evaluate('() => LecMock.hkCalls(true)')
    tap(p, 2, 'p')
    p.clock.run_for(23 * 3600000)
    tap(p, 2)
    ok('날이 다르면 둘 다 날짜 «12.20 … – 12.21 …»', st(p)[2][2] == '12.20 20:58 – 12.21 19:58', st(p)[2])
    tap(p, 2); tap(p, 2, 'p')
    if p.evaluate('() => new Date().getSeconds()') > 50:
        p.clock.run_for(15000)
    tap(p, 1, 'p'); a = st(p)[1][2]; tap(p, 1)
    ok('시작과 완료가 같은 분 = «12.21 19:5x 완료»(같은 시각을 두 번 안 씀)', a.endswith(' 시작') and st(p)[1][1:3] == [2, a.replace('시작', '완료')] and p.evaluate('() => LecMock.hkRows().filter(x => x.s && x.e).length') == 1, [a, st(p)[1]])
    tap(p, 1); tap(p, 1, 'p')
    # 두 번 톡톡
    p.evaluate('() => LecMock.hkCalls(true)')
    p.evaluate("() => { const b = document.querySelector('.hwk-o[data-hk=\"1\"]'); b.click(); b.click(); }")
    p.wait_for_timeout(500)
    ok('600ms 안 두 번 누름 = 한 번', v(p)[1] == 2 and len(calls(p)) == 1, [v(p), calls(p)])
    p.wait_for_timeout(300); tap(p, 1)
    ok('600ms 뒤 = 되돌림', v(p) == [0, 0, 0])
    # 늦은 답 중 여러 번
    p.evaluate("() => { LecMock.hkCalls(true); window.__lecSlow = {lec_hk_tap: 5000}; }")
    tap(p, 0, 'p'); tap(p, 0); tap(p, 0); tap(p, 0)
    ok('답이 늦어도 화면은 바로(1→2→1→2) · 보낸 것은 하나', v(p)[0] == 2 and len(calls(p)) == 0, [v(p), calls(p)])
    tap(p, 1)
    p.evaluate("() => { window.__lecSlow = null; }")
    p.wait_for_timeout(6500)
    ok('늦은 답 뒤 = 마지막 누름만 이어 보냄(1 · 2) · 다른 줄은 따로', sorted((x['t'][:2], x['v']) for x in calls(p)) == [('단어', 2), ('문법', 1), ('문법', 2)], calls(p))
    rows = p.evaluate('() => LecMock.hkRows()')
    ok('서버 = 화면(둘 다 완료)', v(p) == [2, 2, 0] and len(rows) == 2 and all(x['e'] for x in rows), [v(p), rows])
    tap(p, 0); tap(p, 0, 'p'); tap(p, 1)
    # 실패
    p.evaluate("() => { LecMock.hkCalls(true); LecMock.hkNext(['net']); }")
    p.click('.hwk-o[data-hk="0"]')
    a = v(p)
    p.wait_for_timeout(500)
    ok('실패 = 먼저 바뀌었다가 되돌림 + 한 줄', a[0] == 2 and v(p) == [0, 0, 0] and toast(p) == '저장하지 못했어요. 다시 눌러 주세요', [a, v(p), toast(p)])
    p.wait_for_timeout(300); tap(p, 0)
    ok('다시 누르면 됨', v(p)[0] == 2 and p.evaluate('() => LecMock.hkRows().length') == 1)
    p.evaluate("() => LecMock.hkNext(['net'])"); tap(p, 0)
    ok('완료에서 실패 = 완료로 되돌림(시각 그대로)', st(p)[0][1] == 2 and '완료' in st(p)[0][2], st(p)[0])
    p.evaluate("() => { LecMock.hkCalls(true); window.__lecSlow = {lec_hk_tap: 1500}; LecMock.hkNext(['net']); }")
    tap(p, 1, 'p'); tap(p, 1)
    p.wait_for_timeout(3500)
    ok('첫 보냄이 실패해도 그 사이 마지막 누름은 이어 보냄', v(p)[1] == 2 and [x['v'] for x in calls(p)] == [1, 2], [st(p)[1], calls(p)])
    p.evaluate("() => { window.__lecSlow = null; LecMock.hkNext(['busy']); }"); p.wait_for_timeout(300); tap(p, 2)
    ok("'busy' = 되돌림 + 한 줄", v(p)[2] == 0 and toast(p) == '저장하지 못했어요. 다시 눌러 주세요')
    p.evaluate("() => { LecMock.hkNext(['fail']); }"); p.wait_for_timeout(700); tap(p, 2, 'p')
    ok("'fail' = 되돌림 + 한 줄", v(p)[2] == 0 and toast(p) == '저장하지 못했어요. 다시 눌러 주세요')
    p.evaluate("() => { LecMock.hkNext(['lose']); }"); tap(p, 2, 'p')
    ok('저장됐지만 답을 잃음 = 되돌림', v(p)[2] == 0)
    tap(p, 2, 'p')
    ok('다시 누르면 서버 시각으로 맞음(같은 요청 두 번)', v(p)[2] == 1 and len([x for x in p.evaluate('() => LecMock.hkRows()') if x['t'].startswith('워크북')]) == 1)
    clean(p, 'a1'); c.close()

    # old: 다음 수업 일지가 올라옴
    c, p = home(br, url); opn(p)
    tap(p, 1)
    p.evaluate("() => { LecMock.jnAdd({kind: 'd', dk: '2026-12-20'}); LecMock.jnTouch({kind: 'd', dk: '2026-12-20'}, {body: {prepLines: [{t: '1. 새 과제 하나'}], wk: {nD: '12.24(목)', nT: ''}}}); }")
    p.click('.hwk-o[data-hk="0"]'); p.wait_for_timeout(260)
    ok("'old' = «다음 수업 일지가 올라와 닫혔어요»", toast(p) == '다음 수업 일지가 올라와 닫혔어요', toast(p))
    p.wait_for_timeout(1200)
    ok('새로 읽음 = 그 날은 옛 날 · 칸 없음 · 날 알약에 새 날', p.query_selector('.hwk') is None and p.evaluate("() => document.querySelector('.jr-days button').getAttribute('data-dk')") == '2026-12-20')
    p.click('.jr-days button >> nth=0'); p.wait_for_timeout(500)
    ok('새 날 = 새 과제 · 시각 없으면 날만 «12.24(목)까지»', [x[0] for x in st(p)] == ['새 과제 하나'] and p.text_content('.hwk-h') == '과제12.24(목)까지', [st(p), p.text_content('.hwk-h')])
    clean(p, 'a2'); c.close()

    # line: 선생님이 과제 글을 고침
    c, p = home(br, url); opn(p)
    p.evaluate("() => { const r = LecMock.jnRows().find(x => x.kind === 'd'); LecMock.jnTouch({kind: 'd', dk: r.dk}, {body: {prepLines: [{t: '문법 5단원 풀기'}, {t: '2. 단어 13일차 외우기'}]}}); }")
    p.click('.hwk-o[data-hk="0"]'); p.wait_for_timeout(260)
    t = toast(p); p.wait_for_timeout(1200)
    ok("'line' = «과제가 바뀌었어요» + 고친 과제로 새로 그려짐 · 모두 누를 수 있음", t == '과제가 바뀌었어요' and not p.query_selector('.hwk button:disabled') and [x[0] for x in st(p)] == ['문법 5단원 풀기', '단어 13일차 외우기'], [t, st(p)])
    setlines(p, ['1.5배속으로 듣기', '3. 2.10쪽 읽기', '12.단어'])
    ok('«1.5배속»은 번호로 안 봄 · «3. 2.10쪽»은 번호만 뗌 · «12.단어»도 뗌', [x[0] for x in st(p)] == ['1.5배속으로 듣기', '2.10쪽 읽기', '단어'], st(p))
    tap(p, 0)
    ok('그 줄도 서버와 글자까지 맞음', v(p) == [2, 0, 0], st(p))
    # off · 404 도중
    p.evaluate("() => { const e = document.getElementById('alToast'); if (e) e.textContent = ''; LecMock.hk(false); }"); tap(p, 1, wait=900)
    ok("'off'(쓰는 중에 끔) = 칸이 조용히 사라짐", p.query_selector('.hwk') is None and toast(p) == '', toast(p))
    clean(p, 'a3'); c.close()

    c, p = home(br, url); opn(p)
    p.evaluate('() => LecMock.hkGone(true)'); tap(p, 1, wait=500)
    ok('쓰는 중에 함수가 없어짐(404) = 칸이 조용히 사라짐', p.query_selector('.hwk') is None and toast(p) == '')
    n0 = len(calls(p, 'me'))
    p.evaluate('() => LecMock.hkGone(false)')
    p.click('[data-act="list"]'); p.wait_for_timeout(500); opn(p)
    ok('함수 없음을 본 뒤 10분 안 = 다시 안 물음 · 조용함', len(calls(p, 'me')) == n0 and p.query_selector('.hwk') is None and toast(p) == '', [n0, calls(p, 'me')])
    p.click('[data-act="list"]'); p.wait_for_timeout(500); p.clock.run_for(601000); opn(p)
    ok('10분 뒤 일지를 열면 다시 물음 · 함수가 생겼으면 칸이 나옴(새로 읽지 않아도)', len(calls(p, 'me')) == n0 + 1 and len(st(p)) == 3, [n0, calls(p, 'me')])
    tap(p, 0)
    ok('다시 나온 칸에서 누름 = 저장', v(p) == [2, 0, 0] and len(p.evaluate('() => LecMock.hkRows()')) == 1, st(p))
    clean(p, 'a4'); c.close()

    # 'old' 인데 새 일지 목록을 못 받음 = 되풀이 막기 · 닫힌 줄 흐림
    c, p = home(br, url); opn(p)
    p.evaluate("""() => { window.__f0 = Lec.feedMe; window.__fn = 0; Lec.feedMe = () => { window.__fn += 1; return Promise.resolve({ok: false, err: 'net'}); };
      LecMock.jnAdd({kind: 'd', dk: '2026-12-20'}); LecMock.jnTouch({kind: 'd', dk: '2026-12-20'}, {body: {prepLines: [{t: '1. 새 과제 하나'}]}}); }""")
    p.click('.hwk-o[data-hk="0"]'); p.wait_for_function("() => document.querySelector('.hwk button').disabled")
    a = [p.evaluate(OPA)]; p.wait_for_timeout(700); a.append(p.evaluate(OPA))
    ok("'old' 로 닫힌 줄 = 한 줄 뜨고 · 잠깐 뒤 흐려짐(1 → 0.6)", toast(p) == '다음 수업 일지가 올라와 닫혔어요' and min(a[0]) > .95 and set(a[1]) == {.6}, [toast(p), a])
    n0 = p.evaluate('() => window.__fn')
    p.evaluate("() => { document.getElementById('alToast').textContent = ''; LecMock.hkCalls(true); }")
    p.click('[data-act="list"]'); p.wait_for_timeout(500); opn(p)
    ok("목록을 못 받은 채 다시 열어도 닫힌 칸이 되살아나지 않음('old' 되풀이 없음) · 목록은 한 번 더 물음", p.query_selector('.hwk') is None and toast(p) == '' and p.evaluate('() => window.__fn') == n0 + 1, [n0, p.evaluate('() => window.__fn')])
    p.evaluate('() => { Lec.feedMe = window.__f0; }')
    p.click('[data-act="list"]'); p.wait_for_timeout(500); opn(p)
    if p.evaluate("() => document.querySelector('.jr-days [aria-pressed=\"true\"]').getAttribute('data-dk')") != '2026-12-20':
        p.click('.jr-days button >> nth=0'); p.wait_for_timeout(500)
    ok('목록을 받으면 새 과제 · 단추 살아 있음', [x[0] for x in st(p)] == ['새 과제 하나'] and set(p.evaluate(OPA)) == {1}, st(p))
    tap(p, 0); ok('새 과제 누름 = 저장', v(p) == [2], st(p))
    clean(p, 'a5'); c.close()

    # 'line' 인데 새로 읽어도 같은 줄(목록을 못 받음) = 그 줄만 쉼 · 되풀이 없음
    c, p = home(br, url); opn(p)
    p.evaluate("""() => { window.__f0 = Lec.feedMe; window.__fn = 0; Lec.feedMe = () => { window.__fn += 1; return Promise.resolve({ok: false, err: 'net'}); }; LecMock.hkCalls(true);
      const r = LecMock.jnRows().find(x => x.kind === 'd'); LecMock.jnTouch({kind: 'd', dk: r.dk}, {body: {prepLines: [{t: '문법 5단원 풀기'}, {t: '2. 단어 13일차 외우기'}]}}); }""")
    tap(p, 0, wait=1000)
    a = p.evaluate(OPA)
    ok("'line' · 새로 못 읽음 = 그 줄만 흐리고 쉼 · 처음 모양 · 다른 줄은 살아 있음", toast(p) == '과제가 바뀌었어요' and v(p) == [0, 0, 0] and a == [.6, .6, 1, 1, 1, 1] and p.evaluate('() => window.__fn') == 1, [toast(p), a, p.evaluate('() => window.__fn')])
    p.evaluate("() => { document.querySelector('.hwk-o').click(); document.getElementById('alToast').textContent = ''; }")
    p.click('[data-act="list"]'); p.wait_for_timeout(500); opn(p, 1000)
    p.evaluate("() => document.querySelector('.hwk-o').click()"); p.wait_for_timeout(500)
    ok('다시 열어도 그 줄은 쉼 · 보낸 것 한 번뿐 · 목록은 한 번 더 물음', p.evaluate(OPA) == [.6, .6, 1, 1, 1, 1] and len(calls(p)) == 1 and toast(p) == '' and p.evaluate('() => window.__fn') == 2, [p.evaluate(OPA), calls(p), p.evaluate('() => window.__fn')])
    tap(p, 1); ok('다른 줄은 그대로 저장됨', v(p) == [0, 2, 0], st(p))
    p.evaluate('() => { Lec.feedMe = window.__f0; }')
    p.click('[data-act="list"]'); p.wait_for_timeout(500); opn(p, 1200)
    ok('목록을 받으면 고친 과제 · 앞서 누른 줄의 표시 그대로 · 모두 살아 있음', [x[:2] for x in st(p)] == [['문법 5단원 풀기', 0], ['단어 13일차 외우기', 2]] and set(p.evaluate(OPA)) == {1}, st(p))
    # 새로 읽었는데도 서버가 같은 줄을 모른다고 함(글은 그대로) = 한 번만 알리고 쉼
    p.evaluate("() => { LecMock.hkCalls(true); LecMock.hkNext(['line']); window.__jnFeed(); }"); p.wait_for_timeout(500)
    tap(p, 0, wait=1300); p.evaluate("() => document.querySelector('.hwk-o').click()"); p.wait_for_timeout(500)
    ok('새로 읽어도 같은 줄 = 한 번만 보내고 쉼', len(calls(p)) == 1 and p.evaluate(OPA) == [.6, .6, 1, 1], [calls(p), p.evaluate(OPA)])
    p.evaluate("() => { const r = LecMock.jnRows().find(x => x.kind === 'd'); LecMock.jnTouch({kind: 'd', dk: r.dk}, {body: {comment: '또 고침'}}); window.__jnFeed(); }"); p.wait_for_timeout(1000)
    a = p.evaluate(OPA); tap(p, 0)
    ok('선생님이 일지를 다시 고치면 풀림 · 저장됨', set(a) == {1} and v(p)[0] == 2, [a, st(p)])
    clean(p, 'a7'); c.close()

    # 한 장씩 받아 둔 일지(앞 6장 밖의 반)도 고친 글로
    far = """() => { const b = (t) => ({studentTitle: '하늘이의 성장일지', prepLines: [{t}], wk: {nD: '12.22(화)', nT: '18:00'}}), mk = (cls, cn, dk, t) => ({kind: 'd', cls, cn, dk, v: 1, at: dk + 'T21:00:00+09:00', up: dk + 'T21:00:00+09:00', body: b(t)});
      LecMock.jn({j: ['18', '17', '16', '15', '14', '11', '10', '09'].map(d => mk('c-g1a', '고1 A반', '2026-12-' + d, '1. 본반 ' + d)).concat([mk('c-jx2', '토요 특강반', '2026-12-05', '1. 듣기 풀기')])}); }"""
    c, p = home(br, url, pre=far); opn(p)
    p.click('[data-dk="2026-12-05"]'); p.wait_for_timeout(900)
    a = [x[0] for x in st(p)]
    p.evaluate("() => LecMock.jnTouch({kind: 'd', dk: '2026-12-05'}, {body: {prepLines: [{t: '1. 듣기 다시 풀기'}]}})")
    tap(p, 0, wait=1500)
    b = [x[0] for x in st(p)]; tap(p, 0)
    ok("6장 밖에서 한 장 받아 둔 일지 · 'line' 한 번 뒤 고친 글로 바뀌고 다음 누름은 저장", a == ['듣기 풀기'] and b == ['듣기 다시 풀기'] and v(p) == [2], [a, b, st(p)])
    clean(p, 'a6'); c.close()


# ---------------------------------------------------------------- b
DOM = "() => document.getElementById('app').innerHTML"
SEQ = r'''() => { window.__seen = 0; new MutationObserver(() => { if (document.querySelector('.hwk')) window.__seen += 1; }).observe(document.getElementById('app'), {childList: true, subtree: true}); }'''


def part_b(br, url, o):
    # 꺼짐 · 404 = 바탕과 같음(그리는 동안 한 순간도 안 나타남)
    if o.base:
        sb, ub = serve(o.base)
        doms = {}
        for tag, u, q in (('바탕', ub, ''), ('꺼짐', url, ''), ('404', url, 'nohk=1'), ('옛 SQL 아님 · 꺼짐 두 번째', url, '')):
            c, p = home(br, u, q)
            a = [p.evaluate(DOM)]
            p.evaluate(SEQ)
            opn(p); a.append(p.evaluate(DOM))
            if '두 번째' in tag:
                p.click('[data-act="list"]'); p.wait_for_timeout(600); opn(p); a[1] = p.evaluate(DOM)
            p.click('.jr-days button >> nth=1'); p.wait_for_timeout(500); a.append(p.evaluate(DOM))
            p.click('[data-k="m"]'); p.wait_for_timeout(500); a.append(p.evaluate(DOM))
            p.click('[data-k="x"]'); p.wait_for_timeout(500); a.append(p.evaluate(DOM))
            doms[tag] = (a, p.evaluate('() => window.__seen'))
            p.click('[data-k="d"]'); p.wait_for_timeout(500)
            doms[tag + ' 그림'] = p.screenshot(full_page=True)
            clean(p, 'b ' + tag); c.close()
        for tag in ('꺼짐', '404', '옛 SQL 아님 · 꺼짐 두 번째'):
            ok('%s = 첫 화면 · 일간 · 지난 날 · 월간 · 성적 DOM 이 바탕과 글자까지 같음 · 칸이 한 번도 안 나타남' % tag, doms[tag][0] == doms['바탕'][0] and doms[tag][1] == 0,
               [i for i in range(5) if doms[tag][0][i] != doms['바탕'][0][i]])
            ok('%s = 리포트 그림도 바탕과 픽셀까지 같음' % tag, doms[tag + ' 그림'] == doms['바탕 그림'])
        sb.shutdown()
    else:
        print('  (--base 없음 = 바탕 대조 건너뜀)')

    # 처음 여는 폰 · 느린 답 = 답 뒤에 한 번 끼움
    c, p = home(br, url)
    p.evaluate("() => { window.__lecSlow = {lec_hk_me: 1200}; }")
    opn(p, 300)
    y0 = p.evaluate("() => document.querySelector('.jr-rep').getBoundingClientRect().top")
    ok('처음(켜짐을 모름) · 답 전 = 칸 없음', p.query_selector('.hwk') is None)
    p.wait_for_timeout(1600)
    y1 = p.evaluate("() => document.querySelector('.jr-rep').getBoundingClientRect().top")
    ok('답 뒤 끼워짐 · 단추 살아 있음', len(st(p)) == 3 and not p.evaluate("() => document.querySelector('.hwk button').disabled") and y1 > y0, [y0, y1])
    tap(p, 0); tap(p, 1, 'p')
    k = p.evaluate("() => JSON.parse(localStorage.getItem('lec-hk0'))")
    ok('보관 = 열쇠 지문 · 켜짐 · 누른 두 줄(열쇠 글 없음)', k and k['on'] is True and len(k['r']) == 2 and p.evaluate("() => JSON.parse(localStorage.getItem('lec-key'))") not in json.dumps(k), k)
    # 다시 켬 = 보관으로 바로
    p.click('[data-act="list"]'); p.wait_for_timeout(500); p.evaluate('() => LecMock.hkCalls(true)')
    p.reload(wait_until='load'); p.wait_for_timeout(1800)
    ok('다시 켠 첫 화면 = 읽기 0', not calls(p, 'me'))
    p.evaluate("() => { window.__lecSlow = {lec_hk_me: 2500}; }")
    p.click('[data-act="jr"]'); p.wait_for_selector('.hwk', timeout=1500)
    a = [v(p), p.evaluate("() => document.querySelector('.hwk button').disabled")]
    ok('다시 열면 보관으로 바로 그림 · 단추도 바로 씀', a == [[2, 1, 0], False], a)
    p.evaluate("() => { window.__r0 = document.querySelector('.hwk'); window.__c0 = document.querySelector('.jr-card'); }")
    tap(p, 2, 'p')
    p.wait_for_timeout(3200)
    ok('읽는 사이 누른 줄 = 옛 답이 덮지 않음 · 칸 · 리포트 노드 그대로', v(p) == [2, 1, 1] and p.evaluate("() => window.__r0 === document.querySelector('.hwk') && window.__c0 === document.querySelector('.jr-card')"), v(p))
    # 다른 기기에서 누름 → 다시 열면 보임
    p.evaluate("() => { window.__lecSlow = null; LecMock.hkClear(); }")
    p.click('[data-act="list"]'); p.wait_for_timeout(500); opn(p)
    ok('다시 열면 서버 것으로 맞음', v(p) == [0, 0, 0], v(p))
    # 읽기 실패
    tap(p, 0)
    p.evaluate("() => LecMock.hkMeFail(true)")
    p.click('[data-act="list"]'); p.wait_for_timeout(500); opn(p)
    ok('읽기 실패 = 아는 대로 그대로 · 오류 글 없음 · 누를 수 있음', v(p) == [2, 0, 0] and toast(p) == '' and not p.evaluate("() => document.querySelector('.hwk button').disabled"), v(p))
    p.evaluate("() => LecMock.hkMeFail(false)")
    # 지난 날 · 월간 · 성적
    p.click('.jr-days button >> nth=1'); p.wait_for_timeout(600)
    ok('같은 반 지난 날 · 같은 날 두 반 가운데 최근인 반만', [x[0] for x in st(p)] == ['듣기 2회 받아쓰기'] and p.text_content('.hwk-h').startswith('과제토요 특강반 · '), [st(p), p.evaluate("() => (document.querySelector('.hwk-h') || {}).textContent")])
    p.click('.jr-days button >> nth=2'); p.wait_for_timeout(500)
    ok('지난 날 = 칸 없음', p.query_selector('.hwk') is None)
    p.click('[data-k="m"]'); p.wait_for_timeout(400); a = p.query_selector('.hwk') is None
    p.click('[data-k="x"]'); p.wait_for_timeout(400)
    ok('월간 · 성적 = 칸 없음', a and p.query_selector('.hwk') is None)
    # 나가기 = 지움
    n0 = len(calls(p, 'me'))
    p.evaluate("() => { location.hash = ''; }"); p.wait_for_timeout(600)
    p.click('.top [data-act="me"]'); p.wait_for_timeout(600); p.click('[data-act="logout"]'); p.wait_for_timeout(400)
    ok('나가기 = 보관 지움', p.evaluate("() => localStorage.getItem('lec-hk0')") is None)
    clean(p, 'b2'); c.close()

    # 늦게 끼울 때 이미 아래를 보던 중 = 보던 자리 그대로
    c, p = home(br, url, h=560)   # 낮은 화면 = 리포트 머리가 위로 넘어간 자리
    p.evaluate("() => { window.__lecSlow = {lec_hk_me: 1500}; }")
    opn(p, 200)
    p.evaluate("() => window.scrollTo(0, 420)"); p.wait_for_timeout(200)
    y0 = p.evaluate("() => document.querySelector('.jr-rep').getBoundingClientRect().top")
    p.wait_for_timeout(1900)
    y1 = p.evaluate("() => document.querySelector('.jr-rep').getBoundingClientRect().top")
    ok('아래를 보던 중 끼움 = 보던 자리 그대로(±1px)', p.query_selector('.hwk') is not None and y0 < 0 and abs(y1 - y0) <= 1, [y0, y1])
    clean(p, 'b3'); c.close()

    # 같은 날 두 반(둘 다 최근)
    two = "() => { const rows = [], mk = (cls, cn, n) => ({kind: 'd', cls, cn, dk: '2026-12-18', v: 1, at: '2026-12-18T21:00:00+09:00', up: '2026-12-18T21:0' + n + ':00+09:00', body: {studentTitle: '하늘이의 성장일지', prepLines: [{t: '1. 단어 외우기'}, {t: n ? '2. 듣기 풀기' : '2. 문법 풀기'}], wk: {nD: n ? '12.23(수)' : '12.22(화)', nT: n ? '19:00' : '18:00'}}}); LecMock.jn({j: [mk('c-g1a', '고1 A반', 0), mk('c-jx2', '토요 특강반', 1)]}); }"
    c, p = home(br, url, pre=two); opn(p)
    hs = p.evaluate("() => [...document.querySelectorAll('.hwk-h')].map(x => x.textContent)")
    ok('같은 날 두 반 = 칸 둘 · 작은 제목에 반 이름', sorted(hs) == ['과제고1 A반 · 12.22(화) 18:00까지', '과제토요 특강반 · 12.23(수) 19:00까지'], hs)
    tap(p, 0)
    r = p.evaluate('() => LecMock.hkRows()')
    ok('두 반에 같은 과제 글 = 누른 반만', sorted(v(p)) == [0, 0, 0, 2] and len(r) == 1 and v(p)[0] == 2, [st(p), r])
    ok('«선생님께도 보여요» 한 번만 · 하나라도 누르면 없음', p.evaluate("() => document.querySelectorAll('.hwk-f').length") == 1 and not p.is_visible('.hwk-f'))
    if o.shots:
        p.screenshot(path=os.path.join(o.shots, 'two_390.png'))
    # 단추 설 줄이 없는 일지 = 칸 없음 · 특수 글자 그대로
    p.evaluate("() => { LecMock.jnTouch({kind: 'd', dk: '2026-12-18', cls: 'c-jx2'}, {body: {prepLines: [{t: '- 준비물'}, {t: '—'}]}}); LecMock.jnTouch({kind: 'd', dk: '2026-12-18', cls: 'c-g1a'}, {body: {prepLines: [{t: '1. <b>굵게</b> & \"as if\" \\\\ 😀'}]}}); window.__jnFeed(); }")
    p.wait_for_timeout(700)
    ok('단추 설 줄이 없는 반 = 칸 없음 · 꺾쇠 · 따옴표 · 이모지 그대로', [x[0] for x in st(p)] == ['<b>굵게</b> & "as if" \\ 😀'], st(p))
    tap(p, 0)
    ok('그런 글도 서버와 글자까지 맞음', v(p) == [2])
    clean(p, 'b4'); c.close()

    # 자녀 바꾸기
    c, p = home(br, url, name='이바다', pin='2345'); opn(p)
    tap(p, 0); tap(p, 1, 'p')
    p.click('[data-act="list"]'); p.wait_for_timeout(500)
    p.click('.top [data-act="me"]'); p.wait_for_timeout(600); p.click('[data-act="kidadd"]'); p.wait_for_timeout(300)
    login(p, '최새봄', '4567')
    ok('둘째 자녀로 바뀌면 앞 자녀 보관이 남지 않음', p.evaluate("() => localStorage.getItem('lec-hk0')") is None)
    p.evaluate("() => { window.__lecSlow = {lec_hk_me: 1500}; window.__bad = 0; new MutationObserver(() => { if (document.querySelector('.hwk-o.ok,.hwk-p.go')) window.__bad += 1; }).observe(document.getElementById('app'), {childList: true, subtree: true, attributes: true}); }")
    opn(p, 200)
    a = [v(p), p.evaluate("() => { const b = document.querySelector('.hwk button'); return b && b.disabled; }")]
    ok('둘째 자녀 · 답 전 = 일지 글만(단추는 아직 쉼)', a == [[0, 0, 0], True], a)
    p.evaluate("() => document.querySelector('.hwk-o').click()")
    p.wait_for_timeout(2000)
    ok('답 뒤 = 단추 살아남 · 앞 자녀 표시가 한 순간도 안 보임', v(p) == [0, 0, 0] and p.evaluate('() => window.__bad') == 0 and not p.evaluate("() => document.querySelector('.hwk button').disabled"), v(p))
    p.evaluate("() => { window.__lecSlow = {lec_hk_tap: 1500}; }")
    p.click('.hwk-o[data-hk="2"]')
    p.evaluate("() => { location.hash = ''; }"); p.wait_for_timeout(500)
    p.click('.top [data-act="me"]'); p.wait_for_timeout(600); p.click('[data-act="kid"]'); p.wait_for_timeout(2600)
    p.evaluate("() => { window.__lecSlow = null; }")
    opn(p)
    ok('보내는 중에 첫째로 바꿔도 섞이지 않음(첫째 = 첫째 표시)', v(p) == [2, 1, 0], v(p))
    ok('둘째가 누른 것은 둘째 줄로 저장됨', len(set(x['sid'] for x in p.evaluate('() => LecMock.hkRows()'))) == 2)
    clean(p, 'b5'); c.close()

    # 이름만 켬
    c, p = home(br, url, q='', pre="() => LecMock.hkNames(['김하늘'])"); opn(p)
    ok('on_all 꺼짐 · 이름만 켬 = 그 학생은 보임', len(st(p)) == 3)
    c.close()
    c, p = home(br, url, q='', name='이바다', pin='2345', pre="() => LecMock.hkNames(['김하늘'])"); opn(p)
    ok('이름에 없는 학생 = 안 보임', p.query_selector('.hwk') is None)
    c.close()


# ---------------------------------------------------------------- c
LONG = ['올림포스 14강 07~12번 지문 구조 다시 읽고 서술형 두 문제 답안 쓰기', '단어 13일차 외우기', 'https://example.com/aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa', '문법 4단원 1~20번 풀기', '듣기 2회 받아쓰기']


def setlines(p, a):
    p.evaluate("(a) => { const r = LecMock.jnRows().find(x => x.kind === 'd'); LecMock.jnTouch({kind: 'd', dk: r.dk}, {body: {prepLines: a.map(t => ({t}))}}); window.__jnFeed(); }", a)
    p.wait_for_timeout(700)


GEO = r'''() => { const W = document.documentElement.clientWidth, o = {sw: document.documentElement.scrollWidth, W, small: [], cut: [], hit: []};
  document.querySelectorAll('.hwk button').forEach(b => { const r = b.getBoundingClientRect(); if (getComputedStyle(b).visibility !== 'hidden' && (r.width < 44 || r.height < 44)) o.small.push([Math.round(r.width), Math.round(r.height)]); });
  document.querySelectorAll('.hwk *').forEach(e => { const r = e.getBoundingClientRect(); if (r.width && (r.right > W - 16 || r.left < 8)) o.cut.push(e.className || e.tagName); if (e.scrollWidth > e.clientWidth + 2 && !e.querySelector('small') && getComputedStyle(e).display !== 'inline') o.cut.push('넘침 ' + (e.className || e.tagName)); });
  document.querySelectorAll('.hwk-r').forEach(r => { const a = [...r.children].map(x => x.getBoundingClientRect()); for (let i = 1; i < a.length; i += 1) if (a[i].left < a[i - 1].right - 12) o.hit.push(i); });
  return o; }'''
DIM = r'''() => { const P = s => { const m = s.match(/[\d.]+/g).map(Number); return m.length < 4 ? [...m, 1] : m; }, mix = (t, b, k) => [0, 1, 2].map(i => t[i] * k + b[i] * (1 - k)), L = c => { const f = c.map(x => { x /= 255; return x <= .03928 ? x / 12.92 : Math.pow((x + .055) / 1.055, 2.4); }); return .2126 * f[0] + .7152 * f[1] + .0722 * f[2]; };
  const i = document.querySelector('.hwk-p i'), bg = P(getComputedStyle(document.querySelector('.hwk-c')).backgroundColor), pg = P(getComputedStyle(document.body).backgroundColor), b = mix(bg, pg, bg[3]), t = mix(P(getComputedStyle(i).color), b, +getComputedStyle(i.parentNode).opacity), x = L(t), y = L(b);
  return Math.round((Math.max(x, y) + .05) / (Math.min(x, y) + .05) * 100) / 100; }'''
CON = r'''() => { const P = s => { const m = s.match(/[\d.]+/g).map(Number); return m.length < 4 ? [...m, 1] : m; }, L = c => { const f = c.slice(0, 3).map(x => { x /= 255; return x <= .03928 ? x / 12.92 : Math.pow((x + .055) / 1.055, 2.4); }); return .2126 * f[0] + .7152 * f[1] + .0722 * f[2]; };
  const bg = e => { const st = []; while (e) { const c = P(getComputedStyle(e).backgroundColor); st.push(c); if (c[3] === 1) break; e = e.parentElement; } let b = st.pop() || [255, 255, 255, 1]; while (st.length) { const t = st.pop(); b = [0, 1, 2].map(i => t[i] * t[3] + b[i] * (1 - t[3])).concat(1); } return b; };
  return [...document.querySelectorAll('.hwk-h,.hwk-h small,.hwk-t span,.hwk-t small,.hwk-p i,.hwk-f')].filter(e => e.offsetParent && getComputedStyle(e).visibility !== 'hidden').map(e => { const a = L(P(getComputedStyle(e).color)), b = L(bg(e)); return [e.className || e.tagName, Math.round((Math.max(a, b) + .05) / (Math.min(a, b) + .05) * 100) / 100]; }).filter(x => x[1] < 4.5); }'''


def part_c(br, url, o):
    def shot(p, n):
        if o.shots:
            p.evaluate('() => window.scrollTo(0, 0)')
            p.wait_for_timeout(250)
            p.screenshot(path=os.path.join(o.shots, n + '.png'))
    for w, dark in ((390, False), (360, False), (320, False), (390, True), (320, True), (1280, False)):
        tag = '%d%s' % (w, ' 먹빛' if dark else '')
        c, p = home(br, url, w=w, dark=dark, fonts=True, h=844 if w < 700 else 900)
        opn(p, 1200)
        g = [p.evaluate(GEO)]; con = p.evaluate(CON)
        shot(p, 'first_%d%s' % (w, '_dk' if dark else ''))
        h0 = p.evaluate("() => document.querySelector('.hwk-c').getBoundingClientRect().height")
        p.clock.run_for(1000); tap(p, 0, 'p'); p.clock.run_for(38 * 60000); tap(p, 0); tap(p, 2, 'p')
        h1 = p.evaluate("() => document.querySelector('.hwk-c').getBoundingClientRect().height")
        g.append(p.evaluate(GEO)); con += p.evaluate(CON)
        shot(p, 'doing_%d%s' % (w, '_dk' if dark else ''))
        tap(p, 1); p.clock.run_for(16 * 60000); tap(p, 2)
        g.append(p.evaluate(GEO)); con += p.evaluate(CON)
        shot(p, 'done_%d%s' % (w, '_dk' if dark else ''))
        ok('%s 세 상태 · 가로 넘침 0 · 누르는 자리 44 이상 · 겹침 0' % tag, all(x['sw'] <= x['W'] and not x['small'] and not x['cut'] and not x['hit'] for x in g), g)
        one = p.evaluate("() => [...document.querySelectorAll('.hwk-r')].filter(r => r.querySelector('span').getBoundingClientRect().height < 30).map(r => r.getBoundingClientRect().height)")
        ok('%s 한 줄 과제 = 눌러도 줄 높이 56 그대로' % tag, len(one) > 0 and set(one) == {56}, [one, h0, h1])
        ok('%s 시각은 늘 한 줄' % tag, p.evaluate("() => [...document.querySelectorAll('.hwk-r small')].every(x => x.hidden || x.getBoundingClientRect().height < 20)"))
        ok('%s 글 대비 4.5 이상' % tag, not con, con)
        setlines(p, LONG)
        tap(p, 0, 'p')
        hh = [p.evaluate("() => document.querySelector('.hwk-r').getBoundingClientRect().height")]
        tap(p, 0); hh.append(p.evaluate("() => document.querySelector('.hwk-r').getBoundingClientRect().height"))
        tap(p, 1)
        a = p.evaluate(GEO)
        shot(p, 'long_%d%s' % (w, '_dk' if dark else ''))
        ok('%s 긴 글 · 긴 주소 = 잘림 · 넘침 0 · 진행 중 → 완료에 줄 나눔 그대로' % tag, a['sw'] <= a['W'] and not a['cut'] and not a['hit'] and hh[0] == hh[1], [a, hh])
        setlines(p, ['%d. 과제 %d번 풀고 채점하기' % (i + 1, i + 1) for i in range(15)])
        ok('%s 15줄 = 12줄까지' % tag, len(st(p)) == 12)
        if w in (390, 320):
            shot(p, 'twelve_%d%s' % (w, '_dk' if dark else ''))
        clean(p, tag); c.close()
    # 큰 글씨(글자만 1.3 · 1.6 배)
    for k in (1.3, 1.6):
        c, p = home(br, url, w=360, fonts=True); opn(p, 900)
        setlines(p, LONG)
        tap(p, 0, 'p'); tap(p, 1)
        p.evaluate(r"(k) => document.querySelectorAll('.hwk,.hwk *').forEach(e => { e.__f = [parseFloat(getComputedStyle(e).fontSize) * k, parseFloat(getComputedStyle(e).lineHeight) * k]; }) || document.querySelectorAll('.hwk *').forEach(e => { e.style.fontSize = e.__f[0] + 'px'; e.style.lineHeight = e.__f[1] + 'px'; })", k)
        p.wait_for_timeout(200)
        a = p.evaluate(GEO)
        ok('큰 글씨 %s배 · 360 = 잘림 · 넘침 · 겹침 0' % k, a['sw'] <= a['W'] and not a['cut'] and not a['hit'], a)
        shot(p, 'big_%s' % k)
        c.close()
    # 키보드 · 초점 · 화면 읽기
    c, p = home(br, url, w=390, mob=False); opn(p)
    p.focus('.jr-days button[aria-pressed="true"]')
    for _ in range(12):
        p.keyboard.press('Tab')
        if p.evaluate("() => document.activeElement.getAttribute('data-act')") == 'hkc':
            break
    ok('Tab 으로 동그라미에 옴', p.evaluate("() => document.activeElement.getAttribute('data-hk')") == '0')
    ok('초점 테가 보임', p.evaluate("() => getComputedStyle(document.activeElement.querySelector('b')).outlineStyle") == 'solid')
    p.keyboard.press('Space'); p.wait_for_timeout(700)
    a = p.evaluate("() => { const e = document.activeElement; return [e.getAttribute('role'), e.getAttribute('aria-checked'), e.getAttribute('aria-label'), e.getAttribute('data-hk')]; }")
    ok('스페이스 = 완료 · 초점 그대로 · role checkbox · 이름 = 과제 글만(상태는 aria-checked)', a == ['checkbox', 'true', '문법 4단원 1~20번 풀기', '0'], a)
    p.keyboard.press('Tab')
    ok('완료한 줄의 오른쪽 단추는 건너뜀', p.evaluate("() => [document.activeElement.getAttribute('data-act'), document.activeElement.getAttribute('data-hk')]") == ['hkc', '1'])
    p.keyboard.press('Tab'); p.keyboard.press('Enter'); p.wait_for_timeout(700)
    a = p.evaluate("() => { const e = document.activeElement; return [e.getAttribute('data-act'), e.getAttribute('aria-label'), e.textContent]; }")
    ok('«시작»에서 Enter = 진행 중 · 초점 그대로', a == ['hkg', '단어 13일차 외우기 · 진행 중 · 누르면 처음으로', '진행 중'], a)
    p.evaluate("() => { window.scrollTo(0, 40); const r = LecMock.jnRows().find(x => x.kind === 'd'); LecMock.jnTouch({kind: 'd', dk: r.dk}, {body: {comment: '고친 한마디'}}); window.__jnFeed(); }")
    p.wait_for_timeout(900)
    a = p.evaluate("() => [document.activeElement.getAttribute('data-act'), document.activeElement.getAttribute('data-hk'), scrollY, document.querySelector('.jr-card').textContent.indexOf('고친 한마디') > 0]")
    ok('일지가 고쳐져 화면이 다시 그려져도 초점 · 스크롤 · 표시 그대로', a == ['hkg', '1', 40, True] and v(p) == [2, 1, 0], [a, v(p)])
    ok('제목 차례 h1 → h2 · 칸 이름', p.evaluate("() => document.querySelector('.hwk section').getAttribute('aria-label') + document.querySelector('.hwk-h').tagName") == '다음 수업 과제H2')
    clean(p, '키보드'); c.close()
    # 쉬는 단추(답 기다림) = 잠깐 뒤 흐림 · 짧은 기다림은 그대로 · 밝게 · 먹빛 · 움직임 줄임
    for tag, kw in (('밝게', {}), ('먹빛', {'dark': True}), ('움직임 줄임', {'reduce': True})):
        c, p = home(br, url, **kw)
        p.evaluate("() => { localStorage.setItem('lec-hk0', JSON.stringify({z: 1, on: true, h: 'x', t: Date.now(), r: []})); window.__lecSlow = {lec_hk_me: 1800}; }")
        p.click('[data-act="jr"]'); p.wait_for_selector('.hwk button:disabled')
        a = [p.evaluate(OPA)]; p.wait_for_timeout(800); a.append(p.evaluate(OPA))
        cr = p.evaluate(DIM)
        if tag != '움직임 줄임':
            shot(p, 'wait_390%s' % ('_dk' if kw else ''))
        p.wait_for_timeout(1800); a.append(p.evaluate(OPA))
        ok('%s · 답 기다림 = 처음엔 그대로 → 0.6 → 켜지면 1' % tag, len(a[0]) == 6 and min(a[0]) > .95 and set(a[1]) == {.6} and set(a[2]) == {1}, a)
        ok('%s · 흐릴 때 글 대비 3.0 이상' % tag, cr >= 3.0, cr)
        clean(p, '흐림 ' + tag); c.close()
    c, p = home(br, url)
    p.evaluate("() => { localStorage.setItem('lec-hk0', JSON.stringify({z: 1, on: true, h: 'x', t: Date.now(), r: []})); window.__lecSlow = {lec_hk_me: 150}; window.__mn = 1; window.__dis = 0; (function f() { document.querySelectorAll('.hwk button').forEach(b => { if (b.disabled) window.__dis += 1; window.__mn = Math.min(window.__mn, +getComputedStyle(b).opacity); }); requestAnimationFrame(f); })(); }")
    opn(p, 900)
    ok('답이 0.15초에 오면 한 순간도 안 흐려짐', p.evaluate('() => window.__dis') > 0 and p.evaluate('() => window.__mn') == 1, p.evaluate('() => [window.__dis, window.__mn]'))
    c.close()
    c, p = home(br, url, reduce=True)
    p.evaluate("() => { window.__lecSlow = {lec_hk_me: 1200}; window.__an = 0; const f = Element.prototype.animate; Element.prototype.animate = function () { window.__an += 1; return f.apply(this, arguments); }; }")
    opn(p, 2200)
    ok('움직임 줄임 = 끼울 때 · 누를 때 움직임 0', len(st(p)) == 3 and p.evaluate('() => window.__an') == 0 and p.evaluate("() => getComputedStyle(document.querySelector('.hwk-o b')).transitionDuration") in ('0s', '0s, 0s, 0s'), p.evaluate("() => [window.__an, getComputedStyle(document.querySelector('.hwk-o b')).transitionDuration]"))
    c.close()


# ---------------------------------------------------------------- d
def pv(br, url, q, w=390, setq=''):
    c, p = ctx(br, w=w, mob=False, fonts=False)
    p.goto(url + 'class.html?demo=1&fake=1', wait_until='load'); p.wait_for_timeout(900)
    lid = p.evaluate("() => { const d = LecMock.db(); return (d.lecture.find(x => !x.hidden) || d.lecture[0]).id; }")
    p.evaluate("() => { window.__ls = JSON.stringify(localStorage); }")
    p.goto(url + 'class.html?preview=' + lid + '&demo=1&fake=1&t=1&' + q, wait_until='load')
    fr = None
    for _ in range(80):
        f = [x for x in p.frames if 'in=1' in x.url]
        if f:
            fr = f[0]; break
        p.wait_for_timeout(200)
    fr.wait_for_function("() => document.querySelector('#app') && document.querySelector('#app').children.length > 0 && window.__lecPvIn")
    p.wait_for_timeout(1200)
    fr.evaluate("() => { window.__seen = 0; new MutationObserver(() => { if (document.querySelector('.hwk')) window.__seen += 1; }).observe(document.getElementById('app'), {childList: true, subtree: true}); location.replace('#j'); }")
    fr.wait_for_selector('.jr-rep .jr-card'); p.wait_for_timeout(700)
    return c, p, fr


def part_d(br, url, o):
    c, p, fr = pv(br, url, 'hk=1')
    s = fr.evaluate(ST)
    ok('미리 보기 · 켜짐 = 예시 일지의 과제 칸', [x[0] for x in s] == ['문법 4단원 1~20번 풀기', '단어 13일차 외우기', '워크북 08번 쓰기 칸 채우기'], s)
    ok('바깥이 선생님 함수로 켜짐만 한 번 물음', len([x for x in p.evaluate('() => LecMock.hkCalls()') if x['fn'] == 'cls']) == 1, p.evaluate('() => LecMock.hkCalls()'))
    fr.click('.hwk-p[data-hk="0"]'); p.wait_for_timeout(700); fr.click('.hwk-o[data-hk="1"]'); p.wait_for_timeout(300)
    a = [x[1] for x in fr.evaluate(ST)]
    ok('미리 보기에서 누름 = 이 화면에서만 바뀜 · «미리 보기라 올리지 않았어요»', a == [1, 2, 0] and fr.evaluate("() => (document.getElementById('pvToast') || {}).textContent") == '미리 보기라 올리지 않았어요', a)
    n = [x['fn'] for x in p.evaluate('() => LecMock.hkCalls()') + fr.evaluate('() => (window.LecMock ? LecMock.hkCalls() : [])')]
    ok('미리 보기에서 보낸 것 0 · 기기 저장 0', n == ['cls'] and p.evaluate("() => localStorage.getItem('lec-hk0')") is None and not p.evaluate("() => Object.keys(localStorage).filter(k => /^lec-(hk|feed|key)/.test(k)).length"), n)
    if o.shots:
        p.screenshot(path=os.path.join(o.shots, 'preview_390.png'))
    clean(p, 'd1'); c.close()
    for q in ('', 'nohk=1'):
        c, p, fr = pv(br, url, q)
        ok('미리 보기 · %s = 칸 없음(한 순간도)' % ('꺼짐' if not q else '404'), fr.query_selector('.hwk') is None and fr.evaluate('() => window.__seen') == 0)
        clean(p, 'd ' + (q or '꺼짐')); c.close()

    # 알림(0006)
    ID = '00000000-0006-4000-8000-000000000001'
    c, p = home(br, url, pre="() => { const f = navigator.serviceWorker; }")
    p.evaluate("() => { const r = LecMock.jnRows(); LecMock.jnAdd({kind: 'm', dk: '2026-12'}); }")
    p.evaluate("(id) => { const e = new MessageEvent('message', {data: {type: 'lec-open', ids: [id]}}); navigator.serviceWorker.dispatchEvent(e); }", ID)
    p.wait_for_timeout(1600)
    ok('앱이 열려 있을 때 과제 알림 = 성장일지 일간(더 새 월간이 있어도) · 과제 칸', p.evaluate('() => location.hash') == '#j' and len(st(p)) == 3 and p.get_attribute('[data-k="d"]', 'aria-pressed') == 'true', [p.evaluate('() => location.hash'), p.evaluate("() => document.querySelector('.jr-seg').textContent")])
    p.click('[data-act="list"]'); p.wait_for_timeout(500)
    p.evaluate("(id) => navigator.serviceWorker.dispatchEvent(new MessageEvent('message', {data: {type: 'lec-open', ids: [id]}}))", ID.replace('0006', '0001'))
    p.wait_for_timeout(1600)
    ok('일지 알림(0001)은 예전 그대로 = 가장 새 일지(월간)', p.get_attribute('[data-k="m"]', 'aria-pressed') == 'true')
    clean(p, 'd2'); c.close()
    c, p = home(br, url)
    p.goto(url + 'class.html?demo=1&fake=1&t=1&jn=1&hk=1&n=1#v=' + ID, wait_until='load')
    p.wait_for_selector('.hwk'); p.wait_for_timeout(600)
    ok('앱이 꺼져 있을 때 과제 알림 = 성장일지 + 과제 칸 · «뒤로» = 목록', p.evaluate('() => location.hash') == '#j' and len(st(p)) == 3)
    p.click('[data-act="list"]'); p.wait_for_timeout(700)
    ok('«‹ 목록» = 첫 화면', p.query_selector('.jr-rep') is None and p.query_selector('[data-act="jr"]') is not None)
    # 다음 수업이 내일인 반의 날을 엶
    p.evaluate("() => { const r = LecMock.jnRows(); const x = r.find(a => a.cls === 'c-jx2'); LecMock.jnTouch({kind: 'd', dk: x.dk, cls: 'c-jx2'}, {body: {wk: {nD: '12.21(월)', nT: '17:00'}}}); }")
    p.evaluate("(id) => navigator.serviceWorker.dispatchEvent(new MessageEvent('message', {data: {type: 'lec-open', ids: [id]}}))", ID)
    p.wait_for_timeout(1600)
    ok('반마다 최근 날이 다르면 = 내일 수업인 반의 날', p.evaluate("() => (document.querySelector('.hwk-h') || {}).textContent") == '과제토요 특강반 · 12.21(월) 17:00까지', p.evaluate("() => (document.querySelector('.hwk-h') || {}).textContent"))
    p.evaluate("() => { location.hash = '#rec'; }"); p.wait_for_timeout(600)
    ok('기록 안내 «기록하는 것»에 과제 시간', '과제를 시작·완료로 누른 시간' in p.inner_text('.cis li >> nth=0'), p.inner_text('.cis li >> nth=0'))
    clean(p, 'd3'); c.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--part', default='a,b,c,d')
    ap.add_argument('--base', default='')
    ap.add_argument('--shots', default='')
    ap.add_argument('--vec', default=os.path.join(os.path.dirname(REPO), 'vectors.json'))
    o = ap.parse_args()
    if o.shots:
        os.makedirs(o.shots, exist_ok=True)
    s, url = serve(REPO)
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        for k in o.part.split(','):
            try:
                {'a': part_a, 'b': part_b, 'c': part_c, 'd': part_d}[k](br, url, o)
            except Exception:
                ok('묶음 %s 끝까지' % k, False, traceback.format_exc()[-2500:])
        br.close()
    bad = [n for t, n in R if not t]
    print('합계 %d · 통과 %d · 실패 %d' % (len(R), len(R) - len(bad), len(bad)))
    for n in bad:
        print('  실패 ' + n)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
