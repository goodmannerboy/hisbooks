# -*- coding: utf-8 -*-
"""
v33.427 에서 고친 것이 그대로인가 (his-err285 · §8-285)
------------------------------------------------------
  E1 점수 일괄 입력 — 창을 열고 바로 17 을 치면 첫 학생 점수(예전: «문법 만점» 20 이 2017 로 바뀜)
  E2 일간 점수 칸   — 빈 곳을 누르면 점수 칸으로 · 끄기는 스위치와 이름 둘레에서만 · «100» 이 안 잘림
  E3 키오스크 번호   — «번호 다시 누르기» · 15초 뒤 처음으로 · 누르다 만 숫자는 10초 뒤 비움 · 틀린 번호 글 3초 · 대기 화면 글은 그대로
  E5 출석 확인 창   — 안내 글이 실제로 저장되는 값(미리 골라진 값)과 맞음
  E4 글꼴 — 앱 화면은 Pretendard · 그림으로 나가는 카드(data-cardfont)는 예전 글꼴 그대로

    py _check/his-err285.py --static               # 브라우저 없이 글만(1초)
    py _check/his-err285.py                        # 글 + 화면(2~3분)
    py _check/his-err285.py --only e1,e3           # 고른 것만(e1 · e2 · e2w = «100/100» 폭 · e3 · e4 · e5)
    py _check/his-err285.py --file <index.html>    # 다른 판을 검사(고치기 전 판 = 실패해야 맞음)
    py _check/his-err285.py --base <index.html>    # 견줄 바탕(안 주면 git 01dcd4b 의 index.html)

실제 클라우드에는 아무것도 보내지 않는다(Supabase 요청은 가로채 막음). 이름 · 번호는 모두 가짜.
"""
import argparse, functools, http.server, io, json, os, re, socketserver, subprocess, sys, threading

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace', line_buffering=True)
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BASE_REV = '01dcd4b'   # 고치기 전
BASE_VER = 'v33.426'
ATT = '아래에서 고른 대로 학부모 리포트에 나갑니다. 온 학생은 «출석 맞음»을 눌러 주세요.'
ap = argparse.ArgumentParser()
ap.add_argument('--static', action='store_true')
ap.add_argument('--file', default=os.path.join(ROOT, 'index.html'))
ap.add_argument('--base')
ap.add_argument('--only', default='e1,e2,e2w,e3,e4,e5')
A = ap.parse_args()
NEW = open(A.file, 'rb').read()
R, SK = [], []


def ck(name, cond, info=''):
    R.append(bool(cond))
    print('  %s %s%s' % ('OK  ' if cond else '실패', name, '' if cond or info == '' else ' — ' + str(info)[:400]))


def skip(name, why):
    SK.append(name)
    print('  건너뜀 %s — %s' % (name, why))


def base_bytes():
    if A.base:
        return open(A.base, 'rb').read()
    return subprocess.run(['git', '-C', ROOT, 'show', BASE_REV + ':index.html'], capture_output=True, check=True).stdout


def tpl(b):
    ln = b.decode('utf-8').split('\n')[216]
    return json.JSONDecoder().raw_decode(ln[ln.index('>') + 1:])[0]


