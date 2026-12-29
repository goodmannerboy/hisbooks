# -*- coding: utf-8 -*-
"""학생 앱 «다음 세트» 카드와 폴더 줄(FD1 12-29) 화면 검사 · 흉내 서버(?demo=1&fake=1&t=1) · 바깥 요청 0
python _check/class_fd_stu_e2e.py            (전부) · python _check/class_fd_stu_e2e.py 고르기 누름   (이름이 든 것만)
이름: 고르기 · 화면 · 볼사람 · 누름 · 겹침 · 줄 · 끝 · 곁 · 학생으로 · 그대로 · 판면 · 많이 · 고침 · 웹킷
- 폴더는 선생님 함수(lec_box_put · lec_fold_put)로 열고, 학생 화면은 서버가 주는 fo · fi 만 봄
- HIS_FD_BASE=이 기능을 넣기 바로 앞 판의 저장소 폴더 → 폴더가 없을 때 HTML 이 글자까지 같은지 견줌(없으면 그 줄은 건너뜀)
- HIS_FD_SHOTS=폴더 면 그림 fd_*.png · HIS_FD_ENG=webkit 이면 모두 그 엔진으로
"""
import json, os, re, sys, time, traceback

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import class_sn1_e2e as E
import class_sp_set_e2e as SP
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = os.environ.get('HIS_FD_SHOTS') or ''
BASE = os.environ.get('HIS_FD_BASE') or ''
RES, CUR, URL = [], [''], ''
PRE = ''
PW = None
SID = 's1002|이바다'
CLS = 'c-g1a'
SEED = r"""async ([folds, loose, cls]) => { const D = LecMock.db(), out = {}, now = Date.now(), st = LecMock.staff, day = o => new Date(now + 324e5 - o * 864e5).toISOString().slice(0, 10);
  const items = x => { const a = []; for (let j = 0; j < (x.n || 5); j++) { const z = String.fromCharCode(97 + j % 26) + (j > 25 ? String.fromCharCode(97 + Math.floor(j / 26)) : ''); a.push(x.k === 'voc' ? { w: 'word' + z, m: '뜻 ' + (j + 1) } : x.k === 'gu' ? { e: 'I like / green apples / and ' + z + '.', t: '나는 좋아한다 / 초록 사과를 / 그리고 ' + (j + 1) + '번을.' } : { s: 'The girl ' + z + ' [ is / are ] kind.', a: 'is', x: '주어가 하나예요.', p: '수일치' }); } return a; };
  const must = (r, n) => { const v = r && r.data !== undefined ? r.data : r; if (!v || !v.ok) throw new Error(n + ' ' + JSON.stringify(r)); return v; };
  ['set', 'sprog', 'stry', 'srec', 'box', 'fold'].forEach(k => { if (Array.isArray(D[k])) D[k] = []; }); LecMock.save(D); st.setMe({ email: 'benjamin@his.kr' });
  for (const f of folds.slice().reverse()) { must(await st.rpc('lec_box_put', { p_folder: f.n, p_sets: f.l.map(x => ({ title: x.t, kind: x.k, items: items(x) })) }), 'box_put');
    must(await st.rpc('lec_fold_put', { p_folder: f.n, p_d: Object.assign({ cls: f.cls || [cls] }, f.sids ? { sids: f.sids } : {}, f.opt ? { opt: f.opt } : {}) }), 'fold_put'); await new Promise(r => setTimeout(r, 15)); }
  { const d = LecMock.db(); d.box.forEach(b => { const s = d.set.filter(x => x.box_id === b.id || (b.set_ids || []).indexOf(x.id) >= 0)[0]; if (s) out[b.title] = s.id; }); }
  for (const x of loose) out[x.t] = must(await st.rpc('lec_set_put', { p_id: null, p_kind: x.k, p_title: x.t, p_cls: [cls], p_on: day(x.d || 0), p_items: items(x), p_pick: [] }), 'set_put').id;
  { const d = LecMock.db(); folds.forEach((f, i) => f.l.forEach((x, j) => { const s = d.set.filter(y => y.id === out[x.t])[0]; if (s && (x.d || f.d)) s.posted_on = day(x.d || f.d); })); d.set.forEach(s => { s.updated_at = new Date(now).toISOString(); }); LecMock.save(d); }
  st.setMe(null); return out; }"""
PROG = r"""([sid, id, v]) => { const D = LecMock.db(), t = new Date().toISOString(); D.sprog = D.sprog.filter(x => !(x.sid === sid && x.set_id === id)); if (v) D.sprog.push(Object.assign({ sid, set_id: id, cards: {}, kn: [], tn: 0, f1: null, last_sc: null, best: 0, pass_at: null, sv_day: null, sv_n: 0, first_at: t, last_at: t }, v)); LecMock.save(D); }"""
PASS = {'tn': 1, 'best': 95, 'f1': 95, 'last_sc': 95, 'pass_at': '2026-12-28T10:00:00+00:00'}


def ok(n, v, d=''):
    RES.append((CUR[0], n, bool(v)))
    if not v:
        print('  실패 · %s · %s · %s' % (CUR[0], n, str(d)[:700]), flush=True)
    return bool(v)


def V(t, n=5, **k): return dict(k='voc', t=t, n=n, **k)
def G(t, n=5, **k): return dict(k='gram', t=t, n=n, **k)
def U(t, n=5, **k): return dict(k='gu', t=t, n=n, **k)
def F(n, l, **k): return dict(n=n, l=l, **k)


def login(p, url, q='', name='이바다', pin='2345'):
    p.goto(url + 'class.html?demo=1&fake=1&t=1' + q)
    p.wait_for_function("() => window.LecMock && window.Lec && (document.querySelector('#lgName') || document.querySelector('#setGrp'))")
    if p.locator('#lgName').count():
        p.fill('#lgName', name); p.fill('#lgPin', pin); p.click('#lgBtn')
        p.wait_for_selector('.cons [data-act=agree], #setGrp')
        if p.locator('.cons [data-act=agree]').count():
            p.click('.cons [data-act=agree]')
    p.wait_for_selector('#setGrp'); p.wait_for_timeout(250)


def seed(p, folds, loose=()): return p.evaluate(SEED, [list(folds), list(loose), CLS])
def prog(p, i, v, sid=SID): p.evaluate(PROG, [sid, i, v])


def again(p, sel='.fdn, .fdz, .fdb'):
    p.reload(); p.wait_for_selector(sel, state='attached'); p.wait_for_timeout(300)


def start(br, folds, loose=(), pr=(), q='', **kw):
    """폴더를 열고 진도를 넣은 첫 화면 → (창, 화면, 이름→세트 id)"""
    c, p = E.ctx(br, pre=PRE, **kw); login(p, URL, q); ids = seed(p, folds, loose)
    for t, v in pr:
        prog(p, ids[t], v)
    again(p); return c, p, ids


def clean(c, p): ok('페이지 오류 0', not p._er, p._er); c.close()


def shot(p, n, sel=''):
    if SHOTS:
        p.wait_for_timeout(150); (p.locator(sel) if sel else p).screenshot(path=os.path.join(SHOTS, 'fd_%s.png' % n))


