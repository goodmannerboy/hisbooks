# -*- coding: utf-8 -*-
"""
v33.428 디자인 고침 1~8번이 그대로인가 (his-ds286 · §8-286)
------------------------------------------------------------
번호마다 «고치기 전 판에서는 실패 · 지금 판에서는 통과»하는 검사가 하나 이상 있다.
  1 일간   — 쓰는 학생 카드만 딥그린 머리 · 손 잇기(완료 → 코멘트 → 1 저장 → … → 3 카톡 전송) · «2 적립 확정»은 저절로 안 눌림
  2 일정·등하원 — 오늘 것 먼저 · 하원 시각은 글 칸 + Enter(못 읽는 시각은 저장 안 함)
  3 성적   — «학부모께 한마디» 흰 카드
  4 채점   — 다 찬 정답 안내는 접힘 · 학생 답 한 줄 넣기(하나씩 누른 것과 저장 값이 같음)
  5 창     — 덮개 · 그림자 · 이미지 복사 · 닫기 한 벌
  6 글자   — 흐린 글자 · 금 글자(그림으로 나가는 카드는 그대로)
  7 말     — «반 전체에 넣기» · «빈 학생에게 복사» · «일지 남음» …
  8 찾기   — 채점 남은 시험 · 찾기 창 빈 화면 · 오늘 반 줄 · 종합 카드 붙박이

    py _check/his-ds286.py --static              # 글 + 함수만(브라우저 없이 · 5초)
    py _check/his-ds286.py                       # 화면까지(3~4분)
    py _check/his-ds286.py --only 2,4            # 고른 번호만(글 검사는 늘 다 함)
    py _check/his-ds286.py --file <index.html>   # 다른 판을 검사(v33.427 을 주면 실패해야 맞음)
    py _check/his-ds286.py --base <index.html>   # 견줄 바탕(안 주면 git BASE_REV 의 index.html)

실제 클라우드에는 아무것도 보내지 않는다(Supabase 요청은 가로채 막음). 이름 · 번호는 모두 가짜.
"""
import argparse, functools, http.server, io, json, os, re, shutil, socketserver, subprocess, sys, tempfile, threading

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace', line_buffering=True)
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BASE_REV = '8ef43f1'   # 고치기 전(v33.427)
ap = argparse.ArgumentParser()
ap.add_argument('--static', action='store_true')
ap.add_argument('--file', default=os.path.join(ROOT, 'index.html'))
ap.add_argument('--base')
ap.add_argument('--only', default='1,2,3,4,5,6,7,8')
A = ap.parse_args()
NEW = open(A.file, 'rb').read()
BASE = open(A.base, 'rb').read() if A.base else subprocess.run(['git', '-C', ROOT, 'show', BASE_REV + ':index.html'], capture_output=True, check=True).stdout
R = []


def ck(name, cond, info=''):
    R.append((name, bool(cond)))
    print('  %s %s%s' % ('OK  ' if cond else '실패', name, '' if cond or info == '' else ' — ' + str(info)[:500]))


def tpl(b):
    ln = b.decode('utf-8').split('\n')[216]
    return json.JSONDecoder().raw_decode(ln[ln.index('>') + 1:])[0]


T, TB = tpl(NEW), tpl(BASE)


def logic(t):
    m = re.search(r'<script type="text/x-dc" data-dc-script="">(.*?)</script>', t, re.S)
    return m.group(1)


# ───────── 글만 보는 검사 ─────────
def cards(t):
    """그림으로 나가는 카드(data-cardfont) 틀을 짝 맞춰 떼어 냄 — {id: 글}"""
    out = {}
    for m in re.finditer(r'<div id="([^"]+)"[^>]*data-cardfont="1"', t):
        d = 0
        for x in re.finditer(r'<div\b|</div>', t[m.start():]):
            d += 1 if x.group(0) != '</div>' else -1
            if d == 0:
                out.setdefault(m.group(1), []).append(t[m.start():m.start() + x.end()])
                break
    return out


