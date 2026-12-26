# -*- coding: utf-8 -*-
"""
히즈북스 일간일지 «이전 과제 확인» 검사 (his-homework)
--------------------------------------------------------
과제 확인은 학부모 카드에 «○ △ ✕» 로 그대로 나갑니다.
안 해온 과제가 «완료»로 나가거나, 선생님이 매긴 표시가 사라지면 바로 신뢰를 잃습니다.
이 검사는 index.html 의 실제 코드로 그 두 가지를 확인합니다.
v33.274 부터는 «지난 과제 다시 확인»도 봅니다 — 지난 시간에 «미완»·«일부»로 매긴 과제가
다음 수업 카드에 다시 뜨는지, 확인하면 사라지는지, 결석은 건너뛰는지, 점수는 그대로인지.

    py _check/his-homework.py

하나라도 실패하면 배포하지 마세요.
"""
import io, os, sys, threading, functools, http.server, socketserver

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

try:
    from playwright.sync_api import sync_playwright
except Exception:
    raise SystemExit('playwright 가 필요합니다:  py -m pip install playwright')


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


FIBER = '''() => { const seen=new Set();
  const walk=(n,d)=>{ if(!n||d>500||seen.has(n))return null; seen.add(n);
    const s=n.stateNode; if(s&&s.constructor&&s.constructor.name==="StreamableComponent"&&s.logic&&s.logic.state&&s.logic.state.data)return s.logic;
    return walk(n.child,d+1)||walk(n.sibling,d+1); };
  for(const el of document.querySelectorAll("*")){ const k=Object.keys(el).find(x=>x.startsWith("__reactFiber")); if(!k)continue;
    let f=el[k]; while(f.return)f=f.return; const L=walk(f,0); if(L){window.__L=L;return true;} } return false; }'''

# 직전 회차 과제 3줄. «단어 50개 암기»는 시험으로 확인하는 항목이라 걸러져야 한다.
NL2 = chr(92) + 'n'
PREP = ('1. 오답노트 정리' + NL2 + '2. 교재 p.88~91 문제 풀기' + NL2
        + '3. 주요구문 필기 정리' + NL2 + '4. Unit 12 단어 50개 암기')

SEED = ("""()=>{const L=window.__L;
  const d=JSON.parse(JSON.stringify(L.state.data)); d.staff={};
  d.classes=[{id:'C1',name:'고2 A반',owner:'관리자',schedule:{days:[],times:{}},students:[
    {id:'s1',name:'김민준',registeredAt:'2025.03.02',school:'한울고',intake:{birth:'2009-03-14'}},
    {id:'s2',name:'이지혜',registeredAt:'2025.03.02',school:'한울고',intake:{birth:'2009-07-22'}},
    {id:'s3',name:'박서준',registeredAt:'2025.03.02',school:'한울고',intake:{birth:'2009-09-09'}}]}];
  d.records=[
   {id:'r1',classId:'C1',studentId:'s1',date:'2026.08.27',attendance:'출석',homework:'완료',
    gS:'70',gT:'100',lesson:'Unit 11',nextPrep:'%PREP%'},
   {id:'r2',classId:'C1',studentId:'s2',date:'2026.08.27',attendance:'출석',homework:'완료',
    gS:'70',gT:'100',lesson:'Unit 11',nextPrep:'%PREP%'},
   {id:'r3',classId:'C1',studentId:'s3',date:'2026.08.27',attendance:'출석',homework:'완료',
    gS:'70',gT:'100',lesson:'Unit 11',nextPrep:'%PREP%'}];
  d.exams=[]; d.checkins={}; d.counsels=[]; d.reports=[];
  d.examSchool={}; d.examSchoolG={}; d.suneung={};
  L.persist(d);
  try{localStorage.setItem('his-fix932','1');}catch(e){}
  return 'ok';}""").replace('%PREP%', PREP)

TXT = lambda a: [((x.get('text') or '') + ':' + (x.get('status') or '')) for x in a]

