# -*- coding: utf-8 -*-
"""히즈클래스 «OMR 채점» 학생 화면(OM1) 시험 · 연습 서버(?demo=1&t=1&omr=1&lis=1 · class-mock-omr.js)
python _check/class_omr_e2e.py            (전부 · 갈래마다 따로 켬)
python _check/class_omr_e2e.py 풀기 오답   (이름이 든 것만)
- 이름: 첫줄 · 칸 · 시작 · 풀기 · 시계 · 닫았다 · 끊김 · 채점 · 엇갈림 · 결과 · 헷갈림 · 오답 · 쓰기 · 자판 · 두번 · 양쪽 · 어법 · 카드없음 · 이어서 · 다함 · 확인 · 종이 · 주소 · 알림 · 옛서버 · 장면 · 꼴 · 꼴어둠 · 폭 · 웹킷
- 지문 · 보기 · 정답은 연습 서버가 지어낸 것뿐 · 바깥 요청은 모두 막음 · HIS_OMR_SHOTS=폴더 면 그림을 남김 · HIS_OMR_ENG=webkit 이면 모두 웹킷으로
"""
import sys, os, re, subprocess
sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from class_li_e2e import Run as Run0
SHOT = os.environ.get('HIS_OMR_SHOTS') or ''
HN = 's1001|김하늘'


class Run(Run0):
    def __enter__(self):
        r = Run0.__enter__(self)
        if os.environ.get('HIS_OMR_ENG') == 'webkit': r.br.close(); r.br = r.pw.webkit.launch()
        return r


OK = [0, 0]
SND = os.environ.get('HIS_OMR_ENG') != 'webkit'
CARD = "(no) => { const r = LecMock.omr.Q.g1_2025_09; const x = r && r[no]; return x ? (x.j || x) : null; }"
# 넘침 · 44px 미만 · 4.5:1 미만 · 12px 미만(글 속 문장은 뺌)
AUD = r"""() => { const bad = [], lo = [], vis = e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && getComputedStyle(e).visibility != 'hidden'; };
 document.querySelectorAll('.omw button, .omw input, .omtl button').forEach(e => { const r = e.getBoundingClientRect(); if (vis(e) && (r.height < 43.5 || r.width < 43.5)) bad.push((e.innerText || e.getAttribute('aria-label')).slice(0, 14) + ' ' + r.width.toFixed(0) + 'x' + r.height.toFixed(0)); });
 const P = c => { const m = c.match(/[\d.]+/g).map(Number); return m.length < 4 ? [...m.slice(0, 3), 1] : m; }, lum = c => { const f = c.slice(0, 3).map(v => { v /= 255; return v <= .03928 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); }); return .2126 * f[0] + .7152 * f[1] + .0722 * f[2]; }, mix = (a, b) => [0, 1, 2].map(i => a[i] * a[3] + b[i] * (1 - a[3])).concat(1);
 const cols = e => { const l = []; for (let n = e; n; n = n.parentElement) { const s = getComputedStyle(n), z = getComputedStyle(n, '::before'); if (n.matches('.backb')) { l.push([[249, 246, 234, 1]]); break; } if (z.position == 'absolute' && z.zIndex == '-1' && P(z.backgroundColor)[3] == 1) { if (z.backgroundImage.includes('gradient')) l.push(z.backgroundImage.match(/rgba?\([^)]+\)/g).map(P)); l.push([P(z.backgroundColor)]); break; } if (s.backgroundImage.includes('gradient')) l.push(s.backgroundImage.match(/rgba?\([^)]+\)/g).map(P)); l.push([P(s.backgroundColor)]); if (P(s.backgroundColor)[3] == 1 || s.backgroundImage.includes('gradient')) break; } let r = [document.documentElement.classList.contains('dk') ? [14, 19, 17, 1] : [243, 237, 222, 1]]; for (const x of l.reverse()) r = r.flatMap(b => x.map(c => mix(c, b))); return r; };
 const w = document.createTreeWalker(document.querySelector('.omw') || document.querySelector('.omtl'), 4); let t; while (t = w.nextNode()) { if (!t.nodeValue.trim()) continue; const e = t.parentElement; if (!vis(e) || e.closest('.vh,[disabled]')) continue; const s = getComputedStyle(e), f = P(s.color), m = Math.min(...cols(e).map(b => { const c = mix(f, b), a = lum(c), d = lum(b); return (Math.max(a, d) + .05) / (Math.min(a, d) + .05); })); if (m < 4.5) lo.push(t.nodeValue.trim().slice(0, 14) + ' ' + m.toFixed(2)); if (parseFloat(s.fontSize) < 12) lo.push('작음 ' + t.nodeValue.trim().slice(0, 10)); }
 return { ov: Math.max(0, document.documentElement.scrollWidth - innerWidth), small: bad, lo: [...new Set(lo)] }; }"""


# 영어 지문 = 양쪽 정렬(원장님 2026-12-30): 끝줄과 줄 바꿈 앞을 뺀 모든 줄이 양쪽에 붙고 폭을 넘지 않음 · { p 문단, l 줄, ev 고르게 놓은 문단, bad 어긋난 줄 }
EVEN = r"""(s) => { const o = { p: 0, l: 0, ev: 0, bad: [] }, f = parseFloat;
 document.querySelectorAll(s).forEach(p => { if (!p.offsetWidth) return; const c = getComputedStyle(p), P = p.getBoundingClientRect(), x0 = P.left + f(c.paddingLeft) + f(c.borderLeftWidth), x1 = P.right - f(c.paddingRight) - f(c.borderRightWidth), r = document.createRange(), it = document.createTreeWalker(p, 4), L = []; let n;
  const add = q => { const y = (q.top + q.bottom) / 2; let l = L.find(z => Math.abs(z.y - y) < 10); if (!l) L.push(l = { y, a: 1e9, b: -1e9 }); l.a = Math.min(l.a, q.left); l.b = Math.max(l.b, q.right); };
  while ((n = it.nextNode())) { const re = /[^ ]+/g; let m; while ((m = re.exec(n.data))) { r.setStart(n, m.index); r.setEnd(n, m.index + m[0].length); [...r.getClientRects()].forEach(add); } }
  p.querySelectorAll('.od-bl, .od-c').forEach(e => [...e.getClientRects()].forEach(add));
  const br = [...p.querySelectorAll('br')].map(e => { const q = e.getBoundingClientRect(); return (q.top + q.bottom) / 2; }); L.sort((a, z) => a.y - z.y); o.p++; o.l += L.length; o.ev += / ev$/.test(p.className) ? 1 : 0;
  L.forEach((l, i) => { const end = i === L.length - 1 || br.some(y => Math.abs(y - l.y) < 12); if (Math.abs(l.a - x0) > 2 || l.b - x1 > 2 || !end && x1 - l.b > 2) o.bad.push([p.className, i, +(l.a - x0).toFixed(1), +(l.b - x1).toFixed(1)]); }); });
 return o; }"""
PS = ('.od-p', '.od-b', '.od-gv', '.od-sum')


def ck(m, b, more=''):
    OK[0 if b else 1] += 1
    print('○' if b else '✕', m, '' if b else more, flush=True)


def shot(p, n, full=False):
    if SHOT: p.screenshot(path=os.path.join(SHOT, n + '.png'), full_page=full)


def txt(p, s='.omw'):
    return p.evaluate("(s) => { const e = document.querySelector(s); return e ? e.innerText.replace(/\\u00a0/g, ' ').replace(/\\s*\\n+\\s*/g, ' | ') : '(없음)'; }", s)


def start(R, w=390, h=844, db='', q='&omr=1&lis=1', go='', name='김하늘', **k):
    """들어감 → db(연습 서버 자료 고치기 · d = 자료, o = 손잡이) → 새로 고침 → go 주소(예 '#o=' + O1)"""
    c, p = R.page(w, h, q=q, **k); p.set_default_timeout(25000); p.set_default_navigation_timeout(45000); R.login(p, name)
    if db:
        p.evaluate("() => { const o = LecMock.omr, d = LecMock.db(), T = i => d.om.tr[o.ids[i] + '|" + HN + "']; " + db + ("" if db.startswith("o.") else "; LecMock.save(d)") + "; }")   # o.back · o.age 는 스스로 저장함
        p.reload(); p.wait_for_selector('.vo-hd'); p.wait_for_timeout(1200)
    if go: goto(p, go)
    return c, p


def goto(p, go):
    p.evaluate("(g) => { location.hash = '#' + g[0] + '=' + (g[1] === 'all' ? 'all' : LecMock.omr.ids[g[1]]); }", [go[0], go[1:]])
    p.wait_for_function("() => document.querySelector('.omw') && !document.querySelector('.omw .sload')"); p.wait_for_timeout(250)


def tr(p, i='O1', kind='tr'):
    return p.evaluate("([i, k]) => { const o = LecMock.omr, d = LecMock.db(); return d.om[k][o.ids[i] + '|" + HN + "'] || null; }", [i, kind])


def calls(p):   # 부른 것을 적어 둠
    p.evaluate("() => { const f = LecMock.rpc; window.__c = []; LecMock.rpc = function (n, a) { if (/omr/.test(n)) window.__c.push([n, a && a.p_d ? JSON.parse(JSON.stringify(a.p_d)) : null]); return f.apply(this, arguments); }; }")


def off(p, on): p.evaluate("(v) => { window.__lecOffline = v; }", on)
def clean(p, m=''): ck((m + ' ' if m else '') + '화면 오류 없음', not p._er and not p._con, (p._er, p._con))
def dig(p, v): p.click('[data-o=d%d]' % v)
def cur(p): return p.evaluate("() => { const e = document.querySelector('.ce.cu .n'); return e ? +e.textContent : 0; }")
def cell(p, n): return p.evaluate("(n) => { const e = [...document.querySelectorAll('.omb .ce')].find(e => e.querySelector('.n').textContent == n); return { t: e.querySelector('.v').textContent, c: e.className, a: e.getAttribute('aria-label') }; }", n)
def tapcell(p, n): free(p); p.evaluate("(n) => [...document.querySelectorAll('.omb .ce')].find(e => e.querySelector('.n').textContent == n).click()", n)
def free(p): p.wait_for_function("() => !document.querySelector('[data-omh]')")   # 새 화면 뒤 0.35초(누름을 받지 않는 동안)가 지남
def js(p, s): p.wait_for_selector(s, state='attached'); free(p); p.evaluate("(s) => document.querySelector(s).click()", s)
def K(p): return txt(p, '#omK').replace(' | ', ' ')   # 시계 카드 한 줄로
def one(p): return p.evaluate("() => { const f = e => parseFloat(getComputedStyle(e).fontSize), a = [...document.querySelectorAll('.omw *')].filter(e => e.offsetWidth && [...e.childNodes].some(n => n.nodeType == 3 && n.nodeValue.trim())), m = Math.max(...a.map(f)); return [a.filter(e => f(e) == m).length, m, document.querySelectorAll('.omw .omp').length]; }")   # 가장 큰 글자의 수 · 크기 · 초록 단추의 수
def geu(p, no): return p.evaluate("(no) => { const x = LecMock.omr.Q.g1_2025_09[no]; return LecOmrD.geu(x.ty, x.j || x); }", no)
def rows(p): return p.evaluate("() => [...document.querySelectorAll('.omw .orw')].map(e => e.innerText.replace(/\\s*\\n+\\s*/g, ' | '))")


def t_first():
    """첫 화면 칸: 없음 · 하나 · 여럿 · 급한 차례 · 적힌 그 시험으로 바로"""
    with Run() as R:
        c, p = start(R, q='&lis=1'); ck('과제가 없는 서버 = 칸 없음', p.locator('.omtl, .s1om, .s1og').count() == 0); c.close()
        c, p = start(R); t = txt(p, '.omtl'); ck('여럿 = 확인 시험이 먼저 · N개 더', t.startswith('OMR 채점') and '확인 시험 · 3개 더' in t and txt(p, '.s1og') == '시작', t)
        ck('학습 세트 판의 마지막 칸', p.evaluate("() => { const b = document.querySelector('#setGrpB'); return b.lastElementChild.matches('.ko.omtl') && document.querySelectorAll('.omtl').length === 1; }")); shot(p, '01 첫 화면')
        p.click('.s1om'); p.wait_for_selector('.omw .orw'); ck('여럿 = 목록', p.url.endswith('#o=all') and len(rows(p)) == 6, rows(p))
        ck('목록 차례 = 확인 시험 · 푸는 중 · 새 과제 · 오답 · 다 함', [x.split(' | ')[-1] for x in rows(p)][:4] == ['확인 시험', '이어 풀기', '시작', '오답 8개'], rows(p)); shot(p, '02 목록'); clean(p); c.close()
        for nm, i, t2, b in (('하나 · 시작 전', 'O1', r'까지|70분', '시작'), ('하나 · 푸는 중', 'O2', r'^\d+ / \d+', '이어서'), ('하나 · 오답', 'O3', '^틀린 문항 8개$', '풀기'), ('하나 · 다 함', 'O4', '^다 했어요$', '')):
            c, p = start(R, db="d.om.omr = d.om.omr.filter(x => x.id === o.ids.%s); d.om.chk = {}" % i); t = txt(p, '.omtl .t2'); ck(nm + ' = 작은 글과 단추 «' + (b or '없음') + '»', re.search(t2, t) and '더' not in t and (txt(p, '.s1og') == b if b else p.locator('.s1og').count() == 0), (t, txt(p, '.omtl')))
            for q in ('.s1om',) + (('.s1og',) if b else ()):
                p.click(q); p.wait_for_selector('.omw .omh'); p.wait_for_timeout(600); ck(nm + ' ' + q + ' = 바로 그 과제', '#o=' in p.url and 'all' not in p.url and p.locator('.omw').count() == 1, p.url)
                p.go_back(); p.wait_for_selector('.s1om'); ck(nm + ' ' + q + ' = 뒤로 한 번에 첫 화면', '#' not in p.url or p.url.endswith('#'), p.url)
            c.close()
        c, p = start(R, db="d.om.omr = []; d.om.chk = {}"); ck('반에 과제가 없음 = 칸 없음', p.locator('.omtl').count() == 0); clean(p); c.close()


def t_tile():
    """첫 화면 칸의 단추 · 폭 · 높이(원장님이 고르신 모양)"""
    H = "() => { const o = LecMock.omr.ids, h = location.hash; return Object.keys(o).reduce((a, k) => a.replace(o[k], k), h); }"
    BOX = "() => { const b = document.querySelector('#setGrpB'), s = getComputedStyle(b), t = document.querySelector('.omtl').getBoundingClientRect(), n = b.querySelectorAll('.ko:not(.omtl)').length; return { n: n, in: b.clientWidth - parseFloat(s.paddingLeft) - parseFloat(s.paddingRight), w: t.width, last: b.lastElementChild.classList.contains('omtl'), h: [...document.querySelectorAll('.omtl button')].map(e => Math.round(e.getBoundingClientRect().height)), ov: document.documentElement.scrollWidth - innerWidth }; }"
    with Run() as R:
        c, p = start(R); p.click('.s1og'); p.wait_for_selector('.omw .od, .omw .st0'); ck('여럿이어도 단추 = 목록 없이 적힌 그 시험(확인 시험)', p.evaluate(H).startswith('#c='), p.evaluate(H)); p.go_back(); p.wait_for_selector('.s1og'); ck('  뒤로 = 첫 화면', '#' not in p.url or p.url.endswith('#'), p.url); c.close()
        c, p = start(R, db="d.om.chk = {}"); ck('푸는 중이 먼저 = «이어서»', txt(p, '.s1og') == '이어서', txt(p, '.omtl')); p.click('.s1og'); p.wait_for_selector('#omT'); ck('단추 = 목록 없이 풀던 화면', p.evaluate(H) == '#o=O2', p.evaluate(H)); c.close()
        c, p = start(R, q='&omr=1'); p.wait_for_selector('#setGrpB .ko:not(.omtl)'); ids = p.evaluate("() => [...document.querySelectorAll('#setGrpB .ko:not(.omtl)')].map(e => e.dataset.id || (e.querySelector('[data-id]') || { dataset: {} }).dataset.id)"); c.close(); ck('연습 서버에 세트가 셋 넘게', len(ids) >= 3 and all(ids), ids)
        for n in (0, 1, 2, 3):
            for w in (390, 360):
                c, p = start(R, w, 844, q='&omr=1', db="const k = %s; d.set = d.set.filter(s => k.indexOf(String(s.id)) >= 0)" % ids[:n]); p.wait_for_selector('#setGrpB .ko:not(.omtl)' if n else '.omtl'); p.wait_for_timeout(200); a = p.evaluate(BOX); ck('%d폭 세트 %d개 = 칸 폭이 쟁반 안쪽과 같음 · 맨 아래 · 단추 44px 넘게' % (w, n), a['n'] == n and abs(a['w'] - a['in']) < 1 and (w != 390 or abs(a['w'] - 334) < 1) and a['last'] and len(a['h']) == 2 and min(a['h']) >= 44 and a['ov'] <= 0, a)
                if w == 390: shot(p, '01b 세트 %d개' % n)
                clean(p); c.close()
