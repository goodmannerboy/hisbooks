# -*- coding: utf-8 -*-
"""HK1(12-20) 학생 앱 «과제 칸» 시험 — 연습 서버 class-mock.js 만 · 운영 DB 0 · 헤드리스 Chromium
Usage:
  py -3 _check/class_hk1_e2e.py [--engine chromium|webkit] [--part a,b,c,d,e,f,g,h] [--base <손대기 전 사본 뿌리>] [--shots <폴더>] [--vec <vectors.json>]

a 규칙 벡터 · 누름(세 상태 · 되돌림 · 두 번 누름 · 늦은 답 중 여러 번 · 실패 · 답만 잃음 · old · line · off · 404)
b 그리는 때(꺼짐 · 404 = 바탕과 DOM 같음 · 보관 · 첫 화면에서 안 부름 · 늦게 끼움 · 스크롤 · 자녀 바꾸기 · 나가기 · 두 반 · 옛 날 · 월간)
c 폭 · 먹빛 · 큰 글씨 · 긴 글 · 12줄 · 누르는 자리 · 대비 · 키보드 · 초점 · 움직임 줄임
e 첫 화면 일지 카드의 과제(12-21 «한 집») · f 새 리포트 점 · 빈 상자 · 크게 보기 두 자리 · 다시 해 보기
g 새 모양(HK2 12-23 펼친 줄 하나 · 큰 단추 · 이어 누름) · h 첫 화면 한 줄(HK2)
d 미리 보기(켜짐 · 꺼짐 · 404 = 안 보냄) · 알림으로 열기(0006) · 기록 안내 글
"""
import argparse, functools, http.server, json, os, socketserver, sys, threading, traceback

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from playwright.sync_api import sync_playwright   # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import class_jn_delta_check as D   # noqa: E402  (영상 없는 반 학생 «나빈칸»을 더한 흉내 자료)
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
    n = int(os.environ.get('HIS_CLASS_PORT') or 0)   # 12-21 «한 집»: 나눠 돌릴 때 쓸 포트 자리(없으면 아무 포트)
    if n:
        os.environ['HIS_CLASS_PORT'] = str(n + 1)
    s = S(('127.0.0.1', n), functools.partial(Q, directory=root))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s, 'http://127.0.0.1:%d/' % s.server_address[1]


def ctx(br, w=390, h=844, dark=False, reduce=False, mob=None, fonts=False, dsf=2):
    mob = w < 700 if mob is None else mob
    c = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=dsf, has_touch=mob, is_mobile=mob, locale='ko-KR', timezone_id='America/New_York',
                       color_scheme='dark' if dark else 'light', reduced_motion='reduce' if reduce else 'no-preference', service_workers='block')
    if dark: c.add_init_script("try { localStorage.setItem('lec-scheme', '\"dark\"'); } catch (e) {}")   # 어둡게 = 앱에서 고른 폰만(12-30 · 기본은 늘 밝게)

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


# HK2(12-23) 새 모양: [글, 상태, 둘째 줄, 펼친 줄의 큰 단추 글(접힘 = '')]
ST = r'''() => [...document.querySelectorAll('.hwk-r')].map(r => { const o = r.querySelector('.hwk-o'), p = r.querySelector('.hwk-p'), s = r.querySelector('small');
  return [r.querySelector('.hwk-t span').textContent, o.getAttribute('aria-checked') === 'true' ? 2 : p.textContent === '완료' ? 1 : 0, s.hidden ? '' : s.textContent, getComputedStyle(p).visibility === 'hidden' ? '' : p.textContent]; })'''
OP = "() => [...document.querySelectorAll('.hwk-r')].map((r, i) => r.classList.contains('c') ? i : -1).filter(i => i >= 0)"   # 펼친 줄 번호들
YS = "() => [...document.querySelectorAll('.hwk-r')].map(r => Math.round(r.getBoundingClientRect().top * 100) / 100)"


def st(p):
    return p.evaluate(ST)


def v(p):
    return [x[1] for x in st(p)]


def calls(p, fn='tap', clear=False):
    return [x for x in p.evaluate('(c) => LecMock.hkCalls(c)', clear) if x['fn'] == fn]


def tap(p, i, k='o', wait=750):
    """k: o 동그라미 · t 글(펼치기) · p 큰 단추(접힌 줄이면 먼저 펼침) · x 취소"""
    if k == 'p' and p.evaluate(OP) != [i]:
        p.click('.hwk-t[data-hk="%d"]' % i)
        p.wait_for_timeout(650)
    if k in 'px':   # 줄이 자리를 옮기는 중에 누르면 Playwright 가 스스로 화면을 굴림 → 멈춘 뒤에 누름
        p.wait_for_function("() => document.querySelector('.hwk').getAnimations({subtree: true}).every(a => a.playState !== 'running')")
    p.click('.hwk-%s[data-hk="%d"]' % (k, i))
    if wait:
        p.wait_for_timeout(wait)


