# -*- coding: utf-8 -*-
"""
화면을 그릴 때 값 전체를 다시 통째로 베끼지 않는가 (his-qsopen · §8-286 끝 «v33.429» · «v33.430»)
------------------------------------------------------------------------------
늦던 까닭 = dc 런타임(매니페스트 05b00777)의 sc-for 가 목록 한 칸마다 화면 값 전체(950개 가까이)를 통째로 베낌.
시간은 PC 에 따라 흔들려서 재지 않고 **베낀 횟수 · 그린 횟수**를 센다. 견줄 판 = 지금 파일의 그 한 줄만 옛 «통째로 베끼기»로 되돌린 것.
  open = «점수 일괄 입력» 창: 열 때 · 점수를 칠 때 통째로 베낌 0번 · 한 번만 그림 · 여섯 걸음의 화면 · 값 · 커서가 되돌린 판과 같음
  view = 탭 일곱 · 창 다섯 · 월간 카톡 창 · 학생 모드: 통째로 베낌 0번 · 화면 · 값 · 커서가 되돌린 판과 글자까지 같음

    py _check/his-qsopen.py --static               # 글만(1초)
    py _check/his-qsopen.py                        # 글 + 화면(2분 남짓)
    py _check/his-qsopen.py --only open            # 점수 일괄 창만(40초) · view = 다른 화면만(1분 반)
    py _check/his-qsopen.py --file <index.html>    # 다른 판을 검사(v33.429 를 주면 실패해야 맞음)

실제 클라우드에는 아무것도 보내지 않는다(his-err285 의 서버 · 가짜 자료를 빌려 씀).
"""
import argparse, base64, functools, gzip, importlib.util, json, os, re, socketserver, sys, threading

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ap = argparse.ArgumentParser()
ap.add_argument('--static', action='store_true')
ap.add_argument('--only', default='open,view')
ap.add_argument('--file', default=os.path.join(ROOT, 'index.html'))
A = ap.parse_args()
sys.argv = ['his-err285.py', '--static', '--file', A.file]
_s = importlib.util.spec_from_file_location('err285', os.path.join(HERE, 'his-err285.py'))
E = importlib.util.module_from_spec(_s)
_s.loader.exec_module(E)
ck = E.ck
KEY = '05b00777-8660-47b3-a1d1-5d16789b558f'
COPY = 'const sub = { ...vals, [asName]: item, $index: i };'
SUB = re.compile(r'const sub = [^;\n]*\[asName\][^;\n]*;')
DRAW = 'this.__streamingNow = !!(r.htmlStreaming || r.jsStreaming);'


def runtime(html):
    m = re.search(r'<script type="__bundler/manifest">(.*?)</script>', html, re.S)
    d = json.loads(m.group(1))[KEY]['data']
    return d, gzip.decompress(base64.b64decode(d)).decode('utf-8')


def served(old):
    """세는 줄을 끼운 판. old = 그 한 줄을 옛 «통째로 베끼기»로"""
    html = E.NEW.decode('utf-8')
    d, js = runtime(html)
    line = COPY if old else SUB.search(js).group(0)
    js = SUB.sub(lambda m: line + ' { const W=(window.__qw=window.__qw||{}); W.loop=(W.loop||0)+1; if(Object.keys(sub).length>100) W.copy=(W.copy||0)+1; }', js, count=1)
    js = js.replace(DRAW, '{ const W=(window.__qw=window.__qw||{}); W.draw=(W.draw||0)+1; } ' + DRAW)
    return html.replace(d, base64.b64encode(gzip.compress(js.encode('utf-8'), 9, mtime=0)).decode('ascii')).encode('utf-8')


def static():
    js = runtime(E.NEW.decode('utf-8'))[1]
    n = SUB.findall(js)
    ck('sc-for 가 값을 이어 주는 줄 = 한 곳 · 그리기 자리 한 곳', len(n) == 1 and js.count(DRAW) == 1, [n, js.count(DRAW)])
    ck('조건 없이 늘 이어 씀(Object.create · 통째로 베끼기 없음)', n == ['const sub = Object.assign(Object.create(vals), { [asName]: item, $index: i });'] and COPY not in js, n)
    ck('값 묶음을 펼치거나 세는 줄이 없음(물려받은 값이 빠짐)', not re.search(r'\.\.\.(vals|sub)\b|(keys|entries|values|getOwnPropertyNames)\((vals|sub)\)|\bin (vals|sub)\b|(vals|sub)\.hasOwn', js), re.findall(r'.{30}\.\.\.(?:vals|sub)\b.{20}', js))


