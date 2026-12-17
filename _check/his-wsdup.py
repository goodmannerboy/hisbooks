# -*- coding: utf-8 -*-
"""
오답 모아 인쇄 — 결재란이 문항 그림에 붙지 않는가 · 두 시험에 똑같이 나온 문항은 한 번만 (his-wsdup · §8-280)
---------------------------------------------------------------------------------------------
원장님 12-17 캡처: 오답 모아 인쇄 끝에 대동고 쪽집게 1번(Monuments Men)이 왼 · 오른 단에 똑같이 두 번,
둘 다 원본 시험지의 결재란(부장 · 교감 · 교장) 표까지 붙어 나왔다.
  · 결재란: 첫 쪽 오른 단 맨 위에 결재란이 있으면, 읽는 차례로 «왼 단 마지막 문항 → 결재란 → 오른 단 첫 문항»이라
    결재란 글줄이 왼 단 마지막 문항(1번)의 둘째 조각으로 잘려 붙었다.
  · 두 번: 25문항 최빈출과 45문항 4차가 1번을 똑같이 실었고(배점만 다름) 학생이 둘 다 틀려 두 시험의 1번이 각각 담겼다.

가짜 시험지 셋(벡터 PDF · 결재란은 빨강 · 보기 ⑤ 줄은 파랑으로 찍어 그림에서 색으로 셈):
  A  2쪽 · 2단 · 6문항 — 1쪽 오른 단 맨 위 결재란(대동고 꼴) · 2쪽 오른 단 마지막 문항 바로 아래 결재란
  B  1쪽 · 2단 · 6문항 — 3번 = A 1번과 글이 같음(번호 · 배점만 다름) · 4번 = 같은 지문 다른 문항 · 5번 = A 2번과 글은 같고 정답이 다름
  C  = A 와 같은 PDF(같은 시험을 두 번 올린 꼴) — 글 지문이 없는 옛 그림이어도 그림이 같으면 한 번

    py _check/his-wsdup.py

실제 클라우드에는 아무것도 보내지 않는다(Supabase 요청은 가로채 막음). 이름은 모두 가짜.
"""
import io, os, sys, base64, threading, functools, http.server, socketserver

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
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

BLUE = '#0000dd'
PASS1 = ['During the war a group of scholars risked everything',
         'to protect priceless works of art from ruin and theft.',
         'They were not soldiers but professors and architects',
         'who volunteered to save the cultural heritage of Europe.',
         'Their search for the stolen treasures has since been',
         'called the greatest treasure hunt in modern history.',
         'When the war turned the stolen objects came under threat',
         'because the retreating army was ordered to destroy them.']
OPT1 = ['They were trained soldiers sent by the Allied forces.',
        'They persuaded the Allied forces not to bomb museums.',
        'They visited areas that had already been destroyed.',
        'The stolen works were hidden in castles and mines.',
        'Hitler ordered his forces to protect everything of value.']
PASS2 = ['Color blindness is a common visual disability in which',
         'people find it difficult to tell some colors apart.',
         'This causes problems when charts use only colors to',
         'show the differences between sets of information.',
         'Accessible websites use other indicators along with',
         'the colors so that everyone can tell the lines apart.']
OPT2 = ['Color blindness is a rare condition among adults.',
        'Charts that use only colors can confuse some readers.',
        'Accessible websites remove every color from charts.',
        'Dotted lines are never used on accessible websites.',
        'Only people with disabilities benefit from accessibility.']


def other(n):
    """다른 문항(서로 다른 글)"""
    w = ['river', 'mountain', 'library', 'garden', 'harbor', 'village', 'market', 'forest', 'island', 'bridge']
    ps = ['The %s near the old town was quiet in the morning,' % w[n % 10],
          'and the people who lived there spent the day %s.' % ['reading', 'walking', 'fishing', 'painting', 'cooking', 'singing'][n % 6],
          'Visitors often said that the %s felt like home.' % w[(n + 3) % 10],
          'Number %d of this set describes a different scene.' % n]
    op = ['%s choice %s for set %d' % (w[(n + k) % 10], 'ABCDE'[k], n) for k in range(5)]
    return ps, op


