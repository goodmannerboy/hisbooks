# -*- coding: utf-8 -*-
"""히즈클래스 선생님 앱 «올리기» = 올릴 것을 이름으로 고름(UP1) 화면 시험 · 연습 서버(?demo=1&lis=1 · &as=joey|dana)
python _check/class_up1_e2e.py            (전부 · 둘씩 함께 · 2분쯤)
python _check/class_up1_e2e.py 목록 폰    (이름이 든 것만)
- 이름: 목록(여닫기 · 가림 없음) · 자판 · 열기(네 이름 → 그 창) · 아이폰(WebKit · 손가락) · 선생님(다른 선생님 · 반 없는 선생님) · 폰(폭 여덟) · 자료끝까지 · 듣기세트끝까지 · 늦은부품 · 옛서버 · 옛것새것(옛 화면 = 저장소의 1560b91c 또는 HIS_UP_OLD=파일) · 이어서
- 도구는 class_li_e2e.py 것을 함께 씀 · 연습 학생과 직접 지은 글만 · HIS_LI_SHOTS=폴더 면 그림을 남김
"""
import os, subprocess, sys, time
sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import class_li_e2e as li
ck, txt, shot = li.ck, li.txt, li.shot
UP, LST = '#main [data-act=upMenu]', '#main .up-m'
FOUR = ['수업 영상', '수업 자료 | PDF · 사진', '듣기 | 모의고사 · 중학', '어휘 · 구문 · 문법']


def rd(n): return open(os.path.join(li.REPO, n), encoding='utf-8').read()
def put(b, t):   # 파일을 바꿔 끼움(받는 값이 하나여야 요청이 섞여 오지 않음)
    def f(r): return b(r) if callable(b) else r.fulfill(status=200, content_type=t + '; charset=utf-8', body=b)
    return f
def go(R, who='benjamin', w=1366, h=900, lis='&lis=1', js=None, page=None, mock=None, wait=900, lt=True):
    c, p = R.page(w, h, ('' if who == 'benjamin' else '&as=' + who) + lis, page='class-admin.html')
    for pat, body, ty in (('**/class-lis-t.js*', js, 'text/javascript'), ('**/class-mock.js*', mock, 'text/javascript'), ('**/class-admin.html*', page, 'text/html')):
        if body is not None: c.route(pat, put(body, ty))
    p.goto(R.url + p._q, wait_until='commit'); p.wait_for_selector('.tabs .ni', timeout=25000)
    if lt: p.wait_for_function('() => !!window.LecLisT', timeout=8000)
    p.wait_for_timeout(wait); return c, p
def items(p): return p.evaluate("() => [...document.querySelectorAll('#main .up-m [role=menuitem]')].map(e => e.innerText.trim().replace(/\\s*\\n\\s*/g, ' | '))")
def foc(p): return p.evaluate("() => { const e = document.activeElement; return e ? (e.getAttribute('data-act') || e.id || e.tagName) : ''; }")
def tab(p, name): p.evaluate("(n) => [...document.querySelectorAll('.side .tabs .ni')].find(e => e.innerText.trim().startsWith(n)).click()", name); p.wait_for_timeout(450)
def h1(p): return txt(p, '.pgh h1')
def op(p, name=None):
    p.click(UP); p.wait_for_timeout(120)
    if name: p.locator(LST + ' [role=menuitem]', has_text=name).first.click(); p.wait_for_timeout(450)
DROP = "(t) => { const d = new DataTransfer(); d.items.add(new File([t], '강의.txt', { type: 'text/plain' })); document.body.dispatchEvent(new DragEvent('drop', { dataTransfer: d, bubbles: true, cancelable: true })); }"
def bg(p, i): return p.evaluate("(i) => getComputedStyle(document.querySelectorAll('#main .up-m [role=menuitem]')[i]).backgroundColor", i)
def chips(p, act): return p.evaluate("(a) => [...document.querySelectorAll('#sd [data-act=' + a + ']')].map(e => (e.classList.contains('on') ? '*' : '') + e.innerText.trim().replace(/\\s+/g, ' '))", act)
SH = """() => { const m = document.querySelector('#main .menu'), r = m.getBoundingClientRect(), c = getComputedStyle(m), i = m.querySelector('[role=menuitem]'), q = i.getBoundingClientRect(), d = getComputedStyle(i);
  return [r.left, r.top, r.width, r.height, q.left, q.top, q.width, q.height].map(Math.round).concat([c.display, c.fontSize, c.textAlign, c.borderTopColor, c.backgroundColor, d.fontSize, d.fontWeight]).join(' '); }"""
def off(p): return p.locator('#main .menu').count() == 0 and p.evaluate("() => { const a = document.getElementById('app'); return !a.onclick && !a.style.minHeight; }") and p.get_attribute(UP, 'aria-expanded') == 'false' and p.locator('.pgh.mn').count() == 0
SEEN = """() => { const v = [innerWidth, innerHeight], m = document.querySelector('#main .up-m'), r = m.getBoundingClientRect(), b = document.querySelector('#main [data-act=upMenu]').getBoundingClientRect();
  return { it: [...m.querySelectorAll('[role=menuitem]')].map((e) => { const q = e.getBoundingClientRect(); return Math.round(q.height) + ([[.04, .5], [.5, .15], [.5, .85], [.96, .5]].every(([x, y]) => { const h = document.elementFromPoint(q.left + q.width * x, q.top + q.height * y); return h && e.contains(h); }) ? '' : ' 가림'); }),
    in: r.left >= 0 && r.right <= v[0] && r.top >= 0 && r.bottom <= v[1], gap: Math.round(r.top >= b.bottom ? r.top - b.bottom : b.top - r.bottom), edge: Math.round(Math.abs(r.right - b.right)), over: document.documentElement.scrollWidth - v[0], box: [r.left, r.top, r.right, r.bottom].map(Math.round) }; }"""


