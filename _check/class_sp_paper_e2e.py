# -*- coding: utf-8 -*-
# class-admin.html «인쇄» 창(class-paper-t.js · class-paper.js) 시험 — Playwright · Chromium · 흉내 서버 ?demo=1
# 실행: python _check/class_sp_paper_e2e.py [open pick multi hand order names wrong phone tune title pref keys err print lay]   (없으면 모두)
#   저장소 뿌리를 class_serve 로 띄움(HIS_CLASS_PORT · HIS_CLASS_OUT) · 종이의 겹침과 넘침은 class_sp_paper_fit.py 가 따로 봄
#   인쇄 = 새 창에 쓴 글을 그대로 PDF 로 떠서 쪽 수 · A4 크기 · 빈 쪽 · 찍힌 글을 봄
# 세트 · 어휘 · 문장 · 이름은 모두 지어낸 것
import math, os, re, sys, time, traceback
import fitz
from playwright.sync_api import sync_playwright

sys.dont_write_bytecode = True
from class_serve import Serve, ORIGIN, out, yt_img

sys.stdout.reconfigure(encoding='utf-8')
BASE = ORIGIN + '/class-admin.html'
SV, SU, SR = ['5e710000-0000-4000-8000-00000000000%d' % i for i in (1, 2, 3)]
X1, X2, X3 = ['5e71ffff-0000-4000-8000-00000000000%d' % i for i in (1, 2, 3)]
ONLY = set(sys.argv[1:])
RES = []
NO_OUT = ['--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1', '--proxy-server=http://127.0.0.1:9', '--proxy-bypass-list=127.0.0.1']


def check(tag, name, cond, detail=''):
    RES.append((bool(cond), tag, name))
    if not cond:
        print('  틀림 [%s] %s :: %s' % (tag, name, str(detail)[:500]))


# 세트 셋을 더함: X1 = 어휘(앞 10개가 SV 와 같음 + 새 20개 · 시험 12문항) · X2 = 어휘 130개 · X3 = 다른 반만 보는 어휘 5개
#   __hold = 기다리게 할 함수 · __fail = {함수: 답}
SPY = r"""
(function () {
  var v, X1 = '%s', X2 = '%s', X3 = '%s', SV = '%s';
  window.__fail = {}; window.__rpc = []; window.__prints = 0; window.__urls = [];
  function w(p, n) { var o = [], i; for (i = 0; i < n; i += 1) o.push({ k: p + i, n: String(i + 1), w: p + 'word' + String.fromCharCode(97 + i %% 26) + (i > 25 ? 'x' + Math.floor(i / 26) : ''), m: '지은 뜻 ' + p + (i + 1) }); return o; }
  Object.defineProperty(window, 'LecMock', { configurable: true, get: function () { return v; }, set: function (x) {
    v = x;
    var st = x && x.staff, f;
    if (!st || !st.rpc || st.__spy) return;
    var cl = st.classes;   /* 둘째 반을 쓰는 검사에서는 이바다가 두 반에 다님 */
    st.classes = function () { return Promise.resolve(cl.apply(st, arguments)).then(function (r) { var o; if (window.__more !== 'c-g2b') return r; o = JSON.parse(JSON.stringify(r)); o[1].students.push(o[0].students[1]); return o; }); };
    f = st.rpc; st.__spy = 1;
    st.rpc = function (fn, a) {
      var self = this;
      window.__rpc.push(fn);
      if (window.__fail[fn] === 'net') return Promise.reject({ message: 'network' });
      if (window.__fail[fn]) return Promise.resolve(window.__fail[fn]);
      if (fn === 'lec_set_list_staff' && window.__more) return Promise.resolve(f.call(self, fn, a)).then(function (r) {
        var d = r && r.data ? r.data : r, s = d.items.filter(function (y) { return y.id === SV; })[0], c = window.__more;
        function mk(id, t, n, tn, cls) { var o = JSON.parse(JSON.stringify(s)); o.id = id; o.title = t; o.n = n; o.test_n = tn; if (cls) o.class_ids = cls; return o; }
        d.items = d.items.concat([mk(X1, '겹치는 어휘', 30, 12), mk(X2, '긴 어휘', 130, null), mk(X3, '다른 반 어휘', 5, null, [c])]);
        return r;
      });
      if (fn === 'lec_set_get' && [X1, X2, X3].indexOf(a.p_set) >= 0) return Promise.resolve(f.call(self, fn, { p_set: SV })).then(function (r) {
        var o = JSON.parse(JSON.stringify(r)), d = o.data ? o.data : o;
        d.set.id = a.p_set;
        d.set.items = a.p_set === X1 ? d.set.items.slice(0, 10).map(function (y, i) { y.n = String(i + 1); return y; }).concat(w('q', 30).slice(10)) : a.p_set === X2 ? w('z', 130) : w('t', 5);
        d.set.test_n = a.p_set === X1 ? 12 : null; d.set.title = a.p_set === X1 ? '겹치는 어휘' : a.p_set === X2 ? '긴 어휘' : '다른 반 어휘';
        return o;
      });
      return f.apply(self, arguments);
    };
  } });
})();
""" % (X1, X2, X3, SV)


class G:
    def __init__(self, page):
        self.p = page

    def js(self, s, a=None):
        return self.p.evaluate(s, a)

    def wait(self, s, a=None, t=8000):
        self.p.wait_for_function(s, arg=a, timeout=t)

    def home(self, more=None, clean=True):
        p = self.p
        p.goto(BASE + '?demo=1')
        p.wait_for_selector('nav.tabs', timeout=20000)
        if clean:
            self.js("() => localStorage.removeItem('hc-paper')")
        if more:
            p.add_init_script('window.__more = %r;' % more)
            p.goto(BASE + '?demo=1')
            p.wait_for_selector('nav.tabs', timeout=20000)
        self.js("() => document.querySelector('nav.tabs [data-act=tab][data-v=set]').click()")
        p.wait_for_selector('.lp-hd [data-act=ptOpen]')

    def open(self, sel='.lp-hd [data-act=ptOpen]'):
        self.js("s => document.querySelector(s).click()", sel)
        self.p.wait_for_selector('#pt .q-pr h4', timeout=15000)

    def pick(self, *ids):
        for i in ids:
            self.js("k => document.querySelector('#pt [data-i=pk][data-v=\"' + k + '\"]').click()", i if ':' in i else 's:' + i)
        self.done()

    def two(self, i):
        """반 고르는 칸의 [지금 반, 다른 반]"""
        return self.js("i => { var e = document.querySelector('#pt [data-i=' + i + ']'); return e ? [e.value].concat(Array.from(e.options).map(function (o) { return o.value; }).filter(function (v) { return v !== e.value; })) : []; }", i)

    def to(self, i, v):
        self.p.select_option('#pt [data-i=%s]' % i, v); time.sleep(.4); self.done()

    def done(self):
        """셈이 끝날 때까지(문항을 다 읽고 · 장 수가 나옴)"""
        time.sleep(.25)
        self.wait("() => { var g = document.querySelector('#pt .q-go'); return g && (/장$/.test(g.textContent) || g.getAttribute('aria-disabled') === 'true') && !/불러오는/.test(document.querySelector('#pt .q-pm').textContent); }", t=20000)

    def act(self, p, v=None):
        self.js("a => { var e = document.querySelectorAll('#pt [data-p=' + a[0] + ']'), i; for (i = 0; i < e.length; i += 1) if (a[1] === null || e[i].getAttribute('data-v') === a[1]) { e[i].click(); return; } throw new Error('없음 ' + a); }", [p, v])
        self.done()

    def fill(self, i, v, val):
        s = '#pt [data-i=%s]' % i + ('[data-v="%s"]' % v if v else '')
        self.p.fill(s, val)
        self.js("s => document.querySelector(s).dispatchEvent(new Event('change', { bubbles: true }))", s)
        self.done()

    def tx(self, s):
        return self.js("s => { var e = document.querySelector(s); return e ? e.textContent.replace(/\\s+/g, ' ').trim() : null; }", s)

    def paper(self):
        return self.js("() => Array.from(document.querySelectorAll('#pt .q-pp text')).map(function (e) { return e.textContent; })")

    def go(self):
        return self.tx('#pt .q-go')

    def cb(self, i, v):
        self.js("a => document.querySelector('#pt [data-i=' + a[0] + '][data-v=\"' + a[1] + '\"]').click()", [i, v])
        self.done()

    def pdf(self, nm):
        with self.p.context.expect_page() as w:
            self.js("() => document.querySelector('#pt [data-p=go]').click()")
        q = w.value
        q.wait_for_load_state()
        q.wait_for_function("() => window.__prints > 0", timeout=15000)
        ft = q.evaluate("() => Array.from(document.fonts).filter(function (f) { return f.status === 'loaded'; }).length")
        pages = q.evaluate("() => document.querySelectorAll('.pg').length")
        f = out('sp_%s.pdf' % nm)
        q.pdf(path=f, prefer_css_page_size=True, print_background=True)
        q.close()
        d = fitz.open(f)
        r = {'n': d.page_count, 'el': pages, 'fonts': ft, 'size': [(round(x.rect.width), round(x.rect.height)) for x in d], 'text': [re.sub(r'\s+', ' ', x.get_text()) for x in d], 'names': set(x[3] for y in d for x in y.get_fonts())}
        d.close()
        return r