CARD = """() => { const c = document.querySelector('.fdn'), z = document.querySelector('.fdz'), t = e => e ? e.textContent.replace(/[\\u2060\\u00a0]/g, m => m === '\\u00a0' ? ' ' : '').trim() : '';
  return c ? { t: t(c.querySelector('.ft')), s: t(c.querySelector('.fs')), b: t(c.querySelector('.btn-fill')), m: !!c.querySelector('.fdq') } : { z: t(z) }; }"""
ROWS = """() => [...document.querySelectorAll('.fdb')].map(b => { const t = e => e.textContent.replace(/[\\u2060\\u00a0]/g, m => m === '\\u00a0' ? ' ' : '').trim(); return { n: t(b.querySelector('.bt')), c: t(b.querySelector('.bkc')).replace(/ ?통과$/, m => /모두/.test(b.querySelector('.bkc').textContent) ? m : ''), w: b.querySelector('.fdp b').style.width, o: b.querySelector('.bkb').getAttribute('aria-expanded') === 'true',
  l: [...b.querySelectorAll('.fdi')].map(e => [t(e.querySelector('.k')), t(e.querySelector('.tt')), t(e.querySelector('.v'))]) }; })"""


def card(p): return p.evaluate(CARD)
def rows(p): return p.evaluate(ROWS)


def tries(p): return p.evaluate("(s) => LecMock.db().stry.filter(x => x.sid === s).map(x => [x.set_id, x.id, !!x.done_at])", SID)


# ------------------------------------------------------------------ A 고르기
def t_pick(br):
    fs = [F('새 폴더', [V('가1'), G('가2'), U('가3')]), F('앞 폴더', [V('나1'), V('나2')])]
    c, p, i = start(br, fs, q='&rx=0')
    ok('폴더 차례 = 새것부터 · 안은 폴더 차례', [(r['n'], [x[1] for x in r['l']]) for r in rows(p)] == [('새 폴더', ['가1', '가2', '가3']), ('앞 폴더', ['나1', '나2'])], rows(p))
    ok('처음 = 첫 세트', card(p) == {'t': '가1', 's': '어휘 5개 · 시작 전', 'b': '시험 보기', 'm': True}, card(p))
    prog(p, i['가1'], PASS); again(p); ok('통과한 것은 건너뜀 → 문법', [card(p)[k] for k in 'tb'] == ['가2', '시작'], card(p)); ok('문법 = 외우기 없음', not card(p)['m'])
    prog(p, i['가2'], PASS); again(p); ok('그다음 구문', card(p)['t'] == '가3' and card(p)['b'] == '따라 말하기', card(p))
    p.evaluate("async (id) => { const K = JSON.parse(localStorage.getItem('lec-key')); await Lec.setTest(K, id); }", i['나2']); again(p)
    ok('보던 시험이 먼저', card(p) == {'t': '나2', 's': '어휘 5개', 'b': '이어서 시험 보기', 'm': False}, card(p))
    ok('폴더 줄 = 보는 중', rows(p)[1]['l'][1][2] == '보는 중', rows(p)); clean(c, p)
    # 오늘 더 못 봄 = 건너뜀 · 다 그러면 첫째를 «내일 다시»로
    five = """([sid, id]) => { const D = LecMock.db(), day = new Date(Date.now() + 324e5).toISOString().slice(0, 10), now = new Date().toISOString(); for (let i = 0; i < 5; i++) D.stry.push({ id: '00000000-0000-4000-8000-' + String(Math.floor(Math.random() * 1e12)).padStart(12, '0'), sid, set_id: id, kind: 'test', day, n: 1, qs: [{ k: 'zz', f: 'w', p: '', o: null, a: 'x', x: '', pt: '' }], ans: [{ v: 'y', r: false, at: now }], got: 0, score: 0, passed: false, started_at: now, done_at: now }); LecMock.save(D); }"""
    c, p, i = start(br, [F('어휘 책', [V('1일차'), V('2일차')])], pr=[('1일차', {'tn': 5, 'best': 60, 'last_sc': 60, 'f1': 40})]); p.evaluate(five, [SID, i['1일차']]); again(p)
    ok('오늘 다섯 번 본 어휘 = 건너뜀', card(p)['t'] == '2일차' and rows(p)[0]['l'][0][2] == '내일 다시', [card(p), rows(p)])
    prog(p, i['2일차'], PASS); again(p); a = card(p)
    ok('남은 것이 모두 내일 = 첫째를 «내일 다시»로 · 초록 단추 없음 · 외우기는 됨', a == {'t': '1일차', 's': '어휘 5개 · 내일 다시 볼 수 있어요', 'b': '', 'm': True}, a); shot(p, 'day', '#setGrp'); clean(c, p)
    # 모두 끝
    c, p, i = start(br, [F('다 한 폴더', [V('ㄱ')]), F('둘째', [V('ㄴ')])], pr=[('ㄱ', PASS)])
    ok('다 한 폴더 = 맨 아래', [(r['n'], r['c'], r['w']) for r in rows(p)] == [('둘째', '0 / 1', '0%'), ('다 한 폴더', '모두 통과', '100%')], rows(p))
    prog(p, i['ㄴ'], PASS); again(p); ok('모두 통과 = 한 줄 · 카드 없음', card(p) == {'z': '모두 통과했어요'}, card(p)); clean(c, p)
    # 말하기(어휘)는 시험이 다 끝난 뒤에 · 구문은 먼저 다시 할 것
    c, p, i = start(br, [F('말하기', [V('말1'), V('말2')], opt={'rx': ['vo']})], pr=[('말1', PASS)])
    ok('어휘 말하기만 남은 세트보다 시험이 먼저', card(p)['t'] == '말2', card(p)); prog(p, i['말2'], PASS); again(p)
    ok('시험이 다 끝나면 말하기', card(p)['t'] == '말1' and card(p)['b'] == '말하기', card(p)); clean(c, p)


# ------------------------------------------------------------------ B 화면
def t_view(br):
    c, p, i = start(br, [F('11월 모의고사', [V('가'), V('나')])], [V('따로 어휘'), G('따로 문법')], pr=[('가', PASS)], q='&lis=1')
    a = p.evaluate("""() => { const g = document.querySelector('#setGrp'), y = q => { const e = g.querySelector(q); return e ? e.getBoundingClientRect().top : -1; }; return { due: y('.sdue'), w: y('.fdw'), b: y('.fdb'), l: y('.srow:not(.sdue)'), r: [...g.querySelectorAll('.srow')].map(e => e.getAttribute('aria-label')), f: g.querySelectorAll('.btn-fill').length, h: g.querySelectorAll('.nw').length }; }""")
    ok('차례 = 카드 → 폴더 줄 → 폴더에 없는 판', 0 < a['w'] < a['b'] < a['l'], a); ok('채운 초록 단추는 하나', a['f'] == 1, a)
    ok('폴더의 세트는 아래 판에 되풀이 안 함 · 따로 올린 것과 듣기는 그대로', not any('· 가' in x or '· 나' in x for x in a['r']) and any('따로 어휘' in x for x in a['r']) and any('따로 문법' in x for x in a['r']) and any(x.startswith('듣기') for x in a['r']), a['r'])
    ok('폴더 줄 = 처음엔 접힘', not rows(p)[0]['o']); ok('같은 칸이 두 번 없음(id)', p.evaluate("() => { const a = [...document.querySelectorAll('[id]')].map(e => e.id); return a.length === new Set(a).size; }"))
    lab = p.locator('.fdx').get_attribute('aria-label'); ok('읽어 주는 이름', lab.startswith('다음 세트 · 어휘') and '나' in lab, lab); clean(c, p)
    c, p, i = start(br, [F('폴더만', [V('가')])]); ok('폴더 세트뿐 = 아래 판 없음', p.locator('#setGrp .srow:not(.sdue)').count() == 0 or all('듣기' in x for x in p.evaluate("() => [...document.querySelectorAll('#setGrp .srow:not(.sdue)')].map(e => e.getAttribute('aria-label'))")))
    p.evaluate("(i) => { location.hash = '#s=' + i; }", i['가']); p.wait_for_timeout(900); ok('주소에 세트 표식을 적음 = 전처럼 첫 화면', p.locator('.fdn').count() == 1 and p.evaluate("() => location.hash") == ''); clean(c, p)


