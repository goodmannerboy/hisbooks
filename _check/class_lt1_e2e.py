# -*- coding: utf-8 -*-
"""히즈클래스 «선생님도 자기 반에 모의고사 듣기 올리기»(LT1 · §8-324) 화면 시험 · 연습 서버(?demo=1&lis=1 · &as=joey|dana)
python _check/class_lt1_e2e.py            (전부 · 3분쯤)
python _check/class_lt1_e2e.py 올리기 폭   (이름이 든 것만)
- 이름: 올리기(Joey 가 메뉴부터 지우기까지) · 세사람(Dana 가 올린 것을 원장님 · Joey · 학생이 봄) · 옛서버 · 반없음 · 끊김 · 늦은부품 · 옛것새것 · 폰 · 두반 · 섞인반 · 폭
- 도구는 class_li_e2e.py 것을 함께 씀 · 연습 학생과 직접 지은 문항만 · HIS_LI_SHOTS=폴더 면 그림을 남김
"""
import os, subprocess, sys, time
sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import class_li_e2e as li
ck, txt, shot = li.ck, li.txt, li.shot
ROOT = os.environ.get('HIS_LT_ROOT') or li.REPO
def T(p, s='#main'): return txt(p, s)
def go(R, who, w=1366, h=900, lis='&lis=1', c=None, wait=900):
    q = ('' if who == 'benjamin' else '&as=' + who) + lis
    if c is None: c, p = R.page(w, h, q, page='class-admin.html')
    else:
        p = c.new_page(); p.set_default_timeout(8000); p._er = []; p._con = []
        p.on('pageerror', lambda e: p._er.append(str(e)[:400])); p.on('console', lambda m: p._con.append(m.text[:300]) if m.type == 'error' and 'ERR_FAILED' not in m.text else None)
        p._q = 'class-admin.html?demo=1&t=1' + q
    p.goto(R.url + p._q); p.wait_for_selector('.tabs .ni', timeout=15000); p.wait_for_function('() => !!window.LecLisT', timeout=8000); p.wait_for_timeout(wait)
    return c, p
def menu(p): return p.evaluate("() => [...document.querySelectorAll('.side .tabs .ni')].map(e => e.innerText.trim().replace(/\\s+/g, ' '))")
def tab(p, name):
    p.evaluate("(n) => { const e = [...document.querySelectorAll('.side .tabs .ni')].find(e => e.innerText.trim().startsWith(n)); e.click(); }", name); p.wait_for_timeout(600)
def rows(p): return p.evaluate("() => [...document.querySelectorAll('#main .sx-it')].map(e => e.innerText.replace(/\\n+/g, ' | '))")
def acts(p): return p.evaluate("() => [...document.querySelectorAll('#main .sx-ac button')].map(e => e.innerText.trim())")
def names(p): return p.evaluate("() => [...document.querySelectorAll('#main .sxt tbody tr')].map(e => e.querySelector('.nmt b').innerText)")
def foc(p): return p.evaluate("() => document.activeElement && document.activeElement.getAttribute('data-act')")
def tst(p, sel='.pgh [data-act=reload]', ms=1300): p.click(sel); p.wait_for_timeout(ms); return T(p, '#toast')   # 누른 뒤 알림 글
def chips(p, act): return p.evaluate("(a) => [...document.querySelectorAll('#sd [data-act=' + a + ']')].map(e => (e.classList.contains('on') ? '*' : '') + e.innerText.trim().replace(/\\s+/g, ' '))", act)

