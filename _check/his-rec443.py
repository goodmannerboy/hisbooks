# -*- coding: utf-8 -*-
"""
기록 지키기 일곱 가지 (his-rec443) — v33.443
-------------------------------------------
   2 치는 동안 들어온 다른 기기의 등원 · 일지가 저장소와 화면에 남음 · 그 사이 푼 «보냄»은 되살아나지 않음
     · 저장 공간이 가득 찬 기기에서도 푼 «보냄»이 되살아나지 않음
   3 «결석 보강»을 잡으면 그 결석 날이 결석 예정이 됨(추가 보강 · 지난 결석은 안 적음)
     · 그 보강을 지우면 함께 풀림(mk:1) · 손으로 적은 결석 예정은 그대로
   7 월간 코멘트 · 한마디는 나중에 쓴 글이 이김 · 이 PC 의 옛 초안이 치워짐
  11 «6:30» 은 물어봄 · 끝 시간 «8:30»도 · «1830» 은 알아들음 · 치는 동안에는 안 고침
  17 쓰던 상담 글이 그 학생에게만 남음 · 저장소에는 안 들어감 · 상담 · 보고 · 장부 줄은 지우기 전에 물음
  18 불러오기는 묻고 나서 바꿈 · 서버에 못 닿으면 백업도 불러오기도 멈추고 알림
  19 나중에 넣은 휴원일이 «시간만 바꿔 둔 반»도 쉬게 함(수업 옮기기 목록도) · 휴원일 뒤에 시간을 정한 반은 수업함

    py _check/his-rec443.py --static              # 브라우저 없이 글만
    py _check/his-rec443.py                       # 글 + 화면(1분 안)
    py _check/his-rec443.py --file <index.html>   # 다른 판

실제 클라우드에는 아무것도 보내지 않는다(Supabase 요청은 가로채 막음). 이름은 모두 가짜.
"""
import argparse, functools, http.server, io, json, os, re, socketserver, sys, threading

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace', line_buffering=True)
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
ap = argparse.ArgumentParser(); ap.add_argument('--static', action='store_true'); ap.add_argument('--file', default=os.path.join(ROOT, 'index.html')); A = ap.parse_args()
NEW = open(A.file, 'rb').read(); R = []


def ck(name, cond, info=''):
    R.append(bool(cond)); print('  %s %s%s' % ('OK  ' if cond else '실패', name, '' if cond or info == '' else ' — ' + str(info)[:400]))


def tpl(b):
    s = b.decode('utf-8'); i = s.index('>', s.rindex('<script type="__bundler/template"')) + 1
    return json.JSONDecoder().raw_decode(s[i:].lstrip())[0]


def static():
    t = tpl(NEW); has = lambda *w: [x for x in w if x not in t]
    ck('2 치는 동안의 합치기 함수가 있음', not has('_exTake(dd, pv)', '_tkMix(', '_tkCls(', '_lastTxt9'), has('_exTake(dd, pv)', '_tkMix(', '_tkCls(', '_lastTxt9'))
    ck('7 글마다 시각 — 합치기와 저장 길목', not has('mcT', 'pcT', '_cmStamp(', '_cmDrop('), has('mcT', 'pcT', '_cmStamp(', '_cmDrop('))
    ck('18 묻는 창 · 사본 못 남기면 멈춤', not has('_impAsk(', 'noCopy', 'listAll'), has('_impAsk(', 'noCopy', 'listAll'))
    ck('11 묻는 줄이 있음', t.count('data-tm-ask') >= 1); ck('19 휴원일 처음 넣은 때(맨 위 칸 closedCt)', not has('closedCt', '_ovHeld('), has('closedCt', '_ovHeld('))
    ck('17 쓰던 글은 학생마다', not has('_cslDraft(', '_dfTick('), has('_cslDraft(', '_dfTick('))


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

    def do_GET(self):
        if self.path.split('?')[0] != '/index.html': return super().do_GET()
        self.send_response(200); self.send_header('Content-Type', 'text/html; charset=utf-8'); self.send_header('Content-Length', str(len(NEW))); self.end_headers(); self.wfile.write(NEW)