def t_start():
    """시작 전 · 시작 두 가지"""
    with Run() as R:
        c, p = start(R, go='oO1'); t = txt(p); ck('시작 전 글', '1~45번 · 70분 · ' in t and '시작을 누르면 시계가 갑니다. 듣기도 여기서 나옵니다.' in t and '이미 다 풀었어요' in t, t); shot(p, '03 시작 전')
        ck('으뜸 단추 하나', p.locator('.omw .omp').count() == 1); p.click('[data-o=s1]'); p.wait_for_selector('#omT'); a = tr(p); ck('시작 = 시계가 감 · 45칸', a['clk'] and a['run_at'] and p.locator('.omb .ce').count() == 45, a); ck('첫 문항부터', cur(p) == 1); clean(p); c.close()
        c, p = start(R, go='oO1'); p.click('[data-o=s0]'); p.wait_for_selector('.omb'); a = tr(p); ck('이미 다 풀었어요 = 시계 없음', not a['clk'] and p.locator('#omT').count() == 0 and p.locator('#omP').count() == 0, a); dig(p, 3); p.wait_for_timeout(1700); a = tr(p); ck('시계 없이 누른 답 = 때 -1', a['pick'][0] == 3 and a['at'][0] == -1, (a['pick'][:2], a['at'][:2])); clean(p); c.close()
        c, p = start(R, db="d.om.omr.find(x => x.id === o.ids.O1).mins = null", go='oO1'); ck('시간이 없는 과제 = 단추 하나', p.locator('.omw .st0 button').count() == 1 and '시계' not in txt(p), txt(p)); p.click('[data-o=s1]'); p.wait_for_selector('.omb'); ck('시계 줄 없음', p.locator('#omT').count() == 0); clean(p); c.close()
        c, p = start(R, go='oO1'); off(p, True); p.click('[data-o=s1]'); p.wait_for_function("() => /연결이 끊겼어요/.test(document.querySelector('#omE').textContent)"); off(p, False); p.click('[data-o=s1]'); p.wait_for_selector('#omT'); ck('시작하다 끊김 = 알림 · 다시 누르면 시작', True); c.close()
        c, p = start(R, db="d.om.omr.find(x => x.id === o.ids.O1).due_on = '2026-01-02'", go='oO1'); ck('마감이 지남 = 알림 · 막지 않음', '마감이 지났어요' in txt(p) and p.locator('[data-o=s1]').is_enabled(), txt(p)); clean(p); c.close()


def t_go():
    """푸는 중: 한 화면 · 누르기 · 바꾸기 · 지우기 · 헷갈림 · 두 번 누름 · 자판"""
    with Run() as R:
        c, p = start(R, go='oO1'); p.click('[data-o=s1]'); p.wait_for_selector('#omT'); calls(p)
        a = p.evaluate("() => { const b = document.querySelector('#omB'), d = document.querySelector('.omd').getBoundingClientRect(); return { sc: b.scrollHeight - b.clientHeight, page: document.documentElement.scrollHeight - innerHeight, bot: innerHeight - d.bottom, d: [...document.querySelectorAll('.d5 button')].map(e => Math.round(e.getBoundingClientRect().width)), dh: document.querySelector('.d5 button').offsetHeight }; }")
        ck('390×844 = 45문항 + 듣기 줄 + 숫자 다섯이 스크롤 없이', a['sc'] <= 0 and a['page'] <= 0 and abs(a['bot']) < 1, a); ck('숫자 단추 = 56px 넘게', a['dh'] >= 56 and min(a['d']) >= 56, a)
        dig(p, 3); ck('누르면 바로 보이고 다음 번호로', cell(p, 1)['t'] == '3' and cur(p) == 2, (cell(p, 1), cur(p)))
        p.evaluate("() => { const b = document.querySelector('[data-o=d2]'); b.click(); b.click(); b.click(); }"); ck('빨리 세 번 눌러도 한 문항', cur(p) == 3 and cell(p, 2)['t'] == '2' and cell(p, 3)['t'] == '', (cur(p), cell(p, 3)))
        p.evaluate("() => { document.querySelector('[data-o=d2]').click(); document.querySelector('[data-o=d4]').click(); }"); ck('다른 숫자를 빨리 = 그대로 받음', cur(p) == 4 or cur(p) == 5, cur(p))
        p.wait_for_timeout(350); tapcell(p, 20); p.evaluate("() => new Promise(r => { const f = () => document.querySelector('[data-o=d3]').click(); f(); setTimeout(() => { f(); setTimeout(() => { f(); r(); }, 200); }, 200); })"); ck('0.2초마다 같은 답 = 세 문항에 다 들어감', [cell(p, n)['t'] for n in (20, 21, 22, 23)] == ['3', '3', '3', ''] and cur(p) == 23, ([cell(p, n)['t'] for n in (20, 21, 22, 23)], cur(p))); [(tapcell(p, n), p.wait_for_timeout(170), p.click('[data-o=d3]')) for n in (20, 21, 22)]; ck('같은 번호를 다시 누르면 지워짐(셋 다)', [cell(p, n)['t'] for n in (20, 21, 22)] == ['', '', ''], [cell(p, n)['t'] for n in (20, 21, 22)])
        p.wait_for_timeout(350); tapcell(p, 1); ck('번호를 누르면 그 번호로 · 고른 답이 눌려 있음', cur(p) == 1 and p.get_attribute('[data-o=d3]', 'aria-pressed') == 'true'); dig(p, 5); ck('바꾸기', cell(p, 1)['t'] == '5')
        p.wait_for_timeout(350); tapcell(p, 2); p.click('[data-o=d2]'); ck('지우기 = 그 문항에 머묾 · «비움» 단추는 없음', cell(p, 2)['t'] == '' and '비어 있음' in cell(p, 2)['a'] and cur(p) == 2 and p.get_attribute('[data-o=d2]', 'aria-pressed') == 'false' and p.locator('[data-o=d0]').count() == 0 and '비움' not in txt(p, '#omQ'), (cell(p, 2), cur(p), txt(p, '#omQ'))); tapcell(p, 6); p.click('[data-o=fl]'); ck('헷갈림 = 금색 점 · 번호는 그대로', ' fl' in cell(p, 6)['c'] and cur(p) == 6 and p.get_attribute('#omFl', 'aria-pressed') == 'true' and '헷갈림' in cell(p, 6)['a'], cell(p, 6)); dig(p, 1)
        p.keyboard.press('4'); ck('자판 숫자', cell(p, 7)['t'] == '4' and cur(p) == 8, cur(p)); p.keyboard.press('ArrowLeft'); p.keyboard.press('ArrowDown'); ck('화살표', cur(p) == 12, cur(p)); shot(p, '04 푸는 중')
        p.wait_for_timeout(1800); a = tr(p); ck('서버에 남음', a['pick'][0] == 5 and a['pick'][1] == 0 and a['pick'][5] == 1 and a['pick'][6] == 4 and a['flag'][5] == 1, a['pick'][:8]); ck('누른 때 = 초', a['at'][0] >= 0 and a['at'][0] < 60, a['at'][:7])
        n = p.evaluate("() => window.__c.filter(x => x[1] && x[1].pick).length"); ck('모아서 보냄(누를 때마다 보내지 않음)', n <= 6, n)
        tapcell(p, 45); p.wait_for_timeout(170); p.evaluate("() => { const b = document.querySelector('[data-o=d2]'); b.click(); setTimeout(() => b.click(), 300); }"); p.wait_for_timeout(500); ck('마지막 번호에서는 머묾 · 빨리 두 번 눌러도 안 지워짐', cur(p) == 45 and cell(p, 45)['t'] == '2', (cur(p), cell(p, 45))); p.wait_for_timeout(1500); n = p.evaluate("() => window.__c.filter(x => x[1] && x[1].pick).slice(-1)[0][1]"); ck('바뀐 번호만 보냄', list(n['pick'].keys()) == ['45'], n)
        p.evaluate("() => { document.querySelector('#omB').dataset.k = 1; }"); p.wait_for_timeout(1600); ck('초가 가도 화면을 다시 그리지 않음', p.get_attribute('#omB', 'data-k') == '1' and txt(p, '#omT') != '0:00', txt(p, '#omT')); clean(p); c.close()
        c, p = start(R, go='oO4', db="const t = T('O4'); t.graded_at = null; t.done_at = null; t.fix = {}; delete d.om.chk[o.ids.O4 + '|" + HN + "']"); ck('채점하지 않는 번호 = –', cell(p, 19)['t'] == '–' and p.evaluate("() => [...document.querySelectorAll('.omb .ce')][18].disabled")); tapcell(p, 18); dig(p, 2); ck('건너뜀(마지막이면 머묾)', cur(p) == 18, cur(p)); clean(p); c.close()


def t_clock():
    """시계: 멈춤 · 이어서 · 시간 지남 · 기기 시계가 틀림"""
    with Run() as R:
        c, p = start(R, go='oO2'); t0 = txt(p, '#omT'); ck('푸는 중 = 흐른 시간부터 · 남은 시간', re.match(r'1[23]:\d\d', t0) and '남은 시간 3' in K(p), K(p))
        p.click('#omP'); p.wait_for_timeout(700); t1 = txt(p, '#omT'); p.wait_for_timeout(2300); ck('멈춤 = 시계가 섬 · 단추가 «이어서»', txt(p, '#omT') == t1 and txt(p, '#omP') == '이어서', (t1, txt(p, '#omT'))); a = tr(p, 'O2'); ck('서버도 멈춤 · 멈춘 횟수', not a['run_at'] and a['pz'] >= 1, a); shot(p, '05 멈춤')
        tapcell(p, 26); dig(p, 4); p.wait_for_timeout(1600); a = tr(p, 'O2'); ck('멈춘 동안 누른 답 = 때 -1', a['pick'][8] == 4 and a['at'][8] == -1, (a['pick'][8], a['at'][8]))
        p.click('#omP'); p.wait_for_timeout(2600); ck('이어서 = 다시 감', txt(p, '#omT') != t1 and txt(p, '#omP') == '멈춤' and tr(p, 'O2')['run_at'], txt(p, '#omT')); clean(p); c.close()
        # 시간이 지남: 켜 둔 채
        c, p = start(R, db="o.back(o.ids.O2, '" + HN + "', 2880 - 750 - 9)", go='oO2'); p.wait_for_selector('#omT'); b = tr(p, 'O2'); ck('아직 안 지남', '남은 시간 0:0' in K(p), K(p)); tapcell(p, 30); dig(p, 1)
        p.wait_for_function("() => /\\+0:0/.test(document.querySelector('#omL').textContent)", timeout=16000); ck('시간이 지나면 «+» · 한 번 알림 · 막지 않음', '넘긴 시간 +0:0' in K(p) and '48분이 지났어요. 계속 풀어도 됩니다.' in txt(p, '#omS'), txt(p, '#omS')); shot(p, '06 시간 지남')
        p.wait_for_timeout(2200); dig(p, 2); p.wait_for_timeout(1700); a = tr(p, 'O2'); ck('그때의 답을 따로 남김(lp) · 뒤에 고른 답은 안 섞임', a['lp'][12] == 1 and a['lp'][13] == 0 and a['pick'][13] == 2 and a['at'][13] > 2880, (a['lp'], a['at'][13])); ck('뒤에 고른 답 = 금색 테', ' lt1' in cell(p, 31)['c'], cell(p, 31))
        p.wait_for_timeout(8000); ck('알림은 사라지고 다시 안 나옴', txt(p, '#omS') == ''); p.reload(); p.wait_for_selector('#omT'); p.wait_for_timeout(700); ck('다시 열어도 알림을 되풀이하지 않음', txt(p, '#omS') == '', txt(p, '#omS')); clean(p); c.close()
        # 닫힌 사이에 지남
        c, p = start(R, db="o.back(o.ids.O2, '" + HN + "', 2880)", go='oO2'); p.wait_for_timeout(900); a = tr(p, 'O2'); ck('닫힌 사이에 지남 = 다시 열 때 그대로 남김', a['lp'][:7] == a['pick'][:7] and a['lp'][8] == 0, a['lp']); c.close()
        # 기기 시계가 한 시간 빠름 · 도중에 바뀜
        c, p = R.page(390, 844, q='&omr=1&lis=1', pre="(() => { const D = Date, off = +(sessionStorage.getItem('off') || 0); window.__shift = off; const N = function (...a) { return a.length ? new D(...a) : new D(D.now() + window.__shift); }; N.now = () => D.now() + window.__shift; N.parse = D.parse; N.UTC = D.UTC; N.prototype = D.prototype; window.Date = N; })();")
        R.login(p); goto(p, 'oO2'); s = lambda: sum(int(x) * y for x, y in zip(txt(p, '#omT').split(':'), (60, 1))); a = s(); calls(p)
        # 연습 서버도 이 기기의 시계를 쓰므로, 서버 답의 used 를 참값으로 바꿔 돌려줌
        p.evaluate("(u) => { const f = LecMock.rpc, t0 = performance.now(); LecMock.rpc = function (n) { const r = f.apply(this, arguments); const g = x => { if (x && x.me && x.me.used != null) x.me.used = Math.floor(u + (performance.now() - t0) / 1000); return x; }; return r && r.then ? r.then(g) : g(r); }; }", a)
        p.evaluate("() => { window.__shift = 3600000; }"); p.wait_for_timeout(2600); b = s(); ck('기기 시계가 한 시간 앞으로 = 서버와 다시 맞춤', a <= b < a + 20, (a, b)); ck('  그사이 제한 시간의 답을 굳히지 않음', set(tr(p, 'O2')['lp']) == {-1} and '지났어요' not in txt(p, '#omS'), (tr(p, 'O2')['lp'], txt(p, '#omS'))); p.evaluate("() => { window.__shift = -3600000; }"); p.wait_for_timeout(2600); b = s(); ck('기기 시계가 뒤로 = 그대로 이어 감', a <= b < a + 25, (a, b)); clean(p); c.close()


