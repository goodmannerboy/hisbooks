# -*- coding: utf-8 -*-
"""
안쪽 화면 — 세 앱이 로그인과 한 벌인가 (his-in3d)
------------------------------------------------
  S 글   — 꾸밈 덩이가 앱마다 하나 · 쓰는 그림이 모두 있음 · 세 앱의 재료 값이 같음 · 맨 위 색이 벽 색
           이름표(data-w)가 부모님 카드 · 통지서 · 등하원 · 큰 화면 안에 없음 · 그 안의 색 변수는 원래 값
           글자가 읽히는가(재료마다 4.5:1 넘음) · css 그림에 viewBox 없음(앱 틀이 지워서 잘려 보임)
           조각 그림(border-image … fill)으로 그린 초록 단추 뒤에 같은 초록이 깔림 — 없으면 배율 1.25 · 1.5 · 2.75 화면에서 가는 줄이 비침
  H 히즈북스 — 벽이 깔림 · 인쇄에는 안 찍힘 · 그림을 못 받아도 바탕색 그대로 · 다섯 자리 × 두 너비에서 옆으로 안 넘침
           부모님 카드 안의 글꼴과 색 변수는 그대로 · 단추와 칸이 컴퓨터 기본 글꼴로 빠지지 않음
  C 히즈클래스 · G 관리 — 벽이 깔림 · 인쇄에는 안 찍힘 · 히즈클래스 먹빛에는 벽 없음 · 로그인 단추에 이음매 줄이 안 보임(폰 배율 2.75)
           관리 맨 위 «히즈어학원» 단추 : 자리와 크기 · 그림을 못 받아도 글자가 남음 · 누르면 히즈북스로 · 폰에서 새 탭으로 연 때는 없음

    py _check/his-in3d.py --static      # 글만(1초)
    py _check/his-in3d.py               # 글 + 화면(1분 안)
    py _check/his-in3d.py --only h      # 고른 것만(h · c · g)

실제 클라우드에는 아무것도 보내지 않는다(밖으로 나가는 요청은 막음). 이름 · 번호는 모두 지어낸 것.
"""
import argparse, functools, importlib.util, json, os, re, socketserver, sys, threading

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
ap = argparse.ArgumentParser(); ap.add_argument('--static', action='store_true'); ap.add_argument('--only', default='h,c,g'); A = ap.parse_args()
sys.argv = ['his-err285.py', '--static']                       # 히즈북스를 켜 보는 틀(가짜 반 · 가짜 학생)은 his-err285 것을 같이 씀
_s = importlib.util.spec_from_file_location('err285', os.path.join(HERE, 'his-err285.py')); E = importlib.util.module_from_spec(_s); _s.loader.exec_module(E)
ck, R = E.ck, E.R
rd = lambda f: open(os.path.join(ROOT, f), encoding='utf-8', newline='').read()
T = E.tpl(E.NEW); CL = rd('class.html'); AD = rd('class-admin.html'); WALL = '#F8F4E5'


def cut(s, a, b):
    i = s.index(a); return s[i:s.index(b, i) + len(b)]


K = [('히즈북스', T, '/* 안쪽 3D(히즈북스)'), ('히즈클래스', CL, '/* 안쪽 3D(히즈클래스)'), ('관리', AD, '/* 안쪽 3D(히즈클래스 관리)')]


def lum(c):
    f = lambda v: v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
    r, g, b = [f(int(c[k:k + 2], 16) / 255) for k in (1, 3, 5)]; return .2126 * r + .7152 * g + .0722 * b


def con(a, b):
    a, b = sorted((lum(a), lum(b)), reverse=True); return (a + .05) / (b + .05)


def zones(h):
    """이름표를 달면 안 되는 구역 = 부모님 카드 · 등하원 · 큰 화면"""
    y = h[:h.index('<script type="text/x-dc"')] if '<script type="text/x-dc"' in h else h
    out = []
    for m in re.finditer(r'<(\w+)\b[^>]*(?:data-cardfont=|class="[^"]*\bkio-(?:scr|res)\b|data-big=)[^>]*>', y):
        n = m.group(1); d = 0
        for t in re.finditer(r'<%s\b[^>]*>|</%s>' % (n, n), y[m.start():]):
            d += -1 if t.group(0)[1] == '/' else 1
            if d == 0:
                out.append((m.start(), m.start() + t.end())); break
    return y, out


