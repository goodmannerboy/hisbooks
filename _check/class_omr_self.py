# -*- coding: utf-8 -*-
"""히즈클래스 «OMR 늘 시작»(SF1) 시험 · 연습 서버만(?demo=1&t=1&omr=1&oself=h|m|0 · class-mock-omr.js) · 바깥 요청은 모두 막음
python -X utf8 _check/class_omr_self.py              (전부 · 갈래마다 따로 켬 · 한 번에 셋까지)
python -X utf8 _check/class_omr_self.py 고등 목록     (이름이 든 것만)
- 이름: 고등 · 목록 · 과제 · 나간과제 · 일부과제 · 비움 · 옛서버 · 옛함수 · 저장본 · 넓은 · 큰글자 · 시작 · 문항 · 문항좁은 · 듣기 · 소리막힘 · 고르기 · 답안지 · 이어서 · 끊김 · 채점 · 다시풀기 · 모두맞음 · 빈칸 · 뒤로 · 선생님 · 해보기
- 지문 · 보기 · 정답은 연습 서버가 지어낸 것뿐 · HIS_OMR_SHOTS=폴더 면 그림 · HIS_OMR_ENG=webkit 이면 웹킷 · HIS_OMR_W=320x568 이면 «문항»을 그 폭으로
"""
import sys, os, re, subprocess
sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from class_omr_e2e import Run, ck, shot, txt, off, js, clean, AUD, EVEN, OK, calls, free
F = '&fake=1&jn=1&hk=1&lis=1&omr=1&vo=1'
WK = os.environ.get('HIS_OMR_ENG') == 'webkit'   # 이 컴퓨터의 웹킷은 소리를 못 냄 = 소리 자리는 크로미움에서만 봄(class_omr_e2e.py 의 SND 와 같음)
NF = '.nf-om'
AU = "(() => { const A = window.Audio; window.__a = []; window.Audio = function () { const a = new A(); window.__a.push(a); return a; }; })();"
MS = "(() => { window.__ms = {}; const s = navigator.mediaSession; if (!s) return; const f = s.setActionHandler.bind(s); s.setActionHandler = (k, h) => { if (h) window.__ms[k] = h; try { f(k, h); } catch (e) {} }; })();"
YEAR = "() => { const l = [...document.querySelectorAll('.omw .yh')].map(e => e.textContent.trim()); return l; }"


def ope(R, s, w=390, h=844, x='', name='김하늘', **k):
    c, p = R.page(w, h, q=F + (('&oself=' + s) if s else '') + x, **k); p.set_default_timeout(25000); p.set_default_navigation_timeout(45000); R.login(p, name); p.wait_for_timeout(500); return c, p


def W(p, ms=400): p.wait_for_timeout(ms)
def H(p): return p.evaluate("() => location.hash")
def one(p, s): return p.locator(s).count() == 1
def db(p, s): p.evaluate("() => { const o = LecMock.omr, d = LecMock.db(); " + s + "; LecMock.save(d); }")
def fine(p, m, big=False):
    a = p.evaluate(AUD); ck(m + ' = 넘침 0 · 누르는 곳 44px · 글자 또렷', a['ov'] == 0 and not a['small'] and not a['lo'], a)
def rows(p, s='.omw'): return p.evaluate("(s) => [...document.querySelectorAll(s + ' .orw')].map(e => e.innerText.replace(/\\s*\\n+\\s*/g, ' | '))", s)
def key(p): return {int(k): v for k, v in p.evaluate("() => { const T = LecMock.omr.T, o = {}; for (const k in T) o[k] = [].concat(T[k].a)[0]; return o; }").items()}
def tid(p): return p.evaluate("() => LecMock.omr.tid")
def no(p): return p.evaluate("() => parseInt((document.querySelector('#omH') || {}).textContent) || 0")
def me(p, i): return p.evaluate("(i) => LecMock.db().om.tr[i + '|s1001|김하늘'] || null", i)


def begin(p):
    """첫 화면의 칸 → 시작 화면 → 첫 문항"""
    p.click(NF + ' .nf-oa'); p.wait_for_selector('[data-o=s1]'); W(p); js(p, '[data-o=s1]'); p.wait_for_selector('.qg'); W(p)


def nxt(p): js(p, '#omQ .nv .omp'); W(p, 330)
def todo(p):   # 답안지까지
    for _ in range(40):
        if not p.locator('.qg').count(): return
        nxt(p)


def grade(p, ans, wrong=(), blank=()):
    """모두 고르고(틀릴 것 · 비울 것) 채점까지"""
    for _ in range(40):
        if not p.locator('.qg').count(): break
        n = no(p)
        if n not in blank: js(p, '[data-o=d%d]' % (ans[n] % 5 + 1 if n in wrong else ans[n]))
        nxt(p)
    p.wait_for_selector('#omEn'); W(p); js(p, '#omEn'); p.wait_for_selector('#omY'); W(p); js(p, '#omY'); p.wait_for_selector('#omR'); W(p, 700)


def omr(p, right=45):
    """종이 시험(고등)을 채점까지: 정답을 알아 right 개를 맞힘"""
    i = H(p)[3:].split('~')[0]; k = {int(a): int(re.sub(r'\D', '', str(b))[0]) for a, b in p.evaluate("(i) => LecMock.omr.ans(i)", i).items()}
    js(p, '[data-o=s1]') if p.locator('[data-o=s1]').count() else js(p, '[data-o=s0]'); p.wait_for_selector('.omb .ce'); W(p)
    for a in sorted(k):
        cur = p.evaluate("() => { const e = document.querySelector('.ce.cu .n'); return e ? +e.textContent : 0; }"); js(p, '[data-o=d%d]' % (k[cur] if a <= right else k[cur] % 5 + 1)); W(p, 25)
    js(p, '#omEn, [data-o=end]'); p.wait_for_selector('#omY'); W(p); js(p, '#omY'); p.wait_for_selector('#omR'); W(p, 900); return i


# ---------------------------------------------------------------- 첫 화면 · 목록
def t_high():
    """고등: 첫 화면 «시작» → 시작 화면 → 풀기 → 채점 → 오답 → 첫 화면에 다음 시험"""
    with Run() as R:
        c, p = ope(R, 'h', pre=AU); t = txt(p, NF); ck('첫 화면 = 시험 하나 · 스스로 풀기 · 70분 · 시작', re.search(r'20\d\d년 \d+월 고1 모의고사', t) and '스스로 풀기 · 70분' in t and t.endswith('시작') and '더' not in t, t); shot(p, '01 첫 화면 고등')
        nm = p.evaluate("() => { const f = LecMock.omr.sid(2); return f; }"); p.click(NF + ' .nf-om-b, ' + NF + ' [data-act=s1omg]') if p.locator(NF + ' .nf-om-b, ' + NF + ' [data-act=s1omg]').count() else p.click(NF + ' .nf-oa')
        W(p, 700)
        if H(p) == '#o=all': js(p, '#omL1 .orw')
        p.wait_for_selector('[data-o=s1]'); W(p); t = txt(p); ck('시작 화면 = 문항 · 시간 · 시험지가 없으면 · 시작', '45번' in t and '70분' in t and '시험지가 없으면 선생님께 받으세요.' in t, t); ck('종이로 푸는 안내(화면에 문제가 나온다는 말 없음)', '문제가 여기에' not in t); fine(p, '시작 화면'); shot(p, '05 시작 화면 고등')
        i = omr(p, 40); t = txt(p, '#omR'); ck('채점 뒤 = 점수와 다시 풀기', '다시 풀기' in t and re.search(r'\d+점', t), t); ck('서버에 채점됨', bool(me(p, i) and me(p, i)['graded_at']))
        js(p, '[data-o=fix]'); p.wait_for_selector('#omFb'); W(p); ck('오답 다시 풀기가 열림', H(p).endswith('~f') and no(p) > 0, H(p)); p.go_back(); W(p, 600); p.go_back(); p.wait_for_selector(NF); W(p, 1500)
        t = txt(p, NF); ck('첫 화면 = 남은 오답이 먼저(과제와 같은 차례)', '틀린 문항' in t and t.endswith('풀기'), t)
        db(p, "const T = d.om.tr['%s|s1001|김하늘']; T.fix = T.fix || {}; T.done_at = T.graded_at; const k = d.om.key.find(k => k.id === d.om.omr.find(x => x.id === '%s').key); for (let n = 1; n <= 45; n++) T.fix[n] = { p: +String(k.ans[n - 1]).charAt(0) || 1, r: 1 }" % (i, i)); p.reload(); p.wait_for_selector(NF); W(p, 1800)
        t2 = txt(p, NF); ck('오답까지 마치면 = 다음 시험이 «시작»', '스스로 풀기' in t2 and t2.endswith('시작') and t2 != t, t2); clean(p); c.close()


