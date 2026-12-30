# -*- coding: utf-8 -*-
"""히즈클래스 단어 엑셀 읽기(class-xlsx.js · 12-25 BX1) 시험 — 여기서 지어낸 엑셀을 직접 만들어 헤드리스 크로미움에서 읽힘
Usage: python _check/class_xlsx_check.py      (저장소 맨 위에서 · 1분 안쪽 · 바깥 요청 없음 · 틀리면 끝 값 1)"""
import base64, io, json, os, re, struct, sys, zipfile, zlib
from xml.sax.saxutils import escape
from playwright.sync_api import sync_playwright
sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = open(os.path.join(ROOT, 'class-xlsx.js'), encoding='utf8').read()
N = [0, 0]


def ok(name, good, got=''):
    N[0] += 1
    if not good: N[1] += 1
    print(('  통과  ' if good else '  실패  ') + name + ('' if good else '   ← ' + repr(got)[:300]))


# ---------- 엑셀 만들기 ----------
NS = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
RN = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
PR = 'http://schemas.openxmlformats.org/package/2006/relationships'
HD = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'


class Raw(str):
    """칸 XML 을 그대로 넣음 · @ = 칸 자리(B3 …)"""


class Pipe(io.RawIOBase):          # 뒤로 못 가는 자리 → zipfile 이 크기를 뒤에 적음(data descriptor)
    def __init__(self): self.b = bytearray()
    def writable(self): return True
    def write(self, x): self.b += bytes(x); return len(x)


def sheet(rows, shared=None, first=1, extra=''):
    out = []
    for i, r in enumerate(rows, first):
        if r is None: continue
        cs = []
        for j, v in enumerate(r):
            a = '%s%d' % (chr(65 + j), i)
            if v is None: continue
            if isinstance(v, Raw): cs.append(v.replace('@', a))
            elif isinstance(v, (int, float)): cs.append('<c r="%s"><v>%s</v></c>' % (a, v))
            elif shared is not None:
                shared.append('<si><t xml:space="preserve">%s</t></si>' % escape(v)); cs.append('<c r="%s" t="s"><v>%d</v></c>' % (a, len(shared) - 1))
            else: cs.append('<c r="%s" t="inlineStr"><is><t xml:space="preserve">%s</t></is></c>' % (a, escape(v)))
        out.append('<row r="%d">%s</row>' % (i, ''.join(cs)))
    return HD + '<worksheet %s><sheetData>%s</sheetData>%s</worksheet>' % (NS, ''.join(out), extra)


def book(sheets, inline=False, comp=zipfile.ZIP_DEFLATED, dd=False, styles='', more=None, sst=None, over=None):
    """sheets = [(이름, 줄들, 상태)] → .xlsx 바이트"""
    sh = None if inline else list(sst or [])
    parts, wb, rel = {}, [], []
    for k, s in enumerate(sheets, 1):
        parts['xl/worksheets/sheet%d.xml' % k] = s[1] if isinstance(s[1], str) else sheet(s[1], sh)
        st = s[2] if len(s) > 2 else ''
        wb.append('<sheet name="%s" sheetId="%d"%s r:id="rId%d"/>' % (escape(s[0], {'"': '&quot;'}), k, ' state="%s"' % st if st else '', k))
        rel.append('<Relationship Id="rId%d" Type="%s/worksheet" Target="worksheets/sheet%d.xml"/>' % (k, RN, k))
    if sh is not None:
        rel.append('<Relationship Id="rIdS" Type="%s/sharedStrings" Target="sharedStrings.xml"/>' % RN)
        parts['xl/sharedStrings.xml'] = HD + '<sst %s count="%d" uniqueCount="%d">%s</sst>' % (NS, len(sh), len(sh), ''.join(sh))
    if styles:
        rel.append('<Relationship Id="rIdT" Type="%s/styles" Target="styles.xml"/>' % RN)
        parts['xl/styles.xml'] = HD + '<styleSheet %s>%s</styleSheet>' % (NS, styles)
    parts['xl/workbook.xml'] = HD + '<workbook %s xmlns:r="%s"><sheets>%s</sheets></workbook>' % (NS, RN, ''.join(wb))
    parts['xl/_rels/workbook.xml.rels'] = HD + '<Relationships xmlns="%s">%s</Relationships>' % (PR, ''.join(rel))
    parts['_rels/.rels'] = HD + '<Relationships xmlns="%s"><Relationship Id="r1" Type="%s/officeDocument" Target="xl/workbook.xml"/></Relationships>' % (PR, RN)
    parts['[Content_Types].xml'] = HD + '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="xml" ContentType="application/xml"/></Types>'
    parts.update(more or {}); parts.update(over or {})
    f = Pipe() if dd else io.BytesIO()
    with zipfile.ZipFile(f, 'w', comp) as z:
        for n, t in parts.items():
            if t is not None: z.writestr(n, t if isinstance(t, bytes) else t.encode('utf8'))
    return bytes(f.b) if dd else f.getvalue()


