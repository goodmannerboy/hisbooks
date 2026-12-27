# -*- coding: utf-8 -*-
"""
확인 · 입력 창 24자리가 앱 모양 창인가 (his-ask286 · §8-286)
------------------------------------------------------------
  A 24자리 — 크롬 창이 안 뜨고 앱 창이 뜸 · 제목 · 하는 단추 글 · 처음 초점 · Esc 하면 자료 그대로
  B 저장값 — 하는 단추를 눌렀을 때 자료가 바탕(크롬 창에서 «확인»)과 같음(시각 도장 t · at 은 빼고 견줌)
  C 그사이 — 창이 떠 있는 동안 다른 기기에서 그 기록이 바뀌면 덮지 않고 알림 · 딴 기록은 살아 있음
  D 자판   — Enter 누른 채 · 한글 치는 중 Enter · Tab 은 창 안 · 덮개 누름 · 두 번 누름 · 초점 되돌아감 · 아래 창은 안 닫힘
  F 폰     — 390 에서 화면을 맨 아래까지 내린 채 열어도 창이 화면 안에 · 글 칸을 연달아 열어도 앞 글이 안 남음 · 등하원 지우기 제목의 날짜
  E 모양   — 폭 400 · 제목 18 · 설명 13 · 바탕 #FDFAF2 · 맨 위에 보임 · 폰 390 에서 단추 44 이상 · 화면 안

    py _check/his-ask286.py --static               # 브라우저 없이 글만
    py _check/his-ask286.py                        # 글 + 화면
    py _check/his-ask286.py --only a,d             # 고른 것만
    py _check/his-ask286.py --file <index.html>    # 다른 판(고치기 전 판 = 실패해야 맞음)
    py _check/his-ask286.py --base <index.html>    # B 에서 견줄 바탕(안 주면 git 8ef43f1 의 index.html)
    py _check/his-ask286.py --shots <폴더>          # E 에서 창 그림을 그 폴더에

실제 클라우드에는 아무것도 보내지 않는다(Supabase 요청은 가로채 막음). 이름은 모두 가짜.
"""
import argparse, functools, http.server, io, json, os, re, socketserver, subprocess, sys, threading

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace', line_buffering=True)
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BASE_REV = '8ef43f1'   # 고치기 전(v33.427)
LEFT = 39               # 앱에 남는 크롬 창(선생님 빼기는 앱 모양 창으로 · 초기화 단추는 뺌)
PRINT_WIN = 2           # 인쇄용 새 창 안의 w.alert 둘(앱 창이 아님)
OLD = ('등원 처리할까요?', '등하원 기록을 취소할까요?', '오늘 결석 예정으로 둘까요?', '저장하지 않은 입력이 있어요', '보강 일정을 취소할까요?', '이동/휴강을 되돌릴까요?', '휴강을 원래대로',
       '하원 기록을 취소할까요?', '불러올 수 있는 과제', '팝업이 막혀 있어요', '결석 사유를 입력하세요', '휴원 이유를 적어', '반 이름 수정', '이 작은 기록을', '이 오답 문제를', '» 일정을 지울까요?',
       '이 시험 기록을', '이 상담 기록을', '이 건의·보고를', '강 단어를 은행에서')
ap = argparse.ArgumentParser()
ap.add_argument('--static', action='store_true')
ap.add_argument('--file', default=os.path.join(ROOT, 'index.html'))
ap.add_argument('--base')
ap.add_argument('--shots')
ap.add_argument('--only', default='a,b,c,d,e,f')
A = ap.parse_args()
NEW = open(A.file, 'rb').read()
R = []


def ck(name, cond, info=''):
    R.append(bool(cond))
    print('  %s %s%s' % ('OK  ' if cond else '실패', name, '' if cond or info == '' else ' — ' + str(info)[:400]))


def base_bytes():
    if A.base:
        return open(A.base, 'rb').read()
    return subprocess.run(['git', '-C', ROOT, 'show', BASE_REV + ':index.html'], capture_output=True, check=True).stdout


def tpl(b):
    s = b.decode('utf-8'); i = s.index('>', s.rindex('<script type="__bundler/template"')) + 1
    return json.JSONDecoder().raw_decode(s[i:].lstrip())[0]


