"""히즈클래스 듣기 «다음 문제 듣기» 화면 시험 · 연습 서버(?demo=1&lis=1)
python _check/class_nq_e2e.py            (전부 · 4분쯤)
python _check/class_nq_e2e.py 넘기기 끝   (이름이 든 것만)
- 이름: 넘기기 · 누름 · 그대로 · 이어서 · 끝 · 중학 · 보기만 · 선생님 · 화면
- 소리 · 그림 · 문항은 모두 연습용으로 직접 지은 것 · 바깥 요청은 막음 · HIS_LI_SHOTS=폴더 면 그림을 남김
"""
import sys, os, subprocess
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import class_li_e2e as L
from class_li_e2e import Run, txt, shot

PRE = "(() => { const A = window.Audio; window.Audio = function () { const a = new A(); window.__au = a; return a; }; })();"
OPEN = '#setGrp .srow[data-act=s1lis]'
AU = "() => { const a = window.__au; return a ? { t: a.currentTime, p: a.paused } : { t: -1, p: true }; }"
GO = '#lsF [data-l=go]'
# 아래 칸이 어디 있는지: 고르는 칸 바로 다음 = '위' · 맨 끝 = '끝'
AT = "() => { const f = document.getElementById('lsF'), a = document.getElementById('lsA'); return a.nextElementSibling === f ? '위' : (!f.nextElementSibling ? '끝' : '딴 곳'); }"
BAD = []


def ck(n, c, x=''):
    print(('○ ' if c else '✕ ') + n, '' if c else x)
    if not c: BAD.append(n)


def go(R, **kw):
    q = kw.pop('q', '&lis=1'); name = kw.pop('name', '김하늘')
    c, p = R.page(q=q, pre=PRE, **kw); R.login(p, name); p.click(OPEN); p.wait_for_selector('.lisw #lsA'); p.wait_for_timeout(200)
    return c, p


def play(p):
    p.click('#lsP'); p.wait_for_function('() => window.__au && window.__au.currentTime > .3', timeout=7000)


def seek(p, t):
    p.evaluate('(t) => { __au.currentTime = t; }', t); p.wait_for_timeout(700)


def pick(p, v):
    p.click('#lsA [data-l=p%d]' % v)


def fin(p, c=None):
    ck('화면 오류 없음', not p._er and not p._con, (p._er, p._con))
    if c: c.close()