SHEETS = re.compile(r'인쇄 · (\d+)장')


def num(s):
    m = SHEETS.search(s or '')
    return int(m.group(1)) if m else -1


# ---- 묶음
def t_open(g):
    T = 'open'
    g.home()
    check(T, '목록 머리 단추 하나', g.js("() => Array.from(document.querySelectorAll('.lp-hd button')).filter(function (b) { return /인쇄|시험지/.test(b.textContent); }).map(function (b) { return b.textContent; })") == ['인쇄'])
    check(T, '예전 단추 없음', g.js("() => !document.querySelector('[data-act=lpWrong],[data-act=lpOne],[data-act=sxPrint]')"))
    g.js("() => { document.querySelectorAll('.lp-ck input')[0].click(); document.querySelectorAll('.lp-ck input')[2].click(); }")
    check(T, '체크한 수', g.tx('.lp-hd [data-act=ptOpen]') == '인쇄 (2)', g.tx('.lp-hd'))
    g.open(); g.done()
    check(T, '체크한 세트가 골라진 채', g.js("() => document.querySelectorAll('#pt [data-i=pk]:checked').length") == 2)
    check(T, '예전 종이 부품을 안 부름', g.js("() => !window.LecPrint"))
    g.p.keyboard.press('Escape')
    check(T, 'Esc 로 닫힘 · 초점 돌아옴', g.js("() => !document.getElementById('pt') && document.activeElement.getAttribute('data-act') === 'ptOpen'"))
    check(T, '쪽이 다시 움직임', g.js("() => !document.documentElement.classList.contains('pt-on')"))
    g.open('[data-act=ptOpen][data-s]'); g.done()
    ids = g.js("() => [document.querySelector('[data-act=ptOpen][data-s]').getAttribute('data-s'), Array.from(document.querySelectorAll('#pt [data-i=pk]:checked')).map(function (e) { return e.getAttribute('data-v'); })]")
    check(T, '결과에서 열면 그 세트', ids[1] == ['s:' + ids[0]], ids)
    g.js("() => document.querySelector('#pt [data-p=x]').click()")
    check(T, '닫기 단추 · 초점은 그 단추', g.js("() => !document.getElementById('pt') && document.activeElement.hasAttribute('data-s')"))


def t_pick(g):
    T = 'pick'
    g.home(); g.open(); g.done()
    check(T, '빈 창 글', '세트를 고르면' in g.tx('#pt .q-pm'))
    check(T, '빈 창 단추 쉼', g.js("() => document.querySelector('#pt .q-go').getAttribute('aria-disabled')") == 'true')
    g.pick(SV)
    check(T, '요약', g.tx('#pt .q-su b') == '1세트 · 42문항', g.tx('#pt .q-su'))
    check(T, '시험지 부수 = 반 학생 수', g.js("() => document.querySelector('#pt [data-i=cp][data-v=test]').value") == '5')
    check(T, '정답지 한 부', g.js("() => document.querySelector('#pt [data-i=cp][data-v=key]').value") == '1')
    check(T, '장 수 6', g.go() == '인쇄 · 6장', g.go())
    check(T, '구문 문제 칸 없음', g.js("() => !document.querySelector('#pt [data-p=gf]')"))
    check(T, '세트 여럿 칸 없음', g.js("() => !document.querySelector('#pt [data-p=mode]')"))
    a = g.paper()
    check(T, '날짜 없음', not any(re.search(r'\d{1,2}월 \d{1,2}일|20\d\d[.\-]', x) for x in a if '모의' not in x), a[:8])
    check(T, '통과 개수 38', any('38개부터 통과' in x for x in a), a[:8])
    check(T, '뜻 쓰기 = 영어만', any(x == 'abandon' for x in a) and not any('버리다' in x for x in a))
    g.act('vf', 'en'); a = g.paper()
    check(T, '영어 쓰기 = 뜻만', not any(x == 'abandon' for x in a) and any('영어 쓰기' in x for x in a))
    g.act('vf', 'mix'); a = g.paper()
    check(T, '섞어서', any('섞어 쓰기' in x for x in a) and 'abandon' in a and 'accurate' not in a)
    g.act('vf', 'ko')
    g.fill('n', 's:' + SV, '10')
    check(T, '문항 수 10', g.tx('#pt .q-su b') == '1세트 · 10문항', g.tx('#pt .q-su b'))
    a1 = g.paper(); c1 = [x for x in a1 if '시험 코드' in x]
    g.fill('n', 's:' + SV, ''); check(T, '비우면 전부 · 칸에도 42', '42문항' in g.tx('#pt .q-su b') and g.js("() => document.querySelector('#pt [data-i=n]').value") == '42')
    g.fill('n', 's:' + SV, '0'); check(T, '0 이면 전부 · 칸에도 42', '42문항' in g.tx('#pt .q-su b') and g.js("() => document.querySelector('#pt [data-i=n]').value") == '42')
    g.fill('n', 's:' + SV, '99'); check(T, '넘겨 적어도 전부', '42문항' in g.tx('#pt .q-su b'))
    g.fill('n', 's:' + SV, 'ㄱ')
    check(T, '숫자 아님 알림', '숫자로' in (g.tx('#pt .q-pg .q-er') or ''), g.tx('#pt .q-pg'))
    g.fill('n', 's:' + SV, '10')
    check(T, '같은 수면 같은 시험(씨앗)', [x for x in g.paper() if '시험 코드' in x] == c1)
    g.act('v', 'key'); k = g.paper()
    check(T, '정답지 짝 = 같은 코드 · 뜻이 찍힘', [x for x in k if '시험 코드' in x] == c1 and any('정답지' in x for x in k) and len(k) > len(a1))
    g.act('fx', 'm'); g.act('re')
    check(T, '다시 섞기 = 새 코드', [x for x in g.paper() if '시험 코드' in x] != c1)
    check(T, '다시 섞기 알림에 코드', '시험 코드' in g.js("() => document.getElementById('toast').textContent"))
    g.fill('n', 's:' + SV, '')
    g.fill('ra', 's:' + SV, '20'); g.fill('rb', 's:' + SV, '21')
    s = g.tx('#pt .q-su b')
    check(T, '번호 처음~끝으로 줄어듦', s != '1세트 · 42문항' and s != '1세트 · 0문항', s)
    g.fill('ra', 's:' + SV, '3')
    check(T, '번호 잘못 적음', '번호는 18부터 24 안에서' in (g.tx('#pt .q-pg .q-er') or ''), g.tx('#pt .q-pg'))
    g.fill('ra', 's:' + SV, '18'); g.fill('rb', 's:' + SV, '24')
    # 칸을 고치고 바로 다른 칸 · 단추를 눌러도 누른 것이 먹힘(누르는 도중에 다시 그리지 않음)
    def hit(sel):
        b = g.p.locator(sel); b.scroll_into_view_if_needed(); q = b.bounding_box()
        g.p.mouse.move(q['x'] + q['width'] / 2, q['y'] + q['height'] / 2); g.p.mouse.down(); time.sleep(.12); g.p.mouse.up()
    nb = '#pt [data-i=n][data-v="s:%s"]' % SV
    g.p.fill(nb, '9'); hit('#pt [data-i=rb]'); time.sleep(.3)
    check(T, '적고 바로 다른 칸을 눌러도 초점이 감', g.js("() => document.activeElement.getAttribute('data-i')") == 'rb', g.js("() => document.activeElement.outerHTML.slice(0, 90)"))
    check(T, '적은 것도 셈에 들어감', '9문항' in g.tx('#pt .q-su b'), g.tx('#pt .q-su b'))
    g.p.fill(nb, '8'); hit('#pt [data-p=vf][data-v=en]'); g.done()
    check(T, '적고 바로 단추를 눌러도 먹힘', g.js("() => document.querySelector('#pt [data-p=vf].on').getAttribute('data-v')") == 'en' and '8문항' in g.tx('#pt .q-su b'), g.tx('#pt .q-su b'))
    g.p.fill(nb, '7'); g.p.keyboard.press('Tab'); time.sleep(.2); check(T, 'Tab 으로 옮겨도 초점이 남음', g.js("() => document.activeElement !== document.body && !document.activeElement.classList.contains('q-pw')"))
    g.fill('n', 's:' + SV, ''); g.act('vf', 'ko')
    g.p.fill('#pt [data-i=q]', '구문'); time.sleep(.3)
    r = g.js("() => Array.from(document.querySelectorAll('#pt .q-li b')).map(function (e) { return e.textContent; })")
    check(T, '이름으로 찾기(보관함까지)', r and all('구문' in x for x in r), r)
    check(T, '찾는 동안 초점 그대로', g.js("() => document.activeElement.getAttribute('data-i')") == 'q')
    g.p.fill('#pt [data-i=q]', '없는이름'); time.sleep(.3)
    check(T, '못 찾음 글', '세트가 없어요' in g.tx('#pt .q-ls'))
    g.p.fill('#pt [data-i=q]', ''); time.sleep(.3)
    g.act('fo', g.js("() => document.querySelector('#pt [data-p=fo]').getAttribute('data-v')"))
    b = g.js("() => { var e = document.querySelector('#pt [data-i=pk][data-v^=\"b:\"]'); return e && e.getAttribute('data-v'); }")
    check(T, '보관함 폴더 펴짐', bool(b)); g.pick(b)
    check(T, '보관함 세트도 고름', '2세트' in g.tx('#pt .q-su b'), g.tx('#pt .q-su b'))
    g.act('none')
    check(T, '모두 빼기', '0세트 · 0문항' == g.tx('#pt .q-su b'), g.tx('#pt .q-su b'))


