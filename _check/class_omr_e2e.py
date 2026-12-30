# -*- coding: utf-8 -*-
"""히즈클래스 «OMR 채점» 학생 화면(OM1) 시험 · 연습 서버(?demo=1&t=1&omr=1&lis=1 · class-mock-omr.js)
python _check/class_omr_e2e.py            (전부 · 갈래마다 따로 켬)
python _check/class_omr_e2e.py 풀기 오답   (이름이 든 것만)
- 이름: 첫줄 · 칸 · 시작 · 풀기 · 시계 · 닫았다 · 끊김 · 채점 · 엇갈림 · 결과 · 헷갈림 · 오답 · 걸음 · 어휘누르기 · 막힌곳 · 막힌곳둘 · 칠한문장 · 쓰기 · 쓰기둘 · 자판 · 두번 · 양쪽 · 늦은답 · 늦은답둘 · 옛다시풀기 · 어법 · 카드없음 · 이어서 · 다함 · 확인 · 종이 · 주소 · 알림 · 옛서버 · 장면 · 금색 · 꼴 · 꼴어둠 · 폭 · 웹킷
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
        c, p = start(R, go='oO3'); openf(p, 31); walk(p, 31, 'x', False, stop='y', say=False); off(p, True); p.fill('#omYt', '끊긴 채 쓴 근거'); p.click('[data-o=y1]'); p.wait_for_function("() => /연결이 끊겼어요/.test(document.querySelector('#omF').innerText)"); ck('다시 고르다 끊김 = 정답은 안 보임', not leak(p, 31) and '다음 문항' in txt(p, '#omF'), (leak(p, 31), txt(p, '#omF')))
        p.click('[data-o=nf]'); p.wait_for_timeout(300); ck('다음 문항으로 갈 수 있음', '33번' in txt(p, '#omH')); p.go_back(); p.wait_for_selector('#omR'); ck('결과에 «보내는 중» · 남은 수에서 뺌', any('31번' in x and '보내는 중' in x for x in rows(p)) and '남은 7문항' in txt(p, '#omR'), rows(p)); off(p, False); p.reload(); p.wait_for_selector('#omR'); p.wait_for_timeout(1300); a = fixed(p, 31); ck('이어지면 저절로 감(걸음의 결과와 쓴 글까지)', a and a['e'] == 0 and a['w'] == [0, 0] and a['m'] == 0 and a['g'] == '끊긴 채 쓴 근거' and not a.get('n'), a); ck('결과가 바뀜', any('31번' in x and '보내는 중' not in x and '남음' not in x for x in rows(p)), rows(p)); clean(p); c.close()


def t_grade():
    """채점하기: 비운 문항 알림 · 한 번 · 두 번 누름 · 다른 기기에서 채점"""
    with Run() as R:
        c, p = start(R, go='oO2'); calls(p); ck('다 안 골랐으면 상아 단추', 'oms' in p.get_attribute('#omEn', 'class')); p.click('[data-o=end]'); ck('비운 문항 알림', '비운 문항이 21개 있어요.' in txt(p, '#omQ') and '더 풀기' in txt(p, '#omQ'), txt(p, '#omQ')); shot(p, '07 비운 문항'); p.click('[data-o=endn]'); ck('더 풀기 = 숫자판으로', p.locator('[data-o=d1]').count() == 1 and not tr(p, 'O2')['graded_at'])
        for n in range(25, 46): tapcell(p, n); p.evaluate("() => document.querySelector('[data-o=d%d]').click()" % (n % 5 + 1))
        ck('모두 고르면 초록', 'omp' in p.get_attribute('#omEn', 'class')); p.click('[data-o=end]'); ck('다 골라도 한 번 물음(되돌릴 수 없음)', '채점할까요?' in txt(p, '#omQ') and '답을 바꿀 수 없어요' in txt(p, '#omQ')); p.keyboard.press('Escape'); ck('Esc = 닫힘', p.locator('[data-o=d1]').count() == 1); free(p); p.click('[data-o=end]'); free(p)
        p.evaluate("() => { const b = document.querySelector('[data-o=endy]'); b.click(); b.click(); }"); p.wait_for_selector('#omR'); n = p.evaluate("() => window.__c.filter(x => x[1] && x[1].end).length"); ck('두 번 눌러도 채점은 한 번', n == 1, n); a = tr(p, 'O2'); ck('마지막에 누른 답까지 채점', a['graded_at'] and 0 not in a['pick'], a['pick']); ck('일부만 푸는 과제 = 점수와 등급 없음', '등급' not in txt(p, '#omR'), txt(p, '#omR')); clean(p)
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
        c, p = start(R, go='oO3'); openf(p, 24); pick(p, 24, 2); spot(p, 24, 'k', 2, False); s = step(p); srv(p, "const k = d.om.key.find(k => k.id === d.om.omr.find(x => x.id === o.ids.O3).key); k.ans[24 - k.no1] = '*'"); js(p, '[data-o=v0_0]'); js(p, '[data-o=v1_0]'); js(p, '[data-o=t0]'); p.wait_for_selector('#omR', timeout=6000); ck('걸음을 보내는 사이에 맞은 것이 됨 = 다시 불러와 결과로', s == 'v' and not any(x.startswith('24번') for x in rows(p)) and '보내는 중' not in txt(p), (s, rows(p))); clean(p); c.close()
        # 그사이 선생님이 과제를 닫음(숨김): 다시 고르기에서도, 걸음에서도 까닭을 말함
        for w in ('fix', 'stp'):
            c, p = start(R, go='oO3'); openf(p, 24); pick(p, 24, 2); HID = "d.om.omr.find(x => x.id === o.ids.O3).hidden = true"
            if w == 'fix': srv(p, HID); spot(p, 24, 'k', 2, False)
            else: spot(p, 24, 'k', 2, False); step(p); srv(p, HID); js(p, '[data-o=v0_0]'); js(p, '[data-o=v1_0]'); p.wait_for_timeout(500); js(p, '[data-o=t0]') if p.evaluate(STEP) == 't' else None
            p.wait_for_timeout(700); t = txt(p, '#omF'); ck('닫힌 과제(%s) = «지금은 닫힌 과제예요.» · 정답은 안 보임' % w, '지금은 닫힌 과제예요.' in t and '보내는 중' not in t and not leak(p, 24), t); ck('  뒤로 갈 수 있음', (p.click('[data-o=back]'), p.wait_for_timeout(600), p.locator('#omF').count())[-1] == 0, txt(p)[:120]); clean(p); c.close()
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


# ---------------------------------------------------------------- 다시 풀기(12-30 새 차례)
# r 답 다시 고르기(지문의 어휘를 누르면 뜻) → k 문장 · b 순서의 이어 주는 말 · w 넣기의 이어 주는 말 → 서버가 «이어서»(nx)면 v 어휘 둘 → t 문장 뜻 → y 근거 한 줄 → end
# 어법은 r → f 바른 꼴 → p 까닭 → end · q = 보내는 중이거나 끊김
STEP = """() => { const h = s => !!document.querySelector('.omw ' + s), c = document.querySelector('.stp li.on');
  return !document.querySelector('#omFb') ? '' : h('[data-o=re]') ? 'q' : h('#omYt') ? 'y' : h('[data-o=v0_0]') ? 'v' : h('[data-o=t0]') ? 't' : h('#omF [data-o=c0]') ? (c && c.textContent === '까닭' ? 'p' : 'f') : h('[data-o=r0]') ? 'r'
    : h('.od [data-s][role=button]') ? 'k' : h('.od [data-w][role=button]') ? (h('.od-gv [data-w]') ? 'w' : 'b') : h('[data-o=nf], .omw [data-o=res]') ? 'end' : 'q'; }"""
# 아직 물을 것이 남은 문항의 화면에 정답 · 맞았는지 · 해설 · 보기 답 · 보기 이름이 (읽기 도구가 읽는 글까지) 새는 것 · 처음 낸 답의 표시(«처음 고른 답»)는 괜찮음
LEAK = """(no) => { const x = LecMock.omr.Q.g1_2025_09[no] || {}, j = x.j || {}, w = document.querySelector('.omw'), out = [], n = s => String(s).replace(/&#39;/g, "'").replace(/&quot;/g, '"').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&').replace(/\\s+/g, ' '), h = n(w.outerHTML);
  [j.e, j.w].concat(j.kw || [], j.f ? [j.f.p] : []).forEach(t => { if (t && h.indexOf(n(t)) >= 0) out.push('글: ' + t.slice(0, 16)); });
  ['정답', '맞았어요', '틀렸', '틀린 곳은', '막힌 곳', '해설', '보기 답', '내 근거'].forEach(t => { if (h.indexOf(t) >= 0) out.push(t); });
  ['.omo.ok', '.omo.no', '.od-bl.on', '.od-in', '.od-fx', '.od-c', '.od-m.on', '.od-m.no', '.od-s.x', '.od-b.yes', '.vl', '.wy', '#omLx'].forEach(s => { if (w.querySelector(s)) out.push(s); });
  return out; }"""


def ans(p, no): return p.evaluate("(no) => { const k = LecMock.omr.keys.find(k => k.rk === 'g1_2025_09'); return k.ans[no - k.no1].split(',').map(Number); }", no)
def step(p):   # 보내는 동안을 지나 지금 걸음(끊겼으면 'q')
    try: p.wait_for_function("(f) => { const s = eval(f)(); return s !== 'q' || document.querySelector('.omw [data-o=re]'); }", arg=STEP, timeout=6000)
    except Exception: pass
    return p.evaluate(STEP)
def leak(p, no): return p.evaluate(LEAK, no)
def net(p):   # 서버가 보낸 답을 적어 둠
    p.evaluate("() => { const f = LecMock.rpc; window.__n = []; LecMock.rpc = function (n) { const g = x => { if (/omr/.test(n)) window.__n.push(JSON.parse(JSON.stringify(x))); return x; }, r = f.apply(this, arguments); return r && r.then ? r.then(g) : g(r); }; }")
def spill(p, no):   # 받은 답 가운데, 그 문항이 아직 안 끝났는데 딸려 온 것(정답 a · 맞음 r · 막힌 곳 c · 해설 e · 바른 꼴 f · 보기 이름 ol · 해설 그림)
    return p.evaluate("""(no) => { const out = [], ok = ['p', 'e', 'k', 'l', 'w', 'm', 'nx']; let n = 0; window.__n.forEach(r => { const f = r.fx && r.fx[no], q = r.q && r.q[no]; if (f && !f.nx) return; if (!f && !q) return; n += 1;
      Object.keys(f || {}).forEach(k => { if (ok.indexOf(k) < 0) out.push('fx.' + k); }); ['e', 'f', 'ol'].forEach(k => { if (q && k in q) out.push('q.' + k); }); if (r.x && r.x[no]) out.push('x'); if (r.res && r.res.left.indexOf(+no) < 0) out.push('left'); }); return [n, out]; }""", no)
def openf(p, no): js(p, '[data-o=f%d]' % no); p.wait_for_selector('#omFb'); p.wait_for_timeout(60)


def tapw(p, *t):   # 지문의 어휘를 글자로 찾아 누름 → 뜻 상자의 글
    o = []; free(p)
    for x in t:
        n = p.evaluate("(t) => { const e = [...document.querySelectorAll('.omw .od-g')].find(e => e.textContent.toLowerCase() === t.toLowerCase()); if (e) e.click(); return !!e; }", x); o.append(txt(p, '#omF .gw') if n else None)
    return o


def pick(p, no, a='a'):   # a 'a' 맞는 답 · 'x' 틀린 답(처음 낸 답 말고) · 0 모르겠어요 · 1~5 → 고른 수
    r = ans(p, no); f0 = p.evaluate("(no) => { const b = document.querySelector('.omw .omo.was .n'); return b ? '①②③④⑤'.indexOf(b.textContent) + 1 || +b.textContent : 0; }", no)
    v = r[0] if a == 'a' else [i for i in range(1, 6) if i not in r and i != f0][0] if a == 'x' else a
    js(p, '[data-o=r%d]' % v); return v


def spot(p, no, s, v, ok=True):   # 한 곳 더 누르기 → 누른 곳(문장 번호 · "시작,끝")
    if s == 'k':
        k = p.evaluate(CARD, no); x = ok if isinstance(ok, int) and not isinstance(ok, bool) else k['k'][-1] if ok else [j for j in range(len(k['s'])) if j not in k['k']][0]; js(p, '[data-s="%d"]' % x); return x
    x = p.evaluate("([no, s, v, ok]) => { const x = LecMock.omr.Q.g1_2025_09[no], t = v ? LecOmrD.order(x.j, v)[0] : ''; const l = [...document.querySelectorAll('.omw [data-w][role=button]')].map(e => e.dataset.w); return l.find(w => LecOmrD.hit(x.ty, x.j, s, w, t) === ok); }", [no, s, v, bool(ok)]); js(p, '[data-w="%s"]' % x); return x


def walk(p, no, a='a', s=True, tap=(), w=(0, 0), m=0, g=None, stop='', shots=None, say=True):
    """열린 문항을 걸음마다 끝까지. a 다시 고를 답 · s 한 곳 더 누르기가 맞는지 · tap 눌러 볼 어휘 · w 어휘 둘 · m 문장 뜻(0 바름 · 1 · 2 틀림 · 3 모르겠어요) · g 근거('' = 모르겠어요) · stop 그 걸음 앞에서 멈춤
    → (지나온 걸음, 서버에 남아야 할 것). 마치기 전의 걸음마다 정답이 새지 않는지 봄"""
    x = {'p': None, 'e': None, 'l': []}; seen = []; bad = []; g = WR if g is None else g
    for _ in range(9):
        t = step(p); seen.append(t); free(p)
        if t in ('', 'q', 'end') or t == stop: break
        if t not in 'fp': bad += [t + ' ' + y for y in leak(p, no)]
        if shots and t in shots: shot(p, shots[t])
        if t == 'r':
            for y in tap: b = p.evaluate("([no, y]) => { const c = LecMock.omr.Q.g1_2025_09[no].j, g = LecOmrD.gw(c, y); return g && g[2] ? (LecOmrD.gk(c)[g[0]] ? '*' : '') + g[0] : ''; }", [no, y]); tapw(p, y); x['l'] += [b] if b and b not in x['l'] else []
            x['p'] = pick(p, no, a); y = p.evaluate("(no) => LecMock.omr.Q[ 'g1_2025_09'][no] ? LecOmrD.steps(LecMock.omr.Q.g1_2025_09[no].ty, LecMock.omr.Q.g1_2025_09[no].j)[1] : ''", no)
            if y == 'b' and not x['p']: x['e'] = 0   # 순서에서 «모르겠어요» = 누를 단락이 없음
        elif t in ('k', 'b', 'w'):
            y = spot(p, no, t, x['p'], s); x['e'] = 0 if s is False else 1
            if t == 'k' and x['e']: x['k'] = y
        elif t == 'v':
            for i, y in enumerate(w): js(p, '[data-o=v%d_%d]' % (i, y)); p.wait_for_timeout(30)
            x['w'] = list(w)
        elif t == 't': js(p, '[data-o=t%d]' % m); x['m'] = m
        elif t == 'y':
            if g: p.fill('#omYt', g); p.click('[data-o=y1]')
            else: p.click('[data-o=y0]')
            k = p.evaluate(CARD, no); x['g'] = g; x['k'] = k['kn'] if k['kn'] in k['k'][:1 + len(k.get('kw') or [])] else k['k'][0]
        else: js(p, '#omF [data-o=c0]'); x.setdefault('v', []).append(1)
        p.wait_for_timeout(60)
    if say: ck('%d번 %s = 마치기 전에는 정답 · 맞음 · 해설이 화면에 없음' % (no, ' '.join(seen)), not bad, bad)
    return seen, x


def why_(p): return txt(p, '#omF .wy').replace('막힌 곳 | ', '').replace('막힌 곳', '').replace(' | ', ' ').strip()   # «어휘 혼동 어휘»
def fixed(p, no, i='O3'): return tr(p, i)['fix'].get(str(no))
def look(p): x = p.evaluate(AUD); return (x['ov'] == 0 and not x['small'] and not x['lo'], x)


def t_fix():
    """오답 걸음: 글의 중심 · 빈칸 · 순서 · 넣기 · 요약 · 무관 (맞게 = 두 번 누르면 끝 · 틀리게 = 끝까지)"""
    with Run() as R:
        c, p = start(R, db="T('O3').fix = {}"); net(p); goto(p, 'oO3'); calls(p); p.click('[data-o=fix]'); p.wait_for_timeout(300); ck('첫 틀린 문항부터 · 주소 한 겹', p.url.endswith('~f') and '8번' in txt(p, '#omH') and txt(p, '.omh .rt') == '1 / 10', (p.url, txt(p, '#omH')))
        p.go_back(); p.wait_for_selector('#omR'); nm = {24: '글의 중심', 31: '빈칸', 36: '순서', 38: '넣기', 40: '요약', 35: '무관'}
        for no in nm:
            openf(p, no); s, x = walk(p, no); t = fixed(p, no); ck('%d번 %s = 다시 고르고 한 곳 더 · 둘 다 맞으면 거기서 끝 · 기록' % (no, nm[no]), s == ['r', {36: 'b', 38: 'w'}.get(no, 'k'), 'end'] and t == x and x['e'] == 1 and x['p'] in ans(p, no), (s, t, x)); ck('%d번 정답과 해설' % no, '맞았어요' in txt(p, '#omF') and p.locator('.omo.ok').count() == 1 and '다음 문항' in txt(p, '#omF') and p.evaluate(CARD, no)['e'] in txt(p, '#omF'), txt(p, '#omF')); a = look(p); ck('%d번 판면' % no, *a); ck('%d번 받은 답에도 마치기 전에는 정답이 없음' % no, spill(p, no)[0] > 0 and not spill(p, no)[1], spill(p, no))
            if no == 24: shot(p, '18 다시 고른 뒤', True)
            p.go_back(); p.wait_for_selector('#omR')
        n = p.evaluate("() => window.__c.filter(x => x[1] && x[1].fix).map(x => Object.keys(x[1].fix).join())"); ck('문항마다 한 번만 보냄', n == [str(z) for z in nm], n); ck('고친 것이 결과에', sum('고침' in x for x in rows(p)) == 6, rows(p)); clean(p); c.close()
def t_deep():
    """틀리게 끝까지: 어휘 둘 → 문장 뜻 → 근거(논리에서 막힌 아홉 유형만)"""
    sh = {24: {'r': '12 다시 고르기', 'k': '10 근거 문장', 'v': '11 어휘', 't': '11b 문장 뜻', 'y': '10b 근거 쓰기'}, 36: {'b': '14 순서'}, 38: {'w': '15 넣기'}, 40: {'k': '17 요약문'}, 31: {'k': '13 빈칸'}}
    with Run() as R:
        c, p = start(R, db="T('O3').fix = {}"); net(p); goto(p, 'oO3'); calls(p)
        for no in (24, 31, 36, 38, 40, 35):
            openf(p, no); s, x = walk(p, no, 'x', False, shots=sh.get(no)); t = fixed(p, no); e = ['r', {36: 'b', 38: 'w'}.get(no, 'k'), 'v', 't'] + (['y'] if no in (24, 31, 40) else []) + ['end']
            ck('%d번 틀리게 = %s · 근거 쓰기는 %s' % (no, ' '.join(e), '있음' if 'y' in e else '없음'), s == e and t == x, (s, t, x)); ck('%d번 정답을 알려 줌 · 고른 답 표시 · 막힌 곳' % no, '정답은' in txt(p, '#omF') and p.locator('.omo.no').count() == 1 and why_(p).startswith('논리 '), txt(p, '#omF')); a = look(p); ck('%d번 판면' % no, *a); ck('%d번 받은 답 = 남은 걸음에는 정답 · 맞음 · 해설 · ol 없음' % no, spill(p, no)[0] >= 2 and not spill(p, no)[1], spill(p, no)); p.go_back(); p.wait_for_selector('#omR')
        n = p.evaluate("() => { const l = {}; window.__c.forEach(x => ['fix', 'stp'].forEach(k => { if (x[1] && x[1][k]) for (const no in x[1][k]) (l[no] = l[no] || []).push(k + ':' + Object.keys(x[1][k][no]).sort().join('')); })); return l; }"); ck('걸음마다 제 것만 한 번 보냄', n['24'] == ['fix:elp', 'stp:mw', 'stp:gk'] and n['36'] == ['fix:elp', 'stp:mw'], n)
        ck('틀리게 고친 것 = «정답 봄»', sum('정답 봄' in x for x in rows(p)) == 6, rows(p)); clean(p); c.close()
        c, p = start(R, db="T('O3').fix = {}"); net(p); goto(p, 'oO3')
        for no, e in ((31, None), (36, 0), (38, None)):   # 모르겠어요
            openf(p, no); s, x = walk(p, no, 0, True); t = fixed(p, no); ck('%d번 모르겠어요 = 0 으로 기록 · 정답' % no, t == x and t['p'] == 0 and '정답은' in txt(p, '#omF') and p.locator('.omo.no').count() == 0 and (t['e'] == 0) == (no == 36), (s, t, x)); p.go_back(); p.wait_for_selector('#omR')
        ck('순서의 «모르겠어요» = 한 곳 더 누르기 없이 바로 어휘 둘로', fixed(p, 36).get('w') == [0, 0]); openf(p, 24); s, x = walk(p, 24, 'x', False, w=(0, 2)); ck('어휘를 틀리면 거기서 끝 · 문장 뜻은 안 물음', s == ['r', 'k', 'v', 'end'] and fixed(p, 24) == x and 'm' not in fixed(p, 24) and '다시 볼 어휘' in txt(p, '#omFb') and txt(p, '#omFb').count('다시 볼 어휘') == 1, (s, fixed(p, 24), txt(p, '#omFb'))); p.go_back(); p.wait_for_selector('#omR')
        openf(p, 40); s, x = walk(p, 40, 'x', False, w=(3, 0)); ck('어휘 «모르겠어요» = 3 · 끝', s[-2:] == ['v', 'end'] and fixed(p, 40)['w'] == [3, 0] and why_(p) == '어휘 핵심 어휘 모름', (s, fixed(p, 40), why_(p))); clean(p); c.close()


def to_y(p, no, ok=False):   # 그 문항을 열고 근거 쓰기까지
    openf(p, no); walk(p, no, 'a' if ok is False else 'x', ok, stop='y', say=False); p.wait_for_selector('#omYt'); p.wait_for_timeout(400); return p.evaluate(CARD, no)
def hid(p, k):   # 보기 답이 화면에도 읽기 도구에도 없음
    return p.evaluate("(l) => { const h = document.querySelector('.omw').outerHTML.replace(/&#39;/g, \"'\").replace(/&quot;/g, '\"').replace(/&amp;/g, '&'); return l.every(t => h.indexOf(t) < 0); }", [x for x in [k.get('w')] + (k.get('kw') or []) if x])


def t_write():
    """근거 쓰기: 보기 답은 쓴 뒤에만 · 빈칸 · 모르겠어요 · 태그 글자 · 100자 · 자판 · 다시 열기 · 아홉 유형만"""
    with Run() as R:
        c, p = start(R, go='oO3'); calls(p); k = to_y(p, 24)
        a = p.evaluate("() => { const m = document.querySelector('.od-s.me'), s = getComputedStyle(m), i = document.querySelector('#omYt'), f = document.querySelector('#omF').getBoundingClientRect(), r = m.getBoundingClientRect(); return { n: +m.dataset.i, top: r.top, bg: s.backgroundColor, ul: s.textDecorationLine, ph: i.placeholder, max: i.maxLength, fs: parseFloat(getComputedStyle(i).fontSize), see: r.top >= 0 && r.bottom <= f.top && f.bottom <= innerHeight + 1, foc: document.activeElement === i }; }")
        ck('칠한 문장 = 바탕 칠과 밑줄 · 쓰는 칸과 함께 보임', a['n'] == k['kn'] and a['bg'] != 'rgba(0, 0, 0, 0)' and 'underline' in a['ul'] and a['see'], a); ck('물음 · 옅은 글 · 100자 · 확대 안 되는 크기 · 자판이 저절로 안 올라옴', '칠한 문장이 요지인 근거를 쓰세요.' in txt(p, '#omF') and a['ph'] == '무엇을 보고 알았나요?' and a['max'] == 100 and a['fs'] >= 16 and not a['foc'], (a, txt(p, '#omF'))); ck('초록 단추 하나', p.locator('.omw .omp').count() == 1 and txt(p, '.omw .omp') == '확인'); ck('쓰기 전 = 보기 답이 화면에도 읽기 도구에도 없음', hid(p, k) and not leak(p, 24), leak(p, 24)); shot(p, '10b 근거 쓰기')
        p.click('[data-o=y1]'); ck('빈칸으로 «확인» = 그대로 · 칸으로', p.locator('#omYt').count() == 1 and p.evaluate("() => document.activeElement.id") == 'omYt' and hid(p, k)); p.fill('#omYt', '   '); p.click('[data-o=y1]'); ck('띄어쓰기만 = 그대로', p.locator('#omYt').count() == 1 and hid(p, k)); n0 = p.evaluate("() => window.__c.filter(x => x[1] && x[1].stp).length")
        p.fill('#omYt', ''); p.keyboard.type('1 2 <b>"글"</b> & \'x\''); ck('숫자를 써도 답이 골라지지 않음', p.locator('#omYt').count() == 1 and p.input_value('#omYt').startswith('1 2 <b>')); p.evaluate("() => document.querySelector('#omYt').dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', isComposing: true, bubbles: true, cancelable: true }))"); ck('한글을 짓는 중의 Enter = 안 넘어감', p.locator('#omYt').count() == 1); p.keyboard.press('Enter'); s = step(p); t = txt(p, '#omFb'); ck('Enter = 확인 · 한 번만 보냄 · 태그 글자가 글자 그대로', s == 'end' and '내 근거 | 1 2 <b>"글"</b> & \'x\'' in t and p.locator('#omFb .gx b').count() == 0 and p.evaluate("() => window.__c.filter(x => x[1] && x[1].stp).length") == n0 + 1, t); ck('보기 답 · 이 문장도 맞아요', k['w'] in t and '이 문장도 맞아요' in t and all(x in t for x in k['kw']) and ' '.join(k['s'][k['k'][1]].split()[:3]) + ' …' in t, t); ck('강한 문장 = 모두 밑줄 · 바탕은 칠한 문장만', p.locator('.od-s.k').count() == 1 + len(k['kw']) and p.locator('.od-s.me').count() == 1); shot(p, '10c 쓴 뒤')
        ck('판면', *look(p)); t = fixed(p, 24); ck('k · g 가 남음', t['k'] == k['kn'] and t['g'] == '1 2 <b>"글"</b> & \'x\'', t); p.reload(); p.wait_for_selector('#omR'); openf(p, 24); ck('나중에 다시 열어도 같음', '1 2 <b>' in txt(p, '#omFb') and k['w'] in txt(p, '#omFb') and p.locator('.od-s.me').count() == 1 and p.locator('#omYt').count() == 0, txt(p, '#omFb')); shot(p, '10d 다시 연 문항', True); clean(p); c.close()
        c, p = start(R, go='oO3'); k = p.evaluate(CARD, 31); w = k['k'][-1]; openf(p, 31); walk(p, 31, 'x', w, stop='v', say=False); t = fixed(p, 31); ck('약한 문장도 맞다고 함', t['e'] == 1 and t['k'] == w and len(k['k']) > 1 + len(k.get('kw') or []), t); walk(p, 31, g=''); t = txt(p, '#omFb'); f = fixed(p, 31); ck('모르겠어요 = 내 근거 없이 보기 답 · 으뜸 문장도 밑줄', '내 근거' not in t and '보기 답' in t and k['w'] in t and p.locator('.od-s.k[data-i="%d"]' % k['k'][0]).count() == 1, t); ck("모르겠어요 = '' 로 남음", f['g'] == '' and f['k'] == k['kn'], f); shot(p, '10e 모르겠어요'); p.reload(); p.wait_for_selector('#omR'); openf(p, 31); ck('다시 열린 화면에 빈 «내 근거»가 없음', '내 근거' not in txt(p, '#omFb') and '보기 답' in txt(p, '#omFb'), txt(p, '#omFb')); clean(p); c.close()
        c, p = start(R, go='oO3'); to_y(p, 40); p.evaluate("() => { const e = document.querySelector('#omYt'); e.value = '가'.repeat(130); e.dispatchEvent(new Event('input', { bubbles: true })); }"); p.click('[data-o=y1]'); step(p); a = look(p); ck('긴 글 = 100자에서 자름 · 안 넘침', txt(p, '#omFb').count('가' * 100) == 1 and '가' * 101 not in txt(p, '#omFb') and a[0], a[1]); clean(p); c.close()
        c, p = start(R, go='oO3'); openf(p, 21); g = fixed(p, 21); ck('전에 쓴 근거도 보임', g.get('g') and '내 근거 | ' + g['g'] in txt(p, '#omFb') and '보기 답' in txt(p, '#omFb'), (g, txt(p, '#omFb'))); clean(p); c.close()
        c, p = start(R, db="const f = T('O3').fix['24'] = { p: 1, e: 1, v: [1, 0, 1], k: 4, g: '옛 꼴로 쓴 근거' }", go='oO3'); openf(p, 24); t = txt(p, '#omFb'); ck('옛 차례로 남긴 기록(어휘 셋 · 근거)도 그대로 열림', p.evaluate(STEP) == 'end' and '내 근거 | 옛 꼴로 쓴 근거' in t and p.locator('.vl li').count() == 3 and t.count('다시 볼 어휘') == 1, t); clean(p); c.close()
def t_write2():
    """근거 쓰기 둘째: 장문 · 다른 문장의 보기 답이 없는 카드 · 아홉 유형만"""
    with Run() as R:
        c, p = start(R, db="const t = T('O3'), k = d.om.key.find(k => k.id === d.om.omr.find(x => x.id === o.ids.O3).key); t.pick[40] = (+k.ans[41 - k.no1][0] % 5) + 1; t.pick[41] = +k.ans[42 - k.no1][0]", go='oO3'); openf(p, 41); ck('장문 제목 = 42번의 틀린 어휘를 먼저 알림', '이 글에는 42번의 틀린 어휘가 하나 들어 있어요.' in txt(p, '#omFb'), txt(p, '#omFb')[:200]); walk(p, 41, 'x', False, stop='y'); p.wait_for_timeout(400); a = p.evaluate(SEE); ck('긴 글에서도 칠한 문장과 쓰는 칸이 함께', a['ok'], a); shot(p, '10f 장문'); clean(p); c.close()
        c, p = start(R); p.evaluate("() => { const f = LecMock.rpc; LecMock.rpc = function (n, a) { const g = x => { if (x && x.q) for (const k in x.q) delete x.q[k].kw; return x; }; const r = f.apply(this, arguments); return r && r.then ? r.then(g) : g(r); }; }"); goto(p, 'oO3'); k = to_y(p, 24); p.fill('#omYt', '가'); p.click('[data-o=y1]'); step(p); ck('다른 문장의 보기 답이 없는 카드 = 그 줄 없이', '이 문장도 맞아요' not in txt(p, '#omFb') and k['w'] in txt(p, '#omFb'), txt(p, '#omFb')); clean(p); c.close()
        # 스물 남짓한 카드를 모두 틀리게 → 근거를 묻는 것은 아홉 유형에서만
        nine = ('R03', 'R04', 'R05', 'R06', 'R07', 'R13', 'R14', 'R18', 'R19'); c, p = start(R, db="const t = T('O3'), k = d.om.key.find(k => k.id === d.om.omr.find(x => x.id === o.ids.O3).key), Q = o.Q.g1_2025_09; t.fix = {}; Object.keys(Q).forEach(n => { const a = +k.ans[n - 1][0], i = n - 1; t.pick[i] = a % 5 + 1; })", go='oO3'); ty = p.evaluate("() => { const Q = LecMock.omr.Q.g1_2025_09, o = {}; Object.keys(Q).forEach(n => { if (Q[n].j.kn != null) o[n] = Q[n].ty; }); return o; }"); out = {}; bad = []
        for no in map(int, ty):
            openf(p, no); s, x = walk(p, no, 'x', False, say=False); out[no] = 'y' in s
            if s[-1] != 'end' or fixed(p, no) != x: bad.append((no, s, fixed(p, no), x))
            p.go_back(); p.wait_for_selector('#omR')
        ck('카드 %d장 모두 끝까지 · 기록이 누른 대로' % len(ty), not bad, bad); ck('근거 쓰기 = 논리로 나온 아홉 유형에서만', all(out[int(n)] == (ty[n] in nine) for n in ty) and {ty[n] for n in ty if out[int(n)]} == set(nine), {ty[n]: out[int(n)] for n in ty}); clean(p); c.close()
        # 아홉 유형이라도 논리가 아니면 안 물음
        c, p = start(R, db="T('O3').pick[23] = 5", go='oO3'); openf(p, 24); s, x = walk(p, 24, 2, True); ck('보기에서 막힘 = 근거를 안 물음', s == ['r', 'k', 'v', 't', 'end'] and why_(p) == '보기 어휘만 같은 말', (s, why_(p))); p.go_back(); p.wait_for_selector('#omR'); openf(p, 31); s, x = walk(p, 31, 'x', False, m=1); ck('구문에서 막힘 = 근거를 안 물음', s == ['r', 'k', 'v', 't', 'end'] and why_(p).startswith('구문 '), (s, why_(p))); clean(p); c.close()


def t_tap():
    """어휘 누르기: 뜻이 뜸 · 같은 말은 한 번 · 이름과 기능어는 안 셈 · 다섯 개부터 어휘 · 고른 뒤에는 안 눌림"""
    ON = "() => [...document.querySelectorAll('.omw .od-g.on')].map(e => e.dataset.g)"
    with Run() as R:
        c, p = start(R); net(p); goto(p, 'oO3'); openf(p, 24); ck('안내 한 줄 · 뜻 상자는 아직 없음', '모르는 어휘를 누르면 뜻이 나와요.' in txt(p, '#omFb') and p.locator('.gw').count() == 0, txt(p, '#omFb')[:80]); gl = p.evaluate(CARD, 24)['gl']
        a = tapw(p, 'gardener'); ck('누르면 뜻이 뜸', a == ['gardener | ' + gl['gardener']] if 'gardener' in gl else a[0] and a[0].startswith('gardener'), a); ck('누른 말에 칠', p.evaluate(ON) == ['gardener'], p.evaluate(ON)); shot(p, '12b 어휘 뜻')
        a = tapw(p, 'minds' if 'minds' in txt(p, '.od') else 'mind'); tapw(p, 'mind'); n = len(set(p.evaluate(ON))); ck('같은 말(꼴이 달라도)은 한 번만 셈', n == 2, p.evaluate(ON)); s = lambda: p.evaluate("() => { const a = JSON.parse(localStorage.getItem('lec-omr0')), m = Object.values(a)[0], r = Object.values(m).find(x => x.st); return r ? r.st['24'].l : null; }"); ck('  이 기기에도 두 개', sorted(s()) == ['gardener', 'mind'], s())
        a = tapw(p, 'the', 'of', 'we'); ck('기능어 = 뜻은 뜨고 온점은 안 보임 · 세지 않음', all(x and '.' not in x.split(' | ')[1][:1] and len(x.split(' | ')[1]) > 0 for x in a) and len(s()) == 2 and len(set(p.evaluate(ON))) == 2, (a, s())); ck('지문 어디에도 온점 붙은 뜻이 없음', p.evaluate("() => [...document.querySelectorAll('.omw [data-g]')].every(e => e.dataset.g[0] !== '.')"))
        ck('판면', *look(p)); p.mouse.wheel(0, 400); p.wait_for_timeout(150); a = p.evaluate("() => { const g = document.querySelector('.gw').getBoundingClientRect(); return [g.top, g.bottom, innerHeight]; }"); ck('뜻 상자가 화면 안에 보임', a[0] >= 0 and a[1] <= a[2] + 1, a)
        pick(p, 24); ck('답을 고른 뒤에는 안 눌림(어휘 자리가 사라지고 뜻도 닫힘)', step(p) == 'k' and p.locator('.omw .od-g').count() == 0 and p.locator('.gw').count() == 0); p.click('[data-o=rb]'); p.wait_for_timeout(400); ck('답 바꾸기로 돌아오면 = 누른 것이 그대로', step(p) == 'r' and sorted(set(p.evaluate(ON))) == ['gardener', 'mind'], p.evaluate(ON)); pick(p, 24); spot(p, 24, 'k', 1, True); step(p); ck('두 개 가운데 핵심 문장의 어휘가 있음 = 맞아도 핵심 어휘 모름', fixed(p, 24)['l'] == ['gardener', '*mind'] and why_(p) == '어휘 핵심 어휘 모름', (fixed(p, 24), why_(p))); t = txt(p, '#omFb'); ck('끝에 «눌러 본 어휘»와 뜻', '눌러 본 어휘' in t and 'gardener' in t and gl.get('gardener', '') in t, t); clean(p); c.close()
        c, p = start(R, go='oO3'); openf(p, 24); tapw(p, 'gardener', 'price'); pick(p, 24); spot(p, 24, 'k', 1, True); step(p); ck('핵심 문장 밖의 어휘 둘 · 맞음 = 어휘 탓이 아님', fixed(p, 24)['l'] == ['gardener', 'price'] and why_(p)[:2] != '어휘', (fixed(p, 24), why_(p))); clean(p); c.close()
        # 다섯 개부터
        for n in (4, 5):
            c, p = start(R); net(p); goto(p, 'oO3'); openf(p, 24); w = ['gardener', 'branches', 'license', 'plate', 'price'][:n]; a = tapw(p, *w); s, x = walk(p, 24, 'x', False, stop='v'); ck('%d개 = %s' % (n, '어휘에서 끝' if n == 5 else '이어서 물음'), all(a) and s[-1] == ('end' if n == 5 else 'v') and (n == 4 or why_(p) == '어휘 모르는 어휘 5개 이상'), (a, s, why_(p))); f = fixed(p, 24); ck('  기록 = 누른 차례대로 %d개' % n, len(f['l']) == n and bool(f.get('n')) == (n == 4), f)
            if n == 5: ck('판면(눌러 본 어휘 다섯)', *look(p)); shot(p, '12c 어휘 다섯', True)
            clean(p); c.close()
        c, p = start(R, db="T('O3').fix = {}", go='oO3'); openf(p, 24); tapw(p, 'clears'); s, x = walk(p, 24, 'x', False); f = fixed(p, 24); ck('핵심 문장의 어휘 하나 = 거기서 끝 · 핵심 어휘 모름', s == ['r', 'k', 'end'] and [y[0] for y in f['l']] == ['*'] and why_(p) == '어휘 핵심 어휘 모름', (s, f, why_(p))); clean(p); c.close()
        # 이름
        c, p = start(R, db="const t = T('O3'), k = d.om.key.find(k => k.id === d.om.omr.find(x => x.id === o.ids.O3).key); t.pick[18] = +k.ans[18][0] % 5 + 1", go='oO3'); openf(p, 19); a = tapw(p, 'Mina'); ck('이름 = «이름»으로 뜨고 세지 않음', a == ['Mina | 이름'] or a == ['mina | 이름'], a); ck('  칠도 안 함', p.evaluate(ON) == [], p.evaluate(ON)); walk(p, 19, 'x', False, stop='v'); ck('  기록에도 없음', fixed(p, 19)['l'] == [], fixed(p, 19)); clean(p); c.close()
        # 어법: 밑줄 다섯은 답을 고르는 자리
        c, p = start(R, go='oO3'); openf(p, 29); ck('어법 = 밑줄 안의 말은 어휘 자리가 아님', p.locator('.od-m .od-g').count() == 0 and p.locator('.od-g').count() > 10); w = p.evaluate("() => [...new Set([...document.querySelectorAll('.od-g')].filter(e => LecOmrD.gw(LecMock.omr.Q.g1_2025_09[29].j, e.textContent)[2]).map(e => e.textContent.toLowerCase()))].slice(0, 5)"); tapw(p, *w); js(p, '.od [data-m="4"]'); step(p); f = fixed(p, 29); ck('어법도 다섯 개를 셈', len(f['l']) == 5 and f['e'] is None, f); clean(p); c.close()
        # 자판 숫자로 골라도 같음 · 처음 낸 답은 다시 못 고름
        c, p = start(R, go='oO3'); openf(p, 24); free(p); p.keyboard.press('4'); p.wait_for_timeout(100); ck('처음 낸 답(④)은 자판으로도 못 고름', step(p) == 'r' and p.locator('[data-o=r4]:not([disabled])').count() == 0); p.keyboard.press('1'); p.wait_for_timeout(450); ck('자판 숫자 = 다시 고르기', step(p) == 'k'); p.keyboard.press('2'); p.wait_for_timeout(100); ck('  그다음 걸음에서는 숫자가 안 먹음', step(p) == 'k' and '①' in txt(p, '.pk'), txt(p, '.pk')); clean(p); c.close()


FXW = "const S = (n, x) => { t.fix[n] = o.why.fix(k, n, Object.assign({ p: +k.ans[n - k.no1][0], e: 1, l: [] }, x || {})); }, t = T('O3'), k = d.om.key.find(k => k.id === d.om.omr.find(x => x.id === o.ids.O3).key); t.lp = t.lp.map(() => -1); t.used = 4100; t.at = t.at.map((x, i) => 90 * (i + 1)); t.pz = 0; t.fix = {}; "
CASE = [   # (막힌 곳, 문항, 처음 낸 답(None 그대로), 다시 고를 답, 한 곳 더, 누를 어휘, 어휘 둘, 문장 뜻, 근거)
    ('어휘 모르는 어휘 5개 이상', 24, None, 'x', False, ('gardener', 'branches', 'license', 'plate', 'price'), (0, 0), 0, None), ('어휘 핵심 어휘 모름', 24, None, 'a', False, (), (1, 0), 0, None), ('어휘 혼동 어휘', 35, None, 'x', False, (), (1, 0), 0, None), ('어휘 다의어', 36, None, 'x', False, (), (1, 0), 0, None),
    ('구문 주어 · 동사 놓침', 24, None, 'x', True, (), (0, 0), 2, None), ('구문 목적어 · 보어 놓침', 40, None, 'a', False, (), (0, 0), 1, None), ('구문 수식어 놓침', 35, None, 'x', False, (), (0, 0), 2, None), ('구문 절 연결 놓침', 24, None, 'x', True, (), (0, 0), 3, None),
    ('논리 요지 놓침', 24, 4, 'a', False, (), (0, 0), 0, None), ('논리 전개 구조 놓침', 36, None, 'x', False, (), (0, 0), 0, None), ('논리 속뜻 놓침', 31, None, 'x', True, (), (0, 0), 0, None),
    ('보기 어휘만 같은 말', 24, 4, 2, True, (), (0, 0), 0, None), ('보기 일부만 맞는 말', 18, 1, 4, True, (), (0, 0), 0, None), ('보기 글과 반대인 말', 24, 5, 4, True, (), (0, 0), 0, None), ('보기 글에 없는 말', 24, 4, 5, True, (), (0, 0), 0, None), ('보기 글과 반대인 말', 24, 4, 'a', True, (), (0, 0), 0, None)]


def fresh(p): p.evaluate("() => { history.replaceState(null, '', location.pathname + location.search); }"); p.reload(); p.wait_for_selector('.s1om'); p.wait_for_timeout(300)   # 화면을 새로 켬(앞 화면의 0.35초 멈춤 표시가 남지 않게)


def t_why():
    """막힌 곳 스물: 어휘 넷 · 구문 넷 · 논리 셋 · 보기 넷 = 끝까지 눌러서 · 시간 둘 · 실수 셋 = 기록을 만들어 넣고 열어서"""
    with Run() as R:
        c, p = start(R)
        for nm, no, f0, a, s, tap, w, m, g in CASE:
            fresh(p); srv(p, FXW + ("t.pick[%d] = t.fp[%d] = %d" % (no - 1, no - 1, f0) if f0 else '0')); goto(p, 'oO3'); openf(p, no); st, x = walk(p, no, a, s, tap, w, m, g, say=False); ck('%d번 → %s (%s)' % (no, nm, ' '.join(st)), st[-1] == 'end' and why_(p) == nm and fixed(p, no) == x, (st, why_(p), fixed(p, no), x))
        clean(p); c.close()
def t_why2():
    """막힌 곳: 시간 둘 · 실수 셋 · 이름만 «실수» · 말하지 않는 것"""
    ALL_ = "[8,21,24,29,31,33,35,36,38,40]"; DAT = (
        ('시간 전체가 느림', 31, "S(31)"), ('시간 한 문항에 오래 씀', 31, "for (let i = 32; i < 45; i++) t.at[i] += 0; t.at = t.at.map((x, i) => i < 23 ? 60 * (i + 1) : 60 * (i + 1) + 1300); t.used = 4100; S(31)"), ('실수 맞은 답을 고침', 38, "t.fp[37] = +k.ans[37]; S(38)"), ('실수 서둘러 고름', 33, "t.at = t.at.map((x, i) => i < 32 ? 90 * (i + 1) : 90 * i + 12); S(33)"),
        ('실수', 35, "S(35)"), ('실수 답을 밀려 적음', 36, "for (let n = 35; n <= 40; n++) t.pick[n - 1] = t.fp[n - 1] = +k.ans[n]; S(36)"))
    with Run() as R:
        c, p = start(R)
        for nm, no, db in DAT:
            fresh(p); srv(p, FXW + db); goto(p, 'oO3'); openf(p, no); ck('%d번 → %s' % (no, nm), p.evaluate(STEP) == 'end' and why_(p) == nm and '맞았어요' in txt(p, '#omF'), (p.evaluate(STEP), why_(p)))
        p.evaluate("() => { location.hash = ''; }"); p.wait_for_selector('.s1om'); srv(p, FXW + "S(8)"); goto(p, 'oO3'); openf(p, 8); ck('듣기를 비운 것 = 막힌 곳을 말하지 않음', p.locator('.wy').count() == 0 and '맞았어요' in txt(p, '#omF'), txt(p, '#omF')); clean(p); c.close()


VV = "window.__v = new EventTarget(); Object.assign(window.__v, { scale: 1, offsetTop: 0, offsetLeft: 0, width: innerWidth, height: 0 }); Object.defineProperty(window, 'visualViewport', { configurable: true, get: () => { if (!window.__v.height) window.__v.height = innerHeight; return window.__v; } }); window.__kb = (h, t) => { window.__v.height = h; window.__v.offsetTop = t || 0; window.__v.dispatchEvent(new Event('resize')); };"
SEE = "() => { const v = window.visualViewport, m = document.querySelector('.od-s.me').getBoundingClientRect(), f = document.querySelector('#omF').getBoundingClientRect(), i = document.querySelector('#omYt').getBoundingClientRect(), t = v.offsetTop, b = Math.min(innerHeight, t + v.height), room = f.top - t; return { ok: f.bottom <= b + 1 && i.bottom <= b && m.top >= t - 1 && (m.bottom <= f.top || m.height > room - 20), m: [m.top, m.bottom], f: [f.top, f.bottom], b: b }; }"
VW = """() => { const l = [...document.querySelectorAll('.omw .od-v')], m = document.querySelector('.omw .od-s.me'), f = document.querySelector('#omF').getBoundingClientRect(), n = s => s.replace(/\\s+/g, ' ').trim().toLowerCase();
  const see = e => { const r = e.getClientRects()[0], x = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return !!(x && e.contains(x)); };
  return { ask: [...document.querySelectorAll('#omQ .vq .vw b')].map(e => n(e.textContent)), bold: l.map(e => n(e.textContent)), text: n(m.textContent), me: +m.dataset.i, fat: l.every(e => +getComputedStyle(e).fontWeight >= 600), see: l.map(see), foot: [f.top, f.bottom, innerHeight], m: [m.getBoundingClientRect().top, m.getBoundingClientRect().bottom] }; }"""


def t_vis():
    """어휘 둘 · 문장 뜻에서 칠한 문장이 아래 판에 안 가림 · 묻는 어휘 = 그 말만 굵게"""
    with Run() as R:
        for w, h in ((390, 844), (360, 640), (820, 1180)):
            c, p = start(R, w, h, db="const t = T('O3'), k = d.om.key.find(k => k.id === d.om.omr.find(x => x.id === o.ids.O3).key); t.pick[40] = (+k.ans[40][0] % 5) + 1; t.fix = {}", go='oO3')
            for no in (24, 31, 36, 38, 40, 41):
                openf(p, no); walk(p, no, 'x', False, stop='v', say=False); p.wait_for_timeout(450); k = p.evaluate(CARD, no); v = p.evaluate(VW) if k['kn'] >= 0 else None
                if v: q = [x[0].lower() for x in k['kv']]; ck('%dx%d %d번 어휘 둘 = 칠한 문장에서 그 말만 굵게 · 안 가림' % (w, h, no), v['ask'] == q and v['me'] == k['kn'] and sorted(v['bold']) == sorted(x for x in q if x in v['text']) and len(v['bold']) >= 1 and v['fat'] and all(v['see']), v)
                shot(p, '11c %d %d번 어휘' % (w, no)) if no in (36, 41) else None; walk(p, no, 'x', False, stop='t', say=False); p.wait_for_timeout(450)
                a = p.evaluate("() => { const m = document.querySelector('.omw .od-s.me').getBoundingClientRect(), f = document.querySelector('#omF').getBoundingClientRect(); return { m: [m.top, m.bottom], f: [f.top, f.bottom], h: innerHeight, ok: f.bottom <= innerHeight + 1 && m.top >= -1 && (m.bottom <= f.top + 1 || m.height > f.top - 20) }; }"); ck('%dx%d %d번 문장 뜻 = 칠한 문장과 뜻 셋이 함께' % (w, h, no), a['ok'], a); shot(p, '11d %d %d번 문장 뜻' % (w, no)) if no in (24, 41) else None; p.go_back(); p.wait_for_selector('#omR')
            clean(p); c.close()


def t_kbd():
    """자판이 올라온 높이: 칠한 문장과 쓰는 칸이 함께 보임(보이는 높이만 줄어드는 폰 · 화면이 통째로 줄어드는 폰)"""
    with Run() as R:
        for w, h, kb in ((390, 844, 336), (360, 640, 260), (820, 1180, 400)):
            for no in (24, 31, 40):
                c, p = R.page(w, h, q='&omr=1&lis=1', pre=VV); R.login(p); goto(p, 'oO3'); to_y(p, no); p.focus('#omYt'); p.evaluate("(h) => window.__kb(h)", h - kb); p.wait_for_timeout(250); a = p.evaluate(SEE); ck('%dx%d %d번 자판 위 = 칠한 문장 · 쓰는 칸 · 단추' % (w, h, no), a['ok'], a); shot(p, '10g 자판 %d %d번' % (w, no))
                p.evaluate("() => window.scrollBy(0, 60)"); p.wait_for_timeout(150); f = p.evaluate(SEE); ck('  글을 밀어도 판은 자판 위에', f['f'][1] <= f['b'] + 1, f); p.keyboard.type('쓴 글'); b = p.locator('[data-o=y1]').bounding_box(); p.mouse.click(b['x'] + b['width'] / 2, b['y'] + b['height'] / 2); step(p); ck('  자판이 올라온 채 «확인»이 한 번에 눌림', '내 근거 | 쓴 글' in txt(p, '#omFb'), txt(p, '#omFb')); p.evaluate("(h) => window.__kb(h)", h); p.wait_for_timeout(150); a = p.evaluate("() => { const f = document.querySelector('#omF'); return [f.style.transform, f.parentNode.style.marginBottom, Math.round(f.getBoundingClientRect().bottom) <= innerHeight + 1]; }"); ck('  자판이 내려가면 제자리', a == ['', '', True], a); clean(p); c.close()
        c, p = start(R, go='oO3'); to_y(p, 24); p.focus('#omYt'); p.set_viewport_size({'width': 390, 'height': 480}); p.wait_for_timeout(350); a = p.evaluate(SEE); ck('화면이 통째로 줄어드는 폰 = 같음', a['ok'], a); shot(p, '10h 줄어든 화면'); p.set_viewport_size({'width': 390, 'height': 844}); p.wait_for_timeout(200); ck('  돌아옴 · 쓴 칸 그대로', p.locator('#omYt').count() == 1); clean(p); c.close()


def t_dbl():
    """빨리 두 번 누름: 둘째 누름이 같은 자리에 새로 온 것을 누르지 않음(보내면 되돌릴 수 없음)"""
    # wait = 0 이면 그 자리에서 0.12초 뒤(그리는 동안 밀린 누름) · 아니면 그 밀리초 뒤(서버의 답이 와 새 걸음이 그려진 바로 뒤)
    TWO = "([s, wait]) => new Promise(ok => { const e = document.querySelector(s); e.scrollIntoView({ block: 'nearest' }); const r = e.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2; e.click(); const go = () => { const b = document.elementFromPoint(x, y); if (b) b.click(); ok(b ? b.tagName + ' ' + b.className + ' ' + (b.getAttribute('data-o') || '') : ''); }; if (wait) setTimeout(go, wait); else { const u = performance.now(); while (performance.now() - u < 120); go(); } })"
    ST = "() => { const a = JSON.parse(localStorage.getItem('lec-omr0') || '{}'), m = Object.values(a)[0] || {}, r = Object.values(m).find(x => x.st) || {}; return r.st || {}; }"
    with Run() as R:
        for h in (844, 667):
            for gap in (0, 120, 260):
                T = '390x%d %s ' % (h, gap or '바로'); c, p = start(R, 390, h, db="T('O3').fix = {}; T('O3').pick[7] = +d.om.key.find(k => k.id === d.om.omr.find(x => x.id === o.ids.O3).key).ans[7]", go='oO3'); k = p.evaluate(CARD, 24)
                def two(s): free(p); b = p.evaluate(TWO, [s, gap]); p.wait_for_timeout(480); return b, step(p), p.evaluate(ST).get(str(no)) or {}
                no = 21; b, s, z = two('[data-o=fix]'); ck(T + '«다시 풀기» 두 번 = 답도 어휘도 안 눌림', s == 'r' and z.get('p') is None and not z.get('l'), (b, s, z)); p.go_back(); p.wait_for_selector('#omR'); no = 24; openf(p, 24)
                b, s, z = two('[data-o=r2]'); ck(T + '답을 두 번 = 문장을 안 누름', s == 'k' and z.get('q') is None and not fixed(p, 24), (b, s, z)); w = [j for j in range(len(k['s'])) if j not in k['k']][0]
                b, s, z = two('[data-s="%d"]' % w); ck(T + '문장을 두 번 = 어휘를 안 고름', s == 'v' and not [x for x in z.get('w') or [] if x is not None] and 'w' not in fixed(p, 24), (b, s, z, fixed(p, 24))); js(p, '[data-o=v0_0]')
                b, s, z = two('[data-o=v1_0]'); ck(T + '마지막 어휘를 두 번 = 문장 뜻을 안 고름', s == 't' and 'w' not in fixed(p, 24), (b, s, fixed(p, 24)))
                b, s, z = two('[data-o=t0]'); f = fixed(p, 24); ck(T + '문장 뜻을 두 번 = 근거를 안 냄', s == 'y' and 'g' not in f and f['m'] == 0, (b, s, f)); p.fill('#omYt', '가')
                b, s, z = two('[data-o=y1]'); ck(T + '«확인» 두 번 = 다음 문항으로 안 넘어감', s == 'end' and '24번' in txt(p, '#omH'), (b, s, txt(p, '#omH'))); no = 29
                b, s, z = two('[data-o=nf]'); ck(T + '«다음 문항» 두 번 = 아무것도 안 눌림', s == 'r' and '29번' in txt(p, '#omH') and not fixed(p, 29) and z.get('p') is None and not z.get('l'), (b, s, z)); clean(p); c.close()


def evk(p, m, s='.omw'):
    x = p.evaluate(EVEN, ', '.join(s + ' ' + i for i in PS)); ck(m + ' = 모든 줄이 양쪽에 붙음', x['p'] > 0 and x['ev'] == x['p'] and x['l'] > x['p'] and not x['bad'], x)


def t_even():
    """영어 지문 = 양쪽 정렬 · 폭이 바뀌어도 · 글자와 누르는 곳은 그대로 · 보기는 왼쪽"""
    with Run() as R:
        c, p = start(R, db="T('O3').fix = {}", go='oO3')
        for no in (24, 29, 31, 35, 36, 38, 40): js(p, '[data-o=f%d]' % no); p.wait_for_timeout(300); evk(p, '%d번' % no); p.go_back(); p.wait_for_selector('#omR')
        js(p, '[data-o=f24]'); p.wait_for_timeout(300)
        for w, h in ((320, 568), (844, 390), (360, 740), (390, 844)): p.set_viewport_size({'width': w, 'height': h}); p.wait_for_timeout(350); evk(p, '폭을 %d 으로 바꿈' % w)
        deep(p, 24, 'r'); evk(p, '다시 고르기'); x = p.evaluate("() => [...document.querySelectorAll('.omw .omo')].map(e => getComputedStyle(e).textAlign)"); ck('보기는 왼쪽 그대로', len(x) == 5 and all(i in ('left', 'start') for i in x), x)
        tapw(p, 'gardener'); evk(p, '어휘를 눌러 칠해짐'); pick(p, 24, 2)
        for n, f in (('k', lambda: spot(p, 24, 'k', 2, False)), ('v', lambda: (js(p, '[data-o=v0_0]'), js(p, '[data-o=v1_0]'))), ('t', lambda: js(p, '[data-o=t0]')), ('y', lambda: (free(p), p.fill('#omYt', WR), p.click('[data-o=y1]')))): z = step(p); evk(p, '걸음 %s' % n); ck('  그 걸음에 닿음', z == n, z); f()
        z = step(p); evk(p, '마친 뒤(정답과 근거가 칠해짐)'); ck('  마침', z == 'end', z)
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
        c, p = start(R); net(p); goto(p, 'oO3'); openf(p, 29); ck('밑줄 다섯을 누를 수 있음 · 숫자도', p.locator('.od [data-m]').count() == 5 and p.locator('[data-o=r1]').count() == 1); ck('고르기 전 = 바른 꼴도 까닭도 없음', not leak(p, 29) and not spill(p, 29)[1], (leak(p, 29), spill(p, 29))); shot(p, '16 어법'); js(p, '.od [data-m="4"]'); step(p); ck('맞으면 바른 꼴로(정답 꼴은 아직 안 보임)', '바른 꼴' in txt(p, '.stp li.on') and p.locator('.od-fx').count() == 0 and p.locator('#omF [data-o^=c]').count() == 3, txt(p, '#omF')); shot(p, '16b 바른 꼴')
        p.go_back(); p.wait_for_selector('#omR'); p.reload(); p.wait_for_selector('#omR'); openf(p, 29); ck('나갔다 와도 바른 꼴 걸음부터', '바른 꼴' in txt(p, '.stp li.on')); js(p, '#omF [data-o=c0]'); p.wait_for_timeout(400); ck('까닭 걸음', '까닭' in txt(p, '.stp li.on')); js(p, '#omF [data-o=c1]'); p.wait_for_timeout(600); t = fixed(p, 29); ck('두 걸음의 결과를 보냄', t['p'] == 4 and t['v'] == [1, 0] and t['e'] is None, t); ck('끝 = 바른 꼴 · 까닭 · 해설', p.locator('.od-fx').count() == 1 and '까닭:' in txt(p, '#omF') and '다음 문항' in txt(p, '#omF'), txt(p, '#omF')); w = why_(p); ck('까닭을 틀림 = 막힌 곳이 바로 «구문 주어 · 동사 놓침»', w == '구문 주어 · 동사 놓침', w); p.go_back(); p.wait_for_selector('#omR'); p.reload(); p.wait_for_selector('#omR'); openf(p, 29); ck('  다시 열어도 같음', why_(p) == '구문 주어 · 동사 놓침', why_(p)); clean(p); c.close()
        c, p = start(R, go='oO3'); openf(p, 29); free(p); p.keyboard.press('1'); step(p); ck('자판으로 틀리게 = 틀린 곳을 알려 줌', '틀린 곳은 ④' in txt(p, '#omF'), txt(p, '#omF')); c.close()
        c, p = start(R, go='oO3'); openf(p, 29); s, x = walk(p, 29); ck('두 걸음 다 맞음 = 구문이라고 하지 않음', s == ['r', 'f', 'p', 'end'] and fixed(p, 29) == x and not why_(p).startswith('구문'), (s, fixed(p, 29), x, why_(p))); clean(p); c.close()
        c, p = start(R); p.evaluate("() => { const f = LecMock.rpc; LecMock.rpc = function (n, a) { const g = x => { if (x && x.q && x.q['29']) delete x.q['29'].f; return x; }; const r = f.apply(this, arguments); return r && r.then ? r.then(g) : g(r); }; }"); goto(p, 'oO3'); openf(p, 29); js(p, '[data-o=r4]'); p.wait_for_timeout(600); ck('바른 꼴이 없는 카드 = 두 걸음을 건너뜀', '맞았어요' in txt(p, '#omF') and '다음 문항' in txt(p, '#omF') and p.locator('.stp').count() == 0, txt(p)); clean(p); c.close()


def t_nocard():
    """카드가 없는 문항 · 듣기 문항(다시 듣기)"""
    with Run() as R:
        c, p = start(R, db="T('O3').fix = {}; T('O3').pick[42] = 5; T('O3').lp[42] = 0; const k = d.om.key.find(k => k.id === d.om.omr.find(x => x.id === o.ids.O3).key), a = k.ans[43 - k.no1]; T('O3').pick[42] = a[0] === '5' ? 4 : 5"); net(p); goto(p, 'oO3')
        openf(p, 8); p.wait_for_timeout(300); t = txt(p); ck('다시 고르기 전 = 해설 그림 없음', p.locator('#omLx').count() == 0); ck('듣기 = 다시 듣기 · 숫자 다섯', '다시 듣기' in t and p.locator('[data-o=r5]').count() == 1 and '시험지를 보며' not in t and '모르는 어휘' not in t, t); p.wait_for_timeout(500); shot(p, '19 듣기 문항')
        if SND: p.click('[data-o=play]'); p.wait_for_function("() => document.querySelector('#omAp').getAttribute('data-on') === 'true'", timeout=6000); ck('그 문항부터 소리가 남', True); ck('멈춤 단추로 바뀜', p.get_attribute('#omAp', 'aria-label') == '듣기 멈춤'); p.click('[data-o=play]'); p.wait_for_timeout(300); ck('다시 누르면 멈춤', p.get_attribute('#omAp', 'data-on') == 'false')
        else: p.click('[data-o=play]'); p.wait_for_timeout(1500); ck('소리를 못 내는 브라우저 = 한 줄 알림', '소리를 불러오지 못했어요' in txt(p), txt(p))
        js(p, '[data-o=r3]'); p.wait_for_timeout(500); f = fixed(p, 8); ck('기록 = 고른 답만', f == {'p': 3, 'e': None, 'l': []}, f); p.wait_for_function("() => { const e = document.querySelector('#omLx'); return !!e && !e.hidden && e.naturalWidth > 0; }"); ck('듣기 해설 그림 = 다시 고른 뒤에만', p.evaluate("() => { const e = document.querySelector('#omLx'); return !!e && !e.hidden && e.naturalWidth > 0; }")); shot(p, '19c 듣기 해설'); p.go_back(); p.wait_for_selector('#omR')
        openf(p, 43); t = txt(p); ck('카드가 없는 독해 = 지시문과 «시험지를 보며»', '시험지를 보며 다시 고르세요.' in t and p.locator('.od').count() == 0 and '처음 답' in t, t); shot(p, '19b 카드 없음'); js(p, '[data-o=r0]'); p.wait_for_timeout(500); ck('모르겠어요 = 정답 · 막힌 곳은 말하지 않음', '정답은' in txt(p, '#omF') and p.locator('.wy').count() == 0, txt(p, '#omF')); clean(p); c.close()
        if not SND: return   # 이 PC 의 웹킷(Playwright)은 연습 소리를 못 읽음
        c, p = start(R, go='oO1'); p.click('[data-o=s1]'); p.wait_for_selector('#omAp'); p.click('[data-o=play]'); p.wait_for_function("() => document.querySelector('#omAp').getAttribute('data-on') === 'true'", timeout=6000); p.wait_for_timeout(1300); ck('푸는 중 듣기 = 번호와 시각', re.search(r'듣기 1번 \| 0:0\d / ', txt(p, '#omAt')), txt(p, '#omAt')); shot(p, '04b 푸는 중 듣기'); p.click('[data-o=b10]'); p.wait_for_timeout(200); dig(p, 2); ck('듣는 동안 답을 눌러도 소리는 그대로', p.get_attribute('#omAp', 'data-on') == 'true'); p.go_back(); p.wait_for_selector('.s1om'); clean(p); c.close()


def t_resume():
    """어느 걸음에서 나가도(새로 고침 · 뒤로 · 앱을 닫음) 그 걸음부터"""
    with Run() as R:
        c, p = start(R, go='oO3'); openf(p, 24)
        def again(how):
            if how == 'reload': p.reload(); p.wait_for_selector('#omR'); ck('오답 화면에서 새로 고침 = 결과로', '~' not in p.url, p.url) if step(p) == '' and not getattr(p, '_one', 0) else None; p._one = 1
            elif how == 'back': p.click('[data-o=back]'); p.wait_for_selector('#omR')
            else: p.click('[data-o=back]'); p.wait_for_selector('#omR'); p.click('[data-o=back]'); p.wait_for_selector('.s1om'); p.reload(); p.wait_for_selector('.s1om'); goto(p, 'oO3')
            r = [x for x in rows(p) if x.startswith('24번')]; openf(p, 24); p.wait_for_timeout(350); return step(p), r[0] if r else ''
        tapw(p, 'gardener', 'price'); a = again('reload'); on = p.evaluate("() => [...new Set([...document.querySelectorAll('.od-g.on')].map(e => e.dataset.g))].sort()"); ck('다시 고르기: 눌러 본 어휘가 그대로 칠해져 있음', a[0] == 'r' and on == ['gardener', 'price'] and a[1].endswith('남음'), (a, on))
        pick(p, 24, 2)
        for how in ('reload', 'back', 'home'): a = again(how); ck('한 곳 더 누르기부터 이어짐(%s) · 고른 답도 보임' % how, a[0] == 'k' and a[1].endswith('남음') and '②' in txt(p, '.pk') and not leak(p, 24), (a, txt(p, '.pk'), leak(p, 24)))
        spot(p, 24, 'k', 2, False); step(p)
        for how in ('reload', 'back', 'home'): a = again(how); ck('어휘 둘부터 이어짐(%s) · 결과 줄은 «남음»' % how, a[0] == 'v' and a[1].endswith('남음') and not leak(p, 24), (a, leak(p, 24)))
        js(p, '[data-o=v0_0]'); a = again('reload'); ck('어휘 하나 고른 채 이어짐', a[0] == 'v' and p.get_attribute('[data-o=v0_0]', 'aria-pressed') == 'true' and p.locator('.vq [aria-pressed=true]').count() == 1, a); js(p, '[data-o=v1_0]'); step(p)
        for how in ('reload', 'back', 'home'): a = again(how); ck('문장 뜻부터 이어짐(%s)' % how, a[0] == 't' and not leak(p, 24), (a, leak(p, 24)))
        js(p, '[data-o=t0]'); step(p); p.type('#omYt', '쓰다가 닫은')
        for how in ('reload', 'back', 'home'): a = again(how); ck('근거 쓰기부터 이어짐(%s) · 쓰던 글이 남음' % how, a[0] == 'y' and p.input_value('#omYt') == '쓰다가 닫은' and p.locator('.od-s.me').count() == 1 and not leak(p, 24), (a, leak(p, 24)))
        p.focus('#omYt'); p.keyboard.press('End'); p.keyboard.type(' 근거'); p.click('[data-o=y1]'); step(p); a = again('reload'); t = fixed(p, 24); ck('마친 뒤 = 정답이 펴진 채 · 처음부터 누른 것이 모두 기록에', a[0] == 'end' and a[1].endswith('정답 봄') and t == {'p': 2, 'e': 0, 'l': ['gardener', 'price'], 'w': [0, 0], 'm': 0, 'g': '쓰다가 닫은 근거', 'k': p.evaluate(CARD, 24)['kn']}, (a, t))
        a = p.evaluate("() => JSON.stringify(JSON.parse(localStorage.getItem('lec-omr0') || '{}'))"); ck('마친 뒤 = 이 기기에 남은 것이 없음', '"24"' not in a and '"d"' not in a, a); p.evaluate("() => { const b = document.querySelector('[data-o=nf]'); b.click(); }"); p.wait_for_timeout(300); ck('다음 문항 = 다음 남은 번호', '29번' in txt(p, '#omH'), txt(p, '#omH')); clean(p); c.close()
        # 다른 기기에서 이어 풂: 이 기기에는 아무 자취가 없음
        c, p = start(R, db="T('O3').fix['24'] = { p: 2, e: 0, l: [], n: 1 }; T('O3').fix['31'] = { p: 3, e: 1, k: 5, l: [], w: [0, 0], m: 0, n: 1 }", go='oO3'); ck('도중인 문항 = «남음» · 남은 수에 들어감', '남은 8문항 다시 풀기' in txt(p, '#omR') and all(x.endswith('남음') for x in rows(p) if x[:3] in ('24번', '31번')), rows(p)); openf(p, 24); ck('다른 기기에서 하다 만 것 = 어휘 둘부터', step(p) == 'v' and not leak(p, 24), leak(p, 24)); p.go_back(); p.wait_for_selector('#omR'); openf(p, 31); ck('  근거만 남은 것 = 근거 쓰기부터', step(p) == 'y' and not leak(p, 31), leak(p, 31)); clean(p); c.close()


def t_done():
    """다 함 · 이미 고친 문항"""
    with Run() as R:
        c, p = start(R, db="T('O3').fix = Object.fromEntries([8,21,24,29,31,33,35,36,38].map(n => [n, { p: 1, e: 1, v: n === 29 ? [1, 1] : [1, 1, 1] }]))", go='oO3'); ck('하나 남음', '남은 1문항 다시 풀기' in txt(p, '#omR')); p.click('[data-o=fix]'); p.wait_for_timeout(300); walk(p, 40, 'x', False, stop='v'); ck('걸음이 남았으면 아직 다 한 것이 아님', not tr(p, 'O3')['done_at'] and '결과 보기' not in txt(p, '#omF'), tr(p, 'O3')['done_at']); walk(p, 40, 'x', False); ck('마지막 = «결과 보기»', '결과 보기' in txt(p, '#omF') and tr(p, 'O3')['done_at'], txt(p, '#omF')); p.click('[data-o=res]'); p.wait_for_selector('#omR'); t = txt(p, '#omR'); ck('다 함', '틀린 문항을 모두 다시 풀었어요.' in t and '확인 시험이 나와요' in t and p.locator('[data-o=fix]').count() == 0, t); shot(p, '22 다 함'); p.go_back(); p.wait_for_selector('.s1om'); goto(p, 'oall'); ck('목록에도 «다 했어요»', any('2025년 9월' in x and '다 했어요' in x for x in rows(p)), rows(p)); c.close()
        c, p = start(R, go='oO5'); openf(p, 22); t = txt(p); ck('고친 문항 = 근거 · 어휘 둘 · 정답 · 해설이 펴진 채', p.locator('.od-s.k').count() >= 1 and p.locator('.vl li').count() == 2 and p.locator('.omo.ok').count() == 1 and '정답은' in txt(p, '#omF') and p.locator('.od [role=button], .od .od-g').count() == 0, t); shot(p, '23 고친 문항', True); clean(p); c.close()


HOLD = "() => { const f = Lec.rpc; window.__hold = []; window.__slow = 0; Lec.rpc = function (a, b) { const r = f.apply(this, arguments); return b && b.p_d && (b.p_d.fix || b.p_d.stp) && window.__slow-- > 0 ? r.then(x => new Promise(ok => window.__hold.push(() => ok(x)))) : r; }; Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => window.__vis || 'visible' }); }"   # 서버는 바로 받고, 답만 늦게 옴
AWAY = "() => { window.__vis = 'hidden'; document.dispatchEvent(new Event('visibilitychange')); window.__vis = ''; document.dispatchEvent(new Event('visibilitychange')); }"   # 다른 앱에 갔다 옴


def t_late():
    """늦은 답 · 저장 실패: 걸음마다 끊김 → 다시 보내기 · 서버는 받았는데 답만 끊김 · 먼저 보낸 것의 답이 나중에 옴"""
    with Run() as R:
        c, p = start(R); net(p); goto(p, 'oO3'); openf(p, 24)
        def cut_(nm, act, nxt):   # 끊긴 채 누름 → 다시 보내기
            off(p, True); act(); s = step(p); t = txt(p, '#omF'); ck(nm + ' 끊김 = 알림 · 다시 보내기 · 다음 문항 · 정답은 안 보임', s == 'q' and '연결이 끊겼어요.' in t and '다시 보내기' in t and '다음 문항' in t and not leak(p, 24), (s, t, leak(p, 24))); ck(nm + ' 판면', *look(p)); p.click('[data-o=re]'); p.wait_for_timeout(300); ck('  아직 끊겨 있으면 다시 같은 알림', step(p) == 'q', step(p)); off(p, False); p.wait_for_timeout(200); p.click('[data-o=re]'); s = step(p); p.wait_for_timeout(100); ck('  이어지면 = 다음 걸음(%s)' % nxt, step(p) == nxt, step(p))
        cut_('한 곳 더', lambda: (pick(p, 24, 2), p.wait_for_timeout(380), spot(p, 24, 'k', 2, False)), 'v'); shot(p, '21 다시 고르다 끊김'); cut_('문장 뜻', lambda: (js(p, '[data-o=v0_0]'), js(p, '[data-o=v1_0]'), p.wait_for_timeout(380), js(p, '[data-o=t0]')), 'y'); cut_('근거', lambda: (p.fill('#omYt', '끊긴 채 쓴 근거'), p.click('[data-o=y1]')), 'end'); t = fixed(p, 24); ck('기록이 온전함', t == {'p': 2, 'e': 0, 'l': [], 'w': [0, 0], 'm': 0, 'g': '끊긴 채 쓴 근거', 'k': 4}, t); ck('받은 답에 정답이 샌 적 없음', not spill(p, 24)[1], spill(p, 24)); clean(p); c.close()
        # 걸음마다 끊긴 채 닫음 → 다시 열면 저절로 감
        c, p = start(R, go='oO3'); openf(p, 24)
        for nm, act, nxt in (('한 곳 더', lambda: (pick(p, 24, 2), p.wait_for_timeout(380), spot(p, 24, 'k', 2, False)), 'v'), ('문장 뜻', lambda: (js(p, '[data-o=v0_0]'), js(p, '[data-o=v1_0]'), p.wait_for_timeout(380), js(p, '[data-o=t0]')), 'y'), ('근거', lambda: (p.fill('#omYt', '닫힌 채 쓴 근거'), p.click('[data-o=y1]')), 'end')):
            off(p, True); act(); step(p); p.go_back(); p.wait_for_selector('#omR'); r = [x for x in rows(p) if x.startswith('24번')][0]; ck(nm + ' 끊긴 채 나감 = 결과에 «보내는 중» · 남은 수에서 뺌', '보내는 중' in r and '남은 7문항' in txt(p, '#omR'), (r, txt(p, '#omR'))); p.reload(); p.wait_for_selector('#omR'); p.wait_for_timeout(1100); openf(p, 24); ck('  다시 열면 저절로 가고 그다음 걸음부터(%s)' % nxt, step(p) == nxt, (step(p), fixed(p, 24)))
        ck('  쓴 글까지', fixed(p, 24)['g'] == '닫힌 채 쓴 근거', fixed(p, 24)); clean(p); c.close()
        # 서버는 받았는데 답만 끊김
        c, p = start(R, go='oO3'); openf(p, 24)
        for nm, col, act, nxt in (('한 곳 더', 'fix', lambda: (pick(p, 24, 2), p.wait_for_timeout(380), spot(p, 24, 'k', 2, False)), 'v'), ('문장 뜻', 'stp', lambda: (js(p, '[data-o=v0_0]'), js(p, '[data-o=v1_0]'), p.wait_for_timeout(380), js(p, '[data-o=t0]')), 'y'), ('근거', 'stp', lambda: (p.fill('#omYt', '답만 끊긴 근거'), p.click('[data-o=y1]')), 'end')):
            lose(p, col); act(); s = step(p); p.click('[data-o=re]'); p.wait_for_timeout(250); ck(nm + ' 답만 끊김 → 다시 보내기 = 한 번만 적히고 이어짐', s == 'q' and step(p) == nxt, (s, step(p), fixed(p, 24)))
        ck('  기록', fixed(p, 24) == {'p': 2, 'e': 0, 'l': [], 'w': [0, 0], 'm': 0, 'g': '답만 끊긴 근거', 'k': 4}, fixed(p, 24)); clean(p); c.close()
def t_late2():
    """먼저 보낸 것의 답이 나중에 옴: 지난 걸음으로 되돌아가지 않음"""
    with Run() as R:
        c, p = start(R, go='oO3'); p.evaluate(HOLD); openf(p, 24); p.evaluate("() => { window.__slow = 1; }"); pick(p, 24, 2); p.wait_for_timeout(380); spot(p, 24, 'k', 2, False); p.wait_for_timeout(300); ck('답이 늦는 동안 = 보내는 중 · 아무것도 안 새어 나옴', p.evaluate(STEP) == 'q' and '보내는 중' in txt(p, '#omF') and not leak(p, 24), txt(p, '#omF')); p.evaluate(AWAY); s = step(p); ck('다른 앱에 갔다 오면 다시 보내 이어짐', s == 'v', s)
        js(p, '[data-o=v0_1]'); js(p, '[data-o=v1_0]'); p.wait_for_timeout(200); p.evaluate(AWAY); p.wait_for_timeout(300); s = step(p); ck('어휘에서 끝남(늦은 답은 아직 안 옴)', s == 'end' and why_(p) == '어휘 핵심 어휘 모름', (s, why_(p))); p.evaluate("() => window.__hold.shift()()"); p.wait_for_timeout(600); s = p.evaluate(STEP); ck('늦게 온 첫 답 = 끝난 문항을 되돌리지 않음', s == 'end' and '정답은' in txt(p, '#omF'), (s, txt(p, '#omF')[:120])); ck('  결과의 줄도 «정답 봄»', (p.go_back(), p.wait_for_selector('#omR'), [x for x in rows(p) if x.startswith('24번')][0].endswith('정답 봄'))[-1], rows(p)[2]); clean(p); c.close()
        # 다음 문항으로 넘어간 뒤에 앞 문항의 늦은 답
        c, p = start(R, go='oO3'); p.evaluate(HOLD); openf(p, 35); p.evaluate("() => { window.__slow = 1; }"); pick(p, 35); p.wait_for_timeout(380); spot(p, 35, 'k', 0, True); p.wait_for_timeout(200); p.go_back(); p.wait_for_selector('#omR'); openf(p, 36); pick(p, 36); p.wait_for_timeout(380); spot(p, 36, 'b', ans(p, 36)[0], True); p.wait_for_timeout(200); p.evaluate(AWAY); s = step(p); ck('둘째 문항이 먼저 끝남', s == 'end' and '36번' in txt(p, '#omH'), s); p.evaluate("() => window.__hold.shift()()"); p.wait_for_timeout(600); ck('첫 문항의 늦은 답 = 지금 보던 문항을 안 바꿈', p.evaluate(STEP) == 'end' and '36번' in txt(p, '#omH'), txt(p, '#omH')); p.go_back(); p.wait_for_selector('#omR'); t = txt(p, '#omR'); ck('  남은 수가 맞음(여덟에서 둘을 뺀 여섯)', '남은 6문항' in t and sum('남음' in x for x in rows(p)) == 6, (t, rows(p))); p.click('[data-o=fix]'); p.wait_for_timeout(300); ck('  «다시 풀기» = 아직 안 푼 문항으로', p.evaluate(STEP) == 'r' and '24번' in txt(p, '#omH'), (p.evaluate(STEP), txt(p, '#omH'))); clean(p); c.close()
        # 카드를 받은 뒤에 서버의 카드에 물을 것이 새로 생김(자료를 나중에 올림)
        c, p = start(R); p.evaluate("() => { const f = LecMock.rpc; LecMock.rpc = function (n) { const g = x => { if (n === 'lec_omr_open' && x && x.q && !window.__full) for (const k in x.q) ['kn', 'kv', 'km', 'gl'].forEach(y => delete x.q[k][y]); return x; }, r = f.apply(this, arguments); return r && r.then ? r.then(g) : g(r); }; }"); goto(p, 'oO3'); openf(p, 24); p.wait_for_timeout(100); ck('뜻 풀이가 없는 카드 = 안내도 어휘 자리도 없음', '모르는 어휘' not in txt(p, '#omFb') and p.locator('.od-g').count() == 0); p.evaluate('() => { window.__full = 1; }'); pick(p, 24, 2); p.wait_for_timeout(380); spot(p, 24, 'k', 2, False); p.wait_for_timeout(900); s = p.evaluate(STEP) if p.locator('#omF').count() else '결과'; ck('옛 카드를 들고 있는데 서버가 «이어서» = 새 자료로 다시 받아 멈추지 않음', s not in ('q', '') and not p._er, (s, txt(p, '.omw')[:200], p._er))
        openf(p, 24) if s == '결과' else None; ck('  어휘의 뜻부터 이어짐', step(p) == 'v' and not leak(p, 24), (step(p), leak(p, 24))); st, x = walk(p, 24, 'x', False); ck('  끝까지', st[-1] == 'end' and fixed(p, 24)['w'] == [0, 0], (st, fixed(p, 24))); clean(p); c.close()


def t_oldsv():
    """옛 서버(카드에 뜻이 없고, 다시 고르면 그 자리에서 끝, 까닭 없음): 멈추지 않고 끝까지"""
    OLD = "() => { const Q = LecMock.omr.Q; for (const r in Q) for (const n in Q[r]) ['gl', 'kn', 'kv', 'km', 'ol', 'fs'].forEach(k => delete Q[r][n].j[k]); const f = LecMock.rpc; LecMock.rpc = function () { const g = x => { if (x && x.fx) for (const n in x.fx) { const y = x.fx[n]; if (y) { ['l', 'w', 'm', 'c'].forEach(k => delete y[k]); if (y.v === undefined) y.v = null; } } return x; }, r = f.apply(this, arguments); return r && r.then ? r.then(g) : g(r); }; }"
    with Run() as R:
        c, p = start(R); p.evaluate(OLD); goto(p, 'oO3'); ck('결과가 열림', len(rows(p)) == 10, rows(p))
        for no, a, s in ((24, 'x', False), (31, 'a', True), (36, 'x', False), (38, 'x', True), (40, 0, True), (35, 'a', False)): openf(p, no); st, x = walk(p, no, a, s); t = txt(p, '#omF'); ck('%d번 옛 서버 = 두 번 누르면 끝 · 정답과 해설 · 막힌 곳 줄 없음' % no, len(st) == 3 - (no == 36 and a == 0) and st[-1] == 'end' and ('맞았어요' in t) == (a == 'a') and p.locator('.wy').count() == 0 and '모르는 어휘를 누르면' not in txt(p), (st, t)); ck('  판면', *look(p)); p.go_back(); p.wait_for_selector('#omR')
        openf(p, 29); s, x = walk(p, 29, 'x'); ck('29번 옛 서버 = 어법 세 걸음', s == ['r', 'f', 'p', 'end'], s); p.go_back(); p.wait_for_selector('#omR'); openf(p, 21); ck('전에 고친 것도 열림', step(p) == 'end'); clean(p); c.close()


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


# 모두 맞게: P(과제 이름) = 그 과제의 답을 모두 정답으로(처음이면 푸는 중으로 만듦) → 시도
PF = "const P = i => { const q = d.om.omr.find(x => x.id === o.ids[i]), k = d.om.key.find(k => k.id === q.key), f = v => q.nos.map(() => v); let t = T(i); if (!t) { t = d.om.tr[q.id + '|" + HN + "'] = JSON.parse(JSON.stringify(T('O2'))); t.flag = f(0); t.at = f(60); t.lp = f(-1); } t.pick = q.nos.map(x => +k.ans[x - k.no1][0] || 1); return t; }; "
GO = """() => { const e = [...document.querySelectorAll('.bd.gd .ce:not(.sk) .v')], a = e.map(x => x.getAnimations()[0]).filter(Boolean).map(x => x.effect.getComputedTiming()), g = document.querySelector('.celg'), h = g && g.getAnimations()[0], f = e.map(x => getComputedStyle(x).backgroundImage !== 'none');
 return { n: e.length, fill: f.filter(Boolean).length, line: document.querySelectorAll('.bd.gd .ce.fl .v').length, a: a.length, up: a.every((x, i) => !i || x.delay >= a[i - 1].delay), end: a.length ? Math.max(...a.map(x => x.delay + x.duration)) : 0, bulb: h ? h.effect.getComputedTiming().delay : -1 }; }"""


def fin(p, i):   # 채점하기까지
    goto(p, 'o' + i); free(p); p.click('[data-o=end]'); p.wait_for_selector('[data-o=endy]'); free(p); p.click('[data-o=endy]'); p.wait_for_selector('#omR')


def t_cel():
    """모두 맞힌 그 순간: 점수판 · 차례로 차는 금색 · 물고기 장면은 하루 처음 한 번 · 다시 열면 멈춘 그림 · 틀린 문항을 모두 고친 순간에도 하루 처음 한 번(따로 셈) · 시간을 넘긴 때는 없음"""
    html = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'class.html'), encoding='utf-8').read(); ck('장면을 켬', html.count('var OMR_CEL = true;') == 1)
    with Run() as R:
        c, p = start(R, db=PF + "P('O2'); P('O1'); T('O3').fix = Object.fromEntries([8,21,24,29,31,33,35,36,38].map(n => [n, { p: +d.om.key.find(k => k.id === d.om.omr.find(x => x.id === o.ids.O3).key).ans[n - 1][0], e: 1, v: n === 29 ? [1, 1] : [1, 1, 1] }]))"); im = []; p.on('request', lambda r: im.append(r.url) if 'gd.webp' in r.url else None)
        goto(p, 'oO2'); free(p); ck('푸는 동안에는 숫자 그림을 안 받음', not im, im); p.click('[data-o=end]'); p.wait_for_selector('[data-o=endy]'); p.wait_for_timeout(500); ck('채점하기를 물을 때 한 번 받아 둠', len(im) == 1, im); free(p); p.click('[data-o=endy]'); p.wait_for_selector('#omR'); g = p.evaluate(GO); y0 = p.evaluate("() => document.querySelector('#omR').getBoundingClientRect().top"); t = txt(p, '#omR')
        ck('점수판 = 시험 이름 · 숫자 · 한마디 · 걸린 시간', t == '2026년 9월 고1 모의고사 독해 | 28문항 중 28문항 맞음 | 2 | 8 | / 28 | 모두 맞았어요 | 13분 걸렸어요', t); ck('제목은 하나 = 모두 맞았어요', p.evaluate("() => [...document.querySelectorAll('.omw h1')].map(e => e.textContent)") == ['모두 맞았어요']); ck('금색 막대 · 되풀이한 점수 없음', p.locator('.omw .bar').count() == 0 and '28 / 28 맞음' not in txt(p), txt(p)[:300])
        ck('번호가 차례로 참 · 1.8초 안', g['a'] == g['n'] == 28 and g['up'] and g['end'] <= 1800, g); ck('헷갈린 문항만 테두리', g['fill'] == 26 and g['line'] == 2 and '테두리만 금색 = 헷갈린 문항' in txt(p), g); ck('마지막 번호가 찰 때 전구가 켜짐', p.locator('.omw .cel-lis').count() == 1 and g['bulb'] == 1260, g); ck('숫자 = 그림', p.locator('.dg.im i').count() == 2)
        ck('차례 = 점수판 · 내 답 · 맞혔지만 헷갈린 문항', p.evaluate("() => [...document.querySelectorAll('.omw h1, .omw h2')].map(e => e.textContent)") == ['모두 맞았어요', '내 답', '맞혔지만 헷갈린 문항']); p.wait_for_timeout(2200); shot(p, '30 모두 맞음', True); x = p.evaluate(AUD); ck('장면과 함께 판면', x['ov'] == 0 and not x['small'] and not x['lo'], x); ck('장면이 와도 카드가 안 움직임', abs(p.evaluate("() => document.querySelector('#omR').getBoundingClientRect().top") - y0) < 1)
        ck('점수판 글자와 뒤로 단추를 안 가림', p.evaluate("() => { const a = document.querySelector('.cel-lis .celf img').getBoundingClientRect(); return [...document.querySelectorAll('#omR .rl, #omR h1, .omw .backb')].every(e => { const b = e.getBoundingClientRect(); return a.right <= b.left + 1 || a.left >= b.right - 1 || a.bottom <= b.top + 1 || a.top >= b.bottom - 1; }); }"))
        p.go_back(); p.wait_for_selector('.s1om'); goto(p, 'oO2'); g = p.evaluate(GO); ck('다시 열면 초록과 금색 그대로 · 장면과 움직임은 없음', p.locator('#omR.pfc .dg.im').count() == 1 and g['a'] == 0 and g['fill'] == 26 and p.locator('.omw .cel').count() == 0, g); shot(p, '31 다시 엶')
        p.go_back(); p.wait_for_selector('.s1om'); fin(p, 'O1'); g = p.evaluate(GO); t = txt(p, '#omR'); ck('같은 날 둘째 = 금색은 차고 장면은 없음', g['a'] == 45 and g['end'] <= 1800 and p.locator('.omw .cel').count() == 0, g); ck('점수가 있는 시험 = 100점 · 1등급', re.search(r'100점 \| 1 \| 0 \| 0 \| 점 \| 모두 맞았어요 \| 1등급', t), t); shot(p, '32 100점', True)
        p.go_back(); p.wait_for_selector('.s1om'); goto(p, 'oO3'); js(p, '[data-o=f40]'); p.wait_for_timeout(300); walk(p, 40); p.click('[data-o=res]'); p.wait_for_selector('#omR'); ck('같은 날 틀린 문항을 모두 고침 = 보통 점수판에 장면(따로 셈)', p.locator('#omR.pfc, .bd.gd').count() == 0 and p.locator('.omw .cel-lis').count() == 1 and '틀린 문항을 모두 다시 풀었어요.' in txt(p, '#omR'), txt(p, '#omR')); clean(p); c.close()
        # 모두 고친 순간 = 장면 하루 한 번 · 먼저 고친 날에도 모두 맞힌 장면이 남음 · 시간을 넘겨 다 맞힘 = 보통 점수판
        FX = "T('O3').fix = Object.fromEntries([8,21,24,29,31,33,35,36,38].map(n => [n, { p: +d.om.key.find(k => k.id === d.om.omr.find(x => x.id === o.ids.O3).key).ans[n - 1][0], e: 1, v: n === 29 ? [1, 1] : [1, 1, 1] }])); "
        BULB = "() => { const g = document.querySelector('.omw .celg'), a = g && g.getAnimations()[0]; return a ? a.effect.getComputedTiming().delay : null; }"
        MK = "() => { const m = JSON.parse(localStorage.getItem('lec-cel') || '{}').m || {}, k = Object.keys(m)[0]; return k ? Object.keys(m[k]).sort().join('') : ''; }"
        c, p = start(R, db=FX + PF + "P('O1'); const t = P('O2'); t.used = 3000; t.at[27] = 2950", go='oO3')
        js(p, '[data-o=f40]'); p.wait_for_timeout(300); walk(p, 40); ck('고치는 화면에는 장면이 없음', p.locator('.omw .cel').count() == 0); p.click('[data-o=res]'); p.wait_for_selector('#omR'); b = p.evaluate(BULB); ck('이미 채점한 과제를 다시 열어 모두 고침 = 장면이 움직이며 나옴', p.locator('.omw .cel-lis').count() == 1 and b == 760, b); ck('맨 위에서 시작', p.evaluate('scrollY') == 0); p.wait_for_timeout(2300); x = p.evaluate(AUD); ck('장면과 함께 판면', x['ov'] == 0 and not x['small'] and not x['lo'], x); shot(p, '33 모두 고침')
        ck('뒤로 단추와 시험 이름을 안 가림', p.evaluate("() => { const a = document.querySelector('.cel-lis .celf img').getBoundingClientRect(); return [...document.querySelectorAll('#omH, .omw .backb')].every(e => { const b = e.getBoundingClientRect(); return a.right <= b.left + 1 || a.left >= b.right - 1 || a.bottom <= b.top + 1 || a.top >= b.bottom - 1; }); }")); ck('본 표시 = 고침 칸만', p.evaluate(MK) == 'r', p.evaluate(MK))
        p.go_back(); p.wait_for_selector('.s1om'); goto(p, 'oO3'); ck('다시 열면 장면 없음', p.locator('.omw .cel').count() == 0); p.go_back(); p.wait_for_selector('.s1om'); fin(p, 'O2'); t = txt(p, '#omR'); ck('시간을 넘겨 다 맞힘 = 두 숫자 그대로 · 장면과 금색 없음', p.locator('#omR.pfc, .omw .cel, .bd.gd').count() == 0 and re.search(r'48분 안에 \| 27 ?/ 28', t), t)
        p.go_back(); p.wait_for_selector('.s1om'); fin(p, 'O1'); ck('먼저 고친 날에도 모두 맞힌 장면이 나옴', p.locator('.omw .cel-lis').count() == 1 and p.locator('#omR.pfc').count() == 1 and p.evaluate(BULB) == 1260 and p.evaluate(MK) == 'or', (p.evaluate(BULB), p.evaluate(MK))); clean(p); c.close()
        # 하나라도 못 고치고 정답을 봄 = 장면 없음
        c, p = start(R, db=FX, go='oO3'); js(p, '[data-o=f40]'); p.wait_for_timeout(300); walk(p, 40, 'x', False); p.click('[data-o=res]'); p.wait_for_selector('#omR'); ck('정답을 본 문항이 있으면 장면 없음', p.locator('.omw .cel').count() == 0 and any('40번' in x and '정답 봄' in x for x in rows(p)), rows(p)); clean(p); c.close()
        # 다른 과제에서 오늘 이미 본 날
        c, p = start(R, db=FX, go='oO3'); js(p, '[data-o=f40]'); p.wait_for_timeout(300); walk(p, 40); p.click('[data-o=res]'); p.wait_for_selector('#omR'); p.evaluate("() => { const o = JSON.parse(localStorage.getItem('lec-cel')); Object.keys(o.m).forEach(k => { o.m[k].r = 'other'; }); localStorage.setItem('lec-cel', JSON.stringify(o)); const d = LecMock.db(); delete d.om.tr[LecMock.omr.ids.O3 + '|" + HN + "'].fix[40]; LecMock.save(d); }"); p.reload(); p.wait_for_selector('#omR'); p.wait_for_timeout(900); js(p, '[data-o=f40]'); p.wait_for_timeout(300); walk(p, 40); p.click('[data-o=res]'); p.wait_for_selector('#omR'); ck('오늘 다른 과제에서 이미 봤으면 장면 없음', p.locator('.omw .cel').count() == 0 and '모두 다시 풀었어요' in txt(p, '#omR')); clean(p); c.close()
        # 답이 오기 전에 결과로 돌아온 때 · 움직임 줄이기
        c, p = start(R, db=FX, go='oO3'); js(p, '[data-o=f40]'); p.wait_for_timeout(300); pick(p, 40); w = 'k' if step(p) == 'k' else ''
        p.evaluate(HOLD); p.evaluate("() => { window.__slow = 1; }"); spot(p, 40, 'k', ans(p, 40)[0]); p.wait_for_timeout(150); p.go_back(); p.wait_for_selector('#omR'); n0 = p.locator('.omw .cel').count(); p.evaluate("() => window.__hold.shift()()"); p.wait_for_selector('.omw .cel-lis', timeout=5000); b = p.evaluate(BULB); ck('보내는 사이 결과로 돌아옴 = 답이 온 때에 장면이 움직이며 나옴', w == 'k' and n0 == 0 and b == 760, (w, n0, b)); clean(p); c.close()
        c, p = start(R, db=FX, go='oO3'); p.emulate_media(reduced_motion='reduce'); js(p, '[data-o=f40]'); p.wait_for_timeout(300); walk(p, 40); p.click('[data-o=res]'); p.wait_for_selector('#omR'); ck('움직임 줄이기 = 멈춘 그림', p.locator('.omw .cel-lis').count() == 1 and p.evaluate(BULB) is None); clean(p); c.close()


def t_gold():
    """금색 점수판: 크기 · 어둡게 · 숫자 그림을 못 받은 때 · 움직임 줄이기 · 채점하지 않은 문항"""
    f = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'class-k3', 'gd.webp'); b = open(f, 'rb').read(); ck('숫자 그림 = 120KB 안 · 뒤가 비침', len(b) < 120000 and b[:4] == b'RIFF' and b[8:12] == b'WEBP' and (b[12:16] == b'VP8X' and b[20] & 16 or b[12:16] == b'VP8L'), len(b))
    IN = "() => { const q = s => document.querySelector(s).getBoundingClientRect(), a = q('#omR'), d = q('.dg'), n = q('.pfn small'), z = q('.dg i'); return { l: d.left - a.left, r: a.right - n.right, c: Math.abs((d.left + n.right) / 2 - (a.left + a.right) / 2), h: Math.round(z.height) }; }"
    with Run() as R:
        c, p = start(R, db=PF + "P('O2'); P('O1')"); fin(p, 'O1'); p.go_back(); p.wait_for_selector('.s1om'); fin(p, 'O2')
        for k in ('O2', 'O1'):
            if k == 'O1': p.go_back(); p.wait_for_selector('.s1om'); goto(p, 'oO1')
            for w, h in ((320, 568), (360, 740), (375, 667), (430, 932), (768, 1024), (844, 390), (1280, 800)):
                p.set_viewport_size({'width': w, 'height': h}); p.wait_for_timeout(180); x = p.evaluate(AUD); y = p.evaluate(IN); ck('%s %dx%d 넘침 없음 · 가운데' % ({'O2': '28문항', 'O1': '100점'}[k], w, h), x['ov'] == 0 and not x['small'] and not x['lo'] and y['l'] > 14 and y['r'] > 14 and y['c'] < 4, (x, y)); shot(p, '33 %s %dx%d' % (k, w, h))
            p.set_viewport_size({'width': 390, 'height': 844})
        clean(p); c.close()
        c, p = start(R, dark=True, db=PF + "P('O2')"); fin(p, 'O2'); p.wait_for_timeout(2200); x = p.evaluate(AUD); ck('어둡게 = 넘침 없음 · 글자 또렷', x['ov'] == 0 and not x['lo'], x); shot(p, '34 어둡게', True); clean(p); c.close()
        c, p = start(R, db=PF + "P('O2')"); c.route('**/gd.webp*', lambda r: r.abort()); p.emulate_media(reduced_motion='reduce'); fin(p, 'O2'); p.wait_for_timeout(400); g = p.evaluate(GO); x = p.evaluate(AUD); y = p.evaluate(IN)
        ck('숫자 그림을 못 받음 = 금색 글자 숫자로 같은 자리', p.locator('.dg').count() == 1 and p.locator('.dg.im').count() == 0 and txt(p, '.dg') == '2 | 8' and not x['lo'] and 100 < y['h'] < 124, (txt(p, '.dg'), x, y)); ck('움직임 줄이기 = 처음부터 다 찬 멈춘 그림', g['a'] == 0 and g['fill'] == 26 and g['bulb'] == -1 and p.locator('.omw .cel-lis').count() == 1, g); shot(p, '35 그림 없이'); ck('화면 오류 없음', not p._er, p._er); c.close()
        c, p = start(R, db=PF + "const t = P('O2'), k = d.om.key.find(k => k.id === d.om.omr.find(x => x.id === o.ids.O2).key); k.ans[30 - k.no1] = null"); fin(p, 'O2'); n = p.evaluate("() => { const e = document.querySelectorAll('.bd.gd .ce.sk .v'); return [e.length, e.length && e[0].textContent, e.length && getComputedStyle(e[0]).backgroundImage]; }"); ck('채점하지 않은 문항은 금색이 아님', n[0] == 1 and n[1] == '–' and n[2] == 'none' and '27문항 중 27문항 맞음' in txt(p, '#omR'), (n, txt(p, '#omR'))); clean(p); c.close()


STATES = [('시작 전', 'oO1', None), ('푸는 중', 'oO2', None), ('멈춤', 'oO2', '#omP'), ('비운 문항', 'oO2', '[data-o=end]'), ('결과', 'oO3', None), ('다시 고르기', 'oO3', 24), ('빈칸', 'oO3', 31), ('순서', 'oO3', 36), ('넣기', 'oO3', 38), ('어법', 'oO3', 29), ('무관', 'oO3', 35),
          ('요약', 'oO3', 40), ('고친 문항', 'oO3', 21), ('듣기 문항', 'oO3', 8), ('어휘 뜻', 'oO3', 24, 'g'), ('한 곳 더', 'oO3', 24, 'k'), ('순서 이어 주는 말', 'oO3', 36, 'b'), ('넣기 이어 주는 말', 'oO3', 38, 'w'), ('어휘 둘', 'oO3', 24, 'v'), ('문장 뜻', 'oO3', 24, 't'), ('근거 쓰기', 'oO3', 24, 'y'), ('쓴 뒤', 'oO3', 24, 'end'), ('어휘에서 끝', 'oO3', 24, 'g5'), ('바른 꼴', 'oO3', 29, 'f'), ('까닭', 'oO3', 29, 'p'), ('어법 끝', 'oO3', 29, 'end'),
          ('다 함', 'oO4', None), ('확인 시험 전', 'cO3', None), ('확인 시험', 'cO5', None), ('목록', 'oall', None)]


def deep(p, no, m):   # 그 걸음까지
    if m == 'g': tapw(p, 'license')
    elif m == 'g5': walk(p, no, 'x', False, tap=('gardener', 'branches', 'license', 'plate', 'price'), say=False)
    else: walk(p, no, 'a' if no == 29 else 'x', False, stop=m, say=False)
    p.wait_for_timeout(400); s = p.evaluate(STEP); ck('%d번 그 걸음에 닿음 ' % no + m, s == {'g': 'r', 'g5': 'end'}.get(m, m), s)


def states(R, w, h, dark=False, tag='', want=None, few=False):
    c, p = start(R, w, h, dark=dark, db="T('O3').flag[13] = 1"); x = p.evaluate(AUD); ck('%d%s 첫 화면 칸' % (w, tag), x['ov'] == 0 and not x['small'] and not x['lo'], x)
    if want is not None: p.locator('.s1om').scroll_into_view_if_needed(); shot(p, want + ' 첫 화면')
    for n, g, k, *m in STATES:
        if few and n not in ('푸는 중', '결과', '다시 고르기', '어휘 뜻', '어휘 둘', '근거 쓰기', '쓴 뒤', '확인 시험'): continue
        fresh(p); p.evaluate("() => Object.keys(localStorage).filter(k => /omr0/.test(k)).forEach(k => localStorage.removeItem(k))"); srv(p, "if (%d !== 21) delete T('O3').fix[%d]" % (k, k)) if isinstance(k, int) else None; goto(p, g)   # 앞에서 한 것은 비우고
        if isinstance(k, int): openf(p, k); p.wait_for_timeout(250)
        elif k: js(p, k); p.wait_for_timeout(250)
        if m: deep(p, k, m[0])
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
        c, p = start(R, go='oO1'); p.click('[data-o=s1]'); p.wait_for_selector('#omT'); a = p.evaluate("() => { const b = document.querySelector('#omB'); return b.scrollHeight - b.clientHeight; }"); ck('웹킷 = 한 화면', a <= 0, a); [dig(p, v) for v in (3, 1, 4)]; p.wait_for_timeout(1700); ck('웹킷 = 누르기 · 저장', tr(p)['pick'][:3] == [3, 1, 4], tr(p)['pick'][:4]); p.go_back(); p.wait_for_selector('.s1om'); goto(p, 'oO3'); openf(p, 24); s, a = walk(p, 24, 'x', False); ck('웹킷 = 오답 한 문항(근거 쓰기까지)', s[-2:] == ['y', 'end'] and fixed(p, 24) == a, (s, fixed(p, 24))); clean(p, '웹킷'); c.close()


ALL = {'첫줄': t_first, '칸': t_tile, '헷갈림': t_flag, '쓰기': t_write, '쓰기둘': t_write2, '자판': t_kbd, '두번': t_dbl, '양쪽': t_even, '시작': t_start, '풀기': t_go, '시계': t_clock, '닫았다': t_reopen, '끊김': t_off, '채점': t_grade, '엇갈림': t_cross, '결과': t_res, '오답': t_fix, '걸음': t_deep, '어휘누르기': t_tap, '막힌곳': t_why, '막힌곳둘': t_why2, '칠한문장': t_vis, '늦은답': t_late, '늦은답둘': t_late2, '옛다시풀기': t_oldsv, '어법': t_gram, '카드없음': t_nocard, '이어서': t_resume, '다함': t_done, '확인': t_chk, '종이': t_paper, '주소': t_addr, '알림': t_alert, '옛서버': t_old, '장면': t_cel, '금색': t_gold, '꼴': t_look, '꼴어둠': t_dark, '폭': t_wide, '웹킷': t_webkit}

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
