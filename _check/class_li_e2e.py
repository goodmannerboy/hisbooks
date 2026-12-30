# -*- coding: utf-8 -*-
"""히즈클래스 «모의고사 듣기 · 수업 자료 · 안 들어온 학생»(LI1 · §8-309) 화면 시험 · 연습 서버(?demo=1&lis=1)
python _check/class_li_e2e.py            (전부 · 10분쯤)
python _check/class_li_e2e.py 풀기 자료   (이름이 든 것만)
- 이름: 풀기 · 자료 · 알림 · 끊김 · 화면꼴 · 옛서버 · 화면꼴2 · 선생님첫모습 · 문서올리기 · 듣기올리기 · 문서줄 · 선생님폰 · 폰창 · 잘못된파일 · 올리다끊김 · 인터넷없음 · 올리고풀고 · 조용히 · 안들어온학생 · 올리기고침 · 학생고침
- 소리 · 그림 · 문항은 모두 연습용으로 직접 지은 것 · 문서 읽기 시험만 pdf.js 를 바깥에서 받고 나머지 바깥 요청은 막음
- HIS_LI_SHOTS=폴더 면 그림을 남김
"""
import sys, os, re, time, threading, http.server, socketserver, subprocess, tempfile, urllib.parse
sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOT = os.environ.get('HIS_LI_SHOTS') or ''
UA = 'Mozilla/5.0 (Linux; Android 14; SM-S921N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Mobile Safari/537.36'
IOS = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Mobile/15E148 Safari/604.1'
from playwright.sync_api import sync_playwright


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def translate_path(self, path):
        p = urllib.parse.unquote(path.split('?')[0].split('#')[0]).lstrip('/')
        return os.path.join(REPO, p)
    def end_headers(self):
        self.send_header('Cache-Control', 'no-store'); super().end_headers()


class S(socketserver.ThreadingTCPServer):
    daemon_threads = True; request_queue_size = 64


class Run:
    def __enter__(self):
        while 1:   # 크롬이 막는 문 번호(6566 등)가 걸리면 다시 고름
            self.s = S(('127.0.0.1', 0), H)
            if self.s.server_address[1] not in (1719, 1720, 1723, 2049, 3659, 4045, 4190, 5060, 5061, 6000, 6566, 6665, 6666, 6667, 6668, 6669, 6679, 6697, 10080): break
            self.s.server_close()
        threading.Thread(target=self.s.serve_forever, daemon=True).start()
        self.url = 'http://127.0.0.1:%d/' % self.s.server_address[1]
        self.pw = sync_playwright().start()
        self.br = self.pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required', '--mute-audio'])
        return self
    def __exit__(self, *a):
        self.br.close(); self.pw.stop(); self.s.shutdown()
    def page(self, w=390, h=844, q='', pre='', dark=False, ua=UA, dsf=1, page='class.html', **kw):
        mob = w < 1000
        c = self.br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=dsf, has_touch=mob, is_mobile=mob, locale='ko-KR', user_agent=ua if mob else None,
                                color_scheme='dark' if dark else 'light', service_workers='block', **kw)
        def rt(r):
            if r.request.url.startswith((self.url, 'data:', 'blob:')): r.continue_()
            else: r.abort()
        c.route('**/*', rt)
        c.add_init_script("try { if (!localStorage.getItem('hc-set-cls')) localStorage.setItem('hc-set-cls', '*'); } catch (e) {}")   # FD1 «모든 세트»에서 시작
        if dark: c.add_init_script("try { localStorage.setItem('lec-scheme', '\"dark\"'); } catch (e) {}")   # 어둡게 = 앱에서 고른 폰만(12-30 · 기본은 늘 밝게)
        if pre: c.add_init_script(pre)
        p = c.new_page(); p.set_default_timeout(8000); p._er = []; p._con = []
        p.on('pageerror', lambda e: p._er.append(str(e)[:400]))
        p.on('console', lambda m: p._con.append(m.text[:300]) if m.type == 'error' and 'ERR_FAILED' not in m.text else None)
        p._q = page + '?demo=1&t=1' + q
        return c, p
    def login(self, p, name='김하늘', pin='1234', h=''):
        p.goto(self.url + p._q + h)
        p.wait_for_selector('#lgName')
        p.fill('#lgName', name); p.fill('#lgPin', pin); p.click('#lgBtn')
        p.wait_for_function("() => document.querySelector('.cons [data-act=agree]') || document.querySelector('#setGrp .srow') || document.querySelector('.row') || document.querySelector('.lisw') || document.querySelector('.nf-c')")
        if p.locator('.cons [data-act=agree]').count(): p.click('.cons [data-act=agree]')
        p.wait_for_timeout(1300)


def shot(p, n, full=False):
    if not SHOT: return ''
    f = os.path.join(SHOT, n + '.png'); p.screenshot(path=f, full_page=full); return f


def txt(p, sel='body'):
    return p.evaluate("(s) => { const e = document.querySelector(s); return e ? e.innerText.replace(/\\u00a0/g, ' ').replace(/\\n+/g, ' | ') : '(없음)'; }", sel)


DOCS = os.path.join(tempfile.gettempdir(), 'his_class_check', 'li_docs')


def mkdoc():
    """시험용 파일(모두 직접 지은 글 · 그림): PDF 여러 꼴 · 사진 · 못 올리는 파일"""
    if os.path.isfile(os.path.join(DOCS, '듣기.mp3')): return
    import io, fitz
    from PIL import Image, ImageDraw
    D = DOCS; os.makedirs(D, exist_ok=True)
    def pdf(n, name, w=595, h=842, font=None, **kw):
        d = fitz.open()
        for i in range(n):
            p = d.new_page(width=w, height=h)
            if font == 'korea': p.insert_text((60, 90), '관계대명사 정리 %d쪽' % (i + 1), fontname='korea', fontsize=22); p.insert_text((60, 140), 'The book that I read was fun.', fontname='korea', fontsize=14)
            else:
                p.insert_font(fontname='mg', fontfile=r'C:\Windows\Fonts\malgun.ttf')
                p.insert_text((60, 90), '관계대명사 정리 %d쪽' % (i + 1), fontname='mg', fontsize=22)
                for k in range(18): p.insert_text((60, 140 + k * 30), '%d. The book that I read was fun. 내가 읽은 책은 재미있었다.' % (k + 1), fontname='mg', fontsize=13)
            p.draw_rect(fitz.Rect(40, 40, w - 40, h - 40), color=(0, .3, .2))
        d.save(os.path.join(D, name), garbage=3, deflate=True, **kw)
    pdf(4, '관계대명사 정리.pdf')
    pdf(2, '분사구문_연습_문제.pdf', 842, 595)
    pdf(1, 'korea.pdf', font='korea')
    pdf(2, '암호.pdf', encryption=fitz.PDF_ENCRYPT_AES_256, owner_pw='o', user_pw='u')
    pdf(201, '많음.pdf')
    io.open(os.path.join(D, '깨짐.pdf'), 'wb').write(b'%PDF-1.4\nbroken file')
    for i, (n, c) in enumerate((('IMG_2031.jpg', (250, 245, 230)), ('IMG_2032.jpg', (235, 245, 250)), ('판서 사진.png', (240, 250, 240)))):
        im = Image.new('RGB', (3024, 4032) if i < 2 else (1600, 1000), c); g = ImageDraw.Draw(im)
        for k in range(12): g.line((200, 300 + k * 60, im.size[0] - 200, 300 + k * 60), fill=(20, 70, 50), width=8)
        if n.endswith('jpg'):
            ex = Image.Exif(); ex[0x010F] = 'TESTCAM'; gps = ex.get_ifd(0x8825); gps[1] = 'N'; gps[2] = (36.0, 1.0, 1.0); gps[3] = 'E'; gps[4] = (129.0, 1.0, 1.0); ex[0x0112] = 6
            im.save(os.path.join(D, n), quality=90, exif=ex)
        else: im.save(os.path.join(D, n))
    io.open(os.path.join(D, '시험범위.hwp'), 'wb').write(b'\xd0\xcf\x11\xe0hwp')
    io.open(os.path.join(D, '듣기.mp3'), 'wb').write(b'ID3')


OK = [0, 0]


def ck(b, m, more=''):
    OK[0 if b else 1] += 1
    print('○' if b else '✕', m, more if (more and not b) else '')


def f(n):
    mkdoc()
    return os.path.join(DOCS, n)


def tea(R, w=1366, h=900, q='&lis=1', net=False, **kw):
    c, p = R.page(w, h, q, page='class-admin.html', **kw)
    if net:   # PDF 부품만 바깥에서(문서 읽기 시험)
        def rt(r):
            u = r.request.url
            if u.startswith((R.url, 'data:', 'blob:', 'https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/', 'https://cdn.jsdelivr.net/npm/pdfjs-dist@3.11.174/cmaps/')): r.continue_()
            else: r.abort()
        c.unroute('**/*'); c.route('**/*', rt)
    p.goto(R.url + p._q)
    p.wait_for_selector('.tabs .ni', timeout=15000)
    p.wait_for_function('() => !!window.LecLisT', timeout=8000) if 'nolt' not in kw else None
    p.wait_for_timeout(900)
    return c, p


def tab(p, n):
    p.click('.tabs .ni:nth-child(%d)' % n); p.wait_for_timeout(500)


def end(p, name):
    ck(not p._er and not p._con, '오류 없음', str(p._er[:3]) + str(p._con[:3]))
    print(name, '○', OK[0], '✕', OK[1])


def t_a2():
    """학생: 듣기 처음부터 끝까지 · 뒤로 · 새로 고침 · 끊김"""
    bad = []
    def ck(n, c, x=''):
        print(('○ ' if c else '✕ ') + n, '' if c else x)
        if not c: bad.append(n)
    ANS = [3, 1, 5, 2, 4, 1, 3, 5, 2, 4, 3, 1, 2, 5, 4, 2, 3]
    J = "() => document.querySelector('%s')?.innerText.replace(/\\n+/g,' | ') || ''"
    AU = "() => { const a = window.__au; return a ? { t: a.currentTime, p: a.paused, r: a.readyState } : null; }"
    PRE = "(() => { const A = window.Audio; window.Audio = function () { const a = new A(); window.__au = a; return a; }; })();"
    with Run() as R:
        c, p = R.page(q='&lis=1', pre=PRE)
        R.login(p)
        p.click('#setGrp .srow[data-act=s1lis]'); p.wait_for_selector('.lisw #lsA')
        ck('제목 · 번호', '10월 고1 듣기' in txt(p) and '1 / 17' in txt(p, '#lsC'))
        ck('그림이 보임', p.evaluate("() => { const i = document.querySelector('#lsQ img'); return i.complete && i.naturalWidth === 984; }"))
        # 재생
        p.click('#lsP'); p.wait_for_function('() => window.__au && window.__au.currentTime > .3', timeout=6000)
        a = p.evaluate(AU); ck('재생됨', a and not a['p'] and a['t'] > 0.3, a); ck('이름', '1번 듣는 중' in txt(p, '.lsp'), txt(p, '.lsp'))
        # 듣는 중에 고름 = 머묾
        p.click('#lsA [data-l=p3]'); p.wait_for_timeout(700)
        ck('듣는 중에 고르면 그대로', txt(p, '#lsC') == '1 / 17' and p.get_attribute('#lsA [data-l=p3]', 'aria-pressed') == 'true', txt(p, '#lsC'))
        # 다음 번호로 저절로
        p.evaluate('() => { __au.currentTime = 11.6; }'); p.wait_for_timeout(1500)
        ck('소리가 2번에 오면 2번 문항', txt(p, '#lsC') == '2 / 17' and '2번 듣는 중' in txt(p, '.lsp'), txt(p, '#lsC') + txt(p, '.lsp'))
        # 안 고르고 3번이 옴 = 2.5초 뒤에 넘어감
        p.evaluate('() => { __au.currentTime = 23.8; }'); p.wait_for_timeout(1400)
        ck('안 고른 문항은 잠깐 머묾', txt(p, '#lsC') == '2 / 17', txt(p, '#lsC')); p.wait_for_timeout(2300)
        ck('그 뒤에 넘어감', txt(p, '#lsC') == '3 / 17', txt(p, '#lsC'))
        # 지난 번호를 눌러 고름 → 지금 듣는 문항으로
        p.wait_for_timeout(400); p.click('#lsN [data-l=n1]'); p.wait_for_timeout(100); ck('칸을 누르면 그 문항', txt(p, '#lsC') == '2 / 17')
        p.click('#lsA [data-l=p1]'); p.wait_for_timeout(800); ck('고르면 지금 듣는 문항으로', txt(p, '#lsC') == '3 / 17', txt(p, '#lsC'))
        # ↺
        p.click('#lsR'); p.wait_for_timeout(500); a = p.evaluate(AU); ck('↺ = 그 문항 처음부터', 24 <= a['t'] < 25.5, a)
        # 멈춤
        p.click('#lsP'); p.wait_for_timeout(300); a = p.evaluate(AU); ck('멈춤', a['p'])
        ck('아래 글', '15문항 남았어요' in txt(p, '#lsF'), txt(p, '#lsF'))
        # 멈춘 채로 고르면 다음 번호로
        for i in range(2, 17):
            v = ANS[i] if i + 1 not in (8, 11, 15) else ANS[i] % 5 + 1
            ck('%d번 차례' % (i + 1), txt(p, '#lsC') == '%d / 17' % (i + 1), txt(p, '#lsC'))
            p.wait_for_timeout(380); p.click('#lsA [data-l=p%d]' % v); p.wait_for_timeout(560)
        ck('다 고르면 채점하기', '채점하기' in txt(p, '#lsF'), txt(p, '#lsF'))
        shot(p, 'a2_full')
        # 저장됨 → 새로 고침해도 남음
        p.wait_for_timeout(2300)
        ck('서버에 저장', p.evaluate("() => { const d = JSON.parse(localStorage.getItem(Object.keys(localStorage).find(k => { try { return !!JSON.parse(localStorage.getItem(k)).li; } catch (e) { return false; } }))); return Object.keys(d.li.tr).filter(k => k.includes('000000000001|')).length; }") >= 1)
        p.reload(); p.wait_for_selector('.lisw #lsA'); p.wait_for_timeout(300)
        ck('새로 고침 = 고른 답 그대로', '채점하기' in txt(p, '#lsF') and p.evaluate("() => document.querySelectorAll('#lsN b').length") == 17, txt(p, '#lsF'))
        # 채점
        p.click('[data-l=end]'); p.wait_for_selector('.lisw .big')
        ck('채점 화면', '14 / 17' in txt(p, '.big') and '틀린 문항 3개' in txt(p, '.big'), txt(p, '.big'))
        ck('틀린 줄', '8번 | 언급되지 않은 것 | 내 답 1' in txt(p, '.wl'), txt(p, '.wl'))
        shot(p, 'a2_res')
        # 다시 듣기
        p.click('[data-l=rt]'); p.wait_for_timeout(900)
        a = p.evaluate(AU); ck('8번 대본부터 다시 들림', 85.5 <= a['t'] < 89 and not a['p'], a); ck('1 / 3', txt(p, '#lsC') == '1 / 3')
        ck('틀린 답은 다시 못 누름', p.evaluate("() => document.querySelector('#lsA [data-l=p1]').disabled"))
        p.click('#lsA [data-l=p5]'); p.wait_for_timeout(300)
        ck('맞았어요 + 해설', '맞았어요' in txt(p, '#lsM') and '8번 해설' in txt(p, '#lsM') and p.evaluate("() => { const i = document.querySelector('#lsM img'); return i.complete && i.naturalWidth > 0; }"), txt(p, '#lsM'))
        ck('다음 단추', '다음 11번' in txt(p, '#lbR'), txt(p, '#lbR')); shot(p, 'a2_rt')
        p.click('[data-l=next]'); p.wait_for_timeout(500)
        ck('11번', txt(p, '#lsC') == '2 / 3' and 121 <= p.evaluate(AU)['t'] < 126, p.evaluate(AU)); p.click('#lsA [data-l=p1]'); p.wait_for_timeout(200)
        ck('다시 틀림 = 정답을 알려 줌', '정답은 3번이에요' in txt(p, '#lsM'), txt(p, '#lsM'))
        # 기기 뒤로 = 결과
        p.go_back(); p.wait_for_timeout(500); ck('뒤로 = 결과', p.locator('.big').count() == 1 and '다시 맞힘' in txt(p, '.wl'), p.evaluate('location.hash'))
        ck('소리 멈춤', p.evaluate(AU)['p'])
        # 해설지
        p.click('[data-l=xs]'); p.wait_for_timeout(500); ck('해설지', txt(p, '.sht') == '해설지' and p.locator('.lxs .lq').count() == 16 and '16·17번' in txt(p, '.lxs').replace(' ', ''), txt(p, '.lxs')[-80:]); shot(p, 'a2_xs')
        p.click('.lxs img >> nth=0', position={'x': 24, 'y': 10}); p.wait_for_timeout(300); ck('머리를 누르면 크게 보기', p.locator('.lisz').count() == 1); shot(p, 'a2_zoom')
        p.go_back(); p.wait_for_timeout(300); ck('뒤로 = 크게 보기만 닫힘', p.locator('.lisz').count() == 0 and txt(p, '.sht') == '해설지')
        p.go_back(); p.wait_for_timeout(300); ck('뒤로 = 결과', p.locator('.big').count() == 1)
        p.go_back(); p.wait_for_timeout(600); ck('뒤로 = 목록', p.locator('#setGrp').count() == 1 and p.evaluate('location.hash') in ('', '#'), p.evaluate('location.hash'))
        ck('목록 타일', '틀린 문항 2개' in txt(p, '#setGrp'), txt(p, '#setGrp'))
        shot(p, 'a2_home')
        # 다시 열어 다 맞힘
        p.click('#setGrp .srow[data-act=s1lis]'); p.wait_for_selector('.big'); p.click('[data-l=rt]'); p.wait_for_timeout(300)
        p.click('#lsA [data-l=p3]'); p.wait_for_timeout(100); p.click('[data-l=next]'); p.wait_for_timeout(200); p.click('#lsA [data-l=p4]'); p.wait_for_timeout(100)
        ck('마지막 = 결과 보기', '결과 보기' in txt(p, '#lbR')); p.click('[data-l=next]'); p.wait_for_timeout(500)
        ck('다시 모두 맞힘', '다시 모두 맞혔어요' in txt(p, '.big') and '목록으로' in txt(p, '#app'), txt(p, '.big'))
        p.click('.ft [data-l=back]'); p.wait_for_timeout(600)
        ck('끝난 듣기는 뒤로', p.locator('#setGrp').count() == 1 and '2026년 10월' not in txt(p, '#setGrp .s1g'), txt(p, '#setGrp'))
        print('오류', p._er, p._con); ck('화면 오류 없음', not p._er and not p._con)
    print('\n끝:', '모두 맞음' if not bad else '✕ %d' % len(bad), bad)


