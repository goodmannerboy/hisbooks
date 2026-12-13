# -*- coding: utf-8 -*-
"""
오답 다시 풀기 — 정답이 종이와 맞는가 (his-wsans · §8-273)
---------------------------------------------------------
정답은 학생 · 학부모에게 나가는 것이라, 앱이 적어 둔 차례(pm)를 믿지 않고 «학생 종이»를 다시 읽어 대조한다.

  ① 정답표 읽기      가짜 정답해설 PDF(문항|정답|출처·유형|해설) → 앱이 읽은 정답 · 해설
  ② 문항 그림        보기가 통째로 잘리지 않는가(두 쪽 같은 높이의 «[보기]»를 꼬리말로 보던 것) ·
                     단 맨 아래 ⑤ 줄이 잘리지 않는가(도장 «계인» 옆)
  ③ 보기 섞기        가짜 시험지는 보기 글자를 원래 번호마다 다른 색으로 찍는다 → 섞은 그림에서 색의 차례를 읽어
                     «원래 정답 보기가 놓인 자리» = 정답 칸 · «처음 고른 답» · 해설 속 번호
                     번호가 지문 안에 있는 문항 · 순서 (A)-(C)-(B) 보기는 섞지 않는가
  ④ 다시 열기        인쇄한 차례가 다시 열어도 그대로인가 — 시험 하나(묶음 기록) · 오답 모아 인쇄(이 PC 기록)

    py _check/his-wsans.py                          # 그려 만든 가짜 시험지 · 가짜 정답표
    py _check/his-wsans.py <정답해설.pdf> <시험지.pdf>  # 또는 HIS_WSANS_KEY · HIS_WSANS_Q — 실제 PDF(로컬 파일 · 커밋 금지)
                                                    #   실제 PDF 는 색이 없으므로 보기 칸의 그림을 원본과 견주어 차례를 읽는다

실제 클라우드에는 아무것도 보내지 않는다(Supabase 요청은 가로채 막음). 이름은 모두 가짜.
"""
import io, os, sys, json, base64, threading, functools, http.server, socketserver

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ARG = [a for a in sys.argv[1:] if not a.startswith('-')]
KEYPDF = (ARG[0] if len(ARG) > 0 else os.environ.get('HIS_WSANS_KEY', '')).strip()
QPDF = (ARG[1] if len(ARG) > 1 else os.environ.get('HIS_WSANS_Q', '')).strip()
REAL = bool(KEYPDF and QPDF)
CIR = '①②③④⑤'

try:
    from playwright.sync_api import sync_playwright
except Exception:
    raise SystemExit('playwright 가 필요합니다:  py -m pip install playwright  &&  py -m playwright install chromium')


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


FIBER = '''() => { const seen=new Set();
  const walk=(n,d)=>{ if(!n||d>500||seen.has(n))return null; seen.add(n);
    const s=n.stateNode; if(s&&s.constructor&&s.constructor.name==="StreamableComponent"&&s.logic)return s.logic;
    return walk(n.child,d+1)||walk(n.sibling,d+1); };
  for(const el of document.querySelectorAll("*")){ const k=Object.keys(el).find(x=>x.startsWith("__reactFiber")); if(!k)continue;
    let f=el[k]; while(f.return)f=f.return; const L=walk(f,0); if(L){window.__L=L;return true;} } return false; }'''

# ── 가짜 시험지: A4 · 2단 · 5mm 줄 격자(왼 · 오른 단의 줄이 같은 높이) · 보기 글자는 원래 번호마다 다른 색 ──
COL = ['#d00000', '#008a00', '#0000dd', '#c000c0', '#008b8b']          # ① 빨강 ② 초록 ③ 파랑 ④ 자홍 ⑤ 청록
FILL = ['The students who practiced every day found that',
        'the habit of reading aloud improved their accuracy',
        'and confidence in speaking before a large audience',
        'while others simply gave up after the first week']
# 번호: (정답, 유형, 보기 꼴)   V = 세로 다섯 줄 · G = 3+2 격자 · W = 세로(② 가 두 줄) · O = 순서 배열 격자 · P = 번호가 지문 안
QS = {1: (3, '요지', 'V'), 2: (5, '어휘', 'G'), 3: (2, '제목', 'W'), 4: (5, '일치', 'V'), 5: (4, '순서', 'O'),
      6: (2, '어법', 'P'), 7: (1, '빈칸', 'V'), 8: (1, '주제', 'V'), 9: (3, '요지', 'V'), 10: (4, '빈칸', 'V')}
