# -*- coding: utf-8 -*-
"""FD1(12-29) 선생님 앱 «세트를 반별로 보기 · 보관함 폴더에 볼 사람 정하기» 시험 — class-admin.html(?demo=1 흉내 서버만).

실행: python _check/class_fd_tea_e2e.py [cls cell lis live twin win card fold fail who stu opt new del move edit old other look]   (없으면 모두)
  cls = 반 고르기 · 모든 세트 · 기억 / cell = 표 칸의 값 / lis = 듣기 줄 / live = 바뀐 칸만 새로 · 민 자리와 초점 그대로 · 쉬는 때 / twin = 같은 세트가 두 줄이면 한 줄 / win = 인쇄 · 합치기 창의 목록
  card = 세트 카드에 갔다 오기 · 인쇄 체크 / fold = 폴더 열고 닫기 · 잇달아 누름 / fail = 안 되면 되돌림 / who = 볼 사람 / stu = 학생 고르기 · 같은 번호 두 학생
  opt = 시험 방식 / new = 새 폴더 · 이름 바꾸기 · 세트 넣기 / del = 지우는 글 / move = 다른 폴더로 / edit = 폴더 세트 카드와 고치기 서랍 / old = 옛 서버
  other = 다른 선생님 / look = 폭 넷에서 넘침 · 글자 크기 · 25명 반
화면 그림 = HIS_FD_SHOTS 폴더(정했을 때만).  이름은 모두 지어낸 것.
"""
import json, os, sys, traceback
sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding='utf-8')
from playwright.sync_api import sync_playwright
from class_serve import Serve, ORIGIN

ONLY = set(sys.argv[1:])
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = os.environ.get('HIS_FD_SHOTS') or ''
RES = []
A, B2 = 'c-g1a', 'c-g2b'
F1, F2 = '고1 11월 모의', '교과서 2과'
# __c 부른 것 · __f 다음 답(net 끊김 · cut 서버는 했는데 답만 끊김 · 객체 그대로) · __d 다음 답까지 ms · __b 표 답에 덮어쓸 칸 {세트: {학생: 칸}}
SPY = """()=>{window.__c=[];window.__f={};window.__d={};window.__b={};var o=LecMock.staff.rpc;LecMock.staff.rpc=function(f,a){var t=this,g=arguments;__c.push([f,JSON.parse(JSON.stringify(a||{}))]);
  var q=__f[f],m=q&&q.length?q.shift():'',d=__d[f]||0;function run(){if(m==='net')return Promise.reject({message:'network'});if(m==='cut')return Promise.resolve(o.apply(t,g)).then(function(){return Promise.reject({message:'network'})});if(m)return Promise.resolve(m);
    return Promise.resolve(o.apply(t,g)).then(function(r){if(f!=='lec_set_board')return r;var x=r&&r.data?r.data:r;if(!x||!x.ok)return r;(x.sets||[]).concat(x.lis||[]).forEach(function(s){var c=__b[s.id],k;if(c)for(k in c){if(c[k])s.c[k]=c[k];else delete s.c[k];}});return r;});}
  return d?new Promise(function(y){setTimeout(y,d)}).then(run):run();}}"""


def ck(tag, name, cond, detail=''):
    RES.append(bool(cond))
    print(('ok  ' if cond else 'FAIL') + ' [%s] %s' % (tag, name) + ('' if cond else '  · ' + str(detail)[:600]), flush=True)


def page(b, w=1280, h=860, q='', go=True, pre=''):
    c = b.new_context(viewport={'width': w, 'height': h}, locale='ko-KR', timezone_id='Asia/Seoul', service_workers='block')
    c.route('**/*', lambda r: r.continue_() if r.request.url.startswith(ORIGIN) else r.abort())
    if pre:   # 연습 서버 파일 끝에 붙임(화면이 읽기 전)
        c.route('**/class-mock.js*', lambda r: r.fulfill(body=open(os.path.join(ROOT, 'class-mock.js'), encoding='utf-8').read() + '\n' + pre, content_type='application/javascript; charset=utf-8'))
    p = c.new_page(); p.set_default_timeout(8000); p.errs = []
    p.on('pageerror', lambda e: p.errs.append(str(e)[:300]))
    p.on('console', lambda m: p.errs.append(m.text[:300]) if m.type == 'error' and 'ERR_FAILED' not in m.text else None)
    boot(p, q, go)
    return p


def boot(p, q='', go=True):
    p.goto(ORIGIN + '/class-admin.html?demo=1' + q)
    p.wait_for_selector('.tabs .ni', state='attached'); p.wait_for_timeout(400)
    p.evaluate(SPY)
    if go:
        p.evaluate("()=>document.querySelector('.tabs [data-v=set]').click()")
        p.wait_for_selector('#fd-r, .fd-old, [data-act=fdAll], .sxt', state='attached'); p.wait_for_timeout(700)


def shot(p, n):
    if SHOTS:
        p.screenshot(path=os.path.join(SHOTS, 'fd_%s.png' % n))


def wait(p, js, ms=4000, arg=None):
    try:
        p.wait_for_function(js, arg=arg, timeout=ms); return True
    except Exception:
        return False


def T(p, s): return p.evaluate("s=>{var e=document.querySelector(s);return e?e.innerText.trim():''}", s)
def TS(p, s): return p.evaluate("s=>[].map.call(document.querySelectorAll(s),e=>e.innerText.replace(/\\s+/g,' ').trim())", s)
def cl(p, s, ms=250): p.locator(s).first.click(); p.wait_for_timeout(ms)
def toast(p, t): return wait(p, "t=>document.body.innerText.indexOf(t)>=0", 4000, t)
def calls(p, f): return p.evaluate("f=>__c.filter(x=>x[0]===f).map(x=>x[1])", f)
def seg(p, v): cl(p, '[data-act=bxSeg][data-v="%s"]' % v, 500)
def fo(p, n): cl(p, '[data-act=bxF][data-v="%s"], [data-act=bxFo2][data-v="%s"], .bx-f:has-text("%s")' % (n, n, n), 350)
def on(p, s): return p.get_attribute(s, 'aria-pressed') == 'true'
def rows(p): return p.evaluate("()=>[].map.call(document.querySelectorAll('.fd-t tr'),r=>r.classList.contains('f')?'#'+r.innerText.trim():r.hasAttribute('data-r')?r.querySelector('[data-act=fdSet]').innerText.trim():null).filter(x=>x)")
def heads(p): return p.evaluate("()=>[].map.call(document.querySelectorAll('.fd-t thead th'),e=>e.innerText.trim()).slice(1)")
def row(p, t): return p.evaluate("t=>{var r=[].filter.call(document.querySelectorAll('.fd-t tr[data-r]'),x=>x.querySelector('[data-act=fdSet]').innerText.trim()===t)[0];return r?{id:r.querySelector('[data-act=fdSet]').dataset.s,c:[].map.call(r.cells,x=>x.innerText.trim().split('\\n')[0].replace('✓','')).slice(1),t:[].map.call(r.cells,x=>x.title).slice(1),sid:[].map.call(r.cells,x=>x.dataset.c).slice(1),ck:[].map.call(r.cells,x=>x.innerText.indexOf('✓')>=0).slice(1),dot:[].map.call(r.cells,x=>!!x.querySelector('u')).slice(1),col:[].map.call(r.cells,x=>getComputedStyle(x).color).slice(1)}:null}", t)


def openf(p, *names):
    """«반» 화면에서 폴더를 켬"""
    if p.get_attribute('[data-act=fdOpen]', 'aria-expanded') != 'true':
        cl(p, '[data-act=fdOpen]')
    for n in names:
        s = '[data-act=fdTog][data-v="%s"]' % n
        if not on(p, s):
            cl(p, s); toast(p, '에 열었어요')
    p.wait_for_timeout(700)


def LAST(p, f): return p.evaluate("f=>(LecMock.foldRows()||[]).filter(x=>x.folder===f)[0]||null", f)


def done(p, tag): ck(tag, '화면 오류 없음', not p.errs, p.errs)


