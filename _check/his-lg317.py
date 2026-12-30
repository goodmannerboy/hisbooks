# -*- coding: utf-8 -*-
"""
로그인 셋 · 등하원의 벽과 3D 글자 (his-lg317) — §8-317
-------------------------------------------------------
  S 글   — 그림이 모두 있고 남는 것이 없음 · 무게 · 그림은 모두 받은 뒤에만 입힘 · 확정한 글 · 색
           꾸밈이 다른 화면으로 새지 않음 · --base 를 주면 class.html 에서 로그인 말고는 한 줄도 안 바뀌었는지도 봄
  L 로그인 — 히즈북스 · 히즈클래스 · 관리를 PC 와 폰에서 엶:
           그림이 안 온 판 = 온 판 = 한 장만 안 온 판의 자리가 같음 · 한 장이라도 못 받으면 그림 없는 판 그대로
           안내 글(«로그인 중...» · 틀렸을 때)이 떠도 칸과 단추가 안 움직임
  D 먹빛 — 히즈클래스 먹빛 로그인은 그림을 받지도 않고 벽도 안 켬
  K 등하원 — 세 크기에서 그림이 안 온 판과 온 판의 자리가 같음 · 공지가 떠도 숫자판이 화면 안 · 이름과 시각이 안 겹침
           3D 글자가 글자 자리에 그대로 앉음(숫자 0~9 · 등원 · 하원 · AM · PM · 안내 글 · «본인을 눌러주세요» · 점 넷)
           축하하는 날에는 벽의 돋을새김을 끔 · 처음에 그림을 못 받았어도 저절로 다시 받음

    py _check/his-lg317.py --static --base 22c45ac   # 글만(1초)
    py _check/his-lg317.py                           # 글 + 화면(1분쯤)
    py _check/his-lg317.py --only k1                 # 고른 것만(l · d · k1 · k2 · k3 — 여럿을 한꺼번에 돌릴 때 나눠 쓰는 자리)

실제 클라우드에는 아무것도 보내지 않는다(밖으로 나가는 요청은 막음). 이름 · 번호는 모두 지어낸 것.
"""
import argparse, http.server, importlib.util, io, json, os, re, subprocess, sys, threading

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); LG = os.path.join(ROOT, 'assets', 'lg')
ap = argparse.ArgumentParser(); ap.add_argument('--static', action='store_true'); ap.add_argument('--base'); ap.add_argument('--only', default='l,d,k1,k2,k3'); A = ap.parse_args()
sys.argv = ['his-err285.py', '--static']                       # 등하원을 켜 보는 틀(가짜 반 · 가짜 학생)은 his-err285 것을 같이 씀
_s = importlib.util.spec_from_file_location('err285', os.path.join(HERE, 'his-err285.py')); E = importlib.util.module_from_spec(_s); _s.loader.exec_module(E)
ck, R = E.ck, E.R
rd = lambda f: open(os.path.join(ROOT, f), encoding='utf-8', newline='').read()
T = E.tpl(E.NEW); CL = rd('class.html'); AD = rd('class-admin.html')


def cut(s, a, b):
    i = s.index(a); return s[i:s.index(b, i) + len(b)]


def sels(css):
    """꾸밈 글에서 «누구에게 거는지»만 뽑음(@media · @supports 의 겉은 걷어 냄)"""
    css = re.sub(r'@(?:media|supports)[^{]*\{', '', re.sub(r'/\*.*?\*/', '', css, flags=re.S))
    return [x.strip() for g in re.findall(r'([^{}]+)\{[^{}]*\}', css) for x in g.split(',') if x.strip()]