LOGIC = """()=>{const L=window.__L; const dt=L.state.bulk.date; const out={};
  const draft=(sid)=>L.loadDraft(L.state.data,'C1',sid,dt);

  // ① 기록 없는 날 — 열자마자 채워져 있어야 한다
  out.fresh = draft('s1').hwCheck || null;

  // ② 결석이면 자동으로 채우지 않는다
  const dAbs = Object.assign({}, draft('s1'), {attendance:'결석', hwCheck:undefined});
  out.absent = L._autoHwCheck(L.state.data,'C1','s1',dt,dAbs);

  // ③ 손으로 매긴 표시를 저장 → 다시 열어도 유지 → 다시 저장해도 안 덮인다
  L.setBulk('s2','attendance','출석');
  L.setBulk('s2','hwCheck',[{text:'오답노트 정리',status:'완료'},
    {text:'교재 p.88~91 문제 풀기',status:'미완'},{text:'주요구문 필기 정리',status:'일부'}]);
  return out;}"""

AFTER = """()=>{const L=window.__L; const dt=L.state.bulk.date; const out={};
  out.reopened = L.loadDraft(L.state.data,'C1','s2',dt).hwCheck || null;
  const r=(L.state.data.records||[]).find(x=>x.date===dt&&x.studentId==='s2');
  out.saved = (r&&r.hwCheck) || null;
  // v33.154: 학부모 카드(#cap-)는 미리보기·복사·전송 때만 렌더되므로 미리보기를 연 뒤 읽는다
  return new Promise((res)=>{ L.setState({ previewStudentId:'s2', previewStudentName:'' }); setTimeout(()=>{
    const e=document.getElementById('cap-s2');
    out.card = e ? { p1:(e.textContent.indexOf('오답노트 정리')>=0),
                     p2:(e.textContent.indexOf('교재 p.88~91 문제 풀기')>=0) } : null;  // 숨은 캡처 칸은 content-visibility:auto(v33.272) — innerText 대신 textContent
    L.setState({ previewStudentId:null }); res(out); }, 700); });}"""

# 항목을 다 지우고 저장한 것은 뜻으로 존중해야 한다
CLEARED = """()=>{const L=window.__L; const dt=L.state.bulk.date;
  L.setBulk('s3','attendance','출석'); L.setBulk('s3','hwCheck',[]); return 1;}"""
CLEARED2 = """()=>{const L=window.__L; const dt=L.state.bulk.date;
  const r=(L.state.data.records||[]).find(x=>x.date===dt&&x.studentId==='s3');
  return { saved:((r&&r.hwCheck)||null), reopened:(L.loadDraft(L.state.data,'C1','s3',dt).hwCheck||null) };}"""

PAIRS = """()=>{const out=[];
  document.querySelectorAll('button').forEach((b)=>{
    if(!b.offsetParent) return;
    if((b.textContent||'').trim()!=='미완') return;
    const row=b.parentElement;
    const inp=row?row.querySelector('input'):null;
    out.push((inp&&inp.placeholder==='과제 항목')?inp.value:'');
  });
  return out;}"""