def static():
    v = re.findall(r'cg-version[^>]*>\s*(v33\.\d+)', T)
    s = NEW.decode('utf-8')
    ck('판 번호 여섯 곳이 한 값 · 옛 번호(v33.427) 0', len(v) >= 1 and s.count(v[0]) >= 6 and s.count('v33.427') == 0, [v, s.count('v33.427')])
    # 켜 둔 기기는 «앞 8KB 에서 처음 나오는 판 번호»가 자기 것과 달라야 새 판으로 갈아탄다(hisCheckUpdate · §8-313)
    md = open(os.path.join(ROOT, 'CLAUDE.md'), encoding='utf-8').read()
    lt = 'v33.%d' % max(int(x) for x in re.findall(r'^### 8-\d+\. .*\(20\d\d-\d\d-\d\d, v33\.(\d+)', md, re.M))
    hd = re.search(r'v\d+\.\d+', NEW[:8192].decode('utf-8', 'ignore'))
    ck('판 번호를 올렸음 — 문서의 가장 늦은 판 = 앞 8KB 의 첫 번호 = 화면 글', bool(hd and v) and hd.group() == lt == v[0], [lt, hd and hd.group(), v])
    a, b = cards(T), cards(TB)
    k3 = 'data-k3p="n"' in T        # v33.433(§8-292)부터 카드 틀은 일부러 달라짐 → 글자 견줌은 his-card3d.py --base 가 맡음
    df = [k for k in b if a.get(k) != b[k]]
    if k3:
        ck('그림으로 나가는 카드 틀이 빠짐없이 있음(§8-292 · 환영 카드는 하나로 합침)', set(b) - set(a) <= {'welcomecap2'}, sorted(set(b) - set(a)))
    else:
        ck('그림으로 나가는 카드 틀 %d곳 = 바탕과 글자까지 같음' % sum(len(x) for x in b.values()), len(b) >= 11 and not df and set(a) == set(b), df)
    fix = ['2 적립 확정', '이미지 복사', 'PNG 저장', '3 카톡 전송', '1 저장']
    ck('단추 글 «2 적립 확정 · 이미지 복사 · PNG 저장 · 닫기» 그대로 남아 있음', all(T.count(x) >= TB.count(x) - (2 if k3 and x == '이미지 복사' else 0) for x in fix[:3]) and T.count('>닫기</') >= TB.count('>닫기</') - (1 if k3 else 0), {x: (TB.count(x), T.count(x)) for x in fix})
    def noc(t):                                 # 카드 3D 의 옆면 · 막대 색은 빼고 봄
        for L in cards(t).values():
            for h in L:
                t = t.replace(h, '')
        t = re.sub(r'/\* 카드 3D\(§8-292\).*?\.ta::placeholder', '', t, flags=re.S)
        t = re.sub(r'// ── 카드 3D\(§8-292\).*?// ── 카드 3D 끝 ──', '', t, flags=re.S)
        t = re.sub(r'/\* (키오스크|관리) 3D\(§8-294\) \*/.*?/\* \1 3D 끝 \*/', '', t, flags=re.S)   # 누르는 곳 3D 의 꾸밈 두 덩이
        t = re.sub(r'/\* (벽|로그인) 3D\(§8-317\).*?/\* \1 3D 끝 \*/', '', t, flags=re.S)   # 등하원 벽 · 로그인 벽의 꾸밈 두 덩이(색은 렌더링 재료와 짝)
        t = re.sub(r'/\* 등하원 새 화면\(§8-336\).*?/\* 등하원 새 화면 끝 \*/', '', t, flags=re.S)   # 등하원 새 화면의 꾸밈 한 덩이(원장님 12-29 확정 · 색은 렌더링 재료와 짝)
        t = re.sub(r'/\* 안쪽 3D\(히즈북스\).*?/\* 안쪽 3D 끝 \*/', '', t, flags=re.S)   # 안쪽 화면의 벽 · 판 · 단추 꾸밈 한 덩이(색은 로그인 재료와 짝 · his-in3d.py 가 봄)
        return re.sub(r'// ── 첫 안내 그림\(§8-292\).*?// ── 첫 안내 그림 끝 ──', '', t, flags=re.S)
    Z3 = '#0b3a28 #0d4932 #125038 #152a23 #17694a #24483e #2b7c5b #37946d #417563 #5c6860 #6b5120 #8a6a24 #8e6d26 #b08a34 #cfc29e #ddd2b4 #e3c98a #efe8d3 #f1e6c6 #f4dfa4 #f6edd3 #f6f1e3 #fffbee #fffefa'   # v33.436(§8-294) 인라인에 든 3D 단추 · 인사 띠 알약 · 키오스크 쪽지의 색
    col = lambda t: set(x.lower() for x in re.findall(r'#[0-9a-fA-F]{6}\b', noc(t) if k3 else t))
    new = col(T) - col(TB) - {'#e6d190', '#e8e0ca', '#fcf9f0', '#f8f4e5'} - set('#a6c0a0 #b3c6ae #bfd2b7 #cdd9c6 #dbe4d1 #dfe8d8 #e1ebda #e2e9da #e9f0e2 #edf0e3 #f1f4e8'.split()) - set(Z3.split()) - set('#153f2a #154931 #184932 #1c4d36 #1d5a3e #2f5c46 #6e6d63 #f6f0df #fbf4e0 #174730 #5e6157 #fbf8ec #fffffc'.split())        # 끝 아홉 = v33.456(§8-333) 카톡 그림 열 장의 새 색(원장님 확정) · v33.434(§8-293) «취약 유형» 막대의 가장 옅은 금색(#EBDCA6 → 한 단계 진하게) — 확정한 그림의 색
    ck('새 색 0(앱에 없던 색 값)', not new, sorted(new))
    ck('금지 문법(?. · ??) · 인라인 화살표 onclick 새로 0', all(len(re.findall(p, T)) <= len(re.findall(p, TB)) for p in (r'\?\.(?![0-9])', r'\?\?', r'onclick="\{\{[^}]*=>')))
    pn = lambda t: {k: t.count(k) for k in ('this.persist(', '_persistSoon(', 'localStorage.setItem(', '.rpc(', 'fetch(')}
    want = pn(TB)
    if 'var ARC_ON = ' in T and 'var ARC_ON = ' not in TB:   # v33.431 저장 공간 첫 판(§8-287)이 관문에 더한 저장 세 자리(조각 꼴 «본 줄» · __his_mine · 대신 쓰는 rs)
        want['localStorage.setItem('] += 3
    if 'xbSkip(' in T and 'xbSkip(' not in TB:               # v33.447 시험 현황판(§8-315) — «안 봄» 한 번 저장하는 자리 하나(채점 창을 열 때 저장하던 자리는 옛 목록에서 옮겨 와 수가 그대로)
        want['_persistSoon('] += 1
    if '_guRun(' in T and '_guRun(' not in TB:               # v33.448 새 학년으로 올리기(§8-316) — 한 번 눌러 올리는 저장 하나, 되돌리는 저장 하나
        want['this.persist('] += 2
    if '_rsPut(' in T and '_rsPut(' not in TB:               # v33.439 반 휴강 · 학생 결석 한 칸(§8-305) — 고른 날 여러 개의 결석을 한 번에 저장하는 자리 하나
        want['_persistSoon('] += 1
    if '_impAsk(' in T and '_impAsk(' not in TB:             # v33.443 파일 불러오기는 묻고 사본을 남긴 뒤 새로 엶(§8-310) — 그 자리에서 바로 저장하던 것 하나가 빠짐
        want['this.persist('] -= 1
    if '_esDtEnd(' in T and '_esDtEnd(' not in TB:           # v33.444 시험 날짜 칸을 벗어날 때 저장(§8-311) · 마일리지 칸 두 곳을 한 함수로 모음
        want['this.persist('] += 3; want['_persistSoon('] += -1
    if '_kPinAsk(' in T and '_kPinAsk(' not in TB:           # 키오스크 나가기 암호 받기(his-etc445) — 암호 저장 하나 · 1분 잠금 하나
        want['this.persist('] += 1; want['localStorage.setItem('] += 1
    if 'resetData' in TB and 'resetData' not in T:           # «모든 데이터 초기화»를 뺌
        want['this.persist('] -= 1
    if '_b3Save(' in T and '_b3Save(' not in TB:             # v33.450 여러 기기의 옛 값 되올림을 막음(§8-318) — 떠날 때 바탕 적기 하나 · 못 올린 것이 든 칸 표식 하나 · 지나온 옛 값의 지문(옛 판이 섞인 동안) 하나 · 켜는 사이 다른 탭이 저장한 것을 합쳐 다시 올리기 하나
        want['localStorage.setItem('] += 4
    ck('저장 · 서버를 부르는 자리 수 = 바탕과 같음(§8-287 이 관문에 더한 셋 · §8-305 의 하나만 빼고)', pn(T) == want, (want, pn(T)))
    # 1
    ck('1 카드 머리 색은 변수로 · 커서가 든 카드만 딥그린', '.bulk-stu-card:focus-within{' in T and 'background:var(--bh-bg)' in T)
    ck('1 저절로 가는 초점은 «2 적립 확정»에 안 감', '_nxF(' in T and not re.search(r"_nxF\([^)]*(적립|data-hk|mlg|onAccrue)", T))
    ck('1 Enter 를 누른 채로는 다음 단추가 안 눌림(_nxHold)', "e.repeat && (t.hasAttribute('data-nf')" in T and '_escSelf._nxHold(e)' in T)
    # 새 Enter 네 자리(점수 칸 · 하원 · 답 한 줄 · 이름 찾기)는 한글 조합 · 누른 채를 막음
    for nm, pat in (('1 점수 칸', r"onScoreKey: \(e\) => \{.{0,200}"), ('2 하원 창', r"ckEditKeyDn: \(\(e\)=>\{.{0,160}"), ('4 답 한 줄', r"onAqKey: \(\(e\) => \{.{0,200}"), ('4 이름 찾기', r"_aqFindKey\(e\)\{.{0,200}")):
        m = re.search(pat, T)
        g = m.group(0) if m else ''
        ck(nm + ' Enter = 한글 조합 중(229) · 누른 채(repeat) 막음', 'isComposing' in g and '229' in g and 'repeat' in g, g)
    ta = len(re.findall(r'<textarea[^>]*onkeydown', T)), len(re.findall(r'<textarea[^>]*onkeydown', TB))
    ck('줄글 칸(textarea)의 글쇠 처리는 안 늘어남(Enter = 줄바꿈 그대로)', ta[0] == ta[1], ta)
    # 2
    p = [re.sub(r'(<div) data-w="\w+"(?= data-(?:ck-list|ex-card))', r'\1', T).find(k) for k in ('data-ck-board="1"', '<div data-ck-list', '<div data-ex-card="1"', '<div id="ops-cal" class="cal-at"', 'data-ck-kio="1"')]
    ck('2 차례 = 관제 → 오늘 등하원 → 결석 예정 → 달력 → 학생 모드', p[0] > 0 and p == sorted(p), p)
    ck('2 하원 시각 = 글 칸 · Enter 저장 · 안내', 'data-ck-out-in="1"' in T and 'data-ck-bad="1"' in T and '<input type="time" value="{{ ckEditOutVal }}"' not in T)
    ck('2 폰 차례는 이름표(data-ckl)로 · main 전체를 뒤지는 :has() 는 안 늘어남', 'data-ckl="{{ ckLs }}"' in T and T.count('scroll-y:has([data-ck-list])') <= TB.count('scroll-y:has([data-ck-list])') and 'scroll-y:not(:has(' not in T)
    ck('2 고쳐 치면 빨간 안내가 바로 걷힘', "ckEditOut:(e&&e.target?e.target.value:''), ckEditBad:''" in T)
    ck('2 «취소» → «등원 지우기»', re.search(r'data-ck-clear="1"[^>]*>등원 지우기</button>', T))
    # 3
    m = re.search(r'data-st="\{\{ exNote\.st \}\}" style="([^"]*)"', T)
    ck('3 «학부모께 한마디» = 흰 카드', m and 'background:var(--surface-card)' in m.group(1) and '#0C4631' not in m.group(1), m and m.group(1))
    # 4
    ck('4 답 한 줄 칸 · 되돌리기 · 안내 접기 단추', all(x in T for x in ('id="exam-ans-quick"', 'data-aq-undo="1"', '{{ examGrade.helpLb }}')))
    # 5
    ov = lambda t: set(re.findall(r'position:fixed;inset:0;[^"]*?background:(rgba\([^)]*\))', t))
    ck('5 덮개 색 %d가지 → %d가지' % (len(ov(TB)), len(ov(T))), len(ov(T)) < len(ov(TB)) and 'background:rgba(18,28,22,.45);' in T, ov(T))
    cp = lambda t: set(re.sub(r'\{\{.*', '', re.sub(r'flex:none;', '', x)) for x in re.findall(r'<button[^>]*data-cp-btn="[^"]*"[^>]*style="([^"]*)"', t))
    ck('5 이미지 복사 단추 모양 가짓수가 줄어듦', len(cp(T)) < len(cp(TB)), (len(cp(TB)), len(cp(T))))
    ck('5 넓은 화면에서 «히즈클래스에 올리기»는 맨 왼쪽(늦게 떠도 복사 · 저장 · 닫기 자리가 안 밀림)', '[data-win-head] .nt-send { order:-1; }' in T)
    # 6
    ck('6 흐린 글자(--text-subtle)는 카드 안과 입력 안내에만', T.count('var(--text-subtle)') < TB.count('var(--text-subtle)') / 3, (TB.count('var(--text-subtle)'), T.count('var(--text-subtle)')))
    rt = lambda t: re.findall(r'--(?:text-subtle|text-muted|gray-500|gold-600|green-700|surface-card|border-subtle)\s*:\s*[^;}]+', t)
    ck('6 색 변수의 값은 그대로', rt(T) == rt(TB))
    # 7
    ck('7 «전체 적용» 0 → «반 전체에 넣기» · «빈 학생에게 복사»', T.count('>전체 적용</button>') == 0 and T.count('>반 전체에 넣기</button>') == 1 and T.count('>빈 학생에게 복사</button>') == 1)
    ck('7 «오늘 미입력» 0 → «일지 남음»', '오늘 미입력' not in T and T.count('일지 남음') >= 2)
    ck('7 «일지 남음» 색 셈을 한 번 더 돌지 않음', not re.search(r'dashUnenteredColor:[^\n]*_todayUnrec', T) and 'c9.due > 0' in T)
    ck('7 «PNG»만 적힌 단추 0', not re.search(r'>PNG</(button|x-import)>', T))
    ck('7 화면에 «가입코드» 안내 0', '가입코드 <b' not in T)
    # 8
    ck('8 채점 남은 시험 줄 · 글은 안 잘리고 줄바꿈', 'data-home-todo-row="gradeleft"' in T and 'word-break:keep-all;overflow-wrap:anywhere;">{{ homeData.gradeLeft.sub }}' in T)
    ck('8 찾기 창 빈 화면에 자주 쓰는 기능', 'data-gs-idle="1"' in T)
    ck('8 종합 카드 붙박이 · 전체를 뒤지는 div:has() 를 안 씀', '[data-prof-wrap]{overflow:clip' in T and 'div:has(>.prof-2col)' not in T)


