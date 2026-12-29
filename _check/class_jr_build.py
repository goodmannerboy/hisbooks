# -*- coding: utf-8 -*-
"""JN1(12-08 · §8-JN1): 선생님 앱(index.html) 성장일지 카드 템플릿 셋(일간 · 월간 · 성적)을
학생 앱 class-jr.js(ES5 · 값은 tx/co/pa/nu/ln 흰 목록으로만)로 옮겨 만든다.

    py -3 _check/class_jr_build.py            # class-jr.js 를 새로 씀
    py -3 _check/class_jr_build.py --check    # 지금 class-jr.js 가 이 도구 결과와 같은지(같으면 0)

근거: index.html 묶음 template 의 <div id="cap-…"> · <div id="monthcap-…"> · <div id="counselcap">
(선생님 카드 그대로 · 글자 · 색 · 숫자) — 바꾼 것은 이 파일 맨 아래 NOTES 로 찍는다.
"""
import io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, 'class-jr.js')

SANS = "'Pretendard Variable', Pretendard, -apple-system, BlinkMacSystemFont, 'Apple SD Gothic Neo', 'Noto Sans KR', 'Malgun Gothic', system-ui, sans-serif"
SERIF = "'HIS EB', 'EB Garamond', 'Times New Roman', Georgia, serif"
VARS = {
    'green-50': '#ECF3EF', 'green-100': '#D5E3DB', 'green-200': '#A9C6B7', 'green-300': '#76A48E', 'green-400': '#3F7A60',
    'green-500': '#1B5A41', 'green-600': '#0C4631', 'green-700': '#003322', 'green-800': '#002A1D', 'green-900': '#001F15',
    'gold-50': '#F7EFD8', 'gold-100': '#ECD9A6', 'gold-200': '#DCBF73', 'gold-300': '#C9A64E', 'gold-400': '#B5882F',
    'gold-500': '#967024', 'gold-600': '#73531A', 'gold-700': '#574012',
    'cream-50': '#FBF7EC', 'cream-100': '#F7F1E1', 'cream-200': '#F3ECD7', 'cream-300': '#EAE0C7', 'cream-400': '#DDD0AE',
    'gray-50': '#F7F6F1', 'gray-100': '#EDECE4', 'gray-200': '#E0DED2', 'gray-300': '#C9C7B7', 'gray-400': '#989789',
    'gray-500': '#6B6E62', 'gray-600': '#4D5147', 'gray-700': '#363A31',
    'text-body': '#2C342E', 'text-muted': '#545951', 'text-subtle': '#797B72', 'text-strong': '#001F15',
    'border-subtle': '#E7E0CC', 'danger-500': '#C24438',
    'font-sans': SANS, 'font-serif': SERIF,
    'weight-medium': '500', 'weight-extrabold': '800', 'leading-snug': '1.3', 'tracking-tight': '-0.015em',
}
# 선생님 계산이 색 자리에 var(--…) 를 넣는 경우(statusColor · deltaColor · borderColor) — 흰 목록 색표
VCOLORS = dict((k, v) for k, v in VARS.items() if v.startswith('#'))

CAPS = {'hwCheckList': 20, 'hwLateList': 20, 'cells': 8, 'lessonLines': 30, 'prepLines': 30, 'wk.dots': 12,
        'sessions': 31, 'bars': 8, 'trendDots': 31, 'compSeries': 6, 'examRows': 30, 'trendPts': 60, 'weakTypes': 10}
COLOR_PROPS = ('color', 'background', 'background-color', 'border', 'border-color', 'border-right', 'border-left',
               'border-top', 'border-bottom')
NOTES = {'font_raise': 0, 'anim_drop': 0, 'grid': 0, 'graph': 0, 'k3': 0}
K3ID = re.compile(r'(?:url\(#)?(k[0-9][abg])\)?')                         # 그래프 3D(§8-293) — 빛 · 그림자 · 넓이 색의 이름표
K3KEEP = ('data-k3', 'data-k3x', 'data-k3p', 'data-k3t', 'data-k3l', 'data-k3w')   # 카드 3D(§8-292) — 꾸밈 표시만 그대로 옮긴다