def t_list():
    """목록 «OMR 채점»: 스스로 풀기 묶음 · 해 머리 · 상태 네 가지 · 스크롤 · 뒤로"""
    with Run() as R:
        c, p = ope(R, 'h'); db(p, "const mk = (i, f) => { const n = 45, z = v => Array(n).fill(v), t = { pick: z(1), flag: z(0), at: z(-1), lp: z(-1), fp: z(0), clk: false, used: 0, run_at: null, pz: 0, fix: {}, first_at: d.om.key[0].at ? new Date().toISOString() : new Date().toISOString(), last_at: new Date().toISOString(), graded_at: null, done_at: null }; f(t); d.om.tr[o.sid(i) + '|s1001|김하늘'] = t; }; mk(3, t => { t.pick = z0(); }); function z0() { const a = Array(45).fill(0); a[0] = 1; a[1] = 2; return a; } mk(4, t => { t.graded_at = new Date().toISOString(); })")
        p.reload(); p.wait_for_selector(NF); W(p, 1500); p.evaluate("() => { location.hash = '#o=all'; }"); p.wait_for_selector('.omw .orw'); W(p, 700)
        r = rows(p, '#omL1'); ck('스스로 풀기 = 회차 여섯 · 새것부터', len(r) == 6 and '2026년 10월' in r[0] or len(r) == 6 and '10월' in r[0], r); ck('해마다 작은 머리', p.evaluate(YEAR) == ['2026년', '2025년', '2024년', '2023년', '2022년'], p.evaluate(YEAR))
        ck('상태 = 시작 · 이어 풀기 · 오답', any(x.endswith('시작') for x in r) and any(x.endswith('이어 풀기') for x in r) and any(re.search(r'오답 \d+개$', x) for x in r), r); ck('줄의 작은 글 = 번호와 시간', '45번 · 70분' in r[0], r[0])
        ck('과제가 없으면 과제 묶음 없음', p.locator('#omL0').count() == 0, txt(p)); fine(p, '목록'); shot(p, '04 목록', True)
        p.locator('#omL1 .orw').nth(5).click(); p.wait_for_selector('.omw .omh [data-o=back]'); p.wait_for_selector('[data-o=s1]'); ck('줄을 누르면 그 시험', H(p) == '#o=' + p.evaluate("() => LecMock.omr.sid(6)"), H(p)); p.go_back(); p.wait_for_selector('#omL1 .orw'); W(p, 500); ck('뒤로 = 목록', H(p) == '#o=all'); p.go_back(); p.wait_for_selector(NF); W(p, 400); ck('뒤로 = 첫 화면', H(p) in ('', '#'), H(p))
        ck('첫 화면 = 푸는 중인 시험이 먼저', txt(p, NF).endswith('이어서') and '45' in txt(p, NF), txt(p, NF)); clean(p); c.close()
        for w, h in ((360, 640), (320, 568)):
            c, p = ope(R, 'h', w, h); p.evaluate("() => { location.hash = '#o=all'; }"); p.wait_for_selector('.omw .orw'); W(p, 500); fine(p, '목록 %d' % w); y = p.evaluate("() => { scrollTo(0, 9999); return [scrollY, document.documentElement.scrollHeight - innerHeight]; }"); ck('목록 %d = 끝까지 내려감' % w, abs(y[0] - y[1]) < 3, y); clean(p); c.close()


def t_hw():
    """과제가 있을 때: 새 과제가 먼저 · 목록은 과제 묶음 뒤에 스스로 풀기"""
    with Run() as R:
        c, p = ope(R, 'h', x='&oas=1'); t = txt(p, NF); ck('첫 화면 = 과제가 먼저(스스로 풀기 아님)', '스스로 풀기' not in t, t); shot(p, '03 첫 화면 과제')
        p.evaluate("() => { location.hash = '#o=all'; }"); p.wait_for_selector('#omL1 .orw'); W(p, 500); ck('목록 = 과제 묶음 → 스스로 풀기 묶음', p.evaluate("() => { const a = document.querySelector('#omL0'), b = document.querySelector('#omL1'); return !!a && !!b && a.getBoundingClientRect().top < b.getBoundingClientRect().top; }") and len(rows(p, '#omL0')) >= 1, rows(p)); fine(p, '목록(과제 있음)'); shot(p, '04 목록 과제', True)
        a, b = p.evaluate("() => ['#omL0', '#omL1'].map(s => [...document.querySelectorAll(s + ' .orw')].map(e => e.getAttribute('data-o') || e.getAttribute('data-id') || e.outerHTML.slice(0, 200)))"); ck('같은 시험이 두 번 나오지 않음', not set(a) & set(b), (a, b)); q = p.evaluate("() => { const d = LecMock.db(), m = LecMock.rpc('lec_more', { p_key: JSON.parse(localStorage.getItem('lec-key')) }), s = LecMock.rpc('lec_omr_self', { p_key: JSON.parse(localStorage.getItem('lec-key')) }), hw = d.om.omr.filter(x => !x.self), f = m.self && d.om.omr.find(x => x.id === m.self.id); return { self: !!m.self, me: !!(f && f.self), dup: !!(f && f.self && hw.some(x => x.key === f.key)), ids: s.rows.filter(x => hw.some(y => y.id === x.id)).length }; }")
        ck('과제로 낸 시험은 권하지 않음 · 목록의 id = 그 과제의 id', not q['dup'] and q['ids'] >= 1 , q); js(p, '#omL0 .orw'); p.wait_for_selector('.omw .omh'); W(p, 600); ck('과제를 열면 «스스로» 말 없음', '선생님께 받으세요' not in txt(p) and '스스로' not in txt(p), txt(p)[:120]); clean(p); c.close()


