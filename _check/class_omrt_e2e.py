# -*- coding: utf-8 -*-
"""히즈클래스 «OMR 채점» 선생님 화면(OM1 · class-omr-t.js) 화면 시험 · 연습 서버(class-admin.html?demo=1&omr=1)
python _check/class_omrt_e2e.py              (전부)
python _check/class_omrt_e2e.py 올리기 결과   (이름이 든 것만)
- 이름: 차림 · 모의고사 · 정답글 · 새로넣기 · 실패 · 고치기 · 정답고치기 · 지우기 · 결과 · 지문 · 학생 · 약점 · 새지문 · 어휘세트 · 시험지 · 선생님 · 옛서버 · 폭 · 아이폰 · 첫시작 · 검수
- 정답 · 이름 · 지문은 모두 연습용으로 직접 지은 것 · 바깥 요청은 막음
- HIS_LI_SHOTS=폴더 면 그림을 남김
"""
import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import class_li_e2e as li
from class_li_e2e import ck, txt, shot
from class_omr_e2e import EVEN

NEW, SD = '#main [data-act=omNew]', '#sd'
HOOK = """(o) => { const s = LecMock.staff; if (!s.__r) { s.__r = s.rpc; window.__log = []; }
  window.__fx = o || {};
  s.rpc = function (fn, a) { if (!/^lec_omr/.test(fn)) return s.__r.call(s, fn, a);
    window.__log.push([fn, JSON.parse(JSON.stringify(a || {}))]);
    const f = window.__fx[fn];
    if (f === 'net') return Promise.reject(new Error('Failed to fetch'));
    if (f === 'boom') return Promise.reject(Object.assign(new Error('x'), { status: 500 }));
    if (typeof f === 'string') return Promise.resolve({ ok: false, err: f });
    if (f && typeof f === 'object') return s.__r.call(s, fn, a).then((r) => Object.assign({}, r, f));
    if (typeof f === 'number') return new Promise((ok) => setTimeout(ok, f)).then(() => s.__r.call(s, fn, a));
    return s.__r.call(s, fn, a); }; }"""


def go(R, who='', w=1280, h=900, q='&omr=1', open_=True, pre='', mk=None):
    c, p = R.page(w, h, ('&as=' + who if who else '') + q, page='class-admin.html', pre=pre)
    if mk: mk(c)
    p.goto(R.url + p._q); p.wait_for_selector('.tabs .ni', timeout=15000)
    if open_:
        p.wait_for_selector('.tabs [data-v=omr]'); p.wait_for_timeout(300)
        p.click('.tabs [data-v=omr]'); p.wait_for_selector('#main .om-sx'); p.wait_for_timeout(400)
        p.evaluate(HOOK, {})
    return c, p


def sel(p, t):
    p.locator('#main .sx-it', has_text=t).first.click(); p.wait_for_timeout(450)


def new(p):
    p.click(NEW); p.wait_for_selector(SD + ' .om-tabs'); p.wait_for_timeout(250)


def ch(p, act):
    return p.evaluate("(a) => [...document.querySelectorAll('#sd [data-act=' + a + ']')].map(e => (e.getAttribute('aria-pressed') === 'true' ? '*' : '') + e.innerText.trim().replace(/\\s+/g, ' '))", act)


def grid(p):
    return p.evaluate("() => [...document.querySelectorAll('#om-gd .om-c')].map(e => e.innerText.trim().replace(/\\s+/g, ' ')).join(' / ')")


def foc(p): return p.evaluate("() => { const e = document.activeElement; return e ? (e.id || e.getAttribute('data-act') || e.tagName) : ''; }")
def toast(p): return txt(p, '#toast')
def log(p, fn): return [x[1] for x in p.evaluate('() => window.__log') if x[0] == fn]
def om(p, js): return p.evaluate("() => { const d = LecMock.db(); return (" + js + "); }")
def put(p): p.click('#om-go'); p.wait_for_timeout(500)
def cls(p, n): p.locator(SD + ' [data-act=omCls]', has_text=n).click()


# 옅은 글자 · 작은 누름 자리 · 가로 넘침(이 화면이 만든 것만: #main .om-sx · #sd)
AUDIT = r"""() => {
  const lum = c => { const v = c.map(x => { x /= 255; return x <= .03928 ? x / 12.92 : Math.pow((x + .055) / 1.055, 2.4); }); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; };
  const px = s => { const m = (s.match(/[\d.]+/g) || []).map(Number); return m.length < 3 || (m.length > 3 && m[3] < .5) ? null : m.slice(0, 3); };
  const bg = e => { for (; e; e = e.parentElement) { const s = getComputedStyle(e), g = s.backgroundImage.match(/rgba?\([^)]*\)/g), b = px(s.backgroundColor); if (g && e.matches('.btn,.chip,.vsg')) { const v = g.map(px).filter(x => x); if (v.length) return v; } if (b) return [b]; } return [[247, 242, 228]]; };
  const vis = e => { const r = e.getBoundingClientRect(), s = getComputedStyle(e); return r.width > 0 && r.height > 0 && s.visibility !== 'hidden'; };
  const root = document.querySelector('#sd .om-sd') ? document.querySelector('#sd') : document.querySelector('#main .om-sx'), pale = [], small = [], wide = [];
  root.querySelectorAll('*').forEach(e => {
    if (!vis(e)) return;
    const t = [...e.childNodes].some(n => n.nodeType === 3 && n.nodeValue.trim());
    if (t && !e.disabled && !e.closest('[disabled]') && !e.closest('option,optgroup')) { const c = px(getComputedStyle(e).color); if (c) bg(e).forEach(b => { const x = lum(c), y = lum(b), k = (Math.max(x, y) + .05) / (Math.min(x, y) + .05); if (k < 4.5) pale.push(e.innerText.slice(0, 16) + ' ' + k.toFixed(2)); }); }
    if (e.matches('button,input,select,textarea,a')) { const r = e.getBoundingClientRect(); if (r.height < 43.5 || r.width < 43.5) small.push((e.innerText || e.id || e.getAttribute('data-act')).slice(0, 16) + ' ' + Math.round(r.width) + 'x' + Math.round(r.height)); }
    if (e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).display !== 'inline' && !e.matches('input,textarea,select,.sr')) wide.push((e.className || e.tagName) + ' ' + e.scrollWidth + '>' + e.clientWidth);
  });
  return { pale, small, wide, page: document.documentElement.scrollWidth - innerWidth };
}"""


def audit(p, n, page=0):
    a = p.evaluate(AUDIT)
    ck(not a['pale'], n + ' · 옅은 글자 0', a['pale'][:6]); ck(not a['small'], n + ' · 44px 미만 0', a['small'][:6]); ck(not a['wide'] and a['page'] <= page, n + ' · 가로 넘침 0', [a['wide'][:6], a['page']])


def ok_end(p, n, allow=()):
    con = [x for x in p._con if not any(a in x for a in allow)]
    ck(not p._er and not con, n + ' · 콘솔 오류 0', str(p._er[:3]) + str(con[:3]))


def t_menu():
    """왼쪽 차림 한 칸 · «올리기» 목록 · 목록 줄 · 자판"""
    with li.Run() as R:
        c, p = go(R, open_=False); p.wait_for_selector('.tabs [data-v=omr]')
        t = p.evaluate("() => [...document.querySelectorAll('.side .tabs .ni')].map(e => e.innerText.trim().split(/\\s*\\n/)[0])"); ck(t.count('OMR') == 1 and t[-1] == 'OMR' or 'OMR' in t, '차림에 «OMR» 한 칸', t)
        p.click('#main [data-act=upMenu]'); p.wait_for_timeout(200)
        m = p.evaluate("() => [...document.querySelectorAll('#main .up-m [role=menuitem]')].map(e => e.innerText.trim().replace(/\\s*\\n\\s*/g, ' | '))"); ck('OMR 채점 | 모의고사 · 문제집' in m and len(m) == 5, '«올리기» 목록 다섯 줄 · «OMR 채점»', m); shot(p, '01 올리기 목록')
        p.click('#main [data-act=upOmr]'); p.wait_for_selector(SD + ' .om-tabs'); ck(txt(p, '#sd-t') == 'OMR 채점 올리기', '목록에서 바로 올리는 창', txt(p, '#sd-t'))
        p.keyboard.press('Escape'); p.wait_for_timeout(200); ck(foc(p) == 'upMenu', '닫으면 «올리기»로 초점', foc(p))
        p.click('.tabs [data-v=omr]'); p.wait_for_timeout(600); L = p.evaluate("() => [...document.querySelectorAll('#main .sx-it')].map(e => e.innerText.replace(/\\s*\\n+\\s*/g, ' | '))")
        ck(len(L) == 6, '올린 과제 여섯', L); ck(any('2025년 9월 고1 모의고사 | 고1 A반, 고2 B반 · 1~45번 · 70분' in x and '9명 중 6명 냄 · 1명 푸는 중' in x for x in L), '줄 = 이름 · 반 · 번호 · 시간 · N명 중 M명 냄', L); ck(any('구문 확인 자료 | 고2 B반 · 101~110번' in x for x in L), '100번 넘는 번호도 그대로', L)
        ck('%' not in txt(p, '#main') and not re.search('평균|순위|등수|베낌|약하', txt(p, '#main')), '퍼센트 · 평균 · 순위 · 베낌 · «약하다» 없음')
        p.focus('#main .sx-it >> nth=3'); p.keyboard.press('Enter'); p.wait_for_timeout(500); ck('2025년 9월' in txt(p, '.om-sx .sx-tt') and foc(p) == 'omSel', '자판으로 과제 고르기 · 초점 그대로', [txt(p, '.om-sx .sx-tt'), foc(p)])
        ok_end(p, '차림'); c.close()


def t_mock():
    """모의고사: 학년 · 연도 · 달 → 이름 · 번호 · 시간이 채워짐 · 번호 네 가지 · 시간 · 기억"""
    with li.Run() as R:
        c, p = go(R); new(p); shot(p, '02 올리는 창 - 모의고사 처음')
        ck([x.lstrip('*') for x in ch(p, 'omSrc')] == ['모의고사', '문제집', '학원 자료'] and ch(p, 'omSrc')[0] == '*모의고사', '세 갈래', ch(p, 'omSrc')); ck(ch(p, 'omGr') == ['*고1'], '들어 있는 학년만 · 하나면 골라져 있음', ch(p, 'omGr')); ck(ch(p, 'omYr')[0] == '*2026년' and p.locator(SD + ' [data-act=omMore]').count() == 1, '가장 새 연도 먼저', ch(p, 'omYr'))
        put(p); ck('몇 월 시험인지' in txt(p, '#om-msg'), '달을 안 고르면 그 자리에서 알림', txt(p, '#om-msg'))
        ck(ch(p, 'omKey') == ['9월 지문 · 듣기 있음', '10월 지문 · 듣기 있음'], '달 옆에 «지문 · 듣기 있음»', ch(p, 'omKey')); p.locator(SD + ' [data-act=omKey]').nth(0).click(); p.wait_for_timeout(150)
        ck(p.input_value('#om-tt') == '2026년 9월 고1 모의고사' and ch(p, 'omNm') == ['*전체 1~45', '독해 18~45', '듣기 1~17', '직접'] and txt(p, '.om-mv') == '70분', '이름 · 번호 · 시간이 채워짐', [p.input_value('#om-tt'), ch(p, 'omNm'), txt(p, '.om-mv')])
        put(p); ck('반을 골라' in txt(p, '#om-msg'), '반을 안 고르면 알림', txt(p, '#om-msg')); cls(p, '고1 A반'); ck(txt(p, '#om-sum') == '2026년 9월 고1 모의고사 → 고1 A반 · 45문항', '아래 한 줄 요약', txt(p, '#om-sum')); shot(p, '03 올리는 창 - 모의고사 고른 뒤')
        r = []
        for v in ('read', 'lis'): p.click(SD + ' [data-act=omNm][data-v=%s]' % v); r.append(txt(p, '.om-mv'))
        ck(r == ['48분', '22분'], '독해 48분 · 듣기 22분', r); p.click(SD + ' [data-act=omNm][data-v=own]'); ck(foc(p) == 'om-nt', '«직접»을 누르면 글 칸으로', foc(p)); put(p); ck('풀 번호' in txt(p, '#om-msg'), '번호가 비면 알림', txt(p, '#om-msg'))
        p.fill('#om-nt', '20~24, 29~41'); ck(txt(p, '#om-nn') == '18문항' and txt(p, '.om-mv') == '35분', '20~24, 29~41 = 18문항 · 35분(1.7분씩 5분 단위로 올림)', [txt(p, '#om-nn'), txt(p, '.om-mv')]); shot(p, '04 올리는 창 - 번호 직접')
        p.fill('#om-nt', '20~50'); put(p); ck('46~50번은 이 시험에 없어요' in txt(p, '#om-msg'), '없는 번호를 알림', txt(p, '#om-msg')); p.fill('#om-nt', '가나'); put(p); ck('20~24, 29~41' in txt(p, '#om-msg'), '못 읽는 번호를 알림', txt(p, '#om-msg')); p.fill('#om-nt', '20~24, 29~41')
        p.click(SD + ' [data-act=omMin][data-v="5"]'); a = txt(p, '.om-mv'); p.click(SD + ' [data-act=omMin][data-v="-5"]'); p.click(SD + ' [data-act=omMin][data-v="-5"]'); ck([a, txt(p, '.om-mv')] == ['40분', '30분'], '5분씩 늘리고 줄임', [a, txt(p, '.om-mv')])
        p.click(SD + ' [data-act=omClk][data-v="0"]'); ck(p.locator('.om-mv').count() == 0, '«시계 없음»'); p.click(SD + ' [data-act=omClk][data-v="1"]'); ck(txt(p, '.om-mv') == '35분', '다시 재기 = 번호에 맞춘 시간', txt(p, '.om-mv'))
        on = p.input_value('#om-on'); p.fill('#om-due', '2020-01-01'); put(p); ck('마감일이 공개일보다' in txt(p, '#om-msg') and foc(p) == 'om-due', '마감일이 앞서면 알림', txt(p, '#om-msg')); p.fill('#om-due', '')
        p.evaluate("() => { const b = document.querySelector('#om-go'); window.__fx = { lec_omr_put: 300 }; b.click(); b.click(); }"); p.wait_for_timeout(80); ck(txt(p, '#om-go') == '올리는 중' and p.locator('#om-go').is_disabled(), '누르면 «올리는 중»', txt(p, '#om-go')); p.keyboard.press('Escape'); p.wait_for_timeout(60); ck(p.locator(SD + ' .om-tabs').count() == 1, '올리는 동안에는 안 닫힘')
        p.wait_for_timeout(900); a = log(p, 'lec_omr_put'); ck(len(a) == 1, '두 번 눌러도 한 번만 올라감', len(a)); d = a[0]['p_d']
        ck(d['nos'] == list(range(20, 25)) + list(range(29, 42)) and d['mins'] == 35 and d['cls'] == ['c-g1a'] and d['on'] == on and d['due'] is None and d['title'] == '2026년 9월 고1 모의고사', '서버에 보낸 값', d)
        ck('올렸어요' in toast(p) and txt(p, '.om-sx .sx-tt h2') == '2026년 9월 고1 모의고사' and '20~24, 29~41번' in txt(p, '.om-sx .sx-tt') and p.locator('#main .sx-it').count() == 7 and foc(p) == 'omSel', '올린 과제가 바로 골라짐', [toast(p), txt(p, '.om-sx .sx-tt'), foc(p)])
        new(p); ck(ch(p, 'omCls') == ['*고1 A반', '고2 B반'] and ch(p, 'omGr') == ['*고1'], '다음에 열면 학년 · 반이 그대로', [ch(p, 'omCls'), ch(p, 'omGr')]); p.locator(SD + ' [data-act=omKey]').nth(0).click(); p.wait_for_timeout(120); ck(ch(p, 'omNm')[3] == '*직접' and p.input_value('#om-nt') == '20~24, 29~41', '번호도 그대로', ch(p, 'omNm'))
        put(p); ck('이미 올렸어요' in txt(p, '#om-msg') and len(log(p, 'lec_omr_put')) == 1, '같은 시험을 같은 반에 또 올리면 한 번 알림', txt(p, '#om-msg')); put(p); p.wait_for_timeout(300); ck(len(log(p, 'lec_omr_put')) == 2, '한 번 더 누르면 올라감')
        new(p); p.click(SD + ' [data-act=omMore]'); y = ch(p, 'omYr'); ck(len(y) >= 5 and p.locator(SD + ' [data-act=omMore]').count() == 0, '지난 연도 더', y); p.keyboard.press('Escape')
        ok_end(p, '모의고사'); c.close()