def static():
    # 그림
    use = set()
    for s in (T, CL, AD):
        use |= set(re.findall(r'assets/lg/([A-Za-z0-9_]+\.(?:webp|jpg))', s))
    have = set(os.listdir(LG)); kb = {f: os.path.getsize(os.path.join(LG, f)) / 1024 for f in have}
    ck('S 쓰는 그림 %d장이 모두 있고, 안 쓰는 그림 없음(모두 %.0fKB)' % (len(use), sum(kb.values())), use == have and sum(kb.values()) < 1700, sorted(use ^ have))
    # 스크립트가 받는 이름(«logoC_» + 1 · 2 · 3 + «.webp»)이 폴더에 있나
    miss = []
    L1 = cut(T, 'function lgPics(){', 'window.__hisLg = keep;'); L2 = cut(CL, 'function lgPics() {', 'lgPics.keep = keep;'); L3 = cut(AD, 'function lgPics() {', 'lgPics.keep = keep;')
    for s in (L1, L2, L3):
        for a, v, x in re.findall(r"'([A-Za-z]+_)'\s*\+\s*([dh])\s*\+\s*'(\.\w+)'", s):
            miss += [a + n + x for n in ('123' if v == 'h' else '12') if a + n + x not in have]
        miss += [f for f in re.findall(r"'([A-Za-z0-9_]+\.(?:webp|jpg))'", s) if f not in have]
    miss += [k + n + '.webp' for k in re.findall(r"'([a-z]+_)'", cut(L2, "['lin_'", ']')) for n in '12' if k + n + '.webp' not in have]
    ck('S 스크립트가 미리 받는 이름도 모두 있음', not miss, miss)
    # 모두 받은 뒤에만
    ck('S 그림은 모두 받은 뒤에만 입힘(셋 다 하나라도 못 받으면 그대로)', all('bad = true' in s and 'im.onerror' in s and 'im.decode' in s for s in (L1, L2, L3)) and 'n === 0 && !bad' in L1 and 'if (n || bad) return;' in L2 and 'if (n || bad) return;' in L3)
    g = cut(T, '<div id="cloud-gate"', '<script>')
    ck('S 처음 뜨는 틀에는 그림 이름표가 없음', 'lgp' not in g and 'id="cg-login"' in g)
    ck('S 이미 로그인된 기기는 로그인 그림을 안 받음 · 로그인 칸이 뜰 때 받음', '/^sb-.*auth-token/.test(k); })) lgPics();' in T and 'loginShown = true; lgPics();' in T)
    ck('S 등하원 그림은 켤 때만 · 벽과 글자는 함께', "z.l=1;" in T and "c.add('kiow')" in T and T.count("classList.add('kiow')") + T.count("c.add('kiow')") == 1 and 'if(z.k && z.p && z.l) return;' in T)
    # 확정한 글
    ck('S 히즈북스: 문장은 «| SINCE 2014»까지', g.count('<div class="tag">Excellence in English, HIS | SINCE 2014</div>') == 1)
    sl = cut(CL, 'function showLogin(err)', 'pinPaint();')
    ck('S 히즈클래스: «학생 이름» · «등원할 때 누르는 번호예요» · 전화번호라고는 안 적음', all(x in sl for x in ('<span>학생 이름</span>', '등원할 때 누르는 번호예요', '학생 이름과 등원 번호로 들어와요')) and '전화번호' not in sl and '뒤 4자리' not in sl)
    ck('S 관리: 아이디 칸이 있는 화면만 히즈북스와 한 벌', AD.count("loginShell('<p class=\"sub\">히즈북스와 같은 아이디로 로그인하세요</p>") == 1 and "(form ? '로그인' : '히즈클래스 관리')" in AD)
    # 꾸밈
    K = cut(T, '/* 벽 3D(§8-317) */', '/* 벽 3D 끝 */'); G = cut(T, '/* 로그인 3D(§8-317)', '/* 로그인 3D 끝 */'); C1 = cut(CL, '/* 로그인 3D(§8-317)', '/* 로그인 3D 끝 */'); C2 = cut(AD, '/* 로그인 3D(§8-317)', '/* 로그인 3D 끝 */')
    ck('S 벽 색은 넷 모두 #F8F4E5', all('#F8F4E5' in x for x in (K, G, C1, C2)))
    ck('S 등하원 꾸밈에 오래된 브라우저가 모르는 것 없음', not re.search(r':has\(|image-set|color-mix|@container|@layer|[0-9][sdl]v[hw]\b|(?<!-)mask(-image)?:', K))
    own = ((K, r'(\.kiow )?(\[data-kn="1"\] )?\.(kio|kr)-|\.kiow \.kfx-n \.z3t|\.kio[w2]$'), (G, r'#(cloud-gate|cg-)'), (C1, r'html:not\(\.dk\) \.lgv\b|html\.lgw:not\(\.dk\)|\.login\.cv \.lgh$'), (C2, r'main\.login\.lgf\b'))
    leak = [x for s, p in own for x in sels(s) if not re.match(p, x)]; few = [len(sels(s)) for s, _ in own]
    ck('S 꾸밈은 로그인 셋과 등하원 화면에만 걸림(다른 화면으로 안 샘 · %s줄)' % ' · '.join(map(str, few)), not leak and min(few) >= 30, leak[:4] or few)
    ck('S 등하원 그림은 처음에 못 받아도 저절로 다시 받아 봄', "this._wakeEnsure=function(){ if(window.__hisKiosk) self._z3Load();" in T and '(now - z.t) < 30000' in T)
    N = cut(T, '/* 등하원 새 화면(§8-336)', '/* 등하원 새 화면 끝 */')     # 12-29 : 시각은 그림 조각 대신 글자로(가는 획) · 초록 판은 첫 화면의 머리와 결과 화면의 한마디에만
    ck('S 시각 · 등원 · 하원 · AM · PM 은 글자로 씀(그림 조각은 안 남음)', 'data-d=' not in K and '.kr-l[data-o' not in K and '.kr-p[data-a' not in K and '{{ kResultHr }}<b>{{ kResultCl }}</b>{{ kResultMn }}' in T)
    ck('S 초록 판은 두 곳뿐(첫 화면의 머리 · 결과 화면의 한마디) · 결과 화면 이름 위에는 없음', N.count('assets/k3/kpa.jpg') == 1 and N.count('assets/k3/kpr.jpg') == 1 and '.kiow .kio-hero{background:url(assets/k3/kpa.jpg)' in N and '.kiow .kr-nt{background:url(assets/k3/kpr.jpg)' in N)
    ck('S 새 꾸밈에도 오래된 브라우저가 모르는 것 없음', not re.search(r':has\(|image-set|color-mix|@container|@layer|text-wrap|aspect-ratio:(?!1[0-9]/)|[0-9][sdl]v[hw]\b|(?<!-)mask(-image)?:', re.sub(r'\(min-aspect-ratio:[^)]*\)', '', N)))
    leak = [x for x in sels(N) if not re.match(r'(\.kiow |\.z3k |\[data-kn="1"\] )*(\.(kio|kr|kfx|z3c|z3nv|kh|knl|knt)|\[data-kk)', x)]; ck('S 새 꾸밈은 등하원 화면에만 걸림', not leak and len(sels(N)) > 60, leak[:5] or len(sels(N)))
    ck('S 히즈클래스 꾸밈은 밝은 화면에서만(먹빛은 전과 같음)', not [x for x in re.findall(r'(?:^|\})\s*([^{}@/]+)\{', C1) if '.lgv' in x and 'html:not(.dk)' not in x and 'html.lgw' not in x], [x for x in re.findall(r'(?:^|\})\s*([^{}@/]+)\{', C1) if '.lgv' in x and 'html:not(.dk)' not in x][:3])
    if A.base and '안쪽 3D(히즈클래스)' not in open(os.path.join(ROOT, 'class.html'), encoding='utf-8').read():   # 안쪽 3D 부터는 로그인 밖도 일부러 바뀜
        d = subprocess.run(['git', '-C', ROOT, '-c', 'core.autocrlf=false', 'diff', '-U0', A.base, '--', 'class.html'], capture_output=True).stdout.decode('utf-8').split('\n')
        add = [x[1:] for x in d if x.startswith('+') and not x.startswith('+++')]; rm = [x[1:] for x in d if x.startswith('-') and not x.startswith('---')]
        own = set((C1 + '\n' + cut(CL, '  /* 로그인 3D(§8-317): 밝은', "lgPics.keep = keep;\n  }")).split('\n')) | {'<style>', '</style>'}
        ok = ('lgWall(', 'lgPics(', "'#F8F4E5'", 'class="wrap lgv', '학생 이름', 'class="lgh"')
        bad = [x[:140] for x in add if x not in own and not any(k in x for k in ok)]
        ck('S class.html 은 로그인 말고는 바탕(%s)과 한 줄도 다르지 않음(더한 줄 %d · 고친 줄 %d)' % (A.base, len(add), len(rm)), len(add) > 60 and len(rm) == 6 and not bad, [len(rm), bad[:4]])