def t_go():
    """듣다가 고르면 단추 → 누르면 다음 문항 소리가 바로"""
    with Run() as R:
        c, p = go(R)
        ck('열었을 때 = 남은 문항 칸이 ①~⑤ 바로 아래', p.evaluate(AT) == '위' and '17문항 남았어요' in txt(p, '#lsF') and p.locator(GO).count() == 0, (p.evaluate(AT), txt(p, '#lsF')))
        play(p); ck('안 고르면 단추 없음', p.locator(GO).count() == 0)
        y0 = p.evaluate("() => document.getElementById('lsN').getBoundingClientRect().top + scrollY")
        pick(p, 3); p.wait_for_timeout(60)
        ck('고르면 바로 «다음 문제 듣기»', txt(p, '#lsF').strip(' |') == '다음 문제 듣기' and p.evaluate(AT) == '위', txt(p, '#lsF'))
        y1 = p.evaluate("() => document.getElementById('lsN').getBoundingClientRect().top + scrollY"); ck('아래 칸이 안 움직임', abs(y1 - y0) < .6, (y0, y1))
        b = p.evaluate("() => { const r = document.querySelector('#lsF [data-l=go]').getBoundingClientRect(); return [r.width, r.height, r.bottom <= innerHeight]; }"); ck('손가락 크기 · 화면 안', b[1] >= 44 and b[0] > 200 and b[2], b)
        p.wait_for_timeout(500); shot(p, 'nq_1_picked'); a = p.evaluate(AU); ck('누르기 전에는 1번 소리가 그대로', not a['p'] and a['t'] < 12 and txt(p, '#lsC') == '1 / 17', a)
        p.click(GO); p.wait_for_timeout(450); a = p.evaluate(AU)
        ck('누르면 2번 소리가 처음부터', not a['p'] and 12 <= a['t'] < 13.2 and txt(p, '#lsC') == '2 / 17' and '2번 듣는 중' in txt(p, '.lsp'), (a, txt(p, '#lsC'), txt(p, '.lsp')))
        ck('안 고른 문항 = 단추가 사라지고 남은 문항', p.locator(GO).count() == 0 and '16문항 남았어요' in txt(p, '#lsF'), txt(p, '#lsF')); shot(p, 'nq_2_next')
        p.wait_for_timeout(400)
        # 답을 빨리 두 번 누름 = 안 넘어감
        p.evaluate("() => { document.querySelector('#lsA [data-l=p1]').click(); const g = document.querySelector('#lsF [data-l=go]'); if (g) g.click(); }"); p.wait_for_timeout(300)
        ck('답을 누르자마자 겹쳐 눌린 것은 안 받음', txt(p, '#lsC') == '2 / 17' and p.locator(GO).count() == 1, txt(p, '#lsC'))
        # 단추를 두 번 누름 = 한 문항만
        p.wait_for_timeout(300); p.evaluate("() => { document.querySelector('#lsF [data-l=go]').click(); const g = document.querySelector('#lsF button'); if (g) g.click(); }"); p.wait_for_timeout(500); a = p.evaluate(AU)
        ck('단추를 두 번 눌러도 한 문항만', txt(p, '#lsC') == '3 / 17' and 24 <= a['t'] < 25.4, (a, txt(p, '#lsC')))
        # 답을 바꿈
        p.wait_for_timeout(300); pick(p, 5); p.wait_for_timeout(500); pick(p, 2); p.wait_for_timeout(420); ck('답을 바꿔도 머묾 · 단추 그대로', txt(p, '#lsC') == '3 / 17' and p.locator(GO).count() == 1 and p.get_attribute('#lsA [data-l=p2]', 'aria-pressed') == 'true')
        # 멈추고 나서도 누를 수 있음
        p.click('#lsP'); p.wait_for_timeout(300); ck('멈춰도 단추가 남음', p.evaluate(AU)['p'] and p.locator(GO).count() == 1, txt(p, '#lsF'))
        p.click(GO); p.wait_for_timeout(500); a = p.evaluate(AU); ck('멈춘 채 눌러도 다음 문항이 들림', not a['p'] and 36 <= a['t'] < 37.4 and txt(p, '#lsC') == '4 / 17', (a, txt(p, '#lsC')))
        # 글쇠(태블릿 · 컴퓨터)
        p.wait_for_timeout(300); p.evaluate('() => document.activeElement && document.activeElement.blur()'); p.keyboard.press('4'); p.wait_for_timeout(450); p.keyboard.press('Enter'); p.wait_for_timeout(450); a = p.evaluate(AU)
        ck('글쇠 4 · 엔터 = 고르고 다음', txt(p, '#lsC') == '5 / 17' and 48 <= a['t'] < 49.6, (a, txt(p, '#lsC')))
        p.wait_for_timeout(2300); p.reload(); p.wait_for_selector('.lisw #lsA'); p.wait_for_timeout(400)
        ck('고른 답 넷이 그대로 · 듣던 5번', p.locator('#lsN b').count() == 4 and txt(p, '#lsC') == '5 / 17', (p.locator('#lsN b').count(), txt(p, '#lsC')))
        fin(p, c)


def mid(p, q):
    b = p.locator(q).bounding_box(); return b['x'] + b['width'] / 2, b['y'] + b['height'] / 2