def static():
    B = []
    for n, s, k in K:
        c = s.count(k); ck('S %s: 안쪽 꾸밈이 한 덩이' % n, c == 1, c); B.append(cut(s, k, '/* 안쪽 3D 끝 */') if c == 1 else '')
    need = {u for t in (T, CL, AD) for u in re.findall(r'assets/[\w./-]+\.(?:jpg|webp|png|svg|woff2|woff|ico)', t)}
    miss = sorted(u for u in need if not os.path.exists(os.path.join(ROOT, u)))
    ck('S 세 앱이 쓰는 그림과 글꼴이 모두 있음(%d개)' % len(need), len(need) > 60 and not miss, miss)
    tk = [dict((a, re.sub(r'\s+|border-box#\w+$', '', re.sub(r'\s+', '', v))) for a, v in re.findall(r'(--w3-[a-z]+):([^;{}]+)', b)) for b in B]
    nm = [k for k in set(tk[0]) & set(tk[1]) & set(tk[2])]; bad = [k for k in nm if len({t[k] for t in tk}) > 1]
    ck('S 세 앱의 재료 값이 같음(초록 · 상아 · 판 · 칸 · 창 · 벽 %d가지)' % len(nm), len(nm) >= 12 and not bad, bad or nm)
    ck('S 벽 색은 셋 모두 %s' % WALL, all(WALL in b for b in B))
    mf = {f: json.loads(rd(f)) for f in ('manifest.webmanifest', 'class.webmanifest', 'class-admin.webmanifest')}
    ck('S 앱을 켤 때 잠깐 보이는 바탕도 벽 색', all(v['background_color'].upper() == WALL for v in mf.values()) and all(mf[f]['theme_color'].upper() == WALL for f in ('class.webmanifest', 'class-admin.webmanifest')), {f: (v['background_color'], v['theme_color']) for f, v in mf.items()})
    y, z = zones(T); lab = [m.start() for m in re.finditer(r' data-w="', y)]
    ck('S 이름표 %d개가 모두 부모님 카드 · 등하원 · 큰 화면 밖(구역 %d곳)' % (len(lab), len(z)), len(lab) > 700 and len(z) >= 10 and not [p for p in lab if any(a <= p < b for a, b in z)], len(lab))
    rt = dict(re.findall(r'(--[a-z]+-\d+):\s*(#[0-9A-Fa-f]{6})', cut(T, '--green-50:', '/* =')))
    back = re.search(r'\[data-cardfont\],\.kio-scr,\.kio-res,\[data-big\]\{--surface-muted:var\(--cream-100\);([^}]*)\}', B[0])
    v = dict(re.findall(r'(--[a-z]+-\d+):(#[0-9A-Fa-f]{6})', back.group(1))) if back else {}
    over = set(re.findall(r'(--[a-z]+-\d+):#', cut(B[0], '.sc-host>div,[data-nc-modal]{', '}')))
    ck('S 안쪽에서 바꾼 색 변수는 카드 · 등하원 · 큰 화면 안에서 원래 값', bool(over) and over == set(v) and all(rt.get(k, '').upper() == v[k].upper() for k in v), (sorted(over), v))
    ck('S css 그림에 viewBox 없음 · 인쇄 규칙이 새로 없음(벽은 @media screen 안)', 'viewBox' not in B[0] and '@media print' not in B[0] and B[0].count('@media screen') >= 2)
    fv = set(re.findall(r'pretendard@v([\d.]+)', T)); ck('S 글꼴 주소가 앱이 쓰는 것과 같은 판', len(fv) == 1, fv)
    rule = lambda s, k: s[s.index(k):s.index('}', s.index(k))] if s.count(k) == 1 else ''      # 꼭 하나뿐인 규칙의 속
    sm = {'들어가기': rule(CL, '.lgv.lgp.lgp.lgp .login.cv .btn-fill{'), '관리 로그인': rule(AD, 'main.login.lgf.lgp .lg .btn.fill{'), '로그인': rule(T, '#cloud-gate.lgp #cg-login{'), '기억하기': rule(T, '#cloud-gate.lgp #cg-remember:checked{')}
    bad = [k for k, v in sm.items() if 'background:#184831 padding-box' not in v or 'border-image' not in v]; ck('S 조각 그림으로 그린 초록 네 곳 뒤에 같은 초록이 깔림', not bad and '.ti-b i{background:linear-gradient(' in CL, bad)
    old = [x for x in ('border:2px solid #C9A227;border-radius:10px;background:#FFFDF6', 'border:1.5px dashed #C9A227', "outline = '2px solid #C9A227'", "borderColor: hasScore ? '#C9A227'") if x in T]
    ck('S 고른 학생 · 빈 칸 · 찾아간 자리 · 누를 차례의 테가 로그인의 황동 줄(옛 겨자색 아님)', not old and '[data-ask] button:focus{outline:2px solid #9D8148}' in B[0], old)
    st = [t for t in re.findall(r'<\w+\b[^>]*\bdata-w="(?:c|cr|d|u|y|ds|ln)"[^>]*>', y) if re.search(r'border-(?:left|top):(?:[2-9]|\d\d)[\d.]*px (?:solid|dashed) (?!transparent)', t)]
    ck('S 한쪽에 색 띠가 있는 판 %d곳은 띠 색을 지키는 표시(data-wb)가 있음' % len(st), len(st) >= 5 and all(' data-wb="' in t for t in st) and ':not([data-wb]){border-color:' in B[0], [t[:120] for t in st if ' data-wb="' not in t][:3])
    ck('S 글 칸과 단추를 고르면 표시가 보임 · 복사가 끝난 단추는 초록 그대로', ':is(.ta,.his-input,.his-select):not([data-cardfont] *):focus{border-color:#154931' in B[0] and '.his-btn:focus-visible{outline:2px solid #9D8148' in B[0] and '[data-w][data-cp-btn][style*="rgb(31, 138, 91)"]{background:#1F8A5B' in B[0])
    ck('S 첫 화면 돋을새김은 오른쪽 칸 아래에 자리가 남을 때만(253px)', '@supports (top:anchor(--w3rl bottom))' in B[0] and '(100% - 253px)*999' in B[0] and B[0].count('relC_') == 2)
    g0 = [(m.start(), s) for s in (T, AD) for m in re.finditer(r'hd[AP]_[12]\.jpg', s)]; kd = [bool(re.search(r"(?:\[data-k3h(?:=\"2\")?\]\{[^{}]*|'assets/lg/)$", s[max(0, i - 160):i])) for i, s in g0]   # 카톡 그림의 초록 머리(§8-333 · 공지 · 통지서 셋) = css 둘 + 그림 엔진 둘
    g = [x for x, k in zip(g0, kd) if not k]; own = [bool(re.search(r'(?:\.z3hd|\.pg-today::before)\{[^{}]*$', s[max(0, i - 160):i])) for i, s in g]
    ck('S 큰 초록 판은 두 앱의 첫 화면 «오늘» 머리에만(%d곳) · 그림을 못 받아도 초록' % len(g), len(g) == 6 and sum(kd) in (0, 4) and all(own) and all(s.count('hdA_1.jpg) 0 0/100% 100% no-repeat #124A33') == 1 for s in (T, AD)) and re.search(r"""'<header class="pgh pg-' \+ tb \+ (?:\(S\.menu [^)]*\) \+ )?'">""", AD) is not None, own)
    cut4 = [tuple(int(x) for x in m) for s in (T, AD) for m in re.findall(r'border-width:0 (\d+)px(?: 0 (\d+)px)?;border-image:url\(assets/lg/hc[BV]_2\.webp\) 0 (\d+)(?: 0 (\d+))? fill', s) for m in [[x or 0 for x in m]]]
    ck('S 3D 단추 %d가지의 조각 폭이 4의 배수(배율 1.25 · 1.5 · 1.75 에서 가는 줄 없음)' % len(cut4), len(cut4) == 3 and all(a % 4 == 0 and b % 4 == 0 and (c, d) == (2 * a, 2 * b) for a, b, c, d in cut4), cut4)
    hb = AD[AD.index('.hc-back{--hb'):AD.index('.login.hb{position')]; ck('S 관리 «히즈어학원» 단추 : 그림 아래 진짜 글자가 살아 있음 · 누른 그림을 미리 받음 · 고대비에서는 그림을 뺌', ';color:#0C4631;' in hb and 'transparent;' not in hb.split('}')[0] and '.hc-back::before{' in hb and 'var(--hbp) -999px 0 no-repeat' in hb and hb.count('hbk_') == 2 and hb.count('hbkp_') == 2 and '@media (forced-colors:active){.hc-back::before,.hc-back::after{display:none}' in hb, hb[:300])
    pair = [('초록 단추 위 글자', '#F7F0DA', '#1C4D36'), ('상아 단추 위 글자', '#174730', '#FCF8EC'), ('벽 위 흐린 글자', '#6B6350', WALL), ('판 위 흐린 글자', '#6B6350', '#FCF9F0'), ('칸 안 글자', '#1A1A18', '#FDFBF5'), ('연녹색 위 글자', '#1F7A4D', '#E9F0E2'), ('고른 줄 위 글자', '#1F7A4D', '#EDF0E3'), ('초록 판 위 인사', '#FFFBEE', '#17563B'), ('초록 판 위 날짜', '#CDD4C1', '#17563B'), ('3D 단추 글자', '#134430', '#FEFEF1')]
    lo = [(n, round(con(a, b), 2)) for n, a, b in pair if con(a, b) < 4.5]; ck('S 재료 위 글자가 읽힘(%d짝 모두 4.5 넘음)' % len(pair), not lo, lo)


