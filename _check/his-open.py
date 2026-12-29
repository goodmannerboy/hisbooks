# -*- coding: utf-8 -*-
"""
여는 화면 (his-open) — §8-325
-----------------------------
앱을 켜는 1~3초 동안 «벽 + 3D 로고 + 문장» 한 장면만 보이고 그대로 앱으로 이어지는지.

왜: 2026-12-28 원장님 «로그인 화면 … 생각했던거랑 다르게 나왔는데». 이미 로그인된 기기(원장님 폰 · 선생님 PC)는 로그인 그림을
받지 않으므로, 켤 때마다 «빈 화면 → 그림 없는 로그인 칸 → 옛 첫 그림(작은 로고) → 앱» 네 화면이 2초 안에 지나갔다.

  S 글    — 바깥 틀 · 로그인 칸 · 앱 첫 그림이 같은 꾸밈 · 미리 받는 그림 목록이 로그인 칸과 같음 · 판 번호 읽는 자리(첫 8KB)는 그대로
  A 켜기  — 로그인된 기기: 로그인 칸이 한 번도 안 보임 · 로고 자리가 끝까지 같음 · 한 번 보인 로고가 앱이 뜰 때까지 안 사라짐
  B 막힘  — 그림을 못 받으면 같은 자리에 평면 로고 · 클라우드가 늦으면 «데이터 불러오는 중» · 못 열면 안내 글(문장과 안 겹침)
  C 로그인 — 그림 없는 칸이 먼저 번쩍이지 않음 · 비밀번호 칸에 커서 · 틀리면 칸 그대로 · 맞으면 장면으로 넘어가 앱
             로그인한 뒤 클라우드가 막히면 칸이 되돌아와 다시 누를 수 있음 · 뺀 아이디는 안내 뒤 로그인 칸으로

    py _check/his-open.py --static       # 글만(1초)
    py _check/his-open.py                # 글 + 화면(1분쯤)
    py _check/his-open.py --only a       # a · b · c 가운데 고른 것만(여럿을 한꺼번에 돌릴 때)
    py _check/his-open.py --only a --wk  # 아이폰 엔진으로

실제 클라우드에는 아무것도 보내지 않는다(가짜 클라우드 = his-storm). 이름은 모두 지어낸 것.
"""
import argparse, importlib.util, json, os, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
ap = argparse.ArgumentParser(); ap.add_argument('--static', action='store_true'); ap.add_argument('--only', default='a,b,c'); ap.add_argument('--wk', action='store_true'); ap.add_argument('--index'); A = ap.parse_args(); sys.argv = [sys.argv[0]]
_s = importlib.util.spec_from_file_location('his_storm', os.path.join(HERE, 'his-storm.py')); ST = importlib.util.module_from_spec(_s); _s.loader.exec_module(ST)
if A.index: ST.INDEX = os.path.abspath(A.index)
BAD = []


def ck(name, ok, more=''):
    print(('  ok ' if ok else 'FAIL ') + name + ('' if ok else '  ← %s' % (more,)), flush=True)
    if not ok: BAD.append(name)


RAW = open(ST.INDEX, encoding='utf-8', newline='').read()
_i = RAW.index('<script type="__bundler/template"'); _j = RAW.index('>', _i) + 1; T = json.loads(RAW[_j:RAW.index('</script>', _j)].strip()); HEAD = RAW[:RAW.index('<script type="__bundler/manifest"')]