def t_who(br):
    """볼 사람: 다른 반 · 고른 학생 · 손으로 올린 것과 겹침 · 닫음 · 연습 자료(?fold=1) · 새 함수가 없는 서버(?nofold=1)"""
    c, p, i = start(br, [F('내 반', [V('가')]), F('남의 반', [V('나')], cls=['c-g2b']), F('고른 학생', [V('다')], cls=['c-g2b'], sids=[SID])])
    ok('내 반 폴더와 나를 고른 폴더만', sorted(r['n'] for r in rows(p)) == ['고른 학생', '내 반'], rows(p))
    PUT = "async (a) => { const st = LecMock.staff; st.setMe({ email: 'benjamin@his.kr' }); const r = await st.rpc(a[0], a[1]); st.setMe(null); return r; }"
    b = p.evaluate("() => LecMock.db().box.filter(x => x.title === '가')[0].id"); p.evaluate(PUT, ['lec_box_post', {'p_ids': [b], 'p_cls': [CLS], 'p_on': None, 'p_test_n': None}]); again(p)
    a = p.evaluate("() => [...document.querySelectorAll('#setGrp [data-act=s1open]:not(.fdx)')].map(e => e.getAttribute('aria-label')).filter(t => /· 가/.test(t)).length"); ok('같은 세트를 손으로도 올림 = 한 줄', a == 1, a)
    p.evaluate(PUT, ['lec_fold_put', {'p_folder': '고른 학생', 'p_d': {'sids': [], 'cls': []}}]); again(p); ok('닫으면 그 줄만 사라짐', [r['n'] for r in rows(p)] == ['내 반'], rows(p)); clean(c, p)
    for nm, pin, q, fo in (('김하늘', '1234', '&fold=1', True), ('윤가람', '2222', '&fold=1', True), ('이바다', '2345', '&nofold=1', False), ('이바다', '2345', '', False)):
        c, p = E.ctx(br); login(p, URL, q, nm, pin); p.wait_for_timeout(500); ok('연습 자료 %s %s' % (nm, q), (len(rows(p)) == 1 and rows(p)[0]['n'] == '고1 11월 모의') if fo else (not rows(p) and p.locator('.fdn, .fdz').count() == 0), rows(p)); clean(c, p)


# ------------------------------------------------------------------ C 누름
def t_tap(br):
    fs = [F('폴더', [V('가', 6), V('나', 6)])]
    c, p, i = start(br, fs); p.wait_for_timeout(900)
    p.click('.fdg .btn-fill'); p.wait_for_selector('.zc'); ok('«시험 보기» 한 번 = 바로 첫 문제', len(tries(p)) == 1 and tries(p)[0][0] == i['가'], tries(p)); shot(p, 'test')
    SP.SV = i['가']; SP.one(p); p.wait_for_timeout(1000); p.go_back(); p.wait_for_selector('.zst'); ok('기기 뒤로 = 세트 첫 화면(시험에서 나가는 지금 길)', True); p.wait_for_timeout(300); p.go_back(); p.wait_for_selector('.fdn'); p.wait_for_timeout(700)
    ok('한 번 더 = 첫 화면 · 카드가 «이어서 시험 보기»', card(p)['b'] == '이어서 시험 보기' and card(p)['t'] == '가', card(p))
    p.click('.fdg .btn-fill'); p.wait_for_selector('.zc'); ok('이어서 = 같은 판', len(tries(p)) == 1, tries(p)); ok('한 문제 푼 자리부터', p.evaluate("(s) => LecMock.db().stry.filter(x => x.sid === s)[0].ans.filter(x => x).length", SID) == 1)
    p.click('[data-act=s1back]'); p.wait_for_selector('.zst, .fdn'); n = 0
    while not p.locator('.fdn').count() and n < 3:
        p.click('[data-act=s1back]'); p.wait_for_timeout(700); n += 1
    ok('화면의 뒤로로도 첫 화면', p.locator('.fdn').count() == 1); clean(c, p)
    c, p, i = start(br, fs); p.click('.fdq'); p.wait_for_selector('#vCard'); ok('«외우기» = 바로 카드', SP.title(p) == '외우기' and not tries(p), SP.title(p)); shot(p, 'mem'); p.click('[data-act=s1back]'); p.wait_for_selector('.zst'); p.click('[data-act=s1back]'); p.wait_for_selector('.fdn'); ok('외우기 → 뒤로 두 번 = 첫 화면', True)
    p.click('.fdx'); p.wait_for_selector('.zst'); ok('카드 위쪽 = 세트 첫 화면(시험 안 열림)', not tries(p)); clean(c, p)
    c, p, i = start(br, [F('문법 폴더', [G('문', 6)], opt={'at': 1})]); p.click('.fdg .btn-fill'); p.wait_for_selector('.zc'); ok('문법 «시작» = 바로 문제', p.locator('.sqg').count() == 1 and len(tries(p)) == 1); clean(c, p)
    c, p, i = start(br, fs, pr=[('가', {'tn': 1, 'best': 60, 'last_sc': 60, 'f1': 60})]); ok('떨어진 뒤 = 다시 시험 보기 · 최고 점수', card(p)['b'] == '다시 시험 보기' and '최고 60' in rows(p)[0]['l'][0][2], [card(p), rows(p)]); p.click('.fdg .btn-fill'); p.wait_for_selector('.zc'); ok('다시 = 새 판', len(tries(p)) == 1); clean(c, p)
    # 구문: 카드의 단추 글 = 세트 첫 화면의 다음 할 일 · 같은 자리로
    for q, o in (('&rx=0', None), ('', {'rx': ['ih', 'sh']})):
        c, p, i = start(br, [F('구문 폴더', [U('구')], opt=o)] if o else [F('구문 폴더', [U('구')])], q=q); b = card(p)['b']
        p.click('.fdx'); p.wait_for_selector('.zst'); g = p.evaluate("() => (document.querySelector('.zft .btn-fill') || {}).textContent"); p.click('[data-act=s1back]'); p.wait_for_selector('.fdn')
        ok('구문 단추 글 = 세트 첫 화면과 같음 %s' % (o or '녹음'), b == g and b, [b, g])
        SIG = "() => (document.querySelector('#rx.in') ? 'rx ' : '') + (document.querySelector('.sht') || {}).textContent + ' ' + ((document.querySelector('#rx.in, .sw') || {}).innerText || '').replace(/\\s+/g, ' ').slice(0, 80)"
        p.click('.fdg .btn-fill'); p.wait_for_function("() => document.querySelector('#rx.in') || (document.querySelector('.sw') && !document.querySelector('.sload') && !document.querySelector('.zst'))"); p.wait_for_timeout(900); x = p.evaluate(SIG)
        clean(c, p); c, p, i = start(br, [F('구문 폴더', [U('구')], opt=o)] if o else [F('구문 폴더', [U('구')])], q=q); p.click('.fdx'); p.wait_for_selector('.zst'); p.click('.zft .btn-fill'); p.wait_for_timeout(1600); y = p.evaluate(SIG)
        ok('구문 = 세트 첫 화면에서 누른 것과 같은 화면', x == y and '구문' in x or 'rx' in x and x == y, [x, y]); clean(c, p)