# ───────── 화면 ─────────
class Srv(socketserver.ThreadingTCPServer):
    daemon_threads = True

    def handle_error(self, *a):      # 창을 닫을 때 끊긴 그림 받기는 적지 않음
        pass


WL = r"""()=>{ const S=[...document.querySelectorAll('.sc-host>div')].concat([document.documentElement,document.body]);
  for(const e of S){ const c=getComputedStyle(e,'::before'); if(c.content!=='none'&&c.position==='fixed'&&/assets\/lg\/wall_/.test(c.backgroundImage)&&c.display!=='none') return {img:c.backgroundImage.replace(/^.*lg\/(wall_\w+)\.jpg.*$/,'$1'),bg:c.backgroundColor,w:parseFloat(c.width),h:parseFloat(c.height)}; }
  return null; }"""
OVER = r"""()=>{ const w=document.documentElement.clientWidth; let m=document.documentElement.scrollWidth-w;          // 앱이 옆 넘침을 숨겨도 잡음 : 화면 밖으로 나간 판 · 칸 · 단추
  for(const e of document.querySelectorAll('[data-w=c],[data-w=d],[data-w=f],[data-w=g],[data-w=l],.card,.pan,.btn')){ const r=e.getBoundingClientRect(); if(r.width<2||r.height<2||r.left>=w||r.right<=w+1) continue;
    let p=e.parentElement,ok=0; for(;p;p=p.parentElement){ if(/auto|scroll/.test(getComputedStyle(p).overflowX)&&p.scrollWidth>p.clientWidth+1&&p.clientWidth<=w){ ok=1; break; } } if(!ok) m=Math.max(m,Math.round(r.right-w)); }
  return m; }"""
