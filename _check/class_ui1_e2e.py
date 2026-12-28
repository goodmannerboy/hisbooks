"""히즈클래스 학생 첫 화면 세 판(학습 세트 · 수업 자료 · 수업 영상) 화면 시험 · 연습 서버(?demo=1&lis=1)
python _check/class_ui1_e2e.py            (전부 · 5분쯤)
python _check/class_ui1_e2e.py 폰 찾기     (이름이 든 것만)
- 이름: 이어 · 폰 · 찾기 · 글쇠 · 피씨 · 상태 · 글자 · 그림 · 대비 · 오답 · 카드 · 이름
- 이어 = «이어서 보기» 큰 그림(16:9 · 제목을 글로 되풀이하지 않음 · 흰 그림 위 대비) / 폰 = 모두 ↔ 접기 · 책 펴고 접기 · 보던 자리 / 찾기 = 결석한 날 수업 · 알림 · 다음 강의가 접힌 책을 폄 / 글쇠 = 자판 / 피씨 = 나란한 책 / 상태 = 긴 상태 글 / 글자 = 글자를 키운 폰 / 그림 = 표시 그림이 안 올 때 / 대비 = 글자 대비 4.5 이상 / 오답 = 쌓인 오답 줄 / 카드 = 안 읽은 일지 카드 머리 / 이름 = 교재 이름 묶기 · 데려간 줄의 칠함
- 강의 · 세트 · 이름은 모두 지어낸 것 · 바깥 요청은 막음 · HIS_LI_SHOTS=폴더 면 그림을 그곳에 남김(없으면 임시 폴더)
"""
import sys, os, io, json, subprocess, tempfile, warnings
from PIL import Image
warnings.filterwarnings('ignore', category=DeprecationWarning)
sys.dont_write_bytecode = True; sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import class_li_e2e as li
SHOT = os.environ.get('HIS_LI_SHOTS') or tempfile.mkdtemp(prefix='ui1_')
BAD = []; N = [0]
def ck(c, n, i=''):
    N[0] += 1; print(('○ ' if c else '✕ ') + n + ('' if c else '  → ' + json.dumps(i, ensure_ascii=False)[:600]))
    if not c: BAD.append(n)
MAKE = """(m) => {
  const d = LecMock.db(), X = window.Lec, day = (n) => { const t = new Date(Date.now() + n * 864e5); const z = new Date(t.getTime() + 9 * 36e5); return z.toISOString().slice(0, 10); };
  const L0 = d.lecture.filter((x) => (x.class_ids || []).some((c) => c === 'c-g1a' || c === '*')), S0 = d.set.filter((x) => x.class_ids.indexOf('c-g1a') >= 0);
  const clone = (x, o) => Object.assign(JSON.parse(JSON.stringify(x)), o), mine = (x) => (x.class_ids || []).some((c) => c === 'c-g1a' || c === '*');
  const lec = (b, k, off, t) => { const s = L0[(k + b.length) % L0.length], id = 'aaaaaaaa-0000-4000-8000-' + String(1000 + (lec.n = (lec.n || 0) + 1)).padStart(12, '0'); return clone(s, { id, title: t, book: b, class_ids: ['c-g1a'], lesson_on: day(off), posted_on: day(off), until: null, hidden: false, created_at: day(off) + ' 21:00:00+09', updated_at: day(off) + ' 21:00:00+09', files: [], school_keys: s.school_keys }); };
  const set = (kind, t, off) => { const s = S0.filter((x) => x.kind === kind)[0]; return clone(s, { id: '5e720000-0000-4000-8000-' + String(1000 + (set.n = (set.n || 0) + 1)).padStart(12, '0'), title: t, posted_on: day(off), created_at: day(off) + ' 21:00:00+09', updated_at: day(off) + ' 21:00:00+09' }); };
  if (m === '많음') {
    const B = ['올림포스 기출 고1', '고1 10월 전국연합학력평가', '공통영어2 YBM(박) 교과서 본문', '수능특강 Light 영어독해연습', '리딩파워 유형편 완성', '첫단추 독해유형편'], N = [11, 2, 6, 7, 1, 3];
    d.lecture = d.lecture.filter((x) => !mine(x) || L0.indexOf(x) >= 0);
    let o = -7; B.forEach((b, i) => { for (let k = 0; k < N[i]; k += 1) { o -= 1; d.lecture.push(lec(b, k, o - i, i === 1 ? (18 + k * 7) + '~' + (24 + k * 7) + '번' : (12 - k) + '강 0' + (k % 8 + 1) + '~' + (10 + k) + '번')); } });
    d.set.push(set('voc', '수능특강 Light 3강 어휘 총정리', -5), set('gu', '9월 모의고사 주요 구문 18~29번', -8), set('voc', '올림포스 기출 12강 어휘', -11), set('gram', '관계사 · 접속사 드릴', -13), set('voc', '교과서 4과 본문 어휘', -16), set('gu', '교과서 4과 본문 구문', -17));
  }
  if (m === '오답') {
    const sid = 's1001|김하늘', st = S0.filter((x) => x.kind === 'voc')[0], c = {};
    st.items.slice(0, 6).forEach((x) => { c[String(x.k)] = { s: '1', z: day(-2) }; });
    d.sprog = d.sprog.filter((x) => !(x.sid === sid && x.set_id === st.id));
    d.sprog.push({ sid: sid, set_id: st.id, cards: c, kn: [], tn: 1, f1: null, last_sc: null, best: 0, pass_at: null, sv_day: null, sv_n: 0, first_at: new Date().toISOString(), last_at: new Date().toISOString() });
  }
  if (m === '하나') d.lecture = d.lecture.filter((x) => !mine(x) || x.book === '올림포스 기출 고1');
  if (m === '영상없음') d.lecture = d.lecture.filter((x) => !mine(x));
  if (m === '세트없음') { d.set = d.set.filter((x) => x.class_ids.indexOf('c-g1a') < 0); d.li.lis = []; }
  if (m === '자료없음') d.li.doc = [];
  if (m === '긴이름') {
    d.lecture.forEach((x) => { if (mine(x)) { x.title = x.title + ' · 주제문과 근거 문장을 함께 찾아보는 시간'; if (x.book[0] === '공') x.book = '고등학교 공통영어2 와이비엠(박준언) 교과서 본문 완전 학습 2학기 기말고사 대비'; if (x.book[0] === '올') x.book = ''; } });
    d.set.forEach((x) => { if (x.class_ids.indexOf('c-g1a') >= 0) x.title = '2026년 11월 고1 전국연합학력평가 어휘와 주요 구문 ' + x.title; });
    d.li.doc.forEach((x) => { x.title = '2학기 기말고사 대비 공통영어2 본문 핵심 문법 ' + x.title; }); d.li.lis.forEach((x) => { x.title = '2026년 전국 중학교 영어듣기능력평가 2회 중2 ' + x.title; });
  }
  LecMock.save(d); return [d.lecture.filter(mine).length, d.set.filter((x) => x.class_ids.indexOf('c-g1a') >= 0).length, d.li ? d.li.doc.length : -1];
}"""
VIS = "(s) => [...document.querySelectorAll(s)].filter((e) => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; }).length"
IN = "(id) => { const e = [...document.querySelectorAll('.vds .row[data-id]')].find((x) => x.getAttribute('data-id') === id); if (!e) return null; const r = e.getBoundingClientRect(); return [Math.round(r.top), Math.round(r.bottom), innerHeight, r.height > 0]; }"
def inv(v): return bool(v and v[3] and v[1] > 40 and v[0] < v[2] - 40)
def start(R, w, h, kind='많음', dark=False):
    c, p = R.page(w, h, dark=dark, dsf=1); p._q = 'class.html?demo=1&lis=1'; R.login(p)
    if kind: p.evaluate(MAKE, kind); p.reload(); p.wait_for_selector('.vds .row'); p.wait_for_timeout(800)
    return c, p
