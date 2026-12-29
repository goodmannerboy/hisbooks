# -*- coding: utf-8 -*-
# class-admin.html «합치기 · 나누기» 창(class-sets-t.js) 시험 · Playwright · 흉내 서버 ?demo=1
# 실행: py -3 _check/class_sp_sets_e2e.py 1280 [look join split less fail fail2 kinds gram hang more phone]   (폭 하나 + 묶음 · 없으면 모두)
#   셈만 = node _check/class_sp_sets_calc.js · 세트와 어휘는 모두 지어낸 것 · 그림 = OUT 폴더
import json, sys, traceback
from playwright.sync_api import sync_playwright

sys.dont_write_bytecode = True
from class_serve import Serve, ORIGIN, out
sys.stdout.reconfigure(encoding='utf-8')
W = int(sys.argv[1]) if len(sys.argv) > 1 else 1280
ONLY = set(sys.argv[2:])
PH = W < 900
RES = []


def c(name, cond, x=''):
    RES.append(bool(cond))
    if not cond:
        print('  X', W, name, '::', str(x)[:700])


# 부름 엿보기 + 실패 흉내(차례마다): lost = 서버는 했는데 답을 잃음 · net = 가지도 못함 · hang = 답이 없음 · slow · {답}
SPY = r"""
(function () {
  var v;
  window.__rpc = []; window.__fail = {}; window.__busy = 0; window.__par = 0;
  Object.defineProperty(window, 'LecMock', { configurable: true, get: function () { return v; }, set: function (x) {
    v = x;
    var st = x && x.staff, f;
    if (!st || !st.rpc || st.__spy) return;
    f = st.rpc; st.__spy = 1; window.__raw = function (fn, a) { return f.call(st, fn, a); };
    st.rpc = function (fn, a) {
      var q = window.__fail[fn], m = q && q.length ? q.shift() : '', self = this, ar = arguments, w = fn === 'lec_set_put', r;
      window.__rpc.push({ fn: fn, a: JSON.parse(JSON.stringify(a || {})) });
      if (w) { window.__busy += 1; if (window.__busy > 1) window.__par += 1; }
      if (m === 'net') r = new Promise(function (ok, no) { setTimeout(function () { no({ message: 'network' }); }, 30); });
      else if (m === 'lost') r = Promise.resolve(f.apply(self, ar)).then(function () { throw { message: 'network' }; });
      else if (m === 'slow') r = new Promise(function (ok) { setTimeout(ok, 700); }).then(function () { return f.apply(self, ar); });
      else if (m === 'hang') r = new Promise(function () { /* 답 없음 */ });
      else if (m) r = Promise.resolve(m);
      else r = Promise.resolve(f.apply(self, ar));
      if (fn === 'lec_set_list_staff' && window.__gone) r = r.then(function (o) { o.items.forEach(function (i) { if (i.title === window.__gone) i.class_ids = ['c-gone']; }); return o; });
      if (fn === 'lec_set_list_staff' && window.__pass) r = r.then(function (o) { o.items.forEach(function (i) { if (window.__pass[i.title]) { i.pass_pc = window.__pass[i.title][0]; i.ans_t = window.__pass[i.title][1]; } }); return o; });
      return r.then(function (o) { if (w) window.__busy -= 1; return o; }, function (e) { if (w) window.__busy -= 1; throw e; });
    };
  } });
})();
"""
SEED = r"""
async (big) => {
  function many(p, n) { var o = [], i; for (i = 0; i < n; i += 1) o.push({ n: String(i + 1), w: p + String.fromCharCode(97 + i % 26) + String.fromCharCode(97 + Math.floor(i / 26)), m: p + ' 뜻 ' + (i + 1) }); return o; }
  var D = [['address', '주소'], ['present', '현재의'], ['object', '물건'], ['benefit', '이익'], ['require', '요구하다'], ['address', '다루다'], ['benefit', '이익'], ['issue', '문제, 쟁점'], ['present', '제시하다'], ['object', '반대하다'], ['issue', '문제, 쟁점'], ['require', '요구하다']].map(function (x) { return { n: '', w: x[0], m: x[1] }; });
  function day(n) { var d = new Date(Date.now() + 9 * 3600000 + n * 86400000); return d.toISOString().slice(0, 10); }
  async function put(kind, title, items, on, cls) { var r = await __raw('lec_set_put', { p_id: null, p_kind: kind, p_title: title, p_cls: cls || ['c-g1a'], p_on: on, p_items: items, p_pick: null }); if (!r.ok) throw new Error(title + JSON.stringify(r)); return r.id; }
  var r = {};
  r.s3 = await put('voc', '고1 11월 모의 35~40번', many('cc', 41).concat(D.slice(8)), day(-3));
  r.s1 = await put('voc', '고1 11월 모의 1~17번', many('aa', 38).concat(D.slice(0, 5)), day(-5));
  r.s2 = await put('voc', '고1 11월 모의 29~34번', many('bb', 35).concat(D.slice(5, 8)), day(-4));
  r.b = await put('voc', '봄 교재 1~4강', many('dd', 240), day(-6));
  r.g = await put('gu', '구문 한 벌', many('g', 24).map(function (q) { return { n: q.n, e: 'I saw ' + q.w + '.', t: q.m, p: '구문' }; }), day(-6));
  r.f = await put('voc', '다음 주 어휘', many('ff', 60), day(5));
  r.m1 = await put('gram', '문법 1과', many('m', 30).map(function (q) { return { n: q.n, s: q.w + ' (is / are)', a: 'is', x: '풀이', p: '수일치' }; }), day(-7));
  r.m2 = await put('gram', '문법 2과', many('n', 30).map(function (q) { return { n: q.n, s: q.w + ' (is / are)', a: 'is', x: '풀이', p: '수일치' }; }), day(-7));
  return r;
}
"""