def t_cls(b):
    t = 'cls'; p = page(b)
    ck(t, '두 칸 이름만', TS(p, '#bx-seg button') == ['반', '보관함'], TS(p, '#bx-seg button'))
    ck(t, '처음 = 첫 반의 표', T(p, '.fd-hd h2') == '고1 A반' and '학생' in T(p, '.fd-hd .mut') and p.query_selector('.fd-t'), T(p, '.fd-hd'))
    ck(t, '표 머리 = 그 반 학생 이름 차례', heads(p) == ['김하늘', '박구름', '이바다', '정단비', '최새봄'], heads(p))
    ck(t, '채운 초록 단추 하나', p.locator('.sx .btn.fill:visible').count() == 1, TS(p, '.btn.fill'))
    x = TS(p, '.fd-cs [data-act=fdCls], [data-act=fdCls]')
    ck(t, '반 줄 = 이름과 학생 수', x and x[0].replace(' ', '') == '고1A반5명', x)
    ck(t, '세트 없는 반은 접힘', '세트 없는 반 1' in T(p, '.sx-l') and '고2 B반' not in T(p, '.sx-l'), T(p, '.sx-l'))
    cl(p, '[data-act=fdNoc]'); cl(p, '[data-act=fdCls][data-c=%s]' % B2, 600)
    ck(t, '세트 없는 반 = «아직 연 폴더가 없어요» · 폴더 칩이 펼쳐짐', '아직 연 폴더가 없어요' in T(p, '.sx-r') and p.locator('[data-act=fdTog]').count() >= 2, T(p, '.sx-r'))
    p.reload(); p.wait_for_selector('.tabs .ni', state='attached'); p.evaluate("()=>document.querySelector('.tabs [data-v=set]').click()"); p.wait_for_timeout(900)
    ck(t, '새로 열어도 고른 반 기억', T(p, '.fd-hd h2') == '고2 B반', T(p, '.fd-hd h2'))
    p.evaluate(SPY)
    cl(p, '[data-act=fdCls][data-c=%s]' % A, 500); cl(p, '[data-act=sxNew]', 400)
    ck(t, '새 세트 = 지금 반이 켜진 채', '고1 A반' in ' '.join(TS(p, '#sd-cls .on, #sd-cls [aria-pressed=true]')), TS(p, '#sd-cls .on'))
    p.keyboard.press('Escape'); p.wait_for_timeout(400)
    cl(p, '[data-act=fdAll]', 700)
    ck(t, '«모든 세트» = 예전 목록 · «‹ 반별로 보기»', p.query_selector('.sxt') and T(p, '[data-act=fdBoard]') == '‹ 반별로 보기' and not p.query_selector('.fd-t'))
    ck(t, '«모든 세트»를 기억', p.evaluate("()=>localStorage.getItem('hc-set-cls')") == '*')
    cl(p, '[data-act=fdBoard]', 600); ck(t, '반별로 돌아오면 보던 반', T(p, '.fd-hd h2') == '고1 A반')
    done(p, t)
    # 세트가 하나도 없는 반: 저절로 펼쳐진 칩은 누른 뒤에도 그대로(둘째 폴더를 바로 누를 수 있게)
    q = page(b); cl(q, '[data-act=fdNoc]'); cl(q, '[data-act=fdCls][data-c=%s]' % B2, 600); s1, s2 = ('[data-act=fdTog][data-v="%s"]' % x for x in (F1, F2))
    q.click(s1); toast(q, '고2 B반에 열었어요'); q.wait_for_timeout(1500); ck(t, '세트 없는 반: 하나 눌러도 칩이 안 접힘', q.locator(s2).count() == 1 and on(q, s1), T(q, '.sx-r')[:200])
    q.click(s2); q.wait_for_timeout(1500); ck(t, '세트 없는 반: 둘째 폴더도 열림', on(q, s1) and on(q, s2) and '#' + F2 in rows(q), rows(q)); done(q, t)
    # 반을 고른 적이 없을 때: 저절로 고른 반의 마지막 폴더를 꺼도 그 반에 머묾
    q = page(b, go=False); q.evaluate("async()=>{var r=await LecMock.staff.rpc('lec_set_list_staff',{}),a=((r.data||r).items||[]);for(var i=0;i<a.length;i++)await LecMock.staff.rpc('lec_set_del',{p_set:a[i].id})}")
    q.evaluate("()=>LecMock.staff.rpc('lec_fold_put',{p_folder:'%s',p_d:{cls:['%s']}})" % (F1, B2)); q.evaluate("()=>document.querySelector('.tabs [data-v=set]').click()"); q.wait_for_timeout(1300)
    if T(q, '.fd-hd h2') == '고2 B반':
        cl(q, '[data-act=fdOpen]'); q.click(s1); toast(q, '고2 B반을 닫았어요'); q.wait_for_timeout(1500)
        ck(t, '저절로 고른 반의 마지막 폴더를 꺼도 그 반에 머묾', T(q, '.fd-hd h2') == '고2 B반' and q.locator(s1).count() == 1 and not on(q, s1), T(q, '.fd-hd h2'))
    else:
        ck(t, '저절로 고른 반 = 폴더 세트만 있는 반', False, T(q, '#main')[:400])
    done(q, t)


CKC = "()=>{var e=[].filter.call(document.querySelectorAll('.fd-t td *'),x=>x.textContent.trim()==='✓').pop();return e?getComputedStyle(e).color:''}"
VOC = {'김하늘': ({'t': 'pass', 'b': 92, 'n': 1, 's': 9}, '92'), '박구름': ({'t': 'fail', 'b': 70, 'n': 2, 's': 9}, '70'), '이바다': (None, '–'),
       '정단비': ({'t': 'open', 'b': None, 'n': 0, 's': 3}, '보는 중'), '최새봄': ({'t': 'pass', 'b': 100, 'n': 3, 's': 9}, '100')}


def seed(p, t, m):
    r = row(p, t)
    names = heads(p)
    p.evaluate("([i,c])=>{__b[i]=c}", [r['id'], {r['sid'][names.index(n)]: v for n, v in m.items()}])


def tick(p, ms=5600):
    """15초를 기다리지 않고 표만 새로: 탭이 다시 보일 때의 길을 씀(5초가 넘은 것처럼 · 앱 전체 새로 읽기는 안 걸리게 짧게)"""
    p.evaluate("()=>{var d=Date.prototype.getTime;Date.prototype.getTime=function(){return d.call(this)+%d};document.dispatchEvent(new Event('visibilitychange'));Date.prototype.getTime=d}" % ms)
    p.wait_for_timeout(500)


def t_cell(b):
    t = 'cell'; p = page(b); openf(p, F1)
    a = [x for x in rows(p) if x[0] != '#']; v = '29~35번'
    ck(t, '폴더 아래 묶음 · 이름은 폴더 이름을 뺌 · 폴더 차례', rows(p)[:4] == ['#' + F1, '18~24번', '29~35번', '36~40번'], rows(p))
    ck(t, '«폴더 없이 올린 세트» 묶음', '#폴더 없이 올린 세트' in rows(p), rows(p))
    gu = p.evaluate("()=>{var e=document.querySelector('[data-kd=gu]');return e?e.closest('tr').querySelector('[data-act=fdSet]').innerText.trim():''}")
    seed(p, v, {k: x[0] for k, x in VOC.items()})
    seed(p, gu, {'김하늘': {'d': 8, 'k': 8, 'a': 0, 'm': 10, 'y': 0}, '박구름': {'d': 10, 'k': 10, 'a': 0, 'm': 10, 'y': 0}, '이바다': {'d': 7, 'k': 5, 'a': 0, 'm': 10, 'y': 2}, '정단비': None, '최새봄': {'d': 10, 'k': 0, 'a': 0, 'm': 10, 'y': 10}})
    tick(p); r = row(p, v); n = heads(p)
    ck(t, '어휘 칸 값', r['c'] == [VOC[x][1] for x in n], r['c'])
    ck(t, '✓ 는 통과만', r['ck'] == [n_ in ('김하늘', '최새봄') for n_ in n], r['ck'])
    ck(t, '안 함은 흐리게 #A39B88 · 점수는 먹색', r['col'][n.index('이바다')] == 'rgb(163, 155, 136)' or 'A39B88' in p.content(), r['col'])
    ck(t, '✓ 는 황동 #9A7430', p.evaluate(CKC) == 'rgb(154, 116, 48)', p.evaluate(CKC))
    ck(t, '칸에 말(이름 · 결과)', '김하늘 · 92점 통과' in r['t'][n.index('김하늘')] and '안 함' in r['t'][n.index('이바다')], r['t'])
    g = row(p, gu)
    ck(t, '구문 칸 8/10 · 다 좋아요면 ✓ · 안 들은 녹음 점', [g['c'][n.index(x)] for x in ('김하늘', '박구름', '이바다', '정단비')] == ['8/10', '10/10', '7/10', '–'] and g['ck'][n.index('박구름')] and g['dot'][n.index('이바다')] and not g['dot'][n.index('김하늘')], g)
    j = n.index('최새봄')
    ck(t, '구문을 모두 냈으면 듣지 않아도 ✓ · 안 들은 녹음은 ✓ 위의 점(칸 밖으로 안 나감)', g['c'][j] == '10/10' and g['ck'][j] and g['dot'][j] and '안 들은 녹음 10' in g['t'][j] and
       p.evaluate("()=>{var u=document.querySelector('.fd-t td i u'),r=u.getBoundingClientRect(),c=u.closest('td').getBoundingClientRect();return r.width>=4&&r.right<=c.right&&r.top>=c.top}"), g)
    seed(p, gu, {'최새봄': {'d': 10, 'k': 0, 'a': 1, 'm': 10, 'y': 9}}); tick(p, 11600); g = row(p, gu)
    ck(t, '«다시»가 하나라도 있으면 ✓ 없음', g['c'][j] == '10/10' and not g['ck'][j] and g['dot'][j] and '다시 1' in g['t'][j], g)
    ck(t, '머리 칸 scope', p.locator('.fd-t thead th[scope=col]').count() == 6 and p.locator('.fd-t tr[data-r] th[scope=row]').count() == len(a) and p.locator('.fd-t tr.f th[scope=rowgroup]').count() >= 2)
    cl(p, '.fd-t tr.f [data-act=fdGoF]', 600)
    ck(t, '폴더 이름 → 보관함의 그 폴더', p.query_selector('.fd-who') and F1 in T(p, '.sx-r h2'), T(p, '.sx-r'))
    seg(p, ''); shot(p, 't_칸'); done(p, t)


def t_lis(b):
    t = 'lis'; p = page(b, q='&lis=1'); p.wait_for_timeout(800); a = rows(p)
    ck(t, '«듣기» 묶음', '#듣기' in a, a); v = a[a.index('#듣기') + 1]; r = row(p, v); n = heads(p); i = r['id'].replace('lis:', '')
    p.evaluate("([i,c])=>{__b[i]=c}", [i, dict(zip([r['sid'][n.index(x)] for x in ('김하늘', '박구름', '이바다')], [{'g': 1, 'ok': 14, 'm': 17, 'p': 17}, {'g': 0, 'ok': 0, 'm': 17, 'p': 5}, None]))]); tick(p); r = row(p, v)
    ck(t, '듣기 칸 14/17 · 듣는 중 · 안 함', [r['c'][n.index(x)] for x in ('김하늘', '박구름', '이바다')] == ['14/17', '듣는 중', '–'], r)
    cl(p, '[data-act=fdSet][data-s="%s"]' % r['id'], 900); ck(t, '이름을 누르면 듣기 카드 · 돌아오는 단추', T(p, '[data-act=fdBack]') == '‹ 고1 A반' and v in T(p, '.sx-r'), T(p, '.sx-r')[:200])
    cl(p, '[data-act=fdBack]', 500); ck(t, '돌아오면 표', bool(p.query_selector('.fd-t'))); shot(p, 't_듣기'); done(p, t)