def ole(*names):                   # 옛 엑셀 · 암호 걸린 엑셀의 겉모양(자리 목록만)
    h = bytearray(512); h[:8] = bytes.fromhex('d0cf11e0a1b11ae1')
    struct.pack_into('<HHHHH', h, 24, 62, 3, 0xFFFE, 9, 6); struct.pack_into('<II', h, 44, 1, 0)
    d = bytearray()
    for n in ('Root Entry',) + names:
        e = bytearray(128); b = n.encode('utf-16-le'); e[:len(b)] = b; struct.pack_into('<H', e, 64, len(b) + 2); e[66] = 5 if n == 'Root Entry' else 2; d += e
    return bytes(h + d + bytes(2048))


def words(n, a=1, w='word', m='뜻'): return [[i, '%s%d' % (w, i), '%s%d' % (m, i)] for i in range(a, a + n)]


def cc(*sets):                     # 클래스카드 «세트 일괄 내보내기» 꼴
    rr = []
    for t, it in sets: rr += [['[[%s]]' % t], ['번호', '단어', '뜻', '예문(해석)']] + it + [None]
    return rr


JS = """async ([b64, name]) => { const s = atob(b64), u = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) u[i] = s.charCodeAt(i);
  let last = performance.now(), gap = 0; const iv = setInterval(() => { const t = performance.now(); gap = Math.max(gap, t - last); last = t; }, 5);
  window.__out = 0; const t0 = performance.now(); let r, threw = false;
  try { r = await LecXlsx.read(new Blob([u]), name); } catch (e) { threw = String(e); }
  const ms = performance.now() - t0; await new Promise(z => setTimeout(z, 12)); clearInterval(iv); return { r, threw, ms, gap, out: window.__out }; }"""
HOOK = """(() => { const f = ReadableStreamDefaultReader.prototype.read; window.__out = 0; window.__bad = [];
  ReadableStreamDefaultReader.prototype.read = function () { return f.call(this).then(x => { if (x.value && x.value.byteLength) window.__out += x.value.byteLength; return x; }); };
  addEventListener('error', e => __bad.push(String(e.message))); addEventListener('unhandledrejection', e => __bad.push('rej ' + e.reason)); })()"""