PARSE = [('31524 12345', 1, '3 1 5 2 4 1 2 3 4 5', 'seq'), ('1.3 2.1 3.5', 1, '3 1 5', 'pair'), ('18 ③ 19 ① 20 ⑤', 18, '3 1 5', 'pair'), ('③①⑤②④', 1, '3 1 5 2 4', 'seq'), ('21\t22\t23\n3\t1\t5', 21, '3 1 5', 'row'),
         ('101. 3 102. 1 103. 2', 101, '3 1 2', 'pair'), ('101번 ③ 102번 ①', 101, '3 1', 'pair'), ('1. 2, 4 2. 1 3. 주관식', 1, '2,4 1 -', 'pair'), ('3 1 5 2 4', 1, '3 1 5 2 4', 'seq')]


def t_ans():
    """정답 글 여러 꼴 · 못 읽은 말 · 빠진 번호 · 헷갈리는 글 · 한 칸씩 고치기 · 자판"""
    with li.Run() as R:
        c, p = go(R); new(p); p.click(SD + ' [data-act=omSrc][data-v=own]'); p.wait_for_timeout(150)
        if p.locator(SD + ' [data-act=omNw][data-v="1"]').count(): p.click(SD + ' [data-act=omNw][data-v="1"]')
        for t, n1, a, how in PARSE:
            r = p.evaluate("(t) => { const r = LecOmrT._t.parse(t); return [r.no1, r.a.join(' '), r.how]; }", t); ck(r[1] == a and r[2] == how and (how == 'seq' or r[0] == n1), '읽기 · ' + repr(t), r)
        r = p.evaluate("() => { const bad = []; for (const [a, n] of [[['3','1','5'],1],[['3','','5','-','2,4','*'],18],[['1','2',''],1],[['3','','4'],101],[['2,4','2,4','*','-','1'],1]]) { const t = LecOmrT._t.ansText(a, n), r = LecOmrT._t.parse(t.t, t.how); const b = r.a.map(x => x === '1,2,3,4,5' ? '*' : x); while (b.length < a.length) b.push(''); if (b.join('|') !== a.join('|') || (r.how !== 'seq' && r.no1 !== n)) bad.push([a, t, r]); } return bad; }"); ck(not r, '칸을 고친 뒤 다시 쓴 글을 읽으면 같은 정답', r)
        p.fill('#om-kt', '연습 자료 1회'); p.click('#om-tx'); p.keyboard.type('31524 12345 2/4315 5-214'); p.wait_for_timeout(100); n = txt(p, '#om-an'); ck('19문항' in n and '1번부터 19번까지' in n and '주관식 1문항은 채점에서 빠져요' in n, '치는 대로 «19문항»', n); ck(grid(p).startswith('1 ③ / 2 ① / 3 ⑤') and '11 ②④' in grid(p) and '16 주관식' in grid(p), '번호와 답이 바로 그려짐', grid(p)); ck(foc(p) == 'om-tx', '치는 동안 커서 그대로', foc(p)); shot(p, '05 올리는 창 - 정답 이어 치기')
        p.fill('#om-tx', '31524 가나 12'); ck('못 읽은 말: 가나' in txt(p, '#om-an'), '못 읽은 말', txt(p, '#om-an')); p.fill('#om-tx', '1. 3  2. 1  4. 5  5. 2'); ck('3번 정답이 없어요' in txt(p, '#om-an') and '3 ?' in grid(p), '빠진 번호', [txt(p, '#om-an'), grid(p)]); shot(p, '06 정답 - 빠진 번호')
        p.click('#om-gd [data-i="2"]'); ck('3번' in txt(p, '#om-ce'), '빈칸을 누르면 고르는 단추'); p.click('#om-ce [data-v="4"]'); p.wait_for_timeout(100); ck(grid(p) == '1 ③ / 2 ① / 3 ④ / 4 ⑤ / 5 ②' and '없어요' not in txt(p, '#om-an') and '4' in p.input_value('#om-tx'), '한 칸 고침 → 글도 함께', [grid(p), p.input_value('#om-tx')]); p.click('#om-ce [data-v="1"]'); ck('3 ①④' in grid(p), '정답 둘', grid(p)); p.click('#om-ce [data-v="*"]'); ck('3 모두' in grid(p), '모두 맞음', grid(p)); shot(p, '07 정답 - 한 문항 고치기')
        p.focus('#om-gd [data-i="0"]'); p.keyboard.type('55'); ck(grid(p).startswith('1 ⑤ / 2 ⑤') and p.evaluate("() => document.activeElement.getAttribute('data-i')") == '2', '칸 위에서 숫자 = 넣고 다음 칸', grid(p)); p.keyboard.press('End'); p.keyboard.press('ArrowLeft'); ck(p.evaluate("() => document.activeElement.getAttribute('data-i')") == '3', '화살표로 옮기기'); p.keyboard.press('Delete'); ck('4 ?' in grid(p), 'Delete = 비우기', grid(p))
        p.fill('#om-tx', '1 3 2 1 3 5 4 2'); n = txt(p, '#om-an'); ck('번갈아 있는 글로 읽었어요' in n and '4문항' in n, '번호와 답이 헷갈리는 글을 알림', n); shot(p, '08 정답 - 헷갈리는 글'); p.click(SD + ' [data-act=omHow]'); p.wait_for_timeout(120); ck('8문항' in txt(p, '#om-an'), '«답만 차례로 읽기»', txt(p, '#om-an')); p.click(SD + ' [data-act=omHow]'); p.wait_for_timeout(120); ck('4문항' in txt(p, '#om-an'), '되돌리기', txt(p, '#om-an'))
        p.fill('#om-tx', '가나다'); ck('읽은 정답이 없어요' in txt(p, '#om-an') and grid(p) == '', '하나도 못 읽음', txt(p, '#om-an')); p.fill('#om-tx', ''); ck(txt(p, '#om-an') == '', '비우면 말도 없음'); put(p); ck('정답을 넣어' in txt(p, '#om-msg') and foc(p) == 'om-tx', '정답이 비면 알림', txt(p, '#om-msg'))
        p.fill('#om-tx', '----'); put(p); ck('채점할 정답이 하나도' in txt(p, '#om-msg') or '정답을 넣어' in txt(p, '#om-msg'), '주관식뿐이면 막음', txt(p, '#om-msg'))
        ok_end(p, '정답글'); c.close()


def t_new():
    """문제집 · 학원 자료: 새로 넣기 → 과제 · 전에 넣은 것 · 첫 번호 · 정답은 들어갔는데 과제가 실패"""
    with li.Run() as R:
        c, p = go(R); new(p); p.click(SD + ' [data-act=omSrc][data-v=book]'); p.wait_for_timeout(150); ck(ch(p, 'omNw') == ['*전에 넣은 것', '새로 넣기'] and p.locator(SD + ' .om-k').count() >= 1, '전에 넣은 것이 먼저', [ch(p, 'omNw'), txt(p, '.om-kl')]); shot(p, '09 올리는 창 - 문제집')
        put(p); ck('시험을 골라' in txt(p, '#om-msg'), '안 고르면 알림', txt(p, '#om-msg')); p.click(SD + ' [data-act=omNw][data-v="1"]'); ck(foc(p) == 'om-kt', '새로 넣기 → 이름 칸', foc(p)); put(p); ck('이름을 적어' in txt(p, '#om-msg'), '이름이 비면 알림', txt(p, '#om-msg'))
        p.fill('#om-kt', '연습 문제집 7회'); p.fill('#om-tx', '31524 12345'); p.fill('#om-n1', '121'); ck('121번부터 130번까지' in txt(p, '#om-an') and '전체 121~130' in ch(p, 'omNm')[0], '첫 번호 121', [txt(p, '#om-an'), ch(p, 'omNm')]); p.fill('#om-n1', ''); put(p); ck('첫 번호' in txt(p, '#om-msg'), '첫 번호가 비면 알림', txt(p, '#om-msg')); p.fill('#om-n1', '121')
        ck(ch(p, 'omClk') == ['시간 재기', '*시계 없음'], '문제집은 시계 없음이 먼저', ch(p, 'omClk')); p.select_option('#om-g', '고1'); p.select_option('#om-ty', 'R13'); cls(p, '고1 A반'); p.wait_for_timeout(80)
        p.evaluate(HOOK, {'lec_omr_put': 'net'}); put(p); ck('인터넷' in txt(p, '#om-msg') and p.locator('#om-go').is_enabled(), '과제만 실패 = 그 자리에서 알림', txt(p, '#om-msg')); p.evaluate(HOOK, {}); put(p); p.wait_for_timeout(300); k = log(p, 'lec_omr_key_put'); ck(len(k) == 1 and len(log(p, 'lec_omr_put')) == 2, '다시 눌러도 정답은 한 벌', [len(k), len(log(p, 'lec_omr_put'))])
        k = k[0]['p_d']; ck(k['kd'] == 'book' and k['title'] == '연습 문제집 7회' and k['no1'] == 121 and k['ans'] == list('3152412345') and k['ty'] == ['R13'] * 10 and k['g'] == '고1', '서버에 보낸 정답', k); d = log(p, 'lec_omr_put')[-1]['p_d']; ck(d['nos'] == list(range(121, 131)) and d['mins'] is None, '과제의 번호', d); ck('121~130번' in txt(p, '.om-sx .sx-tt'), '결과 머리의 번호', txt(p, '.om-sx .sx-tt'))
        new(p); ck(ch(p, 'omSrc')[1] == '*문제집' and any('연습 문제집 7회' in x for x in ch(p, 'omKey')), '다음에는 문제집이 먼저 · 방금 넣은 것도', [ch(p, 'omSrc'), ch(p, 'omKey')]); p.locator(SD + ' .om-k', has_text='7회').click(); p.wait_for_timeout(120); p.click(SD + ' [data-act=omNm][data-v=own]'); p.fill('#om-nt', '121~125'); ck(txt(p, '#om-nn') == '5문항', '100번 넘는 번호 직접', txt(p, '#om-nn')); p.keyboard.press('Control+Enter'); p.wait_for_timeout(500)
        ck('이미 올렸어요' in txt(p, '#om-msg'), 'Ctrl+Enter 도 같은 길', txt(p, '#om-msg')); p.keyboard.press('Control+Enter'); p.wait_for_timeout(700); ck('121~125번' in txt(p, '.om-sx .sx-tt'), '번호 다섯만', txt(p, '.om-sx .sx-tt')); ok_end(p, '새로넣기'); c.close()


def t_fail():
    """서버 답마다 쉬운 말 · 목록과 결과를 못 불러올 때"""
    W = {'net': '인터넷 연결', 'boom': '잠시 뒤', 'cls': '맡은 반에만', 'input': '입력을 확인', 'owner': '원장님만', 'forbidden': '선생님 계정', 'none': '다시 불러오기'}
    with li.Run() as R:
        c, p = go(R); new(p); p.locator(SD + ' [data-act=omKey]').nth(0).click(); cls(p, '고1 A반')
        put(p); ck('이미 올렸어요' in txt(p, '#om-msg'), '이미 올린 시험 알림', txt(p, '#om-msg'))
        for e, w in W.items():
            p.evaluate(HOOK, {'lec_omr_put': e}); put(p); ck(w in txt(p, '#om-msg') and p.locator('#om-go').is_enabled(), '올리기 실패 · ' + e, txt(p, '#om-msg'))
        shot(p, '10 올리기 실패'); p.keyboard.press('Escape'); p.wait_for_timeout(200)
        p.evaluate(HOOK, {'lec_omr_staff': 'net'}); sel(p, '2024년 9월'); ck('결과를 불러오지 못했어요' in txt(p, '.om-sx .sx-r'), '결과를 못 불러옴', txt(p, '.om-sx .sx-r')); p.evaluate(HOOK, {}); p.click('.pgh [data-act=reload]'); p.wait_for_timeout(900); ck('5명 중 1명 냄' in txt(p, '.om-sx .sx-r'), '다시 불러오기로 나옴', txt(p, '.om-sx .sx-r')[:200]); c.close()
        c, p = go(R); p.evaluate(HOOK, {'lec_omr_box': 'net'}); p.click(NEW); p.wait_for_timeout(400); ck('시험 목록을 불러오지 못했어요' in txt(p, SD), '시험 목록을 못 불러옴', txt(p, SD)); p.evaluate(HOOK, {}); p.click(SD + ' [data-act=omBox]'); p.wait_for_timeout(400); ck(ch(p, 'omGr') == ['*고1'], '다시 불러오기로 이어짐', txt(p, SD)); ok_end(p, '실패'); c.close()