SLOW = "ms => { const o = Lec.setTest; window.__n = 0; Lec.setTest = function () { window.__n += 1; const a = arguments; return new Promise(r => setTimeout(r, ms)).then(() => o.apply(Lec, a)); }; }"


def t_race(br):
    fs = [F('폴더', [V('가', 6), V('나', 6)])]
    c, p, i = start(br, fs); p.evaluate("() => { const b = document.querySelector('.fdg .btn-fill'), m = document.querySelector('.fdq'); b.click(); b.click(); m.click(); b.click(); }"); p.wait_for_selector('.zc'); p.wait_for_timeout(500)
    ok('겹눌림 = 한 판', len(tries(p)) == 1 and p.locator('#vCard').count() == 0, tries(p)); clean(c, p)
    c, p, i = start(br, fs); p.evaluate(SLOW, 1800); p.click('.fdg .btn-fill'); p.wait_for_timeout(500); shot(p, 'slow'); ok('느릴 때 = 받는 동안 뒤로가 보임', p.locator('[data-act=s1back]').count() == 1)
    p.click('[data-act=s1back]'); p.wait_for_timeout(700); n = 0
    while not p.locator('.fdn').count() and n < 3:
        p.click('[data-act=s1back]'); p.wait_for_timeout(500); n += 1
    ok('받는 동안 뒤로 = 첫 화면', p.locator('.fdn').count() == 1); p.wait_for_timeout(2200); ok('늦게 온 답이 화면을 바꾸지 않음', p.locator('.fdn').count() == 1 and p.locator('.zc').count() == 0)
    p.click('.fdg .btn-fill'); p.wait_for_selector('.zc'); ok('다시 누르면 열림 · 새 판이 더 안 생김', len(tries(p)) == 1, tries(p)); clean(c, p)
    c, p, i = start(br, fs); p.evaluate(SLOW, 1800); p.click('.fdg .btn-fill'); p.wait_for_timeout(300); p.go_back(); p.wait_for_selector('.zst'); p.wait_for_timeout(2400); ok('받는 동안 기기 뒤로 = 세트 첫 화면 · 늦게 온 답은 버림', p.locator('.zst').count() == 1 and p.locator('.zc').count() == 0); p.go_back(); p.wait_for_selector('.fdn'); p.wait_for_timeout(500); ok('받는 동안 기기 뒤로도', p.locator('.fdn').count() == 1 and p.locator('.zc').count() == 0); clean(c, p)
    # 화면 부품이 아직 안 온 때 · 못 온 때
    c, p, i = start(br, fs); p.route('**/class-set.js*', lambda r: (time.sleep(1.2), r.continue_())); p.reload(); p.wait_for_selector('.fdn'); p.click('.fdg .btn-fill'); p.wait_for_selector('.zc', timeout=15000); ok('부품이 늦어도 바로 시험', len(tries(p)) == 1, tries(p)); clean(c, p)
    c, p, i = start(br, fs); p.route('**/class-set.js*', lambda r: r.abort()); p.reload(); p.wait_for_selector('.fdn'); p.click('.fdg .btn-fill'); p.wait_for_selector('.sopt, #sIn', state='attached', timeout=15000); ok('부품을 못 읽으면 지금까지의 시험 화면으로', len(tries(p)) == 1, tries(p)); clean(c, p)
    c, p, i = start(br, fs); p.route('**/class-set.js*', lambda r: r.abort()); p.reload(); p.wait_for_selector('.fdn'); p.click('.fdq'); p.wait_for_selector('#vCard', timeout=15000); ok('부품을 못 읽어도 외우기', True); clean(c, p)


# ------------------------------------------------------------------ D 폴더 줄
def t_rows(br):
    c, p, i = start(br, [F('첫째', [V('가'), G('나'), U('다')]), F('둘째', [V('라')])], pr=[('가', PASS)], q='&rx=0'); r = rows(p)
    ok('이름 · 1 / 3 · 막대', (r[0]['n'], r[0]['c']) == ('첫째', '1 / 3') and abs(float(r[0]['w'][:-1]) - 33.3) < 1, r[0]); ok('세트 줄 = 종류 · 이름 · 상태 한 마디', r[0]['l'] == [['어휘', '가', '통과'], ['문법', '나', '시작 전'], ['구문', '다', '시작 전']], r[0]['l'])
    b = p.locator('.bkb[data-act=s1fd]').first; b.click(); p.wait_for_timeout(350); ok('누르면 펼침', rows(p)[0]['o'] and not rows(p)[1]['o'] and p.locator('.fdi:visible').count() == 3)
    p.locator('.fdi:visible').nth(0).click(); p.wait_for_selector('.zst'); ok('세트 줄 = 세트 첫 화면', '가' in SP.txt(p)[:40], SP.txt(p)[:80]); p.click('[data-act=s1back]'); p.wait_for_selector('.fdn'); p.wait_for_timeout(700); ok('다녀와도 펼친 채', [x['o'] for x in rows(p)] == [True, False], rows(p))
    p.locator('.bkb[data-act=s1fd]').first.click(); p.wait_for_timeout(200); ok('다시 누르면 접힘', not rows(p)[0]['o'] and p.locator('.fdi:visible').count() == 0); p.locator('.bkb[data-act=s1fd]').nth(1).focus(); p.keyboard.press('Enter'); p.wait_for_timeout(300); ok('자판으로도 펼침', rows(p)[1]['o'])
    clean(c, p)