def t_list():
    """«오늘» · «강의» 두 쪽: 단추 이름 · 네 줄과 차례 · 가림 없음 · 다시 누름 · 바깥 누름 · 다른 쪽엔 없음 · «…» 메뉴와 하나만"""
    with li.Run() as R:
        c, p = go(R)
        for t in ('오늘', '강의'):
            tab(p, t); ck(txt(p, UP) == '올리기' and p.get_attribute(UP, 'aria-haspopup') == 'menu' and off(p), t + ' · 단추 이름과 닫힌 모습', txt(p, UP)); ck('새 강의' not in txt(p, '#main'), t + ' · 옛 이름 없음')
            p.evaluate("() => { document.querySelector('.pgh h1').__k = 1; }"); op(p); s = p.evaluate(SEEN); shot(p, 'list_' + ('today' if t == '오늘' else 'lec'))
            ck(items(p) == FOUR, t + ' · 네 이름과 차례', items(p)); ck(s['it'] == ['46'] * 4 and s['in'] and s['gap'] == 10 and s['edge'] == 0 and s['over'] <= 0, t + ' · 단추 바로 아래 · 오른쪽 끝 맞춤 · 안 가림', s)
            ck(p.get_attribute(UP, 'aria-expanded') == 'true' and p.locator('.pgh.mn').count() == 1, t + ' · 열림 표시'); ck(bg(p, 0) == 'rgba(0, 0, 0, 0)' and foc(p) == 'newLec', t + ' · 눌러서 열면 첫 줄을 칠하지 않음(초점은 거기)', (bg(p, 0), foc(p)))
            p.hover(LST + ' [role=menuitem] >> nth=1'); p.wait_for_timeout(60); ck(bg(p, 1) == 'rgb(24, 73, 50)', t + ' · 마우스를 올린 줄은 칠함', bg(p, 1)); shot(p, 'hover')
            p.click(UP); p.wait_for_timeout(80); ck(off(p) and foc(p) == 'upMenu', t + ' · 다시 누르면 닫힘 · 초점은 단추', foc(p))
            op(p); p.mouse.click(700, 60 if t == '오늘' else 100); p.wait_for_timeout(80); ck(off(p) and h1(p) == t, t + ' · 바깥을 누르면 닫힘')
            ck(p.evaluate("() => document.querySelector('.pgh h1').__k") == 1, t + ' · 여닫는 동안 쪽을 다시 그리지 않음')
        op(p); tab(p, '질문'); ck(h1(p) == '질문' and p.locator('#main .menu').count() == 0, '연 채로 다른 쪽을 누르면 닫히고 그 쪽으로', h1(p))
        for t in ('시청 현황', '질문', '세트'): tab(p, t); ck(p.locator(UP).count() == 0, t + ' 쪽에는 없음(전과 같음)')
        tab(p, '강의'); p.locator('#main [data-act=rowMenu]').first.click(); p.wait_for_timeout(120); n = p.locator('#main .menu').count(); p.click(UP); p.wait_for_timeout(120); ck(n == 1 and p.locator('#main .menu').count() == 1 and items(p) == FOUR, '줄의 «…»를 연 채 «올리기» = 하나만 열림', items(p))
        p.locator('#main [data-act=rowMenu]').last.click(); p.wait_for_timeout(120); ck(p.locator('#main .menu').count() == 1 and p.locator(LST).count() == 0 and '고치기' in txt(p, '#main .menu'), '«올리기»를 연 채 «…» = 그쪽만 열림', txt(p, '#main .menu')); p.keyboard.press('Escape'); p.wait_for_timeout(80); ck(foc(p) == 'rowMenu', '«…» Esc = 그 단추로(전과 같음)', foc(p))
        li.end(p, 'list')


def t_key():
    """자판만으로: ↓ · Enter · Space 로 열기 · ↑↓ Home End · Tab · Shift+Tab · Esc · Enter 로 고르기"""
    with li.Run() as R:
        c, p = go(R); p.focus(UP); at = lambda: p.evaluate("() => [...document.querySelectorAll('#main .up-m [role=menuitem]')].indexOf(document.activeElement)")
        for k in ('ArrowDown', 'Enter', 'Space'): p.keyboard.press(k); p.wait_for_timeout(120); ck(at() == 0 and bg(p, 0) == 'rgb(24, 73, 50)', k + ' = 열리고 첫 줄이 칠해짐', (at(), bg(p, 0) if at() >= 0 else '')); p.keyboard.press('Escape'); p.wait_for_timeout(80); ck(off(p) and foc(p) == 'upMenu', 'Esc = 닫히고 단추로', foc(p))
        p.mouse.move(400, 500); p.click(UP); p.wait_for_timeout(120); a = bg(p, 0); p.keyboard.press('ArrowDown'); p.wait_for_timeout(60); ck(a == 'rgba(0, 0, 0, 0)' and at() == 1 and bg(p, 1) == 'rgb(24, 73, 50)', '눌러서 연 뒤 화살표를 쓰면 그때부터 칠함', (a, at(), bg(p, 1))); p.keyboard.press('Escape'); p.wait_for_timeout(80)
        p.click(UP); p.wait_for_timeout(120); a = p.evaluate(SH); p.keyboard.press('Escape'); p.wait_for_timeout(80); p.keyboard.press('ArrowDown'); p.wait_for_timeout(120); ck(p.evaluate(SH) == a, '자판으로 열어도 자리 · 크기 · 글자가 눌러서 연 것과 같음', (a, p.evaluate(SH))); shot(p, 'key')
        p.keyboard.press('Escape'); p.wait_for_timeout(80); tab(p, '강의'); p.locator('#main [data-act=rowMenu]').first.click(); p.wait_for_timeout(120); a = p.evaluate(SH); p.keyboard.press('ArrowDown'); p.wait_for_timeout(80); ck(p.evaluate(SH) == a, '줄의 «…» 메뉴는 화살표를 써도 모양 그대로', (a, p.evaluate(SH))); p.keyboard.press('Escape'); p.wait_for_timeout(80)
        tab(p, '오늘'); p.focus(UP); p.keyboard.press('ArrowDown'); p.wait_for_timeout(100); r = []
        for k in ('ArrowDown', 'ArrowDown', 'ArrowDown', 'ArrowDown', 'ArrowUp', 'Home', 'End'): p.keyboard.press(k); r.append(at())
        ck(r == [1, 2, 3, 0, 3, 0, 3], '↑↓ Home End', r); p.keyboard.press('Shift+Tab'); p.wait_for_timeout(80); ck(off(p) and foc(p) == 'upMenu', 'Shift+Tab = 단추로', foc(p))
        p.keyboard.press('ArrowDown'); p.wait_for_timeout(80); p.keyboard.press('Tab'); p.wait_for_timeout(80); ck(off(p) and foc(p) != 'upMenu', 'Tab = 다음 누를 곳으로', foc(p))
        p.focus(UP); p.keyboard.press('ArrowDown'); p.wait_for_timeout(80); p.keyboard.press('ArrowDown'); p.keyboard.press('Enter'); p.wait_for_timeout(450); ck(txt(p, '#sd-t') == '수업 자료 올리기', 'Enter = 고른 창', txt(p, '#sd-t')); p.keyboard.press('Escape'); p.wait_for_timeout(300); ck(p.locator('#sd').is_hidden() and foc(p) == 'upMenu', '창을 Esc 로 닫으면 «올리기» 단추로', foc(p))
        li.end(p, 'key')