def t_multi(g):
    T = 'multi'
    g.home(more='없음'); g.open(); g.pick(SV, SU, SR)
    a = g.paper()
    check(T, '갈래 차례 어휘 · 구문', '3세트 · 62문항' == g.tx('#pt .q-su b') and any(x.startswith('어휘') for x in a), g.tx('#pt .q-su b'))
    check(T, '쪽수 추천이 먼저', '추천' in g.tx('#pt [data-p=p]'), g.tx('#pt [data-p=p]'))
    s0 = num(g.go())
    g.act('nx'); b = g.paper()
    check(T, '둘째 쪽에 문법', any('문법' in x for x in b) and '2 / ' in g.tx('#pt .q-pn span'), g.tx('#pt .q-pn span'))
    g.act('gf', 'blank'); check(T, '구문 빈칸', num(g.go()) > 0)
    for f, w in (('mean', '우리말로'), ('scr', '늘어놓아'), ('blank', '빈칸을'), ('write', '영어로')):
        g.act('gf', f)
        t = ' '.join(g.paper()); n = 1
        while w not in t and n < 4 and g.js("() => document.querySelector('#pt [data-p=nx]').getAttribute('aria-disabled')") == 'false':
            g.act('nx'); t += ' '.join(g.paper()); n += 1
        check(T, '구문 ' + f, w in t, t[:200])
    g.act('mode', 'n')
    check(T, '세트마다 새 장 = 제목이 세트 이름', '1 / ' in g.tx('#pt .q-pn span') and '모의' in g.tx('#pt .q-pn span'), g.tx('#pt .q-pn span'))
    seen = [g.tx('#pt .q-pn span')]
    while g.js("() => document.querySelector('#pt [data-p=nx]').getAttribute('aria-disabled')") == 'false' and len(seen) < 12:
        g.act('nx'); seen.append(g.tx('#pt .q-pn span'))
    check(T, '세 세트를 차례로 봄', len(set(x.split(' · 1 /')[0].split(' · 2 /')[0] for x in seen)) == 3, seen)
    check(T, '장 수가 늘어남', num(g.go()) >= s0, g.go())
    g.act('mode', 'j'); g.act('none')
    # 겹친 문항은 한 번만
    g.pick(SV, X1); g.fill('n', 's:' + X1, '')
    check(T, '겹친 열 개를 한 번만', g.tx('#pt .q-su b') == '2세트 · 62문항', g.tx('#pt .q-su b'))
    g.act('mode', 'n'); check(T, '세트마다일 때는 그대로', g.tx('#pt .q-su b') == '2세트 · 72문항', g.tx('#pt .q-su b')); g.act('mode', 'j')
    g.act('none'); g.pick(X1)
    check(T, '처음 문항 수 = 시험 문항 수', g.js("k => document.querySelector('#pt [data-i=n][data-v=\"' + k + '\"]').value", 's:' + X1) == '12')
    g.act('v', 'hand')
    a = ' '.join(g.paper()); check(T, '유인물은 뽑지 않고 모두', '외우기' in a and 'REVIEW' in a and '/30' in a.replace(' ', '') or '30' in g.paper(), g.paper()[:8])
    g.act('v', 'fold'); check(T, '접는 복습지', len(g.paper()) > 30)
    g.act('none'); g.pick(SU)
    check(T, '어휘가 없으면 접는 복습지 쉼', g.js("() => document.querySelector('#pt [data-i=out][data-v=fold]').disabled") and not g.js("() => !!document.querySelector('#pt [data-p=v][data-v=fold]')"))


COLS = """() => { var o = {}, k; document.querySelectorAll('#pt .q-pp text[text-anchor=end]').forEach(function (e) { var y = +e.getAttribute('y'); if (y > 72 && y < 815 && /^\\d+$/.test(e.textContent)) { k = Math.round(+e.getAttribute('x')); (o[k] = o[k] || []).push([+e.textContent, y]); } });
  return Object.keys(o).map(Number).sort(function (a, b) { return a - b; }).map(function (x) { return o[x]; }); }"""