def payload():
    src = io.open(os.path.join(ROOT, 'index.html'), encoding='utf-8', newline='').read()
    for L in src.split('\n'):
        i = L.find('"<!DOCTYPE')
        if i >= 0:
            s, _ = json.JSONDecoder().raw_decode(L[i:])
            return s
    raise SystemExit('index.html: 묶음 template 을 못 찾음')


def balanced(T, start, tag='div'):
    """T[start] 에서 여는 <tag 의 짝 닫힘 끝 위치."""
    pat = re.compile(r'<(/?)' + re.escape(tag) + r'(?=[\s>])')
    depth = 0
    for m in pat.finditer(T, start):
        if m.group(1):
            depth -= 1
            if depth == 0:
                return T.index('>', m.start()) + 1
        else:
            depth += 1
    raise SystemExit('짝 없음: ' + tag)


def tiers(T):
    i = T.index('this._tierT = [[')
    j = T.index(']]);', i)
    seg = T[i:j + 2]
    out = re.findall(r"\[(\d+),'([^']+)','(data:image/svg\+xml,[^']+)','(#[0-9A-Fa-f]{3,8})'\]", seg)
    if len(out) != 15:
        raise SystemExit('엠블럼 표가 15줄이 아님: %d' % len(out))
    for _, nm, uri, _c in out:
        if '"' in uri or "'" in uri or '\\' in uri or '<' in uri or '>' in uri or '\n' in uri:
            raise SystemExit('엠블럼 주소에 위험 글자: ' + nm)
    return [(nm, uri) for _, nm, uri, _c in out]


def k3css(T):
    """index.html 의 «카드 3D» 꾸밈을 그대로 가져와 .jr-card 안으로 좁힌다."""
    i = T.index('*/', T.index('/* 카드 3D(')) + 2
    j = T.index('.ta::placeholder', i)
    out = []
    for m in re.finditer(r'([^{}]+)\{([^{}]*)\}', T[i:j]):
        sel = [x.strip() for x in m.group(1).split(',')]
        if any('data-pnum' in x for x in sel):     # 보내는 그림(html2canvas) 전용
            continue
        if not all(re.match(r'^(\[data-k3|\.k3)', x) for x in sel):
            raise SystemExit('카드 3D 꾸밈 자리 모름: ' + m.group(1).strip())
        out.append(','.join('.jr-card ' + x for x in sel) + '{' + m.group(2) + '}')
    if len(out) < 15:
        raise SystemExit('카드 3D 꾸밈이 너무 적음: %d' % len(out))
    return ''.join(out)


def js(s):
    return "'" + s.replace('\\', '\\\\').replace("'", "\\'").replace('\n', '\\n').replace('\r', '') + "'"


TOK = re.compile(r'<!--.*?-->|</([\w-]+)\s*>|<([\w-]+)((?:\s+[\w:.-]+(?:="[^"]*")?)*)\s*/?>|([^<]+)', re.S)
ATTR = re.compile(r'([\w:.-]+)(?:="([^"]*)")?')
EXP = re.compile(r'\{\{\s*(.*?)\s*\}\}')