def t_edit():
    """고치기: 시작한 학생이 없을 때 · 있을 때 · 숨기기 · 100번 넘는 과제"""
    with li.Run() as R:
        c, p = go(R); sel(p, '2026년 10월'); p.click('#main [data-act=omEdit]'); p.wait_for_timeout(450); ck(txt(p, '#sd-t') == 'OMR 과제 고치기' and ch(p, 'omNm')[0] == '*전체 1~45' and p.locator(SD + ' [data-act=omSrc]').count() == 0, '아무도 시작 안 함 = 번호도 고침', ch(p, 'omNm')); shot(p, '11 고치기 - 시작 전')
        p.click(SD + ' [data-act=omNm][data-v=read]'); p.fill('#om-tt', '10월 독해만'); put(p); p.wait_for_timeout(400); ck('고쳤어요' in toast(p) and '10월 독해만' in txt(p, '.om-sx .sx-tt') and '18~45번 · 48분' in txt(p, '.om-sx .sx-tt'), '고친 값이 보임', txt(p, '.om-sx .sx-tt'))
        sel(p, '2025년 9월'); p.click('#main [data-act=omEdit]'); p.wait_for_timeout(450); ck('시작한 학생이 7명 있어 번호는 그대로예요' in txt(p, SD) and p.locator(SD + ' [data-act=omNm]').count() == 0, '시작한 학생이 있으면 번호는 그대로', txt(p, SD)); shot(p, '12 고치기 - 시작한 학생 있음'); p.fill('#om-tt', '9월 모의고사 다시'); put(p); p.wait_for_timeout(300); d = log(p, 'lec_omr_put')[-1]['p_d']; ck(d['nos'] == list(range(1, 46)) and '9월 모의고사 다시' in txt(p, '.om-sx .sx-tt'), '이름은 고쳐짐', txt(p, '.om-sx .sx-tt'))
        sel(p, '구문 확인'); p.click('#main [data-act=omHide]'); p.wait_for_timeout(700); ck('숨겼어요' in toast(p) and '숨김' in txt(p, '.om-sx .sx-tt') and log(p, 'lec_omr_put')[-1]['p_d']['nos'] == list(range(101, 111)), '숨기기(101~110번)', [toast(p), txt(p, '.om-sx .sx-tt')]); shot(p, '13 숨긴 과제'); p.click('#main [data-act=omHide]'); p.wait_for_timeout(700); ck('숨김' not in txt(p, '.om-sx .sx-tt'), '다시 보이기')
        p.click('#main [data-act=omEdit]'); p.wait_for_timeout(400); p.click(SD + ' [data-act=omNm][data-v=own]'); p.fill('#om-nt', '101~105'); put(p); p.wait_for_timeout(300); ck('101~105번' in txt(p, '.om-sx .sx-tt'), '100번 넘는 과제의 번호 고치기', txt(p, '.om-sx .sx-tt'))
        sel(p, '빈칸 연습'); p.click('#main [data-act=omEdit]'); p.wait_for_timeout(300); p.evaluate(HOOK, {'lec_omr_put': 'tried'}); put(p); ck('방금 시작한 학생이' in txt(p, '#om-msg'), '그 사이 시작한 학생', txt(p, '#om-msg')); ok_end(p, '고치기'); c.close()


def t_key():
    """들어 있는 정답 보기 · 고치기 · 쓰는 과제가 있을 때 · 지우기"""
    with li.Run() as R:
        c, p = go(R); new(p); p.locator(SD + ' [data-act=omKey]').nth(0).click(); p.wait_for_timeout(120); p.click(SD + ' [data-act=omKed]'); p.wait_for_timeout(400); ck(txt(p, '#sd-t') == '정답 고치기' and '45문항' in txt(p, '#om-an') and '이 정답을 써요' in txt(p, SD), '모의고사 정답(원장님)', txt(p, SD)[:300]); shot(p, '14 정답 고치기')
        p.click('#om-gd [data-i="4"]'); b = grid(p); p.click('#om-ce .chip:not(.on)'); p.wait_for_timeout(80); put(p); p.wait_for_timeout(400); ck('정답을 고쳤어요' in toast(p) and txt(p, '#sd-t') == 'OMR 채점 올리기' and ch(p, 'omKey')[0].startswith('*9월'), '저장하면 올리는 창으로 돌아옴', [toast(p), txt(p, '#sd-t')])
        p.click(SD + ' [data-act=omKed]'); p.wait_for_timeout(300); ck(grid(p) != b, '고친 정답이 남음'); p.fill('#om-tx', '31524'); put(p); ck('6~45번 정답이 비었어요' in txt(p, '#om-msg') and not [x for x in log(p, 'lec_omr_key_put')[1:]], '쓰는 과제가 있으면 정답을 비울 수 없음', txt(p, '#om-msg')); p.keyboard.press('Escape'); p.wait_for_timeout(150); ck(txt(p, '#sd-t') == 'OMR 채점 올리기', 'Esc = 올리는 창으로', txt(p, '#sd-t'))
        p.click(SD + ' [data-act=omSrc][data-v=book]'); p.click(SD + ' [data-act=omNw][data-v="1"]'); p.fill('#om-kt', '지울 자료'); p.fill('#om-tx', '12345'); cls(p, '고1 A반'); p.evaluate(HOOK, {'lec_omr_put': 'net'}); put(p); p.evaluate(HOOK, {}); p.click(SD + ' [data-act=omKed]'); p.wait_for_timeout(350); ck(p.locator(SD + ' [data-act=omKdel]').count() == 1, '아무 과제도 안 쓰면 지울 수 있음'); p.click(SD + ' [data-act=omKdel]'); ck('되돌릴 수 없어요' in txt(p, SD) and foc(p) == 'omKdelNo', '한 번 더 물음', foc(p)); p.click(SD + ' [data-act=omKdelYes]'); p.wait_for_timeout(400); ck('지웠어요' in toast(p) and txt(p, '#sd-t') == 'OMR 채점 올리기' and '지울 자료' not in txt(p, SD), '지운 뒤 올리는 창으로', txt(p, SD)[:200])
        ok_end(p, '정답고치기'); c.close()


def t_del():
    """지우기: 무엇이 사라지는지 말하고 한 번 더 물음"""
    with li.Run() as R:
        c, p = go(R); sel(p, '2025년 9월'); p.click('#main [data-act=omDelAsk]'); p.wait_for_timeout(150); a = txt(p, '#main .sx-ask'); ck('학생 7명의 답과 걸린 시간' in a and '되돌릴 수 없어요' in a and foc(p) == 'omDelNo', '무엇이 사라지는지 · 초점은 «그만두기»', [a, foc(p)]); shot(p, '15 지우기 물음'); p.click('#main [data-act=omDelNo]'); ck(p.locator('#main .sx-ask').count() == 0 and not log(p, 'lec_omr_del'), '그만두기')
        p.click('#main [data-act=omDelAsk]'); p.evaluate(HOOK, {'lec_omr_del': 'net'}); p.click('#main [data-act=omDelYes]'); p.wait_for_timeout(300); ck('인터넷' in toast(p) and p.locator('#main .sx-it').count() == 6, '실패하면 그대로', toast(p)); p.evaluate(HOOK, {}); p.click('#main [data-act=omDelYes]'); p.wait_for_timeout(700); ck('지웠어요' in toast(p) and p.locator('#main .sx-it').count() == 5 and '2025년 9월' not in txt(p, '#main'), '지움', toast(p))
        for i in range(5): p.click('#main [data-act=omDelAsk]'); p.click('#main [data-act=omDelYes]'); p.wait_for_timeout(600)
        ck('아직 올린 과제가 없어요' in txt(p, '#main') and p.locator('#main .sx-r').count() == 0, '모두 지우면 첫 시작 안내', txt(p, '#main')); shot(p, '16 과제가 없을 때'); audit(p, '빈 화면'); ok_end(p, '지우기'); c.close()


# 연습 자료(class-mock-omr.js 의 O3)를 손으로 센 값: 학생 → 맞은 수 · 틀린 번호
HAND = {'김하늘': [8, 21, 24, 29, 31, 33, 35, 36, 38, 40], '이바다': [3, 12, 20, 21, 23, 24, 31, 32, 33, 36, 38, 40, 41], '최새봄': [21, 29, 31, 34, 36, 37, 38, 40], '한겨울': [29, 31],
        '윤가람': [1, 5, 8, 11, 15, 19, 21, 22, 25, 28, 29, 30, 31, 32, 33, 35, 36, 39, 40, 42], '서은별': []}


def kv(p): return p.evaluate("() => { const o = {}; document.querySelectorAll('#sd .om-kv dt').forEach(e => { o[e.innerText.trim()] = e.nextElementSibling.innerText.trim(); }); return o; }")
def br(p, t): return p.evaluate("(t) => { const s = [...document.querySelectorAll('#sd .om-cd')].find(e => { const h = e.querySelector('h3'); return h && h.childNodes[0].nodeValue === t; }); return s ? [...s.querySelectorAll('.om-br')].map(e => { const i = e.querySelector('b i'), u = e.querySelector('b u'), m = e.querySelector('em'), f = e.querySelector('.few'); return [e.querySelector('span').innerText, m ? m.innerText : f.innerText, i ? parseFloat(i.style.width) : 0, u ? parseFloat(u.style.left) : null, e.classList.contains('t')]; }) : null; }", t)
def heads(p): return p.evaluate("() => [...document.querySelectorAll('#sd .om-cd h3, #sd .om-fo')].map(e => e.childNodes[0].nodeValue)")
def big(p): return txt(p, SD + ' .om-big'), p.evaluate("() => document.querySelector('#sd .om-big').nextElementSibling.innerText")
def dos(p): return p.evaluate("() => [...document.querySelectorAll('#sd .om-do')].map(e => [e.querySelector('i').innerText, (e.querySelector('b') || e.querySelector('p')).innerText, [...e.querySelectorAll('.btn')].map(b => b.innerText + (b.classList.contains('fill') ? '*' : ''))])")
def stu(p, n): p.click('#main .om-nm:has-text("%s")' % n); p.wait_for_timeout(450)
def shut(p): p.click(SD + ' .x'); p.wait_for_timeout(150)


CO, CN = 'vslotm', dict(zip('vslotm', ('어휘', '구문', '논리', '보기', '시간', '실수')))   # 막힌 곳 여섯 갈래의 차례와 이름
def cat(w): o = {}; [o.__setitem__(x[0], o.get(x[0], 0) + 1) for x in (w or {}).values()]; return sorted(o.items(), key=lambda x: (-x[1], CO.index(x[0])))   # {번호: 막힌 곳} → 많은 차례 [(갈래, 수)]
def flat(t): return re.sub(r'\s+', ' ', t.replace('\u00a0', ' ')).strip()
def nmof(p, k): return p.evaluate("(k) => LecOmrD.wy(k)", k)
def fo(p):
    for i in range(p.locator(SD + ' .om-fo').count()): p.locator(SD + ' .om-fo').nth(i).click(); p.wait_for_timeout(80)


def full(p, n):   # 창 안의 글이 다 보이게 화면을 길게 해서 한 장
    if not li.SHOT: return
    v = p.viewport_size; h = p.evaluate("() => { const e = document.querySelector('#sd'); return [e, ...e.querySelectorAll('.db')].reduce((m, x) => Math.max(m, x.scrollHeight), 0) + 260; }")
    p.set_viewport_size({'width': v['width'], 'height': max(v['height'], h)}); p.wait_for_timeout(250); shot(p, n); p.set_viewport_size(v); p.wait_for_timeout(100)


def one_green(p, n): a = p.evaluate("() => ['#sd', '#main .om-sx'].map(s => [...document.querySelectorAll(s + ' .btn.fill')].filter(e => e.offsetWidth).length)"); ck(a[0] <= 1 and a[1] <= 1, n + ' · 초록 단추는 한 화면에 하나', a)