FONT = r"""()=>{ const skip='[data-cardfont],.kio-scr,.kio-res,[data-big]'; const out=new Set();
  for(const e of document.querySelectorAll('.sc-host button,.sc-host input,.sc-host select,.sc-host textarea')){ if(e.closest(skip)||!e.offsetParent) continue; const f=getComputedStyle(e).fontFamily; if(!/HIS UI|EB Garamond|Pretendard/.test(f)) out.add(f.slice(0,40)+' «'+(e.textContent||e.placeholder||'').trim().slice(0,12)+'»'); }
  return [...out].slice(0,6); }"""


def book(b, port):
    p = E.boot(b, port, bulk=None, w=1440, h=900); w = p.evaluate(WL)
    ck('H 벽이 화면 가득 깔림', bool(w) and w['bg'] == 'rgb(248, 244, 229)' and w['w'] >= 1439 and w['h'] >= 899, w)
    p.emulate_media(media='print'); w2 = p.evaluate(WL); p.emulate_media(media='screen'); ck('H 인쇄에는 벽이 안 찍힘', w2 is None, w2)
    bad = []; ft = set()
    for vw, vh in ((1440, 900), (1280, 800), (390, 844)):
        p.set_viewport_size({'width': vw, 'height': vh})
        for t in ('오늘', '학생일지', '선생일지', '학원일지'):
            p.evaluate("(t)=>{const e=[...document.querySelectorAll('nav button,header button')].filter(x=>x.offsetParent&&x.textContent.trim()===t); if(e.length)e[0].click();}", t); p.wait_for_timeout(450)
            o = p.evaluate(OVER); ft |= set(p.evaluate(FONT))
            if o > 1: bad.append((vw, t, o))
    ck('H 네 탭 × 세 너비에서 옆으로 안 넘침', not bad, bad); ck('H 단추 · 칸 글꼴이 컴퓨터 기본 글꼴로 안 빠짐', not ft, sorted(ft))
    p.set_viewport_size({'width': 1440, 'height': 900})
    c = p.evaluate(r"""()=>{ const d=document.createElement('div'); d.setAttribute('data-cardfont','1'); document.querySelector('.sc-host>div').appendChild(d); const f=(e)=>{const s=getComputedStyle(e);return [s.getPropertyValue('--green-50').trim(),s.getPropertyValue('--green-200').trim(),s.getPropertyValue('--font-sans').trim().slice(0,14)];}; const o=[f(d),f(d.parentElement),f(document.documentElement)]; d.remove(); return o; }""")
    ck('H 카드 안 색 변수는 원래 값 · 글꼴은 카드 글꼴', c[0][:2] == c[2][:2] and c[1][0] != c[0][0] and 'HIS Card Sans' in c[0][2] and 'HIS UI' in c[1][2], c)
    go = lambda t: (p.evaluate("(t)=>{const e=[...document.querySelectorAll('nav button,header button')].filter(x=>x.offsetParent&&x.textContent.trim()===t); if(e.length)e[0].click();}", t), p.wait_for_timeout(500))
    go('오늘'); rl = []
    for vh in (720, 1000):
        p.set_viewport_size({'width': 1440, 'height': vh}); p.wait_for_timeout(250)
        rl.append(p.evaluate(r"""()=>{const w=document.querySelector('.home-wrap'),l=document.querySelector('.home-rail>:last-child'); if(!w||!l) return null; const a=getComputedStyle(w,'::after'); return [Math.round(innerHeight-l.getBoundingClientRect().bottom-14),Math.round(parseFloat(a.height)),a.position,CSS.supports('top','anchor(--x bottom)')];}"""))
    z = p.evaluate(r"""()=>{const r=(s)=>{const e=document.querySelector(s); if(!e) return null; const b=e.getBoundingClientRect(); return [b.left,b.top,b.right,b.bottom,b.width,b.height].map(Math.round)};return [r('.z3hd'),r('.hc-hi>a.hc-pill .hc-pv')];}""")
    ck('H «오늘» 초록 판은 114 를 안 넘고, «히즈클래스» 단추(160×52 이상)가 그 안에 듦', bool(z[0]) and z[0][5] <= 114 and (not z[1] or (z[1][4] >= 160 and z[1][5] >= 52 and z[1][1] > z[0][1] and z[1][3] < z[0][3] and z[1][2] < z[0][2])), z)
    ck('H 첫 화면 돋을새김 자리는 늘 오른쪽 칸 바로 아래부터', all(v and (not v[3] or (v[2] == 'fixed' and abs(v[0] - v[1]) <= 2)) for v in rl), rl)
    p.set_viewport_size({'width': 1440, 'height': 900}); p.evaluate(E.GO, 'C1'); p.wait_for_timeout(1500)      # 일간 글 칸이 있는 자리
    f = p.evaluate(r"""()=>{const o=[];for(const e of [...document.querySelectorAll('.sc-host textarea,.sc-host .his-input')].filter(x=>x.offsetParent&&!x.closest('[data-cardfont]')).slice(0,6)){const a=getComputedStyle(e),b0=a.boxShadow+a.borderTopColor;e.focus();const n=getComputedStyle(e);o.push(b0!==n.boxShadow+n.borderTopColor);e.blur();}return o;}""")
    ck('H 글 칸을 고르면 테가 바뀜(%d칸)' % len(f), len(f) >= 2 and all(f), f)
    ck('H 오류 없음', not p.errs, p.errs); p.context.close()
    c = b.new_context(viewport={'width': 1440, 'height': 900}, service_workers='block', locale='ko-KR', timezone_id='Asia/Seoul'); c.route(re.compile(r'https://[^/]*supabase\.co/.*|.*/assets/lg/.*'), lambda r: r.abort())
    q = c.new_page(); q.clock.install(time='2026-12-22T17:40:00+09:00'); q.goto('http://127.0.0.1:%d/index.html' % port); q.wait_for_timeout(3000)
    for _ in range(12):
        if q.evaluate(E.FIBER): break
        q.wait_for_timeout(500)
    q.evaluate(E.SEED); q.wait_for_timeout(900); w = q.evaluate(WL); ck('H 그림을 하나도 못 받아도 벽 색 바탕 그대로', bool(w) and w['bg'] == 'rgb(248, 244, 229)', w); c.close()