# ───────── 화면 ─────────
POS = """(r)=>{ const e0=document.querySelector(r); if(!e0) return null; const o=[]; const n=x=>Math.round(x*10)/10;
  for(const e of e0.querySelectorAll('input,button,label,h1,p,small,.tag,.logo,.wm,.pin4 span,.pin4 i')){ if(!e.getClientRects().length||getComputedStyle(e).visibility==='hidden') continue; const b=e.getBoundingClientRect(); if(b.width<1) continue; o.push([(e.id||e.className||e.tagName)+'',n(b.left),n(b.top),n(b.width),n(b.height)]); }
  return {o:o, cls:(e0.closest('.wrap')||e0).className+' '+e0.className, wide:document.documentElement.scrollWidth-innerWidth, h:innerHeight}; }"""


def far(a, b):
    """두 자리표가 가장 많이 어긋난 곳(px)"""
    if not a or not b or [x[0].replace(' lgp', '') for x in a] != [x[0].replace(' lgp', '') for x in b]:
        return 999
    return max(abs(p - q) for x, y in zip(a, b) for p, q in zip(x[1:], y[1:]))


def opened(b, port, page, wait, w, h, d, m, block=None, dark=False):
    c = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=d, has_touch=bool(m), is_mobile=bool(m), service_workers='block', color_scheme='dark' if dark else 'light', locale='ko-KR')
    if dark: c.add_init_script("try { localStorage.setItem('lec-scheme', '\"dark\"'); } catch (e) {}")   # 어둡게 = 앱에서 고른 폰만(12-30 · 기본은 늘 밝게)
    p = c.new_page(); p.errs = []; p.lg = []
    p.on('pageerror', lambda e: p.errs.append(str(e)[:160]))

    def rt(r):
        u = r.request.url
        if '/assets/lg/' in u:
            p.lg.append(u.rsplit('/', 1)[1])
            if block and (block == 'all' or block in u):
                return r.abort()
        if u.startswith('http://127.0.0.1:%d/' % port):
            return r.continue_()
        return r.fulfill(status=401, content_type='application/json', body='{"message":"no"}') if 'supabase' in u else r.abort()
    c.route('**/*', rt)
    p.goto('http://127.0.0.1:%d/%s' % (port, page), wait_until='domcontentloaded'); p.wait_for_selector(wait, state='visible', timeout=60000); p.wait_for_load_state('load')
    return p