class T(object):
    def __init__(self, b):
        self.k = b.new_context(viewport={'width': W, 'height': 800 if not PH else 780}, device_scale_factor=2 if PH else 1, is_mobile=PH and W < 800, has_touch=PH and W < 800, locale='ko-KR', timezone_id='Asia/Seoul')
        self.k.route('**/*', lambda r: r.continue_() if r.request.url.startswith(ORIGIN) or r.request.url.startswith('data:') else r.abort())
        self.k.add_init_script("try { if (!localStorage.getItem('hc-set-cls')) localStorage.setItem('hc-set-cls', '*'); } catch (e) {}")   # FD1 «모든 세트»에서 시작
        g = self.g = self.k.new_page()
        g.set_default_timeout(6000); g.set_default_navigation_timeout(30000)
        self.er = []
        g.on('pageerror', lambda e: self.er.append(str(e)[:300]))
        g.add_init_script(SPY)
        g.goto(ORIGIN + '/class-admin.html?demo=1')
        g.wait_for_selector('nav.tabs', timeout=20000)
        g.evaluate('() => LecMock.reset()')
        self.ids = g.evaluate(SEED)
        g.goto(ORIGIN + '/class-admin.html?demo=1')
        g.wait_for_selector('nav.tabs', timeout=20000)
        self.today = g.evaluate("() => new Date(Date.now() + 9 * 3600000).toISOString().slice(0, 10)")
        g.click('nav.tabs [data-act=tab][data-v=set]')
        g.wait_for_selector('[data-act=mzOpen]')

    def J(self, js, a=None): return self.g.evaluate(js, a)
    def t(self, q): return self.g.locator(q).first.inner_text()
    def job(self): return self.t('.mz-rb').replace('\n', ' ')
    def go(self): return self.t('#mz .go')
    def z(self, q): self.g.locator('#mz ' + q).first.click()
    def day(self, n): return self.J("([d, n]) => { var p = d.split('-'), x = new Date(Date.UTC(+p[0], +p[1] - 1, +p[2]) + n * 86400000); return x.toISOString().slice(0, 10); }", [self.today, n])
    def md(self, n): p = self.day(n).split('-'); return '%d월 %d일' % (int(p[1]), int(p[2]))

    def open(self, *names):   # 목록에서 체크하고 엶
        g = self.g
        for i in g.locator('input[data-chg=lpPick]:checked').all(): i.uncheck()
        for n in names: g.locator('input[data-chg=lpPick][data-s="%s"]' % self.ids[n]).check()
        g.click('[data-act=mzOpen]')
        g.wait_for_selector('#mz .go')
        self.ready()

    def ready(self): self.g.wait_for_function("() => !/불러오는 중/.test(document.querySelector('.mz-rb').textContent)")
    def pick(self, *names):
        if PH and self.g.locator('#mz[data-ph=done]').count(): self.close(); self.open()   # 폰의 끝 화면에는 고르는 줄이 없음
        if self.J("() => { var e = document.querySelector('#mz .fold [data-z=fold]'); return !!e && e.offsetParent !== null; }"): self.z('[data-z=fold]')
        for n in names: self.z('[data-v="%s"]' % self.ids[n])
        self.ready()

    def done(self): self.g.wait_for_selector('#mz[data-ph=done]', timeout=15000)
    def close(self): self.z('.x'); self.g.wait_for_selector('#mz', state='detached')
    def sets(self): return self.J("async () => { var r = await __raw('lec_set_list_staff', {}), o = [], i, s; for (i = 0; i < r.items.length; i += 1) { s = await __raw('lec_set_get', { p_set: r.items[i].id }); s = s.set; o.push({ id: s.id, kind: s.kind, title: s.title, n: s.n, on: s.posted_on, cls: s.class_ids, hidden: s.hidden, test_n: s.test_n, rec_n: s.rec_n, up: s.updated_at, items: s.items.map(function (x) { var y = {}, k; for (k in x) if (k !== 'k') y[k] = x[k]; return y; }) }); } return o; }")
    def by(self, t): return [s for s in self.sets() if s['title'] == t]
    def fail(self, fn, *seq): self.J('a => { __fail[a[0]] = a[1]; }', [fn, list(seq)])
    def calls(self, fn): return self.J('f => __rpc.filter(function (x) { return x.fn === f; }).length', fn)
    def tiles(self): return [x.replace('\n', ' ') for x in self.g.locator('#mz .mz-t').all_inner_texts()]

    def fit(self, n):   # 옆 넘침 · 누르는 곳 크기 · 글자 크기와 잘림
        r = self.J("() => { var o = [], w = document.querySelector('#mz .mz-w').getBoundingClientRect(); document.querySelectorAll('#mz .mz-w *').forEach(function (e) { if (!e.offsetParent || e.closest('svg')) return; var b = e.getBoundingClientRect(); if (b.right > w.right + 1 || b.left < w.left - 1) o.push((e.className || e.tagName) + ' ' + Math.round(b.left) + '~' + Math.round(b.right)); }); return o.concat(document.documentElement.scrollWidth > innerWidth ? ['쪽 ' + document.documentElement.scrollWidth] : []); }")
        c('옆 넘침 ' + n, not r, r[:5])
        r = self.J("lim => Array.from(document.querySelectorAll('#mz button, #mz input')).filter(function (e) { return e.offsetParent; }).map(function (e) { var b = e.getBoundingClientRect(); return [e.textContent.trim().slice(0, 14) || e.id || e.className, Math.round(b.width), Math.round(b.height)]; }).filter(function (b) { return b[1] < lim || b[2] < lim; })", 43.5 if PH else 31.5)
        c('누르는 곳 크기 ' + n, not r, r[:6])
        r = self.J("() => Array.from(document.querySelectorAll('#mz .mz-w *')).filter(function (e) { return e.offsetParent && !e.closest('svg') && Array.from(e.childNodes).some(function (n) { return n.nodeType === 3 && n.data.trim(); }); }).filter(function (e) { var s = getComputedStyle(e); return parseFloat(s.fontSize) < 13 || (e.scrollWidth > e.clientWidth + 1 && s.display !== 'inline'); }).map(function (e) { return e.textContent.trim().slice(0, 20) + ' ' + getComputedStyle(e).fontSize + ' ' + e.scrollWidth + '>' + e.clientWidth; })")
        c('글자 크기 · 잘림 ' + n, not r, r[:6])
        r = self.J("() => Array.from(document.querySelectorAll('#mz .btn.fill')).filter(function (e) { return e.offsetParent; }).length")
        c('채운 단추 하나 ' + n, r == 1, r)

    def shot(self, n): self.g.screenshot(path=out('sets_%d_%s.png' % (W, n)))