def t_tap():
    """진짜 손가락처럼 같은 자리를 누름: 문항마다 그림 높이가 달라, 넘어간 뒤 같은 자리에 번호 칸이나 답이 옴"""
    with Run() as R:
        c, p = go(R); play(p); no = []; n0 = p.locator('#lsN b').count()
        for i in range(12):
            g = (150, 400, 600)[i % 3]; pick(p, 3); p.wait_for_timeout(420)
            if not p.locator(GO).count(): no.append((i + 1, '단추 없음', txt(p, '#lsC'))); break
            x, y = mid(p, GO); p.touchscreen.tap(x, y); p.wait_for_timeout(g); p.touchscreen.tap(x, y); p.wait_for_timeout(max(60, 780 - g)); a = p.evaluate(AU)
            if txt(p, '#lsC') != '%d / 17' % (i + 2) or p.locator('#lsA [aria-pressed=true]').count() or not 12 * (i + 1) <= a['t'] < 12 * (i + 1) + 1.8 or p.locator('.lisz').count(): no.append((i + 1, g, txt(p, '#lsC'), a))
        ck('단추를 같은 자리에 두 번(0.15 · 0.4 · 0.6초) 열두 문항 = 한 문항씩만 · 답이 저절로 안 들어감', not no and p.locator('#lsN b').count() == n0 + 12, no); fin(p, c)
        # 저절로 넘어간 바로 뒤에 단추 자리를 누름(1~3번은 비워 둠)
        c, p = go(R); play(p); no = []
        for d in (60, 200, 340, 420, 600):
            seek(p, 36.5); p.click('#lsN [data-l=n3]'); p.wait_for_timeout(150); pick(p, 3); p.wait_for_timeout(450); x, y = mid(p, GO); p.evaluate('() => { __au.currentTime = 47.3; }')
            p.wait_for_function("() => document.querySelector('#lsC').textContent.startsWith('5')", polling=20); p.wait_for_timeout(d); p.touchscreen.tap(x, y); p.wait_for_timeout(300)
            if txt(p, '#lsC') != '5 / 17' or p.locator('#lsA [aria-pressed=true]').count(): no.append((d, txt(p, '#lsC')))
        ck('저절로 넘어간 뒤 늦은 누름(0.06~0.6초) = 5번 그대로', not no, no); p.wait_for_timeout(500); pick(p, 5); p.wait_for_timeout(100)
        ck('그 뒤에 고르면 5번 답', p.get_attribute('#lsN [data-l=n4]', 'aria-label') == '5번 · 고른 답 5', p.get_attribute('#lsN [data-l=n4]', 'aria-label')); fin(p, c)
        # 멈춘 채 고름 = 단추가 번쩍이지 않고 다음 번호로
        c, p = go(R); play(p); p.click('#lsP'); p.wait_for_timeout(300)
        p.evaluate("() => { window.__f = []; new MutationObserver(() => window.__f.push(document.getElementById('lsF').innerText)).observe(document.getElementById('lsF'), { childList: true, subtree: true }); }")
        pick(p, 3); p.wait_for_timeout(700); f = p.evaluate('() => window.__f.join("/")'); ck('멈춘 채 고르면 2번으로 · 단추가 안 번쩍임', txt(p, '#lsC') == '2 / 17' and '다음 문제' not in f and '2번 듣기' in txt(p, '.lsp'), (txt(p, '#lsC'), f)); fin(p, c)
        # 누운 화면: 답을 누르면 화면이 올라가 단추가 손 밑으로 옴
        c, p = go(R, w=844, h=390); play(p); p.evaluate("() => scrollTo(0, document.querySelector('#lsA').getBoundingClientRect().bottom + scrollY - innerHeight + 2)"); p.wait_for_timeout(300)
        x, y = mid(p, '#lsA [data-l=p3]'); p.touchscreen.tap(x, y); p.wait_for_timeout(450); q = p.evaluate("([x, y]) => { const e = document.elementFromPoint(x, y); return e && e.closest('[data-l]') ? e.closest('[data-l]').getAttribute('data-l') : ''; }", [x, y]); p.touchscreen.tap(x, y); p.wait_for_timeout(300)
        ck('화면이 올라간 뒤 같은 자리를 또 누름 = 그대로', q == 'go' and txt(p, '#lsC') == '1 / 17', (q, txt(p, '#lsC'))); p.click(GO); p.wait_for_timeout(400); ck('그 뒤에는 넘어감', txt(p, '#lsC') == '2 / 17', txt(p, '#lsC')); fin(p, c)
        # 소리 주소를 다시 받는 사이(2초)에 다음 문제를 누름
        c, p = go(R); play(p); seek(p, 13); p.wait_for_timeout(200); p.click('#lsN [data-l=n1]'); p.wait_for_timeout(100); pick(p, 3); p.wait_for_timeout(450)
        p.evaluate("() => { const f = Lec.fileUrls; Lec.fileUrls = function () { const a = arguments; return new Promise(r => setTimeout(() => f.apply(Lec, a).then(r), 2000)); }; __au.dispatchEvent(new Event('error')); }"); p.wait_for_timeout(400); p.click(GO); p.wait_for_timeout(2900); a = p.evaluate(AU)
        ck('소리를 다시 잇는 사이에 눌러도 3번 그대로', txt(p, '#lsC') == '3 / 17' and not a['p'] and 24 <= a['t'] < 29, (txt(p, '#lsC'), a)); fin(p, c)


