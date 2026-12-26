# -*- coding: utf-8 -*-
"""
오답 다시 풀기 인쇄 창 — «정답만» 쪽 무너짐 (his-wsprint · §8-271)
-------------------------------------------------------------
예전 판은 «문제만»을 고른 채 다른 단추(풀이 여백 · 양면 · 보기 섞기 · 다시 섞기 ·
처음 고른 답 줄)를 누르면 숨은(display:none) 정답 쪽을 재서 줄마다 쪽을 새로 만들었다
→ «정답만»으로 바꾸면 16문항이 16쪽 · 쪽마다 높이 108px 띠 · 다음 쪽이 위를 덮음.
(«정답만»에서 누르면 숨은 학생 쪽이 한 쪽에 한 문항씩으로 무너졌다.)
이 검사는 가짜 이름 시드 · 그려 만든 문항 그림으로 그 길을 밟고 쪽 수 · 높이 · PDF 쪽 수를 본다.

    py _check/his-wsprint.py

실제 클라우드에는 아무것도 보내지 않는다(Supabase 요청은 가로채 막음).
"""
import io, os, re, sys, json, threading, functools, http.server, socketserver

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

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

# 반 하나 · 가짜 학생 하나 · 시험 둘(WS1 = 24문항 중 16문항 틀림 · WS2 = 해설이 한 쪽보다 긴 문항 하나 + 짧은 셋)
SEED = r"""()=>{
  const L=window.__L; const td=L.today();
  const d=JSON.parse(JSON.stringify(L.state.data));
  d.staff={}; d.notices={}; d.reports=[]; d.records=[]; d.exams=[]; d.wrongFlow={};
  d.classes=[{id:'W1',name:'시험 오답반',owner:'관리자',schedule:{days:['월'],times:{'월':{start:'18:00',end:'20:00'}},start:'18:00',end:'20:00'},
    students:[{id:'w1',name:'가상학생',registeredAt:'2025.03.02',intake:{parentContact:'010-0000-0001'}}]}];
  const TY=['어휘','어법','본문','빈칸','요지','순서'];
  const qs=(n,ex)=>Array.from({length:n},(_,i)=>({no:i+1,key:((i*3)%5)+1,pt:2,group:TY[i%6],type:TY[i%6],exp:(ex?ex(i+1):'지문의 근거 문장과 선택지를 하나씩 대조하면 정답이 보인다. 근거: '+(i+1)+'번 지문 둘째 문장.')}));
  const LONG='해설이 아주 긴 문항 — '+Array.from({length:150},(_,k)=>'근거 문장 '+(k+1)+'을 다시 읽고 선택지와 하나씩 대조한다.').join(' ');
  d.examSets=[
    {id:'WS1',kind:'academy',name:'가상 오답 시험',date:td,grade:'고1',questions:qs(24),submissions:{},createdT:1,keyT:1,acad:{total:48,hdrTotal:48,form:'table'}},
    {id:'WS2',kind:'academy',name:'가상 긴 해설 시험',date:td,grade:'고1',questions:qs(4,(n)=>(n===2?LONG:'짧은 해설 '+n)),submissions:{},createdT:2,keyT:2,acad:{total:8,hdrTotal:8,form:'table'}}];
  L.setState({data:d, currentUser:'관리자', schedTeacher:'', view:'home', status:'', activeExamSetId:'WS1'});
  const g=document.getElementById('cloud-gate'); if(g)g.remove();
  const pic=(n,h)=>{ const c=document.createElement('canvas'); c.width=900; c.height=h; const x=c.getContext('2d');
    x.fillStyle='#fff'; x.fillRect(0,0,900,h); x.fillStyle='#222'; x.font='bold 30px sans-serif'; x.fillText(n+'. 다음 글의 내용으로 알맞은 것은?',20,46);
    x.font='22px sans-serif'; for(let y=90;y<h-200;y+=34) x.fillText('가상 지문 줄 — The quick brown fox jumps over the lazy dog '+y,20,y);
    for(let k=0;k<5;k++) x.fillText('①②③④⑤'.charAt(k)+' 보기 '+(k+1),40,h-180+k*34); return c.toDataURL('image/jpeg',.7); };
  L._qimg=L._qimg||{};
  const o1={}; for(let n=1;n<=24;n++) o1[n]={img:pic(n,420+(n%4)*70)}; L._qimg['WS1']=o1;
  const o2={}; for(let n=1;n<=4;n++) o2[n]={img:pic(n,450)}; L._qimg['WS2']=o2;
  return {today:td};
}"""