def t_open():
    """네 이름 → 그 이름의 창 · 창 안 갈래 · 닫으면 보던 쪽 그대로"""
    with li.Run() as R:
        c, p = go(R)
        for t in ('오늘', '강의'):
            tab(p, t)
            op(p, '수업 영상'); ck(txt(p, '#ed-t') == '수업 영상 올리기' and txt(p, '#ed .lt-tabs') == '수업 영상 | 수업 자료' and p.locator('#main .menu').count() == 0, t + ' → 수업 영상', (txt(p, '#ed-t'), txt(p, '#ed .lt-tabs'))); shot(p, 'open_vid'); p.click('#ed .x'); p.wait_for_timeout(200); ck(foc(p) == 'upMenu' and h1(p) == t, t + ' · 영상 창을 닫으면 단추로', (foc(p), h1(p)))
            op(p, '수업 자료'); ck(txt(p, '#sd-t') == '수업 자료 올리기' and '파일 고르기' in txt(p, '#sd') and txt(p, '#sd .lt-tabs') == '수업 영상 | 수업 자료', t + ' → 수업 자료', txt(p, '#sd')[:120]); shot(p, 'open_doc'); p.click('#sd .x'); p.wait_for_timeout(200); ck(foc(p) == 'upMenu' and h1(p) == t, t + ' · 닫으면 단추로', (foc(p), h1(p)))
            op(p, '듣기'); s = txt(p, '#sd'); ck(txt(p, '#sd-t') == '듣기 올리기' and '시험과 볼 반만 고르면 돼요' in s and txt(p, '#sd .lt-tabs') == '어휘 · 구문 · 문법 | 듣기' and any(x.startswith('*') for x in chips(p, 'ltGr')) and len(chips(p, 'ltAud')) >= 1, t + ' → 듣기 · 시험이 바로 보임', s[:200]); shot(p, 'open_lis'); p.click('#sd .x'); p.wait_for_timeout(200); ck(foc(p) == 'upMenu' and h1(p) == t, t + ' · 듣기 창을 닫으면 단추로', (foc(p), h1(p)))
            op(p, '어휘 · 구문'); ck(txt(p, '#sd-t') == '새 세트' and foc(p) == 'sd-txt' and txt(p, '#sd .lt-tabs') == '어휘 · 구문 · 문법 | 듣기', t + ' → 어휘 · 구문 · 문법', (txt(p, '#sd-t'), foc(p))); shot(p, 'open_set'); p.click('#sd .x'); p.wait_for_timeout(200); ck(foc(p) == 'upMenu' and h1(p) == t, t + ' · 세트 창을 닫으면 단추로', (foc(p), h1(p)))
        # 창 안에서 갈래 옮기기(전과 같음)
        op(p, '수업 영상'); p.click('#ed [data-act=ltTab][data-v=doc]'); p.wait_for_timeout(300); a = txt(p, '#sd-t'); p.click('#sd [data-act=ltTab][data-v=vid]'); p.wait_for_timeout(300); ck(a == '수업 자료 올리기' and txt(p, '#ed-t') == '수업 영상 올리기', '창 안에서 오감 · 제목도 따라감', (a, txt(p, '#ed-t'))); p.click('#ed .x'); p.wait_for_timeout(200); ck(foc(p) == 'upMenu', '갈래를 바꾼 영상 창을 닫아도 단추로', foc(p)); op(p, '수업 영상'); p.click('#ed [data-act=ltTab][data-v=doc]'); p.wait_for_timeout(300); p.keyboard.press('Escape'); p.wait_for_timeout(300); ck(foc(p) == 'upMenu' and p.locator('#sd').is_hidden(), '영상 → 수업 자료 → Esc = 단추로', foc(p))
        op(p, '듣기'); p.click('#sd [data-act=ltTab][data-v=set]'); p.wait_for_timeout(300); a = txt(p, '#sd-t'); p.click('#sd [data-act=ltTab][data-v=lis]'); p.wait_for_timeout(300); ck(a == '새 세트' and txt(p, '#sd-t') == '듣기 올리기', '세트 ↔ 듣기', (a, txt(p, '#sd-t'))); p.click('#sd .x'); p.wait_for_timeout(200); ck(foc(p) == 'upMenu', '갈래를 바꾼 듣기 창을 닫아도 단추로', foc(p)); op(p, '듣기'); p.click('#sd [data-act=ltTab][data-v=set]'); p.wait_for_timeout(300); p.click('#sd .x'); p.wait_for_timeout(300); ck(foc(p) == 'upMenu', '듣기 → 세트 → 닫기 = 단추로', foc(p))
        # 두 번 빠르게 누르는 분: 목록도 창도 열린 채
        p.locator(UP).dblclick(); p.wait_for_timeout(250); ck(items(p) == FOUR, '단추를 두 번 눌러도 목록이 열려 있음', items(p)); p.keyboard.press('Escape'); p.wait_for_timeout(700)
        for m, sel, ti in (('수업 영상', '#ed', '수업 영상 올리기'), ('수업 자료', '#sd', '수업 자료 올리기'), ('듣기', '#sd', '듣기 올리기'), ('어휘 · 구문', '#sd', '새 세트')):
            op(p); q = p.locator(LST + ' [role=menuitem]', has_text=m).first.bounding_box(); x, y = q['x'] + 20, q['y'] + 20; p.mouse.dblclick(x, y); p.wait_for_timeout(500); ck(txt(p, sel + '-t') == ti and p.locator(sel).is_visible(), m + ' · 이름을 두 번 눌러도 창이 열려 있음', txt(p, sel + '-t')); p.wait_for_timeout(400); p.mouse.click(12, 450); p.wait_for_timeout(350); ck(p.locator(sel).is_hidden() and foc(p) == 'upMenu', m + ' · 바깥 판을 한 번 누르면 닫힘 · 단추로', foc(p)); p.wait_for_timeout(400)
        # 목록을 연 채 파일을 끌어다 놓음 = 목록은 닫히고 영상 창 하나
        op(p); p.evaluate(DROP, '제목: 시험'); p.wait_for_timeout(500); ck(p.locator('#main .menu').count() == 0 and txt(p, '#ed-t') == '수업 영상 올리기', '목록을 연 채 파일을 놓으면 목록은 닫힘', (p.locator('#main .menu').count(), txt(p, '#ed-t'))); p.click('#ed .x'); p.wait_for_timeout(300)
        # 줄에서 연 창은 전처럼(«올리기»로 끌고 가지 않음)
        tab(p, '강의'); p.locator('#main tr.lr:not([data-row^="doc:"]) .ttl-a').first.click(); p.wait_for_timeout(450); a = txt(p, '#ed-t'); p.click('#ed .x'); p.wait_for_timeout(250); ck(a == '강의 고치기' and foc(p) != 'upMenu', '줄에서 연 창을 닫으면 «올리기»로 가지 않음(전과 같음)', (a, foc(p)))
        tab(p, '세트'); p.click('#main [data-act=sxNew]'); p.wait_for_timeout(300); ck(txt(p, '#sd-t') == '새 세트', '«세트» 쪽 «새 세트»는 그대로', txt(p, '#sd-t')); li.end(p, 'open')