EXPL = {1: '③ 이 글의 요지다. ① 은 본문과 반대이고 ⑤ 는 언급이 없다.', 3: '② 가 글 전체를 아우르는 제목이다.'}
WORDS = ['apple', 'river', 'cloud', 'stone', 'light']
ORD = ['(A)-(C)-(B)', '(B)-(A)-(C)', '(B)-(C)-(A)', '(C)-(A)-(B)', '(C)-(B)-(A)']


def _ch(k, text):
    return "<span class='n'>%s </span><span style='color:%s'>%s</span>" % (CIR[k], COL[k], text)


def _q(n):
    """문항 하나의 줄들(지문 · 보기)"""
    key, typ, kind = QS[n]
    out = ['<b>%d.</b> 다음 글의 %s(으)로 가장 알맞은 것은?' % (n, typ)]
    if kind == 'P':
        out += ['The boy ① go to school and ② eats lunch there', 'while his sister ③ stays home and ④ reads', 'books that ⑤ were given by her aunt.']
        return out
    out += FILL[:3]
    if kind == 'G':
        out.append(''.join("<span class='g'>%s</span>" % _ch(k, WORDS[k]) for k in range(3)))
        out.append(''.join("<span class='g'>%s</span>" % _ch(k, WORDS[k]) for k in (3, 4)))
    elif kind == 'O':
        out.append(''.join("<span class='g'>%s</span>" % _ch(k, ORD[k]) for k in range(3)))
        out.append(''.join("<span class='g'>%s</span>" % _ch(k, ORD[k]) for k in (3, 4)))
    else:
        for k in range(5):
            out.append(_ch(k, ('보기 내용 %s 가나다라 choice' % 'ABCDE'[k]) if n in (7, 10) else ('보기 %d번 %s 가나다라 choice' % (n, 'ABCDE'[k]))))          # 7 · 10번은 두 쪽 같은 높이에 같은 글(보기 줄을 꼬리말로 보면 안 됨)
            if kind == 'W' and k == 1:
                out.append("<span class='n'>&nbsp;&nbsp;&nbsp;</span><span style='color:%s'>둘째 줄까지 이어지는 긴 보기</span>" % COL[k])
    return out


def fake_exam_html():
    N = 52                                    # 한 단의 줄 수(5mm × 52 = 260mm)
    def col(parts):
        """parts = [(시작 줄, 줄들)] → 52칸"""
        L = [''] * N
        for at, ls in parts:
            for i, t in enumerate(ls):
                L[at + i] = t
        return ''.join("<div class='l'>%s</div>" % t for t in L)
    box = lambda: ['<span style="margin-left:30mm">[보기]</span>', 'merge &nbsp; restore &nbsp; fragile &nbsp; obvious']
    q7 = _q(7)                                # 7 · 10번: «[보기]» 상자가 45째 줄(= 두 쪽 같은 높이 · 쪽의 아래 20% 안), 그 아래에 보기 다섯 줄
    q10 = _q(10)
    q4 = _q(4)                                # 4번: ⑤ 줄이 단의 맨 끝 줄(도장 «계인» 옆)
    q8 = _q(8)                                # 8번: 보기 다섯 줄이 «[보기]» 높이보다 아래(예전엔 통째로 잘림)
    p1c0 = col([(0, _q(1)), (10, _q(2)), (18, _q(3)), (30, FILL * 2), (N - len(q4), q4)])
    p1c1 = col([(0, _q(5)), (8, _q(6)), (14, FILL * 3), (N - 5 - 2 - 4, q7[:4]), (45, box()), (47, q7[4:])])
    p2c0 = col([(0, FILL * 4), (N - len(q8), q8)])
    p2c1 = col([(0, _q(9)), (12, FILL * 3), (N - 5 - 2 - 4, q10[:4]), (45, box()), (47, q10[4:])])
    foot = lambda k: ("<div class='st'>계인</div><div class='f1'>가상고 1학년 영어</div><div class='f2'>( 2 - %d )</div>"
                      "<div class='f3'>이 시험문제의 저작권은 히즈어학원에 있습니다.</div>") % k
    css = ("@page{size:A4;margin:0}*{box-sizing:border-box}body{margin:0;font-family:'Malgun Gothic','Apple SD Gothic Neo',sans-serif;font-size:9.5pt;color:#111}"
           ".pg{position:relative;width:210mm;height:297mm;overflow:hidden;page-break-after:always}"
           ".c{position:absolute;top:16mm;width:86mm}.c0{left:14mm}.c1{left:110mm}"
           ".l{height:5mm;line-height:5mm;white-space:nowrap;overflow:hidden}.g{display:inline-block;width:28mm}"
           ".st{position:absolute;left:101mm;top:273mm;font-size:9pt;line-height:4mm;color:#333}"
           ".f1{position:absolute;left:14mm;top:284mm}.f2{position:absolute;left:100mm;top:284mm}.f3{position:absolute;left:14mm;top:289mm;font-size:8pt}")
    pg = lambda a, b, k: "<div class='pg'><div class='c c0'>%s</div><div class='c c1'>%s</div>%s</div>" % (a, b, foot(k))
    return "<!doctype html><meta charset=utf-8><style>%s</style>%s%s" % (css, pg(p1c0, p1c1, 1), pg(p2c0, p2c1, 2))