def q_lines(no, stem, ps, op, pt='2', blue5=False):
    out = ['<b>%d.</b> %s <span class="pt">[%s점]</span>' % (no, stem, pt)]
    out += ps
    for k in range(5):
        t = op[k]
        out.append("<span class='n'>%s </span>%s" % (CIR[k], ("<span style='color:%s'>%s</span>" % (BLUE, t)) if (blue5 and k == 4) else t))
    return out


N = 52


def col(parts):
    L = [''] * N
    for at, ls in parts:
        for i, t in enumerate(ls):
            L[at + i] = t
    return ''.join("<div class='l'>%s</div>" % t for t in L)


APPROVAL = ("<table class='ap'><tr><th>부 장</th><th>교 감</th><th>교 장</th></tr><tr><td></td><td></td><td></td></tr></table>")
CSS = ("@page{size:A4;margin:0}*{box-sizing:border-box}body{margin:0;font-family:'Malgun Gothic','Apple SD Gothic Neo',sans-serif;font-size:9.5pt;color:#111}"
       ".pg{position:relative;width:210mm;height:297mm;overflow:hidden;page-break-after:always}"
       ".c{position:absolute;top:16mm;width:86mm}.c0{left:14mm}.c1{left:110mm}"
       ".l{height:5mm;line-height:5mm;white-space:nowrap;overflow:hidden}.pt{font-weight:700}"
       ".ap{position:absolute;right:0;border-collapse:collapse;color:#e00000}.ap th,.ap td{border:1.2px solid #e00000;width:16mm;text-align:center;font-weight:700}"
       ".ap th{height:5mm;line-height:4.4mm;font-size:9pt}.ap td{height:10mm}"
       ".f1{position:absolute;left:14mm;top:284mm}.f2{position:absolute;left:100mm;top:284mm}.f3{position:absolute;left:14mm;top:289mm;font-size:8pt}")


def page(a, b, k, tot, extra=''):
    foot = ("<div class='f1'>가상고 1학년 영어</div><div class='f2'>( %d - %d )</div>"
            "<div class='f3'>이 시험문제의 저작권은 히즈어학원에 있습니다.</div>") % (tot, k)
    return "<div class='pg'><div class='c c0'>%s</div><div class='c c1'>%s</div>%s%s</div>" % (a, b, extra, foot)


STEM1 = '다음 글의 내용과 일치하는 것은?'
STEM2 = '다음 글의 내용과 일치하지 않는 것은?'


def exam_a():
    # 1쪽: 왼 단 = 1번(긴 문항 하나) · 오른 단 = 결재란(맨 위) → 2번 · 3번
    q1 = q_lines(1, STEM1, PASS1 + PASS1[:4], OPT1, blue5=True)
    q2 = q_lines(2, STEM2, PASS2, OPT2)
    p3, o3 = other(3)
    p1c0 = col([(0, q1)])
    p1c1 = col([(4, q2), (19, q_lines(3, '다음 글의 주제로 가장 알맞은 것은?', p3 + p3, o3))])
    ap1 = "<div style='position:absolute;top:16mm;left:110mm;width:86mm'>%s</div>" % APPROVAL
    # 2쪽: 왼 단 = 4번 · 5번 · 오른 단 = 6번(⑤ 줄 파랑) → 바로 아래 결재란
    p4, o4 = other(4)
    p5, o5 = other(5)
    q6 = q_lines(6, STEM1, PASS1[:6], OPT1, blue5=True)
    p2c0 = col([(0, q_lines(4, '다음 글의 요지로 가장 알맞은 것은?', p4 + p4, o4)), (16, q_lines(5, '다음 글의 제목으로 가장 알맞은 것은?', p5 + p5, o5))])
    p2c1 = col([(10, q6)])
    ap2 = "<div style='position:absolute;top:%dmm;left:110mm;width:86mm'>%s</div>" % (16 + 5 * (10 + len(q6)) + 3, APPROVAL)
    return "<!doctype html><meta charset=utf-8><style>%s</style>%s%s" % (CSS, page(p1c0, p1c1, 1, 2, ap1), page(p2c0, p2c1, 2, 2, ap2))