def t_res():
    """결과: 차례 · 셋 · 학생 표의 숫자를 손셈과 견줌 · 이름을 누르면 틀린 번호 · 안 낸 학생"""
    with li.Run() as R:
        c, p = go(R, h=1300); sel(p, '2025년 9월'); shot(p, '17 결과', True); t = txt(p, '.om-sx .sx-r')
        ix = [t.find(x) for x in ('확인 시험지 모두 뽑기', '9명 중 6명 냄', '31번', '70분 안에', '안 낸 학생 3명')]; ck(-1 not in ix and ix == sorted(ix), '차례: 단추 → 많이 틀린 셋 → 학생 → 안 낸 학생', ix)
        b = p.evaluate("() => [...document.querySelectorAll('#main .om-hd .btn')].map(e => [e.innerText.trim(), e.classList.contains('fill'), e.disabled, Math.round(e.offsetHeight), parseFloat(getComputedStyle(e).borderTopLeftRadius) * 2 >= e.offsetHeight - 1])"); ck(b == [['확인 시험지 모두 뽑기', True, False, 46, True], ['오답 시험지', False, False, 46, True]], '단추 둘: 초록 하나 · 상아 하나 · 알약 · 오답 시험지는 언제든', b); ck('확인 시험지는 뽑으면 학생 앱에도 바로 열려요' in t, '뽑으면 앱에도 열린다는 말')
        cnt = {}; [cnt.__setitem__(n, cnt.get(n, 0) + 1) for b in HAND.values() for n in b]; top = sorted(cnt, key=lambda n: (-cnt[n], n))[:3]
        q = p.evaluate("() => [...document.querySelectorAll('#main .om-top li')].map(e => e.innerText.replace(/\\s*\\n+\\s*/g, ' '))"); ck(len(q) == 3 and all(q[i].startswith('%d번' % n) and '6명 중 %d명 틀림' % cnt[n] in q[i] for i, n in enumerate(top)), '많이 틀린 셋 = 손셈 %s' % [(n, cnt[n]) for n in top], q)
        th = p.evaluate("() => [...document.querySelectorAll('#main .om-t.res th')].map(e => e.innerText.trim())"); ck(th == ['학생', '70분 안에', '끝까지', '걸린 시간', '왜 틀렸나', '확인 시험'], '표 여섯 칸', th)
        rows = p.evaluate("() => [...document.querySelectorAll('#main .om-t.res tbody tr')].map(r => [r.querySelector('.om-nm>span:last-child').innerText + (r.querySelector('.late') ? ' | ' + r.querySelector('.late').innerText : '')].concat([...r.children].slice(1).map(e => e.innerText.trim().replace(/\\s*\\n+\\s*/g, ' | '))))"); ck([r[0].split(' | ')[0] for r in rows] == ['김하늘', '서은별', '윤가람', '이바다', '최새봄', '한겨울'], '이름 차례(가나다)', [r[0] for r in rows])
        for r in rows: n = r[0].split(' | ')[0]; ck(r[2].split()[0] == str(45 - len(HAND[n])), n + ' = 끝까지 %d문항 맞음' % (45 - len(HAND[n])), r)
        g = {r[0].split(' | ')[0]: r for r in rows}; ck([g[k][3] for k in ('김하늘', '이바다', '윤가람', '최새봄')] == ['77분', '69분', '–', '87분'], '걸린 시간(4620초 77 · 4140초 69 · 시계 없이 · 5220초 87)', [g[k][3] for k in g]); ck('늦게 냄' in g['최새봄'][0] and '늦게' not in g['이바다'][0], '마감 뒤에 낸 학생', g['최새봄'][0])
        lk = p.evaluate("() => { const o = {}; LecMock.staff; const d = LecMock.db(); return LecMock.staff.__r.call(LecMock.staff, 'lec_omr_staff', { p_id: LecMock.omr.ids.O3 }).then(r => { r.rows.forEach(x => { o[x.name] = [x.lok == null && x.clk && x.used ? x.ok : x.lok, x.lok == null && x.clk && x.used ? x.pt : x.lpt, x.pt, x.wy, x.lok, x.left.length]; }); return o; }); }")
        ck(all(g[k][1] == ('–' if lk[k][0] is None else '%d %s점' % (lk[k][0], lk[k][1])) and g[k][2].endswith('%s점' % lk[k][2]) for k in g), '70분 안에 · 끝까지의 점수 = 서버 값', [g, lk]); ck([k for k in g if g[k][1] == '–'] == ['윤가람'] and all(g[k][1] == g[k][2] for k in ('서은별', '이바다', '한겨울')) and [k for k in g if lk[k][4] is not None] == ['김하늘', '최새봄'], '시간 안에 다 풀었으면 두 칸이 같음 · 시계 없이 푼 학생만 «–»', [[k, g[k][1], g[k][2]] for k in g])
        for k in g:
            z = lk[k][3] or {}; w = flat(g[k][4]); q = ' · '.join('%s %d' % (CN[a], n) for a, n in cat(z)[:3]); ck(w.startswith(q) and (w[len(q):].strip(' |') in ('', '다시 풀 문항 %d' % lk[k][5])) if z else w == '모두 맞음' if not HAND[k] else '다시 안 풀었어요' in w, k + ' · 왜 틀렸나 = 많은 갈래 셋까지 · 서버 값', [w, q, z])
        ck(any(len(cat(lk[k][3])) > 3 for k in g), '갈래가 넷 이상인 학생이 있어도 셋만', {k: cat(lk[k][3]) for k in g})
        ck('다시 풀 문항 8' in g['김하늘'][4], '다시 풀 문항 수', g['김하늘'][4]); ck(g['이바다'][5] == '8 / 10' and g['서은별'][5] == '–', '확인 시험 결과', [g['이바다'][5], g['서은별'][5]])
        # 틀린 번호 · 까닭 모두 · 확인 시험지 단추는 이름을 눌러 보는 창에
        for k in g:
            stu(p, k); z = kv(p); b = HAND[k]; ck(z['틀린 번호'].replace(' ', '') == ('·'.join(map(str, b)) if b else '모두맞음') and '45문항 중 %d문항 맞음' % (45 - len(b)) in z.get('끝까지', z.get('맞은 수', '')), k + ' 창 = 틀린 번호 %d개' % len(b), z); ck(p.locator(SD + ' [data-act=omPrn]').count() == (2 if b else 0), k + ' 창 · 시험지 단추', z)
            if k == '김하늘': ck(z['걸린 시간'] == '77분 · 1번 멈춤' and '다시 풀 문항 8' in z['왜 틀렸나'] and '시간 ' in z['왜 틀렸나'] and '먼저 할 것' not in z, '김하늘 창 · 시간과 까닭', z)
            if k == '윤가람': ck(z['걸린 시간'] == '시계 없이' and '아직 다시 안 풀었어요' in z['왜 틀렸나'] and '먼저 할 것' not in z, '윤가람 창', z)
            if k == '최새봄': ck(z['걸린 시간'] == '87분 · 2번 멈춤 · 늦게 냄', '최새봄 창', z)
            if k == '이바다': ck(z['먼저 할 것'] == (lambda c: {'v': '어휘 세트부터', 's': '문장 해석부터', 'l': '요지와 전개 찾기', 'o': '보기 견주기', 't': '70분 재며 풀기'}[c[0][0]])([x for x in cat(lk[k][3]) if x[0] != 'm']) and z['확인 시험'] == '10문항 중 8문항 맞음', '이바다 창 · 먼저 할 것 · 확인 시험', z)
            if k == '한겨울': ck('먼저 할 것' not in z, '먼저 할 것은 다시 푼 문항이 셋 이상일 때만', z)
            if lk[k][3]:   # 갈래마다 한 줄 · 세부마다 번호: 한 문항도 빠지거나 겹치지 않음
                L = [flat(x) for x in p.evaluate("() => [...document.querySelectorAll('#sd .om-kv .om-wl')].map(e => e.innerText)")]; L = [x for x in L if '다시 풀 문항' not in x]; o = {}
                for x in L:
                    a, r = x.split(' ', 1)
                    for y in r.split(', '): v = re.match(r'(.*?)((?:\d+번(?: · )?)+)$', y); [o.__setitem__(n, (a, v.group(1).strip())) for n in re.findall(r'\d+', v.group(2))]
                e = {n: (lambda y: (y['a'], y['b']))(nmof(p, x)) for n, x in lk[k][3].items()}; ck(o == e and [x.split(' ')[0] for x in L] == [CN[a] for a, _ in cat(lk[k][3])] and sum(len(re.findall(r'\d+번', x)) for x in L) == len(e), k + ' 창 · 갈래마다 한 줄 · 번호 %d개가 서버와 같음' % len(e), [L, lk[k][3]])
            shut(p)
        no = txt(p, '#main .om-no'); ck([x in no for x in ('강노을', '박구름', '푸는 중', '정단비')] == [True] * 4, '안 낸 학생 셋', no)
        audit(p, '결과'); one_green(p, '결과'); sel(p, '구문 확인'); s = txt(p, '.om-sx .sx-r'); ck('아직 낸 학생이 없어요' in s and p.locator('#main [data-act=omPrn]').count() == 0, '낸 학생이 없으면 단추 대신 글', s); shot(p, '18 결과 - 낸 학생 없음')
        p.evaluate("() => { const d = LecMock.db(), o = LecMock.omr.ids.O3; Object.keys(d.om.tr).forEach(k => { if (k.startsWith(o) && !k.includes('s1005')) delete d.om.tr[k]; }); LecMock.save(d); }"); sel(p, '2025년 9월'); s = txt(p, '.om-sx .sx-r'); ck('9명 중 1명 냄' in s and '틀린 문항이 없어서 뽑을 시험지가 없어요' in s and p.locator('#main [data-act=omPrn]').count() == 0, '모두 맞았으면 단추 대신 까닭', s)
        ok_end(p, '결과'); c.close()
        # 세트 목록: 한 학생에게만 연 세트는 «반 없음» 대신 그 이름
        c, p = go(R, open_=False); p.evaluate("() => { const d = LecMock.db(), s = d.set[0], z = JSON.parse(JSON.stringify(s)); z.id = 'aaaa0000-0000-4000-8000-000000000001'; z.title = '한 학생 세트'; z.class_ids = []; z.sids = ['s1002|이바다']; z.fold = false; z.box_id = null; z.box = null; z.hidden = false; d.set.push(z); LecMock.save(d); }"); p.reload(); p.wait_for_selector('.tabs [data-v=omr]'); p.click('.tabs [data-v=set]'); p.wait_for_timeout(800); m = p.evaluate("() => [...document.querySelectorAll('#main .sx-it')].filter(e => e.innerText.includes('한 학생 세트')).map(e => e.querySelector('.m').innerText)"); ck(len(m) == 1 and m[0].startswith('이바다 · '), '세트 목록에 학생 이름', m); ok_end(p, '세트 목록'); c.close()


def whos(p, no):   # 문항 창의 «왜 틀렸나» = 그 문항에서 막힌 학생의 이름 모두(한 명도 빠지거나 겹치지 않음)
    a = p.evaluate("() => { const h = [...document.querySelectorAll('#sd h3')].find(e => e.textContent === '왜 틀렸나'), d = h && h.nextElementSibling; return d ? [...d.querySelectorAll('dt')].map(e => [e.innerText.trim(), e.nextElementSibling.innerText.replace(/\\u00a0/g, ' ').trim()]) : []; }")
    z = p.evaluate("(no) => LecMock.staff.__r.call(LecMock.staff, 'lec_omr_staff', { p_id: LecMock.omr.ids.O3 }).then(r => r.rows.filter(x => (x.wy || {})[no]).map(x => [x.name, LecOmrD.wy(x.wy[no]).a, LecOmrD.wy(x.wy[no]).b]))", no); o = {}
    for n, c, b in z: o.setdefault((c, b), []).append(n)
    ck(sorted(a) == sorted([c, (b + ' ' if b else '') + ' · '.join(n)] for (c, b), n in o.items()), '%d번 창 · 왜 틀렸나 = 학생 %d명' % (no, len(z)), [a, z]); return len(z)


def t_card():
    """많이 틀린 문제: 지문 · 강한 요지 문장 밑줄 · 학생이 쓴 근거 · 보기 답"""
    with li.Run() as R:
        c, p = go(R); sel(p, '2025년 9월'); p.click('#main .om-q >> nth=0'); p.wait_for_timeout(250); t = txt(p, SD); ck('31번 · 빈칸' in t and '6명 중 5명 틀림' in t and '④를 고른 학생 3명' in t and all(x in t for x in ('학생이 쓴 근거', '보기 답', '핵심 어휘')) and p.locator(SD + ' .om-op li').count() == 5, '지문 · 보기 다섯 · 쓴 근거 · 보기 답 · 어휘', t[:300]); ck(p.evaluate("() => { const e = document.querySelectorAll('#sd .om-op li em'); return [...e].reduce((a, x) => a + (parseInt(x.textContent.replace(/^정답 · /, '')) || 0), 0); }") == 5, '보기마다 고른 학생 수(비운 1명 빼고 다섯)')
        full(p, '19 많이 틀린 문제의 지문'); audit(p, '지문'); x = p.evaluate(EVEN, '#sd .od-p'); ck(x['p'] == x['ev'] == 1 and x['l'] > 4 and not x['bad'], '영어 지문 = 모든 줄이 양쪽에 붙음', x)
        w = p.evaluate("() => [...document.querySelectorAll('#sd .om-wr li')].map(e => [e.querySelector('b').innerText, e.querySelector('p').innerText])"); z = p.evaluate("() => LecMock.staff.__r.call(LecMock.staff, 'lec_omr_staff', { p_id: LecMock.omr.ids.O3 }).then(r => [r.wr['31'].map(x => [r.rows.find(y => y.sid === x[0]).name, x[2]]), LecOmrD.see(r.cards[31]).length, r.cards[31].s.length])"); ck(w == z[0] and len(w) >= 1, '쓴 근거 = 서버의 이름과 글', [w, z[0]]); whos(p, 31)
        p.keyboard.press('Escape'); p.wait_for_timeout(200); ck(foc(p) == 'omCard', '닫으면 그 문제로 초점', foc(p))
        for i in (1, 2): p.click('#main .om-q >> nth=%d' % i); p.wait_for_timeout(250); ck(len(txt(p, SD + ' .om-ps')) > 60 and 'undefined' not in txt(p, SD) and 'null' not in txt(p, SD), txt(p, '#sd-t') + ' 창', txt(p, SD)[:200]); whos(p, int(re.match(r'\d+', txt(p, '#sd-t')).group())); full(p, '20 지문 - ' + txt(p, '#sd-t').replace(' · ', ' ')); shut(p)
        ok_end(p, '지문'); c.close()
        # 41번: 강한 문장 셋 모두 밑줄 · 쓴 글과 이름은 글자로만 · 빈 글 = 모르겠어요 · 글이 없으면 절도 없음 · 지문 없는 문항
        c, p = go(R); p.evaluate("""() => { const s = LecMock.staff, r0 = s.rpc; s.rpc = function (fn, a) { return r0.call(s, fn, a).then(r => { if (fn === 'lec_omr_staff' && r.cards) { const x = window.__m || {};
            if (x.top) { r.dist = r.dist; r.nos.forEach((n, i) => { if (r.dist[i]) r.dist[i] = r.dist[i]; }); }
            if (x.wr) r.wr = x.wr(r); if (x.nm) r.rows.forEach(y => { if (y.name === '이바다') y.name = x.nm; }); if (x.nocard) delete r.cards[31]; } return r; }); };
          window.__m = { nm: '<img src=x onerror=alert(1)>', wr: r => ({ 31: [[r.rows.find(y => y.name === '이바다').sid, 1, '<b>굵게</b> & "따옴"'], [r.rows.find(y => y.name === '최새봄').sid, null, '  ']] }) }; }""")
        sel(p, '2025년 9월'); p.click('#main .om-q >> nth=0'); p.wait_for_timeout(250); w = p.evaluate("() => [document.querySelectorAll('#sd .om-wr img, #sd .om-wr p b').length, [...document.querySelectorAll('#sd .om-wr li')].map(e => [e.querySelector('b').innerText, e.querySelector('p').innerText, e.querySelector('p').className])]"); ck(w == [0, [['<img src=x onerror=alert(1)>', '<b>굵게</b> & "따옴"', ''], ['최새봄', '모르겠어요', 'no']]], '쓴 글과 이름은 글자로만 · 빈 글은 흐린 «모르겠어요»', w); shut(p); ck(p.evaluate("() => document.querySelectorAll('#main .om-sx img').length") == 0, '표의 이름도 글자로만')
        p.evaluate("() => { window.__m = { wr: () => ({}) }; }"); sel(p, '빈칸 연습'); sel(p, '2025년 9월'); p.click('#main .om-q >> nth=0'); p.wait_for_timeout(250); ck('학생이 쓴 근거' not in txt(p, SD), '쓴 학생이 없으면 절도 없음'); shut(p)
        p.evaluate("() => { window.__m = { nocard: 1 }; }"); sel(p, '빈칸 연습'); sel(p, '2025년 9월'); p.click('#main .om-q >> nth=0'); p.wait_for_timeout(250); t = txt(p, SD); ck('앱에 지문이 없어요' in t and '3명' in t and p.locator(SD + ' .om-ps').count() == 0, '지문이 없는 문항은 보기마다 고른 학생 수만', t); audit(p, '지문 없음'); shut(p)
        n = p.evaluate("""() => { const d = LecOmrD, r = LecMock.staff; return r.__r.call(r, 'lec_omr_staff', { p_id: LecMock.omr.ids.O3 }).then(z => Object.keys(z.cards).map(k => { const c = z.cards[k], e = document.createElement('div'); e.innerHTML = d.pass(c, { k: d.see(c), me: d.see(c)[0], a: 0, c: true, p: 0 }); return [k, d.see(c).length, e.querySelectorAll('.od-k').length]; })); }"""); ck(any(x[1] > 1 for x in n), '강한 요지 문장이 여럿인 지문이 있음', n)
        ok_end(p, '지문 · 글자'); c.close()