def static():
    t = tpl(NEW)
    n = len(re.findall(r'(?<![\w$])(?:window\.)?(?:confirm|alert|prompt)\s*\(', t))
    ck('글: 남은 크롬 창 %d' % LEFT, n == LEFT + PRINT_WIN, n - PRINT_WIN)
    ck('글: 앱 창 한 곳', t.count('data-ask-box=') == 1 and t.count('data-ask-go=') == 1, [t.count('data-ask-box='), t.count('data-ask-go=')])
    calls = [t[m.start():m.start() + 130] for m in re.finditer(r'(?<![\w$])(?:window\.)?(?:confirm|alert|prompt)\s*\(', t)]
    m = [t.index('data-ask="1"'), t.index('<main class="scroll-y"'), t.index('</main>'), t.index('{{ ckEditOpen }}')]
    ck('글: 앱 창은 main(폰에서 transform) 밖 · 하원 입력 창 옆', not (m[1] < m[0] < m[2]) and 0 < m[3] - m[0] < 5000, m)
    back = [w for w in OLD if any(w in c for c in calls)]
    ck('글: 바꾼 24자리의 옛 창 글이 크롬 창에 안 남음', not back, back)


class Quiet(http.server.SimpleHTTPRequestHandler):
    base = b''

    def log_message(self, *a):
        pass

    def do_GET(self):
        path = self.path.split('?')[0]
        b = NEW if path == '/index.html' else (Quiet.base if path == '/index.base.html' else None)
        if b is None:
            return super().do_GET()
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(b)))
        self.end_headers()
        self.wfile.write(b)


FIBER = '''() => { const seen=new Set();
  const walk=(n,d)=>{ if(!n||d>500||seen.has(n))return null; seen.add(n);
    const s=n.stateNode; if(s&&s.constructor&&s.constructor.name==="StreamableComponent"&&s.logic&&s.logic.state&&s.logic.state.data)return s.logic;
    return walk(n.child,d+1)||walk(n.sibling,d+1); };
  for(const el of document.querySelectorAll("*")){ const k=Object.keys(el).find(x=>x.startsWith("__reactFiber")); if(!k)continue;
    let f=el[k]; while(f.return)f=f.return; const L=walk(f,0); if(L){window.__L=L;return true;} } return false; }'''

# 2026.12.23(수) 17:10 에 맞춘 가짜 자료
SEED = r"""(a)=>{ const L=window.__L, d=JSON.parse(JSON.stringify(L.state.data)), D='2026.12.23';
  const ds=(a.nm==='보강 학생 결석 사유')?['월','화','수','목','금']:['일','월','화','수','목','금','토']; const sc={days:ds,times:{}}; ds.forEach(x=>sc.times[x]={start:'16:00',end:'18:00'});
  const S=(id,name)=>({id,name,registeredAt:'2025.01.02',school:'가온고',grade:'고2',intake:{}});
  Object.assign(d,{staff:{},notices:{},leftStudents:[],deletedStudents:[],alertBlock:{},examSets:[],bulkDrafts:{},deletedExams:[],deletedReports:[],
    classes:[{id:'c1',name:'가상 A반',owner:'Joey',schedule:sc,students:[S('s1','가온'),S('s2','서새봄'),S('s3','다온'),S('s4','라온')]}],
    records:[{id:'r1',classId:'c1',studentId:'s2',date:'2026.12.21',nextPrep:'1. 단어 암기'}],
    exams:[{id:'e1',studentId:'s2',category:'모의고사',title:'가짜 모의',date:'2026.12.01',score:'80',total:'100',grade:'2',wrongTypes:[],memo:''}],monthlyComments:{},
    checkins:{['s1|'+D]:{in:'16:05',out:'18:02',t:1},['s4|'+D]:{in:'16:01',t:1}},noShowExcused:{},closedDays:{'2026.12.25':{v:1,t:5}},
    smallNotes:{n1:{sid:'s2',text:'메모',by:'관리자',at:D,t:3}},examNat:{m1:{label:'가짜 모의고사',date:'2027.03.10',g:'3',on:1,t:3}},vocaBank:{'5':{w:[['a','b']],t:3}},
    counsels:[{id:'k1',studentId:'s2',note:'상담 글',date:D,who:'parent',by:'Joey',t:3}],reports:[{id:'p1',text:'건의 글',by:'Joey',at:'2026-12-23T01:00:00Z',t:3,thread:[]}],
    teacherCalendar:{'관리자':[{id:'v1',title:'가온고 기말고사',date:'2026-12-28',endDate:'2026-12-30',type:'시험',t:3}]},examSchool:{},
    examDday:(a.nm==='겹치는 일정')?{c1:{label:'가온고 2학기 기말고사',date:'2026.12.28',end:'2026.12.30',t:1}}:{},
    sessions:(a.nm==='보강 학생 결석 사유')?{}:{'c1|2026.12.24':{off:1,to:'2026.12.26',reason:'',t:3},'c1|2026.12.26':{start:'16:00',end:'18:00',from:'2026.12.24',t:3}},
    mkup:{'s3|2026.12.27':{cid:'c1',start:'14:00',end:'16:00',from:D,t:3}}});
  const st=Object.assign({ask:null,mk:null,mv:null,wkPop:null,clipOpen:false,rgOpen:false,attAsk:null,excuseDate:'',profileStudentId:'',schedTeacher:'',status:'',currentUser:'관리자',activeClassId:'c1'},a.st,{data:d});
  if(a.st.view==='bulk') st.bulk=Object.assign({},L.state.bulk,{date:D});
  L.setState(st); L._undo=null; L._rg=(a.nm==='답 넣기 닫기')?{dirty:true,a:{s1:'3'},s:{}}:null; const g=document.getElementById('cloud-gate'); if(g)g.remove(); }"""