def t_live(b):
    t = 'live'; p = page(b); openf(p, F1); v = '29~35번'
    r = row(p, v); p.evaluate("()=>{window.__t=document.querySelector('.fd-t')}")
    p.focus('[data-act=fdSet][data-s="%s"]' % r['id'])
    seed(p, v, {'김하늘': {'t': 'pass', 'b': 95, 'n': 1, 's': 9}}); tick(p)
    ck(t, '바뀐 칸만 바뀜(표는 그대로)', p.evaluate("()=>document.querySelector('.fd-t')===window.__t") and row(p, v)['c'][0] == '95', row(p, v))
    ck(t, '방금 들어온 칸 바탕', p.locator('.fd-t td.hit').count() == 1)
    ck(t, '초점 그대로', p.evaluate("()=>document.activeElement.dataset.s") == r['id'])
    ck(t, '읽어 주는 말', '김하늘' in p.evaluate("()=>document.getElementById('fd-live').textContent"))
    p.wait_for_timeout(4500); ck(t, '바탕이 사라짐', p.locator('.fd-t td.hit').count() == 0)
    n = len(calls(p, 'lec_set_board')); p.wait_for_timeout(15500); m = calls(p, 'lec_set_board')
    ck(t, '15초마다 이 반만', len(m) - n >= 1 and all(x.get('p_cls') == A for x in m), m)
    cl(p, '[data-act=sxNew]', 300); n = len(calls(p, 'lec_set_board')); p.wait_for_timeout(16500)
    ck(t, '서랍이 열려 있으면 쉼', len(calls(p, 'lec_set_board')) == n); p.keyboard.press('Escape'); p.wait_for_timeout(300)
    p.evaluate("()=>Object.defineProperty(document,'hidden',{get:()=>true,configurable:true})"); n = len(calls(p, 'lec_set_board')); p.wait_for_timeout(16500)
    ck(t, '탭이 안 보이면 쉼', len(calls(p, 'lec_set_board')) == n)
    done(p, t)


def t_twin(b):
    t = 'twin'; p = page(b); n0 = rows(p)
    ck(t, '먼저 손으로 올린 세트 한 줄', n0.count('18~24번') == 1, n0)
    hand = row(p, '18~24번')['id']; seed(p, '18~24번', {'김하늘': {'t': 'fail', 'b': 60, 'n': 1, 's': 3}})
    openf(p, F1)
    ck(t, '폴더를 열어도 같은 세트는 한 줄', rows(p).count('18~24번') == 1, rows(p))
    ck(t, '대표 = 손으로 올린 세트', row(p, '18~24번')['id'] == hand, row(p, '18~24번'))
    ids = p.evaluate("()=>__c.length&&Promise.resolve(LecMock.staff.rpc('lec_set_board',{p_cls:'%s'})).then(r=>(r.data||r).sets.map(s=>s.id))" % A)
    its = p.evaluate("()=>Promise.resolve(LecMock.staff.rpc('lec_set_list_staff',{})).then(r=>(r.data||r).items.map(s=>[s.id,s.box||'',!!s.fold]))")
    bx = [x[1] for x in its if x[0] == hand][0]; tw = [x[0] for x in its if x[1] == bx and x[2]]
    ck(t, '서버에는 두 세트', bx and len(tw) == 1 and tw[0] in ids, [bx, tw, ids])
    n = heads(p); sid = row(p, '18~24번')['sid'][n.index('김하늘')]
    p.evaluate("([a,b,s])=>{__b[a]={};__b[b]={};__b[a][s]={t:'fail',b:60,n:1,s:3};__b[b][s]={t:'pass',b:96,n:1,s:3}}", [hand, tw[0], sid]); tick(p)
    ck(t, '더 좋은 결과를 보임', row(p, '18~24번')['c'][n.index('김하늘')] == '96', row(p, '18~24번'))
    p.evaluate("([a,b,s])=>{__b[a][s]=__b[b][s]={t:'pass',b:97,n:1,s:3,x:b}}", [hand, tw[0], sid]); tick(p)
    p.locator('.fd-t tr[data-r]', has_text='18~24번').locator('td').nth(n.index('김하늘')).click()
    p.wait_for_timeout(700)
    ck(t, '기록이 다른 세트에 있으면 그 세트 카드', '폴더 ·' in T(p, '.sx-r'), T(p, '.sx-r')[:200])
    cl(p, '[data-act=fdBack]', 500); cl(p, '[data-act=fdSet][data-s="%s"]' % hand, 700)
    ck(t, '이름을 누르면 대표의 카드', '폴더 ·' not in T(p, '.sx-r .sx-hd') and '18~24번' in T(p, '.sx-r .sx-hd'), T(p, '.sx-r')[:200])
    done(p, t)


WPT = """()=>{var o={},k='';[].forEach.call(document.querySelectorAll('#pt .q-ls>*'),function(e){if(e.tagName==='H5'){k=e.innerText.trim();o[k]=[]}else if(e.classList.contains('q-li')&&k!=='보관함')o[k].push(e.querySelector('b').innerText.trim())});return o}"""
WMZ = """()=>{var o={},k='';[].forEach.call(document.querySelectorAll('#mz .mz-ls>*'),function(e){if(e.classList.contains('mz-g')){k=e.innerText.trim();o[k]=[]}else if(e.classList.contains('mz-pk'))o[k].push(e.querySelector('b').innerText.trim())});return o}"""


def t_win(b):
    """인쇄 창 · 합치기 창의 세트 목록: 손으로 올린 것과 폴더 것이 같은 반이면 이름 한 번 · 고른 학생만 보는 세트는 그 이름으로 · 닫힌 폴더의 세트는 없음"""
    t = 'win'; p = page(b); seg(p, 'box'); fo(p, F2); cl(p, '[data-act=fdPk]'); cl(p, '[data-act=fdPc][data-c=%s]' % A)
    p.click('.fd-pn [data-act=fdStu]:has-text("정단비")'); toast(p, '정단비 학생에게 열었어요'); p.wait_for_timeout(700); seg(p, ''); openf(p, F1)
    for w, act, js, shut in (('인쇄 창', 'ptOpen', WPT, '#pt [data-p=x], #pt .q-x'), ('합치기 창', 'mzOpen', WMZ, '#mz [data-z=x], #mz .mz-x')):
        cl(p, '.sx-l [data-act=%s]' % act, 900); g = p.evaluate(js); a = g.get('고1 A반') or []
        ck(t, w + ': 폴더 세트와 손 세트가 같은 반이면 이름 한 번', a and len(a) == len(set(a)) and len([x for x in a if '18~24번' in x]) == 1 and [x for x in a if '29~35번' in x], g)
        ck(t, w + ': 고른 학생만 보는 세트는 그 이름으로', len(g.get('정단비') or []) >= 1 and '반 없음' not in g, g)
        shot(p, 'win_' + act); p.keyboard.press('Escape'); p.wait_for_timeout(500)
        if p.query_selector('#pt, #mz'): cl(p, shut, 500)
    cl(p, '[data-act=fdTog][data-v="%s"]' % F1, 900)
    for w, act, js, shut in (('인쇄 창', 'ptOpen', WPT, '#pt [data-p=x], #pt .q-x'), ('합치기 창', 'mzOpen', WMZ, '#mz [data-z=x], #mz .mz-x')):
        cl(p, '.sx-l [data-act=%s]' % act, 900); g = p.evaluate(js); a = g.get('고1 A반') or []
        ck(t, w + ': 닫은 폴더의 세트는 없고 손 세트는 그대로', '반 없음' not in g and len([x for x in a if '18~24번' in x]) == 1 and not [x for x in a if '36~40번' in x], g)
        p.keyboard.press('Escape'); p.wait_for_timeout(500)
        if p.query_selector('#pt, #mz'): cl(p, shut, 500)
    done(p, t)


def t_card(b):
    t = 'card'; p = page(b, 1280, 560); openf(p, F1); r = row(p, '36~40번')
    s = '[data-act=fdSet][data-s="%s"]' % r['id']
    p.locator(s).scroll_into_view_if_needed(); y = p.evaluate("()=>window.scrollY"); cl(p, s, 700)
    ck(t, '세트 이름 → 지금 세트 카드 · 위에 «‹ 고1 A반»', T(p, '[data-act=fdBack]') == '‹ 고1 A반' and '36~40번' in T(p, '.sx-r'), T(p, '.sx-r')[:200])
    ck(t, '왼쪽 반 목록은 그대로', p.locator('[data-act=fdCls]').count() >= 1)
    cl(p, '[data-act=fdBack]', 600)
    ck(t, '돌아오면 표 · 보던 자리 · 누르던 이름', p.query_selector('.fd-t') and abs(p.evaluate("()=>window.scrollY") - y) < 4 and p.evaluate("()=>document.activeElement.dataset.s") == r['id'], [y, p.evaluate("()=>window.scrollY")])
    i = heads(p).index('이바다'); p.locator('.fd-t tr[data-r]', has_text='18~24번').locator('td').nth(i).click(); p.wait_for_timeout(900)
    ck(t, '칸 → 그 학생 줄이 펼쳐진 채', '이바다' in ' '.join(TS(p, '.sx-r [aria-expanded=true]')), TS(p, '.sx-r [aria-expanded=true]'))
    cl(p, '[data-act=fdBack]', 500)
    for x in ('18~24번', '29~35번'):
        p.locator('.fd-t tr[data-r]', has_text=x).locator('[data-chg=lpPick]').check(); p.wait_for_timeout(150)
    ck(t, '체크 둘 · 왼쪽 단추에 수', p.locator('.fd-t [data-chg=lpPick]:checked').count() == 2, TS(p, '.lp-hd button'))
    cl(p, '.lp-hd [data-act=ptOpen]', 1800); shot(p, 't_인쇄')
    ck(t, '«인쇄» = 고른 두 세트로 열림', '18~24번' in T(p, 'body') and '29~35번' in T(p, 'body') and p.evaluate("()=>!!document.querySelector('.pt, #pt, [id^=pt-], .pt-w')"), T(p, 'body')[-300:])
    done(p, t)