def t_reopen():
    """닫았다 열기 · 새로 고침 · 보내기 전에 닫음"""
    with Run() as R:
        c, p = start(R, go='oO1'); p.click('[data-o=s1]'); p.wait_for_selector('#omT'); dig(p, 3); dig(p, 4); p.go_back(); p.wait_for_selector('.s1om'); p.wait_for_timeout(700); a = tr(p); ck('누르고 바로 나가도 저장', a['pick'][:2] == [3, 4], a['pick'][:3])
        ck('첫 화면 줄은 그대로 있음', p.locator('.s1om').count() == 1); goto(p, 'oO1'); ck('다시 열면 이어짐 · 첫 빈 문항', cell(p, 1)['t'] == '3' and cur(p) == 3, cur(p)); t = txt(p, '#omT')
        p.reload(); p.wait_for_selector('#omT'); p.wait_for_timeout(500); ck('새로 고침 = 그 과제 그대로 · 시계가 이어짐', cell(p, 2)['t'] == '4' and txt(p, '#omT') >= t, txt(p, '#omT'))
        off(p, True); dig(p, 5); p.wait_for_timeout(1700); ck('끊긴 채 닫음', '연결되면 저장돼요' in txt(p, '#omW'), txt(p, '#omW')); p.reload(); p.wait_for_selector('#omT'); p.wait_for_timeout(1400); ck('다시 열면 이 기기의 답이 살아나 서버로 감', cell(p, 3)['t'] == '5' and tr(p)['pick'][2] == 5, (cell(p, 3), tr(p)['pick'][:4]))
        a = p.evaluate("() => JSON.stringify(JSON.parse(localStorage.getItem('lec-omr0') || '{}'))"); ck('보낸 뒤 = 기기에 답을 안 남김', '"d"' not in a, a); clean(p); c.close()


def t_off():
    """끊긴 연결: 열기 · 답 · 채점 · 다시 고르기"""
    with Run() as R:
        c, p = start(R); off(p, True); p.evaluate("() => { location.hash = '#o=' + LecMock.omr.ids.O2; }"); p.wait_for_selector('[data-o=again]'); ck('여는 중 끊김 = 다시 해 보기', True); shot(p, '20 끊김'); off(p, False); p.click('[data-o=again]'); p.wait_for_selector('#omT'); ck('다시 = 열림', True)
        off(p, True); t0 = p.evaluate('performance.now()'); dig(p, 2); ck('끊겨도 답은 바로 보임', cell(p, 25)['t'] == '2'); p.wait_for_timeout(1800); ck('«연결되면 저장돼요»', '연결되면 저장돼요' in txt(p, '#omW'), txt(p, '#omW'))
        p.click('[data-o=end]'); p.click('[data-o=endy]'); p.wait_for_function("() => /연결이 끊겼어요/.test(document.querySelector('#omE').textContent)"); ck('채점하다 끊김 = 알림 · 답 그대로', p.locator('[data-o=endy]').is_enabled() and not tr(p, 'O2')['graded_at']); off(p, False); p.click('[data-o=endy]'); p.wait_for_selector('#omR'); a = tr(p, 'O2'); ck('이어지면 답과 함께 채점', a['graded_at'] and a['pick'][7] == 2, a['pick']); c.close()
        c, p = start(R, go='oO3'); js(p, '[data-o=f31]'); p.wait_for_timeout(300); off(p, True)
        k = p.evaluate(CARD, 31); js(p, '[data-s="%d"]' % k['k'][0]); p.fill('#omYt', '끊긴 채 쓴 근거'); p.wait_for_timeout(400); p.click('[data-o=y1]'); p.wait_for_timeout(400); p.click('[data-o=nx]')
        for i in range(3): js(p, '#omF [data-o=c0]'); p.wait_for_timeout(380)
        p.click('[data-o=nx]'); p.wait_for_timeout(300); js(p, '[data-o=r2]'); p.wait_for_function("() => /연결이 끊겼어요/.test(document.querySelector('#omF').innerText)"); ck('다시 고르다 끊김 = 고른 답이 남고 정답은 안 보임', '정답은' not in txt(p) and '다음 문항' in txt(p, '#omF'), txt(p, '#omF')); shot(p, '21 다시 고르다 끊김')
        p.click('[data-o=nf]'); p.wait_for_timeout(300); ck('다음 문항으로 갈 수 있음', '33번' in txt(p, '#omH')); p.go_back(); p.wait_for_selector('#omR'); ck('결과에 «보내는 중» · 남은 수에서 뺌', any('31번' in x and '보내는 중' in x for x in rows(p)) and '남은 7문항' in txt(p, '#omR'), rows(p)); p.reload(); p.wait_for_selector('#omR'); p.wait_for_timeout(1300); a = tr(p, 'O3'); ck('이어지면 저절로 감(걸음의 결과와 쓴 글까지)', a['fix'].get('31') and a['fix']['31']['e'] == 1 and a['fix']['31']['v'] == [1, 1, 1] and a['fix']['31']['g'] == '끊긴 채 쓴 근거' and a['fix']['31']['k'] == k['k'][0], a['fix'].get('31')); ck('결과가 바뀜', any('31번' in x and '보내는 중' not in x and '남음' not in x for x in rows(p)), rows(p)); clean(p); c.close()


def t_grade():
    """채점하기: 비운 문항 알림 · 한 번 · 두 번 누름 · 다른 기기에서 채점"""
    with Run() as R:
        c, p = start(R, go='oO2'); calls(p); ck('다 안 골랐으면 상아 단추', 'oms' in p.get_attribute('#omEn', 'class')); p.click('[data-o=end]'); ck('비운 문항 알림', '비운 문항이 21개 있어요.' in txt(p, '#omQ') and '더 풀기' in txt(p, '#omQ'), txt(p, '#omQ')); shot(p, '07 비운 문항'); p.click('[data-o=endn]'); ck('더 풀기 = 숫자판으로', p.locator('[data-o=d1]').count() == 1 and not tr(p, 'O2')['graded_at'])
        for n in range(25, 46): tapcell(p, n); p.evaluate("() => document.querySelector('[data-o=d%d]').click()" % (n % 5 + 1))
        ck('모두 고르면 초록', 'omp' in p.get_attribute('#omEn', 'class')); p.click('[data-o=end]'); ck('다 골라도 한 번 물음(되돌릴 수 없음)', '채점할까요?' in txt(p, '#omQ') and '답을 바꿀 수 없어요' in txt(p, '#omQ')); p.keyboard.press('Escape'); ck('Esc = 닫힘', p.locator('[data-o=d1]').count() == 1); p.click('[data-o=end]')
        free(p); p.evaluate("() => { const b = document.querySelector('[data-o=endy]'); b.click(); b.click(); }"); p.wait_for_selector('#omR'); n = p.evaluate("() => window.__c.filter(x => x[1] && x[1].end).length"); ck('두 번 눌러도 채점은 한 번', n == 1, n); a = tr(p, 'O2'); ck('마지막에 누른 답까지 채점', a['graded_at'] and 0 not in a['pick'], a['pick']); ck('일부만 푸는 과제 = 점수와 등급 없음', '등급' not in txt(p, '#omR'), txt(p, '#omR')); clean(p)
        p.go_back(); p.wait_for_selector('.s1om'); c.close()
        c, p = start(R, go='oO2'); p.evaluate("() => { const o = LecMock.omr, d = LecMock.db(), t = d.om.tr[o.ids.O2 + '|" + HN + "']; t.graded_at = t.last_at; t.used = 900; t.run_at = null; LecMock.save(d); }"); dig(p, 1); p.wait_for_selector('#omR', timeout=6000); ck('다른 기기에서 채점했으면 결과로', True); clean(p); c.close()


def srv(p, db): p.evaluate("() => { const o = LecMock.omr, d = LecMock.db(), T = i => d.om.tr[o.ids[i] + '|" + HN + "'], iso = s => new Date(Date.now() + s * 1000).toISOString(); " + db + "; LecMock.save(d); }")
def back(p, i, s): srv(p, "const t = T('%s'), m = x => x && new Date(Date.parse(x) - %d).toISOString(); t.run_at = m(t.run_at); t.last_at = m(t.last_at)" % (i, s * 1000))   # 그만큼 지난 것처럼(시작한 때는 그대로 = 같은 풀이)
def lose(p, col): p.evaluate("(col) => { const f = Lec.rpc; let n = 0; Lec.rpc = function (a, b) { const r = f.apply(this, arguments); return b && b.p_d && b.p_d[col] && !n++ ? r.then(() => { throw new Error('network'); }) : r; }; }", col)   # 서버는 받았는데 답만 끊김(한 번)
def line(p, t): p.wait_for_function("(t) => { const e = document.querySelector('.omw'); return e && e.innerText.replace(/\\u00a0/g, ' ').includes(t); }", arg=t, timeout=8000)


def t_cross():
    """엇갈림: 끊긴 채 멈춤 · 다른 기기 · 선생님이 다시 풀게 함 · 답이 끊긴 채점 · 그사이 고친 정답 · 첫 누름의 소리"""
    with Run() as R:
        # 끊긴 채 멈춘 시간
        c, p = start(R, go='oO1'); p.click('[data-o=s1]'); p.wait_for_selector('#omT'); dig(p, 3); p.wait_for_timeout(1500); off(p, True); p.click('#omP'); p.wait_for_timeout(300); back(p, 'O1', 600); off(p, False); dig(p, 4); p.wait_for_timeout(1700); a = tr(p)
        ck('끊긴 채 멈춰 둔 10분을 안 셈', a['used'] < 12 and not a['run_at'] and a['pz'] == 1 and a['pick'][:2] == [3, 4] and len(txt(p, '#omT')) == 4, (a['used'], a['run_at'], a['pz'], txt(p, '#omT')))
        p.click('#omP'); p.wait_for_timeout(500); off(p, True); p.click('#omP'); p.wait_for_timeout(200); p.click('#omP'); back(p, 'O1', 600); off(p, False); dig(p, 5); p.wait_for_timeout(1700); a = tr(p); ck('끊긴 채 멈췄다 이어 감 = 푼 만큼 · 시계는 감', a['used'] < 20 and a['run_at'] and a['pz'] == 2 and len(txt(p, '#omT')) == 4, (a['used'], a['run_at'], a['pz'], txt(p, '#omT')))
        off(p, True); p.click('#omP'); p.wait_for_timeout(300); back(p, 'O1', 600); p.reload(); p.wait_for_selector('#omT'); p.wait_for_timeout(1300); a = tr(p); ck('끊긴 채 멈추고 닫음 = 다시 열어도 푼 만큼 · 멈춘 채', a['used'] < 25 and not a['run_at'] and len(txt(p, '#omT')) == 4 and txt(p, '#omP') == '이어서', (a['used'], a['run_at'], txt(p, '#omT'), txt(p, '#omP'))); clean(p); c.close()
        # 다른 기기에서 멈춤
        c, p = start(R, go='oO2'); srv(p, "T('O2').used = 800; T('O2').run_at = null"); tapcell(p, 26); dig(p, 1); p.wait_for_timeout(1700); t = txt(p, '#omT'); ck('다른 기기에서 멈춤 = 단추도 «이어서» · 시계가 섬', txt(p, '#omP') == '이어서' and p.get_attribute('#omP', 'data-on') == '0' and t == '13:20', (txt(p, '#omP'), t)); p.click('#omP')
        try: p.wait_for_function("(t) => document.querySelector('#omT').textContent !== t", arg=t, timeout=6000)
        except Exception: pass
        p.wait_for_timeout(700); ck('  누르면 이어 감', txt(p, '#omP') == '멈춤' and tr(p, 'O2')['run_at'] and txt(p, '#omT') != t, txt(p, '#omT')); clean(p); c.close()
        # 선생님이 다시 풀게 함
        c, p = start(R, go='oO1'); p.click('[data-o=s1]'); p.wait_for_selector('#omT'); [dig(p, v) for v in (3, 4, 5)]; p.wait_for_timeout(1600); srv(p, "delete d.om.tr[o.ids.O1 + '|" + HN + "']"); dig(p, 2); line(p, '선생님이 다시 풀게 하셨어요.'); ck('푸는 중에 다시 풀게 함 = 한 줄과 시작 화면', p.locator('[data-o=s1]').count() == 1 and not tr(p)); shot(p, '30 다시 풀게 함')
        p.click('[data-o=s1]'); p.wait_for_selector('#omT'); p.wait_for_timeout(1500); ck('  새로 시작 = 앞 답이 안 섞임', set(tr(p)['pick']) == {0} and cell(p, 1)['t'] == '' and cell(p, 4)['t'] == '' and cur(p) == 1, (tr(p)['pick'][:5], cell(p, 1), cell(p, 4), cur(p))); dig(p, 1); p.wait_for_timeout(1600); srv(p, "delete d.om.tr[o.ids.O1 + '|" + HN + "']"); p.click('[data-o=end]'); p.click('[data-o=endy]'); line(p, '선생님이 다시 풀게 하셨어요.'); ck('  채점을 눌렀을 때도 같음', p.locator('[data-o=s1]').count() == 1 and '연결이 끊겼어요' not in txt(p), txt(p)); clean(p); c.close()
        c, p = start(R, go='oO1'); p.click('[data-o=s1]'); p.wait_for_selector('#omT'); off(p, True); [dig(p, v) for v in (3, 4)]; p.wait_for_timeout(1500); srv(p, "const t = T('O1'); t.first_at = t.last_at = t.run_at = iso(60)"); p.reload(); p.wait_for_selector('#omT'); p.wait_for_timeout(1500); ck('이 기기에 남은 앞 풀이의 답 = 새 풀이에 안 들어감', set(tr(p)['pick']) == {0} and cell(p, 1)['t'] == '', tr(p)['pick'][:3]); clean(p); c.close()
        # 다른 기기에서 이어 풂
        c, p = start(R, go='oO1'); p.click('[data-o=s1]'); p.wait_for_selector('#omT'); off(p, True); [dig(p, v) for v in (5, 3)]; p.wait_for_timeout(1500); srv(p, "const t = T('O1'); t.pick[0] = 2; t.pick[2] = 4; t.last_at = iso(8)"); p.reload(); p.wait_for_selector('#omT'); p.wait_for_timeout(1500); a = tr(p)['pick'][:4]; ck('다른 기기에서 더 푼 답이 살아 있음 · 빈 칸만 채움', a == [2, 3, 4, 0] and [cell(p, n)['t'] for n in (1, 2, 3)] == ['2', '3', '4'], a); clean(p); c.close()
        c, p = start(R, go='cO5'); off(p, True); js(p, '[data-o=o3]'); p.wait_for_timeout(1500); srv(p, "const k = d.om.chk[o.ids.O5 + '|" + HN + "']; k.pick[0] = 1; k.pick[1] = 2; k.last_at = iso(8)"); p.reload(); p.wait_for_selector('#omQ'); p.wait_for_timeout(1500); a = tr(p, 'O5', 'chk')['pick'][:2]; ck('확인 시험도 같음', a == [1, 2], a); clean(p); c.close()
        # 채점 = 보이는 답 그대로
        c, p = start(R, go='oO2'); v = int(cell(p, 18)['t']); srv(p, "T('O2').pick[0] = %d" % (v % 5 + 1)); p.click('[data-o=end]'); p.click('[data-o=endy]'); p.wait_for_selector('#omR'); ck('앞 저장이 늦게 닿았어도 화면에 보이던 답으로 채점', tr(p, 'O2')['pick'][0] == v, (v, tr(p, 'O2')['pick'][:2])); ck('  여느 때는 «벌써 채점» 줄이 없음', '벌써 채점이' not in txt(p, '#omR')); clean(p); c.close()
        # 채점은 됐는데 답만 끊김
        for w in (0, 1):
            c, p = start(R, go='oO2'); tapcell(p, 25); dig(p, 3); p.wait_for_timeout(1500); lose(p, 'end'); p.click('[data-o=end]'); p.click('[data-o=endy]'); line(p, '연결이 끊겼어요.'); g = tr(p, 'O2')['graded_at']; p.click('[data-o=endn]'); tapcell(p, 25); dig(p, 4)
            if w: p.click('[data-o=end]'); p.click('[data-o=endy]')
            p.wait_for_selector('#omR', timeout=8000); ck('답이 끊긴 채점 뒤 고친 답 = 안 들어갔다고 알림' + (' · 다시 채점하기로' if w else ''), g and '벌써 채점이 끝나서, 방금 고친 답은 들어가지 않았어요.' in txt(p, '#omR') and tr(p, 'O2')['pick'][7] == 3, txt(p, '#omR')); shot(p, '31 벌써 채점'); p.reload(); p.wait_for_selector('#omR'); ck('  다시 열면 그 줄이 없음', '벌써 채점이' not in txt(p, '#omR')); clean(p); c.close()
        c, p = start(R, go='oO2'); lose(p, 'end'); p.click('[data-o=end]'); p.click('[data-o=endy]'); line(p, '연결이 끊겼어요.'); p.click('[data-o=endy]'); p.wait_for_selector('#omR'); ck('답이 끊긴 채점을 그대로 다시 누름 = 줄 없이 결과', '벌써 채점이' not in txt(p, '#omR')); c.close()
        c, p = start(R, go='oO1'); lose(p, 'start'); p.click('[data-o=s1]'); p.wait_for_function("() => /연결이 끊겼어요/.test(document.querySelector('#omE').textContent)"); p.click('[data-o=s1]'); p.wait_for_selector('#omT'); ck('시작은 됐는데 답만 끊김 = 다시 누르면 그대로 이어짐', tr(p)['clk'] and txt(p, '#omP') == '멈춤'); clean(p); c.close()
        # 그사이 정답이 고쳐짐
        c, p = start(R, db="delete T('O3').fix['8']", go='oO3'); js(p, '[data-o=f8]'); p.wait_for_timeout(500); srv(p, "const k = d.om.key.find(k => k.id === d.om.omr.find(x => x.id === o.ids.O3).key); k.ans[8 - k.no1] = '*'"); js(p, '[data-o=r3]'); p.wait_for_selector('#omR', timeout=6000); ck('고치던 문항이 맞은 것이 됨 = 결과로(«보내는 중»에 안 멈춤)', not any(x.startswith('8번') for x in rows(p)) and '보내는 중' not in txt(p), rows(p)); clean(p); c.close()
        # 소리: 첫 누름 안에서 재생을 부름(아이폰은 누름과 떨어진 재생을 막음)
        for g, s in (('oO1', '[data-o=s1]'), ('oO3', '[data-o=f8]')):
            c, p = start(R, db="delete T('O3').fix['8']", go=g); js(p, s); p.wait_for_selector('#omAp'); p.wait_for_timeout(700); a = p.evaluate("() => { HTMLMediaElement.prototype.play = function () { window.__pl = window.__in ? 1 : 2; return Promise.reject(new DOMException('x', 'NotAllowedError')); }; window.__in = 1; document.querySelector('#omAp').click(); window.__in = 0; return window.__pl; }"); p.wait_for_timeout(200); ck('첫 누름 안에서 바로 재생 · 막히면 «한 번 더 눌러 주세요.»', a == 1 and txt(p, '#omAt') == '한 번 더 눌러 주세요.', (a, txt(p, '#omAt'))); c.close()