FIBER = '''() => { const seen=new Set(); const walk=(n,d)=>{ if(!n||d>500||seen.has(n))return null; seen.add(n);
    const s=n.stateNode; if(s&&s.constructor&&s.constructor.name==="StreamableComponent"&&s.logic&&s.logic.state&&s.logic.state.data)return s.logic; return walk(n.child,d+1)||walk(n.sibling,d+1); };
  for(const el of document.querySelectorAll("*")){ const k=Object.keys(el).find(x=>x.startsWith("__reactFiber")); if(!k)continue; let f=el[k]; while(f.return)f=f.return; const L=walk(f,0); if(L){window.__L=L;return true;} } return false; }'''
# 2026.12.28(월) 15:10 — 가상 A반 = 월 · 목 17:30 / 가상 B반 = 화 · 목
SEED = r"""()=>{ const L=window.__L, d=JSON.parse(JSON.stringify(L.state.data)); const SC=(ds)=>{ const o={days:ds,times:{}}; ds.forEach(x=>o.times[x]={start:'17:30',end:'19:30'}); return o; };
  const S=(id,name)=>({id,name,registeredAt:'2025.01.02',enrollDate:'2025.01.02',school:'가온고',grade:'고2',intake:{}});
  Object.assign(d,{staff:{},notices:{},leftStudents:[],deletedStudents:[],alertBlock:{},examSets:[],exams:[],checkins:{},noShowExcused:{},closedDays:{},sessions:{},mkup:{},stuClass:{},monthlyComments:{},profileComments:{},sent:{'s1|2026.12.24':true},
    records:[{id:'r1',classId:'c1',studentId:'s1',date:'2026.12.24',attendance:'출석',lesson:'가',editT:1}],
    counsels:[{id:'k1',studentId:'s1',date:'2026.12.01',note:'첫 상담'},{id:'k2',studentId:'s2',date:'2026.12.01',note:'첫 상담'}],reports:[],cash:[{id:'m1',date:'2026.12.05',desc:'지울 줄',income:'',expense:'12000'}],
    classes:[{id:'c1',name:'가상 A반',owner:'Joey',schedule:SC(['월','목']),students:[S('s1','가온이'),S('s2','서새봄')]},{id:'c2',name:'가상 B반',owner:'Dana',schedule:SC(['화','목']),students:[S('s3','다온이')]}]});
  delete d.closedCt; delete d.mcT; delete d.pcT;
  L.persist(d); L.setState({data:d,currentUser:'관리자',view:'admin',adminSeg:'student',activeClassId:'c1',ask:null,mk:null,tmAsk:{}}); const g=document.getElementById('cloud-gate'); if(g)g.remove(); }"""
# 다른 기기가 적은 것이 저장소에 들어온 꼴
FAR = "(f)=>{ const d=JSON.parse(localStorage.getItem('his-sys-v4')); (new Function('d',f))(d); localStorage.setItem('his-sys-v4',JSON.stringify(d)); window.dispatchEvent(new Event('his-silent-refresh')); }"
TM = "()=>window.__L.state.data.classes.find(c=>c.id==='c1').schedule.times['월'].start"
FORM = "()=>{ const e=[...document.querySelectorAll('[data-csl-form] textarea')].find(x=>x.offsetParent); return e?e.value:null; }"


def boot(b, port):
    c = b.new_context(viewport={'width': 1440, 'height': 900}, locale='ko-KR', timezone_id='Asia/Seoul', service_workers='block')
    c.route(re.compile(r'https://[^/]*supabase\.co/.*'), lambda r: r.abort()); p = c.new_page(); p.set_default_timeout(8000); p.errs = []
    p.on('pageerror', lambda e: p.errs.append(str(e)[:200])); p.on('dialog', lambda d: d.accept()); p.clock.install(time='2026-12-28T15:10:00+09:00')
    p.goto('http://127.0.0.1:%d/index.html' % port, timeout=60000); p.wait_for_timeout(3000)
    for _ in range(16):
        if p.evaluate(FIBER): break
        p.wait_for_timeout(500)
    p.evaluate(SEED); p.wait_for_timeout(900); return p