def t_fold(b):
    t = 'fold'; p = page(b)
    ck(t, '«폴더 열기»는 접힌 채', p.locator('[data-act=fdTog]').count() == 0)
    cl(p, '[data-act=fdOpen]'); ck(t, '그 자리에서 폴더 칩', [F1, F2] == TS(p, '[data-act=fdTog]')[:2], TS(p, '[data-act=fdTog]'))
    s1, s2 = ('[data-act=fdTog][data-v="%s"]' % x for x in (F1, F2))
    p.evaluate("()=>{__d.lec_fold_put=700}"); p.click(s1); p.wait_for_timeout(60)
    ck(t, '누른 즉시 켜짐', on(p, s1)); ck(t, '알림 «고1 A반에 열었어요»', toast(p, '고1 A반에 열었어요'))
    p.wait_for_timeout(900); ck(t, '표에 폴더 묶음이 나옴', '#' + F1 in rows(p) and '29~35번' in rows(p), rows(p))
    c = calls(p, 'lec_fold_put'); ck(t, '보낸 값 = 전체 목록', c == [{'p_folder': F1, 'p_d': {'cls': [A], 'sids': []}}], c)
    p.click(s1); ck(t, '닫음 알림에 기록 이야기', toast(p, '고1 A반을 닫았어요. 기록은 남아 있어요')); p.wait_for_timeout(1000)
    ck(t, '닫으면 표에서 사라짐', '29~35번' not in rows(p) and '18~24번' in rows(p), rows(p))
    for _ in range(3):
        p.click(s1); p.wait_for_timeout(40)
    p.click(s2); toast(p, F2) ; p.wait_for_timeout(3600)
    ck(t, '잇달아 셋 + 다른 폴더 → 마지막 상태', on(p, s1) and on(p, s2), [on(p, s1), on(p, s2)])
    last = [x for x in calls(p, 'lec_fold_put') if x['p_folder'] == F1][-1]; ck(t, '마지막에 보낸 것 = 켜짐', last['p_d']['cls'] == [A], last)
    ck(t, '표에 두 폴더', '#' + F1 in rows(p) and '#' + F2 in rows(p), rows(p)); shot(p, 't_폴더 열기')
    done(p, t)


def t_fail(b):
    t = 'fail'; p = page(b); cl(p, '[data-act=fdOpen]'); s = '[data-act=fdTog][data-v="%s"]' % F1
    p.evaluate("()=>{__f.lec_fold_put=['net','net','net']}"); p.click(s)
    ck(t, '끊기면 까닭을 알림', toast(p, '바꾸지 못했어요')); ck(t, '되돌아감', wait(p, "s=>document.querySelector(s).getAttribute('aria-pressed')==='false'", 4000, s))
    p.evaluate("()=>{__f.lec_fold_put=[]}"); p.wait_for_timeout(500); p.click(s); ck(t, '다시 누르면 열림', toast(p, '고1 A반에 열었어요') and on(p, s))
    p.wait_for_timeout(600); p.evaluate("()=>{__f.lec_set_board=['net']}"); tick(p); ck(t, '표를 못 읽어도 보던 표는 그대로', '29~35번' in rows(p), rows(p))
    seg(p, 'box'); fo(p, F1); p.evaluate("()=>{__f.lec_fold_put=[{ok:false,err:'cls'}]}"); w = '[data-act=fdWho][data-c=%s]' % B2; p.click(w)
    ck(t, '보관함에서도 되돌림 · 까닭', toast(p, '바꾸지 못했어요. 반이 바뀌었어요') and wait(p, "s=>document.querySelector(s).getAttribute('aria-pressed')==='false'", 4000, w))
    q = page(b, go=False); q.evaluate("()=>{__f.lec_set_board=Array(60).fill('net');document.querySelector('.tabs [data-v=set]').click()}"); q.wait_for_timeout(3500)
    ck(t, '표를 처음부터 못 읽으면 다시 불러오기', '결과를 불러오지 못했어요' in T(q, '.sx-r'), T(q, '.sx-r'))
    q.evaluate("()=>{__f.lec_set_board=[]}"); cl(q, '[data-act=fdRe]', 800); ck(t, '눌러서 다시 읽음', '불러오지 못했어요' not in T(q, '.sx-r') and '–' in T(q, '.fd-t'))
    r = page(b, go=False); r.route('**/class-fold-t.js*', lambda x: x.abort()); r.evaluate("()=>document.querySelector('.tabs [data-v=set]').click()"); r.wait_for_timeout(900)
    ck(t, '화면 부품을 못 읽음 = 다시 하기', '화면을 불러오지 못했어요' in T(r, '.sx-r'), T(r, '.sx-r')); r.unroute('**/class-fold-t.js*'); cl(r, '[data-act=fdTry]', 1200)
    ck(t, '다시 누르면 표', bool(r.query_selector('.fd-t')), T(r, '.sx-r'))
    r = page(b, go=False, q='&fold=1'); r.route('**/class-fold-t.js*', lambda x: x.abort())
    r.evaluate("()=>document.querySelector('.tabs [data-v=set]').click()"); r.wait_for_timeout(900); seg(r, 'box'); fo(r, F1)
    ck(t, '보관함에서도 부품을 못 읽음 = 한 줄과 다시 하기', '볼 사람을 불러오지 못했어요' in T(r, '.sx-r') and T(r, '.sx-r [data-act=fdTry]') == '다시 불러오기' and not r.query_selector('.fd-who'), T(r, '.sx-r')[:300]); shot(r, 't_볼 사람 못 읽음')
    cl(r, '[data-act=bxFdel]'); ck(t, '그때도 지우기 글은 학생 폰에서 사라진다고', '학생 폰에서도 사라져요' in T(r, '.sx-ask'), T(r, '.sx-ask')); cl(r, '[data-act=bxNo]')
    r.locator('.bx-t tbody input[type=checkbox]').nth(1).check(); r.wait_for_timeout(250); cl(r, '[data-act=bxMv]'); r.select_option('#bx-mv-s', 'f:' + F2); r.wait_for_timeout(200)
    ck(t, '그때도 옮기기 글이 나옴', '아직 닫혀 있어 학생 폰에서 사라져요' in T(r, '#bx-mvn'), T(r, '#bx-mvn')); cl(r, '[data-act=bxNo]'); r.locator('.bx-t tbody input[type=checkbox]').nth(1).uncheck(); r.wait_for_timeout(250)
    r.unroute('**/class-fold-t.js*'); cl(r, '.sx-r [data-act=fdTry]', 1200); ck(t, '다시 누르면 볼 사람 칸', on(r, '[data-act=fdWho][data-c=%s]' % A) and '불러오지 못했어요' not in T(r, '.sx-r'), T(r, '.sx-r')[:300])
    # 서버는 했는데 답만 끊김: 이름 바꾸기 · 모두 옮기기 · 폴더 지우기 = 목록으로 알아봄
    q = page(b); openf(q, F1); seg(q, 'box'); fo(q, F1); cl(q, '[data-act=bxRen]'); q.fill('#bx-ren', '끊긴 이름'); q.evaluate("()=>{__f.lec_fold_put=['cut'];__d.lec_fold_put=500}"); cl(q, '[data-act=bxRenGo]', 120)
    q.evaluate("c=>{document.querySelector('[data-act=fdWho][data-c='+c+']').click()}", B2); q.wait_for_timeout(3200); x = LAST(q, '끊긴 이름')
    ck(t, '이름 바꾸기의 답만 끊김 = 새 이름으로 이어짐 · 그사이 누른 반도 남음', '끊긴 이름' in T(q, '.sx-r h2') and x and sorted(x['class_ids']) == sorted([A, B2]) and not q.query_selector('.sx-ask, .bx-ask') and '지워진 폴더' not in q.evaluate("()=>document.body.innerText"), [T(q, '.sx-r')[:200], x])
    q.evaluate("()=>{__d={};__f.lec_box_move=['cut']}")
    for i in range(q.locator('.bx-t tbody input[type=checkbox]').count()): q.locator('.bx-t tbody input[type=checkbox]').nth(i).check(); q.wait_for_timeout(80)
    cl(q, '[data-act=bxMv]'); q.select_option('#bx-mv-s', '+'); q.wait_for_timeout(150); q.fill('#bx-mv-n', '끊긴 옮기기'); cl(q, '[data-act=bxMvGo]', 1800); x = LAST(q, '끊긴 옮기기')
    ck(t, '모두 옮기기의 답만 끊김 = 새 폴더로 이어짐', '끊긴 옮기기' in T(q, '.sx-r h2') and x and on(q, '[data-act=fdWho][data-c=%s]' % A) and not q.query_selector('.sx-ask, .bx-ask'), [T(q, '.sx-r')[:200], x])
    q.evaluate("()=>{__f.lec_fold_del=['cut']}"); cl(q, '[data-act=bxFdel]'); cl(q, '[data-act=bxFdelGo]', 1800)
    ck(t, '폴더 지우기의 답만 끊김 = 지워진 것으로', not q.query_selector('.sx-ask, .bx-ask') and not any('끊긴 옮기기' in x for x in TS(q, '.bx-fb')) and '못했어요' not in T(q, '.sx-r'), [TS(q, '.bx-fb'), T(q, '.sx-r')[:200]])
    q = page(b); seg(q, 'box'); fo(q, F1); cl(q, '[data-act=bxRen]'); q.fill('#bx-ren', '안 된 이름'); q.evaluate("()=>{__f.lec_fold_put=['net']}"); cl(q, '[data-act=bxRenGo]', 50); x = toast(q, '인터넷 연결을 확인해 주세요'); q.wait_for_timeout(900)
    r = page(b); seg(r, 'box'); fo(r, F1); r.evaluate("async f=>{await LecMock.staff.rpc('lec_fold_put',{p_folder:f,p_d:{name:'딴 창 이름'}});__f.lec_fold_del=['net']}", F1); cl(r, '[data-act=bxFdel]'); cl(r, '[data-act=bxFdelGo]', 50); y = toast(r, '인터넷 연결을 확인해 주세요'); r.wait_for_timeout(700)
    ck(t, '이름만 바뀐 폴더를 지워진 것으로 여기지 않음', y and r.evaluate("()=>LecMock.db().box.filter(x=>x.folder==='딴 창 이름').length") == 3, [y, T(r, '.sx-r')[:200]]); done(r, t)
    ck(t, '정말 안 됐으면 까닭 · 적던 이름 그대로', x and F1 in T(q, '.sx-r h2') and q.input_value('#bx-ren') == '안 된 이름' and not LAST(q, '안 된 이름'), [x, T(q, '.sx-r')[:160]])
    done(q, t); done(p, t)