def t_res():
    """결과의 숫자 · 주인공은 점수 하나"""
    with Run() as R:
        c, p = start(R, go='oO3'); t = txt(p, '#omR'); ck('제한 시간 안의 점수와 등급이 먼저 · 끝까지는 한 줄', re.search(r'70분 안에 \| 68점 \| 4등급 \| 끝까지 푼 점수 77점 · 3등급', t), t); ck('시간이 모자라 놓친 문항', '시간이 모자라 놓친 문항 4개' in t and '77분 걸렸어요' in t, t); ck('확인 시험 날짜', re.search(r'\d+월 \d+일에 확인 시험이 나와요\. 같은 유형의 새 지문입니다\.', t), t); a = one(p); ck('가장 큰 글자 하나(점수) · 초록 단추 하나', a[0] == 1 and a[1] >= 60 and a[2] == 1 and '남은 8문항 다시 풀기' in t, (a, t)); r = rows(p); ck('틀린 문항 열 줄 · 고침과 남음', len(r) == 10 and r[0].endswith('고침') and r[2].endswith('남음'), r)
        a = p.evaluate("() => { const b = document.querySelector('#omR .bar').getBoundingClientRect(); return [...document.querySelectorAll('#omR .bar i')].map(e => Math.round(e.getBoundingClientRect().width / b.width * 100)); }"); ck('막대 = 77 위에 68', a == [77, 68], a); ck('맞은 수는 «내 답»에', '35 / 45 맞음' in txt(p), txt(p)[-400:])
        n = p.evaluate("() => [document.querySelectorAll('.bd.ro .ce').length, document.querySelectorAll('.bd.ro .ce.x').length, document.querySelectorAll('.bd.ro .ce.fl').length]"); ck('번호 카드 = 45칸 · 틀림 열 · 헷갈림 셋', n == [45, 10, 3], n); shot(p, '08 결과'); shot(p, '09 결과 전체', True); clean(p); c.close()
        c, p = start(R, db="T('O3').fix = {}; T('O3').lp = T('O3').lp.map(() => -1); T('O3').at = T('O3').at.map(x => Math.min(x, 4000)); T('O3').used = 4000", go='oO3'); t = txt(p, '#omR'); ck('시간 안에 다 풂 = 숫자 하나 · «끝까지» 줄 없음', '끝까지' not in t and '놓친 문항' not in t and '| 77점 | 3등급' in t and '67분 걸렸어요' in t and '틀린 10문항 다시 풀기' in t and p.locator('#omR .bar i').count() == 1, t); c.close()
        c, p = start(R); p.evaluate("() => { const f = LecMock.rpc; LecMock.rpc = function () { const g = x => { if (x && x.res) { x.res.pt = null; x.res.lpt = null; } return x; }; const r = f.apply(this, arguments); return r && r.then ? r.then(g) : g(r); }; }"); goto(p, 'oO3'); t = txt(p, '#omR'); ck('점수가 없는 과제 = 맞은 수로', re.search(r'70분 안에 \| 31 ?/ 45 \| 끝까지 맞은 수 35 / 45', t) and '등급' not in t, t); c.close()
        c, p = start(R, go='oO3', db="T('O3').used = 14400"); ck('네 시간 = 걸린 시간을 안 적음', '걸렸어요' not in txt(p, '#omR')); c.close()
        c, p = start(R, go='oO5'); t = txt(p, '#omR'); ck('확인 시험이 열림 = 단추 · 초록은 하나', '확인 시험 보기' in t and p.locator('.omw .omp').count() == 1, t); c.close()


def t_flag():
    """맞혔지만 헷갈린 문항(원장님께 드린 약속)"""
    with Run() as R:
        c, p = start(R, go='oO3'); ck('헷갈린 것이 모두 틀린 문항 = 칸을 안 그림', p.locator('#omG').count() == 0 and '헷갈린 문항' in txt(p, '.lgd'), txt(p, '.lgd')); c.close()
        c, p = start(R, db="const t = T('O3'); t.flag[13] = 1; t.flag[24] = 1; t.flag[0] = 1", go='oO3'); t = txt(p, '#omG'); ck('맞힌 것만 번호와 유형으로', t.startswith('맞혔지만 헷갈린 문항') and [x for x in (1, 14, 21, 25, 31, 36) if '%d번' % x in t.replace(' ', '').split('|')] == [1, 14, 25] and len(t.split('번')) == 4, t); ck('틀린 문항 줄은 그대로', len(rows(p)) == 10); ck('점 다섯이 넘게', p.locator('.bd.ro .ce.fl').count() == 6); shot(p, '09b 헷갈린 문항', True); x = p.evaluate(AUD); ck('판면', x['ov'] == 0 and not x['small'] and not x['lo'], x); clean(p); c.close()
        c, p = start(R, go='oO2'); tapcell(p, 18); p.click('[data-o=fl]'); tapcell(p, 45); p.click('[data-o=fl]'); p.wait_for_timeout(1500); srv(p, "const t = T('O2'), k = d.om.key.find(k => k.id === d.om.omr.find(x => x.id === o.ids.O2).key); t.pick[0] = +k.ans[18 - k.no1][0] || 1; t.last_at = iso(5)"); p.reload(); p.wait_for_selector('#omT'); p.click('[data-o=end]'); p.click('[data-o=endy]'); p.wait_for_selector('#omR'); t = txt(p, '#omG'); ck('방금 채점한 것에도 · 비운 문항은 안 셈', '18번' in t and '45번' not in t, t); ck('점수가 없는 과제 = 맞은 수가 주인공', re.search(r'(분 안에|맞은 문항) \| \d+ ?/ 28', txt(p, '#omR')) and one(p)[0] == 1 and '등급' not in txt(p, '#omR'), (txt(p, '#omR'), one(p))); clean(p); c.close()
WR = '글쓴이가 이 문장에서 할 일을 바로 말해요'


def hid(p, k):   # 보기 답이 화면에도 읽기 도구에도 없음
    return p.evaluate("(l) => { const h = document.querySelector('.omw').outerHTML.replace(/&#39;/g, \"'\").replace(/&quot;/g, '\"').replace(/&amp;/g, '&'); return l.every(t => h.indexOf(t) < 0); }", [x for x in [k.get('w')] + (k.get('kw') or []) if x])


VW = """() => { const w = document.querySelector('#omQ .wd'); if (!w) return null;   // 묻는 어휘 = 지문에서 그 말만 굵게 · 아래 판에 안 가림
  const l = [...document.querySelectorAll('.omw .od-v')], n = s => s.replace(/\\s+/g, ' ').trim().toLowerCase(), q = n(w.textContent);
  const t = n([...document.querySelectorAll('.omw .od-gv, .omw .od-p, .omw .od-b')].map(e => e.textContent).join(' '));
  const r = l[0] && l[0].getClientRects()[0], e = r && document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
  return { w: q, n: l.length, want: new RegExp('(^|[^a-z])' + q.replace(/[^a-z0-9 ]/g, '\\\\$&') + '(?![a-z])').test(t) ? 1 : 0,
    same: !!l[0] && n(l[0].textContent) === q && +getComputedStyle(l[0]).fontWeight >= 600, see: !!(e && e.closest('.od-v')) }; }"""


def walk(p, no, wrong=False, r=None, shots=None):
    """한 문항을 걸음마다 끝까지. wrong = 걸음마다 먼저 틀리게. → 걸음 이름 · 정답"""
    k = p.evaluate(CARD, no); g = geu(p, no); seen = []; ans = p.evaluate("(no) => { const r = LecMock.omr.Q.g1_2025_09[no]; return r.a; }", no); ans = ans if isinstance(ans, int) else ans[0]
    for i in range(18):
        s = txt(p, '.stp li.on'); s = '' if s == '(없음)' else s
        if s and (not seen or seen[-1] != s):
            seen.append(s)
            if shots and s in shots: shot(p, shots[s])
        if p.locator('[data-o=nx]').count(): p.click('[data-o=nx]'); p.wait_for_timeout(400); continue
        if p.locator('.od [data-s][role=button]').count():
            if wrong:
                w = [j for j in range(len(k['s'])) if j not in k['k']][:2]; js(p, '[data-s="%d"]' % w[0]); ck('%d번 틀린 문장 = 한 줄 안내' % no, len(txt(p, '#omF')) > 8 and p.locator('[data-o=nx]').count() == 0 and hid(p, k), txt(p, '#omF')); js(p, '[data-s="%d"]' % w[1]); n = 1 + len(k.get('kw') or []) if g else 1; ck('%d번 두 번 틀림 = 문장을 모두 보여 줌 · 쓰기는 없음' % no, '밑줄 친 문장이에요' in txt(p, '#omF') and all(p.locator('.od-s.k[data-i="%d"]' % j).count() == 1 for j in k['k'][:n]) and p.locator('.od-s.k').count() == n and p.locator('#omYt').count() == 0 and not hid(p, k), txt(p, '#omF'))
            elif g: js(p, '[data-s="%d"]' % k['k'][-1]); ck('%d번 근거를 찾음 = 그 문장이 남고 바로 근거 쓰기 · 보기 답은 아직 없음' % no, p.locator('#omYt').count() == 1 and p.locator('.od-s.me.k[data-i="%d"]' % k['k'][-1]).count() == 1 and p.locator('.od-s.k').count() == 1 and p.locator('[data-o=nx]').count() == 0 and hid(p, k), txt(p, '#omF'))
            else: js(p, '[data-s="%d"]' % k['k'][-1]); ck('%d번 근거를 찾음 · 밑줄 · 한 줄' % no, '맞았어요' in txt(p, '#omF') and p.locator('.od-s.k').count() >= 1 and (not k.get('w') or k['w'].replace(' ', '') in txt(p, '#omF').replace(' ', '').replace('|', '')), txt(p, '#omF'))
        elif p.locator('#omYt').count():
            p.fill('#omYt', WR); p.wait_for_timeout(370); p.click('[data-o=y1]'); p.wait_for_timeout(60); t = txt(p, '#omF'); ck('%d번 쓰고 나면 내 근거 · 보기 답 · 이 문장도 맞아요' % no, '내 근거 | ' + WR in t and '보기 답 | ' in t and k['w'] in t and all(x in t for x in k.get('kw') or []) and ('이 문장도 맞아요' in t) == (len(k.get('kw') or []) > 0 and True) and p.locator('.od-s.k').count() == len(set(k['k'][:1 + len(k.get('kw') or [])] + [k['k'][-1]])), t)
            if shots and '쓴 뒤' in shots: shot(p, shots['쓴 뒤'])
        elif p.locator('.od [data-b][role=button]').count():
            if wrong: [js(p, '[data-b=%s]' % x) for x in 'ABC' if x != k['b1']]; ck('%d번 순서 두 번 틀림 = 단락과 이어 주는 말' % no, '(' + k['b1'] + ') 단락이에요' in txt(p, '#omF') and p.locator('.od-c').count() >= 1, txt(p, '#omF'))
            else: js(p, '[data-b=%s]' % k['b1']); ck('%d번 순서 = 이어질 단락 · 동그라미' % no, '맞았어요' in txt(p, '#omF') and p.locator('.od-b.yes').count() == 1 and p.locator('.od-c').count() >= 1, txt(p, '#omF'))
        elif p.locator('.od [data-w][role=button]').count():
            free(p); a = p.evaluate("([no, wrong]) => { const c = LecMock.omr.Q.g1_2025_09[no], cw = (c.j || c).cw, l = [...document.querySelectorAll('.od [data-w]')], hit = e => { const v = e.dataset.w.split(',').map(Number); return cw.some(x => v[0] < x[1] && v[1] > x[0]); }; const pick = wrong ? l.filter(e => !hit(e)).slice(0, 2) : [l.find(hit)]; const ids = pick.map(e => e.dataset.w); ids.forEach(i => document.querySelector('[data-w=\"' + i + '\"]').click()); return ids.length; }", [no, wrong])
            ck('%d번 넣기 = 이어 주는 말에 동그라미' % no, p.locator('.od-gv .od-c').count() >= 1 and p.locator('[data-o=nx]').count() == 1, txt(p, '#omF'))
        elif p.locator('#omF [data-o^=c]').count():
            free(p); v = p.evaluate(VW); ck('%d번 묻는 어휘 = 지문에서 그 말만 굵게 · 아래 판에 안 가림' % no, v is None or v['n'] == v['want'] and (not v['n'] or v['same'] and v['see']), v)
            js(p, '#omF [data-o=%s]' % ('c1' if wrong else 'c0')); p.wait_for_timeout(370)
        elif p.locator('[data-o=r1]').count(): js(p, '[data-o=r%d]' % (r if r is not None else ans)); p.wait_for_timeout(520)
        else: break
    return seen, ans


def rec(p, no, a, e=1, v=None):   # 맞게 끝까지 했을 때 서버에 남을 것
    x = {'p': a, 'e': e, 'v': v or [1, 1, 1]}; k = p.evaluate(CARD, no)
    if e and geu(p, no): x.update(k=k['k'][-1], g=WR)
    return x