def t_hand(g):
    T = 'hand'
    g.home(more='없음'); g.open(); g.pick(SV); g.act('v', 'hand')
    def cols():
        c = g.js(COLS); return [len(x) for x in c], [y[0] for x in c for y in x], max((b[1] - a[1] for x in c for a, b in zip(x, x[1:])), default=0)
    n, q, d = cols()
    check(T, '42개 = 20 + 22', n == [20, 22] and q == list(range(1, 43)), n)
    check(T, '줄 높이는 24 + 묶음 사이 9 안쪽', d <= 33.1, d)
    check(T, '한 세트는 작은 줄 그대로', g.paper()[:2] == ['고1 A반', ' · 외우기'], g.paper()[:3])
    g.act('none'); g.pick(X2); n, q, d = cols()
    check(T, '130개 = 40 + 40 + 50 · 한 쪽', n == [40, 40, 50] and q == list(range(1, 131)) and '/ 1쪽' in g.tx('#pt .q-pn span'), (n, g.tx('#pt .q-pn span')))
    r = g.js("""() => { var it = [], i, n, a, m, t, o = [], J; for (i = 0; i < 430; i += 1) it.push({ w: 'word' + i, m: '뜻 ' + i });
      function best(m, c) { var t = Math.ceil(m / 10), b = 1e9; (function go(k, l, x) { if (!k) { if (!l) b = Math.min(b, x.t); return; } for (var i = 0; i <= l; i += 1) go(k - 1, l - i, { u: x.u + i, t: Math.max(x.t, Math.min(i * 10, Math.max(0, m - x.u * 10))) }); })(c, t, { u: 0, t: 0 }); return b; }
      [7, 21, 42, 60, 75, 95, 101, 130, 145, 150, 180, 205, 210, 211, 250, 420, 421].forEach(function (n) {
        J = HisPaper.job({ type: 'hand', parts: [{ kd: 'voc', f: 'ko', items: it.slice(0, n) }], st: {}, h: { book: 'b', rest: 'r', title: 't' } });
        J.page(J.n); m = n - (J.n - 1) * J.r.per; a = J.r.sp; t = a.reduce(function (x, y) { return x + y; }, 0);
        if (J.n !== Math.ceil(n / 210)) o.push(n + ' 쪽수 ' + J.n);
        if (J.r.rh > 24.001) o.push(n + ' 줄 높이 ' + J.r.rh);
        if (J.n === 1 && (t !== m || Math.max.apply(null, a) !== best(m, J.r.c))) o.push(n + ' = ' + a);
        if (J.n === 1 && a.slice(0, -1).some(function (x, i) { return x % 10 && a.slice(i + 1).some(Boolean); })) o.push(n + ' 묶음이 갈림 ' + a);
      }); return o; }""")
    check(T, '개수마다 가장 긴 단이 가장 짧음 · 쪽수(210개까지 한 쪽) 그대로', r == [], r)
    # 머리글: 제목에 있는 말은 작은 줄에서 되풀이하지 않음
    g.act('none'); g.pick(SV, SU, X1); g.wait("() => document.querySelector('#pt .q-pp text')")
    a = g.paper(); check(T, '유인물 어휘 쪽: 작은 줄은 «어휘»만', a[0] == '어휘' and '고1 A반 외우기' in a[:3], a[:3])
    for _ in range(6):
        if g.paper()[0] == '구문' or g.js("() => document.querySelector('#pt [data-p=nx]').getAttribute('aria-disabled')") == 'true':
            break
        g.act('nx')
    a = g.paper(); check(T, '유인물 구문 쪽: 작은 줄은 «구문»만', a[0] == '구문' and '고1 A반 외우기' in a[:3], a[:3])
    g.act('v', 'fold'); a = g.paper(); check(T, '접는 종이: «어휘 · 접는 복습지»', a[0] == '어휘 · 접는 복습지', a[:3])
    g.act('v', 'test'); a = g.paper(); check(T, '시험지: 반 이름은 제목에만', a[0].startswith('어휘 ') and '고1 A반 시험' in a[:3], a[:3])
    g.act('v', 'key'); a = g.paper(); check(T, '정답지도 같은 규칙', a[0] == '정답지' and '고1 A반 시험' in a[:3], a[:3])
    def title(t):
        g.act('te'); g.p.fill('#pt [data-i=tt]', t); g.p.keyboard.press('Enter'); time.sleep(.3); g.done()
    g.act('v', 'hand'); title('단원 정리'); a = g.paper(); check(T, '제목에서 둘 다 빼면 작은 줄에 다시', a[:3] == ['고1 A반', ' · 외우기', '단원 정리'], a[:3])
    title('고1 A반 정리'); a = g.paper(); check(T, '반 이름만 있으면 반 이름만 뺌', a[:2] == ['외우기', '고1 A반 정리'], a[:3])
    title('금요일 외우기'); a = g.paper(); check(T, '«외우기»만 있으면 종류 이름으로', a[:3] == ['고1 A반', ' · 어휘', '금요일 외우기'], a[:3])


def t_order(g):
    T = 'order'
    g.home(); g.open(); g.pick(SV); g.act('fx', 'm')
    a = g.paper(); g.act('ord', 's'); b = g.paper()
    w = lambda x: [y for y in x if re.match(r'^[a-z]{4,}$', y)]
    check(T, '섞기 = 같은 어휘 다른 차례', sorted(w(a)) == sorted(w(b)) and w(a) != w(b), (len(w(a)), len(w(b))))
    g.act('ord', 'ab')
    check(T, 'A형 제목', any('A형' in x for x in g.paper()), g.paper()[:6])
    A = w(g.paper()); s = g.go(); g.act('nx'); B = w(g.paper())
    check(T, 'B형 = 같은 문항 다른 차례', sorted(A) == sorted(B) and A != B and any('B형' in x for x in g.paper()))
    check(T, '시험지 다섯 부 + 정답지 두 벌', num(s) == 7, s)
    r = g.pdf('ab')
    f = [('A' if 'A형' in t else 'B' if 'B형' in t else '-') for t in r['text'] if t.strip()]
    check(T, '인쇄 = 번갈아 A B A B A, 정답지 A B', ''.join(f) == 'ABABAAB', f)
    check(T, '문항 요약은 한 벌 몫', g.tx('#pt .q-su b') == '1세트 · 42문항', g.tx('#pt .q-su b'))


def t_names(g):
    T = 'names'
    g.home(more='c-g2b'); g.open(); g.pick(SV); g.act('fx', 'm'); g.act('name', 'n')
    nm = g.js("() => Array.from(document.querySelectorAll('#pt .q-ns label')).map(function (e) { return e.textContent.trim(); })")
    check(T, '학생 다섯', len(nm) == 5, nm)
    check(T, '이름이 종이에', nm and any(nm[0] == x for x in g.paper()), g.paper()[:12])
    k = g.js("() => document.querySelector('#pt [data-i=ns]').getAttribute('data-v')")
    g.cb('ns', k)
    check(T, '한 명 빼면 네 부 + 정답지', g.go() == '인쇄 · 5장', g.go())
    r = g.pdf('names')
    t = [x for x in r['text'] if x.strip()]
    check(T, '인쇄: 뺀 학생 없음 · 넷은 한 번씩', nm[0] not in ' '.join(t) and all(' '.join(t).count(x) == 1 for x in nm[1:]), nm)
    check(T, '정답지에는 이름 없음', '정답지' in t[-1] and not any(x in t[-1] for x in nm))
    for x in g.js("() => Array.from(document.querySelectorAll('#pt [data-i=ns]:checked')).map(function (e) { return e.getAttribute('data-v'); })"):
        g.cb('ns', x)
    check(T, '모두 빼면 쉼 · 알림', g.js("() => document.querySelector('#pt .q-go').getAttribute('aria-disabled')") == 'true' and '이름을 넣을 학생을 골라 주세요' in g.tx('#pt .q-pg'), g.tx('#pt .q-pg'))
    g.cb('out', 'test'); check(T, '시험지를 안 뽑으면 막지 않음', num(g.go()) == 1, g.go()); g.cb('out', 'test')
    g.pick(X3)
    c = g.two('cls')
    check(T, '반이 둘', len(c) == 2, c)
    all5 = "q => document.querySelectorAll('#pt [data-i=ns]' + q).length"
    g.to('cls', c[1]); check(T, '다른 반 학생은 빠져 있지 않음', g.js(all5, '') > 0 and g.js(all5, ':not(:checked)') == 0, (g.js(all5, ''), g.js(all5, ':not(:checked)')))
    g.to('cls', c[0]); check(T, '돌아오면 뺀 그대로', g.js(all5, ':not(:checked)') == 5); g.pick(X3)
    g.cb('ns', k); check(T, '한 명을 고르면 다시 됨', g.go() == '인쇄 · 2장', g.go())
    g.act('pass', '0'); check(T, '통과 개수 빼기', not any('통과' in x for x in g.paper()))
    g.act('pass', '1'); check(T, '통과 개수 넣기', any('통과' in x for x in g.paper()))