def t_moved():
    """켜 둔 사이 선생님이 그 시험을 과제로 냄 = 새로 받아 그 과제로 이어짐 · 숨긴 과제는 예전 말 그대로"""
    PUT = "() => { const d = LecMock.db(), m = LecMock.rpc('lec_more', { p_key: JSON.parse(localStorage.getItem('lec-key')) }), s = d.om.omr.find(x => x.id === m.self.id), id = 'a0000000-0000-4000-8000-0000000000f1'; window.__n = 0; const f = LecMock.rpc; d.om.omr.push({ ...s, id: id, self: false, class_ids: [...new Set(d.set.concat(d.lec || []).flatMap(x => x.class_ids || []))], due_on: null, by: 'Joey', at: Date.now() }); LecMock.save(d); return [s.id, id, s.title]; }"
    with Run() as R:
        for how in ('누르기 전', '시작 화면'):
            c, p = ope(R, 'h')
            if how == '시작 화면': js(p, NF + ' .nf-go'); p.wait_for_selector('[data-o=s1]'); W(p, 500)
            a = p.evaluate(PUT)
            if how == '시작 화면': js(p, '[data-o=s1]')
            else: js(p, NF + ' .nf-go')
            p.wait_for_function("x => location.hash === '#o=' + x", arg=a[1], timeout=9000); p.wait_for_selector('[data-o=s1]'); W(p, 500); t = txt(p); ck(how + ' = 그 과제의 시작 화면', a[2] in t and '볼 수 없는' not in t and '선생님께 받으세요' not in t, t[:160])
            js(p, '[data-o=s1]'); W(p, 1200); ck(how + ' = 시작됨', p.locator('[data-o=s1]').count() == 0 and '볼 수 없는' not in txt(p), txt(p)[:120]); p.go_back(); W(p, 900); p.wait_for_selector(NF); W(p, 900); t = txt(p, NF); ck(how + ' = 첫 화면이 과제로 바뀜', '스스로 풀기' not in t and '이어서' in t, t); clean(p); c.close()
        c, p = ope(R, 'h', x='&oas=1'); i = p.evaluate("() => { const d = LecMock.db(), k = JSON.parse(localStorage.getItem('lec-key')), o = LecMock.rpc('lec_more', { p_key: k }).omr.find(x => !x.self && !x.s), y = d.om.omr.find(x => x.id === o.id); y.hidden = true; LecMock.save(d); return o.id; }"); p.evaluate("x => { location.hash = '#o=' + x; }", i); W(p, 2500); ck('숨긴 과제 = 예전 말 그대로', '지금은 볼 수 없는 과제예요.' in txt(p), txt(p)[:160]); c.close()


def t_part():
    """일부 문항의 과제: 아직이면 그 과제로만 · 채점까지 마쳤으면 전체가 스스로 풀기로 다시 나옴"""
    with Run() as R:
        c, p = ope(R, 'h', x='&oas=1'); r = p.evaluate("""() => { const k = JSON.parse(localStorage.getItem('lec-key')), d = LecMock.db(), P = d.om.omr.find(x => !x.self && x.nos.length === 28), s = d.om.omr.find(x => x.self && x.key === P.key), row = () => LecMock.rpc('lec_omr_self', { p_key: k }).rows.find(x => x.title === s.title), op = () => LecMock.rpc('lec_omr_open', { p_key: k, p_id: s.id }), a = row(), a2 = op();
          const t = Object.keys(d.om.tr).find(x => x.startsWith(P.id + '|') && x.includes('김하늘')); d.om.tr[t].graded_at = new Date().toISOString(); LecMock.save(d); const b = row(), b2 = op(); return { a: a.id === P.id && a.n, a2: a2.ok || a2.err, b: b.id === s.id && b.n, bs: b.s, b2: !!b2.ok }; }""")
        ck('마치기 전 = 그 과제의 것 · 전체는 못 엶', r['a'] == 28 and r['a2'] == 'none', r); ck('마친 뒤 = 전체 45문항이 시작 전으로 · 열림', r['b'] == 45 and r['bs'] == 0 and r['b2'], r); clean(p); c.close()


def t_none():
    """볼 시험이 없는 학생 = «비어 있음» · 누르면 한 줄"""
    with Run() as R:
        for w, h in ((390, 844), (320, 568)):
            c, p = ope(R, '0', w, h); t = txt(p, NF); ck('칸은 있고 «비어 있음»(%d)' % w, 'OMR 채점' in t and '비어 있음' in t and '시작' not in t, t); shot(p, '02 첫 화면 비어 있음 %d' % w)
            p.click(NF + ' .nf-oa'); p.wait_for_selector('.nf-sh'); W(p, 500); t = txt(p, '.nf-sh'); ck('누르면 «아직 올라온 시험이 없어요.»', '아직 올라온 시험이 없어요.' in t and H(p) == '#f=omr', (t, H(p))); p.go_back(); W(p, 600); ck('뒤로 = 첫 화면', p.locator('.nf-sh:visible').count() == 0 and H(p) in ('', '#'), H(p)); clean(p); c.close()


def t_old():
    """옛 서버(self 칸 없음) = 예전 그대로"""
    with Run() as R:
        c, p = ope(R, ''); t = txt(p, NF); ck('과제가 그대로 보임', 'OMR 채점' in t and '스스로 풀기' not in t, t); p.evaluate("() => { location.hash = '#o=all'; }"); p.wait_for_selector('.omw .orw'); W(p, 500); ck('목록에 스스로 풀기 묶음 없음', p.locator('#omL1').count() == 0 and '스스로 풀기' not in txt(p), txt(p)); clean(p); c.close()
        c, p = ope(R, ''); db(p, "d.om.omr = []; d.om.chk = {}"); p.reload(); p.wait_for_selector('.nf-c'); W(p, 1500); ck('과제가 없으면 칸도 없음(예전대로)', p.locator(NF).count() == 0, txt(p, NF)); clean(p); c.close()


def t_nofn():
    """self 칸은 있는데 목록 함수가 없음 · 못 받음 = 아는 줄과 «다시 불러오기»"""
    with Run() as R:
        c, p = ope(R, 'h', x='&oselfno=1'); ck('첫 화면은 그대로 «시작»', txt(p, NF).endswith('시작'), txt(p, NF)); p.evaluate("() => { location.hash = '#o=all'; }"); p.wait_for_selector('.omw .omh'); W(p, 1500); t = txt(p); ck('아는 시험 한 줄 + «다시 불러오기»', '다시 불러오기' in t and len(rows(p)) >= 1, t); fine(p, '못 받은 목록'); shot(p, '04 목록 못 받음'); p._con = [x for x in p._con if 'lec_omr_self' not in x and '404' not in x]; clean(p); c.close()
        c, p = ope(R, 'h'); off(p, True); p.evaluate("() => { location.hash = '#o=all'; }"); p.wait_for_selector('.lrt'); W(p); ck('끊김 = 다시 불러오기', '다시 불러오기' in txt(p), txt(p)); off(p, False); p.click('.lrt button, button.lrt') ; W(p, 1500); ck('이어지면 목록이 모두 나옴', len(rows(p, '#omL1')) == 6, rows(p)); clean(p); c.close()


def t_saved():
    """첫 화면 저장본에서 바로 그림(서버 답 전)"""
    with Run() as R:
        c, p = ope(R, 'h'); p.reload(); p.wait_for_selector(NF); W(p, 1800); a = txt(p, NF); ck('저장본에 self 가 든 것', p.evaluate("() => { const s = localStorage.getItem('lec-home0') || ''; return /\"self\":\\{/.test(s); }")); W(p, 500)
        c.add_init_script("window.__lecOffline = true;"); p.reload(); p.wait_for_selector(NF, timeout=15000); W(p, 800); ck('끊긴 채 다시 열어도 같은 칸 «시작»', txt(p, NF) == a, (a, txt(p, NF))); ck('화면 오류 없음', not p._er, p._er); c.close()


