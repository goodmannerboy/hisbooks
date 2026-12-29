# -*- coding: utf-8 -*-
"""SP1(12-29) «세트 올리기 · 고치기» 창과 학생 서랍 «학습 세트» 시험 — class-admin.html(?demo=1 흉내 서버만).

실행: py -3 _check/class_sp_put_e2e.py [new read card edit split box gu old err kind next post up stu look]   (없으면 모두)
  new = 붙여 넣기 → 표 → 올리기(보낸 값) · 다음 세트에 그대로 / read = 예문 칸 읽기(칸 이름 · 이름 없음 · 해석 칸 · 예문 없는 표)
  card = 시험 카드 접힘 · 펴짐 · 공개 날 · 쓰던 글 · 그림 없음 / edit = 고치기(통과 기준만 · 문항까지) / split = 나눠 올리기 · 가운데서 끊김 / box = 보관함
  gu = 구문 · 문법 / old = 옛 서버(nosp=1) / err = 통과 기준만 못 넣음(새 세트 · 고치기 · 나눠 올리기) / kind = 어휘와 문법을 따로 기억 / next = «다음 세트»에 바로 넘김
  post = 보관함 «반에 올리기»의 시험 카드 / up = 머리의 «올리기» 목록에서 열기 · 갈래 바꾸기 / stu = 학생 서랍 / look = 폭 넷에서 넘침 · 글자 크기 · 누르는 자리
화면 그림 = HIS_SP_SHOTS 폴더(정했을 때만).  낱말 · 문장 · 이름은 모두 지어낸 것.
"""
import json, os, re, sys, traceback
sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding='utf-8')
from playwright.sync_api import sync_playwright
from class_serve import Serve, ORIGIN

ONLY = set(sys.argv[1:])
SHOTS = os.environ.get('HIS_SP_SHOTS') or ''
RES = []
SPY = """()=>{window.__c=[];window.__f={};var o=LecMock.staff.rpc;LecMock.staff.rpc=function(f,a){__c.push([f,JSON.parse(JSON.stringify(a||{}))]);
  var q=__f[f],m=q&&q.length?q.shift():'';if(m==='net')return Promise.reject({message:'network'});if(m)return Promise.resolve(m);return o.apply(this,arguments)}}"""
W = [('drink', '마시다', 'You should drink water after a long walk.', '오래 걸은 뒤에는 물을 마셔야 한다.'),
     ('bridge', '다리', 'They built a new bridge over the river.', '그들은 강 위에 새 다리를 놓았다.'),
     ('carry', '나르다', 'He carried two heavy boxes upstairs.', '그는 무거운 상자 두 개를 위층으로 날랐다.'),
     ('umbrella', '우산', 'I left my umbrella on the bus.', '나는 버스에 우산을 두고 내렸다.')]


def ck(tag, name, cond, detail=''):
    RES.append(bool(cond))
    print(('ok  ' if cond else 'FAIL') + ' [%s] %s' % (tag, name) + ('' if cond else '  · ' + str(detail)[:700]), flush=True)