def t_wrong(g):
    T = 'wrong'
    g.home(more='c-g2b'); g.open(); g.act('tab', 'w'); g.wait("() => document.querySelectorAll('#pt .q-li').length > 0"); g.done()
    check(T, '오답 있는 학생만 체크', g.tx('#pt .q-su b') == '2명 · 8문항', g.tx('#pt .q-su b'))
    check(T, '없는 학생은 쉼', '오답 없음 · 인쇄 안 함' in g.tx('#pt .q-ls'))
    a = g.paper(); check(T, '어휘는 영어 쓰기가 기본 · 이름이 찍힘', any('영어로 쓰세요' in x for x in a) and '이바다' in a, a[:12])
    check(T, '문법: 고르기 먼저, 고쳐 쓰기 다음', [i for i, x in enumerate(a) if 'surprising' in x][0] < [i for i, x in enumerate(a) if 'exciting' in x][0])
    check(T, '꼬리 글', any('다른 날 두 번 맞히면' in x for x in a))
    check(T, '장 수 = 학생마다 시험지와 정답지', g.go() == '인쇄 · 4장', g.go())
    g.act('nx'); check(T, '다음 = 다음 학생', '최새봄' in g.tx('#pt .q-pn span'), g.tx('#pt .q-pn span'))
    g.act('v', 'key'); check(T, '학생 정답지에 이름', any('최새봄' in x for x in g.paper()), g.paper()[:6])
    g.act('rg', 'd7'); check(T, '최근 7일', num(g.go()) >= 2, g.go())
    g.act('rg', 'all')
    r = g.pdf('wrong')
    t = [x for x in r['text'] if x.strip()]
    check(T, '인쇄 네 쪽(양면 빈 면 뺌)', len(t) == 4 and '이바다' in t[0] and '최새봄' in t[1] and '정답지' in t[2] and '이바다' in t[2], [x[:60] for x in t])
    g.act('wall'); check(T, '모두 빼기', g.js("() => document.querySelector('#pt .q-go').getAttribute('aria-disabled')") == 'true' and '학생을 골라' in g.tx('#pt .q-pm'), g.tx('#pt .q-pm'))
    g.act('wall'); check(T, '모두 고르기', g.go() == '인쇄 · 4장', g.go())
    s = g.js("() => document.querySelectorAll('#pt [data-i=ws]')[1].getAttribute('data-v')"); g.cb('ws', s)
    check(T, '한 명만', g.go() == '인쇄 · 2장', g.go())
    g.act('see', s); check(T, '이름을 누르면 다시 넣고 보여 줌', g.go() == '인쇄 · 4장' and '최새봄' in g.tx('#pt .q-pn span'), g.go())
    c = g.two('wc')
    check(T, '반이 둘', len(c) == 2, c)
    g.to('wc', c[1]); check(T, '다른 반으로 바꿈', g.two('wc')[0] == c[1])
    # 뺀 학생은 반마다 따로: 이 반에서 모두 빼고 다른 반에 갔다 오면 그 반은 그대로
    g.js("""() => { window.__fail.lec_set_wrong_staff = { ok: true, today: '2030-05-20', rows: ['s1002|이바다', 's1004|최새봄', 's1001|김하늘', 's1003|박구름', 's1005|정단비', 's2001|한겨울', 's2002|윤가람'].map(function (x) { return { sid: x, sname: x.split('|')[1], items: [{ k: 'a', kd: 'voc', q: '뜻', a: 'word', z: '2030-05-19', f: 'w', pt: '' }] }; }) }; }""")
    box = "q => document.querySelectorAll('#pt [data-i=ws]' + q).length"
    g.to('wc', c[0]); g.act('wall'); gone = g.js(box, ':not(:checked)'); a0 = g.js("() => Array.from(document.querySelectorAll('#pt .q-nm b')).map(function (e) { return e.textContent; })")
    g.to('wc', c[1]); a1 = g.js("() => Array.from(document.querySelectorAll('#pt .q-nm b')).map(function (e) { return e.textContent; })")
    check(T, '다른 반 명단', a1 and a0 != a1 and '한겨울' in a1, (a0, a1))
    check(T, '뺀 학생은 반마다 따로', gone > 0 and g.js(box, '') > 0 and g.js(box, ':not(:checked)') == 0, (gone, g.js(box, ''), g.js(box, ':not(:checked)')))
    check(T, '두 반에 다니는 학생이 있음', '이바다' in a0 and '이바다' in a1, (a0, a1))
    g.to('wc', c[0]); check(T, '돌아오면 뺀 그대로', g.js(box, ':not(:checked)') == gone); g.act('wall')
    g.js("() => { delete window.__fail.lec_set_wrong_staff; }")
    # 7일 안에 없으면 전부 · 명단 밖은 뺌 · 구문이 와도 견딤
    g.js("""() => { var it = function (kd, q, a, z) { return { k: q, kd: kd, q: q, a: a, z: z, f: 'w', pt: '' }; };
      window.__fail.lec_set_wrong_staff = { ok: true, today: '2030-05-20', rows: [
        { sid: 's1002|이바다', sname: '이바다', items: [it('voc', '옛 뜻', 'olden', '2030-05-01')] },
        { sid: 's1001|김하늘', sname: '김하늘', items: [it('voc', '새 뜻', 'newer', '2030-05-14'), it('voc', '먼 뜻', 'farther', '2030-05-13'), it('gu', '우리말 문장이에요.', 'This is / a made sentence.', '2030-05-19')] },
        { sid: 'zz', sname: '명단밖', items: [it('voc', '남', 'other', '2030-05-19')] }] }; }""")
    g.p.keyboard.press('Escape'); g.js("() => document.querySelector('.lp-hd [data-act=ptOpen]').click()")
    g.p.wait_for_selector('#pt [data-p=tab][data-v=w]'); g.done(); g.act('tab', 'w'); g.done(); g.act('rg', 'd7')
    l = g.tx('#pt .q-ls')
    check(T, '7일에 없으면 전부 표시', '최근 7일에 없어 전부' in l and '명단밖' not in l, l)
    check(T, '7일 셈(오늘 포함) · 구문도', '어휘 1 · 구문 1' in l, l)
    check(T, '구문 오답은 끊어 읽기 뺌', any('우리말 문장이에요.' in x for x in g.paper()), g.paper()[:14])
    g.js("() => { window.__fail.lec_set_wrong_staff = { ok: true, today: '2030-05-20', rows: [] }; document.querySelector('#pt [data-i=wc]').dispatchEvent(new Event('change', { bubbles: true })); }"); time.sleep(.4); g.done()
    check(T, '쌓인 오답 없음 글', '쌓인 오답이 있는 학생이 없어요. 틀린 문항은 다른 날 두 번 맞히면 빠져요.' in g.tx('#pt .q-ls'), g.tx('#pt .q-ls'))
    g.js("() => { window.__fail.lec_set_wrong_staff = 'net'; document.querySelector('#pt [data-i=wc]').dispatchEvent(new Event('change', { bubbles: true })); }"); time.sleep(.5)
    check(T, '끊김 글 · 다시 해 보기', '인터넷' in g.tx('#pt .q-pl') and bool(g.tx('#pt [data-p=wre]')), g.tx('#pt .q-pl'))
    g.js("() => { delete window.__fail.lec_set_wrong_staff; }"); g.act('wre'); time.sleep(.3); g.done()
    check(T, '다시 해 보기로 이어짐', '2명 · 8문항' == g.tx('#pt .q-su b'), g.tx('#pt .q-su b'))


def t_tune(g):
    T = 'tune'
    g.home(more='없음'); g.open(); g.pick(X2)
    ch = g.js("() => Array.from(document.querySelectorAll('#pt [data-p=p]')).map(function (e) { return [e.getAttribute('data-v'), e.textContent, e.className]; })")
    check(T, '쪽수 고르기 · 추천이 켜짐', len(ch) > 1 and '추천' in ch[0][1] and ch[0][2] == 'on', ch)
    g.act('p', ch[1][0]); n = int(re.match(r'\d+', ch[1][1]).group())
    check(T, '고른 쪽수가 됨', ('/ %d쪽' % n) in g.tx('#pt .q-pn span'), (n, g.tx('#pt .q-pn span')))
    g.act('p', '0'); g.act('fx', 't')
    check(T, '추천 그대로 글', '추천 그대로' in g.tx('#pt [data-p=fx][data-v=t]'))
    rows = g.js("() => Array.from(document.querySelectorAll('#pt .q-fx .q-rw>span:first-child')).map(function (e) { return e.textContent; })")
    check(T, '조절 다섯 줄', len(rows) >= 5 and any('종이 방향' in x for x in rows), rows)
    i = [k for k, x in enumerate(rows) if '글자 크기' in x][0]
    v0 = g.tx('#pt [data-f="dn.%d"] + b' % i); g.act('dn', str(i)); v1 = g.tx('#pt [data-f="dn.%d"] + b' % i)
    check(T, '글자 줄이기', float(v1[:-2]) < float(v0[:-2]), (v0, v1))
    check(T, '직접 맞춘 모양 글 · 추천대로 단추', '직접 맞춘' in g.tx('#pt [data-p=fx][data-v=t]') and bool(g.tx('#pt [data-p=rec]')))
    g.act('rec'); check(T, '추천대로', g.tx('#pt [data-f="dn.%d"] + b' % i) == v0)
    # 누르고 있으면 이어서
    b = g.p.locator('#pt [data-f="dn.%d"]' % i); b.scroll_into_view_if_needed(); q = b.bounding_box()
    g.p.mouse.move(q['x'] + 9, q['y'] + 9); g.p.mouse.down(); time.sleep(1.3); g.p.mouse.up(); g.done()
    v2 = g.tx('#pt [data-f="dn.%d"] + b' % i); time.sleep(.5)
    check(T, '누르고 있으면 이어서 줄고 떼면 멈춤', float(v2[:-2]) < float(v0[:-2]) - .3 and g.tx('#pt [data-f="dn.%d"] + b' % i) == v2, (v0, v2))
    g.act('rec'); b = g.p.locator('#pt [data-f="dn.%d"]' % i); b.click(); g.done()
    check(T, '한 번 누름 = 한 걸음', g.tx('#pt [data-f="dn.%d"] + b' % i) == v1, (v1, g.tx('#pt [data-f="dn.%d"] + b' % i)))
    for k in range(40):
        if g.js("i => document.querySelector('#pt [data-f=\"dn.' + i + '\"]').getAttribute('aria-disabled')", i) == 'true':
            break
        g.act('dn', str(i))
    check(T, '끝에서 멈춤', k < 39, k)
    j = [k for k, x in enumerate(rows) if '종이 방향' in x][0]
    g.act('ts', '%d:1' % j)
    check(T, '가로 종이', g.js("() => document.querySelector('#pt .q-pp').getAttribute('data-w') > 800"))
    r = g.pdf('land'); check(T, '가로로 인쇄 · 크기', set(r['size']) == {(842, 595)}, set(r['size']))
    g.act('v', 'hand'); check(T, '유인물은 세로 그대로(따로 기억)', g.js("() => document.querySelector('#pt .q-pp').getAttribute('data-w') < 600"))
    g.act('zm'); w = g.js("() => document.querySelector('#pt .q-pp').offsetWidth"); check(T, '크게 보기', w > 1000, w)
    g.act('zm')