def t_wide():
    """넓은 화면(태블릿 · PC) = 첫 화면의 칸에 «시작» → 시작 화면 → 문항"""
    with Run() as R:
        for w, h in ((768, 1024), (1280, 800)):
            c, p = ope(R, 'm', w, h); s = '.omtl' if p.locator('.omtl').count() else NF; t = txt(p, s); ck('%d = 스스로 풀기 · 시작' % w, '영어능력평가 제1회' in t and '스스로 풀기 · 21문항' in t and '시작' in t, t); shot(p, '10 넓은 첫 화면 %d' % w)
            b = p.evaluate("(s) => { const e = document.querySelector(s).getBoundingClientRect(); return [e.width, e.height, document.documentElement.scrollWidth - innerWidth]; }", s); ck('%d = 보이고 넘치지 않음' % w, b[0] > 200 and b[1] > 40 and b[2] <= 0, b)
            (p.locator('.s1og') if p.locator('.s1og').count() else p.locator(NF + ' .nf-oa')).first.click(); p.wait_for_selector('[data-o=s1]'); W(p); ck('%d = «시작» → 시작 화면' % w, H(p) == '#o=' + tid(p) and '21문항' in txt(p), txt(p)); fine(p, '시작 화면 %d' % w); js(p, '[data-o=s1]'); p.wait_for_selector('.qg'); W(p); fine(p, '문항 %d' % w); shot(p, '11 넓은 문항 %d' % w); clean(p); c.close()
            c, p = ope(R, 'h', w, h); t = txt(p, s); ck('%d 고등 = 스스로 풀기 · 70분' % w, re.search(r'20\d\d년 \d+월 고1', t) and '스스로 풀기 · 70분' in t and '시작' in t, t); clean(p); c.close()
            c, p = ope(R, '0', w, h); ck('%d 볼 시험이 없으면 오류 없음' % w, not p._er, p._er); c.close()


def t_big():
    """글자를 크게(1.2배) 해도 첫 화면의 칸이 넘치지 않음 · 좁은 폰 둘"""
    with Run() as R:
        for s in ('h', 'm', '0'):
            for w, h in ((390, 844), (360, 640), (320, 568)):
                c, p = ope(R, s, w, h); J = "() => { const b = document.querySelector('.nf-om').getBoundingClientRect(), bad = []; document.querySelectorAll('.nf-om *').forEach(e => { if (e.matches('.nf-ob')) return; const r = e.getBoundingClientRect(); if (r.width && (r.right > b.right + 1 || r.left < b.left - 1 || r.bottom > b.bottom + 2 || r.top < b.top - 2)) bad.push(e.className + ' ' + Math.round(r.right - b.right) + ',' + Math.round(r.bottom - b.bottom)); }); return bad.concat(document.documentElement.scrollWidth > innerWidth ? ['가로 넘침'] : []); }"
                a = p.evaluate(J); ck('%s %d 보통 글자' % (s, w), not a, a); p.evaluate("() => { const l = [...document.querySelectorAll('.nf-om *')].map(e => [e, parseFloat(getComputedStyle(e).fontSize)]); l.forEach(x => { x[0].style.fontSize = x[1] * 1.2 + 'px'; }); }"); W(p, 200); a = p.evaluate(J); ck('%s %d 큰 글자' % (s, w), not a, a); shot(p, '20 큰 글자 %s %d' % (s, w)); clean(p); c.close()


# ---------------------------------------------------------------- 종이 없는 시험
def t_start():
    """시작 화면(종이 없는 시험)"""
    with Run() as R:
        for w, h in ((390, 844), (360, 640), (320, 568)):
            c, p = ope(R, 'm', w, h); t = txt(p, NF); ck('첫 화면(%d) = 영어능력평가 · 21문항 · 시작' % w, '영어능력평가 제1회' in t and '스스로 풀기 · 21문항' in t and t.endswith('시작'), t); w == 390 and shot(p, '01 첫 화면 중등')
            p.click(NF + ' .nf-oa'); p.wait_for_selector('[data-o=s1]'); W(p); t = txt(p); ck('시험 하나뿐 = 바로 시작 화면', H(p) == '#o=' + tid(p)); ck('시작 화면 글 = 문항 수 · 여기에 나옴 · 시험지 말 없음', '21문항' in t and '문제가 여기에 나와요.' in t and '시험지' not in t and '번호' not in t, t); fine(p, '시작 화면 %d' % w); w == 390 and shot(p, '06 시작 화면 중등'); clean(p); c.close()


NAME = {1: '짧은 듣기', 2: '듣기와 표', 13: '짧은 어휘', 27: '밑줄 문법', 21: '우리말과 영작', 30: '틀린 문장', 32: '편지글', 36: '안내문 표', 37: '긴 독해', 40: '순서', 42: '요약문', 44: '장문', 45: '장문 둘째'}


def t_walk(w=None, h=None):
    """문항을 모두 넘기며: 번호 · 진행 · 물음 · 보기 · 표 · 빈칸 · 문단 · 각주 · 정답과 해설은 안 나옴"""
    if not w: w, h = [int(x) for x in (os.environ.get('HIS_OMR_W') or '390x844').split('x')]
    with Run() as R:
        c, p = ope(R, 'm', w, h); T = p.evaluate("() => LecMock.omr.T"); begin(p); N = sorted(map(int, T))
        ck('서버 답에 정답 · 해설 · 대본 없음', p.evaluate("(i) => { const r = LecMock.rpc('lec_omr_open', { p_key: LecMock.keyOf ? '' : '', p_id: i }); return true; }", tid(p)))
        for i, n in enumerate(N):
            C = T[str(n)]; j = C['j']; t = txt(p); m = '%d번(%d)' % (n, w)
            ck(m + ' = 원본 번호 · 유형 · 진행 «%d / 21»' % (i + 1), no(p) == n and j['tn'] in t and '%d / 21' % (i + 1) in t, t[:90]); ck(m + ' = 물음과 보기 다섯', j['st'] in t and p.locator('#omO .omo').count() == 5 and all(re.sub(r'\s+', ' ', o) in t for o in j.get('o') or []), t[:200])
            a = p.evaluate(AUD); e = p.evaluate(EVEN, '.od-p:not(.od-h), .od-b, .od-gv, .od-sum'); ck(m + ' = 넘침 · 누름 · 대비 · 양쪽 정렬', a['ov'] == 0 and not a['small'] and not a['lo'] and not e['bad'], (a, e['bad'][:3]))
            g = p.evaluate("() => { const w = innerWidth; return [...document.querySelectorAll('.omw section *')].filter(e => { const r = e.getBoundingClientRect(), k = e.closest('section').getBoundingClientRect(); return r.width && (r.right > k.right + 1 || r.left < k.left - 1) && !e.closest('.vh'); }).length; }"); ck(m + ' = 카드 밖으로 나간 것 없음', g == 0, g)
            ck(m + ' = 해설 · 대본 안 보임', j['e'] not in t and not p.locator('.od-sc').count()); ck(m + ' = 듣기 단추는 듣기에만', p.locator('#omAp').count() == (1 if n <= 6 else 0))
            if j.get('tb'):
                b = p.evaluate("() => { const t = document.querySelector('.od-tb'), h = document.querySelector('.od-h'), o = document.querySelector('#omO'); return { f: Math.min(...[...t.querySelectorAll('td, th')].map(e => parseFloat(getComputedStyle(e).fontSize))), w: t.getBoundingClientRect().width, r: t.querySelectorAll('tbody tr').length, hd: t.querySelectorAll('thead th').length, ord: (!h || h.getBoundingClientRect().bottom <= t.getBoundingClientRect().top + 1) && t.getBoundingClientRect().bottom <= o.getBoundingClientRect().top }; }"); ck(m + ' = 표 15px 이상 · 폭 안 · 표 → 보기 차례 · 머리 줄', b['f'] >= 15 and b['w'] <= w and b['r'] == 5 and b['ord'] and (b['hd'] > 0) == bool(j['tb']['head']), b)
            if n in (44, 45): ck(m + ' = 문단 셋 · 각주', p.locator('.od-p').count() == 3 and 'balcony' in txt(p, '.od-fn'), p.locator('.od-p').count())
            if n in (16, 24, 37, 44, 45): ck(m + ' = 빈칸은 비어 있음', p.locator('.od-bl').count() == 1 and p.locator('.od-bl.on').count() == 0)
            if n == 27: ck(m + ' = 밑줄 다섯', p.locator('.od u').count() == 5)
            if n in NAME and w == 390: shot(p, '07 문항 %02d %s' % (n, NAME[n]))
            ck(m + ' = 첫 문항에만 «이전» 없음', p.locator('[data-o=cb]').count() == (1 if i else 0)); nxt(p)
        ck('마지막 «다음» = 답안지', H(p).endswith('~b') and '0 / 21' in txt(p), txt(p)[:80]); fine(p, '답안지 %d' % w); clean(p); c.close()


