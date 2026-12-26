# -*- coding: utf-8 -*-
"""
히즈북스 동기화 전수 검사 (his-sync)
------------------------------------
이번 사고들(등록 확정 되돌아감·퇴원 예정 증발·공지 중복)의 뿌리는 전부 하나 —
«기기 간 합치기»였습니다. 이 검사는 index.html 에서 실제 병합 코드 두 벌
(mergeAppData = 올릴 때 / _absorbFresh = 받을 때)을 그대로 꺼내 실행하며,
등록·퇴원의 전체 수명주기를 다기기 시나리오로 확인합니다.

    py _check/his-sync.py

하나라도 실패하면 배포하지 마세요.
"""
import io, os, re, sys, json

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.join(os.path.dirname(HERE), 'index.html')

from playwright.sync_api import sync_playwright


def payload():
    h = open(APP, encoding='utf-8').read()
    mark = '<script type="__bundler/template">'
    j = h.find(mark) + len(mark)
    while h[j] in ' \n\r\t':
        j += 1
    v, _ = json.JSONDecoder().raw_decode(h, j)
    return v


def balanced(v, start_kw):
    i = v.find(start_kw)
    assert i >= 0, start_kw
    p = v.find('{', i + len(start_kw) - 1)
    d, q = 0, p
    while q < len(v):
        if v[q] == '{':
            d += 1
        elif v[q] == '}':
            d -= 1
            if d == 0:
                break
        q += 1
    return i, p, q


def build_js(v):
    a, _, b = balanced(v, 'function mergeAppData')
    i0 = v.find('function _hisClone')
    merge = v[i0:b + 1]
    i, p, q = balanced(v, '_absorbFresh(fresh){')
    body = v[p + 1:q]
    ex = ''                                              # 받은 뒤 시험 기록의 «앞 값»을 새로 적는 실제 함수 둘(v33.432 · §8-290)
    for nm, arg in (('_exSn', 'x'), ('_exBase', 'dd')):
        kw = '  %s(%s) {' % (nm, arg)
        if v.count(kw) == 1:
            _, p1, q1 = balanced(v, kw)
            ex += ' __T.%s=function(%s)%s;' % (nm, arg, v[p1:q1 + 1])
    absorb = ('const __T={ state:{data:null}, setState:function(f,cb){ const r=f(this.state);'
              ' if(r&&r.data) this.state.data=r.data; } };'
              ' __T._absorbFresh=function(fresh){' + body + '}; window.__T=__T;'
              + ex +
              ' window.__hisMergeAppData=mergeAppData;')  # 실제 앱처럼 받을 때 합치기 경로(examSets·S1)도 돌게 (v33.271)
    return merge + ';' + absorb