def t_same():
    """안 누르면 지금까지와 같음 · 교실(소리를 안 켬)에서는 안 나옴"""
    with Run() as R:
        c, p = go(R); play(p); pick(p, 3); p.wait_for_timeout(300); seek(p, 11.4); p.wait_for_timeout(1000)
        ck('안 누르면 소리가 2번에 닿을 때 저절로', txt(p, '#lsC') == '2 / 17' and p.locator(GO).count() == 0 and '16문항 남았어요' in txt(p, '#lsF'), (txt(p, '#lsC'), txt(p, '#lsF')))
        seek(p, 23.8); p.wait_for_timeout(600); ck('안 고른 문항은 잠깐 머묾 · 단추 없음', txt(p, '#lsC') == '2 / 17' and p.locator(GO).count() == 0, txt(p, '#lsC'))
        pick(p, 1); p.wait_for_timeout(700); a = p.evaluate(AU); ck('늦게 고르면 지금 듣는 문항으로 · 소리 그대로', txt(p, '#lsC') == '3 / 17' and a['t'] > 24.3, (a, txt(p, '#lsC')))
        # 지난 문항을 보러 감
        p.wait_for_timeout(500); p.click('#lsN [data-l=n0]'); p.wait_for_timeout(300); ck('듣던 문항이 아니면 단추 없음', txt(p, '#lsC') == '1 / 17' and p.locator(GO).count() == 0, txt(p, '#lsF'))
        pick(p, 4); p.wait_for_timeout(700); ck('지난 답을 고치면 듣던 문항으로', txt(p, '#lsC') == '3 / 17', txt(p, '#lsC'))
        p.click('#lsF [data-l=left]'); p.wait_for_timeout(400); ck('남은 문항 칸 = 첫 빈 문항', txt(p, '#lsC') == '3 / 17', txt(p, '#lsC'))
        # ↺ 와 가는 줄
        pick(p, 2); p.wait_for_timeout(300); p.click('#lsR'); p.wait_for_timeout(450); a = p.evaluate(AU); ck('다시 듣는 중에도 단추 · 3번 처음', p.locator(GO).count() == 1 and 24 <= a['t'] < 25.3, (a, txt(p, '#lsF')))
        b = p.locator('#lsK').bounding_box(); d = p.evaluate('() => __au.duration'); p.mouse.click(b['x'] + b['width'] * 61 / d, b['y'] + b['height'] / 2); p.wait_for_timeout(500)
        ck('가는 줄로 6번 = 단추 없음', txt(p, '#lsC') == '6 / 17' and p.locator(GO).count() == 0, (txt(p, '#lsC'), txt(p, '#lsF')))
        fin(p, c)
        # 교실 = 소리를 안 켬
        c, p = go(R); n = 0
        for i in range(6):
            pick(p, i % 5 + 1); p.wait_for_timeout(60); n += p.locator(GO).count(); p.wait_for_timeout(500)
        ck('교실(소리 안 켬) = 고르면 저절로 다음 번호 · 단추 없음', txt(p, '#lsC') == '7 / 17' and n == 0 and '11문항 남았어요' in txt(p, '#lsF'), (txt(p, '#lsC'), n)); shot(p, 'nq_room')
        fin(p, c)