LOG = (('히즈북스', 'index.html', '#cg-login', '#cloud-gate', 'logoC_'), ('히즈클래스', 'class.html', '#lgBtn', '.login.cv', 'wmC_'), ('관리', 'class-admin.html', '#lg-btn', 'main.login', 'btn_'))


SAY = {'#cg-login': ('#cg-msg', '#cg-pw'), '#lgBtn': ('#lgErr', '#lgName'), '#lg-btn': ('#lg-msg', '#lg-pw')}
SAYJ = """([b,m,f,t])=>{ const q=s=>document.querySelector(s), y=s=>q(s).getBoundingClientRect(), a=[y(b).top,y(f).top]; q(m).textContent=t; const c=[y(b).top,y(f).top], M=y(m);
  const o={d:Math.max(Math.abs(a[0]-c[0]),Math.abs(a[1]-c[1])), see:M.height>8&&M.top>=0&&M.bottom<=innerHeight, on:Math.min(M.bottom,y(b).bottom)-Math.max(M.top,y(b).top), fo:Math.min(M.bottom,y(f).bottom)-Math.max(M.top,y(f).top)}; q(m).textContent=''; return o; }"""


def logins(b, port):
    for nm, page, btn, root, one in LOG:
        for w, h, d, m in ((1440, 900, 1, 0), (390, 844, 3, 1)):
            x = {}
            for v, bl in (('온 판', None), ('안 온 판', 'all'), ('한 장 빠진 판', one)):
                p = opened(b, port, page, btn, w, h, d, m, bl)
                if bl is None:
                    try:
                        p.wait_for_function("(r)=>{const e=document.querySelector(r);return e&&/\\blgp\\b/.test((e.closest('.wrap')||e).className+' '+e.className)}", arg=root, timeout=20000)
                    except Exception:
                        pass
                p.wait_for_timeout(700); x[v] = p.evaluate(POS, root); x[v]['errs'] = p.errs; x[v]['n'] = len(set(p.lg)); x[v]['say'] = p.evaluate(SAYJ, [btn, *SAY[btn], '아이디 또는 비밀번호가 올바르지 않습니다.']); p.context.close()
            a, z, k = x['온 판'], x['안 온 판'], x['한 장 빠진 판']; t = 'L %s %s' % (nm, '폰' if m else 'PC')
            ck(t + ': 그림을 다 받으면 입힘 · 하나라도 못 받으면 그대로', 'lgp' in a['cls'] and 'lgp' not in z['cls'] and 'lgp' not in k['cls'] and a['n'] >= 8, [a['cls'], k['cls'], a['n']])
            ck(t + ': 세 판의 자리가 같음(가장 많이 어긋난 곳 %.1fpx)' % max(far(a['o'], z['o']), far(a['o'], k['o'])), max(far(a['o'], z['o']), far(a['o'], k['o'])) <= .6)
            sy = [q['say'] for q in (a, z)]
            ck(t + ': 안내 글이 떠도 칸과 단추가 안 움직임 · 글은 화면 안에, 칸과 단추를 안 덮음', all(q['d'] <= .6 and q['see'] and q['on'] <= .5 and q['fo'] <= .5 for q in sy), sy)
            bt = [r for r in a['o'] if r[0] in ('cg-login', 'lgBtn', 'lg-btn')]
            ck(t + ': 단추까지 한 화면 · 옆으로 안 밀림 · 오류 0', bt and bt[0][2] + bt[0][4] <= a['h'] and a['wide'] <= 0 and not (a['errs'] + z['errs'] + k['errs']), [bt, a['wide'], a['errs'], z['errs'], k['errs']])