def t_joey():
    with li.Run() as R:
        c, p = go(R, 'joey')
        ck(menu(p) == ['오늘', '강의', '시청 현황', '질문 2', '듣기'] or (menu(p)[-1] == '듣기' and '세트' not in ' '.join(menu(p))), 'Joey 메뉴 끝에 «듣기» · 세트 없음', menu(p))
        tab(p, '듣기'); shot(p, 'joey_1')
        t = T(p); ck(T(p, '#main h1') == '듣기' or '듣기' in T(p, '.pgh h1'), '제목 «듣기»', t[:120])
        ck(p.locator('#main [data-act=ltNew]').inner_text() == '＋ 듣기 올리기', '올리기 단추', t[:200])
        r = rows(p); ck(len(r) == 2 and all('Benjamin 원장님이 올림' in x for x in r), '원장님이 올린 두 줄 · 올린 사람', r)
        ck('어휘' not in t and '보관함' not in t and '새 세트' not in t and '엑셀' not in t, '세트 · 보관함 글이 없음', t[:300])
        ck(acts(p) == [], '원장님이 올린 것 = 고치기 · 숨기기 · 지우기 없음', acts(p))
        n = names(p); ck(sorted(n) == sorted(['김하늘', '이바다', '박구름', '최새봄', '정단비']), '결과 = 고1 A반 다섯 학생', n)
        p.click('#main [data-act=ltNew]'); p.wait_for_timeout(500); shot(p, 'joey_2')
        s = T(p, '#sd'); ck(T(p, '#sd-t') == '듣기 올리기' and p.locator('#sd .lt-tabs').count() == 0, '창 제목 · 갈래 없음', s[:200])
        ck(p.evaluate("() => document.activeElement && document.activeElement.getAttribute('data-act')") == 'ltGr', '초점 = 고른 학년', p.evaluate("() => document.activeElement.outerHTML.slice(0,120)"))
        g = chips(p, 'ltGr'); k = chips(p, 'ltCls'); print('   학년', g, '· 반', k)
        ck(all('고2' not in x for x in k) and any('고1 A반' in x for x in k), '볼 반 = 맡은 반만', k)
        a = chips(p, 'ltAud'); up = [x for x in a if '올림' in x]; ck(len(up) >= 1, '이미 올린 시험에 «올림»', a)
        # 아직 안 올린 연도
        ys = chips(p, 'ltYr'); p.locator('#sd [data-act=ltYr]').nth(1).click(); p.wait_for_timeout(250); p.locator('#sd [data-act=ltAud]').first.click(); p.wait_for_timeout(300)
        s = T(p, '#sd'); ck('정답' in s and p.locator('#sd [data-act=ltAnsE]').count() == 0, '정답은 보이고 «고치기»는 없음', s[:400]); shot(p, 'joey_3')
        if not any(x.startswith('*') for x in chips(p, 'ltCls')): p.locator('#sd [data-act=ltCls]').first.click(); p.wait_for_timeout(200)
        p.click('#lt-go'); p.wait_for_selector('#sd .lt-ok', timeout=8000); p.wait_for_timeout(500); shot(p, 'joey_4')
        s = T(p, '#sd'); ck('올렸어요' in s and '고1 A반' in s and '지금부터 보여요' in s, '올렸어요 카드', s[:300])
        p.click('#sd [data-act=sdClose].fill'); p.wait_for_timeout(700)
        ck(p.evaluate("() => document.activeElement && document.activeElement.getAttribute('data-act')") == 'ltNew', '닫으면 초점 = 올리기 단추')
        r = rows(p); on = p.evaluate("() => (document.querySelector('#main .sx-it.on') || {}).innerText || ''"); ck(len(r) == 3 and '올림' not in on, '목록에 하나 더 · 그 줄이 골라짐 · 내 것에는 올린 사람 없음', (r, on)); shot(p, 'joey_5')
        ck(acts(p) == ['고치기', '숨기기', '지우기'], '내가 올린 것 = 세 단추', acts(p)); mine = on.split('\n')[0]
        # 숨기기 · 다시 보이기
        p.click('#main [data-act=ltHide]'); p.wait_for_timeout(700); ck('숨김 · 학생에게 안 보여요' in T(p) and acts(p)[1] == '다시 보이기', '숨기기', T(p)[:300])
        p.click('#main [data-act=ltHide]'); p.wait_for_timeout(700); ck('숨김' not in T(p) and acts(p)[1] == '숨기기', '다시 보이기')
        # 고치기 = 공개일
        p.click('#main [data-act=ltEdit]'); p.wait_for_timeout(500); s = T(p, '#sd'); ck(T(p, '#sd-t') == '듣기 고치기' and p.locator('#sd [data-act=ltAnsE]').count() == 0, '고치기 창 · 정답 고치기 없음', s[:300]); shot(p, 'joey_6')
        d0 = p.input_value('#lt-on'); nd = time.strftime('%Y-%m-%d', time.localtime(time.time() + 86400 * 3)); p.fill('#lt-on', nd); p.click('#lt-go'); p.wait_for_timeout(900)
        ck(p.locator('#sd').is_hidden() and '공개' in p.evaluate("() => document.querySelector('#main .sx-it.on').innerText"), '공개일을 사흘 뒤로', (d0, rows(p)))
        # 지우기 → 남은 맨 위 줄 + 그 결과
        p.click('#main [data-act=ltDelAsk]'); p.wait_for_timeout(300); shot(p, 'joey_7'); ck('되돌릴 수 없어요' in T(p), '지울까요')
        p.click('#main [data-act=ltDelNo]'); p.wait_for_timeout(200); p.click('#main [data-act=ltDelAsk]'); p.wait_for_timeout(200); p.click('#main [data-act=ltDelYes]'); p.wait_for_timeout(1100)
        r = rows(p); ck(len(r) == 2 and p.locator('#main .sx-it.on').count() == 1 and len(names(p)) == 5, '지운 뒤 = 맨 위 줄과 그 결과', (r, names(p)))
        # 다른 줄 누르기 · 다른 쪽에 갔다 오기
        p.locator('#main .sx-it').nth(1).click(); p.wait_for_timeout(600); b = p.evaluate("() => document.querySelector('#main .sx-r h2').innerText"); tab(p, '강의'); tab(p, '듣기'); ck(p.evaluate("() => document.querySelector('#main .sx-r h2').innerText") == b and len(names(p)) == 5, '다른 쪽에 갔다 와도 그대로', b)
        # 새 강의 창 · 수업 자료 갈래는 그대로
        tab(p, '강의'); p.click('[data-act=upMenu]'); p.click('[data-act=newLec]'); p.wait_for_timeout(500); ck(p.locator('#ed .lt-tabs').count() == 1 and '수업 자료' in T(p, '#ed .lt-tabs') and '듣기' not in T(p, '#ed .lt-tabs'), '새 강의 = 영상 · 수업 자료 그대로', T(p, '#ed .lt-tabs'))
        li.end(p, 'joey')