def t_tea():
    """다른 선생님 = 세 이름(세트 없음) · 반이 없는 선생님 = 까닭"""
    with li.Run() as R:
        for who, cl in (('joey', '고1 A반'), ('dana', '고2 B반')):
            c, p = go(R, who); op(p); ck(items(p) == FOUR[:3], who + ' = 세 이름', items(p)); shot(p, 'tea_' + who); p.keyboard.press('Escape')
            op(p, '듣기'); ck(txt(p, '#sd-t') == '듣기 올리기' and p.locator('#sd .lt-tabs').count() == 0 and [x.lstrip('*') for x in chips(p, 'ltCls')] == [cl], who + ' 듣기 = 갈래 없음 · 자기 반만', (txt(p, '#sd-t'), chips(p, 'ltCls'))); p.click('#sd .x'); p.wait_for_timeout(200); ck(h1(p) == '오늘' and foc(p) == 'upMenu', who + ' · 닫으면 «오늘» 그대로', (h1(p), foc(p)))
            op(p, '수업 자료'); ck(txt(p, '#sd-t') == '수업 자료 올리기' and [x.lstrip('*') for x in chips(p, 'ltCls')] == [cl], who + ' 수업 자료', chips(p, 'ltCls')); p.click('#sd .x'); p.wait_for_timeout(150); op(p, '수업 영상'); ck(txt(p, '#ed-t') == '수업 영상 올리기', who + ' 수업 영상'); p.click('#ed .x'); li.end(p, who); c.close()
        m = rd('class-mock.js'); assert m.count("owner: 'Dana'") >= 1
        c, p = go(R, 'dana', mock=m.replace("owner: 'Dana'", "owner: 'Kim'")); op(p); ck(items(p) == FOUR[:3], '반 없는 선생님도 이름은 보임', items(p)); p.keyboard.press('Escape'); op(p, '듣기'); ck('맡은 반이 없어요. 히즈북스에서 반의 담당 선생님 이름을 확인해 주세요.' in txt(p, '#sd'), '왜 못 올리는지 말함', txt(p, '#sd')[:200]); shot(p, 'tea_nocls'); li.end(p, 'nocls')


def t_phone():
    """폭 여덟: 넘침 없음 · 줄 52(넓은 창 46) · 다 보이고 안 가림 · 손가락으로 눌러 열림"""
    with li.Run() as R:
        for w, h in ((320, 640), (344, 882), (360, 740), (390, 844), (430, 932), (740, 360), (820, 1180), (1024, 768)):
            for who in (('benjamin', 'joey') if w in (320, 390) else ('benjamin',)):
                c, p = go(R, who, w, h, wait=700); f = p.tap if w < 1000 else p.click
                for t in ('오늘', '강의'):
                    tab(p, t); p.evaluate("() => { const e = document.querySelector('.demo'); if (e) e.remove(); window.scrollTo(0, 0); }"); f(UP); p.wait_for_timeout(200); s = p.evaluate(SEEN); n = 3 if who == 'joey' else 4; ht = '52' if w <= 760 else '46'
                    ck(s['it'] == [ht] * n and s['in'] and s['over'] <= 0 and s['gap'] == 10, '%d×%d %s %s' % (w, h, who, t), s); shot(p, 'w%d_%s_%s' % (w, who, 'today' if t == '오늘' else 'lec')); p.keyboard.press('Escape'); p.wait_for_timeout(450)
                f(UP); p.wait_for_timeout(120); f(LST + ' [data-act=upDoc]'); p.wait_for_timeout(450); ck(txt(p, '#sd-t') == '수업 자료 올리기' and p.locator('#main .menu').count() == 0, '%d %s · 눌러서 수업 자료' % (w, who), txt(p, '#sd-t')); ck(not p._er and not p._con, '오류 없음', (p._er, p._con)); c.close()
        # 글자를 두 배로 키운 폰: 줄이 접혀도 창 안
        c, p = go(R, w=360, h=740); p.add_style_tag(content='.up-m [role=menuitem]{font-size:28px!important;line-height:34px!important}.up-m .mk{font-size:24px!important;line-height:30px!important}'); p.evaluate("() => { const e = document.querySelector('.demo'); if (e) e.remove(); }"); p.tap(UP); p.wait_for_timeout(200); s = p.evaluate(SEEN); shot(p, 'big'); ck(s['box'][0] >= 0 and s['box'][2] <= 360 and s['over'] <= 0 and not any('가림' in x for x in s['it']), '글자를 키워도 옆으로 안 넘침', s); li.end(p, 'phone')