# ── 지난 과제 다시 확인(v33.274) — 지난 시간에 «미완»·«일부»로 매긴 과제가 다음 수업 카드 맨 위에 다시 떠야 한다 ──
#   t1: 두 수업 전 «영작» 미완 → 지난 수업에 다시 확인했는데 또 미완(2번째) + 지난 수업 «워크북 p.34~36» 미완
#   t2: 지난 과제 다 해 옴 · t3: 지난 수업 결석(그 전 수업 «듣기 3회» 미완) · t4: 지난 수업 미완인데 오늘 결석
CARRY_SEED = """()=>{const L=window.__L; const td=L.today();
  const sh=(n)=>{ const p=td.split('.').map(Number); const t=new Date(p[0],p[1]-1,p[2]+n);
    return t.getFullYear()+'.'+String(t.getMonth()+1).padStart(2,'0')+'.'+String(t.getDate()).padStart(2,'0'); };
  const A=sh(-7), B=sh(-5), NL=String.fromCharCode(10);
  const d=JSON.parse(JSON.stringify(L.state.data));
  d.classes.push({id:'C2',name:'중3 B반',owner:'관리자',schedule:{days:[],times:{}},students:[
    {id:'t1',name:'이하은',registeredAt:'2025.03.02'},{id:'t2',name:'김민준',registeredAt:'2025.03.02'},
    {id:'t3',name:'박서연',registeredAt:'2025.03.02'},{id:'t4',name:'최지우',registeredAt:'2025.03.02'}]});
  const R=(sid,date,o)=>Object.assign({id:'q_'+sid+'_'+date,classId:'C2',studentId:sid,date:date,attendance:'출석',homework:'완료',lesson:'Unit 3'},o);
  d.records.push(
    R('t1',A,{homework:'미완료',hwCheck:[{text:'영작 10문장',status:'미완'}],nextPrep:'1. 워크북 p.34~36'+NL+'2. 본문 필기 정리'}),
    R('t1',B,{homework:'일부 완료',hwCarry:[{text:'영작 10문장',from:A,n:1,status:'미완'}],
      hwCheck:[{text:'워크북 p.34~36',status:'미완'},{text:'본문 필기 정리',status:'완료'}],nextPrep:'1. 워크북 p.37~39'}),
    R('t2',A,{homework:'미완료',hwCheck:[{text:'단어 시험 재시험',status:'미완'}]}),
    R('t2',B,{hwCheck:[{text:'워크북 p.37~39',status:'완료'}],nextPrep:'1. 워크북 p.40'}),
    R('t3',A,{homework:'미완료',hwCheck:[{text:'듣기 3회',status:'미완'}]}),
    R('t3',B,{attendance:'결석',homework:'미완료'}),
    R('t4',B,{homework:'미완료',hwCheck:[{text:'문법 노트 정리',status:'미완'}]}),
    R('t4',td,{attendance:'결석',homework:'미완료'}));
  L.setState({data:d, activeClassId:'C2'}); L.openBulk(); return {A:A, B:B};}"""

CARRY_ROWS = """()=>{const L=window.__L; const dt=L.state.bulk.date; const out={};
  const rv=L.renderVals(); (rv.bulkRows||[]).forEach((r)=>{
    const dr=((L.state.bulk.rows||{})[r.id+'|'+dt]) || L.loadDraft(L.state.data,'C2',r.id,dt);
    const c=((dr.attendance||'')==='결석') ? [] : (dr.hwCarry||[]);
    out[r.id]={ carry:c.map(x=>({text:x.text, status:(x.status||''), n:x.n})),
      tags:(r.hwCarryItems||[]).map(x=>x.tag), homework:r.homework, mile:r.mileDelta,
      dom:document.querySelectorAll('[data-hwc-row="'+r.id+'"]').length }; });
  return out;}"""

CARRY_CARD = """()=>{const L=window.__L; const rep=(L.renderVals().classReport||[]).filter(Boolean).find(x=>x.studentId==='t1');
  const td=L.today(); const r=(L.state.data.records||[]).find(x=>x.classId==='C2'&&x.studentId==='t1'&&x.date===td);
  return { card:(rep?rep.hwCheckList.map(x=>x.text):null), late:(rep?(rep.hwLateList||[]).map(x=>x.text):null),
    saved:((r&&r.hwCarry)||[]).map(x=>x.text+':'+x.status), status:L.state.status };}"""

# v33.275: 학부모 카드(#cap-)에 «늦게 완료» 줄이 실제로 그려지는지 — 미리보기를 연 뒤 읽는다
CARRY_CAPTXT = """()=>new Promise((res)=>{ const L=window.__L; L.setState({ previewStudentId:'t1', previewStudentName:'' });
  setTimeout(()=>{ const e=document.getElementById('cap-t1'); const tx=e ? e.textContent : '';
    L.setState({ previewStudentId:null }); res({ late:(tx.indexOf('워크북 p.34~36 · 늦게 완료')>=0), miss:(tx.indexOf('영작 10문장')>=0), has:!!e }); }, 800); })"""