def t_fix():
    """오답 걸음: 글의 중심 · 빈칸 · 순서 · 넣기 · 요약 · 무관 (맞게 · 틀리게)"""
    with Run() as R:
        c, p = start(R, db="T('O3').fix = {}", go='oO3'); calls(p); p.click('[data-o=fix]'); p.wait_for_timeout(300); ck('첫 틀린 문항부터 · 주소 한 겹', p.url.endswith('~f') and '8번' in txt(p, '#omH') and txt(p, '.omh .rt') == '1 / 10', (p.url, txt(p, '#omH')))
        p.go_back(); p.wait_for_selector('#omR'); nm = {24: '글의 중심', 31: '빈칸', 36: '순서', 38: '넣기', 40: '요약', 35: '무관'}
        sh = {24: {'요지': '10 근거 문장', '근거 쓰기': '10b 근거 쓰기', '쓴 뒤': '10c 쓴 뒤', '어휘': '11 어휘', '다시 고르기': '12 다시 고르기'}, 36: {'이어질 단락': '14 순서'}, 38: {'이어 주는 말': '15 넣기'}, 40: {'짝 문장': '17 요약문'}, 31: {'단서': '13 빈칸'}}
        for no in (24, 31, 36, 38, 40, 35):
            js(p, '[data-o=f%d]' % no); p.wait_for_timeout(250); s, a = walk(p, no, shots=sh.get(no)); t = tr(p, 'O3')['fix'].get(str(no)); ck('%d번 %s = %s 걸음 끝까지 · 기록' % (no, nm[no], '네' if geu(p, no) else '세'), len(s) == (4 if geu(p, no) else 3) and geu(p, no) == (no in (24, 31, 40)) and t == rec(p, no, a), (s, t)); ck('%d번 정답과 해설' % no, '맞았어요' in txt(p, '#omF') and p.locator('.omo.ok').count() == 1 and '다음 문항' in txt(p, '#omF'), txt(p, '#omF')); x = p.evaluate(AUD); ck('%d번 판면' % no, x['ov'] == 0 and not x['small'] and not x['lo'], x)
            if no == 24: shot(p, '18 다시 고른 뒤', True)
            p.go_back(); p.wait_for_selector('#omR')
        ck('고친 것이 결과에', sum('고침' in x for x in rows(p)) == 6, rows(p)); clean(p); c.close()
        c, p = start(R, db="T('O3').fix = {}", go='oO3')
        for no in (24, 36, 38, 40):
            js(p, '[data-o=f%d]' % no); p.wait_for_timeout(250); a = p.evaluate("(no) => { const a = LecMock.omr.Q.g1_2025_09[no].a; return (typeof a === 'number' ? a : a[0]) % 5 + 1; }", no); s, x = walk(p, no, True, a); t = tr(p, 'O3')['fix'].get(str(no)); ck('%d번 틀리게 = 처음 누른 것만 기록 · 근거 칸은 없음' % no, len(s) == 3 and t == {'p': a, 'e': 0, 'v': [0, 0, 0]}, (s, t)); ck('%d번 정답을 알려 줌 · 고른 답 표시' % no, '정답은' in txt(p, '#omF') and p.locator('.omo.no').count() == 1 and '다시 볼 어휘' in txt(p, '#omFb'), txt(p, '#omF')); p.go_back(); p.wait_for_selector('#omR')
        ck('틀리게 고친 것 = «정답 봄»', sum('정답 봄' in x for x in rows(p)) == 4, rows(p)); js(p, '[data-o=f31]'); p.wait_for_timeout(300); walk(p, 31, r=0); t = tr(p, 'O3')['fix'].get('31'); ck('모르겠어요 = 0 으로 기록 · 정답', t and t['p'] == 0 and '정답은' in txt(p, '#omF'), (t, txt(p, '#omF'))); clean(p); c.close()


def to_y(p, no, i=0):   # 그 문항을 열고 맞는 문장(i 째)을 눌러 근거 쓰기까지
    js(p, '[data-o=f%d]' % no); p.wait_for_timeout(300); k = p.evaluate(CARD, no); js(p, '[data-s="%d"]' % k['k'][i]); p.wait_for_selector('#omYt'); p.wait_for_timeout(400); return k


def to_end(p, r=1):   # 쓴 뒤부터 다시 고르기까지
    p.click('[data-o=nx]'); p.wait_for_timeout(250)
    while p.locator('#omF [data-o^=c]').count(): js(p, '#omF [data-o=c0]'); p.wait_for_timeout(380)
    if p.locator('[data-o=nx]').count(): p.click('[data-o=nx]'); p.wait_for_timeout(250)
    js(p, '[data-o=r%d]' % r); p.wait_for_timeout(700)


def t_write():
    """근거 쓰기: 보기 답은 쓴 뒤에만 · 빈칸 · 모르겠어요 · 약한 문장 · 태그 글자 · 100자 · 자판 · 다시 열기"""
    with Run() as R:
        c, p = start(R, go='oO3'); calls(p); js(p, '[data-o=f24]'); p.wait_for_timeout(300); k = p.evaluate(CARD, 24); ck('문장을 고르기 전 = 보기 답이 어디에도 없음', hid(p, k)); y0 = p.evaluate("(i) => document.querySelector('[data-s=\"' + i + '\"]').getBoundingClientRect().top", k['k'][0]); js(p, '[data-s="%d"]' % k['k'][0]); p.wait_for_selector('#omYt'); p.wait_for_timeout(100)
        a = p.evaluate("() => { const m = document.querySelector('.od-s.me'), s = getComputedStyle(m), i = document.querySelector('#omYt'), f = document.querySelector('#omF').getBoundingClientRect(), r = m.getBoundingClientRect(); return { top: r.top, bg: s.backgroundColor, ul: s.textDecorationLine, ph: i.placeholder, max: i.maxLength, fs: parseFloat(getComputedStyle(i).fontSize), see: r.top >= 0 && r.bottom <= f.top && f.bottom <= innerHeight + 1, foc: document.activeElement === i }; }")
        ck('고른 문장 = 바탕 칠과 밑줄 · 제자리 · 쓰는 칸과 함께 보임', a['bg'] != 'rgba(0, 0, 0, 0)' and 'underline' in a['ul'] and a['see'] and (abs(a['top'] - y0) < 2 or a['top'] < y0), (a, y0)); ck('물음 · 옅은 글 · 100자 · 확대 안 되는 크기 · 자판이 저절로 안 올라옴', '이 문장을 요지로 고른 근거를 쓰세요.' in txt(p, '#omF') and a['ph'] == '무엇을 보고 알았나요?' and a['max'] == 100 and a['fs'] >= 16 and not a['foc'], a); ck('걸음 넷 · 초록 단추 하나', p.locator('.stp li').count() == 4 and txt(p, '.stp li.on') == '근거 쓰기' and p.locator('.omw .omp').count() == 1 and txt(p, '.omw .omp') == '확인'); ck('쓰기 전 = 보기 답이 화면에도 읽기 도구에도 없음', hid(p, k)); shot(p, '10b 근거 쓰기')
        p.wait_for_timeout(300); p.click('[data-o=y1]'); ck('빈칸으로 «확인» = 그대로 · 칸으로', p.locator('#omYt').count() == 1 and p.evaluate("() => document.activeElement.id") == 'omYt' and hid(p, k)); p.fill('#omYt', '   '); p.click('[data-o=y1]'); ck('띄어쓰기만 = 그대로', p.locator('#omYt').count() == 1 and hid(p, k))
        p.fill('#omYt', ''); p.keyboard.type('1 2 <b>"글"</b> & \'x\''); ck('숫자를 써도 답이 골라지지 않음', p.locator('#omYt').count() == 1 and p.input_value('#omYt').startswith('1 2 <b>')); p.evaluate("() => document.querySelector('#omYt').dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', isComposing: true, bubbles: true, cancelable: true }))"); ck('한글을 짓는 중의 Enter = 안 넘어감', p.locator('#omYt').count() == 1); p.keyboard.press('Enter'); p.wait_for_timeout(100); t = txt(p, '#omF'); ck('Enter = 확인 · 태그 글자가 글자 그대로', '내 근거 | 1 2 <b>"글"</b> & \'x\'' in t and p.locator('#omF .gx b').count() == 0, t); ck('보기 답 · 이 문장도 맞아요(앞머리와 함께)', k['w'] in t and '이 문장도 맞아요' in t and all(x in t for x in k['kw']) and ' '.join(k['s'][k['k'][1]].split()[:3]) + ' …' in t, t); ck('강한 문장 = 모두 밑줄 · 바탕은 내가 고른 것만', p.locator('.od-s.k').count() == 1 + len(k['kw']) and p.locator('.od-s.me').count() == 1); ck('아직 서버로 안 보냄(다시 고를 때 함께)', not p.evaluate("() => window.__c.some(x => x[1] && x[1].fix)")); shot(p, '10c 쓴 뒤')
        x = p.evaluate(AUD); ck('판면', x['ov'] == 0 and not x['small'] and not x['lo'], x); p.wait_for_timeout(300); to_end(p); t = tr(p, 'O3')['fix']['24']; ck('다시 고를 때 k · g 를 함께 보냄', t['k'] == k['k'][0] and t['g'] == '1 2 <b>"글"</b> & \'x\'' and t['p'] == 1, t); ck('답이 온 뒤에도 내 근거와 보기 답', '내 근거' in txt(p, '#omFb') and k['w'] in txt(p, '#omFb'), txt(p, '#omFb')); p.reload(); p.wait_for_selector('#omR'); js(p, '[data-o=f24]'); p.wait_for_timeout(300); ck('나중에 다시 열어도 같음', '1 2 <b>' in txt(p, '#omFb') and k['w'] in txt(p, '#omFb') and p.locator('.od-s.me').count() == 1 and p.locator('#omYt').count() == 0, txt(p, '#omFb')); shot(p, '10d 다시 연 문항', True); clean(p); c.close()
        c, p = start(R, go='oO3'); k = to_y(p, 31, -1); ck('약한 문장도 맞다고 함', p.locator('.od-s.me[data-i="%d"]' % k['k'][-1]).count() == 1 and len(k['k']) > 1 + len(k.get('kw') or [])); p.click('[data-o=y0]'); p.wait_for_timeout(100); t = txt(p, '#omF'); ck('모르겠어요 = 내 근거 없이 보기 답 · 으뜸 문장도 밑줄', '내 근거' not in t and '보기 답' in t and k['w'] in t and p.locator('.od-s.k[data-i="%d"]' % k['k'][0]).count() == 1 and ' '.join(k['s'][k['k'][0]].split()[:3]) in t, t); shot(p, '10e 모르겠어요'); p.wait_for_timeout(300); to_end(p, 0); t = tr(p, 'O3')['fix']['31']; ck("모르겠어요 = '' 로 남음", t['g'] == '' and t['k'] == k['k'][-1] and t['p'] == 0, t); ck('다시 열린 화면에 빈 «내 근거»가 없음', '내 근거' not in txt(p, '#omFb') and '보기 답' in txt(p, '#omFb'), txt(p, '#omFb')); clean(p); c.close()
        c, p = start(R, go='oO3'); to_y(p, 40); p.evaluate("() => { const e = document.querySelector('#omYt'); e.value = '가'.repeat(130); e.dispatchEvent(new Event('input', { bubbles: true })); }"); p.click('[data-o=y1]'); p.wait_for_timeout(400); x = p.evaluate(AUD); ck('긴 글 = 100자에서 자름 · 안 넘침', txt(p, '#omF').count('가' * 100) == 1 and '가' * 101 not in txt(p, '#omF') and x['ov'] == 0, x); clean(p); c.close()
        c, p = start(R, go='oO3'); js(p, '[data-o=f21]'); p.wait_for_timeout(300); g = tr(p, 'O3')['fix']['21']; ck('전에 쓴 근거(누른 문장 없음)도 보임', g.get('g') and '내 근거 | ' + g['g'] in txt(p, '#omFb') and '보기 답' in txt(p, '#omFb'), (g, txt(p, '#omFb'))); clean(p); c.close()
        c, p = start(R, db="const t = T('O3'), k = d.om.key.find(k => k.id === d.om.omr.find(x => x.id === o.ids.O3).key); t.pick[40] = (+k.ans[41 - k.no1][0] % 5) + 1; t.pick[41] = +k.ans[42 - k.no1][0]", go='oO3'); js(p, '[data-o=f41]'); p.wait_for_timeout(300); ck('장문 제목 = 42번의 틀린 어휘를 먼저 알림', '이 글에는 42번의 틀린 어휘가 하나 들어 있어요.' in txt(p, '#omFb'), txt(p, '#omFb')[:200]); k = p.evaluate(CARD, 41); js(p, '[data-s="%d"]' % k['k'][-1]); p.wait_for_selector('#omYt'); p.wait_for_timeout(300); a = p.evaluate(SEE); ck('긴 글에서도 고른 문장과 쓰는 칸이 함께', a['ok'], a); shot(p, '10f 장문'); clean(p); c.close()
        c, p = start(R, go='oO3', db="const f = LecMock.rpc"); p.evaluate("() => { const f = LecMock.rpc; LecMock.rpc = function (n, a) { const g = x => { if (x && x.q) for (const k in x.q) delete x.q[k].kw; return x; }; const r = f.apply(this, arguments); return r && r.then ? r.then(g) : g(r); }; }"); goto(p, 'oO1'); goto(p, 'oO3'); k = to_y(p, 24); p.fill('#omYt', '가'); p.click('[data-o=y1]'); p.wait_for_timeout(100); ck('다른 문장의 보기 답이 없는 카드 = 그 줄 없이', '이 문장도 맞아요' not in txt(p, '#omF') and k['w'] in txt(p, '#omF'), txt(p, '#omF')); clean(p); c.close()


VV = "window.__v = new EventTarget(); Object.assign(window.__v, { scale: 1, offsetTop: 0, offsetLeft: 0, width: innerWidth, height: 0 }); Object.defineProperty(window, 'visualViewport', { configurable: true, get: () => { if (!window.__v.height) window.__v.height = innerHeight; return window.__v; } }); window.__kb = (h, t) => { window.__v.height = h; window.__v.offsetTop = t || 0; window.__v.dispatchEvent(new Event('resize')); };"
SEE = "() => { const v = window.visualViewport, m = document.querySelector('.od-s.me').getBoundingClientRect(), f = document.querySelector('#omF').getBoundingClientRect(), i = document.querySelector('#omYt').getBoundingClientRect(), t = v.offsetTop, b = Math.min(innerHeight, t + v.height), room = f.top - t; return { ok: f.bottom <= b + 1 && i.bottom <= b && m.top >= t - 1 && (m.bottom <= f.top || m.height > room - 20), m: [m.top, m.bottom], f: [f.top, f.bottom], b: b }; }"


def t_kbd():
    """자판이 올라온 높이: 고른 문장과 쓰는 칸이 함께 보임(보이는 높이만 줄어드는 폰 · 화면이 통째로 줄어드는 폰)"""
    with Run() as R:
        for w, h, kb in ((390, 844, 336), (360, 640, 260), (820, 1180, 400)):
            for no, i in ((24, 0), (31, -1), (40, 0)):
                c, p = R.page(w, h, q='&omr=1&lis=1', pre=VV); R.login(p); goto(p, 'oO3'); to_y(p, no, i); p.focus('#omYt'); p.evaluate("(h) => window.__kb(h)", h - kb); p.wait_for_timeout(250); a = p.evaluate(SEE); ck('%dx%d %d번 자판 위 = 고른 문장 · 쓰는 칸 · 단추' % (w, h, no), a['ok'], a); shot(p, '10g 자판 %d %d번' % (w, no))
                p.evaluate("() => window.scrollBy(0, 60)"); p.wait_for_timeout(150); f = p.evaluate(SEE); ck('  글을 밀어도 판은 자판 위에', f['f'][1] <= f['b'] + 1, f); p.keyboard.type('쓴 글'); b = p.locator('[data-o=y1]').bounding_box(); p.mouse.click(b['x'] + b['width'] / 2, b['y'] + b['height'] / 2); p.wait_for_timeout(100); ck('  자판이 올라온 채 «확인»이 한 번에 눌림', '내 근거 | 쓴 글' in txt(p, '#omF'), txt(p, '#omF')); p.evaluate("(h) => window.__kb(h)", h); p.wait_for_timeout(150); a = p.evaluate("() => { const f = document.querySelector('#omF'); return [f.style.transform, f.parentNode.style.marginBottom, Math.round(f.getBoundingClientRect().bottom) <= innerHeight + 1]; }"); ck('  자판이 내려가면 제자리', a == ['', '', True], a); clean(p); c.close()
        c, p = start(R, go='oO3'); to_y(p, 24); p.focus('#omYt'); p.set_viewport_size({'width': 390, 'height': 480}); p.wait_for_timeout(350); a = p.evaluate(SEE); ck('화면이 통째로 줄어드는 폰 = 같음', a['ok'], a); shot(p, '10h 줄어든 화면'); p.set_viewport_size({'width': 390, 'height': 844}); p.wait_for_timeout(200); ck('  돌아옴 · 쓴 칸 그대로', p.locator('#omYt').count() == 1); clean(p); c.close()