def t_a3():
    """학생: 수업 자료 · 알림으로 들어옴 · 주소로 바로 · 없는 것 · 함수 없는 서버 · 동의 전"""
    import re
    bad = []
    def ck(n, c, x=''):
        print(('○ ' if c else '✕ ') + n, '' if c else x)
        if not c: bad.append(n)
    L1, D1 = 'a11d0000-0200-4000-8000-000000000001', 'a11d0000-0300-4000-8000-000000000001'
    with Run() as R:
        c, p = R.page(q='&lis=1')
        R.login(p)
        p.click('#docGrp .srow >> nth=0'); p.wait_for_selector('.lisd .ldp img'); p.wait_for_timeout(500)
        ck('자료 머리', '문서 · 4쪽' in txt(p, '.ldh') and '관계대명사 정리' in txt(p, '.ldh') and '저장' in txt(p, '.ldh'), txt(p, '.ldh'))
        ck('쪽 그림', p.evaluate("() => { const i = document.querySelectorAll('.ldp img'); return i.length === 4 && i[0].naturalWidth === 1240; }"))
        shot(p, 'a3_doc')
        p.click('.ldp img >> nth=0'); p.wait_for_timeout(300); ck('크게', p.locator('.lisz').count() == 1); p.click('.lzx'); p.wait_for_timeout(300); ck('닫힘', p.locator('.lisz').count() == 0 and p.locator('.lisd').count() == 1)
        with p.expect_download(timeout=5000) as d: p.click('.lds')
        ck('저장', bool(d.value.suggested_filename), d.value.suggested_filename); ck('저장 안내 글', len(txt(p, '#ldN')) > 5, txt(p, '#ldN')); print('   안내:', txt(p, '#ldN'))
        p.click('.lisd .backb'); p.wait_for_timeout(600)
        ck('목록으로 · 새 표시 없어짐', p.locator('#docGrp').count() == 1 and '새' not in txt(p, '#docGrp .srow >> nth=0'.split(' >>')[0]), txt(p, '#docGrp'))
        ck('어두운 바탕이 남지 않음', p.evaluate("() => getComputedStyle(document.body).backgroundColor") != 'rgb(13, 36, 26)')
        p.click('#docGrp .srow >> nth=1'); p.wait_for_selector('.ldp img'); ck('보기만 = 저장 없음', p.locator('.lds').count() == 0); p.go_back(); p.wait_for_timeout(500)
        ck('기기 뒤로 = 목록', p.locator('#docGrp').count() == 1)
        p.click('[data-act=s1dmore]'); p.wait_for_timeout(200); ck('지난 것 더', p.locator('#docGrp .srow').count() == 5)
        p.click('#docGrp .srow >> nth=2'); p.wait_for_selector('.ldp img'); ck('사진', '사진 · 1장' in txt(p, '.ldh'), txt(p, '.ldh')); p.go_back(); p.wait_for_timeout(400)
        # 주소로 바로 · 알림 주소로 바로
        for nm, h, sel in (('주소로 바로 듣기', '#l=' + L1, '.lisw #lsA'), ('안의 화면 주소 = 처음부터', '#l=' + L1 + '~r', '.lisw #lsA'), ('자료 주소', '#d=' + D1, '.ldp img'), ('알림(듣기)', '#v=00000000-0007-' + L1[14:], '.lisw #lsA'), ('알림(자료)', '#v=00000000-0008-' + D1[14:], '.ldp img')):
            p.goto('about:blank'); p.goto(R.url + p._q + h)
            try: p.wait_for_selector(sel, timeout=4000); ok = True
            except Exception: ok = False
            ck(nm, ok and '~' not in p.evaluate('location.hash') and '#v=' not in p.evaluate('location.hash'), p.evaluate('location.hash') + txt(p)[:200])
            p.click('.backb'); p.wait_for_timeout(500); ck('  목록으로', p.locator('#setGrp').count() == 1 and p.evaluate('location.hash') == '', p.evaluate('location.hash'))
        # 없는 것
        p.goto('about:blank'); p.goto(R.url + p._q + '#l=' + L1[:-1] + '9'); p.wait_for_timeout(1200); ck('없는 듣기', '지금은 들을 수 없는 듣기예요' in txt(p), txt(p)[:200])
        p.click('.lisw .btn-fill'); p.wait_for_timeout(500); ck('  목록으로', p.locator('#setGrp').count() == 1)
        p.goto('about:blank'); p.goto(R.url + p._q + '#v=00000000-0007-4000-8000-00000000000f'); p.wait_for_timeout(1500); ck('없는 알림 = 목록', p.locator('#setGrp').count() == 1 and p.evaluate('location.hash') == '', txt(p)[:100])
        # 앱이 열려 있을 때 알림을 누름
        p.evaluate("() => navigator.serviceWorker && navigator.serviceWorker.dispatchEvent(new MessageEvent('message', { data: { t: 'open', ids: ['00000000-0007-4000-8000-000000000001'], open: ['00000000-0007-4000-8000-000000000001'] } }))"); p.wait_for_timeout(900); print('  알림 말:', p.evaluate('location.hash'))
        print('오류', p._er, p._con); ck('화면 오류 없음', not p._er and not p._con)
    print('\n끝:', '모두 맞음' if not bad else '✕ %d' % len(bad), bad)


def t_b1():
    """앱이 켜져 있을 때 알림을 누름 · 목록이 온 뒤 새 듣기가 올라옴"""
    bad = []
    def ck(n, c, x=''):
        print(('○ ' if c else '✕ ') + n, '' if c else x)
        if not c: bad.append(n)
    MSG = "(ids) => navigator.serviceWorker.dispatchEvent(new MessageEvent('message', { data: { type: 'lec-open', ids } }))"
    L, D = '00000000-0007-4000-8000-000000000001', '00000000-0008-4000-8000-000000000001'
    with Run() as R:
        c, p = R.page(q='&lis=1'); R.login(p)
        p.evaluate(MSG, [L]); p.wait_for_selector('.lisw #lsA'); ck('목록에서 듣기 알림', True)
        p.evaluate(MSG, [D]); p.wait_for_selector('.ldp img'); ck('듣기에서 자료 알림', p.evaluate('location.hash').startswith('#d='))
        p.go_back(); p.wait_for_timeout(600); ck('뒤로 = 목록', p.locator('#setGrp').count() == 1, p.evaluate('location.hash') + txt(p)[:80])
        p.evaluate(MSG, [L, D]); p.wait_for_timeout(900); ck('여럿 = 목록', p.locator('#setGrp').count() == 1 and p.locator('.lisw').count() == 0); n0 = int((re.search(r'(\d+)개 더', txt(p, '#setGrp')) or [0, 0])[1])
        # 목록에 없던 것(방금 올라옴) = 다시 받고 엶
        p.evaluate("""() => { const k = Object.keys(localStorage).find(k => { try { return !!JSON.parse(localStorage.getItem(k)).li; } catch (e) { return false; } }), d = JSON.parse(localStorage.getItem(k));
          const x = JSON.parse(JSON.stringify(d.li.lis[0])); x.id = 'a11d0000-0200-4000-8000-0000000000aa'; x.title = '2026년 6월 고1'; delete x.demo; d.li.lis.push(x); localStorage.setItem(k, JSON.stringify(d)); }""")
        p.evaluate(MSG, ['00000000-0007-4000-8000-0000000000aa']); p.wait_for_selector('.lisw #lsA'); ck('방금 올라온 것도 엶', '6월 고1 듣기' in txt(p))
        p.click('.backb'); p.wait_for_timeout(500); t = txt(p, '#setGrp'); ck('목록에 있음(보이거나 «N개 더»가 하나 늘어남)', '6월 고1' in t or int((re.search(r'(\d+)개 더', t) or [0, 0])[1]) == n0 + 1, (n0, t))
        ck('오류 없음', not p._er and not p._con, (p._er, p._con))
    print('끝:', '모두 맞음' if not bad else bad)


def t_b2():
    """끊김: 여는 중 · 고르는 중 · 채점하는 중"""
    bad = []
    def ck(n, c, x=''):
        print(('○ ' if c else '✕ ') + n, '' if c else x)
        if not c: bad.append(n)
    with Run() as R:
        c, p = R.page(q='&lis=1'); R.login(p)
        p.evaluate('() => { window.__lecOffline = true; }')
        p.click('#setGrp .srow[data-act=s1lis]'); p.wait_for_selector('[data-l=again]'); ck('여는 중 끊김 = 안내 · 다시', '다시 해 보기' in txt(p) and '목록으로' in txt(p), txt(p)); shot(p, 'b2_off')
        p.evaluate('() => { window.__lecOffline = false; }'); p.click('[data-l=again]'); p.wait_for_selector('.lisw #lsA'); ck('다시 = 열림', True)
        p.evaluate('() => { window.__lecOffline = true; }')
        for i in range(17): p.click('#lsA [data-l=p2]'); p.wait_for_timeout(500)
        p.wait_for_timeout(300); p.click('[data-l=end]'); p.wait_for_timeout(700); ck('채점하다 끊김', '채점하지 못했어요' in txt(p, '#lsF') and '채점하기' in txt(p, '#lsF'), txt(p, '#lsF')); shot(p, 'b2_end')
        p.click('.backb'); p.wait_for_timeout(500); ck('목록 타일 = 채점 전', '채점 전' in txt(p, '#setGrp') and '아직' not in txt(p, '#setGrp'), txt(p, '#setGrp'))
        p.evaluate('() => { window.__lecOffline = false; }')
        p.click('#setGrp .srow[data-act=s1lis]'); p.wait_for_selector('.lisw #lsA'); p.wait_for_timeout(300); ck('고른 답이 남아 있음', '채점하기' in txt(p, '#lsF') and p.locator('#lsN b').count() == 17, txt(p, '#lsF'))
        p.click('[data-l=end]'); p.wait_for_selector('.big'); ck('이어서 채점', '/ 17' in txt(p, '.big'), txt(p, '.big'))
        ck('기기에 남긴 답은 지움', p.evaluate("() => { const o = JSON.parse(localStorage.getItem('lec-lis0') || '{}'); return Object.values(o).every(m => !Object.keys(m).length); }"))
        ck('오류 없음', not p._er, p._er)
    print('끝:', '모두 맞음' if not bad else bad)


def t_b3():
    """아이폰 · 카카오톡 · 좁은 폰 · 어두운 화면 · PC"""
    bad = []
    def ck(n, c, x=''):
        print(('○ ' if c else '✕ ') + n, '' if c else x)
        if not c: bad.append(n)
    OV = "() => [document.documentElement.scrollWidth, innerWidth]"
    SM = """() => [...document.querySelectorAll('.lisw *, .lisd *')].filter(e => e.children.length === 0 && e.textContent.trim() && e.getClientRects().length && parseFloat(getComputedStyle(e).fontSize) < 12).map(e => e.className + ':' + e.textContent.slice(0, 20))"""
    HT = """() => [...document.querySelectorAll('.lisw button, .lisd button, .lisd a')].filter(e => { const r = e.getBoundingClientRect(); return r.width && (r.height < 43.5); }).map(e => (e.getAttribute('data-l') || e.className) + ' ' + Math.round(e.getBoundingClientRect().height))"""
    def walk(R, nm, sh, **k):
        c, p = R.page(q='&lis=1', **k); R.login(p)
        ck(nm + ' 집 가로 넘침 없음', (lambda a: a[0] <= a[1])(p.evaluate(OV)), p.evaluate(OV))
        if sh: p.locator('#setGrp').scroll_into_view_if_needed(); shot(p, 'b3_%s_home' % sh)
        p.click('#setGrp .srow[data-act=s1lis]'); p.wait_for_selector('.lisw #lsA'); p.click('#lsA [data-l=p2]'); p.wait_for_timeout(700)
        ck(nm + ' 듣기 넘침 없음', (lambda a: a[0] <= a[1])(p.evaluate(OV)), p.evaluate(OV)); ck(nm + ' 12px 이상', not p.evaluate(SM), p.evaluate(SM)); ck(nm + ' 누름 44px', not p.evaluate(HT), p.evaluate(HT))
        if sh: shot(p, 'b3_%s_lis' % sh)
        p.click('.backb'); p.wait_for_timeout(400)
        p.evaluate("""() => { const k = Object.keys(localStorage).find(k => { try { return !!JSON.parse(localStorage.getItem(k)).li; } catch (e) { return false; } }), d = JSON.parse(localStorage.getItem(k)), r = d.key[d.key.length - 1].sid, t = 'a11d0000-0200-4000-8000-000000000001|' + r, n = new Date().toISOString();
          d.li.tr[t] = { pick: [3,1,5,2,4,1,3,1,2,4,4,1,2,5,5,2,3], fix: null, seen: '111', first_at: n, last_at: n, graded_at: n }; localStorage.setItem(k, JSON.stringify(d)); }""")
        p.click('#setGrp .srow[data-act=s1lis]'); p.wait_for_selector('.lisw .big'); p.wait_for_timeout(300)
        ck(nm + ' 결과 넘침 없음', (lambda a: a[0] <= a[1])(p.evaluate(OV))); ck(nm + ' 결과 12px · 44px', not p.evaluate(SM) and not p.evaluate(HT), (p.evaluate(SM), p.evaluate(HT)))
        if sh: shot(p, 'b3_%s_res' % sh)
        p.click('[data-l=xs]'); p.wait_for_timeout(300); ck(nm + ' 해설지 넘침 없음', (lambda a: a[0] <= a[1])(p.evaluate(OV)))
        p.go_back(); p.wait_for_timeout(200); p.click('.backb'); p.wait_for_selector('#docGrp'); p.wait_for_timeout(300)
        p.click('#docGrp .srow >> nth=0'); p.wait_for_selector('.ldp img'); p.wait_for_timeout(200); ck(nm + ' 자료 넘침 없음', (lambda a: a[0] <= a[1])(p.evaluate(OV))); ck(nm + ' 자료 44px', not p.evaluate(HT), p.evaluate(HT))
        if sh: shot(p, 'b3_%s_doc' % sh)
        r = p.evaluate("() => { const a = document.querySelector('.lds'); return [a.target, a.getAttribute('href').slice(0, 5)]; }")
        p.evaluate("() => { document.querySelector('.lds').removeAttribute('href'); }"); p.click('.lds'); n = txt(p, '#ldN')
        ck(nm + ' 오류 없음', not p._er and not p._con, (p._er, p._con)); c.close(); return r, n
    with Run() as R:
        import sys
        r, n = walk(R, '320', '320', w=320, h=568); print('  ', r, n)
        r, n = walk(R, '아이폰', '', w=390, h=844, ua=IOS); print('  ', r, n); ck('아이폰 = 새 창', r[0] == '_blank')
        r, n = walk(R, '카톡', '', w=390, h=844, ua=IOS + ' KAKAOTALK 25.1.0'); print('  ', r, n); ck('카톡 = 바로', r[0] == '')
    print('끝:', '모두 맞음' if not bad else bad)


