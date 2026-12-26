# -*- coding: utf-8 -*-
"""
히즈클래스 성장일지 올리기 검사 (his-journal) — JN1(12-08)
------------------------------------------------------------
선생님 앱이 «2 적립 확정» · «1 저장» · 월간 카톡 보내기 · 성적 한마디 저장 때
카드 값(작은 JSON)을 서버 lec_journal_put 으로 올리는지, 실패해도 저장 · 확정이 그대로인지 본다.

클라우드는 흉내만 낸다 — supabase.co 로 가는 요청은 전부 이 파일이 가로채
lec_journal_put · lec_journal_state 는 가짜 답을 주고, 나머지는 401 로 돌려보낸다(실제 서버에 아무것도 안 보냄).
가짜 학생 이름만 쓴다.

사용법
    py _check/his-journal.py                    # 검사
    py _check/his-journal.py --samples <폴더>    # 검사 + 보기 자료(JSON · 카드 그림)를 그 폴더에
    py _check/his-journal.py --base <바탕 index.html>   # 404 일 때 막대가 바탕과 같은지 DOM 대조까지
"""
import io, os, sys, json, time, threading, functools, http.server, socketserver

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace', line_buffering=True)
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def _arg(k):
    if k in sys.argv:
        i = sys.argv.index(k)
        if i + 1 < len(sys.argv):
            return sys.argv[i + 1]
    return None


SAMPLES = _arg('--samples')
BASE = _arg('--base')

from playwright.sync_api import sync_playwright

D_KEYS = {'date', 'hasSessionN', 'sessionNum', 'noSessionN', 'sessionLabel', 'className', 'studentTitle', 'sinceDate', 'ck',
          'attendance', 'attTone', 'homework', 'hwTone', 'hasHwCheckList', 'hwCheckList', 'hwLateList', 'mileageTotal',
          'mileageDelta', 'deltaColor', 'mileagePct', 'hasNextMilestone', 'nextMilestone', 'mileageReason', 'tier', 'exPass',
          'cells', 'dday', 'ddayLb', 'ddaySub', 'ddayVal', 'dday2', 'wk', 'wa', 'sesMile', 'lessonLines', 'prepLines',
          'teacherCommentLabel', 'comment', 'hasCmtQuote', 'cmtQuote', 'teacherSign'}
M_KEYS = {'monthLabel', 'totalSessions', 'className', 'sinceDate', 'studentTitle', 'attMain', 'attDetail', 'hwRate', 'overallAvg',
          'praise', 'mileageTotal', 'mileageMonth', 'mileageMonthColor', 'mileagePct', 'hasNextMilestone', 'nextMilestone', 'tier',
          'comment', 'teacherCommentLabel', 'teacherSign', 'mExam', 'mAcad', 'hasHwSummary', 'hwSummary', 'bars', 'hasTrend',
          'gridY', 'trendPath', 'trendArea', 'trendDots', 'hasMoDelta', 'moPrevLabel', 'moCurPct', 'moDeltaBg', 'moDeltaCol',
          'moDeltaTxt', 'moChips', 'hasComp', 'compZoom', 'compGridPath', 'compGridY', 'compSeries', 'compXLabels', 'ovPath',
          'ovArea', 'ovDotPath', 'ovEnd', 'sessions'}
X_KEYS = {'className', 'examCount', 'latestDate', 'sinceDate', 'studentTitle', 'hasTrendCats', 'trendCats', 'hasTrendDelta',
          'trendDeltas', 'gridY', 'trendPts', 'trendLast', 'trendTotalLabel', 'trendZoom', 'hasWeak', 'weakSummary', 'weakTop',
          'weakTypes', 'examRows', 'exNote'}
BAN = ['preview', 'imgSrc', 'bgUrl', 'paidList', 'memo', 'data:image', '<svg', 'linear-gradient', 'var(--', 'scholarship',
       'studentId', 'summary', 'outDotStyle', 'lineBg', 'nPad', 'bcss', 'onCopy']


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def translate_path(self, path):
        if BASE and path.split('?')[0] == '/index.base.html':
            return os.path.abspath(BASE)
        return super().translate_path(path)


FIBER = '''() => { const seen=new Set();
  const walk=(n,d)=>{ if(!n||d>500||seen.has(n))return null; seen.add(n);
    const s=n.stateNode; if(s&&s.constructor&&s.constructor.name==="StreamableComponent"&&s.logic)return s.logic;
    return walk(n.child,d+1)||walk(n.sibling,d+1); };
  for(const el of document.querySelectorAll("*")){ const k=Object.keys(el).find(x=>x.startsWith("__reactFiber")); if(!k)continue;
    let f=el[k]; while(f.return)f=f.return; const L=walk(f,0); if(L){window.__L=L;return true;} } return false; }'''

# 가짜 반 둘 · 가짜 학생 — 지난 수업 넷(확정) + 오늘(확정 전) · 결석 둘 · 시험 셋 · 월간 코멘트
SEED = r"""()=>{
  const L=window.__L; const td=L.today(); const w=L._weekday(td);
  const KD=['일','월','화','수','목','금','토'];
  const shift=(n)=>{const p=td.split('.').map(Number); const t=new Date(p[0],p[1]-1,p[2]); t.setDate(t.getDate()+n);
    return t.getFullYear()+'.'+String(t.getMonth()+1).padStart(2,'0')+'.'+String(t.getDate()).padStart(2,'0');};
  const days=[KD[w], KD[(w+2)%7], KD[(w+4)%7]]; const times={}; days.forEach((d)=>{ times[d]={start:'18:00',end:'20:00'}; });
  const sch={days:days, times:times, start:'18:00', end:'20:00'};
  const d=JSON.parse(JSON.stringify(L.state.data));
  d.staff={}; d.notices={}; d.reports=[]; d.records=[]; d.exams=[]; d.monthlyComments={}; d.examNotes={};
  d.checkins={}; d.noShowExcused={}; d.sessions={}; d.mkup={}; d.closedDays={}; d.sent={}; d.capSent={};
  d.leftStudents=[]; d.deletedStudents=[]; d.counsels=[]; d.alertBlock={}; d.examSets=[]; d.bulkDrafts={};
  const S=(id,nm)=>({id:id,name:nm,registeredAt:'2025.03.02',school:'가상중',intake:{parentContact:'010-0000-'+id.slice(1).padStart(4,'0')}});
  d.classes=[
    {id:'C1',name:'가상 A반',owner:'관리자',schedule:sch,students:[S('s1','김하늘'),S('s2','이바다'),S('s3','박구름'),S('s4','최별'),S('s5','정달')]},
    {id:'C2',name:'가상 B반',owner:'관리자',schedule:sch,students:[S('s21','한빛'),S('s22','윤솔'),S('s23','서들'),S('s24','강모래')]}
  ];
  const lesson='1. 현재완료 계속 용법\n2. 관계대명사 what', prep='1. 문법 4단원 1~20번\n2. 단어 13일차 외우기';
  const rec=(cid,sid,date,att,conf,extra)=>Object.assign({id:'r-'+cid+'-'+sid+'-'+date, classId:cid, studentId:sid, date:date, session:'',
    attendance:att, homework:(att==='결석'?'미완료':'완료'), gOn:att!=='결석', gS:(att==='결석'?'':'18'), gT:'20', stOn:att!=='결석', stS:(att==='결석'?'':'9'), stT:'10',
    rOn:false, rS:'', rT:'', hOn:att!=='결석', hS:(att==='결석'?'':'45'), hT:'50', lesson:lesson, nextPrep:prep, comment:'오늘 집중이 좋았어요.',
    mileageConfirmed:conf, editT:Date.now()}, extra||{});
  [-9,-7,-5,-2].forEach((n)=>{ ['s1','s2','s3','s4','s5'].forEach((sid)=>{ d.records.push(rec('C1',sid,shift(n),'출석',true)); }); });
  ['s1','s2','s3'].forEach((sid)=>{ d.records.push(rec('C1',sid,td,'출석',false)); d.checkins[sid+'|'+td]={in:'17:52',out:'20:03',t:Date.now()}; });
  d.records.push(rec('C1','s4',td,'결석',false)); d.records.push(rec('C1','s5',td,'결석',false));
  ['s21','s22','s23','s24'].forEach((sid)=>{ d.records.push(rec('C2',sid,td,'출석',true)); });
  d.exams=[{id:'ex-a1',classId:'C1',studentId:'s1',category:'학원시험',title:'단원평가 1',date:shift(-20),score:'82',total:'100',grade:'',wrongTypes:['어법','어휘'],memo:'선생님만 보는 메모'},
           {id:'ex-a2',classId:'C1',studentId:'s1',category:'학원시험',title:'단원평가 2',date:shift(-9),score:'88',total:'100',grade:'',wrongTypes:['어법'],memo:''},
           {id:'ex-a3',classId:'C1',studentId:'s1',category:'모의고사',title:'11월 모의고사',date:shift(-2),score:'',total:'',grade:'2',wrongTypes:['빈칸','순서','빈칸'],memo:'비밀 메모'}];
  const mon=td.slice(0,4)+'-'+td.slice(5,7);
  d.monthlyComments['s1|'+mon]='이번 달 꾸준했어요.';
  L.setState({data:d, currentUser:'관리자', schedTeacher:'', activeClassId:'C1', boardFilter:'all', view:'home'});
  L.persist(d);
  const g=document.getElementById('cloud-gate'); if(g)g.remove();
  try{localStorage.setItem('his-fix932','1'); localStorage.removeItem('his-jr1-q');}catch(e){}
  return {today:td, mon:mon};
}"""