def t_who(b):
    t = 'who'; p = page(b); seg(p, 'box')
    ck(t, '왼쪽 = 엑셀 넣기(초록 하나) · ＋ 새 폴더', p.locator('.sx .btn.fill:visible').count() == 1 and '엑셀 넣기' in T(p, '.sx .btn.fill') and T(p, '[data-act=fdNew]') == '＋ 새 폴더', TS(p, '.btn.fill'))
    x = TS(p, '.bx-fb'); ck(t, '폴더 줄 = 이름 · 세트와 어휘 수 · 볼 사람', '세트 3 · 어휘 60' in x[0] and '아직 닫혀 있어요' in x[0], x)
    fo(p, F1); ck(t, '아무도 없을 때 한 줄', '볼 반을 누르면 이 폴더의 세트가 학생 폰에 바로 나와요' in T(p, '.fd-who'), T(p, '.fd-who'))
    ck(t, '머리 글 단추 셋', [x for x in TS(p, '.sx-r .sx-ac button')] == ['세트 넣기', '이름 바꾸기', '폴더 지우기'], TS(p, '.sx-r .sx-ac button'))
    w = '[data-act=fdWho][data-c=%s]' % A; p.click(w); ck(t, '누른 즉시 초록 · 알림', on(p, w) and toast(p, '고1 A반에 열었어요')); p.wait_for_timeout(700)
    ck(t, '한 줄이 바뀜 · 폴더 줄도', '폴더 이름도 학생 폰에 그대로 보여요' in T(p, '.fd-who') and '고1 A반' in TS(p, '.bx-fb')[0], TS(p, '.bx-fb'))
    ck(t, '«따로 올린 반»은 손으로 올린 것만', '따로 올린 반' in T(p, '.bx-t thead') and TS(p, '.bx-t td.up')[1] in ('–', ''), TS(p, '.bx-t td.up'))
    p.click('[data-act=fdWho][data-c=%s]' % B2); toast(p, '고2 B반에 열었어요'); p.wait_for_timeout(700)
    ck(t, '두 반이면 «고1 A반 외 1»', '고1 A반 외 1' in TS(p, '.bx-fb')[0], TS(p, '.bx-fb')); shot(p, 't_볼 사람')
    p.click(w); ck(t, '닫음 알림', toast(p, '고1 A반을 닫았어요. 기록은 남아 있어요')); p.wait_for_timeout(700)
    seg(p, ''); ck(t, '반 화면에도 닫힘', '29~35번' not in rows(p), rows(p)); done(p, t)
    q = page(b, pre="(function(){var f=LecMock.staff.classes;LecMock.staff.classes=function(){return Promise.resolve(f.apply(this,arguments)).then(function(a){return a.map(function(c){return c.id==='c-g1a'?Object.assign({},c,{owner:'Benjamin'}):c})})}}());"); seg(q, 'box'); fo(q, F1)
    ck(t, '내 반만 먼저 · «다른 반 1»은 접힘', T(q, '[data-act=fdMore]') == '다른 반 1' and q.query_selector('[data-act=fdWho][data-c=%s]' % A) and not q.query_selector('[data-act=fdWho][data-c=%s]' % B2), T(q, '.fd-who'))
    cl(q, '[data-act=fdMore]'); ck(t, '누르면 펼쳐짐', bool(q.query_selector('[data-act=fdWho][data-c=%s]' % B2))); done(q, t)


def t_stu(b):
    t = 'stu'; p = page(b); seg(p, 'box'); fo(p, F1); cl(p, '[data-act=fdPk]')
    ck(t, '반을 고르면 그 반 학생 칩', not p.query_selector('.fd-pn [data-act=fdStu]')); cl(p, '[data-act=fdPc][data-c=%s]' % A)
    ck(t, '그 반 다섯 명', sorted(TS(p, '.fd-pn [data-act=fdStu]')) == sorted(['김하늘', '박구름', '이바다', '정단비', '최새봄']), TS(p, '.fd-pn [data-act=fdStu]'))
    p.click('.fd-pn [data-act=fdStu]:has-text("정단비")'); ck(t, '알림', toast(p, '정단비 학생에게 열었어요')); p.wait_for_timeout(700)
    sid = p.get_attribute('.fd-pn [data-act=fdStu]:has-text("정단비")', 'data-v'); c = calls(p, 'lec_fold_put')[-1]
    ck(t, '보낸 학생 = 번호와 이름', c['p_d']['sids'] == [sid] and '정단비' in sid and '|' in sid, c)
    chips = TS(p, '.fd-who > .chips [data-act=fdStu]'); ck(t, '고른 학생이 초록 칩으로', chips == ['정단비'] and p.locator('.fd-who > .chips [data-act=fdStu].on').count() == 1, chips)
    cl(p, '[data-act=fdPc][data-c=%s]' % B2); e = '.fd-pn [data-act=fdStu]:has-text("서은별")'
    same = p.get_attribute(e, 'data-v').split('|')[0] == sid.split('|')[0]
    ck(t, '정단비만 고르면 서은별 칩은 안 켜짐(번호가 같은 두 학생)', same and not on(p, e), [sid, p.get_attribute(e, 'data-v'), p.get_attribute(e, 'aria-pressed')]); shot(p, 't_학생')
    ck(t, '폴더 줄에 학생 이름', '정단비' in TS(p, '.bx-fb')[0], TS(p, '.bx-fb'))
    seg(p, ''); n = heads(p); r = row(p, '29~35번')
    ck(t, '반 표: 고른 학생만 칸 · 나머지는 빈칸', r and r['c'][n.index('정단비')] == '–' and all(r['c'][n.index(x)] == '안 연 세트' and r['sid'][n.index(x)] is None for x in n if x != '정단비'), r)
    cl(p, '[data-act=fdSet][data-s="%s"]' % r['id'], 800); body = T(p, '.sx-r'); ck(t, '세트 카드의 학생 = 고른 학생만', '정단비' in body and '김하늘' not in body and '서은별' not in body, body[:300])
    seg(p, 'box'); fo(p, F1); p.click('.fd-who > .chips [data-act=fdStu]'); ck(t, '끄기 알림', toast(p, '정단비 학생에게는 닫았어요. 기록은 남아 있어요')); p.wait_for_timeout(600)
    ck(t, '다시 닫힘', '아직 닫혀 있어요' in TS(p, '.bx-fb')[0], TS(p, '.bx-fb')); done(p, t)
    # 고른 뒤에 학원 명단에서 이름을 고친 학생(들어온 적 없음) = 숨기지 않음 · 누르면 빠짐
    q = page(b, go=False); q.evaluate("""async f=>{await LecMock.staff.rpc('lec_fold_put',{p_folder:f,p_d:{sids:['s1003|박구름','s1002|이바다']}});var d=LecMock.db();d.classes.forEach(c=>(c.students||[]).forEach(x=>{if(x.name==='박구름')x.name='박가람';if(x.name==='이바다')x.name='이바람'}));LecMock.save(d)}""", F1)
    boot(q); seg(q, 'box'); fo(q, F1); s = '.fd-who > .chips [data-act=fdStu]'
    ck(t, '이름을 고친 학생 = 옛 이름과 «명단에 없음»', TS(q, s) == ['박구름 명단에 없음', '이바다 명단에 없음'] and q.locator(s + '.on').count() == 2, TS(q, s)); shot(q, 't_명단에 없음')
    q.click('[data-act=fdWho][data-c=%s]' % B2); toast(q, '고2 B반에 열었어요'); q.wait_for_timeout(800)
    ck(t, '다른 칩을 눌러도 안 사라짐 · 들어온 적 있는 학생은 새 이름으로(칩 자리도 그대로)', TS(q, s) == ['박구름 명단에 없음', '이바람'] and not q.query_selector('.fd-who > .chips [aria-disabled]') and sorted(LAST(q, F1)['sids']) == ['s1002|이바람', 's1003|박구름'], [TS(q, s), LAST(q, F1)])
    q.click(s + ':has-text("박구름")'); ck(t, '누르면 빠짐 · 이름으로 알림', toast(q, '박구름 학생에게는 닫았어요')); q.wait_for_timeout(800)
    g = '.fd-who > .chips [aria-disabled]'
    ck(t, '빠진 뒤 그 칩은 못 누르는 자리로', TS(q, s) == ['이바람'] and TS(q, g) == ['박구름 뺐어요'] and LAST(q, F1)['sids'] == ['s1002|이바람'], [TS(q, s), TS(q, g), LAST(q, F1)]); shot(q, 't_명단에 없음 뺌')
    seg(q, ''); q.wait_for_timeout(500); seg(q, 'box'); ck(t, '폴더를 다시 열면 그 자리도 없음', not q.query_selector(g) and TS(q, s) == ['이바람'], [TS(q, g), TS(q, s)]); done(q, t)
    # 명단에 없는 학생 둘: 첫 칩을 두 번 눌러도 옆 칩은 그대로
    q = page(b, go=False); q.evaluate("""async f=>{await LecMock.staff.rpc('lec_fold_put',{p_folder:f,p_d:{sids:['s1005|정단비','s1003|박구름']}});var d=LecMock.db();d.classes.forEach(c=>(c.students||[]).forEach(x=>{if(x.name==='박구름')x.name='박가람';if(x.name==='정단비')x.name='정아람'}));LecMock.save(d)}""", F1)
    boot(q); seg(q, 'box'); fo(q, F1); z = q.locator(s + ':has-text("정단비")').bounding_box(); q.mouse.dblclick(z['x'] + z['width'] - 4, z['y'] + z['height'] / 2); q.wait_for_timeout(1500); z2 = q.locator('.fd-who > .chips [aria-disabled]').first.bounding_box()
    ck(t, '칩의 오른쪽 끝을 두 번 눌러도 옆 학생은 그대로 · 뺀 자리는 너비도 그대로', LAST(q, F1)['sids'] == ['s1003|박구름'] and TS(q, s) == ['박구름 명단에 없음'] and TS(q, g) == ['정단비 뺐어요'] and 0 <= z2['width'] - z['width'] < 1.01, [LAST(q, F1), TS(q, s), TS(q, g), z, z2])
    n = len(calls(q, 'lec_fold_put')); q.locator(g).first.click(force=True); q.wait_for_timeout(900); ck(t, '뺀 자리는 눌러도 아무 일 없음', len(calls(q, 'lec_fold_put')) == n and LAST(q, F1)['sids'] == ['s1003|박구름'], [n, calls(q, 'lec_fold_put')]); done(q, t)
    # 빼기가 끊겨 되돌아온 학생에게는 «뺐어요»가 남지 않음 · 그 뒤 서버가 새 이름으로 바꿔 주면 그 자리를 이어받음
    q = page(b, go=False); q.evaluate("""async f=>{await LecMock.staff.rpc('lec_fold_put',{p_folder:f,p_d:{sids:['s1002|이바다','s1003|박구름']}});var d=LecMock.db();d.classes.forEach(c=>(c.students||[]).forEach(x=>{if(x.name==='이바다')x.name='이바람'}));LecMock.save(d)}""", F1)
    boot(q); seg(q, 'box'); fo(q, F1); q.evaluate("()=>{__f.lec_fold_put=['net']}"); q.click(s + ':has-text("이바다")'); ck(t, '빼기가 끊기면 칩이 돌아옴', toast(q, '바꾸지 못했어요') and TS(q, s) == ['이바다 명단에 없음', '박구름'] and not q.query_selector(g), [TS(q, s), TS(q, g)])
    q.wait_for_timeout(700); q.click('[data-act=fdWho][data-c=%s]' % B2); toast(q, '고2 B반에 열었어요'); q.wait_for_timeout(800)
    ck(t, '그 뒤 다른 칩을 누르면 새 이름이 같은 자리로 · «뺐어요» 없음', TS(q, s) == ['이바람', '박구름'] and not q.query_selector(g) and sorted(LAST(q, F1)['sids']) == ['s1002|이바람', 's1003|박구름'], [TS(q, s), TS(q, g), LAST(q, F1)]); done(q, t)