def t_three():
    """Dana 가 올림 → 원장님 화면 · Joey 화면 · 학생 화면"""
    with li.Run() as R:
        c, p = go(R, 'dana'); tab(p, '듣기'); shot(p, 'dana_1')
        t = T(p); ck(rows(p) == [] and '아직 올린 듣기가 없어요.' in t and '시험과 볼 반만 고르면 돼요. 소리와 문제, 정답은 들어 있어요.' in t and p.locator('#main .sx-r').count() == 0, 'Dana 처음 = 빈 목록과 안내', t[:300])
        p.click('#main [data-act=ltNew]'); p.wait_for_timeout(500); g = chips(p, 'ltGr'); k = chips(p, 'ltCls'); ck('*고2' in g and k == ['*고2 B반'], '학년 = 반 이름의 고2 · 하나뿐인 반은 골라짐', (g, k)); shot(p, 'dana_2')
        p.click('#lt-go'); p.wait_for_timeout(200); ck('올릴 시험을 골라 주세요' in T(p, '#lt-msg'), '시험을 안 고르면 안내', T(p, '#lt-msg'))
        p.locator('#sd [data-act=ltAud]').first.click(); p.wait_for_timeout(200); p.click('#sd [data-act=ltCls]'); p.wait_for_timeout(200); p.click('#lt-go'); p.wait_for_timeout(200); ck('볼 반을 골라 주세요' in T(p, '#lt-msg'), '반을 안 고르면 안내', T(p, '#lt-msg'))
        p.click('#sd [data-act=ltCls]'); p.wait_for_timeout(200); p.keyboard.press('Control+Enter'); p.wait_for_selector('#sd .lt-ok'); p.wait_for_timeout(500); shot(p, 'dana_3')
        p.click('#sd [data-act=ltAgain]'); p.wait_for_timeout(500); ck(T(p, '#sd-t') == '듣기 올리기', '하나 더 올리기'); p.locator('#sd [data-act=ltAud]').first.click(); p.wait_for_timeout(200); p.click('#lt-go'); p.wait_for_timeout(300)
        ck('고2 B반에는 이미 올렸어요' in T(p, '#lt-msg'), '같은 시험을 또 = 한 번 더 물음', T(p, '#lt-msg')); p.click('#sd [data-act=ltStop]'); p.wait_for_timeout(400); ck(foc(p) == 'ltNew', '«하나 더 올리기» 뒤에 그만두면 초점 = 올리기 단추', foc(p))
        p.click('#main [data-act=ltNew]'); p.wait_for_timeout(400); p.keyboard.press('Escape'); p.wait_for_timeout(400); ck(p.locator('#sd').is_hidden() and foc(p) == 'ltNew', 'Esc 로 닫아도 초점 = 올리기 단추', foc(p))
        n = names(p); ck(len(rows(p)) == 1 and sorted(n) == sorted(['한겨울', '윤가람', '서은별', '강노을']), 'Dana 결과 = 고2 B반 네 학생', (rows(p), n)); er = (p._er, p._con)
        # 원장님
        _, b = go(R, 'benjamin', c=c); tab(b, '세트'); r = [x for x in rows(b) if '듣기' in x.split('|')[0]]; ck(len(r) == 3, '원장님 = 셋 모두', r); d = [x for x in r if '고2 B반' in x]; ck(len(d) == 1 and 'Dana 선생님이 올림' in d[0] and all('올림' not in x for x in r if x not in d), '원장님 줄에는 남이 올린 것만 «Dana 선생님이 올림»', r)
        b.evaluate("() => [...document.querySelectorAll('#main .sx-it')].find(e => /Dana/.test(e.innerText)).click()"); b.wait_for_timeout(700); shot(b, 'ben_dana'); ck(acts(b) == ['고치기', '숨기기', '지우기'], '원장님은 고칠 수 있음', acts(b)); ck(b.evaluate("() => document.querySelector('#main .sx-hd .sx-k').innerText") == '듣기', '원장님 화면의 갈래 이름 그대로')
        # Joey 는 Dana 것이 안 보임
        _, j = go(R, 'joey', c=c); tab(j, '듣기'); ck(len(rows(j)) == 2 and all('고2' not in x for x in rows(j)), 'Joey 에게는 Dana 것이 없음', rows(j))
        ck(not er[0] and not er[1] and not b._er and not b._con and not j._er and not j._con, '세 화면 오류 없음', (er, b._er, b._con, j._er, j._con))
        # 학생(고2 B반 한겨울 번호는 몰라 고1 학생에게 안 보이는 것만)
        s = c.new_page(); s.goto(R.url + 'class.html?demo=1&t=1&lis=1'); s.wait_for_selector('#lgName'); s.fill('#lgName', '김하늘'); s.fill('#lgPin', '1234'); s.click('#lgBtn'); s.wait_for_timeout(1500)
        if s.locator('.cons [data-act=agree]').count(): s.click('.cons [data-act=agree]'); s.wait_for_timeout(1200)
        x = txt(s, '#app'); ck('고2' not in x, '고1 학생에게 고2 듣기가 안 보임', x[:200]); print('three ○', li.OK[0], '✕', li.OK[1])