GRADE = r"""(a)=>{ const L=window.__L; L.setState({activeExamSetId:a.es}); const es=L.state.data.examSets.find((x)=>x.id===a.es);
  const ans={}; es.questions.forEach((q)=>{ ans[q.no]=(a.wrong.indexOf(q.no)>=0)?((q.key%5)+1):q.key; }); L.applyOmr('w1', ans, {}); return 1; }"""

WAIT = "() => { const ims=[...document.querySelectorAll('.q img')]; return ims.length>0 && ims.every((i)=>i.complete) && !!document.body.getAttribute('data-pg'); }"

READ = r"""() => { const P=[...document.querySelectorAll('.pg')]; const A=P.filter((p)=>p.classList.contains('pa')); const Q=P.filter((p)=>!p.classList.contains('pa') && !p.classList.contains('pb'));
  const r=(e)=>e.getBoundingClientRect();
  const lap=(L9)=>{ let n=0; for(let i=1;i<L9.length;i++){ if(r(L9[i]).top < r(L9[i-1]).bottom-1) n++; } return n; };
  const short=A.filter((p)=>{ const b=p.querySelector('.abody'); const f=p.querySelector('.ft'); return b && f && (r(f).top < r(b).top + b.scrollHeight - 2); }).length;
  return { sel:['allpg','noans','onlyans'].filter((id)=>document.getElementById(id).checked), sum:document.getElementById('sum').innerText,
    nA:A.length, nQ:Q.length, nB:P.length-A.length-Q.length, ah:A.map((p)=>Math.round(r(p).height)), rows:A.map((p)=>p.querySelectorAll('tr.ar').length),
    qper:Q.map((p)=>p.querySelectorAll('.q').length), pn:A.map((p)=>((p.querySelector('.pn')||{}).textContent||'')),
    lapA:lap(A), lapQ:lap(Q), shortA:short, live:document.body.classList.contains('pgd') }; }"""