def main():
    code = re.sub(r"/\*.*?\*/", '', SRC, flags=re.S)
    ok('옛 문법만 씀(화살표 · let · const · 템플릿 글 · ?. 없음)', not re.search(r'=>|\blet\s|\bconst\s|`|\?\.[a-z(\[]|\basync\b|\bclass\s', code), re.findall(r'.{0,30}(?:=>|\blet\s|\bconst\s|`).{0,20}', code)[:3])
    ok('바깥 요청 · 화면 만지기 없음', not re.search(r'\bfetch\b|XMLHttpRequest|importScripts|https?://(?!schemas)|innerHTML|\bdocument\b|\beval\b', code), re.findall(r'.{0,30}(?:\bfetch\b|https?://|\bdocument\b).{0,30}', code)[:3])
    with sync_playwright() as pw:
        b = pw.chromium.launch(args=['--disable-gpu']); p = b.new_page(); net = []
        p.on('request', lambda q: net.append(q.url)); p.set_content('<!doctype html><meta charset="utf-8"><title>x</title>')
        p.evaluate(HOOK); p.add_script_tag(content=SRC)
        last = {}

        def rd(data, name='단어 모음.xlsx'):
            x = p.evaluate(JS, [base64.b64encode(data).decode(), name]); last.clear(); last.update(x)
            if x['threw'] or not isinstance(x['r'], dict): ok('던지지 않음 · ' + name, False, x['threw']); return {'ok': False, 'err': 'threw', 'sets': [], 'drop': []}
            return x['r']

        def one(rows, **k): return rd(book([('봄 단어', rows)], **k))
        def its(r, i=0): return [[x['n'], x['w'], x['m']] for x in r['sets'][i]['items']] if r.get('sets') else r
        def err(name, data, want, fn='단어 모음.xlsx'):
            r = rd(data, fn); ok(name + ' → ' + '/'.join(want), r['ok'] is False and r['err'] in want and r.get('name') == fn, r)

        print('[1] 클래스카드 꼴')
        ex = 'A cat {sat} here.\n고양이가 {앉았다}.'
        r = rd(book([('단어장', cc(('하늘 1과', [[1, 'sky', '하늘', ex], [2, 'sea', '바다']]), ('구름 2과', [[1, 'cloud', '구름']])))]), '중학교 - 2학년 - 단어세트.xlsx')
        ok('from · 폴더 이름 · 개수', (r['ok'], r['from'], r['folder'], r['n'], r['name']) == (True, 'cc', '중학교 - 2학년', 3, '중학교 - 2학년 - 단어세트.xlsx'), r)
        ok('세트 이름 · 문항', [s['title'] for s in r['sets']] == ['하늘 1과', '구름 2과'] and its(r) == [['1', 'sky', '하늘'], ['2', 'sea', '바다']], r)
        ok('예문은 { } 표시와 줄바꿈 그대로 · 없으면 null', r['sets'][0]['ex'] == ['A cat {sat} here.\n고양이가 {앉았다}.', ''] and r['sets'][1]['ex'] is None, r['sets'])
        z = rd(book([('단어장', cc(('하늘 1과', [[1, 'sky', '하늘', 'The {sky is blue.'], [2, 'sea', '바다', 'x' * 598 + '{sea}'], [3, 'sun', '해', 'a }sun{ b'], [4, 'air', '공기', 'no mark']])))]))
        ok('짝이 안 맞거나 잘려 깨진 { } 는 모두 뺌', z['sets'][0]['ex'] == ['The sky is blue.', 'x' * 598 + 's', 'a sun b', 'no mark'], [x[-12:] for x in z['sets'][0]['ex']])
        ok('안 나눈 세트 = part 0 · of 0 · total 개수 · cut 거짓', [r['sets'][0][k] for k in ('part', 'of', 'total', 'base')] == [0, 0, 2, '하늘 1과'] and not r['sets'][0]['cut'], r['sets'][0])
        ok('문항 칸은 모두 글자', all(isinstance(v, str) for s in r['sets'] for x in s['items'] for v in x.values()))
        for fn, want in (('A (1).xlsx', 'A'), ('B - 단어세트 (2).XLSX', 'B'), ('여름 어휘.xlsx', '여름 어휘'), ('.xlsx', None), ('가' * 90 + '.xlsx', '가' * 60)):
            f = rd(book([('s', cc(('t', words(1))))]), fn)['folder']; ok('폴더 이름 %s' % fn[:14], f == want if want else 0 < len(f) <= 60, f)

        print('[2] 이름 · 나누기 · 빼기')
        L = '아주 긴 세트 이름 ' * 8
        r = one(cc(('같은 이름', words(1)), ('같은 이름', words(1)), (L, words(1)), (L, words(1))))
        t = [s['title'] for s in r['sets']]
        ok('이름 겹치면 (2)', t[:2] == ['같은 이름', '같은 이름 (2)'], t)
        ok('60자 넘는 이름은 줄이고 cut · 줄인 뒤에도 안 겹침', all(len(x) <= 60 for x in t) and len(set(t)) == 4 and r['sets'][2]['cut'] and not r['sets'][0]['cut'], t)
        r = one(cc(('삼백', words(300)), ('삼백일', words(301)), ('육백', words(643))))
        ok('300개는 그대로 · 301 = 151+150 · 643 = 215+214+214', [len(s['items']) for s in r['sets']] == [300, 151, 150, 215, 214, 214], [len(s['items']) for s in r['sets']])
        ok('조각 이름 = 첫 번호~끝 번호', [s['title'] for s in r['sets']] == ['삼백', '삼백일 1~151', '삼백일 152~301', '육백 1~215', '육백 216~429', '육백 430~643'], [s['title'] for s in r['sets']])
        ok('part · of · total · base', [(s['part'], s['of'], s['total'], s['base']) for s in r['sets']][1:3] == [(1, 2, 301, '삼백일'), (2, 2, 301, '삼백일')], r['sets'][1]['part'])
        mix = [[x[0], x[1], x[2]] for x in words(301)]; mix[5][0], mix[200][0] = 201, 6
        ok('번호가 뒤죽박죽이면 차례 수로', [s['title'] for s in one(cc(('섞임', mix)))['sets']] == ['섞임 1~151', '섞임 152~301'])
        ok('번호가 501부터면 그 번호로', [s['title'] for s in one(cc(('뒤', words(302, 501))))['sets']] == ['뒤 501~651', '뒤 652~802'])
        t = [s['title'] for s in one(cc((L, words(301))))['sets']]; ok('긴 이름을 나눠도 60자 안 · 번호가 남음', all(len(x) <= 60 for x in t) and t[0].endswith('1~151') and t[1].endswith('152~301'), t)
        r = one(cc(('빼기', [[1, 'sun', '해'], [2, 'moon', ''], [3, '', '별'], [4, 'a' * 101, '김'], [5, 'b' * 100, '나' * 200], [6, 'c', '다' * 201]])))
        ok('뜻 빈 줄 · 단어 빈 줄 · 긴 것은 빼고 알림(엑셀 줄 번호)', [(d['row'], d['why']) for d in r['drop']] == [(4, 'm'), (5, 'w'), (6, 'wlen'), (8, 'mlen')] and [x[0] for x in its(r)] == ['1', '5'] and r['drop'][0]['w'] == 'moon' and r['drop'][0]['set'] == '빼기', r['drop'])
        ok('단어가 하나도 없는 표 → empty', rd(book([('a', cc(('빈 세트', [])))]))['err'] == 'empty')

        print('[3] 칸 꼴')
        st = '<numFmts count="1"><numFmt numFmtId="170" formatCode="h:mm"/></numFmts><cellXfs count="3"><xf numFmtId="0"/><xf numFmtId="14"/><xf numFmtId="170"/></cellXfs>'
        r = one(cc(('칸', [
            [1.0, 'sky', Raw('<c r="@" t="inlineStr"><is><r><rPr><b/></rPr><t>하늘</t></r><r><t xml:space="preserve"> 빛</t></r><rPh sb="0" eb="1"><t>ハ</t></rPh></is></c>')],
            [2, Raw('<c r="@" t="str"><f>"se"&amp;"a"</f><v>sea</v></c>'), 'R&D <b>굵게</b> \U0001F41F'],
            [3, 'date', Raw('<c r="@" s="1"><v>46381</v></c>')], [4, 'time', Raw('<c r="@" s="2"><v>0.702777777777778</v></c>')],
            [5, 'code', Raw('<c r="@" t="inlineStr"><is><t>가_x000D_\n나</t></is></c>')], [6, 'err', Raw('<c r="@" t="e"><v>#N/A</v></c>')],
            [7, 'num', 0.1], [8, 'true', Raw('<c r="@" t="b"><v>1</v></c>')], [9, '<img src=x onerror=alert(1)>', '"뜻" <script>1</script>'], ['123456789', 'long', '긴 번호']])), styles=st)
        g = {x[1]: x for x in its(r)}
        ok('숫자 1.0 → «1»', g.get('sky', [''])[0] == '1', g)
        ok('여러 서식 글자는 이어 붙이고 발음 표시는 뺌', g['sky'][2] == '하늘 빛', g['sky'])
        ok('수식은 값으로 · &amp; · 꺾쇠 · 이모지 그대로', g['sea'][2] == 'R&D <b>굵게</b> \U0001F41F', g.get('sea'))
        ok('날짜 · 시각 · 소수 · 참', [g[k][2] for k in ('date', 'time', 'num', 'true')] == ['2026-12-25', '16:52', '0.1', 'TRUE'], [g[k][2] for k in ('date', 'time', 'num', 'true')])
        ok('_x000D_ 가 글자로 남지 않음', '_x' not in g['code'][2] and re.sub(r'\s+', ' ', g['code'][2]) == '가 나', g['code'])
        ok('오류 칸(#N/A)은 빈 뜻으로 알림', 'err' not in g and [d['why'] for d in r['drop']] == ['m'], r['drop'])
        ok('꺾쇠 글은 바꾸지 않고 그대로(막는 것은 화면 몫)', g['<img src=x onerror=alert(1)>'][2] == '"뜻" <script>1</script>', list(g))
        ok('8자 넘는 번호는 비움(서버 검사와 같음)', g['long'][0] == '', g['long'])
        base = cc(('묶음', words(5)))
        want = its(one(base))
        for nm, k in (('압축 안 된 zip', dict(comp=zipfile.ZIP_STORED)), ('칸 안 글자(inlineStr)', dict(inline=True)), ('크기를 뒤에 적은 zip(data descriptor)', dict(dd=True))):
            r = one(base, **k); ok(nm, r['ok'] and its(r) == want and len(want) == 5, r)
        x = book([('봄', None or sheet([['번호', '단어', '뜻']] + words(3), None).replace('<worksheet xmlns=', '<x:worksheet xmlns:x=').replace('</worksheet>', '</x:worksheet>').replace('<row', '<x:row').replace('</row', '</x:row').replace('<c ', '<x:c ').replace('</c>', '</x:c>').replace('<v>', '<x:v>').replace('</v>', '</x:v>').replace('<is>', '<x:is>').replace('</is>', '</x:is>').replace('<t xml', '<x:t xml').replace('</t>', '</x:t>').replace('sheetData', 'x:sheetData'))])
        ok('이름 앞에 x: 가 붙은 XML', len(its(rd(x))) == 3, last['r'])
        s = re.sub(r' r="[A-Z]*\d+"', '', sheet([['번호', '단어', '뜻']] + words(3)))
        ok('칸 자리(r)를 안 적은 XML', its(rd(book([('봄', s)]))) == [[str(a), c, d] for a, c, d in words(3)], last['r'])
        big = sheet([['번호', '단어', '뜻']] + words(20)).replace('</worksheet>', '<mergeCells count="1"><mergeCell ref="A1:B1"/></mergeCells></worksheet>')
        ok('합친 칸이 있어도 읽음', len(its(rd(book([('봄', big)])))) == 20)

        print('[4] 그 밖의 표')
        r = rd(book([('1과', [['번호', '영어', '뜻']] + words(3)), ('빈 것', []), ('숨김', [['단어', '뜻'], ['hidden', '숨은 것']], 'hidden'), ('더 숨김', [['deep', '깊은']], 'veryHidden'), ('2과', [['lake', '호수'], ['river', '강']])]))
        ok('시트마다 한 세트 · 빈 시트와 숨긴 시트 뺌', (r['from'], [s['title'] for s in r['sets']], r['n']) == ('tbl', ['1과', '2과'], 5), r)
        ok('칸 이름 줄은 단어가 아님 · 번호 칸 가져옴 · 이름 없는 표도 읽음', its(r) == [['1', 'word1', '뜻1'], ['2', 'word2', '뜻2'], ['3', 'word3', '뜻3']] and [x[1:] for x in its(r, 1)] == [['lake', '호수'], ['river', '강']], its(r))
        for h in (['No.', 'Word', 'Meaning'], ['번호', '단어', '의미'], ['no', 'English', 'Korean']):
            ok('칸 이름 ' + ' · '.join(h), len(its(one([h] + words(3)))) == 3, last['r'])
        r = one([['뜻', '단어']] + [['뜻%d' % i, 'w%s' % c] for i, c in enumerate('abc')]); ok('뜻이 왼쪽인 표', [x[1] for x in its(r)] == ['wa', 'wb', 'wc'], r)
        r = one([['번호', '단어', '뜻', '번호', '단어', '뜻']] + [[i, 'l%d' % i, '왼%d' % i, i + 3, 'r%d' % i, '오%d' % i] for i in (1, 2, 3)])
        ok('두 단 표 = 왼쪽을 다 읽고 오른쪽', [(x[0], x[1]) for x in its(r)] == [('1', 'l1'), ('2', 'l2'), ('3', 'l3'), ('4', 'r1'), ('5', 'r2'), ('6', 'r3')], its(r))
        r = one([['DAY', '단어', '뜻', '구분']] + [['DAY 01', 'w%s' % c, '뜻%s' % c, '파생어'] for c in 'abcd']); ok('DAY 칸 · 구분 칸이 있어도 단어 · 뜻', [x[1:] for x in its(r)][0] == ['wa', '뜻a'] and len(its(r)) == 4, its(r))
        r = one([['단어', '뜻'], ['the 비교급, the 비교급', '~할수록'], ['be good at', '잘하다'], ['only', '']]); ok('한글이 섞인 표현도 넣음 · 뜻 빈 줄은 알림', [x[1] for x in its(r)] == ['the 비교급, the 비교급', 'be good at'] and [(d['row'], d['why']) for d in r['drop']] == [(4, 'm')], r)
        r = one([['the 비교급, the 비교급', '~할수록'], ['sun', '해'], ['moon', '달'], ['about + 숫자', '약']]); ok('칸 이름이 없고 첫 줄에 한글이 섞여도 넣음', len(its(r)) == 4, r)
        ok('시트 하나 · 이름이 Sheet1 이면 파일 이름', rd(book([('Sheet1', [['단어', '뜻'], ['sun', '해']])]), '가을 단어.xlsx')['sets'][0]['title'] == '가을 단어', last['r'])
        ok('영어만 있는 표 → empty', one([['sun'], ['moon']]).get('err') == 'empty', last['r'])
        ok('빈 시트뿐 → empty', one([]).get('err') == 'empty', last['r'])

        print('[5] 못 읽는 파일 · 큰 파일')
        good = book([('봄', cc(('묶음', words(200))))])
        err('암호 걸린 엑셀', ole('EncryptionInfo', 'EncryptedPackage'), ['lock']); err('옛 .xls', ole('Workbook'), ['xls'], '옛것.xls'); err('다른 옛 문서', ole('WordDocument'), ['type'])
        err('글 파일을 이름만 바꾼 것', '단어,뜻\nsun,해\n'.encode('utf8') * 40, ['type']); err('빈 파일', b'', ['type', 'empty', 'bad']); err('PNG', b'\x89PNG\r\n\x1a\n' + bytes(500), ['type'])
        err('잘린 zip', good[:len(good) * 2 // 3], ['bad']); err('머리 네 글자뿐', b'PK\x03\x04', ['bad'])
        z = bytearray(good); q = good.find(b'xl/worksheets/sheet1.xml') + 60; z[q:q + 40] = bytes(40); err('속이 깨진 zip', bytes(z), ['bad'])
        z = bytearray(good); at = -1
        while True:
            at = z.find(b'PK\x01\x02', at + 1)
            if at < 0: break
            z[at + 8] |= 1
        err('암호 걸린 zip', bytes(z), ['lock'])
        err('워드 파일을 이름만 바꾼 것', book([], over={'xl/workbook.xml': None, 'xl/_rels/workbook.xml.rels': None, 'xl/sharedStrings.xml': None, 'word/document.xml': '<w/>', '_rels/.rels': HD + '<Relationships xmlns="%s"><Relationship Id="r1" Type="%s/officeDocument" Target="word/document.xml"/></Relationships>' % (PR, RN)}), ['type'])
        err('다른 zip', book([], over={k: None for k in ('xl/workbook.xml', 'xl/_rels/workbook.xml.rels', 'xl/sharedStrings.xml', '_rels/.rels', '[Content_Types].xml')} | {'a.txt': 'x'}), ['type'])
        err('시트 XML 이 깨짐', book([('봄', '<worksheet><sheetData><row><c></row>')]), ['bad'])
        err('개체 늘리기(DOCTYPE)', book([('봄', '<!DOCTYPE x [<!ENTITY a "aaaaaaaaaa"><!ENTITY b "&a;&a;&a;&a;">]>' + sheet([['sun', '&b;']])[len(HD):])]), ['bad'])
        err('밖을 가리키는 시트 주소', book([('봄', words(2))], over={'xl/_rels/workbook.xml.rels': HD + '<Relationships xmlns="%s"><Relationship Id="rId1" Type="%s/worksheet" Target="https://example.invalid/s.xml" TargetMode="External"/></Relationships>' % (PR, RN)}), ['bad', 'empty'])
        ok('매크로 · 바깥 링크가 든 파일도 표만 읽음', its(rd(book([('봄', words(3))], more={'xl/vbaProject.bin': os.urandom(3000), 'xl/externalLinks/externalLink1.xml': '<x/>'}))) == [[str(a), c, d] for a, c, d in words(3)] and last['out'] < 60000, last)
        t = p.evaluate("""async () => { const t = performance.now(), r = await LecXlsx.read(new Blob([new Uint8Array(20 * 1048576 + 1)]), 'big.xlsx'); return [r, performance.now() - t]; }""")
        ok('20MB 넘는 파일 → 읽지 않고 바로 big', t[0].get('err') == 'big' and t[1] < 200, t)
        co = zlib.compressobj(9, zlib.DEFLATED, -15); one_mb = b' ' * 1048576; raw = b''.join(co.compress(one_mb) for _ in range(300)) + co.flush()
        for nm, size in (('크기를 바로 적은 폭탄(300MB)', 300 * 1048576), ('크기를 속인 폭탄(300MB 를 1,000 으로 적음)', 1000)):
            x = book([('봄', 'ZZ')], inline=True); f = io.BytesIO(x); parts = {n: zipfile.ZipFile(f).read(n) for n in zipfile.ZipFile(f).namelist()}
            o, cd = bytearray(), bytearray()
            for n, d in parts.items():
                bomb = n.endswith('sheet1.xml'); c = raw if bomb else d; me = 8 if bomb else 0; us = size if bomb else len(d); nb = n.encode()
                hd = struct.pack('<HHHHHIII', 20, 0, me, 0, 0, 0 if bomb else zlib.crc32(d), len(c), us); pos = len(o)
                o += b'PK\x03\x04' + hd + struct.pack('<HH', len(nb), 0) + nb + c
                cd += b'PK\x01\x02' + struct.pack('<H', 20) + hd + struct.pack('<HHHHHII', len(nb), 0, 0, 0, 0, 0, pos) + nb
            r = rd(bytes(o + cd + b'PK\x05\x06' + struct.pack('<HHHHIIH', 0, 0, len(parts), len(parts), len(cd), len(o), 0)))
            ok(nm + ' → big · 푼 것 %.1fMB · %dms' % (last['out'] / 1048576, last['ms']), r.get('err') == 'big' and last['out'] <= 81 * 1048576, (r, last['out']))
        for bad in ('null', '"abc"', '{}', '42', 'undefined'):
            t = p.evaluate("async () => { try { return await LecXlsx.read(%s); } catch (e) { return 'threw ' + e; } }" % bad); ok('엉뚱한 값 %s 도 이행' % bad, isinstance(t, dict) and t['ok'] is False, t)
        t = p.evaluate("async b => { const k = window.DecompressionStream; window.DecompressionStream = undefined; const u = Uint8Array.from(atob(b), c => c.charCodeAt(0)); const r = await LecXlsx.read(new Blob([u]), 'a.xlsx'); window.DecompressionStream = k; return r; }", base64.b64encode(good).decode())
        ok('압축 풀기가 없는 옛 브라우저 → browser', t.get('err') == 'browser', t)

        print('[6] 5,000줄')
        for nm, data in (('클래스카드 꼴 · 예문까지', book([('단어장', cc(*[('세트 %d' % k, [[i, 'word %d' % i, '뜻 %d · 풀이' % i, 'This is {word} number %d.\n이것은 {단어} %d번이다.' % (i, i)] for i in range(1, 251)]) for k in range(20)]))])), ('한 시트 표', book([('봄', [['번호', '단어', '뜻']] + words(5000))]))):
            r = rd(data); print('        %s — %dms · 가장 길게 멈춘 때 %dms · 세트 %d' % (nm, last['ms'], last['gap'], len(r['sets'])))
            ok(nm + ' 5,000개 · 3초 안 · 멈춤 0.5초 안', r['ok'] and r['n'] == 5000 and last['ms'] < 3000 and last['gap'] < 500, (r.get('n'), last['ms'], last['gap']))

        print('[7] 묶음 나누기(batches)')
        BT = """a => { const s = a.map(([n, len]) => ({ title: 't', items: Array.from({ length: n }, (_, i) => ({ n: String(i), w: 'w', m: '가'.repeat(len) })), ex: null })); const b = LecXlsx.batches(s);
          return b.map(x => [x, x.reduce((q, i) => q + s[i].items.length, 0), new TextEncoder().encode(JSON.stringify(x.map(i => s[i]))).length]); }"""
        for nm, a in (('세트 130개', [[3, 2]] * 130), ('300개짜리 12개', [[300, 5]] * 12), ('뜻이 긴 300개짜리 9개', [[300, 200]] * 9), ('없음', [])):
            t = p.evaluate(BT, a); ok('%s → %d묶음 · 차례대로 빠짐없이 · 60세트 · 1,500개 · 700KB 안' % (nm, len(t)), [i for x in t for i in x[0]] == list(range(len(a))) and all(len(x[0]) <= 60 and x[1] <= 1500 and (x[2] <= 700 * 1024 or len(x[0]) == 1) for x in t), [(len(x[0]), x[1], x[2]) for x in t])
        ok('잘게 쪼개지 않음(130개 = 3묶음)', len(p.evaluate(BT, [[3, 2]] * 130)) == 3)

        bad = p.evaluate('__bad'); ok('화면 오류 · 놓친 거절 0', not bad, bad)
        net = [u for u in net if not u.startswith(('about:', 'blob:', 'data:'))]; ok('바깥 요청 0', not net, net[:3])
        b.close()
    print('\n시험 %d · 실패 %d' % tuple(N)); return 1 if N[1] else 0


if __name__ == '__main__': sys.exit(main())