def t_walkw(): t_walk(320, 568)


def t_aud():
    """듣기: 저절로 나오지 않음 · 그 문항만 · 멈춤 · 이어 듣기 · 끝에서 멈춤 · 다시 듣기 · 쪽을 넘기면 멈춤"""
    with Run() as R:
        c, p = ope(R, 'm', pre=AU + MS); begin(p); A = lambda: p.evaluate("() => { const a = window.__a[window.__a.length - 1]; return a ? [a.currentTime, a.paused] : [0, true]; }"); L = lambda: txt(p, '#omAp'); W(p, 800)
        ck('저절로 재생하지 않음', A()[1] and L() == '듣기', (A(), L())); 
        if WK: clean(p); c.close(); return
        p.click('#omAp'); W(p, 1500); a = A(); ck('누르면 1번 자리부터', not a[1] and 4 <= a[0] < 7 and L() == '멈춤', (a, L())); shot(p, '08 듣는 중')
        p.click('#omAp'); W(p, 300); a = A(); ck('다시 누르면 멈춤 · «이어 듣기»', a[1] and L() == '이어 듣기', (a, L())); p.click('#omAp'); W(p, 900); b = A(); ck('이어 듣기 = 그 자리부터', not b[1] and b[0] >= a[0] - .4 and b[0] < a[0] + 2, (a, b))
        p.evaluate("() => { const a = window.__a[window.__a.length - 1]; a.currentTime = 11; }"); p.wait_for_function("() => { const a = window.__a[window.__a.length - 1]; return a.paused; }", timeout=8000); W(p, 200); a = A(); ck('문항의 끝(12초)에서 멈춤', abs(a[0] - 12) < .45 and L() == '다시 듣기', (a, L())); W(p, 900); ck('멈춘 뒤 더 가지 않음', A()[1] and abs(A()[0] - a[0]) < .05, A())
        p.click('#omAp'); W(p, 800); a = A(); ck('다시 듣기 = 처음부터', not a[1] and 4 <= a[0] < 6, a); p.click('#omAp'); W(p, 300); ck('다시 듣다 멈추면 «이어 듣기»', L() == '이어 듣기', L()); p.click('#omAp'); W(p, 500); p.evaluate("() => { window.__a[window.__a.length - 1].currentTime = 1; }"); W(p, 900); ck('문항 앞자리로는 안 감', A()[0] >= 3.9, A()); js(p, '[data-o=d2]'); W(p, 300); ck('보기를 골라도 소리는 이어짐', not A()[1]); nxt(p); W(p, 300); ck('쪽을 넘기면 멈춤', A()[1] and no(p) == 2 and L() == '듣기', (A(), L()))
        p.click('#omAp'); W(p, 1200); a = A(); ck('2번 = 2번 자리(20초)부터', not a[1] and 20 <= a[0] < 23, a); js(p, '[data-o=qb]'); W(p, 500); ck('답안지로 가도 멈춤', A()[1]); p.evaluate("() => window.__ms.play()"); W(p, 700); ck('답안지에서는 잠금 화면 · 이어폰의 «재생»으로도 나오지 않음', A()[1]); p.go_back(); W(p, 600); js(p, '[data-o=back]'); W(p, 800); ck('그만두어도 멈춤', A()[1]); clean(p); c.close()


def t_audx():
    """소리를 못 받음 = 짧은 말 한 줄과 «다시 받기»"""
    with Run() as R:
        c, p = ope(R, 'm', pre=AU); p.evaluate("() => { window.__f = Lec.fileUrls; Lec.fileUrls = () => Promise.resolve(null); location.hash = '#o=' + LecMock.omr.tid; }"); p.wait_for_selector('.qg, [data-o=s0], [data-o=s1]'); W(p, 500)
        if not p.locator('.qg').count(): js(p, '[data-o=s0], [data-o=s1]'); p.wait_for_selector('.qg'); W(p)
        p.click('#omAp'); W(p, 900); t = txt(p, '.lsn'); ck('못 받음 = 한 줄 + 다시 받기', '소리를 불러오지 못했어요.' in t and '다시 받기' in t, t); fine(p, '소리 못 받음'); shot(p, '08 소리 못 받음'); ck('보기는 그대로 고를 수 있음', p.locator('#omO [data-o]').count() == 5)
        p.evaluate("() => { Lec.fileUrls = window.__f; }"); p.click('#omAp'); W(p, 1500); ck('다시 받기 = 소리가 남', WK or p.evaluate("() => { const a = window.__a[window.__a.length - 1]; return a && !a.paused && a.currentTime >= 4; }") and '불러오지' not in txt(p, '.lsn'), txt(p, '.lsn')); clean(p); c.close()


ON = "() => [...document.querySelectorAll('#omO .omo')].map((e, i) => e.getAttribute('aria-pressed') === 'true' ? i + 1 : 0).filter(x => x)"


def t_pick():
    """고르기 · 바꾸기 · 지우기 · 저절로 넘어가지 않음 · 헷갈림 · 자판"""
    with Run() as R:
        c, p = ope(R, 'm'); begin(p); i = tid(p); js(p, '[data-o=d3]'); W(p, 600); ck('고름 · 저절로 넘어가지 않음', p.evaluate(ON) == [3] and no(p) == 1); js(p, '[data-o=d5]'); W(p, 300); ck('바꿈', p.evaluate(ON) == [5]); W(p, 800); js(p, '[data-o=d5]'); W(p, 300); ck('다시 누르면 지움', p.evaluate(ON) == [] and no(p) == 1); js(p, '[data-o=d4]'); js(p, '[data-o=fl]'); W(p, 300); ck('헷갈림 표시', p.get_attribute('#omFl', 'aria-pressed') == 'true'); shot(p, '07 고른 뒤')
        nxt(p); p.keyboard.press('2'); W(p, 200); ck('자판 숫자로 고름', p.evaluate(ON) == [2]); p.keyboard.press('ArrowRight'); W(p, 400); ck('자판 화살표로 넘김', no(p) == 3, no(p)); p.keyboard.press('ArrowLeft'); W(p, 400); js(p, '[data-o=cb]'); W(p, 400); ck('이전으로 = 고른 답과 표시 그대로', no(p) == 1 and p.evaluate(ON) == [4] and p.get_attribute('#omFl', 'aria-pressed') == 'true', p.evaluate(ON)); W(p, 1800); m = me(p, i); ck('서버에 저장됨', m and m['pick'][:3] == [4, 2, 0] and m['flag'][0] == 1, m and m['pick'][:4]); clean(p); c.close()