def t_back():
    """나갔다 오기 · 소리 없이 고르다 나갔다 오기"""
    with Run() as R:
        # 들으며 고르다 나갔다 옴 = ▶ 가 듣던 자리부터(전에는 화면만 그 자리이고 소리는 1번부터)
        c, p = go(R); play(p); pick(p, 3); p.wait_for_timeout(300); seek(p, 30); p.wait_for_timeout(700); x = txt(p, '#lsC')
        p.click('.lisw [data-l=back]'); p.wait_for_selector(OPEN); p.wait_for_timeout(700); p.click(OPEN); p.wait_for_selector('.lisw #lsA'); p.wait_for_timeout(1200)
        ck('들으며 나갔다 옴 = 듣던 3번이 보임', x == '3 / 17' and txt(p, '#lsC') == '3 / 17', (x, txt(p, '#lsC'))); p.click('#lsP'); p.wait_for_timeout(1000); a = p.evaluate(AU)
        ck('▶ = 듣던 자리부터 들림', not a['p'] and 30 <= a['t'] < 34 and '3번 듣는 중' in txt(p, '.lsp') and txt(p, '#lsC') == '3 / 17', (a, txt(p, '.lsp')))
        p.wait_for_timeout(500); p.click('#lsP'); p.wait_for_timeout(1500); t0 = p.evaluate(AU)['t']; p.click('#lsP'); p.wait_for_timeout(500); a = p.evaluate(AU); ck('멈췄다 ▶ = 멈춘 자리', 0 <= a['t'] - t0 < 1, (t0, a)); fin(p, c)
        c, p = go(R)
        for i in range(3): pick(p, i + 1); p.wait_for_timeout(560)
        p.click('.lisw [data-l=back]'); p.wait_for_selector(OPEN); p.wait_for_timeout(700); p.click(OPEN); p.wait_for_selector('.lisw #lsA'); p.wait_for_timeout(300)
        ck('소리 없이 셋을 고르고 나갔다 옴 = 4번부터', txt(p, '#lsC') == '4 / 17' and p.locator('#lsN b').count() == 3 and p.locator(GO).count() == 0, (txt(p, '#lsC'), p.locator('#lsN b').count()))
        p.reload(); p.wait_for_selector('.lisw #lsA'); p.wait_for_timeout(400); ck('새로 고쳐도 4번', txt(p, '#lsC') == '4 / 17', txt(p, '#lsC'))
        play(p); a = p.evaluate(AU); ck('▶ = 4번 소리부터', 36 <= a['t'] < 38 and '4번 듣는 중' in txt(p, '.lsp'), (a, txt(p, '.lsp')))
        pick(p, 5); p.wait_for_timeout(400); a = p.evaluate(AU)
        p.click('.lisw [data-l=back]'); p.wait_for_selector(OPEN); p.wait_for_timeout(700); p.click(OPEN); p.wait_for_selector('.lisw #lsA'); p.wait_for_timeout(400)
        ck('들으며 고르고 나갔다 옴 = 듣던 4번 · 단추가 있음', txt(p, '#lsC') == '4 / 17' and p.locator(GO).count() == 1, (txt(p, '#lsC'), txt(p, '#lsF')))
        p.click(GO); p.wait_for_function('() => window.__au && !window.__au.paused && window.__au.currentTime > 48.2', timeout=7000); a = p.evaluate(AU); ck('누르면 5번 소리', 48 <= a['t'] < 50 and txt(p, '#lsC') == '5 / 17', (a, txt(p, '#lsC')))
        fin(p, c)


def t_end():
    """16·17번 · 앞의 빈 문항 · 다 고름 · 채점하기 자리"""
    with Run() as R:
        c, p = go(R); play(p)
        for i in range(17):   # 소리는 1번에 둔 채 6번만 비우고 14번까지 고름
            if i in (5, 14, 15, 16): continue
            p.click('#lsN [data-l=n%d]' % i); p.wait_for_timeout(60); pick(p, 2); p.wait_for_timeout(60)
        p.wait_for_timeout(500); seek(p, 169); p.wait_for_timeout(300)
        ck('15번', txt(p, '#lsC') == '15 / 17', (txt(p, '#lsC'), p.evaluate(AU))); pick(p, 4); p.wait_for_timeout(500)
        ck('15번을 고름 = 단추', p.locator(GO).count() == 1, txt(p, '#lsF')); p.click(GO); p.wait_for_timeout(500); a = p.evaluate(AU)
        ck('16번 소리', txt(p, '#lsC') == '16 / 17' and 180 <= a['t'] < 181.6, (a, txt(p, '#lsC'))); p.wait_for_timeout(300)
        # 16 · 17번 = 같은 대화: 16번을 고르면 17번이 저절로 · 단추가 깜빡이지 않음
        p.evaluate("() => { window.__f = []; new MutationObserver(() => window.__f.push(document.getElementById('lsF').innerText)).observe(document.getElementById('lsF'), { childList: true, subtree: true }); }")
        pick(p, 2); p.wait_for_timeout(700); s = p.evaluate('() => window.__f.join("/")')
        ck('16번을 고르면 17번(소리는 이어짐) · 단추 안 깜빡임', txt(p, '#lsC') == '17 / 17' and '다음 문제' not in s, (txt(p, '#lsC'), s)); a1 = p.evaluate(AU); ck('소리가 처음으로 안 돌아감', a1['t'] > a['t'] + .4, (a, a1))
        pick(p, 3); p.wait_for_timeout(500); ck('17번까지 고름 = 앞에 비운 «6번 듣기»', txt(p, GO) == '6번 듣기', txt(p, '#lsF')); seek(p, 209.2); p.wait_for_timeout(700)
        ck('소리가 끝까지 가도 그대로', p.evaluate('() => __au.ended') and txt(p, GO) == '6번 듣기' and txt(p, '#lsC') == '17 / 17', (p.evaluate(AU), txt(p, '#lsF'))); shot(p, 'nq_back6'); p.click(GO); p.wait_for_timeout(500); a = p.evaluate(AU)
        ck('비워 둔 6번으로', txt(p, '#lsC') == '6 / 17' and 60 <= a['t'] < 61.6, (a, txt(p, '#lsC')))
        p.wait_for_timeout(300); pick(p, 1); p.wait_for_timeout(120)
        ck('다 고름 = 단추가 사라지고 채점하기는 맨 아래', p.locator(GO).count() == 0 and p.evaluate(AT) == '끝' and '채점하면 답을 바꿀 수 없어요' in txt(p, '#lsF') and p.locator('[data-l=end]').count() == 1, (p.evaluate(AT), txt(p, '#lsF')))
        # 단추를 누르던 자리를 다시 눌러도 채점이 안 됨
        g = p.evaluate("() => { const n = document.getElementById('lsN').getBoundingClientRect(), e = document.querySelector('[data-l=end]').getBoundingClientRect(); return [n.top, n.bottom, e.top]; }"); ck('채점하기가 번호 칸보다 아래', g[2] > g[1] + 20, g); p.wait_for_timeout(500); shot(p, 'nq_3_done')
        # 듣는 동안 아무 일 없음 → 채점
        p.click('[data-l=end]'); p.wait_for_selector('.lisw .big'); ck('채점', '/ 17' in txt(p, '.big'), txt(p, '.big'))
        p.click('[data-l=rt]'); p.wait_for_timeout(600); ck('다시 듣기에는 없음', p.locator('[data-l=go]').count() == 0 and p.locator('#lsF').count() == 0, txt(p)[:160])
        fin(p, c)