def bk(p, i): return p.locator('.vds .bkb').nth(i)
def rows(p, i): return p.evaluate("(i) => { const g = document.querySelectorAll('.vds .grp')[i]; return [[...g.querySelectorAll('.row')].filter((e) => e.getBoundingClientRect().height > 0).length, g.querySelectorAll('.row').length]; }", i)
def book_ids(p, i): return p.evaluate("(i) => [...document.querySelectorAll('.vds .grp')[i].querySelectorAll('.row[data-id]')].map((e) => e.getAttribute('data-id'))", i)
def plain(R, w, h=800, dark=False, kind=None, dsf=1, pre=None):
    c, p = R.page(w, h, dark=dark, dsf=dsf)
    if pre: pre(c)
    p._q = 'class.html?demo=1&lis=1'; R.login(p)
    if kind: p.evaluate(MAKE, kind); p.reload(); p.wait_for_selector('.vds .row'); p.wait_for_timeout(700)
    return c, p
CUT = r"""(sel) => { const out = []; for (const e of document.querySelectorAll(sel)) { const r = e.getBoundingClientRect(); if (!r.width || !r.height) continue;
  const ob = e.querySelector('.ob'), tt = e.querySelector('.tt'); if (ob && tt) { const o = ob.getBoundingClientRect(), t = tt.getBoundingClientRect(), bt = o.top + o.height * .885; if (bt > t.top + 3.5 && o.left + o.width * .14 < t.left + (() => { const g = document.createRange(); g.selectNodeContents(tt); return Math.max(...[...g.getClientRects()].filter((z) => z.top < t.top + 6).map((z) => z.right)) - t.left; })()) out.push(['표시가 글에 닿음', e.innerText.slice(0, 40), Math.round(bt * 10) / 10, Math.round(t.top * 10) / 10]); }
  if (e.scrollHeight > e.clientHeight + 1 || e.scrollWidth > e.clientWidth + 1) out.push(['넘침', e.className, e.innerText.slice(0, 40), e.scrollWidth, e.clientWidth, e.scrollHeight, e.clientHeight]);
  const kids = [...e.querySelectorAll('.tt,.rs,.tile,.nn,.ring,.ob,.bt,.bkc')].filter((x) => x.getBoundingClientRect().width > 0 && !x.closest('.sr')); 
  for (let i = 0; i < kids.length; i += 1) { const a = kids[i].getBoundingClientRect(); if (a.left < r.left - 1 || a.right > r.right + 1) out.push(['밖', kids[i].className, kids[i].innerText.slice(0, 30)]);
    for (let j = i + 1; j < kids.length; j += 1) { if (kids[i].contains(kids[j]) || kids[j].contains(kids[i])) continue; const b = kids[j].getBoundingClientRect(); if ((kids[i].classList.contains('ob') || kids[j].classList.contains('ob')) && (kids[i].matches('.tt') || kids[j].matches('.tt'))) continue; if (Math.min(a.right, b.right) - Math.max(a.left, b.left) > 1 && Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 1) out.push(['겹침', kids[i].className, kids[j].className, kids[i].innerText.slice(0, 20)]); } } }
  return { sw: document.documentElement.scrollWidth, w: innerWidth, out: out.slice(0, 6) }; }"""