# ───────── 함수만 떼어 돌리는 검사(node) — 앱의 로직 클래스를 통째로 불러 그 함수를 실제로 부름 ─────────
JS = r"""
const fs=require('fs'); const [,, fNew, fBase]=process.argv;
class DCLogic{ setState(p,cb){ const n=(typeof p==='function')?p(this.state):p; if(n) this.state=Object.assign({}, this.state, n); if(cb) cb(); } forceUpdate(){} }
const mem={}; const LS={getItem:(k)=>(k in mem?mem[k]:null),setItem:(k,v)=>{mem[k]=String(v);},removeItem:(k)=>{delete mem[k];}};
const els={}; const doc={ getElementById:(i)=>els[i]||null, querySelector:()=>null, querySelectorAll:()=>[], addEventListener(){}, removeEventListener(){}, createElement:()=>({style:{},setAttribute(){},appendChild(){}}), body:{appendChild(){}}, documentElement:{style:{}}, head:{appendChild(){}} };
const win={ innerWidth:1536, innerHeight:864, addEventListener(){}, removeEventListener(){}, localStorage:LS, matchMedia:()=>({matches:false}), document:doc };
function load(f){ const C=new Function('DCLogic','React','window','document','localStorage','navigator','setTimeout','clearTimeout','setInterval','clearInterval', fs.readFileSync(f,'utf8')+'\n;return Component;')(DCLogic, {createRef:()=>({current:null}), createElement:()=>null}, win, doc, LS, {userAgent:''}, ()=>0, ()=>{}, ()=>0, ()=>{});
  const o=Object.create(C.prototype); o.saved=[]; o.persist=(d)=>{o.saved.push(d);}; o._persistSoon=(d)=>{o.saved.push(d);}; o._jrMark=()=>{}; let u=0; o.uid=()=>'id'+(++u); return o; }
const N=load(fNew), B=load(fBase); const out={};
const strip=(x)=>JSON.parse(JSON.stringify(x,(k,v)=>((k==='t'||k==='inT'||k==='keyT'||k==='createdT')?undefined:v)));
const shape=(x)=>Array.isArray(x)?['[]'].concat(x.length?[shape(x[0])]:[]):(x&&typeof x==='object')?Object.keys(x).sort().reduce((o,k)=>{o[k]=shape(x[k]);return o;},{}):typeof x;
// 2 하원 시각
if(N._ckOutSave){ out.time={}; for(const [a,i] of [['1810','16:52'],['18:10','16:52'],['610','16:52'],['0610','16:52'],['6:10','16:52'],['6시 10분','16:52'],['99','16:52'],['24:30','16:52'],['','16:52'],['abc','16:52'],['1600','16:52'],['400','16:52'],['1861','16:52'],['930',''],['1810',''],['130','10:05'],['955','10:05'],['2155','10:05'],['1150','10:05'],['1130','11:40'],['610','09:10'],['611','09:10'],['430','12:00']]){
  N.saved=[]; N.state={ data:{checkins:{'s1|2026-12-23':{in:i,inT:5,t:5}}}, ckEditKey:'k', ckEditSid:'s1', ckEditDate:'2026-12-23', ckEditIn:i, ckEditOut:a, ckEditBad:'' }; N._ckOutSave();
  out.time[a+'|'+i]={ n:N.saved.length, out:N.saved.length?N.saved[0].checkins['s1|2026-12-23'].out:null, bad:!!N.state.ckEditBad, open:!!N.state.ckEditKey, nt:N.state.ckEditNt||'' }; }
  N.saved=[]; B.saved=[]; const st=()=>({ data:{checkins:{'s1|2026-12-23':{in:'16:52',inT:5,t:5}}}, ckEditKey:'k', ckEditSid:'s1', ckEditDate:'2026-12-23', ckEditIn:'16:52', ckEditOut:'18:10' });
  N.state=st(); N._ckOutSave(); B.state=st(); B.setCheckinEdit('s1','2026-12-23','16:52','18:10'); out.ckSame=JSON.stringify(strip(N.saved[0]))===JSON.stringify(strip(B.saved[0])); }
// 4 정답 칸 · 학생 답
const mk=(sub,amb)=>({ students:[], classes:[], exams:[], records:[], examSets:[{ id:'E1', name:'가상 모의고사', date:'2026-12-20', grade:'고2', questions:Array.from({length:45},(_,i)=>({no:i+1,key:(i%5)+1,pt:(i%4===0?3:2),group:(i<17?'듣기':'독해'),type:(i<17?'듣기':['빈칸','순서','어법'][i%3]),sub:(sub&&sub.indexOf(i+1)>=0)?1:0})), submissions:(amb?{s1:{answers:{3:2,7:1},amb:{3:[2,4],7:[1,5]}}}:{}) }] });
const S0=(d)=>({ data:d, activeExamSetId:'E1', examGradeStudentId:'s1', activeClassId:'C1' });
const EL=(v)=>({ value:v, _aqK:'E1|s1' });   // 칸은 그린 바로 뒤 학생 + 시험에 묶임
let seed=7; const rnd=(n)=>{ seed=(seed*1103515245+12345)%2147483648; return seed%n; };
if(N.examAnsQuick){ let bad=0, first=null, badShape=0; const M=(m)=>(m?m.t:'');
  for(let k=0;k<200;k++){ const amb=(k%5===0); const L=Array.from({length:45},()=>rnd(6)); const txt=L.map((x)=>((k%3===1&&x)?'①②③④⑤'[x-1]:String(x))).join('').replace(/(.{5})/g,(k%2?'$1 ':'$1'));
    N.saved=[]; N.state=S0(mk(null,amb)); els['exam-ans-quick']=EL(txt); N.examAnsQuick(); const x=N.saved[N.saved.length-1];
    B.state=S0(mk(null,amb)); B.saved=[]; if(amb){ [3,7].forEach((q)=>B.setExamAnswer(q, B.state.data.examSets[0].submissions.s1.answers[q])); } L.forEach((v,i)=>{ if(v) B.setExamAnswer(i+1,v); }); const y=B.saved[B.saved.length-1]||B.state.data;
    const nx=(d)=>{ const z=strip(d); (z.exams||[]).forEach((e)=>{e.id='-';}); Object.keys(z.examSets[0].submissions||{}).forEach((s)=>{ const sb=z.examSets[0].submissions[s]; if(sb.amb && !Object.keys(sb.amb).length) delete sb.amb; }); return JSON.stringify(z); };
    if(nx(x)!==nx(y)){ bad++; if(!first) first=[txt, nx(x).slice(-600), nx(y).slice(-600)]; } if(JSON.stringify(shape(strip(x)))!==JSON.stringify(shape(strip(y))) && !amb) badShape++; }
  out.quick={ bad, first, badShape };
  const run=(txt,sub,pre)=>{ N.saved=[]; N.state=S0(mk(sub)); if(pre) N.state.data.examSets[0].submissions={s1:{answers:pre}}; els['exam-ans-quick']=EL(txt); N._aqPrev=null; N.examAnsQuick(); const d=N.saved[N.saved.length-1]; return { n:N.saved.length, ans:d?d.examSets[0].submissions.s1.answers:null, msg:M(N.state.aqMsg), bad:!!(N.state.aqMsg||{}).bad }; };
  out.q38=run('12345'.repeat(7)+'123'); out.q47=run('12345'.repeat(9)+'12'); out.qmix=run('12가45'); out.qempty=run('  '); out.q9=run('12789'); out.qsub=run('12345'.repeat(9),[41,42]); out.qsubOk=run('12345'.repeat(8)+'서서345',[41,42]); out.qnum=run('1) 4 2) 2 3) 5 4) 1 5) 3');
  const pre={1:5,2:5}; const r9=run('12345'.repeat(9),null,pre); N.examAnsUndo(); out.undo=[r9.ans[1], N.state.data.examSets[0].submissions.s1.answers];
  // F1 되돌리기: 넣은 뒤 손으로 고치면 걷힘 · 학생이 바뀌면 걷힘 · 그대로면 됨
  const A1=()=>N.state.data.examSets[0].submissions.s1.answers; const E1=()=>N.state.data.examSets[0]; const same=()=>(N._aqSame?N._aqSame(N._aqPrev,E1(),N.state.examGradeStudentId):!!N._aqPrev);
  run('555',null,{1:1,10:2}); const u0=same(); N.setExamAnswer(7,4); const u1=same(); N._aqPrev=N._aqPrev||{e:'E1',s:'s1',answers:{1:1,10:2}}; N.examAnsUndo(); out.f1=[u0,u1,A1(),M(N.state.aqMsg)];
  run('555',null,{1:1,10:2}); N.setExamAnswer(7,4); N.setExamAnswer(7,4); out.f1b=same();
  run('555',null,{1:1,10:2}); N.state.examGradeOpen=true; if(N._aqBind) N._aqBind(); N.state=Object.assign({},N.state,{examGradeStudentId:'s2'}); if(N._aqBind) N._aqBind(); N.state=Object.assign({},N.state,{examGradeStudentId:'s1'}); if(N._aqBind) N._aqBind(); out.f1c=[same(), M(N.state.aqMsg)];
  // F2 치다 만 글: 학생 · 시험이 바뀌면 칸이 비고, 비기 전에 Enter 를 눌러도 넣지 않음
  N.state=S0(mk()); N.state.examGradeOpen=true; N._aqK=null; const el=els['exam-ans-quick']={value:''}; if(N._aqBind) N._aqBind(); el.value='1234'; if(N._aqBind) N._aqBind(); const f0=el.value;
  N.state=Object.assign({},N.state,{examGradeStudentId:'s2'}); N.saved=[]; N.examAnsQuick(); const f1=[N.saved.length, el.value]; el.value='1234'; el._aqK='E1|s1'; if(N._aqBind) N._aqBind(); out.f2=[f0, f1, el.value];
  // 치다 만 글을 비울 때만 한 줄 알림(넣은 뒤 넘어간 때는 없음 · 다음에 치면 걷힘)
  { const mv=(v,to)=>{ const d=mk(); d.classes=[{id:'C1',name:'가상 A반',students:[{id:'s1',name:'가온'},{id:'s2',name:'다온'}]}]; N._aqK=null; N._aqPrev=null; const e=els['exam-ans-quick']={value:''}; N.state=Object.assign(S0(d),{examGradeOpen:true}); if(N._aqBind) N._aqBind(); e.value=v; if(v[0]==='=') { e.value=v.slice(1); N.examAnsQuick(); if(N._aqBind) N._aqBind(); } N.state=Object.assign({},N.state,to); if(N._aqBind) N._aqBind(); if(N._aqBind) N._aqBind(); const m=M(N.state.aqMsg); N._aqCount({target:{value:'1'}}); return [m, M(N.state.aqMsg)]; };
    out.left=[ mv('12 345',{examGradeStudentId:'s2'}), mv('='+'12345'.repeat(9),{examGradeStudentId:'s2'}), mv('',{examGradeStudentId:'s2'}), mv('123',{activeExamSetId:'E2'}) ]; }
  // A2 서술형이 섞인 시험(9문항 · 5번 서술형)
  const r5=(txt)=>{ N.saved=[]; const d=mk([5]); d.examSets[0].questions.length=9; N.state=S0(d); els['exam-ans-quick']=EL(txt); N._aqPrev=null; N.examAnsQuick(); const z=N.saved[N.saved.length-1]; return { n:N.saved.length, ans:z?z.examSets[0].submissions.s1.answers:null, msg:M(N.state.aqMsg) }; };
  out.a2={}; ['12340123','123401234','1234서1234','12341234','123451234','1234서12','12340'].forEach((x)=>{ out.a2[x]=r5(x); });
  // 정답 칸(fillExamKeyQuick)이 바탕과 같은 것을 만드는가
  let kb=0, k1=null; const arg=(o,t)=>{ let g=null; o.state=S0(mk()); o._applyAcadKey=(r,k)=>{ g=[r,k]; }; els['exam-quick-key']={value:t}; o.fillExamKeyQuick(); return JSON.stringify([g,o.state.examPdfMsg||'']); };
  const KS=['42425 31245 서 3','42425','4242','1'.repeat(46),'1) 4 2) 2 3) 5 4) 1 5) 3','①②③④⑤','12345 서술 12345','','1. ④\n2. ②\n3. ③\n4. ①\n5. ⑤']; for(let k=0;k<200;k++) KS.push(Array.from({length:5+rnd(41)},()=>'12345서s0-x '[rnd(12)]).join(''));
  KS.forEach((t)=>{ const a=arg(N,t), b=arg(B,t); if(a!==b){ kb++; if(!k1) k1=[t,a.slice(0,300),b.slice(0,300)]; } }); out.key={ bad:kb, n:KS.length, first:k1 }; }
// 한 칸 누르기는 바탕과 같음
{ let bad=0; for(let k=0;k<100;k++){ const seq=Array.from({length:12},()=>[1+rnd(45),1+rnd(5)]); const go=(o)=>{ o.saved=[]; o.state=S0(mk()); seq.forEach((q)=>o.setExamAnswer(q[0],q[1])); const z=strip(o.saved[o.saved.length-1]); (z.exams||[]).forEach((e)=>{e.id='-';}); return JSON.stringify(z); }; if(go(N)!==go(B)) bad++; } out.tap=bad; }
// 8 채점 남은 시험(A3 · A4) · 1 «아직 안 올라갔어요»(A1) — 그리는 줄 안의 셈을 떼어 그대로 부름
const src=fs.readFileSync(fNew,'utf8'); const pick=(a,b)=>{ const i=src.indexOf(a); if(i<0) return null; return src.slice(i+a.length, src.indexOf(b,i)); };
{ const c0=pick('gradeLeft: ',', homeExamTodo:'); if(c0){ const td='2026.12.23'; N.today=()=>td; N._teachable=(s)=>!!s; const stu=(k)=>['a','b','c'].map((x)=>({id:k+x,name:'가상 '+k+x}));
  const es=(i,sb,o)=>Object.assign({ id:'X'+i, name:'가상 시험 '+i, date:'2026.12.2'+(i%4), questions:[{no:1,key:1,pt:2}], submissions:sb, createdT:Date.parse('2026-12-20'), keyT:Date.parse('2026-12-20') }, o||{});
  const g=(sets,exams)=>{ N._glM=null; N.state={ data:{ classes:[{id:'C1',name:'가상 A반',students:stu('p')},{id:'C2',name:'가상 B반',students:stu('q')}], examSets:sets, exams:exams||[], capSent:{}, records:[] }, activeClassId:'C1', view:'home' }; return (new Function('S','user','vis','return '+c0)).call(N, N.state, 'Joey', N.state.data.classes); };
  const T9=Date.parse('2026-12-22'); const one=(k)=>({[k]:{answers:{1:1},t:T9}});
  out.gl={ five:g([1,2,3,4,5].map((i)=>es(i,one('pa')))).count, two:g([es(1,Object.assign(one('pa'),one('qa')))]).count, empty:g([es(1,{pa:{answers:{},t:T9}})]).count, blank:g([es(1,{pa:{answers:{},amb:{},t:T9}})],[{id:'r',examSetId:'X1',studentId:'pa'}]).count, subj:g([es(1,{pa:{answers:{},subj:{1:1},t:T9}})]).count };
  g([1,2,3,4,5].map((i)=>es(i,one('pa')))); out.gl.shelf=N._shelfVals(Object.assign({},N.state,{view:'exams'})).cards.length; g([es(1,{pa:{answers:{},t:T9}})]); out.gl.shelfE=N._shelfVals(Object.assign({},N.state,{view:'exams'})).cards.map((x)=>x.gT); } }
{ const c1=pick('previewNotYet: ',',\n      queueProgress'); if(c1){ const f=(q,r)=>{ const S={ sendQueue:q, previewStudentId:'s1', activeClassId:'C1', bulk:{date:'2026.12.23'} }; const o=Object.create(N); o.recordFor=()=>r; return (new Function('S','data','return '+c1)).call(o,S,{}); };
  out.ny=[ f([], {mileageConfirmed:false}), f([{id:'s1'}], {}), f([], {mileageConfirmed:true}), f([], {attendance:'결석'}), f([], null) ]; } }
// 8 찾기 창
if(N._gsFeat){ N.state={currentUser:'관리자',data:{classes:[],students:[]},gsQuery:''}; try{ out.gsEmpty=(N._gsFeat('')||[]).length; out.gsAll=(N._gsFeat('',1)||[]).map((x)=>x.name); }catch(e){ out.gsErr=String(e); }
  try{ B.state=N.state; out.gsFee=[N._gsFeat('수강료').map((x)=>x.name), B._gsFeat('수강료').map((x)=>x.name)]; }catch(e){ out.gsErr2=String(e); } }
console.log(JSON.stringify(out));
"""