def fake_key_html():
    rows = ''.join("<tr><td>%d</td><td>%s</td><td>가상 교과서 %d과<br>%s</td><td class='e'>%s</td></tr>" % (
        n, CIR[QS[n][0] - 1], (n % 3) + 1, QS[n][1], EXPL.get(n, '근거 문장과 선택지를 하나씩 대조한다.')) for n in sorted(QS))
    css = ("@page{size:A4;margin:14mm}body{font-family:'Malgun Gothic',sans-serif;font-size:10pt}table{border-collapse:collapse;width:100%}"
           "td,th{border:1px solid #999;padding:4px 6px;text-align:center}td.e{text-align:left;word-break:keep-all}")
    return ("<!doctype html><meta charset=utf-8><style>%s</style><h2>정답 및 해설</h2><p>가상고 1학년 영어 · 선택형 10문항</p>"
            "<table><tr><th>문항</th><th>정답</th><th>출처·유형</th><th>해설</th></tr>%s</table>") % (css, rows)


UP = r"""async (a) => { const L = window.__L; const mk = (b64, nm) => { const bin = atob(b64); const u8 = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i); return new File([u8], nm, { type: 'application/pdf' }); };
  L.newExamSetAction(null, true); await new Promise((r)=>setTimeout(r, 600)); L.importExamKeyPdf([mk(a.k, 'key.pdf'), mk(a.q, 'exam.pdf')]); return L.state.activeExamSetId; }"""

SEED = r"""()=>{ const L=window.__L; const d=JSON.parse(JSON.stringify(L.state.data));
  d.staff={}; d.notices={}; d.reports=[]; d.records=[]; d.exams=[]; d.examSets=[]; d.wrongFlow={}; d.clipSum={};
  d.classes=[{id:'W1',name:'시험 오답반',owner:'관리자',schedule:{days:['월'],times:{'월':{start:'18:00',end:'20:00'}},start:'18:00',end:'20:00'},
    students:[{id:'w1',name:'가상학생',registeredAt:'2025.03.02',intake:{parentContact:'010-0000-0001'}}]}];
  L.setState({data:d, currentUser:'관리자', schedTeacher:'', view:'home', status:''});
  const g=document.getElementById('cloud-gate'); if(g)g.remove();
  try{ Object.keys(localStorage).forEach((k)=>{ if(k.indexOf('his_wspm_')===0) localStorage.removeItem(k); }); }catch(e){}
  return L.today(); }"""

STAT = r"""(id)=>{ const L=window.__L; const es=(L.state.data.examSets||[]).find((x)=>x.id===id); if(!es) return null;
  return { n:L._esQs(es).length, keys:(es.questions||[]).filter((q)=>q.key>0).length, img:(es.qimgN||0), mem:!!(L._qimg && L._qimg[id] && Object.keys(L._qimg[id]).length) }; }"""

QSJ = "(id)=>{ const L=window.__L; const es=L.state.data.examSets.find((x)=>x.id===id); return L._esQs(es).map((q)=>({ no:q.no, key:q.key, sub:!!q.sub, multi:!!q.multi, type:String(q.type||q.group||''), exp:String(q.exp||'') })); }"