def t_old():
    """서버가 아직 옛 판(다른 선생님 forbidden · 함수 없음) = 자리 없음"""
    with li.Run() as R:
        c, p = go(R, 'joey', lis='&lis=0'); ck('듣기' not in ' '.join(menu(p)), '함수가 없는 서버 = «듣기» 없음', menu(p)); li.end(p, 'old0')
        s = rd('class-mock.js')
        for f in ('aud_list', 'lis_put', 'lis_del', 'lis_list', 'lis_staff'): a = 'STAFF.lec_%s = liStf(' % f; assert s.count(a) == 1, a; s = s.replace(a, a.replace('liStf', 'liAdm'))
        c, p = mock(R, '&as=joey&lis=1', s); ck('듣기' not in ' '.join(menu(p)), '원장님께만 여는 옛 서버 = «듣기» 없음', menu(p)); li.end(p, '옛 서버')
        # 화면을 열어 둔 채로 권한이 달라짐 = «다시 불러오기»마다 다시 물음(예전에는 창을 새로 열 때까지 안 돌아옴)
        a = "function liStf(fn) { return function (d, a) { return ME ?"; s = rd('class-mock.js'); assert s.count(a) == 1
        c, p = mock(R, '&as=joey&lis=1', 'window.__X = 1;\n' + s.replace(a, a.replace('ME ?', 'ME && !window.__X ?'))); ck('듣기' not in ' '.join(menu(p)), '서버가 막으면 «듣기» 없음', menu(p))
        p.evaluate('() => { window.__X = 0; }'); m = tst(p); ck(menu(p)[-1] == '듣기' and '새로 불러왔어요' in m, '서버가 열어 주면 다시 불러오기에서 바로 나옴', (menu(p), m)); tab(p, '듣기'); ck(len(rows(p)) == 2 and len(names(p)) == 5, '나온 자리도 온전함', rows(p))
        p.evaluate('() => { window.__X = 1; }'); m = tst(p); h = T(p, '.pgh h1'); ck('듣기' not in ' '.join(menu(p)) and h and '듣기' not in h, '보고 있는 중에 막히면 자리가 빠지고 다른 쪽을 보여 줌', (menu(p), h, m))
        p.evaluate("() => document.querySelector('.side .tabs .ni').click()"); p.wait_for_timeout(300); ck(not p._er, '막혀도 다른 쪽은 그대로 움직임', p._er)