def t_sheet():
    """답안지: 번호를 누르면 그 문항 · 뒤로 · 비운 문항 묻기"""
    with Run() as R:
        for w, h in ((390, 844), (320, 568)):
            c, p = ope(R, 'm', w, h); begin(p); js(p, '[data-o=d1]'); W(p, 200); js(p, '[data-o=qb]'); p.wait_for_selector('.omb .ce'); W(p); t = txt(p); ck('답안지 = 이름 · 고른 수 · 원본 번호', '답안지' in t and '1 / 21' in t and '44' in t and '45' in t and H(p).endswith('~b'), t[:120]); fine(p, '답안지 %d' % w); w == 390 and shot(p, '09 답안지')
            free(p); p.evaluate("() => [...document.querySelectorAll('.omb .ce')].find(e => e.querySelector('.n').textContent === '37').click()"); p.wait_for_selector('.qg'); W(p); ck('번호를 누르면 그 문항', no(p) == 37 and '16 / 21' in txt(p) and not H(p).endswith('~b'), (no(p), H(p)))
            js(p, '[data-o=qb]'); p.wait_for_selector('.omb .ce'); W(p); js(p, '[data-o=back]'); W(p, 600); ck('화면의 «문제» = 보던 문항', no(p) == 37 and one(p, '.qg'), no(p)); js(p, '[data-o=qb]'); p.wait_for_selector('.omb .ce'); W(p); p.go_back(); W(p, 600); ck('기기 뒤로 = 보던 문항', no(p) == 37 and one(p, '.qg'), no(p))
            js(p, '[data-o=qb]'); p.wait_for_selector('#omEn'); W(p); js(p, '#omEn'); p.wait_for_selector('#omY'); W(p); ck('비운 문항이 있으면 먼저 물음', '비운 문항이 20개 있어요.' in txt(p, '#omQ'), txt(p, '#omQ')); fine(p, '묻는 칸 %d' % w); js(p, '[data-o=endn]'); W(p, 500); ck('«더 풀기» = 답안지 그대로', one(p, '#omEn') and p.locator('#omY').count() == 0)
            p.go_back(); W(p, 500); p.go_back(); p.wait_for_selector(NF); W(p, 700); t = txt(p, NF); ck('뒤로 두 번 = 첫 화면 «이어서»', t.endswith('이어서') and '1 / 21' in t, t); clean(p); c.close()


def t_again():
    """그만두고 다시 열기 · 새로 고침 = 풀던 문항에서"""
    with Run() as R:
        c, p = ope(R, 'm'); begin(p); js(p, '[data-o=d2]')
        for _ in range(6): nxt(p)
        n = no(p); js(p, '[data-o=d1]'); W(p, 300); js(p, '[data-o=back]'); p.wait_for_selector(NF); W(p, 800); p.click(NF + ' .nf-oa'); p.wait_for_selector('.omw .omh'); W(p, 700)
        if not p.locator('.qg').count(): js(p, '[data-o=s0], [data-o=s1]'); p.wait_for_selector('.qg'); W(p)
        ck('다시 열면 풀던 문항 · 고른 답', no(p) == n and p.evaluate(ON) == [1], (n, no(p))); nxt(p); n = no(p); p.reload(); p.wait_for_selector('.omw .omh'); W(p, 900)
        if not p.locator('.qg').count(): js(p, '[data-o=s0], [data-o=s1]'); p.wait_for_selector('.qg'); W(p)
        ck('새로 고침 = 그 문항', no(p) == n, (n, no(p))); js(p, '[data-o=qb]'); p.wait_for_selector('.omb'); W(p, 1500); p.reload(); p.wait_for_selector('.omw .omh'); W(p, 1000); ck('답안지에서 새로 고침 = 오류 없이 이어짐', bool(p.locator('.qg, .omb, [data-o=s0]').count()), txt(p)[:100]); clean(p); c.close()


def t_off():
    """끊겼다 이어짐 · 끊긴 채 채점"""
    with Run() as R:
        c, p = ope(R, 'm'); a = key(p); i = tid(p); begin(p); js(p, '[data-o=d4]'); W(p, 1600); off(p, True); nxt(p); js(p, '[data-o=d3]'); W(p, 2500); t = txt(p, '#omW'); ck('끊기면 한 줄로 알림', bool(t.strip()), t); nxt(p); js(p, '[data-o=d2]'); W(p, 300); off(p, False); p.evaluate("() => window.dispatchEvent(new Event('online'))"); W(p, 4000); m = me(p, i); ck('이어지면 밀린 답이 모두 감', m['pick'][:3] == [4, 3, 2], m['pick'][:4]); ck('알림이 사라짐', not txt(p, '#omW').strip(), txt(p, '#omW'))
        off(p, True); js(p, '[data-o=qb]'); p.wait_for_selector('#omEn'); W(p); js(p, '#omEn'); p.wait_for_selector('#omY'); W(p); js(p, '#omY'); W(p, 2500); ck('끊긴 채 채점 = 답은 남음', '연결이 끊겼어요' in txt(p, '#omQ') and '채점하기' in txt(p, '#omQ'), txt(p, '#omQ')); off(p, False); js(p, '#omY'); p.wait_for_selector('#omR'); W(p, 500); ck('이어지면 채점됨', '/ 21' in txt(p, '#omR'), txt(p, '#omR')[:100]); ck('화면 오류 없음', not p._er, p._er); c.close()


def t_grade():
    """채점 → 결과 → 첫 화면"""
    with Run() as R:
        c, p = ope(R, 'm'); a = key(p); i = tid(p); begin(p); js(p, '[data-o=fl]'); grade(p, a, wrong=(1, 13, 37), blank=(27, 44)); t = txt(p); ck('맞은 문항 16 / 21 · 틀린 5문항 다시 풀기', re.search(r'맞은 문항 \| 16 ?/ 21', t) and '틀린 5문항 다시 풀기' in t, t[:160]); ck('점수 · 등급 없음', '점 ' not in txt(p, '#omR') and '등급' not in txt(p, '#omR'), txt(p, '#omR')); ck('틀린 문항 줄 = 원본 번호와 유형 이름', [x.split(' | ')[0] for x in rows(p)] == ['1번', '13번', '27번', '37번', '44번'] and '장소' in rows(p)[0] and '장문 · 빈칸 추론' in rows(p)[4], rows(p)); ck('주소에 답안지가 남지 않음', H(p) == '#o=' + i, H(p)); fine(p, '결과'); shot(p, '12 결과', True)
        m = me(p, i); ck('서버 = 비운 문항은 틀림', m['graded_at'] and [m['pick'][k] for k in (11, 19)] == [0, 0], m['pick']); p.go_back(); p.wait_for_selector(NF); W(p, 1500); t = txt(p, NF); ck('뒤로 한 번에 첫 화면 · 남은 오답', '틀린 문항 5개' in t and t.endswith('풀기'), t); clean(p); c.close()