# ───────── 글만 보는 검사 ─────────
def static():
    s = NEW.decode('utf-8')
    t = tpl(NEW)
    v = re.findall(r'cg-version[^>]*>\s*(v33\.\d+)', t)
    ck('판 번호 = 새 번호 여섯 곳 이상 · 옛 번호(%s) 0' % BASE_VER, len(v) >= 1 and s.count(v[0]) >= 6 and s.count(BASE_VER) == 0, [v, s.count(BASE_VER)])
    # E1
    tot = re.search(r'<input[^>]*value="\{\{ col\.tot \}\}"[^>]*>', t).group(0)
    sc = re.search(r'<input[^>]*id="\{\{ c\.id \}\}"[^>]*>', t).group(0)
    ck('E1 만점 칸은 창이 열릴 때 커서를 받지 않음', 'data-ovl-skip' in tot and "hasAttribute('data-ovl-skip')" in t, tot[:120])
    ck('E1 만점 · 점수 칸 = 초점이 오면 전체 선택 · .sx-in 테', all('.onFocus }}"' in x and 'class="sx-in"' in x for x in (tot, sc)) and t.count('=> this._selOnFocus(e)') >= 2)   # v33.428 은 일간 카드 점수 칸도 씀(3곳)
    ck('E1 · E2 전체 선택은 한 번만(떠나거나 치면 뗌) · 손가락 기기에서는 안 함', "['click', 'blur', 'input', 'keydown']" in t and "|| this._coarse()) return; t.select()" in t and "if (!this._coarse()) i.select()" in t)
    ck('E1 치는 학생 줄이 보임(data-qs-row)', '<div data-qs-row="1">' in t and '[data-qs-row]:focus-within{' in t)
    # E2
    ck('E2 점수 타일은 _testTap 을 거침 · 스위치 표시', 'onClick: (e) => this._testTap(e, on, stu.id, k)' in t and 'data-tt-sw="1"' in t)
    ck('E2 점수 칸 34px(늘린 4px 은 스위치 쪽 빈틈)', 'padding:0;width:34px;margin-left:-4px;' in t)
    # E3
    ck('E3 «번호 다시 누르기» 단추', '<button data-ksame-back="1" onclick="{{ kSameBack }}"' in t and '번호 다시 누르기' in t)
    ck('E3 15초 시계 하나 · 이름 · 돌아가기 · 나가기에서 끔', '}, 15000); }' in t and t.count('clearTimeout(this._sameT)') == 4, t.count('clearTimeout(this._sameT)'))
    ck('E3 저절로 돌아간 뒤 0.6초는 숫자판을 안 받음', 'if(!exit && this._kPadHold(ft)) return;' in t and 'n<600 || (!ft && dn>=0 && dn<600)' in t)
    ck('E3 누르다 만 숫자(1~3자리)는 10초 뒤 비움 · PIN · 결과 화면은 뺌', 'this._kIdleOn(); let cur=' in t and "!s.kioskExit && !s.checkinResult && n>0 && n<4) ? { checkinDigits:'' } : null; }); }, 10000); }" in t)
    ck('E3 이름이 뜬 뒤 1초는 덧누름을 막음 · 자판은 통과', 'if(e && e.detail===0) return false;' in t and 'n>=0 && n<1000) return true;' in t)
    ck('E3 틀린 번호 글 3초', '_wrongMsgT=setTimeout(' in t and 'data-kmsg="1"' in t)
    # E4
    ck('E4 카드 글꼴 조각이 «Pretendard Variable» 이름을 쓰지 않음', not re.search(r"@font-face\s*\{[^}]*font-family:\s*'Pretendard Variable'", t)
       and len(re.findall(r"@font-face\s*\{[^}]*font-family:\s*'HIS Card Sans'", t)) == 2)
    caps = re.findall(r'<div id="([^"]*cap[^"]*)"([^>]*)>', t)
    miss = [i for i, a in caps if 'data-cardfont="1"' not in a]
    ck('E4 그림으로 나가는 카드 틀 %d곳 모두 data-cardfont (새 카드도 꼭 넣을 것)' % len(caps), len(caps) >= 12 and not miss, miss)      # v33.433 환영 카드 둘 → 하나
    ck('E4 «오늘» 반 줄 메모 · 휴원 안내는 낱말 사이에서만 끊김', 'word-break:keep-all;overflow-wrap:anywhere;">{{ bf.tx }}' in t and 'word-break:keep-all;">{{ closedTodayHint }}' in t)

    # E5
    w = re.search(r'<div data-ovl="1" data-attask="1".*?data-attask-go="1".*?</button>', t, re.S).group(0)
    ck('E5 출석 확인 창 글 = 고른 대로 나감(옛 글 없음)', ATT in w and '이대로 저장하면 학부모 리포트에 «출석»' not in t)
    ck('E5 글 속 «출석 맞음» = 창의 단추 이름', re.search(r'data-attask-pick="ok"[^>]*>출석 맞음</button>', w) and '«출석 맞음»' in w)
    ck('E5 미리 골라지는 값 = 점수 있으면 출석 · 없으면 결석 · 고른 값이 저장됨(그대로)', "pick: (sc ? '출석' : '결석')" in t
       and "if (x.pick === '결석') { this.setBulk(x.sid, 'attendance', '결석'); abs[x.sid] = 1; } else this.setBulk(x.sid, 'attendance', '출석');" in t)


# ───────── 화면 검사 ─────────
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

SEED = r"""()=>{ const L=window.__L, d=JSON.parse(JSON.stringify(L.state.data));
  d.staff={}; d.notices={}; d.reports=[]; d.records=[]; d.exams=[]; d.monthlyComments={}; d.checkins={}; d.noShowExcused={}; d.sessions={}; d.mkup={};
  d.closedDays={}; d.leftStudents=[]; d.deletedStudents=[]; d.counsels=[]; d.alertBlock={}; d.examSets=[]; d.bulkDrafts={};
  const sch={days:['화'],times:{'화':{start:'17:00',end:'19:00'}},start:'17:00',end:'19:00'};
  const S=(id,nm,n)=>({id:id,name:nm,registeredAt:'2025.03.02',school:'가상고',intake:{parentContact:'010-0000-'+n}});
  d.classes=[
    {id:'C1',name:'가상 A반',owner:'관리자',schedule:sch,students:[S('s1','김가람','1101'),S('s2','박나래','1102'),S('s3','이다온','7777')]},
    {id:'C2',name:'가상 B반',owner:'관리자',schedule:sch,students:[S('s4','최라온','7777'),S('s5','한마루','1105')]},
    {id:'C0',name:'가상 빈반',owner:'관리자',schedule:sch,students:[]}];
  L.setState({data:d,currentUser:'관리자',schedTeacher:'',status:''}); const g=document.getElementById('cloud-gate'); if(g)g.remove(); }"""
GO = """(c)=>{const L=window.__L; L.setState({activeClassId:c}); const e=[...document.querySelectorAll('nav button')].filter(x=>x.offsetParent&&['학생일지','일지 쓰기','학생 일지'].includes(x.textContent.trim())); if(e.length)e[e.length-1].click(); else L.openBulk(); }"""