def rd(n): return open(os.path.join(ROOT, n), encoding='utf-8').read()
def mock(R, q, body, w=1366, h=900):
    """연습 서버 파일을 바꿔 끼운 화면(글을 넣거나 바꾼 것)"""
    c, p = R.page(w, h, q, page='class-admin.html')
    c.route('**/class-mock.js*', lambda r: r.fulfill(status=200, content_type='text/javascript; charset=utf-8', body=body))
    p.goto(R.url + p._q); p.wait_for_selector('.tabs .ni', timeout=15000); p.wait_for_function('() => !!window.LecLisT', timeout=8000); p.wait_for_timeout(1200)
    return c, p
def swap(a, b, n=1):
    s = rd('class-mock.js'); assert s.count(a) == n, (s.count(a), a[:80]); return s.replace(a, b)

def t_nocls():
    """맡은 반이 없는 선생님 · 반 이름에 학년이 없는 선생님 · 두 학년을 맡은 선생님"""
    with li.Run() as R:
        c, p = mock(R, '&as=dana&lis=1', swap("owner: 'Dana'", "owner: 'Kim'", rd('class-mock.js').count("owner: 'Dana'"))); tab(p, '듣기'); shot(p, 'nocls')
        ck('맡은 반이 없어요. 히즈북스에서 반의 담당 선생님 이름을 확인해 주세요.' in T(p) and p.locator('#main [data-act=ltNew]').count() == 0, '맡은 반 없음 = 까닭과 할 일 · 단추 없음', T(p)[:200]); li.end(p, 'nocls')
        for nm, gr in (('수능 최고 2반', ''), ('○○고 1반', ''), ('고등 2학년 A', '고2'), ('○○중2', '중2')):
            c, p = mock(R, '&as=dana&lis=1', swap("name: '고2 B반'", "name: '%s'" % nm)); tab(p, '듣기'); p.click('#main [data-act=ltNew]'); p.wait_for_timeout(400); on = [x[1:] for x in chips(p, 'ltGr') if x.startswith('*')]; s = T(p, '#sd')
            ck(on == ([gr] if gr else []) and foc(p) == 'ltGr' and ('학년을 먼저 골라 주세요' in s) == (not gr), '반 이름 «%s» → 미리 고른 학년 %s' % (nm, gr or '없음'), (on, foc(p), s[:260]))
            if nm == '수능 최고 2반':
                shot(p, 'nogr'); p.click('#lt-go'); p.wait_for_timeout(200); ck(T(p, '#lt-msg') == '학년을 골라 주세요', '학년을 안 고르고 올리기 = 할 일을 말함', T(p, '#lt-msg'))
                p.locator('#sd [data-act=ltGr]').first.click(); p.wait_for_timeout(200); ck(len(chips(p, 'ltAud')) >= 1 and '학년을 먼저' not in T(p, '#sd'), '학년을 고르면 시험이 나옴', chips(p, 'ltAud'))
            li.end(p, nm)

