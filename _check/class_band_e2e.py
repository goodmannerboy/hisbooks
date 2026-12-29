# -*- coding: utf-8 -*-
"""GM1(12-23) 학생 앱 «시험까지 띠» · «장학마일리지 티어 한 줄» 시험 — 연습 서버 class-mock.js 만 · 운영 DB 0 · 헤드리스 Chromium
Usage:
  py -3 _check/class_band_e2e.py [--part a,b,c,d,e,f,g,h] [--base <손대기 전 사본 뿌리>] [--shots <폴더>]

a 첫 화면: 세트 0개 = 바탕과 DOM 같음 · 일정만 + 세트 = 누르는 카드 · 범위 카드는 글 그대로 · 모의고사 카드 = 띠 없음 · 70일 창 · 앞 시험 끝 다음 날부터 · 기기 보관
b 시험까지 화면: 고리 + 줄 카드(+ 강의 카드) · 칸 셈(30 넘는 세트) · 차례 · 접기 · 시험 날 · 읽어 주는 이름
c 세트를 열고 돌아옴(그 자리 · 뒤로) · 막 다 찬 띠가 한 번만 닫힘 · 움직임 줄이기
d 시험이 끝난 뒤 «마침» 카드(1~7일 · 8일째 없음 · 외운 어휘 0 · 다음 시험이 있으면 그 위)
e 40개보다 많은 세트(more) 마저 받기
f 미리 보기 · 동의 전 · 옛 서버(세트 · 일정 없음) = 0픽셀 · 나가기 = 기억 지움
g 티어 한 줄: 일간 · 월간 · 성적 · 값 없음 · «+» · 맨 위 티어 · 모르는 이름 · 과제가 늦게 와도 그대로
h 폭 320 · 390 · 1280 · 먹빛 · 넘침 · 누르는 자리(--shots 면 그림)
"""
import argparse, os, sys, traceback

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from playwright.sync_api import sync_playwright   # noqa: E402
import class_hk1_e2e as H   # noqa: E402  (serve · login · clean 틀)

T0 = '2026-12-20T20:10:20+09:00'
ok = H.ok

# 흉내 자료: 세트 줄 [id 끝 숫자, 종류, 제목, 올린 날, n, 외운, 맞힌 적] · 학교 일정 · 범위 줄
SEED = r'''(o) => {
  const d = LecMock.db(), who = o.who || 's1001|김하늘', sc = o.sc || '한빛여고';
  d.set = []; d.sprog = [];
  (o.sets || []).forEach((r) => {
    const id = '5e7a0000-0000-4000-8000-' + String(r[0]).padStart(12, '0'), items = [], cards = {}, kn = [], voc = r[1] === 'voc';
    for (let i = 1; i <= r[4]; i += 1) items.push(voc ? { k: 'k' + i, w: 'word' + i, m: '뜻' + i } : { k: 'k' + i, e: 'She reads ' + i + ' books.', m: '문장' + i });
    d.set.push({ id, kind: r[1], title: r[2], class_ids: ['c-g1a', 'c-none'], posted_on: r[3], hidden: false, items, n: items.length, pick: [], rec_n: null, made_by: 'Benjamin', created_at: r[3] + 'T21:00:00+09:00', updated_at: r[3] + 'T21:00:00+09:00' });
    for (let i = 1; i <= r[5] + r[6]; i += 1) { cards['k' + i] = i <= r[5] ? { s: 1, d: ['2026-12-01', '2026-12-02'], t: '2026-12-02' } : { s: 1, d: ['2026-12-02'], t: '2026-12-02' }; kn.push('k' + i); }
    if (r[5] + r[6]) d.sprog.push({ sid: who, set_id: id, cards, kn, tn: 1, f1: 50, last_sc: 1, best: 50, pass_at: null, sv_day: null, sv_n: 0, first_at: '2026-12-02T20:00:00+09:00', last_at: '2026-12-02T20:00:00+09:00' });
  });
  const pt = d.app['pt-etc'];
  if (o.exam !== undefined) { if (o.exam) pt.examSchool[sc] = Object.assign({ by: 'Joey', t: Date.now() + 1e9, on: 1 }, o.exam); else pt.examSchool[sc] = { del: 1, t: Date.now() + 1e9 }; }
  if (o.nat) pt.examNat = o.nat;
  if (!o.range) d.range = [];
  else d.range.forEach((x) => { if (o.exam && (x.rids || []).indexOf('s1001') >= 0) { x.exam_on = o.exam.date.replace(/\./g, '-'); x.end_on = (o.exam.end || o.exam.date).replace(/\./g, '-'); } });
  LecMock.save(d);
  if (o.band) localStorage.setItem('lec-band0', JSON.stringify(o.band));
}'''
EX = {'label': '2학기 기말고사', 'date': '2026.12.29'}
FIVE = [[1, 'voc', '올림포스 3강 단어', '2026-12-11', 18, 18, 0], [2, 'voc', '올림포스 4강 단어', '2026-12-14', 18, 17, 1], [3, 'voc', '올림포스 5강 단어', '2026-12-16', 18, 14, 0],
        [4, 'voc', '올림포스 6강 단어', '2026-12-18', 18, 6, 2], [5, 'voc', '올림포스 7강 단어', '2026-12-20', 18, 4, 2]]
SID = lambda n: '5e7a0000-0000-4000-8000-%012d' % n


DDAY = r"""(o) => { const d = LecMock.db(), pt = d.app['pt-etc'], t = Date.now() + 1e9;
  pt.examSchool['한빛여고'] = o.exam ? { by: 'Joey', t: t, on: 1, label: '2학기 기말고사', date: '2026.12.29' } : { del: 1, t: t };
  pt.examDday = o.dd ? { 'c-g1a': { label: '단어 시험', date: '2026.12.24', on: 1, t: t } } : {}; LecMock.save(d); }"""


def again(p):
    p.reload(wait_until='load')
    p.wait_for_selector('.top [data-act="me"]')
    p.wait_for_timeout(1300)


def home(br, url, seed=None, q='', name='김하늘', pin='1234', t0=T0, **kw):
    H.T0 = t0
    c, p = H.ctx(br, **kw)
    p.goto(url + 'class.html?demo=1&fake=1&t=1' + ('&' + q if q else ''), wait_until='load')
    if seed is not None:
        p.evaluate(SEED, seed)
    p.wait_for_selector('#lgName')
    p.fill('#lgName', name)
    p.fill('#lgPin', pin)
    p.wait_for_timeout(100)
    p.click('#lgBtn')
    for _ in range(80):
        if p.query_selector('[data-act="agree"]'):
            p.click('[data-act="agree"]')
            p.wait_for_timeout(300)
        if p.query_selector('.top [data-act="me"]') and not p.query_selector('[data-act="agree"]'):
            break
        p.wait_for_timeout(100)
    p.wait_for_timeout(900)
    return c, p


def settle(p):
    """화면 전환 사본이 다 없어질 때까지"""
    for _ in range(40):
        if not p.evaluate("() => !!document.querySelector('.g3u,.g3o,.g3n,.g3ov,.g3dk,.g5c,.lgc')"):
            break
        p.wait_for_timeout(50)
    p.wait_for_timeout(300)


def go(p):
    p.click('a.exam1')
    p.wait_for_selector('.rxm')
    settle(p)


BAR = '''(e) => { const b = e.querySelector('.bnb'); if (!b) return null; const c = [...b.querySelectorAll('i')]; const n = (k) => c.filter(x => x.classList.contains(k)).length;
  return b.classList.contains('z') ? 'z' : [c.length, n('d'), n('h')].join('/') + (b.classList.contains('cl') ? '/cl' : ''); }'''
ROWS = '() => [...document.querySelectorAll(".bnr")].map(r => [r.querySelector(".bnr-t").textContent, r.querySelector(".bnr-n").textContent, (%s)(r)])' % BAR
TXT = '(s) => { const e = document.querySelector(s); return e ? e.textContent : null; }'
APPH = "() => document.getElementById('app').innerHTML.replace(/\\s?style=\"[^\"]*\"/g, '')"