def boot(b, port, page='index.html', w=1500, h=1000, bulk='C1', touch=False):
    c = b.new_context(viewport={'width': w, 'height': h}, has_touch=touch, is_mobile=touch, locale='ko-KR', timezone_id='Asia/Seoul', service_workers='block', accept_downloads=True)
    c.route(re.compile(r'https://[^/]*supabase\.co/.*'), lambda r: r.abort())
    p = c.new_page(); p.set_default_timeout(15000); p.errs = []
    p.on('pageerror', lambda e: p.errs.append(str(e)[:200]))
    p.clock.install(time='2026-12-22T17:40:00+09:00')
    p.goto('http://127.0.0.1:%d/%s' % (port, page)); p.wait_for_timeout(3000)
    for _ in range(12):
        if p.evaluate(FIBER):
            break
        p.wait_for_timeout(500)
    p.evaluate(SEED); p.wait_for_timeout(900)
    if bulk:
        p.evaluate(GO, bulk); p.wait_for_timeout(1500)
    return p


QS = """()=>{ const T=[...document.querySelectorAll('[data-ovl-focus] input[type=number]:not([id^="qs-"])')], a=document.activeElement;
  return {at:(a&&a.id)||(T.includes(a)?'만점':''), tot:T.map(x=>x.value), v:[...document.querySelectorAll('[id^="qs-"]')].reduce((o,x)=>{o[x.id]=x.value;return o;},{})}; }"""
# 머리 칸과 점수 칸이 같은 세로줄인가 — 격자의 바로 아래 칸끼리 왼쪽 자리를 견줌
COLS = """()=>{ const up=(e)=>{let p=e.parentElement; while(p&&getComputedStyle(p).display==='contents')p=p.parentElement; return p;};
  const cell=(e)=>{while(e&&getComputedStyle(up(e)).display!=='grid')e=up(e); return e.getBoundingClientRect().left;};
  const T=[...document.querySelectorAll('[data-ovl-focus] input[type=number]:not([id^="qs-"])')];
  return T.map((t,i)=>{const q=document.getElementById('qs-'+i+'-0'); return q?Math.abs(cell(t)-cell(q)):999;}); }"""


def qs(p, cls=None):
    if cls:
        p.evaluate("(c)=>window.__L.setState({activeClassId:c})", cls); p.wait_for_timeout(500)
    p.evaluate("()=>window.__L.setState({qsOpen:true})"); p.wait_for_timeout(700)


def e1(b, port):
    p = boot(b, port)
    p.evaluate("()=>window.__L.setBulkTotalAll('gT','20')"); p.wait_for_timeout(400)
    qs(p); p.keyboard.type('17'); p.wait_for_timeout(500); x = p.evaluate(QS)
    ck('E1 열고 바로 17 → 첫 학생 문법 17 · 만점 20 그대로', x['v'].get('qs-0-0') == '17' and x['tot'][:1] == ['20'] and x['at'] == 'qs-0-0', x)
    for n in ('18', '19', '16'):
        p.keyboard.press('Enter'); p.keyboard.type(n)
    p.keyboard.press('Enter'); p.keyboard.type('15'); p.wait_for_timeout(500); x = p.evaluate(QS)['v']
    ck('E1 Enter 로 빠르게 이어 쳐도 칸마다 제 값', [x.get(k) for k in ('qs-0-0', 'qs-1-0', 'qs-2-0', 'qs-3-0', 'qs-0-1')] == ['17', '18', '19', '16', '15'], x)
    p.locator('#qs-0-0').click(); p.keyboard.type('14'); p.wait_for_timeout(400); x = p.evaluate(QS)
    ck('E1 값이 든 점수 칸을 눌러 14 → 14(1714 아님)', x['v'].get('qs-0-0') == '14', x)
    p.locator('#qs-1-0').focus(); p.keyboard.type('12'); p.wait_for_timeout(300); p.locator('#qs-1-0').click(); p.keyboard.type('3'); p.wait_for_timeout(400); x = p.evaluate(QS)
    ck('E1 자판으로 친 칸을 누르면 커서만 옮김(친 값이 안 지워짐)', len(x['v'].get('qs-1-0', '')) == 3, x)
    p.locator('[data-ovl-focus] input[type=number]:not([id^="qs-"])').first.click(); p.keyboard.type('25'); p.wait_for_timeout(500); x = p.evaluate(QS)
    ck('E1 만점 칸은 눌러서 고침(25)', x['tot'][0] == '25' and x['v'].get('qs-0-0') == '14', x)
    p.locator('#qs-0-1').focus(); p.wait_for_timeout(200)
    bg = p.evaluate("()=>[...document.querySelectorAll('[data-qs-row]')].map(e=>getComputedStyle(e).backgroundColor)")
    ck('E1 치는 학생 줄만 바탕이 다름', len(bg) == 3 and bg[0] == bg[2] != bg[1], bg)
    c = p.evaluate(COLS); ck('E1 폭 1500: 머리 칸과 점수 칸 세로줄이 맞음', c and max(c) < 1, c)
    p.evaluate("()=>window.__L.setState({qsOpen:false})"); p.wait_for_timeout(300)
    for s in ('s1', 's2', 's3'):
        p.evaluate("(s)=>window.__L.setBulk(s,'attendance','결석')", s)
    p.wait_for_timeout(300); qs(p); p.keyboard.type('17'); p.wait_for_timeout(400); x = p.evaluate(QS)
    ck('E1 모두 결석이면 커서가 어디에도 안 감 · 만점 그대로', x['at'] == '' and x['tot'][0] == '25', x)
    p.evaluate("()=>window.__L.setState({qsOpen:false})"); p.wait_for_timeout(300)
    qs(p, 'C0'); t0 = p.evaluate(QS)['tot']; p.keyboard.type('17'); p.wait_for_timeout(400); x = p.evaluate(QS)
    ck('E1 학생 0명 반: 만점이 안 바뀜', x['at'] == '' and x['tot'] == t0, x)
    ck('E1 화면 오류 0', not p.errs, p.errs); p.context.close()
    p = boot(b, port, w=390, h=800); qs(p); x = p.evaluate(QS); c = p.evaluate(COLS)
    ck('E1 폰(390): 커서를 옮기지 않음(예전 그대로) · 세로줄 맞음', x['at'] == '' and c and max(c) < 1, [x['at'], c]); p.context.close()
    p = boot(b, port, w=1024, h=900, touch=True); p.evaluate("()=>window.__L.setBulk('s1','gS','17')"); p.wait_for_timeout(300); qs(p); p.keyboard.type('5'); p.wait_for_timeout(400)
    x = p.evaluate(QS); co = p.evaluate("()=>matchMedia('(pointer: coarse)').matches")
    ck('E1 손가락 기기: 전체 선택을 안 함(17 이 안 지워짐)', co and len(x['v'].get('qs-0-0', '')) == 3, [co, x]); p.context.close()