def t_drag(g):
    """종이 위 칸 경계를 끌면 «직접 맞추기»의 칸 폭과 같은 값이 바뀜"""
    T = 'drag'
    AT = "() => { var a = document.querySelector('#pt .q-gp'), p = document.querySelector('#pt .q-pp'), r, q; if (!a) return null; r = a.getBoundingClientRect(); q = p.getBoundingClientRect(); return [r.left + r.width / 2, Math.max(r.top, q.top) + 60, q.width / +p.getAttribute('data-w') * 72 / 25.4, getComputedStyle(a).display, r.height]; }"
    VAL = "() => { var a = Array.from(document.querySelectorAll('#pt .q-fx .q-rw')).filter(function (e) { return /칸 폭/.test(e.firstElementChild.textContent); })[0]; return a ? parseFloat(a.querySelector('.q-st b').textContent) : null; }"
    g.home(more='없음'); g.open(); g.pick(SV); g.act('fx', 't')
    for v, lab in (('test', '시험지'), ('hand', '유인물')):
        g.act('v', v); a = g.js(AT); v0 = g.js(VAL)
        check(T, lab + ' 손잡이가 칸 경계에', bool(a) and a[3] == 'block' and a[4] > 200, a)
        x, y, mm = a[0], a[1], a[2]
        g.p.mouse.move(x, y); g.p.mouse.down(); g.p.mouse.move(x - 3 * mm, y, steps=4); g.p.mouse.move(x - 6 * mm, y, steps=3); time.sleep(.3); b = g.js(AT); g.p.mouse.up(); g.done(); v1 = g.js(VAL)
        check(T, lab + ' 왼쪽으로 6mm 끌면 뒤 칸이 6mm 넓어짐', v1 - v0 == 6 and abs((x - b[0]) / mm - 6) < 1.1, (v0, v1, (x - b[0]) / mm))
        check(T, lab + ' 직접 맞춘 모양으로 적힘 · 떼면 끝', '직접 맞춘' in g.tx('#pt [data-p=fx][data-v=t]') and not g.js("() => !!document.querySelector('#pt .q-dg')"))
        g.p.mouse.move(x + 30, y); time.sleep(.2); check(T, lab + ' 떼고 움직이면 그대로', g.js(VAL) == v1, g.js(VAL))
        a = g.js(AT); g.p.mouse.move(a[0], a[1]); g.p.mouse.down(); g.p.mouse.move(a[0] + 400, a[1], steps=5); time.sleep(.4); v2 = g.js(VAL); g.p.mouse.move(a[0], a[1], steps=5); time.sleep(.4); g.p.mouse.up(); g.done()
        check(T, lab + ' 끝에서 멈추고 되돌아오면 처음 값', 0 < v2 < v0 and g.js(VAL) == v1, (v2, g.js(VAL)))
        g.act('rec'); check(T, lab + ' 추천대로', g.js(VAL) == v0, (v0, g.js(VAL)))
    n = int(re.search(r'/ (\d+)쪽', g.tx('#pt .q-pn span')).group(1))
    g.act('none'); g.pick(X1, SU); g.act('v', 'hand')
    t = [g.tx('#pt .q-pn span')]; seen = []
    for k in range(12):
        seen.append((g.js(AT) is not None, any(re.search('[가-힣]', w) and len(w) > 12 for w in g.paper())))
        if g.js("() => document.querySelector('#pt [data-p=nx]').getAttribute('aria-disabled')") == 'true':
            break
        g.act('nx')
    check(T, '둘째 자료(구문)로 넘어가면 어휘 손잡이는 없음', seen[0][0] is True and seen[-1][0] is False, (n, t, seen))
    g.act('none'); g.pick(SU); g.act('v', 'hand'); a = g.js(AT); v0 = g.js(VAL)
    g.p.mouse.move(a[0], a[1]); g.p.mouse.down(); g.p.mouse.move(a[0] - 5 * a[2], a[1], steps=5); time.sleep(.3); g.p.mouse.up(); g.done()
    check(T, '구문 유인물 우리말 칸도', g.js(VAL) - v0 == 5, (v0, g.js(VAL)))
    a = g.js(AT); g.p.mouse.move(a[0], a[1]); g.p.mouse.down(); g.p.mouse.move(a[0] - 8, a[1]); g.p.keyboard.press('Escape'); time.sleep(.3); g.p.mouse.move(a[0] - 60, a[1]); g.p.mouse.up()
    check(T, '끄는 중에 닫아도 탈 없음', not g.js("() => !!document.getElementById('pt')"))


def t_title(g):
    T = 'title'
    g.home(); g.open(); g.pick(SV); g.act('te')
    check(T, '제목 칸이 열리고 초점', g.js("() => document.activeElement.getAttribute('data-i')") == 'tt')
    g.p.keyboard.type('주말 확인'); g.p.keyboard.press('Enter'); time.sleep(.3); g.done()
    check(T, '제목 고침', '주말 확인' in g.paper(), g.paper()[:5])
    check(T, 'Enter 뒤에도 창은 그대로', g.js("() => !!document.getElementById('pt')"))
    g.act('te'); g.p.keyboard.type('안 쓸 제목'); g.p.keyboard.press('Escape'); time.sleep(.3)
    check(T, 'Esc = 제목만 그대로', '주말 확인' in g.paper() and g.js("() => !!document.getElementById('pt')"), g.paper()[:5])
    g.act('te'); g.p.fill('#pt [data-i=tt]', '<b>"꺾쇠" & 제목'); g.p.mouse.click(640, 5); g.js("() => document.activeElement.blur()"); time.sleep(.4); g.done()
    check(T, '밖을 눌러도 남음 · 꺾쇠도 글자 그대로', '<b>"꺾쇠" & 제목' in g.paper(), g.paper()[:5])
    g.act('te'); g.p.fill('#pt [data-i=tt]', ''); g.p.keyboard.press('Enter'); time.sleep(.3); g.done()
    check(T, '비우면 처음 이름', any('모의' in x for x in g.paper()[:6]), g.paper()[:6])


def t_pref(g):
    T = 'pref'
    g.home(); g.open(); g.pick(SV); g.act('fx', 'm'); g.act('vf', 'en'); g.act('ord', 's'); g.act('dup', '0'); g.cb('out', 'hand'); g.act('te'); g.p.keyboard.type('기억 안 할 제목'); g.p.keyboard.press('Enter')
    g.home(clean=False); g.open(); g.done()
    check(T, '고른 세트는 기억하지 않음', '0세트' in g.tx('#pt .q-su b'))
    g.pick(SV)
    check(T, '모양은 기억함', g.js("() => document.querySelector('#pt [data-p=vf].on').getAttribute('data-v')") == 'en' and '섞기' in g.tx('#pt [data-p=fx][data-v=m]') and '단면' in g.tx('#pt [data-p=fx][data-v=m]') and g.js("() => document.querySelector('#pt [data-i=out][data-v=hand]').checked"))
    check(T, '제목은 기억하지 않음', not any('기억 안' in x for x in g.paper()))
    g.js("() => localStorage.setItem('hc-paper', '{\"vf\":\"<x>\",\"out\":5,\"land\":{\"test\":9}}')"); g.home(clean=False); g.open(); g.pick(SV)
    check(T, '망가진 기억은 버림', g.go() == '인쇄 · 6장', g.go())