# 문항 그림 · 보기 칸
QMJ = r"""(id)=>window.__L._qimgGet(id).then((m)=>{ const o={}; Object.keys(m||{}).forEach((k)=>{ if(k==='_p') return; o[k]={ w:m[k].w, h:m[k].h, s:(m[k].s||1.7), ch:(m[k].ch||null), img:m[k].img }; }); return o; })"""

# 그림에서 색 글자를 읽는다 → 색(원래 보기 번호)마다 잉크 수 · 무게 중심
COLORS = r"""async (src)=>{ const im=await new Promise((res)=>{ const i=new Image(); i.onload=()=>res(i); i.onerror=()=>res(null); i.src=src; }); if(!im) return null;
  const c=document.createElement('canvas'); c.width=im.naturalWidth; c.height=im.naturalHeight; const g=c.getContext('2d'); g.drawImage(im,0,0); const d=g.getImageData(0,0,c.width,c.height).data;
  const A={}; for(let k=1;k<=5;k++) A[k]={ n:0, sx:0, sy:0 };
  for(let y=0;y<c.height;y++){ for(let x=0;x<c.width;x++){ const o=(y*c.width+x)*4; const r=d[o], gg=d[o+1], b=d[o+2]; const mx=Math.max(r,gg,b), mn=Math.min(r,gg,b); if(mx-mn<80) continue;
    const R=(r>=mx-45), G=(gg>=mx-45), B=(b>=mx-45); const k=((R&&!G&&!B)?1:((G&&!R&&!B)?2:((B&&!R&&!G)?3:((R&&B&&!G)?4:((G&&B&&!R)?5:0))))); if(!k) continue; A[k].n++; A[k].sx+=x; A[k].sy+=y; } }
  const out={ w:c.width, h:c.height, c:{} }; for(let k=1;k<=5;k++) out.c[k]={ n:A[k].n, cx:(A[k].n?A[k].sx/A[k].n:0), cy:(A[k].n?A[k].sy/A[k].n:0) }; return out; }"""

# 실제 PDF 용: 섞은 그림의 보기 칸 그림을 원본 칸과 견주어 «자리 i 에 놓인 원래 보기»를 읽는다(앱의 pm 을 쓰지 않음)
PIXREAD = r"""async (a)=>{ const ld=(src)=>new Promise((res)=>{ const i=new Image(); i.onload=()=>res(i); i.onerror=()=>res(null); i.src=src; }); const A=await ld(a.orig), B=await ld(a.shuf); if(!A || !B) return null;
  const px=(im)=>{ const c=document.createElement('canvas'); c.width=im.naturalWidth; c.height=im.naturalHeight; const g=c.getContext('2d'); g.drawImage(im,0,0); return g.getImageData(0,0,c.width,c.height); };
  const P=px(A), Q=px(B); const W=P.width; const C=a.ch.c, gw=a.ch.g; const lum=(D, x, y)=>{ const o=(y*W+x)*4; return (D.data[o]+D.data[o+1]+D.data[o+2])/3; };
  const diff=(x0, y0, x1, y1, w, h)=>{ let s=0, n=0; for(let y=0;y<h;y+=2){ for(let x=0;x<w;x+=2){ if(Math.abs(lum(P, x0+x, y0+y)-lum(Q, x1+x, y1+y))>60) s++; n++; } } return (n?s:1e9); };          // 크게 다른 점의 수(흰 바탕이 넓어도 묽어지지 않게)
  const read=[];
  if(a.ch.m==='V'){ const top=C[0][1]; let bot=top; C.forEach((c)=>{ bot=Math.max(bot, c[1]+c[3]); }); const ys=[];
    for(let j=0;j<5;j++){ const c=C[j]; let best=1e9, by=-1; for(let y=top;y<=Math.min(P.height-c[3], bot-c[3]+4);y++){ const v=diff(c[0]+gw, c[1], c[0]+gw, y, c[2]-gw, c[3]); if(v<best){ best=v; by=y; } } ys.push([by, j]); }
    ys.sort((p, q)=>(p[0]-q[0])); ys.forEach((p)=>read.push(p[1]+1)); }
  else { for(let i=0;i<5;i++){ let best=1e9, bj=-1; for(let j=0;j<5;j++){ const w=Math.min(C[i][2], C[j][2])-gw, h=Math.min(C[i][3], C[j][3]); const v=diff(C[j][0]+gw, C[j][1], C[i][0]+gw, C[i][1], w, h); if(v<best){ best=v; bj=j; } } read.push(bj+1); } }
  return read; }"""