# ---------------------------------------------------------------- a
def part_a(br, url, o):
    # 세트 0개 = 바탕과 같음
    for nm, seed in [('일정만', {'exam': EX}), ('범위 있음', {'exam': EX, 'range': 1}), ('문법 · 구문만', {'exam': EX, 'sets': [[8, 'gram', '드릴', '2026-12-18', 6, 0, 0]]})]:
        out = []
        for u in ([url, o.base_url] if o.base_url else [url]):
            c, p = home(br, u, seed)
            out.append(p.evaluate(APPH))
            nz = p.evaluate("() => document.querySelectorAll('[class^=bn],[class*=\" bn\"]').length")
            H.clean(p, '세트 0개 · ' + nm)
            c.close()
            if u == url:
                ok('셀 세트 0개(%s) = 띠 부품 0' % nm, nz == 0, nz)
        if len(out) == 2:
            ok('셀 세트 0개(%s) = 바탕과 한 글자도 같음' % nm, out[0] == out[1], (len(out[0]), len(out[1])))
    # 일정만 + 세트
    c, p = home(br, url, {'exam': EX, 'sets': FIVE})
    ok('일정만 + 세트 = 누르는 카드 a.exam1.card(only 아님)', p.evaluate("() => { const e = document.querySelector('.exam1'); return [e.tagName, e.className, e.getAttribute('href')]; }") == ['A', 'exam1 card', '#rng'], p.evaluate("() => document.querySelector('.exam1').outerHTML.slice(0, 200)"))
    ok('첫 줄 · 둘째 줄', [p.evaluate(TXT, '.exam1 .l1'), p.evaluate(TXT, '.exam1 .l2')] == ['2학기 기말 · 12.29(화)', '외운 어휘 59 / 90'], [p.evaluate(TXT, '.exam1 .l1'), p.evaluate(TXT, '.exam1 .l2')])
    ok('읽어 주는 이름', '외운 어휘 59 / 90' in p.get_attribute('.exam1', 'aria-label'), p.get_attribute('.exam1', 'aria-label'))
    ok('꺾쇠 있음(그림 · 14칸)', p.evaluate("() => { const s = getComputedStyle(document.querySelector('.exam1'), '::after'); return [s.width, s.webkitMaskImage.slice(0, 14), s.backgroundColor !== 'rgba(0, 0, 0, 0)']; }") == ['14px', 'url("data:imag', True])
    bd = p.evaluate("() => Object.values(JSON.parse(localStorage.getItem('lec-band0') || '{}'))")
    ok('기기 보관 = 학교 시험 칸 하나 {s: {on, end, p}} · 이름 · 열쇠 글 없음', len(bd) == 1 and list(bd[0]) == ['s'] and bd[0]['s']['on'] == '2026-12-29' and bd[0]['s']['end'] == '2026-12-29' and not bd[0]['s']['p'] and '하늘' not in str(bd), bd)
    H.clean(p, '일정만 + 세트')
    c.close()
    # 범위 있는 카드 = 글 그대로
    c, p = home(br, url, {'exam': EX, 'range': 1, 'sets': FIVE})
    ok('범위 카드는 글 그대로', p.evaluate(TXT, '.exam1 .l2').startswith('범위 4편 중'), p.evaluate(TXT, '.exam1 .l2'))
    c.close()
    # 모의고사가 첫 카드
    c, p = home(br, url, {'exam': None, 'nat': {'m': {'label': '12월 모의고사', 'date': '2026.12.28', 'on': 1, 't': 9e12}}, 'sets': FIVE})
    ok('모의고사가 첫 카드 = 띠 없음(일정만 카드 그대로)', p.evaluate("() => document.querySelector('.exam1').className") == 'exam1 card only' and p.evaluate(TXT, '.exam1 .l2') is None, p.evaluate(TXT, '.exam1 .mn'))
    p.evaluate("() => { location.hash = '#rng'; }")
    p.wait_for_timeout(500)
    ok('모의고사: 주소로 와도 목록', p.query_selector('.rxm') is None and p.evaluate('() => location.hash') == '')
    H.clean(p, '모의고사')
    c.close()
    # 70일 창 · 시험 끝 - 1
    c, p = home(br, url, {'exam': {'label': '2학기 기말고사', 'date': '2026.12.20', 'end': '2026.12.23'}, 'sets': [
        [1, 'voc', '71일 전', '2026-10-10', 10, 10, 0], [2, 'voc', '70일 전', '2026-10-11', 10, 3, 0], [3, 'voc', '시험 중 오늘', '2026-12-20', 10, 1, 0]]})
    ok('70일 창: 71일 전 빠짐 · 70일 전 · 시험 중 세트 듦', p.evaluate(TXT, '.exam1 .l2') == '외운 어휘 4 / 20', p.evaluate(TXT, '.exam1 .l2'))
    c.close()
    c, p = home(br, url, {'exam': {'label': '2학기 기말고사', 'date': '2026.12.20'}, 'sets': [[1, 'voc', '어제', '2026-12-19', 10, 2, 0], [2, 'voc', '시험 끝 날', '2026-12-20', 10, 5, 0]]})
    ok('시험 끝 날 올린 세트는 안 셈', p.evaluate(TXT, '.exam1 .l2') == '외운 어휘 2 / 10', p.evaluate(TXT, '.exam1 .l2'))
    ok('시험 날 고리', p.evaluate(TXT, '.exam1 .d') in ('시험 중', 'D-DAY'), p.evaluate(TXT, '.exam1 .d'))
    # 앞 시험 끝 다음 날부터: 이 폰이 앞 시험을 기억함
    k = p.evaluate("() => Object.keys(JSON.parse(localStorage.getItem('lec-band0')))[0]")
    c.close()
    c, p = home(br, url, {'exam': EX, 'sets': [[1, 'voc', '앞 시험 단어', '2026-12-12', 10, 9, 0], [2, 'voc', '앞 시험 끝 날', '2026-12-15', 10, 9, 0], [3, 'voc', '새 단어', '2026-12-16', 10, 4, 0]]})
    k = p.evaluate("() => Object.keys(JSON.parse(localStorage.getItem('lec-band0')))[0]")
    ok('기억이 없으면 셋 다 셈', p.evaluate(TXT, '.exam1 .l2') == '외운 어휘 22 / 30', p.evaluate(TXT, '.exam1 .l2'))
    p.evaluate("(k) => localStorage.setItem('lec-band0', JSON.stringify({ [k]: { s: { on: '2026-12-14', end: '2026-12-15', p: '' } }, x1: { on: '2026-01-01', end: '2026-01-02', p: '' }, x2: { on: '2026-01-01', end: '2026-01-02', p: '' }, x3: { on: '2026-01-01', end: '2026-01-02', p: '' }, x4: { on: '2026-01-01', end: '2026-01-02', p: '' } }))", k)
    p.reload(wait_until='load')
    p.wait_for_selector('.exam1')
    p.wait_for_timeout(1200)
    ok('앞 시험 끝 다음 날부터 셈', p.evaluate(TXT, '.exam1 .l2') == '외운 어휘 4 / 10', p.evaluate(TXT, '.exam1 .l2'))
    b = p.evaluate("(k) => { const o = JSON.parse(localStorage.getItem('lec-band0')); return [Object.keys(o).length, o[k]]; }", k)
    ok('보관 = p 에 앞 시험 끝 · 넷까지', b[0] == 4 and b[1] and b[1]['s']['on'] == '2026-12-29' and b[1]['s']['p'] == '2026-12-15', b)
    # 시험 날짜만 고침(안 끝난 채) = p 그대로
    p.evaluate("(o) => { const d = LecMock.db(); d.app['pt-etc'].examSchool['한빛여고'].date = '2026.12.30'; LecMock.save(d); }", None)
    p.reload(wait_until='load')
    p.wait_for_selector('.exam1')
    p.wait_for_timeout(1200)
    b = p.evaluate("(k) => JSON.parse(localStorage.getItem('lec-band0'))[k].s", k)
    ok('날짜만 고치면 앞 시험 기억 그대로', b['on'] == '2026-12-30' and b['p'] == '2026-12-15', b)
    # 지난 목록(snap) → 진짜 목록: 다시 열어도 같음
    ok('다시 열어도 카드 하나', p.evaluate("() => document.querySelectorAll('.exam1').length") == 1)
    H.clean(p, '앞 시험')
    c.close()

    # A1 외운 어휘 0 = 0 을 쓰지 않음
    c, p = home(br, url, {'exam': EX, 'sets': [[1, 'voc', 'A', '2026-12-16', 18, 0, 3], [2, 'voc', 'B', '2026-12-18', 36, 0, 0]]})
    ok('외운 것 0 = 첫 화면 «어휘 54개»', p.evaluate(TXT, '.exam1 .l2') == '어휘 54개' and '어휘 54개' in p.get_attribute('.exam1', 'aria-label') and '0 /' not in p.inner_text('#app'), p.evaluate(TXT, '.exam1 .l2'))
    go(p)
    ok('외운 것 0 = 시험까지 화면 합계 · 줄도 개수만', p.evaluate(TXT, '.ex-w') == '어휘 54개' and [x[1] for x in p.evaluate(ROWS)] == ['18개', '36개'], [p.evaluate(TXT, '.ex-w'), p.evaluate(ROWS)])
    ok('외운 것 0 = 읽어 주는 이름에도 0 없음', p.get_attribute('.bnr >> nth=0', 'aria-label') == '12월 16일 · A · 18개', p.get_attribute('.bnr >> nth=0', 'aria-label'))
    H.clean(p, '외운 것 0')
    c.close()
    c, p = home(br, url, {'exam': EX, 'sets': [[1, 'voc', 'A', '2026-12-16', 18, 1, 0], [2, 'voc', 'B', '2026-12-18', 36, 0, 0]]})
    go(p)
    ok('외운 것 1 = 예전 꼴 그대로', p.evaluate(TXT, '.ex-w') == '외운 어휘 1 / 54' and [x[1] for x in p.evaluate(ROWS)] == ['1 / 18', '36개'], [p.evaluate(TXT, '.ex-w'), p.evaluate(ROWS)])
    c.close()
    # A2 반 D-day 가 학교 시험 앞에 낌: 합계가 줄지 않고 마침 카드도 없음
    c, p = home(br, url, {'exam': EX, 'sets': FIVE})
    k = p.evaluate("() => Object.keys(JSON.parse(localStorage.getItem('lec-band0')))[0]")
    p.evaluate(DDAY, {'exam': 0, 'dd': 1})
    again(p)
    ok('반 D-day 가 카드 = 그 띠', p.evaluate(TXT, '.exam1 .l2') == '외운 어휘 59 / 90' and '단어 시험' in p.evaluate(TXT, '.exam1 .l1'), p.evaluate(TXT, '.exam1'))
    b = p.evaluate("(k) => JSON.parse(localStorage.getItem('lec-band0'))[k]", k)
    ok('보관 = 학교 · 반 D-day 따로', b['s']['on'] == '2026-12-29' and b['c']['on'] == '2026-12-24', b)
    p.clock.run_for(5 * 86400000)
    again(p)
    ok('D-day 가 지난 뒤(학교 시험 없음) = 마침 카드', p.evaluate("() => document.querySelectorAll('.bnc').length") == 1 and p.query_selector('.exam1') is None, p.evaluate(TXT, '.bnc'))
    p.evaluate(DDAY, {'exam': 1, 'dd': 1})
    again(p)
    ok('D-day 가 지났고 학교 시험이 남음 = 합계 그대로 59 / 90 · 마침 카드 없음', p.evaluate(TXT, '.exam1 .l2') == '외운 어휘 59 / 90' and p.query_selector('.bnc') is None, [p.evaluate(TXT, '.exam1'), p.evaluate(TXT, '.bnc')])
    b = p.evaluate("(k) => JSON.parse(localStorage.getItem('lec-band0'))[k]", k)
    ok('학교 칸의 앞 시험 = 여전히 없음', b['s']['on'] == '2026-12-29' and not b['s']['p'], b)
    H.clean(p, '반 D-day 가 낌')
    c.close()
    # 반 D-day 의 앞 시험 = 학교 시험 · 반 D-day 가운데 가장 늦게 끝난 것
    c, p = home(br, url, {'exam': None, 'sets': FIVE})
    p.evaluate(DDAY, {'exam': 0, 'dd': 1})
    again(p)
    k = p.evaluate("() => Object.keys(JSON.parse(localStorage.getItem('lec-band0')))[0]")
    p.evaluate("(k) => localStorage.setItem('lec-band0', JSON.stringify({ [k]: { s: { on: '2026-12-15', end: '2026-12-16', p: '' }, c: { on: '2026-12-11', end: '2026-12-11', p: '' } } }))", k)
    again(p)
    ok('반 D-day = 학교 시험 끝(12.16) 다음 날부터', p.evaluate(TXT, '.exam1 .l2') == '외운 어휘 10 / 36', p.evaluate(TXT, '.exam1 .l2'))
    c.close()