# 그 자리의 진짜 단추 함수를 찾아 부름(renderVals 안의 길 + 함수 글) 또는 메서드를 바로 부름
OPEN = r"""(a)=>{ const L=window.__L; if(a.call){ setTimeout(()=>{ (new Function('L','return '+a.call))(L); },0); return 'call'; }
  const P=new RegExp(a.path), F=new RegExp(a.fn||'.'); const out=[], seen=new Set();
  (function w(o,p,d){ if(o==null||d>9||out.length>40)return; if(typeof o==='function'){ if(P.test(p)&&F.test(Function.prototype.toString.call(o)))out.push([p,o]); return; }
    if(typeof o!=='object'||seen.has(o)||o.nodeType)return; seen.add(o); for(const k of Object.keys(o))w(o[k],p+'.'+k,d+1); })(L.renderVals(),'',0);
  if(!out.length)return ''; setTimeout(()=>out[0][1](),0); return out[0][0]; }"""
BOX = r"""()=>{ const b=document.querySelector('[data-ask-box]'); if(!b)return null; const q=(x)=>b.querySelector('[data-ask-'+x+']'), tx=(e)=>e?e.innerText.trim():''; const a=document.activeElement;
  return {t:tx(q('title')),s:tx(q('sub')),go:tx(q('go')),no:tx(q('no')),foc:a===q('go')?'go':a===q('no')?'no':a===q('in')?'in':(a?a.tagName:'')}; }"""
# 자료 견줌 — 찍힌 때(t · 지운 때)는 값 대신 «있음»만, 앱이 1분마다 스스로 적는 미등원 알림 막음(alertBlock)은 뺌
DATA = r"""()=>JSON.stringify(window.__L.state.data,(k,v)=>(k==='t'||k==='at'||k==='inT'||k==='outT'||k==='rT'||k==='alertBlock')?undefined:((k==='delT'||k==='counselDelT')&&v?Object.keys(v).sort():v))"""