def t_doc():
    """«오늘»에서 사진 두 장을 골라 끝까지 올림 · 고른 파일은 닫았다 열어도 그대로"""
    with li.Run() as R:
        c, p = go(R); op(p, '수업 자료'); p.set_input_files('#lt-file', [li.f('IMG_2031.jpg'), li.f('IMG_2032.jpg')]); p.wait_for_function("() => document.querySelector('#sd .pdc') && !document.querySelector('#sd .pdc.up')", timeout=30000); p.locator('#sd input[type=text]').first.fill('수업 판서'); p.click('#sd .x'); p.wait_for_timeout(300)
        ck(foc(p) == 'upMenu', '닫으면 단추로', foc(p)); op(p, '수업 자료'); ck('아까 고른 파일이에요' in txt(p, '#sd') and p.locator('#sd .pdc').count() == 1 and p.locator('#sd input[type=text]').first.input_value() == '수업 판서', '다시 열면 고른 파일과 이름 그대로', txt(p, '#sd')[:200])
        p.locator('#sd [data-act=ltCls]').first.click(); p.wait_for_timeout(150); p.click('#sd [data-act=ltDput]'); p.wait_for_function("() => /올렸어요/.test((document.querySelector('#sd-t')||{}).textContent||'')", timeout=20000); p.wait_for_timeout(400); shot(p, 'doc_done'); ck('수업 판서' in txt(p, '#sd'), '올렸어요', txt(p, '#sd')[:160])
        p.click('#sd [data-act=ltAgain]'); p.wait_for_timeout(300); ck(txt(p, '#sd-t') == '수업 자료 올리기' and p.locator('#sd .pdc').count() == 0, '«하나 더 올리기» = 빈 창', txt(p, '#sd')[:120]); p.click('#sd .x'); p.wait_for_timeout(300); ck(h1(p) == '오늘' and foc(p) == 'upMenu', '끝나면 «오늘» 그대로 · 단추로', (h1(p), foc(p)))
        tab(p, '강의'); ck('수업 판서' in txt(p, 'tr.lr[data-row^="doc:"]') or '수업 판서' in txt(p, '#main'), '«강의»에 올린 자료 줄', txt(p, '#main')[:200]); li.end(p, 'doc')


def t_put():
    """«오늘»에서 듣기 · 세트를 끝까지 올림"""
    with li.Run() as R:
        c, p = go(R); op(p, '듣기'); p.locator('#sd [data-act=ltYr]').nth(1).click(); p.wait_for_timeout(200); p.locator('#sd [data-act=ltAud]').first.click(); p.wait_for_timeout(200); nm = [x[1:] for x in chips(p, 'ltAud') if x.startswith('*')]
        p.locator('#sd [data-act=ltCls]').first.click(); p.wait_for_timeout(150); p.click('#lt-go'); p.wait_for_selector('#sd .lt-ok', timeout=8000); p.wait_for_timeout(300); s = txt(p, '#sd'); ck('올렸어요' in s and '듣기' in s and '지금부터 보여요' in s, '듣기 올렸어요', (nm, s[:200])); shot(p, 'lis_done')
        p.click('#sd [data-act=sdClose].fill'); p.wait_for_timeout(400); ck(h1(p) == '오늘' and foc(p) == 'upMenu', '듣기 뒤 «오늘» 그대로', (h1(p), foc(p))); tab(p, '세트'); on = txt(p, '#main .sx-it.on'); ck('듣기' in on, '«세트»에 가면 올린 듣기가 골라져 있음', on)
        tab(p, '오늘'); op(p, '어휘 · 구문'); p.fill('#sd-txt', 'fog\t안개\ndew\t이슬\nmist\t엷은 안개'); p.wait_for_timeout(300); p.fill('#sd-title', '올리기 시험 어휘'); p.locator('#sd [data-act=sxCls]').first.click(); p.wait_for_timeout(200); p.click('#sd [data-act=sxSave]'); p.wait_for_timeout(1500); shot(p, 'set_done')
        ck(h1(p) == '세트' and '올리기 시험 어휘' in txt(p, '#main'), '세트는 저장하면 «세트»로 가서 보임(전과 같음)', (h1(p), txt(p, '#main')[:200])); li.end(p, 'put')