# ---------------------------------------------------------------- b
def part_b(br, url, o):
    c, p = home(br, url, {'exam': EX, 'sets': FIVE})
    go(p)
    ok('일정만 시험의 화면 = 고리 + 줄 카드만', p.evaluate("() => [!!document.querySelector('.rxm .rg56'), !!document.querySelector('.bnl'), !!document.querySelector('.rgo'), !!document.querySelector('.rsr'), document.querySelectorAll('.rlc').length]") == [True, True, False, False, 0])
    ok('고리 옆 글', p.evaluate("() => [...document.querySelectorAll('.rxm .ex > *')].map(x => x.textContent)") == ['2학기 기말', '12.29(화)', '외운 어휘 59 / 90'], p.evaluate("() => [...document.querySelectorAll('.rxm .ex > *')].map(x => x.textContent)"))
    r = p.evaluate(ROWS)
    ok('줄 차례: 안 끝난 것(이른 것부터) → 다 외운 것 · 칸', r == [['12.14 올림포스 4강 단어', '17 / 18', '18/17/1'], ['12.16 올림포스 5강 단어', '14 / 18', '18/14/0'], ['12.18 올림포스 6강 단어', '6 / 18', '18/6/2'], ['12.20 올림포스 7강 단어', '4 / 18', '18/4/2'], ['12.11 올림포스 3강 단어', '다 외웠어요', 'z']], r)
    ok('읽어 주는 이름', p.get_attribute('.bnr >> nth=2', 'aria-label') == '12월 18일 · 올림포스 6강 단어 · 18개 가운데 6개 외움', p.get_attribute('.bnr >> nth=2', 'aria-label'))
    ok('띠 = aria-hidden', p.evaluate("() => [...document.querySelectorAll('.bnb')].every(b => b.getAttribute('aria-hidden') === 'true')"))
    ok('줄 카드 아래 작은 글 한 줄(13/18 · ink2)', p.evaluate("() => { const e = document.querySelector('.bnl').nextElementSibling, s = getComputedStyle(e), t = document.createElement('i'); t.style.color = 'var(--ink2)'; document.body.append(t); const k = getComputedStyle(t).color; t.remove(); return [e.textContent, s.fontSize, s.lineHeight, s.color === k, e.offsetHeight]; }") == ['시험 포함, 다른 날 두 번 맞히면 외운 어휘예요.', '13px', '18px', True, 18], p.evaluate("() => document.querySelector('.bnl').nextElementSibling.outerHTML"))
    ok('줄 누를 자리 56 이상', p.evaluate("() => Math.min(...[...document.querySelectorAll('.bnr')].map(b => b.offsetHeight))") >= 56, p.evaluate("() => [...document.querySelectorAll('.bnr')].map(b => b.offsetHeight)"))
    ok('띠 높이 6 · 사이 2', p.evaluate("() => { const b = document.querySelector('.bnb'); return [b.offsetHeight, getComputedStyle(b).columnGap]; }") == [6, '2px'], p.evaluate("() => { const b = document.querySelector('.bnb'); return [b.offsetHeight, getComputedStyle(b).columnGap]; }"))
    p.click('.top [data-act="list"]')
    p.wait_for_selector('.exam1')
    settle(p)
    ok('‹ 목록 = 첫 화면으로', p.evaluate('() => location.hash') == '' and p.query_selector('.rxm') is None)
    H.clean(p, '일정만 화면')
    c.close()
    # 범위 영상도 있는 시험
    c, p = home(br, url, {'exam': EX, 'range': 1, 'sets': FIVE})
    go(p)
    ordr = p.evaluate("() => [...document.querySelector('.rxm').parentNode.children].map(e => e.className.split(' ')[0])")
    ok('범위 있는 시험 = 고리 → 줄 카드 → 단추 → 번호 찾기 → 강의', [x for x in ordr if x in ('rxm', 'card', 'bnl', 'bnc-n', 'rgo', 'rsr', 'rlcs')] in (['rxm', 'bnl', 'bnc-n', 'rgo', 'rsr', 'rlcs'], ['rxm', 'card', 'bnc-n', 'rgo', 'rsr', 'rlcs']), ordr)
    ok('채운 단추는 하나', p.evaluate("() => document.querySelectorAll('.rgo,.btn-fill').length") == 1)
    ok('강의 카드 그대로', p.evaluate("() => document.querySelectorAll('.rlc').length") == 4, p.evaluate("() => document.querySelectorAll('.rlc').length"))
    H.clean(p, '범위 화면')
    c.close()
    # 30 넘는 세트의 칸 셈 · 접기
    big = [[1, 'voc', 'A 60 가운데 1', '2026-12-01', 60, 1, 0], [2, 'voc', 'B 60 가운데 59', '2026-12-02', 60, 59, 1], [3, 'voc', 'C 60 다', '2026-12-03', 60, 60, 0], [4, 'voc', 'D 42 가운데 20 · 15', '2026-12-04', 42, 20, 15],
           [5, 'voc', 'E 31 가운데 0', '2026-12-05', 31, 0, 0], [6, 'voc', 'F 1', '2026-12-06', 1, 0, 1], [7, 'voc', 'G 30 가운데 29', '2026-12-07', 30, 29, 0], [8, 'voc', 'H 5 다', '2026-12-08', 5, 5, 0]]
    c, p = home(br, url, {'exam': EX, 'sets': big})
    go(p)
    r = p.evaluate(ROWS)
    ok('여섯 줄까지 · 접은 줄 하나', len(r) == 6 and p.evaluate(TXT, '.bnl .absln') == '지난 2개 더', (len(r), p.evaluate(TXT, '.bnl .absln')))
    p.click('.bnl .absln')
    p.wait_for_timeout(200)
    r = p.evaluate(ROWS)
    exp = {'A': '30/1/0', 'B': '30/29/1', 'C': 'z', 'D': '30/14/11', 'E': '30/0/0', 'F': '1/0/1', 'G': '30/29/0', 'H': 'z'}
    got = {x[0].split(' ')[1]: x[2] for x in r}
    ok('펼침 = 여덟 줄 · 칸 셈(30칸 비율 · 전부 외웠을 때만 다 참)', len(r) == 8 and got == exp, got)
    ok('접은 줄 사라짐', p.query_selector('.bnl .absln') is None)
    H.clean(p, '30 넘는 세트')
    c.close()
    # 시험 중(여러 날) · 시험 날
    c, p = home(br, url, {'exam': {'label': '2학기 기말고사', 'date': '2026.12.20', 'end': '2026.12.22'}, 'sets': FIVE[:3]})
    go(p)
    ok('시험 날 = 둘째 줄 그대로', p.evaluate(TXT, '.ex-w') == '외운 어휘 49 / 54', p.evaluate(TXT, '.rxm'))
    c.close()