ADM = {'view': 'admin', 'adminSeg': 'checkin'}; BULK = {'view': 'bulk'}; SCH = {'view': 'schedule'}
MAN = {'view': 'manage', 'profileStudentId': 's2'}
K = "d.checkins['s1|2026.12.23']="
# 이름 · 화면 상태 · 여는 길 · 제목(조각) · 하는 단추 · 처음 초점 · 넣을 글 · 그사이 바뀐 것(js · d = 자료)
SITES = [
    ('수동 등원', BULK, {'path': r'^\.bulkRows\.3\.onManualIn'}, '학생을 등원 처리할까요?', '등원 처리', 'go', None, "d.checkins['s2|2026.12.23']={in:'17:09',t:99}"),
    ('등하원 지우기', ADM, {'path': r'^\.adminCk.*students\.0\.onMore'}, '등하원 기록을 지울까요?', '등하원 지우기', 'no', None, K + "{in:'16:05',out:'18:30',t:99}"),
    ('결석 예정으로', ADM, {'path': r'^\.adminCk.*students\.1\.onMore'}, '결석 예정으로 둘까요?', '결석 예정으로', 'go', None, "d.checkins['s2|2026.12.23']={in:'17:09',t:99}"),
    ('답 넣기 닫기', {'view': 'exams', 'rgOpen': True}, {'call': 'L.rgClose()'}, '저장하지 않고 닫을까요?', '그대로 닫기', 'go', None, None),
    ('보강 지우기', dict(SCH, mk={'sid': 's3', 'cid': 'c1', 'from': '2026.12.23', 'name': '다온'}), {'call': 'L.mkUndo()'}, '보강 일정을 지울까요?', '보강 지우기', 'go', None, "d.mkup['s3|2026.12.27']={del:1,t:99}"),
    ('이동 되돌리기', dict(SCH, mv={'cid': 'c1', 'from': '2026.12.24'}), {'call': 'L.mvUndo()'}, '되돌릴까요?', '되돌리기', 'go', None, "d.sessions['c1|2026.12.24'].to='2026.12.27'"),
    ('휴강 되돌리기', dict(SCH, wkPop={'cid': 'c1', 'date': '2026.12.24', 'off': True}), {'call': 'L.wkPopAct()'}, '원래대로 되돌릴까요?', '되돌리기', 'go', None, "d.sessions['c1|2026.12.24']={del:1,t:99}"),
    ('하원 지우기(관제)', ADM, {'path': r'^\.adminCk.*students\.0\.onUndo'}, '하원 기록을 지울까요?', '하원 지우기', 'no', None, K + "{in:'16:05',out:'18:30',t:99}"),
    ('하원 지우기(일정)', SCH, {'path': r'^\.checkinToday.*students\.1\.onUndoOut'}, '하원 기록을 지울까요?', '하원 지우기', 'no', None, K + "{in:'16:05',out:'18:30',t:99}"),
    ('지난 과제 없음', BULK, {'path': r'^\.bulkRows\.3\.onLoadPrevHw'}, '불러올 수 있는 과제가 없어요', '알겠어요', 'go', None, None),
    ('팝업 막힘', BULK, {'call': '((o)=>{ try{ window.open=()=>null; L._wrongSheetOpen(); }finally{ window.open=o; } })(window.open)'}, '팝업이 막혀 있어요', '알겠어요', 'go', None, None),
    ('결석 사유', SCH, {'path': r'^\.excused.*onToggle', 'fn': r'_rs = prompt|_askExc\(stu\.'}, '결석 예정으로 둘까요?', '결석 예정으로', 'in', '독감', "d.noShowExcused['s2|2026.12.23']={v:1,reason:'감기',t:99}"),
    ('보강 학생 결석 사유', dict(SCH, excuseDate='2026.12.27'), {'path': r'^\.excused.*onToggle', 'fn': r'_rs9 = prompt|_askExc\(m9\.'}, '결석 예정으로 둘까요?', '결석 예정으로', 'in', '독감', "d.noShowExcused['s3|2026.12.27']={v:1,reason:'감기',t:99}"),
    ('휴원 이유', SCH, {'call': "L.setClosedName('2026.12.25')"}, '휴원 이유를 적어 주세요', '이유 저장', 'in', '겨울 휴원', "d.closedDays['2026.12.25']={v:1,nm:'성탄',t:99}"),
    ('반 이름', SCH, {'path': 'onRename', 'fn': '반 이름|_askRen'}, '반 이름을 무엇으로 바꿀까요?', '이름 바꾸기', 'in', '가상 B반', "d.classes[0].name='가상 C반'"),
    ('아이 이야기', MAN, {'call': "L.delSmallNote('n1')"}, '기록을 지울까요?', '기록 지우기', 'no', None, "d.smallNotes.n1={del:1,t:99}"),
    ('오답 문제', dict(BULK, clipSid='s2', clipCid='c1', clipItems=[{'id': 'q1', 'img': 'data:,'}, {'id': 'q2', 'img': 'data:,'}]), {'call': "L.clipDel('q1')"}, '이 오답 문제를 지울까요?', '문제 지우기', 'no', None, None),
    ('시험 일정', SCH, {'call': "L.delExamNat('m1')"}, '일정을 지울까요?', '일정 지우기', 'no', None, "d.examNat.m1.date='2027.03.11'"),
    ('겹치는 일정', SCH, {'path': r'dupList', 'fn': 'deleteCalEventAny'}, '일정을 지울까요?', '일정 지우기', 'no', None, "d.teacherCalendar['관리자'][0].date='2026-12-29'"),
    ('시험 기록', {'view': 'exams', 'examStudentId': 's2'}, {'path': 'onDelete', 'fn': r'deleteExam\('}, '시험 기록을 지울까요?', '기록 지우기', 'no', None, "d.exams[0].score='90'"),
    ('상담 기록', MAN, {'path': r'^\.profile.*onDel', 'fn': 'removeCounsel'}, '상담 기록을 지울까요?', '기록 지우기', 'no', None, "d.counsels[0].note='새 글'"),
    ('건의·보고(원장)', {'view': 'home'}, {'path': 'homeReports.*onDelete', 'fn': r'deleteReport\('}, '이 건의·보고를 지울까요?', '건의·보고 지우기', 'no', None, "d.reports[0].thread=[{by:'Joey',text:'답글'}]"),
    ('건의·보고(선생님)', {'view': 'home', 'currentUser': 'Joey'}, {'path': 'homeMyReports.*onDelete', 'fn': r'deleteReport\('}, '이 건의·보고를 지울까요?', '건의·보고 지우기', 'no', None, "d.reports[0].text='새 글'"),
    ('단어', {'view': 'admin', 'adminSeg': 'data'}, {'call': "L.delVocaUnit('5')"}, '강 단어를 은행에서 지울까요?', '단어 지우기', 'no', None, "d.vocaBank['5']={w:[['c','d']],t:99}"),
]
ONE = ('지난 과제 없음', '팝업 막힘')
NODATA = ONE + ('답 넣기 닫기', '오답 문제')