def static():
    m = re.search(r'html\{--hw:360px\}.*?@media \(prefers-reduced-motion:reduce\)\{\.hisop i\{transition:none\}\}', HEAD)
    sc = m.group(0) if m else ''
    ck('S 바깥 틀과 앱의 장면 꾸밈이 글자까지 같음', bool(sc) and T.count(sc) == 1 and HEAD.count(sc) == 1)
    ck('S 장면 꾸밈에 오래된 TV 브라우저가 모르는 것 없음', sc and not re.search(r'clamp\(|min\(\d|max\(|inset:|:has\(|image-set|[0-9][sdl]v[hw]\b', sc))
    hop = '<div class="hisop" aria-hidden="true"><i class="hisop-l"></i><i class="hisop-s"></i></div>'
    ck('S 장면이 세 자리에 하나씩(바깥 틀 · 로그인 칸 · 앱 첫 그림)', HEAD.count('<div id="__bundler_thumbnail">' + hop) == 1 and T.count('<div id="cloud-gate" class="op">\n  ' + hop) == 1 and len(re.findall(r'<div id="his-splash" [^>]*background:#F8F4E5;">' + re.escape(hop) + '</div>', T)) == 1)
    ck('S 바깥 틀에 여는 스크립트가 있음', '/*his-open*/' in HEAD)
    if '/*his-open*/' not in HEAD: return
    js = HEAD[HEAD.index('/*his-open*/'):]; js = js[:js.index('</script>')]
    ck('S 바깥 스크립트는 옛 문법만(TV)', not re.search(r'=>|\blet\b|\bconst\b|`|\?\.|\?\?|async', js))
    norm = lambda s: re.sub(r'\s', '', s)
    a = re.search(r"\['(?:sh_a\.webp|wall_h_2\.jpg)'.*?'ck1_2\.webp'\]", js); g = T[T.index('function lgPics(){'):]; b = re.search(r"\['(?:sh_a\.webp|wall_h_2\.jpg)'.*?'ck1_2\.webp'\]", g[:g.index('window.__hisLg = keep;')], re.S)
    ck('S 바깥에서 미리 받는 그림 = 로그인 칸이 쓰는 그림', bool(a and b) and norm(a.group(0)) == norm(b.group(0)), (a and a.group(0)[:80], b and b.group(0)[:80]))
    ck('S 벽은 앱 안쪽 벽과 같은 파일', "ph?'wall_h_2.jpg':q('(min-resolution:1.06dppx)')?'wall_w_2.jpg':'wall_w_1.jpg'" in js and 'min-resolution:1.06dppx){:root{--w3-wl:url(assets/lg/wall_w_2.jpg)' in T)
    v = '<meta name="viewport" content="width=device-width, initial-scale=1">'
    ck('S 바깥 틀에도 폰 화면 너비 지정(앱과 같은 것) · 스크립트보다 앞', HEAD.count(v) == 1 and v in T[:400] and HEAD.index(v) < HEAD.index('/*his-open*/'))
    f = re.search(r'v\d+\.\d+', RAW); lab = re.search(r'id="cg-version">(v33\.\d{3})<', T)
    ck('S 새 판 확인이 읽는 첫 판 번호는 그대로(첫 8KB 안 · 화면의 판 번호와 같음)', bool(f and lab) and len(RAW[:f.end()].encode('utf-8')) < 8191 and f.group(0) == lab.group(1), (f and f.group(0), lab and lab.group(1)))
    out = HEAD[HEAD.index('<style>\n    * {'):HEAD.index('</style>', HEAD.index('<style>\n    * {'))]
    ck('S 옛 바탕색(F4ECD7)이 여는 길에 안 남음', 'F4ECD7' not in out.upper() and not re.search(r'his-splash"[^>]*F4ECD7', T, re.I))
    ck('S 바꿔 끼우기 바로 앞에서 장면을 이어받음', re.search(r'__hisOp\.st\(doc\); \}[^\n]*\*/ document\.documentElement\.replaceWith\(doc\.documentElement\);\n', RAW) is not None and '__bundler/template' in RAW.split('\n')[216])


# ───────── 화면 ─────────
AUTH = r"""auth: { getSession: function () { var t = null; try { t = JSON.parse(localStorage.getItem('sb-test-auth-token') || 'null'); } catch (e) {} return Promise.resolve({ data: { session: t }, error: null }); },
            signOut: function () { try { localStorage.removeItem('sb-test-auth-token'); } catch (e) {} return Promise.resolve({ error: null }); },
            signInWithPassword: function (q) { return new Promise(function (ok) { setTimeout(function () { if (q.password !== 'right') return ok({ data: { session: null }, error: { message: 'Invalid login credentials' } });
              var s = { user: { email: q.email, user_metadata: {} } }; localStorage.setItem('sb-test-auth-token', JSON.stringify(s)); ok({ data: { session: s }, error: null }); }, 120); }); } } }; } };"""
_a = ST.FAKE_LIB.index('auth: { getSession'); _b = ST.FAKE_LIB.index('} }; } };', _a) + len('} }; } };'); LIB = ST.FAKE_LIB[:_a] + AUTH + ST.FAKE_LIB[_b:]