def t_fail():
    """목록을 못 받음 → «다시 불러오기» → 보임 · 올리다 실패 · 권한이 달라짐"""
    with li.Run() as R:
        s = rd('class-mock.js'); a = "  STAFF.lec_lis_list = liStf(function (d) {\n"; assert s.count(a) == 1
        c, p = mock(R, '&as=joey&lis=1', s.replace(a, a + "    if (window.__F) throw new Error('x');\n")); tab(p, '듣기'); ck(len(rows(p)) == 2, '처음엔 보임')
        m = tst(p); ck('새로 불러왔어요' in m, '잘 받으면 «새로 불러왔어요»', m); p.evaluate('() => { window.__F = 1; }'); m = tst(p); ck('듣기를 불러오지 못했어요' in m and len(rows(p)) == 2, '못 받으면 그렇게 말하고 받아 둔 목록은 그대로', (m, rows(p)))
        p.evaluate('() => { window.__F = 0; }'); m = tst(p); ck('새로 불러왔어요' in m, '다시 받으면 «새로 불러왔어요»', m); ck(not p._er, '오류 없음', p._er)
        c, p = mock(R, '&as=joey&lis=1', "window.__F = 1;\n" + s.replace(a, a + "    if (window.__F) throw new Error('x');\n"))
        ck('듣기' in ' '.join(menu(p)), '못 받아도 «듣기» 자리는 있음', menu(p)); tab(p, '듣기'); shot(p, 'fail_1'); ck('듣기를 불러오지 못했어요. «다시 불러오기»를 눌러 주세요.' in T(p), '못 받은 까닭', T(p)[:200])
        p.evaluate('() => { window.__F = 0; }'); p.click('.pgh [data-act=reload]'); p.wait_for_timeout(1500); ck(len(rows(p)) == 2 and len(names(p)) == 5, '다시 불러오면 보임', (rows(p), T(p)[:200])); p._con = [x for x in p._con if 'x' != x and 'Error: x' not in x]; print('   남은 기록', p._con[:3])
        ck(not p._er, '오류 없음', p._er)

def t_late():
    """화면을 먼저 만들고 부품이 늦게 옴 = «불러오는 중» → 저절로 바뀜 · 부품을 못 받음"""
    with li.Run() as R:
        c, p = R.page(1366, 900, '&as=joey&lis=1', page='class-admin.html'); js = rd('class-lis-t.js')
        def slow(r): time.sleep(1.2); r.fulfill(status=200, content_type='text/javascript; charset=utf-8', body=js)
        c.route('**/class-lis-t.js*', slow); p.goto(R.url + p._q); p.wait_for_selector('.tabs .ni', timeout=15000); m = menu(p); tab(p, '듣기') if '듣기' in ' '.join(m) else None; a = T(p)[:160]; p.wait_for_timeout(2600); ck(len(rows(p)) == 2, '늦게 와도 저절로 보임', (m, a, T(p)[:200])); print('   처음', a); li.end(p, 'late')
        c, p = R.page(1366, 900, '&as=joey&lis=1', page='class-admin.html'); c.route('**/class-lis-t.js*', lambda r: r.abort()); p.goto(R.url + p._q); p.wait_for_selector('.tabs .ni', timeout=15000); p.wait_for_timeout(1500); m = menu(p)
        if '듣기' in ' '.join(m): tab(p, '듣기'); shot(p, 'late_x')
        print('   부품을 못 받음', m, T(p)[:200]); ck('불러오지 못했어요' in T(p), '부품을 못 받으면 까닭을 말함', T(p)[:200]); m = tst(p); ck('듣기를 불러오지 못했어요' in m, '다시 눌러도 못 받으면 알림', m)
        c.unroute('**/class-lis-t.js*'); p.click('.pgh [data-act=reload]'); p.wait_for_timeout(1800); ck(len(rows(p)) == 2 and len(names(p)) == 5, '«다시 불러오기» = 부품부터 다시 받아 보임', (rows(p), T(p)[:200]))

def t_old_new():
    """올리는 순간 = 열어 둔 옛 화면에 새 부품 · 새 화면에 옛 부품이 와도 멈추지 않음"""
    with li.Run() as R:
        js, ad = rd('class-lis-t.js'), rd('class-admin.html'); a = "page: page, off: function () { return T.noLis || T.shut; }, bad: function () { return T.bad; }, "; assert js.count(a) == 1; b = ', who: whoTx });'; assert ad.count(b) == 1, ad.count(b)
        def pg(who, part, page):
            c, p = R.page(1366, 900, '&lis=1' + ('' if who == 'benjamin' else '&as=' + who), page='class-admin.html')
            c.route('**/class-lis-t.js*', lambda r: r.fulfill(status=200, content_type='text/javascript; charset=utf-8', body=part)); c.route('**/class-admin.html*', lambda r: r.fulfill(status=200, content_type='text/html; charset=utf-8', body=page))
            p.goto(R.url + p._q); p.wait_for_selector('.tabs .ni', timeout=15000); p.wait_for_function('() => !!window.LecLisT', timeout=8000); p.wait_for_timeout(1000); return p
        p = pg('joey', js.replace(a, ''), ad); m = menu(p)
        for n in m: tab(p, n.split(' ')[0]); ck(len(T(p)) > 8, '새 화면 + 옛 부품 · «%s» 열림' % n, T(p)[:120])
        ck(not p._er, '새 화면 + 옛 부품 · 오류 없음', (m, p._er)); p.context.close()
        p = pg('benjamin', js, ad.replace(b, ' });')); tab(p, '세트'); r = [x for x in rows(p) if '듣기' in x.split('|')[0]]; ck(len(r) == 2 and not p._er, '옛 화면(원장님) + 새 부품 · 듣기 줄 그대로', (r, p._er)); p.context.close()

