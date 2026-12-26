# -*- coding: utf-8 -*-
"""
오답 시험지 문항 그림 화질 (his-wsq · §8-272)
-------------------------------------------
예전 판은 문제지 PDF 를 1.7배(약 122ppi)로 그려 JPEG 0.74 로 잘라 두었다. 인쇄 창은 그 그림을
한 단 폭(약 89.5mm)에 늘려 찍으므로 A4 시험지는 약 125dpi · 모의고사 116dpi — 레이저에서 글자가 뿌옇다.
이 검사는 그 길을 밟아 «인쇄 크기 기준 dpi» · 저장 크기 · 서랍 사본 크기 · 서랍 인쇄 원본 바꾸기 ·
보기 섞기 · 인쇄 때 회색 글자색을 본다.

    py _check/his-wsq.py                 # 그려 만든 가짜 시험지(벡터 PDF)로
    py _check/his-wsq.py <시험지.pdf>     # 또는 HIS_WSQ_PDF=<시험지.pdf> — 실제 문제지로(로컬 파일 · 커밋 금지)

실제 클라우드에는 아무것도 보내지 않는다(Supabase 요청은 가로채 막음). 이름은 모두 가짜.
"""
import io, os, re, sys, json, threading, functools, http.server, socketserver

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ARG = [a for a in sys.argv[1:] if not a.startswith('-')]
PDF = (ARG[0] if ARG else os.environ.get('HIS_WSQ_PDF', '')).strip()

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


def fake_exam_html():
    """A4 · 2단 · 문항 14개(보기 ①~⑤ 한 줄씩) · [5~6] 지문 묶음 — 글자는 벡터."""
    words = 'The students who practiced every day found that the habit of reading aloud improved their confidence and accuracy in speaking'.split()
    qs = []
    for n in range(1, 15):
        body = ' '.join(words[(n + k) % len(words)] for k in range(38 + (n % 3) * 12))
        if n == 5:
            qs.append("<p class='g'>[5~6] 다음 글을 읽고, 물음에 답하시오.</p><p class='ps'>%s</p>" % (' '.join(words) + ' ' + ' '.join(reversed(words))))
        stem = '윗글의 내용과 일치하는 것은?' if n == 6 else '다음 글의 요지로 가장 알맞은 것은?'
        ch = ''.join("<div class='c'>%s %s %s</div>" % ('①②③④⑤'[k], words[(n * 3 + k) % len(words)], words[(n * 5 + k) % len(words)]) for k in range(5))
        qs.append("<div class='q'><p class='st'><b>%d.</b> %s</p><p class='ps'>%s</p>%s</div>" % (n, stem, body if n != 6 else '', ch))
    css = ("@page{size:A4;margin:16mm 14mm}body{margin:0;font-family:'Malgun Gothic',sans-serif;font-size:9.5pt;line-height:1.55;color:#111}"
           ".cols{column-count:2;column-gap:10mm}.q{break-inside:avoid;margin:0 0 7mm}.st{margin:0 0 2mm}.ps{margin:0 0 2mm;text-align:justify;font-family:'Times New Roman',serif}"
           ".c{margin:0 0 0 2mm}.g{font-weight:700;margin:0 0 2mm}")
    return "<!doctype html><meta charset=utf-8><style>%s</style><div class='cols'>%s</div>" % (css, ''.join(qs))


CROP = r"""async (wp)=>{ const L=window.__L; L._qwp=wp; const r=await fetch('/__wsq__.pdf'); const b=await r.blob();
  const f=new File([b],'t.pdf',{type:'application/pdf'}); const R=await L._cropQuestions([f]); const m=R.map; let bytes=0; const per=[];
  Object.keys(m).forEach((k)=>{ if(k==='_p'){ Object.keys(m._p).forEach((g)=>{ bytes+=m._p[g].img.length; }); return; } bytes+=m[k].img.length; per.push({n:+k, w:m[k].w, h:m[k].h, s:(m[k].s||0), fmt:m[k].img.slice(5, m[k].img.indexOf(';')), ch:!!m[k].ch, pg:(m[k].pg!=null)}); });
  if(wp) window.__R=R; else window.__R0=R; return { n:R.n, bytes:bytes, per:per, np:Object.keys(m._p||{}).length }; }"""