# ------------------------------------------------------------------ E 끝
def t_end(br):
    c, p, i = start(br, [F('어휘 책', [V('1일차', 4), V('2일차', 4)])], q='&rx=0'); p.wait_for_timeout(900)
    for n, (t, nx) in enumerate((('1일차', '2일차'), ('2일차', ''))):
        ok('카드 = ' + t, card(p)['t'] == t, card(p)); p.click('.fdg .btn-fill'); p.wait_for_selector('.zc'); SP.SV = i[t]; SP.finish(p); p.wait_for_timeout(900); s = SP.txt(p)
        ok(t + ' 통과', '통과' in s, s[:200]); shot(p, 'pass%d' % n)
        if nx:
            b = p.locator('[data-act=s1nset]'); ok('통과 화면의 다음도 폴더 차례', b.count() == 0 or b.first.get_attribute('data-id') == i[nx], b.count())
        k = 0
        while not p.locator('.fdn, .fdz').count() and k < 4:
            p.click('[data-act=s1back]'); p.wait_for_timeout(900); k += 1
        r = rows(p)[0]; ok(t + ' 뒤 막대가 참', (r['c'], r['w']) == (('1 / 2', '50%') if nx else ('모두 통과', '100%')), r)
        if nx: ok('카드가 다음 세트로', card(p)['t'] == nx, card(p))
    ok('모두 끝 = 한 줄', card(p) == {'z': '모두 통과했어요'}, card(p)); shot(p, 'done', '#setGrp'); clean(c, p)
    c, p, i = start(br, [F('빈 폴더 옆', [V('가')])]); p.evaluate("async () => { const st = LecMock.staff; st.setMe({ email: 'benjamin@his.kr' }); await st.rpc('lec_fold_put', { p_folder: '세트 없는 폴더', p_d: { new: true, cls: ['c-g1a'] } }); st.setMe(null); }"); again(p)
    ok('세트가 없는 폴더 줄은 안 보임', [r['n'] for r in rows(p)] == ['빈 폴더 옆'], rows(p)); clean(c, p)


# ------------------------------------------------------------------ 곁 화면: 오늘 할 일 · 달마다 · 지난 세트
def t_side(br):
    c, p, i = start(br, [F('폴더', [V('가%d' % n, 4) for n in range(1, 4)])], [V('따로 %d' % n, 4, d=n) for n in range(1, 46)])
    a = p.evaluate("() => ({ more: Lec ? 1 : 0, r: document.querySelectorAll('#setGrp .srow:not(.sdue)').length })"); ok('폴더 밖 세트가 많아도 접힌 네 자리', 0 < a['r'] <= 60, a)
    m = p.locator('[data-act=s1more]')
    if m.count(): m.first.click(); p.wait_for_timeout(500)
    o = p.locator('[data-act=s1old]'); ok('지난 세트 단추', o.count() == 1, o.count())
    if o.count():
        n0 = p.locator('#setGrp .srow:not(.sdue)').count(); o.click(); p.wait_for_function("n => document.querySelectorAll('#setGrp .srow:not(.sdue)').length > n", arg=n0); s = p.evaluate("() => [...document.querySelectorAll('#setGrp .srow:not(.sdue)')].map(e => e.getAttribute('data-id'))")
        ok('지난 세트 = 겹치지 않고 모두(45)', len([x for x in s if x]) == len(set(x for x in s if x)) == 45, len(s)); ok('폴더 줄은 그대로', len(rows(p)[0]['l']) == 3)
    clean(c, p)


# ------------------------------------------------------------------ F 학생으로 보기
def t_see(br):
    import class_see_try_e2e as T
    n0 = len(T.bad); fs = [F('보기 폴더', [V('가', 4), V('나', 4)])]
    with T.Run() as R:
        X = T.Try(R); ids = X.hp.evaluate(SEED, [fs, [], CLS]); X.hp.evaluate("w => LecMock.staff.setMe({ email: w + '@his.kr' })", 'benjamin'); X.b0 = X.db()
        p = X.open(); f = T.inner(p); f.wait_for_selector('.fdn'); ok('해 보기 = 카드와 폴더 줄이 그대로', card(f)['t'] == '가' and len(rows(f)) == 1, card(f)); shot(p, 'see')
        f.locator('.fdg .btn-fill').click(); f.wait_for_selector('.sopt, #sIn', state='attached'); n = T.play(X, p, f); T.res(p, f); k = 0
        while not f.locator('.fdn, .fdz').count() and k < 5: f.evaluate("() => { const e = document.querySelector('[data-act=s1back]'); if (e) e.click(); }"); p.wait_for_timeout(900); k += 1
        ok('해 보기 = 시험까지(%d문항) · 돌아오면 다음 세트' % n, card(f).get('t') == '나' and rows(f)[0]['c'] == '1 / 2', [card(f), rows(f)]); f.locator('.fdq').click(); f.wait_for_selector('#vCard'); ok('해 보기 = 외우기도 바로', True)
        ok('학생 자료 한 글자도 그대로', X.db() == X.b0, X.dif(X.b0)); ok('나간 것 = 허락한 것만 · 오류 0', not X.bad and not p._er, [X.bad[:2], p._er[:2]]); p.close()
        Y = T.B.Real(R); Y.hp.evaluate(SEED, [fs, [], CLS]); Y.hp.evaluate("w => LecMock.staff.setMe({ email: w + '@his.kr' })", 'benjamin'); b0 = Y.db(); p = Y.open(); f = T.inner(p); f.wait_for_selector('.fdn')
        f.locator('.fdg .btn-fill').click(); p.wait_for_timeout(500); ok('보기만 = 시험은 안 열리고 알려 줌', T.toast(f) != '' and f.locator('.fdn').count() == 1, T.toast(f)); f.locator('.fdq').click(); f.wait_for_selector('#vCard'); ok('보기만 = 외우기는 보임', True)
        ok('보기만 = 자료 그대로 · 오류 0', Y.db() == b0 and not Y.bad and not p._er, [Y.bad[:2], p._er[:2]])
    ok('곁 검사도 맞음', len(T.bad) == n0, T.bad[n0:])


# ------------------------------------------------------------------ G 폴더가 없으면 글자까지 같음
def t_same(br):
    if not BASE: print('  (HIS_FD_BASE 없음 = 견줌 건너뜀)'); return
    srv, u0 = E.serve(BASE)
    H = "() => document.querySelector('#app').innerHTML.replace(/127\\.0\\.0\\.1:\\d+/g, 'H').replace(/\\?v=[\\w.]+/g, '')"
    def run(url, w, name, pin, q, dark):
        c, p = E.ctx(br, w=w, h=900, dark=dark); login(p, url, q, name, pin); o = []; p.wait_for_timeout(1300); o.append(p.evaluate(H))
        if p.locator('[data-act=s1more]').count(): p.click('[data-act=s1more]'); p.wait_for_timeout(600); o.append(p.evaluate(H))
        for k in ('어휘', '구문', '문법'):
            if p.evaluate("(k) => { const e = [...document.querySelectorAll('#setGrp .srow')].filter(x => (x.getAttribute('aria-label') || '').indexOf(k) === 0)[0]; if (e) e.click(); return !!e; }", k):
                p.wait_for_function("() => document.querySelector('.sw') && !document.querySelector('.sload')"); p.wait_for_timeout(500); o.append(re.sub(r'<div class="sw.*', '', p.evaluate(H)) if k == '문법' else p.evaluate(H)); p.go_back(); p.wait_for_selector('#setGrp'); p.wait_for_timeout(900); o.append(p.evaluate(H))
        ok('%d %s 오류 0' % (w, name), not p._er, p._er); c.close(); return o
    try:
        for w, name, pin, q, dk in ((390, '이바다', '2345', '', False), (390, '김하늘', '1234', '&lis=1&jn=1&hk=1&goal=1', False), (1280, '이바다', '2345', '&lis=1', False), (820, '정단비', '5678', '&rx=0', True)):
            a, b = run(URL, w, name, pin, q, dk), run(u0, w, name, pin, q, dk); n = [i for i, (x, y) in enumerate(zip(a, b)) if x != y]
            d = ''
            if n: x, y = a[n[0]], b[n[0]]; j = next((j for j in range(min(len(x), len(y))) if x[j] != y[j]), 0); d = [x[max(0, j - 60):j + 90], y[max(0, j - 60):j + 90]]
            ok('%d %s %s = 폴더가 없으면 화면 %d장이 글자까지 같음' % (w, name, q, len(a)), len(a) == len(b) and len(a) >= 3 and not n, [n, d])
    finally:
        srv.shutdown()