def many(n, head='번호\t어휘\t뜻'):
    return '\n'.join([head] + ['%d\tword%s\t뜻%d' % (i + 1, chr(97 + i // 26) + chr(97 + i % 26), i + 1) for i in range(n)])


def page(b, w=1360, h=860, q=''):
    c = b.new_context(viewport={'width': w, 'height': h})

    c.urls = []

    def rt(r):
        u = r.request.url.split('?')[0]
        c.urls.append(u)
        if not u.startswith(ORIGIN):
            return r.abort()
        r.continue_()
    c.route('**/*', rt)
    c.add_init_script("try { if (!localStorage.getItem('hc-set-cls')) localStorage.setItem('hc-set-cls', '*'); } catch (e) {}")   # FD1 «모든 세트»에서 시작
    p = c.new_page()
    p.errs = []
    p.urls = c.urls
    p.on('pageerror', lambda e: p.errs.append(str(e)))
    p.goto(ORIGIN + '/class-admin.html?demo=1' + q)
    p.wait_for_selector('.tabs .ni', state='attached', timeout=15000)
    p.wait_for_timeout(500)
    p.evaluate(SPY)
    return p


def act(p, sel):
    p.evaluate("s=>document.querySelector(s).click()", sel)
    p.wait_for_timeout(250)


def tab(p, v='set'):
    act(p, '.tabs [data-v=%s]' % v)
    p.wait_for_timeout(400)


def new(p):
    tab(p)
    act(p, '[data-act=sxNew]')


def paste(p, t):
    p.evaluate("""t=>{var e=document.getElementById('sd-txt');e.focus();e.value=t;e.dispatchEvent(new InputEvent('input',{bubbles:true,inputType:'insertFromPaste'}));}""", t)
    p.wait_for_timeout(350)


def calls(p, rx):
    return p.evaluate("r=>__c.filter(x=>new RegExp(r).test(x[0]))", rx)


def txt(p, sel):
    return re.sub(r'\s+', ' ', p.evaluate("s=>{var e=document.querySelector(s);return e?e.innerText:''}", sel)).strip()


def shot(p, n):
    if SHOTS:
        os.makedirs(SHOTS, exist_ok=True)
        p.wait_for_timeout(300)
        p.screenshot(path=os.path.join(SHOTS, n + '.png'))


def rows(p):
    return p.evaluate("[].map.call(document.querySelectorAll('#sd .sx-pv tbody tr'),r=>[].map.call(r.children,c=>c.innerText.trim()))")


def save(p):
    act(p, '#sd [data-act=sxSave]')
    p.wait_for_timeout(1100)


HEAD = '번호\t어휘\t뜻\t예문'
FULL = '\n'.join([HEAD] + ['%d\t%s\t%s\t"%s\n%s"' % (i + 1, a, b, c, d) for i, (a, b, c, d) in enumerate(W)])


def t_new(b):
    p = page(b); new(p)
    ck('new', '처음 = 붙여 넣는 칸 · 카드는 접혀 있고 추천값', p.is_visible('#sd-txt') and txt(p, '#sd-card dl') == '공개 오늘 문항 전부 통과 기준 90점 답 시간 보통', txt(p, '#sd-card'))
    ck('new', '빈 칸이면 아래 글 단추 없음', not p.is_visible('#sd-txb') and not p.is_visible('#sd-kdb'))
    paste(p, FULL)
    ck('new', '붙이면 바로 표 · 초점은 이름', not p.is_visible('#sd-txt') and p.evaluate("document.activeElement.id") == 'sd-title')
    ck('new', '읽은 줄 글', txt(p, '#sd-sum') == '어휘 4개로 읽었어요', txt(p, '#sd-sum'))
    ck('new', '예문은 첫 줄 · 그 어휘만 굵게(바뀐 꼴도)', p.evaluate("[].map.call(document.querySelectorAll('#sd span.ex b'),b=>b.textContent)") == ['drink', 'bridge', 'carried', 'umbrella'])
    ck('new', '채운 단추 하나', p.evaluate("[].filter.call(document.querySelectorAll('#sd .btn.fill'),e=>e.offsetParent).length") == 1)
    p.fill('#sd-title', '가을 어휘 1'); act(p, '#sd [data-act=sxCls]')
    act(p, '[data-act=spOpen]'); act(p, '[data-v="pc:80"]'); act(p, '[data-v="tm:3"]'); act(p, '[data-v="tn:x"]'); p.fill('#sd-tn', '3')
    act(p, '[data-act=spOpen]')
    ck('new', '접으면 고른 값', txt(p, '#sd-card dl') == '공개 오늘 문항 3 통과 기준 80점 답 시간 빠르게', txt(p, '#sd-card dl'))
    act(p, '#sd .sxw .sw'); p.fill('#sd-vn', '2'); shot(p, 'new'); save(p)
    a = calls(p, 'lec_set_put'); it = a[0][1]['p_items'] if a else []
    ck('new', '세트 하나 · 예문까지 · 그림 칸 없음', len(a) == 1 and not [x for x in it if 'im' in x] and it[0]['ex'] == W[0][2] + '\n' + W[0][3], a)
    ck('new', '이어서 문항 수 → 통과 기준 → 말하기', [x[0] for x in calls(p, 'lec_set_(put|testn|pass)|lec_rx_set')] == ['lec_set_put', 'lec_set_testn', 'lec_set_pass', 'lec_rx_set'], calls(p, 'lec_set_|lec_rx_set'))
    x = calls(p, 'lec_set_pass')[0][1]
    ck('new', '통과 기준 80 · 빠르게', x['p_pc'] == 80 and x['p_t'] == 3, x)
    ck('new', '알림', txt(p, '#toast').startswith('올렸어요 · 고1 A반'), txt(p, '#toast'))
    act(p, '#sd [data-act=sdClose]')
    ck('new', '목록과 머리에 «80점부터 통과»', '80점부터 통과' in txt(p, '.sx-hd') and '80점부터 통과' in txt(p, '.sx-l'), txt(p, '.sx-hd'))
    act(p, '[data-act=sxNew]')
    ck('new', '다음 새 세트 = 지난번 값', p.evaluate("[].map.call(document.querySelectorAll('#sd-card dd'),d=>d.textContent)")[2:] == ['80점', '빠르게'], txt(p, '#sd-card'))
    paste(p, FULL)
    ck('new', '«지난번 그대로»와 지난번 문항 수', '지난번 그대로' in txt(p, '#sd-card') and '문항 3' in txt(p, '#sd-card'), txt(p, '#sd-card'))
    ck('new', '화면 오류 없음', not p.errs, p.errs)


def t_read(b):
    p = page(b); new(p)
    paste(p, '어휘\t뜻\tExample\t해석\n' + '\n'.join('\t'.join(x) for x in W))
    ck('read', '칸 이름(예문 · 해석)', len(rows(p)) == 4 and rows(p)[0][2] == W[0][2], rows(p)[:1])
    p.fill('#sd-title', '읽기 1'); act(p, '#sd [data-act=sxCls]'); save(p)
    ck('read', '해석 칸 = 예문 둘째 줄', calls(p, 'lec_set_put')[0][1]['p_items'][1]['ex'] == W[1][2] + '\n' + W[1][3], calls(p, 'lec_set_put'))
    act(p, '#sd [data-act=sdClose]'); act(p, '[data-act=sxNew]')
    paste(p, '\n'.join('\t'.join(x[:3]) for x in W))
    ck('read', '칸 이름이 없어도 셋째 칸 영어 문장 = 예문', rows(p)[2][2] == W[2][2], rows(p))
    act(p, '#sd-txb'); ck('read', '«다시 붙여 넣기» = 칸이 펴짐 · 쓴 글 그대로', p.is_visible('#sd-txt') and 'drink' in p.input_value('#sd-txt'))
    paste(p, '번호\t어휘\t뜻\n1\tdrink\t마시다\n2\tcarry\t나르다')
    ck('read', '예문 없는 표는 예문 칸 없음', p.evaluate("document.querySelectorAll('#sd .sx-pv .ext').length") == 0 and rows(p)[0][:3] == ['1', 'drink', '마시다'], rows(p))
    act(p, '#sd-txb'); p.fill('#sd-txt', 'drink\t마시다\ncarry\t나르다\nbad')
    ck('read', '치는 동안은 칸이 그대로 · 못 읽은 줄이 먼저', p.is_visible('#sd-txt') and '빼고 올려요' in txt(p, '#sd-an') and 'bad' in rows(p)[0], rows(p))
    p.fill('#sd-title', '읽기 2'); act(p, '#sd [data-act=sxCls]'); save(p)
    it = calls(p, 'lec_set_put')[-1][1]['p_items']
    ck('read', '못 읽은 줄은 빼고 · ex 칸 없음', len(it) == 2 and 'ex' not in it[0], it)
    ck('read', '화면 오류 없음', not p.errs, p.errs)


def t_card(b):
    p = page(b); new(p); paste(p, FULL)
    ck('card', '그림 칸이 없다 = 번호 · 어휘 · 뜻 · 예문', p.evaluate("[].map.call(document.querySelectorAll('#sd .sx-pv th'),e=>e.textContent).join('|')") == '번호|어휘|뜻|예문' and not p.query_selector('#sd .sx-pv img') and len(rows(p)[0]) == 4, rows(p)[:1])
    ck('card', 'class-pic 을 받지 않는다', not [u for u in p.urls if 'class-pic' in u], p.urls[-5:])
    act(p, '[data-act=spOpen]'); act(p, '[data-v="on:x"]')
    ck('card', '날짜 고르기 = 날짜 칸', p.is_visible('#sd-on'))
    p.fill('#sd-on', '2027-01-05')
    ck('card', '날짜에 요일 없음', txt(p, '#sd-ons') == '1월 5일', txt(p, '#sd-ons'))
    act(p, '[data-act=spOpen]'); ck('card', '접으면 그 날짜', '공개 1월 5일' in txt(p, '#sd-card dl'), txt(p, '#sd-card'))
    act(p, '#sd-kdb'); ck('card', '종류 바꾸기 = 칩 셋', p.evaluate("document.querySelectorAll('#sd [data-act=sxKind]').length") == 3)
    p.fill('#sd-title', '쓰던 세트'); act(p, '#sd [data-act=sxCls]')
    act(p, '#sd [data-act=sdClose]'); act(p, '[data-act=sxNew]')
    ck('card', '닫았다 열면 쓰던 글 · 날짜 그대로', p.input_value('#sd-title') == '쓰던 세트' and len(rows(p)) == 4 and '1월 5일' in txt(p, '#sd-card'), txt(p, '#sd'))
    save(p)
    ck('card', '공개 날', calls(p, 'lec_set_put')[0][1]['p_on'] == '2027-01-05')
    ck('card', '화면 오류 없음', not p.errs, p.errs)


def t_edit(b):
    p = page(b); new(p); paste(p, FULL); p.fill('#sd-title', '고칠 세트'); act(p, '#sd [data-act=sxCls]'); save(p)
    act(p, '#sd [data-act=sdClose]'); act(p, '[data-act=sxEdit]'); p.wait_for_timeout(500)
    ck('edit', '값이 채워짐', p.input_value('#sd-title') == '고칠 세트' and len(rows(p)) == 4 and rows(p)[0][3] == W[0][2] and txt(p, '#sd-sum') == '어휘 4개', txt(p, '#sd'))
    p.evaluate('__c=[]'); act(p, '[data-act=spOpen]'); act(p, '[data-v="pc:80"]')
    ck('edit', '낮추면 한 줄', '이미 이 점수를 넘은 학생은 바로 통과해요' in txt(p, '#sd-card'))
    act(p, '[data-v="pc:95"]'); ck('edit', '올리면 한 줄', '이미 통과한 학생은 그대로예요' in txt(p, '#sd-card'))
    act(p, '[data-v="pc:80"]'); p.evaluate("__f={lec_set_pass:[{ok:true,pass_pc:80,ans_t:2,up:3}]}"); shot(p, 'edit'); save(p)
    ck('edit', '통과 기준만 = 세트는 안 보냄', [x[0] for x in calls(p, 'lec_set_(put|pass|testn)')] == ['lec_set_pass'], calls(p, 'lec_set_'))
    ck('edit', '«3명이 통과했어요»', '3명이 통과했어요' in txt(p, '#toast'), txt(p, '#toast'))
    act(p, '[data-act=sxEdit]'); p.wait_for_timeout(500); p.evaluate('__c=[]')
    act(p, '#sd-txb'); p.fill('#sd-txt', p.input_value('#sd-txt').replace('나르다', '옮기다')); save(p)
    a = calls(p, 'lec_set_put')
    ck('edit', '문항을 고치면 세트를 보냄 · 예문도 그대로', len(a) == 1 and a[0][1]['p_items'][2]['m'] == '옮기다' and a[0][1]['p_items'][2]['ex'], a)
    act(p, '[data-act=sxEdit]'); p.wait_for_timeout(500); p.evaluate('__c=[]'); save(p)
    ck('edit', '그대로 저장 = 통과 기준 안 보냄', not calls(p, 'lec_set_pass'), calls(p, 'lec_set_'))
    act(p, '[data-act=sxCopy]'); p.wait_for_timeout(500)
    ck('edit', '복사 = 문항 · 예문 · 설정', len(rows(p)) == 4 and rows(p)[0][3] == W[0][2] and txt(p, '#sd h2') == '새 세트', txt(p, '#sd'))
    ck('edit', '화면 오류 없음', not p.errs, p.errs)


def t_split(b):
    p = page(b); new(p); paste(p, many(610))
    ck('split', '줄 수와 세트 수', txt(p, '#sd-sum') == '어휘 610개로 읽었어요 · 3세트', txt(p, '#sd-sum'))
    ck('split', '표는 60줄 + 모두 보기', len(rows(p)) == 61)
    p.fill('#sd-title', '큰 묶음'); act(p, '#sd [data-act=sxCls]'); act(p, '[data-act=spOpen]'); act(p, '[data-v="pc:85"]')
    p.evaluate("__f={lec_set_put:['',{ok:false,err:'items',at:0,why:'w'}]}"); save(p); p.wait_for_timeout(700)
    ck('split', '가운데서 막힘 = 남은 것만 · 올리기 안내', '1세트 올라갔어요' in txt(p, '#sd-msg') and '«올리기»' in txt(p, '#sd-msg'), txt(p, '#sd-msg'))
    n = p.evaluate("LecMock.staff.rpc('lec_set_list_staff',{}).then(r=>r.items.filter(x=>x.title.indexOf('큰 묶음')===0).length)")
    save(p); p.wait_for_timeout(1200)
    r = p.evaluate("LecMock.staff.rpc('lec_set_list_staff',{}).then(r=>r.items.filter(x=>x.title.indexOf('큰 묶음')===0).map(x=>[x.title,x.n,x.pass_pc]))")
    ck('split', '이어서 올리면 셋 · 겹치지 않음 · 모두 85점', n == 1 and len(r) == 3 and sum(x[1] for x in r) == 610 and all(x[2] == 85 for x in r), (n, r))
    ck('split', '화면 오류 없음', not p.errs, p.errs)


def t_box(b):
    p = page(b); tab(p); act(p, '[data-act=bxSeg][data-v=box]'); p.wait_for_timeout(500); act(p, '[data-act=bxNew]')
    ck('box', '같은 두 칸 · 시험 카드는 없음', p.is_visible('.sx2-l') and not p.query_selector('#sd-card'))
    paste(p, FULL); p.fill('#sd-title', '보관 어휘'); shot(p, 'box'); save(p)
    a = calls(p, 'lec_box_put')
    ck('box', '예문을 붙여 보냄', len(a) == 1 and a[0][1]['p_sets'][0]['items'][0]['ex'], a)
    i = p.evaluate("LecMock.staff.rpc('lec_box_list',{}).then(r=>r.items.filter(x=>x.title==='보관 어휘')[0].id)")
    act(p, '[data-act=bxView][data-s="%s"]' % i) if p.query_selector('[data-act=bxView][data-s="%s"]' % i) else None
    p.wait_for_timeout(500)
    if p.query_selector('[data-act=bxEdit]'):
        act(p, '[data-act=bxEdit]'); p.wait_for_timeout(600)
    ck('box', '고치기 = 예문까지 채움 · 단추 «저장»', len(rows(p)) == 4 and W[0][2] in rows(p)[0] and txt(p, '#sd [data-act=sxSave]') == '저장', rows(p))
    act(p, '#sd-txb'); p.fill('#sd-txt', '\n'.join('\t'.join(x[:2]) for x in W)); save(p)
    r = p.evaluate("i=>LecMock.staff.rpc('lec_box_get',{p_id:i}).then(r=>r.set.ex)", i)
    ck('box', '예문을 지우면 지운 대로', r is None, r)
    ck('box', '화면 오류 없음', not p.errs, p.errs)


GU = 'He is the man who helped me.\t그는 나를 도와준 사람이다.\nThe book that I bought is old.\t내가 산 책은 오래되었다.\nI know where she lives now.\t나는 그녀가 지금 어디 사는지 안다.'
GR = '번호\t문제\t답\t해설\t포인트\n1\tShe [is / are] kind.\tis\t주어가 단수\t수일치\n2\tThey [was / were] late.\twere\t주어가 복수\t수일치'


def t_gu(b):
    p = page(b); new(p); paste(p, GU)
    ck('gu', '구문으로 읽음 · 통과 기준과 답 시간 없음', txt(p, '#sd-sum') == '구문 3문장으로 읽었어요' and '통과 기준' not in txt(p, '#sd-card') and '답 시간' not in txt(p, '#sd-card'), txt(p, '#sd-card'))
    ck('gu', '말하기 종류 셋', p.evaluate("document.querySelectorAll('#sd-rxw [data-act=rxKind]').length") == 3)
    p.fill('#sd-title', '구문 하나'); act(p, '#sd [data-act=sxCls]'); shot(p, 'gu'); save(p)
    ck('gu', '통과 기준은 안 보냄', len(calls(p, 'lec_set_put')) == 1 and not calls(p, 'lec_set_pass'))
    act(p, '#sd [data-act=sdClose]'); act(p, '[data-act=sxNew]'); paste(p, GR)
    ck('gu', '문법 = 통과 기준 있음 · 말하기 없음', txt(p, '#sd-sum') == '문법 2문제로 읽었어요' and '통과 기준' in txt(p, '#sd-card') and not p.is_visible('#sd-rxw'), txt(p, '#sd'))
    p.fill('#sd-title', '문법 하나'); act(p, '#sd [data-act=sxCls]'); save(p)
    ck('gu', '문법도 답 시간을 보냄', calls(p, 'lec_set_pass')[-1][1]['p_t'] == 2, calls(p, 'lec_set_pass'))
    ck('gu', '화면 오류 없음', not p.errs, p.errs)


def t_old(b):
    p = page(b, q='&nosp=1')
    # 진짜 옛 서버의 목록에는 두 칸이 아예 없음(흉내 서버의 nosp 는 함수만 없앰) → 답에서 떼어 냄
    p.evaluate("""()=>{var o=LecMock.staff.rpc;LecMock.staff.rpc=function(f,a){return o.apply(this,arguments).then(function(r){(r&&r.items||[]).concat(r&&r.set?[r.set]:[]).forEach(function(x){if(x&&typeof x==='object'){delete x.pass_pc;delete x.ans_t}});return r})}}""")
    act(p, '[data-act=reload]'); p.wait_for_timeout(900); new(p); paste(p, FULL)
    ck('old', '두 칸 숨김', '통과 기준' not in txt(p, '#sd-card') and '답 시간' not in txt(p, '#sd-card'), txt(p, '#sd-card'))
    p.fill('#sd-title', '옛 서버'); act(p, '#sd [data-act=sxCls]'); save(p)
    ck('old', '올라가고 통과 기준은 안 부름', '올렸어요' in txt(p, '#toast') and not calls(p, 'lec_set_pass'), txt(p, '#toast'))
    ck('old', '화면 오류 없음', not p.errs, p.errs)


def t_err(b):
    p = page(b); new(p); paste(p, FULL); p.fill('#sd-title', '반쪽'); act(p, '#sd [data-act=sxCls]')
    p.evaluate("__f={lec_set_pass:['net']}"); save(p)
    ck('err', '통과 기준만 못 넣음 = 한 줄 · 세트는 하나', '올렸어요' in txt(p, '#toast') and '통과 기준과 답 시간은 저장하지 못했어요' in txt(p, '#toast') and txt(p, '#toast').count(RE) == 1 and len(calls(p, 'lec_set_put')) == 1, txt(p, '#toast'))
    act(p, '#sd [data-act=sdClose]'); act(p, '[data-act=sxNew]'); save(p)
    ck('err', '빈 채로 누르면 말해 줌', '붙여 넣어' in txt(p, '#sd-msg'), txt(p, '#sd-msg'))
    paste(p, FULL); act(p, '[data-act=spOpen]'); act(p, '[data-v="tn:x"]'); p.fill('#sd-tn', 'abc'); act(p, '[data-act=spOpen]')
    p.fill('#sd-title', '수 틀림'); act(p, '#sd [data-act=sxCls]'); save(p)
    ck('err', '접힌 칸이 틀리면 펴서 그 칸으로', p.is_visible('#sd-tn') and p.evaluate("document.activeElement.id") == 'sd-tn' and txt(p, '#sd-msg'), txt(p, '#sd-msg'))
    ck('err', '화면 오류 없음', not p.errs, p.errs)


RE = '«고치기»를 열고 저장을 다시 눌러 주세요'


def val(p):
    return p.evaluate("(function(){var o={};[].forEach.call(document.querySelectorAll('#sd-card dl>div'),d=>{o[d.children[0].textContent]=d.children[1].textContent});return o})()")


def lst(p, t):
    return p.evaluate("t=>LecMock.staff.rpc('lec_set_list_staff',{}).then(r=>r.items.filter(x=>x.title.indexOf(t)===0).map(x=>[x.title,x.pass_pc,x.ans_t]))", t)


def t_err2(b):
    # 새 세트에서 못 넣은 값 = 그 세트의 «고치기»에 골라 둔 채 열려, 저장만 누르면 됨
    p = page(b); new(p); paste(p, FULL); p.fill('#sd-title', '반쪽 둘'); act(p, '#sd [data-act=sxCls]'); act(p, '[data-act=spOpen]'); act(p, '[data-v="pc:85"]'); act(p, '[data-v="tm:3"]')
    p.evaluate("__f={lec_set_pass:['net']}"); save(p); act(p, '#sd [data-act=sdClose]'); act(p, '[data-act=sxEdit]'); p.wait_for_timeout(500); p.evaluate('__c=[]')
    ck('err', '«고치기»에 고른 값이 그대로', val(p).get('통과 기준') == '85점', val(p))
    # 고치기에서 통과 기준만 저장하다 실패 = 창을 연 채
    p.evaluate("()=>{__f={lec_set_pass:['net']};document.getElementById('toast').textContent=''}"); save(p)
    ck('err', '고치기 · 통과 기준만 실패 = 창을 연 채 한 줄', p.is_visible('#sd [data-act=sxSave]') and txt(p, '#sd-msg') == '통과 기준과 답 시간을 저장하지 못했어요. 인터넷 연결을 확인하고 다시 눌러 주세요' and '저장했어요' not in txt(p, '#toast'), (txt(p, '#sd-msg'), txt(p, '#toast')))
    ck('err', '잠금이 풀림', p.is_enabled('#sd [data-act=sxSave]') and not p.evaluate("document.getElementById('sd-title').readOnly"))
    act(p, '[data-act=spOpen]'); act(p, '[data-v="pc:80"]'); save(p)
    ck('err', '다시 누르면 저장되고 닫힘 · 세트는 안 보냄', not p.is_visible('#sd') and lst(p, '반쪽 둘') == [['반쪽 둘', 80, 3]] and not calls(p, 'lec_set_put'), (lst(p, '반쪽 둘'), calls(p, 'lec_set_')))
    p.wait_for_timeout(500); act(p, '[data-act=sxEdit]'); p.wait_for_timeout(500)
    ck('err', '저장한 뒤에는 서버 값', val(p).get('통과 기준') == '80점', val(p))
    # 글까지 고친 저장에서 통과 기준만 실패 = 저장은 됨 · 안내 한 번
    act(p, '[data-act=spOpen]'); act(p, '[data-v="pc:95"]'); act(p, '#sd-txb'); p.fill('#sd-txt', p.input_value('#sd-txt').replace('나르다', '옮기다'))
    p.evaluate("__f={lec_set_pass:['net']}"); save(p)
    ck('err', '글은 저장 · 통과 기준만 실패 = 다시 저장할 길', '고쳤어요' in txt(p, '#toast') and txt(p, '#toast').count(RE) == 1, txt(p, '#toast'))
    # 나눠 올리기 = 세트 이름까지
    new(p); paste(p, many(610)); p.fill('#sd-title', '나눔'); act(p, '#sd [data-act=sxCls]'); p.evaluate("__f={lec_set_pass:['net']}"); save(p); p.wait_for_timeout(1500)
    bad = [x[0] for x in lst(p, '나눔') if x[1] is None and x[2] is None]
    ck('err', '나눠 올리기 = 못 넣은 세트 이름 · 다시 저장할 길', len(bad) == 1 and '«%s»' % bad[0] in txt(p, '#toast') and txt(p, '#toast').count('«나눔') == 1 and txt(p, '#toast').count(RE) == 1, (bad, txt(p, '#toast')))
    ck('err', '화면 오류 없음', not p.errs, p.errs)


def t_kind(b):
    p = page(b); new(p); paste(p, FULL); p.fill('#sd-title', '어휘 값'); act(p, '#sd [data-act=sxCls]'); act(p, '[data-act=spOpen]'); act(p, '[data-v="pc:80"]'); act(p, '[data-v="tm:3"]'); save(p)
    act(p, '#sd [data-act=sdClose]'); act(p, '[data-act=sxNew]'); paste(p, GR); v = val(p)
    ck('kind', '어휘에서 고른 값이 문법으로 안 넘어감', v.get('통과 기준') == '90점' and v.get('답 시간') == '보통', v)
    p.fill('#sd-title', '문법 값'); act(p, '#sd [data-act=sxCls]'); act(p, '[data-act=spOpen]'); act(p, '[data-v="pc:100"]'); act(p, '[data-v="tm:0"]'); save(p)
    ck('kind', '문법은 문법 값으로 보냄', calls(p, 'lec_set_pass')[-1][1]['p_pc'] == 100, calls(p, 'lec_set_pass'))
    act(p, '#sd [data-act=sdClose]'); act(p, '[data-act=sxNew]'); paste(p, FULL); a = val(p); act(p, '#sd-txb'); paste(p, GR); g = val(p)
    ck('kind', '붙여 넣은 글을 따라 그 종류의 지난번 값', a.get('통과 기준') == '80점' and g.get('통과 기준') == '100점', (a, g))
    act(p, '[data-act=spOpen]'); act(p, '[data-v="pc:70"]'); act(p, '[data-act=spOpen]'); act(p, '#sd-txb'); paste(p, FULL)
    ck('kind', '손댄 값은 글을 바꿔도 그대로', val(p).get('통과 기준') == '70점', val(p))
    q = page(b); q.evaluate("localStorage.setItem('lec-set-opt',JSON.stringify({pc:75,tm:1,tn:{voc:'20'}}))"); new(q)
    ck('kind', '앞서 하나로 기억하던 값도 읽음', val(q).get('통과 기준') in ('75점', '90점') and not q.errs, (val(q), q.errs))
    ck('kind', '화면 오류 없음', not p.errs, p.errs)


def t_next(b):
    p = page(b); p.evaluate("()=>{Storage.prototype.setItem=function(){throw new Error('full')};Storage.prototype.getItem=function(){throw new Error('no')}}")
    new(p); paste(p, FULL); p.fill('#sd-title', '이어서 1'); p.query_selector('#sd [data-act=sxCls].on') or act(p, '#sd [data-act=sxCls]'); act(p, '[data-act=spOpen]')   # FD1 저장소가 막히면 «반» 화면 = 보던 반이 켜진 채
    act(p, '[data-v="pc:85"]'); act(p, '[data-v="tm:3"]'); save(p)
    act(p, '#sd [data-act=sxNext]'); a = val(p); paste(p, FULL); v = val(p)
    ck('next', '저장소가 막혀도 다음 세트에 그대로', a.get('통과 기준') == '85점' and v.get('통과 기준') == '85점', (a, v))
    act(p, '#sd [data-act=sxCls]') if not p.query_selector('#sd [data-act=sxCls].on') else None
    save(p); r = calls(p, 'lec_set_pass')
    ck('next', '그 값으로 보냄', len(r) == 2 and r[1][1]['p_pc'] == 85 and r[1][1]['p_t'] == 3, r)
    ck('next', '화면 오류 없음', not p.errs, p.errs)


F1, F2 = '고1 11월 모의', '교과서 2과'


def bxup(p, fo, *names):
    if not p.query_selector('[data-act=bxF]'):
        act(p, '[data-act=bxSeg][data-v=box]'); p.wait_for_timeout(600)
    act(p, '[data-act=bxF][data-v="%s"]' % fo)
    p.evaluate("[].forEach.call(document.querySelectorAll('#bx-r tbody input:checked'),e=>e.click())")
    for n in names:
        p.check('#bx-r tbody input[aria-label="%s 고르기"]' % n)
    act(p, '[data-act=bxUp]')


def pick(p, c='고2 B반'):
    p.evaluate("c=>[].filter.call(document.querySelectorAll('#sd [data-act=bxCls]:not([disabled])'),e=>e.textContent.indexOf(c)>=0)[0].click()", c)


def bxgo(p):
    act(p, '#sd [data-act=bxPost]'); p.wait_for_timeout(1500)


def t_post(b):
    p = page(b); tab(p); bxup(p, F1, F1 + ' 18~24번', F1 + ' 29~35번'); v = val(p)
    ck('post', '새 세트 창과 같은 시험 카드 · 접혀 있음', list(v) == ['공개', '문항', '통과 기준', '답 시간'] and v['공개'] == '오늘' and v['통과 기준'] == '90점' and v['답 시간'] == '보통', v)
    ck('post', '공개 · 문항이 겹쳐 있지 않음', not p.query_selector('#bx-on') and not p.query_selector('#bx-tn') and txt(p, '#sd .db').count('공개') == 1, txt(p, '#sd .db'))
    act(p, '[data-act=spOpen]'); act(p, '[data-v="pc:85"]'); act(p, '[data-v="tm:3"]'); act(p, '[data-v="tn:20"]'); act(p, '[data-act=spOpen]'); pick(p)
    ck('post', '고른 값이 접은 뒤에도 그대로', [val(p)[k] for k in ('문항', '통과 기준')] == ['20', '85점'], val(p))
    bxgo(p); a = calls(p, 'lec_box_post'); r = calls(p, 'lec_set_pass')
    ck('post', '올린 뒤 세트마다 통과 기준 · 답 시간', len(a) == 1 and a[0][1]['p_test_n'] == 20 and not [k for k in a[0][1] if 'pc' in k] and len(r) == 2 and len(set(x[1]['p_set'] for x in r)) == 2 and all(x[1]['p_pc'] == 85 and x[1]['p_t'] == 3 for x in r), (a, r))
    ck('post', '공지 카드 · 못 넣었다는 말 없음', p.is_visible('#sd-nt') and '못했어요' not in txt(p, '#toast'), txt(p, '#toast'))
    act(p, '#sd [data-act=sdClose]'); p.wait_for_timeout(500); bxup(p, F1, F1 + ' 36~40번'); v = val(p)
    ck('post', '다음에도 그대로', v['문항'] == '8' and v['통과 기준'] == '85점' and '지난번 그대로' in txt(p, '#sd-card'), v)   # 이 세트는 8개뿐 = 전부
    p.evaluate("__f={lec_set_pass:['net']}"); pick(p); bxgo(p); t = txt(p, '#toast')
    ck('post', '못 넣으면 세트 이름과 다시 저장할 길', '통과 기준과 답 시간은 저장하지 못했어요' in t and t.count('«%s 36~40번»' % F1) == 1 and t.count(RE) == 1, t)
    act(p, '#sd [data-act=sdClose]'); p.wait_for_timeout(400); act(p, '[data-act=bxSeg][data-v=""]'); p.wait_for_timeout(500)
    act(p, '[data-act=sxEdit]'); p.wait_for_timeout(500)
    ck('post', '그 세트 «고치기»에 고른 값이 있음', val(p).get('통과 기준') == '85점', val(p))
    p.evaluate('__c=[]'); save(p); ck('post', '저장만 누르면 들어감', len(calls(p, 'lec_set_pass')) == 1 and calls(p, 'lec_set_pass')[0][1]['p_pc'] == 85, calls(p, 'lec_set_'))
    act(p, '[data-act=bxSeg][data-v=box]'); p.wait_for_timeout(500)
    bxup(p, F2, '2과 문법'); v = val(p); ck('post', '문법은 문법의 값', v.get('통과 기준') == '90점', v)
    act(p, '#sd [data-act=sdClose]'); bxup(p, F2, '2과 본문 구문'); v = val(p)
    ck('post', '구문뿐 = 공개만', list(v) == ['공개'] and '지난번' not in txt(p, '#sd-card'), txt(p, '#sd-card'))
    p.evaluate('__c=[]'); pick(p); bxgo(p); ck('post', '구문은 통과 기준을 안 보냄', len(calls(p, 'lec_box_post')) == 1 and not calls(p, 'lec_set_pass'), calls(p, 'lec_'))
    ck('post', '화면 오류 없음', not p.errs, p.errs)
    q = page(b, q='&nosp=1')
    q.evaluate("""()=>{var o=LecMock.staff.rpc;LecMock.staff.rpc=function(f,a){return o.apply(this,arguments).then(function(r){(r&&r.items||[]).forEach(function(x){delete x.pass_pc;delete x.ans_t});return r})}}""")
    act(q, '[data-act=reload]'); q.wait_for_timeout(900); tab(q); bxup(q, F1, F1 + ' 18~24번'); v = val(q)
    ck('post', '옛 서버 = 공개 · 문항만', list(v) == ['공개', '문항'], v)
    pick(q); bxgo(q); ck('post', '옛 서버도 올라감 · 안내 없음', q.is_visible('#sd-nt') and not calls(q, 'lec_set_pass') and '못했어요' not in txt(q, '#toast') and not q.errs, (txt(q, '#toast'), q.errs))
    for w, h in ((1280, 720), (390, 844)):
        m = page(b, w, h); tab(m); bxup(m, F1, F1 + ' 18~24번', F1 + ' 29~35번'); r0 = m.evaluate(LOOK); shot(m, 'post%d-1' % w)
        act(m, '[data-act=spOpen]'); act(m, '[data-v="tn:x"]'); act(m, '[data-v="on:x"]'); r1 = m.evaluate(LOOK)
        m.evaluate("document.querySelector('#sd-card').scrollIntoView()"); shot(m, 'post%d-2' % w)
        ck('post', '%d 넘침 · 작은 글자 · 낮은 단추 없음' % w, not r0 and not r1, (r0, r1))


def t_up(b):
    p = page(b, q='&lis=1'); tab(p, 'lec'); BF = "document.activeElement.getAttribute('data-bf')"
    act(p, '#main [data-act=upMenu]'); act(p, '#main [data-act=upSet]')
    ck('up', '«올리기 › 어휘 · 구문 · 문법» = 새 세트 창(두 칸 · 시험 카드)', txt(p, '#sd h2') == '새 세트' and p.is_visible('#sd-txt') and val(p).get('통과 기준') == '90점', txt(p, '#sd'))
    act(p, '#sd [data-act=sdClose]'); ck('up', '닫으면 초점이 «올리기» 단추로', not p.is_visible('#sd') and p.evaluate(BF) == 'upl', p.evaluate(BF))
    act(p, '#main [data-act=upMenu]'); act(p, '#main [data-act=upSet]'); paste(p, FULL); p.fill('#sd-title', '갔다 온 세트'); act(p, '[data-act=spOpen]'); act(p, '[data-v="pc:85"]')
    p.wait_for_selector('#sd [data-act=ltTab][data-v=lis]', state='attached', timeout=9000)
    act(p, '#sd [data-act=ltTab][data-v=lis]'); p.wait_for_timeout(700)
    a = [p.evaluate("(document.querySelector('#sd [data-act=ltTab].on')||{}).textContent"), bool(p.query_selector('#sd-txt')), p.evaluate("document.getElementById('sd').classList.contains('sx-w')")]
    act(p, '#sd [data-act=ltTab][data-v=set]'); p.wait_for_timeout(500)
    ck('up', '«듣기»에 갔다 와도 글 · 이름 · 통과 기준이 그대로', a == ['듣기', False, False] and p.input_value('#sd-title') == '갔다 온 세트' and len(rows(p)) == 4 and val(p).get('통과 기준') == '85점' and p.evaluate("document.getElementById('sd').classList.contains('sx-w')"), (a, val(p), txt(p, '#sd')))
    act(p, '#sd [data-act=sdClose]'); ck('up', '갈래를 바꾼 뒤 닫아도 초점이 그 단추로', p.evaluate(BF) == 'upl', p.evaluate(BF))
    ck('up', '화면 오류 없음', not p.errs, p.errs)


def stu(p, n):
    p.evaluate("n=>[].filter.call(document.querySelectorAll('[data-act=stuOpen]'),x=>x.textContent.indexOf(n)>=0)[0].click()", n)
    p.wait_for_timeout(900)


def t_stu(b):
    p = page(b); tab(p, 'stat'); stu(p, '최새봄')
    t = txt(p, '.sp-ss')
    ck('stu', '세트마다 한 줄', p.evaluate("document.querySelectorAll('.sp-ss .sp-s').length") == 3 and t.startswith('학습 세트') and '3개 가운데' in t and '시험 통과' in t and '외움 40 / 42' in t, t)
    ck('stu', '한 번만 읽음', len(calls(p, '^lec_see$')) == 1, calls(p, '^lec_see$'))
    stu(p, '김하늘'); ck('stu', '아직 볼 수 없는 학생 = 칸 없음', not p.query_selector('.sp-ss'))
    stu(p, '최새봄'); ck('stu', '다시 열어도 또 읽지 않음', len(calls(p, '^lec_see$')) == 2, calls(p, '^lec_see$'))
    act(p, '.sp-ss li:last-child .sp-s')
    ck('stu', '누르면 그 세트로', '고1 11월 모의 18~24번' in txt(p, '.sx-hd') and not p.is_visible('#dw'), txt(p, '.sx-hd'))
    q = page(b); q.evaluate("(function(){var o=LecMock.staff.rpc;LecMock.staff.rpc=function(f,a){return f==='lec_see'?Promise.reject({code:'PGRST202',status:404}):o.apply(this,arguments)}})()")
    tab(q, 'stat'); stu(q, '최새봄'); ck('stu', '옛 서버 = 칸 없이 그대로', not q.query_selector('.sp-ss') and '강의별 진도' in txt(q, '#dw') and not q.errs, q.errs)
    for w in (1280, 1360, 1440, 1600):
        p.set_viewport_size({'width': w, 'height': 860}); tab(p, 'today'); stu(p, '최새봄')
        r = p.evaluate("""()=>[].map.call(document.querySelectorAll('.todo .tcd>.ti.hd'),e=>{var t=e.querySelector('.tx'),g=document.createRange();g.selectNodeContents(t);var a=e.getBoundingClientRect(),b=g.getBoundingClientRect(),f=getComputedStyle(e,'::after'),l=a.width-parseFloat(f.right)-parseFloat(f.width);
          return b.right-a.left<=l||b.bottom-a.top<=parseFloat(f.top)+2})""")
        ck('stu', '오늘 카드 제목이 그림에 안 가림 %d' % w, r and all(r), r)


LOOK = r"""()=>{var o=[],s=document.getElementById('sd'),R=s.getBoundingClientRect();
[].forEach.call(s.querySelectorAll('*'),function(e){if(!e.offsetParent||e.closest('.sr'))return;var c=getComputedStyle(e),r=e.getBoundingClientRect(),own=[].some.call(e.childNodes,function(n){return n.nodeType===3&&n.textContent.trim()});
 if(own&&parseFloat(c.fontSize)<12)o.push('작은 글자 '+c.fontSize+' '+e.textContent.trim().slice(0,20));
 if(r.width&&(r.right>R.right+1||r.left<R.left-1))o.push('넘침 '+(e.id||e.className||e.tagName));
 if(own&&e.scrollWidth>e.clientWidth+1&&c.overflow!=='visible'&&!e.classList.contains('ex'))o.push('잘림 '+e.textContent.trim().slice(0,20));
 if(e.classList.contains('sw')){var q=document.elementFromPoint(r.left+r.width/2,r.top-6);if(q!==e&&r.top>90&&r.bottom<innerHeight-120)o.push('스위치 누르는 자리');return}
 if((e.tagName==='BUTTON'||e.tagName==='A')&&r.height<(innerWidth<861?40:29))o.push('낮은 단추 '+Math.round(r.height)+' '+(e.textContent.trim().slice(0,14)||e.className));});
if(document.documentElement.scrollWidth>innerWidth+1)o.push('옆으로 굴러감');return o}"""


def t_look(b):
    for w, h in ((1280, 720), (1360, 860), (1600, 950), (390, 844)):
        p = page(b, w, h); tab(p); act(p, '[data-act=sxNew]'); r0 = p.evaluate(LOOK); shot(p, 'look%d-0' % w)
        paste(p, FULL); p.wait_for_timeout(200); r1 = p.evaluate(LOOK); shot(p, 'look%d-1' % w)
        act(p, '[data-act=spOpen]'); act(p, '[data-v="tn:x"]'); act(p, '[data-v="on:x"]'); act(p, '#sd .sxw .sw'); r2 = p.evaluate(LOOK)
        if w == 390:
            p.evaluate("document.querySelector('#sd-card').scrollIntoView()")
        shot(p, 'look%d-2' % w)
        y = p.evaluate("['#sd-t','#sd .sx-pvl','#sd .dh .x'].map(s=>{var r=document.querySelector(s).getBoundingClientRect();return r.top+r.height/2})")
        ck('look', '%d 머리의 제목 · 미리 보기 · × 가운데가 한 높이' % w, max(y) - min(y) <= 1, y)
        for n, r in (('처음', r0), ('표', r1), ('펴짐', r2)):
            ck('look', '%d %s' % (w, n), not r, r)


def main():
    with Serve():
        with sync_playwright() as pw:
            for n in ('new', 'read', 'card', 'edit', 'split', 'box', 'gu', 'old', 'err', 'kind', 'next', 'post', 'up', 'stu', 'look'):
                if ONLY and n not in ONLY:
                    continue
                b = pw.chromium.launch()
                try:
                    globals()['t_' + n](b)
                    if n == 'err':
                        t_err2(b)
                except Exception:
                    ck(n, '끝까지 돎', False, traceback.format_exc()[-600:])
                finally:
                    b.close()
    print('%d / %d' % (sum(RES), len(RES)))
    return 0 if all(RES) else 1


if __name__ == '__main__':
    sys.exit(main())