def t_opt(b):
    t = 'opt'; p = page(b); openf(p, F1); seg(p, 'box'); fo(p, F1)
    ck(t, '기본 한 줄', '전부 · 90점 통과 · 답 시간 없음' in T(p, '.fd-opt'), T(p, '.fd-opt'))
    cl(p, '[data-act=bxFo]', 500); ck(t, '창 제목 · 폴더 이름', '시험 방식' in T(p, '#sd .dh') and F1 in T(p, '#sd .dh'), T(p, '#sd'))
    ck(t, '공개일 칸 없음 · 단추 «이 폴더 세트에 모두 적용»', '공개' not in T(p, '#sd') and T(p, '[data-act=bxFoGo]') == '이 폴더 세트에 모두 적용', T(p, '#sd'))
    cl(p, '#sd [data-act=spSet][data-v="pc:80"]'); cl(p, '#sd [data-act=spSet][data-v="tm:2"]'); cl(p, '#sd [data-act=spSet][data-v="tn:20"]'); shot(p, 't_시험 방식')
    p.evaluate("()=>{__f.lec_fold_put=['net']}"); cl(p, '[data-act=bxFoGo]', 600); ck(t, '끊기면 창 안에 까닭 · 고른 값 그대로', '적용하지 못했어요' in T(p, '#sd') and '80점' in T(p, '#sd'), T(p, '#sd'))
    p.evaluate("()=>{__f.lec_fold_put=[]}")
    cl(p, '[data-act=bxFoGo]', 200); ck(t, '알림', toast(p, '시험 방식을 적용했어요')); p.wait_for_timeout(500); c = calls(p, 'lec_fold_put')[-1]
    ck(t, '보낸 값', c == {'p_folder': F1, 'p_d': {'opt': {'tn': 20, 'pc': 80, 'at': 2}}}, c); ck(t, '한 줄이 바뀜 · 볼 사람은 그대로', '20문항 · 80점 통과 · 답 시간' in T(p, '.fd-opt') and on(p, '[data-act=fdWho][data-c=%s]' % A), T(p, '.fd-opt'))
    cl(p, '[data-act=bxFo]', 400); ck(t, '다시 열면 정한 값', p.get_attribute('#sd [data-v="pc:80"]', 'aria-pressed') == 'true' and p.get_attribute('#sd [data-v="tm:2"]', 'aria-pressed') == 'true'); p.keyboard.press('Escape'); p.wait_for_timeout(300)
    done(p, t)


def t_new(b):
    t = 'new'; p = page(b); seg(p, 'box'); cl(p, '[data-act=fdNew]'); cl(p, '[data-act=fdNewGo]'); ck(t, '이름 없이 = 안내', '폴더 이름을 적어 주세요' in T(p, '.fd-new'))
    p.fill('#fd-nm', F2); cl(p, '[data-act=fdNewGo]'); ck(t, '있는 이름', '이미 있는 폴더 이름이에요' in T(p, '.fd-new'))
    p.fill('#fd-nm', '12월 내신'); p.keyboard.press('Enter'); ck(t, '알림', toast(p, '폴더를 만들었어요')); p.wait_for_timeout(700)
    ck(t, '보낸 값', calls(p, 'lec_fold_put')[-1] == {'p_folder': '12월 내신', 'p_d': {'new': True}}, calls(p, 'lec_fold_put'))
    ck(t, '빈 폴더가 열려 있음', '12월 내신' in T(p, '.sx-r h2') and '아직 세트가 없어요' in T(p, '.sx-r') and any('12월 내신' in x and '아직 닫혀 있어요' in x for x in TS(p, '.bx-fb')), T(p, '.sx-r'))
    p.click('[data-act=fdWho][data-c=%s]' % A); toast(p, '고1 A반에 열었어요'); p.wait_for_timeout(600)
    cl(p, '[data-act=bxNew]', 500); ck(t, '«세트 넣기» = 새 세트 창에 이 폴더', '12월 내신' in p.evaluate("()=>[].map.call(document.querySelectorAll('#sd input,#sd select'),e=>e.value).join('|')+document.getElementById('sd').innerText"), T(p, '#sd')[:200]); p.keyboard.press('Escape'); p.wait_for_timeout(300)
    cl(p, '[data-act=bxRen]'); p.fill('#bx-ren', '12월 시험'); p.keyboard.press('Enter'); p.wait_for_timeout(900)
    ck(t, '이름 바꾸기 = 볼 사람 그대로', '12월 시험' in T(p, '.sx-r h2') and on(p, '[data-act=fdWho][data-c=%s]' % A) and {'p_folder': '12월 내신', 'p_d': {'name': '12월 시험'}} in calls(p, 'lec_fold_put'), [T(p, '.sx-r h2'), calls(p, 'lec_fold_put')[-1]])
    p.reload(); p.wait_for_selector('.tabs .ni', state='attached'); p.evaluate("()=>document.querySelector('.tabs [data-v=set]').click()"); p.wait_for_timeout(800); seg(p, 'box')
    ck(t, '새로 열어도 빈 폴더가 있음', any('12월 시험' in x and '고1 A반' in x for x in TS(p, '.bx-fb')), TS(p, '.bx-fb')); done(p, t)
    q = page(b); seg(q, 'box'); fo(q, F1); q.locator('.bx-t tbody input[type=checkbox]').first.check(); q.wait_for_timeout(200); cl(q, '[data-act=bxFdel]'); had = bool(q.query_selector('.sx-ask'))
    cl(q, '[data-act=fdNew]'); q.fill('#fd-nm', '새 폴더 하나'); q.keyboard.press('Enter'); toast(q, '폴더를 만들었어요'); q.wait_for_timeout(700)
    ck(t, '열려 있던 «폴더 지우기» 물음과 고른 것이 새 폴더로 안 옮겨 붙음', had and '새 폴더 하나' in T(q, '.sx-r h2') and not q.query_selector('.sx-ask') and not q.query_selector('.bx-ft'), T(q, '.sx-r')[:300])
    q.click('[data-act=fdWho][data-c=%s]' % B2); toast(q, '고2 B반에 열었어요'); q.wait_for_timeout(700); seg(q, ''); cl(q, '[data-act=fdNoc]') if q.query_selector('[data-act=fdNoc]') and not q.query_selector('[data-act=fdCls][data-c=%s]' % B2) else None
    cl(q, '[data-act=fdCls][data-c=%s]' % B2, 700); ck(t, '세트 없는 폴더를 연 반 = «연 폴더에 아직 세트가 없어요»', '연 폴더에 아직 세트가 없어요' in T(q, '.sx-r') and '아직 연 폴더가 없어요' not in T(q, '.sx-r'), T(q, '.sx-r')[:200]); done(q, t)
    # 볼 반을 보내는 중에 이름 바꾸기 · 이름을 바꾸는 중에 볼 반 누르기 → 둘 다 남음
    q = page(b); seg(q, 'box'); fo(q, F1); cl(q, '[data-act=bxRen]'); q.fill('#bx-ren', '11월 모의 모음'); q.evaluate("()=>{__d.lec_fold_put=700}")
    q.evaluate("c=>{document.querySelector('[data-act=fdWho][data-c='+c+']').click()}", A); q.wait_for_timeout(80); q.evaluate("()=>{var e=document.querySelector('#bx-ren');e.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',bubbles:true}));if(!document.querySelector('[data-act=bxRenGo][disabled]')){var g=document.querySelector('[data-act=bxRenGo]');if(g)g.click()}}")
    q.wait_for_timeout(80); q.evaluate("c=>{document.querySelector('[data-act=fdWho][data-c='+c+']').click()}", B2); q.wait_for_timeout(4200)
    x = LAST(q, '11월 모의 모음'); ck(t, '보내는 중 이름 바꾸기 + 바꾸는 중 볼 반 = 둘 다 남음', x and sorted(x['class_ids']) == sorted([A, B2]) and '11월 모의 모음' in T(q, '.sx-r h2') and on(q, '[data-act=fdWho][data-c=%s]' % A) and on(q, '[data-act=fdWho][data-c=%s]' % B2), [x, T(q, '.sx-r h2')])
    ck(t, '그동안 «지워진 폴더» 알림이 없음', not any(isinstance(c, dict) and c.get('p_folder') == F1 for c in calls(q, 'lec_fold_put')[2:]) and '지워진 폴더' not in q.evaluate("()=>document.body.innerText"), calls(q, 'lec_fold_put')); done(q, t)