LOOK = r"""(function(){ if (window.__tl) return; window.__tl = []; var last = ''; function look(){ try {
  var q = function(s){ return document.querySelector(s); }, g = q('#cloud-gate'), s = q('#his-splash'), o = q('div#__bundler_thumbnail'), r = { k: '', l: '', o: 0, b: '', m: '', u: '' }, box = null;
  var vis = function(e){ if (!e) return false; var c = getComputedStyle(e); return c.display !== 'none' && c.visibility !== 'hidden' && e.getClientRects().length > 0; };
  if (vis(g)){ r.k = '관문'; box = g; r.f = vis(q('#cg-email')) ? 1 : 0; r.p = /\blgp\b/.test(g.className) ? 1 : 0; } else if (vis(s)){ r.k = '첫그림'; box = s; if (s.style.opacity === '0') r.k = '걷힘'; }
  else if (vis(o)){ r.k = '바깥'; box = o; } else r.k = q('.sc-host') ? '앱' : '빈';
  var l = box && box.querySelector('.hisop-l');
  if (l && vis(l)){ var y = l.getBoundingClientRect(), c = getComputedStyle(l); r.l = [y.left, y.top, y.width].map(function(x){ return Math.round(x * 10) / 10; }).join(','); r.o = parseFloat(c.opacity) > 0 ? 1 : 0; r.b = c.backgroundImage === 'none' ? '' : (c.backgroundImage.indexOf('data:') > 0 ? '평면' : '3D'); }
  var u = q('#cloud-gate-sub'), m = q('#cg-msg'); if (box === g){ if (u && u.textContent && vis(u) && parseFloat(getComputedStyle(u).opacity) > 0) r.u = u.textContent; if (m && m.textContent && vis(m)) r.m = m.textContent; }
  var w = JSON.stringify(r); if (w !== last){ last = w; r.t = Math.round(performance.now()); window.__tl.push(r); try { var a = JSON.parse(sessionStorage.getItem('__tlx') || '[]'); a.push(r); sessionStorage.setItem('__tlx', JSON.stringify(a)); } catch (e) {} } } catch (e) {} requestAnimationFrame(look); }
  requestAnimationFrame(look); })();"""


class Cloud(ST.Cloud):
    slow = 0.12; down = False

    def handle(self, b):
        time.sleep(self.slow)
        return {'data': None, 'error': {'message': 'upstream connect error', 'code': '503'}} if self.down else ST.Cloud.handle(self, b)


def opened(br, w, h, d, m, tok, nopic=False, slow=0.12, down=False, tweak=None):
    cl = Cloud(); cl.slow = slow; cl.down = down; sd = ST.seed(); (tweak or (lambda x: None))(sd); cl.rows['main'] = {'data': ST.jsonb_norm(sd), 'updated_at': ST.SEED_TS, 'client_id': 'seed'}
    srv = ST.serve(cl); srv.handle_error = lambda *a: None; host = '127.0.0.1:%d' % srv.server_address[1]
    c = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=d, has_touch=bool(m), is_mobile=bool(m), service_workers='block', locale='ko-KR')
    ls = {'__DEV': 'A', 'his-user-v1': '관리자', '__his_remember': '1', '__his_id': 'benjamin'}
    if tok: ls['sb-test-auth-token'] = json.dumps({'user': {'email': (tok if isinstance(tok, str) else 'benjamin@his.kr'), 'user_metadata': {}}})
    c.add_init_script("(function(){try{if(localStorage.getItem('__seeded')==='1')return;var m=%s;for(var k in m)localStorage.setItem(k,m[k]);localStorage.setItem('__seeded','1');}catch(e){}})();" % json.dumps(ls, ensure_ascii=False))
    c.add_init_script(LOOK); p = c.new_page(); p.errs = []; p.lg = []; p.on('pageerror', lambda e: p.errs.append(str(e)[:160]))

    def rt(r):
        u = r.request.url
        if '/vendor-supabase' in u: return r.fulfill(status=200, body=LIB, content_type='text/javascript')
        if '/assets/lg/' in u:
            p.lg.append(u.rsplit('/', 1)[1])
            if nopic: return r.abort()
        if host in u or u.startswith(('data:', 'blob:')) or 'unpkg.com/react' in u: return r.continue_()
        r.fulfill(status=200, body='', content_type=('text/css' if ('.css' in u or 'css2' in u) else 'text/javascript'))
    c.route('**/*', rt); p.cl, p.srv = cl, srv; p.goto('http://%s/' % host, wait_until='commit'); return p


def tl(p):
    try: return p.evaluate('()=>window.__tl||[]')
    except Exception: return []


def until(p, f, sec):
    t = time.time() + sec
    while time.time() < t:
        x = tl(p)
        if x and f(x): return x
        p.wait_for_timeout(80)
    return tl(p)


def shut(p): p.context.close(); p.srv.shutdown()


def login(p):
    """로그인 단추 누르기 — 컴퓨터가 바쁘면 아이폰 엔진이 누름의 답을 안 주는 때가 있어, 이미 눌렸으면 그대로 감"""
    try: p.click('#cg-login', timeout=8000)
    except Exception:
        if not [r for r in p.evaluate("()=>JSON.parse(sessionStorage.getItem('__tlx')||'[]')")[-6:] if '로그인 중' in r['m'] or r['k'] != '관문']: raise