def g_look(t):
    g = t.g
    c('단추(고른 것 없음)', t.t('[data-act=mzOpen]') == '합치기 · 나누기' and not t.J("() => document.querySelector('[data-act=mzOpen]').classList.contains('strong')"))
    t.open()
    c('빈 창', '세트를 골라 주세요' in t.job() and t.J("() => document.querySelector('#mz .go').getAttribute('aria-disabled')") == 'true', t.job())
    c('제목과 이름표', t.J("() => { var w = document.querySelector('#mz .mz-w'); return w.getAttribute('role') + w.getAttribute('aria-modal') + document.getElementById(w.getAttribute('aria-labelledby')).textContent; }") == 'dialogtrue합치기 · 나누기')
    c('반별 묶음', '고1 A반' in g.locator('#mz .mz-g').all_inner_texts(), g.locator('#mz .mz-g').all_inner_texts())
    t.fit('빈 창'); t.shot('empty')
    n0 = g.locator('#mz .mz-pk').count()
    g.fill('#mz-q', '봄 교'); c('이름으로 찾기', g.locator('#mz .mz-pk').count() == 1 and '봄 교재' in t.t('#mz .mz-pk'), n0)
    g.fill('#mz-q', '없는이름'); c('못 찾음', '찾는 이름이 없어요' in t.t('.mz-ls')); g.fill('#mz-q', ''); c('다시 모두', g.locator('#mz .mz-pk').count() == n0)
    t.pick('g'); c('종류 다르면 흐림', t.J("i => document.querySelector('#mz [data-v=\"' + i + '\"]').getAttribute('aria-disabled')", t.ids['b']) == 'true' and '같은 종류끼리만' in t.t('.mz-ls'))
    g.locator('#mz [data-v="%s"]' % t.ids['b']).click(force=True); c('못 고름', '1세트 · 24문장' in t.t('.mz-lf'), t.t('.mz-lf'))
    if not PH:
        for i in range(60): g.keyboard.press('Tab')
        c('Tab 은 창 안에서', t.J("() => document.getElementById('mz').contains(document.activeElement)"))
        g.keyboard.press('Shift+Tab'); c('Shift+Tab 도', t.J("() => document.getElementById('mz').contains(document.activeElement)"))
    g.keyboard.press('Escape'); c('Esc 로 닫힘 · 초점이 돌아옴', g.locator('#mz').count() == 0 and t.J("() => document.activeElement.getAttribute('data-act')") == 'mzOpen', t.J("() => document.activeElement.outerHTML.slice(0, 80)"))
    c('뒤 화면 풀림', t.J("() => !document.getElementById('app').inert && document.documentElement.style.overflow === ''"))
    g.locator('input[data-chg=lpPick]').first.check(); c('체크하면 진하게', t.J("() => document.querySelector('[data-act=mzOpen]').classList.contains('strong')"))