CARRY_NEXT = """()=>{const L=window.__L; const p=L.today().split('.').map(Number); const t=new Date(p[0],p[1]-1,p[2]+2);
  const D2=t.getFullYear()+'.'+String(t.getMonth()+1).padStart(2,'0')+'.'+String(t.getDate()).padStart(2,'0');
  L.setState({bulk:Object.assign({}, L.state.bulk, {date:D2, rows:{}, skip:{}})}); return D2;}"""

CARRY_APPLY = """()=>{const L=window.__L; L.setState({bulk:Object.assign({}, L.state.bulk, {date:L.today(), rows:{}, skip:{}})});
  return 1;}"""
CARRY_APPLY2 = """()=>{const L=window.__L; L.applyBulkRowToAll('t1'); return 1;}"""
CARRY_APPLY3 = """()=>{const L=window.__L; const k=(s)=>s+'|'+L.state.bulk.date; const r=L.state.bulk.rows||{};
  return { t2:((r[k('t2')]||{}).hwCarry||null), t3:((r[k('t3')]||{}).hwCarry||[]).map(x=>x.text) };}"""

CARRY_PAST = """(B)=>{const L=window.__L; const a=L.loadDraft(L.state.data,'C2','t2',B), b=L.loadDraft(L.state.data,'C2','t1',B);
  return { t2:(a.hwCarry===undefined), t1:(b.hwCarry||[]).map(x=>x.text+':'+x.status) };}"""

# v33.347: 과제가 없던 날(바로 앞 수업의 «다음 수업 과제»가 빈 칸)은 새 일지의 과제가 «없음» — 장학마일리지 과제 몫 0
#   이미 저장된 기록(과제 «완료»)의 마일리지는 그대로여야 한다
NOHW = """()=>{const L=window.__L; const td=L.today();
  const p=td.split('.').map(Number); const t=new Date(p[0],p[1]-1,p[2]-3);
  const P=t.getFullYear()+'.'+String(t.getMonth()+1).padStart(2,'0')+'.'+String(t.getDate()).padStart(2,'0');
  const d=JSON.parse(JSON.stringify(L.state.data));
  d.classes.push({id:'C3',name:'고1 C반',owner:'관리자',schedule:{days:[],times:{}},students:[
    {id:'u1',name:'정다온',registeredAt:'2025.03.02'},{id:'u2',name:'한서윤',registeredAt:'2025.03.02'}]});
  d.records.push({id:'n_u1',classId:'C3',studentId:'u1',date:P,attendance:'출석',homework:'완료',lesson:'Unit 1',nextPrep:''},
    {id:'n_u2',classId:'C3',studentId:'u2',date:P,attendance:'출석',homework:'완료',lesson:'Unit 1',nextPrep:'1. 워크북 p.10'});
  const a=L.loadDraft(d,'C3','u1',td), b=L.loadDraft(d,'C3','u2',td);
  const ma=L.mileageDetail(Object.assign({},a,{attendance:'출석'})), mb=L.mileageDetail(Object.assign({},b,{attendance:'출석'}));
  const old=L.mileageDetail(d.records.find(x=>x.id==='n_u1'));
  return { a:a.homework, b:b.homework, aT:(a.hwCheck||[]).length, ma:ma.delta, mb:mb.delta, old:old.delta };}"""