def boot(b, port, page='index.html', w=1500, h=1000, touch=False):
    c = b.new_context(viewport={'width': w, 'height': h}, has_touch=touch, is_mobile=touch, locale='ko-KR', timezone_id='Asia/Seoul', service_workers='block')
    c.route(re.compile(r'https://[^/]*supabase\.co/.*'), lambda r: r.abort())
    p = c.new_page(); p.set_default_timeout(15000); p.errs = []; p.dlg = []; p.say = None
    p.on('pageerror', lambda e: p.errs.append(str(e)[:200]))

    def on_dlg(d):
        p.dlg.append(d.type + ':' + d.message[:40])
        if d.type == 'prompt':
            d.accept(p.say or '')
        else:
            d.accept()
    p.on('dialog', on_dlg)
    p.clock.install(time='2026-12-23T17:10:00+09:00')
    p.goto('http://127.0.0.1:%d/%s' % (port, page)); p.wait_for_timeout(3000)
    for _ in range(12):
        if p.evaluate(FIBER):
            break
        p.wait_for_timeout(500)
    return p


def go(p, s):
    p.dlg.clear(); p.evaluate(SEED, {'nm': s[0], 'st': s[1]}); p.wait_for_timeout(500)
    b0 = still(p); at = p.evaluate(OPEN, s[2]); p.wait_for_timeout(350)
    for _ in range(12):   # PC 가 바쁘면 창이 늦게 뜬다
        if p.dlg or p.evaluate(BOX):
            break
        p.wait_for_timeout(250)
    return b0, at


def still(p, frm=None):
    """자료가 (frm 에서 바뀐 뒤) 두 번 잇달아 같을 때까지 기다려 돌려줌 — 바쁜 PC 에서 덜 끝난 값을 재지 않게"""
    a = p.evaluate(DATA)
    for _ in range(12):
        p.wait_for_timeout(200); z = p.evaluate(DATA)
        if z == a and (frm is None or z != frm):
            break
        a = z
    return z


def diff(x, y, at=''):
    """두 자료에서 다른 자리 셋까지(실패 글에 붙임)"""
    x, y = (json.loads(v) if isinstance(v, str) and at == '' else v for v in (x, y))
    if x == y:
        return []
    if isinstance(x, dict) and isinstance(y, dict):
        o = []
        for k in sorted(set(x) | set(y)):
            if x.get(k) != y.get(k):
                o += diff(x.get(k), y.get(k), at + '.' + k)
        return o[:3]
    return [[at, str(x)[:90], str(y)[:90]]]


def nonew(v):
    """바탕에 없던 새 칸 하나(v33.443 의 closedCt = 휴원으로 바꾼 때 · §8-310)를 뺀 자료 — 휴원일 칸에 있는 날의 시각만 들어 있을 때만 뺌"""
    s = isinstance(v, str); d = json.loads(v) if s else dict(v); ct = d.get('closedCt') or {}
    if all(k in (d.get('closedDays') or {}) and isinstance(t, (int, float)) for k, t in ct.items()):
        d.pop('closedCt', None)
    for o, k in [(c, 'nameT') for c in d.get('classes') or []] + [(q, 'schT') for c in d.get('classes') or [] for q in c.get('students') or []]:   # v33.448 반 이름 · 학교를 고친 때(§8-316) — 숫자일 때만 뺌
        if isinstance(o, dict) and isinstance(o.get(k), (int, float)):
            o.pop(k)
    return json.dumps(d, ensure_ascii=False) if s else d


