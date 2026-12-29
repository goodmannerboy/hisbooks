# -*- coding: utf-8 -*-
"""SP1(12-29) 한 바퀴: 선생님이 올림 → 학생이 외우고 시험 → 선생님 표 → 통과 기준을 바꿈 → 학생 화면 (연습 서버 하나를 두 화면이 함께 씀 · 바깥 요청 0)

실행: python _check/class_sp_round_e2e.py [voc] [gram]      (없으면 둘 다 · 2분 안쪽)
낱말 · 문장은 모두 지어낸 것.  HIS_SP_SHOTS=폴더 면 그림 rd_*.png
"""
import os, re, sys, traceback
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding='utf-8')
from playwright.sync_api import sync_playwright
import class_sn1_e2e as E
from class_serve import Serve, ORIGIN

ONLY = set(sys.argv[1:])
SHOTS = os.environ.get('HIS_SP_SHOTS') or ''
RES = []
W = [('drink', '마시다'), ('bridge', '다리'), ('carry', '나르다'), ('umbrella', '우산'), ('quiet', '조용한'), ('borrow', '빌리다'),
     ('winter', '겨울'), ('kitchen', '부엌'), ('answer', '대답하다'), ('window', '창문'), ('market', '시장'), ('teach', '가르치다')]
VOC = '번호\t어휘\t뜻\t예문\n' + '\n'.join('%d\t%s\t%s\t"I saw the word %s today.\n오늘 %s 라는 말을 보았다."' % (i + 1, a, b, a, a) for i, (a, b) in enumerate(W))
NM = '왕복 어휘 1'


def ck(tag, name, cond, d=''):
    RES.append(bool(cond))
    print(('ok  ' if cond else 'FAIL') + ' [%s] %s' % (tag, name) + ('' if cond else '  · ' + str(d)[:600]), flush=True)


def shot(p, n):
    if SHOTS:
        os.makedirs(SHOTS, exist_ok=True); p.wait_for_timeout(250); p.screenshot(path=os.path.join(SHOTS, 'rd_%s.png' % n))


def pair(b):
    """한 저장 자리를 함께 쓰는 두 화면: t = 선생님(PC) · s = 학생(폰 폭)"""
    c = b.new_context(viewport={'width': 1360, 'height': 860}, has_touch=True, locale='ko-KR', service_workers='block')
    out = []

    def rt(r):
        u = r.request.url
        if '/class-say/' in u:
            return r.fulfill(status=404, body='')
        if u.startswith((ORIGIN, 'data:', 'blob:')):
            return r.continue_()
        r.abort()
        if 'i.ytimg.com' not in u:   # 강의 사진(유튜브)은 전부터 부르던 것 · 막기만 함
            out.append(u)
    c.route('**/*', rt)
    c.add_init_script("try { if (!localStorage.getItem('hc-set-cls')) localStorage.setItem('hc-set-cls', '*'); } catch (e) {}")   # FD1 «모든 세트»에서 시작
    c.add_init_script(E.SAY % '{}'); c.add_init_script(E.NOSR)
    t, s = c.new_page(), c.new_page()
    s.set_viewport_size({'width': 390, 'height': 844})
    errs = []
    for p in (t, s):
        p.on('pageerror', lambda e: errs.append(str(e)))
    t.goto(ORIGIN + '/class-admin.html?demo=1'); t.wait_for_selector('.tabs .ni', state='attached', timeout=20000); t.wait_for_timeout(500)
    return c, t, s, errs, out


def act(p, sel, ms=300):
    p.evaluate("s=>{const e=document.querySelector(s); if(!e) throw new Error('없음 '+s); e.click()}", sel); p.wait_for_timeout(ms)


def txt(p, sel='body'):
    return re.sub(r'\s+', ' ', p.evaluate("s=>{var e=document.querySelector(s);return e?e.innerText:''}", sel)).strip()