# ---------------------------------------------------------------- c
KNOW = r'''(o) => { const d = LecMock.db(); d.sprog.forEach(p => { if (p.set_id === o.id) { for (let i = 1; i <= o.n; i += 1) { p.cards['k' + i] = { s: 1, d: ['2026-12-01', '2026-12-02'], t: '2026-12-02' }; if (p.kn.indexOf('k' + i) < 0) p.kn.push('k' + i); } } }); LecMock.save(d); }'''


def part_c(br, url, o):
    sets = FIVE + [[6, 'voc', '올림포스 8강 단어', '2026-12-19', 18, 2, 0]]
    for hv in (True, False):
        kw = {} if hv else {'name': '나빈칸', 'pin': '9090'}
        sd = {'exam': EX, 'sets': sets} if hv else {'exam': None, 'sets': sets, 'who': 's3001|나빈칸'}
        if not hv:
            continue
        c, p = home(br, url, sd, h=560, **kw)
        go(p)
        p.evaluate('() => window.scrollTo(0, 120)')
        p.wait_for_timeout(200)
        y = p.evaluate('() => window.pageYOffset')
        p.click('.bnr[data-id="%s"]' % SID(4))
        p.wait_for_selector('.shd')
        p.wait_for_timeout(500)
        ok('줄을 누르면 그 세트', '올림포스 6강 단어' in p.inner_text('#app') and p.evaluate('() => location.hash').startswith('#s='), p.evaluate('() => location.hash'))
        p.click('.shd [data-act="s1back"]')
        p.wait_for_selector('.rxm')
        p.wait_for_timeout(500)
        ok('«‹ 목록» = 시험까지 화면 그 자리', p.evaluate('() => [location.hash, window.pageYOffset]') == ['#rng', y], [p.evaluate('() => [location.hash, window.pageYOffset]'), y])
        # 기기 «뒤로»
        p.click('.bnr[data-id="%s"]' % SID(4))
        p.wait_for_selector('.shd')
        p.wait_for_timeout(400)
        p.go_back()
        p.wait_for_selector('.rxm')
        p.wait_for_timeout(500)
        ok('기기 «뒤로» = 시험까지 화면 그 자리', p.evaluate('() => [location.hash, window.pageYOffset]') == ['#rng', y], p.evaluate('() => [location.hash, window.pageYOffset]'))
        p.go_back()
        p.wait_for_selector('.exam1')
        settle(p)
        ok('한 번 더 «뒤로» = 첫 화면', p.evaluate('() => location.hash') == '' and p.query_selector('.rxm') is None)
        # 첫 화면에서 연 세트는 예전처럼 첫 화면으로
        p.click('.s1t')
        p.wait_for_selector('.shd')
        p.wait_for_timeout(400)
        p.click('.shd [data-act="s1back"]')
        p.wait_for_selector('.exam1')
        p.wait_for_timeout(500)
        ok('첫 화면에서 연 세트 = 첫 화면으로', p.query_selector('.rxm') is None and p.evaluate('() => location.hash') == '')
        H.clean(p, '드나들기')
        c.close()
    # 막 다 참: 닫힘 한 번
    for red in (False, True):
        c, p = home(br, url, {'exam': EX, 'sets': FIVE}, reduce=red)
        go(p)
        p.click('.bnr[data-id="%s"]' % SID(2))
        p.wait_for_selector('.shd')
        p.wait_for_timeout(300)
        p.evaluate(KNOW, {'id': SID(2), 'n': 18})
        p.evaluate("() => { window.__cl = []; new MutationObserver(() => { const b = document.querySelector('.bnr[data-id$=\"000000000002\"] .bnb'); if (b) window.__cl.push(b.className + '|' + b.getAnimations({ subtree: false }).length); }).observe(document.getElementById('app'), { childList: true }); }")
        p.click('[data-act="s1mem"]')
        p.wait_for_timeout(500)
        p.evaluate("() => { const f = document.getElementById('vCard'); if (f) f.click(); }")
        p.wait_for_timeout(300)
        p.click('[data-act="s1yes"]')   # 하나라도 표시해야 목록을 새로 받음
        p.wait_for_timeout(300)
        p.click('.shd [data-act="s1back"]')
        p.wait_for_selector('.rxm')
        first = p.evaluate('() => window.__cl')
        p.wait_for_timeout(700)
        r = {x[0]: x[1:] for x in p.evaluate(ROWS)}
        ok('막 다 참(줄이기 %s): 글 «다 외웠어요»' % red, r.get('12.14 올림포스 4강 단어', [''])[0] == '다 외웠어요', r)
        ok('막 다 참(줄이기 %s): 닫힘 %s' % (red, '바로' if red else '420ms 한 번'), bool(first) and (first[-1].startswith('bnb z') if red else ' cl' in first[-1] and not first[-1].endswith('|0')), first)
        ok('닫힌 뒤 사이 0', p.evaluate("() => { const b = document.querySelector('.bnr[data-id$=\"000000000002\"] .bnb'); return b.classList.contains('z') || getComputedStyle(b).columnGap === '0px'; }"))
        p.click('.top [data-act="list"]')
        p.wait_for_selector('.exam1')
        settle(p)
        go(p)
        r = {x[0]: x[2] for x in p.evaluate(ROWS)}
        ok('다시 들어오면 처음부터 닫힌 꼴', r.get('12.14 올림포스 4강 단어') == 'z', r)
        H.clean(p, '닫힘')
        c.close()