def g_join(t):
    g = t.g
    before = t.sets()
    t.open('s1', 's2', 's3')
    j = t.job()
    c('합치기 처음', '3세트를 한 세트로, 120개' in j and '모두 126개, 겹친 6개는 뺐어요' in j, j)
    c('이름', g.input_value('#mz-nm') == '고1 11월 모의 1~40번', g.input_value('#mz-nm'))
    c('겹친 어휘 두 뜻', '주소, 다루다' in t.t('.mz-du') and '문제, 쟁점' in t.t('.mz-du'), t.t('.mz-du'))
    c('여는 날 = 오늘', g.input_value('#mz-first') == t.today); c('볼 반', t.t('.mz-cv') == '고1 A반', t.t('.mz-cv'))
    c('큰 단추', t.go() == '한 세트로 합치기', t.go()); t.fit('합치기'); t.shot('join')
    t.z('[data-z=dup][data-v="0"]'); c('겹침 그대로', '한 세트로, 126개' in t.job() and '뺐어요' not in t.job(), t.job()[:120]); t.z('[data-z=dup][data-v="1"]')
    t.z('[data-z=cOpen]'); t.fit('반 고르기'); n = g.locator('#mz .chip').count(); c('반 칩', n >= 2 and g.locator('#mz .chip.on').count() == 1, n)
    t.z('.chip.on'); c('반이 없으면 못 만듦', t.J("() => document.querySelector('#mz .go').getAttribute('aria-disabled')") == 'true' and '골라 주세요' in t.t('.mz-cv')); t.z('.chip')
    c('다시 고름', t.J("() => !document.querySelector('#mz .go').getAttribute('aria-disabled')")); c0 = g.locator('#mz .chip.on').inner_text(); t.shot('cls'); t.z('[data-z=cOpen]')
    t.J("() => { __rpc = []; }"); t.z('.go'); t.done()
    c('만들었어요', '만들었어요 · 세트 1개' in t.job() and '바로 떠요' in t.job() and c0 in t.job(), t.job()); c('한 번만 보냄', t.calls('lec_set_put') == 1); t.fit('끝'); t.shot('done')
    s = t.by('고1 11월 모의 1~40번')
    c('세트 하나', len(s) == 1 and s[0]['n'] == 120 and s[0]['on'] == t.today, [(x['n'], x['on']) for x in s])
    # 문항까지 견줌: 앞 세트 차례 그대로 이어 붙이고, 겹친 것은 처음 자리에 두 뜻
    want, at = [], {}
    more = {'address': '주소, 다루다', 'present': '현재의, 제시하다', 'object': '물건, 반대하다'}
    for k in ('s1', 's2', 's3'):
        for x in [y for y in before if y['id'] == t.ids[k]][0]['items']:
            if x['w'] in at: continue
            at[x['w']] = 1; y = dict(x); y['m'] = more.get(x['w'], x['m']); y['n'] = str(len(want) + 1); want.append(y)   # 번호가 세트마다 되풀이되므로 1부터 다시
    c('문항이 꼭 같음', s and s[0]['items'] == want, [a for a in zip(s[0]['items'], want) if a[0] != a[1]][:3])
    c('원래 세트 그대로', [x for x in t.sets() if x['id'] != s[0]['id']] == before)
    c('목록에 보임', '고1 11월 모의 1~40번' in t.J("() => document.querySelector('.mz-ls').textContent"))
    r = t.J("() => { var h = document.querySelector('#mz h3').getBoundingClientRect(), f = document.querySelector('#mz .mz-ft').getBoundingClientRect(); return [h.top, f.top]; }"); c('끝 글이 위에 보임', 0 < r[0] < 220 and r[0] < r[1], r)
    t.z('[data-z=hide]'); g.wait_for_selector('#mz [data-z=show]'); a = dict((x['id'], x) for x in t.sets())
    c('원래 세트 숨기기', all(a[t.ids[k]]['hidden'] for k in ('s1', 's2', 's3')) and not a[t.ids['b']]['hidden'] and not a[s[0]['id']]['hidden'] and '3개를 숨겼어요' in t.t('.mz-ft')); t.fit('숨긴 뒤')
    t.z('[data-z=show]'); g.wait_for_selector('#mz [data-z=hide]'); c('다시 보이기', not any(x['hidden'] for x in t.sets()))
    t.z('[data-z=hide]'); g.wait_for_selector('#mz [data-z=show]')
    t.z('[data-z=undo]'); g.wait_for_selector('#mz[data-ph=edit]'); t.ready()
    c('되돌리기 = 처음 그대로', [dict(x, up='') for x in t.sets()] == [dict(x, up='') for x in before], [(x['title'], x['hidden']) for x in t.sets()])
    c('고르던 것이 돌아옴', '3세트를 한 세트로, 120개' in t.job(), t.job()[:90])
    t.close()
    c('닫은 뒤 목록', '1~40번' not in t.t('.sx-l'))
    # 한도 300
    t.open('s1', 's2', 's3', 'b'); c('300 넘음', '2세트로, 180개씩' in t.job() and '300개까지' in t.job() and len(t.tiles()) == 2 and t.go() == '세트 2개 만들기', t.job()[:150]); t.fit('300 넘음')
    g.fill('#mz-nm', '모두 모음'); c('이름이 조각에', [x.split(' 180')[0] for x in t.tiles()] == ['모두 모음 1/2', '모두 모음 2/2'], t.tiles())
    t.z('.go'); t.done(); a, b = t.by('모두 모음 1/2'), t.by('모두 모음 2/2')
    c('두 세트', len(a) == 1 and len(b) == 1 and a[0]['n'] == b[0]['n'] == 180)
    L = [x['title'] for x in t.sets()]; c('목록 차례 = 1/2 가 위', L.index('모두 모음 1/2') < L.index('모두 모음 2/2'), L[:3]); c('나란히 보내지 않음', t.J('() => __par') == 0)
    t.z('.btn.go'); c('닫기', g.locator('#mz').count() == 0); c('체크가 풀림', g.locator('input[data-chg=lpPick]:checked').count() == 0)