def seam(b, port):
    """폰 배율 2.75 에서 «들어가기» 단추 왼쪽(글자 없는 곳)에 이웃 줄과 혼자 다른 가로줄 · 세로줄이 없는가"""
    try:
        import io, numpy as np; from PIL import Image
    except ImportError:
        E.skip('C 폰 배율 2.75 에서 들어가기 단추에 이음매 줄이 없음', '그림 읽는 도구(PIL · numpy)가 없음'); return
    c = b.new_context(viewport={'width': 393, 'height': 873}, device_scale_factor=2.75, service_workers='block', locale='ko-KR'); c.route(re.compile(r'https://[^/]*supabase\.co/.*'), lambda r: r.abort())
    p = c.new_page(); p.goto('http://127.0.0.1:%d/class.html' % port); p.wait_for_selector('#lgBtn'); p.wait_for_function("()=>/ lgp /.test(' '+(document.querySelector('.lgv')||{className:''}).className+' ')", timeout=15000); p.wait_for_timeout(500)
    r = p.locator('#lgBtn').bounding_box(); a = np.asarray(Image.open(io.BytesIO(p.screenshot(clip={'x': r['x'] + 14, 'y': r['y'] + 6, 'width': r['width'] * .22, 'height': r['height'] - 12}))).convert('L')).astype(float); c.close()
    o = [(('가로', '세로')[k], i, round(float(np.median(g[i] - (g[i - 2] + g[i + 2]) / 2)), 1)) for k, g in enumerate((a, a.T)) for i in range(2, g.shape[0] - 2) if abs(np.median(g[i] - (g[i - 2] + g[i + 2]) / 2)) >= 3]
    ck('C 폰 배율 2.75 에서 들어가기 단추에 이음매 줄이 없음', a.mean() < 90 and not o, (round(float(a.mean())), o[:4]))