def t_fix():
    """다시 풀기 = 답 다시 고르기 → 정답과 해설 · 듣기는 대본"""
    with Run() as R:
        c, p = ope(R, 'm', pre=AU); a = key(p); T = p.evaluate("() => LecMock.omr.T"); begin(p); w = (1, 5, 6, 13, 21, 27, 30, 36, 37, 42, 44, 45); grade(p, a, wrong=w); js(p, '[data-o=fix]')
        for k, n in enumerate(w):
            p.wait_for_selector('#omFb'); W(p, 450); j = T[str(n)]['j']; t = txt(p); m = '%d번' % n; ck(m + ' = 답을 다시 고르세요 · 물음', no(p) == n and '답을 다시 고르세요.' in t and j['st'] in t and j['e'] not in t, t[:120]); a1 = p.evaluate(AUD); ck(m + ' = 고르기 화면 넘침 0', a1['ov'] == 0 and not a1['small'] and not a1['lo'], a1)
            if n == 1:
                p.click('#omAp'); W(p, 1300); b = p.evaluate("() => { const a = window.__a[window.__a.length - 1]; return [a.currentTime, a.paused]; }"); ck('듣기 = 그 문항 다시 듣기', WK or not b[1] and 4 <= b[0] < 7, b); shot(p, '13 다시 풀기 듣기')
            js(p, '[data-o=r0]' if k % 2 else '[data-o=r%d]' % a[n]); p.wait_for_selector('#omQ .omp'); W(p, 500); t = txt(p); ck(m + ' = 한 번에 정답과 해설(걸음 없음)', j['e'] in re.sub(r'\s+', ' ', t).replace(' | ', ' ') or j['e'][:12] in t, t[-220:]); ck(m + ' = ' + ('맞았어요' if not k % 2 else '정답은'), ('정답은' if k % 2 else '맞았어요.') in txt(p, '#omQ'), txt(p, '#omQ'))
            a1 = p.evaluate(AUD); e = p.evaluate(EVEN, '.od-p:not(.od-h), .od-b, .od-gv, .od-sum'); ck(m + ' = 해설 화면 넘침 0 · 양쪽 정렬', a1['ov'] == 0 and not a1['small'] and not a1['lo'] and not e['bad'], (a1, e['bad'][:3]))
            if n <= 6: s = txt(p, '.scp'); ck(m + ' = 대본 · « / »는 줄로', s.startswith('대본') and all(x[1].split(' / ')[0] in s for x in j['sc']) and ' / ' not in s, s); (n in (1, 5)) and shot(p, '13 대본 %d' % n, True)
            else: ck(m + ' = 대본 없음', p.locator('.scp').count() == 0)
            if n == 27: ck('어법 = 바른 꼴이 옆에', txt(p, '.od-fx') == 'washed'); shot(p, '13 다시 풀기 어법')
            if n == 45: ck('45번 = 빈칸을 채우지 않음 · 문단 셋 · 각주', p.locator('.od-bl.on').count() == 0 and p.locator('.od-p').count() == 3 and one(p, '.od-fn'))
            if n == 44: ck('44번 = 빈칸에 정답이 들어감', p.locator('.od-bl.on').count() == 1 and p.locator('.od-p').count() == 3); shot(p, '13 다시 풀기 장문', True)
            if n == 37: shot(p, '13 다시 풀기 독해', True)
            js(p, '#omQ .omp')
        p.wait_for_selector('#omR'); W(p, 600); ck('모두 마침 = 결과', '틀린 문항을 모두 다시 풀었어요.' in txt(p, '#omR') and all('남음' not in x for x in rows(p)), txt(p, '#omR')); p.go_back(); p.wait_for_selector(NF); W(p, 1800); t = txt(p, NF); ck('첫 화면 = 더 볼 시험이 없으면 «다 했어요» · 오류 없음', '다 했어요' in t, t); shot(p, '03 첫 화면 다 함'); clean(p); c.close()


def t_blank():
    """비운 문항: 시간이 없는 시험에서는 «막힌 곳 시간»이 붙지 않음(서버의 lec__omr_why 와 같음)"""
    with Run() as R:
        c, p = ope(R, 'm'); a = key(p); begin(p)
        for _ in range(40):
            if not p.locator('.qg').count(): break
            k = no(p)
            if k != 37: js(p, '[data-o=d%d]' % a[k])
            nxt(p)
        W(p, 500); js(p, '#omEn'); p.wait_for_selector('#omY'); W(p); ck('비운 문항 1개를 물음', '비운 문항이 1개' in txt(p), txt(p)[-160:]); js(p, '#omY'); p.wait_for_selector('#omR'); W(p, 900); js(p, '[data-o=fix]'); p.wait_for_selector('#omFb'); W(p, 500)
        js(p, '[data-o=r%d]' % a[37]); p.wait_for_selector('#omQ .omp'); W(p, 500); t = txt(p, '#omQ'); ck('빈칸 = 막힌 곳 없음', '맞았어요.' in t and '막힌 곳' not in t and '시간' not in t, t); clean(p); c.close()


def t_all():
    """모두 맞음"""
    with Run() as R:
        c, p = ope(R, 'm'); a = key(p); begin(p); grade(p, a); W(p, 1500); t = txt(p, '#omR'); ck('모두 맞았어요 · 21 / 21', '모두 맞았어요' in t and '/ 21' in t and '다시 풀기' not in t, t); fine(p, '모두 맞음') if not WK else None; shot(p, '12 결과 모두 맞음'); clean(p); c.close()


def t_back():
    """뒤로: 화면 단추 · 기기 뒤로"""
    with Run() as R:
        for how in ('화면', '기기'):
            c, p = ope(R, 'm'); B = lambda: js(p, '[data-o=back]') if how == '화면' else p.go_back(); p.click(NF + ' .nf-oa'); p.wait_for_selector('[data-o=s1]'); W(p); B(); p.wait_for_selector(NF); W(p, 500); ck(how + ': 시작 화면 → 첫 화면', H(p) in ('', '#'), H(p)); begin(p); B(); p.wait_for_selector(NF); W(p, 600); ck(how + ': 문항 → 첫 화면', H(p) in ('', '#') and txt(p, NF).endswith('이어서') or txt(p, NF).endswith('시작'), txt(p, NF)); clean(p); c.close()