def t_late():
    """부품이 늦게 옴 · 못 받음 · 목록이 부품보다 더 늦음"""
    with li.Run() as R:
        js = rd('class-lis-t.js')
        H = []   # 붙잡아 둔 요청 · give() 로 놓아줌
        def slow(r): H.append(r)
        def give(p, body=js):
            for i in range(40):
                if H: break
                p.wait_for_timeout(50)
            assert H, '부품을 받으러 가지 않음'
            while H: H.pop(0).fulfill(status=200, content_type='text/javascript; charset=utf-8', body=body)
            p.wait_for_function('() => !!window.LecLisT', timeout=8000); p.wait_for_timeout(900)
        for nm, act, ti in (('수업 자료', 'upDoc', '수업 자료 올리기'), ('듣기', 'upLis', '듣기 올리기')):
            c, p = go(R, js=slow, wait=100, lt=False); p.click(UP); p.wait_for_timeout(80); a = items(p); p.click(LST + ' [data-act=%s]' % act); p.wait_for_timeout(120); z = p.locator('#sd').is_hidden(); give(p); ck(a == FOUR and z and txt(p, '#sd-t') == ti and p.locator('#sd .lt-tabs').count() == 1, '부품이 오기 전에 «%s» = 오는 대로 열림 · 갈래도 붙음' % nm, (a, z, txt(p, '#sd')[:160])); ck(act == 'upDoc' or len(chips(p, 'ltAud')) >= 1, '듣기 시험도 채워짐', txt(p, '#sd')[:200]); li.end(p, 'late ' + act); c.close()
        # 연 채로 부품이 옴 = 목록은 그대로 열려 있고 누를 수 있음
        c, p = go(R, js=slow, wait=100, lt=False); p.click(UP); p.wait_for_timeout(80); give(p); ck(items(p) == FOUR and p.locator('.pgh.mn').count() == 1, '연 채로 부품이 와도 목록은 그대로', items(p)); s = p.evaluate(SEEN); ck(s['in'] and not any('가림' in x for x in s['it']), '안 가림', s); p.click(LST + ' [data-act=upDoc]'); p.wait_for_timeout(450); ck(txt(p, '#sd-t') == '수업 자료 올리기', '그대로 눌러 열림', txt(p, '#sd-t')); li.end(p, 'late open'); c.close()
        # 작은 폰에서 앱을 열자마자 누름 = 쪽이 새로 그려져도 목록 자리와 초점이 그대로
        c, p = go(R, w=320, h=640, js=slow, wait=100, lt=False); p.evaluate("() => { const e = document.querySelector('.demo'); if (e) e.style.display = 'none'; }"); p.focus(UP); p.keyboard.press('ArrowDown'); p.keyboard.press('ArrowDown'); p.wait_for_timeout(120); a = p.evaluate(SEEN); f0 = foc(p)
        p.evaluate("() => { document.querySelector('.pgh h1').__k = 1; const st = document.createElement('style'); st.textContent = '.demo{display:none}'; document.head.appendChild(st); }"); give(p); b = p.evaluate(SEEN); k = p.evaluate("() => document.querySelector('.pgh h1').__k"); ck(k is None, '부품이 와서 쪽이 새로 그려짐', k); ck(a['in'] and b['in'] and a['box'] == b['box'] and f0 == foc(p) == 'upDoc', '새로 그려져도 목록 자리와 초점 그대로', (a['box'], b['box'], f0, foc(p))); p.keyboard.press('Enter'); p.wait_for_timeout(450); ck(txt(p, '#sd-t') == '수업 자료 올리기', '그대로 Enter 로 열림', txt(p, '#sd-t')); li.end(p, 'late small'); c.close()
        # 못 받음 → 까닭 → 다시 누르면 열림
        c, p = go(R, js=lambda r: r.abort(), wait=700, lt=False); op(p); a = items(p); p.click(LST + ' [data-act=upLis]'); p.wait_for_timeout(500); m = txt(p, '#toast'); ck(a == FOUR and '열지 못했어요. 인터넷을 확인하고 한 번 더 눌러 주세요' in m and p.locator('#sd').is_hidden(), '부품을 못 받으면 까닭을 말함', (a, m)); shot(p, 'late_x')
        c.unroute('**/class-lis-t.js*'); op(p, '듣기'); p.wait_for_timeout(900); ck(txt(p, '#sd-t') == '듣기 올리기' and len(chips(p, 'ltAud')) >= 1, '한 번 더 누르면 받아서 열림', txt(p, '#sd')[:200]); ck(not p._er, '오류 없음', p._er); c.close()
        # 기다리는 동안: 한마디 하고 초점은 단추로 · 열리면 그 말은 거둠
        c, p = go(R, js=slow, wait=100, lt=False); op(p); p.click(LST + ' [data-act=upDoc]'); p.wait_for_timeout(150); a = (txt(p, '#toast'), p.get_attribute('#toast', 'class'), foc(p)); give(p); ck(a[0] == '여는 중이에요' and ' on' in a[1] and a[2] == 'upMenu' and txt(p, '#sd-t') == '수업 자료 올리기' and ' on' not in p.get_attribute('#toast', 'class'), '기다리는 동안 «여는 중이에요» · 초점은 단추 · 열리면 거둠', (a, p.get_attribute('#toast', 'class'))); li.end(p, 'late say'); c.close()
        # 기다리는 사이 다른 것을 누름 = 끼어들지 않음(마지막에 누른 것만)
        c, p = go(R, js=slow, wait=100, lt=False); op(p); p.click(LST + ' [data-act=upLis]'); p.wait_for_timeout(80); op(p, '수업 영상'); give(p); ck(txt(p, '#ed-t') == '수업 영상 올리기' and p.locator('#sd').is_hidden(), '사이에 연 창을 밀어내지 않음', (txt(p, '#ed-t'))); li.end(p, 'late other'); c.close()
        c, p = go(R, js=slow, wait=100, lt=False); op(p); p.click(LST + ' [data-act=upLis]'); p.wait_for_timeout(80); op(p, '수업 영상'); p.click('#ed .x'); p.wait_for_timeout(100); give(p); ck(p.locator('#ed').is_hidden() and p.locator('#sd').is_hidden(), '사이에 다른 창을 열었다 닫았으면 열지 않음'); li.end(p, 'late closed'); c.close()
        c, p = go(R, js=slow, wait=100, lt=False); op(p); p.click(LST + ' [data-act=upDoc]'); p.wait_for_timeout(80); tab(p, '질문'); give(p); ck(h1(p) == '질문' and p.locator('#sd').is_hidden(), '사이에 다른 쪽으로 갔으면 열지 않음', h1(p)); li.end(p, 'late tab'); c.close()
        c, p = go(R, js=slow, wait=100, lt=False); op(p); p.click(LST + ' [data-act=upDoc]'); p.wait_for_timeout(80); op(p); p.click(LST + ' [data-act=upLis]'); p.wait_for_timeout(80); give(p); ck(txt(p, '#sd-t') == '듣기 올리기', '이름을 바꿔 누르면 나중 것', txt(p, '#sd-t')); li.end(p, 'late two'); c.close()
        c, p = go(R, js=slow, wait=100, lt=False); op(p); p.click(LST + ' [data-act=upLis]'); p.wait_for_timeout(80); op(p); give(p); ck(items(p) == FOUR and p.locator('#sd').is_hidden(), '목록을 다시 열어 둔 채 오면 목록만', items(p)); p.click(LST + ' [data-act=upDoc]'); p.wait_for_timeout(450); ck(txt(p, '#sd-t') == '수업 자료 올리기' and p.locator('#main .menu').count() == 0, '거기서 고른 것이 바로 열림', txt(p, '#sd-t')); li.end(p, 'late again'); c.close()
        c, p = go(R, js=slow, wait=100, lt=False); op(p); p.click(LST + ' [data-act=upLis]'); p.wait_for_timeout(80); op(p); p.keyboard.press('Escape'); p.wait_for_timeout(80); give(p); ck(off(p) and p.locator('#sd').is_hidden(), '다시 연 목록을 Esc 로 닫았으면 열지 않음'); li.end(p, 'late esc'); c.close()
        # 새 화면에 옛 부품이 늦게 옴 = 멈추지 않고 갈래가 든 영상 창
        a = ', can: can, go: go,'; assert js.count(a) == 1
        c, p = go(R, js=slow, wait=100, lt=False); op(p); p.click(LST + ' [data-act=upDoc]'); p.wait_for_timeout(80); give(p, js.replace(a, ',')); ck(txt(p, '#ed-t') == '수업 영상 올리기' and p.locator('#ed [data-act=ltTab][data-v=doc]').count() == 1, '옛 부품이 늦게 와도 멈추지 않음', txt(p, '#ed-t')); li.end(p, 'late old'); c.close()
        # 목록(시험)이 창보다 늦게 옴 = 저절로 채워짐 · 못 받으면 까닭(시험이 놓아줄 때까지 기다림)
        g = "T.noLis ? null : call('lec_aud_list')"; assert js.count(g) == 1
        for bad in (False, True):
            c, p = go(R, 'joey', js=js.replace(g, "T.noLis ? null : new Promise(function (y) { if (window.__au === 1) y(); else (window.__au = window.__au || []).push(y); }).then(function () { return %s; })" % ("{ ok: false, err: 'network' }" if bad else "call('lec_aud_list')")), wait=150); op(p, '듣기'); s0 = txt(p, '#sd'); p.evaluate("() => { const a = window.__au; window.__au = 1; a.forEach((f) => f()); }"); p.wait_for_timeout(500); s1 = txt(p, '#sd')
            ck('불러오는 중이에요' in s0 and (('시험 목록을 불러오지 못했어요' in s1) if bad else (len(chips(p, 'ltAud')) >= 1 and [x for x in chips(p, 'ltGr') if x.startswith('*')] == ['*고1'])), '시험 목록이 늦으면 ' + ('못 받은 까닭을 말함' if bad else '오는 대로 채움 · 맡은 학년도 골라 둠'), (s0[:120], s1[:200], chips(p, 'ltGr'))); ck(not p._er, '오류 없음', p._er); c.close()
        print('late ○', li.OK[0], '✕', li.OK[1])


