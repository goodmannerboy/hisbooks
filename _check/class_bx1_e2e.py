# -*- coding: utf-8 -*-
# class-admin.html BX1 «세트 보관함» 시험 (Playwright · Chromium · 흉내 서버 ?demo=1 · 엑셀 = 진짜 class-xlsx.js)
# 실행: py -3 _check/class_bx1_e2e.py [box post tidy excel lib exk put from edge keys head layout shots]   (없으면 shots 말고 모두)
#   저장소 뿌리를 class_serve 로 띄움(HIS_CLASS_PORT · HIS_CLASS_OUT) · 로그 = OUT\bx1_e2e.log · shots = 화면 그림을 HIS_BX_SHOTS 폴더에
# 세트 · 단어 · 이름은 모두 지어낸 것
import io, os, re, struct, sys, time, traceback, zipfile
from playwright.sync_api import sync_playwright

sys.dont_write_bytecode = True
from class_serve import Serve, ORIGIN, OUT, out

sys.stdout.reconfigure(encoding='utf-8')
BASE = ORIGIN + '/class-admin.html'
SHOTS = os.environ.get('HIS_BX_SHOTS') or OUT
ONLY = set(sys.argv[1:])
SV = '5e710000-0000-4000-8000-000000000001'
SR = '5e710000-0000-4000-8000-000000000003'
B = 'b0c00000-0000-4000-8000-00000000000'
F1, F2 = '고1 11월 모의', '교과서 2과'
RES, LOGL = [], []


def check(tag, name, cond, detail=''):
    ok = bool(cond)
    RES.append((ok, tag, name, str(detail)[:500]))
    if not ok:
        LOGL.append('FAIL [%s] %s :: %s' % (tag, name, str(detail)[:900]))
    return ok


# 부름 엿보기 + 실패 흉내: __fail = {함수: [차례마다 'lost'(서버는 했는데 답을 잃음) | 'net'(가지도 못함) | 'hang'(답이 끝내 안 옴) | 'slow' | {답} | '']}
SPY = r"""
(function () {
  var v;
  window.__rpc = []; window.__fail = {}; window.__copied = '';
  Object.defineProperty(window, 'LecMock', { configurable: true, get: function () { return v; }, set: function (x) {
    v = x;
    var st = x && x.staff, f;
    if (!st || !st.rpc || st.__spy) return;
    f = st.rpc; st.__spy = 1;
    st.rpc = function (fn, a) {
      var q = window.__fail[fn], m = q && q.length ? q.shift() : '', self = this, ar = arguments;
      window.__rpc.push({ fn: fn, a: a });
      if (m === 'net') return new Promise(function (ok, no) { setTimeout(function () { no({ message: 'network' }); }, 30); });
      if (m === 'lost') return Promise.resolve(f.apply(self, ar)).then(function () { throw { message: 'network' }; });
      if (m === 'hang') return new Promise(function () {});
      if (m === 'slow') return new Promise(function (ok) { setTimeout(ok, 900); }).then(function () { return f.apply(self, ar); });
      if (m) return Promise.resolve(m);
      return f.apply(self, ar);
    };
  } });
})();
"""


# ---- 엑셀 만들기
def _x(s):
    return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')