def main():
    socketserver.TCPServer.allow_reuse_address = True
    srv = None
    for cand in [9394, 0]:
        try:
            srv = socketserver.TCPServer(('127.0.0.1', cand), functools.partial(Quiet, directory=ROOT))
            break
        except OSError:
            srv = None
    if srv is None:
        print('  검사용 서버를 열 수 없습니다')
        return 1
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()

    print('=' * 62)
    print(' 히즈북스 일간일지 «이전 과제 확인» 검사')
    print('=' * 62)
    fails = []
    total = [0]

    def ck(name, ok, extra=''):
        total[0] += 1
        print(('  OK  ' if ok else '  실패 ') + name + (('   ' + extra) if (extra and not ok) else ''))
        if not ok:
            fails.append(name)

    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={'width': 1500, 'height': 1300})
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:120]))
        pg.goto('http://127.0.0.1:%d/index.html' % port, wait_until='networkidle')
        pg.wait_for_timeout(3200)
        for _ in range(12):
            if pg.evaluate(FIBER):
                break
            pg.wait_for_timeout(700)
        pg.evaluate(SEED)
        pg.wait_for_timeout(1400)

        # 앱이 저장된 데이터로 스스로 부팅하게 (실사용과 같은 경로)
        pg.reload(wait_until='networkidle')
        pg.wait_for_timeout(3600)
        pg.evaluate("()=>{const g=document.getElementById('cloud-gate'); if(g)g.remove(); return 1;}")
        pg.wait_for_timeout(900)
        for _ in range(12):
            if pg.evaluate(FIBER):
                break
            pg.wait_for_timeout(700)
        # 위 탭 «학생일지»(예전 이름 «일지 쓰기» · «학생 일지») — 홈 반 카드에도 같은 글자의 알약이 있어 위 탭(nav)에서만 찾는다
        pg.evaluate("""()=>{const els=[...document.querySelectorAll('nav button')]
          .filter(x=>x.offsetParent && ['학생일지','일지 쓰기','학생 일지'].indexOf((x.textContent||'').trim())>=0);
          if(els.length) els[els.length-1].click(); return 1;}""")
        pg.wait_for_timeout(2200)

        # ── 화면 ──
        vals = pg.evaluate("""()=>[...document.querySelectorAll('input')]
          .filter(x=>x.offsetParent && x.placeholder==='과제 항목').map(x=>x.value)""")
        ck('열자마자 과제 항목이 화면에 채워져 있음 (버튼 안 눌러도)',
           len(vals) >= 3 and '오답노트 정리' in vals, str(vals[:4]))
        ck('시험으로 확인하는 항목(단어 암기)은 빠짐',
           not any('암기' in x for x in vals), str(vals))

        pairs = pg.evaluate(PAIRS)
        item_pairs = [x for x in pairs if x]
        ck('«미완» 버튼마다 자기 항목이 붙어 있음', len(item_pairs) >= 3, str(pairs))

        # 첫 학생 첫 항목만 미완으로
        pg.evaluate("""()=>{const bs=[...document.querySelectorAll('button')]
          .filter(x=>{ if(!x.offsetParent) return false;
            if((x.textContent||'').trim()!=='미완') return false;
            const r=x.parentElement; const i=r?r.querySelector('input'):null;
            return !!(i && i.placeholder==='과제 항목'); });
          if(bs.length) bs[0].click(); return 1;}""")
        pg.wait_for_timeout(1200)
        st = pg.evaluate("""()=>{const L=window.__L; const dt=L.state.bulk.date; const o={};
          ['s1','s2'].forEach(s=>{ const r=(L.state.bulk.rows||{})[s+'|'+dt];
            o[s]= (r&&r.hwCheck) ? r.hwCheck.map(x=>(x.text||'?')+':'+x.status) : null; });
          o.hw = (((L.state.bulk.rows||{})['s1|'+dt])||{}).homework; return o;}""")
        s1 = st['s1'] or []
        ck('버튼을 눌러도 목록이 날아가지 않음 (예전엔 한 줄로 덮였음)', len(s1) >= 3, str(s1))
        ck('누른 항목만 미완이 됨',
           len(s1) >= 3 and s1[0].endswith(':미완') and s1[1].endswith(':완료'), str(s1))
        ck('전체 과제 상태가 «일부 완료»로 따라감', st['hw'] == '일부 완료', str(st['hw']))
        ck('다른 학생에게 번지지 않음', st['s2'] is None, str(st['s2']))

        # ── 저장·재열기 ──
        r0 = pg.evaluate(LOGIC)
        pg.wait_for_timeout(900)
        fresh = r0['fresh'] or []
        ck('기록 없는 날도 직전 회차에서 자동으로 채움', len(fresh) >= 3, str(TXT(fresh)))
        ck('결석이면 자동으로 채우지 않음', r0['absent'] is None, str(r0['absent']))

        pg.evaluate("()=>{window.__L.saveBulk && window.__L.saveBulk(false); return 1;}")
        pg.wait_for_timeout(2600)
        r1 = pg.evaluate(AFTER)
        saved = TXT(r1['saved'] or [])
        reop = TXT(r1['reopened'] or [])
        ck('손으로 매긴 표시가 그대로 저장됨',
           saved == ['오답노트 정리:완료', '교재 p.88~91 문제 풀기:미완', '주요구문 필기 정리:일부'], str(saved))
        ck('다시 열어도 손으로 매긴 표시가 살아 있음 (예전엔 사라졌음)',
           reop == saved, str(reop))
        ck('학부모 카드에 과제 항목이 나옴',
           bool(r1['card']) and r1['card']['p1'] and r1['card']['p2'], str(r1['card']))

        # 다시 저장해도 안 덮이는지
        pg.evaluate("()=>{window.__L.saveBulk && window.__L.saveBulk(false); return 1;}")
        pg.wait_for_timeout(2400)
        again = TXT((pg.evaluate(AFTER))['saved'] or [])
        ck('다시 저장해도 «완료»로 덮이지 않음 (예전엔 전부 완료로 바뀌었음)',
           again == saved, str(again))

        # 다 지운 것 존중
        pg.evaluate(CLEARED)
        pg.wait_for_timeout(800)
        pg.evaluate("()=>{window.__L.saveBulk && window.__L.saveBulk(false); return 1;}")
        pg.wait_for_timeout(2400)
        r2 = pg.evaluate(CLEARED2)
        ck('항목을 다 지우고 저장하면 다시 생기지 않음',
           (r2['saved'] == [] or r2['saved'] is None) and (r2['reopened'] == [] or r2['reopened'] is None),
           str(r2))

        # ── 지난 과제 다시 확인 (v33.274) ──
        print('  -- 지난 과제 다시 확인 --')
        seed2 = pg.evaluate(CARRY_SEED)
        pg.wait_for_timeout(1600)
        c0 = pg.evaluate(CARRY_ROWS)
        t1 = c0.get('t1') or {}
        ck('지난 시간 «미완»·«일부» 과제가 다음 수업 카드 맨 위에 뜸 (두 번째인 것 먼저)',
           [x['text'] for x in t1.get('carry', [])] == ['영작 10문장', '워크북 p.34~36'] and t1.get('dom') == 2, str(t1))
        ck('처음엔 아무 버튼도 안 눌려 있음 — 저절로 «완료»가 되지 않음',
           [x['status'] for x in t1.get('carry', [])] == ['', ''], str(t1.get('carry')))
        ck('두 번째부터 빨간 «2번째» 표시', (t1.get('tags') or [''])[0] == '2번째', str(t1.get('tags')))
        ck('다 해 온 학생에겐 안 뜸', (c0.get('t2') or {}).get('carry') == [], str(c0.get('t2')))
        ck('지난 수업을 결석했으면 그 전 수업 과제를 띄움',
           [x['text'] for x in (c0.get('t3') or {}).get('carry', [])] == ['듣기 3회'], str(c0.get('t3')))
        ck('오늘 결석이면 띄우지 않음', (c0.get('t4') or {}).get('carry') == [], str(c0.get('t4')))

        # 진짜 클릭: «워크북» 완료 · «영작»(2번째) 또 미완
        rows = pg.locator('[data-hwc-row="t1"]')
        rows.nth(1).scroll_into_view_if_needed()
        rows.nth(1).locator('button', has_text='완료').click()
        pg.wait_for_timeout(600)
        rows.nth(0).locator('button', has_text='미완').click()
        pg.wait_for_timeout(600)
        c1 = pg.evaluate(CARRY_ROWS)
        u1 = c1.get('t1') or {}
        ck('지난 과제를 눌러도 과제 칩·마일리지는 그대로 (이중 감점 없음)',
           u1.get('homework') == t1.get('homework') and u1.get('mile') == t1.get('mile'), str((t1.get('homework'), t1.get('mile'), u1.get('homework'), u1.get('mile'))))
        ck('두 번째에도 미완이면 «3번째 미완 · 학부모 상담»',
           (u1.get('tags') or [''])[0] == '3번째 미완 · 학부모 상담', str(u1.get('tags')))

        pg.evaluate("()=>{window.__L.saveBulk && window.__L.saveBulk(false); return 1;}")
        pg.wait_for_timeout(2400)
        cc = pg.evaluate(CARRY_CARD)
        ck('매긴 표시가 그날 기록에 저장됨', cc['saved'] == ['영작 10문장:미완', '워크북 p.34~36:완료'], str(cc['saved']))
        ck('저장할 때 확인 안 한 지난 과제 수를 한 줄로 알림', '확인 안 한 지난 과제 1개' in (cc['status'] or ''), str(cc['status']))
        ck('학부모 카드 과제 목록은 그대로', cc['card'] == ['워크북 p.37~39'], str(cc['card']))
        ct = pg.evaluate(CARRY_CAPTXT)
        ck('학부모 카드: 오늘 해 온 지난 과제만 «… · 늦게 완료» 한 줄 (또 미완은 안 나감)',
           cc['late'] == ['워크북 p.34~36 · 늦게 완료'] and ct['has'] and ct['late'] and not ct['miss'], str((cc['late'], ct)))

        # 다음 수업
        pg.evaluate(CARRY_NEXT)
        pg.wait_for_timeout(1200)
        c2 = pg.evaluate(CARRY_ROWS)
        ck('«완료»한 지난 과제는 다음 수업에 안 뜨고, 세 번째 미완은 거기서 멈춤',
           (c2.get('t1') or {}).get('carry') == [], str(c2.get('t1')))
        ck('확인 안 한 지난 과제는 다음 수업에도 뜸',
           [x['text'] for x in (c2.get('t3') or {}).get('carry', [])] == ['듣기 3회'], str(c2.get('t3')))
        ck('오늘 결석한 학생은 그다음 수업에 뜸',
           [x['text'] for x in (c2.get('t4') or {}).get('carry', [])] == ['문법 노트 정리'], str(c2.get('t4')))

        # «반 전체에 넣기»(v33.428 전 «전체 적용») · 지난 날짜
        pg.evaluate(CARRY_APPLY)
        pg.wait_for_timeout(900)
        pg.evaluate(CARRY_APPLY2)
        pg.wait_for_timeout(700)
        ap = pg.evaluate(CARRY_APPLY3)
        ck('«반 전체에 넣기»를 눌러도 다른 학생에게 지난 과제가 옮겨 붙지 않음',
           ap['t2'] is None and ap['t3'] == ['듣기 3회'], str(ap))
        past = pg.evaluate(CARRY_PAST, seed2['B'])
        ck('이미 저장된 지난 날짜 기록엔 새로 끼워 넣지 않음',
           past['t2'] is True and past['t1'] == ['영작 10문장:미완'], str(past))

        # ── 과제가 없던 날(v33.347) ──
        print('  -- 과제가 없던 날 --')
        nh = pg.evaluate(NOHW)
        ck('바로 앞 수업에 낸 과제가 없으면 새 일지의 과제는 «없음» (장학마일리지 과제 몫 0)',
           nh['a'] == '없음' and nh['aT'] == 0 and abs(nh['ma'] - 0.2) < 1e-9, str(nh))
        ck('과제를 낸 다음 수업은 예전처럼 «완료»로 시작',
           nh['b'] == '완료' and abs(nh['mb'] - 0.6) < 1e-9, str(nh))
        ck('이미 저장된 기록의 마일리지는 그대로', abs(nh['old'] - 0.6) < 1e-9, str(nh))

        if errs:
            fails.append('JS 오류 %d건' % len(errs))
            print('  실패 JS 오류: %s' % errs[:2])
        b.close()
    srv.shutdown()

    print('-' * 62)
    if fails:
        print('  실패 %d건 — 배포 금지' % len(fails))
        return 1
    print('  %d항목 전부 통과' % total[0])
    return 0


if __name__ == '__main__':
    sys.exit(main())