WAIT = "() => { const ims=[...document.querySelectorAll('.q img')]; return ims.length>0 && ims.every((i)=>i.complete) && !!document.body.getAttribute('data-pg'); }"

READ = r"""() => { const qs=[...document.querySelectorAll('.sheet:not(.ans) .q')]; const trs=[...document.querySelectorAll('.ans tr.ar')];
  return { shuf:document.getElementById('shuf').checked, shlb:((document.getElementById('shlb')||{}).innerText||''),
    q: qs.map((q)=>{ const ims=q.querySelectorAll('img'); const im=ims[ims.length-1]; const id=q.getAttribute('data-id')||''; return { id:id, no:parseInt(id.slice(id.lastIndexOf('_')+1), 10), pm:q.getAttribute('data-pm')||'', off:(q.style.display==='none'), src:im.getAttribute('src'), wm:((q.querySelector('.wy .wm')||{}).textContent||'') }; }),
    a: trs.map((tr)=>({ kc:((tr.querySelector('.kc b')||{}).textContent||''), mc:((tr.querySelector('.mc')||{}).textContent||''), ex:(((tr.querySelector('.ex')||{}).firstChild||{}).nodeValue||'') })) }; }"""


def slots(col, pitch):
    """색의 무게 중심 → 읽는 차례(위→아래 · 같은 줄은 왼→오른쪽). 돌려주는 값 = 자리마다 놓인 원래 보기 번호"""
    it = [(col['c'][str(k)]['cy'], col['c'][str(k)]['cx'], k) for k in range(1, 6) if col['c'][str(k)]['n'] > 0]
    it.sort()
    rows = []
    for cy, cx, k in it:
        if rows and cy - rows[-1][0] < pitch * 0.5:
            rows[-1][1].append((cx, k))
        else:
            rows.append([cy, [(cx, k)]])
    out = []
    for _, r in rows:
        out += [k for _, k in sorted(r)]
    return out