def t_b4():
    """함수를 아직 안 넣은 서버 · 동의 전 · 세트가 없고 듣기만 · 자료만 · 나가기"""
    bad = []
    def ck(n, c, x=''):
        print(('○ ' if c else '✕ ') + n, '' if c else x)
        if not c: bad.append(n)
    with Run() as R:
        c, p = R.page(q='&lis=0'); R.login(p); ck('옛 서버 = 전 그대로', p.locator('#docGrp').count() == 0 and '듣기' not in txt(p, '#setGrp') and not p._er, txt(p, '#setGrp')); c.close()
        c, p = R.page(q=''); R.login(p); ck('올린 것이 없음 = 전 그대로', p.locator('#docGrp').count() == 0 and '듣기' not in txt(p, '#setGrp') and not p._er, txt(p, '#setGrp')); c.close()
        # 동의 전
        c, p = R.page(q='&lis=1'); p.goto(R.url + p._q); p.wait_for_selector('#lgName'); p.fill('#lgName', '최새봄'); p.fill('#lgPin', '4567'); p.click('#lgBtn'); p.wait_for_timeout(1800)
        t = txt(p); print('  ', t[:260]); a = p.locator('.cons [data-act=agree]').count()
        if a:
            ck('안내 글에 듣기 · 자료', '듣기에서 고른 답' in t and '연 수업 자료' in t); p.click('.cons [data-act=agree]'); p.wait_for_timeout(1500)
        ck('동의 뒤 나옴', p.locator('#docGrp').count() == 1 and '듣기' in txt(p, '#setGrp'), txt(p)[:300]); ck('오류 없음', not p._er and not p._con, (p._er, p._con)); c.close()
        # 듣기만 · 자료만: 세트 답을 막음
        PRE = """(() => { const cut = r => { if (r) { r.sets = []; r.due = null; } return r; };
          const f = () => { const L = window.Lec; if (!L || !L.setHome || !L.v2u) return setTimeout(f, 1); const o = L.setHome, h = L.v2u.home; L.setHome = function () { return o.apply(this, arguments).then(cut); }; L.v2u.home = function () { return h.apply(this, arguments).then(cut); }; }; f(); })();"""
        c, p = R.page(q='&lis=1', pre=PRE); R.login(p); p.wait_for_timeout(500); print('  noset:', txt(p, '#setGrp'), '/', txt(p, '#docGrp')[:60]); ck('듣기만 있어도 이름 = 학습 세트 · 칸 이름 = 듣기', txt(p, '#setGrpT') == '학습 세트' and p.evaluate("() => [...document.querySelectorAll('#setGrp .tile b')].map((e) => e.textContent).join()").replace('듣기', '').strip(',') == '', txt(p, '#setGrp')); shot(p, 'b4_only')
        p.click('#setGrp .srow'); p.wait_for_selector('.lisw #lsA'); p.click('#lsA [data-l=p1]'); p.wait_for_timeout(300); p.click('.backb'); p.wait_for_timeout(500); ck('뒤로', p.locator('#setGrp').count() == 1)
        # 나가기
        ck('나가기 전 기기에 답 있음', p.evaluate("() => !!localStorage.getItem('lec-lis0')"))
        p.click('.lth [data-act=me], .top [data-act=me]') if p.locator('[data-act=me]').count() else p.evaluate("() => [...document.querySelectorAll('.top button')].pop().click()")
        p.wait_for_timeout(500); print('  나가기 단추', p.locator('[data-act=logout]').count()); p.click('[data-act=logout]'); p.wait_for_timeout(900); p.click('[data-act=logout]'); p.wait_for_timeout(600)
        if p.locator('[data-act=out]').count(): p.click('[data-act=out]'); p.wait_for_timeout(600)
        print('  ', txt(p)[:120]); ck('나가면 답도 지움', p.evaluate("() => localStorage.getItem('lec-lis0') === null"), p.evaluate("() => localStorage.getItem('lec-lis0')"))
        ck('오류 없음', not p._er and not p._con, (p._er, p._con))
    print('끝:', '모두 맞음' if not bad else bad)


def t_b5():
    """아이폰 · 카카오톡 · 좁은 폰 · 어두운 화면 · PC"""
    bad = []
    def ck(n, c, x=''):
        print(('○ ' if c else '✕ ') + n, '' if c else x)
        if not c: bad.append(n)
    OV = "() => [document.documentElement.scrollWidth, innerWidth]"
    SM = """() => [...document.querySelectorAll('.lisw *, .lisd *')].filter(e => e.children.length === 0 && e.textContent.trim() && e.getClientRects().length && parseFloat(getComputedStyle(e).fontSize) < 12).map(e => e.className + ':' + e.textContent.slice(0, 20))"""
    HT = """() => [...document.querySelectorAll('.lisw button, .lisd button, .lisd a')].filter(e => { const r = e.getBoundingClientRect(); return r.width && (r.height < 43.5); }).map(e => (e.getAttribute('data-l') || e.className) + ' ' + Math.round(e.getBoundingClientRect().height))"""
    def walk(R, nm, sh, **k):
        c, p = R.page(q='&lis=1', **k); R.login(p)
        ck(nm + ' 집 가로 넘침 없음', (lambda a: a[0] <= a[1])(p.evaluate(OV)), p.evaluate(OV))
        if sh: p.locator('#setGrp').scroll_into_view_if_needed(); shot(p, 'b3_%s_home' % sh)
        p.click('#setGrp .srow[data-act=s1lis]'); p.wait_for_selector('.lisw #lsA'); p.click('#lsA [data-l=p2]'); p.wait_for_timeout(700)
        ck(nm + ' 듣기 넘침 없음', (lambda a: a[0] <= a[1])(p.evaluate(OV)), p.evaluate(OV)); ck(nm + ' 12px 이상', not p.evaluate(SM), p.evaluate(SM)); ck(nm + ' 누름 44px', not p.evaluate(HT), p.evaluate(HT))
        if sh: shot(p, 'b3_%s_lis' % sh)
        p.click('.backb'); p.wait_for_timeout(400)
        p.evaluate("""() => { const k = Object.keys(localStorage).find(k => { try { return !!JSON.parse(localStorage.getItem(k)).li; } catch (e) { return false; } }), d = JSON.parse(localStorage.getItem(k)), r = d.key[d.key.length - 1].sid, t = 'a11d0000-0200-4000-8000-000000000001|' + r, n = new Date().toISOString();
          d.li.tr[t] = { pick: [3,1,5,2,4,1,3,1,2,4,4,1,2,5,5,2,3], fix: null, seen: '111', first_at: n, last_at: n, graded_at: n }; localStorage.setItem(k, JSON.stringify(d)); }""")
        p.click('#setGrp .srow[data-act=s1lis]'); p.wait_for_selector('.lisw .big'); p.wait_for_timeout(300)
        ck(nm + ' 결과 넘침 없음', (lambda a: a[0] <= a[1])(p.evaluate(OV))); ck(nm + ' 결과 12px · 44px', not p.evaluate(SM) and not p.evaluate(HT), (p.evaluate(SM), p.evaluate(HT)))
        if sh: shot(p, 'b3_%s_res' % sh)
        p.click('[data-l=xs]'); p.wait_for_timeout(300); ck(nm + ' 해설지 넘침 없음', (lambda a: a[0] <= a[1])(p.evaluate(OV)))
        p.go_back(); p.wait_for_timeout(200); p.click('.backb'); p.wait_for_selector('#docGrp'); p.wait_for_timeout(300)
        p.click('#docGrp .srow >> nth=0'); p.wait_for_selector('.ldp img'); p.wait_for_timeout(200); ck(nm + ' 자료 넘침 없음', (lambda a: a[0] <= a[1])(p.evaluate(OV))); ck(nm + ' 자료 44px', not p.evaluate(HT), p.evaluate(HT))
        if sh: shot(p, 'b3_%s_doc' % sh)
        r = p.evaluate("() => { const a = document.querySelector('.lds'); return [a.target, a.getAttribute('href').slice(0, 5)]; }")
        p.evaluate("() => { document.querySelector('.lds').removeAttribute('href'); }"); p.click('.lds'); n = txt(p, '#ldN')
        ck(nm + ' 오류 없음', not p._er and not p._con, (p._er, p._con)); c.close(); return r, n
    with Run() as R:
        import sys
        r, n = walk(R, '어두움', 'dk', w=360, h=740, dark=True); print('  ', r, n)
        r, n = walk(R, 'PC', 'pc', w=1280, h=860); print('  ', r, n)
    print('끝:', '모두 맞음' if not bad else bad)


def t_c1():
    """선생님 화면 첫 모습: 강의 표 · 새 강의(문서 파일) · 세트(듣기) · 시청 현황"""
    with Run() as R:
        c, p = R.page(1366, 900, '&lis=1', page='class-admin.html')
        p.goto(R.url + p._q)
        p.wait_for_selector('.tabs .ni', timeout=15000)
        p.wait_for_timeout(1500)
        print('LecLisT', p.evaluate("() => !!window.LecLisT"))
        p.click('.tabs [data-v=lec], .tabs .ni:nth-child(2)'); p.wait_for_timeout(700)
        print(txt(p, 'main h1'), '|', p.locator('tr.lr').count(), 'rows', p.locator('tr.lr[data-row^="doc:"]').count(), 'docs')
        shot(p, 'c1_lec')
        p.click('[data-act=upMenu]'); p.click('[data-act=newLec]'); p.wait_for_timeout(500); shot(p, 'c1_new')
        print('tabs', p.locator('#ed .lt-tabs').count())
        if p.locator('#ed .lt-tabs').count():
            p.click('#ed [data-act=ltTab][data-v=doc]'); p.wait_for_timeout(500); shot(p, 'c1_doc')
            p.click('#sd [data-act=ltStop]'); p.wait_for_timeout(300)
        p.click('.tabs .ni:nth-child(5)'); p.wait_for_timeout(900); shot(p, 'c1_set')
        a = p.locator('[data-act=ltSel]')
        print('듣기 줄', a.count())
        if a.count(): a.first.click(); p.wait_for_timeout(900); shot(p, 'c1_res')
        p.click('.tabs .ni:nth-child(3)'); p.wait_for_timeout(700); shot(p, 'c1_stat')
        if p.locator('.lt-nv').count(): p.click('.lt-nv'); p.wait_for_timeout(400); shot(p, 'c1_nv')
        print('오류', p._er[:4], p._con[:4])


def t_c2():
    """문서 올리기: 고르기 · 읽기 · 이름 · 반 · 올리기 · 올렸어요 · 표에 줄"""
    with Run() as R:
        c, p = tea(R, net=True)
        tab(p, 2)
        n0 = p.locator('tr.lr[data-row^="doc:"]').count()
        p.click('[data-act=upMenu]'); p.click('[data-act=newLec]'); p.wait_for_timeout(300)
        p.click('#ed [data-act=ltTab][data-v=doc]'); p.wait_for_timeout(300)
        p.click('#sd [data-act=ltDput]'); ck('올릴 파일을' in txt(p, '#lt-msg'), '파일 없이 올리기 = 알림', txt(p, '#lt-msg'))
        t0 = time.time()
        p.set_input_files('#lt-file', f('관계대명사 정리.pdf'))
        p.wait_for_function("() => /4쪽/.test((document.querySelector('#sd .pdc .sz')||{}).textContent||'') && !document.querySelector('#sd .pdc.up')", timeout=20000)
        print('읽기 %.1fs' % (time.time() - t0), txt(p, '#sd .pdc'))
        ck(p.input_value('#lt-nm-1') == '관계대명사 정리', '이름 = 파일 이름', p.input_value('#lt-nm-1'))
        p.click('#sd [data-act=ltDput]'); ck('볼 반을' in txt(p, '#lt-msg'), '반 없이 올리기 = 알림', txt(p, '#lt-msg'))
        p.click('#sd [data-act=ltCls] >> nth=0'); p.wait_for_timeout(200)
        ck(txt(p, '#lt-sum') == '관계대명사 정리 → 고1 A반', '아래 줄 요약', txt(p, '#lt-sum'))
        shot(p, 'c2_form')
        p.click('#sd [data-act=ltDput]'); p.wait_for_function("() => /올렸어요/.test((document.querySelector('#sd-t')||{}).textContent||'')", timeout=15000); p.wait_for_timeout(500)
        shot(p, 'c2_up'); print(txt(p, '#sd')[:260])
        p.click('#sd .edfoot [data-act=sdClose]'); p.wait_for_timeout(500)
        ck(p.locator('tr.lr[data-row^="doc:"]').count() == n0 + 1, '표에 문서 줄 하나 늘어남')
        # 여러 개: PDF 둘 + 사진 둘
        p.click('[data-act=upMenu]'); p.click('[data-act=newLec]'); p.wait_for_timeout(200); p.click('#ed [data-act=ltTab][data-v=doc]'); p.wait_for_timeout(200)
        p.set_input_files('#lt-file', [f('분사구문_연습_문제.pdf'), f('korea.pdf'), f('IMG_2031.jpg'), f('IMG_2032.jpg'), f('시험범위.hwp'), f('듣기.mp3')])
        p.wait_for_function("() => document.querySelectorAll('#sd .pdc').length === 3 && !document.querySelector('#sd .pdc.up')", timeout=40000); p.wait_for_timeout(200)
        print([x.inner_text().replace('\n', ' ') for x in p.locator('#sd .pdc').all()], '|', txt(p, '#lt-msg'))
        print([p.input_value('#sd input[type=text] >> nth=%d' % i) for i in range(3)])
        ck('PDF로 저장' in txt(p, '#lt-msg') and '소리와 영상' in txt(p, '#lt-msg'), '한글 파일 · 소리 파일 = 까닭 알림')
        p.evaluate("() => document.querySelector('#sd').scrollTop = 0"); shot(p, 'c2_many')
        p.click('#sd [data-act=ltCls] >> nth=0'); p.click('#sd [data-act=ltDput]'); p.wait_for_timeout(200)
        ck('이름을' in txt(p, '#lt-msg') and p.evaluate("() => document.activeElement.id") == 'lt-nm-3', '사진 묶음 이름이 비면 그 칸으로', txt(p, '#lt-msg'))
        p.keyboard.type('수업 판서'); p.keyboard.press('Control+Enter')
        p.wait_for_function("() => /올렸어요/.test((document.querySelector('#sd-t')||{}).textContent||'')", timeout=20000); p.wait_for_timeout(300)
        ck('외 2개' in txt(p, '#sd'), '올렸어요 = 외 2개', txt(p, '#sd')[:120])
        st = p.evaluate("() => { var d = window.LecMock && LecMock.li ? LecMock.li() : null; return d ? Object.keys(d.files || {}).length : -1; }"); print('저장소', st)
        end(p, 'c2')


