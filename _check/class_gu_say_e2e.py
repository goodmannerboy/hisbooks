# -*- coding: utf-8 -*-
"""문장 소리 파일(SF2 · class-say/s.json · class-say/s/*.mp3) 검사 · 흉내 서버(?demo=1&fake=1&t=1)
python _check/class_gu_say_e2e.py            (전부 · 3분 안쪽)
python _check/class_gu_say_e2e.py 쉐도잉     (이름이 든 것만)
python _check/class_gu_say_e2e.py webkit     (WebKit · 소리 요소는 흉내)
- 구문 듣기 · 쉐도잉 · 철자는 같고 소리가 다른 낱말(list.json 의 x) · 철자 쓰기 «발음 듣기»
- 소리 = 이 파일이 만든 조용한 mp3(앞에 낱말 시각을 적은 ID3) · 진짜 class-say/s 는 «파일 목록»이 봄 · 폰 목소리는 흉내(__say)
"""
import json, os, re, sys, time, traceback

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding='utf-8')
import class_sn1_e2e as E
import class_say_e2e as C
from playwright.sync_api import sync_playwright

ROOT, WK, KO, NOSS, ok = C.ROOT, C.WK, C.KO, C.NOSS, C.ok
ARGS = [a for a in sys.argv[1:] if a != 'webkit']
SDIR = os.path.join(ROOT, 'class-say', 's')
GU = []      # 시연 구문 세트의 문장(main 이 채움 · «/» 까지)
NM = {}      # 파일 이름 → 글
VO = {}      # 시연 어휘 세트의 뜻 → 낱말
FT = .3      # 낱말 하나 = 0.3초(흉내 소리)


def key(t): return ' '.join(t.split()).lower()


def name(t):   # 앱의 sfName · 만드는 프로그램의 txt.name 과 같은 셈
    a, b, u = 0x811c9dc5, 0x9e3779b1, key(t).encode('utf-16-le')
    M = 0xffffffff
    for i in range(0, len(u), 2):
        c = u[i] | u[i + 1] << 8
        a = (a ^ c) * 0x01000193 & M; b = (b ^ c) * 0x5bd1e995 & M; b ^= b >> 15
    a ^= a >> 13; a = a * 0xc2b2ae35 & M; a ^= a >> 16
    b ^= b >> 13; b = b * 0x85ebca6b & M; b ^= b >> 16
    n, o = a * 0x40000 + (b >> 14), ''
    while n:
        n, d = divmod(n, 36); o = '0123456789abcdefghijklmnopqrstuvwxyz'[d] + o
    return o.rjust(10, '0')


def parts(e): return [' '.join(x.split()) for x in e.split('/') if x.strip()]


def whole(e): return ' '.join(e.replace('/', ' ').split())