def student(b, port):
    seam(b, port)
    for w, h, dk in ((390, 844, False), (1280, 800, False), (390, 844, True)):
        c = b.new_context(viewport={'width': w, 'height': h}, service_workers='block', locale='ko-KR', timezone_id='Asia/Seoul', color_scheme='dark' if dk else 'light'); c.route(re.compile(r'https://[^/]*supabase\.co/.*'), lambda r: r.abort())
        if dk: c.add_init_script("try{localStorage.setItem('lec-dk','dark');localStorage.setItem('hisclass-dk','dark')}catch(e){}")
        p = c.new_page(); er = []; p.on('pageerror', lambda e: er.append(str(e)[:160])); p.goto('http://127.0.0.1:%d/class.html?demo=1&fake=1&t=1&jn=1&hk=1&vo=1&nt=1&lis=1' % port); p.wait_for_selector('#lgName'); p.fill('#lgName', '김하늘'); p.fill('#lgPin', '1234'); p.click('#lgBtn')
        p.wait_for_timeout(700)
        for a in p.query_selector_all('[data-act="agree"]'): a.click()
        p.wait_for_selector('[data-act=jr]', timeout=20000); p.wait_for_timeout(900)
        if dk and not p.evaluate("()=>/ dk /.test(' '+document.documentElement.className+' ')"): p.evaluate("()=>{window.__hisDk&&window.__hisDk.set('on')}"); p.wait_for_timeout(500)
        d = p.evaluate("()=>/ dk /.test(' '+document.documentElement.className+' ')"); x = p.evaluate(WL)
        if dk:
            ck('C 먹빛 화면에는 벽이 없음', d and x is None, (d, x))
        else:
            ck('C %d 너비: 벽이 깔림' % w, bool(x) and x['bg'] == 'rgb(248, 244, 229)' and not d, (x, d)); ck('C %d 너비: 옆으로 안 넘침 · 오류 없음' % w, p.evaluate(OVER) <= 1 and not er, (p.evaluate(OVER), er))
            p.emulate_media(media='print'); ck('C %d 너비: 인쇄에는 벽이 안 찍힘' % w, p.evaluate(WL) is None)
        c.close()