def g_split(t):
    g = t.g
    before = t.sets(); src = [x for x in before if x['id'] == t.ids['b']][0]['items']
    t.open('b'); j = t.job()
    c('하나면 나누기', '8세트로, 30개씩' in j and t.J("() => document.querySelector('#mz [data-f=modej]').getAttribute('aria-disabled')") == 'true', j[:120])
    c('추천이 골라짐', '추천' in t.t('.mz-op .on') and '8세트' in t.t('.mz-op .on') and g.locator('#mz .mz-op button').count() == 4)
    d = t.tiles(); c('날마다', len(d) == 8 and d[0].startswith('봄 교재 1~4강 1일차 30개 · ' + t.md(0)) and t.md(7) in d[7] and 'ddaa … dddb' in d[0], d[:1] + d[-1:]); t.fit('나누기'); t.shot('split')
    t.z('[data-z=day][data-v="2"]'); d = t.tiles(); ex, i = [], 0
    while len(ex) < 8:
        if t.J("d => new Date(d + 'T00:00:00Z').getUTCDay() % 6", t.day(i)): ex.append(t.md(i))
        i += 1
    c('주말 빼고', all(e + ' ' in x + ' ' for e, x in zip(ex, d)), [ex, d])
    t.z('[data-f=ku]'); c('세트 수 늘림', '9세트로, 26~27개씩' in t.job() and '추천 8세트' in t.t('.mz-st'), t.job()[:90]); t.z('[data-f=kd]'); t.z('.mz-op button'); c('60개씩', '4세트로, 60개씩' in t.job())
    for i in range(3): g.locator('#mz [data-f=kd]').click(force=True)
    c('두 세트 아래로는 안 감', '2세트로, 120개씩' in t.job(), t.job()[:60]); t.z('.mz-op button')
    t.z('[data-z=day][data-v="0"]'); c('한 번에', all(t.md(0) in x for x in t.tiles()) and '1/4' in t.tiles()[0]); t.z('[data-z=day][data-v="1"]')
    g.fill('#mz-first', t.day(3)); g.locator('#mz-first').dispatch_event('change'); c('첫날 바꿈', t.md(3) in t.tiles()[0] and t.md(6) in t.tiles()[3], t.tiles())
    g.fill('#mz-nm', '올림 복습'); c('이름 적기', t.tiles()[1].startswith('올림 복습 2일차'), t.tiles())
    t.z('[data-f=t2]'); t.fit('이름 고치기'); g.locator('#mz .mz-tl input').fill('따로 적은 이름'); g.keyboard.press('Enter'); c('조각 이름 고치기', t.tiles()[2].startswith('따로 적은 이름') and t.tiles()[1].startswith('올림 복습 2일차'), t.tiles())
    t.z('[data-f=t3]'); g.locator('#mz .mz-tl input').fill('버릴 이름'); g.keyboard.press('Escape'); c('Esc 는 이름만 그만둠', g.locator('#mz').count() == 1 and '버릴' not in t.tiles()[3])
    t.z('[data-f=t0]'); g.locator('#mz .mz-tl input').fill('바로 누르기'); c('큰 단추 글', t.go() == '세트 4개 만들기'); t.z('.go'); t.done(); t.shot('done4')
    c('끝 글', '세트 4개' in t.job() and t.md(3) + '부터 열려요' in t.job(), t.job()[:120])
    ss = [t.by(n) for n in ('바로 누르기', '올림 복습 2일차', '따로 적은 이름', '올림 복습 4일차')]
    c('네 세트 · 여는 날', all(len(x) == 1 for x in ss) and [x[0]['on'] for x in ss] == [t.day(3 + i) for i in range(4)], [[(y['title'], y['on']) for y in x] for x in ss])
    c('이으면 원래 문항', sum([x[0]['items'] for x in ss], []) == src); c('첫 세트가 골라짐', t.J("() => document.querySelector('.sx-it.on') && document.querySelector('.sx-it.on').getAttribute('data-s')") == ss[0][0]['id'])
    c('원래 세트 그대로', [x for x in t.sets() if x['id'] in [b['id'] for b in before]] == before)
    # 새 세트를 고르면 새로 시작
    t.pick('f'); c('끝난 뒤 다른 세트', '2세트로, 30개씩' in t.job() and g.input_value('#mz-first') == t.day(5), [t.job()[:80], g.input_value('#mz-first')])


def g_less(t):
    g = t.g
    before = t.sets()
    t.open('s1', 's2', 's3'); t.z('[data-z=mode][data-v=x]'); d = t.tiles()
    c('겹침만 빼기', '겹친 어휘 3개를 빼요' in t.job() and '앞 세트에 이미 나온 어휘를 뒤 세트에서 빼요' in t.job() and len(d) == 3 and '43개 그대로' in d[0] and '38개 → 37개' in d[1] and '45개 → 43개' in d[2], [t.job()[:120], d])
    c('차례 = 번호', '1~17번' in d[0] and '35~40번' in d[2], d); c('뜻이 다른 어휘', '주소 / 다루다' in t.t('.mz-du'), t.t('.mz-du')); t.fit('겹침만'); t.shot('less')
    t.z('[data-z=all][data-v="1"]'); c('뜻 달라도 빼기', '겹친 어휘 6개를 빼요' in t.job(), t.job()[:90]); t.z('[data-z=all][data-v="0"]')
    c('큰 단추', t.go() == '겹침 뺀 세트 2개 만들기', t.go()); t.z('.go'); t.done()
    a, b = t.by('고1 11월 모의 29~34번 (겹침 뺌)'), t.by('고1 11월 모의 35~40번 (겹침 뺌)'); o = dict((x['id'], x) for x in before)
    c('두 세트 · 문항', len(a) == len(b) == 1 and a[0]['items'] == [x for x in o[t.ids['s2']]['items'] if x['w'] != 'benefit'] and b[0]['items'] == [x for x in o[t.ids['s3']]['items'] if x['w'] not in ('issue', 'require')])
    c('여는 날은 원래대로', a[0]['on'] == t.day(-4) and b[0]['on'] == t.day(-3))
    t.z('[data-z=hide]'); g.wait_for_selector('#mz [data-z=show]'); h = dict((x['id'], x['hidden']) for x in t.sets())
    c('숨기기 = 바뀐 세트만', not h[t.ids['s1']] and h[t.ids['s2']] and h[t.ids['s3']], h); t.z('[data-z=undo]'); g.wait_for_selector('#mz[data-ph=edit]'); t.ready()
    c('되돌리기', [dict(x, up='') for x in t.sets()] == [dict(x, up='') for x in before])
    t.z('[data-z=none]'); t.pick('b', 'f'); t.z('[data-z=mode][data-v=x]'); c('겹침이 없음', '겹친 어휘가 없어요' in t.job() and t.J("() => document.querySelector('#mz .go').getAttribute('aria-disabled')") == 'true', t.job()[:90])