TILE = """()=>{ const n=document.querySelector('[data-bulk-sid="s1"] .m-test4 input[placeholder="시험명"]'), t=n.parentElement, r=(e)=>{const b=e.getBoundingClientRect();return [b.left,b.top,b.width,b.height];};
  const s=t.querySelector('input[type=number]'); const L=window.__L, k=((L.state.bulk.skip||{}).s1||{}); t.scrollIntoView({block:'center'});
  return {t:r(t),n:r(n),sw:r(n.nextElementSibling),s:s?r(s):null,off:!!k.g,foc:!!s&&document.activeElement===s,v:s?s.value:null,name:document.activeElement===n}; }"""


# «100/100» 을 넣고 글 너비 · 칸 너비 · 타일 안 자리
W100 = """()=>{ const n=document.querySelector('[data-bulk-sid="s1"] .m-test4 input[placeholder="시험명"]'), t=n.parentElement, a=t.querySelectorAll('input[type=number]'), c=document.createElement('canvas').getContext('2d');
  const tw=(e)=>{const s=getComputedStyle(e); c.font=s.fontWeight+' '+s.fontSize+' '+s.fontFamily; return +c.measureText(e.value).width.toFixed(1);}, L=t.getBoundingClientRect().left, r=(e)=>{const b=e.getBoundingClientRect();return [+(b.left-L).toFixed(1),+(b.right-L).toFixed(1)];};
  return {score:a[0].value,sw:tw(a[0]),sc:a[0].clientWidth,ss:a[0].scrollWidth,mw:tw(a[1]),mc:a[1].clientWidth,name:r(n),toggle:r(n.nextElementSibling),max:r(a[1]),tile:[+t.offsetWidth,+t.offsetHeight]}; }"""


def e2w(b, port):
    for w in (1500, 1100, 390):
        o = []
        for page in ('index.html', 'index.base.html'):
            p = boot(b, port, page, w=w); p.evaluate("()=>{const L=window.__L;L.setBulkTotalAll('gT','100');L.setBulk('s1','gS','100');}"); p.wait_for_timeout(600); o.append(p.evaluate(W100)); p.context.close()
        n, z = o; print('       폭 %d 전 %s\n              후 %s' % (w, json.dumps(z, ensure_ascii=False), json.dumps(n, ensure_ascii=False)))
        ck('E2 폭 %d: «100» 이 점수 칸에 다 들어감' % w, n['score'] == '100' and n['sw'] <= n['sc'] and n['ss'] <= n['sc'] and n['mw'] <= n['mc'], n)
        ck('E2 폭 %d: 타일 크기 · 이름 · 스위치 · 만점 자리가 바탕과 같음(글꼴 차이 6px 까지 — 이름 칸은 넓어지기만)' % w, n['tile'] == z['tile'] and max(abs(i - j) for k in ('toggle', 'max') for i, j in zip(n[k], z[k])) <= 4 and -1 <= (n['name'][1] - n['name'][0]) - (z['name'][1] - z['name'][0]) <= 6.5, [n, z])