def t_c3():
    """듣기 올리기 · 고치기 · 숨기기 · 정답 고치기 · 지우기"""
    with Run() as R:
        c, p = tea(R)
        tab(p, 5)
        n0 = p.locator('[data-act=ltSel]').count()
        p.click('[data-act=sxNew]'); p.wait_for_timeout(400); shot(p, 'c3_set')
        ck(p.locator('#sd .lt-tabs').count() == 1, '새 세트 창에 두 갈래')
        p.click('#sd [data-act=ltTab][data-v=lis]'); p.wait_for_timeout(400)
        p.click('#sd [data-act=ltPut]'); ck('시험을' in txt(p, '#lt-msg'), '시험을 안 고르면 알림', txt(p, '#lt-msg'))
        print(txt(p, '#sd')[:400])
        p.click('#sd [data-act=ltAud] >> nth=0'); p.wait_for_timeout(150)
        p.click('#sd [data-act=ltCls] >> nth=0'); p.wait_for_timeout(150); shot(p, 'c3_lis')
        print(txt(p, '#lt-sum'), '|', txt(p, '.lt-an'))
        p.click('#sd [data-act=ltAnsE]'); p.wait_for_timeout(200); v = p.input_value('#lt-ans'); print('정답 칸', v)
        p.fill('#lt-ans', '1234'); p.click('#sd [data-act=ltAnsOk]'); ck('17개' in txt(p, '#lt-msg'), '정답 개수 틀리면 알림', txt(p, '#lt-msg'))
        shot(p, 'c3_ans')
        p.fill('#lt-ans', '5' + v[1:]); p.click('#sd [data-act=ltAnsOk]'); p.wait_for_timeout(500); ck(txt(p, '.lt-an').startswith('51524'), '정답 저장', txt(p, '.lt-an'))
        p.click('#sd [data-act=ltOn][data-v=day]'); p.wait_for_timeout(200); print('날짜 칸', p.input_value('#lt-on')); shot(p, 'c3_day')
        p.click('#sd [data-act=ltOn][data-v=now]')
        p.click('#sd [data-act=ltPut]'); p.wait_for_timeout(200); ck('이미 올렸어요' in txt(p, '#lt-msg'), '같은 듣기를 같은 반에 = 먼저 알림', txt(p, '#lt-msg'))
        p.click('#sd [data-act=ltPut]'); p.wait_for_function("() => /올렸어요/.test((document.querySelector('#sd-t')||{}).textContent||'')"); p.wait_for_timeout(500); shot(p, 'c3_up')
        print(txt(p, '#sd')[:300])
        p.keyboard.press('Escape'); p.wait_for_timeout(400)
        ck(p.locator('[data-act=ltSel]').count() == n0 + 1 and p.locator('[data-act=ltSel].on').count() == 1, '목록에 하나 늘고 그 줄이 골라짐')
        p.wait_for_timeout(300); print(txt(p, '.sx-r')[:200])
        p.click('.sx-r [data-act=ltHide]'); p.wait_for_timeout(600); ck('숨김' in txt(p, '.sx-r .sx-hd'), '숨기기'); p.click('.sx-r [data-act=ltHide]'); p.wait_for_timeout(600); ck('숨김' not in txt(p, '.sx-r .sx-hd'), '다시 보이기')
        p.click('.sx-r [data-act=ltEdit]'); p.wait_for_timeout(300); shot(p, 'c3_edit'); ck(p.locator('#sd .lt-tabs').count() == 0, '고치기 = 갈래 없음'); p.click('#sd [data-act=ltCls] >> nth=1'); p.click('#sd [data-act=ltPut]'); p.wait_for_timeout(700)
        ck('고2 B반' in txt(p, '.sx-r .sx-hd'), '반 하나 더함', txt(p, '.sx-r .sx-hd'))
        p.click('.sx-r [data-act=ltDelAsk]'); p.wait_for_timeout(200); shot(p, 'c3_del'); p.click('[data-act=ltDelNo]'); p.click('.sx-r [data-act=ltDelAsk]'); p.click('[data-act=ltDelYes]'); p.wait_for_timeout(700)
        ck(p.locator('[data-act=ltSel]').count() == n0, '지우기')
        end(p, 'c3')


def t_c4():
    """문서 줄: 메뉴 · 본 학생 · 학생 화면 · 고치기 · 숨기기 · 지우기 · 넓은 화면"""
    with Run() as R:
        c, p = tea(R, 1680, 1000)
        tab(p, 2)
        ck(p.locator('aside.ia').count() == 1, '넓은 화면 = 오른쪽 요약은 강의')
        p.evaluate("() => scrollTo(0,0)"); shot(p, 'c4_wide')
        d = p.locator('tr.lr[data-row^="doc:"]').first; ttl = d.locator('.ttl-t').inner_text(); n0 = p.locator('tr.lr[data-row^="doc:"]').count()
        d.locator('.more').click(); p.wait_for_timeout(250); shot(p, 'c4_menu'); print(d.locator('.menu').inner_text().replace('\n', ' | '))
        d.locator('.menu [data-act=ltDsee]').click(); p.wait_for_timeout(600); shot(p, 'c4_see'); print(txt(p, '#sd')[:220])
        p.keyboard.press('Escape'); p.wait_for_timeout(250); ck(p.locator('#sd').is_hidden(), 'Esc = 닫힘'); print('초점', p.evaluate("() => document.activeElement.getAttribute('data-act')"))
        d = p.locator('tr.lr[data-row^="doc:"]').first
        d.locator('.stu').click(); p.wait_for_function("() => document.querySelectorAll('#sd .lt-pg img').length > 0"); p.wait_for_timeout(500); shot(p, 'c4_view'); print(p.locator('#sd .lt-pg img').count(), '쪽', p.evaluate("() => { var i = document.querySelector('#sd .lt-pg img'); return i.naturalWidth + 'x' + i.naturalHeight; }"))
        p.click('#sd .x'); p.wait_for_timeout(200)
        d = p.locator('tr.lr[data-row^="doc:"]').first; d.locator('.ttl-a').click(); p.wait_for_timeout(300); shot(p, 'c4_edit')
        p.fill('#lt-nm', '관계대명사 정리 2'); p.click('#sd [data-act=ltSv][data-v="0"]'); ck(p.input_value('#lt-nm') == '관계대명사 정리 2', '다른 칸을 눌러도 쓴 이름 그대로'); p.click('#lt-go'); p.wait_for_timeout(700)
        ck(p.locator('tr.lr[data-row^="doc:"] .ttl-t').first.inner_text() == '관계대명사 정리 2', '이름 고침')
        d = p.locator('tr.lr[data-row^="doc:"]').first; d.locator('.more').click(); d.locator('.menu [data-act=ltDhide]').click(); p.wait_for_timeout(700)
        d = p.locator('tr.lr[data-row^="doc:"]').first; ck('숨김' in d.locator('.pub').inner_text(), '숨기기', d.locator('.pub').inner_text())
        d.locator('.more').click(); d.locator('.menu [data-act=ltDhide]').click(); p.wait_for_timeout(700)
        d = p.locator('tr.lr[data-row^="doc:"]').first; ck('공개' in d.locator('.pub').inner_text(), '다시 보이기')
        d.locator('td.num').click(); p.wait_for_timeout(700); ck('본 학생' in txt(p, '#sd-t'), '줄을 누르면 본 학생', txt(p, '#sd-t')); p.keyboard.press('Escape')
        p.wait_for_timeout(200); d = p.locator('tr.lr[data-row^="doc:"]').first; d.locator('td.num').dblclick(); p.wait_for_timeout(500); ck('수업 자료 고치기' in txt(p, '#sd-t'), '두 번 누르면 고치기', txt(p, '#sd-t')); p.keyboard.press('Escape'); p.wait_for_timeout(200)
        d = p.locator('tr.lr[data-row^="doc:"]').first; d.locator('.more').click(); d.locator('.menu [data-act=ltDdel]').click(); p.wait_for_timeout(300); shot(p, 'c4_del')
        p.click('#sd [data-act=ltDdelYes]'); p.wait_for_timeout(1200); ck(p.locator('tr.lr[data-row^="doc:"]').count() == n0 - 1 and p.locator('#sd').is_hidden(), '지우기', str(p.locator('tr.lr[data-row^="doc:"]').count()))
        end(p, 'c4')


def t_c5():
    """폰(선생님) · 옛 서버 · 다른 선생님 · 올린 것 없음"""
    with Run() as R:
        c, p = tea(R, 390, 844)
        p.click('.tabs .ni:nth-child(2)'); p.wait_for_timeout(500); shot(p, 'c5_lec')
        p.click('[data-act=upMenu]'); p.click('[data-act=newLec]'); p.wait_for_timeout(300); p.click('#ed [data-act=ltTab][data-v=doc]'); p.wait_for_timeout(300); shot(p, 'c5_doc'); p.click('#sd .x'); p.wait_for_timeout(200)
        p.click('.tabs .ni:nth-child(5)'); p.wait_for_timeout(500); p.click('[data-act=ltSel] >> nth=0'); p.wait_for_timeout(800); shot(p, 'c5_set', True)
        p.click('[data-act=sxNew]'); p.wait_for_timeout(300); p.click('#sd [data-act=ltTab][data-v=lis]'); p.wait_for_timeout(200); p.click('#sd [data-act=ltAud] >> nth=0'); p.wait_for_timeout(200); shot(p, 'c5_lis'); p.click('#sd .x')
        p.click('.tabs .ni:nth-child(3)'); p.wait_for_timeout(500); p.click('.lt-nv'); p.wait_for_timeout(300); shot(p, 'c5_stat')
        ck(p.evaluate("() => document.documentElement.scrollWidth <= innerWidth + 1"), '폰 = 옆으로 안 넘침'); end(p, '폰'); c.close()
        c, p = tea(R, 1366, 900, '&lis=0'); tab(p, 2)
        ck(p.locator('tr.lr[data-row^="doc:"]').count() == 0, '옛 서버 = 문서 줄 없음'); p.click('[data-act=upMenu]'); p.click('[data-act=newLec]'); p.wait_for_timeout(300); ck(p.locator('.lt-tabs').count() == 0, '옛 서버 = 새 강의 그대로'); p.click('#ed .x'); tab(p, 5); ck(p.locator('[data-act=ltSel]').count() == 0, '옛 서버 = 듣기 줄 없음')
        p.click('[data-act=sxNew]'); p.wait_for_timeout(300); ck(p.locator('.lt-tabs').count() == 0, '옛 서버 = 새 세트 그대로'); end(p, '옛 서버'); c.close()
        c, p = tea(R, 1366, 900, ''); tab(p, 2); ck(p.locator('tr.lr[data-row^="doc:"]').count() == 0, '올린 것 없음 = 줄 없음'); p.click('[data-act=upMenu]'); p.click('[data-act=newLec]'); p.wait_for_timeout(300); ck(p.locator('.lt-tabs').count() == 1, '올린 것 없어도 갈래는 있음'); p.click('#ed .x'); end(p, '빈 서버'); c.close()
        c, p = tea(R, 1366, 900, '&lis=1&as=joey'); tab(p, 2); d = p.locator('tr.lr[data-row^="doc:"]')
        ck(d.count() == 5, 'Joey = 맡은 반 문서 5개가 보임', str(d.count()))
        d.first.locator('.more').click(); p.wait_for_timeout(200); m = d.first.locator('.menu').inner_text().replace('\n', ' | '); print(m); ck('지우기' not in m and '고치기' not in m, '남이 올린 문서 = 고치기 · 지우기 없음', m); p.keyboard.press('Escape'); p.wait_for_timeout(150)
        d.first.locator('.ttl-a').click(); p.wait_for_timeout(600); ck('본 학생' in txt(p, '#sd-t'), '남이 올린 문서 이름 = 본 학생', txt(p, '#sd-t')); shot(p, 'c5_joey'); p.keyboard.press('Escape'); p.wait_for_timeout(200)
        p.click('[data-act=upMenu]'); p.click('[data-act=newLec]'); p.wait_for_timeout(300); ck(txt(p, '#ed .lt-tabs') == '수업 영상 | 수업 자료', 'Joey = 수업 영상 올리기에 두 갈래', txt(p, '#ed .lt-tabs')); p.click('#ed .x')
        m = p.locator('.tabs .ni').all_inner_texts(); ck(len(m) == 5 and '듣기' in m[4] and '세트' not in ''.join(m), '세트는 전처럼 원장님만 · 그 자리에 «듣기»(LT1)', str(m))
        tab(p, 3); ck(p.locator('.lt-nv').count() == 1, 'Joey 시청 현황에도 안 들어온 학생'); p.click('.lt-nv'); p.wait_for_timeout(200); print(txt(p, '.lt-nb'))
        end(p, 'Joey'); c.close()
        c, p = tea(R, 1366, 900, '&lis=1&as=dana'); tab(p, 2); ck(p.locator('tr.lr[data-row^="doc:"]').count() == 0, 'Dana = 맡지 않은 반 문서는 안 보임'); end(p, 'Dana')


def t_c6():
    """폰 창 모양 · 잘못된 파일 · 끌어다 놓기 · 그만두기/이어서"""
    import base64
    DROP = """([sel, files]) => { var dt = new DataTransfer(); files.forEach(function (f) { var b = atob(f.b), u = new Uint8Array(b.length), i; for (i = 0; i < b.length; i += 1) u[i] = b.charCodeAt(i); dt.items.add(new File([u], f.n, { type: f.t })); });
      var el = document.querySelector(sel); ['dragenter', 'dragover', 'drop'].forEach(function (n) { el.dispatchEvent(new DragEvent(n, { bubbles: true, cancelable: true, dataTransfer: dt })); }); }"""
    def b64(n): return base64.b64encode(open(f(n), 'rb').read()).decode()
    with Run() as R:
        for w, h in ((390, 844), (360, 740)):
            c, p = tea(R, w, h)
            p.click('.tabs .ni:nth-child(2)'); p.wait_for_timeout(300); p.click('[data-act=upMenu]'); p.click('[data-act=newLec]'); p.wait_for_timeout(200); p.click('#ed [data-act=ltTab][data-v=doc]'); p.wait_for_timeout(300)
            m = p.evaluate("() => { var s = document.querySelector('#sd').getBoundingClientRect(), f = document.querySelector('#sd .edfoot').getBoundingClientRect(); return [s.left, s.width, s.height, f.bottom, innerWidth, innerHeight, document.querySelector('.lt-mou').offsetWidth]; }")
            ck(m[0] == 0 and abs(m[1] - w) < 1 and abs(m[3] - m[5]) < 2, '폰 %d = 창이 꽉 차고 단추가 맨 아래' % w, str(m)); shot(p, 'c6_doc%d' % w)
            p.click('#sd .x'); p.wait_for_timeout(200)
            ck(p.locator('#sd').is_hidden(), '닫으면 사라짐')
            p.click('.tabs .ni:nth-child(5)'); p.wait_for_timeout(300); p.click('[data-act=sxNew]'); p.wait_for_timeout(200); p.click('#sd [data-act=ltTab][data-v=lis]'); p.wait_for_timeout(200); shot(p, 'c6_lis%d' % w); p.click('#sd .x')
            end(p, '폰 %d' % w); c.close()


def t_c7():
    """잘못된 파일 · 끌어다 놓기 · 그만두기/이어서"""
    import base64
    DROP = """([sel, files]) => { var dt = new DataTransfer(); files.forEach(function (f) { var b = atob(f.b), u = new Uint8Array(b.length), i; for (i = 0; i < b.length; i += 1) u[i] = b.charCodeAt(i); dt.items.add(new File([u], f.n, { type: f.t })); });
      var el = document.querySelector(sel); ['dragenter', 'dragover', 'drop'].forEach(function (n) { el.dispatchEvent(new DragEvent(n, { bubbles: true, cancelable: true, dataTransfer: dt })); }); }"""
    def b64(n): return base64.b64encode(open(f(n), 'rb').read()).decode()
    with Run() as R:
        c, p = tea(R, net=True); tab(p, 2)
        p.click('[data-act=upMenu]'); p.click('[data-act=newLec]'); p.wait_for_timeout(200); p.click('#ed [data-act=ltTab][data-v=doc]'); p.wait_for_timeout(200)
        for n, w in (('암호.pdf', '암호가 걸려'), ('많음.pdf', '200쪽까지'), ('깨짐.pdf', '읽지 못했')):
            p.set_input_files('#lt-file', f(n)); p.wait_for_timeout(150); p.wait_for_function("() => document.querySelector('#sd .pdc') && !document.querySelector('#sd .pdc.up')", timeout=15000); p.wait_for_timeout(200)
            t = txt(p, '#sd .pdc'); print(n, '|', t); ck(w in t, n + ' = 까닭 알림', t)
            if n == '암호.pdf':
                shot(p, 'c6_bad'); p.click('#sd [data-act=ltCls] >> nth=0'); p.click('#sd [data-act=ltDput]'); p.wait_for_timeout(300); print('올리기 →', txt(p, '#lt-msg'), '|', txt(p, '#sd-t')); ck('올렸어요' not in txt(p, '#sd-t'), '못 읽은 파일만 있으면 안 올라감')
            p.click('#sd .pdc [data-act=ltRm]'); p.wait_for_timeout(200); ck(p.locator('#sd .pdc').count() == 0, '빼기')
        p.evaluate(DROP, ['#lt-drop', [{'n': '관계대명사 정리.pdf', 't': 'application/pdf', 'b': b64('관계대명사 정리.pdf') if os.path.getsize(f('관계대명사 정리.pdf')) < 3e6 else b64('korea.pdf')}]])
        p.wait_for_function("() => document.querySelectorAll('#sd .pdc').length === 1 && !document.querySelector('#sd .pdc.up')", timeout=15000); ck(True, '끌어다 놓기'); print(txt(p, '#sd .pdc'))
        p.click('#sd .x'); p.wait_for_timeout(300); p.click('[data-act=upMenu]'); p.click('[data-act=newLec]'); p.wait_for_timeout(200); p.click('#ed [data-act=ltTab][data-v=doc]'); p.wait_for_timeout(300)
        ck(p.locator('#sd .pdc').count() == 1 and '아까 고른' in txt(p, '#sd'), '× 로 닫았다 열면 고른 파일 그대로', txt(p, '#sd')[:160]); shot(p, 'c6_keep')
        p.click('#sd .edfoot [data-act=ltStop]'); p.wait_for_timeout(300); p.click('[data-act=upMenu]'); p.click('[data-act=newLec]'); p.wait_for_timeout(200); p.click('#ed [data-act=ltTab][data-v=doc]'); p.wait_for_timeout(300); ck(p.locator('#sd .pdc').count() == 0, '그만두기 = 비움')
        end(p, '파일')