class Gen(object):
    def __init__(self, kind, roots):
        self.kind = kind
        self.roots = roots          # [(앞 글, R 쪽 경로 앞)]
        self.loops = {}             # 루프 이름 -> js 변수
        self.code = []
        self.buf = []
        self.n = 0
        self.stack = []             # 열린 요소: (tag, 닫을 때 덧붙일 글)

    # ---- 식 ----
    def path(self, e):
        e = e.strip()
        if e in ('true', 'false'):
            return None, e
        head = e.split('.')[0]
        if head in self.loops:
            rest = e[len(head) + 1:]
            return self.loops[head], rest
        for pre, to in self.roots:
            if e == pre:
                return 'R', to
            if e.startswith(pre + '.'):
                rest = e[len(pre) + 1:]
                return 'R', (to + '.' + rest) if to else rest
        raise SystemExit('모르는 식: ' + e)

    def val(self, e):
        b, p = self.path(e)
        if b is None:
            return p
        if not p:
            return b
        return 'g(%s,%s)' % (b, js(p))

    def special(self, e):
        k = self.kind
        S = {
            'd': {'s.ck.lineBg': 'ckLine(R)', 's.ck.outFg': 'ckFg(R)', 's.ck.outDotStyle': 'ckDot(R)',
                  's.ck.outDisp': "tx(dash(g(R,'ck.out')))", 's.wk.nPad': "(g(R,'wk.nMk')===true?'3px 4px 3px 12px':'3px 12px')",
                  's.mileageProgress': "(isN(g(R,'mileagePct'))&&!!g(R,'tier'))", 's.mileageProgress.pct': "pc(g(R,'mileagePct'))",
                  's.tier.bgUrl': "tierBg(g(R,'tier.name'))", 'wd.st': 'wdSt(%s)' % self.loops.get('wd', 'null')},
            'm': {'ms.m.mileageProgress': "(isN(g(R,'mileagePct'))&&!!g(R,'tier'))", 'ms.m.mileageProgress.pct': "pc(g(R,'mileagePct'))",
                  'ms.m.tier.bgUrl': "tierBg(g(R,'tier.name'))",
                  'ms.m.ovTxt': "tx(g(R,'overallAvg'))", 'ms.m.ovUnit': "(tx(g(R,'overallAvg'))==='–'?'':'%')"},
            'x': {'d.bcss': 'bcss(%s)' % self.loops.get('d', 'null'), 'ex.weakAny': 'wa(R)'},
        }[k]
        return S.get(e.strip())

    # ---- 글 쌓기 ----
    def lit(self, s):
        if s:
            self.buf.append(s)

    def expr(self, j):
        self.flush()
        self.code.append('o+=' + j + ';')

    def flush(self):
        if self.buf:
            s = ''.join(self.buf)
            self.buf = []
            self.code.append('o+=' + js(s) + ';')

    def stmt(self, s):
        self.flush()
        self.code.append(s)

    # ---- style ----
    def static_decl(self, prop, v):
        v = re.sub(r'var\(--([a-z0-9-]+)\)', lambda m: VARS[m.group(1)], v)
        if prop in ('animation', 'transition'):
            NOTES['anim_drop'] += 1
            return None
        if prop == 'font-size':
            m = re.match(r'^([0-9.]+)px$', v.strip())
            if m and float(m.group(1)) < 12:
                NOTES['font_raise'] += 1
                v = '12px'
        return prop + ':' + v

    def style(self, st, extra_drop=()):
        """style 글 -> 조각 목록 [('s', 글) | ('j', js 식)] ; 마지막 ; 붙임."""
        parts = []
        decls = [d for d in st.split(';') if d.strip()]
        for d in decls:
            if '{{' not in d:
                if ':' not in d:
                    continue
                prop, v = d.split(':', 1)
                prop = prop.strip()
                if prop in extra_drop:
                    continue
                r = self.static_decl(prop, v.strip())
                if r:
                    parts.append(('s', r + ';'))
                continue
            dd = d.strip()
            m = EXP.fullmatch(dd)
            if m:                                 # 선언 통째 = 꼴 문자열(파생)
                sp = self.special(m.group(1))
                if not sp:
                    raise SystemExit('style 통째 식: ' + dd)
                parts.append(('j', sp))
                continue
            prop, v = dd.split(':', 1)
            prop = prop.strip()
            pieces = EXP.split(v)                  # 글, 식, 글, ...
            out = [('s', prop + ':')]
            for i, pc_ in enumerate(pieces):
                if i % 2 == 0:
                    if pc_:
                        out.append(('s', re.sub(r'var\(--([a-z0-9-]+)\)', lambda mm: VARS[mm.group(1)], pc_)))
                    continue
                sp = self.special(pc_)
                after = pieces[i + 1] if i + 1 < len(pieces) else ''
                if sp:
                    out.append(('j', sp))
                elif prop in COLOR_PROPS:
                    dflt = 'inherit' if prop == 'color' else 'transparent'
                    out.append(('j', 'co(%s,%s)' % (self.val(pc_), js(dflt))))
                elif prop in ('width', 'min-width') and re.match(r'\s*(?:calc|min)\(', v):   # 3D 막대: 홈 안쪽 너비 × 값 ÷ 100
                    out.append(('j', 'pc(%s)' % self.val(pc_)))
                elif prop == 'width' and after.startswith('%'):
                    out.append(('j', 'pc(%s)' % self.val(pc_)))
                elif prop in ('left', 'top') and after.startswith('%'):
                    out.append(('j', 'nu(%s)' % self.val(pc_)))
                elif prop in ('left', 'top'):
                    out.append(('j', 'ln(%s,%s)' % (self.val(pc_), js('0'))))
                elif prop == 'font-size':
                    out.append(('j', 'ln(%s,%s)' % (self.val(pc_), js('14px'))))
                else:
                    raise SystemExit('style 식 자리 모름: ' + dd)
            out.append(('s', ';'))
            parts.extend(out)
        return parts

    def emit_parts(self, parts):
        for t, v in parts:
            if t == 's':
                self.lit(v)
            else:
                self.expr(v)

    # ---- 꼬리표 ----
    def open_tag(self, tag, attrs, nxt):
        A = [(m.group(1), m.group(2)) for m in ATTR.finditer(attrs or '')]
        ad = dict(A)
        cls = []
        drop = set()
        st = ad.get('style') or ''
        pre = ''
        post = ''
        if tag == 'div' and self.kind and not self.stack:
            cls += ['jr-card', 'jr-' + self.kind]
            drop |= {'width', 'padding'}
        if tag == 'div':
            if re.search(r'grid-template-columns:\s*1fr 1fr', st):
                cls.append('jr-g2'); drop.add('grid-template-columns'); NOTES['grid'] += 1
            elif re.search(r'grid-template-columns:\s*repeat\(4,1fr\)', st):
                cls.append('jr-g4'); drop.add('grid-template-columns'); NOTES['grid'] += 1
            elif re.search(r'grid-template-columns:\s*repeat\(3,1fr\)', st):
                cls.append('jr-g3'); drop.add('grid-template-columns'); NOTES['grid'] += 1
            # JN4(12-08): 폰도 두 단 680 그대로(학생 앱이 폭에 맞춰 통째로 줄임) — 폰 한 단용 이름표(jr-wk · jr-wr · jr-er)는 뺌
            if nxt == 'svg':
                cls.append('jr-gi'); pre = '<div class="jr-gx">'; post = '</div>'; NOTES['graph'] += 1
        if re.match(r'k3', ad.get('class') or ''):
            cls += ad['class'].split(); NOTES['k3'] += 1
        self.lit(pre)
        self.lit('<' + tag)
        if cls:
            self.lit(' class="' + ' '.join(cls) + '"')
        for k, v in A:
            if v and k in ('id', 'fill', 'stroke', 'filter') and K3ID.fullmatch(v):   # 한 화면에 같은 일지가 여러 장(썸네일 · 본문 · 크게 보기) → 이름표가 겹치지 않게 그릴 때마다 꼬리 u
                nm = K3ID.fullmatch(v).group(1); a, z = v.split(nm)
                self.lit(' %s="%s%s' % (k, a, nm)); self.expr('u'); self.lit(z + '"'); NOTES['graph3'] = NOTES.get('graph3', 0) + 1
                continue
            if k in K3KEEP:
                self.lit(' %s="%s"' % (k, v)); NOTES['k3'] += 1
                continue
            if k in ('id', 'class', 'crossorigin') or k.startswith('data-') or k.startswith('hint-'):
                continue
            if v is None:
                self.lit(' ' + k)
                continue
            if k == 'style':
                parts = self.style(v, tuple(drop))
                self.lit(' style="')
                self.emit_parts(parts)
                self.lit('"')
                continue
            m = EXP.fullmatch(v.strip())
            if '{{' in v and not m:
                raise SystemExit('속성 섞임: %s=%s' % (k, v))
            if m:
                e = m.group(1)
                if k == 'd':
                    j = 'pa(%s)' % self.val(e)
                elif k in ('cx', 'cy', 'r', 'y1', 'y2', 'x1', 'x2'):
                    j = 'nu(%s)' % self.val(e)
                elif k in ('fill', 'stroke'):
                    j = 'co(%s,%s)' % (self.val(e), js('none'))
                elif k == 'title':
                    j = 'tx(%s)' % self.val(e)
                else:
                    raise SystemExit('속성 식 모름: ' + k)
                self.lit(' %s="' % k)
                self.expr(j)
                self.lit('"')
            else:
                self.lit(' %s="%s"' % (k, v))
        self.lit('>')
        return post

    def run(self, T):
        toks = list(TOK.finditer(T))
        i = 0
        n = len(toks)

        def next_tag(k):
            for t in toks[k + 1:]:
                if t.group(2):
                    return t.group(2)
                if t.group(1):
                    return None
                if t.group(4) and t.group(4).strip():
                    return None
            return None
        while i < n:
            t = toks[i]
            close, tag, attrs, text = t.group(1), t.group(2), t.group(3), t.group(4)
            if text is not None:
                txt = re.sub(r'\s+', ' ', text)
                pieces = EXP.split(txt)
                for k2, p in enumerate(pieces):
                    if k2 % 2 == 0:
                        self.lit(p)
                    else:
                        sp = self.special(p)
                        self.expr(sp if sp else 'tx(%s)' % self.val(p))
            elif tag:
                ad = dict((m.group(1), m.group(2)) for m in ATTR.finditer(attrs or ''))
                if tag == 'sc-if':
                    e = EXP.fullmatch(ad['value'].strip()).group(1)
                    sp = self.special(e)
                    self.stmt('if(tr(%s)){' % (sp if sp else self.val(e)))
                    self.stack.append(('sc-if', '}'))
                elif tag == 'sc-for':
                    e = EXP.fullmatch(ad['list'].strip()).group(1)
                    self.n += 1
                    a, ix, nm = 'A%d' % self.n, 'i%d' % self.n, 'L_' + ad['as'] + str(self.n)
                    b, p = self.path(e)
                    cap = CAPS.get(p, 20)
                    self.stmt('var %s=ar(%s,%d);for(var %s=0;%s<%s.length;%s++){var %s=%s[%s];' % (
                        a, self.val(e), cap, ix, ix, a, ix, nm, a, ix))
                    self.stack.append(('sc-for', '}', ad['as'], self.loops.get(ad['as'])))
                    self.loops[ad['as']] = nm
                elif tag == 'x-import':
                    tone = EXP.fullmatch(ad['tone'].strip()).group(1)
                    solid = ad.get('solid')
                    sj = 'true' if (solid and 'true' in solid) else 'false'
                    # 안 글 = 식 하나
                    inner = toks[i + 1].group(4) or ''
                    m = EXP.search(inner)
                    self.expr('bd(%s,%s,tx(%s))' % (self.val(tone), sj, self.val(m.group(1))))
                    i += 3  # 여는 꼬리표 · 글 · 닫는 꼬리표
                    continue
                else:
                    void = tag in ('img', 'br')
                    post = self.open_tag(tag, attrs, next_tag(i))
                    if not void:
                        self.stack.append((tag, post))
                    else:
                        self.lit(post)
            elif close:
                top = self.stack.pop()
                if top[0] != close:
                    raise SystemExit('짝 어긋남: %s / %s' % (top[0], close))
                if close == 'sc-if':
                    self.stmt('}')
                elif close == 'sc-for':
                    self.stmt('}')
                    if top[3] is None:
                        self.loops.pop(top[2], None)
                    else:
                        self.loops[top[2]] = top[3]
                else:
                    self.lit('</%s>' % close)
                    self.lit(top[1])
            i += 1
        self.flush()
        if self.stack:
            raise SystemExit('안 닫힌 것: %r' % self.stack)
        return self.code