OPA = "() => [...document.querySelectorAll('.hwk button.hwk-o')].map(b => Math.round(getComputedStyle(b).opacity * 100) / 100)"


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
    ok('첫 화면 = 읽기 한 번뿐(누름 0)', [x['fn'] for x in p.evaluate('() => LecMock.hkCalls()')] == ['me'], p.evaluate('() => LecMock.hkCalls()'))   # 12-21 «한 집»: 첫 화면 카드가 과제를 알아야 해서 앱을 연 뒤 한 번 부름(옛 기대 = 0)
    opn(p)
    s = st(p)
    ok('처음 세 줄 · 글(번호 뗌) · 모두 처음 · 첫 줄만 펼침 «시작»', [x[0] for x in s] == ['문법 4단원 1~20번 풀기', '단어 13일차 외우기', '워크북 08번 쓰기 칸 채우기'] and [x[1:] for x in s] == [[0, '선생님께도 보여요', '시작'], [0, '', ''], [0, '', '']], s)   # HK2: 맨 앞 줄만 펼침
    ok('열 때 읽기 한 번(첫 화면 몫 하나 + 이번 하나)', len(calls(p, 'me')) == 2, calls(p, 'me'))
    ok('제목 «12.22(화) 18:00까지»', p.inner_text('.hwk-h') == '과제12.22(화) 18:00까지' or p.text_content('.hwk-h') == '과제12.22(화) 18:00까지', p.text_content('.hwk-h'))
    ok('아무 줄도 안 눌렀을 때 «선생님께도 보여요»', p.text_content('.hwk-r.c small') == '선생님께도 보여요' and not p.is_visible('.hwk-e'))
    ok('자리 = 날 알약 바로 아래 · 리포트 바로 앞', p.evaluate("() => { const e = document.querySelector('.hwk'); return e.previousElementSibling.className + '|' + e.nextElementSibling.className; }") == 'jr-days|jr-rep')
    # 리포트가 다시 그려지지 않음(같은 노드) · 스크롤 그대로
    p.evaluate("() => { window.__c0 = document.querySelector('.jr-rep .jr-card'); window.__r0 = document.querySelector('.hwk-r'); window.scrollTo(0, 60); }")
    p.evaluate("() => { window.__t = []; const b = document.querySelector('.hwk-p[data-hk=\"0\"]'); b.click(); window.__t.push(document.querySelector('.hwk-r small').textContent, b.textContent); }")
    ok('시작 누름 = 그 자리에서 바로 «진행 중» · 서울 시각(폰 시간대와 상관없음)', p.evaluate('() => window.__t') == ['진행 중 · 12.20 20:10 시작', '완료'], p.evaluate('() => window.__t'))
    p.wait_for_timeout(700)
    ok('시작한 줄 = 그대로 펼쳐져 있음 · 불이 줄 전체에 · 취소가 보임', p.evaluate(OP) == [0] and p.evaluate("() => { const l = document.querySelector('.hwk-r.c .hwk-l'), s = getComputedStyle(l); return s.opacity === '1' && !/calc|58px/.test(s.clipPath) && getComputedStyle(document.querySelector('.hwk-r.c .hwk-x')).visibility === 'visible'; }"))   # HK2
    p.clock.run_for(48 * 60000)
    tap(p, 0, wait=1100)
    ok('완료 = «12.20 20:10 – 20:58» · 접히고 다음 줄이 펼쳐짐', st(p)[0][1:3] == [2, '12.20 20:10 – 20:58'] and st(p)[0][3] == '' and p.evaluate(OP) == [1], st(p))
    tap(p, 0)
    ok('완료를 다시 누름 = 진행 중(시작 시각 그대로)', st(p)[0][1:] == [1, '진행 중 · 12.20 20:10 시작', '완료'] and p.evaluate(OP) == [0], st(p)[0])
    tap(p, 0, 'x')
    ok('취소 = 처음으로 · 그 줄은 펼친 채', st(p)[0][1:] == [0, '선생님께도 보여요', '시작'], st(p)[0])
    tap(p, 1)
    ok('바로 완료 = «12.20 20:58 완료»', st(p)[1][1:3] == [2, '12.20 20:58 완료'], st(p)[1])
    ok('여기까지 스크롤 그대로', p.evaluate('() => scrollY') == 60, p.evaluate('() => scrollY'))
    tap(p, 1)
    ok('바로 완료를 다시 누름 = 처음으로', v(p) == [0, 0, 0] and p.evaluate('() => LecMock.hkRows().length') == 0, st(p))
    ok('누른 차례대로 보냄', [x['v'] for x in calls(p)] == [1, 2, 1, 0, 2, 0], [x['v'] for x in calls(p)])
    ok('리포트 · 줄 노드 그대로(다시 안 그림)', p.evaluate("() => window.__c0 === document.querySelector('.jr-rep .jr-card') && window.__r0 === document.querySelector('.hwk-r')"))   # HK2: 되돌린 줄이 펼쳐지면 그 줄이 눈앞에서 안 움직이게 스크롤로 맞춤
    # 날을 넘김
    p.evaluate('() => LecMock.hkCalls(true)')
    tap(p, 2, 'p')
    p.clock.run_for(23 * 3600000)
    tap(p, 2)
    ok('날이 다르면 둘 다 날짜 «12.20 … – 12.21 …»', st(p)[2][2] == '12.20 20:58 – 12.21 19:58', st(p)[2])
    tap(p, 2); tap(p, 2, 'x')
    if p.evaluate('() => new Date().getSeconds()') > 50:
        p.clock.run_for(15000)
    tap(p, 1, 'p'); a = st(p)[1][2]; tap(p, 1)
    ok('시작과 완료가 같은 분 = «12.21 19:5x 완료»(같은 시각을 두 번 안 씀)', a.endswith(' 시작') and st(p)[1][1:3] == [2, a.replace('진행 중 · ', '').replace('시작', '완료')] and p.evaluate('() => LecMock.hkRows().filter(x => x.s && x.e).length') == 1, [a, st(p)[1]])
    tap(p, 1); tap(p, 1, 'x')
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
    tap(p, 0); tap(p, 0, 'x'); tap(p, 1)
    # 실패
    p.evaluate("() => { LecMock.hkCalls(true); LecMock.hkNext(['net']); }")
    p.click('.hwk-o[data-hk="0"]')
    a = v(p)
    p.wait_for_timeout(500)
    ok('실패 = 먼저 바뀌었다가 되돌림 + 한 줄', a[0] == 2 and v(p) == [0, 0, 0] and toast(p) == '저장하지 못했어요. 다시 눌러 주세요', [a, v(p), toast(p)])
    p.wait_for_timeout(300); tap(p, 0)
    ok('다시 누르면 됨', v(p)[0] == 2 and p.evaluate('() => LecMock.hkRows().length') == 1)
    p.evaluate("() => LecMock.hkNext(['net'])"); tap(p, 0)
    ok('완료에서 실패 = 완료로 되돌림(시각 그대로)', st(p)[0][1] == 2 and '완료' in st(p)[0][2] and p.evaluate(OP) == [1], [st(p), p.evaluate(OP)])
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
    ok("'line' · 새로 못 읽음 = 그 줄만 흐리고 쉼 · 처음 모양 · 다른 줄은 살아 있음", toast(p) == '과제가 바뀌었어요' and v(p) == [0, 0, 0] and a == [.6, 1, 1] and p.evaluate('() => window.__fn') == 1, [toast(p), a, p.evaluate('() => window.__fn')])
    p.evaluate("() => { document.querySelector('.hwk-o').click(); document.getElementById('alToast').textContent = ''; }")
    p.click('[data-act="list"]'); p.wait_for_timeout(500); opn(p, 1000)
    p.evaluate("() => document.querySelector('.hwk-o').click()"); p.wait_for_timeout(500)
    ok('다시 열어도 그 줄은 쉼 · 보낸 것 한 번뿐 · 목록은 한 번 더 물음', p.evaluate(OPA) == [.6, 1, 1] and len(calls(p)) == 1 and toast(p) == '' and p.evaluate('() => window.__fn') == 2, [p.evaluate(OPA), calls(p), p.evaluate('() => window.__fn')])
    tap(p, 1); ok('다른 줄은 그대로 저장됨', v(p) == [0, 2, 0], st(p))
    p.evaluate('() => { Lec.feedMe = window.__f0; }')
    p.click('[data-act="list"]'); p.wait_for_timeout(500); opn(p, 1200)
    ok('목록을 받으면 고친 과제 · 앞서 누른 줄의 표시 그대로 · 모두 살아 있음', [x[:2] for x in st(p)] == [['문법 5단원 풀기', 0], ['단어 13일차 외우기', 2]] and set(p.evaluate(OPA)) == {1}, st(p))
    # 새로 읽었는데도 서버가 같은 줄을 모른다고 함(글은 그대로) = 한 번만 알리고 쉼
    p.evaluate("() => { LecMock.hkCalls(true); LecMock.hkNext(['line']); window.__jnFeed(); }"); p.wait_for_timeout(500)
    tap(p, 0, wait=1300); p.evaluate("() => document.querySelector('.hwk-o').click()"); p.wait_for_timeout(500)
    ok('새로 읽어도 같은 줄 = 한 번만 보내고 쉼', len(calls(p)) == 1 and p.evaluate(OPA) == [.6, 1], [calls(p), p.evaluate(OPA)])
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
        import tempfile, shutil
        bt = tempfile.mkdtemp(prefix='hk1_base_')   # 12-21 «한 집»: 바탕을 옮겨 일부러 바꾼 겉모양(CSS 덩어리)만 입힘 · DOM 은 «.top.jr-top»(PC «‹ 목록» 맞춤 이름)만 바탕 꼴로 읽음
        D.copy_top(o.base, bt); D.onehouse_css(bt)
        sb, ub = serve(bt)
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
            a = [x.replace('class="top jr-top"', 'class="top"') for x in a]
            doms[tag] = (a, p.evaluate('() => window.__seen'))
            p.click('[data-k="d"]'); p.wait_for_timeout(500)
            doms[tag + ' 그림'] = p.screenshot(full_page=True)
            clean(p, 'b ' + tag); c.close()
        for tag in ('꺼짐', '404', '옛 SQL 아님 · 꺼짐 두 번째'):
            ok('%s = 첫 화면 · 일간 · 지난 날 · 월간 · 성적 DOM 이 바탕과 글자까지 같음 · 칸이 한 번도 안 나타남' % tag, doms[tag][0] == doms['바탕'][0] and doms[tag][1] == 0,
               [i for i in range(5) if doms[tag][0][i] != doms['바탕'][0][i]])
            ok('%s = 리포트 그림도 바탕과 픽셀까지 같음' % tag, doms[tag + ' 그림'] == doms['바탕 그림'])
        sb.shutdown(); shutil.rmtree(bt, ignore_errors=True)
    else:
        print('  (--base 없음 = 바탕 대조 건너뜀)')

    # 처음 여는 폰 · 느린 답 = 답 뒤에 한 번 끼움
    c, p = home(br, url, pre="() => { window.__lecSlow = {lec_hk_me: 3200}; }")   # 12-21 «한 집»: 첫 화면이 먼저 읽으니 들어오기 전부터 늦춤
    opn(p, 300)
    y0 = p.evaluate("() => document.querySelector('.jr-rep').getBoundingClientRect().top")
    ok('처음(켜짐을 모름) · 답 전 = 칸 없음', p.query_selector('.hwk') is None)
    p.wait_for_selector('.hwk', timeout=6000); p.wait_for_timeout(600)
    y1 = p.evaluate("() => document.querySelector('.jr-rep').getBoundingClientRect().top")
    ok('답 뒤 끼워짐 · 단추 살아 있음', len(st(p)) == 3 and not p.evaluate("() => document.querySelector('.hwk button').disabled") and y1 > y0, [y0, y1])
    tap(p, 0); tap(p, 1, 'p')
    k = p.evaluate("() => JSON.parse(localStorage.getItem('lec-hk0'))")
    ok('보관 = 열쇠 지문 · 켜짐 · 누른 두 줄(열쇠 글 없음)', k and k['on'] is True and len(k['r']) == 2 and p.evaluate("() => JSON.parse(localStorage.getItem('lec-key'))") not in json.dumps(k), k)
    # 다시 켬 = 보관으로 바로
    p.click('[data-act="list"]'); p.wait_for_timeout(500); p.evaluate('() => LecMock.hkCalls(true)')
    p.reload(wait_until='load'); p.wait_for_timeout(1800)
    ok('60초 안에 다시 켠 첫 화면 = 읽기 0(보관을 씀)', not calls(p, 'me'))   # 12-21 «한 집»: 60초가 지났으면 한 번(묶음 e)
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
    p.click('.top [data-act="me"]'); p.wait_for_timeout(600); p.click('[data-act="logout"]'); p.wait_for_timeout(450); p.click('[data-act="logout"]'); p.wait_for_timeout(400)
    ok('나가기 = 보관 지움', p.evaluate("() => localStorage.getItem('lec-hk0')") is None)
    clean(p, 'b2'); c.close()

    # 늦게 끼울 때 이미 아래를 보던 중 = 보던 자리 그대로
    c, p = home(br, url, h=560, pre="() => { window.__lecSlow = {lec_hk_me: 3200}; }")   # 낮은 화면 = 리포트 머리가 위로 넘어간 자리 · 12-21 «한 집»: 들어오기 전부터 늦춤
    opn(p, 200)
    p.evaluate("() => window.scrollTo(0, 420)"); p.wait_for_timeout(200)
    y0 = p.evaluate("() => document.querySelector('.jr-rep').getBoundingClientRect().top")
    p.wait_for_selector('.hwk', timeout=6000); p.wait_for_timeout(600)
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
    p.wait_for_timeout(700)
    ok('두 반이어도 펼친 줄은 하나 · «선생님께도 보여요» 한 번만', len(p.evaluate(OP)) == 1 and p.evaluate("() => [...document.querySelectorAll('.hwk-t > small')].filter(e => e.parentNode.tagName === 'BUTTON' && e.textContent === '선생님께도 보여요' && !e.hidden).length") == 1 and p.evaluate("() => document.querySelectorAll('.hwk-e').length") == 1, p.evaluate(OP))
    ok('두 반 = 수 · 띠도 반마다 따로', p.evaluate("() => [...document.querySelectorAll('.hwk-s')].map(s => s.querySelector('.hwk-n').textContent + [...s.querySelectorAll('.hwk-b i')].map(i => i.className || '-').join(''))") == ['1/2d-', '2개--'], p.evaluate("() => [...document.querySelectorAll('.hwk-s')].map(s => s.querySelector('.hwk-n').textContent)"))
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
    # 12-21 «한 집»: 첫 화면이 먼저 읽으니 둘째로 들어가기 전부터 늦추고 봄
    p.evaluate("() => { window.__lecSlow = {lec_hk_me: 3200}; window.__bad = 0; new MutationObserver(() => { if (document.querySelector('.hwk-r.d,.hwk-r.g,.hwk-b .d,.hwk-b .g')) window.__bad += 1; }).observe(document.getElementById('app'), {childList: true, subtree: true, attributes: true}); }")
    login(p, '최새봄', '4567')
    k = p.evaluate("() => JSON.parse(localStorage.getItem('lec-hk0'))")
    ok('둘째 자녀로 바뀌면 앞 자녀 보관이 남지 않음', k is None or not k['r'], k)
    opn(p, 200)
    a = [v(p), p.evaluate("() => { const b = document.querySelector('.hwk button'); return b && b.disabled; }")]
    ok('둘째 자녀 · 답 전 = 일지 글만(단추는 아직 쉼)', a == [[0, 0, 0], True], a)
    p.evaluate("() => document.querySelector('.hwk-o').click()")
    p.wait_for_selector('.hwk button:enabled', timeout=6000); p.wait_for_timeout(400)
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
  document.querySelectorAll('.hwk *:not(.sr)').forEach(e => { const r = e.getBoundingClientRect(); if (r.width && (r.right > W - 12 || r.left < 8)) o.cut.push(e.className || e.tagName); if (e.scrollWidth > e.clientWidth + 2 && !e.closest('.hwk-l,.sr,.cel') && !e.querySelector('small') && getComputedStyle(e).display !== 'inline') o.cut.push('넘침 ' + (e.className || e.tagName)); });
  document.querySelectorAll('.hwk-r').forEach(r => { const q = s => r.querySelector(s).getBoundingClientRect(), t = q('.hwk-t span'), c = q('.hwk-o'), m = q('.hwk-t small'), x = q('.hwk-x'), b = q('.hwk-p'), g = r.classList.contains('g') && r.classList.contains('c') && !r.classList.contains('d'), n = document.createRange(); n.selectNodeContents(r.querySelector('.hwk-t small')); const mr = n.getBoundingClientRect();
    if (t.left < c.right - 1) o.hit.push('동그라미'); if (m.height && m.top < t.bottom - 1) o.hit.push('둘째 줄'); if (g && (x.top < t.bottom - 1 - 14 || mr.right > x.right - 24)) o.hit.push('취소'); if (r.classList.contains('c') && Math.max(t.bottom, m.bottom) > b.top) o.hit.push('큰 단추'); });
  return o; }'''
DIM = r'''() => { const P = s => { const m = s.match(/[\d.]+/g).map(Number); return m.length < 4 ? [...m, 1] : m; }, mix = (t, b, k) => [0, 1, 2].map(i => t[i] * k + b[i] * (1 - k)), L = c => { const f = c.map(x => { x /= 255; return x <= .03928 ? x / 12.92 : Math.pow((x + .055) / 1.055, 2.4); }); return .2126 * f[0] + .7152 * f[1] + .0722 * f[2]; };
  const i = document.querySelector('.hwk-t span'), bg = P(getComputedStyle(document.querySelector('.hwk-c')).backgroundColor), pg = P(getComputedStyle(document.body).backgroundColor), b = mix(bg, pg, bg[3]), t = mix(P(getComputedStyle(i).color), b, +getComputedStyle(i.parentNode).opacity), x = L(t), y = L(b);
  return Math.round((Math.max(x, y) + .05) / (Math.min(x, y) + .05) * 100) / 100; }'''
CON = r'''() => { const P = s => { const m = s.match(/[\d.]+/g).map(Number); return m.length < 4 ? [...m, 1] : m; }, L = c => { const f = c.slice(0, 3).map(x => { x /= 255; return x <= .03928 ? x / 12.92 : Math.pow((x + .055) / 1.055, 2.4); }); return .2126 * f[0] + .7152 * f[1] + .0722 * f[2]; };
  const bg = e => { const st = []; while (e) { const c = P(getComputedStyle(e).backgroundColor); st.push(c); if (c[3] === 1) break; e = e.parentElement; } let b = st.pop() || [255, 255, 255, 1]; while (st.length) { const t = st.pop(); b = [0, 1, 2].map(i => t[i] * t[3] + b[i] * (1 - t[3])).concat(1); } return b; };
  return [...document.querySelectorAll('.hwk-h,.hwk-h small,.hwk-n,.hwk-t span,.hwk-t small,.hwk-x,.hwk-p,.hwk-q,.hwk-e,.hwk-e b')].filter(e => { const l = e.closest('.hwk-l'), r = e.closest('.hwk-r'), g = r && r.classList.contains('c') && r.classList.contains('g'); return !e.closest('.hwk-x') ? (!r || !!l === !!g) : !!l && g; }).filter(e => e.offsetParent && +getComputedStyle(e).opacity > .9 && getComputedStyle(e).visibility !== 'hidden').map(e => { const a = L(P(getComputedStyle(e).color)), b = L(bg(e)); return [e.className || e.tagName, Math.round((Math.max(a, b) + .05) / (Math.min(a, b) + .05) * 100) / 100]; }).filter(x => x[1] < 4.5); }'''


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
        p.clock.run_for(1000); tap(p, 0, 'p'); g.append(p.evaluate(GEO)); con += p.evaluate(CON); p.clock.run_for(38 * 60000); tap(p, 0, wait=1300); tap(p, 2, 'p')
        h1 = p.evaluate("() => document.querySelector('.hwk-c').getBoundingClientRect().height")
        g.append(p.evaluate(GEO)); con += p.evaluate(CON)
        shot(p, 'doing_%d%s' % (w, '_dk' if dark else ''))
        tap(p, 1); p.clock.run_for(16 * 60000); tap(p, 2, wait=1400)
        g.append(p.evaluate(GEO)); con += p.evaluate(CON)
        shot(p, 'done_%d%s' % (w, '_dk' if dark else ''))
        ok('%s 세 상태 · 가로 넘침 0 · 누르는 자리 44 이상 · 겹침 0' % tag, all(x['sw'] <= x['W'] and not x['small'] and not x['cut'] and not x['hit'] for x in g), g)
        one = p.evaluate("() => [...document.querySelectorAll('.hwk-r')].filter(r => r.querySelector('span').getBoundingClientRect().height < 30).map(r => r.getBoundingClientRect().height)")
        ok('%s 한 줄 과제 = 시각이 붙어도 접힌 줄 48 그대로' % tag, len(one) > 0 and set(one) == {48} and h1 == h0, [one, h0, h1])   # HK2: 모두 끝 = 줄은 모두 48 · 펼친 줄 하나인 동안 카드 높이 그대로
        ok('%s 시각은 늘 한 줄' % tag, p.evaluate("() => [...document.querySelectorAll('.hwk-r small')].every(x => x.hidden || x.closest('.c') || x.getBoundingClientRect().height < 20)"))
        ok('%s 글 대비 4.5 이상' % tag, not con, con)
        setlines(p, LONG)
        tap(p, 0, 'p')
        b = p.evaluate(GEO)
        hh = p.evaluate("() => { const r = document.querySelector('.hwk-r'), h = () => r.getBoundingClientRect().height, a = h(); r.querySelector('.hwk-p').click(); return [a, h()]; }")
        p.wait_for_timeout(1300); tap(p, 1); p.wait_for_timeout(500)
        a = p.evaluate(GEO)
        for k in ('cut', 'hit'):
            a[k] += b[k]
        shot(p, 'long_%d%s' % (w, '_dk' if dark else ''))
        ok('%s 긴 글 · 긴 주소 = 잘림 · 넘침 0 · 완료를 누른 그 순간 줄 높이 그대로' % tag, a['sw'] <= a['W'] and not a['cut'] and not a['hit'] and hh[0] == hh[1], [a, hh])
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
    ok('초점 테가 보임', p.evaluate("() => getComputedStyle(document.activeElement.querySelector('svg')).outlineStyle") == 'solid')
    p.keyboard.press('Space'); p.wait_for_timeout(1300)
    a = p.evaluate("() => { const e = document.activeElement; return [e.getAttribute('role'), e.getAttribute('aria-checked'), e.getAttribute('aria-label'), e.getAttribute('data-hk')]; }")
    ok('스페이스 = 완료 · 초점 그대로 · role checkbox · 이름 = 과제 글만(상태는 aria-checked)', a == ['checkbox', 'true', '문법 4단원 1~20번 풀기', '0'], a)
    p.keyboard.press('Tab')
    ok('완료한 줄의 글은 건너뜀', p.evaluate("() => [document.activeElement.getAttribute('data-act'), document.activeElement.getAttribute('data-hk')]") == ['hkc', '1'])
    p.keyboard.press('Tab')
    ok('글 = 단추 · 펼침을 읽어 줌', p.evaluate("() => { const e = document.activeElement; return [e.getAttribute('data-act'), e.getAttribute('aria-expanded'), e.tagName]; }") == ['hkt', 'true', 'BUTTON'])
    p.keyboard.press('Tab'); p.keyboard.press('Enter'); p.wait_for_timeout(700)
    a = p.evaluate("() => { const e = document.activeElement; return [e.getAttribute('data-act'), e.getAttribute('aria-label'), e.textContent]; }")
    ok('«시작»에서 Enter = 진행 중 · 초점 그대로', a == ['hkg', '단어 13일차 외우기 · 완료', '완료'], a)
    p.evaluate("() => { window.scrollTo(0, 40); const r = LecMock.jnRows().find(x => x.kind === 'd'); LecMock.jnTouch({kind: 'd', dk: r.dk}, {body: {comment: '고친 한마디'}}); window.__jnFeed(); }")
    p.wait_for_timeout(900)
    a = p.evaluate("() => [document.activeElement.getAttribute('data-act'), document.activeElement.getAttribute('data-hk'), scrollY, document.querySelector('.jr-card').textContent.indexOf('고친 한마디') > 0]")
    ok('일지가 고쳐져 화면이 다시 그려져도 초점 · 스크롤 · 표시 그대로', a == ['hkg', '1', 40, True] and v(p) == [2, 1, 0], [a, v(p)])
    ok('제목 차례 h1 → h2 · 칸 이름', p.evaluate("() => document.querySelector('.hwk section').getAttribute('aria-label') + document.querySelector('.hwk-h').tagName") == '다음 수업 과제H2')
    clean(p, '키보드'); c.close()
    def warm(slow, **kw):   # 12-21 «한 집»: 켜진 것을 본 폰을 보름 뒤 다시 켬(보관 14일 지남 = «켜진 적 있음»만 남고 줄 표시는 모름) → 답(늦춤)을 기다리는 동안 칸 단추가 쉼
        c, p = home(br, url, **kw)   # 옛 꼴 = 들어온 뒤 다른 열쇠의 보관을 끼움 · 이제는 첫 화면이 그 전에 보관을 읽어 그 길이 없음
        p.clock.run_for(15 * 86400000)
        c.add_init_script('window.__lecSlow = {lec_hk_me: %d};' % slow)
        p.reload(wait_until='load'); p.wait_for_selector('.jrc')
        return c, p
    # 쉬는 단추(답 기다림) = 잠깐 뒤 흐림 · 짧은 기다림은 그대로 · 밝게 · 먹빛 · 움직임 줄임
    for tag, kw in (('밝게', {}), ('먹빛', {'dark': True}), ('움직임 줄임', {'reduce': True})):
        c, p = warm(3600, **kw)
        p.click('[data-act="jr"]'); p.wait_for_selector('.hwk button:disabled')
        a = [p.evaluate(OPA)]; p.wait_for_timeout(800); a.append(p.evaluate(OPA))
        cr = p.evaluate(DIM)
        if tag != '움직임 줄임':
            shot(p, 'wait_390%s' % ('_dk' if kw else ''))
        p.wait_for_selector('.hwk button:enabled', timeout=6000); p.wait_for_timeout(500); a.append(p.evaluate(OPA))
        ok('%s · 답 기다림 = 처음엔 그대로 → 0.6 → 켜지면 1' % tag, len(a[0]) == 3 and min(a[0]) > .95 and set(a[1]) == {.6} and set(a[2]) == {1}, a)
        ok('%s · 흐릴 때 글 대비 3.0 이상' % tag, cr >= 3.0, cr)
        clean(p, '흐림 ' + tag); c.close()
    # 12-21 «한 집»: 다시 켠 폰에서 답이 0.15초 걸림(옛 꼴 = 처음 여는 폰에 보관을 끼워 넣음 · 이제는 첫 화면이 먼저 읽어 그 길이 없음)
    c, p = warm(150)
    p.evaluate("() => { window.__mn = 1; window.__dis = 0; (function f() { document.querySelectorAll('.hwk .hwk-o').forEach(b => { if (b.disabled) window.__dis += 1; window.__mn = Math.min(window.__mn, +getComputedStyle(b).opacity); }); requestAnimationFrame(f); })(); }")
    opn(p, 900)
    ok('답이 0.15초에 오면 한 순간도 안 흐려짐', p.evaluate('() => window.__dis') > 0 and p.evaluate('() => window.__mn') == 1, p.evaluate('() => [window.__dis, window.__mn]'))
    c.close()
    c, p = home(br, url, reduce=True, pre="() => { window.__lecSlow = {lec_hk_me: 3200}; }")   # 12-21 «한 집»: 들어오기 전부터 늦춤
    p.evaluate("() => { window.__an = 0; const f = Element.prototype.animate; Element.prototype.animate = function () { window.__an += 1; return f.apply(this, arguments); }; }")
    opn(p, 200); a = p.query_selector('.hwk') is None
    p.wait_for_selector('.hwk', timeout=6000); tap(p, 0); tap(p, 1); tap(p, 2); tap(p, 2); tap(p, 2, 'p')   # 모두 했어요로 바뀌고 되돌아오는 것까지
    ok('움직임 줄임 = 끼울 때 · 누를 때 움직임 0', a and len(st(p)) == 3 and p.evaluate('() => window.__an') == 0 and p.evaluate("() => getComputedStyle(document.querySelector('.hwk-r.c .hwk-l')).transitionDuration") in ('0s', '0s, 0s, 0s', '1e-05s', '0.00001s'), p.evaluate("() => [window.__an, getComputedStyle(document.querySelector('.hwk-r.c .hwk-l')).transitionDuration]"))
    c.close()


# ---------------------------------------------------------------- e  12-21 «한 집»: 첫 화면 일지 카드가 과제를 앎(카드 높이 · 수 · 띠 · 안 밀림 · hkMe 한 번)
CARD = r'''() => { const c = document.querySelector('.jrc'); if (!c) return null; const q = s => { const e = c.querySelector(s); return e ? e.textContent : null; }, n = c.nextElementSibling;
  return {rd: c.classList.contains('rd'), k: !!c.querySelector('.jrc-k'), n: q('.jrc-kh b'), due: q('.jrc-kh span'), so: !!c.querySelector('.jrc-kh .so,.jrc-s b'), bar: [...c.querySelectorAll('.hwk-b i')].map(i => i.className), p: q('.jrc-pt'), s: q('.jrc-s'), l: q('.jrc-l'),
    h: Math.round(c.getBoundingClientRect().height * 100) / 100, nx: n ? Math.round((n.getBoundingClientRect().top + scrollY) * 100) / 100 : 0, t: c.innerText.replace(/\n/g, ' / ')}; }'''
# 카드가 처음 보인 때부터 화면을 그릴 때마다 카드 높이 · 바로 아래 것의 자리를 적음(한 번이라도 달라지면 = 밀림)
WATCH = r'''() => { window.__w = []; (function f() { const c = document.querySelector('.jrc'); if (c && c.nextElementSibling && window.__won) { const s = c.getBoundingClientRect().height.toFixed(2) + '|' + (c.nextElementSibling.getBoundingClientRect().top + scrollY).toFixed(2); if (window.__w[window.__w.length - 1] !== s) window.__w.push(s); } requestAnimationFrame(f); })(); }'''
FIT = r'''() => { const W = document.documentElement.clientWidth, c = document.querySelector('.jrc'), r = c.getBoundingClientRect(), o = [];
  if (document.documentElement.scrollWidth > W) o.push('쪽 넘침');
  c.querySelectorAll('.jrc-kh,.jrc-kh b,.jrc-kh > span,.hwk-b,.hwk-b i').forEach(e => { const q = e.getBoundingClientRect(); if (q.width <= 0 || q.right > r.right - 4 || q.left < r.left) o.push((e.className || e.tagName) + ' ' + Math.round(q.left) + '~' + Math.round(q.right)); });
  const a = c.querySelector('.jrc-kh b'), b = c.querySelector('.jrc-kh > span'); if (a && b && b.getBoundingClientRect().left < a.getBoundingClientRect().right + 4) o.push('수와 기한이 겹침');
  return o; }'''


def back(p, ms=600):
    p.click('[data-act="list"]'); p.wait_for_selector('.jrc'); p.wait_for_timeout(ms)


def touch(p, body='{}', feed=True):   # 선생님이 최근 일간을 고쳐 올림 = 카드가 다시 «새» 모양
    p.evaluate("(b) => { const r = LecMock.jnRows().find(x => x.kind === 'd'); LecMock.jnTouch({kind: 'd', dk: r.dk}, {body: JSON.parse(b)}); window.__jnFeed(); }", body)
    p.wait_for_timeout(900)


def part_e(br, url, o):
    SLOW = "() => { window.__lecSlow = {lec_hk_me: 6000}; }"
    # 느린 답: 처음 = 지금 글 → 답 = 과제 글 · 카드 높이 · 아래 자리 그대로(다섯 폭 · 먹빛)
    for w, dark in ((320, False), (360, False), (390, False), (390, True), (412, False), (1280, False)):
        tag = '첫 화면 %d%s' % (w, ' 먹빛' if dark else '')
        hh = 264 if w < 360 else 245 if w < 700 else 226   # PC 는 한마디가 두 줄이라 219(과제 글이 없는 판도 같은 219) · 둘 다 GM1 티어 한 줄 65 까지
        c, p = home(br, url, pre=SLOW, w=w, dark=dark, h=844 if w < 700 else 900, fonts=True)
        p.evaluate(WATCH); p.evaluate('() => document.fonts.ready.then(() => { window.__won = true; })')
        a = p.evaluate(CARD)
        ok(tag + ' 답 전 = 지금 글(«다음 수업 …까지» · «외 2개») · 과제 수 · 띠 없음', a and not a['rd'] and not a['k'] and a['l'] == '다음 수업 12.22(화)까지' and not a['bar'] and '외 2개' in a['t'], a)
        p.wait_for_selector('.jrc-k', timeout=15000); p.wait_for_timeout(400)
        b = p.evaluate(CARD)
        ok(tag + ' 답 뒤 = «과제 3개»(0/3 이라 안 씀) · 기한 · 띠 세 조각 모두 빈 것 · 첫 과제 글(번호 뗌)', b['n'] == '과제 3개' and b['due'] in ('12.22(화) 18:00까지',) and b['bar'] == ['', '', ''] and b['p'] == '문법 4단원 1~20번 풀기' and not b['so'], b)
        ok(tag + ' 카드 높이 %d · 답이 와도 안 밀림(그린 모든 순간 한 자리)' % hh, a['h'] == b['h'] == hh and a['nx'] == b['nx'] and p.evaluate('() => window.__w.length') == 1, [a['h'], b['h'], a['nx'], b['nx'], p.evaluate('() => window.__w')])
        ok(tag + ' 수 · 기한 · 띠가 카드 안 · 안 겹침 · 쪽 넘침 0', not p.evaluate(FIT), p.evaluate(FIT))
        ok(tag + ' 과제 표시 읽기 = 한 번', len(calls(p, 'me')) == 1 and not calls(p), p.evaluate('() => LecMock.hkCalls()'))
        clean(p, tag); c.close()

    # 누른 것이 첫 화면에 · 읽은 카드(낮은 것)와 새 카드 · 모두 했어요
    c, p = home(br, url); opn(p)
    hd = lambda: p.evaluate("() => [document.querySelector('.hwk-n').textContent, [...document.querySelectorAll('.hwk-d + .hwk-b i')].map(i => i.className), document.querySelector('.hwk-e').hidden ? (document.querySelector('.hwk-r.c small') || {}).textContent : document.querySelector('.hwk-e').innerText.replace('\\n', ' · '), Math.round(document.querySelector('.jr-rep').getBoundingClientRect().top * 100) / 100]")
    a = hd()
    ok('과제 칸 머리 = «3개» · 띠 · «선생님께도 보여요»', a[:3] == ['3개', ['', '', ''], '선생님께도 보여요'], a)
    tap(p, 0); tap(p, 1, 'p'); b = hd()
    ok('완료 1 · 진행 중 1 = «1/3» · 띠 d g · 리포트 자리 그대로', b[:2] == ['1/3', ['d', 'g', '']] and b[2].startswith('진행 중 · ') and b[3] == a[3], [a, b])
    back(p); x = p.evaluate(CARD)
    ok('읽은 카드 = «과제 1/3 · 12.22(화) 18:00까지» + 띠 · 높이 150', x['rd'] and x['s'] == '과제 1/3 · 12.22(화) 18:00까지' and x['bar'] == ['d', 'g', ''] and x['h'] == 150, x)
    touch(p); x = p.evaluate(CARD)
    ok('새 카드 = «과제 1/3» · 아직 안 끝낸 첫 과제(진행 중인 줄) · 높이 245', not x['rd'] and x['n'] == '과제 1/3' and x['bar'] == ['d', 'g', ''] and x['p'] == '단어 13일차 외우기' and x['h'] == 245, x)
    opn(p); tap(p, 1)
    tap(p, 2, wait=1500); b = hd()
    ok('마지막 하나 = 카드 맨 아래 «과제를 모두 했어요 · 선생님께도 보여요» · «3/3» · 띠 모두 d(한 줄로 이어짐) · 리포트는 캐릭터 자리만큼만 내려감', b[:3] == ['3/3', ['d', 'd', 'd'], '과제를 모두 했어요 · 선생님께도 보여요'] and b[3] == a[3] + 112 and p.evaluate("() => getComputedStyle(document.querySelector('.hwk-s > .hwk-b')).columnGap") == '0px' and p.evaluate(OP) == [], b)   # HK2: 맨 아래 한 줄(.hwk-f) 대신 80 높이 칸
    ok('모두 했어요 칸 = 높이 192 · 끝낸 것을 조용히 읽어 줌(polite)', p.evaluate("() => document.querySelector('.hwk-e').offsetHeight") == 192 and p.get_attribute('.hwk-v', 'aria-live') == 'polite' and p.text_content('.hwk-v') == '워크북 08번 쓰기 칸 채우기 완료 · 3/3', p.text_content('.hwk-v'))
    back(p); x = p.evaluate(CARD)
    ok('읽은 카드 = «과제 3/3 · 모두 했어요» · 띠 모두 d', x['rd'] and x['s'] == '과제 3/3 · 모두 했어요' and x['bar'] == ['d', 'd', 'd'], x)
    touch(p); x = p.evaluate(CARD)
    ok('새 카드 = «과제 3/3» · «모두 했어요» · 높이 245', x['n'] == '과제 3/3' and x['p'] == '모두 했어요' and x['h'] == 245, x)
    opn(p); tap(p, 2); p.wait_for_timeout(500); b = hd()
    ok('되돌리면 «선생님께도 보여요» · «2/3»', b[:3] == ['2/3', ['d', 'd', ''], '선생님께도 보여요'] and b[3] == a[3], b)
    # 느린 누름을 안고 첫 화면으로 → 실패하면 카드 글만 되돌아옴(높이 그대로)
    p.evaluate("() => { window.__lecSlow = {lec_hk_tap: 1500}; LecMock.hkNext(['net']); }"); tap(p, 2, wait=0); back(p, 300)
    x = p.evaluate(CARD); p.wait_for_timeout(2200); y = p.evaluate(CARD)
    ok('보내는 중 첫 화면 = «3/3» → 실패 = 카드 글만 «2/3» · 높이 · 아래 자리 그대로', '과제 3/3' in x['s'] and '과제 2/3' in y['s'] and y['bar'] == ['d', 'd', ''] and x['h'] == y['h'] and x['nx'] == y['nx'], [x, y])
    p.evaluate('() => { window.__lecSlow = null; }')
    # 기한이 내일 · 오늘 · 지남
    p.clock.run_for(5 * 3600000); touch(p); x = p.evaluate(CARD)
    ok('다음 수업이 내일(서울 날짜) = «내일 18:00까지» 진하게', x['due'] == '내일 18:00까지' and x['so'], x)
    opn(p); back(p); x = p.evaluate(CARD)
    ok('읽은 카드도 «과제 2/3 · 내일 18:00까지»', x['s'] == '과제 2/3 · 내일 18:00까지' and x['so'], x)
    p.clock.run_for(24 * 3600000); touch(p); x = p.evaluate(CARD)
    ok('당일 = «오늘 18:00까지»', x['due'] == '오늘 18:00까지' and x['so'], x)
    p.clock.run_for(17 * 3600000); touch(p); x = p.evaluate(CARD)
    ok('기한(18:00)이 지나면 = 지금 글로 · 과제 수 · 띠 없음', not x['k'] and not x['bar'] and x['l'] == '다음 수업 12.22(화)까지', x)
    clean(p, 'e2'); c.close()

    # hkMe = 앱을 연 뒤 한 번
    c, p = home(br, url)
    ok('앱을 연 첫 화면 = 읽기 한 번', len(calls(p, 'me')) == 1)
    for _ in range(2):
        opn(p, 500); back(p)
    ok('일지에 들어갈 때마다 한 번씩(HK1 그대로) · 첫 화면으로 돌아와서는 더 안 부름', len(calls(p, 'me')) == 3, calls(p, 'me'))
    p.evaluate("() => { location.hash = '#rec'; }"); p.wait_for_timeout(500); p.evaluate("() => { location.hash = ''; }"); p.wait_for_selector('.jrc'); p.wait_for_timeout(900)
    touch(p); touch(p)
    ok('다른 화면 · 새 일지 답으로 첫 화면을 다시 그려도 더 안 부름', len(calls(p, 'me')) == 3, calls(p, 'me'))
    p.reload(wait_until='load'); p.wait_for_selector('.jrc-k'); p.wait_for_timeout(1200)
    ok('60초 안에 다시 켬 = 보관으로 바로 «과제 3개» · 읽기 0', not calls(p, 'me'), calls(p, 'me'))
    p.clock.run_for(61000); p.reload(wait_until='load'); p.wait_for_selector('.jrc-k'); p.wait_for_timeout(1200)
    ok('60초가 지나 다시 켬 = 보관으로 바로 그리고 읽기 한 번', len(calls(p, 'me')) == 1 and p.evaluate(CARD)['n'] == '과제 3개', calls(p, 'me'))
    # 다른 폰에서 누른 것 = 첫 화면 읽기로 맞음
    opn(p); tap(p, 0); back(p); p.evaluate("() => { const o = JSON.parse(localStorage.getItem('lec-hk0')); o.r = []; window.__o = o; }")
    p.evaluate("() => { localStorage.setItem('lec-hk0', JSON.stringify(window.__o)); }")
    p.clock.run_for(61000); p.reload(wait_until='load'); p.wait_for_selector('.jrc-x .hwk-b'); p.wait_for_timeout(1200); x = p.evaluate(CARD)
    ok('다른 폰에서 완료한 것(이 폰 보관엔 없음) = 첫 화면 읽기 뒤 «1/3» · 일지를 안 열어도', '1/3' in (x['s'] or x['n']) and x['bar'] == ['d', '', ''], x)
    clean(p, 'e3'); c.close()
    # 답 오는 중에 일지를 열면 그 답을 씀(두 번 안 부름)
    c, p = home(br, url, pre=SLOW); n = len(calls(p, 'me')) ; p.click('[data-act="jr"]'); p.wait_for_selector('.hwk', timeout=15000); p.wait_for_timeout(300)
    ok('첫 화면이 부른 답이 오는 중에 일지를 엶 = 그 답으로 칸을 그림 · 읽기 한 번뿐', len(calls(p, 'me')) == 1 and len(st(p)) == 3, [n, calls(p, 'me')])
    clean(p, 'e4'); c.close()

    # 꺼진 학생 · 없는 서버 · 못 받음 · 과제 없음
    c, p = home(br, url, q='', name='이바다', pin='2345', pre="() => LecMock.hkNames(['김하늘'])"); p.wait_for_timeout(600)
    x = p.evaluate(CARD)
    ok('꺼진 학생(이름에 없음) = 처음 한 번만 물음 · 지금 글 그대로', len(calls(p, 'me')) == 1 and not x['k'] and not x['bar'] and x['l'] is not None, [x, calls(p, 'me')])
    p.clock.run_for(3 * 86400000); p.evaluate("() => { window.__x = 1; }"); p.reload(wait_until='load'); p.wait_for_selector('.jrc'); p.wait_for_timeout(1300)
    ok('꺼진 학생이 다시 켬(사흘 뒤) = 안 부름 · 지금 글 그대로', not calls(p, 'me') and not p.evaluate(CARD)['bar'], calls(p, 'me'))
    clean(p, 'e5'); c.close()
    for tag, q, pre, n in (('함수 없는 서버(404)', 'nohk=1', None, 1), ('읽기 실패', 'hk=1', '() => LecMock.hkMeFail(true)', 1)):
        c, p = home(br, url, q=q, pre=pre); p.wait_for_timeout(600)
        if tag == '읽기 실패':
            opn(p); back(p)
        x = p.evaluate(CARD); me = calls(p, 'me')
        ok('%s = 지금 글 그대로 · 오류 글 없음 · 첫 화면에서 되풀이해 안 부름' % tag, not x['k'] and not x['bar'] and toast(p) == '' and len(me) <= n + (tag == '읽기 실패'), [x, me])
        clean(p, 'e6 ' + tag); c.close()
    none = "() => { const f = Lec.feedMe; Lec.feedMe = (...a) => f(...a).then(r => { ((r && r.j) || []).forEach(x => { if (x.body) x.body.prepLines = []; }); return r; }); }"
    c, p = home(br, url, pre=none); p.wait_for_timeout(600)
    ok('과제가 없는 일지 = 안 부름 · «리포트 보기 ›»', not calls(p, 'me') and not p.evaluate(CARD)['bar'] and '리포트 보기' in p.evaluate(CARD)['t'], [calls(p, 'me'), p.evaluate(CARD)])
    clean(p, 'e7'); c.close()
    # 자녀 바꾸기 = 앞 자녀 수가 안 비침
    c, p = home(br, url, name='이바다', pin='2345'); opn(p); tap(p, 0); tap(p, 1); back(p)
    p.click('.top [data-act="me"]'); p.wait_for_timeout(600); p.click('[data-act="kidadd"]'); p.wait_for_selector('#lgName')
    p.evaluate("() => { window.__lecSlow = {lec_hk_me: 1500}; window.__bad = 0; new MutationObserver(() => { if (document.querySelector('.jrc .hwk-b .d')) window.__bad += 1; }).observe(document.getElementById('app'), {childList: true, subtree: true}); }")
    login(p, '최새봄', '4567'); p.wait_for_timeout(2600); x = p.evaluate(CARD)
    ok('둘째 자녀 첫 화면 = «과제 3개» · 앞 자녀 «2/3»이 한 순간도 안 보임', x['n'] == '과제 3개' and x['bar'] == ['', '', ''] and p.evaluate('() => window.__bad || 0') == 0, [x, p.evaluate('() => window.__bad')])
    clean(p, 'e8'); c.close()


# ---------------------------------------------------------------- f  12-21 «한 집»: 새 리포트 점 · 빈 상자 · 크게 보기 두 자리 · 다시 해 보기 · 자리
TAG = "() => { const r = document.querySelector('.jrc-rp'), t = document.querySelector('.jrc-t'); return r ? r.textContent : t ? t.textContent : ''; }"
DOT = "() => [...document.querySelectorAll('.jr-seg button')].filter(b => b.querySelector('.jr-nd i')).map(b => b.getAttribute('data-k'))"


def part_f(br, url, o):
    c, p = home(br, url)
    ok('이 판을 처음 받은 때 올라와 있던 월간 · 성적 = 본 것(카드 글 없음)', '리포트' not in p.evaluate(TAG), p.evaluate(TAG))
    opn(p); a = p.evaluate(DOT)
    ok('탭에도 점 없음', a == [] and p.evaluate("() => document.querySelectorAll('.jr-seg button').length") == 3, a)
    back(p)
    p.evaluate("() => { LecMock.jnAdd({kind: 'm', dk: '2026-12'}); window.__jnFeed(); }"); p.wait_for_timeout(900)
    x = p.evaluate(TAG)
    ok('새 월간이 올라옴 = 읽은 카드 머리에 «· 월간 리포트»', x.endswith(' · 월간 리포트') and '성장일지' in x, x)
    touch(p); x = p.evaluate(TAG)
    g = p.evaluate("() => { const h = document.querySelector('.jrc-h').getBoundingClientRect(), r = document.querySelector('.jrc-rp').getBoundingClientRect(); return [r.right <= h.right + .5, r.bottom <= h.bottom + 1, r.width > 20, document.querySelector('.jrc').offsetHeight]; }")
    ok('새 카드 머리에도 «· 월간 리포트» · 안 잘림 · 높이 그대로', x == '· 월간 리포트' and g == [True, True, True, 264], [x, g])
    opn(p); d = p.evaluate("() => { const i = document.querySelector('.jr-nd i'); if (!i) return null; const s = getComputedStyle(i), n = getComputedStyle(document.documentElement).getPropertyValue('--dd-ring').trim(), t = document.createElement('i'); t.style.color = n; document.body.appendChild(t); const c = getComputedStyle(t).color; t.remove(); return [s.width, s.height, s.backgroundColor === c, i.closest('button').textContent]; }")
    ok('월간 탭에만 6px 점(안 읽음 점 색) · 화면 읽기 «새 리포트»', p.evaluate(DOT) == ['m'] and d == ['6px', '6px', True, '월간 새 리포트'], [p.evaluate(DOT), d])
    # 다시 켜도 기억: 흉내 서버는 다시 켜면 처음 자료라, 기억 쪽을 «옛것을 본 것»으로 바꿔 «고쳐 올라온 뒤 아직 안 엶»을 만듦
    SET = "(m) => { const o = JSON.parse(localStorage.getItem('lec-jrrep0')); if (m) o.m = m; localStorage.setItem('lec-jrrep0', JSON.stringify(o)); location.hash = ''; }"
    p.evaluate(SET, 'c-g1a|2026-11@옛것'); p.reload(wait_until='load'); p.wait_for_selector('.jrc'); p.wait_for_timeout(900); a = p.evaluate(TAG); opn(p); b = p.evaluate(DOT)
    ok('안 연 채 앱을 다시 켜도 카드 글 · 점이 남음', '월간 리포트' in a and b == ['m'], [a, b])
    p.click('[data-k="m"]'); p.wait_for_timeout(500); p.evaluate("() => { location.hash = ''; }"); p.reload(wait_until='load'); p.wait_for_selector('.jrc'); p.wait_for_timeout(900); a = p.evaluate(TAG); opn(p)
    ok('연 뒤에는 다시 켜도 없음', '리포트' not in a and p.evaluate(DOT) == [], [a, p.evaluate(DOT)])
    clean(p, 'f0')
    c.close()
    c, p = home(br, url); opn(p, 500)
    p.evaluate("() => { LecMock.jnAdd({kind: 'm', dk: '2026-12'}); const x = LecMock.jnRows().find(r => r.kind === 'x'); LecMock.jnTouch({kind: 'x', dk: x.dk}, {body: {}}); window.__jnFeed(); }"); p.wait_for_timeout(1000)
    ok('보고 있는 동안 새 월간 + 고쳐 올린 성적 = 두 탭에 점', p.evaluate(DOT) == ['m', 'x'], p.evaluate(DOT))
    p.click('[data-k="m"]'); p.wait_for_timeout(600); a = p.evaluate(DOT)
    p.click('[data-k="d"]'); p.wait_for_timeout(500); b = p.evaluate(DOT)
    ok('월간을 열면 월간 점만 사라짐(일간으로 돌아와도) · 성적 점은 남음', a == ['x'] and b == ['x'], [a, b])
    back(p); a = p.evaluate(TAG)
    opn(p, 500); p.click('[data-k="x"]'); p.wait_for_timeout(600); p.click('[data-k="d"]'); p.wait_for_timeout(400); b = p.evaluate(DOT); back(p); x = p.evaluate(TAG)
    ok('첫 화면 카드 «· 성적 리포트» → 성적을 열면 점 · 카드 글 모두 사라짐', a.endswith('· 성적 리포트') and b == [] and '리포트' not in x, [a, b, x])
    k = p.evaluate("() => JSON.parse(localStorage.getItem('lec-jrrep0'))")
    ok('기억 = 기기(열쇠 글 없음)', k and k['z'] == 1 and 'm' in k and 'x' in k and p.evaluate("() => JSON.parse(localStorage.getItem('lec-key'))") not in json.dumps(k), k)
    p.click('.top [data-act="me"]'); p.wait_for_timeout(600); p.click('[data-act="logout"]'); p.wait_for_timeout(450); p.click('[data-act="logout"]'); p.wait_for_timeout(400)
    ok('나가기 = 리포트 기억도 지움', p.evaluate("() => localStorage.getItem('lec-jrrep0')") is None)
    clean(p, 'f1'); c.close()

    # 빈 상자: 영상 없는 반 학생 «나빈칸»
    src = D.novid_src(REPO)
    def nv(q):
        c, p = ctx(br)
        c.route('**/class-mock.js*', lambda r: r.fulfill(status=200, body=src, headers={'content-type': 'application/javascript; charset=utf-8'}))
        p.goto(url + 'class.html?demo=1&fake=1&t=1' + q, wait_until='load')
        p.wait_for_selector('#lgName'); p.fill('#lgName', '나빈칸'); p.fill('#lgPin', '9090'); p.wait_for_timeout(100); p.click('#lgBtn'); p.wait_for_timeout(1800)
        if p.query_selector('[data-act="agree"]'):
            p.click('[data-act="agree"]'); p.wait_for_timeout(900)
        p.wait_for_timeout(700)
        return c, p
    E = "() => [document.querySelectorAll('.empty').length, document.querySelectorAll('.jrc').length, document.querySelectorAll('.sgrp').length, document.documentElement.classList.contains('hv'), (document.querySelector('.empty') || {}).textContent || '']"
    c, p = nv('&jn=1&hk=1'); a = p.evaluate(E)
    ok('영상 없는 반 + 일지 = «아직 올라온 강의가 없어요» 빈 상자 없음 · 일지 카드는 있음', a[0] == 0 and a[1] == 1 and not a[3], a)
    clean(p, 'f2'); c.close()
    c, p = nv(''); a = p.evaluate(E)
    ok('영상도 일지도 세트도 없는 학생 = 지금 글을 남김', a[:4] == [1, 0, 0, False] and a[4].startswith('아직 올라온 강의가 없어요'), a)
    clean(p, 'f3'); c.close()

    # 크게 보기 = 두 자리(왼쪽 단 · 오른쪽 단) · 누른 쪽 단이 가운데
    # 멈추는 칸(.jzn) = 두 단 자리(일간 = 실제 .jr-g2 두 단 · 성적 · 월간 = 일간과 같은 두 자리)
    Z = r'''() => { const sc = document.getElementById('pwaCard'), k = document.querySelector('.jzi > .jr-card'), g = k.querySelector('.jr-g2'), W = sc.clientWidth, z = [...document.querySelectorAll('.jzi .jzn')].map(e => e.getBoundingClientRect()), a = g && g.children.length === 2 ? [...g.children].map(e => e.getBoundingClientRect()) : z;
      return {end: sc.scrollLeft <= 0 || sc.scrollLeft >= sc.scrollWidth - W - 1, g2: g ? [...g.children].map(e => Math.round(e.getBoundingClientRect().left * 10) / 10) : [], zl: a.map(r => Math.round(r.left * 10) / 10), snap: getComputedStyle(sc).scrollSnapType, jzn: document.querySelectorAll('.jzi .jzn').length, W, sl: sc.scrollLeft, on: a.map(r => r.left >= -0.5 && r.right <= W + 0.5), mid: a.map(r => Math.round((r.left + r.width / 2 - W / 2) * 10) / 10)}; }'''
    for w in (320, 360, 390, 412):
        for kind in ('d', 'm', 'x'):
            c, p = home(br, url, w=w); opn(p, 700)
            if kind != 'd':
                p.click('[data-k="%s"]' % kind); p.wait_for_timeout(700)
            out = []
            for side, fx in ((0, .2), (1, .8)):
                b = p.evaluate("(fx) => { const r = document.querySelector('.jr-fit > .jr-card').getBoundingClientRect(); return [r.left + r.width * fx, Math.min(r.top + 120, innerHeight - 60)]; }", fx)
                p.mouse.click(b[0], b[1]); p.wait_for_selector('.pwjz .jzi > .jr-card'); p.wait_for_timeout(500)
                z = p.evaluate(Z)
                # 중간 어정쩡한 자리로 밀면 두 자리 가운데 한 곳에만 섬
                p.evaluate("() => { const s = document.getElementById('pwaCard'); s.scrollTo({left: s.scrollLeft + (%d), behavior: 'instant'}); }" % (40 if side == 0 else -40)); p.wait_for_timeout(700)
                z2 = p.evaluate(Z)
                p.evaluate("() => { const s = document.getElementById('pwaCard'); s.scrollTo({left: %d, top: 300, behavior: 'instant'}); }" % (9999 if side == 0 else 0)); p.wait_for_timeout(700)
                z3 = p.evaluate(Z)
                out.append([z, z2, z3])
                p.keyboard.press('Escape'); p.wait_for_timeout(600)
            two = p.evaluate("() => { const g = document.querySelector('.jr-fit .jr-g2'); return g ? g.children.length : 0; }")
            # 단 = 실제 두 단(.jr-g2 · 없으면 멈추는 칸) · 가운데(±1.5)이거나 판 끝이라 더 못 감 · 어느 쪽이든 단 전체가 화면 안
            cen = lambda z, i: z['on'][i] and (abs(z['mid'][i]) <= 1.5 or z['end'])
            good = all(q[0]['snap'] == 'x mandatory' and q[0]['jzn'] == 2 and cen(q[0], i) and cen(q[1], i) and cen(q[2], 1 - i) and q[0]['zl'] == (q[0]['g2'] or q[0]['zl']) for i, q in enumerate(out))
            ok('크게 보기 %d %s = 누른 쪽 단이 온전히 가운데 · 옆으로 밀면 두 자리에서만 섬' % (w, {'d': '일간', 'm': '월간', 'x': '성적'}[kind]), good, [two, out])
            clean(p, 'f4'); c.close()

    # 못 받은 리포트 = 그 자리에서 «다시 해 보기»
    c, p = home(br, url)
    p.evaluate("() => { window.__f0 = Lec.feedMe; }")
    opn(p, 500)
    far = p.evaluate("() => { const b = [...document.querySelectorAll('.jr-days button')]; return b[b.length - 1].getAttribute('data-dk'); }")
    p.evaluate("() => { Lec.feedMe = () => Promise.resolve({ok: false, err: 'net'}); }")
    p.click('[data-dk="%s"]' % far); p.wait_for_timeout(900)
    a = p.evaluate("() => [(document.querySelector('.jr-rep .jr-msg') || {}).textContent, (document.querySelector('[data-act=\"jrre\"]') || {}).textContent, document.querySelectorAll('.jr-rep .jr-card').length]")
    p.evaluate('() => { Lec.feedMe = window.__f0; }')
    r = p.query_selector('[data-act="jrre"]')
    bb = r.bounding_box() if r else None
    if r:
        r.click(); p.wait_for_timeout(1200)
    ok('못 받은 날 = «리포트를 불러오지 못했어요.» + «다시 해 보기»(44 이상) → 누르면 그 자리에서 그려짐', a == ['리포트를 불러오지 못했어요.', '다시 해 보기', 0] and bb and bb['height'] >= 44 and p.evaluate("() => document.querySelectorAll('.jr-rep .jr-card').length") == 1 and p.query_selector('[data-act="jrre"]') is None, [far, a, bb])
    clean(p, 'f5'); c.close()

    # PC «‹ 목록» = 제목과 왼쪽 맞춤(성장일지) · 줄어든 자리 없음
    c, p = home(br, url, w=1280, h=900); opn(p)
    a = p.evaluate("() => { const q = s => document.querySelector(s).getBoundingClientRect().left; return [q('.jr-top .backb'), q('.jr-ttl'), q('.jr-rep .jr-card')]; }")
    ok('1280 성장일지 «‹ 목록» 왼쪽 = 제목 왼쪽(24px 어긋남 없앰)', abs(a[0] - a[1]) <= 8, a)
    clean(p, 'f6'); c.close()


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


# ---------------------------------------------------------------- g  HK2(12-23) 새 모양: 펼친 줄 하나 · 큰 단추 하나 · 불 · 손가락 아래 안 밀림
SIX = ['1. 문법 4단원 풀기', '2. 단어 13일차 외우기', '3. 워크북 08번 채우기', '4. 본문 두 번 읽기', '5. 오답 노트 정리', '6. 듣기 받아쓰기']
# 화면을 그릴 때마다 리포트 · 줄들의 자리(움직임까지 든 눈에 보이는 자리)를 적음
FRM = "() => { window.__fr = []; window.__fo = true; (function f() { const e = document.querySelector('.jr-rep'); if (e) window.__fr.push([+e.getBoundingClientRect().top.toFixed(2)].concat([...document.querySelectorAll('.hwk-r')].map(r => +r.getBoundingClientRect().top.toFixed(2)))); if (window.__fo) requestAnimationFrame(f); })(); }"


def frm(p):
    return p.evaluate("() => { window.__fo = false; return window.__fr; }")


def six(br, url, **kw):
    c, p = home(br, url, **kw)
    opn(p); setlines(p, SIX); p.wait_for_timeout(300)
    return c, p


def part_g(br, url, o):
    c, p = six(br, url)
    H = "() => [...document.querySelectorAll('.hwk-r')].map(r => r.getBoundingClientRect().height)"
    ok('처음 = 첫 줄 128 · 나머지 48', p.evaluate(H) == [128] + [48] * 5 and p.evaluate(OP) == [0], p.evaluate(H))
    ok('한 화면에 채운 단추 하나', p.evaluate("() => [...document.querySelectorAll('.hwk-p')].filter(b => getComputedStyle(b).visibility === 'visible').length") == 1)
    # 접힌 줄의 글 = 펼치기만
    p.evaluate('() => LecMock.hkCalls(true)')
    p.evaluate('() => window.scrollTo(0, 200)'); p.wait_for_timeout(100); y = p.evaluate(YS)[3]; tap(p, 3, 't', 800)   # 맨 위(스크롤 0)에서는 위로 맞출 자리가 없어 80 만큼 부드럽게 올라옴
    ok('접힌 줄의 글을 누름 = 그 줄이 펼쳐짐 · 보낸 것 0 · 누른 줄은 제자리', p.evaluate(OP) == [3] and not calls(p) and abs(p.evaluate(YS)[3] - y) <= 1, [y, p.evaluate(YS)[3], p.evaluate(OP)])
    p.evaluate('() => window.scrollTo(0, 0)'); tap(p, 0, 't', 800)
    # 펼친 바로 그 자리를 이어 누름 = 큰 단추가 안 눌림
    p.evaluate("() => { document.querySelector('.hwk-t[data-hk=\"1\"]').click(); document.querySelector('.hwk-p[data-hk=\"1\"]').click(); }"); p.wait_for_timeout(600)
    ok('막 펼쳐진 줄의 큰 단추 = 300ms 안에는 안 눌림', v(p) == [0] * 6 and not calls(p), [v(p), calls(p)])
    tap(p, 0, 't', 800)
    # 큰 단추 두 번 톡톡 = 시작만
    p.evaluate("() => { const b = document.querySelector('.hwk-p[data-hk=\"0\"]'); b.click(); b.click(); }"); p.wait_for_timeout(700)
    ok('[시작] 두 번 톡톡 = 시작만(완료로 안 넘어감)', v(p)[0] == 1 and len(calls(p)) == 1, [v(p), calls(p)])
    p.evaluate(FRM); tap(p, 0, 'p', 1400); a = frm(p)
    ok('시작 → 완료 → 다음 줄 = 리포트가 한 순간도 안 움직임 · 자리 옮김이 부드러움(여러 걸음)', len(set(x[0] for x in a)) == 1 and len(set(x[1 + 1] for x in a)) > 4 and p.evaluate(OP) == [1], [len(a), sorted(set(x[0] for x in a))[:4], len(set(x[2] for x in a)), p.evaluate(OP)])
    ok('끝난 줄 = 48 · 다음 줄 = 128', p.evaluate(H) == [48, 128] + [48] * 4, p.evaluate(H))
    ok('끝나면 움직임이 남지 않음(붙박이 모양 0)', p.evaluate("() => [...document.querySelectorAll('.hwk *, .jr-rep')].every(e => !e.getAttribute('style') && !e.getAnimations().length)"), p.evaluate("() => [...document.querySelectorAll('.hwk *, .jr-rep')].filter(e => e.getAttribute('style') || e.getAnimations().length).map(e => e.className + '|' + e.getAttribute('style')).slice(0, 5)"))
    # 불이 줄어드는 중에 서버 답이 와도 움직임이 안 끊김 · 손가락이 닿아 있으면 뗀 뒤에 옮김
    tap(p, 1, 'p'); p.evaluate("() => { window.__lecSlow = {lec_hk_tap: 420}; }"); tap(p, 1, 'p', 0); p.wait_for_function("() => document.getAnimations().some(a => a.constructor.name === 'Animation')"); a = []
    for _ in range(14):
        a.append(p.evaluate("() => document.querySelectorAll('.hwk-r')[2].getBoundingClientRect().top")); p.wait_for_timeout(30)
    p.wait_for_timeout(900); d = [abs(x - y) for x, y in zip(a, a[1:])]
    ok('줄어드는 중에 답이 와도 끊기지 않음(한 번에 45px 넘게 안 뜀)', max(d) < 45 and p.evaluate(OP) == [2], [[round(x) for x in a], p.evaluate(OP)])
    p.evaluate('() => { window.__lecSlow = null; }'); tap(p, 1, 'o', 900); tap(p, 1, 'x', 900)
    # 진행 중인 줄이 둘 = 고른 줄만 펼침 · 접힌 줄은 «진행 중 · …»
    tap(p, 1, 'p'); tap(p, 3, 'p'); s = st(p)
    ok('진행 중 둘 = 막 시작한 줄만 펼침 · 접힌 진행 중은 둘째 줄에 «진행 중 · 시각»', p.evaluate(OP) == [3] and s[1][1] == 1 and s[1][2].startswith('진행 중 · 12.20 ') and s[1][3] == '', s)
    tap(p, 3, 'x'); ok('취소 = 처음으로 · 그 줄이 펼친 채', v(p)[3] == 0 and p.evaluate(OP) == [3], [v(p), p.evaluate(OP)])
    # 다시 열면 = 첫 진행 중
    back(p); opn(p); ok('다시 들어오면 첫 진행 중인 줄', p.evaluate(OP) == [1], p.evaluate(OP))
    clean(p, 'g1'); c.close()

    # 여섯 줄 빠르게(동그라미) = 모두 완료 · 손가락 아래가 안 밀림
    c, p = six(br, url)
    p.evaluate('() => LecMock.hkCalls(true)')
    y = p.evaluate(YS); p.evaluate(FRM); drift = []
    for i in (1, 2, 3, 4, 5):   # 펼친 줄(0) 아래부터
        p.click('.hwk-o[data-hk="%d"]' % i, no_wait_after=True); p.wait_for_timeout(120)
        drift.append(max(abs(a - b) for a, b in zip(p.evaluate(YS), y)))
    a = frm(p)
    ok('펼친 줄 아래를 이어 누름 = 0px 밀림 · 600ms 막이에 안 걸림 · 펼친 줄 그대로', max(drift) == 0 and v(p) == [0, 2, 2, 2, 2, 2] and p.evaluate(OP) == [0], [drift, v(p), p.evaluate(OP)])
    tap(p, 0, 'o', 200)
    ok('마지막 펼친 줄도 완료 = 손이 멈출 때까지 그대로(600ms)', p.evaluate(OP) == [0] and v(p) == [2] * 6)
    p.wait_for_timeout(1300)
    ok('그 뒤 모두 48 + 모두 했어요 80 · 서버에도 여섯', p.evaluate(H) == [48] * 6 and p.is_visible('.hwk-e') and len(calls(p)) == 6 and p.text_content('.hwk-n') == '6/6', [p.evaluate(H), len(calls(p)), p.text_content('.hwk-n')])
    clean(p, 'g2'); c.close()
    c, p = six(br, url)
    for i in range(6):   # 위에서 아래로(펼친 줄부터) 이어 누름
        y = p.evaluate(YS); p.click('.hwk-o[data-hk="%d"]' % i, no_wait_after=True); p.wait_for_timeout(150)
        drift.append(max(abs(a - b) for a, b in zip(p.evaluate(YS), y)))
    ok('위에서 아래로 이어 눌러도 0px 밀림 · 모두 완료', max(drift) == 0 and v(p) == [2] * 6, [drift, v(p)])
    p.wait_for_timeout(1300); ok('끝 = 모두 했어요', p.is_visible('.hwk-e') and p.evaluate(OP) == [])
    clean(p, 'g3'); c.close()

    # 실패 = 불 켜진 채로 되돌아옴 · 되돌아온 줄이 펼친 줄
    c, p = six(br, url)
    tap(p, 0, 'p'); p.evaluate("() => { LecMock.hkNext(['net']); window.__lecSlow = {lec_hk_tap: 700}; }"); tap(p, 0, 'p', 550); a = p.evaluate(OP); p.wait_for_timeout(1600)
    ok('완료가 실패 = 그 줄이 불 켜진 진행 중으로 다시 펼쳐짐 + 한 줄', a == [1] and p.evaluate(OP) == [0] and v(p)[0] == 1 and p.evaluate("() => document.querySelector('.hwk-r').className") == 'hwk-r c g' and toast(p) == '저장하지 못했어요. 다시 눌러 주세요', [a, p.evaluate(OP), v(p), toast(p)])
    p.evaluate('() => { window.__lecSlow = null; }')
    clean(p, 'g4'); c.close()

    # 아래를 보던 중(리포트가 위로 넘어감) 펼친 줄이 바뀌어도 리포트는 제자리
    c, p = six(br, url, h=560)
    p.evaluate("() => { const r = document.querySelector('.jr-rep').getBoundingClientRect().top + scrollY; document.querySelector('.hwk-o[data-hk=\"0\"]').click(); window.scrollTo(0, r + 60); }"); y = p.evaluate("() => document.querySelector('.jr-rep').getBoundingClientRect().top")
    p.wait_for_timeout(1300); ok('리포트를 보던 중 = 보던 자리 그대로', abs(p.evaluate("() => document.querySelector('.jr-rep').getBoundingClientRect().top") - y) <= 1 and y < 0, [y, p.evaluate("() => document.querySelector('.jr-rep').getBoundingClientRect().top")])
    clean(p, 'g5'); c.close()

    # clip-path 를 모르는 브라우저 = 옅게
    c, p = ctx(br); c.add_init_script("CSS.supports = () => false;"); p.goto(url + 'class.html?demo=1&fake=1&t=1&jn=1&hk=1', wait_until='load'); login(p); opn(p)
    tap(p, 0, 'p'); a = p.evaluate("() => { const l = getComputedStyle(document.querySelector('.hwk-r.c .hwk-l')); return [document.querySelector('.hwk').className, l.clipPath, l.opacity]; }"); tap(p, 0, 'p', 1200)
    ok('옛 브라우저 = 불이 옅게 켜짐 · 흐름은 같음', a == ['hwk nc', 'none', '1'] and p.evaluate(OP) == [1] and v(p) == [2, 0, 0], [a, p.evaluate(OP), v(p)])
    clean(p, 'g6'); c.close()


# ---------------------------------------------------------------- h  HK2(12-23) 첫 화면 한 줄
HS = r'''() => { const e = document.querySelector('.hws'); if (!e) return null; const y = e.querySelector('[data-act="hky"]'), r = e.getBoundingClientRect(), n = e.nextElementSibling, c = getComputedStyle(e.querySelector('.hws-l'));
  return {g: e.classList.contains('g'), d: e.classList.contains('d'), s: e.querySelector('small').innerText, b: e.querySelector('b').textContent, y: y.textContent, h: r.height, nx: n.className.split(' ')[0], yw: [y.offsetWidth, y.offsetHeight], lit: c.opacity, n: document.querySelectorAll('.hws').length, over: document.documentElement.scrollWidth > document.documentElement.clientWidth || [...e.querySelectorAll('small')].some(x => x.scrollWidth > x.clientWidth)}; }'''
# 일지 화면 제목 [글, 줄 수, 단추와 한 줄, 안 겹침(8 이상 띄움), 넘침 0, 단추가 읽어 주는 글] · nm = 재 볼 다른 이름
TT = r"""(nm) => { const t = document.querySelector('.jr-ttl'), b = document.querySelector('.jr-big'), o = t.textContent; if (nm) t.textContent = nm; const g = document.createRange(); g.selectNodeContents(t);
  const T = g.getBoundingClientRect(), K = b.getBoundingClientRect(), one = b.hidden || Math.abs((T.top + T.bottom - K.top - K.bottom) / 2) < 3, r = [t.textContent, Math.round(T.height / 30), one, b.hidden || !one || K.left - T.right >= 7.5, document.documentElement.scrollWidth <= innerWidth && t.scrollWidth <= t.clientWidth + 1, b.textContent.replace(/\s+/g, ' ')];
  if (nm) t.textContent = o; return r; }"""
TWO = "() => { const mk = (cls, cn, dk) => ({kind: 'd', cls, cn, dk, v: 1, at: dk + 'T21:00:00+09:00', up: dk + 'T21:00:00+09:00', body: {studentTitle: '하늘이의 성장일지', prepLines: [{t: '1. ' + cn + ' ' + dk.slice(8) + ' 과제'}, {t: '2. 단어 외우기'}], wk: {nD: '12.22(화)', nT: '18:00'}}}); LecMock.jn({j: [mk('c-g1a', '고1 A반', '2026-12-18'), mk('c-jx2', '토요 특강반', '2026-12-19'), mk('c-g1a', '고1 A반', '2026-12-15')]}); }"


def part_h(br, url, o):
    c, p = home(br, url)
    ok('진행 중이 없으면 = 안 그림', p.evaluate(HS) is None)
    opn(p); tap(p, 0, 'p'); back(p); x = p.evaluate(HS)
    ok('진행 중 하나 = 일지 카드 바로 위 한 줄 · 72 · 불 켜짐 · 글 · [완료] 68×44', x and x['nx'] == 'jrc' and x['h'] == 72 and x['g'] and x['lit'] == '1' and x['s'] == '진행 중 · 12.20 20:10 시작' and x['b'] == '문법 4단원 1~20번 풀기' and x['y'] == '완료' and x['yw'] == [68, 44] and x['n'] == 1, x)
    opn(p); p.clock.run_for(5 * 60000); tap(p, 2, 'p'); back(p); x = p.evaluate(HS)
    ok('둘 = 가장 늦게 시작한 것 · «외 1» · 넘침 0', x['s'].endswith(' 시작 · 외 1') and x['b'].startswith('워크북') and not x['over'], x)
    p.clock.run_for(18 * 60000); p.evaluate('() => LecMock.hkCalls(true)')
    p.evaluate("() => { const b = document.querySelector('[data-act=\"hky\"]'); b.click(); b.click(); }"); p.wait_for_timeout(120); a = p.evaluate(HS); p.wait_for_timeout(1100); x = p.evaluate(HS); k = p.evaluate(CARD)
    ok('[완료] 두 번 톡톡 = 한 번 · 불이 켜진 채 체크 → 흰 줄 «완료 · …» · [되돌리기]', a['g'] and a['d'] and not x['g'] and x['lit'] == '0' and x['s'] == '완료 · 12.20 20:15 – 20:33' and x['y'] == '되돌리기' and x['b'].startswith('워크북') and [y['v'] for y in calls(p)] == [2] and x['h'] == 72, [a, x, calls(p)])
    ok('카드 글 · 띠도 그 자리에서', '과제 1/3' in k['s'] and k['bar'] == ['g', '', 'd'], k)
    p.evaluate("() => window.__jnFeed()"); p.wait_for_timeout(700); x = p.evaluate(HS)
    ok('다시 그려져도 끝낸 줄이 그대로 남음', x and x['d'] and x['y'] == '되돌리기' and x['b'].startswith('워크북'), x)
    p.click('[data-act="hky"]'); p.wait_for_timeout(800); x = p.evaluate(HS)
    ok('[되돌리기] = 진행 중(시작 시각 그대로)', x['g'] and not x['d'] and x['y'] == '완료' and [y['v'] for y in calls(p)] == [2, 1], [x, calls(p)])
    p.click('[data-act="hky"]'); p.wait_for_timeout(900); opn(p); back(p); x = p.evaluate(HS)
    ok('나갔다 오면 = 끝낸 줄은 없고 다음 진행 중', x['b'].startswith('문법') and x['s'] == '진행 중 · 12.20 20:10 시작', x)
    # 가운데 글 = 그 일지의 그 줄
    opn(p); tap(p, 1, 'p'); tap(p, 0, 't'); back(p); p.click('[data-act="hkj"]'); p.wait_for_selector('.jr-rep .jr-card'); p.wait_for_timeout(900)
    ok('글을 누름 = 성장일지 · 그 줄이 펼쳐짐', p.evaluate(OP) == [1] and p.evaluate("() => { const r = document.querySelector('.hwk-r.c').getBoundingClientRect(); return r.top > 0 && r.bottom < innerHeight; }"), p.evaluate(OP))
    # 실패
    back(p); p.evaluate("() => LecMock.hkNext(['net'])"); p.click('[data-act="hky"]'); p.wait_for_timeout(1300); x = p.evaluate(HS)
    ok('저장 실패 = 진행 중으로 되돌아옴 + 한 줄', x and x['g'] and not x['d'] and x['y'] == '완료' and toast(p) == '저장하지 못했어요. 다시 눌러 주세요', [x, toast(p)])
    # 새로 읽어도(첫 그림 = 보관) 나옴 · 오류 0
    p.reload(wait_until='load'); p.wait_for_selector('.hws'); p.wait_for_timeout(1200)
    ok('새로 켜도 그대로 · 한 줄만', p.evaluate(HS)['n'] == 1)
    p.evaluate("() => LecMock.hk(false)"); p.click('[data-act="hky"]'); p.wait_for_timeout(1500)
    ok("쓰는 중에 꺼짐('off') = 조용히 사라짐", p.evaluate(HS) is None and p.evaluate("() => !!document.querySelector('.jrc')"))
    clean(p, 'h1'); c.close()
    # 닫힌 일지('old')
    c, p = home(br, url); opn(p); tap(p, 0, 'p'); back(p)
    p.evaluate("() => { LecMock.jnAdd({kind: 'd', dk: '2026-12-20'}); LecMock.jnTouch({kind: 'd', dk: '2026-12-20'}, {body: {prepLines: [{t: '1. 새 과제 하나'}], wk: {nD: '12.24(목)', nT: ''}}}); }")
    p.click('[data-act="hky"]'); p.wait_for_timeout(1600)
    ok("새 일지가 올라옴('old') = 알리고 한 줄이 사라짐(지난 일지의 진행 중은 안 보임)", p.evaluate(HS) is None and toast(p) == '다음 수업 일지가 올라와 닫혔어요', [p.evaluate(HS), toast(p)])
    clean(p, 'h2'); c.close()
    # 두 반
    c, p = home(br, url, pre=TWO); opn(p)
    p.click('.jr-days button[data-dk="2026-12-18"]'); p.wait_for_timeout(600); tap(p, 0, 'p'); back(p); x = p.evaluate(HS)
    ok('두 반 = 카드가 보여 주는 반이 아니어도 나옴', x and x['b'] == '고1 A반 18 과제', x)
    p.click('[data-act="hkj"]'); p.wait_for_selector('.jr-rep .jr-card'); p.wait_for_timeout(700)
    ok('그 반 일지로 감', p.evaluate("() => document.querySelector('.jr-days [aria-pressed=\"true\"]').getAttribute('data-dk')") == '2026-12-18' and p.evaluate(OP) == [0])
    clean(p, 'h3'); c.close()
    # 보호자 폰 · 미리 보기 · 꺼짐 · 옛 서버
    c, p = home(br, url); opn(p); tap(p, 0, 'p'); p.evaluate("() => localStorage.setItem('lec-who0', JSON.stringify('p'))"); back(p)
    ok('보호자 폰 = 안 그림', p.evaluate(HS) is None); clean(p, 'h4'); c.close()
    for q in ('', 'nohk=1'):
        c, p = home(br, url, q=q); opn(p); back(p); ok('꺼짐 · 옛 서버(%s) = 안 그림' % (q or '기본'), p.evaluate(HS) is None); clean(p, 'h5'); c.close()
    # 폭
    for w, dark in ((320, False), (360, True), (430, False), (768, False), (1280, False)):
        c, p = home(br, url, w=w, dark=dark, fonts=True, h=844); hn = p.inner_text('.jrc'); opn(p); t = p.evaluate(TT, '')
        ok('%d%s 일지 화면 제목 = 첫 화면 카드와 같은 이름 글 · 단추와 한 줄 · 넘침 0' % (w, ' 먹빛' if dark else ''), t[0] == '하늘이의 성장일지' and t[0] in hn and t[1:] == [1, True, True, True, '리포트 크게 보기'], t)
        t = p.evaluate(TT, '황금보리나의 성장일지'); ok('%d%s 이름이 길어도 제목이 안 잘리고 단추와 안 겹침' % (w, ' 먹빛' if dark else ''), t[1] == 1 and t[3] and t[4], t); setlines(p, LONG); tap(p, 0, 'p'); tap(p, 1, 'p'); tap(p, 0, 't'); back(p); a = p.evaluate(HS); rd = p.evaluate("() => document.querySelector('.hws small').innerText.replace(/\\s+/g, ' ')"); p.click('[data-act="hky"]'); p.wait_for_timeout(1300); x = p.evaluate(HS)
        ok('%d%s 한 줄 = 72 · 넘침 0(진행 중 «외 1» · 완료 뒤) · 읽어 주는 글은 폭과 상관없이 같음' % (w, ' 먹빛' if dark else ''), a['h'] == x['h'] == 72 and not a['over'] and not x['over'] and '외 1' in a['s'] and rd == '진행 중 · 12.20 20:10 시작 · 외 1', [a, x, rd])
        clean(p, 'h6'); c.close()
    # 일지가 아직 없어도 제목에 이름
    c, p = home(br, url, pre='() => LecMock.jn({ j: [], c: [] })'); p.goto(p.url.split('#')[0] + '#j'); p.wait_for_selector('.jr-ttl'); p.wait_for_timeout(900)   # 다시 읽으면 연습 자료가 처음대로 돌아가므로 주소만 바꿈
    t = [p.inner_text('.jr-ttl'), p.inner_text('.jr-msg') if p.query_selector('.jr-msg') else '']; ok('일지가 아직 없어도 제목에 이름', t == ['하늘이의 성장일지', '아직 도착한 일지가 없어요.'], t); clean(p, 'h6b'); c.close()
    # 제목 = 그 일지에 적힌 제목 그대로(이름에서 지은 글과 달라도)
    c, p = home(br, url); p.evaluate("() => { LecMock.jnRows().forEach(r => LecMock.jnTouch({ kind: r.kind, dk: r.dk, cls: r.cls }, { body: { studentTitle: 'Dana의 성장일지' } })); localStorage.removeItem('lec-feed0'); window.__jnFeed(); }"); p.wait_for_timeout(1200)
    hn = p.inner_text('.jrc'); opn(p); t = p.inner_text('.jr-ttl'); ok('제목 = 그 일지에 적힌 제목 그대로 · 첫 화면 카드와 같음', t == 'Dana의 성장일지' and t in hn, [t, hn[:60]]); clean(p, 'h6c'); c.close()
    # 주소로 바로 일지에 들어옴
    c, p = home(br, url); opn(p); tap(p, 0, 'p'); p.goto(p.url.split('#')[0] + '#j', wait_until='load'); p.reload(wait_until='load'); p.wait_for_selector('.jr-rep .jr-card'); p.wait_for_timeout(900)
    a = p.evaluate(OP); back(p); ok('주소로 일지에 바로 들어옴 = 오류 0 · 돌아오면 한 줄', a == [0] and p.evaluate(HS)['g'], [a, p.evaluate(HS)]); clean(p, 'h7'); c.close()
    # 움직임 줄임
    c, p = home(br, url, reduce=True); opn(p); tap(p, 0, 'p'); back(p); p.evaluate("() => { window.__an = 0; const f = Element.prototype.animate; Element.prototype.animate = function () { window.__an += 1; return f.apply(this, arguments); }; }")
    p.evaluate("() => document.querySelector('[data-act=\"hky\"]').click()"); x = p.evaluate(HS); ok('움직임 줄임 = 곧바로 흰 줄 · 움직임 0', x['d'] and not x['g'] and p.evaluate('() => window.__an') == 0, x); clean(p, 'h8'); c.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--part', default='a,b,c,d,e,f,g,h')
    ap.add_argument('--engine', default='chromium')
    ap.add_argument('--base', default='')
    ap.add_argument('--shots', default='')
    ap.add_argument('--vec', default=os.path.join(os.path.dirname(REPO), 'vectors.json'))
    o = ap.parse_args()
    if o.shots:
        os.makedirs(o.shots, exist_ok=True)
    s, url = serve(REPO)
    with sync_playwright() as pw:
        br = getattr(pw, o.engine).launch()
        for k in o.part.split(','):
            try:
                {'a': part_a, 'b': part_b, 'c': part_c, 'd': part_d, 'e': part_e, 'f': part_f, 'g': part_g, 'h': part_h}[k](br, url, o)
            except Exception:
                ok('묶음 %s 끝까지' % k, False, traceback.format_exc()[-390:])
        br.close()
    bad = [n for t, n in R if not t]
    print('합계 %d · 통과 %d · 실패 %d' % (len(R), len(R) - len(bad), len(bad)))
    for n in bad:
        print('  실패 ' + n)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