SC = """
const cls=(s)=>({classes:[{id:'C1',name:'A반',students:[JSON.parse(JSON.stringify(s))]}]});
const stu=(m)=>m.classes[0].students[0];
const pull=(cloud, local)=>{ __T.state.data=JSON.parse(JSON.stringify(local));
  __T._absorbFresh(JSON.parse(JSON.stringify(cloud))); return __T.state.data; };
const Y={id:'y1',name:'새로온나',intake:{date:'2026.07.28',classPick:'CX'}};
const mk=(ex)=>Object.assign(JSON.parse(JSON.stringify(Y)), ex);
const R=[];
const T=(name, ok)=>R.push([name, !!ok]);

// ① 확정(도장 있음) vs 옛 대기(도장 없음) — 양방향
{ const c=cls(mk({pending:true})), m=cls(mk({registeredAt:'2026.08.04',startPlan:'2026.08.04',enrT:5000}));
  T('확정이 옛 대기를 이김 (올릴 때)', !stu(mergeAppData(c,m)).pending);
  T('확정이 옛 대기를 이김 (반대 방향)', !stu(mergeAppData(m,c)).pending); }

// ② 실제 사고: 대기 사본의 상담 도장이 더 최신이어도 확정 유지
{ const c=cls(mk({pending:true,intakeT:9999})), m=cls(mk({registeredAt:'2026.08.04',startPlan:'2026.08.04',intakeT:1000,enrT:5000}));
  T('상담 도장이 더 최신인 대기 사본에도 확정 유지', !stu(mergeAppData(c,m)).pending && stu(mergeAppData(c,m)).startPlan==='2026.08.04'); }

// ③ 시작일 수정(새 도장) vs 깨진 옛 날짜
{ const c=cls(mk({registeredAt:'2026.08.29',startPlan:'2026.08.29',enrT:5000})),
        m=cls(mk({registeredAt:'2026.08.04',startPlan:'2026.08.04',enrT:7000}));
  T('시작일 수정이 옛 날짜(8/29)를 이김', stu(mergeAppData(c,m)).startPlan==='2026.08.04');
  T('반대 방향도 동일', stu(mergeAppData(m,c)).startPlan==='2026.08.04'); }

// ④ 정당한 «접수대기로 되돌리기»(더 새 도장)는 이겨야 함
{ const c=cls(mk({registeredAt:'2026.08.04',enrT:5000})), m=cls(mk({pending:true,enrT:9000}));
  T('되돌리기(새 도장)는 확정을 이김', !!stu(mergeAppData(c,m)).pending); }

// ⑤ 퇴원 예정 왕복 생존
{ const c=cls(mk({})), m=cls(mk({withdrawPlanned:{date:'2026.08.20',reason:'전학'},wdT:5000}));
  T('퇴원 예정 생존 (올릴 때)', !!stu(mergeAppData(c,m)).withdrawPlanned);
  T('퇴원 예정 생존 (반대 방향)', !!stu(mergeAppData(m,c)).withdrawPlanned); }

// ⑥ 되살리기(새 도장)가 옛 퇴원을 이김
{ const c=cls(mk({withdrawn:true,withdrawnAt:'2026.07.01',wdT:5000})), m=cls(mk({withdrawn:false,wdT:9000}));
  T('되살리기가 옛 퇴원 기록을 이김', stu(mergeAppData(c,m)).withdrawn===false);
  T('반대 방향도 동일', stu(mergeAppData(m,c)).withdrawn===false); }

// ⑦ 구버전 기기 오염: 도장까지 복사된 대기 사본(동률) — 확정 유지
{ const c=cls(mk({pending:true,enrT:5000})), m=cls(mk({registeredAt:'2026.08.04',enrT:5000}));
  T('도장 동률 오염 사본에도 확정 유지 (올릴 때)', !stu(mergeAppData(c,m)).pending);
  T('받을 때도 이 기기 상태 유지', !stu(pull(c,m)).pending); }

// ⑧ 받을 때: 옛 대기 클라우드가 확정을 못 덮음
{ const got=pull(cls(mk({pending:true})), cls(mk({registeredAt:'2026.08.04',startPlan:'2026.08.04',enrT:5000})));
  T('받을 때 확정 유지 + 시작일 보존', !stu(got).pending && stu(got).startPlan==='2026.08.04'); }

// ⑨ 받을 때: 다른 기기의 정당한 되돌리기(새 도장)는 받아들임
{ const got=pull(cls(mk({pending:true,enrT:9000})), cls(mk({registeredAt:'2026.08.04',enrT:5000})));
  T('다른 기기의 최신 되돌리기는 수용', !!stu(got).pending); }

// ⑩ 전체 왕복: A 확정 → 올림 → B 받음
{ const cloud0=cls(mk({pending:true}));
  const afterPush=mergeAppData(cloud0, cls(mk({registeredAt:'2026.08.04',startPlan:'2026.08.04',enrT:5000})));
  const b=pull(afterPush, cls(mk({pending:true})));
  T('왕복: B 기기에서도 확정으로 보임', !stu(b).pending && stu(b).startPlan==='2026.08.04'); }


// ⑪ 반 이동 유령 — 실제 새로온나 사고 재현
{ const cloud={classes:[
    {id:'CW',name:'미배정',students:[mk({pending:true})]},
    {id:'CX',name:'히즈 M2C',students:[]}]};
  const mine={classes:[
    {id:'CW',name:'미배정',students:[]},
    {id:'CX',name:'히즈 M2C',students:[mk({registeredAt:'2026.08.04',startPlan:'2026.08.04',enrT:5000})]}]};
  mine.stuClass={y1:{cid:'CX',t:5000}};
  const m=mergeAppData(JSON.parse(JSON.stringify(cloud)), JSON.parse(JSON.stringify(mine)));
  const ghost=(m.classes[0].students||[]).filter(s=>s.id==='y1');
  const real=(m.classes[1].students||[]).filter(s=>s.id==='y1');
  T('반 이동 후 옛 반에 유령이 안 남음 (올릴 때)', ghost.length===0 && real.length===1 && !real[0].pending);
  const m2=mergeAppData(JSON.parse(JSON.stringify(mine)), JSON.parse(JSON.stringify(cloud)));
  T('반대 방향도 유령 없음', (m2.classes[0].students||[]).filter(s=>s.id==='y1').length===0);
  __T.state.data=JSON.parse(JSON.stringify(mine));
  __T._absorbFresh(JSON.parse(JSON.stringify(cloud)));
  const g3=__T.state.data;
  T('받을 때도 유령 없음 + 확정 유지',
    (g3.classes[0].students||[]).filter(s=>s.id==='y1').length===0 &&
    (g3.classes[1].students||[]).filter(s=>s.id==='y1').length===1 &&
    !((g3.classes[1].students||[]).filter(s=>s.id==='y1')[0].pending)); }

// ⑫ 정당한 반 이동(더 새 도장)은 반영
{ const a={classes:[{id:'CX',name:'X',students:[mk({registeredAt:'2026.08.04',enrT:1})]},{id:'CY',name:'Y',students:[]}],stuClass:{y1:{cid:'CX',t:1000}}};
  const b={classes:[{id:'CX',name:'X',students:[]},{id:'CY',name:'Y',students:[mk({registeredAt:'2026.08.04',enrT:1})]}],stuClass:{y1:{cid:'CY',t:9000}}};
  const m=mergeAppData(a,b);
  T('나중에 옮긴 반이 이김', (m.classes[1].students||[]).filter(s=>s.id==='y1').length===1 && (m.classes[0].students||[]).filter(s=>s.id==='y1').length===0); }

// ⑬ 도장 없는 옛 데이터: 유령(대기 사본)이 확정 사본과 공존 → 확정만 남아야
{ const cloud={classes:[
    {id:'CW',name:'미배정',students:[mk({pending:true})]},
    {id:'CX',name:'히즈 M2C',students:[mk({registeredAt:'2026.08.04'})]}]};
  const m=mergeAppData(JSON.parse(JSON.stringify(cloud)), JSON.parse(JSON.stringify(cloud)));
  const g=(m.classes[0].students||[]).filter(s=>s.id==='y1');
  const r=(m.classes[1].students||[]).filter(s=>s.id==='y1');
  T('도장 없어도 유령 자동 정리', g.length===0 && r.length===1 && !r[0].pending); }

// ⑭ [실제 8/3 사고] 같은 내부번호를 «다른 학생»이 공유 — 필드가 섞이면 안 됨
{ const cloud={classes:[{id:'CA',name:'동지반',students:[{id:'dup1',name:'견본추차',registeredAt:'2025.03.02'}]}]};
  const mine ={classes:[{id:'CA',name:'동지반',students:[{id:'dup1',name:'견본추차',registeredAt:'2025.03.02'}]},
    {id:'CX',name:'히즈 M2C',students:[{id:'dup1',name:'새로온가',registeredAt:'2026.08.04',startPlan:'2026.08.04',enrT:9000}]}]};
  mine.stuClass={dup1:{cid:'CX',t:9000,nm:'새로온가'}};
  const m=mergeAppData(JSON.parse(JSON.stringify(cloud)), JSON.parse(JSON.stringify(mine)));
  const old1=(m.classes[0].students||[]).filter(s=>s.id==='dup1')[0];
  const new1=((m.classes[1]||{}).students||[]).filter(s=>s.id==='dup1')[0];
  T('기존 학생에게 남의 시작일이 안 옮겨붙음', old1 && old1.name==='견본추차' && !old1.startPlan);
  T('신규 학생(다른 이름)은 지워지지 않음', !!new1 && new1.name==='새로온가' && new1.startPlan==='2026.08.04');
  __T.state.data=JSON.parse(JSON.stringify(mine));
  __T._absorbFresh(JSON.parse(JSON.stringify(cloud)));
  const g=__T.state.data; const o2=(g.classes[0].students||[]).filter(s=>s.id==='dup1')[0];
  T('받을 때도 기존 학생이 오염 안 됨', o2 && o2.name==='견본추차' && !o2.startPlan); }

// ⑮ 유령 반 — 삭제한 반이 «학생을 담은 옛 사본»으로 되살아나면 안 된다 (v33.059)
{ const gone={classes:[{id:'GH',name:'포항동지여고 2학년',students:[
      {id:'g1',name:'견본추차',registeredAt:'2025.03.02'},{id:'g2',name:'견본수리',registeredAt:'2025.03.02'}]},
    {id:'OK1',name:'현재반',students:[{id:'k1',name:'홍길동',registeredAt:'2025.03.02'}]}]};
  const mine={classes:[{id:'OK1',name:'현재반',students:[{id:'k1',name:'홍길동',registeredAt:'2025.03.02'}]}],
    deletedClasses:['GH'], leftStudents:[]};
  const m=mergeAppData(JSON.parse(JSON.stringify(gone)), JSON.parse(JSON.stringify(mine)));
  const ids=(m.classes||[]).map(c=>c.id);
  T('올릴 때 — 삭제한 반이 학생을 담고 있어도 되살아나지 않음', ids.indexOf('GH')<0);
  T('올릴 때 — 다른 반은 그대로', ids.indexOf('OK1')>=0);
  T('올릴 때 — 안에 있던 학생은 보관함에 보존(되살리기 가능)',
    ((m.leftStudents||[]).filter(x=>x&&(x.id==='g1'||x.id==='g2')).length)===2);
  // 반대 방향(내가 옛 사본, 클라우드가 삭제 표식) 도 동일해야
  const m2=mergeAppData(JSON.parse(JSON.stringify(mine)), JSON.parse(JSON.stringify(gone)));
  T('순서 무관 — 반대로 합쳐도 되살아나지 않음', (m2.classes||[]).map(c=>c.id).indexOf('GH')<0);
  // 받을 때(12초 폴링)도 표식이 지켜져야
  __T.state.data=JSON.parse(JSON.stringify(mine));
  __T._absorbFresh(JSON.parse(JSON.stringify(gone)));
  const g3=__T.state.data;
  T('받을 때 — 삭제한 반이 되살아나지 않음', (g3.classes||[]).map(c=>c.id).indexOf('GH')<0);
  T('받을 때 — 안에 있던 학생은 보관함에 보존',
    ((g3.leftStudents||[]).filter(x=>x&&(x.id==='g1'||x.id==='g2')).length)===2); }

// ⑯ 학교 시험(examSchool) — 키별 LWW · 삭제 표식 · 순서 무관 (v33.069)
{ const A={examSchool:{'한울고':{label:'중간',date:'2026.10.06',t:100}}};
  const B={examSchool:{'한울고':{label:'중간고사',date:'2026.10.07',t:200},
                       '포항고':{label:'기말',date:'2026.12.01',t:150}}};
  const m=mergeAppData(JSON.parse(JSON.stringify(A)), JSON.parse(JSON.stringify(B)));
  T('학교 시험 — 최신 편집 승(키별 LWW)', m.examSchool['한울고'].date==='2026.10.07');
  T('학교 시험 — 키 합집합', !!m.examSchool['포항고']);
  const m2=mergeAppData(JSON.parse(JSON.stringify(B)), JSON.parse(JSON.stringify(A)));
  T('학교 시험 — 순서 무관', m2.examSchool['한울고'].date==='2026.10.07');
  const C={examSchool:{'한울고':{del:1,t:300}}};
  const m3=mergeAppData(JSON.parse(JSON.stringify(B)), JSON.parse(JSON.stringify(C)));
  T('학교 시험 — 삭제 표식이 이김(더 최신)', !!(m3.examSchool['한울고']||{}).del); }

// ⑰ 학년 예외(examSchoolG) — 키별 LWW (v33.070)
{ const A={examSchoolG:{'한울고|2':{label:'2학년',date:'2026.10.12',t:100}}};
  const B={examSchoolG:{'한울고|2':{label:'2학년 중간',date:'2026.10.13',t:200}}};
  const m=mergeAppData(JSON.parse(JSON.stringify(A)), JSON.parse(JSON.stringify(B)));
  T('학년 예외 — 최신 편집 승', m.examSchoolG['한울고|2'].date==='2026.10.13');
  const m2=mergeAppData(JSON.parse(JSON.stringify(B)), JSON.parse(JSON.stringify(A)));
  T('학년 예외 — 순서 무관', m2.examSchoolG['한울고|2'].date==='2026.10.13'); }

// ㉔ 전국 공통 시험(examNat — 수능 · 모의고사) — 키별 LWW · 삭제 표식 · 받을 때 보존 (v33.355)
{ const A={examNat:{'m1':{label:'',date:'2026.10.22',g:'1,2,3',t:100}}};
  const B={examNat:{'m1':{label:'',date:'2026.10.23',g:'3',t:200},
                    'csat':{label:'대학수학능력시험',date:'2026.11.19',g:'3',on:1,t:150}}};
  const m=mergeAppData(JSON.parse(JSON.stringify(A)), JSON.parse(JSON.stringify(B)));
  T('전국 공통 시험 — 최신 편집 승(키별 LWW)', m.examNat['m1'].date==='2026.10.23');
  T('전국 공통 시험 — 키 합집합', !!m.examNat['csat']);
  const m2=mergeAppData(JSON.parse(JSON.stringify(B)), JSON.parse(JSON.stringify(A)));
  T('전국 공통 시험 — 순서 무관', m2.examNat['m1'].date==='2026.10.23');
  const C={examNat:{'m1':{del:1,t:300}}};
  const m3=mergeAppData(JSON.parse(JSON.stringify(B)), JSON.parse(JSON.stringify(C)));
  T('전국 공통 시험 — 삭제 표식이 이김', !!(m3.examNat['m1']||{}).del);
  __T.state.data={examNat:{'m9':{label:'방금',date:'2026.10.22',g:'3',t:900}}, classes:[]};
  __T._absorbFresh({examNat:{}, classes:[]});
  T('받을 때 — 전국 공통 시험 보존', !!((__T.state.data.examNat||{})['m9']||{}).date); }

// ⑧ 시험일 3종 — 받을 때도 보존 (v33.075, 입력이 12초 뒤 사라지던 구먍)
{ __T.state.data={examSchool:{'한울고':{label:'방금',date:'2026.10.06',t:900}},
    examSchoolG:{'한울고|2':{label:'학년',date:'2026.10.08',t:900}},
    examDday:{'C1':{label:'반',date:'2026.10.10',t:900}}, classes:[]};
  __T._absorbFresh({examSchool:{}, examSchoolG:{}, examDday:{}, classes:[]});
  const g=__T.state.data;
  T('받을 때 — 학교 시험 보존', !!((g.examSchool||{})['한울고']||{}).date);
  T('받을 때 — 학년 예외 보존', !!((g.examSchoolG||{})['한울고|2']||{}).date);
  T('받을 때 — 반 공통 보존', !!((g.examDday||{})['C1']||{}).date);
  // 클라우드가 더 최신이면 클라우드가 이긴다
  __T.state.data={examSchool:{'한울고':{label:'옵',date:'2026.10.06',t:100}}, classes:[]};
  __T._absorbFresh({examSchool:{'한울고':{label:'새',date:'2026.11.11',t:500}}, classes:[]});
  T('받을 때 — 최신이 이김', ((__T.state.data.examSchool||{})['한울고']||{}).date==='2026.11.11'); }


// ⑲ 지운 것이 되살아나지 않는가 (공통 삭제 표식 delT/addT)
{ const base={ cash:[{id:'CA1'}], payStaff:[{name:'Joey'}],
    teacherCalendar:{'관리자':[{id:'EV1',title:'x'}]},
    classes:[{id:'C1',name:'A반',students:[],makeups:[{id:'MK1'}]}] };
  const del={ cash:[], payStaff:[], teacherCalendar:{'관리자':[]},
    classes:[{id:'C1',name:'A반',students:[],makeups:[]}],
    delT:{'cash:CA1':9000,'payStaff:Joey':9000,'cal:EV1':9000,'mkup:MK1':9000} };
  const up=mergeAppData(base, del);
  T('현금 장부 — 지운 줄이 안 되살아남', (up.cash||[]).length===0);
  T('급여 대상 — 지운 선생님이 안 되살아남', (up.payStaff||[]).length===0);
  T('달력 일정 — 지운 일정이 안 되살아남', ((up.teacherCalendar||{})['관리자']||[]).length===0);
  T('반 보강 — 지운 보강이 안 되살아남', (((up.classes||[])[0]||{}).makeups||[]).length===0);
  const pl=pull(base, del);
  T('받을 때 — 현금 지운 줄 유지', (pl.cash||[]).length===0);
  T('받을 때 — 달력 지운 일정 유지', ((pl.teacherCalendar||{})['관리자']||[]).length===0);
  const re={ payStaff:[{name:'Joey'}], delT:{'payStaff:Joey':9000}, addT:{'payStaff:Joey':9500} };
  T('다시 넣으면 살아남 (영구 차단 아님)', (mergeAppData(base, re).payStaff||[]).length===1);
  const nw={ cash:[{id:'CA2'}], delT:{'cash:CA1':9000} };
  T('새로 만든 것은 안 지워짐', (mergeAppData(base, nw).cash||[]).length===1);
}

// ⑳ 수강료(fees) — 빈 스캐폴드가 채워진 기록을 못 덮는가 (v33.116, 7월 납입 소실 사고)
{ const FULL={paid:'7.5',method:'카드',amount:'360,000',status:'완납'};
  const EMPTY={paid:'',method:'',amount:'',status:'미납'};
  const wrap=(fees)=>({classes:[{id:'C1',name:'A반',students:[{id:'s1',name:'견본추차',
    fees:JSON.parse(JSON.stringify(fees))}]}]});
  const g=(r)=>(((r.classes[0].students[0].fees)||{})['2026.07']||{});
  T('수강료 — 빈 칸이 채워진 기록을 못 덮음 (올릴 때)',
    g(mergeAppData(wrap({'2026.07':FULL}), wrap({'2026.07':EMPTY}))).status==='완납');
  T('수강료 — 반대 방향도 채워진 기록이 남음',
    g(mergeAppData(wrap({'2026.07':EMPTY}), wrap({'2026.07':FULL}))).status==='완납');
  const FULL_T=Object.assign({},FULL,{t:100}), EMPTY_T=Object.assign({},EMPTY,{t:200});
  T('수강료 — 도장이 최신인 취소(미납)는 반영됨',
    g(mergeAppData(wrap({'2026.07':FULL_T}), wrap({'2026.07':EMPTY_T}))).status==='미납');
  T('수강료 — 도장이 최신인 완납이 이김',
    g(mergeAppData(wrap({'2026.07':Object.assign({},EMPTY,{t:100})}),
      wrap({'2026.07':Object.assign({},FULL,{t:900})}))).status==='완납');
  T('수강료 — 달은 합집합',
    Object.keys(mergeAppData(wrap({'2026.06':FULL}), wrap({'2026.07':FULL}))
      .classes[0].students[0].fees).sort().join(',')==='2026.06,2026.07');
  // 받을 때 — 클라우드의 빈 스캐폴드가 로컬 기록을 못 지움
  __T.state.data=wrap({'2026.07':FULL});
  __T._absorbFresh(wrap({'2026.07':EMPTY}));
  T('받을 때 — 빈 스캐폴드가 로컬 납입 기록을 못 지움',
    ((__T.state.data.classes[0].students[0].fees||{})['2026.07']||{}).status==='완납');
  __T.state.data=wrap({'2026.07':Object.assign({},FULL,{t:100})});
  __T._absorbFresh(wrap({'2026.07':Object.assign({},EMPTY,{t:900})}));
  T('받을 때 — 도장이 최신인 취소는 반영됨',
    ((__T.state.data.classes[0].students[0].fees||{})['2026.07']||{}).status==='미납');
}

// ㉑ 받을 때 — 같은 학생이 두 반에 온 신선본은 한 반만 남음 (v33.116 패리티)
{ const s={id:'s1',name:'견본추차',school:'동지여고'};
  const fresh={classes:[
    {id:'C1',name:'A반',students:[JSON.parse(JSON.stringify(s))]},
    {id:'C2',name:'유령반',students:[JSON.parse(JSON.stringify(s))]}]};
  __T.state.data={classes:[{id:'C1',name:'A반',students:[JSON.parse(JSON.stringify(s))]}]};
  __T._absorbFresh(fresh);
  let cnt=0; (__T.state.data.classes||[]).forEach(c=>(c.students||[]).forEach(x=>{ if(x.id==='s1') cnt++; }));
  T('받을 때 — 같은 학생 두 반 신선본은 한 반만 남음', cnt===1);
  // 이름이 다르면(같은 번호 다른 학생) 불간섭
  const fresh2={classes:[
    {id:'C1',name:'A반',students:[{id:'x1',name:'김하늘'}]},
    {id:'C2',name:'B반',students:[{id:'x1',name:'견본보로'}]}]};
  __T.state.data={classes:[]};
  __T._absorbFresh(fresh2);
  let cnt2=0; (__T.state.data.classes||[]).forEach(c=>(c.students||[]).forEach(x=>{ if(x.id==='x1') cnt2++; }));
  T('받을 때 — 같은 번호 다른 이름은 건드리지 않음', cnt2===2);
}

// ㉒ 받을 때 — 저장이 늦게 반영되는 창(0.7초)에 받기가 끼어도 이 기기에서 방금 쓴 것은 남음 (v33.271 S1)
{ const now=1000000;
  const fresh={ classes:[], records:[{classId:'C1',studentId:'s1',date:'2026.09.28',comment:'다른 기기 새 수정',editT:now+50}],
    closedDays:{'2026.11.11':{v:1,t:now+50}}, memos:{'관리자':[]}, sessions:{}, exams:[], counsels:[],
    teacherCalendar:{'관리자':[{id:'ev1',date:'2026-10-01',title:'지울 일정'}]}, delT:{'cal:ev1':now+50} };
  __T.state.data={ classes:[],
    records:[{classId:'C1',studentId:'s1',date:'2026.09.28',comment:'이 기기 옛 수정',editT:now-50},
             {classId:'C1',studentId:'s1',date:'2026.09.29',comment:'방금 쓴 일지',editT:now}],
    closedDays:{'2026.12.24':{v:1,t:now}}, memos:{'관리자':[{id:'m1',text:'방금 쓴 메모',t:now,c:now}]},
    sessions:{'C1|2026.10.08':{off:1,t:now}}, exams:[{id:'e1',studentId:'s1',score:'88',total:'100'}],
    counsels:[{id:'k1',studentId:'s1',note:'방금 쓴 상담'}], teacherCalendar:{'관리자':[{id:'ev1',date:'2026-10-01',title:'지울 일정'}]} };
  __T._absorbFresh(JSON.parse(JSON.stringify(fresh)));
  const g=__T.state.data;
  T('받을 때 — 방금 쓴 일지 유지', (g.records||[]).some(r=>r.date==='2026.09.29' && r.comment==='방금 쓴 일지'));
  T('받을 때 — 다른 기기의 더 새 수정은 반영', ((g.records||[]).find(r=>r.date==='2026.09.28')||{}).comment==='다른 기기 새 수정');
  T('받을 때 — 방금 넣은 휴원일·휴강·메모·시험·상담 유지', !!((g.closedDays||{})['2026.12.24']) && !!((g.sessions||{})['C1|2026.10.08']) &&
     ((g.memos||{})['관리자']||[]).some(x=>x.id==='m1') && (g.exams||[]).some(x=>x.id==='e1') && (g.counsels||[]).some(x=>x.id==='k1'));
  T('받을 때 — 다른 기기가 넣은 휴원일 반영', !!((g.closedDays||{})['2026.11.11']));
  T('받을 때 — 다른 기기의 일정 삭제 표식 반영', !(((g.teacherCalendar||{})['관리자'])||[]).some(e=>e.id==='ev1'));
}

// ㉓ 오답노트 요약(clipSum) · 다시 풀기 흐름(wrongFlow) — 학생마다·시험마다 나중에 쓴 쪽 (v33.309)
{ const J9=(o)=>JSON.parse(JSON.stringify(o));
  const A={ classes:[], clipSum:{ s1:{ t:100, x:{E1:[2,5,7]}, m:0 }, s2:{ t:300, x:{E1:[1]}, m:1 } },
    wrongFlow:{ E1:{ c:50, p:200, b:{ s1:{ n:[2,5,7], a:'', s:{}, t:200, pt:200 }, s2:{ n:[1], a:'3', s:{}, t:400, pt:200, g:1 } } } } };
  const B={ classes:[], clipSum:{ s1:{ t:250, x:{E1:[5]}, m:0 }, s2:{ t:200, x:{E1:[1,4]}, m:0 } },
    wrongFlow:{ E1:{ c:80, p:150, b:{ s1:{ n:[2,5,7], a:'314', s:{}, t:260, pt:200, g:1 }, s2:{ n:[1,4], a:'', s:{}, t:150, pt:150 } } }, E2:{ p:10, b:{} } } };
  const m1=mergeAppData(J9(A),J9(B)), m2=mergeAppData(J9(B),J9(A));
  T('오답노트 요약 — 학생마다 나중에 쓴 쪽 (양방향)', [m1,m2].every(m=>m.clipSum.s1.t===250 && m.clipSum.s1.x.E1.length===1 && m.clipSum.s2.t===300 && m.clipSum.s2.m===1));
  T('다시 풀기 흐름 — 담은·인쇄한 시각은 큰 값 (양방향)', [m1,m2].every(m=>m.wrongFlow.E1.c===80 && m.wrongFlow.E1.p===200));
  T('다시 풀기 흐름 — 학생 묶음은 나중에 고친 쪽 (양방향)', [m1,m2].every(m=>m.wrongFlow.E1.b.s1.a==='314' && m.wrongFlow.E1.b.s1.g===1 && m.wrongFlow.E1.b.s2.a==='3' && m.wrongFlow.E1.b.s2.n.length===1));
  T('다시 풀기 흐름 — 한쪽에만 있는 시험도 남음 (양방향)', [m1,m2].every(m=>!!m.wrongFlow.E2));
  const D=J9(A); D.deletedExamSets=['E1'];
  T('다시 풀기 흐름 — 지운 시험의 흐름은 되살아나지 않음 (양방향)', !mergeAppData(J9(D),J9(B)).wrongFlow.E1 && !mergeAppData(J9(B),J9(D)).wrongFlow.E1);
  const g9=pull(A, B);
  T('받을 때 — 이 기기에서 방금 채점한 묶음·요약 유지', g9.wrongFlow.E1.b.s1.a==='314' && g9.clipSum.s1.t===250);
  T('받을 때 — 다른 기기의 더 새 묶음·요약 반영', g9.wrongFlow.E1.b.s2.a==='3' && g9.clipSum.s2.t===300);
}

// ㉕ 성적 성장일지 «A Note for You» 한마디(examNotes) — 시험마다 나중에 쓴 쪽 (v33.367)
{ const J9=(o)=>JSON.parse(JSON.stringify(o));
  const A={ classes:[], examNotes:{ x1:{ v:'옛 한마디', t:100 }, x2:{ v:'A만', t:5 } } };
  const B={ classes:[], examNotes:{ x1:{ v:'새 한마디', t:200 }, x1b:{ v:'', t:300 } } };
  const m1=mergeAppData(J9(A),J9(B)), m2=mergeAppData(J9(B),J9(A));
  T('성적 성장일지 한마디 — 나중에 쓴 쪽 (양방향)', [m1,m2].every(m=>m.examNotes.x1.v==='새 한마디'));
  T('성적 성장일지 한마디 — 한쪽에만 있는 것도 남음 · 지운 것(빈 글)도 그대로', [m1,m2].every(m=>m.examNotes.x2.v==='A만' && m.examNotes.x1b && m.examNotes.x1b.v===''));
}

// ㉖ 학생 이름 고침(§8-258) — 고친 쪽(nameT 가 늦고 nameWas = 다른 쪽 이름)이 이김 · 도장 없는 «같은 번호 다른 이름»은 그대로 다른 학생
{ const J9=(o)=>JSON.parse(JSON.stringify(o));
  const one=(m)=>m.classes[0].students[0];
  const cloud={classes:[{id:'C1',name:'A반',students:[{id:'r1',name:'가나다',school:'옛학교',intake:{date:'2026.12.01',motive:'클라우드 글'},intakeT:500}]}]};
  const mine ={classes:[{id:'C1',name:'A반',students:[{id:'r1',name:'가나라',nameWas:'가나다',nameT:9000,school:'옛학교',intake:{date:'2026.12.01',motive:'이 기기 새 글'},intakeT:800}]}]};
  const m1=mergeAppData(J9(cloud),J9(mine)), m2=mergeAppData(J9(mine),J9(cloud));
  T('이름 고침 — 올릴 때(클라우드가 바탕)도 고친 이름', one(m1).name==='가나라' && one(m1).nameT===9000 && one(m1).nameWas==='가나다');
  T('이름 고침 — 옛 이름 기기가 올려도(고친 쪽이 바탕) 고친 이름', one(m2).name==='가나라' && one(m2).nameT===9000);
  T('이름 고침 — 같은 학생으로 합쳐져 다른 칸도 그대로 합침', [m1,m2].every(m=>m.classes[0].students.length===1 && one(m).intake.motive==='이 기기 새 글'));
  const twice={classes:[{id:'C1',name:'A반',students:[{id:'r1',name:'가나마',nameWas:'가나라',nameT:9900}]}]};
  T('이름 고침 — 두 번 고친 것도 마지막 이름', one(mergeAppData(J9(m1),J9(twice))).name==='가나마' && one(mergeAppData(J9(twice),J9(m1))).name==='가나마');
  const other={classes:[{id:'C1',name:'A반',students:[{id:'r1',name:'다른사람',registeredAt:'2026.03.02'}]}]};
  const m3=mergeAppData(J9(cloud),J9(other));
  T('이름 고침 — 도장 없는 같은 번호 다른 이름은 바탕 그대로(다른 학생 보호)', one(m3).name==='가나다' && !one(m3).registeredAt);
  const fake={classes:[{id:'C1',name:'A반',students:[{id:'r1',name:'다른사람',nameWas:'엉뚱이름',nameT:9999}]}]};
  T('이름 고침 — 옛 이름이 안 맞는 도장은 이름을 못 바꿈', one(mergeAppData(J9(cloud),J9(fake))).name==='가나다');
}

// ㉗ 이름 고침 + 반 옮김(§8-269) — 옛 반에 옛 이름 사본(유령)이 남으면 알림 서버가 그 반 시간 · 옛 이름으로 미등원 알림을 보낸다
{ const J9=(o)=>JSON.parse(JSON.stringify(o));
  const where=(m)=>{ const o=[]; (m.classes||[]).forEach(c=>(c.students||[]).forEach(s=>{ if(s.id==='g1') o.push(c.id+':'+s.name); })); return o.join(','); };
  const reg={classes:[{id:'CA',name:'옛반',students:[{id:'g1',name:'가나닥',registeredAt:'2026.12.01',intake:{parentContact:'010-0000-0000'}}]},{id:'CB',name:'새반',students:[]}], stuClass:{g1:{cid:'CA',t:1000,nm:'가나닥'}}};
  const me={classes:[{id:'CA',name:'옛반',students:[]},{id:'CB',name:'새반',students:[{id:'g1',name:'가나다',nameWas:'가나닥',nameT:2000,registeredAt:'2026.12.01',intake:{parentContact:'010-0000-0000'}}]}], stuClass:{g1:{cid:'CB',t:3000,nm:'가나다'}}};
  T('고침·옮김 — 등록 상태 클라우드에 올려도 옛 반 유령 없음', where(mergeAppData(J9(reg),J9(me)))==='CB:가나다');
  const up=mergeAppData(J9(reg),J9(me));
  T('고침·옮김 — 옛 사본 기기가 합쳐 올려도(양방향) 유령 없음', where(mergeAppData(J9(up),J9(reg)))==='CB:가나다' && where(mergeAppData(J9(reg),J9(up)))==='CB:가나다');
  __T.state.data=J9(me); __T._absorbFresh(J9(reg));
  T('고침·옮김 — 받을 때 옛 클라우드여도 새 반 · 고친 이름', where(__T.state.data)==='CB:가나다');
  __T.state.data=J9(reg); __T._absorbFresh(J9(up));
  T('고침·옮김 — 옛 사본 기기가 받으면 새 반 · 고친 이름', where(__T.state.data)==='CB:가나다');
  const ghost=J9(me); ghost.classes[0].students=[J9(reg.classes[0].students[0])];
  T('고침·옮김 — 이미 유령이 든 자료도 합치면 정리', where(mergeAppData(J9(ghost),J9(ghost)))==='CB:가나다');
  const mv=J9(reg); mv.classes[1].students=mv.classes[0].students.splice(0,1); mv.stuClass={g1:{cid:'CB',t:3000,nm:'가나닥'}};
  const rn=J9(reg); Object.assign(rn.classes[0].students[0],{name:'가나다',nameWas:'가나닥',nameT:2500});
  T('고침·옮김 — 한 기기는 옮기고 다른 기기는 고친 경쟁도 새 반 하나 · 고친 이름', where(mergeAppData(J9(mv),J9(rn)))==='CB:가나다' && where(mergeAppData(J9(rn),J9(mv)))==='CB:가나다');
  const other=J9(ghost); delete other.classes[1].students[0].nameWas; delete other.classes[1].students[0].nameT; other.classes[0].students[0].name='다른사람';
  T('고침·옮김 — 도장 없는 같은 번호 다른 이름은 그대로 둘(다른 학생 보호)', where(mergeAppData(J9(other),J9(other)))==='CA:다른사람,CB:가나다');
}

return R;
"""


def main():
    v = payload()
    js = build_js(v)
    print('=' * 62)
    print(' 히즈북스 동기화 전수 검사 (실제 병합 코드로 실행)')
    print('=' * 62)
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        pg.set_content('<html><body></body></html>')
        pg.add_script_tag(content=js)
        rows = pg.evaluate('()=>{' + SC + '}')
        b.close()
    fails = 0
    for name, ok in rows:
        print(('  OK  ' if ok else '  실패 ') + name)
        if not ok:
            fails += 1
    print('-' * 62)
    if fails:
        print('  실패 %d건 — 배포 금지' % fails)
        return 1
    print('  %d항목 전부 통과' % len(rows))
    return 0


if __name__ == '__main__':
    sys.exit(main())