def t_del(b):
    t = 'del'; p = page(b); seg(p, 'box'); fo(p, F2); cl(p, '[data-act=bxFdel]')
    ck(t, '닫힌 폴더 = 지금 글 그대로', '지울까요? 보관함에서만 지워져요. 반에 올린 세트와 학생 기록은 그대로예요.' in T(p, '.sx-ask'), T(p, '.sx-ask')); cl(p, '[data-act=bxNo]')
    p.click('[data-act=fdWho][data-c=%s]' % A); toast(p, '고1 A반에 열었어요'); p.wait_for_timeout(600); g = '지울까요? 학생 폰에서도 사라져요. 시험 기록이 있는 세트는 «숨긴 세트»로 남아요.'
    p.locator('.bx-t tbody input[type=checkbox]').first.check(); p.wait_for_timeout(300)
    ck(t, '고르면 아래에 세 단추(흰)', TS(p, '.bx-ft button') == ['다른 폴더로', '지우기', '반에 올리기'] and p.locator('.sx .btn.fill:visible').count() == 1, TS(p, '.bx-ft button'))
    cl(p, '[data-act=bxDel]'); ck(t, '연 폴더의 세트 지우기 글', g in T(p, '.sx-ask'), T(p, '.sx-ask')); shot(p, 't_지우기'); cl(p, '[data-act=bxNo]')
    cl(p, '[data-act=bxFdel]'); ck(t, '연 폴더 지우기 글', g in T(p, '.sx-ask'), T(p, '.sx-ask')); cl(p, '.sx-ask button', 1000)
    ck(t, '지워짐', not any(F2 in x for x in TS(p, '.bx-fb')) and calls(p, 'lec_fold_del') == [{'p_folder': F2}], [TS(p, '.bx-fb'), calls(p, 'lec_fold_del')])
    seg(p, ''); p.wait_for_timeout(600); ck(t, '표에서도 사라짐', '#' + F2 not in rows(p), rows(p)); done(p, t)
    q = page(b); openf(q, F1); seg(q, 'box'); fo(q, F1); c = q.locator('.bx-t tbody input[type=checkbox]'); h = '학생 폰에서도 사라져요. 따로 올린 세트는 그대로 보여요. 시험 기록이 있는 세트는 «숨긴 세트»로 남아요.'
    c.nth(0).check(); q.wait_for_timeout(200); cl(q, '[data-act=bxDel]'); ck(t, '손으로도 올린 세트 = 그대로 보인다는 말', h in T(q, '.sx-ask'), T(q, '.sx-ask')); cl(q, '[data-act=bxNo]')
    c.nth(0).uncheck(); c.nth(1).check(); q.wait_for_timeout(200); cl(q, '[data-act=bxDel]'); ck(t, '폴더로만 나간 세트에는 그 말이 없음', g in T(q, '.sx-ask'), T(q, '.sx-ask')); cl(q, '[data-act=bxNo]')
    cl(q, '[data-act=bxFdel]'); ck(t, '폴더째 지울 때도 그 말', h in T(q, '.sx-ask'), T(q, '.sx-ask')); done(q, t)


def t_move(b):
    t = 'move'; p = page(b); openf(p, F1); seg(p, 'box'); fo(p, F2); p.locator('.bx-t tbody input[type=checkbox]').first.check(); p.wait_for_timeout(250); cl(p, '[data-act=bxMv]')
    p.select_option('#bx-mv-s', 'f:' + F1)
    p.wait_for_timeout(200); ck(t, '볼 사람이 다르면 한 줄', T(p, '#bx-mvn') == '옮긴 폴더의 볼 사람에게 보여요', T(p, '.sx-ask')); shot(p, 't_옮기기')
    cl(p, '[data-act=bxMvGo]', 1000); fo(p, F1); ck(t, '옮겨짐', p.locator('.bx-t tbody tr').count() == 4, p.locator('.bx-t tbody tr').count())
    seg(p, ''); p.wait_for_timeout(700); r = rows(p); i = r.index('#' + F1); ck(t, '옮긴 세트가 표에 나옴', len([x for x in r[i + 1:i + 5] if x[0] != '#']) == 4, r); done(p, t)
    q = page(b); seg(q, 'box'); fo(q, F2); q.locator('.bx-t tbody input[type=checkbox]').first.check(); q.wait_for_timeout(250); cl(q, '[data-act=bxMv]')
    q.select_option('#bx-mv-s', 'f:' + F1); q.wait_for_timeout(200); ck(t, '볼 사람이 같으면 말 없음', T(q, '#bx-mvn') == '', T(q, '#bx-mvn'))
    q = page(b); openf(q, F1); seg(q, 'box'); fo(q, F1); q.locator('.bx-t tbody input[type=checkbox]').first.check(); q.wait_for_timeout(250); cl(q, '[data-act=bxMv]'); q.select_option('#bx-mv-s', 'f:' + F2); q.wait_for_timeout(200)
    ck(t, '연 폴더 → 닫힌 폴더 · 손으로도 올린 세트', T(q, '#bx-mvn') == '옮길 폴더가 아직 닫혀 있어 학생 폰에서 사라져요. 따로 올린 세트는 그대로 보여요. 기록은 남아 있어요', T(q, '#bx-mvn'))
    cl(q, '[data-act=bxNo]'); q.locator('.bx-t tbody input[type=checkbox]').first.uncheck(); q.locator('.bx-t tbody input[type=checkbox]').nth(1).check(); q.wait_for_timeout(250); cl(q, '[data-act=bxMv]'); q.select_option('#bx-mv-s', 'f:' + F2); q.wait_for_timeout(200)
    ck(t, '연 폴더 → 닫힌 폴더 = 학생 폰에서 사라진다는 한 줄', T(q, '#bx-mvn') == '옮길 폴더가 아직 닫혀 있어 학생 폰에서 사라져요. 기록은 남아 있어요', T(q, '#bx-mvn'))
    q.select_option('#bx-mv-s', '+'); q.wait_for_timeout(150); q.fill('#bx-mv-n', '새로 나눈 폴더'); q.wait_for_timeout(200); ck(t, '한 세트만 새 폴더로 = 사라진다는 한 줄', '학생 폰에서 사라져요' in T(q, '#bx-mvn'), T(q, '#bx-mvn')); cl(q, '[data-act=bxNo]')
    for i in range(q.locator('.bx-t tbody input[type=checkbox]').count()): q.locator('.bx-t tbody input[type=checkbox]').nth(i).check(); q.wait_for_timeout(80)
    cl(q, '[data-act=bxMv]'); q.select_option('#bx-mv-s', '+'); q.wait_for_timeout(150); q.fill('#bx-mv-n', '새 이름 폴더'); q.wait_for_timeout(200); ck(t, '모두를 새 이름으로 = 볼 사람도 함께', T(q, '#bx-mvn') == '볼 사람도 새 폴더로 함께 옮겨요', T(q, '#bx-mvn'))
    cl(q, '[data-act=bxMvGo]', 1200); x = LAST(q, '새 이름 폴더'); ck(t, '실제로 볼 사람도 함께 옮겨짐', x and x['class_ids'] == [A] and on(q, '[data-act=fdWho][data-c=%s]' % A), [x, T(q, '.sx-r')[:200]]); done(q, t)
    r = page(b, go=False); r.evaluate("([a,b])=>Promise.all([LecMock.staff.rpc('lec_fold_put',{p_folder:a,p_d:{cls:['c-g1a']}}),LecMock.staff.rpc('lec_fold_put',{p_folder:b,p_d:{cls:['c-g2b'],opt:{pc:80}}})])", [F1, F2]); boot(r); seg(r, 'box'); fo(r, F1)
    r.locator('.bx-t tbody input[type=checkbox]').nth(1).check(); r.wait_for_timeout(250); cl(r, '[data-act=bxMv]'); r.select_option('#bx-mv-s', 'f:' + F2); r.wait_for_timeout(200)
    ck(t, '시험 방식이 다른 폴더로 = 방식은 그대로라는 말', T(r, '#bx-mvn') == '옮긴 폴더의 볼 사람에게 보여요. 시험 방식은 지금 그대로예요', T(r, '#bx-mvn')); shot(r, 't_옮기기 방식'); done(r, t)
    r = page(b, go=False); r.evaluate("([a,b])=>Promise.all([LecMock.staff.rpc('lec_fold_put',{p_folder:a,p_d:{cls:['c-g1a']}}),LecMock.staff.rpc('lec_fold_put',{p_folder:b,p_d:{cls:['c-g1a'],opt:{pc:80}}})])", [F1, F2]); boot(r); seg(r, 'box'); fo(r, F1)
    k = r.locator('.bx-t tbody input[type=checkbox]'); k.nth(1).check(); r.wait_for_timeout(250); cl(r, '[data-act=bxMv]'); r.select_option('#bx-mv-s', 'f:' + F2); r.wait_for_timeout(200)
    ck(t, '볼 사람은 같고 시험 방식만 다르면 그 말만', T(r, '#bx-mvn') == '시험 방식은 지금 그대로예요', T(r, '#bx-mvn')); cl(r, '[data-act=bxNo]'); done(r, t)
    # 숨긴 세트 = 옮기거나 지워도 학생 폰은 그대로
    r = page(b, go=False); r.evaluate("""async ([a,b])=>{await LecMock.staff.rpc('lec_fold_put',{p_folder:a,p_d:{cls:['c-g1a']}});await LecMock.staff.rpc('lec_fold_put',{p_folder:b,p_d:{cls:['c-g2b']}});
      var i=LecMock.db().box.filter(x=>x.folder===a).sort((x,y)=>x.ord-y.ord)[1].id,s=LecMock.db().set.filter(x=>x.box_id===i)[0];await LecMock.staff.rpc('lec_set_hide',{p_set:s.id,p_hidden:true})}""", [F1, F2]); boot(r); seg(r, 'box'); fo(r, F1)
    k = r.locator('.bx-t tbody input[type=checkbox]'); k.nth(1).check(); r.wait_for_timeout(250); cl(r, '[data-act=bxMv]'); r.select_option('#bx-mv-s', 'f:' + F2); r.wait_for_timeout(200)
    ck(t, '숨긴 세트만 옮기기 = 안 보인다는 말', T(r, '#bx-mvn') == '«숨긴 세트»라 옮겨도 학생 폰에는 안 보여요', T(r, '#bx-mvn')); shot(r, 't_옮기기 숨긴 세트')
    r.select_option('#bx-mv-s', '+'); r.wait_for_timeout(150); r.fill('#bx-mv-n', '새 곳'); r.wait_for_timeout(200); ck(t, '숨긴 세트만 닫힌 새 폴더로 = 사라진다는 말 없음', T(r, '#bx-mvn') == '', T(r, '#bx-mvn')); cl(r, '[data-act=bxNo]')
    cl(r, '[data-act=bxDel]'); ck(t, '숨긴 세트만 지우기 = 사라진다는 말 없음', '지울까요? 시험 기록이 있는 세트는 «숨긴 세트»로 남아요.' in T(r, '.sx-ask') and '사라져요' not in T(r, '.sx-ask'), T(r, '.sx-ask')); cl(r, '[data-act=bxNo]')
    k.nth(2).check(); r.wait_for_timeout(250); cl(r, '[data-act=bxMv]'); r.select_option('#bx-mv-s', 'f:' + F2); r.wait_for_timeout(200)
    ck(t, '섞이면 둘 다 말함', T(r, '#bx-mvn') == '옮긴 폴더의 볼 사람에게 보여요. «숨긴 세트»는 그대로 숨어 있어요', T(r, '#bx-mvn')); cl(r, '[data-act=bxNo]')
    cl(r, '[data-act=bxDel]'); ck(t, '섞인 것을 지우기 = 사라진다는 말', '학생 폰에서도 사라져요' in T(r, '.sx-ask'), T(r, '.sx-ask')); done(r, t)