def t_keys(g):
    T = 'keys'
    g.home(); g.open(); g.pick(SV)
    g.js("() => { var a = document.querySelectorAll('#pt button,#pt input,#pt select'); a[a.length - 1].focus(); }")
    g.p.keyboard.press('Tab'); check(T, 'Tab 은 창 안에서 돎', g.js("() => document.activeElement.getAttribute('data-p')") == 'x')
    g.p.keyboard.press('Shift+Tab'); check(T, 'Shift+Tab', g.js("() => document.activeElement.getAttribute('data-p')") == 'go')
    for _ in range(60):
        g.p.keyboard.press('Tab')
    check(T, '예순 번 눌러도 창 안', g.js("() => document.getElementById('pt').contains(document.activeElement)"))
    g.p.focus('#pt [data-i=pk]'); g.p.keyboard.press('Space'); g.done()
    check(T, '자판으로 체크 · 초점 그대로', g.js("() => document.activeElement.getAttribute('data-i')") == 'pk')
    g.p.keyboard.press('n'); check(T, '쪽의 단축키는 쉼', g.js("() => !!document.getElementById('pt') && document.getElementById('ed').hidden !== false"))
    bad = g.js("""() => Array.from(document.querySelectorAll('#pt button,#pt input,#pt select')).filter(function (e) { return !(e.getAttribute('aria-label') || e.textContent.trim() || (e.closest('label') && e.closest('label').textContent.trim())); }).length""")
    check(T, '이름 없는 단추 0', bad == 0, bad)
    r = g.js("""() => { var e = new Event('dragover', { bubbles: true, cancelable: true }), n = 0; function f() { n += 1; } document.addEventListener('dragover', f); document.querySelector('#pt .q-pw').dispatchEvent(e); document.removeEventListener('dragover', f); return [n, e.defaultPrevented]; }""")
    check(T, '끌어 놓기는 창에서 멈춤', r == [0, True], r)


def t_err(g):
    T = 'err'
    g.home(); g.js("() => { window.__fail.lec_set_get = 'net'; }"); g.open(); g.pick(SU)
    check(T, '세트를 못 읽음 글', '인터넷' in g.tx('#pt .q-ls') and g.js("() => document.querySelector('#pt .q-go').getAttribute('aria-disabled')") == 'true', g.tx('#pt .q-pm'))
    g.js("() => document.querySelector('#pt [data-p=go]').click()"); check(T, '눌러도 새 창 없이 알림', '인터넷' in g.js("() => document.getElementById('toast').textContent"))
    g.js("() => { delete window.__fail.lec_set_get; }"); g.pick(SU); g.pick(SU)
    check(T, '다시 고르면 됨', num(g.go()) > 0, g.go())
    g.fill('cp', 'test', 'x'); check(T, '부수 숫자 알림', '부수는 숫자로' in g.tx('#pt .q-pg'), g.tx('#pt .q-pg'))
    g.fill('cp', 'test', '501'); check(T, '부수 501 은 막음', '부수는 500까지 적어 주세요' in g.tx('#pt .q-pg') and g.js("() => document.querySelector('#pt .q-go').getAttribute('aria-disabled')") == 'true', g.tx('#pt .q-pg'))
    g.fill('cp', 'test', '3'); check(T, '부수 3', num(g.go()) > 0)
    for t in ('test', 'key'):
        g.cb('out', t)
    check(T, '뽑을 것이 없으면 쉼', g.js("() => document.querySelector('#pt .q-go').getAttribute('aria-disabled')") == 'true')
    g.p.keyboard.press('Escape')
    # 글꼴을 못 읽으면
    g.p.route('**/class-font/*', lambda r: r.abort()); g.home(); g.js("() => document.querySelector('.lp-hd [data-act=ptOpen]').click()"); t9 = time.time()
    while time.time() - t9 < 6 and not g.js("() => !!document.getElementById('toast').textContent"):
        time.sleep(.1)
    print('  (글꼴 막힘을 알린 때까지 %.1f초)' % (time.time() - t9))
    check(T, '글꼴을 못 읽으면 닫고 알림', g.js("() => !document.getElementById('pt') && /불러오지 못했어요/.test(document.getElementById('toast').textContent)"), g.js("() => [!!document.getElementById('pt'), document.getElementById('toast').textContent]"))
    g.p.unroute('**/class-font/*'); g.open(); g.pick(SV); check(T, '다시 누르면 열림', g.go() == '인쇄 · 6장', g.go())


def t_print(g):
    T = 'print'
    g.home(more='없음'); g.open(); g.pick(SV); r = g.pdf('one')
    A4 = {(595, 842)}
    full = lambda r: [i for i, x in enumerate(r['text']) if x.strip()]
    check(T, 'A4 세로', set(r['size']) == A4, set(r['size']))
    check(T, '양면: 한 쪽짜리 여섯 벌 = 열두 면(뒤는 빈 면) 가운데 끝 빈 면은 뺌', r['n'] == 11 and full(r) == [0, 2, 4, 6, 8, 10], (r['n'], full(r)))
    check(T, '앞에서 본 장 수와 같음', math.ceil(r['n'] / 2) == num(g.go()), (r['n'], g.go()))
    check(T, '히즈 종이 글꼴이 박힘', r['fonts'] >= 4 and all('HISPaper' in x or 'Georgia' in x for x in r['names']), r['names'])
    check(T, '정답지는 끝에 한 벌', '정답지' in r['text'][-1] and '버리다' in r['text'][-1])
    g.act('fx', 'm'); g.act('dup', '0'); r = g.pdf('simplex')
    check(T, '단면: 여섯 쪽 · 빈 쪽 없음', r['n'] == 6 and len(full(r)) == 6 and g.go() == '인쇄 · 6장', (r['n'], g.go()))
    for t in ('hand', 'fold'):
        g.cb('out', t)
    g.pick(SU, SR); r = g.pdf('allkinds')
    check(T, '네 가지를 한 번에: 쪽 = 단추의 장 수 · 빈 쪽 없음', r['n'] == num(g.go()) and len(full(r)) == r['n'], (r['n'], g.go()))
    t = r['text']; first = lambda w: next(i for i, x in enumerate(t) if w in x)
    check(T, '차례: 시험지 → 정답지 → 유인물 → 접는 복습지', first('점수') < first('정답지') < first('REVIEW') < first('접는 복습지'), [first('정답지'), first('REVIEW'), first('접는 복습지')])
    check(T, 'A4 만', set(r['size']) == A4, set(r['size']))
    g.act('mode', 'n'); g.act('dup', '1'); r = g.pdf('each')
    check(T, '세트마다 · 양면: 장 수', math.ceil(r['n'] / 2) == num(g.go()), (r['n'], g.go()))
    odd = [i for i in range(len(r['text'])) if not r['text'][i].strip() and i % 2 == 0]
    check(T, '빈 면은 늘 종이 뒤쪽', not odd, odd)
    # 창을 연 뒤 인터넷이 끊겨도 종이 글꼴 그대로
    g.p.route('**/class-font/*', lambda x: x.abort()); r = g.pdf('offline'); g.p.unroute('**/class-font/*')
    check(T, '글꼴 주소가 막혀도 종이 글꼴로 인쇄', r['fonts'] >= 4 and all('HISPaper' in x or 'Georgia' in x for x in r['names']), r['names'])
    # 창이 막힌 때 = 숨은 틀
    g.js("() => { window.open = function () { return null; }; window.__fr = 0; var f = document.body.appendChild; document.body.appendChild = function (e) { if (e.tagName === 'IFRAME') window.__fr += 1; return f.call(document.body, e); }; }")
    g.js("() => document.querySelector('#pt [data-p=go]').click()"); time.sleep(1.5)
    check(T, '새 창이 막히면 숨은 틀로', g.js("() => window.__fr === 1 && Array.from(document.querySelectorAll('iframe')).some(function (f) { return f.contentDocument.querySelectorAll('.pg svg').length > 0; })"))