SEL = '.ko, .pap, .bkb'


def t_폰():
    with li.Run() as R:
        c, p = start(R, 390, 844)
        ck([rows(p, i)[0] for i in range(6)] == [3, 0, 0, 0, 0, 0], '처음 = 첫 책 세 편만 폄', [rows(p, i) for i in range(6)])
        for g, few in (('#setGrp', 4), ('#docGrp', 3)):
            sel = g + ' .srow'; allb = p.locator(g + ' .shm'); t0 = allb.inner_text(); more = int(''.join(x for x in t0 if x.isdigit())); n = few + more
            ck(p.evaluate(VIS, sel) == few and t0.strip() == '%d개 더' % more, g + ' 처음 %d개 · «%d개 더»' % (few, more), [p.evaluate(VIS, sel), t0])
            allb.scroll_into_view_if_needed(); y0 = allb.bounding_box()['y']; allb.click(); p.wait_for_timeout(500)
            ck(p.evaluate(VIS, sel) == n and p.locator(g + ' .shm').inner_text().strip() == '접기', g + ' 누르면 다 보임 · «접기»', [p.evaluate(VIS, sel), p.locator(g + ' .shm').inner_text()])
            ck(abs(p.locator(g + ' .shm').bounding_box()['y'] - y0) < 2, g + ' 누른 단추가 제자리', [y0, p.locator(g + ' .shm').bounding_box()['y']])
            p.locator(g + ' .shm').click(); p.wait_for_timeout(500)
            ck(p.evaluate(VIS, sel) == few and p.locator(g + ' .shm').inner_text().strip() == t0.strip(), g + ' 다시 누르면 처음처럼', p.locator(g + ' .shm').inner_text())
        b = bk(p, 1); b.scroll_into_view_if_needed(); b.click(); p.wait_for_timeout(500)
        ck(rows(p, 1)[0] == 3 and b.get_attribute('aria-expanded') == 'true', '둘째 책 폄 = 세 편', rows(p, 1)); b.click(); p.wait_for_timeout(400)
        ck(rows(p, 1)[0] == 0 and b.get_attribute('aria-expanded') == 'false', '다시 누르면 접음', rows(p, 1))
        m = p.locator('.vds .bkm').first; tx = m.inner_text().strip(); m.scroll_into_view_if_needed(); m.click(); p.wait_for_timeout(500)
        ck(tx == '11편 더' and rows(p, 0) == [14, 14] and p.locator('.vds .grp').first.locator('.bkm').count() == 0, '«11편 더» = 다 펴고 단추 없어짐', [tx, rows(p, 0)])
        bk(p, 5).scroll_into_view_if_needed(); bk(p, 5).click(); p.wait_for_timeout(500); ids = book_ids(p, 5)
        r = p.locator('.vds .grp').nth(5).locator('.row').nth(1); r.scroll_into_view_if_needed(); y0 = r.bounding_box()['y']; r.click(); p.wait_for_function("() => /^#v=/.test(location.hash)"); p.wait_for_timeout(1200)
        p.go_back(); p.wait_for_selector('.vds .row'); p.wait_for_timeout(1200)
        ck(rows(p, 5)[0] == 3 and rows(p, 0) == [14, 14], '강의를 보고 돌아와도 편 책은 편 그대로', [rows(p, i) for i in range(6)]); v = p.evaluate(IN, ids[1])
        ck(inv(v) and abs(v[0] - y0) < 30, '보던 줄이 보던 자리에', [v, y0])
        ck(not p._er and not p._con, '오류 없음', [p._er, p._con]); c.close()


def t_찾기():
    with li.Run() as R:
        c, p = start(R, 390, 844); t = p.locator('[data-act=absmore]')
        ck(t.count() == 1, '«결석한 날 수업 N편 더» 줄 있음', t.count())
        for k in range(5):
            t.scroll_into_view_if_needed(); t.click(); p.wait_for_timeout(700); f = p.evaluate("() => { const e = document.querySelector('.row.flash') || document.activeElement; return e && e.getAttribute('data-id'); }"); v = p.evaluate(IN, f)
            ck(inv(v), '결석한 날 수업 %d번째 = 접힌 책이면 펴고 그 줄로' % (k + 1), [f, v, [rows(p, i) for i in range(6)]])
        c.close(); c, p = start(R, 390, 844); ids = book_ids(p, 3)[4:6] + book_ids(p, 4)
        p.goto(R.url + 'class.html?demo=1&lis=1&z=1#n=' + ','.join(ids)); p.wait_for_selector('.vds .row'); p.wait_for_timeout(1100)
        fl = p.evaluate("() => [...document.querySelectorAll('.row.flash')].map((e) => [e.getAttribute('data-id'), e.getBoundingClientRect().height > 0])"); print('  알림으로 연 줄', len(fl), fl[:3])
        ck(len(fl) == len(ids) and all(x[1] for x in fl), '알림(강의 셋) → 접힌 책을 펴고 세 줄에 불', fl); ck(inv(p.evaluate(IN, ids[0])), '첫 줄이 화면 안', p.evaluate(IN, ids[0])); c.close()
        c, p = start(R, 390, 844); far = book_ids(p, 3)[5]
        p.locator('.vds .row').first.click(); p.wait_for_function("() => /^#v=/.test(location.hash)"); p.wait_for_timeout(900)
        p.evaluate("(id) => location.replace('#v=' + id)", far); p.wait_for_timeout(1300); p.go_back(); p.wait_for_selector('.vds .row'); p.wait_for_timeout(1200)
        v = p.evaluate(IN, far); ck(inv(v), '보다가 접힌 책의 다음 강의로 넘어간 뒤 돌아옴 = 그 책을 펴고 그 줄로', [v, [rows(p, i) for i in range(6)]])
        ck(not p._er and not p._con, '오류 없음', [p._er, p._con]); c.close()