NINE = """()=>{ const L=window.__L, d=JSON.parse(JSON.stringify(L.state.data)); const c=d.classes.find((x)=>x.id==='C1');
  ['가온','나온','다온','라온','마온','바온'].forEach((n,i)=>c.students.push({id:'t'+i,name:'김'+n,registeredAt:'2025.03.02',school:'가상고',intake:{parentContact:'010-0000-12'+(10+i)}})); L.setState({data:d}); }"""
TAKE = "()=>{ const w=window.__qw||{}; window.__qw={}; return {loop:w.loop||0,copy:w.copy||0,draw:w.draw||0}; }"
SHOT = """()=>{ const a=document.activeElement; const h=document.querySelector('.sc-host').cloneNode(true); h.querySelectorAll('.hdr-sync').forEach((e)=>e.remove()); h.querySelectorAll('[aria-label]').forEach((e)=>e.removeAttribute('aria-label'));   /* «저장 중 · 저장됨» 글 · 쉬는 틈에 붙는 이름표(_a11yRun)는 때에 따라 다름 */
  return {html:h.innerHTML, val:[...document.querySelectorAll('input,textarea,select')].map((e)=>e.value+(e.checked?'v':'')).join('|'),
  at:a?(a.tagName+'#'+(a.id||a.getAttribute('data-esc')||a.getAttribute('data-daily-field')||'')):'', win:document.querySelectorAll('[data-qs-row]').length}; }"""


def one(b, port, page):
    p = E.boot(b, port, page); p.evaluate(NINE); p.wait_for_timeout(1200)
    W, H = {}, {}

    def step(k, f, ms=900):
        p.evaluate(TAKE); f(); p.wait_for_timeout(ms); W[k] = p.evaluate(TAKE); H[k] = p.evaluate(SHOT)
    step('열기', lambda: p.get_by_role('button', name='점수 일괄 입력').first.click())
    step('점수 한 글자', lambda: p.keyboard.press('9'))
    step('줄 끝까지', lambda: [(p.keyboard.press('Enter'), p.keyboard.type(n)) for n in ('8', '17', '6', '15')])
    step('과목 끄기', lambda: p.locator('[data-ovl-focus] button[title^="이 과목 시험"]').nth(1).click())
    step('마지막 칸 Enter', lambda: (p.locator('[id^="qs-"]').last.focus(), p.keyboard.press('Enter')))
    step('완료', lambda: p.keyboard.press('Enter'))
    er = list(p.errs); p.context.close()
    return W, H, er


def screen(b, port):
    N, HN, e1 = one(b, port, 'index.html')
    O, HO, e2 = one(b, port, 'index.base.html')
    print('       지금 %s\n       옛 줄 %s' % (json.dumps(N, ensure_ascii=False), json.dumps(O, ensure_ascii=False)))
    ck('세는 법이 맞음: 옛 줄은 창을 열 때 100번 넘게 통째로 베낌', O['열기']['copy'] > 100 and O['열기']['loop'] == O['열기']['copy'], O['열기'])
    ck('창을 열 때: 통째로 베낌 0 · 한 번만 그림 · 학생 9줄', N['열기']['copy'] == 0 and N['열기']['draw'] == 1 and N['열기']['loop'] > 100 and HN['열기']['win'] == 9, [N['열기'], HN['열기']['win']])
    ck('점수를 칠 때도 통째로 베낌 0', N['점수 한 글자']['copy'] == 0 and N['점수 한 글자']['draw'] >= 1 and N['줄 끝까지']['copy'] == 0, [N['점수 한 글자'], N['줄 끝까지']])
    for k in HN:
        a, z = HN[k], HO[k]
        i = next((i for i, (x, y) in enumerate(zip(a['html'], z['html'])) if x != y), None)
        ck('«%s» 뒤 화면 · 값 · 커서가 옛 줄과 같음 (커서 %s)' % (k, a['at']), a == z, [a['at'], z['at'], a['val'] == z['val'], i is not None and (a['html'][max(0, i - 80):i + 120], z['html'][max(0, i - 80):i + 120])])
    ck('커서 자리: 열면 첫 학생 첫 칸 · 마지막 칸 Enter → «완료» · 완료 → 코멘트', [HN['열기']['at'], HN['마지막 칸 Enter']['at'], HN['완료']['at'].split('#')[0], HN['완료']['win']] == ['INPUT#qs-0-0', 'BUTTON#1', 'TEXTAREA', 0], {k: v['at'] for k, v in HN.items()})
    ck('화면 오류 0', not e1 and not e2, [e1, e2])