def appup(x): return x[-1]['k'] == '앱'


SIZES = ((1536, 730, 1.25, 0), (390, 844, 3, 1), (1180, 820, 2, 0))


def lane_a(br):
    for w, h, d, m in SIZES:
        nm = 'A %d×%d ' % (w, h)
        for go in range(3):   # 컴퓨터가 바빠 그림이 1초 넘게 늦으면 평면으로 넘어가는 것이 정한 대로라 다시 엶(세 번 다 평면이면 틀림)
            p = opened(br, w, h, d, m, True); x = until(p, appup, 20)
            if go == 2 or not [r for r in x if r['b'] == '평면'] and '걷힘' in {r['k'] for r in x}: break
            print('     (%s 다시 엶: %s)' % (nm.strip(), ' '.join('%s%s@%s' % (r['k'], r['b'], r['t']) for r in x))); shut(p)
        ck(nm + '앱이 열림 · 오류 없음', bool(x) and appup(x) and not p.errs, (x[-1:] , p.errs[:2]))
        ck(nm + '로그인 칸이 한 번도 안 보임', not [r for r in x if r.get('f')], [r for r in x if r.get('f')][:1])
        at = {r['l'] for r in x if r['l']}; ck(nm + '로고 자리가 끝까지 같음(바깥 틀 · 로그인 칸 · 앱 첫 그림)', len(at) == 1 and {'관문', '걷힘'} <= {r['k'] for r in x}, at)
        s = [i for i, r in enumerate(x) if r['o'] and r['b'] == '3D']; e = [i for i, r in enumerate(x) if r['k'] in ('걷힘', '앱')]
        ck(nm + '한 번 보인 3D 로고가 앱이 뜰 때까지 안 사라짐', bool(s and e) and all(r['o'] and r['b'] == '3D' for r in x[s[0]:e[0]]), x[s[0]:e[0]] if s and e else x[-3:])
        ck(nm + '옛 첫 그림 · 빈 화면이 사이에 안 낌', not [r for r in x[1:] if r['k'] == '빈' or (r['k'] in ('첫그림', '바깥', '관문') and not r['l'])], [r['k'] for r in x])
        # wall_p_2.jpg 는 카톡으로 보내는 그림의 벽으로도 씀(_k3Load · §8-333) — 나머지 로그인 그림은 그대로 안 받아야 함
        only = {f for f in p.lg if re.match(r'(ttl|fld|btn|btd|ck[g1]|wall_p|wallr|sv_|sh_|relm)', f) and f != 'wall_p_2.jpg'}; ck(nm + '로그인 칸 그림은 안 받음', not only, only)
        p.wait_for_timeout(700); ck(nm + '첫 그림이 치워짐', p.evaluate("()=>!document.getElementById('his-splash')"))
        shut(p)


def under(p, sel):
    """안내 글이 문장 아래에 · 화면 안에 있나"""
    return p.evaluate("(s)=>{ const a=document.querySelector('#cloud-gate .hisop-s').getBoundingClientRect(), b=document.querySelector(s).getBoundingClientRect(); return b.height>8 && b.top>=a.bottom && b.bottom<=innerHeight && b.left>=0 && b.right<=innerWidth; }", sel)


def lane_b(br):
    for w, h, d, m in SIZES[:2]:
        nm = 'B %d×%d ' % (w, h)
        p = opened(br, w, h, d, m, True, nopic=True, slow=0.5); x = until(p, appup, 20)
        fl = [r for r in x if r['o']]; ck(nm + '그림을 못 받으면 같은 자리에 평면 로고 · 앱은 그대로 열림', bool(fl) and all(r['b'] == '평면' for r in fl) and len({r['l'] for r in x if r['l']}) == 1 and appup(x) and not p.errs, (fl[:2], x[-1:], p.errs[:1]))
        shut(p)
        p = opened(br, w, h, d, m, True, slow=2.6); x = until(p, lambda x: x[-1]['u'], 9); u = [r for r in x if r['u']]; g = [r for r in x if r['k'] == '관문']
        ck(nm + '클라우드가 늦으면 조금 뒤 «데이터 불러오는 중»(문장 아래)', bool(u and g) and u[0]['t'] - g[0]['t'] >= 1300 and under(p, '#cloud-gate-sub'), (u[:1], g[:1]))
        shut(p)
        p = opened(br, w, h, d, m, True, down=True); x = until(p, lambda x: x[-1]['m'], 12)
        ck(nm + '못 열면 안내 글이 장면 안에(로그인 칸은 안 나옴)', bool(x and x[-1]['m']) and not x[-1]['f'] and x[-1]['o'] and under(p, '#cg-msg'), x[-1:]); shut(p)