def t_글쇠():
    with li.Run() as R:
        c, p = start(R, 1024, 768); act = "() => { const e = document.activeElement; return [e.className, (e.innerText || '').replace(/\\s+/g, ' ').slice(0, 30), getComputedStyle(e).outlineStyle, getComputedStyle(e).outlineWidth]; }"
        b = bk(p, 3); b.focus(); p.keyboard.press('Enter'); p.wait_for_timeout(500); ck(rows(p, 3)[0] == 3 and p.evaluate(act)[0].startswith('bkb'), '글쇠로 책 폄 · 초점 그대로', [rows(p, 3), p.evaluate(act)])
        p.keyboard.press('Space'); p.wait_for_timeout(400); ck(rows(p, 3)[0] == 0, '빈칸 글쇠로 접음', rows(p, 3)); p.keyboard.press('Enter'); p.wait_for_timeout(300)
        p.keyboard.press('Tab'); p.wait_for_timeout(100); a = p.evaluate(act); ck(a[0].startswith('row'), '다음 = 그 책 첫 강의', a); ck(a[2] != 'none', '초점 테두리 보임', a)
        m = p.locator('.vds .grp').nth(3).locator('.bkm'); m.focus(); p.keyboard.press('Enter'); p.wait_for_timeout(400); a = p.evaluate("() => { const e = document.activeElement; return [e.className, !!e.closest('.bkx')]; }"); ck(a[1] and a[0].startswith('row'), '글쇠로 «N편 더» = 새로 나온 첫 강의로 초점', a)
        s = p.locator('#setGrp .shm'); s.focus(); p.keyboard.press('Enter'); p.wait_for_timeout(500); a = p.evaluate(act); ck('shm' in a[0] and '접기' in a[1], '글쇠로 세트 «모두» = 단추에 초점 그대로', a)
        print('  이름표', p.evaluate("() => [document.querySelector('#setGrp .shm').getAttribute('aria-label'), document.querySelector('#setGrp .shm').getAttribute('aria-expanded'), (document.querySelector('#docGrp .shm') || document.body).getAttribute('aria-label')]"))
        ck(not p._er and not p._con, '오류 없음', [p._er, p._con]); c.close()


def t_피씨():
    with li.Run() as R:
        c, p = start(R, 1366, 900, kind=None); hh = "() => [...document.querySelectorAll('.vds .grp')].map((g) => { const h = g.querySelector('.bkh').getBoundingClientRect(), r = [...g.querySelectorAll('.row')].filter((x) => x.getBoundingClientRect().height > 0).map((x) => { const t = x.querySelector('.sth').getBoundingClientRect(); return [Math.round(t.left), Math.round(t.top + scrollY), Math.round(t.width)]; }); return [Math.round(h.left), Math.round(h.top + scrollY), Math.round(h.height), r]; })"
        a = p.evaluate(hh); ck(a[1][1] == a[2][1] and a[1][2] == a[2][2], '나란한 두 책 = 띠의 자리와 높이 같음', a)
        ck(len(a[0][3]) == 3 and len({x[1] for x in a[0][3]}) == 1 and len({x[2] for x in a[0][3]}) == 1 and a[0][3][0][0] == a[1][0] + 24 and [x[2] for g in a[1:3] for x in g[3]] == [208, 208] and a[1][3][0][1] == a[2][3][0][1] and [g[3][0][0] - g[0] for g in a[1:3]] == [24, 24], '세 편 = 나란한 세 그림 · 한 편짜리 두 책 = 같은 크기 그림이 같은 줄 · 모두 24 안쪽', a)
        bk(p, 1).click(); p.wait_for_timeout(400); b = p.evaluate(hh); ck(b[1][3] == [] and b[1][:3] == a[1][:3] and b[2] == a[2], '하나를 접으면 그 책 강의만 숨음(띠와 옆 책은 그대로)', b)
        bk(p, 1).click(); p.wait_for_timeout(400); ck(p.evaluate(hh) == a, '다시 펴면 처음과 같음', p.evaluate(hh)); ck(not p._er and not p._con, '오류 없음', [p._er, p._con]); c.close()