def dark(b, port):
    p = opened(b, port, 'class.html', '#lgBtn', 390, 844, 3, 1, None, True); p.wait_for_timeout(1200)
    x = p.evaluate("()=>[document.documentElement.className, getComputedStyle(document.body).backgroundColor, document.querySelector('meta[name=theme-color]').content]")
    ck('D 먹빛 로그인: 그림을 받지도 않음 · 맨 위 색도 먹빛', ' dk' in ' ' + x[0] and not p.lg and x[2].upper() == '#0E1311' and not p.errs, [x, p.lg, p.errs]); p.context.close()


KP = r"""()=>{ const q=s=>[...document.querySelectorAll(s)].filter(e=>e.getClientRects().length), n=x=>Math.round(x*10)/10, r=e=>{const b=e.getBoundingClientRect();return [n(b.left),n(b.top),n(b.right),n(b.bottom)];};
  const o={cls:document.documentElement.className.split(' ').filter(c=>/^(kio|z3)/.test(c)).sort().join(' '),h:innerHeight,w:innerWidth}; const res=q('.kio-res')[0];
  if(res){ o.pos=q('.kio-tr,.kio-tr>span,.kfx-n,.kr-nt,.kr-nm,.kr-nf').map(r); const g=document.createRange(); g.selectNodeContents(q('.kfx-n')[0]); o.name=Math.max(...[...g.getClientRects()].filter(x=>x.width>1).map(x=>x.right)); o.nb=q('.kfx-n')[0].getBoundingClientRect().bottom; const t=q('.kio-tr')[0].getBoundingClientRect(); o.tl=t.left; o.tt=t.top; o.tr=t.right; o.tx=q('.kr-t')[0].textContent; o.lb=q('.kr-l')[0].textContent; o.ap=q('.kr-p')[0].textContent; o.bg=getComputedStyle(res).backgroundImage; o.ch=q('.z3c').length; }
  else { const k=q('.kio-pad [data-kk]'), T=s=>{ const e=q(s)[0]; if(!e) return null; const g=document.createRange(); g.selectNodeContents(e); return r(g); }; o.pos=q('.kio-gd,.kio-gx,.kio-st,[data-kdot],[data-ksame] button,.kio-pad [data-kk],.kio-note').map(r); o.gd=T('.kio-gd'); o.st=T('.kio-st'); o.gx=T('.kio-gx'); o.dot=q('[data-kdot]').map(r); o.under=innerHeight-Math.max(...k.map(e=>e.getBoundingClientRect().bottom)); o.bg=getComputedStyle(q('.kio-scr')[0]).backgroundImage; }
  return o; }"""