SEED = r"""(n)=>{ const L=window.__L; const td=L.today();
  const d=JSON.parse(JSON.stringify(L.state.data));
  d.staff={}; d.notices={}; d.reports=[]; d.records=[]; d.exams=[]; d.wrongFlow={};
  d.classes=[{id:'W1',name:'시험 오답반',owner:'관리자',schedule:{days:['월'],times:{'월':{start:'18:00',end:'20:00'}},start:'18:00',end:'20:00'},
    students:[{id:'w1',name:'가상학생',registeredAt:'2025.03.02',intake:{parentContact:'010-0000-0001'}}]}];
  const qs=Array.from({length:n},(_,i)=>({no:i+1,key:((i*3)%5)+1,pt:2,group:'요지',type:'요지',exp:'근거 문장과 선택지를 하나씩 대조한다. 근거: '+(i+1)+'번 지문 둘째 문장.'}));
  d.examSets=[{id:'WQ1',kind:'academy',name:'가상 화질 시험',date:td,grade:'고1',questions:qs,submissions:{},createdT:1,keyT:1,acad:{total:n*2,hdrTotal:n*2,form:'table'}}];
  L.setState({data:d, currentUser:'관리자', schedTeacher:'', view:'home', status:'', activeExamSetId:'WQ1'});
  const g=document.getElementById('cloud-gate'); if(g)g.remove();
  L._qimg=L._qimg||{}; L._qimg['WQ1']=window.__R.map;
  const ans={}; qs.forEach((q)=>{ ans[q.no]=(q.key%5)+1; }); L.applyOmr('w1', ans, {}); return td; }"""

# 학생 서랍에 담는 사본(_qimgFull lo) · 서랍 인쇄 때 원본으로 바꾸기(_shufAttach)
DRAWER = r"""async ()=>{ const L=window.__L; const QM=window.__R.map; const ld=(src)=>new Promise((res)=>{ const im=new Image(); im.onload=()=>res(im); im.onerror=()=>res(null); im.src=src; });
  const nos=Object.keys(QM).filter((k)=>k!=='_p').map(Number).sort((a,b)=>a-b); const one=nos.find((n)=>QM[n].pg==null && QM[n].ch) || nos[0]; const two=nos.find((n)=>QM[n].pg!=null);
  const a=await L._qimgFull(QM, one, 1); const ia=await ld(a); const full=await L._qimgFull(QM, one);
  const b=(two!=null) ? await L._qimgFull(QM, two, 1) : ''; const ib=b ? await ld(b) : null;
  const old0=window.__R0 ? window.__R0.map : {};
  const it={ id:'ex_WQ1_'+one, img:a, key:'①②③④⑤'.charAt(L.state.data.examSets[0].questions[one-1].key-1), mine:'②' };
  const it2=(two!=null) ? { id:'ex_WQ1_'+two, img:b, key:'①', mine:'②' } : null;
  const hand={ id:'c_hand_1', img:a, key:'', mine:'' };
  const groups=[{ name:'가상학생', cls:'시험 오답반', sid:'w1', items:[it].concat(it2?[it2]:[]).concat([hand]) }];
  await L._shufAttach(groups);
  return { one:one, two:two, aFmt:a.slice(5, a.indexOf(';')), aW:(ia?ia.naturalWidth:0), wantW:Math.round(QM[one].w*1.7/QM[one].s), aLen:a.length, oldLen:((old0[one]||{}).img||'').length, fullSame:(full===QM[one].img),
    bFmt:b?b.slice(5, b.indexOf(';')):'', bW:(ib?ib.naturalWidth:0), bLen:b.length,
    subOne:(it.img===QM[one].img), chOne:!!it.ch, subTwo:(it2 ? (it2.img===QM[two].img && it2.pimg===QM._p[QM[two].pg].img) : null), handKept:(hand.img===a) }; }"""

WAIT = "() => { const ims=[...document.querySelectorAll('.q img')]; return ims.length>0 && ims.every((i)=>i.complete) && !!document.body.getAttribute('data-pg'); }"

DPI = r"""() => { const im=[...document.querySelectorAll('.q img')].filter((i)=>i.offsetParent);
  const v=im.map((i)=>i.naturalWidth/(i.getBoundingClientRect().width/96)).sort((a,b)=>a-b); const mm=im.map((i)=>i.getBoundingClientRect().width*25.4/96).sort((a,b)=>a-b);
  return { n:im.length, med:Math.round(v[v.length>>1]||0), min:Math.round(v[0]||0), mm:Math.round((mm[mm.length>>1]||0)*10)/10, fmt:[...new Set(im.map((i)=>i.src.slice(5, i.src.indexOf(';'))))] }; }"""