def press(p, s):
    if s[6]:
        p.fill('[data-ask-in]', s[6])
    p.locator('[data-ask-go]').click(); p.wait_for_timeout(350)


def a_(b, port):
    p = boot(b, port)
    for s in SITES:
        b0, at = go(p, s); x = p.evaluate(BOX)
        ck('A %s — 앱 창 · 글 · 초점' % s[0], at and x and s[3] in x['t'] and x['go'] == s[4] and x['foc'] == s[5] and bool(x['no']) == (s[0] not in ONE) and not p.dlg, [at, x, p.dlg])
        p.keyboard.press('Escape'); p.wait_for_timeout(250)
        ck('A %s — Esc = 닫히고 자료 그대로' % s[0], p.evaluate(BOX) is None and p.evaluate(DATA) == b0, [p.evaluate(BOX), diff(b0, p.evaluate(DATA))])
    ck('A 화면 오류 없음', not p.errs, p.errs); p.context.close()


def b_(b, port):
    p, o = boot(b, port), boot(b, port, 'index.base.html')
    for s in SITES:
        if s[0] in NODATA:
            continue
        o.say = s[6]; b0, _ = go(o, s); want = still(o, b0); n = len(o.dlg)
        g0, _ = go(p, s)
        if not p.evaluate(BOX):
            ck('B %s' % s[0], False, '창이 안 뜸'); continue
        press(p, s); got = still(p, g0); moved = want != b0; got, want, g0 = nonew(got), nonew(want), nonew(g0); b0 = nonew(b0)
        ck('B %s — 저장값이 바탕과 같음' % s[0], n == 1 and moved and got == want and p.evaluate(BOX) is None, [o.dlg, moved, 'before', diff(b0, g0), 'after', diff(want, got)])
    ck('B 화면 오류 없음', not p.errs, p.errs); p.context.close(); o.context.close()


def c_(b, port):
    p = boot(b, port)
    for s in SITES:
        if not s[7]:
            continue
        go(p, s)
        z = p.evaluate("(js)=>{ const L=window.__L, d=JSON.parse(JSON.stringify(L.state.data)); (new Function('d',js))(d); d.checkins['s3|2026.12.23']={in:'16:33',t:99}; L.setState({data:d}); }", s[7])
        p.wait_for_timeout(200); b1 = p.evaluate(DATA)
        ck('C %s — 창은 그대로 떠 있음' % s[0], p.evaluate(BOX) is not None)
        press(p, s)
        st = p.evaluate("()=>window.__L.state.status")
        ck('C %s — 그사이 바뀐 기록을 덮지 않음 · 알림' % s[0], p.evaluate(DATA) == b1 and st and p.evaluate("(t)=>document.body.innerText.includes(t)", st), st)
    p.context.close()