def t_상태():
    with li.Run() as R:
        T = ['시험 · 28문제 가운데 26개 맞히면 통과', '최고 100% · 다시 풀 수 있어요', '통과 · 말하기 13\u00A0/\u00A020', '17\u00A0/\u00A017 · 다시 모두 맞혔어요', '이어서 시험 보기', '내일 다시 · 최고 100%', '다시 말할 문장 12', '틀린 문항 12개']
        for w in (320, 360, 390, 430):
            c, p = plain(R, w, dsf=2 if w == 360 else 1)
            for k in (0, 4):
                p.evaluate("(t) => [...document.querySelectorAll('#setGrp .ko .rs')].forEach((e, i) => { e.textContent = t[i]; })", T[k:k + 4]); p.wait_for_timeout(150); a = p.evaluate(CUT, SEL)
                hs = p.evaluate("() => [...document.querySelectorAll('#setGrp .ko')].map((e) => Math.round(e.getBoundingClientRect().height))"); ck(not a['out'] and a['sw'] <= a['w'], '%d 긴 상태 글 %d~ = 넘침 · 겹침 0 · 높이 %s' % (w, k + 1, hs), a)
                if w == 360: p.locator('#setGrp').screenshot(path=os.path.join(SHOT, 'ui1_상태%d.png' % k))
            c.close()


def t_글자():
    with li.Run() as R:
        for w, k in ((360, 1.3), (390, 1.3), (360, 1.6), (820, 1.3), (1366, 1.3)):
            c, p = plain(R, w, 900, kind='많음', dsf=1)
            p.evaluate(r"(k) => { const a = [...document.querySelectorAll('.sgrp *,.vds *')].filter((e) => !e.classList.contains('nn')).map((e) => [e, parseFloat(getComputedStyle(e).fontSize) * k, parseFloat(getComputedStyle(e).lineHeight) * k]); a.forEach((x) => { x[0].style.fontSize = x[1] + 'px'; if (x[2]) x[0].style.lineHeight = x[2] + 'px'; }); }", k)
            p.wait_for_timeout(250); a = p.evaluate(CUT, SEL); ck(not a['out'] and a['sw'] <= a['w'], '글자 %s배 · 폭 %d = 넘침 · 겹침 0' % (k, w), a); p.screenshot(path=os.path.join(SHOT, 'ui1_글자_%d_%s.png' % (w, k)), full_page=True); c.close()


def t_그림():
    with li.Run() as R:
        c, p = plain(R, 390, 844, dsf=1, pre=lambda c: c.route('**/class-k3/o-*.webp', lambda r: r.abort())); a = p.evaluate(CUT, SEL); ck(not a['out'], '그림이 안 와도 글자와 칸 그대로', a); p.screenshot(path=os.path.join(SHOT, 'ui1_그림없음.png'), full_page=True); ck(not p._er, '오류 없음', p._er); c.close()