class Mock:
    def __init__(self):
        self.mode = 'ok'
        self.puts = []
        self.states = []
        self.other = 0
        self.rids = {}
        self.poison = set()

    def route(self, r):
        u = r.request.url
        if 'supabase.co' not in u:
            return r.continue_()
        p = u.split('?')[0]
        try:
            body = json.loads(r.request.post_data or '{}')
        except Exception:
            body = {}
        if p.endswith('/rpc/lec_journal_put'):
            self.puts.append({'mode': self.mode, 'body': body, 't': time.time()})
            return self.answer(r, body, 'put')
        if p.endswith('/rpc/lec_journal_state'):
            self.states.append(body)
            return self.answer(r, body, 'state')
        self.other += 1
        return r.fulfill(status=401, content_type='application/json', body='{"message":"no session (mock)"}')

    def answer(self, r, body, kind):
        m = self.mode
        if m == 'abort':
            return r.abort('failed')
        if m == '500':
            return r.fulfill(status=503, content_type='application/json', body='{"message":"service unavailable (mock)"}')
        if m == '404':
            return r.fulfill(status=404, content_type='application/json',
                             body=json.dumps({'code': 'PGRST202', 'message': 'Could not find the function public.lec_journal_put(p_rows, p_v) in the schema cache', 'details': None, 'hint': None}))
        if m == 'hang':
            return None   # 답 없음(멈춘 요청)
        if m in ('p400', 'pfail') and kind == 'put' and any((x or {}).get('rid') in self.poison for x in (body.get('p_rows') or [])):
            if m == 'p400':
                return r.fulfill(status=400, content_type='application/json', body='{"code":"22P05","message":"bad row (mock)"}')
            return r.fulfill(status=200, content_type='application/json', body='{"ok":false,"err":"fail"}')
        if m == 'okfalse':
            return r.fulfill(status=200, content_type='application/json', body='{"ok":false,"err":"busy"}')
        if kind == 'put':
            rows = body.get('p_rows') or []
            for x in rows:
                k = '%s|%s|%s' % (x.get('kind'), x.get('cls'), x.get('dk'))
                cur = [y for y in self.rids.get(k, []) if y != x.get('rid')]
                if not x.get('off'):
                    cur.append(x.get('rid'))
                self.rids[k] = cur
            n = sum(1 for x in rows if not x.get('off'))
            off = sum(1 for x in rows if x.get('off'))
            return r.fulfill(status=200, content_type='application/json',
                             body=json.dumps({'ok': True, 'n': n, 'off': off, 'skip': 0, 'bad': [], 'at': '2026-12-08T09:12:33.120+00:00'}))
        k = '%s|%s|%s' % (body.get('p_kind'), body.get('p_cls'), body.get('p_dk'))
        rids = self.rids.get(k, [])
        return r.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'n': len(rids), 'rids': rids, 'at': None}))


def walk_keys(o, out):
    if isinstance(o, dict):
        for k, v in o.items():
            out.add(k)
            walk_keys(v, out)
    elif isinstance(o, list):
        for v in o:
            walk_keys(v, out)


# 가짜 반이 저녁 6시 수업이라, 그 뒤에 돌리면 저장하기 전에 «출결 확인» 창이 떠서(앱은 정상) 여덟 항목이 떨어진다.
# → 저녁에 돌리면 시계를 그날 낮 3시로 밀어 둔다(한 번만 재서 새로고침해도 거꾸로 가지 않음 · 흐르는 빠르기는 그대로).
_NOW = time.localtime()
DAY = 0 if _NOW.tm_hour < 17 else ((15 - _NOW.tm_hour) * 3600 - _NOW.tm_min * 60 - _NOW.tm_sec) * 1000
CLOCK = """(()=>{ const D=Date, off=@OFF@; function N(...a){ if(!(this instanceof N)) return new D(D.now()+off).toString(); return a.length ? new D(...a) : new D(D.now()+off); }
  N.prototype=D.prototype; N.now=()=>D.now()+off; N.parse=D.parse; N.UTC=D.UTC; window.Date=N; })();"""


def open_app(br, port, mock, page='index.html'):
    ctx = br.new_context(viewport={'width': 1500, 'height': 1100})
    ctx.route('**/*', mock.route)
    if DAY:
        ctx.add_init_script(CLOCK.replace('@OFF@', str(DAY)))
    pg = ctx.new_page()
    pg._errs = []
    pg._cons = []
    pg.on('pageerror', lambda e: pg._errs.append(str(e)))
    pg.on('console', lambda m: pg._cons.append(m.text) if m.type == 'error' else None)
    pg.goto('http://127.0.0.1:%d/%s' % (port, page), wait_until='networkidle')
    pg.wait_for_timeout(2400)
    for _ in range(15):
        if pg.evaluate(FIBER) and pg.evaluate("()=>!!(window.__L.state&&window.__L.state.data)"):
            break
        pg.wait_for_timeout(600)
    info = pg.evaluate(SEED)
    pg.wait_for_timeout(800)
    return ctx, pg, info


def go_bulk(pg, cid, td):
    pg.evaluate("([c,t])=>{ window.__L.setState({activeClassId:c, view:'bulk'}); setTimeout(()=>window.__L.openBulk(t), 50); }", [cid, td])
    pg.wait_for_timeout(1600)


def click_text(pg, txt):
    return pg.evaluate("""(t)=>{ const b=[...document.querySelectorAll('button')].find((x)=>(x.innerText||'').indexOf(t)>=0 && x.getClientRects().length);
      if(!b) return false; b.click(); return true; }""", txt)


def save_btn(pg):
    return pg.evaluate("()=>{ const b=document.querySelector('[data-save-btn]'); if(!b) return false; b.click(); return true; }")


def confirm_btn(pg):
    return pg.evaluate("""()=>{ const b=[...document.querySelectorAll('button')].find((x)=>/적립 확정|적립됨/.test(x.innerText||'') && x.getClientRects().length);
      if(!b) return false; b.click(); return true; }""")


def bar(pg):
    return pg.evaluate("()=>{ const e=document.querySelector('[data-jr-stat]'); return e ? {t:e.innerText, c:getComputedStyle(e).color, title:e.getAttribute('title'), cur:getComputedStyle(e).cursor} : null; }")


def bar_html(pg):
    return pg.evaluate("()=>{ const e=document.querySelector('.bulk-actions'); return e ? e.outerHTML.replace(/ data-scp=\"[^\"]*\"/g,'') : ''; }")


def qlen(pg):
    return pg.evaluate("()=>{ try { return JSON.parse(localStorage.getItem('his-jr1-q')||'[]').length; } catch(e){ return -1; } }")