def t_dbl():
    """빨리 두 번 누름: 둘째 누름이 같은 자리에 새로 온 것을 누르지 않음(저장되면 되돌릴 수 없음)"""
    TWO = "(s) => new Promise(ok => { const e = document.querySelector(s); e.scrollIntoView({ block: 'nearest' }); const r = e.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2, t = performance.now(); document.elementFromPoint(x, y).click(); const u = performance.now(); while (performance.now() - u < 120); const b = document.elementFromPoint(x, y); if (b) b.click(); ok([Math.round(performance.now() - t), b ? b.tagName + ' ' + b.className : '']); })"
    AT = "() => { const l = document.querySelector('.stp li.on'); return { on: l && l.textContent, no: document.querySelectorAll('.od-s.no, .od-b.no, .od .no').length, me: document.querySelectorAll('#omYt, .od-s.me').length, vl: document.querySelectorAll('.vl li').length, nx: document.querySelectorAll('[data-o=nx]').length, st: /보내는 중|이어지면/.test(document.querySelector('.omw').innerText) }; }"
    N = dict(no=0, me=0, vl=0, nx=0, st=False)
    with Run() as R:
        for h in (844, 667):
            def two(p, s):
                free(p); t = p.evaluate(TWO, s); p.wait_for_timeout(500); return t, p.evaluate(AT)
            T = '390x%d ' % h; c, p = start(R, 390, h, go='oO3'); t, a = two(p, '[data-o=fix]'); ck(T + '«다시 풀기» 두 번 = 아무 문장도 안 눌림', a == dict(N, on='요지'), (t, a)); k = p.evaluate(CARD, 24)
            [js(p, '[data-s="%d"]' % j) for j in [j for j in range(len(k['s'])) if j not in k['k']][:2]]; t, a = two(p, '[data-o=nx]'); ck(T + '두 번 틀린 뒤 «다음» 두 번 = 어휘를 안 고름', a == dict(N, on='어휘'), (t, a))
            for _ in k['v']: js(p, '#omF [data-o=c0]')
            t, a = two(p, '[data-o=nx]'); f = tr(p, 'O3')['fix'].get('24'); ck(T + '어휘 뒤 «다음» 두 번 = 답을 안 고름', a == dict(N, on='다시 고르기', vl=len(k['v'])) and not (f and f.get('p') is not None), (t, a, f)); js(p, '[data-o=r1]'); p.wait_for_selector('[data-o=nf]'); t, a = two(p, '[data-o=nf]'); ck(T + '«다음 문항» 두 번 = 아무것도 안 눌림', a == dict(N, on='틀린 곳') and '29' not in tr(p, 'O3')['fix'], (t, a)); clean(p); c.close()
            c, p = start(R, 390, h, go='oO3'); to_y(p, 24); p.fill('#omYt', '가'); p.wait_for_timeout(400); p.click('[data-o=y1]'); t, a = two(p, '[data-o=nx]'); ck(T + '쓴 뒤 «다음» 두 번 = 어휘를 안 고름', a == dict(N, on='어휘', me=1), (t, a)); clean(p); c.close()


def evk(p, m, s='.omw'):
    x = p.evaluate(EVEN, ', '.join(s + ' ' + i for i in PS)); ck(m + ' = 모든 줄이 양쪽에 붙음', x['p'] > 0 and x['ev'] == x['p'] and x['l'] > x['p'] and not x['bad'], x)


def t_even():
    """영어 지문 = 양쪽 정렬 · 폭이 바뀌어도 · 글자와 누르는 곳은 그대로 · 보기는 왼쪽"""
    with Run() as R:
        c, p = start(R, db="T('O3').fix = {}", go='oO3')
        for no in (24, 29, 31, 35, 36, 38, 40): js(p, '[data-o=f%d]' % no); p.wait_for_timeout(300); evk(p, '%d번' % no); p.go_back(); p.wait_for_selector('#omR')
        js(p, '[data-o=f24]'); p.wait_for_timeout(300)
        for w, h in ((320, 568), (844, 390), (360, 740), (390, 844)): p.set_viewport_size({'width': w, 'height': h}); p.wait_for_timeout(350); evk(p, '폭을 %d 으로 바꿈' % w)
        deep(p, 24, 'ynv'); evk(p, '다시 고르기'); x = p.evaluate("() => [1, 2, 3, 4, 5].map(i => getComputedStyle(document.querySelector('.omw [data-o=r' + i + ']')).textAlign)"); ck('보기는 왼쪽 그대로', x and all(i in ('left', 'start') for i in x), x)
        x = p.evaluate("""async () => { const EV = """ + EVEN + """, Q = LecMock.omr.Q.g1_2025_09, b = document.createElement('div'), bad = [], w8 = () => new Promise(z => requestAnimationFrame(() => requestAnimationFrame(() => setTimeout(z, 0)))); let n = 0; b.id = 'evT'; b.style.cssText = 'position:absolute;left:0;top:0;width:310px'; document.body.appendChild(b);
          for (const no of Object.keys(Q)) { const c = Object.assign({ ty: Q[no].ty }, Q[no].j || Q[no]); if (!c.s || !c.s.length) continue;
            for (const o of [{ tap: 's' }, { tap: 'w' }, { tap: 'b' }, { tap: 'm' }, { k: c.k, me: c.k && c.k[0], a: 1, p: 2, c: true }]) { if (o.tap === 'w' && !c.gv) continue; n++; b.innerHTML = LecOmrD.pass(c, o); const t = b.textContent, k = b.querySelectorAll('[role=button]').length; LecOmrD.even(b); const h = b.innerHTML, go = v => { const e = EV('#evT .od-p, #evT .od-b, #evT .od-gv, #evT .od-sum'); if (e.bad.length || e.ev !== e.p || b.textContent !== t || b.querySelectorAll('[role=button]').length !== k) bad.push([no, o.tap || '', v, e.bad.slice(0, 2), b.textContent === t]); };
              go(310); b.style.width = '262px'; await w8(); go(262); b.style.width = '310px'; await w8(); if (b.innerHTML !== h) bad.push([no, o.tap || '', '되돌린 폭에서 달라짐']); } }
          b.remove(); return [n, bad.slice(0, 6), bad.length]; }"""); ck('연습 지문 모두 · 글자와 누르는 곳 그대로 · 폭을 바꿨다 되돌려도 같음', x[0] > 60 and not x[2], x); clean(p); c.close()
        c, p = start(R, go='oO5'); chk_open(p); evk(p, '확인 시험'); c.close()
        # 안전 장치 둘: PC에서 화면을 확대하면 다시 고름 · 잰 것과 다르게 그리는 기기에서는 보통 양쪽 정렬로 돌아감
        c, p = start(R, go='oO3'); js(p, '[data-o=f24]'); p.wait_for_timeout(300); p.evaluate("() => { document.querySelector('.omw .od').style.fontSize = '18.4px'; }"); x = p.evaluate(EVEN, '.omw .od-p'); ck('(견줌) 글자 폭만 달라지면 줄이 어긋남', len(x['bad']) > 0, x)
        p.evaluate("() => { Object.defineProperty(window, 'devicePixelRatio', { value: 1.1, configurable: true }); window.dispatchEvent(new Event('resize')); }"); p.wait_for_timeout(200); evk(p, '화면을 확대함')
        x = p.evaluate("""() => { const Q = LecMock.omr.Q.g1_2025_09[24], b = document.createElement('div'), P = Range.prototype, G = P.getBoundingClientRect; b.style.cssText = 'position:absolute;left:0;top:0;width:310px'; document.body.appendChild(b); b.innerHTML = LecOmrD.pass(Object.assign({ ty: Q.ty }, Q.j || Q), { tap: 's' }); const t = b.textContent;
          P.getBoundingClientRect = function () { const q = G.call(this); return { left: q.left * .8, right: q.right * .8, width: q.width * .8 }; }; LecOmrD.even(b); P.getBoundingClientRect = G; const e = b.querySelector('.od-p'), z = [b.querySelectorAll('.ev, .od-r').length, b.textContent === t, e.scrollWidth - e.clientWidth, getComputedStyle(e).textAlign]; b.remove(); return z; }"""); ck('잰 것과 다르게 그리는 기기 = 넘치지 않고 보통 양쪽 정렬', x[0] == 0 and x[1] and x[2] <= 1 and x[3] == 'justify', x); clean(p); c.close()
        # 영어 글꼴이 넓은 폰(갤럭시)인 척: 글자 17 → 15 로 눈에 같은 크기 · 그래도 양쪽
        c, p = start(R); p.evaluate("() => { const f = CanvasRenderingContext2D.prototype.measureText; CanvasRenderingContext2D.prototype.measureText = function (t) { return /^100px/.test(this.font) ? { width: 3006 } : f.apply(this, arguments); }; }"); goto(p, 'oO3'); js(p, '[data-o=f24]'); p.wait_for_timeout(300); x = p.evaluate("() => getComputedStyle(document.querySelector('.omw .od')).fontSize"); ck('영어 글꼴이 넓은 폰 = 글자를 조금 줄임', x == '15px', x); evk(p, '영어 글꼴이 넓은 폰'); clean(p); c.close()


def t_gram():
    """어법: 틀린 곳 → 바른 꼴 → 까닭 · f 가 없는 카드"""
    with Run() as R:
        c, p = start(R, go='oO3'); js(p, '[data-o=f29]'); p.wait_for_timeout(300); ck('밑줄 다섯을 누를 수 있음 · 숫자도', p.locator('.od [data-m]').count() == 5 and p.locator('[data-o=r1]').count() == 1); shot(p, '16 어법'); js(p, '.od [data-m="4"]'); p.wait_for_timeout(500); ck('맞으면 바른 꼴로(정답 꼴은 아직 안 보임)', '바른 꼴' in txt(p, '.stp li.on') and p.locator('.od-fx').count() == 0 and p.locator('#omF [data-o^=c]').count() == 3, txt(p, '#omF')); shot(p, '16b 바른 꼴')
        p.go_back(); p.wait_for_selector('#omR'); p.reload(); p.wait_for_selector('#omR'); js(p, '[data-o=f29]'); p.wait_for_timeout(300); ck('나갔다 와도 바른 꼴 걸음부터', '바른 꼴' in txt(p, '.stp li.on')); js(p, '#omF [data-o=c0]'); p.wait_for_timeout(400); ck('까닭 걸음', '까닭' in txt(p, '.stp li.on')); js(p, '#omF [data-o=c1]'); p.wait_for_timeout(600); t = tr(p, 'O3')['fix']['29']; ck('두 걸음의 결과를 보냄', t['p'] == 4 and t['v'] == [1, 0], t); ck('끝 = 바른 꼴 · 까닭 · 해설', p.locator('.od-fx').count() == 1 and '까닭:' in txt(p, '#omF') and '다음 문항' in txt(p, '#omF'), txt(p, '#omF')); clean(p); c.close()
        c, p = start(R, go='oO3'); js(p, '[data-o=f29]'); free(p); p.keyboard.press('1'); p.wait_for_timeout(500); ck('자판으로 틀리게 = 틀린 곳을 알려 줌', '틀린 곳은 ④' in txt(p, '#omF'), txt(p, '#omF')); c.close()
        c, p = start(R); p.evaluate("() => { const f = LecMock.rpc; LecMock.rpc = function (n, a) { const g = x => { if (x && x.q && x.q['29']) delete x.q['29'].f; return x; }; const r = f.apply(this, arguments); return r && r.then ? r.then(g) : g(r); }; }"); goto(p, 'oO3'); js(p, '[data-o=f29]'); p.wait_for_timeout(300); js(p, '[data-o=r4]'); p.wait_for_timeout(600); ck('바른 꼴이 없는 카드 = 두 걸음을 건너뜀', '맞았어요' in txt(p, '#omF') and '다음 문항' in txt(p, '#omF') and p.locator('.stp').count() == 0, txt(p)); clean(p); c.close()


def t_nocard():
    """카드가 없는 문항 · 듣기 문항(다시 듣기)"""
    with Run() as R:
        c, p = start(R, db="T('O3').fix = {}; T('O3').pick[42] = 5; T('O3').lp[42] = 0; const k = d.om.key.find(k => k.id === d.om.omr.find(x => x.id === o.ids.O3).key), a = k.ans[43 - k.no1]; T('O3').pick[42] = a[0] === '5' ? 4 : 5", go='oO3')
        js(p, '[data-o=f8]'); p.wait_for_timeout(500); t = txt(p); ck('다시 고르기 전 = 해설 그림 없음', p.locator('#omLx').count() == 0); ck('듣기 = 다시 듣기 · 숫자 다섯', '다시 듣기' in t and p.locator('[data-o=r5]').count() == 1 and '시험지를 보며' not in t, t); p.wait_for_timeout(500); shot(p, '19 듣기 문항')
        if SND: p.click('[data-o=play]'); p.wait_for_function("() => document.querySelector('#omAp').getAttribute('data-on') === 'true'", timeout=6000); ck('그 문항부터 소리가 남', True); ck('멈춤 단추로 바뀜', p.get_attribute('#omAp', 'aria-label') == '듣기 멈춤'); p.click('[data-o=play]'); p.wait_for_timeout(300); ck('다시 누르면 멈춤', p.get_attribute('#omAp', 'data-on') == 'false')
        else: p.click('[data-o=play]'); p.wait_for_timeout(1500); ck('소리를 못 내는 브라우저 = 한 줄 알림', '소리를 불러오지 못했어요' in txt(p), txt(p))
        js(p, '[data-o=r3]'); p.wait_for_timeout(500); f = tr(p, 'O3')['fix']['8']; ck('기록 = 고른 답만', f['p'] == 3 and f['e'] is None and f['v'] is None, f); p.wait_for_function("() => { const e = document.querySelector('#omLx'); return !!e && !e.hidden && e.naturalWidth > 0; }"); ck('듣기 해설 그림 = 다시 고른 뒤에만', p.evaluate("() => { const e = document.querySelector('#omLx'); return !!e && !e.hidden && e.naturalWidth > 0; }")); shot(p, '19c 듣기 해설'); p.go_back(); p.wait_for_selector('#omR')
        js(p, '[data-o=f43]'); p.wait_for_timeout(300); t = txt(p); ck('카드가 없는 독해 = 지시문과 «시험지를 보며»', '시험지를 보며 다시 고르세요.' in t and p.locator('.od').count() == 0 and '처음 답' in t, t); shot(p, '19b 카드 없음'); js(p, '[data-o=r0]'); p.wait_for_timeout(500); ck('모르겠어요 = 정답', '정답은' in txt(p, '#omF')); clean(p); c.close()
        if not SND: return   # 이 PC 의 웹킷(Playwright)은 연습 소리를 못 읽음
        c, p = start(R, go='oO1'); p.click('[data-o=s1]'); p.wait_for_selector('#omAp'); p.click('[data-o=play]'); p.wait_for_function("() => document.querySelector('#omAp').getAttribute('data-on') === 'true'", timeout=6000); p.wait_for_timeout(1300); ck('푸는 중 듣기 = 번호와 시각', re.search(r'듣기 1번 \| 0:0\d / ', txt(p, '#omAt')), txt(p, '#omAt')); shot(p, '04b 푸는 중 듣기'); p.click('[data-o=b10]'); p.wait_for_timeout(200); dig(p, 2); ck('듣는 동안 답을 눌러도 소리는 그대로', p.get_attribute('#omAp', 'data-on') == 'true'); p.go_back(); p.wait_for_selector('.s1om'); clean(p); c.close()