def node_path():
    try:
        import playwright
        for n in ('node.exe', 'node'):
            p = os.path.join(os.path.dirname(playwright.__file__), 'driver', n)
            if os.path.exists(p):
                return p
    except ImportError:
        pass
    return shutil.which('node')


def funcs():
    nd = node_path()
    if not nd:
        print('  건너뜀 함수 검사 — node 가 없음(playwright 를 깔면 함께 옴)')
        return
    tmp = tempfile.mkdtemp(prefix='his-ds286-')
    try:
        fs = [os.path.join(tmp, n) for n in ('new.js', 'base.js', 'run.js')]
        for f, s in zip(fs, (logic(T), logic(TB), JS)):
            open(f, 'w', encoding='utf-8', newline='\n').write(s)
        c = subprocess.run([nd, '--check', fs[0]], capture_output=True)
        ck('앱 로직 문법(node --check)', c.returncode == 0, c.stderr.decode('utf-8', 'replace'))
        bad = []
        for i, b in enumerate(re.findall(r'<script(?![^>]*(?:src=|type="(?:text/x-dc|application/json|__bundler))[^>]*)[^>]*>(.*?)</script>', T, re.S)):
            open(fs[1] + '.x.js', 'w', encoding='utf-8', newline='\n').write(b)
            if subprocess.run([nd, '--check', fs[1] + '.x.js'], capture_output=True).returncode:
                bad.append(i)
        ck('화면 틀 안 다른 스크립트 문법', not bad, bad)
        r = subprocess.run([nd, fs[2], fs[0], fs[1]], capture_output=True)
        if r.returncode:
            ck('함수만 떼어 돌리기', False, r.stderr.decode('utf-8', 'replace')[-400:])
            return
        o = json.loads(r.stdout.decode('utf-8').strip().split('\n')[-1])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    # 2
    t = o.get('time') or {}
    want = {'1810|16:52': '18:10', '18:10|16:52': '18:10', '610|16:52': '18:10', '0610|16:52': '18:10', '6:10|16:52': '18:10', '1810|': '18:10', '930|': '09:30'}
    ck('2 1810 · 18:10 · 610 · 0610 · 6:10 → 18:10 으로 저장(HH:MM 꼴)', t and all((t.get(k) or {}).get('out') == w for k, w in want.items()), {k: t.get(k) for k in want})
    no = ['99|16:52', '24:30|16:52', '|16:52', 'abc|16:52', '1600|16:52', '1861|16:52', '400|16:52']
    ck('2 99 · 24:30 · 빈칸 · 글자 · 등원보다 이름(1600 · 400) → 저장 0 · 창 그대로 · 안내', t and all((t.get(k) or {}).get('n') == 0 and t[k]['bad'] and t[k]['open'] for k in no), {k: t.get(k) for k in no})
    want = {'130|10:05': '13:30', '1150|10:05': '11:50', '2155|10:05': '21:55', '610|09:10': '18:10', '430|12:00': '16:30'}
    ck('2 오전 등원: 9시간 안이면 오후로 읽음(130 → 13:30) · 네 자리 밤 시각은 그대로', t and all((t.get(k) or {}).get('out') == w for k, w in want.items()), {k: t.get(k) for k in want})
    no = {'955|10:05': '2155', '1130|11:40': '2330', '611|09:10': '1811'}
    ck('2 오전 등원보다 이른 시각(955 · 1130)은 밤으로 저장하지 않고 «2155로 쳐 주세요»', t and all((t.get(k) or {}).get('n') == 0 and t[k]['bad'] and t[k].get('nt') == w for k, w in no.items()), {k: t.get(k) for k in no})
    ck('2 저장되는 등하원 기록 = 고치기 전 저장과 같은 값', o.get('ckSame') is True)
    # 4
    q = o.get('quick') or {}
    ck('4 무작위 45자 200줄: 한 줄로 넣은 기록 = 하나씩 누른 기록(답 · 점수 · 등급 · 유형 · 칸 이름)', q and q['bad'] == 0 and q['badShape'] == 0, q)
    g = lambda k: o.get(k) or {}
    ck('4 38자 → 38번까지만 · 뒤 7문항 그대로라고 알림', '38번까지 넣었어요 — 뒤 7문항' in g('q38').get('msg', '') and len(g('q38')['ans']) == 38, g('q38').get('msg'))
    ck('4 47자 → 남은 2글자를 알림', '2글자가 남아서' in g('q47').get('msg', ''), g('q47').get('msg'))
    ck('4 읽을 수 없는 글자 · 6~9 · 빈 줄 → 아무것도 안 넣음', all(g(k).get('n') == 0 and g(k).get('bad') for k in ('qmix', 'qempty', 'q9')), [g(k) for k in ('qmix', 'qempty', 'q9')])
    ck('4 서술형 자리까지 숫자로 다 친 줄 → 넣지 않고 알림 · «서»면 넣음', g('qsub').get('n') == 0 and '2글자 많아요' in g('qsub').get('msg', '') and g('qsubOk').get('n') == 1 and '41' not in g('qsubOk')['ans'], [g('qsub'), g('qsubOk').get('msg')])
    ck('4 «1) 4 2) 2» 꼴도 읽음', (g('qnum').get('ans') or {}) == {'1': 4, '2': 2, '3': 5, '4': 1, '5': 3}, g('qnum'))
    ck('4 되돌리기 = 넣기 직전 답', o.get('undo') == [1, {'1': 5, '2': 5}], o.get('undo'))
    ck('4 되돌리기: 넣은 뒤 다른 답을 고치면 걷히고 눌러도 안 덮음', o.get('f1') and o['f1'][0] is True and o['f1'][1] is False and o['f1'][2] == {'1': 5, '2': 5, '3': 5, '7': 4, '10': 2}, o.get('f1'))
    ck('4 되돌리기: 다른 학생에 다녀오면 걷힘 · 옛 안내도 걷힘', o.get('f1c') == [False, ''], o.get('f1c'))
    ck('4 치다 만 글은 학생이 바뀌면 비고, 그 전에 Enter 를 눌러도 저장 0', o.get('f2') == ['1234', [0, ''], ''], o.get('f2'))
    ck('4 치다 만 글을 비울 때 «○○에게 치던 N글자는 넣지 않았어요» · 넣고 넘어간 때는 없음 · 다음에 치면 걷힘', o.get('left') == [['가온에게 치던 5글자는 넣지 않았어요', ''], ['', ''], ['', ''], ['앞 시험에 치던 3글자는 넣지 않았어요', '']], o.get('left'))
    a2 = o.get('a2') or {}
    w = {'1': 1, '2': 2, '3': 3, '4': 4}
    x9 = {'12340123': dict(w, **{'7': 1, '8': 2, '9': 3}), '123401234': dict(w, **{'6': 1, '7': 2, '8': 3, '9': 4}), '1234서1234': dict(w, **{'6': 1, '7': 2, '8': 3, '9': 4}), '12341234': dict(w, **{'6': 1, '7': 2, '8': 3, '9': 4}), '1234서12': dict(w, **{'6': 1, '7': 2}), '12340': w}
    ck('4 서술형 섞인 시험: 글자 수 = 전체 문항일 때만 자리 맞춤 · 나머지는 객관식만 차례로(12340123 = 6번 빈 답)', a2 and all((a2.get(k) or {}).get('ans') == v for k, v in x9.items()) and a2['123451234']['n'] == 0, a2)
    k = o.get('key') or {}
    ck('4 정답 칸(빠른 입력) %d줄이 고치기 전과 같은 결과' % k.get('n', 0), k and k['bad'] == 0, k)
    ck('4 답 한 칸 누르기 = 고치기 전과 같음', o.get('tap') == 0, o.get('tap'))
    # 8
    ny = o.get('ny')
    ck('1 «학부모 앱에는 아직 안 올라갔어요» = 어느 길로 연 창이든 적립 확정 전이면(결석 · 확정 · 기록 없음은 안 나옴)', ny == [True, True, False, False, False], ny)
    gl = o.get('gl') or {}
    ck('8 채점 남은 시험 = 선반 세 장을 넘어도 모두 셈 · 두 반이 본 한 시험은 1개', gl.get('five') == 5 and gl.get('two') == 1 and gl.get('shelf') == 3, gl)
    ck('8 답이 하나도 없는 빈 제출은 안 셈 · 스캔으로 «모두 빈칸»인 학생과 서술형만 채점한 학생은 셈', gl.get('empty') == 0 and gl.get('blank') == 1 and gl.get('subj') == 1 and gl.get('shelfE') == ['채점 0/3'], gl)
    ck('8 찾기 창 빈 화면 = 이미 있는 기능 여섯 이상 · 검색 결과는 그대로', len(o.get('gsAll') or []) >= 6 and o.get('gsEmpty') == 0 and o.get('gsFee') and o['gsFee'][0] == o['gsFee'][1], [o.get(x) for x in ('gsAll', 'gsEmpty', 'gsFee', 'gsErr', 'gsErr2')])