def t_phone():
    """폰 = 줄을 누르면 결과로 내려가고, 표가 늦게 와도 끝까지 내려감"""
    with li.Run() as R:
        s = rd('class-mock.js'); a = "  STAFF.lec_lis_staff = liStf("; assert s.count(a) == 1
        c, p = mock(R, '&as=joey&lis=1', s, 390, 700); p.evaluate("() => { const e = [...document.querySelectorAll('.tabs .ni')].filter(e => /듣기/.test(e.textContent)); (e.find(x => x.offsetParent) || e[0]).click(); }"); p.wait_for_timeout(800)
        for i in (1, 0):
            p.evaluate('() => window.scrollTo(0, 0)'); p.locator('#main .sx-it').nth(i).click(); p.wait_for_timeout(1300)
            q = p.evaluate("() => { const r = document.querySelector('#main .sx-r').getBoundingClientRect(), d = document.documentElement; return [Math.round(r.top), Math.round(d.scrollHeight - innerHeight - scrollY), document.querySelectorAll('#main .sxt tbody tr').length]; }")
            ck(q[2] == 5 and (-2 <= q[0] <= 140 or q[1] <= 2), '%d번째 줄 → 결과가 화면 위로(또는 맨 끝까지)' % (i + 1), q); shot(p, 'phone_%d' % i)
        li.end(p, 'phone')

def t_two():
    """두 학년을 맡은 선생님 = 학년도 반도 직접 고름 · 두 반에 한 번에 올리고 결과는 두 반 학생"""
    with li.Run() as R:
        s = rd('class-mock.js'); n = s.count("owner: 'Dana'"); assert n >= 1
        c, p = mock(R, '&as=joey&lis=1', s.replace("owner: 'Dana'", "owner: ' Joey '")); tab(p, '듣기'); p.click('#main [data-act=ltNew]'); p.wait_for_timeout(500)
        g = chips(p, 'ltGr'); k = chips(p, 'ltCls'); ck(not any(x.startswith('*') for x in g + k) and len(k) == 2 and '학년을 먼저 골라 주세요' in T(p, '#sd'), '두 학년을 맡음 = 학년도 반도 직접 고름', (g, k))
        p.locator('#sd [data-act=ltGr]', has_text='고2').first.click(); p.wait_for_timeout(200); p.locator('#sd [data-act=ltAud]').first.click(); p.wait_for_timeout(200)
        for i in (0, 1): p.locator('#sd [data-act=ltCls]').nth(i).click(); p.wait_for_timeout(120)
        p.click('#lt-go'); p.wait_for_selector('#sd .lt-ok'); p.click('#sd [data-act=sdClose].fill'); p.wait_for_timeout(900); n = names(p); r = rows(p)
        ck(len(n) == 9 and len(r) == 3 and '고1 A반' in r[0] and '고2 B반' in r[0], '두 반 아홉 학생', (n, r)); shot(p, 'two'); li.end(p, 'two')