MSGS = r"""()=>{ const L=window.__L,o={n:0,f:1,bad:[]},go=v=>{ if(typeof v==='string'){ if(!v.trim()) return; const s=v.replace(/\{이름\}/g,'가온').replace(/\{[A-Z]\}/g,'100'),r=L._kNoteFit(s),n=r.t.split('\n').length; o.n++; o.f=Math.min(o.f,parseFloat(r.f)); if(n>2||r.t.replace(/\s+/g,'')!==s.replace(/\s+/g,'')) o.bad.push(s); } else if(v&&typeof v==='object') Object.values(v).forEach(go); }; go(L._kMsgs()); return o; }"""
IDLE = "()=>window.__L.setState({ kiosk:true, kioskExit:false, checkinDigits:'', checkinMsg:'', checkinResult:null })"
DONE = "(a)=>window.__L.setState({ kiosk:true, kioskExit:false, checkinDigits:'', checkinMsg:'', checkinResult:Object.assign({name:'김가온',given:'가온',word:'등원',time:'16:52',birthday:false,seq:37}, a) })"
TWO = "(x)=>window.__L.setState({ kiosk:true, kioskExit:x, checkinDigits:'12', checkinMsg:'', checkinResult:null })"
SAME = "(on)=>{ const L=window.__L; if(!on){ delete L.findByLast4; L.setState({ checkinDigits:'' }); return; } L.findByLast4=(d,q)=>q==='1004'?['김가온','이나래'].map((n,i)=>({stu:{id:'zz'+i,name:n},className:'고1 월수금',classId:'zz'})):[]; L.setState({ kiosk:true, kioskExit:false, checkinDigits:'1004', checkinMsg:'', checkinResult:null }); }"
NOTE = "(t)=>{ const L=window.__L, d=JSON.parse(JSON.stringify(L.state.data)); d.kioskNote=t; L.setState({data:d}); }"


def ink(png, box):
    """그 자리의 짙은 글자가 차지한 테두리(왼 · 위 · 오른 · 아래)"""
    import numpy as np
    from PIL import Image
    a = np.asarray(Image.open(io.BytesIO(png)).convert('L')).astype(int); x0, y0, x1, y1 = [int(v) for v in box]; a = a[max(0, y0):y1, max(0, x0):x1]
    ys, xs = np.where(a < 130)
    return [int(xs.min()) + x0, int(ys.min()) + y0, int(xs.max()) + x0, int(ys.max()) + y0] if len(xs) else None


def line(png, r):
    """글 한 줄(글자 테두리 + 둘레 조금)의 짙은 자리"""
    m = (r[3] - r[1]) * .22; return ink(png, (r[0] - m, r[1] - m, r[2] + m, r[3] + m))


def dots(png, bx):
    """점마다 (가운데 밝기, 무늬의 한가운데가 점 자리에서 벗어난 만큼 ÷ 점 크기, 무늬 크기 ÷ 점 크기)"""
    import numpy as np
    from PIL import Image
    a = np.asarray(Image.open(io.BytesIO(png)).convert('L')).astype(int); o = []
    for x0, y0, x1, y1 in bx:
        d = x1 - x0; m = d * .32; Y, X = int(y0 - m), int(x0 - m); z = a[Y:int(y1 + m), X:int(x1 + m)]; q = int(d * .22); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        e = np.concatenate([z[0], z[-1], z[:, 0], z[:, -1]]); ys, xs = np.where(abs(z - np.median(e)) > 16); mid = float(a[int(cy) - q:int(cy) + q, int(cx) - q:int(cx) + q].mean())
        o.append([round(mid), 9, 0] if not len(xs) else [round(mid), round(max(abs((xs.min() + xs.max() + 1) / 2 + X - cx), abs((ys.min() + ys.max() + 1) / 2 + Y - cy)) / d, 2), round((xs.max() - xs.min() + 1) / d, 2)])
    return o