def run(b, port):
    p = boot(b, port); J = p.evaluate; go = lambda x, ms=400: (J("()=>{ const L=window.__L; %s }" % x), p.wait_for_timeout(ms)); D = lambda x: J("()=>{ const L=window.__L, D=L.state.data; return (%s); }" % x)
    try:
        # 11
        p.locator('button:visible', has_text='일정 설정').first.click(); p.wait_for_timeout(500); I = p.locator('input[placeholder="17:00"]:visible').first
        def put(v, out=True):
            I.click(); I.press('Control+A'); p.keyboard.type(v, delay=25)
            if out: I.evaluate('e=>e.blur()'); p.wait_for_timeout(350)
        Q = p.locator('[data-tm-ask]:visible'); put('6:3', False); ck('11 치는 동안에는 안 고침', I.input_value() == '6:3', I.input_value()); put('1830'); ck('11 «1830» → 18:30', J(TM) == '18:30' and Q.count() == 0, J(TM))
        put('6:30'); x = Q.count() == 1 and Q.inner_text(); ck('11 «6:30» 은 물어봄', J(TM) == '06:30' and bool(x) and '오후 6:30인가요?' in x, (J(TM), x))
        if x: Q.locator('button').first.click(); p.wait_for_timeout(400)
        ck('11 «네» → 18:30', J(TM) == '18:30' and Q.count() == 0, J(TM)); I2 = p.locator('input[placeholder="19:00"]:visible').first
        def end(v): I2.click(); I2.press('Control+A'); p.keyboard.type(v, delay=25); I2.evaluate('e=>e.blur()'); p.wait_for_timeout(350); return Q.inner_text() if Q.count() else ''
        x = end('8:30'); ck('11 18:30 ~ «8:30» 은 끝도 물어봄', '월요일 끝 08:30 — 오후 8:30인가요?' in x, x); go("L.setClassDayTime('c1','월','start','09:00')", 300); x = end('11:30'); ck('11 오전 반 09:00 ~ 11:30 은 안 물음', x == '', x); go("L.setClassDayTime('c1','월','start','17:30');L.setClassDayTime('c1','월','end','19:30')", 300)
        # 2
        p.evaluate("()=>{ const i=document.createElement('input'); i.id='zz-in'; document.body.appendChild(i); i.focus(); }")
        J(FAR, "d.checkins['s3|2026.12.28']={in:'15:05',t:Date.now()}; d.sent['s1|2026.12.24']=true; d.records.push({id:'r9',classId:'c2',studentId:'s3',date:'2026.12.28',lesson:'남의 일지',editT:Date.now()});")
        go("const d=JSON.parse(JSON.stringify(L.state.data)); d.sent['s1|2026.12.24']=false; d.records[0].comment='치는 글'; d.records[0].editT=Date.now(); L.persist(d); L.setState({data:d});", 900)
        f = "[!!(d.checkins||{})['s3|2026.12.28'], d.records.some(r=>r.id==='r9'), !(d.sent||{})['s1|2026.12.24'], (d.records.find(r=>r.id==='r1')||{}).comment==='치는 글']"
        x = J("()=>{ const d=JSON.parse(localStorage.getItem('his-sys-v4')); return %s; }" % f); ck('2 저장소 — 다른 기기의 등원 · 일지 · 푼 «보냄» · 치던 글', all(x), x)
        J("()=>{ document.activeElement.blur(); document.getElementById('zz-in').remove(); window.dispatchEvent(new Event('his-silent-refresh')); }"); p.wait_for_timeout(2600); x = J("()=>{ const d=window.__L.state.data; return %s; }" % f); ck('2 화면도 같음', all(x), x)
        # 2 · 저장 공간이 가득 찬 기기 — 첫 저장이 늘 실패하고 자리를 비운 뒤에 되는 꼴
        J("()=>{ const L=window.__L, o=window.__si=Storage.prototype.setItem, r=L._storeRescue.bind(L); let ok=0; L._bdSweep=()=>({n:1}); L._storeRescue=(t,e)=>{ ok=1; try{ r(t,e); }finally{ ok=0; } }; Storage.prototype.setItem=function(k,v){ if(k==='his-sys-v4' && !ok){ const e=new Error('full'); e.name='QuotaExceededError'; throw e; } return o.call(this,k,v); }; }")
        for v in ('true', 'false'): go("const d=JSON.parse(JSON.stringify(L.state.data)); d.sent['s2|2026.12.24']=%s; L.persist(d); L.setState({data:d});" % v, 500)
        go("const d=JSON.parse(JSON.stringify(L.state.data)); d.kioskNote='다음 저장'; L.persist(d); L.setState({data:d});", 500); x = [D("!!D.sent['s2|2026.12.24']"), J("()=>{ const d=JSON.parse(localStorage.getItem('his-sys-v4')); return [!!d.sent['s2|2026.12.24'], d.kioskNote]; }")]; J("()=>{ Storage.prototype.setItem=window.__si; delete window.__L._storeRescue; delete window.__L._bdSweep; }"); ck('2 저장 공간이 가득 차도 푼 «보냄» 그대로', x == [False, [False, '다음 저장']], x)
        # 3
        E = "Object.keys(D.noShowExcused||{}).filter(k=>!D.noShowExcused[k].del).sort().join()"
        def mk(frm, free):
            go("L.openStuMakeup('s2','c1','%s','서새봄',1)" % frm); p.get_by_text('추가 보강' if free else '결석 보강', exact=True).first.click(); p.wait_for_timeout(200); go("L._mkSet('to','12/30');L._mkSet('start','18:00')", 200); go("L.mkConfirm()", 500); go("L.setState({mk:null})", 200)
        mk('', True); ck('3 추가 보강은 안 적음', D(E) == '', D(E)); mk('2026.12.24', False); ck('3 지난 결석은 안 적음', D(E) == '', D(E)); mk('', False); ck('3 결석 보강 → 오늘 결석 예정', D(E) == 's2|2026.12.28', D(E))
        go("L.clearStudentMakeup('s2','2026.12.30')"); ck('3 보강을 지우면 결석 예정도 풀림 · 알림', D(E) == '' and '12.28 결석 예정도 함께 풀었어요' in (D('L.state.status') or ''), (D(E), D('L.state.status')))
        mk('', False); a = D(E); go("L.unExcuse('s2','2026.12.28')"); go("L.markExcused('s2','2026.12.28','병결')"); go("L.clearStudentMakeup('s2','2026.12.30')"); ck('3 다시 잡으면 다시 적힘 · 손으로 껐다 켠 것은 안 풀림', a == 's2|2026.12.28' and D(E) == a, (a, D(E)))
        # 19
        H = "(L._cdClosed(D,'2026.12.31')&&!L._ovHeld(D,'%s','2026.12.31'))"
        go("L.setSessionTime('c1',['2026.12.31'],'20:00','22:00','')"); p.clock.set_system_time('2026-12-28T15:12:00+09:00'); go("L.addClosedDay('2026.12.31')", 500); ck('19 나중에 넣은 휴원일이 이김', D(H % 'c1') is True); ck('19 수업 옮기기 목록도 휴원', D("L._upcomingSessions('c1',8).filter(x=>x.date==='2026.12.31').map(x=>x.closed).join()") == 'true'); p.clock.set_system_time('2026-12-28T15:14:00+09:00'); go("L.setSessionTime('c2',['2026.12.31'],'14:00','16:00','')"); ck('19 휴원일 뒤에 시간을 정한 반은 수업함', D(H % 'c2') is False)
        # 7
        go("L.setState({view:'monthly',monthlyMonth:'2026-12',monthlyStudentId:'s1'})", 900); go("L.setState((s)=>({_mDrafts:Object.assign({},s._mDrafts||{},{'s1|2026-12':'옛 글'})})); L._saveMonthlyCommentDebounced('s1','옛 글')", 1500); J("()=>{ if(document.activeElement) document.activeElement.blur(); }")
        J(FAR, "d.monthlyComments['s1|2026-12']='다 쓴 글'; (d.mcT=d.mcT||{})['s1|2026-12']=Date.now()+5000;"); p.wait_for_timeout(2600); go("L._flushMonthlyComment('s1')"); ck('7 늦게 쓴 글이 이기고 옛 초안이 안 덮음', D("(D.monthlyComments||{})['s1|2026-12']") == '다 쓴 글', D("(D.monthlyComments||{})['s1|2026-12']"))
        # 17
        go("L.setState({view:'admin',adminSeg:'student'})", 900); W = lambda n: (p.locator('button:visible', has_text='상담·진단').nth(n).click(), p.wait_for_timeout(500)); W(0); T = p.locator('[data-csl-form] textarea:visible').first; T.click(); p.keyboard.type('첫째 글'); p.wait_for_timeout(200); s1 = D('L.state.counselStudentId')
        W(1); ck('17 다른 학생 칸은 빈칸', D('L.state.counselStudentId') != s1 and J(FORM) == '', J(FORM)); W(0); ck('17 돌아오면 쓰던 글', D('L.state.counselStudentId') == s1 and J(FORM) == '첫째 글', J(FORM)); ck('17 저장소에는 안 들어감', '첫째 글' not in J("()=>JSON.stringify(Object.values(localStorage))"))
        go("L.setState({adminSeg:'fee',feeSubTab:'현금',feeMonth:'2026-12',counselStudentId:null})", 900); J("()=>{ let e=[...document.querySelectorAll('input')].find(x=>x.offsetParent&&x.value==='지울 줄'); for(let i=0;i<6&&e;i++){ const b=e.querySelectorAll('button'); if(b.length){ b[b.length-1].click(); return; } e=e.parentElement; } }"); p.wait_for_timeout(400); ck('17 장부 줄은 지우기 전에 물음', D('D.cash.length') == 1 and bool(D('L.state.ask')), D('D.cash.length')); go('L.setState({ask:null})', 200)
        # 18
        J("()=>{ const d=JSON.parse(JSON.stringify(window.__L.state.data)); d.classes[0].name='파일 반'; window.__L._impAsk(d,'옛 파일.json'); }"); p.wait_for_timeout(400); ck('18 불러오기는 먼저 물음', '모두 바꿀까요' in (D('(L.state.ask||{}).title') or '') and D('D.classes[0].name') == '가상 A반')
        p.locator('[data-ask-go]').click(); p.wait_for_timeout(2500); ck('18 서버에 못 닿으면 안 바꾸고 알림', D('D.classes[0].name') == '가상 A반' and bool(D('L.state.status')), D('L.state.status')); go('L.runSnapNow()', 2500); ck('18 백업 실패도 알림', '백업하지 못했어요' in (D('L.state.snapMsg') or ''), D('L.state.snapMsg'))
    finally:
        ck('화면 오류 없음', not p.errs, p.errs); p.context.close()


static()
if not A.static:
    from playwright.sync_api import sync_playwright
    os.chdir(ROOT); sv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=ROOT)); sv.daemon_threads = True; threading.Thread(target=sv.serve_forever, daemon=True).start()
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        try: run(b, sv.server_address[1])
        except Exception as e: ck('끝까지 돎', False, e)
        b.close()
print('\n%s — 통과 %d · 실패 %d' % ('전부 통과' if all(R) else '실패 있음', sum(R), len(R) - sum(R))); sys.exit(0 if all(R) else 1)