def d_(b, port):
    p = boot(b, port); by = {s[0]: s for s in SITES}
    go(p, by['시험 일정']); p.keyboard.press('Tab'); a = p.evaluate(BOX)['foc']; p.keyboard.press('Tab'); c = p.evaluate(BOX)['foc']
    ck('D Tab 은 창 안에서만', [a, c] == ['go', 'no'], [a, c])
    b0 = p.evaluate(DATA); p.keyboard.press('Enter'); p.wait_for_timeout(300)
    ck('D 지우기 창에서 Enter = 취소', p.evaluate(BOX) is None and p.evaluate(DATA) == b0)
    b0, _ = go(p, by['수동 등원']); p.keyboard.down('Enter'); p.keyboard.down('Enter')   # 둘째부터 repeat
    p.wait_for_timeout(400); n = p.evaluate("()=>Object.keys(window.__L.state.data.checkins).length"); p.keyboard.up('Enter')
    ck('D Enter 한 번 = 등원 한 건', p.evaluate(BOX) is None and n == 3, n)
    b0, _ = go(p, by['시험 일정']); p.mouse.click(20, 20); p.wait_for_timeout(300)
    ck('D 덮개를 누르면 취소', p.evaluate(BOX) is None and p.evaluate(DATA) == b0)
    b0, _ = go(p, by['시험 일정']); r = p.locator('[data-ask-title]').bounding_box(); p.mouse.move(r['x'] + 5, r['y'] + 5); p.mouse.down(); p.mouse.move(20, 20); p.mouse.up(); p.wait_for_timeout(300)
    ck('D 안에서 끌어 밖에서 놓아도 안 닫힘', p.evaluate(BOX) is not None); p.keyboard.press('Escape')
    b0, _ = go(p, by['휴원 이유'])
    p.evaluate("()=>document.querySelector('[data-ask-in]').dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',keyCode:229,isComposing:true,bubbles:true,cancelable:true}))"); p.wait_for_timeout(250)
    ck('D 한글 치는 중 Enter 는 안 넘어감', p.evaluate(BOX) is not None and p.evaluate(DATA) == b0)
    p.fill('[data-ask-in]', '겨울'); p.keyboard.press('Enter'); p.wait_for_timeout(300)
    ck('D 글 칸에서 Enter = 저장', p.evaluate("()=>window.__L.state.data.closedDays['2026.12.25'].nm") == '겨울' and p.evaluate(BOX) is None)
    for nm, k in (('보강 지우기', 'mk'), ('이동 되돌리기', 'mv'), ('답 넣기 닫기', 'rgOpen')):
        go(p, by[nm]); p.keyboard.press('Escape'); p.wait_for_timeout(300)
        ck('D %s — Esc 한 번에 물음만 닫힘' % nm, p.evaluate(BOX) is None and p.evaluate("(k)=>!!window.__L.state[k]", k))
    # 진짜 단추에서 열고 닫으면 그 단추로 되돌아감 · 단추를 두 번 눌러도 한 번만
    p.evaluate(SEED, {'nm': '', 'st': SCH}); p.wait_for_timeout(500)
    p.evaluate("()=>{ const b=document.createElement('button'); b.id='zz-t'; b.textContent='열기'; b.style.cssText='position:fixed;left:4px;top:4px;z-index:9000'; b.onclick=()=>window.__L.delExamNat('m1'); document.body.appendChild(b); }")
    p.dblclick('#zz-t'); p.wait_for_timeout(300)
    ck('D 여는 단추를 두 번 눌러도 창이 그대로', p.evaluate(BOX) is not None and not p.evaluate("()=>!!window.__L.state.data.examNat.m1.del"))
    p.keyboard.press('Escape'); p.wait_for_timeout(300)
    ck('D 닫으면 초점이 누른 단추로', p.evaluate("()=>(document.activeElement||{}).id") == 'zz-t')
    p.context.close()


SHAPE = r"""()=>{ const o=document.querySelector('[data-ask]'), b=document.querySelector('[data-ask-box]'); if(!b)return null; const g=(e)=>e?getComputedStyle(e):{}, r=b.getBoundingClientRect(), q=(x)=>b.querySelector('[data-ask-'+x+']');
  const h=[...b.querySelectorAll('button')].map(e=>{const z=e.getBoundingClientRect(); return {w:Math.round(z.width),h:Math.round(z.height),cut:e.scrollWidth>e.clientWidth+1};});
  const top=document.elementFromPoint(r.left+r.width/2,r.top+12);
  return {w:Math.round(r.width),x:r.left,y:r.top,r:r.right,b:r.bottom,iw:innerWidth,ih:innerHeight,bg:g(b).backgroundColor,ov:g(o).backgroundColor,t:g(q('title')).fontSize,s:q('sub')&&q('sub').innerText?g(q('sub')).fontSize:'',btn:h,top:!!(top&&b.contains(top)),over:b.scrollWidth>b.clientWidth+1,card:!!b.closest('[data-cardfont]')}; }"""


def e_(b, port):
    for w, h, touch in ((1500, 1000, False), (1536, 730, False), (390, 760, True)):
        p = boot(b, port, w=w, h=h, touch=touch); bad = []; low = []
        for i, s in enumerate(SITES):
            go(p, s); x = p.evaluate(SHAPE)
            if not x:
                bad.append([s[0], '안 뜸']); continue
            if not (x['w'] == min(400, w - 2 * round(x['x'])) and x['bg'] == 'rgb(253, 250, 242)' and x['ov'].replace(' ', '') == 'rgba(18,28,22,0.45)' and x['t'] == '18px' and x['s'] in ('', '13px')
                    and x['top'] and not x['over'] and not x['card'] and x['x'] >= 0 and x['y'] >= 0 and x['r'] <= x['iw'] and x['b'] <= x['ih'] and not any(z['cut'] for z in x['btn'])):
                bad.append([s[0], x])
            if touch and any(z['h'] < 44 for z in x['btn']):
                low.append([s[0], x['btn']])
            if A.shots:
                os.makedirs(A.shots, exist_ok=True); p.screenshot(path=os.path.join(A.shots, 'ask_%d_%02d.png' % (w, i + 1)))
            p.keyboard.press('Escape'); p.wait_for_timeout(150)
        ck('E %d×%d 24자리 모양(폭 · 색 · 글자 · 맨 위 · 화면 안)' % (w, h), not bad, bad[:3])
        if touch:
            ck('E 폰에서 단추 높이 44 이상', not low, low[:3])
        p.context.close()