def exam_b():
    # 3번 = A 1번과 같은 글(번호 · 배점만 다름) · 4번 = 같은 지문 다른 문항 · 5번 = A 2번과 같은 글(정답만 다름)
    p1, o1 = other(11)
    p2, o2 = other(12)
    p6, o6 = other(16)
    q3 = q_lines(3, STEM1, PASS1 + PASS1[:4], OPT1, pt='3.3', blue5=True)
    q4 = q_lines(4, '윗글의 밑줄 친 부분의 의미로 가장 알맞은 것은?', PASS1[:6], ['to keep the art', 'to sell the art', 'to copy the art', 'to hide the art', 'to burn the art'])
    c0 = col([(0, q_lines(1, '다음 글의 요지로 가장 알맞은 것은?', p1, o1)), (11, q_lines(2, '다음 글의 주제로 가장 알맞은 것은?', p2, o2)), (22, q3)])
    c1 = col([(0, q4), (13, q_lines(5, STEM2, PASS2, OPT2)), (26, q_lines(6, '다음 글의 제목으로 가장 알맞은 것은?', p6 + p6, o6))])
    return "<!doctype html><meta charset=utf-8><style>%s</style>%s" % (CSS, page(c0, c1, 1, 1))


KEY_A = {1: 2, 2: 3, 3: 4, 4: 1, 5: 5, 6: 2}
KEY_B = {1: 3, 2: 1, 3: 2, 4: 4, 5: 5, 6: 3}          # 3번 = A 1번과 같은 정답 · 5번은 A 2번(③)과 다른 정답


def key_html(K, nm):
    rows = ''.join("<tr><td>%d</td><td>%s</td><td>가상 교과서 1과<br>일치</td><td class='e'>근거 문장과 선택지를 하나씩 대조한다.</td></tr>" % (n, CIR[K[n] - 1]) for n in sorted(K))
    css = ("@page{size:A4;margin:14mm}body{font-family:'Malgun Gothic',sans-serif;font-size:10pt}table{border-collapse:collapse;width:100%}"
           "td,th{border:1px solid #999;padding:4px 6px;text-align:center}td.e{text-align:left}")
    return ("<!doctype html><meta charset=utf-8><style>%s</style><h2>정답 및 해설</h2><p>%s · 선택형 %d문항</p>"
            "<table><tr><th>문항</th><th>정답</th><th>출처·유형</th><th>해설</th></tr>%s</table>") % (css, nm, len(K), rows)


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

NAME = r"""(a)=>{ const L=window.__L; const d=JSON.parse(JSON.stringify(L.state.data)); const es=d.examSets.find((x)=>x.id===a[0]); es.name=a[1]; es.createdT=a[2]; L.setState({data:d}); return 1; }"""

# 그림 안 빨강(결재란) · 파랑(보기 ⑤ 줄) 점 수
INK = r"""async (a)=>{ const m=await window.__L._qimgGet(a[0]); const q=(m||{})[a[1]]; if(!q) return null;
  const im=await new Promise((res)=>{ const i=new Image(); i.onload=()=>res(i); i.onerror=()=>res(null); i.src=q.img; }); if(!im) return null;
  const c=document.createElement('canvas'); c.width=im.naturalWidth; c.height=im.naturalHeight; const g=c.getContext('2d'); g.drawImage(im,0,0); const d=g.getImageData(0,0,c.width,c.height).data;
  let red=0, blue=0; for(let o=0;o<d.length;o+=4){ const r=d[o], gg=d[o+1], b=d[o+2]; if(r>150 && gg<90 && b<90) red++; else if(b>150 && r<90 && gg<90) blue++; }
  return { red:red, blue:blue, s:(q.s||1.7), w:c.width, h:c.height, tx:!!q.tx }; }"""