def t_c8():
    """올리다 끊김 → 다시 · 올리는 동안 닫기 · 서버 오류 · 정답/듣기 저장 실패"""
    with Run() as R:
        c, p = tea(R, net=True); tab(p, 2); n0 = p.locator('tr.lr[data-row^="doc:"]').count()
        def opn():
            p.click('[data-act=upMenu]'); p.click('[data-act=newLec]'); p.wait_for_timeout(200); p.click('#ed [data-act=ltTab][data-v=doc]'); p.wait_for_timeout(200)
        opn(); p.set_input_files('#lt-file', f('분사구문_연습_문제.pdf')); p.wait_for_timeout(100); p.wait_for_function("() => document.querySelector('#sd .pdc') && !document.querySelector('#sd .pdc.up')", timeout=15000)
        p.click('#sd [data-act=ltCls] >> nth=0')
        p.evaluate("() => { window.__lecUpFail = 1; }"); p.click('#sd [data-act=ltDput]'); p.wait_for_timeout(600)
        b = txt(p, '#lt-go'); print('올리는 중:', b); ck('올리는 중' in b, '단추에 몇 개째인지')
        p.keyboard.press('Escape'); p.wait_for_timeout(200); ck(not p.locator('#sd').is_hidden(), '올리는 동안 Esc = 안 닫힘'); p.click('#sd .x'); p.wait_for_timeout(200); ck(not p.locator('#sd').is_hidden(), '올리는 동안 × = 안 닫힘', txt(p, '#lt-msg')); print('×:', txt(p, '#lt-msg'), txt(p, '#toast') if p.locator('#toast').count() else '')
        p.wait_for_function("() => /다 올리지 못했/.test((document.querySelector('#lt-msg')||{}).textContent||'')", timeout=20000); ck(True, '끊기면 알림'); print(txt(p, '#lt-msg'), '|', txt(p, '#lt-go')); shot(p, 'c8_fail')
        ck(p.locator('tr.lr[data-row^="doc:"]').count() == n0, '덜 올라간 것은 표에 안 나옴')
        p.evaluate("() => { window.__lecUpFail = 0; }"); p.click('#sd [data-act=ltDput]'); p.wait_for_function("() => /올렸어요/.test((document.querySelector('#sd-t')||{}).textContent||'')", timeout=15000); ck(True, '한 번 더 누르면 올라감'); p.keyboard.press('Escape'); p.wait_for_timeout(500)
        ck(p.locator('tr.lr[data-row^="doc:"]').count() == n0 + 1, '줄은 하나만')
        end(p, 'c8')


def t_c9():
    """올리다 끊김 → 다시 · 올리는 동안 닫기 · 서버 오류 · 정답/듣기 저장 실패"""
    with Run() as R:
        c, p = tea(R, net=True); tab(p, 2); n0 = p.locator('tr.lr[data-row^="doc:"]').count()
        def opn():
            p.click('[data-act=upMenu]'); p.click('[data-act=newLec]'); p.wait_for_timeout(200); p.click('#ed [data-act=ltTab][data-v=doc]'); p.wait_for_timeout(200)
        # 인터넷 없음
        opn(); p.set_input_files('#lt-file', f('판서 사진.png')); p.wait_for_timeout(100); p.wait_for_function("() => document.querySelector('#sd .pdc') && !document.querySelector('#sd .pdc.up')", timeout=15000)
        p.fill('#sd .lt-r input[type=text]', '판서'); p.click('#sd [data-act=ltCls] >> nth=0'); p.evaluate("() => { var s = LecMock.staff; window.__rpc = window.__rpc || s.rpc; s.rpc = function () { return Promise.reject(new TypeError('Failed to fetch')); }; }"); p.click('#sd [data-act=ltDput]'); p.wait_for_timeout(900); print('인터넷 없음:', txt(p, '#lt-msg')); ck('인터넷' in txt(p, '#lt-msg'), '인터넷 없음 = 알림')
        p.evaluate("() => { LecMock.staff.rpc = window.__rpc; }"); p.click('#sd [data-act=ltDput]'); p.wait_for_function("() => /올렸어요/.test((document.querySelector('#sd-t')||{}).textContent||'')", timeout=15000); p.keyboard.press('Escape'); p.wait_for_timeout(300)
        tab(p, 5); p.wait_for_timeout(300); p.click('[data-act=ltSel] >> nth=0'); p.wait_for_timeout(500); p.evaluate("() => { var s = LecMock.staff; window.__rpc = window.__rpc || s.rpc; s.rpc = function () { return Promise.reject(new TypeError('Failed to fetch')); }; }")
        p.click('.sx-r [data-act=ltHide]'); p.wait_for_timeout(700); print('숨기기 실패:', txt(p, '#toast') if p.locator('#toast').count() else '-')
        p.click('.sx-r [data-act=ltEdit]'); p.wait_for_timeout(200); p.click('#sd [data-act=ltPut]'); p.wait_for_timeout(700); print('저장 실패:', txt(p, '#lt-msg')); ck('인터넷' in txt(p, '#lt-msg'), '듣기 저장 실패 = 알림')
        p.evaluate("() => { LecMock.staff.rpc = window.__rpc; }"); p.click('#sd [data-act=ltPut]'); p.wait_for_timeout(700); ck(p.locator('#sd').is_hidden(), '다시 누르면 저장')
        end(p, 'c9')


def t_d1():
    """선생님이 올림 → 학생이 봄 · 풀고 채점 → 선생님 결과 · 정답 고치기 · 숨기기 (같은 저장소)"""
    with Run() as R:
        c, p = tea(R, q='', net=True)
        # 1 듣기 + 문서 올리기
        tab(p, 5); p.click('[data-act=sxNew]'); p.wait_for_timeout(300); p.click('#sd [data-act=ltTab][data-v=lis]'); p.wait_for_timeout(200)
        p.click('#sd [data-act=ltAud] >> nth=0'); p.click('#sd [data-act=ltCls] >> nth=0'); p.click('#sd [data-act=ltPut]'); p.wait_for_function("() => /올렸어요/.test((document.querySelector('#sd-t')||{}).textContent||'')"); p.keyboard.press('Escape')
        tab(p, 2); p.click('[data-act=upMenu]'); p.click('[data-act=newLec]'); p.wait_for_timeout(200); p.click('#ed [data-act=ltTab][data-v=doc]'); p.wait_for_timeout(200); p.set_input_files('#lt-file', f('korea.pdf')); p.wait_for_timeout(100); p.wait_for_function("() => document.querySelector('#sd .pdc') && !document.querySelector('#sd .pdc.up')", timeout=15000)
        p.fill('#lt-nm-1', '분사 정리'); p.click('#sd [data-act=ltCls] >> nth=0'); p.click('#sd [data-act=ltDput]'); p.wait_for_function("() => /올렸어요/.test((document.querySelector('#sd-t')||{}).textContent||'')", timeout=15000); p.keyboard.press('Escape'); p.wait_for_timeout(300)
        # 2 학생
        s = c.new_page(); s.set_default_timeout(8000); s._er = []; s._con = []; s.on('pageerror', lambda e: s._er.append(str(e)[:300])); s.set_viewport_size({'width': 390, 'height': 844}); s._q = 'class.html?demo=1&t=1'
        R.login(s); print('학생:', txt(s, '#setGrp')[:120], '/', txt(s, '#docGrp')[:120])
        ck('2026년 10월 고1' in txt(s, '#setGrp'), '올린 듣기가 학생 첫 화면에'); ck('분사 정리' in txt(s, '#docGrp'), '올린 문서가 학생 첫 화면에'); shot(s, 'd1_home', True)
        s.click('#docGrp .srow >> nth=0' if s.locator('#docGrp .srow').count() else '#docGrp button >> nth=0'); s.wait_for_selector('.ldp img'); s.wait_for_timeout(300); print('문서:', txt(s)[:160]); shot(s, 'd1_doc'); s.go_back(); s.wait_for_timeout(500)
        s.click('#setGrp .srow:has-text("10월")'); s.wait_for_selector('.lisw #lsA')
        for i in range(17): s.click('#lsA [data-l=p%d]' % ((i % 5) + 1)); s.wait_for_timeout(480)
        s.wait_for_timeout(300); print('다 고름:', txt(s)[:200]); shot(s, 'd1_done'); s.click('[data-l=end]'); s.wait_for_timeout(1200); shot(s, 'd1_res', True); t = txt(s); print('결과:', t[:260])
        # 3 선생님 결과
        tab(p, 5); p.reload(); p.wait_for_selector('.tabs .ni'); p.wait_for_timeout(1200); tab(p, 2); d = p.locator('tr.lr[data-row^="doc:"]').first; print('문서 줄:', d.inner_text().replace('\n', ' ')[:120]); ck('1/5' in d.inner_text(), '본 학생 1/5')
        tab(p, 5); p.click('[data-act=ltSel] >> nth=0'); p.wait_for_timeout(700); r = txt(p, '.sx-r'); print('듣기 결과:', r[:420]); ck('1명 채점' in r, '채점 1명', r[:200]); shot(p, 'd1_teacher')
        # 4 숨기면 학생에게서 사라짐
        p.click('.sx-r [data-act=ltHide]'); p.wait_for_timeout(500); R.login(s) if s.locator('#lgName').count() else s.reload(); s.wait_for_timeout(1500); ck('2026년 10월 고1' not in txt(s, '#setGrp'), '숨기면 학생 화면에서 사라짐', txt(s, '#setGrp')[:100])
        p._er += s._er; end(p, 'd1')


def t_d2():
    """선생님 미리 보기(preview) · 첫 화면에서 조용히 다시 그리기 · 스크롤 그대로"""
    with Run() as R:
        # 1 조용히 다시 그리기
        c, p = R.page(q='&lis=1'); R.login(p)
        p.evaluate("() => scrollTo(0, 200)"); y = p.evaluate("() => scrollY"); h0 = txt(p, '#setGrp')
        p.evaluate("""() => { const k = Object.keys(localStorage).find(k => { try { return !!JSON.parse(localStorage.getItem(k)).li; } catch (e) { return false; } }), d = JSON.parse(localStorage.getItem(k));
          const x = JSON.parse(JSON.stringify(d.li.lis[0])); x.id = 'a11d0000-0200-4000-8000-0000000000bb'; x.title = '2026년 6월 고1'; delete x.demo; d.li.lis.push(x);
          const z = JSON.parse(JSON.stringify(d.li.doc[0])); z.id = 'a11d0000-0300-4000-8000-0000000000bb'; z.title = '새 문서'; delete z.demo; d.li.doc.push(z); localStorage.setItem(k, JSON.stringify(d)); }""")
        p.evaluate("() => { Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => 'hidden' }); document.dispatchEvent(new Event('visibilitychange')); }"); p.wait_for_timeout(300)
        p.evaluate("() => { const D = Date.now; Date.now = () => D() + 660000; const G = Date.prototype.getTime; Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => 'visible' }); document.dispatchEvent(new Event('visibilitychange')); window.dispatchEvent(new Event('focus')); window.dispatchEvent(new PageTransitionEvent('pageshow', { persisted: true })); }"); p.wait_for_timeout(2500)
        t = txt(p, '#setGrp') + txt(p, '#docGrp'); print('돌아온 뒤', t[:220]); ck('6월 고1' in t or int((re.search(r'(\d+)개 더', txt(p, '#setGrp')) or [0, 0])[1]) == int((re.search(r'(\d+)개 더', h0) or [0, 0])[1]) + 1, '10분 뒤 돌아오면 새 것이 들어옴', h0 + ' → ' + t[:200]); print( 'y', y, p.evaluate("() => scrollY"))
        end(p, '조용히'); c.close()
        # 2 미리 보기
        c, p = tea(R); tab(p, 2); a = p.locator('a[href^="class.html?preview="]').first; hr = a.get_attribute('href'); print(hr[:80])
        q = c.new_page(); q.set_default_timeout(8000); q._er = []; q._con = []; q.on('pageerror', lambda e: q._er.append(str(e)[:300])); q.set_viewport_size({'width': 1366, 'height': 900}); q.goto(R.url + hr + ('' if 'demo=1' in hr else '&demo=1') + '&lis=1'); q.wait_for_timeout(3500); shot(q, 'd2_pv')
        fr = [x for x in q.frames if x != q.main_frame]; print('안쪽 창', len(fr), txt(q)[:120])
        for x in fr:
            try: print(x.evaluate("() => document.body.innerText.replace(/\\n+/g, ' | ').slice(0, 300)")); print('묶음', x.evaluate("() => [!!document.querySelector('#docGrp'), (document.querySelector('#setGrp')||{}).innerText||'']"))
            except Exception as e: print('x', str(e)[:100])
        ck(not q._er, '미리 보기 오류 없음', str(q._er)); end(p, '미리 보기')