def run():
    Handler = functools.partial(Quiet, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(('127.0.0.1', 0), Handler)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    fails, n = [], 0
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--disable-audio-output'])
        ctx = b.new_context(viewport={'width': 1300, 'height': 1000})
        ctx.route('**/*supabase.co/**', lambda r: r.abort())
        pg = ctx.new_page()
        errs, warns = [], []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('dialog', lambda d: d.accept())
        pg.goto('http://127.0.0.1:%d/index.html' % port, wait_until='networkidle')
        pg.wait_for_timeout(2400)
        for _ in range(10):
            if pg.evaluate(FIBER) and pg.evaluate("()=>!!(window.__L.state&&window.__L.state.data)"):
                break
            pg.wait_for_timeout(600)
        ver = pg.evaluate("()=>{const m=document.body.innerText.match(/v3[0-9][.][0-9]+/);return m?m[0]:'?'}")
        info = pg.evaluate(SEED)
        pg.wait_for_timeout(800)
        pg.evaluate(GRADE, {'es': 'WS1', 'wrong': [1, 2, 3, 5, 6, 8, 9, 11, 12, 14, 15, 17, 18, 20, 21, 23]}); pg.wait_for_timeout(300)
        pg.evaluate(GRADE, {'es': 'WS2', 'wrong': [1, 2, 3, 4]}); pg.wait_for_timeout(300)
        pg.evaluate("()=>{ try{ localStorage.removeItem('__his_wmDpx'); }catch(e){} return 1; }")

        def pop_open(es):
            with ctx.expect_page(timeout=60000) as pi:
                pg.evaluate("(es)=>{ window.__L.printWrongSheet(['w1'], 'w1', es, 1); return 1; }", es)
            w = pi.value
            w.on('console', lambda m: warns.append(m.text) if 'wrongSheet' in m.text else None)
            w.wait_for_load_state('domcontentloaded')
            for _ in range(150):
                if w.evaluate(WAIT):
                    break
                w.wait_for_timeout(200)
            w.wait_for_timeout(500)
            return w

        def radio(w, id):
            w.click('.bar label[for=%s]' % id); w.wait_for_timeout(250)

        def tog(w, id):
            w.click('.bar label[for=%s]' % id); w.wait_for_timeout(700)

        def sp(w, v):
            w.select_option('#sp', v); w.wait_for_timeout(700)

        def pdfn(w):
            w.emulate_media(media='print')
            bts = w.pdf(format='A4', prefer_css_page_size=True)
            w.emulate_media(media='screen')
            return len(re.findall(rb'/Type\s*/Page[^s]', bts))

        print('=' * 60)
        print(' 오답 다시 풀기 인쇄 창 «정답만» 쪽 검사 (앱 %s · 기준일 %s)' % (ver, info['today']))
        print('=' * 60)
        checks = []
        # ① 기준 — 새 창 그대로(문제 + 정답)
        w = pop_open('WS1')
        m0 = w.evaluate(READ)
        checks.append(('① 새 창: 쪽 상자 · 정답 쪽 1 · 16줄 · «1 / 1쪽»', m0['live'] and m0['nA'] == 1 and m0['rows'] == [16] and '1 / 1쪽' in m0['pn'][0], m0))
        A4 = m0['ah'][0] if m0['ah'] else 0
        checks.append(('① 정답 쪽 높이 = A4 쪽 상자(1100px 넘음)', A4 > 1100, A4))
        # ② 원장님 길: 문제만 → 풀이 여백 바꿈(쪽 다시 나눔) → 정답만
        radio(w, 'noans'); sp(w, '22'); sp(w, '0'); radio(w, 'onlyans')
        m1 = w.evaluate(READ)
        checks.append(('② 문제만에서 다시 나눈 뒤 정답만: 정답 쪽 1 · 16줄', m1['nA'] == 1 and m1['rows'] == [16], (m1['nA'], m1['rows'][:6])))
        checks.append(('② 정답 쪽 높이 그대로(띠로 줄지 않음) · 겹침 0 · 꼬리가 표를 덮지 않음', m1['ah'] == [A4] and m1['lapA'] == 0 and m1['shortA'] == 0, (m1['ah'][:4], m1['lapA'], m1['shortA'])))
        checks.append(('② 위 줄 «양면 종이 1장»', '양면 종이 1장' in m1['sum'], m1['sum']))
        checks.append(('② 고른 갈래 «정답만» 그대로', m1['sel'] == ['onlyans'], m1['sel']))
        checks.append(('② PDF 1쪽', pdfn(w) == 1, ''))
        # ③ 정답만에서 양면 끔 · 처음 고른 답 줄 켬 → 문제 + 정답: 학생 쪽이 한 쪽 한 문항으로 무너지지 않음
        tog(w, 'dpx'); tog(w, 'wyon'); radio(w, 'allpg')
        m2 = w.evaluate(READ)
        w2 = pop_open('WS1'); tog(w2, 'dpx'); tog(w2, 'wyon'); ref = w2.evaluate(READ); w2.close()
        checks.append(('③ 정답만에서 다시 나눈 학생 쪽 = 새 창에서 같은 설정(쪽 수 · 쪽마다 문항 수)', m2['qper'] == ref['qper'] and m2['nQ'] == ref['nQ'], (m2['qper'], ref['qper'])))
        checks.append(('③ 학생 쪽에 한 문항뿐인 쪽이 끝 쪽 말고 없음', all(k > 1 for k in m2['qper'][:-1]), m2['qper']))
        checks.append(('③ 양면 끔 → 빈 면 0 · «종이 N쪽»', m2['nB'] == 0 and ('종이 %d쪽' % (m2['nQ'] + m2['nA'])) in m2['sum'], (m2['nB'], m2['sum'])))
        checks.append(('③ PDF 쪽 수 = 쪽 상자 수', pdfn(w) == m2['nQ'] + m2['nA'], m2['nQ'] + m2['nA']))
        w.close()
        # ④ 해설이 한 쪽보다 긴 줄 — 쪽이 내용만큼 늘고 다음 쪽이 덮지 않음
        w = pop_open('WS2'); radio(w, 'onlyans')
        m3 = w.evaluate(READ)
        checks.append(('④ 긴 해설: 꼬리가 표를 덮지 않음 · 정답 쪽끼리 겹침 0', m3['shortA'] == 0 and m3['lapA'] == 0, (m3['nA'], m3['ah'], m3['rows'], m3['shortA'], m3['lapA'])))
        checks.append(('④ 긴 해설 줄이 든 쪽은 내용만큼 늘어남 · 띠로 준 쪽 없음(모든 정답 쪽 ≥ A4 쪽 상자)', m3['nA'] >= 1 and min(m3['ah']) >= A4 - 2, m3['ah']))
        w.close()
        checks.append(('쪽 나누기 되돌림(경고) 없음', not warns, warns[:2]))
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