def tset(t):
    act(t, '.tabs [data-v=set]', 600)


def put(t, text, name, picks, kind=''):
    tset(t); act(t, '[data-act=sxNew]')
    if kind:
        act(t, kind)
    t.evaluate("""t=>{var e=document.getElementById('sd-txt');e.focus();e.value=t;e.dispatchEvent(new InputEvent('input',{bubbles:true,inputType:'insertFromPaste'}));}""", text); t.wait_for_timeout(400)
    t.fill('#sd-title', name); act(t, '#sd [data-act=sxCls]')
    act(t, '[data-act=spOpen]')
    for v in picks:
        act(t, '[data-v="%s"]' % v, 150)
    act(t, '#sd [data-act=sxSave]', 1300)


def sel_set(t, name):
    """선생님 앱을 새로 열어 그 세트를 고름 → 오른쪽 표의 글"""
    t.reload(); t.wait_for_selector('.tabs .ni', state='attached', timeout=20000); t.wait_for_timeout(500); tset(t)
    ok = t.evaluate("n=>{const e=[...document.querySelectorAll('.sx-l [data-act=sxSel]')].filter(x=>x.innerText.indexOf(n)>=0||(x.closest('.sx-it')||x).innerText.indexOf(n)>=0)[0]; if(!e) return false; e.click(); return true}", name)
    t.wait_for_timeout(700)
    return txt(t, '.sx-r') if ok else ''


def row(t, who):
    return t.evaluate("n=>{const r=[...document.querySelectorAll('.sx-r table tr')].filter(x=>x.innerText.indexOf(n)>=0)[0]; return r?r.innerText.replace(/\\s+/g,' '):''}", who)


def login(s, who, pin):
    s.goto(ORIGIN + '/class.html?demo=1&fake=1')
    s.wait_for_function("() => window.LecMock && window.Lec")
    s.evaluate("() => { localStorage.removeItem('lec-key'); }"); s.reload()
    s.wait_for_selector('#lgName'); s.fill('#lgName', who); s.fill('#lgPin', pin); s.click('#lgBtn')
    s.wait_for_selector('.cons [data-act=agree], #setGrp .s1t')
    if s.locator('.cons [data-act=agree]').count():
        s.click('.cons [data-act=agree]')
    s.wait_for_selector('#setGrp .s1t'); s.wait_for_timeout(300)


def home_row(s, name):
    return s.evaluate("n=>{const e=[...document.querySelectorAll('#setGrp .srow')].filter(x=>(x.getAttribute('aria-label')||x.innerText).indexOf(n)>=0||x.innerText.indexOf(n)>=0)[0]; return e?((e.getAttribute('aria-label')||'')+' | '+e.innerText.replace(/\\s+/g,' ')):''}", name)


def sopen(s, name, wait='.zst'):
    s.evaluate("""n=>{const m=document.querySelector('#setGrp [data-act=s1more]'); const f=()=>[...document.querySelectorAll('#setGrp .srow')].filter(x=>(x.getAttribute('aria-label')||'').indexOf(n)>=0||x.innerText.indexOf(n)>=0)[0];
      let e=f(); if(!e&&m){m.click(); e=f()} if(!e) throw new Error('줄 없음 '+n); e.click()}""", name)
    s.wait_for_selector(wait, timeout=8000); s.wait_for_timeout(200)


SID = "(n) => (LecMock.db().set.filter(s => s.title === n)[0] || {}).id"
CUR = """(id) => { const D = LecMock.db(), I = D.set.filter(s => s.id === id)[0].items, w = document.querySelector('.zc .sqw'), m = document.querySelector('.zc .zm');
  if (w) { const it = I.filter(x => x.w === w.textContent)[0]; return ['c', [...document.querySelectorAll('.sopt')].map(e => e.textContent === it.m), it.k]; }
  if (m) { const it = I.filter(x => x.m === m.textContent)[0]; return ['w', it.w, it.k]; } return ['', '', '']; }"""