def cut(T, marker):
    i = T.index(marker)
    return T[i:balanced(T, i)]


def build():
    T = payload()
    d = cut(T, '<div id="cap-{{ s.studentId }}"')
    m = cut(T, '<div id="monthcap-{{ ms.sid }}"')
    x = cut(T, '<div id="counselcap"')
    k = x.index('<sc-if value="{{ r.hasMemo }}"')   # 성적 memo(선생님만 보여요) 뺌
    x = x[:k] + x[balanced(x, k, 'sc-if'):]
    fns = []
    for kind, tpl, roots in (('d', d, [('s', '')]), ('m', m, [('ms.m', '')]),
                             ('x', x, [('ex', ''), ('examRows', 'examRows'), ('exNote', 'exNote')])):
        g = Gen(kind, roots)
        code = g.run(tpl)
        fns.append('  function %s(R){var o=\'\'%s;\n    %s\n    return o;}' % (kind.upper(), ',u=uq()' if 'o+=u;' in code else '', '\n    '.join(code)))
    tr = tiers(T)
    tier_js = '{' + ','.join('%s:%s' % (js(nm), js(uri)) for nm, uri in tr) + '}'
    vc_js = '{' + ','.join('%s:%s' % (js('var(--%s)' % k2), js(v)) for k2, v in sorted(VCOLORS.items())) + '}'
    # JN4(12-08 · 원장님 «그대로 2단으로 보이도록 하는게 어때» · «네, 바꿔 줘»): 어느 폭이든 카드 680 두 단 = 학부모 카드 그대로
    # (폰은 class.html 이 폭에 맞춰 통째로 줄임 · 누르면 실제 크기) · 끊을 곳 없는 긴 낱말(R2)이 칸 밖으로 안 나가게 두 칸 · 세 칸만 overflow-wrap
    css = ''.join([
        '.jr-card{box-sizing:border-box;width:680px;margin:0 auto;padding:22px 16px 28px;font-family:', SANS, ';color:#2C342E;text-align:left;line-height:normal;-webkit-text-size-adjust:100%;text-size-adjust:100%}',
        '.jr-card.jr-d{padding:26px 28px 36px}',
        '.jr-card.jr-m,.jr-card.jr-x{padding:26px 40px 30px}',
        "@font-face{font-family:'HIS EB';font-style:italic;font-weight:100 900;font-display:swap;src:url(assets/k3/ebi.woff) format('woff')}",   # §8-333 흘림 글귀(카톡 그림과 같은 글꼴)
        '.jr-card[data-k3w]{background-image:url(assets/lg/wall_p_2.jpg);background-size:cover;background-position:0 0}',   # §8-333 돌벽 바탕(색은 인라인 #F8F4E5)
        '.jr-card .jr-g2{display:grid;grid-template-columns:1fr 1fr}',
        '.jr-card .jr-g3{display:grid;grid-template-columns:repeat(3,1fr)}',
        '.jr-card .jr-g4{display:grid;grid-template-columns:repeat(4,1fr)}',
        '.jr-card .jr-g2,.jr-card .jr-g3{overflow-wrap:anywhere}',
        '.jr-card .jr-gx{overflow-x:auto;-webkit-overflow-scrolling:touch}',
        '.jr-card .jr-gx{margin-left:-14px;padding-left:14px}',   # 월간 «성장 추이»의 세로축 숫자는 그래프 왼쪽 밖에 있음 → 넘침을 자르는 자리만 14px 왼쪽으로(배치는 그대로 · 안 하면 «100»의 앞이 잘림)
        k3css(T),
        '.jr-card .k3ws{width:66px}',   # 성적 «최근 시험» 꼬리표 자리(선생님 카드 58px · 글자 10 → 12px)
    ])
    head = r"""/* JN1(12-08 · §8-JN1): 성장일지 리포트 템플릿(일간 · 월간 · 성적) — 학생 앱(class.html)이 #j 를 처음 열 때만 불러온다.
   만든 곳: _check/class_jr_build.py 가 index.html 선생님 카드 템플릿(cap- · monthcap- · counselcap)을 그대로 옮겨 씀 — 손으로 고치지 말 것.
   body 의 값은 tx(글자 esc) · co(색 흰 목록) · pa(SVG 경로) · nu(숫자) · ln(길이) · pc(0~100) 로만 들어간다. ES5. */
(function (w) {
  'use strict';
  var TIER = __TIER__;
  var VC = __VC__;
  var TONES = { neutral: ['#EDECE4', '#363A31'], green: ['#ECF3EF', '#003322'], accent: ['#F7EFD8', '#73531A'], success: ['#E4F2E9', '#2F8F5B'], warning: ['#F8EFD8', '#C2841E'], danger: ['#F8E6E2', '#C24438'], info: ['#E1F0F2', '#1F6E7A'] };
  var SANS = __SANS__;
  function has(o, k) { return Object.prototype.hasOwnProperty.call(o, k); }
  function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#39;'); }
  function g(o, p) {
    var a = p.split('.'), i;
    for (i = 0; i < a.length; i += 1) {
      if (o == null || typeof o !== 'object' || !has(o, a[i])) return undefined;
      o = o[a[i]];
    }
    return o;
  }
  function tx(v) {
    if (typeof v === 'number') return isFinite(v) ? String(v) : '';
    if (typeof v !== 'string') return '';
    return esc(v.length > 2000 ? v.slice(0, 2000) : v);
  }
  function dash(v) { return (typeof v === 'string' && v) ? v : '\u2014'; }
  /* 예전에 올린 일지(저장된 옛 색)도 새 카드와 같은 색으로 — 그래프 선과 점(기본 'none')은 그대로 */
  var OLD = { '#0C4631': '#154931', '#1E5A3E': '#2F5C46', '#DDF0E5': '#E9F0E2', '#EEF6F1': '#E9F0E2', '#E6F2EA': '#E9F0E2', '#DDD6C2': 'rgba(157,129,72,.32)', '#E6DDC3': 'rgba(157,129,72,.32)', 'var(--green-600)': '#154931', 'var(--green-700)': '#154931', 'var(--border-subtle)': 'rgba(157,129,72,.32)' };
  function co(v, d) {
    if (typeof v !== 'string') return d;
    if (d !== 'none' && has(OLD, v)) return OLD[v];
    if (/^#[0-9A-Fa-f]{3,8}$/.test(v) || /^rgba?\([0-9., ]+\)$/.test(v) || v === 'transparent') return v;
    if (has(VC, v)) return VC[v];
    return d;
  }
  /* SVG 경로: 설계서 흰 목록 + 호(A a) — 선생님 _dotP2 가 점을 «a» 호로 그림(월간 비교 그래프) */
  function pa(v) { return (typeof v === 'string' && v.length <= 6000 && /^[MLHVCSQTAZmlhvcsqtazAa0-9eE .,\-]*$/.test(v)) ? v : ''; }
  function isN(v) {
    if (typeof v === 'number') return isFinite(v);
    return typeof v === 'string' && /^-?[0-9.]+$/.test(v) && isFinite(parseFloat(v));
  }
  function nu(v) {
    if (typeof v === 'number') return isFinite(v) ? String(v) : '0';
    if (typeof v === 'string' && /^-?[0-9.]+$/.test(v) && isFinite(parseFloat(v))) return v;
    return '0';
  }
  function pc(v) {
    var n = isN(v) ? parseFloat(v) : 0;
    if (n < 0) n = 0;
    if (n > 100) n = 100;
    return String(n);
  }
  function ln(v, d) {
    if (typeof v === 'number') return isFinite(v) ? v + 'px' : d;
    return (typeof v === 'string' && /^-?[0-9.]+(px|%)?$/.test(v)) ? v : d;
  }
  function ar(v, n) { return (Object.prototype.toString.call(v) === '[object Array]') ? v.slice(0, n) : []; }
  function tr(v) { return !!v; }
  /* 그래프의 빛 · 그림자 이름표 꼬리(일지를 그릴 때마다 다름) */
  var UQ = 0;
  function uq() { UQ += 1; return '_' + UQ; }
  /* 취약 유형 가운데 «최근 시험» 꼬리표가 하나라도 있는지(예전에 올린 일지에는 이 값이 없어 목록에서 셈) */
  function wa(R) {
    var a = ar(g(R, 'weakTypes'), 10), i;
    for (i = 0; i < a.length; i += 1) if (tr(g(a[i], 'recent'))) return true;
    return false;
  }
  function bd(tone, solid, t) {
    var c = (typeof tone === 'string' && has(TONES, tone)) ? TONES[tone] : TONES.neutral;
    return '<span style="font-family:' + SANS + ';display:inline-flex;align-items:center;gap:6px;font-size:12px;font-weight:600;line-height:1;padding:5px 10px;border-radius:999px;letter-spacing:0.01em;background:' + (solid ? ((tone === 'success' || tone === 'info') ? 'linear-gradient(180deg,#1C4D36,#184932 46%,#153F2A)' : c[1]) : c[0]) + ';color:' + (solid ? '#fff' : c[1]) + ';">' + t + '</span>';
  }
  function ckOn(R) { return g(R, 'ck.hasOut') === true; }
  function ckLine(R) { return ckOn(R) ? 'linear-gradient(90deg,rgba(31,122,77,.35),rgba(184,147,78,.4))' : 'linear-gradient(90deg,rgba(31,122,77,.35),#E8E0CB)'; }
  function ckFg(R) { return ckOn(R) ? '#154931' : '#c2b89a'; }
  function ckDot(R) { return ckOn(R) ? 'background:#B8934E;' : 'border:1.5px solid #D8CFB4;background:#fff;'; }
  function wdSt(wd) {
    var col = { '출석': '#1D5A3E', '지각': '#E9C46A', '결석': '#E9A192', '보강': '#1F5C8A' };
    var a = g(wd, 'a');
    var c = (typeof a === 'string' && has(col, a)) ? col[a] : '#1D5A3E';
    if (g(wd, 'td') === true) return 'width:14px;height:14px;background:#fff;border:2.5px solid ' + c + ';';
    if (a === '결석' || a === '보강') return 'width:12px;height:12px;background:#fff;border:2px solid ' + c + ';';
    return 'width:12px;height:12px;background:' + c + ';border:2px solid ' + c + ';';
  }
  /* 엠블럼 = 3D 그림(assets/k3/t01~t15.webp · 선생님 카드와 같은 파일) · 못 받으면 예전 SVG 로 바꿔 넣음 */
  var TN = __TN__, TB = {};
  /* 3D 로고를 못 받으면 예전 로고로 */
  document.addEventListener('error', function (e) {
    var t = e.target;
    if (t && t.tagName === 'IMG' && t.getAttribute('data-k3l') && !t.k3f) { t.k3f = 1; t.style.cssText = 'width:89px;height:45px;flex:none'; t.src = 'assets/his-logo.png'; }
  }, true);
  function tierBg(nm) {
    var i, u, im;
    if (typeof nm !== 'string' || !has(TIER, nm)) return 'none';
    i = TN.indexOf(nm) + 1;
    if (!i || TB[nm] === 2) return "url('" + TIER[nm] + "')";
    u = 'assets/k3/t' + (i < 10 ? '0' : '') + i + '.webp';
    if (!TB[nm]) {
      TB[nm] = 1; im = new Image();
      im.onerror = function () {
        var a = document.querySelectorAll('.jr-card [data-k3t]'), k;
        TB[nm] = 2;
        for (k = 0; k < a.length; k += 1) if (String(a[k].style.backgroundImage).indexOf(u) >= 0) a[k].style.backgroundImage = "url('" + TIER[nm] + "')";
      };
      im.src = u;
    }
    return "url('" + u + "')";
  }
  function bcss(d) {
    var isL = g(d, 'isL') === true || String(g(d, 'r')) === '6.5';
    return isL ? 'font-size:13px;font-weight:900;border-width:2px;padding:2px 10px;' : '';
  }
__FNS__
  var CSS = __CSS__;
  function html(kind, row, opt) {
    var b, k;
    if (!row || typeof row !== 'object' || row.v !== 1) return '';
    b = row.body;
    if (!b || typeof b !== 'object' || Object.prototype.toString.call(b) === '[object Array]') return '';
    k = kind || row.kind;
    try {
      if (k === 'd') return D(b);
      if (k === 'm') return M(b);
      if (k === 'x') return X(b);
    } catch (e) { return ''; }
    return '';
  }
  w.LecJr = { html: html, css: CSS, v: 1 };
})(window);
"""
    tn = ['스프라우트', '루키', '브론즈', '실버', '골드', '플래티넘', '에메랄드', '루비', '다이아', '마스터', '챔피언', '히어로', '레전드', '임모탈', '히즈']
    if sorted(tn) != sorted(nm for nm, _ in tr):
        raise SystemExit('엠블럼 이름이 다름')
    out = (head.replace('__TN__', '[' + ','.join(js(x) for x in tn) + ']').replace('__TIER__', tier_js).replace('__VC__', vc_js).replace('__SANS__', js(SANS))
           .replace('__FNS__', '\n'.join(fns)).replace('__CSS__', js(css)))
    return out, tr


def main():
    out, tr = build()
    if '--check' in sys.argv:
        cur = io.open(OUT, encoding='utf-8', newline='').read() if os.path.exists(OUT) else ''
        print('같음' if cur == out else '다름')
        return 0 if cur == out else 1
    io.open(OUT, 'w', encoding='utf-8', newline='\n').write(out)
    print('class-jr.js', len(out.encode('utf-8')), 'B · 엠블럼', len(tr), '· NOTES', json.dumps(NOTES))
    return 0


if __name__ == '__main__':
    sys.exit(main())