def t_b6():
    """선생님 화면 · 따로 검수한 뒤 고친 것: 안 들어온 학생 이름(새로 받기 · 이름 고친 학생 · 로그아웃한 학생) · 올린 뒤 카드 · 같은 듣기 두 번 · 늦게 온 부품"""
    NV = "() => { const b = document.querySelector('#main .lt-nv'); return [b ? b.className.indexOf(' on') >= 0 : null, b ? b.querySelector('.cnt').textContent : '', [...document.querySelectorAll('table.mt tbody tr')].map((r, i) => r.querySelector('.lt-nw') ? (i + 1) + ':' + r.querySelector('.lt-nw').textContent : '').filter(Boolean)]; }"
    NOW = "() => { const d = LecMock.db(), n = new Date(+__lecNow()).toISOString(); d.key.forEach(k => { k.last_at = n; }); LecMock.save(d); }"
    HK = "() => { const s = LecMock.staff, o = s.rpc; s.rpc = function (fn) { return fn === 'lec_keys' && window.__kf ? window.__kf() : o.apply(s, arguments); }; }"
    TO = "() => (document.querySelector('.toast') || {}).textContent || ''"
    def up(p, i=0, cls=(0,), day=''):
        p.click('[data-act=sxNew]'); p.wait_for_timeout(200); p.click('#sd [data-act=ltTab][data-v=lis]'); p.wait_for_timeout(200); p.locator('#sd [data-act=ltAud]').nth(i).click()
        for k in cls: p.locator('#sd [data-act=ltCls]').nth(k).click()
        if day: p.click('#sd [data-act=ltOn][data-v=day]'); p.fill('#lt-on', day)
        p.click('#lt-go')
    with Run() as R:
        c, p = tea(R); tab(p, 3)
        a = p.evaluate(NV); ck(a == [False, '1', []], '처음 = 한 명 · 이름은 접힘', a)
        p.click('.lt-nv'); p.wait_for_timeout(300); a = p.evaluate(NV); ck(a == [True, '1', ['4:들어온 기기 없음']], '누르면 이름', a)
        # 창을 켜 둔 채 나흘이 지남 · 그동안 모두 오늘 들어옴
        p.evaluate("() => { LecMock.dayOff(4); }"); p.evaluate(NOW); tab(p, 2); tab(p, 3); p.wait_for_timeout(500); a = p.evaluate(NV); ck(a == [True, '2', ['2:5일째 안 들어옴', '4:들어온 기기 없음']], '켜 둔 채 나흘 뒤 = 새로 받아 바로잡음(오늘 들어온 셋은 안 나옴)', a)
        p.click('.lt-nv'); p.wait_for_timeout(150); ck(p.evaluate(NV)[0] is False, '다시 누르면 접힘')
        # 못 받으면 이름을 안 보임
        p.evaluate(HK); p.evaluate("() => { LecMock.dayOff(5); window.__kf = () => Promise.reject(new TypeError('Failed to fetch')); }")
        p.click('.lt-nv'); p.wait_for_timeout(300); a = p.evaluate(NV); ck(a[0] is False and not a[2] and '새로 받지 못했어요' in p.evaluate(TO), '못 받으면 이름 없이 알림', (a, p.evaluate(TO)))
        # 네 번째 학생도 들어옴 → 0명
        p.evaluate("() => { window.__kf = null; }")
        ids = p.evaluate("() => { const d = LecMock.db(), c = d.classes.find(x => x.id === 'c-g1a'); return c.students.map(s => [s.id, s.name]); }")
        p.evaluate("(ids) => { const d = LecMock.db(), n = new Date(+__lecNow()).toISOString(); ids.forEach(x => { const k = JSON.parse(JSON.stringify(d.key[0])); k.sid = x[0] + '|' + x[1]; k.dev = 'x' + x[0]; k.token = 'x' + x[0]; k.last_at = n; k.made_by = ''; d.key.push(k); }); LecMock.save(d); }", ids)
        p.click('.lt-nv'); p.wait_for_timeout(300); a = p.evaluate(NV); ck(a == [False, '0', []] and '모두 앱에 들어와' in p.evaluate(TO), '모두 들어옴 = 0명 알림', (a, p.evaluate(TO)))
        end(p, 'b6-1'); c.close()
        # 이름 고친 학생(번호는 같음) · 로그아웃해서 기기 줄이 없지만 어제 영상을 본 학생
        c, p = tea(R); p.evaluate(HK)
        p.evaluate("""() => { const d = LecMock.db(), c = d.classes.find(x => x.id === 'c-g1a'); c.students[0].name = '새이름'; const s = c.students[1]; d.key = d.key.filter(k => k.sid.indexOf(s.id) !== 0);
          const o = d.progress.find(x => x.sid.indexOf(s.id) === 0); if (o) o.last_at = new Date(Date.now() - 864e5).toISOString(); window.__has = !!o; LecMock.save(d); }""")
        p.click('[data-act=reload]'); p.wait_for_timeout(1500); tab(p, 3); p.click('.lt-nv'); p.wait_for_timeout(300); a = p.evaluate(NV); ck(p.evaluate('() => window.__has') and a == [True, '1', ['4:들어온 기기 없음']], '이름 고친 학생 · 로그아웃한 학생은 안 나옴', a)
        # 듣기 올린 뒤 카드: 보는 중 → 이름 · 못 받으면 다시 확인
        tab(p, 5); n0 = p.locator('[data-act=ltSel]').count()
        p.evaluate("() => { LecMock.dayOff(1); window.__kf = () => new Promise((ok, no) => { window.__no = no; }); }")
        up(p, 0); p.wait_for_timeout(400); t = txt(p, '#lt-msg'); ck('고1 A반에는 이미 올렸어요' in t and '한 번 더' in t and p.locator('[data-act=ltSel]').count() == n0, '같은 듣기를 같은 반에 = 먼저 알림', (t, n0)); shot(p, 'b6_dup')
        p.locator('#sd [data-act=ltCls]').nth(1).click(); p.click('#lt-go'); p.wait_for_timeout(400); t = txt(p, '#lt-msg'); ck('이미 올렸어요' in t and '고2' not in t.split('에는')[0], '반을 바꾸면 다시 물음(올린 반 이름만)', t)
        p.locator('#sd [data-act=ltCls]').nth(1).click(); p.click('#lt-go'); p.wait_for_timeout(400); p.click('#lt-go')
        p.wait_for_timeout(500); t = txt(p, '#sd'); ck('보는 중이에요' in t and '들어온 기기 없음' not in t, '한 번 더 누르면 올라감 · 카드 = 먼저 보는 중', t)
        p.evaluate("() => { window.__kf = null; __no(new Error('x')); }"); p.wait_for_timeout(300); t = txt(p, '#sd'); ck('확인하지 못했어요' in t and '들어온 기기 없음' not in t, '못 받으면 다시 확인', t); shot(p, 'b6_card_no')
        p.click('[data-act=ltNvRe]'); p.wait_for_timeout(400); t = txt(p, '#sd'); ck('아직 앱에 안 들어온 학생 1명' in t and '들어온 기기 없음' in t and '학생 폰에 알림이 가요' in t, '다시 확인 → 이름', t); shot(p, 'b6_card')
        ck(p.evaluate("() => document.activeElement && document.activeElement.getAttribute('data-act')") == 'sdClose', '초점 = 닫기')
        p.keyboard.press('Escape'); p.wait_for_timeout(300); ck(p.locator('[data-act=ltSel]').count() == n0 + 1, '줄 하나 늘어남')
        # 다른 반에만 = 묻지 않고 바로
        up(p, 0, (1,)); p.wait_for_timeout(700); t = txt(p, '#sd'); ck('지금부터 보여요' in t, '다른 반에만 올리면 바로', t); p.keyboard.press('Escape'); p.wait_for_timeout(300)
        # 지난 날짜 · 앞날
        up(p, 1, (1,), '2026-12-01'); p.wait_for_timeout(700); t = txt(p, '#sd'); ck('지금부터 보여요' in t and '알림' not in t, '지난 날짜 = 알림 말 없음', t); p.keyboard.press('Escape'); p.wait_for_timeout(300)
        up(p, 1, (1,), '2027-02-01'); p.wait_for_timeout(300); p.click('#lt-go') if p.locator('#lt-go').count() else None; p.wait_for_timeout(700); t = txt(p, '#sd'); ck('부터 보여요' in t and '지금부터' not in t and '알림이 가요' not in t, '앞날 = 그날부터', t); p.keyboard.press('Escape'); p.wait_for_timeout(300)
        end(p, 'b6-2'); c.close()
        # 많이 틀린 문항 = 고른 반 학생만
        c, p = tea(R)
        p.evaluate("""() => { const d = LecMock.db(), L = d.li.lis[0], au = d.li.aud.find(a => a.id === L.aud), inn = d.classes.find(c => c.id === 'c-g1a').students.map(s => s.id + '|' + s.name);
          L.class_ids = ['c-g1a']; Object.keys(d.li.tr).forEach(k => { if (k.indexOf(L.id) === 0) delete d.li.tr[k]; });
          const n = new Date().toISOString(), full = '111', put = (sid, bad) => { d.li.tr[L.id + '|' + sid] = { pick: au.ans.map((v, i) => bad.indexOf(i) >= 0 ? v % 5 + 1 : v), fix: null, seen: full, first_at: n, last_at: n, graded_at: n }; };
          const out = d.key.map(k => k.sid).filter((v, i, a) => a.indexOf(v) === i && inn.indexOf(v) < 0); put(inn[0], [2, 7]); put(inn[1], [2]); out.forEach(s => put(s, [7, 8])); window.__out = out.length; LecMock.save(d); }""")
        tab(p, 5); p.click('[data-act=reload]'); p.wait_for_timeout(1500); p.click('[data-act=ltSel] >> nth=0'); p.wait_for_timeout(700); t = txt(p, '.sx-r .sx-o1'); ck(p.evaluate('() => window.__out') > 0 and '3번' in t and '2명' in t and '8번' not in t, '많이 틀린 문항에 다른 반 학생은 안 셈', t[:500])
        end(p, 'b6-3'); c.close()
        # 처음 쓰는 PC: 부품이 늦게 옴
        for w in ('ed', 'sd'):
            c, p = R.page(1366, 900, '&lis=1', page='class-admin.html'); held = []; c.route('**/class-lis-t.js*', lambda r: held.append(r))
            p.goto(R.url + p._q); p.wait_for_selector('.tabs .ni')
            if w == 'ed': p.click('.tabs .ni:nth-child(2)'); p.click('[data-act=upMenu]'); p.click('[data-act=newLec]'); p.fill('#ed-title', '쓰는 중'); n = p.locator('#ed .lt-tabs').count()
            else: p.click('.tabs .ni:nth-child(5)'); p.click('[data-act=sxNew]'); p.fill('#sd-txt', 'apple\t사과'); n = p.locator('#sd .lt-tabs').count()
            held[0].continue_(); p.wait_for_function('() => !!window.LecLisT', timeout=9000); p.wait_for_timeout(900)
            v = p.input_value('#ed-title') if w == 'ed' else p.input_value('#sd-txt'); m = p.locator('#%s .lt-tabs' % w).count()
            ck(n == 0 and m == 1 and v in ('쓰는 중', 'apple\t사과'), '늦게 온 부품 = 갈래만 끼움 · 쓰던 글 그대로 (%s)' % w, (n, m, v)); shot(p, 'b6_late_' + w)
            p.click('#%s [data-act=ltTab] >> nth=1' % w); p.wait_for_timeout(300); ck(p.locator('#sd .lt-tabs').count() == 1, '갈래를 누르면 넘어감', txt(p, '#sd')[:100]); end(p, 'b6-4 ' + w); c.close()


def t_b7():
    """선생님 화면 · 따로 검수한 뒤 고친 것: 문서 올리기(바꿔서 다시 · 반만 올라감 · 뺀 사진 · 200장 · 다른 탭 · 닫을 때 묻기 · 매달림 · 이름 글자)"""
    from PIL import Image
    import fitz, tempfile
    TD = tempfile.mkdtemp(prefix='b7_')
    def im(n, c=(200, 220, 210), z=(600, 400)):
        q = os.path.join(TD, n); Image.new('RGB', z, c).save(q); return q
    A, B, C3 = im('가.jpg'), im('나.jpg', (240, 200, 200)), im('다.png')
    H = os.path.join(TD, 'IMG_1.heic'); open(H, 'wb').write(b'\0\0\0\x18ftypheic'); X = os.path.join(TD, '깨진.jpg'); open(X, 'wb').write(b'no')
    HK = """() => { const s = LecMock.staff, o = s.filePut, r = s.rpc; window.__up = []; window.__net = 0; window.__bad = 0; window.__hang = 0; let ids = {};
     s.filePut = function (b, path, x) { ids[path.split('/')[0]] = 1; if (__hang) return new Promise(() => {}); if (__bad && Object.keys(ids).length >= __bad) return Promise.reject(new Error('x')); __up.push([path.split('/')[1], x.type, x.size]); window.__last = x; return o.apply(s, arguments); };
     s.rpc = function (fn) { return window.__net ? Promise.reject(new TypeError('Failed to fetch')) : r.apply(s, arguments); }; window.__ids0 = () => { ids = {}; }; }"""
    DOC = "() => LecMock.db().li.doc.filter(x => !x.demo).map(x => x.title + '|' + x.class_ids + '|' + x.st + '|' + (x.pg || []).length)"
    def opn(p): p.click('[data-act=upMenu]'); p.click('[data-act=newLec]'); p.wait_for_timeout(200); p.click('#ed [data-act=ltTab][data-v=doc]'); p.wait_for_timeout(200)
    def rd(p): p.wait_for_timeout(150); p.wait_for_function("() => document.querySelector('#sd .pdc') && !document.querySelector('#sd .pdc.up')", timeout=30000)
    def cls(p, i): p.locator('#sd [data-act=ltCls]').nth(i).click()
    def msg(p, w): p.wait_for_function("(w) => ((document.querySelector('#lt-msg') || {}).textContent || '').indexOf(w) >= 0", arg=w, timeout=20000)
    def esc(p): p.keyboard.press('Escape'); p.wait_for_timeout(300)
    with Run() as R:
        c, p = tea(R, net=True); p.evaluate(HK); tab(p, 2); n0 = len(p.evaluate(DOC))
        # 1) 사진 두 장 → 끊김 → 한 장 더 → 다시 = 저장용 파일에 석 장 모두
        opn(p); p.set_input_files('#lt-file', [A, B]); rd(p); p.fill('#lt-nm-1', '판서'); cls(p, 0); p.evaluate("() => { __net = 1; }"); p.click('#lt-go'); msg(p, '인터넷'); p.evaluate("() => { __net = 0; __up.length = 0; }")
        p.set_input_files('#lt-file', C3); rd(p); ck('3장' in txt(p, '#sd .pdc'), '한 칸에 석 장', txt(p, '#sd .pdc')); p.click('#lt-go'); p.wait_for_selector('#sd .lt-ok'); u = p.evaluate('() => __up'); n = p.evaluate("async () => { const f = __up.findIndex(x => x[0].indexOf('f.') === 0); return (await __last.text()).split('/Type /Page').length + (await __last.text()).split('/Type/Page').length - 2; }")
        ck([x[0] for x in u if x[0][0] == 'p'] == ['p01.webp', 'p02.webp', 'p03.webp'], '쪽 그림 석 장', u); print('  저장용 파일', [x for x in u if x[0][0] == 'f'], n); esc(p)
        # 2) 둘 가운데 하나만 올라가고 끊김 → 반을 바꿔 다시
        p.evaluate("() => { __ids0(); __bad = 2; }"); opn(p); p.set_input_files('#lt-file', [f('korea.pdf'), f('관계대명사 정리.pdf')]); rd(p); p.wait_for_timeout(500); p.wait_for_function("() => document.querySelectorAll('#sd .pdc').length === 2 && !document.querySelector('#sd .pdc.up')", timeout=30000)
        p.fill('#lt-nm-1', '첫째'); p.fill('#lt-nm-2', '둘째'); cls(p, 0); p.click('#lt-go'); msg(p, '못했'); t = txt(p, '#sd'); ck('올라간 자료: 첫째' in t and '아래 파일만 다시' in t and p.locator('#sd .pdc').count() == 1, '올라간 것은 칸에서 빠지고 이름으로 알림', t); shot(p, 'b7_part')
        a = p.evaluate(DOC); ck(any(x.startswith('첫째|c-g1a|ok') for x in a), '첫째는 그대로 올라가 있음', a)
        cls(p, 0); cls(p, 1); p.evaluate("() => { __bad = 0; }"); p.click('#lt-go'); p.wait_for_selector('#sd .lt-ok'); t = txt(p, '#sd .lt-ok'); ck('둘째' in t and '첫째' not in t, '마지막 카드 = 이번에 올린 것만', t); esc(p); a = p.evaluate(DOC)
        ck(sum(x.startswith('첫째|c-g1a|ok') for x in a) == 1 and sum(x.startswith('둘째|') and x.endswith('|ok|4') for x in a) == 1 and not [x for x in a if x.startswith('둘째|c-g1a')], '첫째 = 처음 반 · 둘째 = 바꾼 반', a)
        # 3) 반만 올라간 뒤 «빼기» = 올라간 문서는 그대로
        p.evaluate("() => { __ids0(); __bad = 2; }"); opn(p); p.set_input_files('#lt-file', f('korea.pdf')); rd(p); p.set_input_files('#lt-file', f('관계대명사 정리.pdf')); p.wait_for_timeout(400); rd(p); p.fill('#lt-nm-1', '셋째'); p.fill('#lt-nm-2', '넷째'); cls(p, 0); p.click('#lt-go'); msg(p, '못했')
        p.locator('#sd [data-act=ltRm]').first.click(); p.wait_for_timeout(700); a = p.evaluate(DOC); ck(any(x.startswith('셋째|c-g1a|ok') for x in a) and not any(x.startswith('넷째') for x in a), '빼기 = 덜 올라간 것만 지움', a); p.evaluate("() => { __bad = 0; }"); esc(p)
        # 4) 못 읽는 사진만 뺌
        opn(p); p.set_input_files('#lt-file', [A, H, B]); rd(p); p.wait_for_timeout(200); t = txt(p, '#sd'); ck('2장' in txt(p, '#sd .pdc') and '뺀 사진: IMG_1.heic' in t and 'JPG로 바꿔서' in t, 'HEIC 한 장만 빼고 알림', t); shot(p, 'b7_out')
        p.set_input_files('#lt-file', [C3, X]); rd(p); p.wait_for_timeout(300); t = txt(p, '#sd'); ck('3장' in txt(p, '#sd .pdc') and '뺀 사진 2장: IMG_1.heic, 깨진.jpg' in t, '더 골라도 앞 사진 그대로', t)
        p.fill('#lt-nm-1', '섞임'); cls(p, 0); p.click('#lt-go'); p.wait_for_selector('#sd .lt-ok'); esc(p); ck(any(x == '섞임|c-g1a|ok|3' for x in p.evaluate(DOC)), '석 장만 올라감', p.evaluate(DOC))
        opn(p); p.set_input_files('#lt-file', H); p.wait_for_timeout(500); t = txt(p, '#sd'); ck('JPG' in t and '뺀 사진' not in t, '한 장뿐인데 못 읽으면 까닭만', t); p.set_input_files('#lt-file', A); p.wait_for_timeout(600); t = txt(p, '#sd'); ck('가.jpg | 1장' in t and '뺀 사진: IMG_1.heic' in t, '다른 사진을 고르면 이어짐 · 칸 이름 = 남은 사진', t); p.click('#sd [data-act=ltStop]'); p.wait_for_timeout(200)
        end(p, 'b7-1'); c.close()
        c, p = tea(R, net=True); p.evaluate(HK); tab(p, 2)
        # 5) 200장까지
        many = [im('m%03d.jpg' % i, (i, 200, 200), (30, 20)) for i in range(205)]; opn(p); p.set_input_files('#lt-file', many); rd(p); t = txt(p, '#sd'); ck('200장' in txt(p, '#sd .pdc') and '한 번에 200장까지' in t, '200장까지만', t[:400]); p.click('#sd [data-act=ltRm]'); p.wait_for_timeout(200)
        # 6) 이름의 그림 글자
        e = os.path.join(TD, '가' * 79 + '😀나.pdf'); import shutil; shutil.copy(f('korea.pdf'), e); p.set_input_files('#lt-file', e); rd(p); v = p.evaluate("() => { const s = document.querySelector('#sd input[id^=lt-nm]').value; return [s.length, /[\\uD800-\\uDFFF]/.test(s)]; }"); ck(v == [79, False], '잘린 그림 글자는 뺌', v); p.click('#sd [data-act=ltRm]'); p.wait_for_timeout(200)
        # 7) 다른 탭에 가 있어도 읽음 · 인쇄 안 함 필기도 보임
        d = fitz.open(); g = d.new_page(width=400, height=300); g.insert_text((40, 40), 'note'); s = g.add_rect_annot(fitz.Rect(100, 100, 300, 200)); s.set_colors(stroke=(1, 0, 0), fill=(1, 0, 0)); s.set_flags(0); s.update(); g2 = d.new_page(width=400, height=300); s = g2.add_rect_annot(fitz.Rect(100, 100, 300, 200)); s.set_colors(stroke=(0, 0, 1), fill=(0, 0, 1)); s.set_flags(4); s.update(); q = os.path.join(TD, '필기.pdf'); d.save(q)
        p.set_input_files('#lt-file', q); rd(p); p.fill('#sd input[id^=lt-nm]', '필기'); cls(p, 0) if p.locator('#sd [data-act=ltCls].on').count() == 0 else None; p.evaluate("""() => { const s = LecMock.staff, o = s.filePut; window.__px = {}; s.filePut = function (b, path, x) { const n = path.split('/')[1]; const r = o.apply(s, arguments); if (n[0] !== 'p') return r; return createImageBitmap(x).then(m => { const k = document.createElement('canvas'); k.width = m.width; k.height = m.height; const g = k.getContext('2d'); g.drawImage(m, 0, 0); __px[n] = [].slice.call(g.getImageData(m.width >> 1, m.height >> 1, 1, 1).data, 0, 3); return r; }); }; }""")
        p.click('#lt-go'); p.wait_for_selector('#sd .lt-ok'); x = p.evaluate('() => __px'); ck(x.get('p01.webp', [0])[0] > 200 and x['p01.webp'][2] < 90 and x.get('p02.webp', [255])[0] < 90 and x['p02.webp'][2] > 200, 'PDF 위에 덧쓴 필기도 그림에 있음', x); esc(p)
        opn(p); p.evaluate("() => { window.__raf = window.requestAnimationFrame; window.requestAnimationFrame = () => 1; }"); p.set_input_files('#lt-file', f('관계대명사 정리.pdf')); t = ''
        for _ in range(80):   # wait_for_function 은 막아 둔 그리기 신호를 기다려 못 씀 · 밀린 컴퓨터에서도 다 읽을 때까지
            p.wait_for_timeout(500); t = txt(p, '#sd .pdc')
            if '4쪽' in t and '읽는 중' not in t: break
        ck('4쪽' in t and '빼기' in t and '읽는 중' not in t, '다른 탭에 가 있어도 끝까지 읽음', t)
        p.evaluate("() => { window.requestAnimationFrame = __raf; }")
        # 8) 올리는 동안만 닫기 전에 물음 · 매달리면 끊고 알림
        dl = []; p.on('dialog', lambda q: (dl.append(q.type), q.dismiss()))
        p.evaluate("() => { const o = window.setTimeout; window.setTimeout = (f, ms, ...a) => o(f, ms > 20000 ? 300 : ms, ...a); __hang = 1; }"); p.fill('#sd input[id^=lt-nm]', '매달림'); cls(p, 0) if p.locator('#sd [data-act=ltCls].on').count() == 0 else None; p.click('#lt-go'); p.wait_for_timeout(150)
        p.evaluate("() => { const e = new Event('beforeunload', { cancelable: true }); window.dispatchEvent(e); window.__pre = e.defaultPrevented; }"); ck(p.evaluate('() => __pre') is True, '올리는 동안 닫으면 물음')
        msg(p, '다 올리지 못했'); ck(True, '매달리면 끊고 알림'); p.evaluate("() => { const e = new Event('beforeunload', { cancelable: true }); window.dispatchEvent(e); window.__pre = e.defaultPrevented; }"); ck(p.evaluate('() => __pre') is False, '끝나면 안 물음')
        p.evaluate("() => { __hang = 0; }"); p.click('#lt-go'); p.wait_for_selector('#sd .lt-ok'); ck('매달림' in txt(p, '#sd .lt-ok'), '다시 누르면 올라감'); esc(p)
        end(p, 'b7-2'); c.close()
        # 폰 아래 칸
        c, p = tea(R, 390, 844); p.click('.tabs .ni:nth-child(2)'); p.wait_for_timeout(300); opn(p); p.set_input_files('#lt-file', [A, B]); rd(p); p.fill('#lt-nm-1', '아주 긴 자료 이름 ' * 6); cls(p, 0); p.wait_for_timeout(200); shot(p, 'b7_ph')
        y = p.evaluate("() => [...document.querySelectorAll('#sd .edfoot button')].map(b => Math.round(b.getBoundingClientRect().top))"); ck(len(y) == 2 and abs(y[0] - y[1]) < 12, '폰 아래 단추 둘이 한 줄', y); end(p, 'b7-3'); c.close()