# ---------------------------------------------------------------- d
WEIRD = """(() => { let real; Object.defineProperty(window, 'Lec', { configurable: true, get() { return real; }, set(x) { real = x; if (!x || x.__w) return; x.__w = 1; let cur = x.rpc;
  Object.defineProperty(x, 'rpc', { configurable: true, set(f) { cur = f; }, get() { return function (fn) { const q = cur.apply(this, arguments); if (fn !== 'lec_range_me') return q;
    return Promise.resolve(q).then((r) => { if (r && typeof r === 'object') { window.__hit = (window.__hit || 0) + 1; Object.defineProperty(r, 'sched', { configurable: true, get() { throw new Error('weird sched'); } }); } return r; }); }; } }); } }); })()"""


def part_d(br, url, o):
    FIN = [[1, 'voc', 'A', '2026-12-11', 18, 18, 0], [2, 'voc', 'B', '2026-12-14', 18, 18, 0], [3, 'voc', 'C', '2026-12-16', 18, 16, 1]]
    for day, want in [('2026-12-29', 0), ('2026-12-30', 1), ('2027-01-05', 1), ('2027-01-06', 0)]:
        c, p = home(br, url, {'exam': EX, 'sets': FIN}, t0=day + 'T20:10:20+09:00')
        n = p.evaluate("() => document.querySelectorAll('.bnc').length")
        ok('%s = 마침 카드 %d' % (day, want), n == want, n)
        if day == '2026-12-30':
            ok('마침 카드 글', [p.evaluate(TXT, x) for x in ('.bnf-d', '.bnf-t', '.bnf-s', '.bnc-n')] == ['12.29(화)', '2학기 기말 마침', '외운 어휘 52개', '다음 시험 날짜가 정해지면 다시 시작돼요.'], p.evaluate(TXT, '.bnc'))
            ok('세트마다 띠 · 다 못 외운 세트는 외운 만큼', p.evaluate("() => [...document.querySelectorAll('.bnf-b > i')].map(e => Math.round(e.firstElementChild.offsetWidth * 100 / e.offsetWidth))") == [100, 100, 89], p.evaluate("() => [...document.querySelectorAll('.bnf-b > i')].map(e => Math.round(e.firstElementChild.offsetWidth * 100 / e.offsetWidth))"))
            ok('누르는 것 아님', p.evaluate("() => !document.querySelector('.bnc a,.bnc button,.bnc [data-act]') && !document.querySelector('.bnc').closest('a,button')"))
            ok('시험 카드 없음', p.query_selector('.exam1') is None)
            p.evaluate("() => { location.hash = '#rng'; }")
            p.wait_for_timeout(500)
            ok('끝난 시험의 화면은 안 열림', p.query_selector('.rxm') is None and p.query_selector('.bnc') is not None)
        H.clean(p, day)
        c.close()
    c, p = home(br, url, {'exam': EX, 'sets': [[1, 'voc', 'A', '2026-12-11', 18, 0, 9]]}, t0='2026-12-30T20:10:20+09:00')
    ok('외운 어휘 0 = 카드 없음', p.query_selector('.bnc') is None)
    c.close()
    c, p = home(br, url, {'exam': EX, 'sets': FIN + [[4, 'voc', 'D', '2026-12-18', 18, 0, 5]]}, t0='2026-12-30T20:10:20+09:00')
    ok('외운 것 0 인 세트 = 마침 카드에 줄 없음', p.evaluate("() => document.querySelectorAll('.bnf-b > i').length") == 3 and p.evaluate(TXT, '.bnf-s') == '외운 어휘 52개', p.evaluate("() => document.querySelectorAll('.bnf-b > i').length"))
    c.close()
    # 다음 시험(모의고사)이 이미 있음 = 그 위 · 작은 글 없음
    c, p = home(br, url, {'exam': {'label': '2학기 기말고사', 'date': '2026.12.28', 'end': '2026.12.29'}, 'sets': FIN, 'nat': {'m': {'label': '1월 모의고사', 'date': '2027.01.08', 'on': 1, 't': 9e12}}}, t0='2026-12-30T20:10:20+09:00')
    ok('다음 시험 카드 위 · 작은 글 없음', p.evaluate("() => { const b = document.querySelector('.bnc'), e = document.querySelector('.exam1'); return !!b && !!e && !!(b.compareDocumentPosition(e) & 4) && !b.querySelector('.bnc-n'); }"), p.evaluate(TXT, '.bnc'))
    ok('여러 날 시험 = 첫날~끝날', p.evaluate(TXT, '.bnf-d') == '12.28(월)~12.29(화)', p.evaluate(TXT, '.bnf-d'))
    for w in (390, 768, 1024, 1366):   # 12-29 마침 카드는 맨 위 한 줄 · 큰 그림은 안 잘림
        p.set_viewport_size({'width': w, 'height': 900})
        p.wait_for_timeout(200)
        g = p.evaluate("() => { const R = (s) => { const r = document.querySelector(s).getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom].map((v) => Math.round(v * 10) / 10); }; return { t: R('.tdy'), b: R('.bnc'), e: document.querySelector('.exw') ? R('.exw') : R('.exam1'), h: R('.hero'), a: R('.hero .art') }; }")
        gap = min(g['e'][1], g['h'][1]) - g['b'][3]
        ok('%d 마침 카드 = 맨 위 한 줄 · 아래 카드와 16 이상 · 그림 16:9' % w, abs(g['b'][2] - g['b'][0] - (g['t'][2] - g['t'][0])) < 2 and 15.5 <= gap <= 25 and abs((g['a'][2] - g['a'][0]) / (g['a'][3] - g['a'][1]) - 16 / 9) < .04, g)
    H.clean(p, '다음 시험')
    c.close()
    # 서버 일정 값이 읽으면 던져도(D1 방어) 첫 화면 그대로 · 콘솔 오류 0
    c, p = home(br, url, {'exam': EX, 'sets': FIN}, t0='2026-12-30T20:10:20+09:00')
    p.add_init_script(WEIRD)
    p.reload(wait_until='load')
    p.wait_for_selector('.top [data-act="me"]')
    p.wait_for_timeout(1500)
    ok('일정 값이 던짐 = 마침 카드 없음 · 첫 화면 그대로', p.evaluate("() => [window.__hit > 0, !document.querySelector('.bnc'), document.querySelectorAll('.bkw').length > 0]") == [True, True, True], p.evaluate("() => window.__hit"))
    H.clean(p, '일정 값이 던짐')
    c.close()