def t_phone(g):
    """폭 390 에서 «학생이 틀린 것»을 진짜 누름으로 끝까지: 반 바꾸기 · 학생 빼기 · 최근 7일 · 다음 학생 · 인쇄"""
    T = 'phone'
    g.p.set_viewport_size({'width': 390, 'height': 844}); g.home(more='c-g2b')
    def tap(s):
        g.p.locator(s).first.click(); g.done()
    g.p.locator('.lp-hd [data-act=ptOpen]').click(); g.p.wait_for_selector('#pt .q-pr h4'); g.done()
    tap('#pt [data-p=tab][data-v=w]'); g.wait("() => document.querySelectorAll('#pt .q-li').length > 0"); g.done()
    c = g.two('wc')
    check(T, '반이 둘', len(c) == 2, c)
    g.to('wc', c[1]); check(T, '다른 반을 고름', g.two('wc')[0] == c[1])
    g.to('wc', c[0])
    check(T, '돌아오면 두 학생', g.tx('#pt .q-su b') == '2명 · 8문항' and g.go() == '인쇄 · 4장', (g.tx('#pt .q-su b'), g.go()))
    tap('#pt [data-p=rg][data-v=d7]'); check(T, '최근 7일', num(g.go()) >= 2, g.go()); tap('#pt [data-p=rg][data-v=all]')
    g.p.locator('#pt [data-i=ws]:checked').nth(1).click(); g.done()
    check(T, '한 학생 빼기', g.go() == '인쇄 · 2장' and g.tx('#pt .q-su b').startswith('1명'), g.go())
    g.p.evaluate("() => { document.querySelector('#pt .q-pb').scrollTop = 0; }"); g.p.screenshot(path=out('sp_phone_1.png'))
    g.js("() => document.querySelector('#pt .q-vw').scrollIntoView({ block: 'center' })"); time.sleep(.2); g.p.screenshot(path=out('sp_phone_2.png'))
    check(T, '가로 넘침 0', not g.js(BOX), g.js(BOX))
    r = g.pdf('phone'); t = [x for x in r['text'] if x.strip()]
    check(T, '인쇄 = 이바다 시험지와 정답지만 · A4', len(t) == 2 and all('이바다' in x for x in t) and '정답지' in t[1] and set(r['size']) == {(595, 842)}, [x[:50] for x in t])
    g.p.set_viewport_size({'width': 1280, 'height': 860})


BOX = """() => { var o = [], W = innerWidth, p = document.querySelector('#pt .q-pw').getBoundingClientRect(), pb = document.querySelector('#pt .q-pb');
  if (document.documentElement.scrollWidth > W || pb.scrollWidth > pb.clientWidth) o.push('가로 넘침');
  document.querySelectorAll('#pt button,#pt input,#pt select,#pt b,#pt h4,#pt h5,#pt label,#pt span').forEach(function (e) {
    var r = e.getBoundingClientRect(); if (!r.width || e.closest('.q-vw')) return;
    if (r.left < p.left - .5 || r.right > p.right + .5) o.push('밖 ' + e.className + ' ' + e.textContent.slice(0, 16));
    if (parseFloat(getComputedStyle(e).fontSize) < 12) o.push('작은 글 ' + e.textContent.slice(0, 16));
    if (e.tagName === 'BUTTON' && e.scrollWidth > e.clientWidth + 1) o.push('글이 칸보다 김 ' + e.textContent.slice(0, 20));
    if (W < 900 && (e.tagName === 'BUTTON' || e.tagName === 'SELECT' || (e.tagName === 'INPUT' && e.type !== 'checkbox')) && r.height < 43.5) o.push('낮음 ' + r.height + ' ' + (e.textContent || e.getAttribute('data-i')).slice(0, 16));
  });
  var a = Array.from(document.querySelectorAll('#pt .q-pr button,#pt .q-pr input,#pt .q-pl button,#pt .q-pl input')).filter(function (e) { return e.offsetParent; }), i, j, x, y;
  /* 굴러가는 목록 밖으로 나간 부분은 안 보이므로 목록 칸으로 잘라서 봄 */
  function see(e) { var r = e.getBoundingClientRect(), l = e.closest('.q-ls'), c = l && l.getBoundingClientRect(); return c ? { left: r.left, right: r.right, top: Math.max(r.top, c.top), bottom: Math.min(r.bottom, c.bottom) } : r; }
  for (i = 0; i < a.length; i += 1) for (j = i + 1; j < a.length; j += 1) { x = see(a[i]); y = see(a[j]); if (a[i].closest('.q-pl') === a[j].closest('.q-pl') && Math.min(x.right, y.right) - Math.max(x.left, y.left) > 1 && Math.min(x.bottom, y.bottom) - Math.max(x.top, y.top) > 1) o.push('겹침 ' + a[i].textContent.slice(0, 12) + ' × ' + a[j].textContent.slice(0, 12)); }
  return o.slice(0, 8); }"""


def t_lay(g):
    T = 'lay'
    for w, h in ((1280, 800), (1024, 768), (900, 760), (899, 760), (768, 1024), (390, 844), (360, 740)):
        g.p.set_viewport_size({'width': w, 'height': h})
        g.home(more='없음'); g.open(); g.done()
        check(T, '%d 빈 창' % w, not g.js(BOX), g.js(BOX))
        g.pick(SV, SU, X1); g.act('fx', 't'); g.act('fx', 'm'); g.act('name', 'n')
        check(T, '%d 다 편 창' % w, not g.js(BOX), g.js(BOX))
        r = g.js("() => { var p = document.querySelector('#pt .q-pp').getBoundingClientRect(), v = document.querySelector('#pt .q-vw').getBoundingClientRect(); return [p.left - v.left, v.right - p.right, p.width / p.height, v.height - p.height]; }")
        check(T, '%d 종이가 칸 안 · A4 꼴' % w, r[0] >= 0 and r[1] >= 0 and abs(r[2] - 595.276 / 841.89) < .01 and r[3] >= 0, r)
        g.act('te'); check(T, '%d 제목 고치기 칸' % w, g.js("() => { var a = document.querySelector('#pt .q-te').getBoundingClientRect(); return a.right <= innerWidth && a.width > 150; }")); g.p.keyboard.press('Escape')
        g.act('tab', 'w'); time.sleep(.3); g.done()
        check(T, '%d 학생이 틀린 것' % w, not g.js(BOX), g.js(BOX))
        g.p.screenshot(path=out('sp_lay_%d.png' % w))
        if w < 900:
            check(T, '%d 단추는 늘 보임' % w, g.js("() => { var r = document.querySelector('#pt .q-go').getBoundingClientRect(); return r.top > 0 && r.bottom <= innerHeight; }"))
    g.p.set_viewport_size({'width': 1280, 'height': 860})


ALL = ['open', 'pick', 'multi', 'hand', 'order', 'names', 'wrong', 'phone', 'tune', 'drag', 'title', 'pref', 'keys', 'err', 'print', 'lay']


def main():
    t0 = time.time(); er, away = [], []
    with Serve(), sync_playwright() as pw:
        b = pw.chromium.launch(args=NO_OUT)
        for n in ALL:
            if ONLY and n not in ONLY:
                continue
            c = b.new_context(viewport={'width': 1280, 'height': 860}, locale='ko-KR', timezone_id='Asia/Seoul')
            c.add_init_script("try { if (!localStorage.getItem('hc-set-cls')) localStorage.setItem('hc-set-cls', '*'); } catch (e) {}")   # FD1 «모든 세트»에서 시작
            c.add_init_script(SPY); c.add_init_script("window.__prints = 0; window.print = function () { window.__prints += 1; };")
            c.on('request', lambda r: away.append(r.url) if r.url.startswith('http') and not r.url.startswith((ORIGIN, 'https://i.ytimg.com/')) else None)
            c.route('https://i.ytimg.com/**', lambda r: yt_img(r))
            p = c.new_page(); p.set_default_timeout(15000)
            p.on('pageerror', lambda e, n=n: er.append((n, str(e)[:300])))
            k = len(RES)
            try:
                globals()['t_' + n](G(p))
            except Exception:
                check(n, '끝까지 돎', False, traceback.format_exc()[-900:])
            print('## %-6s %d / %d · %.0f초' % (n, sum(1 for x in RES[k:] if x[0]), len(RES) - k, time.time() - t0))
            c.close()
        b.close()
    if er:
        check('all', '쪽 오류 0', False, er[:4])
    if away:
        check('all', '바깥 요청 0', False, sorted(set(away))[:5])
    ok = sum(1 for x in RES if x[0])
    print('통과 %d / %d' % (ok, len(RES)))
    return 0 if ok == len(RES) else 1


if __name__ == '__main__':
    sys.exit(main())