def kiosk(b, port, w, h):
    X = {}; t = 'K %d×%d' % (w, h); er = []
    for v in ('온 판', '안 온 판'):
        p = E.boot(b, port, 'index.html', w, h, bulk=None); er += p.errs
        if v == '안 온 판':
            p.context.route('**/assets/lg/*', lambda r: r.abort())
        p.evaluate("()=>window.__L.startKiosk()")
        try:
            p.wait_for_function("()=>{const c=document.documentElement.classList;return c.contains('z3p')&&(c.contains('kiow')||%s)}" % ('false' if v == '온 판' else 'true'), timeout=20000)
        except Exception:
            pass
        y = {}
        p.evaluate(IDLE); p.wait_for_timeout(300); y['첫'] = p.evaluate(KP); y['첫']['png'] = p.screenshot()
        if v == '온 판':
            y['시계'] = p.evaluate("()=>{const e=document.querySelector('[data-kclk]'),d=new Date(),h=d.getHours();return [e?e.textContent:'',((h%12)||12)+':'+('0'+d.getMinutes()).slice(-2)+(h<12?'AM':'PM')]}")
            y['말'] = p.evaluate(MSGS)
        p.evaluate(TWO, False); p.wait_for_timeout(250); y['둘'] = p.evaluate(KP); y['둘']['png'] = p.screenshot()
        p.evaluate(TWO, True); p.wait_for_timeout(250); y['나가기'] = p.evaluate(KP); y['나가기']['png'] = p.screenshot()
        p.evaluate(SAME, True); p.wait_for_timeout(300); y['같은 번호'] = p.evaluate(KP); y['같은 번호']['png'] = p.screenshot(); p.evaluate(SAME, False); p.evaluate(IDLE); p.wait_for_timeout(150)
        p.evaluate(NOTE, '내일은 모의고사 대비 보충이 있어요. 7시까지 오세요.'); p.wait_for_timeout(300); y['공지'] = p.evaluate(KP)
        p.evaluate(NOTE, ''); p.wait_for_timeout(150)
        for k, a in (('등원', {}), ('하원', {'word': '하원', 'time': '21:49'}), ('긴 이름', {'name': '김빛나래봄', 'given': '빛나래봄', 'time': '12:46'})) + ((('숫자 1', {'time': '10:38'}), ('숫자 2', {'word': '하원', 'time': '18:57'})) if w == 1080 else ()):
            p.evaluate(DONE, a); p.wait_for_timeout(450); y[k] = p.evaluate(KP); y[k]['png'] = p.screenshot() if k != '긴 이름' else None
        p.evaluate(DONE, {'birthday': True}); p.wait_for_timeout(500); y['생일'] = p.evaluate(KP)
        if v == '안 온 판':                                     # 인터넷이 돌아오면 아무도 안 눌러도 저절로 입힘(30초에 한 번 → 시계만 당겨서 봄)
            y['다시'] = [p.evaluate("()=>document.documentElement.classList.contains('kiow')")]; p.context.unroute('**/assets/lg/*'); p.evaluate("()=>{ window.__hisZ3.t=1; window.__L._wakeEnsure(); }")
            try:
                p.wait_for_function("()=>document.documentElement.classList.contains('kiow')", timeout=15000); y['다시'].append(True)
            except Exception:
                y['다시'].append(False)
        X[v] = y; er += p.errs; p.context.close()
    a, z = X['온 판'], X['안 온 판']; back = z.pop('다시'); clk = a.pop('시계'); say = a.pop('말')
    ck(t + ': 머리의 시계가 지금 시각(%s)' % clk[0], clk[0] == clk[1], clk)
    ck(t + ': 한마디 %d가지가 글자 하나 안 빠지고 두 줄 안 · 거의 제 크기(가장 작은 것 %.2f배)' % (say['n'], say['f']), say['n'] > 200 and not say['bad'] and say['f'] >= .9, say)
    ck(t + ': 그림을 다 받으면 벽과 3D 글자 · 못 받으면 그대로', 'kiow' in a['첫']['cls'] and 'kiow' not in z['첫']['cls'] and 'z3k' in z['첫']['cls'], [a['첫']['cls'], z['첫']['cls']])
    g = max(max([abs(p - q) for x, y in zip(a[k]['pos'], z[k]['pos']) for p, q in zip(x, y)] or [999]) if len(a[k]['pos']) == len(z[k]['pos']) else 999 for k in a if k != '생일')
    ck(t + ': 그림이 와도 자리가 안 움직임(가장 많이 움직인 곳 %.1fpx)' % g, g <= .6)
    ck(t + ': 숫자판이 화면 안(남는 자리 보통 %.0f · 공지 %.0f)' % (a['첫']['under'], a['공지']['under']), min(a[k]['under'] for k in ('첫', '공지', '둘', '나가기')) >= 4 and min(z[k]['under'] for k in ('첫', '공지', '둘', '나가기')) >= 4)
    bad = [(k, y[k]['name'], y[k]['tl'], y[k]['tr']) for y in (a, z) for k in y if 'tl' in y[k] and (y[k]['tr'] > w + .5 or (y[k]['name'] > y[k]['tl'] and y[k]['nb'] > y[k]['tt']))]
    ck(t + ': 이름과 시각이 안 겹치고 화면 안(네 글자 이름 · 12:46 도)', not bad, bad)
    ck(t + ': 글은 «등원 4:52 PM» · «하원 9:49 PM»', [a['등원'][k] for k in ('lb', 'tx', 'ap')] == ['등원', '4:52', 'PM'] and [a['하원'][k] for k in ('lb', 'tx', 'ap')] == ['하원', '9:49', 'PM'])
    off = []
    for k in a:
        if not a[k].get('png') or 'tl' not in a[k]:
            continue
        for j in range(1, len(a[k]['pos'])):                    # 0 은 이름 자리 → 시각 줄의 조각마다
            q = a[k]['pos'][j]
            if q[1] < a[k]['tt'] - 40 or q[2] - q[0] > w * .8:
                continue
            m = (q[3] - q[1]) * .2; box = (q[0] - 2, q[1] - m, q[2] + 2, q[3] + m); u, v = ink(a[k]['png'], box), ink(z[k]['png'], box)
            if not u or not v or max(abs(p - r) for p, r in zip(u, v)) > max(4, w * .0055):
                off.append((k, j, u, v))
    ck(t + ': 3D 글자가 글자 자리에 그대로 앉음', not off, off[:4])
    lo = [(k, f, line(a[k]['png'], a[k][f]) or [0] * 4, line(z[k]['png'], z[k][f]) or [999] * 4) for k, f in (('첫', 'gd'), ('같은 번호', 'st')) if a[k][f] and z[k][f]]; g = max([abs(p - q) for x in lo for p, q in zip(x[2], x[3])] or [999])
    ck(t + ': 안내 글과 «본인을 눌러주세요»도 3D 글자가 제자리(가장 많이 어긋난 곳 %dpx)' % g, len(lo) == 2 and g <= max(4, w * .0045), lo)
    dt = {k: dots(a[k]['png'], a[k]['dot']) for k in ('첫', '둘', '나가기')}; on = dt['둘'][:2] + dt['나가기'][:2]; of = dt['첫'] + dt['둘'][2:] + dt['나가기'][2:]
    ck(t + ': 점 넷도 제자리 · 누른 만큼만 짙게(나가기 칸도)', len(dt['첫']) == 4 and all(x[0] < 120 for x in on) and all(x[0] > 185 for x in of) and all(x[1] <= .16 and .75 <= x[2] <= 1.65 for x in on + of) and a['나가기']['gx'] and not a['나가기']['gd'], dt)
    ck(t + ': 처음에 못 받은 그림도 저절로 다시 받아 입힘', back == [False, True], back)
    ck(t + ': 벽의 돋을새김은 보통 날만 · 축하하는 날에는 캐릭터만', 'relL_2' in a['등원']['bg'] and 'relL_2' in a['첫']['bg'] and 'relL_2' not in a['생일']['bg'] and 'wall_' in a['생일']['bg'] and a['생일']['ch'] == 1 and a['등원']['ch'] == 0, [a['생일']['bg'][:160], a['생일']['ch'], a['등원']['ch']])
    ck(t + ': 화면 오류 0', not er, er[:3])