def e2(b, port):
    p = boot(b, port); p.evaluate("()=>window.__L.setBulk('s1','gS','17')"); p.wait_for_timeout(400); p.evaluate(TILE)
    x = p.evaluate(TILE); mid = lambda r: (r[0] + r[2] / 2, r[1] + r[3] / 2)
    p.mouse.click(mid(x['s'])[0], x['t'][1] + 4); p.wait_for_timeout(300); y = p.evaluate(TILE)
    ck('E2 점수 위 빈 곳 = 끄지 않고 점수 칸으로', not y['off'] and y['foc'], y)
    p.keyboard.type('18'); p.wait_for_timeout(400); y = p.evaluate(TILE); ck('E2 바로 18 → 18(1718 아님)', y['v'] == '18', y)
    if not y['s']:
        p.context.close(); return
    p.mouse.click(*mid(y['s'])); p.wait_for_timeout(200); y = p.evaluate(TILE); ck('E2 점수 칸을 누르면 그 칸', not y['off'] and y['foc'], y)
    p.mouse.click(*mid(y['n'])); p.wait_for_timeout(300); y = p.evaluate(TILE); ck('E2 이름 글자 = 이름 고치기(끄지 않음 · 그대로)', not y['off'] and y['name'], y)
    p.mouse.click(mid(y['n'])[0], y['t'][1] + 4); p.wait_for_timeout(300); y = p.evaluate(TILE); ck('E2 이름 둘레 = 끔', y['off'], y)
    p.mouse.click(y['t'][0] + y['t'][2] - 12, y['t'][1] + 5); p.wait_for_timeout(300); y = p.evaluate(TILE); ck('E2 꺼진 타일은 어디를 눌러도 켜짐', not y['off'], y)
    p.mouse.click(*mid(y['sw'])); p.wait_for_timeout(300); y = p.evaluate(TILE); ck('E2 스위치 = 끔', y['off'], y)
    p.mouse.click(*mid(y['sw'])); p.wait_for_timeout(300); y = p.evaluate(TILE); ck('E2 스위치 = 다시 켬 · 점수 18 그대로', not y['off'] and y['v'] == '18', y)
    ck('E2 화면 오류 0', not p.errs, p.errs); p.context.close()


KS = """()=>{ const L=window.__L,S=L.state,m=document.querySelector('[data-kmsg]'), k1=document.querySelector('[data-kk="1"]'); return {d:S.checkinDigits||'',msg:S.checkinMsg||'',res:!!S.checkinResult,same:/본인을 눌러주세요/.test(document.body.innerText),
  ck:Object.keys(S.data.checkins||{}).map(k=>k.split('|')[0]), fs:m?parseFloat(getComputedStyle(m).fontSize):0, y:k1?Math.round(k1.getBoundingClientRect().top):0}; }"""


def kiosk(b, port, page='index.html'):
    p = boot(b, port, page, w=1080, h=1920, bulk=None)
    p.evaluate("()=>window.__L.startKiosk()"); p.wait_for_timeout(1500); return p


def keys(p, n):
    for d in n:
        p.locator('[data-kk="%s"]' % d).first.click(); p.wait_for_timeout(60)


DOWN = "(k)=>document.querySelector('[data-kk=\"'+k+'\"]').dispatchEvent(new PointerEvent('pointerdown',{bubbles:true}))"