WAIT = "() => { const ims=[...document.querySelectorAll('.q img')]; return ims.length>0 && ims.every((i)=>i.complete) && !!document.body.getAttribute('data-pg'); }"

READ = r"""() => { const qs=[...document.querySelectorAll('.sheet:not(.ans) .q')]; const trs=[...document.querySelectorAll('.ans tr.ar')];
  return { q: qs.map((q)=>({ id:q.getAttribute('data-id')||'', src:q.getAttribute('data-src')||'', ex:q.getAttribute('data-ex')||'', on:(q.style.display!=='none') })),
    a: trs.map((tr)=>({ src:((tr.querySelector('td.l')||{}).textContent||''), on:(tr.style.display!=='none') })),
    exs: [...document.querySelectorAll('#exs option')].map((o)=>o.value).filter((v)=>!!v) }; }"""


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
        gp = ctx.new_page()
        pdf = {}
        for nm, html in (('A', exam_a()), ('B', exam_b()), ('kA', key_html(KEY_A, '가상고 A')), ('kB', key_html(KEY_B, '가상고 B'))):
            gp.set_content(html)
            pdf[nm] = gp.pdf(format='A4', prefer_css_page_size=True, print_background=True)
        gp.close()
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

        def upload(kb, qb, name, ct, keys):
            esid = pg.evaluate(UP, {'k': base64.b64encode(kb).decode('ascii'), 'q': base64.b64encode(qb).decode('ascii')})
            for _ in range(300):
                st = pg.evaluate(STAT, esid)
                if st and st['keys'] > 0 and (st['img'] > 0 or st['mem']):
                    break
                pg.wait_for_timeout(400)
            pg.wait_for_timeout(1200)
            pg.evaluate(NAME, [esid, name, ct]); pg.wait_for_timeout(200)
            ans = {str(n): ((k % 5) + 1) for n, k in keys.items()}          # 전부 틀림
            pg.evaluate("(id)=>{ window.__L.setState({ activeExamSetId:id }); return 1; }", esid); pg.wait_for_timeout(200)
            pg.evaluate("(a)=>{ window.__L.applyOmr('w1', a, {}); return 1; }", ans); pg.wait_for_timeout(500)
            return esid

        A = upload(pdf['kA'], pdf['A'], '가상 A', 1, KEY_A)
        B = upload(pdf['kB'], pdf['B'], '가상 B', 2, KEY_B)
        print('=' * 64)
        print(' 오답 모아 인쇄 — 결재란 · 같은 문항 두 번 (앱 %s)' % ver)
        print('=' * 64)

        ink = {k: pg.evaluate(INK, [A, k]) for k in ('1', '2', '6')}
        inkB3 = pg.evaluate(INK, [B, '3'])
        print(' 그림 점 수: A1 %s · A2 %s · A6 %s · B3 %s' % (ink['1'], ink['2'], ink['6'], inkB3))
        checks.append(('① 첫 쪽 오른 단 맨 위 결재란이 왼 단 1번 그림에 붙지 않음', bool(ink['1']) and ink['1']['red'] == 0, str(ink['1'])))
        checks.append(('② 결재란 바로 아래 오른 단 첫 문항(2번) 그림에도 결재란 없음', bool(ink['2']) and ink['2']['red'] == 0, str(ink['2'])))
        checks.append(('③ 마지막 쪽 단 맨 아래 결재란 — 바로 위 6번 그림에 결재란 없음', bool(ink['6']) and ink['6']['red'] == 0, str(ink['6'])))
        okb = bool(ink['1'] and ink['6']) and ink['6']['blue'] >= 0.9 * ink['1']['blue'] > 0
        checks.append(('④ 결재란 바로 위 6번의 ⑤ 줄이 잘리지 않음(1번 ⑤ 줄과 같은 글 · 잉크 90% 이상)', okb, 'A1 %s · A6 %s' % ((ink['1'] or {}).get('blue'), (ink['6'] or {}).get('blue'))))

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
            w.evaluate("()=>{ window.print=()=>{}; return 1; }")
            return w

        def open_wm(ex=None):
            pg.evaluate("()=>{ const L=window.__L; L.setState({ wmOpen:false }); return 1; }"); pg.wait_for_timeout(200)
            pg.evaluate("()=>{ window.__L.wmOpen(); return 1; }"); pg.wait_for_timeout(600)
            pg.evaluate("(ex)=>{ const L=window.__L; L.setState({ wm:Object.assign({}, L.state.wm, { cid:'W1', mode:'all', ord:'type', ex:ex }) }); return 1; }", ex); pg.wait_for_timeout(300)
            w = popup(lambda: pg.evaluate("()=>{ window.__L.wmGo(); return 1; }"))
            msg = pg.evaluate("()=>String((window.__L.state.wm||{}).msg||'')")
            return w, msg

        w, msg = open_wm()
        R = w.evaluate(READ)
        srcs = [q['src'] for q in R['q']]
        both = [s for s in srcs if ('가상 A 1번' in s and '가상 B 3번' in s)]
        lone = [s for s in srcs if s in ('가상 A 1번', '가상 B 3번')]
        checks.append(('⑤ 두 시험에 똑같이 나온 문항(A 1번 = B 3번 · 배점만 다름) — 한 번만 · 출처에 두 시험', len(both) == 1 and not lone and len(srcs) == 11, '문항 %d · 합친 것 %s · 따로 %s' % (len(srcs), both, lone)))
        checks.append(('⑥ 같은 지문 다른 문항(B 4번) · 같은 글 다른 정답(B 5번)은 그대로 남음', ('가상 B 4번' in srcs) and ('가상 B 5번' in srcs) and ('가상 A 2번' in srcs), str(sorted(srcs))))
        checks.append(('⑦ 정답 쪽 줄 = 문항 수 · 차례가 같음', [a['src'] for a in R['a']] == srcs, '정답 %d줄 · 문항 %d' % (len(R['a']), len(srcs))))
        vis = {}
        for v in R['exs']:
            w.select_option('#exs', v); w.wait_for_timeout(900)
            r2 = w.evaluate(READ)
            vis[v] = [q['src'] for q in r2['q'] if q['on']]
        okx = len(vis) == 2 and all(any(('가상 A 1번' in s and '가상 B 3번' in s) for s in v) for v in vis.values()) and sum(len(v) for v in vis.values()) == 12
        checks.append(('⑧ 인쇄 창 «시험» 고르기: 어느 시험을 골라도 합친 문항이 보임', okx, str({k: len(v) for k, v in vis.items()})))
        checks.append(('⑨ 화면 안내에 «한 번만 담았어요»', '한 번만' in msg, msg))
        w.close()

        # 옛 그림(글 지문 없음) — 같은 PDF 를 두 시험에 올림: 그림이 같으면 한 번
        C = upload(pdf['kA'], pdf['A'], '가상 C', 3, KEY_A)
        pg.evaluate("(ids)=>{ const L=window.__L; ids.forEach((id)=>{ const m=(L._qimg||{})[id]; if(!m) return; Object.keys(m).forEach((k)=>{ if(k==='_p'){ Object.keys(m._p).forEach((g)=>{ delete m._p[g].tx; }); return; } delete m[k].tx; }); }); return 1; }", [A, B, C])
        w, msg = open_wm({A: 1, C: 1})
        R = w.evaluate(READ)
        srcs = [q['src'] for q in R['q']]
        okc = len(srcs) == 6 and all(('가상 A' in s and '가상 C' in s) for s in srcs)
        checks.append(('⑩ 옛 그림(글 지문 없음): 같은 PDF 를 두 시험에 올리면 그림이 같아 한 번', okc, str(srcs)))
        w.close()
        w, msg = open_wm({A: 1, B: 1})
        R = w.evaluate(READ)
        checks.append(('⑪ 옛 그림 A · B(그림이 다름)는 예전처럼 따로 — 시스템이 짐작으로 빼지 않음', len(R['q']) == 12, '문항 %d' % len(R['q'])))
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