# ───────── 화면 검사(가짜 자료 · 클라우드 막음) ─────────
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        path = self.path.split('?')[0]
        b = NEW if path == '/index.html' else (BASE if path == '/index.base.html' else None)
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
# 화요일 17:40 · 두 반(17:00~19:00) · 학생 5명 · 45문항 시험 하나(가상 A반 1명만 채점)
SEED = r"""()=>{ const L=window.__L, d=JSON.parse(JSON.stringify(L.state.data)), td=L.today();
  d.staff={}; d.notices={}; d.reports=[]; d.records=[]; d.exams=[]; d.monthlyComments={}; d.checkins={}; d.noShowExcused={}; d.sessions={}; d.mkup={};
  d.closedDays={}; d.leftStudents=[]; d.deletedStudents=[]; d.counsels=[]; d.alertBlock={}; d.bulkDrafts={};
  const sch={days:['화'],times:{'화':{start:'17:00',end:'19:00'}},start:'17:00',end:'19:00'};
  const S=(id,nm,n)=>({id:id,name:nm,registeredAt:'2025.03.02',school:'가상고등학교',grade:'2',intake:{parentContact:'010-0000-'+n}});
  d.classes=[
    {id:'C1',name:'가상 A반',owner:'가상쌤',schedule:sch,students:[S('s1','김가람','1101'),S('s2','박나래','1102'),S('s3','이다온','1103')]},
    {id:'C2',name:'가상 B반',owner:'가상쌤',schedule:sch,students:[S('s4','최라온','1104'),S('s5','한마루','1105')]}];
  d.checkins['s1|'+td]={in:'16:52',t:Date.now(),inT:Date.now()};
  const qs=[]; for(let i=1;i<=45;i++) qs.push({no:i,key:(i%5)+1,pt:(i%4===0?3:2),group:(i<=17?'듣기':'독해'),type:(i<=17?'듣기':'빈칸')});
  const a={}; qs.forEach((q)=>{a[q.no]=q.key;});
  d.examSets=[{id:'E1',name:'가상 모의고사',date:td,grade:'고2',questions:qs,submissions:{s1:{answers:a,t:Date.now(),score:100,pct:100,grade:1,wrongTypes:[]}},createdT:Date.now(),keyT:Date.now()}];
  L.setState({data:d,currentUser:'관리자',schedTeacher:'',status:'',activeClassId:'C1'}); const g=document.getElementById('cloud-gate'); if(g)g.remove(); }"""