def t_mid():
    """중학 듣기평가 20문항: 선생님이 올림 → 학생이 듣다가 고르고 다음 문제로"""
    with Run() as R:
        c, p = L.tea(R, pre=PRE); L.tab(p, 5); p.click('[data-act=sxNew]'); p.wait_for_timeout(300); p.click('#sd [data-act=ltTab][data-v=lis]'); p.wait_for_timeout(400)
        p.click('#sd [data-act=ltGr] >> text=중2'); p.wait_for_timeout(250); p.click('#sd [data-act=ltAud] >> nth=0'); p.wait_for_timeout(200); p.click('#sd [data-act=ltCls] >> nth=0'); p.click('#sd [data-act=ltPut]')
        p.wait_for_function("() => /올렸어요/.test((document.querySelector('#sd-t')||{}).textContent||'')"); p.keyboard.press('Escape')
        s = c.new_page(); s.set_default_timeout(8000); s._er = []; s._con = []; s.on('pageerror', lambda e: s._er.append(str(e)[:300])); s.set_viewport_size({'width': 390, 'height': 844}); s._q = 'class.html?demo=1&t=1&lis=1'; R.login(s)
        s.evaluate("() => { const e = [...document.querySelectorAll('[data-act=s1lis]')].find(e => /중2/.test(e.innerText)); if (e) e.click(); }"); s.wait_for_selector('.lisw #lsA'); s.wait_for_timeout(300)
        ck('중학 20문항이 열림', txt(s, '#lsC') == '1 / 20', txt(s, '#lsC')); play(s); at = s.evaluate(AU)['t']
        for k in range(3):
            pick(s, k + 1); s.wait_for_timeout(450); ck('%d번 = 단추' % (k + 1), s.locator(GO).count() == 1, txt(s, '#lsF')); s.click(GO); s.wait_for_timeout(800); a = s.evaluate(AU)
            ck('%d번 소리로' % (k + 2), txt(s, '#lsC') == '%d / 20' % (k + 2) and not a['p'] and a['t'] > at + 1 and '%d번 듣는 중' % (k + 2) in txt(s, '.lsp'), (at, a, txt(s, '.lsp'))); at = a['t']
        shot(s, 'nq_mid'); ck('화면 오류 없음', not s._er and not p._er, (s._er, p._er))