def t_stu():
    """학생 창: 머리 · 유형별 표(손셈) · 비율 · 다시 풀게 하기"""
    with li.Run() as R:
        c, p = go(R, h=1000); sel(p, '2025년 9월'); stu(p, '김하늘'); t = txt(p, SD); ck('김하늘' == txt(p, '#sd-t') and '고1 A반' in t and '모의고사 6회 · 270문항' in t, '머리: 이름 · 반 · 회차와 문항 수', t[:200]); full(p, '21 학생 창'); audit(p, '학생 창')
        ck(heads(p) == ['왜 틀렸나', '유형마다 틀린 비율', '성장하고 있나', '이 시험', '유형별 문항 수', '푼 시험 6회'], '차례', heads(p)); fs = p.evaluate("() => [...document.querySelectorAll('#sd *')].filter(e => [...e.childNodes].some(n => n.nodeType === 3 && n.nodeValue.trim()) && e.offsetWidth).map(e => [parseFloat(getComputedStyle(e).fontSize), getComputedStyle(e).fontWeight, e.className, e.innerText.slice(0, 10)])"); m = max(f[0] for f in fs); ck([f[2] for f in fs if f[0] == m] == ['om-big'], '가장 큰 글자 = 까닭 한 줄 하나', [f for f in fs if f[0] == m]); ck({f[1] for f in fs} <= {'400', '600', '700'}, '굵기', sorted({f[1] for f in fs})); one_green(p, '학생 창')
        ck(p.locator(SD + ' .om-t').count() == 0, '표 둘은 접혀 있음'); fo(p); ck(p.locator(SD + ' .om-t').count() == 2 and p.locator(SD + ' .om-fo[aria-expanded=true]').count() == 2, '누르면 펴짐'); ck(foc(p) == 'omFo', '초점 그대로', foc(p)); full(p, '21 학생 창 - 다 폄'); shut(p)
        for k in ('김하늘', '이바다', '정단비', '서은별'):   # 여섯 줄의 합 = 회차마다 센 것의 합 = 푼 시험 표의 합 · 세부의 합 = 그 줄의 수
            stu(p, k); fo(p); b = br(p, '왜 틀렸나') or []; w = p.evaluate("(nm) => { const s = LecMock.staff; return s.__r.call(s, 'lec_omr_staff', { p_id: LecMock.omr.ids.O3 }).then(z => s.__r.call(s, 'lec_omr_stu', { p_sid: z.rows.find(y => y.name === nm).sid })).then(r => r.list.map(x => x.wy || {})); }", k); e = {}
            for x in w:
                for a, n in cat(x): e[a] = e.get(a, 0) + n
            ck({x[0]: int(x[1]) for x in b if int(x[1])} == {CN[a]: n for a, n in e.items()} and (len(b) == 6 if e else not b), k + ' · 여섯 줄 = 회차 %d개의 합 %d' % (len(w), sum(e.values())), [b, e])
            q = p.evaluate("() => [...document.querySelectorAll('#sd .om-br.w')].map(e => [+e.querySelector('em').innerText, e.querySelector('small') ? e.querySelector('small').innerText.replace(/5개 이상/g, '').match(/\\d+/g).reduce((a, x) => a + +x, 0) : 0])"); d = {}
            for x in w:
                for y in x.values(): d[y[0]] = d.get(y[0], 0) + (len(y) > 1)
            ck([x[1] for x in q if x[0]] == [d[a] for a, n in sorted(e.items(), key=lambda x: (-x[1], CO.index(x[0])))], k + ' · 세부의 합', [q, d])
            t = p.evaluate("() => [...document.querySelectorAll('#sd .om-t.ty')].pop() ? [...[...document.querySelectorAll('#sd .om-t.ty')].pop().querySelectorAll('td:first-child small')].map(e => e.innerText) : []"); f = {}
            for x in t:
                for a, n in re.findall(r'(어휘|구문|논리|보기|시간|실수) (\d+)', flat(x)): f[a] = f.get(a, 0) + int(n)
            ck(f == {CN[a]: n for a, n in e.items()}, k + ' · 푼 시험 표의 합', [f, e]); shut(p)
        for k in ('김하늘', '이바다', '정단비'):   # 묶음마다 푼 문항 · 틀린 문항을 낱낱이 세어 견줌(지난 회차가 더해진 학생은 서버의 유형 하나하나를 더해서)
            stu(p, k); fo(p); g = p.evaluate("() => { const o = {}; document.querySelectorAll('#sd .om-t.ty tr.g').forEach(r => { o[r.cells[0].innerText.trim()] = [+r.cells[1].innerText, +r.cells[2].innerText]; }); return o; }")
            h = p.evaluate("""(nm) => { const X = LecOmrD, N = { i: '빈칸 · 함축 의미', f: '순서 · 문장 넣기', g: '어법 · 어휘', c: '주제 · 제목 · 요지', d: '내용 일치 · 도표', l: '듣기' }, s = LecMock.staff, d = LecMock.db(); return s.__r.call(s, 'lec_omr_staff', { p_id: LecMock.omr.ids.O3 }).then(z => s.__r.call(s, 'lec_omr_stu', { p_sid: z.rows.find(y => y.name === nm).sid }).then(r => { const o = {}, q = {}; r.ty.forEach(y => { const e = N[X.g(y.ty)]; if (!e) return; o[e] = o[e] || [0, 0]; o[e][0] += y.n; o[e][1] += y.w; });
              d.om.omr.forEach(m => { const t = d.om.tr[m.id + '|' + r.list.length && Object.keys(d.om.tr).find(i => i.startsWith(m.id + '|') && i.endsWith('|' + nm))], k = d.om.key.find(x => x.id === m.key); if (!t || !t.graded_at) return; m.nos.forEach((n, i) => { const a = k.ans[n - k.no1], e = N[X.g(k.ty[n - k.no1])]; if (!e || a === '-' || a === '') return; q[e] = q[e] || [0, 0]; q[e][0] += 1; if (a !== '*' && !a.split(',').includes(String(t.pick[i]))) q[e][1] += 1; }); });
              return [o, q, r.list.length, r.wk, r.ex, Object.fromEntries(Object.entries(N).map(x => [x[1], x[0]]))]; })); }""", k)
            ck(g == h[0], k + ' · 묶음마다 푼 문항 · 틀린 문항 = 유형을 하나하나 더한 값', [g, h[0]])
            if k == '이바다': ck(g == h[1], k + ' · 답을 낱낱이 센 값과 같음', [g, h[1]])
            b = br(p, '유형마다 틀린 비율') or br(p, '유형마다 틀린 문항'); ck(len(b) == len(g), k + ' · 비율 줄 수', b)
            for nm_, v, wd, u, dark in b:
                n, w = g[nm_]; e = h[4].get(h[5][nm_]); ck((v == '%d%%' % int(w / n * 100 + .5) and wd == int(w / n * 100 + .5) and u == e) if n >= 12 else v == '%d문항 중 %d문항' % (n, w), k + ' · ' + nm_ + ' = ' + v, [n, w, wd, u, e]); ck(dark == (h[5][nm_] == h[3]), k + ' · 진한 줄은 유난히 약한 묶음만', [nm_, h[3]])
            ck('약하다' not in txt(p, SD) and not re.search('평균|순위|등수|점수가 올라', txt(p, SD)), k + ' · 순위 · 평균 없음'); shut(p)
        stu(p, '김하늘'); p.click(SD + ' [data-act=omRedo]'); p.wait_for_timeout(100); a = txt(p, SD + ' .sx-ask'); ck('김하늘 학생의 이 과제를 처음부터' in a and '확인 시험 결과가 모두 지워지고 되돌릴 수 없어요' in a and foc(p) == 'omRedoNo', '무엇이 사라지는지 · 초점은 «그만두기»', [a, foc(p)]); shot(p, '22 다시 풀게 하기'); p.click(SD + ' [data-act=omRedoNo]'); ck(not log(p, 'lec_omr_redo'), '그만두기'); p.click(SD + ' [data-act=omRedo]'); p.evaluate(HOOK, {'lec_omr_redo': 'net'}); p.click(SD + ' [data-act=omRedoYes]'); p.wait_for_timeout(300); ck('인터넷' in toast(p) and p.locator(SD + ' [data-act=omRedoYes]').is_enabled(), '실패하면 그대로', toast(p)); p.evaluate(HOOK, {}); p.click(SD + ' [data-act=omRedoYes]'); p.wait_for_timeout(700)
        t = txt(p, '.om-sx .sx-r'); ck('처음부터 다시 풀 수 있어요' in toast(p) and '9명 중 5명 냄' in t and '안 낸 학생 4명' in t and '김하늘' in txt(p, '#main .om-no'), '안 낸 학생으로 옮겨짐', t[-200:]); stu(p, '정단비'); t = txt(p, SD); ck('아직 시작하지 않았어요' in t and p.locator(SD + ' [data-act=omRedo]').count() == 0, '시작 안 한 학생은 단추 없음', t); ok_end(p, '학생'); c.close()