def g_fail(t):
    g = t.g
    n0 = len(t.sets()); t.open('b'); t.z('.mz-op button')   # 60개씩 4세트
    t.J('() => { __rpc = []; }'); t.fail('lec_set_put', '', 'lost', 'net'); t.z('.go'); g.wait_for_selector('#mz[data-ph=stop]', timeout=15000)
    c('답을 잃은 것은 찾아서 이어 감 · 못 간 데서 멈춤', '4세트 가운데 2세트를 만들었어요' in t.job() and len(t.sets()) == n0 + 2 and '연결이 끊겼어요' in t.job(), t.job()); t.fit('멈춤'); t.shot('stop')
    c('고르기 잠김', t.J("() => Array.from(document.querySelectorAll('#mz .mz-pk')).every(function (e) { return e.getAttribute('aria-disabled') === 'true'; })"))
    c('남은 것만', t.go() == '남은 2세트 만들기', t.go()); t.z('.go'); t.done()
    T = [x['title'] for x in t.sets()]; c('겹쳐 만들지 않음', len(T) == n0 + 4 and all(T.count('봄 교재 1~4강 %d일차' % i) == 1 for i in range(1, 5)), T[:8]); c('나란히 보내지 않음', t.J('() => __par') == 0)
    src = [x for x in t.sets() if x['id'] == t.ids['b']][0]['items']; c('이은 문항', sum([t.by('봄 교재 1~4강 %d일차' % i)[0]['items'] for i in range(1, 5)], []) == src)
    t.z('[data-z=undo]'); g.wait_for_selector('#mz[data-ph=edit]'); t.ready(); c('되돌림', len(t.sets()) == n0)
    # 답도 목록도 못 받음 → 확인 못 함 → 다시 누르면 먼저 찾음
    t.J('() => { __rpc = []; }'); t.fail('lec_set_put', 'lost'); t.fail('lec_set_list_staff', '', 'net'); t.z('.go'); g.wait_for_selector('#mz[data-ph=stop]')
    c('확인 못 함', '확인하지 못했어요' in t.job() and len(t.sets()) == n0 + 1, t.job())
    t.z('[data-z=edit]'); t.ready(); c('고치기로 돌아감', '4세트로, 60개씩' in t.job(), t.job()[:80]); t.close(); t.open('b'); t.z('.mz-op button'); t.z('.go'); t.done()
    T = [x['title'] for x in t.sets()]; c('창을 닫았다 와도 하나', len(T) == n0 + 4 and T.count('봄 교재 1~4강 4일차') == 1 and t.calls('lec_set_put') == 4, [len(T) - n0, t.calls('lec_set_put')])
    # 되돌리다 끊김
    t.fail('lec_set_del', 'net', 'lost'); t.z('[data-z=undo]'); g.wait_for_function("() => /다 되돌리지 못했어요/.test(document.querySelector('.mz-rb').textContent)"); c('되돌리다 끊김 = 남은 것만', len(t.sets()) == n0 + 1, len(t.sets()) - n0); t.fit('되돌리다 끊김')
    t.z('[data-z=undo]'); g.wait_for_selector('#mz[data-ph=edit]'); c('다시 되돌림', len(t.sets()) == n0)


def g_fail2(t):   # 거절 · 목록을 못 읽음 · 만드는 동안 닫기 막음
    g = t.g
    n0 = len(t.sets()); t.open('b'); t.z('.mz-op button')
    t.fail('lec_set_list_staff', 'net'); t.ready(); t.z('.go'); g.wait_for_selector('#mz[data-ph=stop]'); c('목록 못 읽음 = 안 보냄', '목록을 읽지 못했어요' in t.job() and len(t.sets()) == n0, t.job()[:90]); t.z('[data-z=edit]'); t.ready()
    t.fail('lec_set_put', {'ok': False, 'err': 'forbidden'}); t.z('.go'); g.wait_for_selector('#mz[data-ph=stop]'); c('거절', '원장님 계정만' in t.job(), t.job()[:90])
    t.fail('lec_set_put', 'slow'); t.z('.go'); g.wait_for_selector('#mz[data-ph=run]'); t.shot('run'); t.z('.x'); g.keyboard.press('Escape'); c('만드는 동안 안 닫힘', g.locator('#mz').count() == 1 and '만드는 중' in t.go(), t.go()); t.done()
    # 외우기 시작한 학생이 있으면 되돌리지 않음
    x = t.by('봄 교재 1~4강 1일차')[0]
    t.J("() => { var o = LecMock.staff.rpc; LecMock.staff.rpc = function (f, a) { var r = o.apply(this, arguments); return f === 'lec_set_list_staff' && window.__did ? r.then(function (q) { q.items.forEach(function (i) { if (i.id === window.__did) i.cnt.did = 1; }); return q; }) : r; }; }"); t.J('i => { window.__did = i; }', x['id'])
    t.z('[data-z=undo]'); g.wait_for_function("() => /외우기 시작한/.test(document.querySelector('.mz-rb').textContent)"); c('학생이 시작했으면 안 지움', len(t.sets()) == n0 + 4)
    c('겹쳐 만든 것 없음', len(set(s['title'] for s in t.sets())) == len(t.sets()))


def g_hang(t):   # 서버가 답을 안 줌(25초 뒤 끊긴 것으로 보고 목록으로 확인)
    g = t.g
    n0 = len(t.sets()); t.open('s1', 's2'); t.fail('lec_set_put', 'hang'); t.z('.go'); g.wait_for_selector('#mz[data-ph=stop]', timeout=32000)
    c('답이 없으면 멈춤', '아직 만들지 못했어요' in t.job() and len(t.sets()) == n0, t.job()[:120]); t.z('.go'); t.done(); c('다시 누르면 하나', len(t.sets()) == n0 + 1)


def g_phone(t):   # 폰: 고르는 동안 아래 줄이 늘 보이고 «고르기 끝»으로 내려감
    g = t.g
    if not PH: return
    t.open(); t.pick('b'); r = t.J("() => { var b = document.querySelector('#mz [data-z=fold]').getBoundingClientRect(); return [b.top, b.bottom, innerHeight]; }"); c('«고르기 끝»이 보임', r[0] > 0 and r[1] <= r[2], r)
    t.shot('pick'); t.z('[data-z=fold]'); r = t.J("() => { var b = document.querySelector('#mz .go').getBoundingClientRect(), h = document.querySelector('#mz h3').getBoundingClientRect(); return [h.top, b.bottom, innerHeight]; }"); c('만들 것이 보임', r[0] > 0 and r[0] < r[2] and r[1] <= r[2], r)