def back(b, port):
    """관리 맨 위 «히즈어학원» 단추(§8-327). 몸 121×36(폰은 누르는 높이 44) · 왼쪽 끝 = 메뉴 판 왼쪽 끝 · 글자는 그림 아래에 그대로 있어야 함"""
    q = r"""()=>{const e=document.querySelector('.hc-back');if(!e)return null;const r=e.getBoundingClientRect(),m=document.querySelector('.side .tabs .ni'),l=document.querySelector('.brand'),g=document.createRange();g.selectNodeContents(e.querySelector('span'));const t=g.getBoundingClientRect(),z=v=>Math.round(v*10)/10;
      return {크기:[z(r.width),z(r.height)],왼쪽차이:m?z(m.getBoundingClientRect().left-r.left):null,로고까지:l?z(l.querySelector('svg').getBoundingClientRect().top-r.bottom):null,글자:[z(t.left-r.left),z(r.right-t.right)],위:z(r.top),그림:(getComputedStyle(e,'::after').backgroundImage.match(/hbkp?_[23]\.webp/)||[''])[0],색:getComputedStyle(e).color}}"""
    home = re.compile(r'^http://127\.0\.0\.1:\d+/$')
    for w, h, d, pic in ((1440, 900, 1.25, 'hbk_2.webp'), (390, 844, 3, 'hbk_3.webp')):
        m = w < 761
        for nopic in (False, True):
            c = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=d, has_touch=m, is_mobile=m, service_workers='block', locale='ko-KR', timezone_id='Asia/Seoul'); c.route(re.compile(r'https://[^/]*supabase\.co/.*'), lambda r: r.abort()); c.route(home, lambda r: r.fulfill(status=200, content_type='text/html', body='<title>book</title>'))
            if nopic: c.route('**/assets/lg/*', lambda r: r.abort())
            p = c.new_page(); got = []; p.on('response', lambda r: got.append(r.url.rsplit('/', 1)[1]) if '/hbk' in r.url and r.status == 200 else None); p.goto('http://127.0.0.1:%d/class-admin.html?demo=1&lis=1' % port); p.wait_for_selector('nav.tabs', timeout=30000); p.wait_for_timeout(600); x = p.evaluate(q)
            ok = bool(x) and x['크기'] == [121, 44 if m else 36] and x['왼쪽차이'] == 0 and x['로고까지'] >= 9 and 34 <= x['글자'][0] <= 40 and x['글자'][1] >= 8 and x['색'] == 'rgb(12, 70, 49)'
            if nopic:
                ck('G %d 너비: 그림을 못 받아도 «히즈어학원» 글자와 자리가 그대로' % w, ok and not got, (x, got)); c.close(); continue
            ck('G %d 너비: «히즈어학원» 단추가 제자리 · 보통과 누른 그림을 다 받음' % w, ok and x['그림'] == pic and sorted(got) == sorted([pic, pic.replace('hbk_', 'hbkp_')]), (x, got))
            p.locator('.hc-back').click(); p.wait_for_url(home, timeout=9000); ck('G %d 너비: 누르면 히즈북스로 돌아감' % w, p.title() == 'book', p.url)
            p.goto('http://127.0.0.1:%d/class-admin.html?demo=1&lis=1&w=t' % port); p.wait_for_selector('nav.tabs', timeout=30000); n = p.locator('.hc-back').count(); ck('G %d 너비: 새 탭으로 열었을 때 %s' % (w, '단추가 없음(폰은 탭을 닫으면 됨)' if m else '단추가 있음'), n == (0 if m else 1), n); c.close()
    c = b.new_context(viewport={'width': 320, 'height': 568}, device_scale_factor=2, has_touch=True, is_mobile=True, service_workers='block', locale='ko-KR'); c.route(re.compile(r'https://[^/]*supabase\.co/.*'), lambda r: r.abort()); p = c.new_page(); p.goto('http://127.0.0.1:%d/class-admin.html' % port); p.wait_for_selector('main.login .hc-back', timeout=30000); x = p.evaluate(q)
    ck('G 작은 폰 로그인: 단추가 로고에 닿지 않게 맨 위로', bool(x) and x['위'] == 0 and p.evaluate(OVER) <= 1, x); c.close()