def b36(n): return '0123456789abcdefghijklmnopqrstuvwxyz'[n // 36] + '0123456789abcdefghijklmnopqrstuvwxyz'[n % 36]


def mp3(t):
    """조용한 mp3(24kHz · 한 틀 24바이트 = 24ms) + 앞에 낱말 시각"""
    w = t.split(' ')
    fr = b'\xff\xf3\x14\xc0' + b'\0' * 20
    body = b'\0t\0' + ''.join(b36(int(FT * 100)) if i else '00' for i in range(len(w))).encode()
    f = b'TXXX' + len(body).to_bytes(4, 'big') + b'\0\0' + body
    n = len(f)
    return b'ID3\x03\0\0' + bytes([n >> 21 & 127, n >> 14 & 127, n >> 7 & 127, n & 127]) + f + fr * max(12, round(len(w) * FT / .024))


def ids(es): return ''.join(sorted(name(' / '.join(parts(e))) for e in es))


def rts(have=None, sj=None, mp=None):
    """class-say 를 이 파일이 줌 · have = 이름표에 넣을 문장(없으면 모두) · sj / mp = 다른 답"""
    def f(c):
        es = GU if have is None else have
        c.route('**/class-say/s.json*', sj or (lambda r: r.fulfill(status=200, content_type='application/json', body=json.dumps({'v': 1, 'n': ids(es)}))))

        def one(r):
            n = r.request.url.split('/')[-1].split('.')[0]
            if n in NM:
                r.fulfill(status=200, content_type='audio/mpeg', body=mp3(NM[n]))
            else:
                ok('모르는 파일을 부르지 않음', False, r.request.url); r.fulfill(status=404, body='')
        c.route('**/class-say/s/*.mp3', mp or one)
    return f


def start(br, url, tile='구문', **kw):
    kw.setdefault('route', rts())
    c, p = C.start(br, url, mem=False, **kw)
    if tile:
        E.opn(p, tile)
    return c, p


def seq(p):
    """정말 난 문장 소리(파일) 차례 = 글"""
    return [NM.get(x[0].split('.')[0], x[0]) for x in C.LOG(p) if x[2] and x[0] != 'nil']


def upto(p, n, ms=9000):
    try:
        p.wait_for_function("n => __aud.log.filter(x => x.on && x.src !== 'nil').length >= n", arg=n, timeout=ms); return True
    except Exception:
        return False


NOV = lambda p: p.locator('.snov').count()
I = lambda p: (E.G(p) or {}).get('i')


def ck(p):
    return p.evaluate("() => [...document.querySelectorAll('.gq .gc')].map(e => e.textContent)")


# ------------------------------------------------------------------ 시나리오
def s_play(br, url):
    """목소리가 있는 폰 · 없는 폰 · 말소리 기능이 아예 없는 화면: 셋 다 파일로 똑같이 남"""
    for tag, vo, pre in (('목소리 있음', None, ''), ('한국어 목소리뿐', KO, ''), ('말소리 기능 없음', None, NOSS)):
        c, p = start(br, url, voices=vo, pre=pre)
        ok('%s: 첫 덩어리가 저절로 남' % tag, upto(p, 1), C.LOG(p))
        k = ck(p)
        ok('%s: 그 덩어리만 칠함 · «듣는 중» · 안내 글 없음' % tag, E.LIT(p)[0] == 1 and sum(E.LIT(p)) == 1 and E.BT(p) == ['듣는 중(눌린 꼴)'] and not NOV(p), [E.LIT(p), E.BT(p), NOV(p)])
        E.done(p)
        ok('%s: 덩어리마다 → 통째로' % tag, seq(p) == k + [' '.join(k)], seq(p))
        ok('%s: «한 번 더» · «다음 단계»' % tag, E.BT(p) == ['한 번 더', '다음 단계'], E.BT(p))
        n = len(seq(p)); E.tapcard(p, '.gq'); upto(p, n + 1)
        ok('%s: 다 들은 뒤 카드를 누름 = 통째로' % tag, seq(p)[n:] == [' '.join(k)] and all(E.LIT(p)), [seq(p)[n:], E.LIT(p)])
        p.wait_for_function('() => __aud.log[__aud.log.length - 1].end', timeout=9000)
        E.pick(p, 's1toB'); p.wait_for_timeout(250); n1 = len(seq(p)); E.pick(p, 's1reveal'); upto(p, n1 + 1)
        ok('%s: ② 영어가 나오자마자 통째로' % tag, n1 == n + 1 and seq(p)[n1:] == [' '.join(k)], seq(p)[n:])
        E.pick(p, 's1know'); upto(p, n1 + 2); k2 = ck(p)
        ok('%s: 다음 문장의 첫 덩어리' % tag, I(p) == 1 and seq(p)[n1 + 1:] == [k2[0]] and k2 != k, [I(p), seq(p)[n1 + 1:], k2])
        ok('%s: 폰 목소리는 안 씀' % tag, not C.tts(p), C.tts(p))
        C.fin(c, p)


def s_auto(br, url):
    """자동 발음 끔 · 빠르기 · 나가면 멈춤"""
    c, p = start(br, url, voices=KO, pre="try { localStorage.setItem('lec-say-auto', '0'); localStorage.setItem('lec-say-rate', '0.7'); } catch (e) {}")
    p.wait_for_timeout(600)
    ok('끔 = 조용 · «듣기»(목소리가 없어도 단추가 보임)', not seq(p) and E.BT(p) == ['듣기'] and not NOV(p), [seq(p), E.BT(p)])
    E.pick(p, 's1play'); upto(p, 1)
    a = p.evaluate("() => __aud.log.filter(x => x.src !== 'nil').pop().rate")
    ok('누르면 남 · 느리게 = 0.78배', seq(p) == ck(p)[:1] and abs(a - .7 / .9) < .01, [seq(p), a])
    p.click('.shd [data-act=s1back]'); p.wait_for_selector('.zst, #setGrp .s1t'); p.wait_for_timeout(900)
    ok('나가면 멈추고 더 안 남', len(seq(p)) == 1 and not p.evaluate("() => __aud.log.filter(x => x.src !== 'nil').pop().end"), C.LOG(p))
    C.fin(c, p)


def s_part(br, url):
    """소리가 아직 없는 문장이 섞임: 그 문장만 폰 목소리 · 목소리도 없으면 그 문장만 «글을 보고»"""
    f = GU[0]
    c, p = start(br, url, route=rts([e for e in GU if e != f]))
    E.heard(p, 1); k = ck(p)
    ok('빠진 문장 = 폰 목소리로 처음부터 끝까지', whole(f) == ' '.join(k) and not seq(p), [k, seq(p)])
    E.done(p); ok('폰 목소리 차례 그대로', C.tts(p) == k + [' '.join(k)], C.tts(p))
    C.fin(c, p)
    c, p = start(br, url, route=rts([e for e in GU if e != f]), voices=KO)
    p.wait_for_selector('.snov')
    ok('빠진 문장 · 목소리 없음 = 안내 글 · 소리 없음', not seq(p), seq(p))
    for _ in range(12):   # 덩어리마다 «다음»
        if E.G(p)['done']:
            break
        p.wait_for_timeout(430)
        b = p.locator('.sw [data-act=s1gnext], .sw [data-act=s1play]').first
        b.click()
    ok('«다음»으로 끝까지 감', E.G(p)['done'], [E.G(p), E.BT(p)])
    E.pick(p, 's1toB'); E.pick(p, 's1reveal'); p.wait_for_timeout(300); E.pick(p, 's1know'); upto(p, 1); k2 = ck(p)
    ok('다음 문장 = 파일로 남 · 안내 글 없음', seq(p) == [k2[0]] and not NOV(p), [seq(p), NOV(p)])
    C.fin(c, p)


def s_late(br, url):
    """이름표가 늦게 옴: 1.5초까지 기다림 · 그 뒤에 와도 남은 소리는 파일로"""
    for tag, vo in (('목소리 있음', None), ('목소리 없음', KO)):
        hold = []
        c, p = start(br, url, voices=vo, route=rts(sj=lambda r: hold.append(r)))
        p.wait_for_timeout(700)
        ok('%s: 0.7초에는 기다리는 중' % tag, not seq(p) and not C.tts(p) and not NOV(p) and len(hold) == 1, [seq(p), C.tts(p), len(hold)])
        if vo:
            p.wait_for_selector('.snov', timeout=4000)
        else:
            ok('1.5초 뒤 = 폰 목소리로 시작', E.heard(p, 1, 3000), C.tts(p))
        hold[0].fulfill(status=200, content_type='application/json', body=json.dumps({'v': 1, 'n': ids(GU)}))
        if vo:
            p.wait_for_function("() => !document.querySelector('.snov')", timeout=3000)
            ok('오면 안내 글이 없어지고 단추가 «듣기» 꼴', any(('듣기' in x or '한 번 더' in x) for x in E.BT(p)), E.BT(p))
            p.wait_for_timeout(430); p.locator('.sw [data-act=s1gnext], .sw [data-act=s1play]').first.click(); ok('누르면 파일로 남', upto(p, 1), C.LOG(p))
        else:
            ok('그다음 덩어리는 파일로', upto(p, 1, 6000) and len(C.tts(p)) <= 1, [seq(p), C.tts(p)])
            E.done(p); k = ck(p); ok('빠짐 · 겹침 없이 끝까지', C.tts(p) + seq(p) == k + [' '.join(k)], [C.tts(p), seq(p)])
        C.fin(c, p)
    hold = []
    c, p = start(br, url, route=rts(sj=lambda r: hold.append(r))); p.wait_for_timeout(300)
    hold[0].fulfill(status=200, content_type='application/json', body=json.dumps({'v': 1, 'n': ids(GU)}))
    ok('0.3초에 오면 바로 파일로', upto(p, 1, 900) and not C.tts(p), [seq(p), C.tts(p)])
    C.fin(c, p)


def s_neterr(br, url):
    """이름표 404 · 꼴이 이상함 · 소리 파일을 못 받음"""
    for tag, f in (('404', lambda r: r.fulfill(status=404, body='x')), ('이상한 꼴', lambda r: r.fulfill(status=200, content_type='application/json', body='{"v":9,"n":{"a":1}}')), ('끊김', lambda r: r.abort())):
        c, p = start(br, url, route=rts(sj=f)); E.heard(p, 1); E.done(p); k = ck(p)
        ok('이름표 %s = 폰 목소리로 전처럼' % tag, C.tts(p) == k + [' '.join(k)] and not seq(p), [C.tts(p), seq(p)])
        C.fin(c, p)
    for tag, vo in (('목소리 있음', None), ('목소리 없음', KO)):
        c, p = start(br, url, voices=vo, aud={'broke': True}, route=rts(mp=lambda r: r.abort()))
        if vo:   # 파일도 목소리도 못 냄 = 기다리지 않고 «다음»으로 넘어가며 읽음
            for _ in range(14):
                p.wait_for_function("() => { const g = (__lecDbg().W || {}).g; return g && (g.wait || g.done); }", timeout=9000)
                if E.G(p)['done']:
                    break
                p.wait_for_timeout(430); p.locator('.sw [data-act=s1gnext], .sw [data-act=s1play]').first.click(); p.wait_for_timeout(60)
        else:
            E.done(p, 40000)
        k = ck(p)
        ok('소리 파일 못 받음 · %s = 멈추지 않고 끝까지' % tag, E.G(p)['done'], [E.G(p), E.BT(p)])
        if not vo:
            ok('폰 목소리로 모두 남', C.tts(p) == k + [' '.join(k)], C.tts(p))
        C.fin(c, p)


def s_back(br, url):
    """망이 돌아옴 · 소리가 멎음 · 늦게 온 조각"""
    n = [0, 0]

    def sj(r):
        n[0] += 1
        r.abort() if n[0] < 2 else r.fulfill(status=200, content_type='application/json', body=json.dumps({'v': 1, 'n': ids(GU)}))
    c, p = start(br, url, tile='', voices=KO, route=rts(sj=sj))
    p.evaluate("() => { var o = Lec.setItems, n = 0; Lec.setItems = function () { n += 1; return n < 3 ? Promise.reject(new Error('net')) : o.apply(Lec, arguments); }; }")
    p.click('#setGrp .srow[data-id]:has-text("구문")') if p.locator('#setGrp .srow[data-id]:has-text("구문")').count() else E.opn(p, '구문')
    p.wait_for_selector('.zst'); p.wait_for_timeout(400); p.click('.zst button:first-child')   # SP1: 세트 첫 화면(목록도 한 번 못 받음) → 따라 말하기
    p.wait_for_selector('[data-act=s1re]', timeout=8000); p.wait_for_timeout(500)
    ok('망이 끊긴 채 열림 = «다시 시도»', n[0] == 1 and not seq(p), [n, seq(p)])
    p.click('[data-act=s1re]')
    ok('«다시 시도» = 소리 목록도 다시 받아 파일로 남', upto(p, 1) and n[0] == 2 and seq(p)[0] == ck(p)[0] and not NOV(p), [n, seq(p), NOV(p)])
    C.fin(c, p)
    c, p = start(br, url, aud={'fake': True, 'stall': True}, voices=KO); upto(p, 2, 12000)
    a = p.evaluate("() => __aud.log.filter(x => x.src !== 'nil').slice(0, 2).map(x => [x.on, x.end, x.cut || 0, x.t])")
    ok('끝나지 않는 소리 = 시간이 되면 멈추고 다음으로', len(a) == 2 and a[0][0] and not a[0][1] and a[0][2] and a[1][3] - a[0][2] > 60, a)
    C.fin(c, p)
    hold, go = [], [False]

    def mp(r):
        if not go[0]:
            hold.append(r); return
        r.fulfill(status=200, content_type='audio/mpeg', body=mp3(NM[r.request.url.split('/')[-1].split('.')[0]]))
    if not WK:   # 진짜 소리 요소로만(흉내는 망을 안 거침)
        c, p = start(br, url, route=rts(mp=mp)); E.heard(p, 1, 6000); k0 = C.tts(p)
        go[0] = True
        for r in list(hold):
            try:
                r.fulfill(status=200, content_type='audio/mpeg', body=mp3(NM[r.request.url.split('/')[-1].split('.')[0]]))
            except Exception:
                pass
        E.done(p); k = ck(p)
        ok('2.5초 안에 안 온 첫 조각 = 폰 목소리', k0 == [k[0]] and len(C.tts(p)) <= 2, [C.tts(p), seq(p)])
        m = len(seq(p)); p.wait_for_timeout(500); p.locator('.sw button', has_text='한 번 더').click(); upto(p, m + 1); E.done(p)
        ok('다 받아진 뒤 «한 번 더» = 처음부터 모두 파일로', seq(p)[m:] == k + [' '.join(k)], [seq(p)[m:], C.tts(p)])
        C.fin(c, p)


def s_deny(br, url):
    """아이폰처럼 누름 밖 소리를 막는 폰: 세트를 여는 누름에서 열어 두어 끝까지 저절로 남"""
    c, p = start(br, url, aud={'deny': True}, voices=KO)
    E.done(p); k = ck(p)
    ok('덩어리마다 → 통째로(누름 밖)', seq(p) == k + [' '.join(k)], C.LOG(p))
    ok('여는 누름 안에서 소리 요소를 엶', C.LOG(p)[0][:2] == ['nil', 1], C.LOG(p)[:1])
    C.fin(c, p)
    c, p = start(br, url, aud={'deny': True}, voices=KO, pre="try { localStorage.setItem('lec-say-auto', '0'); } catch (e) {}")
    p.wait_for_timeout(500); E.pick(p, 's1play'); E.done(p); k = ck(p)
    ok('끈 채로 열고 «듣기»를 눌러도 끝까지', seq(p) == k + [' '.join(k)], C.LOG(p))
    C.fin(c, p)


def s_homo(br, url):
    """철자는 같고 소리가 다른 낱말: 뜻으로 가름"""
    C.LIST['minute'] = 1
    X = {'minute|아주 작은': 'minute-b'}

    def rt(c):
        c.route('**/class-say/list.json*', lambda r: r.fulfill(status=200, content_type='application/json', body=json.dumps({'v': 1, 'w': C.LIST, 'x': X}, ensure_ascii=False)))
    c, p = C.start(br, url, route=rt, mem=False, voices=KO)
    p.evaluate("""() => { var o = Lec.setItems; Lec.setItems = function () { return o.apply(Lec, arguments).then(function (r) { ((r && r.items) || []).forEach(function (i, j) { i.w = j % 2 ? ' Minute ' : 'minute'; i.m = j % 2 ? '아주  작은' : '분'; }); return r; }); }; }""")
    E.opn(p, '어휘')
    got = []
    for i in range(5):
        p.wait_for_timeout(500)
        m = p.evaluate("() => { var W = __lecDbg(); return document.querySelector('#vCard .vm, #vCard .vb, #vCard').innerText; }")
        a = [x for x in C.LOG(p) if x[0].endswith('.mp3')]
        got.append(a[-1][0] if a else '')
        p.wait_for_timeout(360); p.click('.vbtns [data-act=s1yes]')
    ok('«분» = minute · «아주 작은» = minute-b(뜻의 빈칸 · 대문자는 상관없음)', set(got) == {'minute.mp3', 'minute-b.mp3'}, got)
    del C.LIST['minute']
    C.fin(c, p)


def s_spell(br, url):
    """철자 쓰기: 답 뒤 «발음 듣기» — 목소리가 없는 폰에서도 파일이 있으면 보이고 남"""
    c, p = C.start(br, url, mem=False, voices=KO, route=lambda c: None, name='정단비')
    p.goto(url + 'class.html?demo=1&fake=1&t=1&v2=eval,spell')
    p.wait_for_function("() => window.Lec && (document.querySelector('#lgName') || document.querySelector('#setGrp .srow'))")
    if p.locator('#lgName').count():
        p.fill('#lgName', '정단비'); p.fill('#lgPin', '5678'); p.click('#lgBtn'); p.wait_for_selector('.cons [data-act=agree], #setGrp .srow')
        if p.locator('.cons [data-act=agree]').count():
            p.click('.cons [data-act=agree]')
    p.wait_for_selector('#setGrp .srow'); p.wait_for_timeout(300)
    p.click('#setGrp .srow[data-id="5e710000-0000-4000-8000-000000000001"]'); p.wait_for_selector('.sst [data-act=s1Lspell]'); p.wait_for_timeout(300)
    p.click('.sst [data-act=s1Lspell]')
    p.wait_for_function("() => { const w = __lecDbg().W; return w && (w.mode === 'Lkb' || w.mode === 'Lw'); }"); p.wait_for_timeout(300)
    if p.locator('[data-act=s1Lkb]').count():
        p.click('[data-act=s1Lkb]')
    p.wait_for_selector('#lIn'); p.wait_for_timeout(500)
    w = VO.get(p.evaluate("() => document.getElementById('lM').textContent.trim()"), '')
    p.fill('#lIn', re.sub(r'\s+', ' ', re.sub(r'[(][^()]*[)]', ' ', w.split('/')[0])).strip()); p.click('[data-act=s1Lchk]'); p.wait_for_timeout(700)
    b = p.evaluate("() => { var e = document.querySelector('.sw'); return e ? e.innerText : ''; }")
    ok('답 뒤 «발음 듣기»가 보임(목소리 없는 폰)', p.locator('[data-act=s1Lsay]').count() == 1, b[-160:])
    if p.locator('[data-act=s1Lsay]').count():
        n = C.CNT(p); p.click('[data-act=s1Lsay]'); p.wait_for_timeout(500)
        a = [x for x in C.LOG(p) if x[0].endswith('.mp3')]
        ok('누르면 그 낱말의 파일로 남', C.CNT(p) == n + 1 and a and a[-1][2] and a[-1][0] == C.fn(w), [w, C.LOG(p)[-2:]])
    C.fin(c, p)


SHJS = """() => { window.__lit = []; var t0 = 0, b = -9; (function f() { var s = window.LecRec && LecRec.st(), L, i; if (s && s.live === 'listen') { L = [...document.querySelectorAll('.rx-l')]; i = L.findIndex(function (e) { return e.classList.contains('on'); }); if (i !== b) { b = i; __lit.push([Date.now(), i, s.i]); } } requestAnimationFrame(f); })(); }"""


def s_shadow(br, url):
    """쉐도잉: 목소리가 없는 폰에서도 문장을 들려주고 · 파일에 적힌 시각대로 낱말이 켜짐 · 듣는 동안 마이크 닫힘"""
    import class_rx_stu as R
    init = C.AUD % json.dumps({'fake': WK}) + ("(function () { var ko = %s; try { Object.defineProperty(speechSynthesis, 'getVoices', { configurable: true, value: function () { return ko; } }); } catch (e) {} })();" % json.dumps(KO))
    n0 = len(R.RESULTS)
    if not WK:   # 가짜 마이크 = 말 · 조용함이 섞인 소리
        br = br.browser_type.launch(args=['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream', '--autoplay-policy=no-user-gesture-required', '--use-file-for-fake-audio-capture=' + R.wav('gu_say', R.TALK)])
    with R.Serve():
        g = R.Go(br, 390, 844, init=init); p = g.p
        rts()(p)
        g.rx(); p.click('.rx-kr[data-t=sh]'); p.evaluate(SHJS); p.evaluate('() => { __aud.dur = 2.7; }'); g.go()      # 가짜 소리(WebKit)의 길이 = 아홉 낱말
        a = g.until("s.live === 'live'", 20000)
        ok('듣고 나서 말할 차례가 됨', a, g.st())
        x = [y for y in C.LOG(p) if y[0].endswith('.mp3')]
        t = NM.get(x[0][0].split('.')[0], '') if x else ''
        ok('첫 문장이 파일로 남 · 폰 목소리는 안 씀', bool(t) and x[0][2] and not [y for y in p.evaluate('() => __say.log') if y['t'].strip()], [x, p.evaluate('() => __say.log')])
        ok('여는 누름 안에서 소리 요소를 엶', C.LOG(p)[0][:2] == ['nil', 1], C.LOG(p)[:2])
        on = p.evaluate("() => { var a = __aud.log.filter(x => x.src !== 'nil')[0]; return a.on; }")
        L = [y for y in p.evaluate('() => __lit') if y[1] >= 0 and y[2] == 0]
        nw = len(t.split(' ')); d = [y[0] - on - y[1] * FT * 1000 for y in L[1:]]
        ok('낱말이 하나씩 빠짐없이 켜짐', [y[1] for y in L] == list(range(nw)), [nw, [y[1] for y in L]])
        ok('파일에 적힌 때에 켜짐(±90ms)', d and max(abs(z) for z in d) <= 90, [round(z) for z in d])
        ok('들려줄 때 안내 = 듣기(«소리 내어 읽어요» 아님)', '읽어요' not in (p.evaluate("() => document.querySelector('.rx-c').innerText") or ''), p.evaluate("() => document.querySelector('.rx-c').innerText"))
        if not WK:
            ok('듣는 동안 마이크 닫힘 → 새로 엶', p.evaluate('() => __mic.n') >= 2, p.evaluate('() => __mic.n'))
        a = g.until("s.i === 1 && s.live === 'live'", 30000)
        x = [y for y in C.LOG(p) if y[0].endswith('.mp3') and y[2]]
        ok('둘째 문장도 파일로', a and len(x) == 2 and x[1][0] != x[0][0], x)
        g.until("s.i === 2 && s.live === 'listen'", 30000); p.click('.rx-rt'); p.wait_for_timeout(700)      # 들려주는 사이에 누름(말한 뒤에 누르면 다시 들려주지 않는 것이 맞음)
        r = p.evaluate("() => __aud.log.filter(x => x.src !== 'nil').pop().rate"); ok('속도를 바꾸면 그 빠르기로 다시', abs(r - 1) > .05, r)
        ok('페이지 오류 0', not g.errs, g.errs[:3]); g.cx.close()
        # 파일도 목소리도 없음 = 전처럼 «글을 보고 읽어요»
        g = R.Go(br, 390, 844, init=init); p = g.p; rts([])(p); g.rx(); p.click('.rx-kr[data-t=sh]'); g.go()
        a = g.until("s.live === 'live'", 20000)
        ok('파일도 목소리도 없음 = 읽는 차례로 바로', a and not [y for y in C.LOG(p) if y[0].endswith('.mp3')], C.LOG(p)); ok('페이지 오류 0', not g.errs, g.errs[:3]); g.cx.close()
        # 목록에는 있는데 파일을 못 받음 + 목소리 없음 = 기다리지 않고 읽는 차례로
        g = R.Go(br, 390, 844, init=init.replace(C.AUD % json.dumps({'fake': WK}), C.AUD % json.dumps({'fake': WK, 'broke': WK}))); p = g.p; rts(mp=lambda r: r.fulfill(status=404, body=''))(p); g.rx(); p.click('.rx-kr[data-t=sh]'); g.go()
        a = g.until("s.live === 'live'", 20000); x = p.evaluate("() => document.querySelector('.rx-w').innerText")
        ok('파일을 못 받음 · 목소리 없음 = «글을 보고 말해요»', a and '글을 보고 말해요' in x and not [y for y in C.LOG(p) if y[0].endswith('.mp3') and y[2]], [g.st(), x[-200:], C.LOG(p)[-3:]]); er = [y for y in g.errs if '404' not in y]; ok('페이지 오류 0', not er, er[:3]); g.cx.close()   # 404 = 일부러 낸 것
    if not WK:
        br.close()
    bad = [y for y in R.RESULTS[n0:] if not y[2]]
    ok('무대 도움 함수의 실패 0', not bad, bad[:3])


def s_list(br, url):
    """진짜 class-say/: 이름표 꼴 · 문장 파일 꼴 · 시연 문장이 이름표에 있으면 조각이 다 있음"""
    f = os.path.join(ROOT, 'class-say', 's.json')
    if not ok('s.json 이 있음', os.path.exists(f)):
        return
    d = json.load(open(f, encoding='utf-8')); n = d.get('n'); a = [n[i:i + 10] for i in range(0, len(n), 10)]
    ok('이름표 = 열 자씩 · 차례대로 · 겹침 없음', d.get('v') == 1 and len(n) % 10 == 0 and a == sorted(set(a)) and all(re.fullmatch('[0-9a-z]{10}', x) for x in a), a[:3])
    fs = [x for x in os.listdir(SDIR)] if os.path.isdir(SDIR) else []
    ok('파일 이름 = 열 자.mp3', all(re.fullmatch(r'[0-9a-z]{10}\.mp3', x) for x in fs), [x for x in fs if not re.fullmatch(r'[0-9a-z]{10}\.mp3', x)][:3])
    ok('이름표가 있으면 파일도 있음', not a or len(fs) >= len(a) / 2, [len(a), len(fs)])
    bad = [x for x in fs if open(os.path.join(SDIR, x), 'rb').read(3)[:2] not in (b'\xff\xf3', b'\xff\xfb', b'ID')]
    ok('mp3 꼴', not bad, bad[:3])
    miss = [q for e in GU if name(' / '.join(parts(e))) in a for q in parts(e) + [whole(e)] if name(q) + '.mp3' not in fs]
    ok('이름표에 있는 시연 문장의 조각이 다 있음', not miss, miss[:3])
    W = json.load(open(os.path.join(ROOT, 'class-say', 'list.json'), encoding='utf-8')); x = W.get('x') or {}
    ok('x = «낱말|뜻» → 있는 파일', all(k.count('|') == 1 and k == '|'.join(key(z) for z in k.split('|')) and os.path.exists(os.path.join(ROOT, 'class-say', v + '.mp3')) for k, v in x.items()), list(x.items())[:3])
    print('    문장 %d · 파일 %d · 뜻으로 가르는 낱말 %d' % (len(a), len(fs), len(x)), flush=True)


PLAN = [('파일 목록', s_list), ('차례', s_play), ('끔과 나가기', s_auto), ('섞임', s_part), ('늦음', s_late), ('망', s_neterr), ('되살아남', s_back), ('막힘', s_deny), ('같은 철자', s_homo), ('철자 쓰기', s_spell), ('쉐도잉', s_shadow)]


def main():
    t0 = time.time(); s, url = E.serve(ROOT)
    with sync_playwright() as pw:
        a = ['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream', '--autoplay-policy=no-user-gesture-required']
        br = pw.webkit.launch() if WK else pw.chromium.launch(args=a)
        c, p = E.ctx(br); E.login(p, url)
        p.evaluate("() => { var o = Lec.setItems; Lec.setItems = function () { return o.apply(Lec, arguments).then(function (r) { window.__it = (r && r.items) || []; return r; }); }; }")
        E.opn(p, '구문'); p.wait_for_function('() => window.__it && __it.length'); GU.extend(p.evaluate('() => __it.map(i => i.e)')); c.close()
        c, p = E.ctx(br); E.login(p, url)
        p.evaluate("() => { var o = Lec.setItems; Lec.setItems = function () { return o.apply(Lec, arguments).then(function (r) { window.__it = (r && r.items) || []; return r; }); }; }")
        E.opn(p, '어휘'); VO.update({m: w for m, w in p.evaluate('() => __it.map(i => [i.m, i.w])')}); C.LIST.update({key(w): 1 for w in VO.values()}); c.close()
        NM.update({name(x): x for e in GU for x in parts(e) + [whole(e)]})
        C.CUR[0] = '문장'; ok('시연 구문 세트를 읽음', len(GU) > 3 and all('/' in e for e in GU), GU[:2])
        ok('이름 셈(만드는 쪽과 같은 보기)', name('Hello  World') == '95qma7jwz7' and name('') == '1hmfchlxz0' and name(' / '.join(parts('Hello there.'))) == '4ubehpvj65')
        for nm, f in PLAN:
            if ARGS and not any(a in nm for a in ARGS):
                continue
            C.CUR[0] = nm; t = time.time()
            try:
                f(br, url)
            except Exception:
                tb = traceback.format_exc(); ok('끝까지 돎', False, ' '.join(re.findall(r'class_gu_say_e2e.py", line (\d+)', tb)) + ' ' + tb[-300:])
            r = [x for x in C.RES if x[0] == nm]
            print('%-7s 통과 %2d · 실패 %d · %.0f초' % (nm, sum(x[2] for x in r), sum(not x[2] for x in r), time.time() - t), flush=True)
        br.close()
    s.shutdown(); bad = sum(not x[2] for x in C.RES)
    print('모두 %d · 실패 %d · %.0f초' % (len(C.RES), bad, time.time() - t0))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