def t_대비():
    with li.Run() as R:
        def lum(c): f = [(v / 255) / 12.92 if v / 255 <= .03928 else ((v / 255 + .055) / 1.055) ** 2.4 for v in c[:3]]; return .2126 * f[0] + .7152 * f[1] + .0722 * f[2]
        def con(a, b): x, y = sorted((lum(a), lum(b)), reverse=True); return (x + .05) / (y + .05)
        for dk in (False, True):
            c, p = plain(R, 390, 844, dark=dk, kind='많음', dsf=3); low = []
            for s in ('.shh h2', '.shm', '.ko .tile b', '.ko .tt', '.ko .rs', '.pap .tt', '.pap .rs', '.bkb .bt', '.bkb .bkc', '.vds .row .mn .tt', '.vds .row .hst', '.bkm', '.absln .k', '.absln .v', '.ko .nn', '.pap .nn', '.bkb .nn', '.vds .row .nn', '.nnew .nn, .absln .nn'):
                l = p.locator(s)
                for i in range(l.count()):
                    if not l.nth(i).is_visible(): continue
                    if '.nn' in s:      # 그림 글자 NEW = 글자 속 색과 바탕 색을 화면에서 읽음
                        l.nth(i).scroll_into_view_if_needed(); im = Image.open(io.BytesIO(l.nth(i).screenshot())).convert('RGB'); q = list(im.getdata()); bg = max(set(q), key=q.count); d = sorted(q, key=lambda x: -sum((a - b) ** 2 for a, b in zip(x, bg))); core = d[int(len(d) * .02):int(len(d) * .14)]
                        m = sum(con(x, bg) for x in core) / len(core); low.append((round(m, 2), s, [int(v) for v in core[len(core) // 2]], bg)); break
                    e = l.nth(i); e.scroll_into_view_if_needed(); col = e.evaluate("(e) => getComputedStyle(e).color.match(/[\\d.]+/g).map(Number)"); e.evaluate("(e) => { e.style.color = 'transparent'; [...e.querySelectorAll('*')].forEach((x) => { x.style.color = 'transparent'; }); }")
                    im = Image.open(io.BytesIO(e.screenshot())).convert('RGB'); px = im.crop((1, 1, max(2, im.size[0] - 1), max(2, im.size[1] - 1))); px = px.resize((min(px.size[0], 60), min(px.size[1], 20))); q = list(px.getdata())
                    if '.nn' in s: q = [px.getpixel((px.size[0] // 2, px.size[1] // 4))]
                    m = min(con(col, x) for x in q) if '.nn' in s else sorted(con(col, x) for x in q)[len(q) // 10]; low.append((round(m, 2), s, [int(v) for v in col[:3]])); break
                else: low.append((99, s, '안 보임'))
            low.sort(); print('  어두움' if dk else '  밝음', low[:8]); ck(low[0][0] >= 4.5, ('어두운' if dk else '밝은') + ' 화면 글자 대비 4.5 이상', low[:4]); c.close()


def t_오답():
    with li.Run() as R:
        for w in (320, 390, 820, 1366):
            c, p = plain(R, w, 900, kind='오답'); a = p.evaluate("() => { const r = (s) => { const b = document.querySelector(s).getBoundingClientRect(); return [b.left, b.top, b.right, b.bottom]; }, k = [...document.querySelectorAll('#setGrp .ko')].map((e) => e.getBoundingClientRect()); return { ln: r('#setGrp .absln'), hd: r('#setGrp .shh'), l: Math.min(...k.map((x) => x.left)), r: Math.max(...k.map((x) => x.right)), t: Math.min(...k.map((x) => x.top)), g: parseFloat(getComputedStyle(document.querySelector('#setGrp .k22')).rowGap) }; }")
            ck(abs(a['ln'][0] - a['hd'][0]) < .6 and abs(a['ln'][2] - a['hd'][2]) < .6 and abs(a['ln'][1] - a['hd'][3]) < .6 and abs(a['t'] - a['ln'][3] - a['g']) < .6 and a['ln'][3] - a['ln'][1] >= 52, '%d 쌓인 오답 줄 = 띠 바로 아래 · 띠와 같은 폭 · 단추들과 한 틈' % w, a); ck(not p._er, '오류 없음', p._er); c.close()


def t_카드():
    with li.Run() as R:
        import class_hk1_e2e as hk
        c, p = hk.home(R.br, R.url, q='hk=1&lis=1', w=390, h=900); p.wait_for_selector('.jrc-hb'); p.wait_for_timeout(500)
        J = """(v) => { const h = document.querySelector('.jrc-h'), b = h.querySelector('.jrc-hb'), R = (e) => e.getBoundingClientRect(), g = document.createRange(); if (!window.__o) window.__o = b.innerHTML; b.innerHTML = window.__o;
          const n = b.querySelector('.jrc-n'); [...b.querySelectorAll('.jrc-c')].forEach((e) => e.remove()); if (v[0]) n.textContent = v[0]; if (v[1]) b.querySelector('.jrc-d').outerHTML = '<span class="jrc-rp">· ' + v[1] + '<span class="jrc-w"> 리포트</span></span>'; if (v[2]) b.insertAdjacentHTML('beforeend', '<span class="jrc-c"><span>· ' + v[2] + '</span></span>');
          const q = R(b), w = R(h.querySelector('.nn')), c = b.querySelector('.jrc-c>span'), k = b.querySelector('.jrc-w'), T = (e) => { g.selectNodeContents(e); return R(g); }, on = (r) => r.width > 0 && r.right <= q.right + .6 && r.top < q.bottom - 4, no = (r) => !r.width || r.top >= q.bottom - 4;
          g.selectNode(b.querySelector('.jrc-d,.jrc-rp').firstChild); const d = R(g);
          return { 새: w.width > 0 && w.right <= R(h).right + .5, 날짜: on(d) && d.height < 26, 이름: n.scrollWidth <= n.clientWidth + 1, 요일: on(T(k)) || no(T(k)), 반: !c || on(R(c)) || no(R(c)), h: Math.round(R(h).height), 폭: document.documentElement.scrollWidth <= innerWidth, w: on(T(k)) }; }"""
        for w in (320, 360, 375, 390, 430, 768, 1366):
            p.set_viewport_size({'width': w, 'height': 900}); p.wait_for_timeout(260); bad = []; hs = []
            for v in ((0, 0, 0), ('세라핀이의 성장일지', 0, 0), (0, '월간', 0), (0, 0, '고1 내신반'), (0, '성적', '고1 내신반')):
                a = p.evaluate(J, v); hs.append(a['h']); bad += [] if all(a[k] for k in ('새', '날짜', '이름', '요일', '반', '폭')) else [[v, a]]
                if v == (0, 0, 0): one = a
            ck(not bad and (w < 360 or one['h'] == 18) and (w < 375 or one['w']), '%d 안 읽은 일지 카드 = NEW · 제목 · 날짜가 다 보임 · 요일과 반 이름은 통째로만 · 머리 높이 %s' % (w, hs), [bad, one])
        c.close()


def t_이름():
    with li.Run() as R:
        T = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'class.html'), encoding='utf-8').read(); ck(T.count('S.setMore = S.docMore = false') == 3, '자녀 바꿈 · 다시 들어옴 · 나감 = 세트와 자료의 «모두»가 함께 접힘', T.count('S.setMore = S.docMore = false'))
        c, p = plain(R, 390, 844)
        p.evaluate("() => { const d = LecMock.db(), a = d.lecture.filter((x) => (x.class_ids || []).some((c) => c === 'c-g1a' || c === '*')); a.forEach((x, i) => { x.book = ['올림포스 기출 고1', ' 올림포스  기출 고1 ', '   ', '<b>교재</b> & 둘'][i % 4]; }); LecMock.save(d); }")
        p.reload(); p.wait_for_selector('.vds .row'); p.wait_for_timeout(600); a = p.evaluate("() => [...document.querySelectorAll('.vds .bt')].map((e) => e.textContent)")
        ck(sorted(a) == sorted(['올림포스 기출 고1', '그 밖의 영상', '<b>교재</b> & 둘']), '띄어쓰기만 다른 교재 = 띠 하나 · 빈칸뿐 = «그 밖의 영상» · 글자 그대로', a); ck(not p._er, '오류 없음', p._er); c.close()
        for w, dk in ((390, False), (390, True), (1366, True)):
            c, p = plain(R, w, 844, dark=dk); a = p.evaluate("() => { const e = document.querySelector('.vds .row.hvr') || document.querySelector('.vds .row'), g = () => getComputedStyle(e).backgroundColor; e.style.transition = 'none'; const x = g(); e.classList.add('flash'); return [x, g()]; }")
            ck(a[0] != a[1] and a[1] not in ('rgba(0, 0, 0, 0)', 'transparent'), '%d%s 데려간 강의 줄이 잠깐 칠해짐' % (w, ' 어두움' if dk else ''), a); c.close()


def t_이어():   # «이어서 보기» = 썸네일이 카드를 채우고 제목은 글로 되풀이하지 않음(12-29)
    b = io.BytesIO(); Image.new('RGB', (1280, 720), (255, 255, 255)).save(b, 'PNG'); white = lambda c: c.route('**/vi/**', lambda r: r.fulfill(body=b.getvalue(), content_type='image/png'))
    J = "() => { const h = document.querySelector('.hero'), q = (s) => h.querySelector(s), R = (e) => { if (!e) return null; const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom].map((x) => Math.round(x * 10) / 10); }, t = q('.tt'); return { 카드: R(h), 그림: R(q('.art')), 단추: R(q('.btn-fill')), 남음: q('.art-left') ? q('.art-left').textContent : '', 제목: t.textContent, 제목폭: t.getBoundingClientRect().width, 까닭: q('.lab') ? q('.lab').innerText : '', 줄: [...h.querySelectorAll('.absln')].map(R), sw: document.documentElement.scrollWidth }; }"
    def lum(c): g = [(v / 255) / 12.92 if v / 255 <= .03928 else ((v / 255 + .055) / 1.055) ** 2.4 for v in c[:3]]; return .2126 * g[0] + .7152 * g[1] + .0722 * g[2]
    with li.Run() as R:
        for kind in (None, '많음'):
            c, p = plain(R, 390, 900, kind=kind, dsf=2, pre=white); p.wait_for_timeout(500)
            for w in (320, 360, 390, 430, 719, 720, 768, 844, 999, 1000, 1024, 1199, 1200, 1366, 1680):
                p.set_viewport_size({'width': w, 'height': 900}); p.wait_for_timeout(180); a = p.evaluate(J); g, k, d = a['그림'], a['카드'], a['단추']; gw, gh, kw = g[2] - g[0], g[3] - g[1], k[2] - k[0]; nm = '%d %s' % (w, '결석한 날' if kind else '이어서 보기')
                ck(abs(gw / gh - 16 / 9) < .04 and (abs(gw - kw) < 2 if w < 720 else .48 < gw / kw < .66), nm + ' 그림 = 16:9 그대로(안 잘림) · 폰은 카드 폭 전체', a)
                ck(a['제목'] and a['제목폭'] <= 1.5 and '분' in a['남음'] and a['sw'] <= w and d[3] - d[1] >= 44 and d[0] >= k[0] and d[2] <= k[2] and (d[1] >= g[3] if w < 720 else d[0] >= g[2]), nm + ' 제목은 읽어 주기에만 · 남은 시간은 그림에 · 단추가 그림과 안 겹침 · 가로 넘침 0', a)
                if kind and w >= 720: ck(len(a['줄']) == 2 and a['줄'][0][1] == a['줄'][1][1] and a['줄'][0][1] >= g[3] - 1.5, nm + ' 아래 줄 둘 = 그림 밑에 나란히', a)
            for w in (320, 390, 1366):
                p.set_viewport_size({'width': w, 'height': 900}); p.wait_for_timeout(180); e = p.locator('.hero .art-left'); e.scroll_into_view_if_needed(); f = lum(e.evaluate("(e) => getComputedStyle(e).color.match(/[\\d.]+/g).map(Number)")); e.evaluate("(e) => { e.style.color = 'transparent'; }")
                im = Image.open(io.BytesIO(e.screenshot())).convert('RGB').resize((40, 10)); m = sorted((f + .05) / (lum(x) + .05) for x in im.getdata()); ck(m[len(m) // 10] >= 4.5, '%d 새하얀 그림 위에서도 남은 시간 대비 4.5 이상' % w, [round(m[0], 2), round(m[len(m) // 10], 2)]); e.evaluate("(e) => { e.style.color = ''; }")
            ck(not p._er, '오류 없음', p._er); c.close()
        for n in (3, 2, 1):   # 세트가 넷보다 적은 반 = 빈칸 없이 꽉 참
            for doc in (1, 0):
                c, p = plain(R, 1366, 900); p.evaluate("([n, doc]) => { const d = LecMock.db(), me = (x) => x.class_ids.indexOf('c-g1a') >= 0, own = d.set.filter(me).slice(0, n); d.set = d.set.filter((x) => !me(x)).concat(own); d.li.lis = []; if (!doc) d.li.doc = []; LecMock.save(d); }", [n, doc]); p.reload(); p.wait_for_selector('.k22 .ko'); p.wait_for_timeout(500)
                for w in (390, 768, 1024, 1366):
                    p.set_viewport_size({'width': w, 'height': 900}); p.wait_for_timeout(150); a = p.evaluate("() => { const t = document.querySelector('.k22').getBoundingClientRect(), k = [...document.querySelectorAll('.k22 .ko')].map((e) => e.getBoundingClientRect()), y = Math.max(...k.map((r) => r.bottom)); return { 틀: [t.left, t.right, t.bottom].map(Math.round), 칸: k.map((r) => [r.left, r.right, r.bottom].map(Math.round)), sw: document.documentElement.scrollWidth }; }")
                    ck(len(a['칸']) == n and abs(max(x[1] for x in a['칸']) - (a['틀'][1] - 8)) <= 1 and abs(a['칸'][-1][1] - (a['틀'][1] - 8)) <= 1 and a['sw'] <= w, '%d 세트 %d개%s = 빈칸 없이 오른쪽 끝까지' % (w, n, '' if doc else ' · 자료 없음'), a)
                ck(not p._er, '오류 없음', p._er); c.close()
        c, p = plain(R, 1366, 900, pre=white, dsf=2); p.evaluate("() => { const d = LecMock.db(); d.lecture.forEach((x) => { x.posted_on = '2026-01-05'; }); LecMock.save(d); }"); p.reload(); p.wait_for_selector('.hero .btn-fill'); p.wait_for_timeout(500)   # 새 강의가 없는 날 = 아랫줄 없는 카드
        for w in (720, 768, 1000, 1024, 1366):
            p.set_viewport_size({'width': w, 'height': 900}); p.wait_for_timeout(150); a = p.evaluate("() => { const R = (q) => document.querySelector(q).getBoundingClientRect(), h = R('.hero'), g = R('.hero .art'); return [Math.round(R('.hero .lab').top - h.top), Math.round(h.bottom - R('.hero .btn-fill').bottom), document.querySelectorAll('.hero .absln').length, g.width / g.height]; }")
            ck(a[2] == 0 and abs(a[0] - a[1]) <= 4 and abs(a[3] - 16 / 9) < .04, '%d 아랫줄 없는 카드 = 글과 단추가 그림 높이의 가운데' % w, a)
        for w in (320, 390):
            p.set_viewport_size({'width': w, 'height': 900}); p.wait_for_timeout(150); a = p.evaluate("() => { const e = document.querySelector('.hero .art-pg'), i = document.querySelector('.hero .art-i'); return [parseFloat(getComputedStyle(e, '::before').height), i ? getComputedStyle(i.parentNode).backgroundImage.indexOf('gradient') : -9]; }"); ck(0 < a[0] <= 52 and a[1] >= 0, '%d 남은 시간 뒤 어둠이 그림 속 강의 범위까지 안 올라옴 · 그림 받는 동안 짙은 바탕' % w, a)
        a = p.evaluate("() => { const h = document.querySelector('.hero'), e = h.matches('a') ? h : h.querySelector('.absgo'); e.focus({ focusVisible: true }); const s = getComputedStyle(h.querySelector('.btn-fill')); return [document.activeElement === e, s.outlineStyle, s.outlineWidth, getComputedStyle(e).outlineStyle]; }"); ck(a[0] and a[1] == 'solid' and a[2] == '2px' and a[3] == 'none', '글쇠 초점 테 = 단추에(그림에 안 가림)', a)
        ck(not p._er, '오류 없음', p._er); c.close()
        for dk in (False, True):   # 머리의 대화 · 소식 · 이름 단추 = 테 하나
            c, p = R.page(390, 900, dark=dk); p._q = 'class.html?demo=1&lis=1&vo=1'; R.login(p); a = p.evaluate("() => [...document.querySelectorAll('.lth.vo-hd .vo-hb, .lth.vo-hd .nwb, .lth.vo-hd .av>span')].map((e) => [e.innerText.trim(), getComputedStyle(e).boxShadow])"); ck(len(a) == 3 and len(set(x[1] for x in a)) == 1, '머리 단추 셋 = 테 하나' + (' · 어두움' if dk else ''), a); c.close()


ALL = {'이어': t_이어, '폰': t_폰, '찾기': t_찾기, '글쇠': t_글쇠, '피씨': t_피씨, '상태': t_상태, '글자': t_글자, '그림': t_그림, '대비': t_대비, '오답': t_오답, '카드': t_카드, '이름': t_이름}
if __name__ == '__main__':
    want = [a for a in sys.argv[1:] if a in ALL]
    if len(want) == 1:
        ALL[want[0]](); print('끝:', '모두 맞음' if not BAD else BAD); sys.exit(1 if BAD else 0)
    fail = []
    for n in (want or list(ALL)):   # 하나씩 따로 켜서 돌림
        r = subprocess.run([sys.executable, '-X', 'utf8', os.path.abspath(__file__), n], capture_output=True, text=True, encoding='utf-8', errors='replace'); o = r.stdout or ''; no = [x for x in o.split('\n') if x.startswith('✕')]
        print(('○ ' if not no and r.returncode == 0 else '✕ ') + n, '· 맞음 %d' % o.count('○ '), '' if r.returncode == 0 or no else (r.stderr or '')[-300:]); [print('   ', x[:300]) for x in no]
        if no or r.returncode: fail.append(n)
    print('끝:', '모두 맞음' if not fail else fail); sys.exit(1 if fail else 0)