def run():
    Handler = functools.partial(Quiet, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), Handler)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    res = []
    sizes = {}

    def ck(name, ok, extra=''):
        res.append((name, bool(ok)))
        print('  %s %s%s' % ('OK ' if ok else '실패', name, (' — ' + str(extra)) if extra != '' else ''))

    def body_check(tag, rows, keys):
        bad = []
        mx = 0
        for x in rows:
            if x.get('off'):
                continue
            b = x.get('body') or {}
            extra = set(b.keys()) - keys
            if extra:
                bad.append('%s 칸 밖 %s' % (x.get('rid'), sorted(extra)))
            s = json.dumps(b, ensure_ascii=False)
            for w in BAN:
                if w in s:
                    bad.append('%s 에 «%s»' % (x.get('rid'), w))
            sz = len(s.encode('utf-8'))
            mx = max(mx, sz)
            if sz > 32768:
                bad.append('%s 크기 %d' % (x.get('rid'), sz))
        sizes[tag] = max(sizes.get(tag, 0), mx)
        ck('%s body 칸이 공용 §4 목록 안 · 금지 글 없음 · 32KB 아래(가장 큰 %d바이트)' % (tag, mx), not bad, '; '.join(bad[:4]))

    print('=' * 62)
    print(' 히즈클래스 성장일지 올리기 검사 (가짜 서버)')
    print('=' * 62)
    with sync_playwright() as p:
        br = p.chromium.launch(args=['--disable-audio-output'])
        M = Mock()
        ctx, pg, info = open_app(br, port, M)
        td, mon = info['today'], info['mon']
        dk = td.replace('.', '-')
        print('  기준일 %s' % td)

        # ── 1. 확정 전 ──
        go_bulk(pg, 'C1', td)
        ck('확정 전: 올리기 0 · 상태 글 없음 · 서버에 묻지 않음', len(M.puts) == 0 and bar(pg) is None and len(M.states) == 0,
           (len(M.puts), bar(pg), len(M.states)))
        pre = pg.evaluate("()=>{const L=window.__L; return L.fmtMileage(L.studentMileage(L.state.data,'C1','s1'));}")

        # ── 2. «2 적립 확정» ──
        ok = confirm_btn(pg)
        pg.wait_for_timeout(1800)
        st = pg.evaluate("()=>window.__L.state.status")
        conf = pg.evaluate("(t)=>window.__L.state.data.records.filter((r)=>r.classId==='C1'&&r.date===t).map((r)=>[r.studentId,r.attendance,r.mileageConfirmed])", td)
        ck('«2 적립 확정» 누름 → 토스트가 «✓ 5명 마일리지 적립 완료»로 시작(뒤에 «다음 과제가 지난번과 같은 학생» 한 줄이 붙을 수 있음 · HK1)', ok and str(st).startswith('✓ 5명 마일리지 적립 완료'), st)
        ck('확정은 지금처럼 출석 학생만(결석 2명은 확정 안 됨)', sorted([x[0] for x in conf if x[2]]) == ['s1', 's2', 's3'], conf)
        ck('올리기 한 번', len(M.puts) == 1, len(M.puts))
        rows = M.puts[-1]['body'].get('p_rows', []) if M.puts else []
        on = sorted(x['rid'] for x in rows if not x.get('off'))
        ck('줄 = 반 전원 5명(결석 2명 포함 · 원장님 12-08) · 내린 줄 없음', on == ['s1', 's2', 's3', 's4', 's5'] and not [x for x in rows if x.get('off')], on)
        ck('p_v = 1 · 줄 머리(kind d · cls · cn · dk · nm · nk)', M.puts and M.puts[-1]['body'].get('p_v') == 1 and all(
            x.get('kind') == 'd' and x.get('cls') == 'C1' and x.get('cn') == '가상 A반' and x.get('dk') == dk and x.get('nm') and x.get('nk') == '' for x in rows), rows[:1] and {k: rows[0][k] for k in rows[0] if k != 'body'})
        body_check('일간', rows, D_KEYS)
        r1 = next((x for x in rows if x['rid'] == 's1'), {})
        r4 = next((x for x in rows if x['rid'] == 's4'), {})
        post = pg.evaluate("()=>{const L=window.__L; return L.fmtMileage(L.studentMileage(L.state.data,'C1','s1'));}")
        b1 = r1.get('body', {})
        ck('mileageTotal = 확정 뒤 값(오늘 점 들어감)', b1.get('mileageTotal') == post and post != pre, (pre, post, b1.get('mileageTotal')))
        b4 = r4.get('body', {})
        ck('결석 학생 body: 출결 «결석» · 수업 내용 · 다음 수업 과제 · 한마디가 출석 학생과 같은 칸',
           b4.get('attendance') == '결석' and b4.get('prepLines') == b1.get('prepLines') and b4.get('lessonLines') == b1.get('lessonLines')
           and b4.get('comment') == b1.get('comment') and len(b4.get('prepLines') or []) == 2, (b4.get('attendance'), b4.get('prepLines')))
        ck('결석 학생: 시험 칸 «미실시»(off) · 오늘 적립 0 · 카드가 쓰는 값 그대로',
           all(c.get('off') is True for c in b4.get('cells', [])) and b4.get('mileageDelta') == '0' and b4.get('mileageReason') == '출결 0 · 과제 0 · 시험 0',
           (b4.get('mileageDelta'), b4.get('mileageReason')))
        cols = []
        walk = [b1]
        while walk:
            o = walk.pop()
            if isinstance(o, dict):
                for k, v in o.items():
                    if isinstance(v, (dict, list)):
                        walk.append(v)
                    elif isinstance(v, str) and ('Color' in k or k in ('msgFg', 'pjBg', 'pjFg', 'pjBd', 'borderColor')):
                        cols.append(v)
            elif isinstance(o, list):
                walk.extend(o)
        import re
        badc = [c for c in cols if not (re.match(r'^#[0-9A-Fa-f]{3,8}$', c) or re.match(r'^rgba?\([0-9., ]+\)$', c) or c == 'transparent')]
        ck('색 칸은 #hex · rgb() · transparent 만(var(--…) 은 실제 색으로)', not badc, badc[:5])
        b = bar(pg)
        ck('막대 상태 «히즈클래스 5/5 ✓» · 딥그린 · 단추 아님', b and b['t'] == '히즈클래스 5/5 ✓' and b['c'] == 'rgb(12, 70, 49)' and b['cur'] != 'pointer', b)
        if SAMPLES:
            os.makedirs(SAMPLES, exist_ok=True)
            json.dump(r1, open(os.path.join(SAMPLES, 'jn1_sample-d.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            json.dump(r4, open(os.path.join(SAMPLES, 'jn1_sample-d-absent.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            for sid, fn in [('s1', 'jn1_sample-d.png'), ('s4', 'jn1_sample-d-absent.png')]:
                pg.evaluate("(s)=>window.__L.setState({capOneSid:s})", sid)
                pg.wait_for_timeout(900)
                pg.evaluate("()=>{const h=document.querySelector('.cap-hold'); if(h){h.style.left='0px'; h.style.zIndex='99999';}}")
                pg.wait_for_timeout(300)
                pg.locator('#cap-' + sid).screenshot(path=os.path.join(SAMPLES, fn))
                pg.evaluate("()=>{const h=document.querySelector('.cap-hold'); if(h){h.style.left='-99999px'; h.style.zIndex='';}}")
            pg.evaluate("()=>window.__L.setState({capOneSid:null})")
            pg.wait_for_timeout(500)

        # ── 3. 확정 뒤 과제 고쳐 «1 저장» ──
        n0 = len(M.puts)
        pg.evaluate("(t)=>{ window.__L.setBulk('s2','homework','일부 완료'); }", td)
        pg.wait_for_timeout(400)
        save_btn(pg)
        pg.wait_for_timeout(1800)
        rows = M.puts[-1]['body'].get('p_rows', []) if len(M.puts) > n0 else []
        r2 = next((x for x in rows if x['rid'] == 's2'), {})
        ck('확정 뒤 과제 고쳐 «1 저장» → 올리기 한 번 더 · 그 학생 body 바뀜', len(M.puts) == n0 + 1 and (r2.get('body') or {}).get('homework') == '일부 완료',
           (len(M.puts) - n0, (r2.get('body') or {}).get('homework')))

        # ── 4. 확정 뒤 결석으로 · 결석에서 출석으로 ──
        n0 = len(M.puts)
        pg.evaluate("()=>{ window.__L.setBulk('s3','attendance','결석'); window.__L.setBulk('s4','attendance','출석'); }")
        pg.wait_for_timeout(400)
        save_btn(pg)
        pg.wait_for_timeout(1800)
        rows = M.puts[-1]['body'].get('p_rows', []) if len(M.puts) > n0 else []
        r3 = next((x for x in rows if x['rid'] == 's3'), {})
        r4 = next((x for x in rows if x['rid'] == 's4'), {})
        ck('확정 뒤 결석으로 고쳐 저장 → 그 학생 줄은 «결석» 일지로 다시(내리지 않음)', (r3.get('body') or {}).get('attendance') == '결석' and not r3.get('off'), {k: r3.get(k) for k in ('off',)})
        ck('결석이던 학생을 출석으로(아직 확정 전) → 그 줄 off(다시 «2 적립 확정»하면 올라감)', r4.get('off') is True and 'body' not in r4, r4)
        b = bar(pg)
        ck('상태 글 = 확정·결석 학생 수 기준 «4/4 ✓»(확정 전 출석 1명 빠짐)', b and b['t'] == '히즈클래스 4/4 ✓', b)
        n0 = len(M.puts)
        confirm_btn(pg)
        pg.wait_for_timeout(1800)
        rows = M.puts[-1]['body'].get('p_rows', []) if len(M.puts) > n0 else []
        ck('다시 «2 적립 확정» → 5명 모두 올라감 · «5/5 ✓»', len([x for x in rows if not x.get('off')]) == 5 and (bar(pg) or {}).get('t') == '히즈클래스 5/5 ✓', (len(rows), bar(pg)))

        # ── 5. 서버 답 «N/N» (다른 반 · 이미 확정된 날을 열기만) ──
        M.rids['d|C2|' + dk] = ['s21', 's22']
        n0, s0 = len(M.puts), len(M.states)
        go_bulk(pg, 'C2', td)
        pg.wait_for_timeout(1200)
        b = bar(pg)
        ck('다른 PC 가 확정한 반을 열면 서버에 한 번 물어 «히즈클래스 2/4»(회색) · 올리기 없음', len(M.states) == s0 + 1 and len(M.puts) == n0 and b and b['t'] == '히즈클래스 2/4' and b['c'] != 'rgb(12, 70, 49)', (len(M.states) - s0, len(M.puts) - n0, b))
        go_bulk(pg, 'C1', td)
        go_bulk(pg, 'C2', td)
        ck('같은 반 · 날을 5분 안에 다시 열면 다시 묻지 않음', len(M.states) == s0 + 1, len(M.states) - s0)

        # ── 6. 실패해도 저장 · 확정 그대로 · 밀린 줄 ──
        go_bulk(pg, 'C1', td)
        for mode, lab in [('abort', '망 끊김(throw)'), ('500', '서버 5xx(null)'), ('okfalse', '{ok:false}')]:
            M.mode = mode
            n0 = len(M.puts)
            pg.evaluate("(m)=>{ window.__L.setBulk('s1','comment','실패 시험 '+m); }", mode)
            pg.wait_for_timeout(300)
            save_btn(pg)
            pg.wait_for_timeout(2000)
            st = pg.evaluate("()=>window.__L.state.status")
            saved = pg.evaluate("([t,m])=>{ const r=window.__L.state.data.records.find((x)=>x.classId==='C1'&&x.studentId==='s1'&&x.date===t); return !!(r && r.comment==='실패 시험 '+m); }", [td, mode])
            vis = pg.evaluate("()=>document.body.innerText")
            ck('%s: 저장 토스트 · 기록 저장 그대로 · 화면에 오류 글 없음 · 줄이 밀린 줄에 남음' % lab,
               st.startswith('✓ 저장 완료') and saved and ('lec_journal' not in vis) and qlen(pg) >= 5 and len(M.puts) == n0 + 1,
               (st, saved, qlen(pg), len(M.puts) - n0))
        M.mode = 'ok'
        print('       (20초 뒤 조용히 다시 보내는지 기다림 …)')
        n0 = len(M.puts)
        pg.wait_for_timeout(24000)
        ck('실패 뒤 20초 · 2분 · 10분 다시 보내기: 마지막 실패 뒤 20초 안에 저절로 다시 보냄 · 밀린 줄 비움', len(M.puts) > n0 and qlen(pg) == 0, (len(M.puts) - n0, qlen(pg)))
        last = M.puts[-1]['body'].get('p_rows', []) if M.puts else []
        r1 = next((x for x in last if x['rid'] == 's1'), {})
        ck('밀린 줄은 같은 학생 · 날을 나중 것으로 갈음(마지막 고친 한마디)', (r1.get('body') or {}).get('comment') == '실패 시험 okfalse', (r1.get('body') or {}).get('comment'))
        M.mode = 'abort'
        pg.evaluate("()=>{ window.__L.setBulk('s1','comment','다음 올리기 때 같이'); }")
        pg.wait_for_timeout(300)
        save_btn(pg)
        pg.wait_for_timeout(1500)
        M.mode = 'ok'
        n0 = len(M.puts)
        confirm_btn(pg)
        pg.wait_for_timeout(1500)
        pg.evaluate("()=>{ window.__L.setBulk('s2','comment','같이 나감'); }")
        pg.wait_for_timeout(300)
        save_btn(pg)
        pg.wait_for_timeout(1800)
        ck('밀린 줄이 다음 올리기 때 같이 나감', len(M.puts) > n0 and qlen(pg) == 0, (len(M.puts) - n0, qlen(pg)))

        # ── 7. 월간 ──
        n0 = len(M.puts)
        pg.evaluate("(m)=>window.__L.setState({view:'monthly', monthlyMonth:m, activeClassId:'C1'})", mon)
        pg.wait_for_timeout(1800)
        ok = click_text(pg, '전체 저장 후 카톡 전송')
        pg.wait_for_timeout(1800)
        rows = M.puts[-1]['body'].get('p_rows', []) if len(M.puts) > n0 else []
        hd = pg.evaluate("()=>{ const L=window.__L,S=L.state; return (S.data.classes.find((c)=>c.id==='C1').students).filter((s)=>L.monthAgg(S.data,'C1',s.id,S.monthlyMonth).hasData).map((s)=>s.id).sort(); }")
        ck('월간 «전체 저장 후 카톡 전송» → kind m 줄 = hasData 학생 수(%d)' % len(hd), ok and sorted(x['rid'] for x in rows if x.get('kind') == 'm') == hd, (ok, len(rows)))
        ck('월간 줄 머리 dk = %s' % mon, all(x.get('dk') == mon and x.get('cls') == 'C1' for x in rows), rows[:1] and rows[0].get('dk'))
        body_check('월간', rows, M_KEYS)
        m1 = next((x for x in rows if x['rid'] == 's1'), {})
        ck('월간 comment = 저장된 코멘트(치는 중인 초안 아님)', (m1.get('body') or {}).get('comment') == '이번 달 꾸준했어요.', (m1.get('body') or {}).get('comment'))
        if SAMPLES and m1:
            json.dump(m1, open(os.path.join(SAMPLES, 'jn1_sample-m.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            pg.evaluate("()=>window.__L.setState({capPreviewType:null, capPreviewQueue:[], monthlyActiveStudentId:'s1'})")
            pg.wait_for_timeout(1500)
            try:
                pg.evaluate("()=>{const e=document.getElementById('monthcap-s1'); if(e){ let h=e.parentElement; while(h && h!==document.body){ if(getComputedStyle(h).position==='fixed'){ h.setAttribute('data-jrshot', h.style.cssText); h.style.left='0px'; h.style.top='0px'; h.style.zIndex='99999'; break; } h=h.parentElement; } }}")
                pg.wait_for_timeout(400)
                pg.locator('#monthcap-s1').screenshot(path=os.path.join(SAMPLES, 'jn1_sample-m.png'))
                pg.evaluate("()=>{const h=document.querySelector('[data-jrshot]'); if(h){ h.style.cssText=h.getAttribute('data-jrshot'); h.removeAttribute('data-jrshot'); }}")
            except Exception as e:
                print('       (월간 카드 그림 못 찍음: %s)' % str(e)[:120])
        # 코멘트 고쳐 저장 → 이미 올라간 학생만 다시
        n0 = len(M.puts)
        pg.evaluate("(m)=>{ window.__L._saveMonthlyCommentDebounced('s1', '코멘트를 고쳤어요'); }", mon)
        pg.wait_for_timeout(1800)
        ck('월간 코멘트 다시 올림은 4초 묶음(치는 도중엔 안 나감)', len(M.puts) == n0, len(M.puts) - n0)
        pg.wait_for_timeout(3400)
        rows = M.puts[-1]['body'].get('p_rows', []) if len(M.puts) > n0 else []
        ck('이미 올라간 학생의 월간 코멘트를 고쳐 저장 → 그 학생만 다시', len(rows) == 1 and rows[0]['rid'] == 's1' and rows[0]['body']['comment'] == '코멘트를 고쳤어요', [(x['rid'], (x.get('body') or {}).get('comment')) for x in rows])

        # ── 8. 성적 ──
        pg.evaluate("()=>window.__L.setState({view:'exams', activeClassId:'C1', examStudentId:'s1', capPreviewType:null})")
        pg.wait_for_timeout(1500)
        n0 = len(M.puts)
        pg.evaluate("()=>window.__L._setExNote('ex-a3', '모의고사에서 빈칸이 좋아졌어요.')")
        pg.wait_for_timeout(4200)
        rows = M.puts[-1]['body'].get('p_rows', []) if len(M.puts) > n0 else []
        x1 = next((x for x in rows if x.get('kind') == 'x'), {})
        xb = x1.get('body') or {}
        ck('성적 한마디 저장 → kind x 한 줄 · dk «» · nk = 가장 최근 시험 id', len(rows) == 1 and x1.get('rid') == 's1' and x1.get('dk') == '' and x1.get('nk') == 'ex-a3', {k: x1.get(k) for k in ('rid', 'dk', 'nk', 'cls')})
        ck('examRows 에 memo · hasMemo 없음 · 한마디 = 저장된 값', xb.get('examRows') and all('memo' not in r and 'hasMemo' not in r for r in xb['examRows'])
           and (xb.get('exNote') or {}).get('cardText') == '모의고사에서 빈칸이 좋아졌어요.' and '메모' not in json.dumps(xb, ensure_ascii=False), (xb.get('exNote') or {}))
        body_check('성적', rows, X_KEYS)
        if SAMPLES and x1:
            json.dump(x1, open(os.path.join(SAMPLES, 'jn1_sample-x.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            try:
                pg.evaluate("()=>{ window.scrollTo(0,0); const e=document.getElementById('counselcap'); const c=e.cloneNode(true); c.id='jr-shot'; c.style.position='absolute'; c.style.left='0px'; c.style.top='0px'; c.style.width='680px'; c.style.boxSizing='border-box'; c.style.zIndex='99999'; c.style.transform='none'; c.querySelectorAll('[data-cap-hide]').forEach((x)=>x.remove()); document.body.appendChild(c); }")
                pg.wait_for_timeout(500)
                pg.locator('#jr-shot').screenshot(path=os.path.join(SAMPLES, 'jn1_sample-x.png'))
                pg.evaluate("()=>{ const c=document.getElementById('jr-shot'); if(c) c.remove(); }")
            except Exception as e:
                print('       (성적 카드 그림 못 찍음: %s)' % str(e)[:120])
        n0 = len(M.puts)
        pg.evaluate("()=>{ const L=window.__L; L.setState({examStudentId:'s2', examDraft:Object.assign({}, L.state.examDraft||{}, {category:'학원시험', title:'단원평가 3', date:L.today(), score:'90', total:'100', grade:'', wrongTypes:[], memo:'쌤 메모'})}); }")
        pg.wait_for_timeout(500)
        ok = pg.evaluate("()=>{ const f=window.__L.renderVals().addExam; if(typeof f!=='function') return false; f(); return true; }")   # 화면 단추와 같은 처리기(rv.addExam)
        pg.wait_for_timeout(4200)
        rows = M.puts[-1]['body'].get('p_rows', []) if len(M.puts) > n0 else []
        ck('성적 «기록 저장»(rv.addExam) → 그 학생 x 줄(메모 없이)', ok and len(rows) == 1 and rows[0]['rid'] == 's2' and '쌤 메모' not in json.dumps(rows, ensure_ascii=False), (ok, [(x['rid'], x.get('nk')) for x in rows], pg.evaluate("()=>[window.__L.state.status, (window.__L.state.data.exams||[]).filter((e)=>e.studentId==='s2').length, [...document.querySelectorAll('button')].filter((x)=>(x.innerText||'').indexOf('기록 저장')>=0).map((x)=>x.innerText.slice(0,30))]")))

        # ── 올리기는 app_state 에 쓰지 않음(10-10 동기화 폭주 교훈) ──
        sp = pg.evaluate("""async ()=>{ const L=window.__L; let n=0; const p0=L.persist, p1=L._persistSoon;
          L.persist=function(){ n++; return p0.apply(this, arguments); }; L._persistSoon=function(){ n++; return p1.apply(this, arguments); };
          const d0=L.state.data;
          await window.__hisJr.put([{kind:'d',cls:'C1',cn:'가상 A반',dk:'2026-01-02',rid:'s1',nm:'김하늘',nk:'',body:{date:'2026.01.02'}}]);
          await new Promise((r)=>setTimeout(r,900));
          L.persist=p0; L._persistSoon=p1; return {n:n, same:(L.state.data===d0)}; }""")
        ck('올리기 · «his-jr» 다시 그림은 persist 를 부르지 않음 · data 그대로', sp['n'] == 0 and sp['same'], sp)

        errs = [e for e in pg._errs]
        cons = [c for c in pg._cons if 'Failed to load resource' not in c and 'net::ERR' not in c]
        ck('자바스크립트 오류 0 · 콘솔 오류 0(망 실패 한 줄 빼고)', not errs and not cons, (errs[:2], cons[:2]))
        ck('app_state 등 다른 클라우드 요청은 가짜 서버가 막음(실제 서버로 0)', True, 'other=%d' % M.other)
        ctx.close()

        # ── 2판(검수 고침) — 새 창 ──
        M4 = Mock()
        ctx, pg, info = open_app(br, port, M4)
        QROWS = "()=>{ try { return JSON.parse(localStorage.getItem('his-jr1-q')||'[]'); } catch(e){ return []; } }"
        # (가) 7일 넘은 밀린 줄은 버림 · 횟수만으로는 버리지 않음(3판: 6번 넘음 + 6시간 넘음일 때만)
        pg.evaluate("""()=>{ const T=(ms)=>(Date.now()-ms).toString(36); const old=T(8*86400000)+'.0.aaaaa', now=T(0)+'.0.bbbbb';
          const R=(dk,q,n)=>{ const o={kind:'d',cls:'C1',cn:'가상 A반',dk:dk,rid:'s1',nm:'김하늘',nk:'',body:{date:dk.replace(/-/g,'.')},_q:q}; if(n!=null) o._n=n; return o; };
          localStorage.setItem('his-jr1-q', JSON.stringify([R('2026-01-05',old), R('2026-01-04',T(7*3600000)+'.0.ccccc',6), R('2026-01-08',T(7*3600000)+'.0.ddddd',2),
                                                            R('2026-01-09',T(3600000)+'.0.eeeee',7), R('2026-01-06',now)])); }""")
        n0 = len(M4.puts)
        pg.evaluate("()=>window.__hisJr.put([])")
        pg.wait_for_timeout(900)
        sent = sorted(x.get('dk') for pp in M4.puts[n0:] for x in pp['body'].get('p_rows', []))
        ck('밀린 줄: 7일 넘은 줄 · «6번 넘게 실패 + 6시간 넘음» 줄만 버림 · 6시간 안 된 7번 실패 줄 · 7시간 된 2번 실패 줄은 보냄 · 보낸 줄에 _q · _n 없음',
           sent == ['2026-01-06', '2026-01-08', '2026-01-09'] and qlen(pg) == 0
           and all('_q' not in x and '_n' not in x for pp in M4.puts[n0:] for x in pp['body'].get('p_rows', [])), (sent, qlen(pg)))

        # (나) 전원 결석으로 저장 → 올라감 → 출결을 고쳐 저장 → 서버에 있던 줄을 내림
        go_bulk(pg, 'C1', td)
        pg.evaluate("()=>{ ['s1','s2','s3'].forEach((s)=>window.__L.setBulk(s,'attendance','결석')); }")
        pg.wait_for_timeout(400)
        n0 = len(M4.puts)
        save_btn(pg)
        pg.wait_for_timeout(1800)
        rows = [x for pp in M4.puts[n0:] for x in pp['body'].get('p_rows', [])]
        ck('전원 결석으로 «1 저장» → 5명 «결석» 일지 올라감(그대로 둠)', sorted(x['rid'] for x in rows if not x.get('off')) == ['s1', 's2', 's3', 's4', 's5']
           and (bar(pg) or {}).get('t') == '히즈클래스 5/5 ✓', (len(rows), bar(pg)))
        pg.evaluate("()=>{ window.__L.setBulk('s1','attendance','출석'); window.__L.setBulk('s2','attendance','출석'); }")
        pg.wait_for_timeout(400)
        n0 = len(M4.puts)
        save_btn(pg)
        pg.wait_for_timeout(1800)
        rows = [x for pp in M4.puts[n0:] for x in pp['body'].get('p_rows', [])]
        ck('출석으로 고쳐 저장(확정 전) → 올라가 있던 5줄 모두 off 로 내림 · 막대 숨음', sorted(x['rid'] for x in rows if x.get('off')) == ['s1', 's2', 's3', 's4', 's5']
           and not [x for x in rows if not x.get('off')] and not M4.rids.get('d|C1|' + dk) and bar(pg) is None, ([(x['rid'], x.get('off')) for x in rows], M4.rids.get('d|C1|' + dk), bar(pg)))
        n0 = len(M4.puts)
        confirm_btn(pg)
        pg.wait_for_timeout(1800)
        rows = [x for pp in M4.puts[n0:] for x in pp['body'].get('p_rows', [])]
        ck('그 뒤 «2 적립 확정» → 5명 다시 올라감 · «5/5 ✓»', len([x for x in rows if not x.get('off')]) == 5 and (bar(pg) or {}).get('t') == '히즈클래스 5/5 ✓', (len(rows), bar(pg)))
        # 다른 PC(서버만 앎)에서 올린 날을 이 PC 가 «올릴 날 아님»으로 저장 → 물어 본 뒤 내림
        M4.rids['d|C2|' + dk] = ['s21', 's22', 's23', 's24']
        pg.evaluate("(t)=>{ const L=window.__L; const d=JSON.parse(JSON.stringify(L.state.data)); d.records.forEach((r)=>{ if(r.classId==='C2'&&r.date===t) r.mileageConfirmed=false; }); L.setState({data:d}); }", td)
        pg.wait_for_timeout(300)
        go_bulk(pg, 'C2', td)
        s0, n0 = len(M4.states), len(M4.puts)
        save_btn(pg)
        pg.wait_for_timeout(2200)
        rows = [x for pp in M4.puts[n0:] for x in pp['body'].get('p_rows', [])]
        ck('모르는 반 · 날이 «올릴 날 아님» → 서버에 물음 · 답이 와도 바로 내리지 않음(동기화 한 번 기다림 · 3판)', len(M4.states) > s0 and not [x for x in rows if x.get('off')]
           and sorted(M4.rids.get('d|C2|' + dk) or []) == ['s21', 's22', 's23', 's24'], (len(M4.states) - s0, [(x['rid'], x.get('off')) for x in rows]))
        save_btn(pg)   # 기다리는 동안 다시 «1 저장» 해도 내리지 않음
        pg.wait_for_timeout(1500)
        rows = [x for pp in M4.puts[n0:] for x in pp['body'].get('p_rows', [])]
        ck('기다리는 동안 다시 «1 저장» → 그래도 내리지 않음', not [x for x in rows if x.get('off')], [(x['rid'], x.get('off')) for x in rows])
        pg.wait_for_timeout(24500)
        rows = [x for pp in M4.puts[n0:] for x in pp['body'].get('p_rows', [])]
        ck('25초 뒤에도 그 PC 자료가 «올릴 날 아님»이면 내림(off 4)', sorted(x['rid'] for x in rows if x.get('off')) == ['s21', 's22', 's23', 's24'] and not M4.rids.get('d|C2|' + dk),
           [(x['rid'], x.get('off')) for x in rows])

        # (다) 채점 창: 1문항만 넣고 멈춰도 안 올라감 → 창을 닫으면 올라감
        pg.evaluate("()=>window.__L.setState({view:'exams', activeClassId:'C1', examStudentId:'s3', capPreviewType:null})")
        pg.wait_for_timeout(800)
        pg.evaluate("()=>window.__L.newExamSetAction(null, true)")
        pg.wait_for_timeout(800)
        pg.evaluate("()=>window.__L.setState({examGradeStudentId:'s3'})")
        pg.wait_for_timeout(500)
        n0 = len(M4.puts)
        pg.evaluate("()=>window.__L.setExamAnswer(1, 3)")
        pg.wait_for_timeout(3800)
        made = pg.evaluate("()=>(window.__L.state.data.exams||[]).filter((e)=>e.studentId==='s3').length")
        ck('채점 창에서 45문항 중 1문항만 넣고 3.8초 → 시험 기록은 생겼지만 올리기 0', made >= 1 and len(M4.puts) == n0 and pg.evaluate("()=>!!window.__L.state.examGradeOpen"), (made, len(M4.puts) - n0))
        pg.evaluate("()=>window.__L.setExamAnswer(2, 4)")
        pg.wait_for_timeout(400)
        pg.evaluate("()=>window.__L.closeExamGrade()")
        pg.wait_for_timeout(1500)
        rows = [x for pp in M4.puts[n0:] for x in pp['body'].get('p_rows', [])]
        ck('채점 창을 닫으면 한 번에 올라감(그 학생 x 한 줄)', len(M4.puts) == n0 + 1 and [x['rid'] for x in rows] == ['s3'] and rows[0].get('kind') == 'x', [(x['rid'], x.get('kind')) for x in rows])

        # (라) 창을 닫을 때(pagehide): 표시된 일간 · 성적을 바로 밀린 줄에 — 다음 세션이 보냄
        M4.mode = 'hang'
        go_bulk(pg, 'C1', td)
        pg.evaluate("()=>{ window.__L.setBulk('s1','comment','닫기 직전 한마디'); }")
        pg.wait_for_timeout(300)
        save_btn(pg)
        pg.evaluate("()=>{ window.__L._setExNote('ex-a3', '닫기 직전 성적 한마디'); window.dispatchEvent(new PageTransitionEvent('pagehide', {persisted:false})); }")
        pg.wait_for_timeout(300)
        q = pg.evaluate(QROWS)
        qd = next((x for x in q if x.get('kind') == 'd' and x.get('rid') == 's1'), {})
        qx = next((x for x in q if x.get('kind') == 'x' and x.get('rid') == 's1'), {})
        ck('pagehide → 0.3초·2.5초 기다리지 않고 일간 · 성적 줄이 저장소 밀린 줄에', (qd.get('body') or {}).get('comment') == '닫기 직전 한마디' and ((qx.get('body') or {}).get('exNote') or {}).get('cardText') == '닫기 직전 성적 한마디',
           ((qd.get('body') or {}).get('comment'), ((qx.get('body') or {}).get('exNote') or {}).get('cardText'), len(q)))
        # 채점 창이 열린 채 pagehide → 덜 채점한 성적은 밀린 줄에 넣지 않음(리더 12-08)
        pg.evaluate("()=>window.__L.setState({view:'exams', activeClassId:'C1', examStudentId:'s4', capPreviewType:null})")
        pg.wait_for_timeout(600)
        pg.evaluate("()=>window.__L.newExamSetAction(null, true)")
        pg.wait_for_timeout(800)
        pg.evaluate("()=>window.__L.setState({examGradeStudentId:'s4'})")
        pg.wait_for_timeout(500)
        pg.evaluate("()=>{ window.__L.setExamAnswer(1, 3); }")
        pg.wait_for_timeout(300)
        pg.evaluate("()=>window.dispatchEvent(new PageTransitionEvent('pagehide', {persisted:false}))")
        pg.wait_for_timeout(300)
        q = pg.evaluate(QROWS)
        ck('채점 창이 열린 채 pagehide → 그 학생 성적 줄은 밀린 줄에 없음(덜 채점한 점수 안 올림)', pg.evaluate("()=>!!window.__L.state.examGradeOpen")
           and not any(x.get('kind') == 'x' and x.get('rid') == 's4' for x in q) and pg.evaluate("()=>!!(window.__L._jrWant||{})['x|||g']"),
           [(x.get('kind'), x.get('rid')) for x in q])
        pg.evaluate("()=>window.__L.closeExamGrade()")
        pg.wait_for_timeout(600)
        go_bulk(pg, 'C1', td)   # 뒤 시험은 일간 화면에서
        M4.mode = 'ok'
        pg2 = ctx.new_page()
        pg2.goto('http://127.0.0.1:%d/index.html' % port, wait_until='networkidle')
        pg2.wait_for_timeout(2000)
        n0 = len(M4.puts)
        pg2.evaluate("()=>window.__hisJr.put([])")   # 로그인 5초 뒤 _jrBoot 와 같은 길(_jrSend(null))
        pg2.wait_for_timeout(1500)
        rows = [x for pp in M4.puts[n0:] for x in pp['body'].get('p_rows', [])]
        ck('다음 세션(새 창)이 저장소의 밀린 줄을 읽어 보냄 · 비움', any(x.get('kind') == 'd' and x.get('rid') == 's1' for x in rows) and any(x.get('kind') == 'x' for x in rows)
           and pg2.evaluate("()=>JSON.parse(localStorage.getItem('his-jr1-q')||'[]').length") == 0, [(x['kind'], x['rid']) for x in rows])
        pg2.close()

        # (마) 저장소 쓰기 실패해도 이 세션 보내기는 그대로
        pg.evaluate("()=>{ window.__jrSet=Storage.prototype.setItem; Storage.prototype.setItem=function(k,v){ if(k==='his-jr1-q') throw new Error('QuotaExceededError (mock)'); return window.__jrSet.apply(this, arguments); }; }")
        pg.wait_for_timeout(32000)   # (라)의 멈춘 요청이 30초 시간 제한으로 풀릴 때까지
        n0 = len(M4.puts)
        pg.evaluate("()=>{ window.__L.setBulk('s2','comment','저장소가 가득'); }")
        pg.wait_for_timeout(300)
        save_btn(pg)
        for _ in range(50):   # PC 가 바쁘면 늦게 나감 — 15초까지 기다림
            pg.wait_for_timeout(300)
            rows = [x for pp in M4.puts[n0:] for x in pp['body'].get('p_rows', [])]
            if any(x['rid'] == 's2' for x in rows):
                break
        st = pg.evaluate("()=>window.__L.state.status")
        pg.wait_for_timeout(600)
        pg.evaluate("()=>{ Storage.prototype.setItem=window.__jrSet; }")
        ck('밀린 줄 저장소 쓰기가 실패해도 바로 올라감 · 저장 토스트 그대로 (+ 멈춘 요청은 30초 뒤 풀려 뒤를 막지 않음)', any(x['rid'] == 's2' and (x.get('body') or {}).get('comment') == '저장소가 가득' for x in rows) and st.startswith('✓ 저장 완료'), (len(rows), st))

        # (바) 400 · {ok:false,err:'fail'} 줄은 한 줄씩 나눠 그 줄만 버림
        for mode, lab in [('p400', 'HTTP 400'), ('pfail', "{ok:false, err:'fail'}")]:
            M4.mode = mode
            M4.poison = {'s2'}
            n0 = len(M4.puts)
            pg.evaluate("(m)=>{ window.__L.setBulk('s2','comment','독 줄 '+m); window.__L.setBulk('s3','comment','멀쩡한 줄 '+m); }", mode)
            pg.wait_for_timeout(300)
            save_btn(pg)
            for _ in range(50):   # 넷이 다 나가고 밀린 줄이 빌 때까지(15초 한도)
                pg.wait_for_timeout(300)
                okrows = [x for pp in M4.puts[n0:] if not any(y.get('rid') == 's2' for y in pp['body'].get('p_rows', [])) for x in pp['body'].get('p_rows', [])]
                if len(okrows) >= 4 and qlen(pg) == 0:
                    break
            pg.wait_for_timeout(600)
            okrows = [x for pp in M4.puts[n0:] if not any(y.get('rid') == 's2' for y in pp['body'].get('p_rows', [])) for x in pp['body'].get('p_rows', [])]
            ck('%s 줄: 한 줄씩 다시 보내 나머지 4줄은 올라감 · 그 줄만 버림 · 밀린 줄 0' % lab, sorted(x['rid'] for x in okrows) == ['s1', 's3', 's4', 's5'] and qlen(pg) == 0,
               (sorted(x['rid'] for x in okrows), qlen(pg), len(M4.puts) - n0))
        M4.mode = 'ok'
        M4.poison = set()

        # (사) 횟수만으로는 버리지 않음(3판) — 6시간 안 된 줄은 6번 넘게 실패해도 남고, 남은 줄이 모두 6번 넘으면 30분마다 · 저장소 사본은 40줄 · 48,000자 안
        M4.mode = '500'
        pg.evaluate("()=>window.__hisJr.put([{kind:'d',cls:'C1',cn:'가상 A반',dk:'2026-01-07',rid:'s1',nm:'김하늘',nk:'',body:{date:'2026.01.07'}}])")
        pg.wait_for_timeout(500)
        tries = []
        for i in range(7):
            if i == 6:
                pg.evaluate("()=>{ window.__stW=[]; window.__stO=window.setTimeout; window.setTimeout=function(f,ms){ if(ms>=20000) window.__stW.push(ms); return window.__stO.apply(this, arguments); }; }")
            pg.evaluate("()=>window.__hisJr.put([])")
            pg.wait_for_timeout(500)
            tries.append(qlen(pg))
        waits = pg.evaluate("()=>{ window.setTimeout=window.__stO; return window.__stW; }")
        nn = pg.evaluate("()=>{ const q=JSON.parse(localStorage.getItem('his-jr1-q')||'[]'); return q.length ? (q[0]._n||0) : -1; }")
        ck('5xx 가 그 줄을 실제로 보낸 8번 모두 실패해도(n≥6) 6시간 안 된 줄은 버리지 않음 · 다음 시도는 30분 뒤', all(t == 1 for t in tries) and nn >= 7 and 1800000 in waits and 20000 not in waits,
           (tries, nn, waits))
        M4.mode = 'ok'
        n0 = len(M4.puts)
        pg.evaluate("()=>window.__hisJr.put([])")
        pg.wait_for_timeout(900)
        ck('서버가 돌아오면 그 줄이 올라감 · 밀린 줄 0', any(x.get('dk') == '2026-01-07' for pp in M4.puts[n0:] for x in pp['body'].get('p_rows', [])) and qlen(pg) == 0, qlen(pg))
        M4.mode = 'abort'
        pg.evaluate("""()=>{ const rows=[]; for(let i=0;i<60;i++) rows.push({kind:'d',cls:'C1',cn:'가상 A반',dk:'2026-02-'+String(1+(i%28)).padStart(2,'0'),rid:'s'+(100+i),nm:'가짜'+i,nk:'',body:{date:'2026.02.01',comment:'가'.repeat(1800)}}); return window.__hisJr.put(rows); }""")
        pg.wait_for_timeout(800)
        sz = pg.evaluate("()=>{ const s=localStorage.getItem('his-jr1-q')||''; return [JSON.parse(s||'[]').length, s.length]; }")
        ck('밀린 줄 저장소 사본 ≤ 40줄 · ≤ 48,000자(저장 공간 계기 1%p 안)', sz[0] <= 40 and sz[1] <= 48000 and sz[0] > 0, sz)
        M4.mode = 'ok'
        n0 = len(M4.puts)
        pg.evaluate("()=>window.__hisJr.put([])")
        pg.wait_for_timeout(1500)
        nrow = sum(len(pp['body'].get('p_rows', [])) for pp in M4.puts[n0:])
        ck('사본에 못 들어간 줄도 이 세션에서는 메모리로 다 나감(60줄)', nrow == 60 and qlen(pg) == 0, (nrow, qlen(pg)))
        errs = [e for e in pg._errs]
        cons = [c for c in pg._cons if 'Failed to load resource' not in c and 'net::ERR' not in c]
        ck('2판 시험 동안 자바스크립트 오류 0 · 콘솔 오류 0', not errs and not cons, (errs[:2], cons[:2]))
        ctx.close()

        # ── 3판: 503 동안 C1 확정(5줄 밀림) → C2 «1 저장» 여섯 번 → 서버가 돌아오면 C1 도 올라감(검수자 시나리오) ──
        M5 = Mock()
        ctx, pg, info = open_app(br, port, M5)
        M5.mode = '500'
        go_bulk(pg, 'C1', td)
        confirm_btn(pg)
        pg.wait_for_timeout(1800)
        q1 = [x.get('rid') for x in pg.evaluate(QROWS) if x.get('cls') == 'C1' and x.get('kind') == 'd']
        go_bulk(pg, 'C2', td)
        for i in range(6):
            pg.evaluate("(i)=>{ window.__L.setBulk('s21','comment','다른 반 저장 '+i); }", i)
            pg.wait_for_timeout(250)
            save_btn(pg)
            pg.wait_for_timeout(1300)
        q2 = pg.evaluate(QROWS)
        c1 = [x for x in q2 if x.get('cls') == 'C1' and x.get('kind') == 'd']
        ck('503 동안 C1 확정 5줄 밀림 → C2 «1 저장» 여섯 번(C1 줄도 같이 실려 6번 넘게 실패) → C1 5줄이 밀린 줄에 남음', sorted(q1) == ['s1', 's2', 's3', 's4', 's5'] and len(c1) == 5
           and min(int(x.get('_n') or 0) for x in c1) >= 6, (sorted(q1), [(x.get('rid'), x.get('_n')) for x in c1]))
        M5.mode = 'ok'
        pg.evaluate("()=>{ window.__L.setBulk('s21','comment','서버가 돌아온 뒤'); }")
        pg.wait_for_timeout(250)
        save_btn(pg)
        pg.wait_for_timeout(1800)
        ck('서버가 돌아온 뒤 «1 저장» → C1 다섯 줄도 올라감 · 밀린 줄 0', sorted(M5.rids.get('d|C1|' + dk) or []) == ['s1', 's2', 's3', 's4', 's5'] and qlen(pg) == 0,
           (M5.rids.get('d|C1|' + dk), qlen(pg)))
        go_bulk(pg, 'C1', td)
        ck('C1 막대 «히즈클래스 5/5 ✓»', (bar(pg) or {}).get('t') == '히즈클래스 5/5 ✓', bar(pg))
        ctx.close()

        # ── 3판: 낡은 PC — PC-A 확정 → PC-B(확정 전 자료)가 «1 저장» → 서버 줄을 내리지 않음 ──
        M6 = Mock()
        ctxA, pgA, _ = open_app(br, port, M6)
        go_bulk(pgA, 'C1', td)
        confirm_btn(pgA)
        pgA.wait_for_timeout(1800)
        upA = sorted(M6.rids.get('d|C1|' + dk) or [])
        ctxB, pgB, _ = open_app(br, port, M6)
        go_bulk(pgB, 'C1', td)
        s0, n0 = len(M6.states), len(M6.puts)
        pgB.evaluate("()=>{ window.__L.setBulk('s1','comment','PC-B 한마디'); }")
        pgB.wait_for_timeout(300)
        save_btn(pgB)
        pgB.wait_for_timeout(2500)
        offs = [x for pp in M6.puts[n0:] for x in pp['body'].get('p_rows', []) if x.get('off')]
        ck('PC-A 확정(5줄 올라감) → 낡은 PC-B «1 저장» → 서버에 물음 · 바로 내리지 않음', upA == ['s1', 's2', 's3', 's4', 's5'] and len(M6.states) > s0 and not offs,
           (upA, len(M6.states) - s0, len(offs)))
        pgB.evaluate("(t)=>{ const L=window.__L; const d=JSON.parse(JSON.stringify(L.state.data)); d.records.forEach((r)=>{ if(r.classId==='C1'&&r.date===t) r.mileageConfirmed=true; }); L.setState({data:d}); }", td)   # 동기화로 PC-A 의 확정이 들어옴
        pgB.wait_for_timeout(26000)
        rows = [x for pp in M6.puts[n0:] for x in pp['body'].get('p_rows', [])]
        b1 = next((x for x in rows if x.get('rid') == 's1' and not x.get('off')), {})
        ck('그 사이 동기화로 확정이 들어옴 → 내리지 않고 PC-B 값으로 올림 · 서버 5줄 그대로', not [x for x in rows if x.get('off')] and sorted(M6.rids.get('d|C1|' + dk) or []) == ['s1', 's2', 's3', 's4', 's5']
           and (b1.get('body') or {}).get('comment') == 'PC-B 한마디', ([(x['rid'], x.get('off')) for x in rows], M6.rids.get('d|C1|' + dk)))
        errs = pgA._errs + pgB._errs
        ck('3판 새 시험 동안 자바스크립트 오류 0', not errs, errs[:2])
        ctxA.close()
        ctxB.close()

        # ── 바탕 흠(JN1-R): 같은 날 다시 «1 저장» 직후 색인이 새 기록을 줌 — 단추 · 올라가는 값 ──
        M7 = Mock()
        ctx, pg, info = open_app(br, port, M7)
        go_bulk(pg, 'C1', td)
        BTN = "()=>{ const b=[...document.querySelectorAll('button')].find((x)=>/적립 확정|적립됨/.test(x.innerText||'') && x.getClientRects().length); return b ? b.innerText.replace(/\\s+/g,' ').trim() : null; }"
        pg.evaluate("()=>{ ['s1','s2','s3'].forEach((s)=>window.__L.setBulk(s,'attendance','결석')); }")
        pg.wait_for_timeout(400)
        save_btn(pg)
        pg.wait_for_timeout(1800)
        pg.evaluate("()=>{ window.__L.setBulk('s1','attendance','출석'); window.__L.setBulk('s2','attendance','출석'); }")
        pg.wait_for_timeout(400)
        save_btn(pg)
        pg.wait_for_timeout(1800)
        bt = pg.evaluate(BTN)
        ix = pg.evaluate("(t)=>{ const L=window.__L; return L._recsCD(L.state.data,'C1',t).filter((r)=>r.studentId==='s1'||r.studentId==='s2').map((r)=>r.attendance); }", td)
        ck('전원 결석 저장 → 두 명 출석으로 고쳐 저장 → 단추가 «적립 확정»(옛 «적립됨 ✓» 아님) · 색인이 새 출결', bool(bt) and '적립 확정' in bt and '적립됨' not in bt and ix == ['출석', '출석'], (bt, ix))
        confirm_btn(pg)
        pg.wait_for_timeout(1800)
        pg.evaluate("()=>{ const L=window.__L; L.setBulk('s1','gS','3'); L.setBulk('s1','homework','미완료'); L.setBulk('s1','comment','고친 한마디'); L.setBulk('s2','attendance','결석'); }")
        pg.wait_for_timeout(500)
        n0 = len(M7.puts)
        save_btn(pg)
        pg.wait_for_timeout(1800)
        up = {x.get('rid'): (x.get('body') or {}) for pp in M7.puts[n0:] for x in pp['body'].get('p_rows', [])}
        fresh = pg.evaluate("""()=>new Promise((res)=>{ const L=window.__L; L.setState({data:window.__hisCloneData(L.state.data)}, ()=>{ setTimeout(()=>{ const o={}; (L._jrD.list||[]).forEach((c)=>{ o[c.studentId]=L._jrPickD(c); }); res(o); }, 600); }); })""")
        diff = {}
        for sid in ('s1', 's2', 's3'):
            a1, b1 = up.get(sid) or {}, fresh.get(sid) or {}
            d1 = [k for k in sorted(set(a1) | set(b1)) if json.dumps(a1.get(k), ensure_ascii=False, sort_keys=True) != json.dumps(b1.get(k), ensure_ascii=False, sort_keys=True)]
            if d1 or not a1:
                diff[sid] = d1 or ['(안 올라감)']
        ck('확정된 날을 고쳐 다시 «1 저장» → 올라간 값이 새로 계산한 값과 칸마다 같음(마일리지 합 · 연속 출석 · 회차 포함)', not diff, diff)
        ck('바탕 흠 시험 동안 자바스크립트 오류 0', not pg._errs, pg._errs[:2])
        ctx.close()

        # ── 9. 서버에 함수가 없음(404) ──
        M2 = Mock()
        M2.mode = '404'
        ctx, pg, info = open_app(br, port, M2)
        go_bulk(pg, 'C1', td)
        confirm_btn(pg)
        pg.wait_for_timeout(1800)
        n1 = len(M2.puts)
        pg.evaluate("()=>{ window.__L.setBulk('s1','comment','404 뒤'); }")
        pg.wait_for_timeout(300)
        save_btn(pg)
        pg.wait_for_timeout(1800)
        go_bulk(pg, 'C2', td)
        st = pg.evaluate("()=>window.__L.state.status")
        ck('404(PGRST202): 첫 부름 한 번 뒤로 부름 0 · 서버에 묻지도 않음', n1 == 1 and len(M2.puts) == 1 and len(M2.states) == 0, (n1, len(M2.puts), len(M2.states)))
        go_bulk(pg, 'C1', td)
        ck('404: 상태 글 없음 · 밀린 줄은 남김(다음 세션에)', bar(pg) is None and qlen(pg) >= 5, (bar(pg), qlen(pg)))
        q0 = qlen(pg)
        pg.evaluate("()=>window.__hisJr.put([{kind:'d',cls:'C1',cn:'가상 A반',dk:'2026-01-03',rid:'s1',nm:'김하늘',nk:'',body:{date:'2026.01.03'}}])")
        pg.wait_for_timeout(400)
        ck('404(gone) 동안은 새 줄을 쌓지 않음', qlen(pg) == q0 and len(M2.puts) == 1, (q0, qlen(pg), len(M2.puts)))
        cons = [c for c in pg._cons if 'Failed to load resource' not in c and 'net::ERR' not in c]
        ck('404: 자바스크립트 오류 0 · 콘솔 오류 0(망 404 한 줄 빼고)', not pg._errs and not cons, (pg._errs[:2], cons[:2]))
        mine = bar_html(pg)
        ctx.close()
        if BASE:
            M3 = Mock()
            M3.mode = '404'
            ctx, pg, info = open_app(br, port, M3, 'index.base.html')
            go_bulk(pg, 'C1', td)
            confirm_btn(pg)
            pg.wait_for_timeout(1800)
            go_bulk(pg, 'C2', td)
            go_bulk(pg, 'C1', td)
            base = bar_html(pg)
            ck('404: 일간 막대(.bulk-actions) DOM 이 바탕(5109569)과 같음', base and base == mine, '%d / %d 글자' % (len(base), len(mine)))
            ctx.close()
        br.close()
    srv.shutdown()
    print('-' * 62)
    print('  body 가장 큰 크기(바이트): ' + ' · '.join('%s %d' % (k, v) for k, v in sizes.items()))
    nf = sum(1 for _, ok in res if not ok)
    print('  %d항목 · 통과 %d · 실패 %d' % (len(res), len(res) - nf, nf))
    return 1 if nf else 0


if __name__ == '__main__':
    sys.exit(run())