def t_weak():
    """약점 분석: 까닭 한 줄의 규칙 · 유형 한 줄 · 자료가 0 · 1 · 2회일 때 · 성장하고 있나 · 옛 서버의 답"""
    def W(v=0, s=0, l=0, o=0, t=0, m=0, d=1): a = [c + (str(d) if d else '') for c, n in zip('vslotm', (v, s, l, o, t, m)) for _ in range(n)]; return {str(i + 1): x for i, x in enumerate(a)}
    L = lambda n, **k: [dict({'id': 'x%d' % i, 'title': '모의고사 %d' % i, 'ok': 35, 'n': 45, 'used': 4000, 'at': '2026-01-01', 'w': 10, 'wy': W(1, 0, 7, 1, 0, 1), 'kn': [10, 10], 'm': (i % 12) + 1, 'f': True}, **k) for i in range(n)]
    G = [{'g': 'i', 'n': 36, 'w': 23}, {'g': 'c', 'n': 12, 'w': 3}, {'g': 'd', 'n': 11, 'w': 5}]
    B = {'ok': True, 'cls': '고1 A반', 'it': 270, 'wk': None, 'ex': {}, 'g': G, 'ty': [], 'list': L(3), 'vo': [], 'vs': True, 'nw': None}
    with li.Run() as R:
        c, p = go(R, h=1000); sel(p, '2025년 9월')
        def st(**k): p.evaluate(HOOK, {'lec_omr_stu': dict(B, **k)}); stu(p, '이바다')
        TOP = dict(zip('vslotm', ('어휘를 몰라서 틀려요', '문장 해석에서 막혀요', '해석은 되는데 글의 논리를 놓쳐요', '글은 이해했는데 보기에서 틀려요', '풀 줄 아는데 시간이 모자라요', '풀 줄 아는데 잘못 골라요')))
        N0, N1 = '더 풀면 막힌 곳이 또렷해져요', '막힌 곳이 한쪽으로 쏠리지 않았어요'
        # 큰 한 줄 = 문항 12 이상 · 가장 많은 것 a 가 6 이상 · 둘째 b 와의 차이가 √(a+b) 이상 (어휘 구문 논리 보기 시간 실수)
        for z, w in (((6, 2, 2, 1, 1, 0), 'v'), ((6, 2, 2, 1, 0, 0), N0), ((5, 2, 2, 2, 1, 0), N1), ((6, 3, 1, 1, 1, 0), 'v'), ((7, 4, 1, 0, 0, 0), N1), ((8, 4, 0, 0, 0, 0), 'v'), ((6, 6, 0, 0, 0, 0), N1), ((11, 0, 0, 0, 0, 0), N0), ((12, 0, 0, 0, 0, 0), 'v'),
                     ((0, 12, 0, 3, 0, 0), 's'), ((2, 3, 19, 6, 0, 1), 'l'), ((2, 0, 3, 10, 0, 1), 'o'), ((0, 0, 0, 2, 9, 1), 't'), ((0, 0, 0, 2, 0, 10), 'm'), ((2, 2, 2, 2, 2, 2), N1), ((0,) * 6, N0)):
            st(list=[dict(L(1)[0], wy=W(*z)), dict(L(1)[0], id='y', wy={})]); ck(big(p)[0] == TOP.get(w, w), '%s → %s' % (' '.join('%s %d' % x for x in zip(CN.values(), z)), TOP.get(w, w)), big(p)); b = br(p, '왜 틀렸나')
            ck(b is None if not sum(z) else len(b) == 6 and [int(x[1]) for x in b] == sorted(z, reverse=True) and {x[0]: int(x[1]) for x in b} == dict(zip(CN.values(), z)) and [x[4] for x in b] == [True] + [False] * 5 and b[0][2] == 100, '여섯 줄은 많은 차례 · 하나도 없으면 칸도 없음', b); shut(p)
        # 두 회차로 나뉘어도 더해서 · 세부는 많은 차례 · 세부를 모르는 것은 수에만
        st(list=[dict(L(1)[0], wy={'20': 'l1', '21': 'l3', '22': 'l1', '23': 'l', '24': 'v2', '25': 'zz', '26': None, '27': 'l9'}), dict(L(1)[0], id='y', wy={'20': 'l1', '21': 'l2', '30': 'l1', '31': 'l3', '32': 'o', '33': 't', '34': 'm3'})]); b = br(p, '왜 틀렸나'); q = p.evaluate("() => [...document.querySelectorAll('#sd .om-br.w')].map(e => e.querySelector('small') ? e.querySelector('small').innerText : '')"); ck({x[0]: int(x[1]) for x in b} == {'논리': 9, '어휘': 1, '구문': 0, '보기': 1, '시간': 1, '실수': 1} and flat(q[0]) == '요지 놓침 4 · 속뜻 놓침 2 · 전개 구조 놓침 1' and big(p)[0] == TOP['l'], '두 회차를 더함 · 세부 차례 · 모르는 이름은 빼고 셈', [b, q, big(p)]); audit(p, '여섯 줄'); full(p, '23 학생 여섯 줄'); shut(p)
        for k, w in (('i', '빈칸과 함축 의미는'), ('f', '순서와 문장 넣기는'), ('g', '어법과 어휘는'), ('c', '주제 · 제목 · 요지는'), ('d', '내용 일치와 도표는'), ('l', '듣기는'), (None, '')): st(wk=k); ck(big(p)[1] == (w + ' 같은 점수대보다 유난히 많이 틀려요.' if k else '유난히 약한 유형은 아직 안 보여요.'), '유형 한 줄 · %s' % k, big(p)); shut(p)
        for ex, n in (({}, 0), ({'i': 38}, 1), ({'i': 38, 'c': 18, 'd': 9}, 2)): st(ex=ex); b = br(p, '유형마다 틀린 비율'); ck(sum(x[3] is not None for x in b) == n and ('같은 점수대' in txt(p, SD)[txt(p, SD).find('유형마다'):]) == (n > 0), '눈금 %d개 · 없으면 «같은 점수대» 글도 없음' % n, b); shut(p)
        # 자료가 적을 때: 0 · 1 · 2회
        st(g=[], list=[], it=0); t = txt(p, SD); ck(heads(p) == ['이 시험'] and N0 in t and '회 ·' not in t and '아직 안 보여요' in t and not dos(p), '0회: 두 줄과 이 시험뿐 · 빈 상자 없음', [heads(p), t[:200]]); full(p, '23 학생 0회'); audit(p, '0회'); shut(p)
        for n in (1, 2): st(list=L(n), it=45 * n, g=[{'g': 'i', 'n': 6 * n, 'w': 2 * n}, {'g': 'l', 'n': 5, 'w': 1}]); ck('성장하고 있나' not in heads(p) and '모의고사 %d회 · %d문항' % (n, 45 * n) in txt(p, SD) and br(p, '유형마다 틀린 비율' if n > 1 else '유형마다 틀린 문항') is not None, '%d회: «성장하고 있나» 없음' % n, heads(p)); full(p, '23 학생 %d회' % n); audit(p, '%d회' % n); shut(p)
        # 성장하고 있나
        tr = lambda: p.evaluate("() => { const s = document.querySelector('#sd .om-tr'); return s ? [s.parentNode.querySelector('h3 span').innerText].concat([...s.children].map(e => e.querySelector('b').innerText + '/' + e.querySelector('span').innerText)) : null; }")
        ls = [dict(L(1)[0], id='t%d' % i, m=m, w=w, wy=W(1, 0, e, 1, 1, 0), kn=[e + 3, w]) for i, (m, w, e) in enumerate(((11, 9, 3), (10, 9, 4), (9, 10, 5), (7, 11, 6), (6, 11, 7), (4, 12, 8), (3, 13, 9)))]
        st(list=ls); ck(tr() == ['논리에서 막힌 문항', '8/4월', '7/6월', '6/7월', '5/9월', '4/10월', '3/11월'], '최근 여섯 회 · 오래된 것부터 · 아래는 달', tr()); shut(p)
        st(list=[dict(x, wy=W(4, 0, 4, 1, 1, 0)) for x in ls]); ck(tr() == ['틀린 문항', '12/4월', '11/6월', '11/7월', '10/9월', '9/10월', '9/11월'], '안 쏠렸으면 틀린 문항 수', tr()); shut(p)
        st(list=[dict(ls[0], wy={}, kn=[0, 9])] + ls[1:4]); ck(tr() == ['논리에서 막힌 문항', '6/7월', '5/9월', '4/10월'], '아직 다시 안 푼 회차는 «0문항»으로 안 그림', tr()); shut(p)
        st(list=[dict(ls[0], wy={}, kn=[0, 9])] + ls[1:3]); ck(tr() == ['틀린 문항', '10/9월', '9/10월', '9/11월'], '그래서 셋이 안 되면 틀린 문항 수로', tr()); shut(p)
        for q, y, m in (([4, 8], True, '꼭 반이면 씀'), ([4, 9], False, '까닭을 아는 것이 반이 안 되는 회차는 빠짐'), ([5, 9], True, '듣기를 많이 틀려도 독해의 반을 알면 씀')):   # kn = 틀린 독해 문항 [까닭을 아는 수, 모두]
            st(list=[dict(ls[0], w=20, kn=q)] + ls[1:4]); ck(tr() == ['논리에서 막힌 문항', '6/7월', '5/9월', '4/10월'] + ['3/11월'] * y, 'kn %s · %s' % (q, m), tr()); shut(p)
        st(list=[{k: v for k, v in x.items() if k != 'kn'} for x in ls]); ck(tr() == ['틀린 문항', '12/4월', '11/6월', '11/7월', '10/9월', '9/10월', '9/11월'], 'kn 이 없는 앞 서버 = 틀린 문항 수로', tr()); shut(p)
        st(list=ls[:2] + [dict(ls[2], f=False, m=None)]); ck(tr() is None and '시험 3회' in txt(p, SD) and '모의고사 3회' not in txt(p, SD), '45문항 모의고사가 셋이 안 되면 없음 · 섞이면 «시험 N회»', tr()); shut(p)
        # 앞 서버의 답: 1 = 새 칸이 하나도 없음 · 2 = 까닭을 옛 이름(cz {t v e o s})으로 보냄 · 표와 학생 창과 문항 창이 멈추지 않고 있는 것만 보임
        p.evaluate("""() => { window.__fx = {}; const s = LecMock.staff, r0 = s.rpc, OC = { t: 5, v: 14, e: 4, o: 3, s: 1 }; s.rpc = function (fn, a) { return r0.call(s, fn, a).then(r => { if (!window.__old || !/^lec_omr_(stu|staff)$/.test(fn)) return r; r = JSON.parse(JSON.stringify(r)); const o2 = window.__old === 2, f = y => { delete y.wy; if (o2) y.cz = OC; else ['cz'].concat(fn === 'lec_omr_stu' ? ['w', 'm', 'f'] : []).forEach(k => delete y[k]); };
          (r.rows || []).forEach(f); (r.list || []).forEach(f); (r.ty || []).forEach(y => delete y.c); if (fn === 'lec_omr_stu') { if (o2) r.cz = OC; else ['cls', 'it', 'wk', 'ex', 'vo', 'vs', 'nw'].forEach(k => delete r[k]); } return r; }); }; }""")
        for v in (1, 2):
            p.evaluate("(v) => { window.__old = v; }", v); sel(p, '빈칸 연습'); sel(p, '2025년 9월'); t = txt(p, '.om-sx .sx-r'); BAD = lambda t: any(x in t for x in ('undefined', 'NaN', '[object', 'null')); ck(not BAD(t) and '6명 냄' in t and '다시 푼 문항' in t, '앞 서버 %d · 결과 표' % v, t[:400]); audit(p, '앞 서버 %d 표' % v)
            stu(p, '이바다'); fo(p); t = txt(p, SD); ck(not BAD(t) and '이 시험' in heads(p) and '왜 틀렸나' not in heads(p) and big(p)[0] == N0 and '고1' in t and (v == 2 or not dos(p)), '앞 서버 %d · 학생 창 = 있는 것만 보임' % v, [heads(p), t[:300]]); full(p, '23 앞 서버 %d' % v); audit(p, '앞 서버 %d 학생' % v); shut(p)
            p.click('#main .om-q >> nth=0'); p.wait_for_timeout(250); t = txt(p, SD); ck(not BAD(t) and p.evaluate("() => ![...document.querySelectorAll('#sd h3')].some(e => e.textContent === '왜 틀렸나')") and '학생이 쓴 근거' in t, '앞 서버 %d · 문항 창 = «왜 틀렸나» 없이' % v, t[:200]); shut(p)
        p.evaluate("() => { window.__old = 0; }")
        p.evaluate(HOOK, {'lec_omr_stu': 'net'}); stu(p, '이바다'); t = txt(p, SD); ck('인터넷' in t and '틀린 번호' in t, '못 불러와도 이 시험은 보임', t[:200]); p.evaluate(HOOK, {}); p.click(SD + ' [data-act=omStuRe]'); p.wait_for_timeout(500); ck(p.locator(SD + ' .om-big').count() == 1, '다시 불러오기'); ok_end(p, '약점'); c.close()


def t_newp():
    """새 지문 시험지: 누르는 순간 창 → 종이 · 실패하면 창 닫고 알림 · 두 번 눌러도 한 번 · 차례"""
    with li.Run() as R:
        c, p = go(R, h=1000); sel(p, '2025년 9월'); c.add_init_script("window.print = function () { window.__pr = 1; };"); stu(p, '김하늘'); z = p.evaluate("() => LecMock.staff.__r.call(LecMock.staff, 'lec_omr_stu', { p_sid: 's1001|김하늘' }).then(r => [r.nw, r.vo.length])"); d = dos(p)
        ck(d == [['1', '빈칸 · 함축 의미 새 지문 %d문항' % z[0]['n'], ['시험지 뽑기*']], ['2', '틀린 어휘 %d개' % z[1], ['세트 만들기']]], '할 일 둘 · 첫 줄만 초록', [d, z])
        with c.expect_page(timeout=9000) as e: p.evaluate("() => { const b = document.querySelector('#sd [data-act=omNewP]'); b.click(); const c = document.querySelector('#sd [data-act=omNewP]'); if (c) c.click(); }")
        w = e.value; w.wait_for_timeout(2500); a = log(p, 'lec_omr_new'); t = w.evaluate('() => document.body.innerText'); ck(a == [{'p_sid': 's1001|김하늘', 'p_g': 'i', 'p_n': z[0]['n']}] and len(c.pages) == 2, '두 번 눌러도 한 번 · 보낸 값', a); ck('김하늘' in t and len(t) > 1500 and 'undefined' not in t, '종이에 이름과 지문', t[:200]); w.screenshot(path=os.path.join(li.SHOT, '25 새 지문 시험지 창.png')) if li.SHOT else None; w.close(); p.wait_for_timeout(300); ck(p.locator(SD + ' [data-act=omNewP]').is_enabled() and not toast(p).startswith('시험지를 만들지'), '단추가 다시 눌림', toast(p))
        for f, m in (('net', '인터넷'), ('none', '뽑을 새 지문이 없어요'), ('boom', '하지 못했어요')):
            p.evaluate(HOOK, {'lec_omr_new': f})
            with c.expect_page() as e: p.click(SD + ' [data-act=omNewP]')
            p.wait_for_timeout(600); ck(e.value.is_closed() and m in toast(p) and p.locator(SD + ' [data-act=omNewP]').is_enabled(), '실패(%s) · 빈 창을 닫고 알림' % f, [e.value.is_closed(), toast(p)])
        shut(p); p.evaluate("(f) => { window.__fx = f; }", {'lec_omr_stu': {'list': [{'id': 'x', 'title': '모의고사', 'ok': 24, 'n': 45, 'used': 4000, 'at': '2026-01-01', 'w': 21, 'm': 9, 'f': True, 'wy': {str(i): 'v2' if i < 15 else 'l1' if i < 19 else 'o1' for i in range(1, 22)}}]}}); stu(p, '김하늘'); d = dos(p); ck([x[2] for x in d] == [['세트 만들기*'], ['시험지 뽑기']] and d[0][0] == '1' and d[0][1].startswith('틀린 어휘'), '어휘가 가장 많으면 어휘 세트가 1번', d); shut(p)
        W = {'i': '밑줄을 긋고 근거를', 'c': '요지에 밑줄', 'f': '동그라미', 'g': '틀린 곳을 고치고', 'd': '근거가 되는 곳에 밑줄'}
        for g in W: p.evaluate("(f) => { window.__fx = f; }", {'lec_omr_stu': {'nw': {'g': g, 'n': 7}, 'vo': []}}); stu(p, '김하늘'); d = dos(p); s = p.evaluate("() => document.querySelector('#sd .om-do small').innerText"); ck(len(d) == 1 and '새 지문 7문항' in d[0][1] and W[g] in s, '묶음 %s 의 할 일 글' % g, [d, s]); shut(p)
        p.evaluate("(f) => { window.__fx = f; }", {'lec_omr_stu': {'nw': None, 'vo': []}}); stu(p, '김하늘'); ck(not dos(p) and p.locator(SD + ' .om-dos').count() == 0, '할 일이 없으면 줄도 없음', dos(p)); ok_end(p, '새 지문'); c.close()