def t_edit(b):
    t = 'edit'; p = page(b); openf(p, F1); seg(p, 'box'); fo(p, F1); p.click('[data-act=fdWho][data-c=%s]' % B2); toast(p, '고2 B반에 열었어요'); p.wait_for_timeout(700); seg(p, ''); r = row(p, '29~35번')
    cl(p, '[data-act=fdSet][data-s="%s"]' % r['id'], 800); h = T(p, '.sx-r .sx-hd')
    ck(t, '카드 = «고1 11월 모의 폴더 · 고1 A반 외 1»', F1 + ' 폴더 · 고1 A반 외 1' in h, h); ck(t, '지우기 · 담기 없음 · 숨기기 있음', '지우기' not in h and '담기' not in h and '숨기기' in h, h)
    a = T(p, '.sx-r'); ck(t, '학생 = 두 반', '김하늘' in a and '윤가람' in a, a[:400])
    cl(p, '.sx-r [data-act=sxEdit]', 700); d = T(p, '#sd'); ck(t, '서랍 = 폴더에서 정한다는 한 줄 · 볼 반과 공개일 칸 없음', '볼 사람은 보관함 «' + F1 + '» 폴더에서 정해요' in d and not p.query_selector('#sd-cls') and not p.query_selector('#sd [data-v="on:0"]'), d[:400]); shot(p, 't_고치기')
    p.fill('#sd-title', F1 + ' 29~35번 새 이름'); cl(p, '#sd .edfoot .btn.fill', 1300); ck(t, '저장됨', not p.query_selector('#sd:not([hidden]) #sd-title') and '새 이름' in T(p, '.sx-r .sx-hd'), T(p, '#sd-msg') or T(p, '.sx-r .sx-hd'))
    ck(t, '볼 사람 그대로', '고1 A반 외 1' in T(p, '.sx-r .sx-hd'), T(p, '.sx-r .sx-hd'))
    cl(p, '.sx-r [data-act=sxEdit]', 700); cl(p, '#sd [data-act=fdGoF]', 700); ck(t, '한 줄을 누르면 보관함의 그 폴더 · 이름도 바뀜', p.query_selector('.fd-who') and F1 in T(p, '.sx-r h2') and '새 이름' in T(p, '.bx-t'), T(p, '.sx-r')[:300])
    seg(p, ''); p.wait_for_timeout(400)
    if p.query_selector('[data-act=fdBack]'): cl(p, '[data-act=fdBack]', 400)
    r = row(p, '36~40번'); cl(p, '[data-act=fdSet][data-s="%s"]' % r['id'], 600); cl(p, '.sx-r [data-act=sxHide]', 900); cl(p, '[data-act=fdBack]', 700)
    ck(t, '숨기면 «숨긴 세트 1»로 접힘', any(x.startswith('#숨긴 세트 1') for x in rows(p)) and '36~40번' not in rows(p), rows(p)); cl(p, '[data-act=fdHid]'); ck(t, '누르면 펼쳐짐', any('36~40번' in x for x in rows(p)), rows(p)); done(p, t)


def t_old(b):
    t = 'old'; p = page(b, q='&nofold=1'); p.wait_for_timeout(700)
    ck(t, '옛 서버 = 이름도 예전 «올린 세트»', TS(p, '#bx-seg button') == ['올린 세트', '보관함'], TS(p, '#bx-seg button'))
    ck(t, '옛 서버 = 예전 목록이 저절로 · 준비 글 없음', p.query_selector('.sxt') and p.query_selector('[data-act=sxNew]') and '서버 준비' not in T(p, '.sx') and not p.query_selector('.fd-t'), T(p, '.sx')[:300])
    ck(t, '없는 길은 안 보임 · 고른 세트의 결과가 나옴', not p.query_selector('[data-act=fdBoard]') and not p.query_selector('[data-act=fdAll]') and p.evaluate("()=>__c.some(x=>x[0].indexOf('lec_set_staff')===0)") and '김하늘' in T(p, '.sx-r'), T(p, '.sx-r')[:300])
    ck(t, '표를 한 번만 물어봄', len(calls(p, 'lec_set_board')) == 1, calls(p, 'lec_set_board')); shot(p, 't_옛 서버')
    seg(p, 'box'); fo(p, F1); a = T(p, '.sx'); ck(t, '보관함도 예전 그대로', '올라가 있는 반' in a and '볼 사람' not in a and '새 폴더' not in a and p.query_selector('[data-act=bxNew]') and p.query_selector('[data-act=bxUp]'), a[:400])
    seg(p, ''); p.wait_for_timeout(400); ck(t, '돌아와도 예전 목록', p.query_selector('.sxt') and not p.query_selector('.fd-t')); done(p, t)


def t_other(b):
    t = 'other'; p = page(b, q='&as=joey', go=False); a = TS(p, '.tabs .ni')
    ck(t, '다른 선생님: 왼쪽 목록에 «세트» 없음 · «듣기»는 그대로', not any(x.startswith('세트') for x in a) and any('듣기' in x for x in a), a)
    cl(p, '.tabs [data-v=set]', 900); ck(t, '듣기 화면 = 전과 같음', '듣기 올리기' in T(p, '.sx-l, .sx') and not p.query_selector('#bx-seg, .fd, .fd-t, [data-act^=fd]'), T(p, '#main')[:200])
    ck(t, '새 함수를 안 부름 · 새 파일을 안 읽음', not calls(p, 'lec_set_board') and not p.evaluate("()=>!!window.LecFoldT")); done(p, t)


def t_look(b):
    t = 'look'
    for w in (1024, 1280, 1440, 1680):
        p = page(b, w); openf(p, F1, F2); seen = [('반', None)]
        seg(p, 'box'); fo(p, F1); cl(p, '[data-act=fdPk]'); cl(p, '[data-act=fdPc][data-c=%s]' % B2); r2 = p.evaluate(LOOK); shot(p, 'look%d-보관함' % w); seg(p, ''); p.wait_for_timeout(500); r1 = p.evaluate(LOOK); shot(p, 'look%d-반' % w)
        ck(t, '%d 반: 쪽이 안 밀림 · 글자 12px 이상' % w, not r1, r1); ck(t, '%d 보관함: 쪽이 안 밀림 · 글자 12px 이상' % w, not r2, r2); done(p, t)
    big = "(function(){var f=LecMock.staff.classes;LecMock.staff.classes=function(){return Promise.resolve(f.apply(this,arguments)).then(function(a){a=JSON.parse(JSON.stringify(a));a.forEach(function(c){var i,x;if(c.id!=='c-g1a')return;for(i=0;i<20;i+=1){x=JSON.parse(JSON.stringify(c.students[0]));x.id='s9'+(100+i);x.name='가나'+String.fromCharCode(44032+i*588);c.students.push(x);}});return a;});};}());"
    p = page(b, 1280, pre=big); openf(p, F1); n = len(heads(p))
    ck(t, '25명 반: 쪽은 그대로 · 표만 밀림', n == 25 and p.evaluate("()=>document.documentElement.scrollWidth<=innerWidth&&document.getElementById('fd-w').scrollWidth>document.getElementById('fd-w').clientWidth+50"), [n, p.evaluate(LOOK)])
    p.evaluate("()=>{document.getElementById('fd-w').scrollLeft=400}"); p.wait_for_timeout(200); shot(p, 'look25')
    ck(t, '첫 칸 고정', p.evaluate("()=>Math.abs(document.querySelector('.fd-t tr[data-r] th').getBoundingClientRect().left-document.getElementById('fd-w').getBoundingClientRect().left)<=2"))
    r = row(p, '29~35번'); p.evaluate("([i,s])=>{__b[i]={};__b[i][s]={t:'pass',b:91,n:1,s:2}}", [r['id'], r['sid'][20]]); tick(p); ck(t, '새 점수가 와도 민 자리 그대로', p.evaluate("()=>document.getElementById('fd-w').scrollLeft") == 400 and '91' in T(p, '.fd-t'))
    openf(p, F2); ck(t, '폴더를 켜도 민 자리 그대로', p.evaluate("()=>document.getElementById('fd-w').scrollLeft") == 400, p.evaluate("()=>document.getElementById('fd-w').scrollLeft")); done(p, t)


LOOK = """()=>{var o=[];if(document.documentElement.scrollWidth>innerWidth)o.push('쪽 넘침 '+document.documentElement.scrollWidth);
  [].forEach.call(document.querySelectorAll('.sx *'),function(e){var r=e.getBoundingClientRect(),s,i,t=false;if(!r.width||!r.height)return;s=getComputedStyle(e);for(i=0;i<e.childNodes.length;i++)if(e.childNodes[i].nodeType===3&&e.childNodes[i].nodeValue.trim())t=true;
    if(!t||s.visibility==='hidden'||e.closest('.sr'))return;if(parseFloat(s.fontSize)<12)o.push('작은 글자 '+s.fontSize+' '+e.textContent.slice(0,20));
    if(s.textOverflow!=='ellipsis'&&s.display!=='inline'&&e.scrollWidth>e.clientWidth+2)o.push('넘친 글 '+e.textContent.slice(0,20));if(!e.closest('#fd-w')&&r.right>innerWidth+1)o.push('밖 '+e.textContent.slice(0,20));});return o.slice(0,8)}"""


def main():
    with Serve():
        with sync_playwright() as pw:
            for n in ('cls', 'cell', 'lis', 'live', 'twin', 'win', 'card', 'fold', 'fail', 'who', 'stu', 'opt', 'new', 'del', 'move', 'edit', 'old', 'other', 'look'):
                if ONLY and n not in ONLY:
                    continue
                b = pw.chromium.launch()
                try:
                    globals()['t_' + n](b)
                except Exception:
                    ck(n, '끝까지 돎', False, traceback.format_exc()[-600:])
                finally:
                    b.close()
    print('%d / %d' % (sum(RES), len(RES)))
    return 0 if all(RES) else 1


if __name__ == '__main__':
    sys.exit(main())