# ------------------------------------------------------------------ 판면
GEO = r"""() => { const g = document.querySelector('#setGrp'), W = innerWidth, o = { sw: document.documentElement.scrollWidth - W, f12: [], tap: [], cut: [], hit: [], con: [] };
  const vis = e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && !e.closest('.sr') && !e.closest('[hidden]'); }, R = e => { const x = document.createRange(); x.selectNodeContents(e); return x.getBoundingClientRect(); };
  const T = [...g.querySelectorAll('.fdw *, .fdb *, .fdz, .fdz *')].filter(e => vis(e) && [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())), nm = e => e.textContent.trim().slice(0, 20);
  T.forEach(e => { const r = R(e), b = e.closest('.fdn, .fdb, .fdz').getBoundingClientRect(); if (parseFloat(getComputedStyle(e).fontSize) < 12) o.f12.push(nm(e)); if (r.left < b.left + 8 || r.right > b.right - 8 || r.bottom > b.bottom) o.cut.push(nm(e)); });
  for (let i = 0; i < T.length; i++) for (let j = i + 1; j < T.length; j++) { if (T[i].contains(T[j]) || T[j].contains(T[i])) continue; const a = R(T[i]), b = R(T[j]); if (Math.min(a.right, b.right) - Math.max(a.left, b.left) > 1 && Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 3) o.hit.push(nm(T[i]) + '×' + nm(T[j])); }
  g.querySelectorAll('.fdw button, .fdb button').forEach(e => { if (!vis(e)) return; const r = e.getBoundingClientRect(); if (r.height < 43.9 || r.width < 43.9) o.tap.push(nm(e) + ' ' + Math.round(r.width) + 'x' + Math.round(r.height)); });
  const P = c => (c.match(/[\d.]+/g) || []).map(Number), L = c => { const f = c.slice(0, 3).map(v => { v /= 255; return v <= .03928 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); }); return .2126 * f[0] + .7152 * f[1] + .0722 * f[2]; }, dk = document.documentElement.classList.contains('dk');
  T.forEach(e => { const f = L(P(getComputedStyle(e).color)), b = L(e.closest('.btn-fill') ? (dk ? [38, 106, 77] : [27, 77, 54]) : (dk ? [30, 34, 31] : [248, 243, 230])), r = (Math.max(f, b) + .05) / (Math.min(f, b) + .05); if (r < 4.5) o.con.push(nm(e) + ' ' + r.toFixed(2)); }); return o; }"""


EDGE = r"""() => { const g = document.querySelector('#setGrp'), G = g.getBoundingClientRect(), o = [], R = q => { const e = g.querySelector(q), x = document.createRange(); x.selectNodeContents(e); return x.getBoundingClientRect(); }, B = q => g.querySelector(q).getBoundingClientRect(), eq = (n, a, b) => { if (Math.abs(a - b) > 1) o.push([n, a, b]); };
  const s = [...g.querySelectorAll('.srow:not(.sdue)')].map(e => e.getBoundingClientRect()), c = B('.fdn'), h = R('h2').left; eq('카드 왼쪽', c.left, Math.min(...s.map(r => r.left))); if (s.length > 1) eq('카드 오른쪽', c.right, Math.max(...s.map(r => r.right))); eq('좌우 고르게', c.left - G.left, G.right - c.right); eq('폴더 줄 왼쪽', B('.fdb').left, G.left); eq('폴더 줄 오른쪽', B('.fdb').right, G.right);
  eq('띠 글과 폴더 이름', h, R('.fdb .bt').left); eq('띠 글과 카드', h, Math.min(R('.fdx .ft').left, B('.fdx .ob').left)); eq('막대', h, B('.fdp').left); eq('막대 오른쪽과 외우기', B('.fdp').right, R('.fdq').right); return o; }"""


def t_geo(br):
    L1 = '고1 2026학년도 11월 전국연합학력평가 변형 자료 모음집'
    for w, h, dk in ((360, 780, False), (390, 844, False), (390, 844, True), (768, 1024, False), (1280, 900, False), (1280, 900, True), (1440, 900, False)):
        c, p, i = start(br, [F('11월 모의고사', [V('18~24번 어휘', 20), V('25~31번 어휘', 30), U('11월 주요 구문', 6)]), F(L1, [V('고1 2026학년도 11월 전국연합학력평가 18~24번 핵심 어휘 모음', 30), G('counterproductiveness와수일치그리고분사구문을한꺼번에', 6)])], [V('따로 올린 어휘')], pr=[('18~24번 어휘', PASS)], q='&lis=1&rx=0', w=w, h=h, dark=dk, dsf=2 if w < 700 else 1); n = '%d%s' % (w, 'd' if dk else '')
        shot(p, n); a = p.evaluate(EDGE); ok(n + ' = 카드와 보통 칸의 바깥 끝 · 카드 안 글과 폴더 이름과 띠 글의 끝이 한 줄', not a, a); [b.click() for b in p.locator('.bkb[data-act=s1fd]').all()]; p.wait_for_timeout(400); g = p.evaluate(GEO); ok(n + ' = 넘침 · 12px · 44px · 잘림 · 겹침 · 대비', g['sw'] <= 0 and not any(g[k] for k in ('f12', 'tap', 'cut', 'hit', 'con')), g); shot(p, n + '_open', '#setGrp')
        seed(p, [F(L1, [V('고1 2026학년도 11월 전국연합학력평가 18~24번 핵심 어휘 모음', 30), G('counterproductiveness와수일치그리고분사구문을한꺼번에', 6)]), F('빈칸없이아주길게적은폴더이름은어떻게보일까요그래도넘치지않아야해요', [V('ㄱ')])], [V('따로 올린 어휘')]); again(p); [b.click() for b in p.locator('.bkb[data-act=s1fd]').all()]; p.wait_for_timeout(400); g = p.evaluate(GEO); ok(n + ' 긴 이름 카드', '전국연합' in card(p).get('t', '') and g['sw'] <= 0 and not any(g[k] for k in ('f12', 'tap', 'cut', 'hit', 'con')), g); shot(p, n + '_long', '#setGrp'); clean(c, p)