def e3(b, port):
    name = "()=>[...document.querySelectorAll('button')].find(x=>x.offsetParent&&x.textContent.includes('최라온'))"
    p = kiosk(b, port); y0 = p.evaluate(KS)['y']
    keys(p, '7777'); p.wait_for_timeout(300); x = p.evaluate(KS)
    back = p.locator('[data-ksame-back]')
    ck('E3 같은 번호 화면 + «번호 다시 누르기»', x['same'] and back.count() == 1, x)
    p.clock.run_for(13500); a = p.evaluate(KS)['same']; p.clock.run_for(2500); p.wait_for_timeout(200); x = p.evaluate(KS)
    ck('E3 14초까지 그대로 · 15초 뒤 처음으로(번호 비움)', a and not x['same'] and x['d'] == '', [a, x])
    p.evaluate("()=>window.__L.setState({checkinDigits:'',checkinMsg:''})"); p.clock.run_for(700)
    keys(p, '12'); p.clock.run_for(8000); a = p.evaluate(KS)['d']; p.clock.run_for(2500); p.wait_for_timeout(150); x = p.evaluate(KS)
    dots = p.evaluate("()=>[...document.querySelectorAll('[data-kdot]')].filter(e=>getComputedStyle(e).backgroundColor==='rgb(30, 57, 50)').length")
    ck('E3 누르다 만 두 자리는 10초 뒤 비움(동그라미도 빔)', a == '12' and x['d'] == '' and dots == 0, [a, x, dots])
    p.evaluate("()=>window.__L.setState({checkinDigits:''})"); p.wait_for_timeout(200)
    p.evaluate("()=>window.__L.kioskAskExit()"); p.wait_for_timeout(200); p.evaluate("()=>{const L=window.__L;L.kioskKey('3',true);L.kioskKey('4',true);}"); p.clock.run_for(20000); a = p.evaluate("()=>window.__L.state.checkinDigits")
    ck('E3 나가기 PIN 은 저절로 안 지움', a == '34', a); p.evaluate("()=>window.__L.kioskCancelExit()"); p.wait_for_timeout(200)
    if back.count() == 0 and x['same']:
        p.context.close(); return
    keys(p, '7777'); p.clock.run_for(14000)
    for _ in range(25):
        if not p.evaluate(KS)['same']:
            break
        p.clock.run_for(60)
    p.evaluate(DOWN, '5'); a = p.evaluate(KS); p.clock.run_for(800); p.evaluate(DOWN, '5'); p.wait_for_timeout(80); x = p.evaluate(KS)
    ck('E3 저절로 돌아간 바로 뒤 누름은 안 받고 0.6초 뒤부터 받음', not a['same'] and a['d'] == '' and x['d'] == '5', [a, x])
    p.evaluate("()=>window.__L.setState({checkinDigits:''})"); p.clock.run_for(700)
    keys(p, '7777'); p.clock.run_for(10000); back.click(); p.wait_for_timeout(200); x = p.evaluate(KS)
    ck('E3 돌아가면 앞 번호가 안 남음', not x['same'] and x['d'] == '', x)
    keys(p, '7777'); p.clock.run_for(7000); a = p.evaluate(KS)['same']; p.clock.run_for(9000); p.wait_for_timeout(200); p.clock.run_for(700)
    ck('E3 다시 뜬 화면은 새로 15초(앞 시계와 안 겹침)', a and not p.evaluate(KS)['same'], a)
    keys(p, '7777'); p.wait_for_timeout(100)
    p.evaluate("()=>(%s)().dispatchEvent(new MouseEvent('click',{bubbles:true,detail:1}))" % name); p.clock.run_for(1000)
    p.evaluate("()=>(%s)().dispatchEvent(new MouseEvent('click',{bubbles:true,detail:1}))" % name); p.wait_for_timeout(200); x = p.evaluate(KS)
    ck('E3 숫자를 누르던 손가락으로는 이름이 안 눌림', x['same'] and not x['ck'], x)
    p.evaluate_handle(name).as_element().click(); p.wait_for_timeout(300); x = p.evaluate(KS)
    ck('E3 이름을 누르면 그 학생만 등원', x['ck'] == ['s4'] and x['res'], x)
    p.clock.run_for(6000); keys(p, '11'); p.clock.run_for(4000); x = p.evaluate(KS)
    ck('E3 다음 학생이 치는 번호를 앞 시계가 지우지 않음', x['d'] == '11' and not x['same'], x)
    p.evaluate("()=>window.__L.setState({checkinDigits:'',checkinMsg:'',checkinResult:null})"); p.wait_for_timeout(300)
    keys(p, '9999'); p.wait_for_timeout(250); a = p.evaluate(KS); p.clock.run_for(1000); c = p.evaluate(KS); p.clock.run_for(2500); p.wait_for_timeout(150); z = p.evaluate(KS)
    ck('E3 틀린 번호: 동그라미는 먼저 비고 글은 3초 · 크게 · 숫자판 안 밀림', a['msg'] and c['d'] == '' and c['msg'] and not z['msg'] and c['fs'] >= 24 and a['y'] == c['y'] == z['y'] == y0, [a, c, z, y0])
    keys(p, '7777'); p.wait_for_timeout(200); p.evaluate("()=>window.__L.exitKiosk()"); p.clock.run_for(16000); p.wait_for_timeout(200)
    ck('E3 화면 오류 0(나간 뒤 16초까지)', not p.errs, p.errs); p.context.close()
    tx = []
    for page in ('index.html', 'index.base.html'):
        p = kiosk(b, port, page); tx.append(re.sub(r'[\d.:]+', '#', p.evaluate("()=>{ let e=document.querySelector('[data-kk]'); while(e&&getComputedStyle(e).position!=='fixed') e=e.parentElement; return e?e.innerText:''; }")).replace('뒷 ', '뒤 ').replace('전화번호 뒤 ', '뒤 ')); p.context.close()   # 키오스크 덮개만(뒤에 깔린 관리 화면 글은 판마다 다름 · «뒷 4자리» → «뒤 4자리»는 §8-294 · 앞에 «전화번호»를 붙인 것은 §8-317)
    hd = [x.split('뒤 #')[0] for x in tx]; tx = [x[x.find('뒤 #'):] for x in tx]   # 머리는 v33.458(§8-336)에서 새로 짬 → 안내 글부터 끝까지만 견줌
    ck('E3 머리에는 날짜 · 인사 · 시계', all(k in hd[0] for k in ('TODAY', '오늘도 반가워요', '#PM')), hd[0])
    ck('E3 대기 화면 글은 바탕과 같음', tx[0] == tx[1] and len(tx[0]) > 20, [(u, v) for u, v in zip(tx[0].split('\n'), tx[1].split('\n')) if u != v][:4] or [len(t) for t in tx])


CARD = r"""()=>{ const e=document.getElementById('cap-s1'); return e?e.outerHTML.replace(/ data-(scp|dc-tpl|cardfont)="[^"]*"/g,''):''; }"""
CAP = """()=>new Promise(async(res)=>{const L=window.__L,P=HTMLCanvasElement.prototype,T0=P.toBlob,U0=P.toDataURL;let got=null;
  const keep=(c)=>{if(c.width<600)return;const u=U0.call(c,'image/png');let h=0;for(let i=0;i<u.length;i++)h=(h*31+u.charCodeAt(i))|0;got=[c.width,c.height,h,u.length];};
  P.toBlob=function(f,...a){keep(this);return T0.call(this,f,...a);};P.toDataURL=function(...a){keep(this);return U0.apply(this,a);};
  try{L.captureEl('cap-s1','save','t');}catch(e){res('x '+e);return;} for(let i=0;i<100;i++){await new Promise(r=>setTimeout(r,150));if(got)break;} res(got);})"""