def t_see():
    """우리 학생(보기만 = 연습 함수가 없는 서버 · __lecNoTry): 고르기는 막힘 · 학생이 고른 문항에서 누르면 화면만 다음 문항으로 · 학생 기록은 그대로(해 보는 화면은 class_see_try_e2e)"""
    with Run() as R:
        c, p = R.page(1366, 900, '&lis=1', page='class-admin.html', pre=PRE + ';window.__lecNoTry = 1;'); p.goto(R.url + p._q); p.wait_for_selector('.tabs .ni', timeout=15000); p.wait_for_timeout(700)
        # 연습 학생이 안내에 동의해 둔 것으로
        p.evaluate("() => { const r = LecMock.rpc('lec_login', { p_name: '김하늘', p_pin: '1234', p_dev: '연습' }); LecMock.rpc('lec_consent', { p_key: r.key, p_choice: 'agree', p_ver: Lec.CONSENT_VER }); }")
        K = "() => { const d = LecMock.db(); return JSON.stringify(d.li.tr); }"
        p.locator('.side >> text=학생으로 보기').first.click(); p.wait_for_timeout(600); p.locator('[role=dialog] >> text=고1 A반').first.click(); p.wait_for_timeout(600)
        with c.expect_page() as pi: p.locator('[role=dialog] >> text=김하늘').first.click()
        q = pi.value; q.set_default_timeout(15000); er = []; q.on('pageerror', lambda e: er.append(str(e)[:300])); q.wait_for_load_state(); g = None
        for _ in range(40):
            g = next((x for x in q.frames if x != q.main_frame and x.locator('.srow').count()), None)
            if g: break
            q.wait_for_timeout(250)
        k0 = p.evaluate(K); g.locator('.srow').filter(has_text='듣기').first.click(); g.wait_for_selector('#lsQ img'); q.wait_for_timeout(400)
        T = lambda x: g.evaluate("(s) => { const e = document.querySelector(s); return e ? e.innerText.replace(/\\s+/g, ' ').trim() : ''; }", x)
        g.click('#lsP')
        for _ in range(40):   # 바쁜 컴퓨터에서는 소리가 늦게 시작함 → 들릴 때까지(8초)
            q.wait_for_timeout(200); a = g.evaluate(AU)
            if not a['p'] and a['t'] > .3: break
        ck('▶ = 들림', not a['p'] and a['t'] > .3, a); g.click('#lsA [data-l=p2]'); q.wait_for_timeout(500)
        ck('고르기는 막힘 · 단추 없음', T('#lsF') != '다음 문제 듣기' and g.locator('#lsA [aria-pressed=true]').count() == 0, T('#lsF')); q.wait_for_timeout(600); ck('학생 기록 그대로', p.evaluate(K) == k0)
        ck('오류 없음', not er and not p._er, (er, p._er)); q.close()


def t_tea():
    """선생님 결과: 문제 사이만 건너뛴 학생 = «끝까지 들음» · 가운데를 건너뛴 학생 = «N분만 들음»"""
    with Run() as R:
        c, p = R.page(1366, 900, '&lis=1', page='class-admin.html', pre=PRE); p.goto(R.url + p._q); p.wait_for_selector('.tabs .ni', timeout=15000); p.wait_for_timeout(600); L.tab(p, 5); p.wait_for_timeout(300); p.click('[data-act=ltSel] >> nth=0'); p.wait_for_timeout(700)
        GET = """async () => { const id = document.querySelector('[data-act=ltSel]').getAttribute('data-s').replace(/^lis:/, ''), r = await LecMock.staff.rpc('lec_lis_staff', { p_id: id });
          return { id: id, need: r.lis.need, rows: r.rows.map(m => [m.sid, m.g, m.hs]), lab: [...document.querySelectorAll('.sx-r .lt-h')].map(e => e.closest('tr').innerText.replace(/\\s+/g, ' ')) }; }"""
        x = p.evaluate(GET); g = [r[0] for r in x['rows'] if r[1]]; ck('채점한 학생 셋', len(g) == 3, x); n = int(x['need']) // 10
        # 셋이 들은 양 = 문제 사이만 건너뜀(86%) · 기준 바로 아래(76%) · 가운데를 건너뜀(48%)
        want = dict(zip(g, (18, 16, 10)))
        p.evaluate("""([id, w, n]) => { const d = LecMock.db(); for (const k in w) d.li.tr[id + '|' + k].seen = '1'.repeat(w[k]) + '0'.repeat(n - w[k]); LecMock.save(d); }""", [x['id'], want, n])
        p.reload(); p.wait_for_selector('.tabs .ni', timeout=15000); p.wait_for_timeout(600); L.tab(p, 5); p.wait_for_timeout(300); p.click('[data-act=ltSel] >> nth=0'); p.wait_for_timeout(800); x = p.evaluate(GET); print(x['need'], x['rows'], x['lab'])
        for (k, m), w in zip(want.items(), ('끝까지 들음', '3분만 들음', '2분만 들음')):
            l = next((y for y in x['lab'] if k.split('|')[1] in y), ''); ck('%d%% 들은 학생 = %s' % (round(m * 1000 / float(x['need'])), w), w in l, l)
        shot(p, 'nq_teacher'); ck('화면 오류 없음', not p._er and not p._con, (p._er, p._con))