def run():
    Handler = functools.partial(Quiet, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(('127.0.0.1', 0), Handler)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    fails, n = [], 0
    checks = []
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--disable-audio-output'])
        ctx = b.new_context(viewport={'width': 1300, 'height': 1000})
        ctx.route('**/*supabase.co/**', lambda r: r.abort())
        if PDF:
            pdfbytes = open(PDF, 'rb').read(); src = os.path.basename(PDF)
        else:
            gp = ctx.new_page(); gp.set_content(fake_exam_html()); pdfbytes = gp.pdf(format='A4', prefer_css_page_size=True); gp.close(); src = '그려 만든 가짜 시험지(A4 2단)'
        ctx.route('**/__wsq__.pdf', lambda r: r.fulfill(status=200, body=pdfbytes, headers={'content-type': 'application/pdf'}))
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
        print('=' * 60)
        print(' 오답 시험지 문항 그림 화질 검사 (앱 %s · %s)' % (ver, src))
        print('=' * 60)
        c0 = pg.evaluate(CROP, False)   # WebP 못 쓰는 브라우저 흉내 = 예전 길
        c1 = pg.evaluate(CROP, True)
        w0 = sorted(x['w'] for x in c0['per']); w1 = sorted(x['w'] for x in c1['per'])
        print('  예전 길: %d문항 · %.0fKB · 폭 중앙 %dpx · %s' % (c0['n'], c0['bytes'] / 1024, w0[len(w0) // 2], c0['per'][0]['fmt']))
        print('  새 길  : %d문항 · %.0fKB · 폭 중앙 %dpx · %s · 배율 %s' % (c1['n'], c1['bytes'] / 1024, w1[len(w1) // 2], c1['per'][0]['fmt'], c1['per'][0]['s']))
        checks.append(('① 문항 수 같음(예전 길 = 새 길 · 10문항 이상)', c0['n'] == c1['n'] and c1['n'] >= 10, (c0['n'], c1['n'])))
        checks.append(('① WebP 못 쓰면 예전 그대로(JPEG · 배율 표시 없음)', all(x['fmt'] == 'image/jpeg' and not x['s'] for x in c0['per']), c0['per'][:2]))
        checks.append(('① 새 길 = WebP · 배율 표시(s > 1.7)', all(x['fmt'] == 'image/webp' and x['s'] > 1.7 for x in c1['per']), c1['per'][:2]))
        checks.append(('① 보기 자리(ch) · 지문 묶음(pg) 수가 예전 길과 같음', sum(x['ch'] for x in c0['per']) == sum(x['ch'] for x in c1['per']) and sum(x['pg'] for x in c0['per']) == sum(x['pg'] for x in c1['per']) and c0['np'] == c1['np'],
                       (sum(x['ch'] for x in c0['per']), sum(x['ch'] for x in c1['per']), c0['np'], c1['np'])))
        checks.append(('① 저장 크기 예전의 2배 이하', c1['bytes'] <= 2 * c0['bytes'], (c0['bytes'], c1['bytes'])))
        # ② 인쇄 창 — 한 단 폭에 찍히는 dpi
        pg.evaluate(SEED, c1['n']); pg.wait_for_timeout(500)
        with ctx.expect_page(timeout=60000) as pi:
            pg.evaluate("()=>{ window.__L.printWrongSheet(['w1'], 'w1', 'WQ1', 1); return 1; }")
        w = pi.value
        w.wait_for_load_state('domcontentloaded')
        for _ in range(150):
            if w.evaluate(WAIT):
                break
            w.wait_for_timeout(200)
        w.wait_for_timeout(500)
        d1 = w.evaluate(DPI)
        print('  인쇄 창: 문항 그림 %d장 · 찍히는 폭 %.1fmm · 인쇄 dpi 중앙 %d (최소 %d) · %s' % (d1['n'], d1['mm'], d1['med'], d1['min'], d1['fmt']))
        checks.append(('② 인쇄 크기 기준 dpi 중앙 270 이상(약 300 목표)', d1['med'] >= 270, d1))
        # ③ 보기 섞기 — 큰 그림에서도 섞임 · 크기 그대로
        NW = "()=>[...document.querySelectorAll('.q img')].filter((i)=>i.offsetParent).map((i)=>[i.naturalWidth, i.naturalHeight])"
        nw0 = w.evaluate(NW)
        w.click('.bar label[for=shuf]'); w.wait_for_timeout(1500)
        sh = w.evaluate("""()=>{ const im=[...document.querySelectorAll('.q img')].filter((i)=>i.offsetParent); return { n:im.length, jpg:im.filter((i)=>i.src.indexOf('data:image/jpeg')===0).length }; }""")
        nw1 = w.evaluate(NW)
        checks.append(('③ 보기 섞기 켬 → 섞인 그림 생김 · 그림 크기(px) 하나도 안 바뀜', sh['jpg'] >= 1 and nw0 == nw1, (sh, nw0[:3], nw1[:3])))
        # ④ 인쇄 때 작은 회색 글자 · 정답 표 선
        w.emulate_media(media='print')
        col = w.evaluate("""()=>{ const g=(s,p)=>{ const e=document.querySelector(s); return e?getComputedStyle(e)[p]:''; }; return { qh:g('.qh span','color'), ft:g('.ft','color'), h4:g('.ans h4 span','color'), td:g('.ans td','borderTopColor'), ex:g('.ans td.ex','color') }; }""")
        pdfb = w.pdf(format='A4', prefer_css_page_size=True)
        w.emulate_media(media='screen')
        col2 = w.evaluate("""()=>{ const e=document.querySelector('.qh span'); return e?getComputedStyle(e).color:''; }""")
        checks.append(('④ 인쇄 때 회색 작은 글자 진하게(#45413a) · 표 선(#b3ab95) · 화면 색은 그대로', col['qh'] == 'rgb(69, 65, 58)' and col['ft'] == 'rgb(69, 65, 58)' and col['h4'] == 'rgb(69, 65, 58)' and col['td'] == 'rgb(179, 171, 149)' and col2 == 'rgb(113, 108, 91)', (col, col2)))
        try:
            import fitz
            dd = fitz.open(stream=pdfb, filetype='pdf'); pq = dd[0]; vals = []
            for im in pq.get_images(full=True):
                rr = pq.get_image_rects(im[0])
                if rr and rr[0].width > 200:
                    vals.append(im[2] / (rr[0].width / 72))
            vals.sort(); fonts = set(f[3] for pp in dd for f in pp.get_fonts())
            last = dd[len(dd) - 1]
            print('  PDF: %d쪽 · %.0fKB · 1쪽 그림 dpi 중앙 %d · 정답 쪽 그림 %d장 · 글꼴 %d벌' % (len(dd), len(pdfb) / 1024, vals[len(vals) // 2] if vals else 0, len(last.get_images()), len(fonts)))
            checks.append(('④ PDF 안 문항 그림 dpi 중앙 270 이상', bool(vals) and vals[len(vals) // 2] >= 270, vals[:4]))
            checks.append(('④ 정답 · 해설 쪽 = 글자(벡터) · 그림 0 · 글꼴 박힘', len(last.get_images()) == 0 and len(last.get_text()) > 20 and len(last.get_fonts()) >= 1, (len(last.get_images()), len(last.get_fonts()))))
        except ImportError:
            print('  (PyMuPDF 없음 — PDF 안 해상도 검사 건너뜀)')
        w.close()
        # ⑤ 학생 서랍 사본 = 예전 해상도(줄 크기 그대로) · 서랍 인쇄는 시험 원본(고해상도)으로
        dr = pg.evaluate(DRAWER)
        checks.append(('⑤ 서랍 사본(지문 없는 문항) = JPEG · 예전 해상도(폭 ±2px) · 크기 예전의 1.3배 이하', dr['aFmt'] == 'image/jpeg' and abs(dr['aW'] - dr['wantW']) <= 2 and dr['aLen'] <= 1.3 * max(1, dr['oldLen']), dr))
        checks.append(('⑤ 화면 크게 보기(_qimgFull 기본)는 원본 그대로', dr['fullSame'], dr['fullSame']))
        checks.append(('⑤ 서랍 인쇄: ex_ 문항은 시험 원본 그림으로 · 보기 자리 붙음', dr['subOne'] and dr['chOne'], (dr['subOne'], dr['chOne'])))
        if dr['two'] is not None:
            checks.append(('⑤ 서랍 인쇄: 지문 묶음 문항은 지문 · 문항 두 장(원본)으로', dr['subTwo'] is True and dr['bFmt'] == 'image/jpeg', (dr['subTwo'], dr['bFmt'], dr['bW'])))
        checks.append(('⑤ 손으로 담은 사진(ex_ 아님)은 그대로', dr['handKept'], dr['handKept']))
        checks.append(('자바스크립트 오류 0', not errs, errs[:3]))
        for desc, ok, dbg in checks:
            n += 1
            print('  %s %s' % ('OK ' if ok else '실패', desc))
            if not ok:
                fails.append(desc)
                print('       ', json.dumps(dbg, ensure_ascii=False)[:600])
        b.close()
    srv.shutdown()
    print()
    print('  %d항목 중 실패 %d' % (n, len(fails)))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(run())