def run():
    print('=' * 60 + '\n 로그인 셋 · 등하원의 벽과 3D 글자 (his-lg317 · §8-317)\n' + '=' * 60)
    static()
    if not A.static:
        import functools
        from playwright.sync_api import sync_playwright
        srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(E.Quiet, directory=ROOT)); threading.Thread(target=srv.serve_forever, daemon=True).start()
        with sync_playwright() as pw:
            b = pw.chromium.launch(args=['--disable-audio-output'])
            try:
                for k, f in (('l', logins), ('d', dark), ('k1', lambda b, q: kiosk(b, q, 1080, 1920)), ('k2', lambda b, q: kiosk(b, q, 768, 1024)), ('k3', lambda b, q: kiosk(b, q, 1280, 800))):
                    if k in A.only.split(','):
                        try:
                            f(b, srv.server_address[1])
                        except Exception as ex:
                            ck('%s 가 끝까지 돌지 못함' % k.upper(), False, repr(ex))
            finally:
                b.close()
        srv.shutdown()
    print('-' * 60 + '\n %s — %d개 중 실패 %d개%s' % ('통과' if all(R) else '실패', len(R), R.count(False), ' (글만 봄)' if A.static else ''))
    return 0 if all(R) else 1


if __name__ == '__main__':
    sys.exit(run())