def t_d3():
    """학생 화면 · 따로 검수한 뒤 고친 것: 끊긴 동안 고친 답 · 두 기기 · 채점 뒤 못 바꿈 · 못 연 소리와 그림 · 새로 고침 뒤 뒤로 · 남은 문항으로"""
    bad = []
    def ck(n, c, x=''):
        print(('○ ' if c else '✕ ') + n, '' if c else x)
        if not c: bad.append(n)
    PRE = """(() => { const A = window.Audio; window.Audio = function () { const a = new A(); window.__au = a; return a; };
     window.__sess = []; try { Object.defineProperty(navigator, 'audioSession', { value: { get type() { return 'auto'; }, set type(v) { window.__sess.push(String(v)); } }, configurable: true }); } catch (e) {} })();"""
    OPEN = '#setGrp .srow[data-act=s1lis]'
    PK = "() => [...document.querySelectorAll('#lsN button')].map(b => b.querySelector('b') ? +b.querySelector('b').textContent : 0).join('')"
    SRV = """() => { const k = Object.keys(localStorage).find(k => { try { return !!JSON.parse(localStorage.getItem(k)).li; } catch (e) { return false; } }), d = JSON.parse(localStorage.getItem(k)), r = d.key[d.key.length - 1].sid,
      e = Object.entries(d.li.tr).find(e => e[0].indexOf('000000000001|') >= 0 && e[0].slice(37) === r); return e ? { p: (e[1].pick || []).join(''), f: (e[1].fix || []).join(''), g: !!e[1].graded_at } : null; }"""
    def go(R):
        c, p = R.page(q='&lis=1', pre=PRE); R.login(p); p.click(OPEN); p.wait_for_selector('.lisw #lsA'); return c, p
    def fill(p, k=2):
        for i in range(17): p.click('#lsA [data-l=p%d]' % k); p.wait_for_timeout(480)
    with Run() as R:
        # 끊긴 동안 고친 답
        c, p = go(R)
        for i in range(3): p.click('#lsA [data-l=p2]'); p.wait_for_timeout(560)
        p.wait_for_timeout(2300); a = p.evaluate(SRV); ck('세 문항이 서버에', a and a['p'].startswith('2220'), a)
        p.evaluate('() => { window.__lecOffline = true; }'); p.click('#lsN [data-l=n0]'); p.wait_for_timeout(400); p.click('#lsA [data-l=p5]'); p.wait_for_timeout(2600); p.reload(); p.wait_for_selector('.lisw #lsA'); p.wait_for_timeout(2600)
        a = p.evaluate(SRV); ck('끊긴 채 고친 답 = 다시 열어도 그대로, 서버에도', p.evaluate(PK).startswith('5220') and a['p'].startswith('5220'), (p.evaluate(PK), a))
        # 다른 기기(서버)에서 4 · 5번을 더 고름 → 이 폰이 6번을 골라도 안 지워짐
        p.evaluate("""() => { const d = LecMock.db ? LecMock.db() : null; if (!d) return; const r = d.key[d.key.length - 1].sid, k = Object.keys(d.li.tr).find(k => k.indexOf('000000000001|') >= 0 && k.slice(37) === r); d.li.tr[k].pick[3] = 4; d.li.tr[k].pick[4] = 1; LecMock.save(d); }""")
        p.click('#lsN [data-l=n5]'); p.wait_for_timeout(400); p.click('#lsA [data-l=p3]'); p.wait_for_timeout(2600); a = p.evaluate(SRV); ck('두 기기 = 서로 안 지움', a['p'].startswith('522413'), a); ck('돌아온 답이 화면에도', p.evaluate(PK).startswith('522413'), p.evaluate(PK))
        # 남은 문항으로
        n = txt(p, '#lsF'); p.click('#lsF [data-l=left]'); p.wait_for_timeout(500); ck('남은 문항 누르면 첫 빈 문항', '11문항 남았어요' in n and txt(p, '#lsC') == '7 / 17', (n, txt(p, '#lsC')))
        ck('오류 없음', not p._er and not p._con, (p._er, p._con)); c.close()
        # 아이폰 무음 스위치 · 채점 답은 왔는데 그림 주소가 늦음 · 채점 뒤 못 바꿈 · 끊긴 채 다시 고른 것
        c, p = go(R); p.evaluate('() => { __sess.length = 0; }'); p.click('#lsP'); p.wait_for_timeout(500); ck('재생 = 무음 스위치여도 들리게', p.evaluate('() => __sess')[:1] == ['playback'], p.evaluate('() => __sess')); p.click('#lsP')
        fill(p); ck('채점 앞에 한 줄', '채점하면 답을 바꿀 수 없어요' in txt(p, '#lsF') and p.locator('[data-l=end]').count() == 1, txt(p, '#lsF')); shot(p, 'd3_end')
        p.evaluate("""() => { const s = Lec.fileUrls; window.__slow = 1; Lec.fileUrls = function (b, l, k) { return window.__slow ? new Promise(ok => setTimeout(() => s(b, l, k).then(ok), 5000)) : s(b, l, k); }; }""")
        p.click('[data-l=end]'); p.wait_for_timeout(1300); ck('그림 주소가 늦어도 결과는 바로', p.locator('.big').count() == 1 and p.locator('#lsA').count() == 0, txt(p)[:120]); p.evaluate('() => { __slow = 0; }')
        p.evaluate('() => { window.__lecOffline = true; }'); p.click('[data-l=rt]'); p.wait_for_timeout(500); p.click('#lsA [data-l=p3]'); p.wait_for_timeout(900); p.go_back(); p.wait_for_timeout(400); ck('다시 맞힘', '다시 맞힘' in txt(p, '.wl'), txt(p, '.wl')[:80])
        p.click('.backb'); p.wait_for_timeout(500); p.evaluate('() => { window.__lecOffline = false; }'); p.click(OPEN); p.wait_for_selector('.big'); p.wait_for_timeout(2800); a = p.evaluate(SRV); ck('끊긴 채 다시 맞힌 것 = 다음에 열 때 서버로', a['g'] and a['f'].startswith('3') and '다시 맞힘' in txt(p, '.wl'), a)
        # 새로 고침한 뒤 «뒤로»
        p.click('[data-l=rt]'); p.wait_for_timeout(400); p.reload(); p.wait_for_selector('.big'); p.wait_for_timeout(300); p.go_back(); p.wait_for_timeout(700); ck('안쪽에서 새로 고쳐도 «뒤로» 한 번 = 목록', p.locator('#setGrp').count() == 1, (p.evaluate('location.hash'), txt(p)[:80]))
        ck('오류 없음', not p._er and not p._con, (p._er, p._con)); c.close()
        # 소리가 안 열림
        c, p = R.page(q='&lis=1', pre=PRE); R.login(p)
        p.evaluate("""() => { const f = LecMock.fileUrls; window.__n = 0; window.__no = 1; LecMock.fileUrls = async function (b, l, k) { const o = await f(b, l, k); for (const x in o) if (/a\\.m4a$/.test(x)) { window.__n += 1; if (window.__no) o[x] = 'data:audio/mp4;base64,AAAA'; } return o; }; }""")
        p.click(OPEN); p.wait_for_selector('.lisw #lsA'); p.wait_for_timeout(900); p.evaluate('() => { __n = 0; }'); p.click('#lsP'); p.wait_for_timeout(3500); t = (p.evaluate('() => __n'), txt(p, '#lsF'), txt(p, '.lsp')); ck('소리가 안 열리면 한 번만 다시 받고 알림 · 단추는 재생', t[0] <= 1 and '소리를 불러오지 못했어요' in t[1] and '1번 듣기' in t[2], t)
        p.evaluate('() => { __no = 0; }'); p.click('#lsP'); p.wait_for_timeout(300); p.wait_for_function('() => window.__au && !window.__au.error && window.__au.currentTime > .2', timeout=9000); ck('한 번 더 누르면 들림', '듣는 중' in txt(p, '.lsp') and '못했어요' not in txt(p, '#lsF'), (txt(p, '.lsp'), txt(p, '#lsF'))); p.click('#lsP')
        # 해설 그림이 안 열림
        fill(p); p.evaluate("""() => { const f = LecMock.fileUrls; window.__bad = 1; window.__l = 0; LecMock.fileUrls = async function (b, l, k) { const o = await f(b, l, k); window.__l += 1; if (window.__bad) for (const x in o) if (/x\\d\\d\\.webp$/.test(x)) o[x] = 'data:image/webp;base64,AAAA'; return o; }; }""")
        p.click('[data-l=end]'); p.wait_for_selector('.big'); p.click('[data-l=rt]'); p.wait_for_timeout(400); p.click('#lsA [data-l=p3]'); p.wait_for_timeout(700); ck('해설 그림 자리에 알림', '그림을 불러오지 못했어요' in txt(p, '#lsM') and '다시 불러오기' in txt(p, '#lsM'), txt(p, '#lsM')); shot(p, 'd3_img')
        p.evaluate('() => { __bad = 0; }'); p.click('#lsM [data-l=img]'); p.wait_for_timeout(900); ck('다시 불러오기 = 그림이 나옴', p.evaluate("() => { const i = document.querySelector('#lsM img'); return !!i && i.complete && i.naturalWidth > 100; }") and '못했어요' not in txt(p, '#lsM'), txt(p, '#lsM'))
        ck('오류 없음', not p._er and not p._con, (p._er, p._con)); c.close()
    print('끝:', '모두 맞음' if not bad else bad)