# ── 다른 화면 ── 학생 셋에 석 달 기록 · 45문항 시험 하나 · 등원 하나를 더함(가짜)
MORE = r"""()=>{ const L=window.__L, d=JSON.parse(JSON.stringify(L.state.data)), td=L.today();
  ['s1','s2','s3'].forEach((s,k)=>{ ['2026.10.','2026.11.','2026.12.'].forEach((m,i)=>['01','08','15'].forEach((y,j)=>d.records.push({id:'r'+s+m+y,classId:'C1',studentId:s,date:m+y,attendance:j===1&&k===1?'지각':'출석',homework:j?'완료':'일부 완료',
    gS:String(14+i+k),gT:'20',stS:String(15+j),stT:'20',rS:String(13+k+j),rT:'20',hS:String(24+i+j),hT:'30',comment:'가짜 한마디 '+(i+1)+'-'+(j+1),nextPrep:'1. 단어 암기',mileage:10+j}))); });
  const qs=[]; for(let i=1;i<=45;i++) qs.push({no:i,key:(i%5)+1,pt:(i%4===0?3:2),group:(i<=17?'듣기':'독해'),type:(i<=17?'듣기':['빈칸','순서','어법'][i%3])});
  const a={}, c={}; qs.forEach((q)=>{a[q.no]=q.key; c[q.no]=q.no%7?q.key:(q.key%5)+1;});
  d.examSets=[{id:'E1',name:'가상 모의고사',date:td,grade:'고2',questions:qs,submissions:{s1:{answers:a,t:1,score:100,pct:100,grade:1,wrongTypes:[]},s2:{answers:c,t:2,score:86,pct:86,grade:2,wrongTypes:['빈칸','순서']}},createdT:1,keyT:1}];
  [['s1','100','1',[]],['s2','86','2',['빈칸','순서']]].forEach((x)=>d.exams.push({id:'e'+x[0],examSetId:'E1',studentId:x[0],category:'모의고사',title:'가상 모의고사',date:td,score:x[1],total:'100',grade:x[2],wrongTypes:x[3],memo:''}));
  d.checkins['s1|'+td]={in:'16:52',t:1,inT:1}; L.setState({data:d}); }"""
CLS = "L.setState({activeClassId:'C1'});"
VIEW = [   # (이름, 여는 말, 열렸는지, 닫는 말)
    ('탭 일간', CLS + "L.openBulkFor('C1')", "[data-bulk-sid]", ''),
    ('탭 월간', "L.setState({view:'monthly',activeClassId:'C1',monthlyMonth:L.thisMonth(),monthlyStudentId:'s1'})", '', ''),
    ('월간 카톡 창', "[...document.querySelectorAll('button')].find((b)=>b.offsetParent&&b.textContent.trim()==='전체 저장 후 카톡 전송').click()", '=capPreviewType', "L.setState({capPreviewType:null})"),
    ('탭 성적', "L.setState({view:'exams',activeClassId:'C1',examStudentId:'s2'})", '', ''),
    ('창 시험 채점', "L.setState({examGradeOpen:true,activeExamSetId:'E1',examStep:'grade',examGradeStudentId:'s2'})", '[data-aq-find]', "L.setState({examGradeOpen:false})"),
    ('탭 오늘', "L.setState({view:'home'})", '', ''),
    ('창 찾기', "L.openGlobalSearch(); setTimeout(()=>L.setGlobalSearch('가'),200)", '#gs-input', "L.closeGlobalSearch()"),
    ('탭 학생관리', "L.setState({view:'schedule',scheduleSeg:'stu',schedTop:'board'})", '', ''),
    ('탭 일정·등하원', "L.setState({view:'schedule',scheduleSeg:'stu',schedTop:'cal'})", '', ''),
    ('탭 한눈에', "L.setState({view:'admin',schedSeg:''})", '', ''),
    ('창 종합 보기', "L.openBulkFor('C1'); L.openProfile('s2')", '=profileStudentId', "L.setState({profileStudentId:null})"),
    ('창 반 공지', "L.setState({ncOpen:true,nc:L._ncDef()})", '=ncOpen', "L.setState({ncOpen:false})"),
    ('창 점수 일괄', "L.setState({qsOpen:true})", '[data-qs-row]', "L.setState({qsOpen:false})"),
    ('학생 모드', "L.startKiosk()", '[data-kk]', ''),
    ('학생 모드 번호 세 자리', "['1','1','0'].forEach((k)=>L.kioskKey(k,true))", '[data-kk]', '')]