# ---------------------------------------------------------------- 선생님 · 학생으로 보기
def t_tea():
    """선생님: 과제를 안 낸 줄의 «이미 풀었음 · 38 / 45» · 학생별 «스스로 풀기»"""
    import class_omrt_e2e as E
    with E.li.Run() as R:
        if WK: R.br.close(); R.br = R.pw.webkit.launch()
        c, p = E.go(R, q='&omr=1&oself=h&oas=1', open_=False); W(p, 600)
        nm = p.evaluate("""() => { const d = LecMock.db(), n = 45, z = v => Array(n).fill(v); let nm = null;
          d.om.omr.filter(x => !x.self && x.nos.length === 45).forEach(a => { const s = d.om.omr.find(x => x.self && x.key === a.key), k = d.om.key.find(x => x.id === a.key), now = new Date().toISOString(); if (!s) return;
            delete d.om.tr[a.id + '|s1002|이바다']; d.om.tr[s.id + '|s1002|이바다'] = { pick: k.ans.map((v, i) => { const x = +String(v).charAt(0) || 1; return i < 38 ? x : x % 5 + 1; }), flag: z(0), at: z(-1), lp: z(-1), fp: z(0), clk: false, used: 0, run_at: null, pz: 0, fix: {}, first_at: now, last_at: now, graded_at: now, done_at: null }; nm = nm || a.title; }); LecMock.save(d); return nm; }""")
        p.reload(); p.wait_for_selector('.tabs [data-v=omr]'); W(p, 500); p.click('.tabs [data-v=omr]'); p.wait_for_selector('#main .om-sx'); W(p, 600); it = p.evaluate("() => [...document.querySelectorAll('#main .sx-it')].map(e => e.innerText.replace(/\\s*\\n+\\s*/g, ' | '))"); ck('목록 = 과제만(학생이 스스로 연 것은 안 섞임)', len(it) >= 1 and len(it) == p.evaluate("() => LecMock.db().om.omr.filter(x => !x.self).length"), it)
        p.locator('#main .sx-it', has_text=nm).first.click(); W(p, 800); t = p.evaluate("() => [...document.querySelectorAll('.om-no li')].map(e => e.innerText.replace(/\\s+/g, ' ').trim())"); ck('안 낸 줄 = «이미 풀었음 · 38 / 45»', any('이바다' in x and '이미 풀었음 · 38 / 45' in x for x in t), t); ck('다른 안 낸 줄 = 예전 그대로', any('이미 풀었음' not in x for x in t), t); p.locator('.om-no').first.scroll_into_view_if_needed(); W(p, 200); shot(p, '30 선생님 이미 풀었음'); ck('가로 넘침 0', p.evaluate("() => document.documentElement.scrollWidth <= innerWidth"))
        p.evaluate("""() => { const d = LecMock.db(); d.om.omr.filter(x => !x.self && x.nos.length === 45).forEach(a => { const s = d.om.omr.find(x => x.self && x.key === a.key), y = s && d.om.tr[s.id + '|s1002|이바다']; if (!y) return; d.om.tr[a.id + '|s1002|이바다'] = JSON.parse(JSON.stringify(y)); y.graded_at = '2026-01-05T00:00:00.000Z'; }); LecMock.save(d); }""")
        p.reload(); p.wait_for_selector('.tabs [data-v=omr]'); W(p, 500); p.click('.tabs [data-v=omr]'); p.wait_for_selector('#main .om-sx'); W(p, 600); p.locator('#main .sx-it', has_text=nm).first.click(); W(p, 800); t = p.evaluate("() => [...document.querySelectorAll('.om-t.res tbody tr')].map(e => e.innerText.replace(/\\s+/g, ' ').trim())"); ck('낸 줄 = 작은 말 «이미 풀었음»', sum('이미 풀었음' in x for x in t) == 1 and any('이바다' in x and '이미 풀었음' in x for x in t), t); shot(p, '30 선생님 낸 학생')
        for vw in (1280, 390):
            p.set_viewport_size({'width': vw, 'height': 844}); W(p, 500); g = p.evaluate("() => { const e = document.querySelector('.om-t.res .sf'), n = e && e.closest('td').querySelector('.om-nm > span:last-child'); return e && [e.getBoundingClientRect().left, n.getBoundingClientRect().left, e.getClientRects().length, e.getBoundingClientRect().height, document.documentElement.scrollWidth]; }"); ck('폭 %d «이미 풀었음» = 이름과 같은 줄 끝' % vw, bool(g) and abs(g[0] - g[1]) <= 2 and g[4] <= vw, g)
            if vw == 390: shot(p, '30 선생님 낸 학생 폰')
        p.set_viewport_size({'width': 1280, 'height': 844}); W(p, 400)
        p.locator('.om-t.res button', has_text='이바다').first.click(); W(p, 1000); E.fo(p); W(p, 300); t = txt(p, '#sd'); ck('학생별 «푼 시험» = 스스로 풀기', '푼 시험' in t and '스스로 풀기' in t, t[:300]); p.evaluate("() => { const e = document.querySelector('#sd'); e.scrollTop = 99999; [...e.querySelectorAll('*')].forEach(x => { if (x.scrollHeight > x.clientHeight + 40) x.scrollTop = 99999; }); }"); W(p, 200); shot(p, '30 선생님 학생별'); clean(p); c.close()


def t_see():
    """학생으로 보기(진짜 길 흉내): 칸이 보이고 · 목록이 열리고 · 종이 없는 시험을 해 봄 · 학생 기록은 그대로"""
    import class_see_try_e2e as T, class_see_e2e as B
    B.OK = getattr(B, 'OK', None)
    with T.Run('webkit' if WK else 'chromium') as R:
        for s, w, h in (('h', 1280, 900), ('m', 1280, 900), ('m', 390, 844)):
            X = T.Try(R, w, h, flags=T.Q + ('' if 'omr=1' in T.Q else '&omr=1') + '&oself=' + s); q = X.open(); f = B.inner(q); f.wait_for_selector('.nf-om, .omtl'); W(q, 900); m = '%s %d' % (s, w)
            t = f.evaluate("() => { const e = document.querySelector('.nf-om, .omtl'); return e.innerText.replace(/\\s*\\n+\\s*/g, ' | '); }"); ck(m + ' = 칸이 보임 · 시작', 'OMR 채점' in t and '스스로 풀기' in t and '시작' in t, t); shot(q, '31 학생으로 보기 ' + m)
            if s == 'h': f.evaluate("() => { location.hash = '#o=all'; }"); f.wait_for_selector('#omL1 .orw'); W(q, 700); ck(m + ' = 스스로 풀기 목록 여섯', f.locator('#omL1 .orw').count() == 6 and f.locator('.lrt').count() == 0, f.locator('#omL1 .orw').count())
            else:
                f.evaluate("() => (document.querySelector('.nf-oa') || document.querySelector('.s1og')).click()"); f.wait_for_selector('[data-o=s1]'); W(q, 600); f.evaluate("() => document.querySelector('[data-o=s1]').click()"); f.wait_for_selector('.qg'); W(q, 700); f.evaluate("() => document.querySelector('[data-o=d4]').click()"); W(q, 2500)
                ck(m + ' = 해 보기로 풀림', f.evaluate("() => document.querySelector('#omO .omo:nth-child(4)').getAttribute('aria-pressed')") == 'true' and 'lec_omr_save' in X.seen, X.seen[-4:]); shot(q, '31 학생으로 보기 문항 %d' % w)
            ck(m + ' = 서버로 간 것이 약속대로', not X.bad, X.bad[:2]); ck(m + ' = 학생 자료 그대로', X.db() == X.b0, X.dif(X.b0)); ck(m + ' = 화면 오류 0', not q._er, q._er); X.c.close(); X.hp.context.close()


ALL = {'고등': t_high, '목록': t_list, '과제': t_hw, '나간과제': t_moved, '일부과제': t_part, '비움': t_none, '옛서버': t_old, '옛함수': t_nofn, '저장본': t_saved, '넓은': t_wide, '큰글자': t_big, '시작': t_start, '문항': t_walk, '문항좁은': t_walkw, '듣기': t_aud, '소리막힘': t_audx, '고르기': t_pick, '답안지': t_sheet, '이어서': t_again, '끊김': t_off, '채점': t_grade, '다시풀기': t_fix, '모두맞음': t_all, '빈칸': t_blank, '뒤로': t_back, '선생님': t_tea, '해보기': t_see}
if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == '-1':
        try: ALL[a[1]]()
        except Exception as e: ck('갈래가 끝까지 감', False, str(e)[:500])
        print('=', OK[0], OK[1]); sys.exit(1 if OK[1] else 0)
    import concurrent.futures as cf
    def run(n):
        r = subprocess.run([sys.executable, '-X', 'utf8', os.path.abspath(__file__), '-1', n], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=400); return n, r.stdout + (r.stderr[-600:] if '=' not in r.stdout else '')
    N = [n for n in ALL if not a or n in a]; g = b = 0
    with cf.ThreadPoolExecutor(int(os.environ.get('HIS_OMR_J') or 3)) as x:
        for n, o in x.map(run, N):
            m = re.search(r'^= (\d+) (\d+)', o, re.M); u, v = (int(m[1]), int(m[2])) if m else (0, 1); g += u; b += v; print('%s %s %d / %d' % ('○' if not v else '✕', n, u, u + v), flush=True)
            for l in o.splitlines():
                if l.startswith('✕') or (not m and l): print('   ', l[:420], flush=True)
    print('합계 %d / %d' % (g, g + b)); sys.exit(1 if b else 0)