def t_view():
    """폭 넷 · 어둡게 · 긴 문항 그림에서 잘리면 그만큼만 올림"""
    with Run() as R:
        for w, h, dk in ((390, 844, False), (360, 640, True), (820, 1180, False), (320, 568, False)):
            c, p = go(R, w=w, h=h, dark=dk); play(p); pick(p, 3); p.wait_for_timeout(700)
            b = p.evaluate("() => { const r = document.querySelector('#lsF [data-l=go]').getBoundingClientRect(), c = getComputedStyle(document.querySelector('#lsF [data-l=go]')); return { t: r.top, b: r.bottom, h: r.height, vh: innerHeight, sw: document.documentElement.scrollWidth, w: innerWidth, bg: c.backgroundColor, fg: c.color, fs: c.fontSize }; }")
            ck('%d×%d%s = 단추가 화면 안 · 옆으로 안 넘침' % (w, h, ' 어둡게' if dk else ''), b['b'] <= b['vh'] and b['h'] >= 44 and b['sw'] <= b['w'], b); shot(p, 'nq_v_%d%s' % (w, 'd' if dk else ''))
            fin(p, c)
        # 긴 그림: 단추가 아래로 잘림 → 올라옴
        c, p = go(R, w=390, h=700); p.evaluate("() => { const i = document.querySelector('#lsQ img'); i.style.height = '560px'; scrollTo(0, 0); }"); play(p); p.evaluate('() => scrollTo(0, 260)'); p.wait_for_timeout(200); y0 = p.evaluate('() => scrollY')
        t = p.evaluate("() => { const r = document.querySelector('#lsA [data-l=p3]').getBoundingClientRect(); return [r.top, r.bottom, innerHeight]; }"); pick(p, 3); p.wait_for_timeout(900)
        b = p.evaluate("() => { const r = document.querySelector('#lsF [data-l=go]').getBoundingClientRect(), q = document.querySelector('#lsA').getBoundingClientRect(); return [q.top, r.bottom, innerHeight, scrollY]; }")
        ck('긴 문항 = 단추가 화면 안으로', b[1] <= b[2] and b[0] > 0, (y0, t, b)); shot(p, 'nq_v_long')
        # 홈 막대(아래 34px)가 있는 폰 = 그 위까지 올라옴
        c2, p2 = go(R, w=390, h=700); c2.new_cdp_session(p2).send('Emulation.setSafeAreaInsetsOverride', {'insets': {'bottom': 34, 'bottomMax': 34}}); p2.evaluate("() => { document.querySelector('#lsQ img').style.height = '560px'; scrollTo(0, 0); }"); play(p2); p2.evaluate('() => scrollTo(0, 260)'); p2.wait_for_timeout(200)
        pick(p2, 3); p2.wait_for_timeout(900); b = p2.evaluate("() => [innerHeight - document.querySelector('#lsF [data-l=go]').getBoundingClientRect().bottom, getComputedStyle(document.querySelector('#lsF')).scrollMarginBottom]"); ck('홈 막대가 있는 폰 = 단추가 막대 위', b[1] == '44px' and b[0] >= 43, b); fin(p2, c2)
        # 누르면 다음 문항 그림이 처음부터 보임
        p.click(GO); p.wait_for_timeout(700); q = p.evaluate("() => document.querySelector('#lsQ').getBoundingClientRect().top"); ck('다음 문항 = 그림이 위에서부터', q >= -1, q); fin(p, c)


ALL = {'넘기기': t_go, '누름': t_tap, '그대로': t_same, '이어서': t_back, '끝': t_end, '중학': t_mid, '보기만': t_see, '선생님': t_tea, '화면': t_view}

if __name__ == '__main__':
    want = [a for a in sys.argv[1:] if a in ALL]
    if len(want) == 1:
        ALL[want[0]](); print('끝:', '모두 맞음' if not BAD else BAD); sys.exit(1 if BAD else 0)
    fail = []
    for n in (want or list(ALL)):
        r = subprocess.run([sys.executable, '-X', 'utf8', os.path.abspath(__file__), n], capture_output=True, text=True, encoding='utf-8', errors='replace')
        o = r.stdout or ''; no = [x for x in o.split('\n') if x.startswith('✕')]
        print(('○ ' if not no and r.returncode == 0 else '✕ ') + n, '· 맞음 %d' % o.count('○ '), '' if r.returncode == 0 else (r.stderr or '')[-400:], flush=True); [print('   ', x[:400]) for x in no]
        if no or r.returncode: fail.append(n)
    print('끝:', '모두 맞음' if not fail else fail); sys.exit(1 if fail else 0)