def t_resume():
    """어느 걸음에서 나가도 이어짐"""
    with Run() as R:
        c, p = start(R, go='oO3'); js(p, '[data-o=f24]'); p.wait_for_timeout(300); k = p.evaluate(CARD, 24); w = [j for j in range(len(k['s'])) if j not in k['k']][0]; js(p, '[data-s="%d"]' % w); p.reload(); p.wait_for_selector('#omR'); ck('오답 화면에서 새로 고침 = 결과로', '~' not in p.url, p.url); js(p, '[data-o=f24]'); p.wait_for_timeout(300); ck('근거 한 번 틀린 채 이어짐', p.locator('.od-s.no').count() == 1 and len(txt(p, '#omF')) > 5, txt(p, '#omF')); js(p, '[data-s="%d"]' % k['k'][0]); ck('둘째에 맞음 = 근거 쓰기', p.locator('#omYt').count() == 1); p.type('#omYt', '쓰다가 닫은'); p.reload(); p.wait_for_selector('#omR'); js(p, '[data-o=f24]'); p.wait_for_timeout(400); ck('쓰다가 닫아도 쓴 글이 남음', p.input_value('#omYt') == '쓰다가 닫은' and p.locator('.od-s.me').count() == 1 and hid(p, k), txt(p, '#omF')); p.type('#omYt', ''); p.focus('#omYt'); p.keyboard.press('End'); p.keyboard.type(' 근거'); p.click('[data-o=y1]'); p.reload(); p.wait_for_selector('#omR'); js(p, '[data-o=f24]'); p.wait_for_timeout(400); ck('쓴 뒤에 닫아도 보기 답부터 이어짐', '내 근거 | 쓰다가 닫은 근거' in txt(p, '#omF') and k['w'] in txt(p, '#omF'), txt(p, '#omF')); p.click('[data-o=nx]'); p.wait_for_timeout(200); js(p, '#omF [data-o=c0]'); p.wait_for_timeout(400); p.click('[data-o=back]'); p.wait_for_selector('#omR'); p.click('[data-o=back]'); p.wait_for_selector('.s1om'); p.reload(); p.wait_for_selector('.s1om'); goto(p, 'oO3'); js(p, '[data-o=f24]'); p.wait_for_timeout(300); ck('어휘 둘째부터 이어짐', '어휘' in txt(p, '.stp li.on') and txt(p, '#omF .wd') == k['v'][1][0], txt(p, '#omF')); js(p, '#omF [data-o=c2]'); p.wait_for_timeout(400); js(p, '#omF [data-o=c0]'); p.wait_for_timeout(400); p.click('[data-o=nx]'); p.wait_for_timeout(300); p.reload(); p.wait_for_selector('#omR'); js(p, '[data-o=f24]'); p.wait_for_timeout(300); ck('다시 고르기부터 이어짐 · 근거와 어휘는 남아 있음', '다시 고르기' in txt(p, '.stp li.on') and p.locator('.od-s.k').count() >= 1 and p.locator('.vl li').count() == 3); js(p, '[data-o=r1]'); p.wait_for_timeout(500); t = tr(p, 'O3')['fix']['24']; ck('처음 누른 것만 기록(근거 0 · 어휘 1 0 1) · 쓴 글', t['e'] == 0 and t['v'] == [1, 0, 1] and t['g'] == '쓰다가 닫은 근거' and t['k'] == k['k'][0], t)
        free(p); p.evaluate("() => document.querySelector('[data-o=nf]').click()"); p.wait_for_timeout(300); ck('다음 문항 = 다음 남은 번호', '29번' in txt(p, '#omH'), txt(p, '#omH')); clean(p); c.close()


def t_done():
    """다 함 · 이미 고친 문항"""
    with Run() as R:
        c, p = start(R, db="T('O3').fix = Object.fromEntries([8,21,24,29,31,33,35,36,38].map(n => [n, { p: 1, e: 1, v: n === 29 ? [1, 1] : [1, 1, 1] }]))", go='oO3'); ck('하나 남음', '남은 1문항 다시 풀기' in txt(p, '#omR')); p.click('[data-o=fix]'); p.wait_for_timeout(300); walk(p, 40); ck('마지막 = «결과 보기»', '결과 보기' in txt(p, '#omF'), txt(p, '#omF')); p.click('[data-o=res]'); p.wait_for_selector('#omR'); t = txt(p, '#omR'); ck('다 함', '틀린 문항을 모두 다시 풀었어요.' in t and '확인 시험이 나와요' in t and p.locator('[data-o=fix]').count() == 0, t); shot(p, '22 다 함'); p.go_back(); p.wait_for_selector('.s1om'); goto(p, 'oall'); ck('목록에도 «다 했어요»', any('2025년 9월' in x and '다 했어요' in x for x in rows(p)), rows(p)); c.close()
        c, p = start(R, go='oO5'); js(p, '[data-o=f22]'); p.wait_for_timeout(300); t = txt(p); ck('고친 문항 = 근거 · 어휘 · 정답 · 해설이 펴진 채', p.locator('.od-s.k').count() >= 1 and p.locator('.vl li').count() == 3 and p.locator('.omo.ok').count() == 1 and '정답은' in txt(p, '#omF') and p.locator('.od [role=button]').count() == 0, t); shot(p, '23 고친 문항', True); clean(p); c.close()


def chk_open(p): p.click('[data-o=chk]'); p.wait_for_function("() => /^#c=/.test(location.hash) && document.querySelector('#omQ, .st0')"); p.wait_for_timeout(300)


def t_chk():
    """확인 시험: 이레 전 · 열림 · 채점"""
    with Run() as R:
        c, p = start(R, go='cO3'); t = txt(p); ck('이레 전 = 날짜만', re.search(r'\d+월 \d+일부터 볼 수 있어요', t) and p.locator('.od').count() == 0, t); shot(p, '24 확인 시험 전'); c.close()
        c, p = start(R, db="o.age(o.ids.O3, '" + HN + "', 7)", go='oO3'); ck('이레 뒤 = 단추가 나옴', '확인 시험 보기' in txt(p, '#omR')); c.close()
        c, p = start(R, go='oO5'); calls(p); chk_open(p); n = p.locator('.dots i').count(); ck('한 문항씩 · 점', txt(p, '.omh .rt') == '1 / %d' % n and p.locator('.od').count() == 1, n); ck('채점 전 = 정답 칸이 없음', not any(x in p.content() for x in ('od-c"', 'od-s k'))); shot(p, '25 확인 시험'); p.go_back(); p.wait_for_selector('#omR'); ck('뒤로 = 결과', p.url.split('#')[1].startswith('o=')); chk_open(p)
        for i in range(n - 1): js(p, '[data-o=o%d]' % (i % 5 + 1)); ck('%d번 고름' % (i + 1), p.locator('.omw [data-o^=o][aria-pressed=true]').count() == 1) if i == 0 else None; p.click('[data-o=cf]'); p.wait_for_timeout(330)
        ck('마지막 = 어휘', '어휘의 뜻을 고르세요.' in txt(p)); shot(p, '26 확인 시험 어휘', True); p.click('[data-o=end]'); ck('비운 것 알림', '비운 문항이' in txt(p, '#omQ')); p.click('[data-o=endn]'); m = p.locator('.vq').count()
        for i in range(m): js(p, '[data-o=w%d_1]' % i)
        p.click('[data-o=cb]'); p.wait_for_timeout(350); ck('이전 = 고른 답 그대로', p.locator('.omw [data-o^=o][aria-pressed=true]').count() == 1); p.reload(); p.wait_for_selector('#omQ'); p.wait_for_timeout(900); a = tr(p, 'O5', 'chk'); ck('새로 고침 · 서버에 남음', a['pick'] == [i % 5 + 1 for i in range(n - 1)] and a['vp'] == [1] * m, (a['pick'], a['vp']))
        for i in range(n): 
            if p.locator('[data-o=end]').count(): break
            p.click('[data-o=cf]'); p.wait_for_timeout(330)
        p.click('[data-o=end]'); free(p); p.evaluate("() => { const b = document.querySelector('[data-o=endy]'); b.click(); b.click(); }"); p.wait_for_selector('#omR'); t = txt(p, '#omR'); ck('맞은 수 · 어휘', re.search(r'맞은 문항 \| \d ?/ %d' % (n - 1), t) and '어휘 ' in t and one(p)[0] == 1 and one(p)[2] == 1, (t, one(p))); ck('문항마다 한 줄', len(rows(p)) == n - 1, rows(p)); shot(p, '27 확인 시험 결과'); js(p, '[data-o=x0]'); ck('펴면 정답 · 근거 · 해설', '정답 ' in txt(p, '#omX0') and p.locator('#omX0 .od').count() == 1 and p.locator('#omX0 .omo.ok').count() == 1, txt(p, '#omX0')); shot(p, '28 확인 시험 해설', True)
        for i in range(1, n - 1): js(p, '[data-o=x%d]' % i)
        x = p.evaluate(AUD); ck('모두 편 판면', x['ov'] == 0 and not x['small'] and not x['lo'], x); ck('화살표 없는 넣기 · 순서까지 그려짐', p.locator('.exb .od').count() == n - 1); l = p.evaluate("() => { const o = LecMock.omr, d = LecMock.db(), k = d.om.chk[o.ids.O5 + '|" + HN + "']; return k.it.map(x => { const c = o.Q[x.rk] && o.Q[x.rk][x.no], j = c && (c.j || c); return c && LecOmrD.geu(c.ty, j) ? [j.w].concat(j.kw || []) : []; }); }"); ck('해설 = 강한 문장마다 보기 답', any(l) and all(all(t in txt(p, '#omX%d' % i) for t in v) for i, v in enumerate(l)), l); clean(p)
        p.click('[data-o=back]'); p.wait_for_selector('.s1om'); ck('새로 고친 뒤의 «뒤로» = 첫 화면', '#c' not in p.url); goto(p, 'oO5'); p.wait_for_selector('#omR'); ck('결과에 확인 시험 점수', re.search(r'확인 시험 \d / %d' % (n - 1), txt(p, '#omR')), txt(p, '#omR')); p.go_back(); p.wait_for_selector('.s1om'); p.wait_for_timeout(300); ck('첫 화면 칸 = 다음으로 급한 것', txt(p, '.s1og') == '이어서', txt(p, '.omtl')); c.close()


def t_paper():
    """종이로 풀었어요"""
    with Run() as R:
        c, p = start(R, go='oO5'); chk_open(p); n = p.locator('.dots i').count() - 1; p.click('[data-o=pa]'); p.wait_for_selector('.omb'); ck('지문이 접히고 번호판만', p.locator('.od').count() == 0 and p.locator('.omb .ce').count() == n and p.locator('#omT').count() == 0, n); shot(p, '29 종이로 풂')
        for i in range(n): p.keyboard.press(str(i % 5 + 1))
        p.reload(); p.wait_for_selector('#omQ'); p.wait_for_timeout(900); a = tr(p, 'O5', 'chk'); ck('답이 남음', a['pick'] == [i % 5 + 1 for i in range(n)], a['pick']); ck('남은 어휘 쪽이 열림', '어휘의 뜻' in txt(p), txt(p)); p.click('[data-o=cb]'); p.wait_for_selector('.omb'); ck('이전 = 번호판', True); p.click('[data-o=np]'); p.wait_for_selector('.od'); ck('지문 보기 = 되돌아감', True); p.click('[data-o=pa]') if p.locator('[data-o=pa]').count() else None; clean(p); c.close()


def t_addr():
    """뒤로 가기 · 앞으로 · 모르는 과제 · 목록에서 오간 기록 · 알림 표식"""
    with Run() as R:
        c, p = start(R); p.click('.s1om'); p.wait_for_selector('.omw .orw'); p.click('.omw .orw:has-text("오답")'); p.wait_for_selector('#omR'); js(p, '[data-o=f24]'); p.wait_for_timeout(200); p.go_back(); p.wait_for_selector('#omR'); ck('기기 뒤로: 오답 → 결과', p.url.split('#')[1].startswith('o=0a')); p.go_forward(); p.wait_for_timeout(500); ck('앞으로 = 결과 그대로', p.locator('#omR').count() == 1 and '~' not in p.url, p.url); p.go_back(); p.wait_for_timeout(700)
        if p.locator('#omR').count(): p.go_back(); p.wait_for_timeout(600)
        ck('결과 → 목록', p.url.endswith('#o=all') and len(rows(p)) == 6, p.url); p.go_back(); p.wait_for_selector('.s1om'); ck('목록 → 첫 화면', '#o' not in p.url, p.url)
        p.click('.s1om'); p.wait_for_selector('.omw .orw'); p.click('.omw .orw:has-text("오답")'); p.wait_for_selector('#omR'); p.click('[data-o=back]'); p.wait_for_selector('.omw .orw:has-text("이어 풀기")'); ck('화면의 «뒤로» = 목록', p.url.endswith('#o=all')); p.click('[data-o=back]'); p.wait_for_selector('.s1om'); ck('화면의 «뒤로» = 첫 화면', '#o' not in p.url)
        p.evaluate("() => { location.hash = '#o=0a11d000-0200-4000-8000-0000000000ff'; }"); p.wait_for_selector('.omw .omc'); ck('모르는 과제 = 한 줄 알림', '볼 수 없는 과제' in txt(p), txt(p)); p.click('.omw .omp'); p.wait_for_selector('.s1om'); ck('뒤로 = 첫 화면', True); clean(p); c.close()
        c, p = start(R); u = p.evaluate("() => LecMock.omr.ids.O1"); p.goto(R.url + p._q + '#o=' + u); p.reload(); p.wait_for_selector('.st0'); ck('주소로 바로 열기', '1~45번' in txt(p)); p.click('[data-o=back]'); p.wait_for_selector('.s1om'); ck('뒤로 = 첫 화면', True)
        p.goto(R.url + p._q + '#o=all'); p.reload(); p.wait_for_selector('.omw .orw'); ck('목록 주소로 바로 열기', len(rows(p)) == 6); p.goto(R.url + p._q + '#v=00000000-000b-' + u[14:]); p.reload(); p.wait_for_selector('.st0', timeout=9000); ck('알림의 표식 = 그 과제', p.url.endswith(u), p.url); clean(p); c.close()