# ---------------------------------------------------------------- e
def part_e(br, url, o):
    many = [[100 + i, 'voc' if i % 2 else 'gram', '세트 %d' % i, '2026-12-%02d' % (20 - i // 5), 6, 6 if i % 2 else 0, 0] for i in range(50)]
    want = sum(1 for m in many if m[1] == 'voc')
    c, p = home(br, url, {'exam': EX, 'sets': many})
    ok('덜 받음 = 첫 화면에 합계 없음 · 누르는 카드', p.evaluate(TXT, '.exam1 .l2') is None and p.evaluate("() => document.querySelector('.exam1').tagName") == 'A', p.evaluate(TXT, '.exam1'))
    p.evaluate("() => { window.__more = 0; const f = Lec.setMore; Lec.setMore = function () { window.__more += 1; return f.apply(this, arguments); }; }")
    go(p)
    p.wait_for_timeout(1200)
    ok('띠 화면을 열 때 마저 받음 → 합계', p.evaluate(TXT, '.ex-w') == '외운 어휘 %d / %d' % (want * 6, want * 6), p.evaluate(TXT, '.ex-w'))
    ok('마저 받기 한 번', p.evaluate('() => window.__more') == 1, p.evaluate('() => window.__more'))
    p.click('.top [data-act="list"]')
    p.wait_for_selector('.exam1')
    settle(p)
    ok('받은 뒤 첫 화면에도 합계', p.evaluate(TXT, '.exam1 .l2') == '외운 어휘 %d / %d' % (want * 6, want * 6), p.evaluate(TXT, '.exam1 .l2'))
    ok('목록의 세트는 펼쳐지지 않음', p.evaluate("() => document.querySelectorAll('.s1t').length") == 4, p.evaluate("() => document.querySelectorAll('.s1t').length"))
    # A10 더 받은 세트는 앱을 연 동안 기억: 다시 드나듦 · 날이 바뀜 · 자녀를 바꿨다 옴 = 다시 부르지 않음
    go(p)
    ok('다시 들어가도 안 부름', p.evaluate('() => window.__more') == 1, p.evaluate('() => window.__more'))
    p.click('.top [data-act="list"]')
    p.wait_for_selector('.exam1')
    settle(p)
    p.click('.top [data-act="me"]')
    p.wait_for_selector('#pwaSheet .msh')
    p.wait_for_timeout(500)
    p.click('[data-act="kidadd"]')
    H.login(p, '이바다', '2345')
    p.wait_for_timeout(900)
    n1 = p.evaluate('() => window.__more')
    p.click('.top [data-act="me"]')
    p.wait_for_selector('#pwaSheet .msh')
    p.wait_for_timeout(500)
    p.click('[data-act="kid"]')
    p.wait_for_timeout(2500)
    ok('자녀를 바꿨다 와도 합계 그대로 · 안 부름', p.evaluate(TXT, '.exam1 .l2') == '외운 어휘 %d / %d' % (want * 6, want * 6) and p.evaluate('() => window.__more') == n1 == 1, [p.evaluate(TXT, '.exam1 .l2'), n1, p.evaluate('() => window.__more')])
    go(p)
    ok('바꿨다 온 뒤 시험까지 화면도 안 부름', p.evaluate(TXT, '.ex-w') == '외운 어휘 %d / %d' % (want * 6, want * 6) and p.evaluate('() => window.__more') == 1, p.evaluate('() => window.__more'))
    p.click('.bnr >> nth=0')
    p.wait_for_selector('.shd')
    p.wait_for_timeout(400)
    p.click('[data-act="s1mem"]')
    p.wait_for_timeout(500)
    p.evaluate("() => { const f = document.getElementById('vCard'); if (f) f.click(); }")
    p.wait_for_timeout(300)
    p.click('[data-act="s1yes"]')
    p.wait_for_timeout(300)
    p.click('.shd [data-act="s1back"]')
    p.wait_for_selector('.zst'); p.wait_for_timeout(400); p.click('.shd [data-act="s1back"]')   # SP1: 외우기 → 세트 첫 화면 → 시험까지
    p.wait_for_selector('.rxm')
    p.wait_for_timeout(1500)
    ok('단어를 하고 돌아오면 새로 받음(한 번)', p.evaluate('() => window.__more') == 2 and p.evaluate(TXT, '.ex-w').endswith('/ %d' % (want * 6)), [p.evaluate('() => window.__more'), p.evaluate(TXT, '.ex-w')])
    H.clean(p, 'more')
    c.close()
    # 못 받음 = 받은 것만 · 합계 없음 · 되풀이 안 함
    c, p = home(br, url, {'exam': EX, 'sets': many})
    p.evaluate("() => { window.__more = 0; Lec.setMore = function () { window.__more += 1; return Promise.resolve({ ok: false, err: 'network' }); }; }")
    go(p)
    p.wait_for_timeout(1500)
    ok('마저 못 받음 = 줄은 보이고 합계 없음 · 한 번만', p.evaluate(TXT, '.ex-w') is None and len(p.evaluate(ROWS)) == 6 and p.evaluate('() => window.__more') == 1, [p.evaluate(TXT, '.ex-w'), p.evaluate('() => window.__more')])
    H.clean(p, 'more 실패')
    c.close()
    # 덜 받았어도 가장 오래된 것이 창 앞이면 다 받은 것
    old = [[100 + i, 'voc', '세트 %d' % i, '2026-12-19' if i < 5 else '2026-09-01', 6, 6, 0] for i in range(50)]
    c, p = home(br, url, {'exam': EX, 'sets': old})
    ok('창 앞까지 받았으면 more 가 있어도 합계', p.evaluate(TXT, '.exam1 .l2') == '외운 어휘 30 / 30', p.evaluate(TXT, '.exam1 .l2'))
    c.close()


# ---------------------------------------------------------------- f
def part_f(br, url, o):
    # 동의 전
    c, p = H.ctx(br)
    p.goto(url + 'class.html?demo=1&fake=1&t=1&jn=1', wait_until='load')
    p.evaluate(SEED, {'exam': EX, 'sets': FIVE})
    p.fill('#lgName', '김하늘')
    p.fill('#lgPin', '1234')
    p.click('#lgBtn')
    p.wait_for_selector('[data-act="agree"]')
    p.wait_for_timeout(700)
    ok('동의 전 = 부품 0 · 기기 보관 0', p.evaluate("() => [document.querySelectorAll('[class^=bn],.jrc-v').length, localStorage.getItem('lec-band0')]") == [0, None])
    c.close()
    # 옛 서버: 세트 함수 없음 · 일정 없음
    for q, nm in [('noset=1', '세트 함수 없음'), ('nosched=1', '일정 없음(D1 앞)'), ('norange=1', '범위 함수 없음')]:
        out = []
        for u in ([url, o.base_url] if o.base_url else [url]):
            c, p = home(br, u, {'exam': EX, 'sets': FIVE, 'range': 1}, q=q)
            out.append(p.evaluate(APPH))
            if u == url:
                ok('옛 서버(%s) = 부품 0' % nm, p.evaluate("() => document.querySelectorAll('[class^=bn]').length") == 0)
                H.clean(p, nm)
            c.close()
        if len(out) == 2:
            ok('옛 서버(%s) = 바탕과 한 글자도 같음' % nm, out[0] == out[1], (len(out[0]), len(out[1])))
    # 나가기 = 기억 지움
    c, p = home(br, url, {'exam': EX, 'sets': FIVE})
    ok('나가기 전 = 보관 있음', p.evaluate("() => !!localStorage.getItem('lec-band0')"))
    p.click('[data-act="me"]')
    p.wait_for_timeout(600)
    p.click('[data-act="logout"]')   # 두 번 눌러야 나감(12-22)
    p.wait_for_timeout(700)
    p.click('[data-act="logout"]')
    p.wait_for_selector('#lgName')
    p.wait_for_timeout(300)
    ok('나가기 = 보관 지움', p.evaluate("() => localStorage.getItem('lec-band0')") is None)
    H.clean(p, '나가기')
    c.close()
    # 미리 보기
    c, p = home(br, url, {'exam': EX, 'sets': FIVE}, q='jn=1')
    n0 = p.evaluate("() => [document.querySelectorAll('.jrc-v').length, !!document.querySelector('a.exam1')]")
    p.evaluate("() => { window.__lecPvIn = true; localStorage.removeItem('lec-band0'); location.hash = '#j'; }")
    p.wait_for_selector('.jr-rep')
    p.evaluate("() => { location.hash = ''; }")
    p.wait_for_selector('.jrc')
    p.wait_for_timeout(600)
    ok('미리 보기 = 띠 · 티어 0 · 보관 안 씀', n0 == [1, True] and p.evaluate("() => [document.querySelectorAll('[class^=bn],.jrc-v').length, document.querySelectorAll('a.exam1').length, localStorage.getItem('lec-band0')]") == [0, 0, None], [n0, p.evaluate("() => [document.querySelectorAll('[class^=bn],.jrc-v').length, document.querySelectorAll('a.exam1').length, localStorage.getItem('lec-band0')]")])
    c.close()


# ---------------------------------------------------------------- g
TI = "() => { const e = document.querySelector('.jrc .jrc-x .jrc-v'); if (!e) return null; const i = e.querySelector('.ti-b i'), y = e.querySelector('.ti-y'); return [e.textContent.replace(/\\s+/g, ' ').trim(), i ? Number(i.style.getPropertyValue('--p')) : null, y ? y.getAttribute('src').slice(-8, -5) + (y.classList.contains('rb') ? ' 둥근 부분만' : '') : null]; }"

# 막대가 실제로 그려진 꼴: 찬 너비 비율 · 막대 높이 · 줄 높이 · 낮과 밤 그림이 서로 다른지
TB = r'''() => { const v = document.querySelector('.jrc .jrc-v'), b = v && v.querySelector('.ti-b'), i = b && b.querySelector('i'), d = document.documentElement; if (!b) return null;
  const g = () => [b, i].map(e => getComputedStyle(e).borderImageSource); const x = g(); d.classList.toggle('dk'); const y = g(); d.classList.toggle('dk');
  return [Math.round(i.offsetWidth / (b.offsetWidth - 4) * 100) / 100, i.offsetWidth, b.offsetHeight, v.offsetHeight, x.concat(y).every(s => /^url\("?data:image\/webp/.test(s)) && x[0] !== y[0] && x[1] !== y[1]]; }'''


def part_g(br, url, o):
    # 목업 일지는 새로고침하면 처음 값으로 돌아감 → 자료를 넣은 뒤 로그인(경우마다 새 창)
    st = {}
    c, p = home(br, url, None, q='jn=1')
    rows0 = p.evaluate("() => LecMock.jnRows().filter(x => x.kind === 'd').sort((a, b) => a.dk < b.dk ? 1 : -1)")   # 로그인 앞에는 null
    c.close()

    def body(b):
        if st:
            H.clean(st['p'], '티어')
            st['c'].close()
        c, p = H.ctx(br)
        p.goto(url + 'class.html?demo=1&fake=1&t=1&jn=1', wait_until='load')
        p.evaluate("([r, b]) => { r[0].body = Object.assign({}, r[0].body, b); LecMock.jn({ j: r }); }", [rows0, b])
        H.login(p)
        p.wait_for_selector('.jrc')
        p.wait_for_timeout(500)
        st.update(c=c, p=p)
        return p.evaluate(TI)
    T = lambda n: {'name': n, 'label': n, 'labelColor': '#000000'}
    r = body({'mileageTotal': '+128.4', 'tier': T('루비'), 'mileagePct': 94.666, 'nextMilestone': '다이아까지 1.6점 남았습니다.'})
    ok('일간 · «+» 뗌 · 막대 = 일지에 적힌 값 · 다음 메달 = 아홉째', r == ['장학마일리지 루비 128.4, 다이아까지 1.6', .947, 'm09'], r)
    b = st['p'].evaluate(TB)
    ok('막대가 그 값만큼 참 · 높이 12 · 줄 52 · 낮과 밤 그림이 따로', b and abs(b[0] - .947) <= .01 and b[2:] == [12, 52, True], b)
    b = st['p'].evaluate("() => { const y = document.querySelector('.ti-y'), w0 = document.querySelector('.ti-b').offsetWidth; y.onerror(); return [!!document.querySelector('.ti-y'), !!document.querySelector('.jrc-v.m .ti-m'), document.querySelector('.ti-b').offsetWidth > w0]; }")
    ok('다음 메달을 못 받으면 = 그 그림만 빠짐(막대가 넓어짐 · 지금 메달은 그대로)', b == [False, True, True], b)
    ok('단추가 읽어 주는 글에 듦 · 막대는 aria-hidden', '장학마일리지 루비 128.4, 다이아까지 1.6' in st['p'].evaluate("() => document.querySelector('.jrc').textContent.replace(/\\s+/g, ' ')") and st['p'].get_attribute('.ti-g', 'aria-hidden') == 'true')
    r = body({'mileageTotal': '+4.8', 'tier': T('스프라우트'), 'mileagePct': 48, 'nextMilestone': '루키까지 5.2점 남았습니다.'})
    ok('처음 티어', r == ['장학마일리지 스프라우트 4.8, 루키까지 5.2', .48, 'm02'], r)
    r = body({'mileageTotal': '+312', 'tier': T('히즈'), 'mileagePct': 24, 'nextMilestone': None})
    ok('맨 위 티어 = 오른쪽 글 · 다음 메달 없이 가득', r == ['장학마일리지 히즈 312', 1, None], r)
    r = body({'mileageTotal': '+77', 'tier': T('새이름'), 'nextMilestone': '루비까지 23점 남았습니다.'})
    ok('모르는 이름 = 막대 없이 글만', r == ['장학마일리지 새이름 77, 루비까지 23', None, None], r)
    r = body({'mileageTotal': '+77', 'tier': {'name': '에메랄드'}, 'mileagePct': 23.3, 'nextMilestone': '루비까지 23점 남았습니다.'})
    ok('label 없으면 name', r == ['장학마일리지 에메랄드 77, 루비까지 23', .233, 'm08'], r)
    r = body({'mileageTotal': '+35', 'tier': T('실버'), 'mileagePct': 140, 'nextMilestone': '골드까지 5점 남았습니다.'})
    ok('값이 넘치면 가득까지만 · 리본 메달은 둥근 부분만', r == ['장학마일리지 실버 35, 골드까지 5', 1, 'm05 둥근 부분만'], r)
    r = body({'mileageTotal': '+35', 'tier': T('실버'), 'mileagePct': None, 'nextMilestone': '골드까지 5점 남았습니다.'})
    ok('값이 없으면 막대 없이 글만', r == ['장학마일리지 실버 35, 골드까지 5', None, None], r)
    b = st['p'].evaluate("() => { const v = document.querySelector('.jrc-v'), c = document.querySelector('.jrc').getBoundingClientRect(), m = v.querySelector('.ti-m').getBoundingClientRect(); return [v.offsetHeight, m.bottom < c.bottom - 4]; }")
    ok('막대가 없어도 줄 52 · 메달이 카드 안', b == [52, True], b)
    r = body({'mileageTotal': '+35', 'tier': T('실버'), 'mileagePct': '50', 'nextMilestone': '골드까지 5점 남았습니다.'})
    ok('값이 글이면 막대 없이 글만', r == ['장학마일리지 실버 35, 골드까지 5', None, None], r)
    r = body({'mileageTotal': '+40', 'tier': T('골드'), 'mileagePct': 0, 'nextMilestone': '플래티넘까지 10점 남았습니다.'}); b = st['p'].evaluate(TB)
    ok('막 올라온 날(0) = 짧은 점 하나 · 비어 보이지 않음', r == ['장학마일리지 골드 40, 플래티넘까지 10', 0, 'm06'] and b[1] == 14, [r, b])
    for nm, b in [('합계 없음', {'mileageTotal': '', 'tier': T('루비'), 'nextMilestone': '다이아까지 1.6점 남았습니다.'}), ('티어 null', {'mileageTotal': '-3', 'tier': None, 'nextMilestone': '스프라우트까지 3점 남았습니다.'}),
                  ('합계가 글', {'mileageTotal': '모름', 'tier': T('루비'), 'nextMilestone': '다이아까지 1.6점 남았습니다.'}), ('다음 글을 못 읽음', {'mileageTotal': '+128.4', 'tier': T('루비'), 'nextMilestone': '곧 다이아'}),
                  ('맨 위 아닌데 다음 없음', {'mileageTotal': '+128.4', 'tier': T('루비'), 'nextMilestone': ''})]:
        r = body(b)
        ok('%s = 줄 없음' % nm, r is None and st['p'].query_selector('.jrc') is not None and st['p'].query_selector('.jrc.ti') is None, r)
    # 새 → 읽은 꼴
    r = body({'mileageTotal': '+128.4', 'tier': T('루비'), 'nextMilestone': '다이아까지 1.6점 남았습니다.'})
    p = st['p']
    a = p.evaluate("() => document.querySelector('.jrc').className")
    p.click('.jrc')
    p.wait_for_selector('.jr-rep .jr-card')
    p.wait_for_timeout(700)
    p.click('.top [data-act="list"]')
    p.wait_for_selector('.jrc')
    p.wait_for_timeout(600)
    b = p.evaluate("() => document.querySelector('.jrc').className")
    ok('새 · 읽은 두 꼴 모두', 'ti' in a.split() and 'rd' not in a.split() and 'ti' in b.split() and 'rd' in b.split() and p.evaluate(TI) == r, [a, b, p.evaluate(TI)])
    H.clean(p, '티어')
    st['c'].close()
    # 월간 · 성적이 가장 최근
    for kind in ('m', 'x'):
        c, p = H.ctx(br)
        p.goto(url + 'class.html?demo=1&fake=1&t=1&jn=1', wait_until='load')
        H.login(p)
        rows = p.evaluate("(k) => LecMock.jnRows().filter(x => x.kind === k)", kind)
        c.close()
        c, p = H.ctx(br)
        p.goto(url + 'class.html?demo=1&fake=1&t=1&jn=1', wait_until='load')
        p.evaluate("(r) => { r.forEach(x => { x.body = Object.assign({}, x.body, { mileageTotal: '+128.4', tier: { name: '루비', label: '루비' }, nextMilestone: '다이아까지 1.6점 남았습니다.' }); }); LecMock.jn({ j: r }); }", rows)
        H.login(p)
        ok('%s = 카드는 있고 티어 줄 없음' % ('월간' if kind == 'm' else '성적'), p.query_selector('.jrc') is not None and p.query_selector('.jrc-v') is None, p.evaluate(TXT, '.jrc'))
        H.clean(p, kind)
        c.close()
    # 과제 답이 늦게 와 글 칸을 갈아 끼움(hkCard) = 티어 줄 그대로
    c, p = home(br, url, None, q='jn=1&hk=1')
    ok('과제 카드에도 티어 줄 하나', p.evaluate("() => document.querySelectorAll('.jrc-v').length") == 1 and p.query_selector('.jrc.ti') is not None)
    p.wait_for_timeout(1200)
    ok('과제 답 뒤에도 그대로', p.evaluate("() => document.querySelectorAll('.jrc .jrc-x > .jrc-v').length") == 1)
    H.clean(p, 'hkCard')
    c.close()


# ---------------------------------------------------------------- h
OVER = r'''(sel) => { const o = []; const W = document.documentElement.clientWidth;
  document.querySelectorAll(sel).forEach(e => { const r = e.getBoundingClientRect(); if (r.width && (r.right > W + .5 || r.left < -.5)) o.push(e.className + ' ' + Math.round(r.left) + '~' + Math.round(r.right)); });
  if (document.documentElement.scrollWidth > W) o.push('page ' + document.documentElement.scrollWidth); return o; }'''
HIT = r'''() => { const a = document.querySelector('.ti-h'); if (!a) return 'no'; const r = [...a.children].filter(e => !e.classList.contains('sr')).map(e => e.getBoundingClientRect()).filter(x => x.width > 1); for (let i = 1; i < r.length; i += 1) if (r[i].left < r[i - 1].right - .5) return 'overlap'; return a.scrollWidth > a.clientWidth + 1 ? 'over' : r.length; }'''
RUBY = "() => { const r = LecMock.jnRows().filter(x => x.kind === 'd').sort((a, b) => a.dk < b.dk ? 1 : -1)[0]; LecMock.jnTouch({ kind: 'd', dk: r.dk, cls: r.cls }, { body: %s }); localStorage.removeItem('lec-feed0'); }"
B1 = "{ mileageTotal: '+128.4', tier: { name: '루비', label: '루비' }, nextMilestone: '다이아까지 1.6점 남았습니다.' }"
B2 = "{ mileageTotal: '+68.4', tier: { name: '플래티넘', label: '플래티넘' }, nextMilestone: '에메랄드까지 1.6점 남았습니다.' }"


def shot(p, o, nm, full=False):
    if o.shots:
        os.makedirs(o.shots, exist_ok=True)
        p.screenshot(path=os.path.join(o.shots, nm + '.png'), full_page=full)


def part_h(br, url, o):
    long = [list(x) for x in FIVE]
    long[2][2] = '아주 긴 제목의 올림포스 전국연합학력평가 기출문제집 영어독해 5강 단어'
    for w, dark, h in [(390, False, 844), (390, True, 844), (320, False, 700), (320, True, 700), (1280, False, 900)]:
        tag = '%d%s' % (w, '_먹빛' if dark else '')
        c, p = home(br, url, {'exam': EX, 'sets': long}, q='jn=1', w=w, h=h, dark=dark, fonts=bool(o.shots))
        p.evaluate(RUBY % (B2 if w == 320 else B1))
        p.reload(wait_until='load')
        p.wait_for_selector('.jrc')
        p.wait_for_timeout(1500)
        ok(tag + ' 첫 화면 넘침 0', not p.evaluate(OVER, '.jrc *,.exam1 *'), p.evaluate(OVER, '.jrc *,.exam1 *'))
        ok(tag + ' 티어 글 겹침 0', p.evaluate(HIT) in (1, 2, 3), p.evaluate(HIT))
        ok(tag + ' 티어 줄이 카드 안', p.evaluate("() => { const a = document.querySelector('.jrc').getBoundingClientRect(), b = document.querySelector('.jrc-v').getBoundingClientRect(), t = document.querySelector('.jrc-tb').getBoundingClientRect(); return b.bottom <= a.bottom - 6 && b.left >= a.left + 8 && b.right <= a.right - 8 && b.top >= t.bottom; }"))
        shot(p, o, '첫화면_' + tag)
        go(p)
        ok(tag + ' 띠 화면 넘침 0', not p.evaluate(OVER, '.rxm *,.bnl *'), p.evaluate(OVER, '.rxm *,.bnl *'))
        ok(tag + ' 제목 말줄임 한 줄', p.evaluate("() => Math.max(...[...document.querySelectorAll('.bnr')].map(b => b.offsetHeight))") <= 60)
        shot(p, o, '띠_' + tag)
        H.clean(p, tag)
        c.close()
        if w == 1280 or (w == 320 and dark):
            continue
        c, p = home(br, url, {'exam': EX, 'range': 1, 'sets': long[:3]}, w=w, h=h, dark=dark, fonts=bool(o.shots))
        go(p)
        shot(p, o, '띠_범위있음_' + tag)
        ok(tag + ' 범위 화면 넘침 0', not p.evaluate(OVER, '.rxm *,.bnl *,.rgo,.rsr'))
        c.close()
    for w, dark, h in [(390, False, 844), (390, True, 844), (320, False, 700), (1280, False, 900)]:
        tag = '%d%s' % (w, '_먹빛' if dark else '')
        c, p = home(br, url, {'exam': EX, 'sets': [[1, 'voc', 'A', '2026-12-11', 18, 18, 0], [2, 'voc', 'B', '2026-12-14', 18, 18, 0], [3, 'voc', 'C', '2026-12-16', 18, 18, 0], [4, 'voc', 'D', '2026-12-18', 18, 18, 0], [5, 'voc', 'E', '2026-12-21', 18, 16, 1]]},
                    q='jn=1', w=w, h=h, dark=dark, fonts=bool(o.shots), t0='2026-12-30T20:10:20+09:00')
        ok(tag + ' 마침 카드 넘침 0', p.query_selector('.bnc') is not None and not p.evaluate(OVER, '.bnc *'))
        shot(p, o, '마침_' + tag)
        c.close()


def main():
    a = argparse.ArgumentParser()
    a.add_argument('--part', default='a,b,c,d,e,f,g,h')
    a.add_argument('--base', default='')
    a.add_argument('--shots', default='')
    o = a.parse_args()
    s, url = H.serve(REPO)
    o.base_url = ''
    if o.base:
        s2, o.base_url = H.serve(o.base)
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--disable-gpu', '--disable-extensions'])
        for x in o.part.split(','):
            try:
                globals()['part_' + x](br, url, o)
            except Exception:
                ok('part %s 도중 멈춤' % x, False, traceback.format_exc()[-1600:])
        br.close()
    n = len([1 for r in H.R if r[0]])
    print('통과 %d · 실패 %d' % (n, len(H.R) - n), flush=True)
    sys.exit(0 if n == len(H.R) else 1)


if __name__ == '__main__':
    main()