def t_vset():
    """틀린 어휘 세트: 한 번 물음 → 그 학생에게만 · 줄이 사라짐 · 세트 목록에 이름 · 원장님만"""
    with li.Run() as R:
        c, p = go(R, h=1000); sel(p, '2025년 9월'); stu(p, '김하늘'); n = p.evaluate("() => LecMock.staff.__r.call(LecMock.staff, 'lec_omr_stu', { p_sid: 's1001|김하늘' }).then(r => r.vo.length)")
        p.click(SD + ' [data-act=omVs]'); p.wait_for_timeout(120); d = dos(p); ck(d[1][1] == '김하늘에게만 보이는 어휘 세트를 올릴까요?' and d[1][2] == ['그만두기', '올리기'] and foc(p) == 'omVsNo' and not log(p, 'lec_omr_vset'), '한 번 물음 · 초점은 «그만두기»', [d, foc(p)]); full(p, '26 어휘 세트 물음'); audit(p, '어휘 세트 물음'); p.click(SD + ' [data-act=omVsNo]'); ck(dos(p)[1][2] == ['세트 만들기'] and foc(p) == 'omVs' and not log(p, 'lec_omr_vset'), '그만두기', [dos(p), foc(p)])
        for f, m in (('net', '인터넷'), ('forbidden', '원장님만'), ('none', '올릴 어휘가 없어요')): p.evaluate(HOOK, {'lec_omr_vset': f}); p.click(SD + ' [data-act=omVs]'); p.click(SD + ' [data-act=omVsYes]'); p.wait_for_timeout(300); ck(m in toast(p) and len(dos(p)) == 2, '실패(%s)하면 알리고 그대로' % f, [toast(p), dos(p)])
        p.evaluate(HOOK, {}); p.evaluate("() => { window.__log = []; }"); p.click(SD + ' [data-act=omVs]'); p.evaluate("() => { document.querySelector('#sd [data-act=omVsYes]').click(); const b = document.querySelector('#sd [data-act=omVsYes]'); if (b) b.click(); }"); p.wait_for_timeout(900); ck(log(p, 'lec_omr_vset') == [{'p_sid': 's1001|김하늘'}] and '김하늘에게 어휘 %d개를 올렸어요' % n in toast(p), '한 번만 올림 · 알림', [log(p, 'lec_omr_vset'), toast(p)]); ck([x[2] for x in dos(p)] == [['시험지 뽑기*']], '그 줄은 사라짐', dos(p)); shot(p, '27 어휘 세트 올린 뒤'); shut(p)
        s = om(p, "d.set.filter(x => (x.sids || []).length === 1 && x.sids[0] === 's1001|김하늘' && !(x.class_ids || []).length).map(x => [x.title, x.n])"); ck(['틀린 어휘 %d개' % n, n] in s, '그 학생에게만 연 세트', s); p.click('.tabs [data-v=set]'); p.wait_for_timeout(700); t = txt(p, '#main'); i = t.find('틀린 어휘 %d개' % n); ck(i >= 0 and '김하늘 · ' in t[i:i + 90] and '반 없음' not in t[i:i + 90], '«세트»에 바로 · 반 자리에 학생 이름', t[i:i + 120]); shot(p, '28 세트 목록의 학생 이름')
        # 그 세트는 반 없이 고쳐 저장됨(서버 lec_set_put 과 같은 규칙 · 연습 서버가 아직 막으면 그 줄만 서버처럼 답함) · 보통 세트는 지금처럼 막힘
        p.evaluate("""() => { const s = LecMock.staff, r0 = s.rpc; window.__put = []; s.rpc = function (fn, a) { if (fn !== 'lec_set_put') return r0.call(s, fn, a); window.__put.push(JSON.parse(JSON.stringify(a)));
            return r0.call(s, fn, a).then(r => { const d = LecMock.db(), x = d.set.find(y => y.id === a.p_id); if (r.err !== 'cls' || !x || !x.fold || x.class_ids.length || !x.sids.length) return r; window.__mk = 1; x.title = a.p_title; LecMock.save(d); return { ok: true, id: x.id, n: x.n }; }); }; }""")
        def edit(t, new_): p.locator('#main .sx-it', has_text=t).first.click(); p.wait_for_timeout(500); p.click('#main [data-act=sxEdit]'); p.wait_for_selector('#sd-title'); p.wait_for_timeout(500); p.fill('#sd-title', new_)
        def save(): p.locator(SD + ' [data-act=sxSave]').first.click(); p.wait_for_timeout(1200)
        edit('틀린 어휘 %d개' % n, '김하늘 어휘 모음'); save(); a = p.evaluate('() => window.__put'); s = om(p, "d.set.filter(x => x.title === '김하늘 어휘 모음').map(x => [x.class_ids, x.sids])"); ck(len(a) == 1 and a[0]['p_cls'] == [] and a[0]['p_title'] == '김하늘 어휘 모음' and s == [[[], ['s1001|김하늘']]], '한 학생 세트의 제목 고치기 = 되고 여전히 그 학생에게만' + (' (연습 서버 대신 시험이 답함)' if p.evaluate('() => !!window.__mk') else ''), [[x['p_cls'] for x in a], s, txt(p, '#sd')[:200] if p.locator('#sd-title').count() else toast(p)])
        i = txt(p, '#main').find('김하늘 어휘 모음'); ck(i >= 0 and '김하늘 · ' in txt(p, '#main')[i:i + 90], '목록에도 새 제목 · 그 이름', txt(p, '#main')[i:i + 100])
        edit('분사 · 수일치 드릴', '분사 다시'); on = p.locator(SD + ' [data-act=sxCls][aria-pressed=true]'); m0 = on.count()
        while on.count(): on.first.click(); p.wait_for_timeout(120)
        save(); ck(m0 > 0 and '볼 반을 골라 주세요' in txt(p, SD) and len(p.evaluate('() => window.__put')) == 1, '보통 세트를 반 없이 저장하면 지금처럼 막힘', [m0, txt(p, SD)[-200:]]); p.reload(); p.wait_for_selector('.tabs [data-v=omr]')
        p.click('.tabs [data-v=omr]'); p.wait_for_timeout(500); sel(p, '2025년 9월'); stu(p, '김하늘'); ck(len(dos(p)) == 1, '다시 열어도 줄 없음', dos(p)); ok_end(p, '어휘 세트'); c.close()
        c, p = go(R, 'joey', h=1000); sel(p, '2025년 9월'); stu(p, '김하늘'); ck([x[2] for x in dos(p)] == [['시험지 뽑기*']], '다른 선생님은 어휘 세트 줄 없음 · 시험지는 뽑음', dos(p)); full(p, '29 다른 선생님의 학생 창'); ok_end(p, '어휘 세트 · Joey'); c.close()


def t_paper():
    """확인 시험지 · 오답 시험지: 창 · 뽑은 표시 · 실패 · 한 학생만"""
    with li.Run() as R:
        c, p = go(R); sel(p, '2025년 9월')
        c.add_init_script("window.print = function () { window.__pr = (window.__pr || 0) + 1; };")
        def pr(s, n=2500):
            with c.expect_page(timeout=9000) as e: p.click(s)
            w = e.value; w.wait_for_timeout(n); return w
        w = pr('#main .om-ac [data-v=chk]'); t = w.evaluate('() => document.body.innerText'); a = log(p, 'lec_omr_sheet')[-1]; ck(len(a['p_sids']) == 5 and a['p_kind'] == 'chk', '틀린 문항이 있는 다섯 명만', a); ck(all(n in t for n in ('김하늘', '이바다', '최새봄', '한겨울', '윤가람')) and '서은별' not in t, '종이에 다섯 명', t[:200]); w.screenshot(path=os.path.join(li.SHOT, '23 확인 시험지 창.png')) if li.SHOT else None; w.close(); p.wait_for_timeout(500)
        ck(p.locator('#main .om-t.res td.c6', has_text='뽑음').count() >= 3, '뽑은 뒤 «시험지 뽑음»', txt(p, '#main .om-t.res')[-300:]); ck(p.locator('#main .om-ac [data-v=chk]').is_enabled(), '단추가 다시 눌림'); w = pr('#main .om-ac [data-v=err]'); t = w.evaluate('() => document.body.innerText'); a = log(p, 'lec_omr_sheet')[-1]; ck(a['p_kind'] == 'err' and len(a['p_sids']) == 5 and '김하늘' in t and len(t) > 500, '오답 시험지 = 틀린 학생 전부', [a, t[:120]]); w.screenshot(path=os.path.join(li.SHOT, '24 오답 시험지 창.png')) if li.SHOT else None; w.close(); p.wait_for_timeout(300)
        stu(p, '이바다')
        for k in ('chk', 'err'): w = pr(SD + ' [data-act=omPrn][data-v=%s]' % k); t = w.evaluate('() => document.body.innerText'); a = log(p, 'lec_omr_sheet')[-1]; ck(a['p_sids'] == ['s1002|이바다'] and a['p_kind'] == k and '이바다' in t and '김하늘' not in t, '한 학생만(%s) · 학생 창에서' % k, a); w.close(); p.wait_for_timeout(300)
        shut(p); p.evaluate(HOOK, {'lec_omr_sheet': 'net'})
        with c.expect_page() as e: p.click('#main .om-ac [data-v=chk]')
        p.wait_for_timeout(700); ck(e.value.is_closed() and '인터넷' in toast(p) and p.locator('#main .om-ac [data-v=chk]').is_enabled(), '실패하면 빈 창을 닫고 알림', [e.value.is_closed(), toast(p)]); p.evaluate(HOOK, {}); p.evaluate("() => { window.open = () => null; }"); p.click('#main .om-ac [data-v=err]'); p.wait_for_timeout(2500); ck(p.locator('#main .om-ac [data-v=err]').is_enabled(), '창이 막혀도 멈추지 않음', toast(p)); ok_end(p, '시험지'); c.close()


def t_tea():
    """다른 선생님: 자기 반 학생만 · 남의 과제는 고치기 단추 없음 · 모의고사 정답은 못 고침"""
    with li.Run() as R:
        c, p = go(R, 'joey'); L = txt(p, '#main .sx-l'); ck('구문 확인 자료' not in L and '빈칸 연습' in L, '맡은 반의 과제만', L); sel(p, '2025년 9월'); t = txt(p, '.om-sx .sx-r'); ck('5명 중 3명 냄' in t and '한겨울' not in t and '윤가람' not in t and '김하늘' in t, '맡은 반 학생만(다섯 중 셋)', t[:400]); ck(p.locator('#main [data-act=omEdit]').count() == 0 and p.locator('#main [data-act=omDelAsk]').count() == 0 and 'Benjamin' in txt(p, '.om-sx .sx-tt'), '남이 올린 과제 = 단추 대신 올린 분', txt(p, '.om-sx .sx-tt')); shot(p, '25 다른 선생님(Joey)')
        ck(p.locator('#main .om-ac [data-v=chk]').count() == 1, '시험지는 뽑을 수 있음'); sel(p, '빈칸 연습'); ck(p.locator('#main [data-act=omEdit]').count() == 1, '자기가 올린 과제는 고치기'); new(p); ck(ch(p, 'omCls') == ['*고1 A반'], '맡은 반 하나면 골라져 있음', ch(p, 'omCls')); p.locator(SD + ' [data-act=omKey]').nth(1).click(); p.wait_for_timeout(100); ck(p.locator(SD + ' [data-act=omKed]').count() == 0, '모의고사 정답 고치기는 원장님만'); put(p); p.wait_for_timeout(300); ck('이미 올렸어요' in txt(p, '#om-msg') or '올렸어요' in toast(p), '달만 고르고 «올리기»', [txt(p, '#om-msg'), toast(p)]); ok_end(p, 'Joey'); c.close()
        c, p = go(R, 'dana'); L = txt(p, '#main .sx-l'); ck('구문 확인 자료' in L and '2026년 10월' not in L, 'Dana 도 자기 반만', L); sel(p, '2025년 9월'); t = txt(p, '.om-sx .sx-r'); ck('4명 중 3명 냄' in t and '김하늘' not in t, '학생 넷 중 셋', t[:300]); ok_end(p, 'Dana'); c.close()


def t_old():
    """서버에 함수가 없으면 차림 칸 · 목록 이름이 아예 없음"""
    with li.Run() as R:
        for q in ('', '&omr=1&oldsql=1'):
            c, p = go(R, q=q, open_=False); req = []; p.on('request', lambda r: req.append(r.url)); p.wait_for_timeout(2500); ck(p.locator('.tabs [data-v=omr]').count() == 0, (q or '주소에 omr 없음') + ' · 차림에 없음'); u = p.locator('#main [data-act=upMenu]')
            if u.count(): u.click(); p.wait_for_timeout(150); ck('OMR' not in txt(p, '#main .up-m'), '목록에도 없음', txt(p, '#main .up-m'))
            ck('OMR' not in txt(p) and p.evaluate('() => !window.LecOmrT && !window.LecOmrD && localStorage.getItem("hc-omr") === null'), '글자도 파일도 없음'); ok_end(p, q or 'omr 없음'); c.close()


TWO = """() => { const b = [...document.querySelectorAll('#sd .om-two>.om-cd')].map(e => { const r = e.getBoundingClientRect(), l = e.lastElementChild.getBoundingClientRect(); return [e.querySelector('.om-hh').innerText.split('\\n')[0], r.left, r.top, r.bottom, r.bottom - l.bottom]; }), z = b[b.length - 1];
  return [b.map(x => x[0]), z[1] > b[0][1] && Math.abs(b[0][2] - b[1][2]) < 1 && Math.abs(b[0][3] - z[3]) < 1 && b.every(x => x[4] < 22), b.every((x, i) => !i || (x[1] === b[0][1] && x[2] > b[i - 1][3])), b.map(x => x.slice(1).map(Math.round))]; }"""