def t_alert():
    """앱이 열려 있을 때 온 알림을 누름(표식 = 서버 lec__more_mk 와 같은 꼴: 00000000-000b- + 과제 id 의 뒤 22자)"""
    MSG = "(ids) => navigator.serviceWorker.dispatchEvent(new MessageEvent('message', { data: { type: 'lec-open', ids: ids.map(i => LecMock.omr.ids[i] ? '00000000-000b-' + LecMock.omr.ids[i].slice(14) : i) } }))"
    H = lambda p: p.evaluate("() => { const o = LecMock.omr.ids, h = location.hash; return Object.keys(o).reduce((a, k) => a.replace(o[k], k), h); }")
    home = lambda p: p.locator('.s1om').count() == 1 and p.locator('.omw').count() == 0
    with Run() as R:
        c, p = start(R); p.evaluate(MSG, ['O1']); p.wait_for_selector('.st0'); ck('새 과제 하나 = 그 과제', H(p) == '#o=O1' and '2026년 10월' in txt(p), H(p)); p.go_back(); p.wait_for_selector('.s1om'); ck('뒤로 = 첫 화면', home(p), H(p))
        p.evaluate(MSG, ['O1', 'O2']); p.wait_for_timeout(1000); ck('여럿 = 첫 화면(목록)', home(p) and H(p) == '', H(p)); p.evaluate(MSG, ['O1', '00000000-0007-4000-8000-000000000001']); p.wait_for_timeout(900); ck('듣기와 함께 = 첫 화면', home(p) and p.locator('.lisw').count() == 0, H(p))
        goto(p, 'oO2'); dig(p, 4); p.evaluate("() => { document.querySelector('#omB').dataset.k = 1; }"); n = p.evaluate('history.length'); p.evaluate(MSG, ['O2']); p.wait_for_timeout(1000); ck('그 과제를 풀던 중 = 그대로(다시 그리지 않음 · 기록 안 늘림)', p.get_attribute('#omB', 'data-k') == '1' and H(p) == '#o=O2' and cell(p, 25)['t'] == '4' and cur(p) == 26 and p.evaluate('history.length') == n, (H(p), cur(p)))
        p.evaluate(MSG, ['O1']); p.wait_for_selector('.st0'); p.wait_for_timeout(500); ck('다른 과제를 풀던 중 = 새 과제로 · 누른 답은 저장됨', H(p) == '#o=O1' and tr(p, 'O2')['pick'][7] == 4, (H(p), tr(p, 'O2')['pick'][:9])); goto(p, 'oO2'); p.evaluate(MSG, ['O1', 'O3']); p.wait_for_selector('.s1om'); p.wait_for_timeout(500); ck('풀던 중에 여럿 = 첫 화면', home(p), H(p))
        goto(p, 'oO3'); js(p, '[data-o=f24]'); p.wait_for_timeout(250); p.evaluate(MSG, ['O3']); p.wait_for_timeout(800); ck('그 과제의 오답을 풀던 중 = 그대로', H(p) == '#o=O3~f' and '24번' in txt(p, '#omH'), H(p)); clean(p); c.close()
        c, p = start(R, db="d.om._x = d.om.omr.filter(x => x.id === o.ids.O1); d.om.omr = d.om.omr.filter(x => x.id !== o.ids.O1)"); p.evaluate("() => { const d = LecMock.db(); d.om.omr = d.om.omr.concat(d.om._x); delete d.om._x; LecMock.save(d); }"); p.evaluate(MSG, ['O1']); p.wait_for_selector('.st0'); ck('방금 올라온 과제 = 다시 받고 엶', H(p) == '#o=O1', H(p)); p.go_back(); p.wait_for_selector('.s1om')
        p.evaluate(MSG, ['00000000-000b-4000-8000-0000000000ff']); p.wait_for_timeout(1200); ck('없는 과제의 알림 = 첫 화면', home(p), H(p)); clean(p); c.close()


def t_old():
    """옛 서버(함수 없음)"""
    with Run() as R:
        for q in ('', '&omr=0', '&lis=1'):
            c, p = R.page(390, 844, q=q); R.login(p); ck('옛 서버' + q + ' = 줄 없음', p.locator('.s1om').count() == 0 and 'OMR' not in txt(p, '#app')); h = p.evaluate("() => document.querySelector('#setGrp').outerHTML.length")
            for a in ('#o=0a11d000-0200-4000-8000-000000000001', '#c=0a11d000-0200-4000-8000-000000000001', '#o=all', '#o=' , '#c=all'):
                p.evaluate("(a) => { location.hash = a; }", a); p.wait_for_function("() => !document.querySelector('.omw') && !/#[oc]/.test(location.href)"); p.wait_for_selector('#setGrp'); ck('주소 ' + a[:8] + ' = 첫 화면으로', p.locator('.omw').count() == 0 and not re.search('#[oc]', p.url), p.url)
            ck('학습 세트는 그대로', p.evaluate("() => document.querySelector('#setGrp').outerHTML.length") == h); ck('화면 오류 없음', not p._er, p._er); c.close()


def t_cel():
    """물고기 장면: 꺼짐(처음 값) · 켜면 모두 맞혔을 때와 다시 모두 맞혔을 때만"""
    html = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'class.html'), encoding='utf-8').read()
    ck('처음 값 = 꺼짐', html.count('var OMR_CEL = false;') == 1)
    pick = "const t = T('O2'), k = d.om.key.find(k => k.id === d.om.omr.find(x => x.id === o.ids.O2).key), n = d.om.omr.find(x => x.id === o.ids.O2).nos; t.pick = n.map(x => +k.ans[x - k.no1][0] || 1)"
    with Run() as R:
        for on in (False, True):
            c, p = R.page(390, 844, q='&omr=1&lis=1')
            if on: c.route('**/class.html*', lambda r: r.fulfill(status=200, content_type='text/html; charset=utf-8', body=html.replace('var OMR_CEL = false;', 'var OMR_CEL = true;')))
            R.login(p); p.evaluate("() => { const o = LecMock.omr, d = LecMock.db(), T = i => d.om.tr[o.ids[i] + '|" + HN + "']; " + pick + "; T('O3').fix = Object.fromEntries([8,21,24,29,31,33,35,36,38].map(n => [n, { p: +d.om.key.find(k => k.id === d.om.omr.find(x => x.id === o.ids.O3).key).ans[n - 1][0], e: 1, v: n === 29 ? [1, 1] : [1, 1, 1] }])); LecMock.save(d); }"); p.reload(); p.wait_for_selector('.s1om'); p.wait_for_timeout(900)
            goto(p, 'oO2'); p.wait_for_timeout(600); p.click('[data-o=end]'); p.click('[data-o=endy]'); p.wait_for_selector('#omR'); ck('모두 맞음', '모두 맞았어요' in txt(p, '#omR'), txt(p, '#omR')); ck('장면 ' + ('있음' if on else '없음'), p.locator('.omw .cel-lis').count() == (1 if on else 0)); shot(p, '30 장면 켬' if on else '30 모두 맞음'); p.wait_for_timeout(2600)
            if on: shot(p, '30b 장면 끝'); x = p.evaluate(AUD); ck('장면과 함께 판면', x['ov'] == 0 and not x['lo'], x); ck('제목 · 점수 글자와 뒤로 단추를 안 가림', p.evaluate("() => { const a = document.querySelector('.cel-lis .celf img').getBoundingClientRect(); return [...document.querySelectorAll('#omH, .rv, .omh .backb')].length == 3 && [...document.querySelectorAll('#omH, .rv, .omh .backb')].every(e => { const b = e.getBoundingClientRect(); return b.top >= a.bottom - 2 || b.bottom <= a.top + 2 || b.left >= a.right || b.right <= a.left; }); }"))
            p.go_back(); p.wait_for_selector('.s1om'); goto(p, 'oO3'); js(p, '[data-o=f40]'); p.wait_for_timeout(300); walk(p, 40); p.click('[data-o=res]'); p.wait_for_selector('#omR'); ck('하루 한 번 = 둘째 과제에는 없음', p.locator('.omw .cel-lis').count() == 0); clean(p); c.close()
        # 다시 모두 맞힘
        c, p = R.page(390, 844, q='&omr=1&lis=1'); c.route('**/class.html*', lambda r: r.fulfill(status=200, content_type='text/html; charset=utf-8', body=html.replace('var OMR_CEL = false;', 'var OMR_CEL = true;'))); R.login(p)
        p.evaluate("() => { const o = LecMock.omr, d = LecMock.db(), T = i => d.om.tr[o.ids[i] + '|" + HN + "']; T('O3').fix = Object.fromEntries([8,21,24,29,31,33,35,36,38].map(n => [n, { p: +d.om.key.find(k => k.id === d.om.omr.find(x => x.id === o.ids.O3).key).ans[n - 1][0], e: 1, v: n === 29 ? [1, 1] : [1, 1, 1] }])); LecMock.save(d); }"); p.reload(); p.wait_for_selector('.s1om'); p.wait_for_timeout(900); goto(p, 'oO3'); p.wait_for_timeout(500); js(p, '[data-o=f40]'); p.wait_for_timeout(300); walk(p, 40); p.click('[data-o=res]'); p.wait_for_selector('#omR'); ck('다시 풀어 모두 맞힘 = 장면', p.locator('.omw .cel-lis').count() == 1); p.wait_for_timeout(2500); shot(p, '30c 다시 모두 맞힘'); clean(p); c.close()


STATES = [('시작 전', 'oO1', None), ('푸는 중', 'oO2', None), ('멈춤', 'oO2', '#omP'), ('비운 문항', 'oO2', '[data-o=end]'), ('결과', 'oO3', None), ('근거', 'oO3', '[data-o=f24]'), ('빈칸', 'oO3', '[data-o=f31]'), ('순서', 'oO3', '[data-o=f36]'), ('넣기', 'oO3', '[data-o=f38]'), ('어법', 'oO3', '[data-o=f29]'), ('무관', 'oO3', '[data-o=f35]'),
          ('요약', 'oO3', '[data-o=f40]'), ('고친 문항', 'oO3', '[data-o=f21]'), ('듣기 문항', 'oO3', '[data-o=f8]'), ('근거 쓰기', 'oO3', '[data-o=f24]', 'k0'), ('쓴 뒤', 'oO3', '[data-o=f24]', 'k0y'), ('두 번 틀림', 'oO3', '[data-o=f24]', 'xx'), ('어휘', 'oO3', '[data-o=f24]', 'k0yn'), ('다시 고르기', 'oO3', '[data-o=f24]', 'k0ynv'), ('다 함', 'oO4', None), ('확인 시험 전', 'cO3', None), ('확인 시험', 'cO5', None), ('목록', 'oall', None)]


def deep(p, no, m):   # 근거 쓰기 뒤의 걸음까지
    k = p.evaluate(CARD, no)
    if m == 'xx': [js(p, '[data-s="%d"]' % j) for j in [j for j in range(len(k['s'])) if j not in k['k']][:2]]
    else:
        js(p, '[data-s="%d"]' % k['k'][0]); p.wait_for_timeout(400)
        if 'y' in m: p.fill('#omYt', WR); p.click('[data-o=y1]'); p.wait_for_timeout(400)
        if 'n' in m: p.click('[data-o=nx]'); p.wait_for_timeout(300)
        if 'v' in m: [(js(p, '#omF [data-o=c0]'), p.wait_for_timeout(380)) for _ in k['v']]; p.click('[data-o=nx]')
    p.wait_for_timeout(250)


def states(R, w, h, dark=False, tag='', want=None, few=False):
    c, p = start(R, w, h, dark=dark, db="T('O3').flag[13] = 1"); x = p.evaluate(AUD); ck('%d%s 첫 화면 칸' % (w, tag), x['ov'] == 0 and not x['small'] and not x['lo'], x)
    if want is not None: p.locator('.s1om').scroll_into_view_if_needed(); shot(p, want + ' 첫 화면')
    for n, g, k, *m in STATES:
        if few and n not in ('푸는 중', '결과', '근거', '근거 쓰기', '쓴 뒤', '확인 시험'): continue
        p.evaluate("() => { if (location.hash) location.hash = ''; }"); p.wait_for_selector('.s1om'); p.wait_for_timeout(150); p.evaluate("() => Object.keys(localStorage).filter(k => /omr0/.test(k)).forEach(k => localStorage.removeItem(k))"); goto(p, g)
        if k: js(p, k); p.wait_for_timeout(250)
        if m: deep(p, 24, m[0])
        x = p.evaluate(AUD); ck('%d%s %s' % (w, tag, n), x['ov'] == 0 and not x['small'] and not x['lo'], x)
        if n == '푸는 중': ck('%d%s 번호가 한 줄' % (w, tag), p.evaluate("() => [...document.querySelectorAll('.omb .ce .n')].every(e => e.getClientRects().length === 1 && e.getBoundingClientRect().height < 24)"))
        if want is not None: shot(p, want + ' ' + n)
    clean(p, '%d%s' % (w, tag)); c.close()


def t_look():
    with Run() as R: states(R, 390, 844, want='밝게')
def t_dark():
    with Run() as R: states(R, 390, 844, True, ' 어둡게', want='어둡게')
def t_wide():
    with Run() as R:
        for w, h in ((320, 568), (360, 740), (375, 667), (390, 664), (430, 932), (768, 1024), (820, 1180), (844, 390), (1280, 800)): states(R, w, h, want=str(w) + 'x' + str(h) if (w, h) in ((320, 568), (360, 740), (390, 664), (768, 1024), (820, 1180), (844, 390), (1280, 800)) else None, few=w not in (320, 360, 820, 1280))
        for w, h in ((360, 780), (375, 812), (393, 852), (430, 932)):
            c, p = start(R, w, h, go='oO1'); p.click('[data-o=s1]'); p.wait_for_selector('#omT'); a = p.evaluate("() => { const b = document.querySelector('#omB'); return b.scrollHeight - b.clientHeight; }"); ck('%dx%d 45문항이 한 화면' % (w, h), a <= 0, a); shot(p, '%dx%d 45문항' % (w, h)); c.close()
        c, p = start(R, 390, 844, go='oO2'); p.emulate_media(reduced_motion='reduce'); p.wait_for_timeout(250); x = p.evaluate("() => getComputedStyle(document.querySelector('#omU')).transitionDuration"); ck('움직임 줄이기 = 막대가 미끄러지지 않음', x == '0s', x); c.close()


def t_webkit():
    """웹킷(아이폰 사파리와 같은 엔진)"""
    with Run() as R:
        R.br.close(); R.br = R.pw.webkit.launch(); states(R, 390, 844, tag=' 웹킷', want='웹킷')
        c, p = start(R, go='oO1'); p.click('[data-o=s1]'); p.wait_for_selector('#omT'); a = p.evaluate("() => { const b = document.querySelector('#omB'); return b.scrollHeight - b.clientHeight; }"); ck('웹킷 = 한 화면', a <= 0, a); [dig(p, v) for v in (3, 1, 4)]; p.wait_for_timeout(1700); ck('웹킷 = 누르기 · 저장', tr(p)['pick'][:3] == [3, 1, 4], tr(p)['pick'][:4]); p.go_back(); p.wait_for_selector('.s1om'); goto(p, 'oO3'); js(p, '[data-o=f24]'); p.wait_for_timeout(300); s, a = walk(p, 24); ck('웹킷 = 오답 한 문항(근거 쓰기까지)', tr(p, 'O3')['fix'].get('24') == rec(p, 24, a), tr(p, 'O3')['fix'].get('24')); clean(p, '웹킷'); c.close()


ALL = {'첫줄': t_first, '칸': t_tile, '헷갈림': t_flag, '쓰기': t_write, '자판': t_kbd, '두번': t_dbl, '양쪽': t_even, '시작': t_start, '풀기': t_go, '시계': t_clock, '닫았다': t_reopen, '끊김': t_off, '채점': t_grade, '엇갈림': t_cross, '결과': t_res, '오답': t_fix, '어법': t_gram, '카드없음': t_nocard, '이어서': t_resume, '다함': t_done, '확인': t_chk, '종이': t_paper, '주소': t_addr, '알림': t_alert, '옛서버': t_old, '장면': t_cel, '꼴': t_look, '꼴어둠': t_dark, '폭': t_wide, '웹킷': t_webkit}

if __name__ == '__main__':
    want = [a for a in sys.argv[1:] if a in ALL]
    if len(want) == 1:
        ALL[want[0]](); print('끝:', '맞음 %d · 틀림 %d' % tuple(OK)); sys.exit(1 if OK[1] else 0)
    fail = []; tot = [0, 0]
    for n in (want or list(ALL)):   # 하나씩 따로 켜서 돌림(서로 물들지 않게)
        r = subprocess.run([sys.executable, '-X', 'utf8', os.path.abspath(__file__), n], capture_output=True, text=True, encoding='utf-8', errors='replace')
        o = (r.stdout or '').split('\n'); no = [x for x in o if x.startswith('✕')]; y = sum(x.startswith('○') for x in o); tot[0] += y; tot[1] += len(no)
        print(('○ ' if not no and r.returncode == 0 else '✕ ') + n, '· 맞음 %d' % y, '' if no or not r.returncode else (r.stderr or '')[-500:]); [print('   ', x[:400]) for x in no]; sys.stdout.flush()
        if no or r.returncode: fail.append(n)
    print('끝:', '모두 맞음' if not fail else fail, '맞음 %d · 틀림 %d' % tuple(tot)); sys.exit(1 if fail else 0)