# ------------------------------------------------------------------ 200세트
def t_many(br):
    c, p, i = start(br, [F('책 %d' % b, [V('책%d %d일차' % (b, n), 4) for n in range(1, 51)]) for b in range(1, 5)], pr=[('책1 %d일차' % n, PASS) for n in range(1, 11)]); r = rows(p)
    ok('200세트가 모두 폴더 줄에', [len(x['l']) for x in r] == [50] * 4 and r[0]['c'] == '10 / 50' and card(p)['t'] == '책1 11일차', [[len(x['l']) for x in r], card(p)])
    t = p.evaluate("async () => { const b = document.querySelector('.bkb[data-act=s1fd]'), o = []; for (let i = 0; i < 6; i++) { const t = performance.now(); b.click(); document.body.offsetHeight; o.push(performance.now() - t); await new Promise(r => setTimeout(r, 60)); } return Math.max.apply(null, o.slice(1)); }"); ok('50줄 펼침 40ms 안(%.1f)' % t, t < 40, t)
    p.click('.fdx'); p.wait_for_selector('.zst'); p.wait_for_timeout(300); p.evaluate("() => { window.__t = performance.now(); document.querySelector('[data-act=s1back]').click(); }"); p.wait_for_selector('.fdn'); t = p.evaluate("() => performance.now() - window.__t"); ok('뒤로 → 첫 화면 1초 안(%.0f)' % t, t < 1000, t); print('  200세트: 뒤로 %.0fms' % t); clean(c, p)


def t_wk(br):
    w = PW.webkit.launch()
    try:
        c, p, i = start(w, [F('폴더', [V('가', 4), V('나', 4)])], [V('따로')]); g = p.evaluate(GEO); ok('웹킷 판면', g['sw'] <= 0 and not any(g[k] for k in ('f12', 'tap', 'cut', 'hit', 'con')), g); shot(p, 'webkit'); p.locator('.bkb[data-act=s1fd]').first.tap(); p.wait_for_timeout(300); ok('웹킷 펼침', rows(p)[0]['o'])
        p.wait_for_timeout(700); p.locator('.fdg .btn-fill').tap(); p.wait_for_selector('.zc'); SP.SV = i['가']; SP.finish(p); p.wait_for_timeout(900); k = 0
        while not p.locator('.fdn').count() and k < 4: p.click('[data-act=s1back]'); p.wait_for_timeout(900); k += 1
        ok('웹킷 = 시험까지 · 다음 세트 · 펼친 채', card(p)['t'] == '나' and rows(p)[0]['c'] == '1 / 2' and rows(p)[0]['o'], [card(p), rows(p)]); clean(c, p)
    finally:
        w.close()


# ------------------------------------------------------------------ 따로 읽은 검수에서 나온 것
BIG = """() => { const a = [...document.querySelectorAll('#setGrp *')], v = a.map(e => { const c = getComputedStyle(e); return [parseFloat(c.fontSize), parseFloat(c.lineHeight)]; }); a.forEach((e, i) => { e.style.fontSize = v[i][0] * 1.3 + 'px'; if (v[i][1]) e.style.lineHeight = v[i][1] * 1.3 + 'px'; }); }"""
DAY5 = """([sid, id]) => { const D = LecMock.db(), day = new Date(Date.now() + 324e5).toISOString().slice(0, 10), now = new Date().toISOString(); for (let i = 0; i < 5; i++) D.stry.push({ id: '00000000-0000-4000-8000-' + String(100000000000 + i), sid, set_id: id, kind: 'test', day, n: 1, qs: [{ k: 'zz', f: 'w', p: '', o: null, a: 'x', x: '', pt: '' }], ans: [{ v: 'y', r: false, at: now }], got: 0, sc: 0, created_at: now, done_at: now }); LecMock.save(D); }"""
LECJ = """(() => { let v; Object.defineProperty(window, 'Lec', { configurable: true, set(x) { v = x; }, get() { if (v && v.%(k)s && !v.%(k)s.__s) { const o = v.%(k)s, f = function () { const a = arguments; return %(b)s; }; f.__s = 1; v.%(k)s = f; } return v; } }); })()"""


SETJ = LECJ.replace('%(k)s', 'rpc').replace('%(b)s', "o.apply(v, a).then(r => { if (/^lec_set_home/.test(a[0]) && r && r.sets) { %s; } return r; })")   # 목록 답에 덧대기(목록은 class-v2.js 가 받음 → 부르는 길 하나에)