DO = "(js)=>{ (0,eval)('(function(L){'+js+'})')(window.__L); }"
SEEN = "(q)=>!q?true:(q[0]==='='?!!window.__L.state[q.slice(1)]:!!document.querySelector(q))"


def views(b, port, page):
    p = E.boot(b, port, page); p.evaluate(MORE); p.wait_for_timeout(1200); W, H = {}, {}
    for k, js, seen, off in VIEW:
        p.evaluate(TAKE); p.evaluate(DO, js); p.wait_for_timeout(1500); W[k] = p.evaluate(TAKE); H[k] = p.evaluate(SHOT); H[k]['ok'] = p.evaluate(SEEN, seen)
        H[k]['html'] = re.sub(r'blob:[^"\')]+', 'blob', H[k]['html'])
        if off:
            p.evaluate(DO, off); p.wait_for_timeout(400)
    er = list(p.errs); p.context.close()
    return W, H, er


def view(b, port):
    N, HN, e1 = views(b, port, 'index.html')
    O, HO, e2 = views(b, port, 'index.base.html')
    print('       화면마다 목록 칸 수(옛 줄은 이만큼 통째로 베낌) ' + ' · '.join('%s %d' % (k, O[k]['copy']) for k in O))
    ck('세는 법이 맞음: 옛 줄은 화면마다 통째로 베낌 · 모두 200번 넘음', all(O[k]['copy'] == O[k]['loop'] > 0 for k in O if k not in ('학생 모드', '학생 모드 번호 세 자리')) and sum(x['copy'] for x in O.values()) > 200, O)
    ck('어느 화면에서도 통째로 베낌 0', all(x['copy'] == 0 for x in N.values()) and sum(x['loop'] for x in N.values()) > 200, N)   # 그린 횟수는 안 견줌: 배경에서 온 그리기가 끼면 어느 판이든 한 번 늘어남
    for k in HN:
        a, z = HN[k], HO[k]
        i = next((i for i, (x, y) in enumerate(zip(a['html'], z['html'])) if x != y), None)
        ck('«%s» 화면 · 값 · 커서가 옛 줄과 같음 (%d자 · 커서 %s)' % (k, len(a['html']), a['at']), a['ok'] and a == z, [a['ok'], z['ok'], a['at'], z['at'], a['val'] == z['val'], len(z['html']), i is not None and (a['html'][max(0, i - 80):i + 120], z['html'][max(0, i - 80):i + 120])])
    ck('화면마다 다른 화면이 열렸음(같은 화면을 두 번 본 것이 아님)', len({x['html'] for x in HN.values()}) == len(VIEW))
    ck('다른 화면 오류 0', not e1 and not e2, [e1, e2])


def run():
    print('=' * 60); print(' 화면을 그릴 때 값 베끼기 검사 (his-qsopen)'); print('=' * 60)
    static()
    if not A.static:
        from playwright.sync_api import sync_playwright
        E.Quiet.base = served(True); E.NEW = served(False)
        socketserver.BaseServer.handle_error = lambda *a: None   # 쪽이 닫히며 끊긴 받기 글을 안 찍음
        srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(E.Quiet, directory=ROOT))
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        with sync_playwright() as pw:
            b = pw.chromium.launch(args=['--disable-audio-output'])
            for k, f in (('open', screen), ('view', view)):
                if k in A.only.split(','):
                    try:
                        f(b, srv.server_address[1])
                    except Exception as ex:
                        ck('화면 검사(%s)가 끝까지 돌지 못함' % k, False, repr(ex))
            b.close()
        srv.shutdown()
    print('-' * 60); print(' %s — %d개 중 실패 %d개%s' % ('통과' if all(E.R) else '실패', len(E.R), E.R.count(False), ' (글만 봄 · 화면 검사는 안 돌림)' if A.static else ''))
    return 0 if all(E.R) else 1


if __name__ == '__main__':
    sys.exit(run())