def lane_c(br):
    for w, h, d, m in SIZES[:2]:
        nm = 'C %d×%d ' % (w, h); p = opened(br, w, h, d, m, False); x = until(p, lambda x: x[-1].get('f') and x[-1].get('p'), 15)
        fm = [r for r in x if r.get('f')]; ck(nm + '로그인 칸은 3D 그림과 함께 한 번에 나타남(그림 없는 칸이 먼저 안 번쩍임)', bool(fm) and all(r.get('p') for r in fm) and not [r for r in x if r['o']], x[-3:])
        p.wait_for_timeout(500); ck(nm + '아이디가 채워져 있고 비밀번호 칸에 커서', p.evaluate("()=>document.activeElement.id==='cg-pw' && document.getElementById('cg-email').value==='benjamin'"))
        p.fill('#cg-pw', 'wrong'); login(p); x = until(p, lambda x: '올바르지' in x[-1]['m'], 6); ck(nm + '틀리면 칸 그대로 안내', bool(x) and '올바르지' in x[-1]['m'] and x[-1].get('f') == 1, x[-1:])
        p.wait_for_timeout(300); p.cl.slow = 0.35; p.fill('#cg-pw', 'right'); n = len(tl(p)); login(p); x = until(p, appup, 20)
        y = p.evaluate("()=>JSON.parse(sessionStorage.getItem('__tlx')||'[]')"); i = max([k for k, r in enumerate(y) if '로그인 중' in r['m']] or [0]); z = y[i + 1:]; s = [k for k, r in enumerate(z) if r['o'] and r['b'] == '3D' and r['k'] == '관문']
        ck(nm + '맞으면 칸이 여는 화면으로 넘어가 앱까지 이어짐', bool(s) and appup(x) and not [r for r in z[s[0]:] if r.get('f')] and not p.errs, ([(r['k'], r.get('f'), r['o'], r['m'][:12]) for r in z][:12], p.errs[:1])); shut(p)
    w, h, d, m = SIZES[1]
    p = opened(br, w, h, d, m, False); until(p, lambda x: x[-1].get('f') and x[-1].get('p'), 15); p.wait_for_timeout(400); p.cl.down = True; p.fill('#cg-pw', 'right'); login(p)
    x = until(p, lambda x: x[-1]['m'] and '성공' not in x[-1]['m'] and '로그인 중' not in x[-1]['m'], 8); ck('C 로그인한 뒤 클라우드가 막히면 칸이 돌아와 안내', bool(x) and x[-1].get('f') == 1 and x[-1]['m'], x[-1:])
    p.cl.down = False; login(p); x = until(p, appup, 20); ck('C 그대로 다시 누르면 열림', bool(x) and appup(x), x[-1:]); shut(p)
    p = opened(br, w, h, d, m, False, nopic=True); x = until(p, lambda x: x[-1].get('f'), 15); g = [r for r in x if r['k'] == '관문']; f = [r for r in x if r.get('f')]
    ck('C 그림을 못 받아도 로그인 칸이 2.3초 안에 나타남', bool(f and g) and f[0]['t'] - g[0]['t'] < 2300, (g[:1], f[:1])); shut(p)

    def gone(sd): sd.setdefault('teacherAccounts', {})['gone'] = {'name': '빠진이', 'del': 1}
    p = opened(br, w, h, d, m, 'gone@his.kr', tweak=gone); x = until(p, lambda x: x[-1].get('f') and x[-1]['m'], 15); y = p.evaluate("()=>JSON.parse(sessionStorage.getItem('__tlx')||'[]')")
    a = [r for r in y if '목록에서 빠진' in r['m']]; ck('C 뺀 아이디: 앱이 안 열리고 로그인 칸에서 안내', bool(a) and a[-1].get('f') == 1 and x[-1].get('f') == 1 and not [r for r in y if r['k'] in ('앱', '첫그림', '걷힘')], [(r['k'], r.get('f'), r['m'][:10]) for r in y][-6:]); shut(p)


static()
if not A.static:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        br = (pw.webkit if A.wk else pw.chromium).launch()
        for k, f in (('a', lane_a), ('b', lane_b), ('c', lane_c)):
            if k in A.only.split(','): f(br)
        br.close()
print('\n' + ('문제 없음' if not BAD else '문제 %d: %s' % (len(BAD), ' / '.join(BAD))))
sys.exit(1 if BAD else 0)