def t_fix(br):
    c, p, i = start(br, [F('폴더', [V('가')])], [V('따로')], pr=[('가', PASS)], q='&rx=0')   # 폴더는 끝 · 따로 올린 세트가 남음
    ok('폴더 밖에 아직인 세트가 있으면 «모두 통과했어요»가 없음', not p.locator('.fdn, .fdz').count() and rows(p)[0]['c'] == '모두 통과' and p.locator('#setGrp .srow:not(.sdue)').count() == 1, [card(p), rows(p)]); shot(p, 'rest', '#setGrp')
    prog(p, i['따로'], PASS); again(p); ok('따로 올린 세트까지 통과하면 한 줄', card(p) == {'z': '모두 통과했어요'}, card(p)); clean(c, p)
    for m, t in ((V, '어휘'), (G, '문법')):   # 답 시간을 정한 세트 = 시험 단추를 누르기 전에 초를 알림
        c, p, i = start(br, [F('폴더', [m('가', 6)], opt={'at': 3}), F('둘째', [m('나', 6)])], q='&rx=0'); w = '고르기 6초 · 쓰기 15초 안에 답해요'
        ok(t + ' = 카드에 답 시간', p.locator('.fdx .fs').all_inner_texts()[-1].replace('\u00a0', ' ') == w and p.get_attribute('.fdx', 'aria-label').replace('\u2060', '').endswith(w), [p.locator('.fdx .fs').all_inner_texts(), p.get_attribute('.fdx', 'aria-label')]); shot(p, 'time_' + ('v' if m is V else 'g'), '#setGrp')
        prog(p, i['가'], PASS); again(p); ok(t + ' = 답 시간이 없으면 그 줄도 없음', card(p)['t'] == '나' and p.locator('.fdx .fs').count() == 1, [card(p), p.locator('.fdx .fs').all_inner_texts()]); clean(c, p)
    # 통과했으나 말하기가 «다시»인 세트 = 폴더 줄이 «모두 통과»라고 하지 않음
    c, p, i = start(br, [F('말하기', [V('말1')], opt={'rx': ['vo']}), F('둘', [V('다', 4)])], pr=[('말1', PASS)]); c.add_init_script(SETJ % "r.sets.forEach(s => { if (s.title === '말1') s.me.rx = [{ t: 'vo', n: 5, s: 0, g: 0, o: 3, a: 2, w: 1 }]; })"); again(p)
    r = rows(p); ok('말하기가 남은 폴더 = 끝난 폴더로 안 침', [x['n'] for x in r] == ['말하기', '둘'] and r[0]['c'] == '1 / 1' and card(p)['t'] == '다', [card(p), r]); prog(p, i['다'], PASS); again(p); ok('다 통과하면 카드가 남은 말하기', card(p)['t'] == '말1' and '모두 통과' not in rows(p)[0]['c'], [card(p), rows(p)]); shot(p, 'speak', '#setGrp'); clean(c, p)
    # 어제 받은 목록이 떠 있을 때 «외우기» → 새 목록이 와도 «외우기»가 열림(시험이 열리지 않음)
    c, p, i = start(br, [F('어휘 책', [V('1일차')])], pr=[('1일차', {'tn': 5, 'best': 60, 'last_sc': 60, 'f1': 40})], q='&rx=0'); p.evaluate(DAY5, [SID, i['1일차']]); again(p); p.wait_for_timeout(500)
    a = p.locator('.fdg button').count(); p.evaluate("() => { const D = LecMock.db(), y = new Date(Date.now() + 324e5 - 864e5).toISOString().slice(0, 10); D.stry.forEach(t => t.day = y); LecMock.save(D); }"); n = len(tries(p))
    c.add_init_script(LECJ % dict(k='home', b='new Promise(r => setTimeout(r, 1500)).then(() => o.apply(v, a))')); p.reload(); p.wait_for_selector('.fdq'); b = p.locator('.fdg button').count(); p.click('.fdq'); p.wait_for_timeout(3000)
    ok('어제 목록의 «외우기» = 외우기가 열림 · 시험 판이 안 생김', a == b == 1 and len(tries(p)) == n and p.locator('#vCard').count() == 1, [a, b, len(tries(p)), n, SP.txt(p)[:160]]); clean(c, p)
    for m, t in ((V, '어휘'), (U, '구문')):   # 끊김 = 까닭은 한 번만
        c, p, i = start(br, [F('폴더', [m('가', 4)])], q='&rx=0'); p.wait_for_timeout(700); p.evaluate("() => { ['setTest', 'setItems'].forEach(k => { Lec[k] = () => Promise.reject(new Error('net')); }); }"); p.click('.fdg .btn-fill'); p.wait_for_timeout(900); s = SP.txt(p)
        ok(t + ' = 끊기면 까닭이 한 번만', s.count('닿지 않아요') == 1, s[:300]); shot(p, 'net_' + ('v' if m is V else 'u')); clean(c, p)
    # 폴더는 다 했는데 다른 것이 남음 = «모두 통과했어요»를 말하지 않음(듣기의 틀린 문항 · 폴더 밖 어휘의 말하기 · 아직 안 받은 지난 세트)
    LIS = "o.apply(v, a).then(r => { if (r && r.ok) { r.lis = [{ id: 'L1', title: '10월 듣기', n: 17, on: '2026-12-20', me: { p: 17, g: 1, hs: 900, bad: [3, 5, 9], fx: %d } }]; r.doc = []; } return r; })"
    SP5 = "r.sets.forEach(s => { if (s.title === '따로') s.me.rx = [{ t: 'vo', n: 5, s: 0, g: 0, o: %d, a: 0, w: 0 }]; })"
    for n, lo, k, b, z in (('듣기에 틀린 문항이 남음', [], 'more', LIS % 0, 0), ('듣기를 다 다시 맞힘', [], 'more', LIS % 3, 1), ('폴더 밖 어휘의 말하기가 남음', [V('따로')], 'setHome', SP5 % 0, 0), ('폴더 밖 어휘의 말하기까지 끝', [V('따로')], 'setHome', SP5 % 5, 1), ('아직 안 받은 지난 세트가 있음', [], 'setHome', 'r.more = 7', 0)):
        c, p, i = start(br, [F('폴더', [V('가')])], lo, pr=[('가', PASS)] + [(x['t'], PASS) for x in lo], q='&lis=1' if k == 'more' else ''); c.add_init_script(LECJ % dict(k=k, b=b) if k == 'more' else SETJ % b); again(p, '.fdb'); p.wait_for_timeout(700)
        ok(n + (' = 한 줄' if z else ' = «모두 통과했어요»가 없음'), card(p) == {'z': '모두 통과했어요' if z else ''} and rows(p)[0]['c'] == '모두 통과' and (k != 'more' or p.locator('[data-act=s1lis]').count() == 1), [card(p), rows(p)]); clean(c, p)
    c, p, i = start(br, [F('폴더', [V('가')])], [V('따로')], pr=[('가', PASS)], q='&rx=0'); c.add_init_script(SETJ % 'r.due = { n: 3, now: 2 }'); again(p, '.fdb')
    ok('쌓인 오답 줄과 폴더 줄 사이에 금', p.locator('#setGrp>.absln + .fdb').count() == 1 and p.evaluate("() => getComputedStyle(document.querySelector('.fdb')).boxShadow") != 'none', p.evaluate("() => document.querySelector('#setGrp').innerText")); shot(p, 'due', '#setGrp'); clean(c, p)
    for m, a, b in ((V, '어휘 6개 · 시험 4문제', '어휘 6개 · 4문제 가운데 4개 맞히면 통과'), (G, '문법 6문제 · 한 번에 4문제', '문법 6문제 · 최고 50점')):   # 시험 문항 수를 따로 정한 세트 = 누르기 전에 그 수
        c, p, i = start(br, [F('폴더', [m('가', 6)], opt={'tn': 4})], q='&rx=0'); x = card(p)['s']; shot(p, 'tn_' + ('v' if m is V else 'g'), '#setGrp'); prog(p, i['가'], {'tn': 1, 'best': 50, 'last_sc': 50, 'f1': 50}); again(p); ok(a + ' → 본 뒤 ' + b.split(' · ')[1], (x, card(p)['s']) == (a, b), [x, card(p)]); clean(c, p)
    for w, h in ((320, 640), (360, 780), (390, 844)):   # 휴대폰 글자를 크게(130%)
        c, p, i = start(br, [F('고1 2026학년도 11월 전국연합학력평가 변형 자료 모음집', [V('1~30번 어휘', 20), G('counterproductiveness와 수 일치 그리고 분사구문', 6), U('주요 구문', 4)], opt={'at': 2}), F('짧음', [V('ㄴ', 4)])], [V('따로 어휘')], pr=[('1~30번 어휘', {'tn': 1, 'best': 60, 'last_sc': 60, 'f1': 60}), ('ㄴ', PASS)], w=w, h=h)
        p.locator('.bkb[data-act=s1fd]').first.click(); p.wait_for_timeout(350); p.evaluate(BIG); g = p.evaluate(GEO); ok('%d 글자 130%% = 넘침 · 잘림 · 겹침 없음' % w, g['sw'] <= 0 and not any(g[k] for k in ('cut', 'hit')), g); shot(p, 'big_%d' % w, '#setGrp'); clean(c, p)


ALL = [('고르기', t_pick), ('화면', t_view), ('볼사람', t_who), ('누름', t_tap), ('겹침', t_race), ('줄', t_rows), ('끝', t_end), ('곁', t_side), ('학생으로', t_see), ('그대로', t_same), ('판면', t_geo), ('많이', t_many), ('고침', t_fix), ('웹킷', t_wk)]


def main():
    global URL, PW
    want = sys.argv[1:]; srv, URL = E.serve(REPO)
    for n, f in ALL:
        if want and n not in want:
            continue
        CUR[0] = n; t = time.time()
        try:
            if n == '학생으로':   # 제 브라우저를 따로 켬
                f(None)
            else:
                with sync_playwright() as pw:
                    PW = pw; br = getattr(pw, os.environ.get('HIS_FD_ENG') or 'chromium').launch(); f(br); br.close()
        except Exception:
            ok('끝까지 감', False, ' / '.join(x.strip() for x in traceback.format_exc().splitlines() if '_e2e' in x or 'Error' in x or 'waiting for' in x))
        print('%s · %d초' % (n, time.time() - t), flush=True)
    srv.shutdown()
    g = sum(1 for x in RES if x[2]); print('%d / %d' % (g, len(RES)))
    sys.exit(0 if g == len(RES) else 1)


if __name__ == '__main__':
    main()