def t_mix():
    """원장님이 두 반에 함께 올린 듣기 = Dana 는 자기 반 학생만 · 수도 자기 반만"""
    with li.Run() as R:
        c, b = go(R, 'benjamin'); tab(b, '세트'); b.click('#main [data-act=sxNew]'); b.wait_for_timeout(500); b.click('#sd [data-act=ltTab][data-v=lis]'); b.wait_for_timeout(400); b.locator('#sd [data-act=ltYr]').nth(1).click(); b.wait_for_timeout(200); b.locator('#sd [data-act=ltAud]').first.click(); b.wait_for_timeout(200)
        k = chips(b, 'ltCls')
        for i, x in enumerate(k):
            if not x.startswith('*'): b.locator('#sd [data-act=ltCls]').nth(i).click(); b.wait_for_timeout(120)
        b.click('#lt-go'); b.wait_for_selector('#sd .lt-ok'); b.click('#sd [data-act=sdClose].fill'); b.wait_for_timeout(700); ti = b.evaluate("() => document.querySelector('#main .sx-r h2').innerText"); ck(len(names(b)) == 9, '원장님 = 아홉 학생', names(b))
        ck('올림' not in ' '.join(x for x in rows(b) if '듣기' in x.split('|')[0]), '원장님 화면은 전과 같음(자기 것에는 올린 사람 없음)', rows(b)[:4])
        _, d = go(R, 'dana', c=c); tab(d, '듣기'); r = rows(d); n = names(d); ck(len(r) == 1 and '고2 B반' in r[0] and '고1' not in r[0].split('|')[1] and '/ 4' in r[0] and 'Benjamin 원장님이 올림' in r[0], 'Dana 줄 = 자기 반 이름과 네 학생만', r)
        ck(sorted(n) == sorted(['한겨울', '윤가람', '서은별', '강노을']) and '지금 반 밖' not in T(d) and '고1' not in T(d, '#main .sx-r .mut'), 'Dana 표 = 네 학생 · 남의 반 이름 없음', (n, T(d, '#main .sx-r')[:200])); ck(acts(d) == [], '고치기 없음'); shot(d, 'mix_dana'); li.end(d, 'mix')

def t_wide():
    """폭 여섯 = 넘침 없음 · 그림"""
    with li.Run() as R:
        for w, h in ((360, 780), (390, 844), (768, 1024), (1024, 768), (1366, 900), (1680, 1000)):
            c, p = R.page(w, h, '&as=joey&lis=1', page='class-admin.html'); p.goto(R.url + p._q); p.wait_for_selector('.tabs .ni', timeout=15000, state='attached'); p.wait_for_function('() => !!window.LecLisT', timeout=8000); p.wait_for_timeout(900)
            p.evaluate("() => { const e = [...document.querySelectorAll('.tabs .ni')].filter(e => e.innerText.trim().startsWith('듣기') || /듣기/.test(e.textContent)); (e.find(x => x.offsetParent) || e[0]).click(); }"); p.wait_for_timeout(700); shot(p, 'w%d_1' % w)
            o = p.evaluate("() => document.documentElement.scrollWidth - innerWidth"); n = len(rows(p)); p.click('#main [data-act=ltNew]'); p.wait_for_timeout(600); shot(p, 'w%d_2' % w); o2 = p.evaluate("() => document.documentElement.scrollWidth - innerWidth")
            sm = p.evaluate("() => [...document.querySelectorAll('#main button, #sd button')].filter(e => e.offsetParent && e.getBoundingClientRect().height < 32).map(e => e.innerText.trim().slice(0, 12) + ' ' + Math.round(e.getBoundingClientRect().height))")
            ck(o <= 0 and o2 <= 0 and n == 2 and not p._er and not p._con, '폭 %d' % w, (o, o2, n, p._er, p._con)); print('   낮은 단추', sm[:8])
            p.context.close()
ALL = {'올리기': t_joey, '세사람': t_three, '옛서버': t_old, '반없음': t_nocls, '끊김': t_fail, '늦은부품': t_late, '옛것새것': t_old_new, '폰': t_phone, '두반': t_two, '섞인반': t_mix, '폭': t_wide}
if __name__ == '__main__':
    want = [a for a in sys.argv[1:] if a in ALL] or list(ALL); q = list(want); run = []; fail = []
    if len(want) == 1: ALL[want[0]](); sys.exit(1 if li.OK[1] else 0)
    while q or run:   # 둘씩 함께(서로 물들지 않게 하나씩 따로 켬)
        while q and len(run) < 2: n = q.pop(0); run.append((n, subprocess.Popen([sys.executable, '-X', 'utf8', os.path.abspath(__file__), n], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace')))
        n, p = run.pop(0); o = p.communicate(timeout=300)[0] or ''; no = [x for x in o.split('\n') if x.startswith('✕')]
        print(('○ ' if not no and not p.returncode else '✕ ') + n, '· 맞음 %d' % sum(x.startswith('○') for x in o.split('\n')), '' if not p.returncode or no else o[-300:]); [print('   ', x[:300]) for x in no]
        if no or p.returncode: fail.append(n)
    print('끝:', '모두 맞음' if not fail else fail); sys.exit(1 if fail else 0)