def g_more(t):   # 12-29 검수에서 나온 것: 뜻 일부만 같음 · 끌어다 놓기 · 만든 때 차례 · 반이 지워진 세트 · 200자 넘는 뜻 · 번호
    g = t.g
    LG = '긴' * 195
    ids = t.J('''async a => { var o = {}, i, r; for (i = 0; i < a[1].length; i += 1) { r = await __raw('lec_set_put', { p_id: null, p_kind: 'voc', p_title: a[1][i][0], p_cls: ['c-g1a'], p_on: a[0], p_items: a[1][i][1], p_pick: null }); if (!r.ok) throw new Error(JSON.stringify(r)); o[a[1][i][0]] = r.id; await new Promise(function (ok) { setTimeout(ok, 30); }); } window.__gone = '바다 글'; return o; }''',
        [t.today, [['하늘 글', [{'n': '1', 'w': 'run', 'm': '달리다'}, {'n': '2', 'w': 'sky', 'm': '하늘'}, {'n': '3', 'w': 'long', 'm': LG}]], ['바다 글', [{'n': '1', 'w': 'run', 'm': '달리다, 운영하다'}, {'n': '2', 'w': 'sky', 'm': '하늘'}, {'n': '3', 'w': 'long', 'm': '길다, 오래'}]]]])
    t.ids.update(h=ids['하늘 글'], s=ids['바다 글'])
    g.click('nav.tabs [data-act=tab][data-v=ov]') if g.locator('nav.tabs [data-act=tab][data-v=ov]').count() else None
    g.locator('[data-act=setReload], [data-act=reload], [data-act=sxReload]').first.click() if not g.locator('input[data-s="%s"]' % t.ids['s']).count() and g.locator('[data-act=setReload], [data-act=reload], [data-act=sxReload]').count() else None
    g.click('nav.tabs [data-act=tab][data-v=set]'); g.wait_for_selector('input[data-chg=lpPick][data-s="%s"]' % t.ids['s'])
    n0 = len(t.sets()); t.open('h', 's'); t.J('() => { __rpc = []; }')
    c('합치기 = 먼저 만든 것이 앞 · 200자 넘는 뜻은 따로', '2세트를 한 세트로, 4개' in t.job() and '겹친 2개는 뺐어요' in t.job() and 'run … long' in t.tiles()[0], [t.job()[:120], t.tiles()])
    # 끌어다 놓기
    r = t.J('''() => ['dragenter', 'dragover', 'drop'].map(function (n) { var d = new DataTransfer(), e; d.items.add(new File(['x'], '강의.txt', { type: 'text/plain' })); e = new DragEvent(n, { bubbles: true, cancelable: true, dataTransfer: d }); document.querySelector('#mz .mz-w').dispatchEvent(e); return e.defaultPrevented; })'''); g.wait_for_timeout(300)
    c('파일을 놓아도 아무 일 없음', r == [True, True, True] and g.locator('#mz').count() == 1 and t.J("() => !Array.from(document.querySelectorAll('h2, h3')).some(function (e) { return e.offsetParent && /새 강의/.test(e.textContent); })"), r)
    t.z('.go'); t.done(); a = t.by('하늘 글 외 1세트')[0]
    c('합친 문항 · 번호 1부터', [(x['n'], x['w'], x['m']) for x in a['items']] == [('1', 'run', '달리다, 운영하다'), ('2', 'sky', '하늘'), ('3', 'long', LG), ('4', 'long', '길다, 오래')], [(x['n'], x['w'], x['m'][:12]) for x in a['items']])
    t.z('[data-z=undo]'); g.wait_for_selector('#mz[data-ph=edit]'); t.ready(); c('되돌림', len(t.sets()) == n0)
    # 겹침만 빼기: 뜻이 더 있는 어휘는 남고, 반이 지워진 세트는 반을 고름
    t.z('[data-z=mode][data-v=x]'); j = t.job()
    c('뜻이 하나라도 다르면 남김', '겹친 어휘 1개를 빼요' in j and '달리다 / 달리다, 운영하다' in t.t('.mz-du'), j[:200])
    c('지워진 반 = 고르는 칸이 보임', '바다 글 세트의 반이 지워져' in j and g.locator('#mz .chip').count() >= 2 and g.locator('#mz .chip.on').count() == 0 and t.J("() => document.querySelector('#mz .go').getAttribute('aria-disabled')") == 'true', j[:300]); t.fit('지워진 반'); t.shot('gone')
    t.z('.chip'); t.z('.go'); t.done(); a = t.by('바다 글 (겹침 뺌)')
    c('고른 반으로 만듦', len(a) == 1 and a[0]['cls'] == ['c-g1a'] and [x['w'] for x in a[0]['items']] == ['run', 'long'] and a[0]['items'][0]['m'] == '달리다, 운영하다', a and [a[0]['cls'], [x['w'] for x in a[0]['items']]])