def exam(s, sid, wrong):
    """첫 바퀴에서 wrong 문제를 틀리고, 끝의 «한 번 더»는 모두 맞게 → 결과 화면"""
    done = 0
    for _ in range(200):
        if s.locator('.zrs').count():
            return done
        live = s.evaluate("() => !!document.querySelector('.zc') && !document.querySelector('.sopts.fbin') && !document.querySelector('.sopt[disabled]') && !document.querySelector('#zPad .btn-fill[disabled]') && !document.querySelector('.zx.h')")
        if live:
            s.wait_for_timeout(380); right = done >= wrong
            # 고르기는 읽고 누르기를 한 번에(컴퓨터가 바쁘면 그 사이에 다음 문제로 넘어감)
            a = s.evaluate("([id, y]) => { const a = (%s)(id), i = a[0] === 'c' ? a[1].indexOf(y) : -1, e = document.querySelectorAll('.sopt')[i]; if (a[0] === 'c' && (!e || e.disabled)) return ['', '', '']; if (e) e.click(); return a; }" % CUR, [sid, right])
            if a[0] == 'c':
                done += 1
            elif a[0] == 'w':
                for ch in (a[1] if right else 'zz'):
                    s.locator('#zPad [data-k="%s"]' % ch).tap()
                s.locator('#zPad .btn-fill').tap(); done += 1
        s.wait_for_timeout(110)
    return -1


def t_voc(b):
    c, t, s, errs, out = pair(b)
    put(t, VOC, NM, ['pc:80', 'tm:1'])
    sid = t.evaluate(SID, NM); d = t.evaluate("(n) => { const x = LecMock.db().set.filter(s => s.title === n)[0]; return x ? [x.n, x.pass_pc, x.ans_t, x.items[0].ex] : null }", NM)
    ck('voc', '선생님: 12개 · 80점 · 넉넉히 · 예문까지 저장', d and d[:3] == [12, 80, 1] and 'drink' in (d[3] or ''), d)
    login(s, '이바다', '2345')
    ck('voc', '학생: 첫 화면에 새 세트', NM in home_row(s, NM) or bool(s.evaluate("() => !!document.querySelector('#setGrp [data-act=s1more]')")), home_row(s, NM))
    sopen(s, NM); h = txt(s, '.sw')
    ck('voc', '학생: 12개 · 80점부터 통과 · 답 시간 안내', '12개 · 80점부터 통과' in h and '고르기 15초 · 쓰기 40초' in h, h[:300]); shot(s, 'home')
    s.click('.ztx'); s.wait_for_selector('.zc'); ck('voc', '학생: 시간 줄이 있음', s.locator('#zTm').count() == 1)
    n = exam(s, sid, 3); r = txt(s, '.zrs'); shot(s, 'fail')
    ck('voc', '학생: 12문제 가운데 3개 틀림 = 75점 · 통과 아님', n >= 12 and '75점' in r and '통과까지 5점' in r, [n, r[:300]])
    g = sel_set(t, NM); w = row(t, '이바다')
    ck('voc', '선생님: 표에 75점 · 아직 통과 아님', '75' in w and '80점부터 통과' in g, [w, g[:200]]); shot(t, 't1')
    act(t, '[data-act=sxEdit]', 700); act(t, '[data-act=spOpen]'); act(t, '[data-v="pc:75"]', 200); note = txt(t, '#sd'); act(t, '#sd [data-act=sxSave]', 1300); toast = txt(t, '#toast')
    ck('voc', '선생님: 75점으로 내리면 바로 통과한다고 알림', '1명' in toast or '바로 통과' in note, [toast, note[-300:]])
    sel_set(t, NM); w2 = row(t, '이바다')
    ck('voc', '선생님: 그 학생이 통과로 · 첫 점수는 그대로', '통과' in w2 and '75' in w2, w2)
    s.reload(); s.wait_for_selector('#setGrp .s1t'); s.wait_for_timeout(300)
    ck('voc', '학생: 새로 열면 통과 표시', '통과' in home_row(s, NM) or '통과' in txt(s, '#setGrp'), home_row(s, NM))
    sopen(s, NM); h = txt(s, '.sw'); ck('voc', '학생: 75점부터 통과 · 점수 75점 그대로', '75점부터 통과' in h and '75점' in h, h[:300]); shot(s, 'pass')
    sel_set(t, NM); act(t, '[data-act=sxEdit]', 700); act(t, '[data-act=spOpen]'); act(t, '[data-v="pc:95"]', 200); act(t, '#sd [data-act=sxSave]', 1300)
    s.reload(); s.wait_for_selector('#setGrp .s1t'); s.wait_for_timeout(300)
    ck('voc', '95점으로 올려도 이미 통과한 학생은 그대로', '통과' in home_row(s, NM) or '통과' in txt(s, '#setGrp'), home_row(s, NM))
    login(s, '박구름', '3456'); sopen(s, NM); h = txt(s, '.sw'); ck('voc', '다른 학생은 95점부터', '95점부터 통과' in h, h[:200])
    s.click('.ztx'); s.wait_for_selector('.zc'); n = exam(s, sid, 0); r = txt(s, '.zrs'); shot(s, 'full')
    ck('voc', '모두 맞으면 100점 통과', n == 12 and '100점' in r and '통과' in r, [n, r[:200]])
    sel_set(t, NM); a, b2 = row(t, '이바다'), row(t, '박구름'); ck('voc', '선생님: 두 학생의 점수', '75' in a and '100' in b2, [a, b2]); shot(t, 't2')
    ck('voc', '페이지 오류 · 바깥 요청 0', not errs and not out, [errs, out[:4]])
    c.close()


