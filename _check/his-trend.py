# -*- coding: utf-8 -*-
"""
종합일지 «시험 성적 추이» — 학원시험 · 학교시험 · 모의고사 따로 (his-trend · §8-279)
-------------------------------------------------------------------------------
OMR 로 채점한 학원 시험(히즈영어능력평가)은 기록의 category 칸에 «시험 이름»이 들어간다(§8-22).
예전 판 종합일지(profilecap)는 그 칸을 그대로 믿어 «모의고사 · 학원시험이 아니면 학교시험»으로 보아
학원 시험 점수를 학교시험 선 가운데 점으로 찍었고, 아래 누계 줄의 이름 칸은 «—»였다.
이 검사는 가짜 학생 한 명(학교 2 · 학원 1 · 모의 1)으로 종합일지 · 성적일지 · 히즈클래스 성적 카드 값을 본다.

    py _check/his-trend.py                 # 검사
    py _check/his-trend.py --shot 그림.png  # 종합일지 시험 추이 · 누계 부분 그림도 남김

실제 클라우드에는 아무것도 보내지 않는다(Supabase 요청은 가로채 막음). 이름은 모두 가짜.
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

ACA = '2026학년도 11월 중등 히즈영어능력평가'
SEED = """(aca)=>{
  const L=window.__L;
  const d=JSON.parse(JSON.stringify(L.state.data));
  d.staff={}; d.notices={}; d.reports=[]; d.records=[]; d.monthlyComments={}; d.profileComments={};
  d.checkins={}; d.noShowExcused={}; d.sessions={}; d.mkup={}; d.closedDays={}; d.examNotes={};
  d.leftStudents=[]; d.deletedStudents=[]; d.counsels=[]; d.alertBlock={};
  d.classes=[{id:'T1',name:'시험 가반',owner:'관리자',schedule:{days:['월'],times:{'월':{start:'16:00',end:'18:00'}},start:'16:00',end:'18:00'},
    students:[{id:'t1',name:'가짜학생',registeredAt:'2026.03.02',school:'가짜중',intake:{parentContact:'010-0000-0001'}}]}];
  d.examSets=[{id:'ES1',name:aca,kind:'academy',date:'2026.11.13',grade:'중1',questions:[],submissions:{},createdT:1}];
  d.exams=[
    {id:'X1',studentId:'t1',category:'모의고사',title:'가짜 9월 중1 모의평가',date:'2026.09.03',score:'70',total:'100',grade:'',wrongTypes:[]},
    {id:'X2',studentId:'t1',category:'학교시험',title:'2026 가짜중 1학년 2학기 중간고사',date:'2026.10.14',score:'77',total:'100',grade:'',wrongTypes:[]},
    {id:'X3',studentId:'t1',examSetId:'ES1',category:aca,date:'2026.11.13',score:'51',total:'100',grade:'5',wrongTypes:['어법']},
    {id:'X4',studentId:'t1',category:'학교시험',title:'2026학년도 가짜중 1학년 2학기 기말고사',date:'2026.12.09',score:'78',total:'100',grade:'',wrongTypes:[]}
  ];
  L.setState({data:d, currentUser:'관리자', view:'home', activeClassId:'T1', profileStudentId:'t1', status:''});
  const g=document.getElementById('cloud-gate'); if(g)g.remove();
  return true;
}"""

# 종합일지 카드의 시험 추이 상자 · 누계 줄
LHF = "const LH=(cap)=>{ const els=[...cap.querySelectorAll('div')].filter(x=>/누계 [(]/.test(x.textContent)&&!x.querySelector('div')); return els[0]||null; };"
PROBE = """()=>{ """ + LHF + """
  const cap=document.getElementById('profilecap'); if(!cap) return null;
  const box=[...cap.querySelectorAll('div')].find(x=>x.firstElementChild&&x.firstElementChild.firstElementChild&&x.firstElementChild.firstElementChild.textContent.trim()==='시험 성적 추이');
  const out={box:!!box, paths:[], dots:{}, legend:[], head:'', heads:[], list:[], listHead:''};
  if(box){
    const svg=box.querySelector('svg');
    svg.querySelectorAll('path').forEach(p=>{ const d=p.getAttribute('d')||''; if(d.trim()) out.paths.push({stroke:p.getAttribute('stroke'), n:(d.match(/[ML]/g)||[]).length, d:d.trim()}); });
    svg.querySelectorAll('circle').forEach(c=>{ const s=c.getAttribute('stroke'); out.dots[s]=(out.dots[s]||0)+1; });
    const lg=box.lastElementChild; lg.querySelectorAll(':scope > span').forEach(s=>{ const t=s.innerText.trim(); if(t && !/^최근/.test(t)) out.legend.push(t); });
    out.head=box.firstElementChild.innerText.replace(/\\s+/g,' ').trim();
    box.querySelectorAll('[data-exhead]').forEach(h=>out.heads.push(h.innerText.replace(/\\s+/g,' ').trim()));
  }
  const lh=LH(cap);
  if(lh){ out.listHead=lh.textContent.replace(/\\s+/g,' ').trim();
    const host=lh.nextElementSibling;
    if(host) [...host.children].forEach(r=>{ out.list.push({badge:(r.firstElementChild?r.firstElementChild.innerText.trim():''), text:r.innerText.replace(/\\s+/g,' ').trim()}); });
  }
  return out;
}"""

LOGIC = """()=>{ const L=window.__L; const d=L.state.data;
  const ex=L.examAgg(d,'T1','t1'); const X=L._jrBuildX(d,'T1','t1');
  return { rows:(ex.rows||[]).map(r=>({id:r.id,category:r.category,title:r.title,catTone:r.catTone})),
           cats:(ex.trendCats||[]).map(c=>c.name+':'+c.count),
           jr:((X&&X.body&&X.body.examRows)||[]).map(r=>({category:r.category,title:r.title})) }; }"""


def run():
    Handler = functools.partial(Quiet, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(('127.0.0.1', 0), Handler)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    fails, n = [], 0
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--disable-audio-output'])
        ctx = b.new_context(viewport={'width': 1500, 'height': 1100})
        ctx.route('**/*supabase.co/**', lambda r: r.abort())
        pg = ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto('http://127.0.0.1:%d/index.html' % port, wait_until='networkidle')
        pg.wait_for_timeout(2400)
        for _ in range(10):
            if pg.evaluate(FIBER) and pg.evaluate("()=>!!(window.__L.state&&window.__L.state.data)"):
                break
            pg.wait_for_timeout(600)
        ver = pg.evaluate("()=>{const m=document.body.innerText.match(/v3[0-9][.][0-9]+/);return m?m[0]:'?'}")
        pg.evaluate(SEED, ACA)
        pg.wait_for_timeout(1800)
        got = pg.evaluate(PROBE) or {}
        lg = pg.evaluate(LOGIC)
        if '--shot' in sys.argv:
            path = sys.argv[sys.argv.index('--shot') + 1]
            h = pg.evaluate("""()=>{ """ + LHF + """ const cap=document.getElementById('profilecap'); if(!cap) return null;
              const box=[...cap.querySelectorAll('div')].find(x=>x.firstElementChild&&x.firstElementChild.firstElementChild&&x.firstElementChild.firstElementChild.textContent.trim()==='시험 성적 추이');
              const lh=LH(cap);
              if(!box) return null; box.scrollIntoView({block:'start'}); const a=box.getBoundingClientRect();
              let bot=a.bottom; if(lh && lh.nextElementSibling) bot=lh.nextElementSibling.getBoundingClientRect().bottom;
              return {x:a.left-12, y:a.top-12, w:a.width+24, h:(bot-a.top)+24}; }""")
            if h:
                pg.screenshot(path=path, clip={'x': max(0, h['x']), 'y': max(0, h['y']), 'width': h['w'], 'height': min(1100, h['h'])})
        print('=' * 60)
        print(' 종합일지 시험 추이 종류별 검사 (앱 %s)' % ver)
        print('=' * 60)
        SCH, ACA_C, MOCK = '#E9C46A', '#8FB8E3', '#8CC4A6'
        dots = got.get('dots', {}) if got else {}
        paths = got.get('paths', []) if got else []
        sch_path = list({x['d']: x for x in paths if x['stroke'] == SCH}.values())   # 3D 선(§8-293)은 같은 선을 여러 겹 그림 → 자리(d)가 같으면 한 줄로 셈
        lst = got.get('list', []) if got else []
        kinds = [r['badge'] for r in lst]
        contiguous = all(kinds.index(k) + kinds.count(k) - 1 == max(i for i, x in enumerate(kinds) if x == k) for k in set(kinds))
        aca_row = [r for r in lst if ACA in r['text']]
        heads = got.get('heads', []) if got else []
        rows = lg['rows']
        r3 = [r for r in rows if r['id'] == 'X3']
        checks = [
            ('종합일지 카드 · 시험 추이 상자가 보임', bool(got and got.get('box'))),
            ('학교시험 선 = 점 2개(10.14 · 12.09)만 · 학원 점수 안 섞임', (len(sch_path) == 1 and sch_path[0]['n'] == 2 and dots.get(SCH) == 2)),
            ('학원시험 점 1개(학원시험 색)', dots.get(ACA_C) == 1),
            ('모의고사 점 1개(모의고사 색)', dots.get(MOCK) == 1),
            ('범례 = 모의고사 · 학교시험 · 학원시험', got and got.get('legend') == ['모의고사', '학교시험', '학원시험']),
            ('머리 «A → B · ±N» 은 종류별 — 학교시험 10.14 77 → 12.09 78 · +1', any(('학교시험' in h and '10.14 77 / 100' in h and '12.09 78 / 100' in h and '+1' in h) for h in heads)),
            ('머리에 학원 51점이 다른 종류와 이어지지 않음', all(('51' not in h) for h in heads) and len(heads) >= 1),
            ('누계 줄 이름 칸에 «—» 없음', bool(lst) and all((' — ' not in (' ' + r['text'] + ' ')) for r in lst)),
            ('누계 줄: 학원 시험은 «학원시험» 알약 + 이름 «%s»' % ACA, len(aca_row) == 1 and aca_row[0]['badge'] == '학원시험'),
            ('누계 줄은 종류별로 묶임 · 차례 학원시험 → 학교시험 → 모의고사', bool(kinds) and contiguous and len(lst) == 4 and [k for i, k in enumerate(kinds) if i == 0 or kinds[i - 1] != k] == ['학원시험', '학교시험', '모의고사']),
            ('누계 머리 = «학원시험 · 학교시험 · 모의고사 누계 (4건)»', (got.get('listHead', '') if got else '') == '학원시험 · 학교시험 · 모의고사 누계 (4건)'),
            ('성적일지(examAgg) 줄: 학원 시험 category «학원시험» · 이름은 시험 이름', len(r3) == 1 and r3[0]['category'] == '학원시험' and r3[0]['title'] == ACA),
            ('성적일지 추이 3종 = 모의고사 1 · 학교시험 2 · 학원시험 1(바탕 그대로)', lg['cats'] == ['모의고사:1', '학교시험:2', '학원시험:1']),
            ('히즈클래스 성적 카드 줄도 같음(«—» 없음 · 학원시험)', any((r['category'] == '학원시험' and r['title'] == ACA) for r in lg['jr']) and all(r['title'] != '—' for r in lg['jr'])),
            ('자바스크립트 오류 0', len(errs) == 0),
        ]
        for desc, ok in checks:
            n += 1
            print('  %s %s' % ('OK ' if ok else '실패', desc))
            if not ok:
                fails.append(desc)
        if fails:
            print()
            print('  화면:', json.dumps(got, ensure_ascii=False)[:1800])
            print('  값:', json.dumps(lg, ensure_ascii=False)[:1200])
            print('  오류:', errs[:3])
        b.close()
    srv.shutdown()
    print()
    print('  %d항목 중 실패 %d' % (n, len(fails)))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(run())