def g_kinds(t):
    g = t.g
    seedv, seedg = '5e710000-0000-4000-8000-000000000001', '5e710000-0000-4000-8000-000000000002'
    n0 = len(t.sets()); t.J("async i => { await __raw('lec_set_testn', { p_set: i, p_n: 20 }); await __raw('lec_rx_set', { p_sets: [i], p_kinds: ['vo'], p_n: 12 }); }", t.ids['b'])
    t.J("() => { var L = window.Lec; window.__setp = []; L.setPass = function (call, id, p, a) { window.__setp.push([id, p, a]); return Promise.resolve(window.__sp && window.__sp.length ? window.__sp.shift() : { ok: true }); }; window.__pass = { '봄 교재 1~4강': [80, 2] }; }")
    g.evaluate("() => { document.querySelector('[data-act=reload]') && document.querySelector('[data-act=reload]').click(); }"); g.wait_for_timeout(600)
    t.open('b'); g.locator('#mz .mz-op button').nth(1).click(); c('6세트', '6세트로, 40개씩' in t.job(), t.job()[:70]); t.J('() => { window.__sp = [{ ok: false, err: "network" }]; }'); t.z('.go'); t.done()
    rx = t.J("async () => (await __raw('lec_rx_list', {})).sets"); s = [t.by('봄 교재 1~4강 %d일차' % i)[0] for i in range(1, 7)]
    c('시험 문항 수', all(x['test_n'] == 20 for x in s), [x['test_n'] for x in s]); c('말하기', all(rx.get(x['id'], {}).get('kinds') == ['vo'] and rx[x['id']]['rn'] == 12 for x in s), [rx.get(x['id']) for x in s])
    c('통과 기준 · 답 시간', len(t.J('() => __setp')) == 6 and all(a[1:] == [80, 2] for a in t.J('() => __setp')), t.J('() => __setp')); c('안 된 것 알림', '통과 기준과 답 시간을 같게 맞추지 못했어요' in t.job(), t.job()[:140]); t.fit('안 된 것')
    t.z('[data-z=again]'); g.wait_for_function("() => !/맞추지 못했어요/.test(document.querySelector('.mz-rb').textContent)"); c('다시 하기 = 그것만', len(t.J('() => __setp')) == 7 and len(t.sets()) == n0 + 6)
    t.z('[data-z=undo]'); g.wait_for_selector('#mz[data-ph=edit]'); t.ready(); t.z('.mz-op button'); g.locator('#mz .mz-op button').last.click(); t.z('.go'); t.done(); s = t.by('봄 교재 1~4강 1일차')[0]; c('20개 세트 = 시험 전부', s['n'] == 20 and s['test_n'] is None, [s['n'], s['test_n']]); t.z('[data-z=undo]'); g.wait_for_selector('#mz[data-ph=edit]'); t.ready()
    # 구문
    t.z('[data-z=none]'); t.pick('g'); c('구문 나누기', '2세트로, 12문장씩' in t.job(), t.job()[:70]); t.fit('구문'); t.shot('gu'); t.z('.go'); t.done()
    a, b = t.by('구문 한 벌 1일차')[0], t.by('구문 한 벌 2일차')[0]; src = [x for x in t.sets() if x['id'] == t.ids['g']][0]['items']; c('구문 문항', a['items'] + b['items'] == src and a['kind'] == 'gu')
    c('구문에는 통과 기준 없음', len(t.J('() => __setp')) == 7 + 12, len(t.J('() => __setp')))
    t.pick('g'); g.locator('#mz [data-v="%s"]' % a['id']).click(); t.ready(); c('구문 겹침', '2세트를 한 세트로, 24문장' in t.job() and '겹친 12개는 뺐어요' in t.job(), t.job()[:120]); t.z('[data-z=mode][data-v=x]'); c('구문 겹침만', '겹친 문장 12개를 빼요' in t.job(), t.job()[:90]); t.fit('구문 겹침')


def g_gram(t):   # 문법 · 예문과 그림 칸
    g = t.g
    t.open('m1', 'm2'); c('문법 50 넘음', '2세트로, 30문제씩' in t.job() and '50문제까지' in t.job(), t.job()[:120]); c('문법 이름', g.input_value('#mz-nm') == '문법 1~2과', g.input_value('#mz-nm')); t.fit('문법'); t.z('.go'); t.done()
    a, b = t.by('문법 1~2과 1/2')[0], t.by('문법 1~2과 2/2')[0]; o = dict((x['id'], x['items']) for x in t.sets()); c('문법 문항', a['items'] + b['items'] == [dict(x, n=str(i + 1)) for i, x in enumerate(o[t.ids['m1']] + o[t.ids['m2']])] and a['kind'] == 'gram')
    # 예문 칸은 그대로 실어 보냄(보낸 것으로 견줌) · 모르는 칸은 버림
    t.close(); t.J("i => { var o = LecMock.staff.rpc; LecMock.staff.rpc = function (f, a) { var r = o.apply(this, arguments); return f === 'lec_set_get' && a.p_set === i ? r.then(function (q) { q.set.items[0].ex = 'A {ffaa}.\\n해석'; q.set.items[0].zz = 'leaf'; return q; }) : r; }; }", t.ids['f'])
    t.open('f'); t.J('() => { __rpc = []; }'); t.z('.go'); t.done(); p = t.J("() => __rpc.filter(function (x) { return x.fn === 'lec_set_put'; }).map(function (x) { return x.a.p_items; })")
    c('예문', p[1][0].get('ex') == 'A {ffaa}.\n해석' and 'zz' not in p[1][0] and 'ex' not in p[1][1] and all('k' not in x for y in p for x in y), p[1][:2])


G = [('look', g_look), ('join', g_join), ('split', g_split), ('less', g_less), ('fail', g_fail), ('fail2', g_fail2), ('kinds', g_kinds), ('gram', g_gram), ('hang', g_hang), ('more', g_more), ('phone', g_phone)]
if __name__ == '__main__':
    with Serve(), sync_playwright() as p:
        b = p.chromium.launch()
        for n, f in G:
            if ONLY and n not in ONLY: continue
            a = len(RES); t = None
            try:
                t = T(b); f(t)
            except Exception:
                RES.append(False); print('  X', W, n, '멈춤', traceback.format_exc()[-900:])
                try: print('    ', t.job()[:300]); t.shot('err_' + n)
                except Exception: pass
            if t:
                c('화면 오류 없음 ' + n, not t.er, t.er[:3]); t.k.close()
            print(W, n, sum(RES[a:]), '/', len(RES[a:]), flush=True)
        b.close()
    print('폭', W, '맞음', sum(RES), '틀림', len(RES) - sum(RES)); sys.exit(0 if all(RES) else 1)