def t_old():
    """듣기 · 수업 자료가 없는 옛 서버 = 쓸 수 있는 이름만"""
    with li.Run() as R:
        c, p = go(R, lis='&lis=0'); op(p); ck(items(p) == [FOUR[0], FOUR[3]], '옛 서버 · 원장님', items(p)); p.keyboard.press('Escape'); op(p, '수업 영상'); ck(txt(p, '#ed-t') == '수업 영상 올리기' and p.locator('.lt-tabs').count() == 0, '갈래 없음', txt(p, '#ed-t')); li.end(p, 'old'); c.close()
        c, p = go(R, 'joey', lis='&lis=0'); op(p); ck(items(p) == FOUR[:1], '옛 서버 · 다른 선생님', items(p)); li.end(p, 'old joey'); c.close()
        s = rd('class-mock.js')
        for f in ('aud_list', 'lis_put', 'lis_del', 'lis_list', 'lis_staff'): a = 'STAFF.lec_%s = liStf(' % f; assert s.count(a) == 1, a; s = s.replace(a, a.replace('liStf', 'liAdm'))
        c, p = go(R, 'joey', mock=s); op(p); ck(items(p) == FOUR[:2], '듣기를 원장님께만 여는 서버 · 다른 선생님 = 듣기 없음', items(p)); li.end(p, 'old shut')


def t_mix():
    """올리는 순간: 열어 둔 옛 화면에 새 부품 · 새 화면에 옛 부품"""
    with li.Run() as R:
        js = rd('class-lis-t.js'); a = ', can: can, go: go,'; assert js.count(a) == 1
        c, p = go(R, js=js.replace(a, ',')); op(p); ck(items(p) == FOUR, '새 화면 + 옛 부품 = 이름은 다 보임', items(p)); p.keyboard.press('Escape'); op(p, '수업 자료'); ck(txt(p, '#ed-t') == '수업 영상 올리기' and p.locator('#ed [data-act=ltTab][data-v=doc]').count() == 1 and not p._er, '눌러도 멈추지 않고 갈래가 든 창이 열림', (txt(p, '#ed-t'), p._er)); c.close()
        o = os.environ.get('HIS_UP_OLD') or ''; o = open(o, encoding='utf-8').read() if os.path.isfile(o) else subprocess.run(['git', '-C', li.REPO, 'show', '1560b91c:class-admin.html'], capture_output=True).stdout.decode('utf-8')
        ck('새 강의' in o and 'upMenu' not in o, '옛 화면(이 단추가 생기기 전 판)을 찾음', len(o))
        for who in ('benjamin', 'joey'):
            c, p = go(R, who, page=o); p.click('#main [data-act=newLec]'); p.wait_for_timeout(400); a = txt(p, '#ed-t'); p.click('#ed [data-act=ltTab][data-v=doc]'); p.wait_for_timeout(300); b = txt(p, '#sd-t'); p.click('#sd [data-act=ltTab][data-v=vid]'); p.wait_for_timeout(300); ck(a == '새 강의' and b == '수업 자료 올리기' and txt(p, '#ed-t') == '새 강의', who + ' · 옛 화면 + 새 부품 = 하던 대로 됨', (a, b)); li.end(p, 'old+new'); c.close()


def t_keep():
    """주소를 붙여 넣어 바로 열기 · 쓰던 칸 · 메뉴를 연 채 붙여 넣기"""
    PASTE = "(t) => { const d = new DataTransfer(); d.setData('text', t); document.body.dispatchEvent(new ClipboardEvent('paste', { clipboardData: d, bubbles: true, cancelable: true })); }"
    with li.Run() as R:
        c, p = go(R); p.evaluate(PASTE, 'https://youtu.be/dQw4w9WgXcQ'); p.wait_for_timeout(500); m = txt(p, '#toast'); ck(txt(p, '#ed-t') == '수업 영상 올리기' and 'dQw4w9WgXcQ' in p.input_value('#ed-yt') and '수업 영상 올리기를 열었어요 · Esc 닫기' in m, '링크를 붙여 넣으면 바로 열림 · 알림 글', (txt(p, '#ed-t'), m)); shot(p, 'paste')
        p.fill('#ed-title', '쓰던 제목'); p.keyboard.press('Escape'); p.wait_for_timeout(300); p.locator(UP).click(); p.wait_for_timeout(120); p.click(LST + ' [data-act=newLec]'); p.wait_for_timeout(450); ck(p.input_value('#ed-title') == '쓰던 제목' and '지난번에 쓰던 칸이에요' in txt(p, '#ed'), '«올리기» → 수업 영상 = 쓰던 칸 그대로', p.input_value('#ed-title')); p.click('#ed [data-act=edKeepDel]'); p.wait_for_timeout(300); v = p.input_value('#ed-title'); p.click('#ed .x'); p.wait_for_timeout(200); ck(v == '' and foc(p) == 'upMenu', '지난 칸을 지운 뒤 닫아도 초점은 «올리기»', (v, foc(p)))
        op(p); p.click(LST + ' [data-act=newLec]'); p.wait_for_timeout(300); p.fill('#ed-yt', 'https://youtu.be/dQw4w9WgXcQ'); p.fill('#ed-title', '연습 영상'); p.fill('#ed-dur', '12:30'); p.locator('#ed [data-act=edCls]:not([disabled])').first.click(); p.click('#ed [data-act=edSave]'); p.wait_for_selector('#ed-ntt', timeout=20000); a = foc(p); p.click('#ed .x'); p.wait_for_timeout(300); ck(a == 'ntCopy' and foc(p) == 'upMenu' and p.locator('#ed').is_hidden() and p.locator('#main', has_text='연습 영상').count() == 1, '영상을 끝까지 올리고 공지 카드를 닫아도 초점은 «올리기»', (a, foc(p)))
        op(p); p.evaluate(PASTE, 'https://youtu.be/dQw4w9WgXcQ'); p.wait_for_timeout(300); ck(p.locator(LST).count() == 1 and (p.locator('#ed').is_hidden()), '목록을 연 동안에는 붙여 넣기로 창이 겹쳐 열리지 않음(전과 같은 규칙)', txt(p, '#ed-t')); p.keyboard.press('Escape'); li.end(p, 'keep')