def f_(b, port):
    p = boot(b, port, w=390, h=760, touch=True); bad = []; deep = 0
    for s in SITES:
        p.evaluate(SEED, {'nm': s[0], 'st': s[1]}); p.wait_for_timeout(500)
        y = p.evaluate("()=>{ const m=document.querySelector('main.scroll-y'); m.scrollTop=1e6; return Math.round(m.scrollTop); }"); p.wait_for_timeout(150)
        p.evaluate(OPEN, s[2]); p.wait_for_timeout(350); x = p.evaluate(SHAPE); deep += y > 760
        if not x or not (x['y'] >= 0 and x['b'] <= x['ih'] and x['x'] >= 0 and x['r'] <= x['iw'] and x['top']):
            bad.append([s[0], y, x and [round(x['y']), round(x['b']), x['ih'], x['top']]])
        if A.shots and s[0] in ('등하원 지우기', '하원 지우기(일정)', '결석 사유'):
            os.makedirs(A.shots, exist_ok=True); p.screenshot(path=os.path.join(A.shots, 'low_390_%02d.png' % (SITES.index(s) + 1)))
        p.keyboard.press('Escape'); p.wait_for_timeout(150)
    ck('F 폰 390: 맨 아래까지 내린 채 열어도 24자리 모두 화면 안 · 맨 위', not bad and deep >= 8, [deep, len(bad), bad[:4]])
    p.evaluate(SEED, {'nm': '', 'st': SCH}); p.wait_for_timeout(400); got = []
    val = "()=>{ const e=document.querySelector('[data-ask-in]'); return e?e.value:null; }"
    p.evaluate("()=>window.__L.setClosedName('2026.12.25')"); p.wait_for_timeout(250); p.fill('[data-ask-in]', '치다 만 글'); p.keyboard.press('Escape'); p.wait_for_timeout(250)
    p.evaluate("()=>window.__L._askRen('c1')"); p.wait_for_timeout(250); got.append(p.evaluate(val)); p.fill('[data-ask-in]', '또 치다 만 글')
    p.evaluate("()=>window.__L._askExc('s2','서새봄','2026.12.23',1)"); p.wait_for_timeout(250); got.append(p.evaluate(val)); p.keyboard.press('Escape'); p.wait_for_timeout(250)
    ck('F 글 칸을 연달아 열어도(닫지 않고 바로 열어도) 앞 창의 글이 안 남음', got == ['가상 A반', ''], got)
    tt = []
    for d in ('2026.12.23', '2026.12.22'):
        p.evaluate("(d)=>window.__L.clearCheckin('s1',d,'가온')", d); p.wait_for_timeout(250); tt.append((p.evaluate(BOX) or {}).get('t')); p.keyboard.press('Escape'); p.wait_for_timeout(250)
    ck('F 등하원 지우기 제목 = 그 기록의 날짜', tt == ['가온의 오늘 등하원 기록을 지울까요?', '가온의 12월 22일(화) 등하원 기록을 지울까요?'], tt)
    ck('F 화면 오류 없음', not p.errs, p.errs); p.context.close()


def run():
    print('=' * 60); print(' 앱 모양 확인 창 24자리 검사 (his-ask286)'); print('=' * 60)
    static()
    if not A.static:
        from playwright.sync_api import sync_playwright
        if 'b' in A.only.split(','):
            Quiet.base = base_bytes()
        socketserver.TCPServer.allow_reuse_address = True
        srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=ROOT))
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        with sync_playwright() as pw:
            b = pw.chromium.launch(args=['--disable-audio-output'])
            try:
                for k, f in (('a', a_), ('b', b_), ('c', c_), ('d', d_), ('e', e_), ('f', f_)):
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