def run():
    Handler = functools.partial(Quiet, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(('127.0.0.1', 0), Handler)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    checks = []
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--disable-audio-output'])
        ctx = b.new_context(viewport={'width': 1300, 'height': 1000})
        ctx.route('**/*supabase.co/**', lambda r: r.abort())
        if REAL:
            keyb, qb = open(KEYPDF, 'rb').read(), open(QPDF, 'rb').read(); src = os.path.basename(QPDF)
        else:
            gp = ctx.new_page()
            gp.set_content(fake_exam_html()); qb = gp.pdf(format='A4', prefer_css_page_size=True, print_background=True)
            gp.set_content(fake_key_html()); keyb = gp.pdf(format='A4', prefer_css_page_size=True)
            gp.close(); src = '그려 만든 가짜 시험지(A4 2단 · 10문항) · 가짜 정답표'
        pg = ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('dialog', lambda d: d.accept())
        pg.goto('http://127.0.0.1:%d/index.html' % port, wait_until='networkidle')
        pg.wait_for_timeout(2400)
        for _ in range(10):
            if pg.evaluate(FIBER) and pg.evaluate("()=>!!(window.__L.state&&window.__L.state.data)"):
                break
            pg.wait_for_timeout(600)
        ver = pg.evaluate("()=>{const m=document.body.innerText.match(/v3[0-9][.][0-9]+/);return m?m[0]:'?'}")
        pg.evaluate(SEED); pg.wait_for_timeout(700)
        esid = pg.evaluate(UP, {'k': base64.b64encode(keyb).decode('ascii'), 'q': base64.b64encode(qb).decode('ascii')})
        st = None
        for _ in range(300):
            st = pg.evaluate(STAT, esid)
            if st and st['keys'] > 0 and (st['img'] > 0 or st['mem']):
                break
            pg.wait_for_timeout(400)
        pg.wait_for_timeout(1200)
        qs = pg.evaluate(QSJ, esid)
        qm = pg.evaluate(QMJ, esid)
        mc = [q for q in qs if (not q['sub']) and (not q['multi']) and q['key'] in (1, 2, 3, 4, 5)]
        print('=' * 64)
        print(' 오답 다시 풀기 정답 대조 (앱 %s) — %s' % (ver, src))
        print(' 문항 %d · 선택형 %d · 문항 그림 %d' % (len(qs), len(mc), len(qm)))
        print('=' * 64)

        # ① 정답표 읽기
        if not REAL:
            bad = [(q['no'], q['key']) for q in qs if QS.get(q['no'], (0,))[0] != q['key']]
            checks.append(('① 정답표 읽기 — 10문항 정답이 원본과 같음', len(qs) == 10 and not bad, '문항 %d · 다른 것 %s' % (len(qs), bad)))
            ex1 = [q['exp'] for q in qs if q['no'] == 1]
            checks.append(('① 해설 읽기(1번 해설 속 번호 그대로)', bool(ex1) and all(c in ex1[0] for c in '③①⑤'), (ex1 or [''])[0][:40]))
        else:
            checks.append(('① 정답표 읽기 — 선택형 정답을 읽음', len(mc) > 0, '선택형 %d' % len(mc)))

        # ② 문항 그림
        nop = [q['no'] for q in mc if str(q['no']) not in qm]
        checks.append(('② 선택형 문항마다 그림이 있음', not nop, '없는 문항 %s' % nop))
        pitch = {}
        if not REAL:
            col0 = {}
            for n in sorted(QS):
                m = qm.get(str(n))
                col0[n] = pg.evaluate(COLORS, m['img']) if m else None
                pitch[n] = 5 * 2.8346 * (m['s'] if m else 1.7)
            colored = [n for n in QS if QS[n][2] != 'P']
            lack = {n: [k for k in range(1, 6) if col0[n]['c'][str(k)]['n'] < 40] for n in colored if col0[n]}
            lack = {n: v for n, v in lack.items() if v}
            checks.append(('② 보기 다섯 개가 그림에 다 있음(«[보기]» 높이 아래 8번 포함)', not lack, '빠진 보기 %s' % lack))
            thin = {}
            for n in (4, 7, 10, 8):          # 단 맨 아래 · 도장 옆: ⑤ 줄의 잉크가 다른 줄만큼 있어야(잘리면 줄어듦)
                if not col0.get(n): continue
                ns = [col0[n]['c'][str(k)]['n'] for k in range(1, 6)]
                if ns[4] < 0.8 * sorted(ns[:4])[1]: thin[n] = ns
            checks.append(('② 단 맨 아래 ⑤ 줄이 잘리지 않음(도장 옆 4 · 7 · 10번)', not thin, str(thin)))
            base = {n: slots(col0[n], pitch[n]) for n in colored if col0[n]}
            checks.append(('② 섞기 전 그림의 색 차례 = 1·2·3·4·5', all(v == [1, 2, 3, 4, 5] for v in base.values()), str({n: v for n, v in base.items() if v != [1, 2, 3, 4, 5]})))
            has = sorted(int(k) for k, m in qm.items() if m['ch'])
            checks.append(('② 보기 칸: 세로 · 격자 문항만(번호가 지문 안 6번 · 순서 5번은 없음)', has == [1, 2, 3, 4, 7, 8, 9, 10], str(has)))

        # 가짜 학생: 선택형 전부 틀림(정답 다음 번호)
        ans = {str(q['no']): ((q['key'] % 5) + 1) for q in mc}
        pg.evaluate("(id)=>{ window.__L.setState({ activeExamSetId:id }); return 1; }", esid); pg.wait_for_timeout(200)
        pg.evaluate("(a)=>{ window.__L.applyOmr('w1', a, {}); return 1; }", ans); pg.wait_for_timeout(500)
        keyOf = {q['no']: q['key'] for q in mc}
        expOf = {q['no']: q['exp'] for q in qs}

        def popup(fn):
            with ctx.expect_page(timeout=60000) as pi:
                fn()
            w = pi.value
            w.on('dialog', lambda d: d.accept())
            w.wait_for_load_state('domcontentloaded')
            for _ in range(200):
                if w.evaluate(WAIT):
                    break
                w.wait_for_timeout(200)
            w.wait_for_timeout(700)
            w.evaluate("()=>{ window.print=()=>{ window.__printed=(window.__printed||0)+1; }; return 1; }")
            return w

        open_es = lambda: popup(lambda: pg.evaluate("(id)=>{ window.__L.printWrongSheet(['w1'], 'w1', id, 1); return 1; }", esid))

        def open_wm():
            pg.evaluate("()=>{ const L=window.__L; L.setState({ wmOpen:false }); return 1; }"); pg.wait_for_timeout(200)
            pg.evaluate("()=>{ window.__L.wmOpen(); return 1; }"); pg.wait_for_timeout(600)
            pg.evaluate("()=>{ const L=window.__L; L.setState({ wm:Object.assign({}, L.state.wm, { mode:'all' }) }); return 1; }"); pg.wait_for_timeout(300)
            return popup(lambda: pg.evaluate("()=>{ window.__L.wmGo(); return 1; }"))

        def tog(w, on):
            if w.evaluate("()=>document.getElementById('shuf').checked") != on:
                w.click('.bar label[for=shuf]'); w.wait_for_timeout(2200)

        def judge(w, tag):
            """창의 문항 · 정답 쪽을 읽어 종이와 대조. (틀림 목록, 섞인 문항 번호, {번호: pm})"""
            R = w.evaluate(READ); bad = []; shn = []; pms = {}
            for i, q in enumerate(R['q']):
                no = q['no']; a = R['a'][i]
                if no not in keyOf:
                    continue
                key = keyOf[no]; mine = ans[str(no)]
                if q['pm']:
                    shn.append(no); pms[no] = q['pm']
                    if REAL:
                        rd = w.evaluate(PIXREAD, {'orig': qm[str(no)]['img'], 'shuf': q['src'], 'ch': qm[str(no)]['ch']})
                    else:
                        rd = slots(w.evaluate(COLORS, q['src']), pitch[no])
                    if rd != [int(c) for c in q['pm']]:
                        bad.append('%d번 종이에서 읽은 차례 %s ≠ 적힌 차례 %s' % (no, rd, q['pm']))
                    wk = (rd.index(key) + 1) if (rd and key in rd) else 0; wm = (rd.index(mine) + 1) if (rd and mine in rd) else 0
                    e0 = expOf.get(no, ''); we = ''.join((CIR[rd.index(CIR.index(c) + 1)] if (c in CIR and rd and (CIR.index(c) + 1) in rd) else c) for c in e0)
                else:
                    wk, wm, we = key, mine, expOf.get(no, '')
                    if q['src'] != qm[str(no)]['img']:
                        bad.append('%d번 안 섞었는데 그림이 원본과 다름' % no)
                if a['kc'] != (CIR[wk - 1] if wk else '?'):
                    bad.append('%d번 정답 칸 %s ≠ 종이의 정답 자리 %s' % (no, a['kc'], wk))
                if a['mc'] != (CIR[wm - 1] if wm else '?'):
                    bad.append('%d번 처음 고른 답 %s ≠ %s' % (no, a['mc'], wm))
                if q['wm'] and q['wm'] != '처음 고른 답 ' + a['mc']:
                    bad.append('%d번 종이의 «처음 고른 답» 줄 %s ≠ 정답 쪽 %s' % (no, q['wm'], a['mc']))
                if a['ex'].replace(' ', '') != we.replace(' ', ''):
                    bad.append('%d번 해설 번호 %s ≠ %s' % (no, a['ex'][:30], we[:30]))
            return bad, sorted(shn), pms, R

        # ③ 시험 하나 — 섞기 끔 · 켬 · 다시 섞기
        w = open_es()
        bad, shn, _, R = judge(w, 'off')
        checks.append(('③ 섞기 끔: 정답 칸 = 원본 정답 · 처음 고른 답 · 해설 그대로', not bad and not shn, '; '.join(bad[:3])))
        allbad = []; nsh = []
        for t in range(4):
            if t == 0: tog(w, True)
            else:
                w.click('#reshuf'); w.wait_for_timeout(2200)
            bad, shn, pms, R = judge(w, 's%d' % t)
            allbad += bad; nsh.append(len(shn))
        checks.append(('③ 섞기 켬 + 다시 섞기 3번: 종이에서 읽은 정답 자리 = 정답 칸(처음 고른 답 · 해설 번호 포함)', not allbad and min(nsh) > 0, '섞인 문항 수 %s · %s' % (nsh, '; '.join(allbad[:3]))))
        if not REAL:
            checks.append(('③ 섞는 문항 = 세로 · 격자 8문항(1·2·3·4·7·8·9·10) — 지문 안 번호 6번 · 순서 5번은 그대로', shn == [1, 2, 3, 4, 7, 8, 9, 10], str(shn)))
        else:
            unsh = [q['no'] for q in mc if q['no'] not in shn and ('순서' in q['type'] or '삽입' in q['type'] or '무관' in q['type'] or '위치' in q['type'] or '흐름' in q['type'])]
            both = [q['no'] for q in mc if q['no'] in shn and ('순서' in q['type'] or '삽입' in q['type'] or '무관' in q['type'] or '위치' in q['type'] or '흐름' in q['type'])]
            checks.append(('③ 순서 · 삽입 · 무관 유형은 섞지 않음', not both, '섞인 것 %s · 안 섞은 것 %s' % (both, unsh)))

        # ④ 인쇄 → 닫기 → 다시 열기(시험 하나: 묶음 기록)
        w.click('.bar button'); w.wait_for_timeout(600)
        rec = pg.evaluate("(id)=>{ const b=((((window.__L.state.data.wrongFlow||{})[id])||{}).b||{}).w1; return (b && b.pm) ? b.pm : null; }", esid)
        want = {str(k): v for k, v in pms.items()}
        checks.append(('④ 인쇄하면 그때의 차례가 묶음 기록에 적힘', rec == want, '기록 %d문항 · 화면 %d문항' % (len(rec or {}), len(want))))
        w.close()
        w = open_es(); w.wait_for_timeout(2500)
        bad, shn2, pms2, R = judge(w, 're')
        checks.append(('④ 다시 열면 섞기가 켜진 채 같은 차례 · 정답 칸도 종이와 같음', R['shuf'] and pms2 == pms and not bad, '켜짐 %s · 같은 차례 %s · %s' % (R['shuf'], pms2 == pms, '; '.join(bad[:2]))))
        w.close()

        # ④ 오답 모아 인쇄(묶음 기록이 없는 길): 인쇄한 차례를 이 PC 가 기억
        w = open_wm()
        bad0, shn0, _, R0 = judge(w, 'wm0')
        checks.append(('④ 오답 모아 인쇄: 처음엔 섞기 꺼짐 · 정답 칸 = 원본', (not R0['shuf']) and not bad0 and len(R0['q']) > 0, '문항 %d · %s' % (len(R0['q']), '; '.join(bad0[:2]))))
        tog(w, True)
        bad, shn, pmsW, R = judge(w, 'wm1')
        checks.append(('④ 오답 모아 인쇄: 섞기 켬 — 종이에서 읽은 정답 자리 = 정답 칸', not bad and len(shn) > 0, '섞인 %d · %s' % (len(shn), '; '.join(bad[:3]))))
        w.click('.bar label[for=noans]'); w.wait_for_timeout(300)
        w.click('.bar button'); w.wait_for_timeout(500); w.close()
        w = open_wm(); w.wait_for_timeout(2500)
        w.click('.bar label[for=onlyans]'); w.wait_for_timeout(400)
        bad, shn, pmsW2, R = judge(w, 'wm2')
        checks.append(('④ 오답 모아 인쇄: «문제만» 인쇄 → 닫기 → 다시 열어 «정답만» — 같은 차례 · 정답 칸이 나눠 준 종이와 같음', R['shuf'] and pmsW2 == pmsW and not bad, '켜짐 %s · 같은 차례 %s · %s' % (R['shuf'], pmsW2 == pmsW, '; '.join(bad[:2]))))
        tog(w, False); w.click('.bar button'); w.wait_for_timeout(500); w.close()
        w = open_wm(); w.wait_for_timeout(1500)
        bad, shn, _, R = judge(w, 'wm3')
        checks.append(('④ 오답 모아 인쇄: 섞기를 끄고 인쇄하면 다음엔 안 섞인 채(기록 지움)', (not R['shuf']) and not shn and not bad, '켜짐 %s · 섞인 %d' % (R['shuf'], len(shn))))
        w.close()
        checks.append(('앱 오류 없음', not errs, str(errs[:2])))
        b.close()
    srv.shutdown()
    fails = 0
    for i, (nm, ok, memo) in enumerate(checks):
        print(' %s %2d. %s%s' % ('✓' if ok else '✗', i + 1, nm, ('' if ok else ('  ← ' + memo))))
        if not ok:
            fails += 1
    print('-' * 64)
    print(' %d항목 중 %d 통과 · %d 실패' % (len(checks), len(checks) - fails, fails))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(run())