class WK(li.Run):   # 아이폰 사파리와 같은 엔진
    def __enter__(self): super().__enter__(); self.br.close(); self.br = self.pw.webkit.launch(); return self


def t_wk():
    """아이폰(손가락): 네 줄이 다 보임 · 첫 줄을 칠하지 않음 · 누를 수 없는 글자나 빈 곳을 눌러도 닫힘(줄의 «…»도) · 다른 단추는 누른 대로 · 네 창"""
    BLANK = """() => { for (let y = innerHeight - 20; y > 60; y -= 14) for (let x = 5; x < innerWidth; x += 9) { const e = document.elementFromPoint(x, y); if (e && e.closest('#app') && !e.closest('[data-act],[data-tab],[role],a,button,input,label,select,.menu')) return [x, y]; } return null; }"""
    with WK() as R:
        for nm, vp in (('아이폰 14', None), ('폭 320', {'width': 320, 'height': 568}), ('아이패드', {'width': 820, 'height': 1180})):
            k = dict(R.pw.devices['iPhone 14']); k.pop('default_browser_type', None)
            if vp: k['viewport'] = vp; k.pop('screen', None)
            c = R.br.new_context(locale='ko-KR', color_scheme='light', service_workers='block', **k); c.route('**/*', lambda r: r.continue_() if r.request.url.startswith((R.url, 'data:', 'blob:')) else r.abort())
            c.add_init_script("try { if (!localStorage.getItem('hc-set-cls')) localStorage.setItem('hc-set-cls', '*'); } catch (e) {}")   # FD1 «모든 세트»에서 시작
            p = c.new_page(); p.set_default_timeout(20000); er = []; p.on('pageerror', lambda e: er.append(str(e)[:300]))
            def tp(s, n=0): p.locator(s).nth(n).tap(); p.wait_for_timeout(250)
            p.goto(R.url + 'class-admin.html?demo=1&t=1&lis=1'); p.wait_for_selector('.tabs .ni'); p.wait_for_function('() => !!window.LecLisT'); p.wait_for_timeout(900)
            w0 = p.evaluate('() => document.documentElement.scrollWidth - innerWidth')   # 아이패드 세로는 쪽 머리 띠 때문에 전부터 4px 넘침 → 목록을 열어도 더 넘치지 않는지를 봄
            tp(UP); s = p.evaluate(SEEN); ck(items(p) == FOUR and s['it'] == ['46' if nm == '아이패드' else '52'] * 4 and s['in'] and s['over'] <= max(0, w0), nm + ' · 네 줄이 다 보임 · 옆으로 더 넘치지 않음', (w0, s)); ck(bg(p, 0) == 'rgba(0, 0, 0, 0)', nm + ' · 손가락으로 열면 첫 줄을 칠하지 않음', bg(p, 0)); shot(p, 'wk_%d' % (vp or {'width': 390})['width'])
            tp('.pgh h1'); ck(off(p), nm + ' · 제목 글자를 눌러도 닫힘'); tp(UP); b = p.evaluate(BLANK); p.touchscreen.tap(*b); p.wait_for_timeout(250); ck(off(p), nm + ' · 빈 곳을 눌러도 닫힘', b)
            tp(UP); tp('.tabs .ni', 1); ck(h1(p) == '강의' and off(p), nm + ' · 연 채로 다른 쪽을 누르면 닫히고 그 쪽으로', h1(p)); tp('#main [data-act=rowMenu]'); n = p.locator('#main .menu').count(); tp('.pgh h1'); ck(n == 1 and off(p), nm + ' · 줄의 «…» 목록도 바깥 글자를 누르면 닫힘', n)
            p.evaluate("() => { const s = document.createElement('style'); s.id = 'sh'; s.textContent = '#main .pgh ~ *{display:none!important}'; document.head.appendChild(s); }"); tp(UP); h = p.evaluate("() => [document.getElementById('app').firstElementChild.getBoundingClientRect().bottom, innerHeight - 24]"); p.touchscreen.tap(30, h[1]); p.wait_for_timeout(250); ck((h[0] < h[1] or nm != '아이패드') and off(p), nm + ' · 올린 것이 없어 쪽이 짧아도 아래 빈 곳을 누르면 닫힘', h); p.evaluate("() => document.getElementById('sh').remove()")
            for m, sel, t in (('수업 자료', '#sd', '수업 자료 올리기'), ('듣기', '#sd', '듣기 올리기'), ('수업 영상', '#ed', '수업 영상 올리기'), ('어휘 · 구문', '#sd', '새 세트')):
                tp(UP); p.locator(LST + ' [role=menuitem]', has_text=m).first.tap(); p.wait_for_timeout(450); ck(txt(p, sel + '-t') == t and off(p), nm + ' · ' + m + ' → ' + t, txt(p, sel + '-t')); tp(sel + ' .x')
            ck(not er, nm + ' · 오류 없음', er); c.close()


ALL = {'목록': t_list, '자판': t_key, '열기': t_open, '아이폰': t_wk, '선생님': t_tea, '폰': t_phone, '자료끝까지': t_doc, '듣기세트끝까지': t_put, '늦은부품': t_late, '옛서버': t_old, '옛것새것': t_mix, '이어서': t_keep}
if __name__ == '__main__':
    want = [a for a in sys.argv[1:] if a in ALL] or list(ALL); q = list(want); run = []; fail = []
    if len(want) == 1: ALL[want[0]](); sys.exit(1 if li.OK[1] else 0)
    while q or run:   # 둘씩 함께(서로 물들지 않게 하나씩 따로 켬)
        while q and len(run) < 2: n = q.pop(0); run.append((n, subprocess.Popen([sys.executable, '-X', 'utf8', os.path.abspath(__file__), n], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace')))
        n, p = run.pop(0); o = p.communicate(timeout=300)[0] or ''; no = [x for x in o.split('\n') if x.startswith('✕')]
        print(('○ ' if not no and not p.returncode else '✕ ') + n, '· 맞음 %d' % sum(x.startswith('○') for x in o.split('\n')), '' if not p.returncode or no else o[-300:]); [print('   ', x[:300]) for x in no]
        if no or p.returncode: fail.append(n)
    print('끝:', '모두 맞음' if not fail else fail); sys.exit(1 if fail else 0)