def t_f1():
    """중학 듣기평가(20문항 · 영어 대본): 선생님이 학년을 골라 올림 → 학생이 20문항을 풀고 채점 → 틀린 문제 다시 듣기(음악은 빼고) → 대본"""
    PRE = "(() => { const A = window.Audio; window.Audio = function () { const a = new A(); window.__au = a; window.__sk = []; a.addEventListener('seeking', () => window.__sk.push(a.currentTime)); return a; }; })();"
    with Run() as R:
        c, p = tea(R, pre=PRE)
        tab(p, 5); p.click('[data-act=sxNew]'); p.wait_for_timeout(300); p.click('#sd [data-act=ltTab][data-v=lis]'); p.wait_for_timeout(400)
        g = [x.inner_text().strip() for x in p.locator('#sd [data-act=ltGr]').all()]; ck(g == ['중2', '고1', '고2', '고3'], '학년 차례 = 중학 먼저', g)
        ys = lambda: [x.inner_text().strip() for x in p.locator('#sd [data-act=ltYr], #sd [data-act=ltMore]').all()]; au = lambda: [x.inner_text().replace('\n', ' ').strip() for x in p.locator('#sd [data-act=ltAud]').all()]
        p.click('#sd [data-act=ltGr] >> text=고1'); p.wait_for_timeout(200); ck(ys() == ['2026년', '2025년', '2024년', '2023년', '지난 연도 더'], '연도 = 최근 네 해와 «지난 연도 더»', ys()); ck([x[:3].strip() for x in au()] == ['10월', '9월'], '시험 = 고른 해의 것만 · 이름은 달만', au())
        p.click('#sd [data-act=ltMore]'); p.wait_for_timeout(200); ck(ys()[-1] == '2021년' and len(ys()) == 6, '«지난 연도 더» = 모든 해', ys()); p.click('#sd [data-act=ltYr] >> text=2021년'); p.wait_for_timeout(200); ck(au() == ['9월'], '지난 해를 누르면 그해 시험', au()); p.click('#sd [data-act=ltAud] >> nth=0'); p.wait_for_timeout(200); shot(p, 'f1_year')
        ck(p.evaluate("() => document.querySelector('#sd [data-act=ltYr][data-v=\"2021\"]').getAttribute('aria-pressed')") == 'true' and '17' in txt(p, '#sd'), '고른 해가 눌린 채로 남음', txt(p, '#sd')[:300])
        p.click('#sd [data-act=ltGr] >> text=중2'); p.wait_for_timeout(250); ck(ys() == [], '한 해뿐이면 연도 줄 없음', ys()); a = [x.inner_text().replace('\n', ' ') for x in p.locator('#sd [data-act=ltAud]').all()]
        ck(len(a) == 1 and '2026년 2회' in a[0] and '듣기평가' not in a[0], '회차 이름 = 해와 회만', a); p.click('#sd [data-act=ltAud] >> nth=0'); p.wait_for_timeout(200)
        ck('20' in txt(p, '#sd') and '영어 대본' in txt(p, '#sd'), '문제 20개 · 영어 대본', txt(p, '#sd')[:400]); ck(len(re.sub(r'\D', '', txt(p, '.lt-an'))) == 20, '정답 20개', txt(p, '.lt-an'))
        p.click('#sd [data-act=ltAnsE]'); p.wait_for_timeout(200); v = p.input_value('#lt-ans'); p.fill('#lt-ans', '1' * 17); p.click('#sd [data-act=ltAnsOk]'); ck('20개' in txt(p, '#lt-msg'), '정답 17개를 넣으면 20개라고 알림', txt(p, '#lt-msg')); p.fill('#lt-ans', v); p.click('#sd [data-act=ltAnsOk]'); p.wait_for_timeout(300)
        p.click('#sd [data-act=ltCls] >> nth=0'); p.wait_for_timeout(150); shot(p, 'f1_put'); p.click('#sd [data-act=ltPut]')
        p.wait_for_function("() => /올렸어요/.test((document.querySelector('#sd-t')||{}).textContent||'')"); p.wait_for_timeout(300); ck(p.evaluate('() => document.documentElement.scrollWidth <= innerWidth'), '선생님 화면 가로 넘침 없음')
        q = c.new_page(); q.set_default_timeout(8000); q._er, q._con = p._er, p._con; q.on('pageerror', lambda e: p._er.append(str(e)[:400])); q.on('console', lambda m: p._con.append(m.text[:300]) if m.type == 'error' and 'ERR_FAILED' not in m.text else None)
        q.set_viewport_size({'width': 390, 'height': 844}); q._q = 'class.html?demo=1&t=1&lis=1'; R.login(q)
        n = q.locator('#setGrp .srow[data-act=s1lis]', has_text='중2'); ck(n.count() == 1, '홈에 «2회 중2 듣기평가»', txt(q, '#setGrp')); print(n.first.inner_text().replace('\n', ' | ')); shot(q, 'f1_home'); n.first.click(); q.wait_for_selector('.lisw #lsA'); q.wait_for_timeout(500)
        ck('1 / 20' in txt(q, '#lsC') and '듣기평가 듣기' not in txt(q), '1 / 20', txt(q, '#lsC')); shot(q, 'f1_solve')
        an = [(i * 3 + 1) % 5 + 1 for i in range(20)]; bad = (5, 13, 20)
        for i in range(20): q.click('#lsA [data-l=p%d]' % (an[i] % 5 + 1 if i + 1 in bad else an[i])); q.wait_for_timeout(480)
        shot(q, 'f1_end'); q.click('[data-l=end]'); q.wait_for_selector('.big'); q.wait_for_timeout(500); t = txt(q, '#app'); ck('17 / 20' in t or '17/20' in t.replace(' ', ''), '20문항 채점 = 17개 맞음', t[:300]); shot(q, 'f1_result')
        ck(all(('%d번' % b) in t or str(b) in t for b in bad) and '대본' in t and '해설지' not in t, '틀린 번호 셋 · «대본»이라고 부름', t[:500])
        q.click('[data-l=rt]'); q.wait_for_timeout(700); ck(txt(q, '#lsC').startswith('1 / 3'), '틀린 셋만 다시', txt(q, '#lsC')); q.click('#lsA [data-l=p%d]' % an[4]); q.wait_for_timeout(900); ck('맞았어요' in txt(q, '#lsM'), '맞힘 = 대본이 보임', txt(q, '#lsM')); shot(q, 'f1_rt')
        q.evaluate("() => { __au.currentTime = 48.2; if (__au.paused) document.querySelector('#lsP').click(); }"); q.wait_for_timeout(300); q.evaluate("() => { __au.currentTime = 48.2; }"); q.wait_for_timeout(2200); a = q.evaluate("() => ({ t: __au.currentTime, p: __au.paused })"); ck(a['p'] and 48.5 <= a['t'] <= 49.6, '문항이 끝나면 멈춤(뒤 음악은 안 나옴)', a)
        q.go_back(); q.wait_for_selector('.big'); q.click('[data-l=xs]'); q.wait_for_timeout(500); ck(q.locator('.lxp').count() == 20 and '대본' in txt(q, '#app'), '대본 20개', (q.locator('.lxp').count(), txt(q, '#app')[:160])); shot(q, 'f1_sheet')
        ck(q.evaluate('() => document.documentElement.scrollWidth <= innerWidth'), '학생 화면 가로 넘침 없음'); q.close()
        p.reload(); p.wait_for_selector('.tabs .ni'); p.wait_for_timeout(1200); tab(p, 5); p.locator('[data-act=ltSel]', has_text='중2').first.click(); p.wait_for_timeout(900); t = txt(p, '.sx-r'); ck('김하늘' in t and '17' in t, '선생님 화면에 결과', t[:400]); shot(p, 'f1_res')
        end(p, 'f1')


def t_e1():
    """채점 뒤 문장마다 다시 듣기: 문장 누르기 · 지금 문장 표시 · 문장 다시 · 속도(기억) · 빈칸 · 해설지 소리 · 푸는 동안은 늘 1배 · 문장 자료가 없는 회차 = 5초 뒤로"""
    bad = []
    def ck(n, c, x=''):
        print(('○ ' if c else '✕ ') + n, '' if c else x)
        if not c: bad.append(n)
    PRE = "(() => { const A = window.Audio; window.Audio = function () { const a = new A(); window.__au = a; window.__sk = []; a.addEventListener('seeking', () => window.__sk.push(a.currentTime)); return a; }; })();"
    AU = "() => ({ t: __au.currentTime, p: __au.paused, v: __au.playbackRate, s: +(__sk[__sk.length - 1] || 0).toFixed(2) })"   # s = 마지막으로 옮겨 간 자리(느린 컴퓨터에서도 같은 값)
    SE = "() => ({ i: document.querySelectorAll('.lxp i').length, b: document.querySelectorAll('.lxp .lbk').length, o: document.querySelectorAll('.lxp .lbk.on').length })"
    def hit(p, x, y, n=0):   # 해설 그림(폭 984)의 자리를 누름
        b = p.locator('.lxp').nth(n).bounding_box(); f_ = b['width'] / 984; p.mouse.click(b['x'] + x * f_, b['y'] + y * f_); p.wait_for_timeout(450)
    with Run() as R:
        c, p = R.page(q='&lis=1', pre=PRE); R.login(p); p.evaluate("() => localStorage.setItem('lec-lisr', '1.25')")
        p.click('#setGrp .srow[data-act=s1lis]'); p.wait_for_selector('.lisw #lsA'); p.wait_for_timeout(700); p.click('#lsP'); p.wait_for_timeout(700)
        ck('푸는 동안 = 1배 · 아래 띠 없음', p.evaluate(AU)['v'] == 1 and not p.evaluate(AU)['p'] and p.locator('.lbar').count() == 0, p.evaluate(AU))
        p.click('#lsP'); p.wait_for_timeout(200)   # 멈추고 고름(들리는 동안은 소리가 있는 문항에 머무름)
        for i in range(17): p.click('#lsA [data-l=p2]'); p.wait_for_timeout(480)
        p.click('[data-l=end]'); p.wait_for_selector('.big'); p.click('[data-l=rt]'); p.wait_for_timeout(700); a = p.evaluate(AU)
        ck('다시 듣기 = 우리말 지시문을 건너뛰고 대본부터', 1.5 <= a['s'] <= 2 and not a['p'], a); ck('고른 속도를 기억', a['v'] == 1.25 and '1.25배' in txt(p, '#lbV'), a)
        ck('고르기 전 = 빈칸 단추 없음 · 다음 없음', not p.locator('#lbB').is_visible() and p.locator('[data-l=next]').count() == 0); p.click('#lbV'); p.wait_for_timeout(120)
        ck('속도 1.25 → 1', p.evaluate(AU)['v'] == 1 and txt(p, '#lbV').startswith('1배'), txt(p, '#lbV')); p.click('#lsA [data-l=p3]'); p.wait_for_timeout(900)
        ck('맞힘 + 해설 + 안내', '맞았어요' in txt(p, '#lsM') and '문장을 누르면 거기부터 들려요' in txt(p, '#lsM'), txt(p, '#lsM')); shot(p, 'e1_rt')
        hit(p, 300, 346); a = p.evaluate(AU); ck('셋째 문장을 누르면 거기부터', 5.8 <= a['s'] <= 6 and p.evaluate(SE)['i'] == 1, (a, p.evaluate(SE)))
        hit(p, 200, 271); a = p.evaluate(AU); ck('두 줄 문장 = 둘째 줄을 눌러도 문장 처음부터 · 두 줄 모두 표시', 3.8 <= a['s'] <= 4 and p.evaluate(SE)['i'] == 2, (a, p.evaluate(SE)))
        hit(p, 200, 271); p.click('#lbS'); p.wait_for_timeout(300); a = p.evaluate(AU); ck('막 시작한 문장에서 «문장 다시» = 앞 문장', 1.8 <= a['s'] <= 2, a)
        hit(p, 300, 421); p.wait_for_timeout(1400); t0 = p.evaluate(AU)['t']; p.click('#lbS'); p.wait_for_timeout(200); a = p.evaluate(AU); ck('한참 듣다 «문장 다시» = 그 문장 처음', t0 > 9.4 and 7.8 <= a['s'] <= 8, (t0, a))
        p.keyboard.press('ArrowLeft'); p.wait_for_timeout(200); a = p.evaluate(AU); ck('왼쪽 화살표 = 앞 문장', 5.8 <= a['s'] <= 6, a); p.keyboard.press('ArrowRight'); p.wait_for_timeout(200); a = p.evaluate(AU); ck('오른쪽 화살표 = 다음 문장', 7.8 <= a['s'] <= 8, a)
        p.click('#lbB'); p.wait_for_timeout(200); ck('빈칸 넷 · 안내가 바뀜', p.evaluate(SE)['b'] == 4 and '빈칸을 누르면 낱말이 보여요' in txt(p, '#lsM'), p.evaluate(SE)); shot(p, 'e1_blank')
        t0 = p.evaluate(AU)['t']; p.locator('.lxp .lbk').first.click(); p.wait_for_timeout(150); a = p.evaluate(AU); ck('빈칸을 누르면 낱말만 보임(소리는 그대로)', p.evaluate(SE)['o'] == 1 and a['t'] >= t0, (p.evaluate(SE), t0, a))
        p.click('#lbB'); p.wait_for_timeout(150); ck('빈칸 끄기', p.evaluate(SE)['b'] == 0); hit(p, 100, 590); ck('낱말 풀이를 누르면 크게 보기', p.locator('.lisz').count() == 1); p.go_back(); p.wait_for_timeout(300)
        p.click('#lbV'); p.wait_for_timeout(120); ck('속도 1 → 0.75 · 기기에 남음', p.evaluate(AU)['v'] == .75 and p.evaluate("() => localStorage.getItem('lec-lisr')") == '0.75', p.evaluate(AU))
        p.click('[data-l=next]'); p.wait_for_timeout(700); a = p.evaluate(AU); ck('다음 문항 = 그 대본부터 · 같은 속도', 13.5 <= a['s'] <= 14 and a['v'] == .75 and txt(p, '#lsC').startswith('2 / '), a)
        p.go_back(); p.wait_for_selector('.big'); ck('결과로 = 소리 멈춤 · 띠 없음', p.evaluate(AU)['p'] and p.locator('.lbar').count() == 0)
        p.click('[data-l=xs]'); p.wait_for_timeout(500); ck('해설지에도 띠 · 1번', p.locator('.lbar').count() == 1 and txt(p, '#lbR').startswith('1번'), txt(p, '#lbR')); p.evaluate("() => { const e = document.querySelector('#lsX4'); scrollTo(0, e.getBoundingClientRect().top + scrollY - 60); }"); p.wait_for_timeout(500)
        ck('보고 있는 문항으로 바뀜', txt(p, '#lbR').startswith('5번'), txt(p, '#lbR')); y0 = p.evaluate('scrollY'); p.click('#lsP'); p.wait_for_timeout(1500); a = p.evaluate(AU)
        ck('듣기 = 보고 있는 5번부터 · 첫 문장이 화면에', 49.5 <= a['s'] <= 50 and p.evaluate("() => { const r = document.querySelector('.lxp i').getBoundingClientRect(); return r.top > 0 && r.bottom < innerHeight - 90; }"), (a, y0, p.evaluate('scrollY'))); shot(p, 'e1_xs')
        ck('가로 넘침 없음', p.evaluate('() => document.documentElement.scrollWidth <= innerWidth')); p.go_back(); p.wait_for_selector('.big'); p.go_back(); p.wait_for_selector('#setGrp')
        # 문장 자료가 없는 회차(9월)
        p.evaluate("() => { const e = [...document.querySelectorAll('[data-act=s1lis]')].find(e => /9월/.test(e.innerText)); if (e) e.click(); }"); p.wait_for_timeout(500)
        if not p.locator('.big').count(): p.evaluate("() => { const e = document.querySelector('[data-act=setMore], [data-act=s1more], [data-act=s1all]'); if (e) e.click(); }"); p.wait_for_timeout(700); p.evaluate("() => { const e = [...document.querySelectorAll('[data-act=s1lis]')].find(e => /9월/.test(e.innerText)); if (e) e.click(); }"); p.wait_for_timeout(700)
        ck('9월 회차 열림', p.locator('.big').count() == 1, txt(p, '#app')[:200])
        if p.locator('.big').count():
            p.click('[data-l=rt]'); p.wait_for_timeout(700); ck('자료 없음 = «5초 뒤로»', '5초 뒤로' in txt(p, '#lbS'), txt(p, '#lbS')); p.click('#lsA [data-l=p2]'); p.wait_for_timeout(900)
            ck('자료 없음 = 안내 · 빈칸 없음', p.locator('.lxh').count() == 0 and not p.locator('#lbB').is_visible()); p.wait_for_timeout(4200); t0 = p.evaluate(AU)['t']; p.click('#lbS'); p.wait_for_timeout(250); a = p.evaluate(AU); ck('5초 앞으로 돌아감', abs(a['s'] - max(36, t0 - 5)) < .4, (t0, a))
            p.click('#lsM img'); p.wait_for_timeout(300); ck('자료 없음 = 누르면 크게 보기', p.locator('.lisz').count() == 1)
        print('오류', p._er, p._con); ck('화면 오류 없음', not p._er and not p._con)
    print('\n끝:', '모두 맞음' if not bad else '✕ %d' % len(bad), bad)


ALL = {'문장': t_e1, '중학': t_f1, '풀기': t_a2, '자료': t_a3, '알림': t_b1, '끊김': t_b2, '화면꼴': t_b3, '옛서버': t_b4, '화면꼴2': t_b5, '선생님첫모습': t_c1, '문서올리기': t_c2, '듣기올리기': t_c3, '문서줄': t_c4, '선생님폰': t_c5, '폰창': t_c6, '잘못된파일': t_c7, '올리다끊김': t_c8, '인터넷없음': t_c9, '올리고풀고': t_d1, '조용히': t_d2, '안들어온학생': t_b6, '올리기고침': t_b7, '학생고침': t_d3}

if __name__ == '__main__':
    want = [a for a in sys.argv[1:] if a in ALL]
    if len(want) == 1: ALL[want[0]]()
    else:   # 하나씩 따로 켜서 돌림(서로 물들지 않게)
        fail = []
        for n in (want or list(ALL)):
            r = subprocess.run([sys.executable, '-X', 'utf8', os.path.abspath(__file__), n], capture_output=True, text=True, encoding='utf-8', errors='replace')
            o = r.stdout or ''; no = [x for x in o.split('\n') if x.startswith('✕')]
            print(('○ ' if not no and r.returncode == 0 else '✕ ') + n, '· 맞음 %d' % o.count('○ '), '' if r.returncode == 0 else (r.stderr or '')[-300:]); [print('   ', x[:300]) for x in no]
            if no or r.returncode: fail.append(n)
        print('끝:', '모두 맞음' if not fail else fail); sys.exit(1 if fail else 0)