def t_width():
    """폭 360 · 390 · 768 · 820 · 1280 · 1600: 목록 · 결과 · 올리는 창 셋 · 지문 · 학생(접힌 것까지 펴서)"""
    with li.Run() as R:
        for w, h in ((360, 780), (390, 844), (768, 1024), (820, 1180), (1280, 900), (1600, 1000)):
            c, p = go(R, w=w, h=h); sel(p, '2025년 9월'); n = '%d' % w; w0 = 0
            audit(p, n + ' 결과', w0); shot(p, '30 결과 ' + n, True)
            p.click('#main .om-q >> nth=0'); p.wait_for_timeout(200); audit(p, n + ' 지문', w0); full(p, '31 지문 ' + n); p.click(SD + ' .x'); p.wait_for_timeout(120)
            p.click('#main .om-nm >> nth=0'); p.wait_for_timeout(350); audit(p, n + ' 학생', w0); shot(p, '32 학생 ' + n); z = p.evaluate(TWO); ck(z[0] == ['왜 틀렸나', '유형마다 틀린 비율', '성장하고 있나'] and z[1 if w > 560 else 2], n + ' 학생 창 · 두 칸의 아래 끝이 같고 빈자리 없음' if w > 560 else n + ' 학생 창 · 한 줄로 차례대로', z); fo(p); p.click(SD + ' [data-act=omVs]'); p.wait_for_timeout(120); audit(p, n + ' 학생 · 다 폄', w0); one_green(p, n); full(p, '35 학생 전체 ' + n); p.click(SD + ' .x'); p.wait_for_timeout(120)
            new(p); p.locator(SD + ' [data-act=omKey]').nth(0).click(); p.click(SD + ' [data-act=omNm][data-v=own]'); p.fill('#om-nt', '20~24, 29~41'); audit(p, n + ' 모의고사', w0); shot(p, '33 모의고사 ' + n)
            p.click(SD + ' [data-act=omSrc][data-v=own]'); p.wait_for_timeout(120); audit(p, n + ' 학원 자료', w0); u = p.locator(SD + ' [data-act=omNw][data-v="1"]')
            if u.count(): u.click()
            p.fill('#om-kt', '연습 자료'); p.fill('#om-tx', '1. 3 2. 1 4. 5 5. 2/4 6. 주관식'); p.click('#om-gd [data-i="2"]'); audit(p, n + ' 정답 넣기', w0); shot(p, '34 정답 넣기 ' + n); ok_end(p, n); c.close()
        c, p = go(R, w=1280, h=900); sel(p, '2025년 9월')   # 시험이 셋이 안 되면 두 칸뿐: 짧은 쪽이 줄 사이를 넓혀 맞춤
        for nm in ('이바다', '최새봄', '박구름'): stu(p, nm); z = p.evaluate(TWO); ck(len(z[0]) == 2 and z[1], nm + ' 창 · 두 칸의 아래 끝이 같음', z); shut(p)
        ok_end(p, '두 칸'); c.close()


def t_wk():
    """웹킷(아이폰 사파리와 같은 엔진): 고르고 올리기 · 결과 · 정답 칸"""
    class WK(li.Run):
        def __enter__(self): super().__enter__(); self.br.close(); self.br = self.pw.webkit.launch(); return self
    with WK() as R:
        k = dict(R.pw.devices['iPhone 14']); k.pop('default_browser_type', None); c = R.br.new_context(locale='ko-KR', service_workers='block', **k); c.route('**/*', lambda r: r.continue_() if r.request.url.startswith((R.url, 'data:', 'blob:')) else r.abort())
        p = c.new_page(); p.set_default_timeout(20000); p._er = []; p._con = []; p.on('pageerror', lambda e: p._er.append(str(e)[:300])); p.goto(R.url + 'class-admin.html?demo=1&t=1&omr=1'); p.wait_for_selector('.tabs [data-v=omr]'); p.wait_for_timeout(500)
        def tp(s, n=0): p.locator(s).nth(n).tap(); p.wait_for_timeout(350)
        tp('.tabs [data-v=omr]'); p.wait_for_selector('#main .om-sx'); p.locator('#main .sx-it', has_text='2025년 9월').tap(); p.wait_for_timeout(700); ck('9명 중 6명 냄' in txt(p, '.om-sx .sx-r'), '결과'); audit(p, '웹킷 결과'); shot(p, '40 아이폰 결과', True); tp('#main .om-q'); ck('31번' in txt(p, '#sd-t'), '지문'); audit(p, '웹킷 지문'); tp(SD + ' .x'); tp('#main .om-nm'); p.wait_for_timeout(300); ck('김하늘' in txt(p, '#sd-t') and p.locator(SD + ' .om-br').count() >= 10, '학생 창'); audit(p, '웹킷 학생'); shot(p, '43 아이폰 학생'); tp(SD + ' .x')
        tp(NEW); p.wait_for_timeout(300); tp(SD + ' [data-act=omKey]'); tp(SD + ' [data-act=omCls]'); audit(p, '웹킷 올리는 창'); shot(p, '41 아이폰 올리는 창'); tp('#om-go'); ck('이미 올렸어요' in txt(p, '#om-msg'), '이미 올린 시험 알림', txt(p, '#om-msg')); tp('#om-go'); p.wait_for_timeout(600); ck('올렸어요' in toast(p) and p.locator('#main .sx-it').count() == 7, '올림', toast(p))
        tp(NEW); tp(SD + ' [data-act=omSrc]', 2); tp(SD + ' [data-act=omNw]', 1); p.fill('#om-kt', '연습'); p.fill('#om-tx', '31524 12345'); ck('10문항' in txt(p, '#om-an'), '정답 글', txt(p, '#om-an')); tp('#om-gd .om-c', 2); audit(p, '웹킷 정답 넣기'); shot(p, '42 아이폰 정답 넣기'); ck(not p._er, '웹킷 · 오류 0', p._er); c.close()


def t_first():
    """부품을 못 받거나 늦을 때 · 실제 앱의 기기 표시는 연습 화면이 안 건드림"""
    with li.Run() as R:
        c, p = go(R, open_=False, mk=lambda c: c.route('**/class-omr-t.js*', lambda r: r.abort())); p.wait_for_timeout(1800); ck(p.locator('.tabs [data-v=omr]').count() == 0 and not p._er, '부품을 못 받으면 지금 화면 그대로', p._er); c.close()
        c, p = go(R, open_=False); p.wait_for_selector('.tabs [data-v=omr]'); ck(p.evaluate("() => localStorage.getItem('hc-omr')") is None, '연습 화면은 기기 표시를 안 남김'); p.click('.tabs [data-v=omr]'); p.wait_for_timeout(300); p.reload(); p.wait_for_selector('.tabs [data-v=omr]'); p.wait_for_timeout(600); ck(p._er == [], '새로 고침', p._er); c.close()


def t_rev():
    """검수에서 나온 것: 시간을 넘긴 학생의 «70분 안에» · 다시 푼 문항 · 뽑는 동안 다른 곳을 열어도 단추가 돌아옴 · 확인 시험 줄 · 옛 폰의 표"""
    ROW = "() => Object.fromEntries([...document.querySelectorAll('#main .om-t.res tbody tr')].map(r => [r.querySelector('.om-nm>span:last-child').innerText, [...r.children].slice(1).map(e => e.innerText.trim().replace(/\\s*\\n+\\s*/g, ' | '))]))"
    OFF = "() => [...document.querySelectorAll('#main [data-act=omPrn], #sd [data-act=omNewP], #sd [data-act=omPrn]')].filter(e => e.offsetWidth && e.disabled).map(e => e.innerText.trim())"
    with li.Run() as R:
        c, p = go(R, h=1300); c.add_init_script("window.print = function () { window.__pr = 1; };")
        # 80분 걸리고 시계를 멈춘 채 답을 몰아 넣음(고른 때를 모름) → 시간 안의 점수는 모르는 것
        p.evaluate("() => { const d = LecMock.db(), t = d.om.tr[LecMock.omr.ids.O3 + '|s1001|김하늘']; t.clk = true; t.used = 4800; t.run_at = null; t.at = t.at.map(() => -1); LecMock.save(d); }"); sel(p, '2025년 9월'); g = p.evaluate(ROW)
        ck(g['김하늘'][0] == '–' and g['김하늘'][1].startswith('35 ') and g['김하늘'][2] == '80분' and g['이바다'][0] == g['이바다'][1] != '–', '시간을 넘겼는데 언제 고른 답인지 모르면 «–»', [g['김하늘'], g['이바다']])
        stu(p, '김하늘'); z = kv(p); ck('70분 안에' not in z and '끝까지' not in z and '35문항 맞음' in z['맞은 수'], '학생 창도 같은 뜻', z); shut(p)
        # 지문 자료가 없는 문제집: 다시 풀어도 틀림 → 맞혔다고도 실수라고도 하지 않음(비운 문항은 «시간 모자람»이라 빼고 봄)
        n = p.evaluate("""() => { const d = LecMock.db(), x = d.om.omr.find(x => x.title.indexOf('빈칸 연습') === 0), k = d.om.key.find(k => k.id === x.key), t = d.om.tr[x.id + '|s1001|김하늘']; let n = 0; t.fix = {};
          x.nos.forEach((no, i) => { const a = k.ans[no - k.no1] || ''; if (!a || a === '-' || a === '*' || a.split(',').indexOf(String(t.pick[i])) >= 0) return; const v = [1, 2, 3, 4, 5].find(v => a.split(',').indexOf(String(v)) < 0); if (!t.pick[i]) t.pick[i] = v; t.fix[no] = { p: v }; n++; }); LecMock.save(d); return n; }""")
        sel(p, '빈칸 연습'); g = p.evaluate(ROW)['김하늘']; ck(n > 0 and g[2] == '다시 푼 문항 %d' % n, '문제집을 다시 풀어도 틀림 = «다시 푼 문항 %d»' % n, g); stu(p, '김하늘'); ck(kv(p)['왜 틀렸나'] == '다시 푼 문항 %d' % n, '학생 창도', kv(p)); shut(p)
        # 뽑는 동안 다른 과제를 보고 와도 단추가 돌아옴
        sel(p, '2025년 9월'); p.evaluate(HOOK, {'lec_omr_sheet': 1500, 'lec_omr_new': 1500}); p.click('#main [data-act=omPrn][data-v=err]'); p.wait_for_timeout(100); sel(p, '빈칸 연습'); sel(p, '2025년 9월'); a = p.evaluate(OFF); p.wait_for_timeout(4200); b = p.evaluate(OFF); ck(len(a) == 2 and b == [], '뽑는 동안만 꺼짐', [a, b])
        # 뽑는 동안 그 학생 창을 닫고 다시 열어도
        stu(p, '김하늘'); p.click(SD + ' [data-act=omNewP]'); p.wait_for_timeout(100); shut(p); stu(p, '김하늘'); a = p.evaluate(OFF); p.wait_for_timeout(4200); b = p.evaluate(OFF); ck(a == ['시험지 뽑기'] and b == [], '새 지문 시험지도', [a, b]); shut(p)
        # 학생 창에서 확인 시험지를 뽑으면 그 창의 줄도 바로 바뀜 · 초점 그대로
        stu(p, '최새봄'); a = kv(p)['확인 시험']; p.focus(SD + ' [data-act=omPrn][data-v=chk]'); p.click(SD + ' [data-act=omPrn][data-v=chk]'); p.wait_for_timeout(4800); b = kv(p)['확인 시험']; ck('시험지 뽑음' not in a and b == '시험지 뽑음', '뽑으면 창의 «확인 시험»도 새 값', [a, b]); ck(foc(p) == 'omPrn', '초점 그대로', foc(p)); shut(p); ok_end(p, '검수'); c.close()
        # @container 를 모르는 옛 폰(iOS 15 까지 · 안드로이드 크롬 104 까지)
        c, p = go(R, w=360, h=800); sel(p, '2025년 9월')
        n = p.evaluate("() => { let n = 0; for (const s of document.styleSheets) { let r; try { r = s.cssRules; } catch (e) { continue; } for (let i = r.length - 1; i >= 0; i--) if (r[i].constructor.name === 'CSSContainerRule' && /om-t/.test(r[i].cssText)) { s.deleteRule(i); n++; } } return n; }")
        z = p.evaluate("() => { const t = document.querySelector('#main .om-t.res'); return [[...t.querySelectorAll('th')].filter(e => e.offsetWidth).map(e => e.innerText.trim()), [...t.querySelectorAll('td,th')].filter(e => e.offsetWidth && e.scrollWidth > e.clientWidth + 1).length, document.documentElement.scrollWidth - innerWidth]; }")
        ck(n == 1 and z == [['학생', '70분 안에', '끝까지', '왜 틀렸나'], 0, 0], '옛 폰에서도 네 칸 · 겹침 없음', [n, z]); shot(p, '43 옛 폰 결과'); c.close()


ALL = {'차림': t_menu, '모의고사': t_mock, '정답글': t_ans, '새로넣기': t_new, '실패': t_fail, '고치기': t_edit, '정답고치기': t_key, '지우기': t_del, '결과': t_res, '지문': t_card, '학생': t_stu, '약점': t_weak, '새지문': t_newp, '어휘세트': t_vset, '시험지': t_paper, '선생님': t_tea, '옛서버': t_old, '폭': t_width, '아이폰': t_wk, '첫시작': t_first, '검수': t_rev}
if __name__ == '__main__':
    bad = []
    for n in ([a for a in sys.argv[1:] if a in ALL] or list(ALL)):
        print('==', n)
        try: ALL[n]()
        except Exception as e: ck(False, n + ' · 멈춤', str(e)[:500]); bad.append(n)
    print('맞음 %d · 틀림 %d' % (li.OK[0], li.OK[1]), bad or ''); sys.exit(1 if li.OK[1] else 0)