# 미리보기 창이 카드를 가리므로 카드를 맨 위에 옮겨 놓고 찍음(보낼 때처럼 body 바로 아래)
TOP = """()=>{ const c=document.getElementById('cap-s1').cloneNode(true); c.removeAttribute('id'); const w=document.createElement('div'); w.id='e4-card'; w.style.cssText='position:fixed;inset:0;padding:30px;background:#fff;z-index:2147483647;'; w.appendChild(c); document.body.appendChild(w); }"""
# 카드 틀과 같은 꼴의 글 판 — 굵기 다섯 · 로마자 · 숫자 · 한글 · 명조 자리
PANEL = """()=>{ const d=document.createElement('div'); d.id='e4-panel'; d.setAttribute('data-cardfont','1');
  d.style.cssText='position:fixed;left:0;top:0;width:900px;padding:20px;background:#fff;color:#111;z-index:2147483647;font-family:var(--font-sans);';
  d.innerHTML=[400,500,600,700,800].map(w=>'<div style="font-weight:'+w+';font-size:22px">HIS Academy Wg 0123456789 % 김가람 학생 성장일지 · «확인»</div>').join('')+'<div style="font-family:var(--font-serif);font-size:26px">Growth Report 2026 성장</div>';
  document.body.appendChild(d); return document.fonts.ready.then(()=>1); }"""
FONT = """()=>{ const c=document.createElement('canvas').getContext('2d'), m=(f)=>{c.font='600 40px '+f; return c.measureText('HIS Academy Wg 0123').width;};
  const got=[...document.fonts].some((f)=>f.family.replace(/["']/g,'')==='Pretendard');
  return document.fonts.load('600 40px Pretendard').then((x)=>got&&x.length>0,()=>false).then((ok)=>({ok:ok,w:[m(getComputedStyle(document.body).getPropertyValue('--font-sans')||getComputedStyle(document.body).fontFamily), m('Pretendard')]})); }"""


def e4(b, port):
    from PIL import Image, ImageChops
    o = []
    for page in ('index.html', 'index.base.html'):
        p = boot(b, port, page); f = p.evaluate(FONT)
        p.evaluate("()=>{const L=window.__L;L.setBulkTotalAll('gT','20');L.setBulk('s1','gS','17');L.setBulk('s1','lesson','Unit 7 Reading A · 본문 1~2');}"); p.wait_for_timeout(500)
        p.evaluate("()=>window.__L.saveBulk(false)"); p.wait_for_timeout(1500)
        p.evaluate("()=>window.__L.setState({previewStudentId:'s1',previewStudentName:''})"); p.wait_for_timeout(1800)
        html = p.evaluate(CARD); cap = p.evaluate(CAP)
        p.evaluate(TOP); p.wait_for_timeout(300); png = p.locator('#e4-card').screenshot(animations='disabled'); p.evaluate("()=>document.getElementById('e4-card').remove()")
        p.evaluate("()=>window.__L.setState({previewStudentId:null})"); p.wait_for_timeout(400)
        p.evaluate(PANEL); p.wait_for_timeout(900); pan = p.locator('#e4-panel').screenshot(animations='disabled')
        o.append((f, html, png, cap, pan, p.errs)); p.context.close()

    def df(x, y):
        x, y = [Image.open(io.BytesIO(i)).convert('RGB') for i in (x, y)]
        return 999 if x.size != y.size else max(e[1] for e in ImageChops.difference(x, y).getextrema())
    n, z = o
    fn, fz = n[0], z[0]
    if fn['ok']:
        ck('E4 앱 화면의 로마자 · 숫자 = Pretendard', abs(fn['w'][0] - fn['w'][1]) < fn['w'][1] * .01, fn)
    else:
        skip('E4 앱 화면의 로마자 · 숫자 = Pretendard', 'Pretendard 를 못 받음(jsdelivr)')
    # v33.456(§8-333) 일간 카드가 새 모양이 됨 → 바탕의 카드가 옛 모양이면 글자만 견줌(모양은 his-card3d.py 가 봄)
    nd = 'data-k3w=' in n[1] and 'data-k3w=' not in z[1]
    tx = lambda h: re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', re.sub(r'<(style|script)\b.*?</\1>', ' ', h, flags=re.S))).strip()
    # v33.457(§8-334) 첫 수업 날에도 «다음 수업» 한 줄이 과제 칸 맨 아래에 나감 → 바탕의 카드에 그 줄이 없으면 그 줄만 빼고 글자를, 그림은 크기를 견줌
    nx = 'data-wk-next=' in n[1] and 'data-wk-next=' not in z[1]
    cut = lambda t: re.sub(r' 다음 수업 \d+\.\d+\(.\)( \d+:\d+)?(?= 성실함은 )', '', t) if nx else t
    if nd or nx:
        ck('E4 학부모 일간 카드의 글자가 바탕과 같음(새 모양)', cut(tx(n[1])) == tx(z[1]) and len(tx(n[1])) > 60, [tx(n[1])[:300], tx(z[1])[:300]])
    else:
        ck('E4 학부모 일간 카드 글 · 꼴이 바탕과 같음', n[1] == z[1] and len(n[1]) > 500, [len(n[1]), len(z[1])])
    if fn['ok'] != fz['ok']:
        skip('E4 카드 그림 견줌 셋', '한쪽만 글꼴을 받음 — 다시 돌릴 것')
    else:
        if nx and not nd:
            ck('E4 보내는 그림(html2canvas)이 만들어지고 크기가 바탕과 같음(«다음 수업» 한 줄이 들어와도)', isinstance(n[3], list) and n[3][:2] == z[3][:2], [n[3], z[3]])
        elif nd:
            ck('E4 보내는 그림(html2canvas)이 만들어지고 폭이 바탕과 같음(새 모양)', isinstance(n[3], list) and n[3][0] == z[3][0] and .6 < n[3][1] / z[3][1] < 1.6, [n[3], z[3]])
        else:
            ck('E4 카드 그림이 바탕과 같음(차이 %s/255)' % df(n[2], z[2]), df(n[2], z[2]) <= 1)
            ck('E4 보내는 그림(html2canvas)이 바탕과 같음', isinstance(n[3], list) and n[3] == z[3], [n[3], z[3]])
        ck('E4 카드 글꼴 판(굵기 다섯 · 명조)이 바탕과 같음(차이 %s/255)' % df(n[4], z[4]), df(n[4], z[4]) <= 1)
    ck('E4 화면 오류 0', not n[5], n[5])