def t_gram(b):
    c, t, s, errs, out = pair(b)
    seed = t.evaluate("() => { const x = LecMock.db().set.filter(s => s.kind === 'gram')[0]; return x ? [x.id, x.title, x.n] : null }")
    tset(t); sel_set(t, seed[1]); act(t, '[data-act=sxEdit]', 700); act(t, '[data-act=spOpen]'); act(t, '[data-v="pc:70"]', 200); act(t, '[data-v="tm:3"]', 200); act(t, '#sd [data-act=sxSave]', 1300)
    d = t.evaluate("(id) => { const x = LecMock.db().set.filter(s => s.id === id)[0]; return [x.pass_pc, x.ans_t] }", seed[0])
    ck('gram', '선생님: 문법 70점 · 빠르게', d == [70, 3], d)
    login(s, '이바다', '2345'); h = home_row(s, seed[1]); ck('gram', '학생: 문법 줄이 있음', bool(h), h)
    s.evaluate("n=>{[...document.querySelectorAll('#setGrp .srow')].filter(x=>(x.getAttribute('aria-label')||'').indexOf(n)>=0||x.innerText.indexOf(n)>=0)[0].click()}", seed[1]); s.wait_for_timeout(700)
    x = txt(s, '.sw'); ck('gram', '학생: 시작 앞에 통과 기준과 시간 안내', '70점부터 통과' in x and '15초' in x, x[:300]); shot(s, 'gram')
    ck('gram', '페이지 오류 · 바깥 요청 0', not errs and not out, [errs, out[:4]])
    c.close()


def main():
    with Serve(), sync_playwright() as pw:
        b = pw.chromium.launch()
        for k, f in (('voc', t_voc), ('gram', t_gram)):
            if ONLY and k not in ONLY:
                continue
            try:
                f(b)
            except Exception:
                RES.append(False); print('FAIL [%s] 멈춤' % k); traceback.print_exc()
        b.close()
    print('%d/%d' % (sum(RES), len(RES)))
    sys.exit(0 if all(RES) else 1)


if __name__ == '__main__':
    main()
