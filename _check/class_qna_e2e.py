# -*- coding: utf-8 -*-
"""히즈클래스 «질문은 선생님만 봐요» 화면 시험 · 연습 서버(class.html?demo=1)만 · 바깥 주소는 모두 막고 적음
Usage: python -X utf8 _check/class_qna_e2e.py [shape] [use] [see] [admin]     (안 적으면 모두 · HIS_QN_SHOTS=폴더 면 그림을 남김)
shape 칸의 꼴(320 · 360 · 390 · 768 · 1280 × 밝음 · 어두움) · use 묻고 다시 묻고 지우기 · see 다른 학생에게 안 보임 · admin 선생님 화면"""
import functools, http.server, os, re, socketserver, sys, threading, urllib.parse
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SHOT = os.environ.get('HIS_QN_SHOTS', '')
N = [0, 0]


def ck(n, c, x=''):
    N[0 if c else 1] += 1; print(('○ ' if c else '✕ ') + n + ('' if c else '  → ' + str(x)[:500]), flush=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def end_headers(self): self.send_header('Cache-Control', 'no-store'); super().end_headers()


class S(socketserver.ThreadingTCPServer):
    daemon_threads = True; request_queue_size = 64
    def handle_error(self, *a): pass


s = S(('127.0.0.1', 0), functools.partial(H, directory=REPO)); threading.Thread(target=s.serve_forever, daemon=True).start(); U = 'http://127.0.0.1:%d/' % s.server_address[1]
OUT, ERR = [], []
QS = 'class.html?demo=1&fake=1&t=1'


def ctx(b, w=390, h=844, dark=False):
    c = b.new_context(viewport={'width': w, 'height': h}, locale='ko-KR', has_touch=w < 1000, is_mobile=w < 1000, color_scheme='dark' if dark else 'light', service_workers='block', device_scale_factor=2 if w < 700 else 1)
    if dark: c.add_init_script("try { localStorage.setItem('lec-scheme', '\"dark\"'); } catch (e) {}")   # 어둡게 = 앱에서 고른 폰만(12-30 · 기본은 늘 밝게)
    def rt(r):
        u = r.request.url
        if u.startswith((U, 'data:', 'blob:')): r.continue_(); return
        OUT.append(u[:120]); r.abort()
    c.route('**/*', rt); return c


def snap(p, name):
    if SHOT: p.screenshot(path=os.path.join(SHOT, name))


def page(c):
    p = c.new_page(); p.set_default_timeout(20000)
    p.on('pageerror', lambda e: ERR.append('pageerror ' + str(e)[:300]))
    p.on('console', lambda m: ERR.append('console ' + m.text[:300] + ' ' + str(m.location.get('url', ''))[-60:]) if m.type == 'error' and 'ERR_FAILED' not in m.text else None)
    return p


WRAP = """() => { if (window.__calls) return true; var M = window.LecMock; if (!M) return false; window.__calls = []; var o = M.rpc;
  M.rpc = function (fn, a) { window.__calls.push({ fn: fn, a: JSON.parse(JSON.stringify(a || {})) }); return o.apply(M, arguments); }; return true; }"""


HOME = '.vds, section.grp'   # 첫 화면의 강의 목록


def login(p, site, name, pin, go=True):
    if go: p.goto(U + QS)
    p.wait_for_selector('#lgName'); p.wait_for_function(WRAP); p.fill('#lgName', name); p.fill('#lgPin', pin)
    try: p.click('#lgBtn', timeout=1500)
    except Exception: pass   # 넷째 숫자에서 저절로 들어감
    try: p.wait_for_selector('.cons, ' + HOME)
    except Exception: p.screenshot(path=os.path.join(Q, 'log', 'zz_login.png')); print('    로그인 막힘:', p.inner_text('body')[:300].replace('\n', ' / ')); raise
    if p.locator('.cons [data-act=agree]').count(): p.click('.cons [data-act=agree]')
    p.wait_for_selector(HOME); p.wait_for_timeout(700)


OPEN = """([s, c]) => { var r = document.querySelector(s), g = r && r.closest('section.grp'), b = g && g.querySelector(c); if (b && b.getAttribute('aria-expanded') !== 'true') b.click(); }"""


def lec(p, k):   # 첫 화면은 교재마다 접혀 있음(§8-332) → 교재를 펴고, 다섯 편이 넘으면 «N편 더»까지 편 뒤 누름
    s = 'a.row[data-id="%s"]' % p.evaluate('k => LecMock.ids[k]', k)
    for c in ('button.bkb', 'button.bkm'):
        if not p.locator(s).first.is_visible(): p.evaluate(OPEN, [s, c]); p.wait_for_timeout(250)
    p.click(s); p.wait_for_selector('#tabQna')


def qna(p): p.click('#tabQna'); p.wait_for_function("() => { var q = document.querySelector('#qList'), n = document.querySelector('#qNew'); return q && (q.innerText + (n ? n.innerText : '')).length > 0; }"); p.wait_for_timeout(250)
def back(p): p.click('.ptop [data-act=list]'); p.wait_for_selector(HOME); p.wait_for_timeout(300)
def nq(p): return p.evaluate("() => Array.prototype.map.call(document.querySelectorAll('.toc .g3q'), x => x.textContent)")   # 목차의 «질문 N» 꼬리표(접힌 «다 본 지문» 안의 것도)
def qs(p): return p.evaluate("() => Array.prototype.map.call(document.querySelectorAll('#qNew .q, #qList .q'), q => ({ id: q.getAttribute('data-qid'), t: q.innerText, st: (q.querySelector('.qh .st') || {}).textContent || '', box: q.parentNode.id }))")
def asks(p): return p.evaluate("() => window.__calls.filter(x => x.fn === 'lec_ask').map(x => x.a)")
def row(p, body): return p.evaluate("b => LecMock.db().qna.filter(x => x.body === b)", body)
def ids(p): return p.evaluate("() => LecMock.ids")


GEO = """() => { var r = document.querySelector('.qrow'), t = r.children[0], b = document.querySelector('#qPost'), f = document.querySelector('#qf'), a = t.getBoundingClientRect(), c = b.getBoundingClientRect(), R = r.getBoundingClientRect(), F = f.getBoundingClientRect(), s = getComputedStyle(t);
  var g = document.createRange(); g.selectNodeContents(t); var w = g.getBoundingClientRect();
  return { tx: t.textContent, n: r.children.length, lines: Math.round(w.height / parseFloat(s.lineHeight)) || Math.round(w.height / (parseFloat(s.fontSize) * 1.5)), fs: s.fontSize, col: s.color, gap: c.left - w.right, mid: Math.abs((w.top + w.bottom) / 2 - (c.top + c.bottom) / 2), inR: c.right <= F.right + .5 && w.left >= F.left - .5,
    over: r.scrollWidth - r.clientWidth, doc: document.documentElement.scrollWidth - innerWidth, bh: c.height, bw: c.width, rowH: R.height, sw: !!document.querySelector('#qPriv, .chk') }; }"""


def shape(b):
    for w, h in ((320, 640), (360, 780), (390, 844), (768, 1024), (1280, 860)):
        for dark in (False, True):
            c = ctx(b, w, h, dark); p = page(c); login(p, 'new', '김하늘', '1234'); lec(p, 'L1'); qna(p); t = '%d %s' % (w, '다크' if dark else '라이트')
            for st in ('무대', '옛 모습'):
                if st == '옛 모습': p.evaluate("() => { document.documentElement.classList.remove('stg'); }"); p.wait_for_timeout(120)
                g = p.evaluate(GEO); p.evaluate("() => document.querySelector('.qrow').scrollIntoView({ block: 'center' })"); p.wait_for_timeout(120)
                ck('%s · %s · 한 줄 · 안 겹침 · 안 넘침' % (t, st), g['tx'] == '질문은 선생님만 봐요' and g['n'] == 2 and g['lines'] == 1 and g['gap'] >= 8 and g['mid'] < 2 and g['inR'] and g['over'] <= 0 and g['doc'] <= 0 and g['bh'] >= 44 and not g['sw'], g)
                if st == '무대': print('    ', {k: g[k] for k in ('fs', 'col', 'gap', 'bw', 'bh', 'rowH')})
                snap(p, '%s_%d_%s_%s.png' % ('무대' if st == '무대' else '옛모습', w, '다크' if dark else '라이트', '후'))
            ck(t + ' · 꼬리표 없음', '선생님만 보기' not in p.inner_text('body'), '')
            c.close()


def use(b):
    c = ctx(b, 360, 780); p = page(c); login(p, 'new', '김하늘', '1234'); I = ids(p)
    lec(p, 'L1'); p.wait_for_timeout(600); ck('목차 «질문 N» = 내 것 하나뿐(이바다 질문은 안 셈)', nq(p) == ['질문 1'], nq(p))
    qna(p); L = qs(p); ck('처음 목록 = 내 질문 하나(이바다의 옛 공개 질문은 없음)', [x['id'] for x in L] == [I['Q2']], L)
    p.fill('#qBody', '쓰다 만 글이에요'); p.click('.kc[data-k=tech]'); p.click('#tabToc'); p.wait_for_timeout(200); p.click('#tabQna'); p.wait_for_selector('#qBody')
    ck('목차에 다녀와도 쓰던 글이 남음', p.input_value('#qBody') == '쓰다 만 글이에요'); back(p); lec(p, 'L1'); qna(p)
    ck('목록에 다녀와도 쓰던 글 · 종류가 남음', p.input_value('#qBody') == '쓰다 만 글이에요' and p.get_attribute('.kc[data-k=tech]', 'aria-pressed') == 'true'); ck('  쓰던 글은 저장소에 없음', '쓰다 만' not in p.evaluate("() => JSON.stringify(localStorage) + JSON.stringify(sessionStorage)"))
    p.click('.kc[data-k=content]'); p.fill('#qBody', ''); p.click('#qPost'); p.wait_for_timeout(150); ck('빈 글 = 안 올라감', '1~1000자' in p.inner_text('#qErr') and not asks(p))
    p.fill('#qBody', '새 질문이에요'); p.click('#qPost'); p.wait_for_function("() => document.querySelectorAll('#qList .q').length === 2 && document.querySelector('#qBody').value === ''"); A = asks(p); R = row(p, '새 질문이에요')
    ck('올리기 = p_private true · 적힌 줄도 true', len(A) == 1 and A[0]['p_private'] is True and len(R) == 1 and R[0]['private'] is True, [A, R]); L = qs(p); ck('  맨 위 · 나 · 내용 · 답변 대기 · 꼬리표 없음', '새 질문이에요' in L[0]['t'] and '나' in L[0]['t'] and L[0]['st'] == '답변 대기' and '선생님만' not in L[0]['t'], L)
    q = '.q[data-qid="%s"]' % R[0]['id']; p.click(q + ' [data-act=reply]'); p.fill('#rBody', '덧붙여요'); p.click('[data-act=rpost]'); p.wait_for_function("() => /덧붙여요/.test(document.querySelector('#qList').innerText)"); A = asks(p); R2 = row(p, '덧붙여요')
    ck('다시 묻기 = true · 아래에 붙음', len(A) == 2 and A[1]['p_private'] is True and A[1]['p_parent'] == R[0]['id'] and R2[0]['private'] is True, A)
    p.click(q + ' > .acts [data-act=del]'); p.click('[data-act=delyes]'); p.wait_for_function("() => document.querySelectorAll('#qList .q').length === 1"); ck('지우기', not any('새 질문이에요' in x['t'] for x in qs(p)))
    p.click('#tabToc'); p.wait_for_timeout(200); ck('지운 뒤 «질문 N»도 하나', nq(p) == ['질문 1'], nq(p)); c.close()


def see(b):
    c = ctx(b, 360, 780); p = page(c); login(p, 'new', '김하늘', '1234'); I = ids(p); lec(p, 'L1'); qna(p); p.fill('#qBody', '하늘이만 아는 질문'); p.click('#qPost'); p.wait_for_function("() => document.querySelectorAll('#qList .q').length === 2")
    p.fill('#qBody', '하늘이가 쓰다 만 글'); back(p)
    def out():
        p.evaluate("() => { try { for (const k of Object.keys(localStorage)) if (k !== 'lec-demo-v1') localStorage.removeItem(k); } catch (e) {} sessionStorage.clear(); }")   # 다른 폰에서 들어오는 것처럼(연습 서버의 자료는 그대로)
    for n, pin, want in (('이바다', '2345', ['Q1']), ('박구름', '3456', []), ('최새봄', '4567', [])):
        out(); login(p, 'new', n, pin); lec(p, 'L1'); p.wait_for_timeout(500); toc = nq(p); qna(p); L = qs(p)
        ck(n + ' · 1강 = ' + ('자기 것만' if want else '빈 목록 · «아직 남긴 질문이 없어요.»'), [x['id'] for x in L] == [I[k] for k in want] and '하늘이' not in p.inner_text('body') and (want or '아직 남긴 질문이 없어요.' in p.inner_text('#qList')), [L, p.inner_text('#qList')[:120]]); ck('  목차 «질문 N» %d곳 · 쓰기 칸 빔' % len(want), len(toc) == len(want) and p.input_value('#qBody') == '', toc)
        if n == '최새봄':
            back(p); lec(p, 'L2'); qna(p); L = qs(p); ck('  2강 = 답 온 내 질문만 위 칸(이바다의 영상 문제 질문은 없음)', [(x['id'], x['box'], x['st']) for x in L] == [(I['Q4'], 'qNew', '답변 완료')] and 'Joey 선생님' in L[0]['t'], L); snap(p, '답이막온질문_360_라이트_후.png'); back(p); lec(p, 'L2'); qna(p); ck('  다시 열면 «읽음»', qs(p)[0]['st'] == '읽음', qs(p)); snap(p, '답받은질문_360_라이트_후.png')
    c.close()


def admin(b):
    for site, w, h in (('new', 1280, 900), ('new', 390, 844)):
        c = ctx(b, w, h); p = page(c); p.goto(U + 'class-admin.html?demo=1&as=joey'); p.wait_for_selector('[data-act=tab][data-tab=qna], [data-tab=qna], .tabs'); p.wait_for_timeout(900)
        p.evaluate("() => { var a = Array.prototype.filter.call(document.querySelectorAll('nav button, .tabs button, .tabs a'), x => /질문/.test(x.textContent) && x.offsetWidth); a[0].click(); }"); p.wait_for_timeout(900)
        q2 = p.evaluate("() => LecMock.ids.Q2"); sel = '.qn .qlist .qi[data-q="%s"]' % q2   # Q2 = 전부터 비공개인 질문(전 판에서 꼬리표가 붙던 것)
        if p.locator(sel).count() and p.locator(sel).is_visible(): p.click(sel); p.wait_for_timeout(300)
        art = p.locator('article.th[data-th="%s"]' % q2); art.scroll_into_view_if_needed(); t = art.inner_text(); tag = '%s_%d' % ('전' if site == 'old' else '후', w)
        if site == 'new':
            n = p.evaluate("() => { var a = document.querySelectorAll('.ans .row .mut'); return Array.prototype.map.call(a, x => { var k = x.querySelectorAll('.kbh'); return [x.textContent, x.innerText.trim(), k.length]; }); }")
            ck('선생님 화면 %d · 꼬리표 없음' % w, '선생님만 보기' not in t, t[:200]); ck('  답 칸 글 = «답은 이 학생만 봐요»' + ('(글쇠 안내는 폰에서 숨음)' if w < 1000 else ' · Ctrl+Enter 안내'), n and all(x[0] == '답은 이 학생만 봐요 · Ctrl+Enter로 바로 달려요' for x in n) and all(x[1] == ('답은 이 학생만 봐요' if w < 1000 else '답은 이 학생만 봐요 · Ctrl+Enter로 바로 달려요') for x in n), n)
        else: ck('(전 판에는 이 질문에 꼬리표와 «이 답도 …»가 있었음)', '선생님만 보기' in t and '이 답도 선생님만 보기로 남아요' in t, t[:200])
        snap(p, '선생님_%s.png' % tag)
        if site == 'new' and w > 1000:
            i = p.evaluate("() => { var t = Array.prototype.filter.call(document.querySelectorAll('.ans textarea'), x => x.offsetWidth)[0]; t.focus(); return t.id.slice(4); }"); p.fill('#ans-' + i, '시험 답이에요'); p.keyboard.press('Control+Enter'); p.wait_for_function("() => LecMock.db().qna.some(x => x.body === '시험 답이에요')"); r = row(p, '시험 답이에요')[0]
            ck('  Ctrl+Enter 로 답 달림(그 질문 아래)', r['parent'] == i and r['teacher'] == 'Joey', r); ck('  쓴 학생 말고는 그 답이 안 보임', p.evaluate("""([i, b]) => { var d = LecMock.db(), q = d.qna.filter(x => x.id === i)[0]; if (!LecMock.see) return 'no'; LecMock.staff.setMe({ email: 'benjamin@his.kr' });
              return d.classes.flatMap(c => c.students.map(s => s.id + '|' + s.name)).filter(s => { var r = LecMock.see(s, 'lec_qna_list', { p_lecture: q.lecture_id }); r = r && r.r; return r && r.items && r.items.some(x => x.body === b); }).join() === q.sid; }""", [i, '시험 답이에요']) is True)
        c.close()


with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--mute-audio'])
    try:
        for k in sys.argv[1:] or ('shape', 'use', 'see', 'admin'): globals()[k](b)
    finally: b.close()
bad = [x for x in OUT if 'supabase' in x]
ck('콘솔 오류 0', not ERR, ERR[:4]); ck('supabase 로 나간 것 0(막은 바깥 주소 %d · %s)' % (len(OUT), ' '.join(sorted({urllib.parse.urlparse(x).hostname or '?' for x in OUT}))), not bad, bad[:3])
print('끝 맞음 %d 틀림 %d' % tuple(N)); sys.exit(1 if N[1] else 0)