def admin(b, port):
    for w, h in ((1440, 900), (390, 844)):
        c = b.new_context(viewport={'width': w, 'height': h}, service_workers='block', locale='ko-KR', timezone_id='Asia/Seoul'); c.route(re.compile(r'https://[^/]*supabase\.co/.*'), lambda r: r.abort())
        p = c.new_page(); er = []; p.on('pageerror', lambda e: er.append(str(e)[:160])); p.goto('http://127.0.0.1:%d/class-admin.html?demo=1&lis=1' % port); p.wait_for_selector('nav.tabs', timeout=30000); p.wait_for_timeout(900); x = p.evaluate(WL)
        ck('G %d 너비: 벽이 깔림 · 옆으로 안 넘침 · 오류 없음' % w, bool(x) and x['bg'] == 'rgb(248, 244, 229)' and p.evaluate(OVER) <= 1 and not er, (x, p.evaluate(OVER), er))
        q = r"""()=>{const e=document.querySelector('.pgh'),b=e.querySelector('h1').getBoundingClientRect(),s=getComputedStyle(e,'::before');return [s.content!=='none'&&/hd[AP]_/.test(s.backgroundImage),Math.round(b.left),Math.round(b.top)]}"""
        if w > 760:
            g = [p.evaluate(q)]; p.locator('nav.tabs [data-v=lec]').locator('visible=true').first.click(); p.wait_for_timeout(500); g.append(p.evaluate(q)); p.locator('nav.tabs [data-v=today]').locator('visible=true').first.click(); p.wait_for_timeout(400)
            ck('G 초록 판은 «오늘»에만 · 다른 쪽으로 옮겨도 제목 자리가 그대로', g[0][0] and not g[1][0] and g[0][1:] == g[1][1:], g)
        p.emulate_media(media='print'); ck('G %d 너비: 인쇄에는 벽이 안 찍힘' % w, p.evaluate(WL) is None); c.close()
    back(b, port)


def run():
    print('=' * 60); print(' 안쪽 화면 — 로그인과 한 벌 (his-in3d)'); print('=' * 60)
    static()
    if not A.static:
        from playwright.sync_api import sync_playwright
        srv = Srv(('127.0.0.1', 0), functools.partial(E.Quiet, directory=ROOT)); threading.Thread(target=srv.serve_forever, daemon=True).start()
        with sync_playwright() as pw:
            b = pw.chromium.launch(args=['--disable-audio-output'])
            try:
                for k, f in (('h', book), ('c', student), ('g', admin)):
                    if k in A.only.split(','):
                        try:
                            f(b, srv.server_address[1])
                        except Exception as ex:
                            ck('%s 가 끝까지 돌지 못함' % k.upper(), False, repr(ex))
            finally:
                b.close()
        srv.shutdown()
    print('-' * 60)
    print(' %s — %d개 중 실패 %d개%s' % ('통과' if all(R) else '실패', len(R), R.count(False), ' (글만 봄 · 화면 검사는 안 돌림)' if A.static else ''))
    return 0 if all(R) else 1


if __name__ == '__main__':
    sys.exit(run())