GO = """(c)=>{const L=window.__L; L.setState({activeClassId:c}); const e=[...document.querySelectorAll('nav button')].filter(x=>x.offsetParent&&['학생일지','일지 쓰기','학생 일지'].includes(x.textContent.trim())); if(e.length)e[e.length-1].click(); else L.openBulk(); }"""


def boot(b, port, page='index.html', w=1536, h=864, bulk=None, st=None):
    c = b.new_context(viewport={'width': w, 'height': h}, locale='ko-KR', timezone_id='Asia/Seoul', service_workers='block', accept_downloads=True)
    c.route(re.compile(r'https://[^/]*supabase\.co/.*'), lambda r: r.abort())
    p = c.new_page(); p.set_default_timeout(8000); p.errs = []; p.clicks = 0
    p.on('pageerror', lambda e: p.errs.append(str(e)[:200]))
    p.on('dialog', lambda d: d.accept())
    p.clock.install(time='2026-12-22T17:40:00+09:00')
    p.goto('http://127.0.0.1:%d/%s' % (port, page)); p.wait_for_timeout(3000)
    for _ in range(12):
        if p.evaluate(FIBER):
            break
        p.wait_for_timeout(500)
    p.evaluate(SEED); p.wait_for_timeout(900)
    if bulk:
        p.evaluate(GO, bulk); p.wait_for_timeout(1500)
    if st:
        p.evaluate("(s)=>window.__L.setState(s)", st); p.wait_for_timeout(1300)
    return p


def tap(p, loc, wait=600):
    loc.click(); p.clicks += 1; p.wait_for_timeout(wait)


AT = "()=>{ const a=document.activeElement; if(!a) return ''; return a.id || (a.hasAttribute('data-attask-box')?'확인창':'') || (a.hasAttribute('data-ck-out-in')?'하원칸':'') || (a.hasAttribute('data-aq-find')?'찾기':'') || (a.hasAttribute('data-save-btn')?'1 저장':'') || (a.querySelector&&a.querySelector('[data-send-cnt]')?'3 카톡':'') || (a.tagName==='TEXTAREA'?('글칸 '+((a.closest('[data-bulk-sid]')||{getAttribute(){return '';}}).getAttribute('data-bulk-sid'))):'') || (a.innerText||'').trim().slice(0,12) || a.tagName; }"


GRN = lambda v: v == '#0C4631' or v.replace(' ', '').startswith('linear-gradient(180deg,#1D4E37')      # 딥그린 머리 = 단색이거나 안쪽 3D 의 새틴 초록


