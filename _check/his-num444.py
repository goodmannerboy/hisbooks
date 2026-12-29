# -*- coding: utf-8 -*-
"""
카드와 숫자 여덟 가지 (his-num444) — §8-311
-------------------------------------------
  M 월간 — 등급만 있는 시험은 «3등급»(평균에서 뺌) · 두 달 시험 종류가 같을 때만 «지난달보다» · 일지 점수 없는 달은 «–», 모두 0점은 0%
  E 날짜 — 시험 날짜는 바로 저장 · 이미 채점한 성적은 한 번 묻고 옮김(취소하면 그대로) · 따로 고친 학생은 그대로 · 못 읽는 날짜는 앞 날짜로 · 합치기 양쪽 차례
  B 셈   — 옮기며 생긴 사본만 거름(옮긴 · 두 번 옮긴 · 퇴원 학생 12회, 두 반에 함께 다니는 학생 24회) · 퇴원 뒤 날짜는 저장 건너뛰고 친 줄이면 이름을 알림 · 퇴원 날짜가 비면 저장 · 삭제 · 접수 대기 · 또 삭제해도 지난 매출 그대로
  U 확정 — «적립 확정 남은 날» 줄(남은 날이 있을 때만 · 휴강 · 휴원일 · 결석 처리는 뺌 · 선생님은 자기 반 · 누르면 그 날 그 반)
  K 정답 — 정답을 고치면 바뀐 학생 수와 이미 보낸 이름 · 보내기 전에 «정답이 빈 문항»
  O 카드 — 답안 카드 여러 장이면 못 읽은 카드를 고른 학생에게 넣지 않음 · 같은 학생 두 번째 카드는 덮지 않음
  D 점   — «학생일지» 빨간 점 = «오늘 일지 미입력»과 같은 셈
  T 칸   — 학생관리 «⋯» 마일리지 칸에 친 숫자가 그대로 누적 · 비우고 나가면 앞 숫자 그대로 · 0 은 0

    py _check/his-num444.py --static              # 브라우저 없이 글만
    py _check/his-num444.py                       # 글 + 화면(20초쯤)
    py _check/his-num444.py --file <index.html>   # 다른 판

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
    t = tpl(NEW)
    ck('M 월간에 등급을 점수로 바꾸는 셈이 없음', t.count('return (9 - g) / 8 * 100;') == 1); ck('M 종합 평균 칸 = ovTxt · ovUnit', bool(re.search(r'\{\{ ms\.m\.ovTxt \}\}<span style="font-size:14px;[^"]*">\{\{ ms\.m\.ovUnit \}\}</span>', t)))
    ck('E 옮기기는 묻는 창 뒤에만', t.count('this._esDtMove(') == 1 and "ok: '함께 바꾸기'" in t); ck('E 날짜 칸은 나갈 때 한 번', 'onblur="{{ examGrade.onDateEnd }}"' in t and 'closeExamGrade() { this._esDtEnd();' in t)
    ck('B 종합 · 차례 셈은 _recs1, 저장 두 곳은 _svSkip', t.count('this._recs1(') == 2 and t.count('if (this._svSkip(stu, s.bulk.date, s)) {') == 2 and t.count('+ this._svNote(_sv9), statusColor') == 2 and 'fees: _lf9(ls)' in t)
    ck('U 줄 하나', t.count('data-home-todo-row="unconf"') == 1); ck('K 묻는 창 두 곳', t.count('parts.push(this._noKeyTxt(nk0))') == 2)
    ck('O 한 장일 때만 고른 학생에게', 'if (one9 && !sid && !amb && !r.bd && self.state.examGradeStudentId)' in t); ck('T 칸을 나갈 때 한 번', t.count('onblur="{{ st.onTotalMileageEnd }}"') == 3); ck('T 헛자리(nd.mileage)에 적지 않음', 'nd.mileage[c.id]' not in t)


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

    def do_GET(self):
        if self.path.split('?')[0] != '/index.html': return super().do_GET()
        self.send_response(200); self.send_header('Content-Type', 'text/html; charset=utf-8'); self.send_header('Content-Length', str(len(NEW))); self.end_headers(); self.wfile.write(NEW)


FIBER = '''() => { const seen=new Set(); const walk=(n,d)=>{ if(!n||d>500||seen.has(n))return null; seen.add(n);
    const s=n.stateNode; if(s&&s.constructor&&s.constructor.name==="StreamableComponent"&&s.logic&&s.logic.state&&s.logic.state.data)return s.logic; return walk(n.child,d+1)||walk(n.sibling,d+1); };
  for(const el of document.querySelectorAll("*")){ const k=Object.keys(el).find(x=>x.startsWith("__reactFiber")); if(!k)continue; let f=el[k]; while(f.return)f=f.return; const L=walk(f,0); if(L){window.__L=L;return true;} } return false; }'''
# 2026.12.28(월) 15:10 — 가상 A반(Joey) = 월 · 수 · 금 13:00~14:00 / 가상 B반(Dana) = 화 · 목
SEED = r"""()=>{ const L=window.__L, d=JSON.parse(JSON.stringify(L.state.data)); const SC=(ds,a,b)=>{ const o={days:ds,times:{}}; ds.forEach(x=>o.times[x]={start:a,end:b}); return o; };
  const S=(id,name,f)=>Object.assign({id,name,registeredAt:'2025.01.02',school:'가온고',grade:'고2',intake:{},startMileage:0,fees:{'2026.11':{status:'완납',amount:'100000',paid:'2026.11.03',method:'카드'}}},f||{});
  const RC=(id,c,s,dt,f)=>Object.assign({id,classId:c,studentId:s,date:dt,attendance:'출석',homework:'완료',gS:'8',gT:'10',mileageConfirmed:true,editT:1},f||{});
  const q=(n,k)=>({no:n,key:k,pt:25,group:'어휘',type:'어휘',exp:'풀이'}); const EX=(id,s,cat,dt,sc,g)=>({id,classId:'c1',studentId:s,category:cat,title:id,date:dt,score:sc,total:sc?'100':'',grade:g,wrongTypes:[]});
  Object.assign(d,{staff:{},notices:{},leftStudents:[],deletedStudents:[],alertBlock:{},checkins:{},noShowExcused:{},closedDays:{},sessions:{},mkup:{},capSent:{},bulkDrafts:{},
    classes:[{id:'c1',name:'가상 A반',owner:'Joey',schedule:SC(['월','수','금'],'13:00','14:00'),students:[S('s1','가온이'),S('s2','서새봄'),S('s3','다온이')]},{id:'c2',name:'가상 B반',owner:'Dana',schedule:SC(['화','목'],'16:00','18:00'),students:[S('s4','라온이')]}],
    records:[RC('r1','c1','s1','2026.12.21'),RC('r2','c1','s1','2026.12.23'),RC('r1','c2','s1','2026.12.21'),RC('r3','c1','s2','2026.12.23',{mileageConfirmed:false,gS:'0'}),RC('r4','c1','s3','2026.12.23',{mileageConfirmed:false,attendance:'결석'}),RC('r5','c2','s4','2026.12.24',{mileageConfirmed:false,gS:'',gT:''}),RC('r6','c1','s2','2026.12.21',{mileageConfirmed:undefined,gS:'0'}),RC('r7','c1','s2','2026.12.11',{mileageConfirmed:false,gS:'0'})],
    examSets:[{id:'JX',name:'지어낸 시험',date:'2026.12.28',grade:'고2',kind:'academy',keyT:1,createdT:1,questions:[q(1,3),q(2,5),q(3,2),q(4,4)],submissions:{}}],
    exams:[EX('x1','s1','학원시험','2026.11.12','92',''),EX('x2','s1','학교시험','2026.12.11','68',''),EX('x3','s2','모의고사','2026.12.02','','3'),EX('x4','s3','모의고사','2026.11.02','70',''),EX('x5','s3','모의고사','2026.12.02','80',''),EX('x6','s3','학교시험','2026.12.03','','2')]});
  window.confirm=(x)=>{ (window.__ask=window.__ask||[]).push(x); return false; }; L._smCache=null; L.setState({data:d,currentUser:'관리자',view:'home',schedTeacher:'',activeClassId:'c1',activeExamSetId:'JX',examGradeStudentId:'s1'}); const g=document.getElementById('cloud-gate'); if(g)g.remove(); }"""
W = "const L=window.__L,w=(t)=>new Promise(r=>setTimeout(r,t||300)),D=()=>L.state.data;"


def boot(b, port, w=1500, h=900):
    c = b.new_context(viewport={'width': w, 'height': h}, locale='ko-KR', timezone_id='Asia/Seoul', service_workers='block')
    c.route(re.compile(r'https://[^/]*supabase\.co/.*'), lambda r: r.abort()); p = c.new_page(); p.set_default_timeout(8000); p.errs = []
    p.on('pageerror', lambda e: p.errs.append(str(e)[:200])); p.clock.install(time='2026-12-28T15:10:00+09:00')
    p.goto('http://127.0.0.1:%d/index.html' % port, timeout=60000); p.wait_for_timeout(3000)
    for _ in range(16):
        if p.evaluate(FIBER): break
        p.wait_for_timeout(500)
    p.evaluate(SEED); p.wait_for_timeout(900); return p


def pc(b, port):
    p = boot(b, port); run = lambda code: p.evaluate('async()=>{' + W + code + '}')
    # M 월간
    m = run("return ['s1','s2','s3','s4'].map(s=>{ const a=L.monthAgg(D(),s==='s4'?'c2':'c1',s,'2026-12'); return [(a.mExam.line||'').split(String.fromCharCode(160)).join(' '),a.mExam.delta||'',String(a.ovTxt)+a.ovUnit,a.mExam.line||'']; });")
    ck('M 종류가 다르면 견주지 않음', m[0][:2] == ['시험 1회 · 평균 68점 (100점 환산)', ''], m[0]); ck('M 등급만 있으면 «3등급»', m[1][0] == '시험 1회 · 모의고사 3등급', m[1])
    ck('M 종류가 같으면 견줌 · 등급은 곁에', m[2][:2] == ['시험 1회 · 평균 80점 (100점 환산) · 학교시험 2등급', '지난달보다 +10점'], m[2]); ck('M 점수 없는 달 «–» · 모두 0점은 0%', m[3][2] == '–' and m[1][2] == '0%', m)
    ck('M 줄은 토막 사이에서만 바뀌고 «·» 는 앞줄 끝에', m[2][3].count(' ') == 2 and m[2][3].count(chr(160) + '· ') == 2 and '학교시험' + chr(160) + '2등급' in m[2][3], [m[2][3]])
    # U 적립 확정 · D 점
    x = run("""const g=(f)=>{ const d=JSON.parse(JSON.stringify(D())); f(d); const o=L.state.data; L.state.data=d; try{ return L._unconf().list.map(z=>z.date.slice(5)+z.cid+z.n).join(); }finally{ L.state.data=o; } };
      return [g(d=>{}),g(d=>{d.sessions['c1|2026.12.23']={off:1,t:5}}),g(d=>{d.closedDays['2026.12.24']={v:1,t:5}}),g(d=>{d.noShowExcused['s2|2026.12.23']={v:1,reason:'',by:'관리자',t:5}}),g(d=>{d.noShowExcused['s2|2026.12.23']={del:1,t:5}})]""") if 'homeUnconf' in tpl(NEW) else []
    ck('U 휴강 · 휴원일 · 결석 처리는 빠지고, 푼 것은 다시', x == ['12.23c11,12.24c21', '12.24c21', '12.23c11', '12.24c21', '12.23c11,12.24c21'], x)
    row = lambda: p.evaluate("()=>{const x=document.querySelector('[data-home-todo-row=unconf]');return x?x.innerText.replace(/\\s+/g,' '):''}"); dot = lambda: p.evaluate("()=>{const x=[...document.querySelectorAll('button')].filter(x=>x.textContent.trim()==='학생일지'&&x.offsetParent)[0];return [...x.querySelectorAll('*')].some(e=>{const r=e.getBoundingClientRect();return r.width>3&&r.width<13&&r.height>3&&r.height<13&&getComputedStyle(e).backgroundColor!=='rgba(0, 0, 0, 0)'})}")
    ck('U 원장: 이틀 · 두 곳(결석 · 옛 값 · 14일 넘은 날 빠짐)', '12월 23일 가상 A반 1명부터 · 모두 2곳' in row() and '2일' in row(), row()); ck('D 끝난 수업에 안 쓴 일지 → 점', dot())
    run("L.setState({currentUser:'Dana'}); await w(600);"); ck('U 선생님은 자기 반만', '12월 24일 가상 B반 1명' in row() and '1일' in row(), row()); ck('D 오늘 수업이 없는 선생님 → 점 없음', not dot())
    if row(): p.locator('[data-home-todo-row=unconf]').click(); p.wait_for_timeout(700)
    g = run("return [L.state.view,L.state.bulk.date,L.state.activeClassId]"); ck('U 누르면 그 날 그 반', g == ['bulk', '2026.12.24', 'c2'], g)
    run("L.confirmMileage(); await w(); L.setState({view:'home'}); await w(600);"); ck('U 확정하면 줄이 사라짐', row() == '', row())
    # B 셈
    x = run("L.setState({currentUser:'관리자',activeClassId:'c1'}); await w(); const a=L.lifetimeAgg(D(),'c1','s1'); return [a.totalSessions,a.attMain,L._cmtSeq(D(),'s1','가온이','2026.12.31'),D().records.filter(r=>r.studentId==='s1').length]"); ck('B 두 벌인 기록도 날짜마다 한 번', x == [2, '출석 2', 2, 3], x)
    x = run("""const go=(on,cs,same,wd)=>{ const d=JSON.parse(JSON.stringify(D())); d.classes=['K1','K2','K3'].map(c=>({id:c,name:c,owner:'Joey',schedule:{days:[],times:{}},students:on.indexOf(c)>=0?[{id:'z',name:'두온이',withdrawn:!!wd,withdrawnAt:wd||''}]:[]})); d.records=[]; for(let i=1;i<=12;i++) cs.forEach((c,k)=>{ const r={id:same?'r'+i:c+i,classId:c,studentId:'z',date:'2026.11.'+('0'+i).slice(-2),attendance:'출석',homework:(k&&!same)?'없음':'완료',gS:(k&&!same)?'':'9',gT:(k&&!same)?'':'10'}; if(same!==0) r.editT=1000*i+(same?0:k); d.records.push(r); }); const a=L.lifetimeAgg(d,on[0]||'K1','z'); return [a.totalSessions,a.overallAvg,a.hwRate].join('/'); };
      return [go(['K2'],['K1','K2'],true),go(['K3'],['K1','K2','K3'],true),go(['K1','K2'],['K1','K2'],false),go(['K1','K2'],['K1','K2'],0),go(['K2'],['K1','K2'],true,'2026.12.01'),go([],['K1','K2'],false)]""")
    ck('B 옮긴 12 · 두 번 옮긴 12 · 두 반 24(시각 없는 옛 기록도) · 퇴원 12 · 삭제 12', x == ['12/90/100', '12/90/100', '24/90/100', '24/90/100', '12/90/100', '12/90/100'], x)
    x = run("L.withdrawStudent('s3','이사','2026.12.20'); L.withdrawStudent('s2','이사','2027.01.05'); await w(); L.openBulk('2026.12.28'); await w(500); L.saveBulk(false); await w(500); const n=(s)=>D().records.filter(r=>r.studentId===s&&r.date==='2026.12.28').length; return [n('s3'),n('s2'),n('s1')]"); ck('B 퇴원 뒤 0 · 퇴원 예정 1 · 다니는 학생 1', x == [0, 1, 1], x)
    x = run("""const E=(f)=>{ const d=__hisCloneData(D()); f(d); L.persist(d); L.setState({data:d}); }, st=(d,s)=>d.classes[0].students.find(z=>z.id===s), n=()=>D().records.filter(r=>r.studentId==='s3'&&r.date==='2026.12.28').length;
      L.openBulk('2026.12.28'); await w(400); const b=L.state.bulk; L.setState({bulk:Object.assign({},b,{rows:Object.assign({},b.rows,{'s3|2026.12.28':Object.assign({},L.loadDraft(D(),'c1','s3','2026.12.28'),{attendance:'출석',lesson:'친 글'})})})}); await w(200); L.saveBulk(false); await w(400); const a=[n(),L.state.status];
      E(d=>{ st(d,'s3').withdrawnAt=''; }); await w(200); L.openBulk('2026.12.28'); await w(400); L.saveBulk(false); await w(400); a.push(n()); E(d=>{ st(d,'s3').withdrawnAt='2026.12.20'; }); await w(200); return a""")
    ck('B 친 줄을 건너뛰면 이름을 알림 · 퇴원 날짜가 비면 저장', x[0] == 0 and x[1].endswith(' · 퇴원한 학생 1명은 저장하지 않았어요: 다온이') and x[2] == 1, x)
    x = run("const f=()=>L._bizSeries(D()).filter(r=>r.ym==='2026.11').map(r=>r.rev)[0]; const a=f(); L.removeStudent('c1','s3'); await w(); return [a,f()]"); ck('B 삭제해도 지난 매출 그대로', x[0] == x[1] == 400000, x)
    x = run("""const f=(d)=>L._bizSeries(d).filter(r=>r.ym==='2026.11').map(r=>r.rev)[0]; const d=JSON.parse(JSON.stringify(D())); const n=JSON.parse(JSON.stringify(d.leftStudents.find(z=>z.id==='s3').snap)); n.id='n3'; n.withdrawn=false; n.pending=true; d.classes[1].students.push(n); const a=[f(d)]; const d2=JSON.parse(JSON.stringify(d)); d2.classes[1].students.forEach(z=>{delete z.pending;}); a.push(f(d2)); const d3=JSON.parse(JSON.stringify(D())); d3.leftStudents.push(Object.assign({},JSON.parse(JSON.stringify(d3.leftStudents.find(z=>z.id==='s3'))),{id:'n3'})); a.push(f(d3)); return a""")
    ck('B 접수 대기 · 다시 등록 · 또 삭제해도 지난 매출 그대로', x == [400000] * 3, x)
    # T 마일리지(학생관리 «⋯» 칸에 진짜로 침)
    run("L.setState({view:'admin',adminSeg:'student',activeClassId:'c1'}); await w(900); const has=(e)=>[...e.querySelectorAll('button')].filter(b=>/⋯/.test(b.textContent))[0]; let e=[...document.querySelectorAll('*')].filter(e=>e.children.length===0&&e.textContent.trim()==='가온이'&&e.offsetParent)[0]; while(e&&!has(e)) e=e.parentElement; has(e).click(); await w(500);")
    mile = lambda: run("L._smCache=null; return Math.abs(L.studentMileage(D(),'c1','s1'))"); y = []
    for v in ('12.5', '', 'e', '-', '0', '7'):
        e = p.locator('input[type=number][step="0.1"]:visible').first; e.click(); e.press('Control+a'); e.press('Delete'); e.press_sequentially(v, delay=10) if v else None; e.press('Tab'); p.wait_for_timeout(300); y.append(mile())
    ck('T 친 숫자가 누적 · 비우거나 «e» «-» 는 앞 숫자 그대로 · 0 은 0', y == [12.5, 12.5, 12.5, 12.5, 0, 7], y)
    # E 날짜 · K 정답
    run("L.setState({view:'exams',examGradeOpen:true,examGradeStudentId:'s1'}); await w(500); L.setExamAnswer(0,0,{set:{1:3,2:5,3:2,4:4}}); await w(); L.setState({examGradeStudentId:'s2'}); await w(); L.setExamAnswer(0,0,{set:{1:3,2:1,3:2,4:4}}); await w(); const d=__hisCloneData(D()); d.exams.find(e=>e.examSetId==='JX'&&e.studentId==='s2').date='2026.12.05'; d.capSent['acad|JX|s1']=true; L.persist(d); L.setState({data:d}); window.__old=JSON.parse(JSON.stringify(d)); await w(500);")
    f = p.locator('[data-xn-meta] input[placeholder="날짜"]:visible').first; dt = lambda: run("return [D().examSets[0].date].concat(D().exams.filter(e=>e.examSetId==='JX').map(e=>e.date))")
    def ty(v): f.click(); f.press('Control+a'); f.press_sequentially(v, delay=10); y = dt(); p.keyboard.press('Tab'); p.wait_for_timeout(400); return y
    box = lambda: p.evaluate("()=>{const b=document.querySelector('[data-ask-box]');return b?b.innerText.replace(/\\s+/g,' '):''}")
    y = ty('2026.11.28'); g = box(); ck('E 시험 날짜는 바로 저장 · 성적은 묻기 전 그대로', y[1:] == ['2026.12.28', '2026.12.05'] and dt() == ['2026.11.28', '2026.12.28', '2026.12.05'], [y, dt()])
    ck('E 묻는 창', '이미 채점한 1명의 성적 날짜도 바꿀까요?' in g and '12.28 → 11.28 · 그대로 두면 새로 채점하는 학생부터 새 날짜로 적힙니다' in g and '함께 바꾸기' in g, g)
    if g: p.locator('[data-ask-no]').click(); p.wait_for_timeout(300)
    ck('E 취소하면 성적은 그대로 · 시험 날짜는 바뀐 채', dt() == ['2026.11.28', '2026.12.28', '2026.12.05'], dt())
    ty('2026.11.27'); g = box(); ck('E 옮겨질 성적이 없으면 묻지 않음', g == '' and dt()[0] == '2026.11.27', [g, dt()]); ty('2026.12.28'); ty('2026.11.28')
    run("const d=__hisCloneData(D()); d.exams.push(Object.assign({},d.exams.find(e=>e.examSetId==='JX'&&e.studentId==='s1'),{id:'late',studentId:'s3'})); L.setState({data:d}); await w(200);")
    if box(): p.locator('[data-ask-go]').click(); p.wait_for_timeout(400)
    ck('E 함께 바꾸기 — 묻는 동안 들어온 성적까지 · 따로 고친 학생은 그대로', dt() == ['2026.11.28', '2026.11.28', '2026.12.05', '2026.11.28'], dt())
    run("const d=__hisCloneData(D()); d.exams=d.exams.filter(e=>e.id!=='late'); L.persist(d); L.setState({data:d}); await w(200);")
    x = run("const J=(o)=>JSON.parse(JSON.stringify(o)),M=window.__hisMergeAppData; return [M(J(window.__old),J(D())),M(J(D()),J(window.__old))].map(z=>z.exams.filter(e=>e.examSetId==='JX').map(e=>e.date).join())"); ck('E 합치기 양쪽 차례', x == ['2026.11.28,2026.12.05'] * 2, x)
    ty('2026.13.1'); ck('E 못 읽는 날짜는 앞 날짜로', dt() == ['2026.11.28', '2026.11.28', '2026.12.05'], dt())
    x = run("L.setExamQ(2,'key',1); await w(); const a=L.state.examPdfMsg; L.setExamQ(2,'key',0); await w(); const es=D().examSets[0]; window.__ask=[]; L._sendGuard(es,es.submissions.s1); L._bulkGuard(es,['s1','s2'],'오답 시험지 인쇄'); return [a,window.__ask,!!D().capSent['acad|JX|s1']]"); ck('K 바뀐 학생 수 · 이미 보낸 이름 · 보냄 표시 그대로', x[0] == '2명 점수가 바뀌었어요 · 이미 보낸 학생: 가온이' and x[2], x[0]); ck('K 보내기 전에 «정답이 빈 문항: 2번»', len(x[1]) == 2 and all('정답이 빈 문항: 2번' in z for z in x[1]), x[1])
    # O 카드
    x = run("""const go=async(q)=>{ const d=__hisCloneData(D()); d.examSets[0].submissions={}; L.setState({data:d,examGradeStudentId:'s2',status:''}); await w(200); L._omrReadAuto=()=>{ const z=q.shift(); return {bd:z[0],ans:{1:z[1]},amb:{}}; }; L._omrMatch=()=>({sid:'s1',name:'가온이',cls:''}); const fs=[]; for(let i=q.length;i--;){ const c=document.createElement('canvas'); c.width=c.height=40; fs.push(new File([await new Promise(r=>c.toBlob(r))],'k.png',{type:'image/png'})); } L.onOmrFiles({target:{files:fs,value:''}}); await w(700); const b=D().examSets[0].submissions; return [Object.keys(b).map(k=>k+b[k].answers[1]).join(),L.state.status]; };
      return [await go([['',1]]),await go([['',1],['',2]]),await go([['110301',1],['110301',2]])]"""); ck('O 한 장은 고른 학생에게', x[0][0] == 's21', x[0]); ck('O 여러 장이면 넣지 않고 골라 달라', x[1][0] == '' and '누구 것인지 골라 주세요' in x[1][1], x[1]); ck('O 두 번째 카드는 덮지 않음', x[2][0] == 's11' and '(1명)' in x[2][1], x[2])
    ck('화면 오류 없음', not p.errs, p.errs); p.context.close()


static()
if not A.static:
    from playwright.sync_api import sync_playwright
    os.chdir(ROOT); sv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=ROOT)); sv.daemon_threads = True; threading.Thread(target=sv.serve_forever, daemon=True).start()
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for fn in (pc,):
            try: fn(b, sv.server_address[1])
            except Exception as e: ck(fn.__name__ + ' 끝까지 돎', False, e)
        b.close()
print('\n%s — 통과 %d · 실패 %d' % ('전부 통과' if all(R) else '실패 있음', sum(R), len(R) - sum(R))); sys.exit(0 if all(R) else 1)