def book(*sheets):
    def cell(r, c, v):
        ref = '%s%d' % ('ABCDEFGHIJ'[c], r)
        if v is None or v == '':
            return ''
        if isinstance(v, int):
            return '<c r="%s"><v>%d</v></c>' % (ref, v)
        return '<c r="%s" t="inlineStr"><is><t xml:space="preserve">%s</t></is></c>' % (ref, _x(v))
    b = io.BytesIO()
    with zipfile.ZipFile(b, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/></Types>')
        z.writestr('_rels/.rels', '<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>')
        z.writestr('xl/workbook.xml', '<?xml version="1.0"?><workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>%s</sheets></workbook>'
                   % ''.join('<sheet name="Sheet%d" sheetId="%d" r:id="rId%d"/>' % (i + 1, i + 1, i + 1) for i in range(len(sheets))))
        z.writestr('xl/_rels/workbook.xml.rels', '<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">%s</Relationships>'
                   % ''.join('<Relationship Id="rId%d" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet%d.xml"/>' % (i + 1, i + 1) for i in range(len(sheets))))
        for i, rows in enumerate(sheets):
            z.writestr('xl/worksheets/sheet%d.xml' % (i + 1), '<?xml version="1.0"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>%s</sheetData></worksheet>'
                       % ''.join('<row r="%d">%s</row>' % (r + 1, ''.join(cell(r + 1, c, v) for c, v in enumerate(row))) for r, row in enumerate(rows)))
    return b.getvalue()


def ole(*names):   # 옛 엑셀(.xls)의 겉모양만
    h = bytearray(512)
    h[:8] = bytes.fromhex('d0cf11e0a1b11ae1')
    struct.pack_into('<HHHHH', h, 24, 62, 3, 0xFFFE, 9, 6)
    struct.pack_into('<II', h, 44, 1, 0)
    d = bytearray()
    for n in ('Root Entry',) + names:
        e, b = bytearray(128), n.encode('utf-16-le')
        e[:len(b)] = b
        struct.pack_into('<H', e, 64, len(b) + 2)
        e[66] = 5 if n == 'Root Entry' else 2
        d += e
    return bytes(h + d + bytes(2048))


def abc(i):
    s = ''
    while True:
        s = chr(97 + i % 26) + s
        i = i // 26 - 1
        if i < 0:
            return s


def words(n, base='leaf', m='잎'):
    return [[i + 1, base + abc(i), m + ' ' + '가나다라마바사'[i % 7] + ('' if i < 7 else ' ' * 0 + '하' * (i // 7 % 5)), 'We saw a %s.\n우리는 %s 을 보았다.' % (base, m) if i % 3 == 0 else ''] for i in range(n)]


def cc(*sets):
    rows = []
    for t, w in sets:
        rows += [['[[%s]]' % t], ['번호', '단어', '뜻', '예문(해석)']] + w + [[]]
    return book(rows)


def xf(name, data):
    return {'name': name, 'mimeType': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', 'buffer': data}


# ---- 화면 도우미
def wait(page, js, arg=None, ms=7000):
    try:
        page.wait_for_function(js, arg=arg, timeout=ms)
        return True
    except Exception:
        return False


def toast(page, t, ms=7000):
    return wait(page, "t => { var e = document.getElementById('toast'); return !!e && (' ' + e.className + ' ').indexOf(' on ') >= 0 && e.textContent.indexOf(t) >= 0; }", t, ms)


def tclear(page):
    page.evaluate("() => { var e = document.getElementById('toast'); if (e) { e.textContent = ''; e.className = e.className.replace(/\\bon\\b/g, ''); } }")


def ttext(page):
    return page.evaluate("() => { var e = document.getElementById('toast'); return e ? e.textContent : ''; }")


def goto(page, q='?demo=1', reset=True):
    page.goto(BASE + q)
    page.wait_for_selector('nav.tabs', timeout=20000)
    if reset:
        page.evaluate("""() => { LecMock.reset();
          var rm = function () { try { sessionStorage.removeItem('his-cla-draft'); sessionStorage.removeItem('his-cla-pvback'); } catch (e) {} };
          window.addEventListener('pagehide', rm);
          document.addEventListener('visibilitychange', function () { if (document.hidden) rm(); }); }""")
        page.goto(BASE + q)
        page.wait_for_selector('nav.tabs', timeout=20000)


def tab(page, box=True):
    page.click('nav.tabs [data-act=tab][data-v=set]')
    if box:
        page.click('[data-act=bxSeg][data-v=box]')
        wait(page, "() => !!document.querySelector('#bx-fl .sx-it, #bx-fl .empty') && !/불러오는/.test(document.getElementById('bx-fl').textContent)")


def txt(page, sel):
    return page.evaluate("s => Array.from(document.querySelectorAll(s)).map(function (e) { return e.innerText.replace(/\\s+/g, ' ').trim(); })", sel)


def one(page, sel):
    a = txt(page, sel)
    return a[0] if a else None


def pick(page, *names):
    for n in names:
        page.check('#bx-r tbody input[aria-label="%s 고르기"]' % n)


def rpc(page, fn):
    return page.evaluate("f => window.__rpc.filter(function (x) { return x.fn === f; }).map(function (x) { return x.a; })", fn)


def fail(page, fn, *seq):
    page.evaluate("a => { window.__fail[a[0]] = a[1]; }", [fn, list(seq)])


def rows(page):
    return page.evaluate("() => LecMock.boxRows()")


def sdopen(page):
    return page.evaluate("() => !document.getElementById('sd').hidden")


def focus(page):
    return page.evaluate("() => { var a = document.activeElement; return a ? (a.getAttribute('data-bf') || a.id || a.getAttribute('data-act') || a.tagName) : ''; }")


def quiet(page):
    page.wait_for_timeout(120)


def upload(page, *files):
    if not sdopen(page):
        with page.expect_file_chooser() as fc:
            page.click('[data-act=bxXl]')
        fc.value.set_files(list(files))
    else:
        with page.expect_file_chooser() as fc:
            page.click('[data-act=bxFile]')
        fc.value.set_files(list(files))
    return wait(page, "() => !document.querySelector('.bx-rd') && !!document.querySelector('.bx-x')")


# ---- 묶음
def t_box(page, tag):
    C = lambda n, c, d='': check(tag, n, c, d)
    goto(page)
    page.click('nav.tabs [data-act=tab][data-v=set]')
    wait(page, "() => /보관함/.test((document.getElementById('bx-seg') || {}).textContent || '')"); page.wait_for_timeout(600)
    C('두 칸 고르기 글', txt(page, '#bx-seg .vsg') == ['반', '보관함'], txt(page, '#bx-seg .vsg'))
    wait(page, "() => !!document.querySelector('.sxt')")
    C('처음은 «올린 세트» · 옛 화면 그대로', page.query_selector('[data-act=sxNew]') and len(txt(page, '.sxt')) == 1)
    n0 = len(rpc(page, 'lec_set_staff_v2')) + len(rpc(page, 'lec_set_staff'))
    page.click('[data-act=bxSeg][data-v=box]')
    C('보관함: 폴더 둘 · 요약', txt(page, '#bx-fl .sx-it') == [F1 + ' 세트 3 · 어휘 60 아직 닫혀 있어요', F2 + ' 세트 3 · 어휘 9 · 구문 2 · 문법 2 아직 닫혀 있어요'], txt(page, '#bx-fl .sx-it'))
    C('첫 폴더가 열림', one(page, '#bx-r h2') == F1 and len(txt(page, '#bx-r tbody tr')) == 3)
    C('올라가 있는 반 · 날짜', re.match(r'^고1 A반 · \d+\.\d+$', txt(page, '#bx-r td.up')[0] or ''), txt(page, '#bx-r td.up'))
    C('고르기 전 = 아래 줄 없음(FD1 고른 때만)', not page.query_selector('.bx-n') and not page.query_selector('[data-act=bxUp]'))
    page.click('#bx-r tbody tr:nth-child(2) td.num')
    C('줄을 눌러 고름', page.is_checked('#bx-r tbody tr:nth-child(2) input') and one(page, '.bx-n') == '1세트 · 어휘 10개', one(page, '.bx-n'))
    page.click('#bx-r tbody tr:nth-child(3) input')
    C('체크 칸을 눌러 고름(두 번 바뀌지 않음)', page.is_checked('#bx-r tbody tr:nth-child(3) input') and one(page, '.bx-n') == '2세트 · 어휘 18개', one(page, '.bx-n'))
    C('누른 체크 칸에 초점', focus(page) == 'p:' + B + '3', focus(page))
    C('일부 고름 = 머리 칸 가운데 표시', page.evaluate("() => document.getElementById('bx-all').indeterminate"))
    page.click('#bx-all')
    C('모두 고르기', one(page, '.bx-n') == '3세트 · 어휘 60개', one(page, '.bx-n'))
    page.click('#bx-all')
    C('모두 풀기', not page.query_selector('.bx-n'))
    pick(page, F1 + ' 18~24번')
    page.click('[data-act=bxF][data-v="%s"]' % F2)
    C('폴더를 바꾸면 고른 것이 비워짐', one(page, '#bx-r h2') == F2 and not page.query_selector('.bx-n'))
    C('종류마다 단위', txt(page, '#bx-r td.num') == ['9개', '2문장', '2문제'], txt(page, '#bx-r td.num'))
    # 찾기
    page.click('#bx-q')
    page.keyboard.type('모의 36')
    C('찾기 = 띄어 쓴 낱말 모두', txt(page, '#bx-r td.nm b') == [F1 + ' 36~40번'] and len(txt(page, '#bx-fl .sx-it')) == 1, txt(page, '#bx-r td.nm b'))
    C('찾는 동안 초점 · 글 그대로', focus(page) == 'bx-q' and page.input_value('#bx-q') == '모의 36')
    C('찾은 줄에 폴더 이름', one(page, '#bx-r .bx-in') == F1)
    page.fill('#bx-q', '없는말')
    C('찾은 것이 없음', one(page, '#bx-fl') == '맞는 폴더가 없어요.' and '맞는 세트가 없어요.' in one(page, '#bx-r'))
    page.fill('#bx-q', '2과')
    pick(page, '2과 본문 단어')
    # 다시 불러오기: 고른 것 · 찾기 글 · 초점 그대로
    page.focus('#bx-q')
    k = len(rpc(page, 'lec_box_list'))
    page.evaluate("() => document.querySelector('[data-act=reload]').click()")
    wait(page, "k => window.__rpc.filter(function (x) { return x.fn === 'lec_box_list'; }).length > k", k)
    quiet(page)
    C('다시 읽어도 찾기 글 · 고른 것 · 초점 그대로', page.input_value('#bx-q') == '2과' and one(page, '.bx-n') == '1세트 · 어휘 9개' and focus(page) == 'bx-q', [page.input_value('#bx-q'), one(page, '.bx-n'), focus(page)])
    page.focus('#bx-r tbody input')
    page.evaluate("() => document.querySelector('[data-act=reload]').click()")
    page.wait_for_timeout(700)
    C('체크 칸 초점도 그대로', focus(page) == 'p:' + B + '4', focus(page))
    page.click('[data-act=bxF][data-v="%s"]' % F2)
    C('찾는 중 폴더를 누르면 찾기를 비우고 그 폴더', page.input_value('#bx-q') == '' and one(page, '#bx-r h2') == F2 and len(txt(page, '#bx-fl .sx-it')) == 2)
    C('보관함을 보는 동안 결과 표는 안 부름', len(rpc(page, 'lec_set_staff_v2')) + len(rpc(page, 'lec_set_staff')) == n0)
    page.click('[data-act=bxSeg][data-v=""]')
    C('올린 세트로 돌아옴 · 결과 표', wait(page, "() => !!document.querySelector('.sxt:not(.bx-t)') && !!document.querySelector('[data-act=sxNew]')"))
    page.click('nav.tabs [data-act=tab][data-v=lec]')
    page.click('nav.tabs [data-act=tab][data-v=set]')
    C('다른 탭에 다녀와도 그대로', page.query_selector('[data-act=sxNew]'))
    # 보기
    page.click('[data-act=bxSeg][data-v=box]')
    page.click('[data-act=bxF][data-v="%s"]' % F1)
    page.click('[data-act=bxView][data-s="%s2"]' % B)
    C('보기: 문항 표 · 예문', wait(page, "() => document.querySelectorAll('#sd .bx-vt tbody tr').length === 10") and len(txt(page, '#sd .bx-ex')) == 2, txt(page, '#sd .bx-vt tbody tr')[:2])
    page.keyboard.press('Escape')
    C('Esc 로 닫고 누른 단추로 초점', not sdopen(page) and focus(page) == 'v:' + B + '2', focus(page))
    for i, kn in ((5, 2), (6, 2)):
        page.click('[data-act=bxF][data-v="%s"]' % F2)
        page.click('[data-act=bxView][data-s="%s%d"]' % (B, i))
        C('보기: 구문 · 문법 칸', wait(page, "n => document.querySelectorAll('#sd .bx-vt tbody tr').length === n", kn), txt(page, '#sd th'))
        page.click('#sd .x')


def t_post(page, tag):
    C = lambda n, c, d='': check(tag, n, c, d)
    goto(page)
    tab(page)
    pick(page, F1 + ' 18~24번', F1 + ' 29~35번')
    page.click('[data-act=bxUp]')
    C('반에 올리기 서랍', one(page, '#sd h2') == '반에 올리기' and one(page, '#sd .dh .mut') == '2세트 · 어휘 52개' and len(txt(page, '#sd .bx-sl li')) == 2, one(page, '#sd .dh .mut'))
    C('공개 = 오늘 · 첫 반 칩에 초점', one(page, '#sd-card dd') == '오늘' and page.evaluate("() => document.activeElement.getAttribute('data-act')") == 'bxCls', one(page, '#sd-card'))
    page.click('[data-act=bxPost]')
    C('반을 안 고르면 막음', one(page, '#sd-msg') == '볼 반을 골라 주세요' and not rpc(page, 'lec_box_post'))
    page.click('#sd [data-act=bxCls]:has-text("고1 A반")')
    C('일부만 올라간 반 안내 · 오류 글 지워짐', wait(page, "() => /이미 올라가 있는 세트는 빼고 올려요/.test(document.getElementById('sd-cls').textContent) && document.getElementById('sd-msg').textContent === ''"), one(page, '#sd-msg'))
    page.click('#sd [data-act=spOpen]')
    page.click('#sd [data-v="tn:x"]')
    page.fill('#bx-tn', '0')
    page.click('#sd [data-act=spOpen]')   # 접힌 채 눌러도 펴서 그 칸으로
    page.click('[data-act=bxPost]')
    C('시험 문항 수 검사', '1~300' in one(page, '#sd-msg') and focus(page) == 'bx-tn', one(page, '#sd-msg'))
    page.fill('#bx-tn', '20')
    page.click('#sd [data-act=bxCls]:has-text("고2 B반")')
    # 두 번 눌러도 한 번
    fail(page, 'lec_box_post', 'slow')
    page.evaluate("() => { var b = document.querySelector('[data-act=bxPost]'); b.click(); b.click(); }")
    quiet(page)
    page.keyboard.press('Escape')
    C('올리는 동안 닫기를 막음', sdopen(page) and toast(page, '올리는 중이에요'), ttext(page))
    page.evaluate("() => document.querySelector('.ni[data-act=tab][data-v=lec], nav.tabs [data-act=tab][data-v=lec]').click()")
    page.evaluate("() => document.querySelector('nav.tabs [data-act=tab][data-v=set]').click()")
    C('탭을 옮겨도 이어짐 · 공지 카드', wait(page, "() => !!document.getElementById('sd-nt')"))
    a = rpc(page, 'lec_box_post')
    C('부름 한 번 · 보낸 값', len(a) == 1 and len(a[0]['p_cls']) == 2 and a[0]['p_test_n'] == 20 and a[0]['p_ids'] == [B + '1', B + '2'], a)
    t = page.input_value('#sd-nt')
    C('공지 문구 = 세트마다 한 줄 · 할 일 한 번 · 주소', t.split('\n')[:4] == ['어휘 세트 2개가 히즈클래스에 올라왔어요.', '· %s 18~24번' % F1, '· %s 29~35번' % F1, '① 외우기 ② 시험 차례로 해 보세요.'] and t.count('외우기') == 1 and 'http' in t, t)
    C('공지 카드에 «다음 세트» 없음 · 복사에 초점', not page.query_selector('#sd [data-act=sxNext]') and focus(page) == 'ntCopy')
    page.click('#sd [data-act=ntCopy]')
    C('공지 문구 복사', wait(page, "() => navigator.clipboard.readText().then(function (x) { return x.indexOf('어휘 세트 2개') >= 0; })"))
    page.click('#sd .ntf [data-act=sdClose]')
    wait(page, "() => /고2 B반/.test((document.querySelector('#bx-r td.up') || {}).textContent || '')")   # 다시 읽은 목록이 온 뒤
    C('닫으면 보관함 그대로 · 고른 것 비움', one(page, '#bx-r h2') == F1 and not page.query_selector('.bx-n'))
    up = txt(page, '#bx-r td.up')
    C('올라가 있는 반이 바로 바뀜', '고2 B반' in up[0] and '고1 A반 · 고2 B반' in up[1] and up[2] == '–', up)
    C('올린 세트 수', page.evaluate("() => Promise.resolve(LecMock.staff.rpc('lec_set_list_staff', {})).then(function (r) { return (r.data || r).items.length; })") == 5)
    st = page.evaluate("() => { var d = Lec; return LecMock.staff.rpc('lec_set_list_staff', {}).then(function (r) { r = r.data || r; return r.items.map(function (x) { return [x.title, x.test_n, x.class_ids.length]; }); }); }")
    C('시험 문항 수는 문항이 더 많은 세트에만', st[0] == [F1 + ' 18~24번', 20, 1] and st[1] == [F1 + ' 29~35번', None, 2], st)
    # 다시 올리기: 모두 올라간 반은 꺼짐
    pick(page, F1 + ' 29~35번')
    page.click('[data-act=bxUp]')
    C('이미 모두 올라간 반은 꺼짐', page.locator('#sd [data-act=bxCls][disabled]').count() == 2 and '올라가 있음' in one(page, '#sd-cls'), one(page, '#sd-cls'))
    page.keyboard.press('Escape')
    page.uncheck('#bx-r tbody tr:nth-child(2) input')
    # 답을 못 받음 → 다시 누르면 한 공지로
    pick(page, F1 + ' 36~40번')
    page.click('[data-act=bxUp]')
    page.click('#sd [data-act=bxCls]:has-text("고1 A반")')
    page.click('#sd [data-act=spOpen]')
    page.click('#sd [data-v="on:x"]')
    page.fill('#bx-on', '2027-03-02')
    fail(page, 'lec_box_post', 'lost')
    page.keyboard.press('Control+Enter')
    C('답을 못 받음 = 알림', wait(page, "() => /올라갔는지 확인하지 못했어요/.test(document.getElementById('sd-msg').textContent)"), one(page, '#sd-msg'))
    page.click('[data-act=bxPost]')
    C('다시 누르면 겹치지 않고 공지 카드', wait(page, "() => !!document.getElementById('sd-nt')"))
    t = page.input_value('#sd-nt')
    C('한 세트 공지 · 앞날 공개', '어휘 세트(%s 36~40번)는' % F1 in t and '부터' in t, t)
    n = [r for r in rows(page) if r['id'] == B + '3'][0]
    C('서버에 한 세트만 생김', len(n['set_ids']) == 1, n['set_ids'])
    page.click('#sd .x')
    C('앞날이면 «… 공개»', wait(page, "() => /3\\.2 공개|03\\.02 공개/.test(document.querySelectorAll('#bx-r td.up')[2].textContent)"), txt(page, '#bx-r td.up'))
    # 답을 못 받은 채 목록이 다시 읽힘: 안 올라갔으면 그대로 · 올라갔으면 공지 카드로(다시 누를 반이 없어 막히던 곳)
    page.click('[data-act=bxF][data-v="%s"]' % F1)
    pick(page, F1 + ' 36~40번')
    page.click('[data-act=bxUp]')
    page.click('#sd [data-act=bxCls]:has-text("고2 B반")')
    n0 = len(rpc(page, 'lec_box_post'))
    fail(page, 'lec_box_post', 'net', 'lost')
    page.click('[data-act=bxPost]')
    wait(page, "() => /올라갔는지 확인하지 못했어요/.test(document.getElementById('sd-msg').textContent)")
    n1 = len(rpc(page, 'lec_box_list'))
    page.evaluate("() => document.querySelector('[data-act=reload]').click()")
    wait(page, "n => window.__rpc.filter(function (x) { return x.fn === 'lec_box_list'; }).length > n", n1)
    page.wait_for_timeout(400)
    C('못 간 올리기 + 목록 다시 읽음 = 서랍 · 고른 반 그대로', page.query_selector('#sd [data-act=bxPost]') and page.locator('#sd [data-act=bxCls].on').count() == 1 and '다시 누르면' in one(page, '#sd-msg'), one(page, '#sd-msg'))
    page.click('[data-act=bxPost]')
    wait(page, "() => !document.querySelector('[data-act=bxPost]').disabled && /올라갔는지 확인하지 못했어요/.test(document.getElementById('sd-msg').textContent)")
    tclear(page)
    page.evaluate("() => document.querySelector('[data-act=reload]').click()")
    C('올라간 것이 목록에서 확인되면 공지 카드로', wait(page, "() => !!document.getElementById('sd-nt')") and page.input_value('#sd-nt').startswith('어휘 세트(%s 36~40번)가 히즈클래스에 올라왔어요.' % F1) and one(page, '#sd-ntt') == '고2 B반 공지 문구', one(page, '#sd-ntt'))
    C('더 부르지 않음 · 한 세트만', len(rpc(page, 'lec_box_post')) == n0 + 2 and len([r for r in rows(page) if r['id'] == B + '3'][0]['set_ids']) == 2, len(rpc(page, 'lec_box_post')))
    page.click('#sd .x')
    # 구문만 = 시험 문항 수 칸 없음
    page.click('[data-act=bxF][data-v="%s"]' % F2)
    pick(page, '2과 본문 구문')
    page.click('[data-act=bxUp]')
    page.click('#sd [data-act=spOpen]')
    C('구문만 고르면 공개만(문항 · 통과 기준 · 답 시간 없음)', page.locator('#sd-card .sxc-g').count() == 1 and page.locator('#sd [data-v="on:0"]').count() == 1, one(page, '#sd-card'))
    # 다른 창에서 지운 세트
    page.click('#sd [data-act=bxCls]:has-text("고1 A반")')
    page.evaluate("id => LecMock.staff.rpc('lec_box_del', { p_ids: [id] })", B + '5')
    page.click('[data-act=bxPost]')
    C('다른 창에서 지운 세트 = 알림 · 목록 새로', wait(page, "() => /이미 지워진 세트/.test(document.getElementById('sd-msg').textContent) && document.querySelectorAll('#bx-r tbody tr').length === 2"), one(page, '#sd-msg'))
    page.click('#sd .x')
    # 닫은 뒤 늦게 온 답(20초 넘음 흉내)
    pick(page, '2과 문법')
    page.click('[data-act=bxUp]')
    page.click('#sd [data-act=bxCls]:has-text("고1 A반")')
    fail(page, 'lec_box_post', 'slow')
    page.evaluate("() => { var f = Date.prototype.getTime; document.querySelector('[data-act=bxPost]').click(); Date.prototype.getTime = function () { return f.call(this) + 30000; }; setTimeout(function () { Date.prototype.getTime = f; }, 700); }")
    page.wait_for_timeout(60)
    page.keyboard.press('Escape')
    C('20초가 넘으면 닫힘', not sdopen(page))
    C('늦게 온 답은 알림과 목록으로', toast(page, '세트 1개를 올렸어요') and wait(page, "() => /고1 A반/.test((document.querySelector('#bx-r tbody tr:last-child td.up') || {}).textContent)"), ttext(page))


def t_tidy(page, tag):
    C = lambda n, c, d='': check(tag, n, c, d)
    goto(page)
    tab(page)
    page.click('[data-act=bxRen]')
    C('이름 바꾸기 칸에 초점 · 지금 이름', focus(page) == 'bx-ren' and page.input_value('#bx-ren') == F1)
    page.fill('#bx-ren', F2)
    page.keyboard.press('Enter')
    C('이미 있는 폴더 이름은 막음', '이미 있는 폴더' in one(page, '#bx-m') and not rpc(page, 'lec_box_move'))
    page.fill('#bx-ren', '')
    page.click('[data-act=bxRenGo]')
    C('빈 이름은 막음', '폴더 이름을 적어' in one(page, '#bx-m'))
    page.keyboard.press('Escape')
    C('Esc = 그만두기 · 단추로 초점', not page.query_selector('#bx-ren') and focus(page) == 'ren', focus(page))
    page.click('[data-act=bxRen]')
    page.fill('#bx-ren', '고1 <b>11월</b>')
    page.keyboard.press('Enter')
    C('폴더 이름 바꿈(글자 그대로)', toast(page, '폴더 이름을 바꿨어요') and wait(page, "() => document.querySelector('#bx-r h2').textContent === '고1 <b>11월</b>'") and not page.query_selector('#bx-r h2 b, #bx-fl .t b'), txt(page, '#bx-fl .t'))
    # 옮기기
    pick(page, F1 + ' 29~35번', F1 + ' 36~40번')
    page.click('[data-act=bxMv]')
    C('옮길 폴더 목록에 지금 폴더는 없음', txt(page, '#bx-mv-s option') == [F2, '새 폴더 만들기'], txt(page, '#bx-mv-s option'))
    page.select_option('#bx-mv-s', '+')
    C('새 폴더 칸에 초점', focus(page) == 'bx-mv-n')
    page.click('[data-act=bxMvGo]')
    C('새 폴더 이름이 비면 막음', '폴더 이름을 적어' in one(page, '#bx-m'))
    page.fill('#bx-mv-n', '방학 특강')
    page.keyboard.press('Enter')
    C('새 폴더로 옮김 · 그 폴더가 열림', toast(page, '세트 2개를 «방학 특강» 폴더로 옮겼어요') and wait(page, "() => document.querySelector('#bx-r h2').textContent === '방학 특강' && document.querySelectorAll('#bx-r tbody tr').length === 2"), one(page, '#bx-r h2'))
    # 지우기
    pick(page, F1 + ' 36~40번')
    page.click('[data-act=bxDel]')
    q = one(page, '.bx-ft .sx-ask p')
    C('지우기 물음 · 그만두기에 초점', '보관함에서만 지워져요' in q and '학생 기록은 그대로' in q and focus(page) == 'no', q)
    page.click('[data-act=bxNo]')
    C('그만두면 그대로', len(rows(page)) == 6 and focus(page) == 'del', focus(page))
    page.click('[data-act=bxDel]')
    fail(page, 'lec_box_del', 'net')
    page.click('[data-act=bxDelGo]')
    C('지우기 실패 = 알림 · 그대로', wait(page, "() => { var e = document.getElementById('toast'); return / on /.test(' ' + e.className + ' '); }") and len(rows(page)) == 6, ttext(page))
    page.wait_for_timeout(200)
    page.evaluate("() => { var b = document.querySelector('[data-act=bxDelGo]'); b.click(); b.click(); }")
    C('지움', toast(page, '세트 1개를 보관함에서 지웠어요') and wait(page, "() => document.querySelectorAll('#bx-r tbody tr').length === 1") and len(rows(page)) == 5)
    page.click('[data-act=bxFdel]')
    page.click('[data-act=bxFdelGo]')
    C('폴더 지움 · 다른 폴더가 열림', toast(page, '«방학 특강» 폴더를') and wait(page, "() => document.querySelectorAll('#bx-fl .sx-it').length === 2"), txt(page, '#bx-fl .sx-it'))
    n = page.evaluate("() => LecMock.staff.rpc('lec_set_list_staff', {}).then(function (r) { return (r.data || r).items.length; })")
    C('반에 올린 세트는 그대로', n == 3, n)
    # 옮기기 중 같은 이름
    page.evaluate("f => LecMock.staff.rpc('lec_box_put', { p_folder: f, p_sets: [{ title: '2과 본문 단어', kind: 'voc', items: [{ n: '1', w: 'leaf', m: '잎' }] }] })", '고1 <b>11월</b>')
    page.click('[data-act=reload]')
    wait(page, "() => /보관함 5/.test(document.getElementById('bx-seg').textContent)")
    page.click('[data-act=bxF][data-v="%s"]' % F2)
    pick(page, '2과 본문 단어')
    page.click('[data-act=bxMv]')
    page.click('[data-act=bxMvGo]')
    C('옮길 폴더에 같은 이름 = 막음', wait(page, "() => /같은 이름의 세트가 있어요 «2과 본문 단어»/.test(document.getElementById('bx-m').textContent)"), one(page, '#bx-m'))


def t_excel(page, tag):
    C = lambda n, c, d='': check(tag, n, c, d)
    goto(page, '?demo=1&box=0')
    tab(page)
    C('빈 보관함 안내 · 도움말이 펼쳐짐', '아직 폴더가 없어요' in one(page, '#bx-fl') and len(txt(page, '#bx-r details[open] li')) == 6, one(page, '#bx-r'))
    C('엑셀 읽는 파일은 아직 안 읽음', page.evaluate("() => !window.LecXlsx"))
    w1 = words(12)
    w1[2][1] = '확인leafc1번'
    w1[4][2] = ''
    f1 = xf('겨울 단어.xlsx', cc(('1강 단어', w1), ('2강 <i>단어</i>', words(8, 'seed', '씨앗')), ('3강 단어', words(643, 'pine', '소나무'))))
    C('파일 읽음', upload(page, f1))
    C('폴더 이름 = 파일 이름 · 새 폴더 안내', page.input_value('.bx-x input') == '겨울 단어' and one(page, '.bx-x .bx-note') == '새 폴더를 만들어요', page.input_value('.bx-x input'))
    r = txt(page, '.bx-xb')
    C('세트 줄 다섯(셋으로 나뉨)', len(r) == 5 and '11개' in r[0] and '새 세트' in r[0], r)
    C('글자 그대로(태그 안 됨)', '2강 <i>단어</i>' in r[1] and not page.query_selector('.bx-xb i'), r[1])
    C('섞인 단어는 그 세트에만 알림', '확인해 볼 어휘 1개' in r[0] and '확인해' not in r[1], r[:2])
    no = txt(page, '.bx-no li')
    C('나눔 · 뺀 줄 · 확인할 단어 알림', any('643개라 셋으로 나눴어요' in x for x in no) and any('1줄은 뜻이 비어 빼요(엑셀 7번째 줄)' in x for x in no) and any('확인해 볼 어휘가 1개' in x for x in no), no)
    page.click('.bx-xb >> nth=0')
    C('세트를 누르면 단어가 보임 · 섞인 단어 표시', len(txt(page, '.bx-xw tbody tr')) == 11 and txt(page, '.bx-xw td.odd') == ['확인leafc1번'] and focus(page).startswith('xs:'), focus(page))
    page.click('.bx-xb >> nth=0')
    C('다시 누르면 접힘', not page.query_selector('.bx-xw'))
    C('합', one(page, '#sd-sum') == '세트 5 · 어휘 662개', one(page, '#sd-sum'))
    page.fill('.bx-x input', '')
    page.click('[data-act=bxPut]')
    C('폴더 이름이 비면 막음', '폴더 이름을 적어' in one(page, '#sd-msg'))
    page.fill('.bx-x input', '겨울 단어')
    # 넣기(느린 답 · 닫기 막음 · 두 번 누름)
    fail(page, 'lec_box_put', 'slow')
    page.evaluate("() => { var b = document.querySelector('[data-act=bxPut]'); b.click(); b.click(); }")
    quiet(page)
    C('넣는 중 글 · 칸 잠김', one(page, '#sd-sum') == '넣는 중 · 0 / 5' and page.is_disabled('[data-act=bxPut]'), one(page, '#sd-sum'))
    page.keyboard.press('Escape')
    C('넣는 동안 닫기 막음', sdopen(page) and toast(page, '보관함에 넣는 중이에요'))
    page.evaluate("() => document.querySelector('nav.tabs [data-act=tab][data-v=today]').click()")
    page.evaluate("() => document.querySelector('nav.tabs [data-act=tab][data-v=set]').click()")
    C('다 넣음 · 그 폴더가 열림', toast(page, '세트 5개를 «겨울 단어» 폴더에 넣었어요', 9000) and wait(page, "() => document.querySelector('#bx-r h2') && document.querySelector('#bx-r h2').textContent === '겨울 단어' && document.querySelectorAll('#bx-r tbody tr').length === 5"), ttext(page))
    d = rows(page)
    C('서버 자료: 개수 · 예문', sorted(x['n'] for x in d) == [8, 11, 214, 214, 215] and [x for x in d if x['n'] == 11][0]['ex'][0].startswith('We saw'), [x['n'] for x in d])
    C('보관함 차례 = 엑셀 차례', txt(page, '#bx-r td.nm b')[:3] == ['1강 단어', '2강 <i>단어</i>', txt(page, '#bx-r td.nm b')[2]] and '3강' in txt(page, '#bx-r td.nm b')[2], txt(page, '#bx-r td.nm b'))
    C('넣은 만큼만 부름(한 번)', len(rpc(page, 'lec_box_put')) == 1, len(rpc(page, 'lec_box_put')))
    # 같은 파일 다시
    C('같은 파일 다시 읽음', upload(page, f1))
    C('있는 세트 · 있는 폴더 안내', all('있는 세트' in x for x in txt(page, '.bx-xb')) and one(page, '.bx-x .bx-note') == '있는 폴더에 더해요 · 지금 5세트', one(page, '.bx-x .bx-note'))
    page.click('[data-act=bxPut]')
    C('바뀐 것이 없음', toast(page, '이미 모두 들어 있어요'), ttext(page))
    wait(page, "() => document.getElementById('sd').hidden")
    # 여러 묶음 중간에 끊김 → 이어서
    many = xf('봄 단어.xlsx', cc(*[('봄 %02d' % (i + 1), words(30, 'bud' + abc(i), '싹')) for i in range(70)]))
    upload(page, many)
    C('70세트 = 여덟만 보이고 «모두 보기»', len(txt(page, '.bx-xb')) == 8 and one(page, '.bx-more').startswith('그 밖 62세트'), one(page, '.bx-more'))
    page.click('[data-act=bxxMore]')
    C('모두 보기', len(txt(page, '.bx-xb')) == 70)
    fail(page, 'lec_box_put', '', 'net')
    page.click('[data-act=bxPut]')
    ok = wait(page, "() => /다시 누르면 이어서 넣어요/.test(document.getElementById('sd-msg').textContent)")
    m = one(page, '#sd-msg')
    C('중간에 끊김 = 넣은 수 · 이어서', ok and re.search(r'\d+세트는 넣었어요', m) and len(rows(page)) > 5 and len(rows(page)) < 75, m)
    page.click('[data-act=bxPut]')
    C('이어서 다 넣음 · 겹침 없음', toast(page, '세트 70개를 «봄 단어» 폴더에 넣었어요') and len(rows(page)) == 75, ttext(page))
    wait(page, "() => document.querySelectorAll('#bx-r tbody tr').length === 70")
    page.click('#bx-all')
    page.click('[data-act=bxUp]')
    C('40세트를 넘기면 알림', toast(page, '한 번에 40세트까지') and not sdopen(page), ttext(page))
    page.click('#bx-all')
    # 답을 잃음
    upload(page, xf('여름 단어.xlsx', cc(('여름 1', words(5, 'sun', '해')))))
    fail(page, 'lec_box_put', {'ok': False, 'err': 'error'}, 'lost')
    page.click('[data-act=bxPut]')
    C('서버 오류는 인터넷 탓으로 말하지 않음', wait(page, "() => /^서버 답을 받지 못했어요 · 다시 누르면 겹치지 않게 넣어요/.test(document.getElementById('sd-msg').textContent)"), one(page, '#sd-msg'))
    page.click('[data-act=bxPut]')
    wait(page, "() => /인터넷 연결을/.test(document.getElementById('sd-msg').textContent)")
    C('답을 못 받음 = 겹치지 않게 다시', wait(page, "() => /다시 누르면 겹치지 않게 넣어요/.test(document.getElementById('sd-msg').textContent)"), one(page, '#sd-msg'))
    page.click('[data-act=bxPut]')
    C('다시 눌러도 한 세트', toast(page, '이미 모두 들어 있어요') and len(rows(page)) == 76, ttext(page))
    # 두 파일 겹침 · 잘못된 파일 · 빼기
    wait(page, "() => document.getElementById('sd').hidden")
    upload(page, xf('가.xlsx', cc(('같은 이름', words(4)))), xf('나.xlsx', cc(('같은 이름', words(6)))), xf('글.xlsx', b'hello'), xf('옛.xls', ole('Workbook')), xf('빈.xlsx', book([['가나다', '라마바']])))
    wait(page, "() => document.querySelectorAll('.bx-x').length === 5 && !document.querySelector('.bx-rd')")
    er = txt(page, '.bx-x .sx-ngl')
    C('못 읽은 파일마다 까닭', len(er) == 3 and any('옛 엑셀' in x for x in er) and any('어휘를 찾지 못했어요' in x for x in er), er)
    C('폴더가 다르면 같은 이름도 됨 · 합', one(page, '#sd-sum') == '세트 2 · 어휘 10개', one(page, '#sd-sum'))
    page.fill('.bx-x input >> nth=1', '가')
    page.click('[data-act=bxPut]')
    C('같은 폴더에 같은 이름이 둘 = 막음', '두 파일에 같은 이름' in one(page, '#sd-msg') and len(rows(page)) == 76, one(page, '#sd-msg'))
    page.click('.bx-x:nth-of-type(2) [data-act=bxxDrop]')
    C('파일 빼기', len(txt(page, '.bx-x')) == 4 and one(page, '#sd-msg') == '')
    page.keyboard.press('Control+Enter')
    C('Ctrl+Enter 로 넣음', toast(page, '세트 1개를 «가» 폴더에 넣었어요') and len(rows(page)) == 77, ttext(page))
    # 내용이 바뀐 세트
    wait(page, "() => document.getElementById('sd').hidden")
    upload(page, xf('가.xlsx', cc(('같은 이름', words(5)), ('새것', words(3)))))
    page.click('[data-act=bxPut]')
    C('바뀐 것 수를 알림', toast(page, '내용이 바뀐 것 1'), ttext(page))
    # 끌어다 놓기(보관함 화면 어디에나)
    wait(page, "() => document.getElementById('sd').hidden")
    dt = page.evaluate_handle("a => { var d = new DataTransfer(); d.items.add(new File([new Uint8Array(a)], '끌기.xlsx')); return d; }", list(cc(('끌어온 세트', words(4)))))
    page.dispatch_event('#bx-r', 'dragover', {'dataTransfer': dt})
    page.dispatch_event('#bx-r', 'drop', {'dataTransfer': dt})
    C('끌어다 놓으면 엑셀 넣기 서랍(새 강의 아님)', wait(page, "() => document.querySelectorAll('#sd .bx-xb').length === 1 && !document.querySelector('#ed:not([hidden]) #ed-yt')"), txt(page, '#sd .bx-xb'))
    page.click('#sd .x')
    C('닫으면 «엑셀 넣기»로 초점', focus(page) == 'xl', focus(page))
    # 표(클래스카드 꼴이 아님)
    upload(page, xf('표.xlsx', book([['단어', '뜻']] + [[x[1], x[2]] for x in words(6)])))
    C('그 밖의 표도 읽음', len(txt(page, '.bx-xb')) == 1 and '6개' in txt(page, '.bx-xb')[0], txt(page, '.bx-xb'))
    page.click('[data-act=bxPut]')
    C('표 넣음', toast(page, '«표» 폴더에 넣었어요'), ttext(page))
    wait(page, "() => document.getElementById('sd').hidden")
    w2 = words(60)
    w2[47][1] = '깨진leaf1'
    upload(page, xf('깨짐.xlsx', cc(('긴 세트', w2), ('멀쩡한 세트', words(60, 'seed', '씨앗')))))
    page.click('.bx-xb >> nth=0')
    see = "() => { var w = document.querySelector('.bx-xw'), o = w && w.querySelector('td.odd'), a, b; if (!o) return null; a = w.getBoundingClientRect(); b = o.getBoundingClientRect(); return [Math.round(b.top - a.top), Math.round(a.bottom - b.bottom), w.scrollTop > 0]; }"
    v = page.evaluate(see)
    C('펼치면 첫 «확인해 볼 어휘»가 바로 보임', v and v[0] >= 0 and v[1] >= 0 and v[2], v)
    page.click('.bx-xb >> nth=0')
    page.click('.bx-xb >> nth=1')
    C('섞인 단어가 없는 세트는 맨 위부터', page.evaluate("() => { var w = document.querySelector('.bx-xw'); return !!w && w.scrollTop === 0; }"))
    page.keyboard.press('Escape')


def t_lib(page, tag):
    C = lambda n, c, d='': check(tag, n, c, d)
    page.route('**/class-xlsx.js*', lambda r: r.abort())
    goto(page)
    tab(page)
    f = xf('가.xlsx', cc(('하나', words(4))))
    upload(page, f)
    C('읽는 파일을 못 받음 = 안내', '엑셀 읽기를 준비하지 못했어요' in (one(page, '.bx-x .sx-ngl') or ''), one(page, '.bx-x'))
    page.unroute('**/class-xlsx.js*')
    upload(page, f)
    C('다시 넣으면 읽힘', wait(page, "() => document.querySelectorAll('.bx-xb').length === 1") and len(txt(page, '.bx-x')) == 1, txt(page, '.bx-x'))


def t_exk(page, tag):
    """문항만 고칠 때 예문 이어 붙이기(서버 lec__box_exkeep 와 같은 세 단계)"""
    goto(page)
    r = page.evaluate("""async (id) => {
      var R = LecMock.staff.rpc, g = async () => (await R('lec_box_get', { p_id: id })), o, it;
      function un(x) { return x && x.data !== undefined ? x.data : x; }
      o = un(await g()).set; it = o.items.map(function (e) { return { n: e.n, w: e.w, m: e.m }; });
      it[0].w = 'Harvst'; it[2].w = 'mature'; it.reverse();
      await R('lec_box_put', { p_folder: null, p_sets: [{ id: id, items: it }] });
      return { a: o.ex, b: un(await g()).set.ex };
    }""", B + '2')
    check(tag, '철자만 고친 줄은 예문이 남고 다른 단어로 바꾼 줄은 비움', r['b'] and r['b'][-1] == r['a'][0] and r['a'][0] and r['a'][2] and not any(r['b'][:-1]), r)


def t_put(page, tag):
    C = lambda n, c, d='': check(tag, n, c, d)
    goto(page)
    tab(page)
    page.click('[data-act=bxNew]')
    C('보관함용 새 세트 서랍', one(page, '#sd h2') == '보관함에 새 세트' and not page.query_selector('#sd-on, #sd-cls, #sd .sx-pvl') and focus(page) == 'sd-txt')
    C('폴더 처음 값 = 연 폴더', page.eval_on_selector('#bx-put-s', 'e => e.value') == 'f:' + F1)
    page.click('[data-act=sxSave]')
    C('빈 글 막음', '붙여 넣어 주세요' in one(page, '#sd-msg'))
    page.fill('#sd-txt', 'fog\t안개\ndew\t이슬\nmist\t엷은 안개')
    C('종류 알아봄 · 합', one(page, '#sd-sum') == '어휘 3개로 읽었어요', one(page, '#sd-sum'))
    page.click('[data-act=sxSave]')
    C('이름 막음', '이름을 적어' in one(page, '#sd-msg') and focus(page) == 'sd-title')
    page.fill('#sd-title', '날씨 단어')
    page.keyboard.press('Escape')
    C('저장 없이 닫음 · 단추로 초점', not sdopen(page) and focus(page) == 'new', focus(page))
    page.click('[data-act=bxSeg][data-v=""]')
    page.click('[data-act=sxNew]')
    C('올린 세트의 «새 세트»에는 안 섞임', page.input_value('#sd-txt') == '' and page.query_selector('#sd-card') and page.query_selector('#sd .sx-pvl'))
    page.fill('#sd-txt', 'rain\t비')
    page.keyboard.press('Escape')
    page.click('[data-act=bxSeg][data-v=box]')
    page.click('[data-act=bxNew]')
    C('쓰던 글이 그대로', page.input_value('#sd-title') == '날씨 단어' and page.input_value('#sd-txt').startswith('fog'), page.input_value('#sd-txt'))
    page.select_option('#bx-put-s', '+')
    page.keyboard.type('날씨')
    page.keyboard.press('Control+Enter')
    C('새 폴더에 저장', toast(page, '«날씨» 폴더에 저장했어요') and wait(page, "() => document.querySelector('#bx-r h2').textContent === '날씨'"), ttext(page))
    page.click('[data-act=bxSeg][data-v=""]')
    page.click('[data-act=sxNew]')
    C('올린 세트의 쓰던 글도 그대로', page.input_value('#sd-txt') == 'rain\t비')
    page.keyboard.press('Escape')
    page.click('[data-act=bxSeg][data-v=box]')
    # 같은 이름
    page.click('[data-act=bxNew]')
    C('저장한 뒤에는 빈 칸', page.input_value('#sd-txt') == '')
    page.fill('#sd-txt', 'fog\t안개\nhail\t우박')
    page.fill('#sd-title', '날씨 단어')
    page.click('[data-act=sxSave]')
    C('같은 이름 = 한 번 묻고 막음', '같은 이름의 세트가 있어요' in one(page, '#sd-msg') and len(rpc(page, 'lec_box_put')) == 1, one(page, '#sd-msg'))
    tclear(page)
    page.click('[data-act=sxSave]')
    C('다시 누르면 바꿈', toast(page, '저장했어요') and [r['n'] for r in rows(page) if r['title'] == '날씨 단어'] == [2])
    # 고치기
    wait(page, "() => document.getElementById('sd').hidden")
    page.click('[data-act=bxF][data-v="%s"]' % F1)
    page.click('[data-act=bxView][data-s="%s2"]' % B)
    page.click('#sd [data-act=bxEdit]')
    C('고치기: 글 · 이름 · 폴더가 채워짐', wait(page, "() => { var e = document.getElementById('sd-txt'); return !!e && e.value.indexOf('harvest') > 0 && document.querySelectorAll('#sd .sx-pv tbody tr').length === 10; }") and page.input_value('#sd-title') == F1 + ' 29~35번' and '그대로예요' in one(page, '#sd .dh .mut'), one(page, '#sd .dh'))
    v = page.input_value('#sd-txt').split('\n')
    page.click('#sd-txb')   # SP1 표 → 붙여 넣는 칸
    page.fill('#sd-txt', '\n'.join(v[:-1]))
    fail(page, 'lec_box_put', 'lost')
    page.click('[data-act=sxSave]')
    C('답을 못 받음 = 알림 · 칸이 다시 열림', wait(page, "() => /저장됐는지 확인하지 못했어요/.test(document.getElementById('sd-msg').textContent) && !document.getElementById('sd-txt').readOnly"), one(page, '#sd-msg'))
    page.click('[data-act=sxSave]')
    r = None
    C('고침 · 예문은 이어짐', toast(page, '고쳤어요') and [(r['n'], bool(r['ex'])) for r in rows(page) if r['id'] == B + '2'] == [(9, True)], [r for r in rows(page) if r['id'] == B + '2'])
    C('아무 반에도 안 올린 세트를 고침 = «고쳤어요»만', ttext(page) == '고쳤어요', ttext(page))
    C('보기 단추로 초점', wait(page, "id => document.activeElement.getAttribute('data-bf') === 'v:' + id", B + '2'), focus(page))
    page.click('[data-act=bxView][data-s="%s1"]' % B)
    page.click('#sd [data-act=bxEdit]')
    wait(page, "() => { var e = document.getElementById('sd-txt'); return !!e && e.value.length > 5; }")
    tclear(page)
    page.click('[data-act=sxSave]')
    C('올라가 있는 세트를 고침 = «그대로예요»까지', toast(page, '고쳤어요') and '이미 올린 반의 세트는 그대로예요' in ttext(page), ttext(page))
    wait(page, "() => document.getElementById('sd').hidden")
    # 구문 고치기 왕복
    page.click('[data-act=bxF][data-v="%s"]' % F2)
    page.click('[data-act=bxView][data-s="%s5"]' % B)
    page.click('#sd [data-act=bxEdit]')
    wait(page, "() => { var e = document.getElementById('sd-txt'); return !!e && e.value.length > 5; }")
    b0 = [r for r in rows(page) if r['id'] == B + '5'][0]['items']
    page.click('[data-act=sxSave]')
    wait(page, "() => document.getElementById('sd').hidden")
    C('구문을 그대로 저장하면 그대로', [r for r in rows(page) if r['id'] == B + '5'][0]['items'] == b0)
    # 301개 = 나눔
    page.click('[data-act=bxNew]')
    page.fill('#sd-txt', '\n'.join('%s\t%s' % (x[1], x[2]) for x in words(350)))
    page.fill('#sd-title', '긴 세트')
    page.click('[data-act=sxSave]')
    C('350개 = 두 세트로', toast(page, '2세트로 나눠') and sorted(r['n'] for r in rows(page) if r['title'].startswith('긴 세트')) == [50, 300], ttext(page))


def t_from(page, tag):
    C = lambda n, c, d='': check(tag, n, c, d)
    goto(page)
    tab(page, False)
    wait(page, "() => /보관함/.test((document.getElementById('bx-seg') || {}).textContent || '')"); page.wait_for_timeout(600)
    page.click('[data-act=sxSel][data-s="%s"]' % SV)
    page.click('[data-act=bxFrom]')
    C('이미 이어진 세트 = 알림', toast(page, '이미 «%s» 폴더에 있어요' % F1) and not page.query_selector('#bx-from-s'), ttext(page))
    page.click('[data-act=sxSel][data-s="%s"]' % SR)
    page.click('[data-act=bxFrom]')
    C('폴더 고르기 상자 · 초점', focus(page) == 'bx-from-s', focus(page))
    page.click('[data-act=reload]')
    page.wait_for_timeout(600)
    C('다시 읽어도 상자가 그대로', page.query_selector('#bx-from-s'))
    page.keyboard.press('Escape')
    C('Esc = 그만두기', not page.query_selector('#bx-from-s') and focus(page) == 'from', focus(page))
    page.click('[data-act=bxFrom]')
    page.select_option('#bx-from-s', '+')
    page.keyboard.type('분사 모음')
    fail(page, 'lec_box_from', 'lost')
    page.keyboard.press('Enter')
    C('답을 못 받음 = 알림', toast(page, '담았는지 확인하지 못했어요'), ttext(page))
    tclear(page)
    page.click('[data-act=bxFromGo]')
    C('다시 눌러도 한 번만', toast(page, '이미 «분사 모음» 폴더에 있어요') and len(rows(page)) == 7, ttext(page))
    page.click('[data-act=bxSeg][data-v=box]')
    page.click('[data-act=bxF][data-v="분사 모음"]')
    C('담은 세트 = 올라가 있는 반까지', '고1 A반' in one(page, '#bx-r td.up'), one(page, '#bx-r tbody'))
    page.click('[data-act=bxSeg][data-v=""]')
    page.click('[data-act=sxSel][data-s="5e710000-0000-4000-8000-000000000002"]')
    page.click('[data-act=bxFrom]')
    page.click('[data-act=bxFromGo]')
    C('있는 폴더에 담기', toast(page, '폴더에 담았어요') and len(rows(page)) == 8, ttext(page))


def t_edge(page, tag):
    C = lambda n, c, d='': check(tag, n, c, d)
    goto(page, '?demo=1&nobox=1')
    page.click('nav.tabs [data-act=tab][data-v=set]')
    page.wait_for_timeout(500)
    C('함수 없는 서버: «올린 세트» 그대로 · 담기 단추 없음', page.query_selector('[data-act=sxNew]') and not page.query_selector('[data-act=bxFrom]') and txt(page, '#bx-seg .vsg') == ['반', '보관함'], txt(page, '#bx-seg .vsg'))
    page.click('[data-act=bxSeg][data-v=box]')
    C('보관함 = SQL 안내 한 줄', '서버 준비(SQL)를 먼저' in one(page, '#main') and not page.query_selector('[data-act=bxXl]'))
    n = len(rpc(page, 'lec_box_list'))
    page.click('[data-act=reload]')
    page.wait_for_timeout(600)
    C('다시 부르지 않음', len(rpc(page, 'lec_box_list')) == n, n)
    goto(page, '?demo=1&noset=1')
    page.click('nav.tabs [data-act=tab][data-v=set]')
    page.wait_for_timeout(400)
    C('세트 SQL 도 없으면 옛 안내 그대로', not page.query_selector('#bx-seg') and '세트를 쓰려면 서버 준비' in one(page, '#main'))
    for who in ('joey', 'dana'):
        goto(page, '?demo=1&as=' + who)
        page.wait_for_timeout(300)
        C('다른 선생님(%s) = 부름 0' % who, not rpc(page, 'lec_box_list') and page.evaluate("[...document.querySelectorAll('nav.tabs [data-v=set]')].map((e) => e.textContent.trim()).join()") in ('', '듣기'))   # §8-324: 다른 선생님의 그 자리 = «듣기»만(보관함 · 세트 없음)
    # 보관함 답이 끝내 안 옴
    goto(page)
    tab(page, False)
    page.click('[data-act=sxSel][data-s="%s"]' % SV)
    wait(page, "() => !!document.querySelector('[data-act=sxHide][data-v=\"1\"]')")
    page.evaluate("() => { window.__fail = { lec_box_list: ['hang', 'hang', 'hang'] }; }")
    page.click('[data-act=sxHide][data-v="1"]')
    C('보관함 답이 안 와도 올린 세트 목록은 바로 바뀜', wait(page, "() => !!document.querySelector('[data-act=sxHide][data-v=\"0\"]')", ms=4000))
    # 목록을 못 받음
    goto(page)
    fail(page, 'lec_box_list', 'net')
    page.evaluate("() => { window.__fail = { lec_box_list: ['net', 'net'] }; }")
    page.click('nav.tabs [data-act=tab][data-v=set]')
    page.click('[data-act=reload]')
    page.wait_for_timeout(600)
    page.click('[data-act=bxSeg][data-v=box]')
    C('한 번 못 받아도 앞서 받은 목록 그대로', len(txt(page, '#bx-fl .sx-it')) == 2)


def t_keys(page, tag):
    """마우스 없이: 보관함 → 폴더 → 고르기 → 올리기 → 반 → 저장 → 공지 복사"""
    C = lambda n, c, d='': check(tag, n, c, d)
    goto(page)
    page.focus('nav.tabs [data-act=tab][data-v=set]')
    page.keyboard.press('Enter')
    wait(page, "() => /보관함/.test((document.getElementById('bx-seg') || {}).textContent || '')"); page.wait_for_timeout(600)

    def to(js, n=60):
        for _ in range(n):
            if page.evaluate("() => { var a = document.activeElement; return !!a && (" + js + "); }"):
                return True
            page.keyboard.press('Tab')
        return False
    C('Tab 으로 «보관함»', to("a.getAttribute('data-bf') === 'seg:box'"))
    page.keyboard.press('Enter')
    C('누른 뒤 초점이 그 자리', focus(page) == 'seg:box', focus(page))
    C('폴더로', to("a.getAttribute('data-bf') === 'f:%s'" % F2))
    page.keyboard.press('Enter')
    C('폴더 초점 그대로', focus(page) == 'f:' + F2 and one(page, '#bx-r h2') == F2, focus(page))
    C('첫 세트로', to("/^p:/.test(a.getAttribute('data-bf') || '')"))
    page.keyboard.press('Space')
    C('Space 로 고름', one(page, '.bx-n') == '1세트 · 어휘 9개', one(page, '.bx-n'))
    C('«반에 올리기»로', to("a.getAttribute('data-act') === 'bxUp'"))
    page.keyboard.press('Enter')
    page.keyboard.press('Enter')
    C('반 고름 · 초점 그대로', wait(page, "() => document.querySelectorAll('#sd .chip.on').length === 1 && document.activeElement.getAttribute('data-act') === 'bxCls'"))
    page.keyboard.press('Control+Enter')
    C('올림 · 복사 단추', wait(page, "() => document.activeElement.getAttribute('data-act') === 'ntCopy'"))
    page.keyboard.press('Enter')
    C('복사됨', wait(page, "() => navigator.clipboard.readText().then(function (x) { return x.indexOf('2과 본문 단어') >= 0; })"))
    page.keyboard.press('Escape')
    C('닫고 보관함으로', not sdopen(page) and focus(page) == 'xl', focus(page))
    # 다시 읽기가 서랍을 건드리지 않음
    page.click('[data-act=bxNew]')
    page.fill('#sd-txt', 'fog\t안개')
    page.evaluate("() => { document.querySelector('[data-act=reload]').click(); }")
    page.wait_for_timeout(600)
    C('다시 읽어도 쓰던 서랍 그대로', page.input_value('#sd-txt') == 'fog\t안개')


OVER = r"""(sel) => {
  var out = [], vw = document.documentElement.clientWidth;
  if (document.documentElement.scrollWidth > vw + 1) out.push('쪽 넘침 ' + document.documentElement.scrollWidth);
  document.querySelectorAll(sel).forEach(function (r) {
    r.querySelectorAll('*').forEach(function (e) {
      var b = e.getBoundingClientRect(), s = getComputedStyle(e);
      if (!b.width || !b.height || s.visibility === 'hidden' || e.className === 'sr' || (e.closest && e.closest('.sr'))) return;
      if (b.right > vw + 1 || b.left < -1) out.push('밖 ' + e.tagName + '.' + e.className + ' ' + Math.round(b.left) + '~' + Math.round(b.right));
      if (/^(BUTTON|H2|LABEL|SPAN|B|P|TD|LI|SUMMARY)$/.test(e.tagName) && s.overflow !== 'visible' && e.scrollWidth > e.clientWidth + 1 && e.clientWidth) out.push('잘림 ' + e.tagName + '.' + e.className + ' ' + e.textContent.slice(0, 20));
    });
  });
  return out.slice(0, 8);
}"""


def t_layout(page, tag, w=0, shots=False):
    def C(n, c, d=''):
        return check(tag, n, c, d)

    def sh(n):
        quiet(page)
        if shots:
            page.screenshot(path=os.path.join(SHOTS, '%d_%s.png' % (w, n)))

    def look(n, sel='#main', shot=None):
        quiet(page)
        o = page.evaluate(OVER, sel)
        C(n + ' 넘침 · 잘림 0', not o, o)
        if shot:
            sh(shot)
    goto(page, '?demo=1&box=0')
    tab(page)
    look('빈 보관함', shot='01_빈보관함')
    goto(page)
    page.evaluate("""() => LecMock.staff.rpc('lec_box_put', { p_folder: '2027 겨울방학 특강 교재 단어 모음 1권부터 3권까지 아주 긴 폴더 이름', p_sets: [
      { title: '아주 긴 세트 이름이 들어가도 줄이 바뀌어 다 보이는지 보는 세트 1강부터 12강까지', kind: 'voc', items: [{ n: '1', w: 'leaf', m: '잎' }] }] })""")
    tab(page)
    look('폴더 연 화면', shot='02_폴더')
    page.click('[data-act=bxF] >> nth=0')
    look('긴 이름 폴더')
    page.click('[data-act=bxF][data-v="%s"]' % F1)
    if w <= 860:
        r = page.evaluate("() => { var l = document.querySelector('.bx-t thead th.ck label').getBoundingClientRect(); return [l.right - 12, (l.top + l.bottom) / 2, l.width, l.height]; }")
        page.mouse.click(r[0], r[1])
        C('«모두 고르기» 글을 눌러도 켜짐', page.is_checked('#bx-all') and page.locator('#bx-r tbody input:checked').count() == 3 and r[2] > 80 and r[3] >= 32, r)
        r = page.evaluate("() => { var l = document.querySelector('.bx-t thead th.ck label').getBoundingClientRect(); return [l.right - 12, (l.top + l.bottom) / 2]; }")
        page.mouse.click(r[0], r[1])
        C('다시 누르면 모두 꺼짐', page.locator('#bx-r tbody input:checked').count() == 0)
    pick(page, F1 + ' 18~24번', F1 + ' 29~35번')
    if w <= 1100:
        page.eval_on_selector('.bx-ft', 'e => e.scrollIntoView({ block: "end" })')
    look('고른 뒤', shot='03_고른뒤')
    page.click('[data-act=bxMv]')
    look('옮기기 물음', shot='03b_옮기기')
    page.click('[data-act=bxDel]')
    look('지우기 물음')
    page.click('[data-act=bxNo]')
    page.click('[data-act=bxUp]')
    page.click('#sd [data-act=bxCls] >> nth=0')
    look('반에 올리기', '#sd', '04_반에올리기')
    page.click('[data-act=bxPost]')
    wait(page, "() => !!document.getElementById('sd-nt')")
    look('공지 카드', '#sd', '05_공지카드')
    page.click('#sd .x')
    w1 = words(12)
    w1[2][1] = '확인leafc1번'
    w1[4][2] = ''
    upload(page, xf('겨울 단어.xlsx', cc(('1강 단어', w1), ('2강 단어', words(8, 'seed', '씨앗')), ('3강 단어', words(643, 'pine', '소나무')))), xf('글.xlsx', b'hello'))
    page.click('.bx-xb >> nth=0')
    look('엑셀 미리 보기', '#sd', '06_엑셀미리보기')
    fail(page, 'lec_box_put', 'slow')
    page.click('[data-act=bxPut]')
    look('넣는 중', '#sd', '07_넣는중')
    wait(page, "() => document.getElementById('sd').hidden")
    page.click('[data-act=bxF][data-v="%s"]' % F1)
    page.click('[data-act=bxView][data-s="%s2"]' % B)
    wait(page, "() => !!document.querySelector('#sd .bx-vt')")
    look('보기', '#sd', '08_보기')
    page.click('#sd .x')
    for i in (5, 6):
        page.click('[data-act=bxF][data-v="%s"]' % F2)
        page.click('[data-act=bxView][data-s="%s%d"]' % (B, i))
        wait(page, "() => !!document.querySelector('#sd .bx-vt')")
        look('보기 ' + ('구문' if i == 5 else '문법'), '#sd', '08_보기_%d' % i)
        page.click('#sd .x')
    page.click('[data-act=bxNew]')
    page.fill('#sd-txt', 'fog\t안개\ndew\t이슬')
    page.select_option('#bx-put-s', '+')
    look('보관함용 붙여 넣기', '#sd', '09_붙여넣기')
    page.click('#sd .x')
    page.click('[data-act=bxSeg][data-v=""]')
    page.click('[data-act=sxSel][data-s="%s"]' % SR)
    wait(page, "() => !!document.querySelector('.sxt')")
    if w <= 1100:
        page.eval_on_selector('[data-act=bxFrom]', 'e => e.scrollIntoView({ block: "center" })')
    page.click('[data-act=bxFrom]')
    look('보관함에 담기', shot='10_보관함에담기')
    # 이름이 긴 세트 다섯을 한 번에 → 공지 문구 하나
    page.evaluate("""() => LecMock.staff.rpc('lec_box_put', { p_folder: '겨울 특강', p_sets: [1, 2, 3, 4, 5].map(function (i) {
      return { title: '겨울방학 특강 교재 ' + i + '과 본문 단어와 숙어 모음(예습용)', kind: 'voc', items: [{ n: '1', w: 'leaf', m: '잎' }, { n: '2', w: 'seed', m: '씨앗' }] }; }) })""")
    goto(page, reset=False)
    tab(page)
    page.click('[data-act=bxF][data-v="겨울 특강"]')
    page.click('[data-chg=bxAll]' if page.query_selector('[data-chg=bxAll]') else '.bx-t thead input')
    page.click('[data-act=bxUp]')
    page.click('#sd [data-act=bxCls] >> nth=0')
    look('다섯 세트 반에 올리기', '#sd', '11_다섯세트_올리기')
    page.click('[data-act=bxPost]')
    wait(page, "() => !!document.getElementById('sd-nt')")
    look('다섯 세트 공지 카드', '#sd', '12_다섯세트_공지카드')
    t = page.input_value('#sd-nt')
    C('공지 문구에 다섯 이름이 한 줄씩', t.split('\n')[0] == '어휘 세트 5개가 히즈클래스에 올라왔어요.' and all(t.split('\n')[i] == '· 겨울방학 특강 교재 %d과 본문 단어와 숙어 모음(예습용)' % i for i in range(1, 6)), t)
    page.click('#sd .x')
    page.click('[data-act=bxXl]')
    C('끌어다 놓기 글은 넓은 화면만', ('끌어다' in page.inner_text('#sd .bx-dz')) == (w > 760) and ('골라 주세요' in page.inner_text('#sd .bx-dz')) == (w <= 760), page.inner_text('#sd .bx-dz'))
    look('엑셀 넣기 첫 화면', '#sd', '13_엑셀넣기')


def t_head(page, tag):
    """함께 고친 흠: 첫 줄이 «영어 | 뜻»"""
    C = lambda n, c, d='': check(tag, n, c, d)
    goto(page)
    tab(page, False)
    page.click('[data-act=sxNew]')
    v = 'fog\t안개\ndew\t이슬\nmorning mist\t아침 안개'
    s = 'The fog came in last night.\t간밤에 안개가 끼었다.\nWe saw dew on the grass.\t풀 위의 이슬을 보았다.'
    for h, body, k in (('영어\t뜻', v, '어휘 3개'), ('번호\t영어\t뜻', '\n'.join('%d\t%s' % (i + 1, x) for i, x in enumerate(v.split('\n'))), '어휘 3개'),
                       ('단어\t뜻', v, '어휘 3개'), ('영어\t해석', s, '구문 2문장'), ('영어\t우리말', s, '구문 2문장'), ('영어\t뜻', s, '구문 2문장'), ('문장\t해석', s, '구문 2문장')):
        page.fill('#sd-txt', h + '\n' + body)
        C('첫 줄 «%s» → %s' % (h.replace('\t', ' | '), k), one(page, '#sd-sum') == k + ('로' if k.startswith('어휘') else '으로') + ' 읽었어요' and not page.query_selector('#sd-an .sx-ngl'), [one(page, '#sd-sum'), one(page, '#sd-an .sx-ws')])


NO_OUT = ['--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1', '--proxy-server=http://127.0.0.1:9', '--proxy-bypass-list=127.0.0.1']


def run(browser, tag, vw, vh, parts, shots=False):
    ctx = browser.new_context(viewport={'width': vw, 'height': vh}, locale='ko-KR', timezone_id='Asia/Seoul', permissions=['clipboard-read', 'clipboard-write'])
    outside, errs, dialogs = [], [], []
    try:
        ctx.add_init_script("try { if (!localStorage.getItem('hc-set-cls')) localStorage.setItem('hc-set-cls', '*'); } catch (e) {}")   # FD1 «모든 세트»에서 시작
        ctx.add_init_script(SPY)
        ctx.on('request', lambda r: outside.append(r.url) if not re.match(re.escape(ORIGIN) + r'/|about:|data:|blob:|https://i\.ytimg\.com/', r.url) else None)
        for name, fn in parts:
            page = ctx.new_page()
            page.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'i.ytimg.com' not in str(m.location) and not (name == 'lib' and 'xlsx' in str(m.location)) else None)
            page.on('pageerror', lambda e: errs.append('pageerror ' + str(e)))
            page.on('dialog', lambda d: (dialogs.append(d.type), d.dismiss()))
            try:
                if name == 'layout':
                    fn(page, tag + ' ' + name, vw, shots)
                else:
                    fn(page, tag + ' ' + name)
            except Exception:
                tb = traceback.format_exc()
                check(tag, name + ' 묶음이 끝까지 돎', False, tb[-700:])
            page.close()
        check(tag, '콘솔 오류 0', not errs, errs[:6])
        check(tag, '바깥 요청 0', not outside, outside[:4])
        check(tag, 'confirm · alert 0', not dialogs, dialogs)
    finally:
        ctx.close()


def main():
    t0 = time.time()
    parts = [('box', t_box), ('post', t_post), ('tidy', t_tidy), ('excel', t_excel), ('lib', t_lib), ('exk', t_exk), ('put', t_put), ('from', t_from), ('edge', t_edge), ('keys', t_keys), ('head', t_head)]
    want = [p for p in parts if not ONLY or p[0] in ONLY]
    with Serve(), sync_playwright() as pw:
        b = pw.chromium.launch(args=NO_OUT)
        try:
            if want:
                run(b, '1280', 1280, 900, want)
            if not ONLY or 'layout' in ONLY or 'shots' in ONLY:
                for w, h in ((390, 844), (768, 1024), (1280, 900), (1440, 900)):
                    run(b, str(w), w, h, [('layout', t_layout)], 'shots' in ONLY)
        finally:
            b.close()
    nf = [r for r in RES if not r[0]]
    with open(out('bx1_e2e.log'), 'w', encoding='utf-8') as f:
        for ok, tag, name, d in RES:
            f.write(('PASS' if ok else 'FAIL') + ' [' + tag + '] ' + name + ('' if ok else ' :: ' + d) + '\n')
    print('total %d pass %d fail %d (%.0fs)' % (len(RES), len(RES) - len(nf), len(nf), time.time() - t0))
    for ok, tag, name, d in nf:
        print('FAIL [%s] %s :: %s' % (tag, name, d[:420]))
    sys.exit(1 if nf else 0)


if __name__ == '__main__':
    main()