def u1(b, port):
    p = boot(b, port, bulk='C1')
    hd = "()=>[...document.querySelectorAll('.bulk-stu-card')].map((e)=>getComputedStyle(e).getPropertyValue('--bh-bg').trim())"
    h0 = p.evaluate(hd); p.locator('[data-bulk-sid="s2"] textarea[data-daily-field]').first.focus(); p.wait_for_timeout(300); h1 = p.evaluate(hd)
    ck('1 커서가 없으면 딥그린 머리 0 · 쓰는 학생 카드 하나만 딥그린', len(h0) == 3 and sum(map(GRN, h0)) == 0 and sum(map(GRN, h1)) == 1, (h0, h1))
    p.evaluate("()=>{ if(document.activeElement) document.activeElement.blur(); window.scrollTo(0,0); }"); p.clicks = 0
    tap(p, p.get_by_role('button', name='점수 일괄 입력').first); n = p.locator('[id^="qs-"]').count(); tr = [p.evaluate(AT)]
    for i in range(n):
        p.keyboard.type(str(10 + i % 10)); p.keyboard.press('Enter'); p.wait_for_timeout(60)
    p.wait_for_timeout(300); tr.append(p.evaluate(AT)); p.keyboard.press('Enter'); p.wait_for_timeout(600); tr.append(p.evaluate(AT))
    for i in range(3):
        p.keyboard.type('잘했어요'); p.keyboard.press('Control+Enter'); p.wait_for_timeout(500)
    tr.append(p.evaluate(AT)); p.keyboard.press('Enter'); p.wait_for_timeout(1000); tr.append(p.evaluate(AT))
    ask = p.locator('[data-attask-go="1"]').count(); rec = "()=>(window.__L.state.data.records||[]).length"
    if ask:
        for _ in range(3):
            p.keyboard.press('Enter'); p.wait_for_timeout(200)
        ck('1 출석 확인 창에서 Enter 를 눌러도 저장 0 · 창 그대로', p.evaluate(rec) == 0 and p.locator('[data-attask-go="1"]').count() == 1)
        tap(p, p.locator('[data-attask-go="1"]'), 1500)
    for _ in range(3):
        p.keyboard.press('Enter'); p.wait_for_timeout(200)
    ml = "()=>JSON.stringify((window.__L.state.data.records||[]).map((r)=>r.mileage||0))"
    m0 = p.evaluate(ml); tap(p, p.get_by_role('button', name=re.compile(r'^2 ?적립')).first, 1500); tr.append(p.evaluate(AT))
    ck('1 손 잇기: 완료 → 첫 학생 글칸 → … → 1 저장 → 확인 창 → (적립 확정은 손으로) → 3 카톡', tr[1:] == ['완료', '글칸 s1', '1 저장', '확인창' if ask else tr[4], '3 카톡'], tr)
    ck('1 점수 창 열기부터 적립까지 클릭 3번 · 저장 3명', p.clicks == 3 and p.evaluate(rec) == 3, (p.clicks, p.evaluate(rec), m0))
    ck('1 화면 오류 0', not p.errs, p.errs); p.context.close()


def u2(b, port):
    st = {'view': 'schedule', 'scheduleSeg': 'stu', 'schedTop': 'cal', 'schedSeg': ''}
    Y = "()=>{ const y=(s)=>{ const e=[...document.querySelectorAll(s)].find((x)=>x.getClientRects().length); return e?Math.round(e.getBoundingClientRect().top+(document.querySelector('main.scroll-y')||{scrollTop:0}).scrollTop):-1; }; return {list:y('[data-ck-list]'), cal:y('#ops-cal'), over:document.documentElement.scrollWidth-innerWidth}; }"
    o = []
    for page in ('index.html', 'index.base.html'):
        p = boot(b, port, page, st=st); o.append(p.evaluate(Y)); p.context.close()
    ck('2 오늘 등하원이 달력보다 위 · 첫 줄이 %d → %d 로 올라옴 · 가로 넘침 0' % (o[1]['list'], o[0]['list']), 0 < o[0]['list'] < min(o[0]['cal'], o[1]['list']) and o[0]['over'] <= 0, o)
    p = boot(b, port, st=st); OUT = "()=>((window.__L.state.data.checkins['s1|'+window.__L.today()]||{}).out||'')"
    tap(p, p.locator('[data-ck-list]').get_by_role('button', name='하원 입력').first); a = p.evaluate(AT)
    p.keyboard.type('99'); p.keyboard.press('Enter'); p.wait_for_timeout(400); bad = p.locator('[data-ck-bad]').count(); o1 = p.evaluate(OUT)
    p.keyboard.type('6'); p.wait_for_timeout(400); bad2 = p.locator('[data-ck-bad]').count()
    p.keyboard.press('Control+a'); p.keyboard.type('610'); p.keyboard.press('Enter'); p.wait_for_timeout(600)
    ck('2 하원 창: 열면 커서 · 99 는 안내만 · 고쳐 치면 안내가 걷힘 · 610 Enter = 18:10 · 클릭 1번', a == '하원칸' and (bad, o1, bad2) == (1, '', 0) and p.evaluate(OUT) == '18:10' and p.locator('[data-ck-out-in]').count() == 0 and p.clicks == 1, (a, bad, o1, bad2, p.evaluate(OUT), p.clicks))
    ck('2 화면 오류 0', not p.errs, p.errs); p.context.close()
    H = "()=>[...document.querySelectorAll('[data-ck-out]')].filter((e)=>e.getClientRects().length).map((e)=>Math.round(e.getBoundingClientRect().height))"
    p = boot(b, port, st={'view': 'admin', 'adminSeg': 'checkin'}); x = p.evaluate(H); ck('2 원장님 등하원 판 «하원 입력» 높이 24 이상', x and min(x) >= 24, x); p.context.close()
    p = boot(b, port, w=390, h=800, st=st); x = p.evaluate(Y); ck('2 폰(390) 가로 넘침 0', x['over'] <= 0, x); p.context.close()


def u3(b, port):
    p = boot(b, port)   # 한마디 칸은 그 학생의 시험 기록이 있어야 나옴
    p.evaluate("()=>{ const L=window.__L, d=JSON.parse(JSON.stringify(L.state.data)); d.exams=[{id:'e1',examSetId:'E1',studentId:'s1',category:'모의고사',title:'가상 모의고사',date:L.today(),score:'100',total:'100',grade:'1',wrongTypes:[]}]; L.setState({data:d,view:'exams',examStudentId:'s1'}); }"); p.wait_for_timeout(1300)
    x = p.evaluate("()=>[...document.querySelectorAll('[data-exnote-cap]')].filter((e)=>e.getClientRects().length).map((e)=>{ const c=getComputedStyle(e.closest('[data-st]')); return c.backgroundImage==='none'?c.backgroundColor:c.backgroundImage; })")
    ck('3 «학부모께 한마디» 바탕 = 흰색(안쪽 3D 부터는 다른 판과 같은 밝은 판)', x and all(i == 'rgb(255, 255, 255)' or i.endswith('rgb(255, 254, 251), rgb(252, 249, 240))') for i in x), x); ck('3 화면 오류 0', not p.errs, p.errs); p.context.close()


def u4(b, port):
    p = boot(b, port, st={'view': 'exams', 'activeExamSetId': 'E1', 'examGradeOpen': True, 'examStep': 'grade', 'examGradeStudentId': None})
    ck('4 정답이 다 찬 시험: 긴 안내 0 · «정답 넣는 법» 단추', p.locator('[data-qk-hint]').count() == 0 and p.get_by_text('정답 넣는 법', exact=True).count() == 1)
    p.locator('[data-aq-find]').focus(); ANS = "(s)=>{ const q=window.__L.state.data.examSets[0].submissions[s]; return q?[Object.keys(q.answers).length,q.score]:[0,0]; }"
    for sid, nm in (('s2', '박나래'), ('s3', '이다온')):
        p.keyboard.type(nm); p.keyboard.press('Enter'); p.wait_for_timeout(500); a = p.evaluate(AT)
        p.keyboard.type('23451' * 9); p.keyboard.press('Enter'); p.wait_for_timeout(600); z = p.evaluate(ANS, sid)
        ck('4 %s: 이름 Enter → 45자 Enter → 45문항 저장(100점) · 클릭 0 · 커서는 이름 칸으로' % nm, a == 'exam-ans-quick' and z == [45, 100] and p.evaluate(AT) == '찾기' and p.clicks == 0, (a, z, p.evaluate(AT)))
    p.locator('[data-aq-undo]').click(); p.wait_for_timeout(400); ck('4 되돌리기 → 넣기 전(0문항)', p.evaluate(ANS, 's3')[0] == 0, p.evaluate(ANS, 's3'))
    ME = "()=>{ const q=document.getElementById('exam-ans-quick'), m=document.querySelector('[data-aq-msg]'); return [q?q.value:null, m?m.innerText.trim():'', !!document.querySelector('[data-aq-undo]')]; }"
    p.locator('#exam-ans-quick').focus(); p.keyboard.type('12345'); p.evaluate("()=>window.__L.setState({examGradeStudentId:'s2'})"); p.wait_for_timeout(500); x = p.evaluate(ME); b2 = p.evaluate(ANS, 's2')
    ck('4 치다가 학생이 바뀌면: 칸이 비고 «이다온에게 치던 5글자는 넣지 않았어요» · 되돌리기 없음 · 답 그대로', x == ['', '이다온에게 치던 5글자는 넣지 않았어요', False] and b2 == [45, 100] and p.evaluate(ANS, 's3')[0] == 0, (x, b2))
    p.locator('#exam-ans-quick').focus(); p.keyboard.type('2'); p.wait_for_timeout(300); x = p.evaluate(ME); ck('4 다음에 치면 그 줄이 걷힘', x[:2] == ['2', ''], x)
    ck('4 화면 오류 0', not p.errs, p.errs); p.context.close()
    p = boot(b, port, w=390, h=800, st={'view': 'exams', 'activeExamSetId': 'E1', 'examGradeOpen': True, 'examStep': 'grade', 'examGradeStudentId': 's2'})
    x = p.evaluate("()=>{ const e=document.getElementById('exam-ans-quick'); if(!e) return null; const g=getComputedStyle(e), c=document.createElement('canvas').getContext('2d'); c.font=g.fontWeight+' '+g.fontSize+' '+g.fontFamily; return [Math.ceil(c.measureText(e.placeholder).width), Math.floor(e.clientWidth-parseFloat(g.paddingLeft)-parseFloat(g.paddingRight)), e.placeholder]; }")
    ck('4 폰 390: 답 칸의 안내 글이 안 잘림', x and x[0] <= x[1], x); p.context.close()