# 창에서 진하게 보이는 칩(= 미리 골라진 값)과 저장된 출결
ASK = """()=>[...document.querySelectorAll('[data-attask-row]')].reduce((o,r)=>{const c=[...r.querySelectorAll('[data-attask-pick]')].filter(b=>getComputedStyle(b).fontWeight==='800'); o[r.getAttribute('data-attask-row')]=c.map(b=>b.getAttribute('data-attask-pick')==='ok'?'출석':'결석').join('+'); return o;},{})"""
SAVED = "()=>(window.__L.state.data.records||[]).filter(r=>r.date===window.__L.today()&&r.classId==='C1').reduce((o,r)=>{o[r.studentId]=r.attendance;return o;},{})"


# 폰(390) «오늘» 반 줄 메모가 한 줄인가 — 학생 기록에 작은 메모를 넣고 줄 수를 셈
MEMO = r"""()=>{ const L=window.__L; L._smallNotesFor=()=>[{t:'가짜'}]; L.setState({view:'home',activeClassId:'C1'}); return new Promise(r=>setTimeout(()=>{ const o=[];
  document.querySelectorAll('.home-cls-row span').forEach(e=>{ if(e.children.length&&e.firstElementChild.tagName!=='SPAN')return; if(!/이야기 메모 있음$/.test(e.textContent.trim())||!e.checkVisibility())return; const g=document.createRange(); g.selectNodeContents(e); o.push(new Set([...g.getClientRects()].map(x=>Math.round(x.top/6))).size); }); r(o); },900)); }"""


def e4m(b, port):
    p = boot(b, port, w=390, h=844, bulk=None, touch=True); x = p.evaluate(MEMO)
    ck('E4 폰(390) «오늘» 메모 글이 한 줄', len(x) >= 3 and max(x) == 1, x); p.context.close()


def e5(b, port):
    for pick in (None, 's2'):
        p = boot(b, port); p.evaluate("()=>window.__L.setBulk('s1','gS','17')"); p.wait_for_timeout(400)
        p.locator('[data-save-btn="1"]').first.click(); p.wait_for_timeout(600)
        a = p.evaluate(ASK); tx = p.evaluate("()=>{const e=document.querySelector('[data-attask-box]');return e?e.innerText:'';}")
        if not pick:
            ck('E5 창이 뜸 · 새 글 · 점수 있는 학생만 «출석»이 골라져 있음', ATT in tx and a == {'s1': '출석', 's2': '결석', 's3': '결석'}, [a, tx[:120]])
        else:
            p.locator('[data-attask-row="%s"] [data-attask-pick="ok"]' % pick).click(); p.wait_for_timeout(300); a = p.evaluate(ASK)
            ck('E5 «출석 맞음»을 누르면 그 학생만 바뀜', a == {'s1': '출석', 's2': '출석', 's3': '결석'}, a)
        p.locator('[data-attask-go="1"]').click(); p.wait_for_timeout(1500); z = p.evaluate(SAVED)
        ck('E5 골라진 값 = 저장된 값(%s)' % ('하나 바꿈' if pick else '그대로 저장'), len(a) == 3 and z == a and not p.errs, [a, z, p.errs]); p.context.close()


def run():
    print('=' * 60); print(' v33.427 고침 넷 검사 (his-err285)'); print('=' * 60)
    static()
    if not A.static:
        from playwright.sync_api import sync_playwright
        Quiet.base = base_bytes()
        socketserver.TCPServer.allow_reuse_address = True
        srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=ROOT))
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        with sync_playwright() as pw:
            b = pw.chromium.launch(args=['--disable-audio-output'])
            try:
                for k, f in (('e1', e1), ('e2', e2), ('e2w', e2w), ('e3', e3), ('e4', e4), ('e4', e4m), ('e5', e5)):
                    if k in A.only.split(','):
                        try:
                            f(b, srv.server_address[1])
                        except Exception as ex:
                            ck('%s 가 끝까지 돌지 못함' % k.upper(), False, repr(ex))
            finally:
                b.close()
        srv.shutdown()
    print('-' * 60)
    print(' %s — %d개 중 실패 %d개%s' % ('통과' if all(R) else '실패', len(R), R.count(False), ' (글만 봄 · 화면 검사는 안 돌림)' if A.static else (' · 건너뜀 %d개(확인 안 됨)' % len(SK) if SK else '')))
    return 0 if all(R) else 1


if __name__ == '__main__':
    sys.exit(run())