def u5(b, port):
    J = "()=>{ const m=document.querySelector('[data-nc-modal]'); const B=[...m.querySelectorAll('button')].filter((b)=>['이미지 복사','PNG 저장','닫기'].some((t)=>(b.innerText||'').indexOf(t)>=0)).map((b)=>{const r=b.getBoundingClientRect();return [Math.round(r.top),Math.round(r.height)];}); return {ov:getComputedStyle(m).backgroundColor, b:B, over:m.scrollWidth-m.clientWidth}; }"
    for w, h in ((1536, 864), (1280, 800), (390, 800)):
        p = boot(b, port, w=w, h=h, bulk='C1'); p.evaluate("()=>{const L=window.__L; L.setState((s)=>({ncOpen:true,nc:(s.nc||L._ncDef())}));}"); p.wait_for_timeout(900); x = p.evaluate(J)
        ck('5 반 공지 %d: 옅은 덮개 · 단추 셋 높이 36 · 한 줄 · 넘침 0' % w, x['ov'] == 'rgba(18, 28, 22, 0.45)' and len(x['b']) == 3 and all(i[1] == 36 for i in x['b']) and len(set(i[0] for i in x['b'])) == 1 and x['over'] <= 0 and not p.errs, (x, p.errs)); p.context.close()


def u6(b, port):
    C = """()=>{ const t=document.createElement('i'); t.style.color='var(--text-subtle)'; document.body.appendChild(t); const c=getComputedStyle(t).color; t.remove(); let n=0; const w=document.createTreeWalker(document.body,4); while(w.nextNode()){ const s=w.currentNode, e=s.parentElement; if(!s.data.trim()||!e||e.closest('[data-cardfont],script,style')||!e.getClientRects().length) continue; if(getComputedStyle(e).color===c) n++; } return n; }"""
    for nm, st in (('일간', None), ('일정·등하원', {'view': 'schedule', 'scheduleSeg': 'stu', 'schedTop': 'cal', 'schedSeg': ''}), ('학생관리', {'view': 'admin', 'adminSeg': 'student'})):
        o = []
        for page in ('index.html', 'index.base.html'):
            p = boot(b, port, page, bulk=None if st else 'C1', st=st); o.append(p.evaluate(C)); p.context.close()
        ck('6 %s: 흐린 글자 %d → %d' % (nm, o[1], o[0]), o[0] == 0, o)


def u7(b, port):
    p = boot(b, port, bulk='C1'); tx = p.evaluate("()=>document.body.innerText")
    ck('7 일간: «반 전체에 넣기» 있음 · «전체 적용» 없음', '반 전체에 넣기' in tx and '전체 적용' not in tx); p.context.close()
    J = "()=>[...document.querySelectorAll('main *')].filter((e)=>e.childElementCount===0&&e.getClientRects().length&&getComputedStyle(e).textOverflow==='ellipsis'&&e.scrollWidth>e.clientWidth+1).length"
    o = []
    for page in ('index.html', 'index.base.html'):
        p = boot(b, port, page, w=1280, h=800, st={'view': 'admin', 'adminSeg': 'student'}); o.append(p.evaluate(J)); p.context.close()
    ck('7 학생관리에서 잘린 글 %d → %d' % (o[1], o[0]), o[0] == 0 or o[0] < o[1], o)
    p = boot(b, port, st={'view': 'admin', 'adminSeg': 'overview'}); tx = p.evaluate("()=>document.body.innerText"); ck('7 한눈에: «일지 남음» · «오늘 미입력» 0', '일지 남음' in tx and '오늘 미입력' not in tx); p.context.close()


def u8(b, port):
    p = boot(b, port, st={'currentUser': '가상쌤', 'view': 'home'})
    r = p.locator('[data-home-todo-row="gradeleft"]'); tx = r.first.inner_text() if r.count() else ''
    ck('8 선생님 오늘: «채점 남은 시험 1개»(A반 1/3)', '채점 1/3' in tx and '1개' in tx, tx)
    if r.count():
        r.first.click(); p.wait_for_timeout(1500); ck('8 누르면 그 반 성적으로', p.evaluate("()=>window.__L.state.activeClassId+'|'+window.__L.state.view") == 'C1|exams')
    p.evaluate("()=>window.__L.setState({view:'home',examGradeOpen:false,gsOpen:true,gsQuery:''})"); p.wait_for_timeout(600)
    n = p.locator('[data-gs-idle] [data-gs-row]').count(); ck('8 찾기 창 빈 화면에 기능 여섯 줄', n == 6, n)
    ck('8 화면 오류 0', not p.errs, p.errs); p.context.close()
    H = "()=>[...document.querySelectorAll('.home-cls-row')].filter((e)=>e.getClientRects().length).map((e)=>Math.round(e.getBoundingClientRect().height))"
    o = []
    for page in ('index.html', 'index.base.html'):
        p = boot(b, port, page, w=1280, h=800, st={'currentUser': '가상쌤', 'view': 'home'}); o.append(p.evaluate(H)); p.context.close()
    ck('8 오늘 반 줄 높이 %s → %s' % (o[1], o[0]), o[0] and sum(o[0]) <= sum(o[1]), o)
    p = boot(b, port, w=390, h=800, st={'currentUser': '가상쌤', 'view': 'home'})
    p.evaluate("()=>{ const L=window.__L, d=JSON.parse(JSON.stringify(L.state.data)); d.examSets[0].name='2026학년도 가상고등학교 2학년 1학기 기말고사 대비 실전 모의평가'; L.setState({data:d}); }"); p.wait_for_timeout(700)
    x = p.evaluate("()=>{ const e=document.querySelector('[data-home-todo-row=\"gradeleft\"]'); if(!e) return null; e.scrollIntoView({block:'center'}); const r=e.getBoundingClientRect(); return [e.innerText.includes('실전 모의평가'), [e,...e.querySelectorAll('*')].filter((z)=>z.scrollWidth>z.clientWidth+1&&getComputedStyle(z).display!=='inline').length, r.left>=0&&r.right<=innerWidth]; }")
    if os.environ.get('HIS_SHOT'):
        p.wait_for_timeout(300); p.screenshot(path=os.environ['HIS_SHOT'])
    ck('8 폰 390: 긴 시험 이름이 잘리지 않고 줄바꿈', x == [True, 0, True], x); p.context.close()
    p = boot(b, port, st={'profileStudentId': 's1'}); x = p.evaluate("()=>{ const e=document.querySelector('.prof-side'); return e?getComputedStyle(e).position:''; }")
    ck('8 종합 카드 오른쪽 단이 붙박이', x == 'sticky', x); p.context.close()


def ui():
    from playwright.sync_api import sync_playwright
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    with sync_playwright() as pw:
        b = pw.chromium.launch(args=['--disable-audio-output'])
        try:
            for i, f in enumerate((u1, u2, u3, u4, u5, u6, u7, u8), 1):
                if str(i) in A.only.split(','):
                    try:
                        f(b, srv.server_address[1])
                    except Exception as ex:
                        ck('%d 번 화면 검사가 끝까지 돌지 못함' % i, False, repr(ex))
        finally:
            b.close()
    srv.shutdown()


if __name__ == '__main__':
    print('바탕과 견줌: %s' % (A.base or BASE_REV))
    static()
    funcs()
    if not A.static:
        ui()
    n = [x for x, y in R if not y]
    print('  %d개 중 실패 %d%s' % (len(R), len(n), ' (글 · 함수만 봄 · 화면 검사는 안 돌림)' if A.static else ''))
    sys.exit(1 if n else 0)
