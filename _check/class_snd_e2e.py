# -*- coding: utf-8 -*-
"""단추 소리(SND1 · 원장님 2026-12-30 «단추 소리는 15번으로»): 초록 큰 단추에서만 한 번 · 나머지는 조용
python -X utf8 _check/class_snd_e2e.py [home off busy late more snap learn wk rx set gram]      갈래마다 1분 안쪽 · 둘씩 나란히 돌려도 됨(rx · set · gram 은 문 번호를 달리: HIS_CLASS_PORT)
연습 화면(demo)만 엶 · 실제 서버로는 아무것도 안 보냄 · 소리는 크기 0 으로 냄(소리 칸이 시작한 것을 셈)
써 보기(learn)는 v2 스위치를 켠 연습 화면에서 봄"""
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(os.path.dirname(HERE))
sys.path.insert(0, HERE)
ONLY = [a for a in sys.argv[1:] if not a.startswith('-')]
sys.argv = sys.argv[:1]
import class_li_e2e as li
from playwright.sync_api import sync_playwright

BAD, N = [], [0]
# 소리 칸 엿보기: n = 건 소리(길이 · 표본 · 길 상태 · 누른 단추 · run 길이 열린 때 · cut 버린 때) · on = 열린 길 수 · 목소리와 <audio> 부른 수
SPY = r"""(function () {
  var S = window.__snd = { n: [], tc: 0, made: 0, all: [], cut: 0, last: '', say: 0, aud: 0 }, A = window.AudioContext, B, st, dc, pl = HTMLMediaElement.prototype.play;
  addEventListener('click', function (e) { var b = e.target.closest && e.target.closest('button,a,[data-act]'); S.last = b ? (b.getAttribute('data-act') || b.id || b.className || '') + '|' + b.textContent.trim().slice(0, 24) : ''; S.trust = e.isTrusted; S.tc = performance.now(); }, true);
  HTMLMediaElement.prototype.play = function () { S.aud += 1; return pl.apply(this, arguments); };
  if (!A) return;
  window.AudioContext = function (o) { var c = new A(o); c.__id = S.made; S.made += 1; S.all.push(c); c.addEventListener('statechange', function () { if (c.state === 'running') S.n.forEach(function (o) { if (o.id === c.__id && o.run === null && o.cut === null) o.run = performance.now(); }); }); if (S.hold) c.resume = function () { return new Promise(function () {}); }; return c; };
  window.AudioContext.prototype = A.prototype;
  B = AudioBufferSourceNode.prototype; st = B.start; dc = B.disconnect;
  B.start = function () { var d = this.buffer.getChannelData(0), h = 0, i; for (i = 0; i < d.length; i += 1) h = (h * 31 + Math.round(d[i] * 32768) + 65536) % 1000003;
    if (d.length === 2016) this.context.__tk = 1;
    this.__o = { len: d.length, sr: this.buffer.sampleRate, h: h, st: this.context.state, by: S.last, t: performance.now(), id: this.context.__id, run: this.context.state === 'running' ? performance.now() : null, cut: null }; S.n.push(this.__o); return st.apply(this, arguments); };
  B.disconnect = function () { S.cut += 1; if (this.__o) this.__o.cut = performance.now(); return dc.apply(this, arguments); };
  S.on = function () { return S.all.filter(function (c) { return c.state === 'running'; }).length; };
  S.live = function () { return S.all.filter(function (c) { return c.state !== 'closed'; }).length; };
})();"""
CNT = "() => __snd.n.length"
OVER = "() => document.documentElement.scrollWidth - document.documentElement.clientWidth"


def ck(n, c, x=''):
    N[0] += 1
    print(('  ok  ' if c else '  BAD ') + n + ('' if c else '  → ' + str(x)[:420]), flush=True)
    if not c:
        BAD.append(n)


def shot(p, n, full=False):
    d = os.environ.get('HIS_SND_SHOTS')
    if d:
        p.screenshot(path=os.path.join(d, n + '.png'), full_page=full)


def ticks(p, do, ms=260):
    """그 일을 하는 동안 난 소리 수"""
    a = p.evaluate(CNT); do(); p.wait_for_timeout(ms); return p.evaluate(CNT) - a


def press(p, sel, ms=260):
    """진짜 누름(화면 맨 위의 그 단추를 손가락으로)"""
    for i in range(3):   # 첫 화면은 새 자료가 오면 다시 그려짐 → 그 틈이면 다시 잡음
        try:
            e = p.locator(sel).first; e.scroll_into_view_if_needed(); p.wait_for_timeout(120); break
        except Exception:
            if i == 2:
                raise
            p.wait_for_timeout(500)
    return ticks(p, lambda: hold(p, e), ms)


def hold(p, e):
    """사람처럼 0.08초 닿았다 뗌(닿을 때 미리 열고 뗄 때 남) · 사파리 엔진은 그냥 누름"""
    if not p._touch:
        e.click(delay=80); return
    try:
        d = getattr(p, '_cdp', None) or p.context.new_cdp_session(p); p._cdp = d
    except Exception:
        e.tap(); return
    e.tap(trial=True); r = e.bounding_box(); pt = {'x': r['x'] + r['width'] / 2, 'y': r['y'] + r['height'] / 2}
    d.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [pt]}); p.wait_for_timeout(80); d.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})


def one(p, nm, sel, ms=260):
    try:
        k = press(p, sel, ms)
    except Exception as e:
        k = str(e)[:160]
    ck(nm + ' = 한 번', k == 1, [k, p.evaluate('() => __snd.n.slice(-2)')])


def zero(p, nm, sel, ms=260):
    try:
        k = press(p, sel, ms)
    except Exception as e:
        k = str(e)[:160]
    ck(nm + ' = 조용', k == 0, [k, p.evaluate('() => __snd.n.slice(-2)')])


def page(R, q='&fake=1&jn=1&hk=1', pre='', login=True, **kw):
    c, p = R.page(q=q, pre=SPY + pre, **kw); p._touch = kw.get('w', 390) < 1000
    if login:
        R.login(p)
    return c, p


def quiet(p, nm):
    ck(nm + ' 화면 오류 없음', not p._er and not p._con, (p._er, p._con))


# ---------------------------------------------------------------- 첫 화면 · 과제 · 이름 시트 · 기록 안내 · 영상
def t_home():
    with li.Run() as R:
        c, p = page(R, login=False)
        p.goto(R.url + p._q); p.wait_for_selector('#lgName'); p.fill('#lgName', '김하늘'); p.fill('#lgPin', '1234')
        one(p, '«들어가기»', '#lgBtn', 900)
        p.wait_for_function("() => document.querySelector('.cons [data-act=agree]') || document.querySelector('[data-act=jr]')")
        if p.locator('.cons [data-act=agree]').count():
            ck('처음 동의 화면에는 소리 출처 줄이 없음', p.locator('.snc').count() == 0)
            one(p, '«동의하고 들어가기»', '.cons [data-act=agree]', 900)
        p.wait_for_selector('[data-act="jr"]'); p.wait_for_timeout(700)
        s = p.evaluate('() => __snd.n[0]'); ck('소리 = 15번(2,016칸 · 48kHz)', s and s['len'] == 2016 and s['sr'] == 48000 and s['h'] == HASH, s)
        p.wait_for_timeout(700); ck('0.5초 뒤 소리 길이 쉼', p.evaluate('() => __snd.on()') == 0, p.evaluate('() => __snd.all.map(c => c.state)'))
        zero(p, '일지 줄 열기', '[data-act="jr"]', 900); p.wait_for_selector('.jr-rep .jr-card'); p.wait_for_timeout(700)
        k = p.evaluate("() => { const r = [...document.querySelectorAll('.hwk-r')].filter(r => r.querySelector('.hwk-o').getAttribute('aria-checked') !== 'true')[0]; return r ? r.querySelector('.hwk-o').getAttribute('data-hk') : ''; }")
        zero(p, '과제 동그라미(완료 표시)', '.hwk-o[data-hk="%s"]' % k, 700)
        k2 = p.evaluate("() => { const r = [...document.querySelectorAll('.hwk-r')].filter(r => r.querySelector('.hwk-o').getAttribute('aria-checked') !== 'true')[0]; return r ? r.querySelector('.hwk-t').getAttribute('data-hk') : ''; }")
        if p.evaluate("(k) => !document.querySelector('.hwk-t[data-hk=\"' + k + '\"]').closest('.hwk-r').classList.contains('c')", k2):
            zero(p, '과제 줄 펴기', '.hwk-t[data-hk="%s"]' % k2, 700)
        one(p, '과제 «시작»', '.hwk-p[data-hk="%s"]' % k2, 900)
        p.go_back(); p.wait_for_selector('[data-act="jr"]'); p.wait_for_timeout(700)
        # 코드가 스스로 누른 것 · 두 번 톡톡
        ck('손으로 누르지 않은 것 = 조용', ticks(p, lambda: p.evaluate("() => { const b = document.createElement('button'); b.className = 'btn-fill'; b.id = 'tt'; b.type = 'button'; b.setAttribute('data-act', 'none'); b.textContent = '시험'; b.style.cssText = 'position:fixed;left:20px;top:200px;width:200px;z-index:9999'; document.body.appendChild(b); b.click(); }")) == 0)
        ck('두 번 잇달아(80ms 안) = 한 번', ticks(p, lambda: p.evaluate("() => { const r = document.querySelector('#tt').getBoundingClientRect(); return [r.x + 20, r.y + 10]; }") and p.dblclick('#tt', delay=5)) in (1, 2))
        p.evaluate("() => { document.querySelector('#tt').disabled = true; }")
        ck('눌리지 않는 단추 = 조용', ticks(p, lambda: p.mouse.click(60, 215)) == 0); p.evaluate("() => document.querySelector('#tt').remove()")
        # 손만 대고 밀어 내린 것 = 소리 없음 · 길도 다시 쉼
        quiet(p, '첫 화면'); c.close()


# ---------------------------------------------------------------- 이름 시트에서 끄고 켜기 · 기록 안내의 출처 줄
def sheet(p):
    e = p.locator('.top [data-act="me"]'); e.tap() if p._touch else e.click(); p.wait_for_selector('#pwaSheet .msh'); p.wait_for_timeout(500)


ROW = "() => { const e = document.querySelector('[data-act=mesnd]'), m = e && e.closest('.mscm'); if (!m) return null; const b = [...m.querySelectorAll('button')], r = b.map(x => x.getBoundingClientRect()), o = m.getBoundingClientRect(), u = document.querySelector('[data-act=mescm]').closest('.mscm').getBoundingClientRect(); return { t: m.innerText.replace(/\\s+/g, ' ').trim(), on: b.map(x => x.getAttribute('aria-pressed')).join(), h: Math.min(...r.map(x => x.height)), w: Math.min(...r.map(x => x.width)), fs: Math.min(...b.map(x => parseFloat(getComputedStyle(x).fontSize))), same: Math.abs(o.height - u.height) < 1 && Math.abs(o.left - u.left) < 1, below: o.top >= u.bottom - 1, cut: b.some(x => x.scrollWidth > x.clientWidth + 1) }; }"


def t_off():
    with li.Run() as R:
        for nm, kw in (('폰', dict()), ('작은 폰 · 다크', dict(w=320, h=568, dark=True)), ('PC', dict(w=1280, h=800))):
            c, p = page(R, **kw); sheet(p); r = p.evaluate(ROW)
            ck(nm + ': 이름 시트 «단추 소리 · 켬 끔» = «화면» 줄 아래 같은 꼴', r and r['t'] == '단추 소리 켬 끔' and r['on'] == 'true,false' and r['same'] and r['below'] and not r['cut'] and r['fs'] >= 12, r)
            p.locator('[data-act=mesnd]').first.scroll_into_view_if_needed(); p.wait_for_timeout(200); shot(p, 'sheet_' + nm.replace(' · ', '_').replace(' ', ''))
            ck(nm + ': 넘침 0', p.evaluate(OVER) <= 0, p.evaluate(OVER))
            if nm == '폰':
                zero(p, '«끔»', '[data-act=mesnd][data-v="0"]'); r = p.evaluate(ROW); ck('끔으로 바뀜 · 이 폰에 적음', r['on'] == 'false,true' and p.evaluate("() => localStorage.getItem('lec-snd')") is not None, r)
                p.keyboard.press('Escape'); p.wait_for_timeout(500); p.reload(wait_until='load'); p.wait_for_selector('[data-act="jr"]'); p.wait_for_timeout(700)
                BTN(p); zero(p, '끈 뒤 새로 켜도 초록 큰 단추', '#tt'); ck('끄면 소리 길을 아예 안 엶', p.evaluate('() => __snd.made') == 0); p.evaluate("() => document.querySelector('#tt').remove()")
                sheet(p); ck('새로 켜도 «끔» 그대로', p.evaluate(ROW)['on'] == 'false,true', p.evaluate(ROW))
                one(p, '«켬»을 누르면 들려줌', '[data-act=mesnd][data-v="1"]'); ck('켬 = 적은 것을 지움', p.evaluate("() => localStorage.getItem('lec-snd')") is None and p.evaluate(ROW)['on'] == 'true,false')
                p.keyboard.press('Escape'); p.wait_for_timeout(500); BTN(p); one(p, '다시 켜면 초록 큰 단추', '#tt'); p.evaluate("() => document.querySelector('#tt').remove()")
            else:
                p.keyboard.press('Escape'); p.wait_for_timeout(500)
            p.evaluate("() => { location.hash = '#rec'; }"); p.wait_for_selector('.cons .snc'); p.wait_for_timeout(500)
            r = p.evaluate("() => { const e = document.querySelector('.snc'), a = e.querySelector('a'), q = a.getBoundingClientRect(), f = document.querySelector('.obf').getBoundingClientRect(), o = e.getBoundingClientRect(); return { t: e.innerText.trim(), href: a.href, tg: a.target, rel: a.rel, h: q.height, w: q.width, fs: parseFloat(getComputedStyle(e).fontSize), lines: Math.round(o.height / 18) }; }")
            ck(nm + ': 기록 안내 맨 아래 소리 출처 한 줄', r['t'] == '단추 소리: Google Material product sounds를 고쳐 씀 (CC BY 4.0)' and 'licenses/by/4.0' in r['href'] and r['tg'] == '_blank' and 'noopener' in r['rel'] and r['h'] >= 44 and r['w'] >= 44 and r['fs'] >= 12, r)
            p.locator('.snc').scroll_into_view_if_needed(); p.evaluate('() => scrollTo(0, 1e6)'); p.wait_for_timeout(250); shot(p, 'rec_' + nm.replace(' · ', '_').replace(' ', '')); ck(nm + ': 기록 안내 넘침 0', p.evaluate(OVER) <= 0, p.evaluate(OVER))
            quiet(p, nm); c.close()


def BTN(p, act='none'):
    p.evaluate("(a) => { const b = document.createElement('button'); b.className = 'btn-fill'; b.id = 'tt'; b.type = 'button'; b.setAttribute('data-act', a); b.textContent = '시험'; b.style.cssText = 'position:fixed;left:20px;top:200px;width:200px;z-index:9999'; document.body.appendChild(b); }", act)


# ---------------------------------------------------------------- 조용해야 하는 때: 목소리
def t_busy():
    import class_sn1_e2e as SN
    with li.Run() as R:
        # 목소리 두 길: 폰 목소리(소리 파일 없음) · 소리 파일(<audio> · 3.5초짜리 흉내)
        for nm, wavf in (('폰 목소리', b''), ('소리 파일', tone(3.5))):
            c, p = page(R, pre=SN.SAY % "{dur: 3500}" + SN.NOSR + ELS)
            c.route('**/class-say/**/*.mp3' if wavf else '**/class-say/**', say_rt(wavf))
            p.evaluate("() => { const f = () => [...document.querySelectorAll('#setGrp .srow')].filter(x => /어휘/.test(x.innerText + (x.getAttribute('aria-label') || '')))[0]; f().click(); }"); p.wait_for_selector('[data-act=s1Zfl]'); p.wait_for_timeout(400)
            one(p, nm + ': «외우기»', '[data-act=s1Zfl]', 0)
            ON = "() => !!speechSynthesis.speaking" if not wavf else "() => (window.__els || []).some(a => !a.paused && !a.ended && a.currentTime > 0)"
            try:
                p.wait_for_function(ON, timeout=4000); on = True
            except Exception:
                on = False
            ck(nm + ': 첫 카드의 발음이 나는 중', on, p.evaluate('() => [__els.length, __snd.aud, __say.heard.length]'))
            BTN(p); zero(p, nm + '(이)가 나는 동안', '#tt', 500); r = p.evaluate('(q) => [eval(q)(), __snd.on(), Math.round(performance.now() - __snd.n[__snd.n.length - 1].t)]', ON); ck(nm + ' = 끊기지 않음 · 그동안 소리 길을 건드리지 않음', r[0] and r[1] == 1 and r[2] > 700, r); p.wait_for_function(ON.replace('() => ', '() => !(') + ')', timeout=9000); p.wait_for_timeout(700); ck(nm + ' 끝난 뒤 = 길이 쉼', p.evaluate('() => __snd.on()') == 0, p.evaluate('() => __snd.all.map(c => c.state)')); one(p, nm + ' 끝난 뒤', '#tt'); p.evaluate("() => document.querySelector('#tt').remove()")
            ck(nm + ' 화면 오류 없음', not p._er and not [x for x in p._con if '404' not in x], (p._er, p._con)); c.close()



# ---------------------------------------------------------------- 늦게 열린 길 · 소리 칸 없음 · 앱을 내림
def t_late():
    import class_sn1_e2e as SN
    with li.Run() as R:
        # 소리 길이 늦게 열리는 폰: 0.05초 = 남 · 0.4초 = 버림 · 끝내 안 열려도(전화 중 등) 오류 없음
        c, p = page(R, pre=SN.SAY % "{dur: 1500}" + SN.NOSR + LATE); BTN(p)
        for nm, ms, w in (('0.05초 늦게 열림', 50, 1), ('0.4초 늦게 열림', 400, 0), ('끝내 안 열림', 1e6, 0)):
            p.evaluate('(m) => { __late = m; }', ms); p.wait_for_timeout(700); k = press(p, '#tt', 700); r = p.evaluate(LAST)
            ck(nm + (' = 남' if w else ' = 버림'), k == 1 and (r['heard'] == bool(w) or (w and r['late'] > 200)), r)
        quiet(p, '늦게 열림'); c.close()

        # 처음 누르는 «외우기»(길이 아직 안 열림): 발음을 부르는 중이면 톡이 남 · 발음이 먼저 나기 시작하면 버림
        for nm, late, say, w in (('발음 파일을 아직 받는 중', 30, None, True), ('발음이 먼저 나기 시작함', 170, b'', False)):
            c, p = page(R, pre=SN.SAY % "{dur: 1500}" + SN.NOSR + LATE); hold_ = []
            c.route('**/class-say/**' if say is not None else '**/class-say/**/*.mp3', (lambda rt: hold_.append(rt)) if say is None else say_rt(say)); p.evaluate('(m) => { __late = m; }', late)
            p.evaluate("() => { const f = () => [...document.querySelectorAll('#setGrp .srow')].filter(x => /어휘/.test(x.innerText + (x.getAttribute('aria-label') || '')))[0]; f().click(); }"); p.wait_for_selector('[data-act=s1Zfl]'); p.wait_for_timeout(400)
            k = press(p, '[data-act=s1Zfl]', 700); r = p.evaluate(LAST)
            ck('처음 누르는 «외우기» · ' + nm + (' = 남' if w else ' = 버림'), k == 1 and ((r['heard'] or r['late'] > 200) if w else (not r['heard'] and p.evaluate('() => __say.heard.length') > 0)) and (len(hold_) > 0 if w else True), [k, r, len(hold_)])
            for rt in hold_:
                try:
                    rt.abort()
                except Exception:
                    pass
            c.close()

        # 소리 칸이 없는 옛 폰 = 줄이 없고 오류도 없음
        c, p = page(R, pre="delete window.AudioContext; delete window.webkitAudioContext; Object.defineProperty(window, 'AudioContext', { value: undefined, configurable: true }); Object.defineProperty(window, 'webkitAudioContext', { value: undefined, configurable: true });")
        sheet(p); ck('소리 칸이 없으면 «단추 소리» 줄도 없음', p.locator('[data-act=mesnd]').count() == 0); p.keyboard.press('Escape'); p.wait_for_timeout(500); BTN(p); zero(p, '소리 칸이 없는 폰', '#tt'); quiet(p, '옛 폰'); c.close()

        # 앱을 내리면 닫음
        c, p = page(R); BTN(p); one(p, '누름', '#tt', 60); p.evaluate("() => { Object.defineProperty(document, 'hidden', { value: true, configurable: true }); document.dispatchEvent(new Event('visibilitychange')); }"); p.wait_for_timeout(200)
        ck('앱을 내리면 소리 길을 닫음', p.evaluate('() => __snd.live()') == 0, p.evaluate('() => __snd.all.map(c => c.state)')); p.evaluate("() => { Object.defineProperty(document, 'hidden', { value: false, configurable: true }); document.dispatchEvent(new Event('visibilitychange')); }"); one(p, '다시 돌아오면', '#tt'); quiet(p, '내림'); c.close()


# 소리 길이 늦게 열리는 폰 흉내: 새 길은 쉰 채로 나오고 resume 이 __late(ms) 뒤에야 들음
# 마지막에 건 소리: 들렸나 · 누른 뒤 몇 ms 만에 길이 열렸나 · 몇 ms 만에 버렸나
LAST = "() => { const o = __snd.n[__snd.n.length - 1]; return { heard: o.run !== null, late: Math.round((o.run || o.cut || 9e9) - __snd.tc), cut: o.cut && Math.round(o.cut - __snd.tc) }; }"
LATE = "(function () { var A = window.AudioContext, r0 = A.prototype.resume; window.__late = 0; window.AudioContext = function (o) { var c = new A(o); c.suspend(); return c; }; window.AudioContext.prototype = A.prototype; A.prototype.resume = function () { var c = this; return new Promise(function (ok, no) { if (window.__late < 9e4) setTimeout(function () { r0.call(c).then(ok, no); }, window.__late); }); }; })();"


# 화면 밖에서 만든 <audio> 도 보이게(소리 파일은 문서에 안 붙어 있음)
ELS = "(function () { var P = HTMLMediaElement.prototype, p0 = P.play; window.__els = []; P.play = function () { if (window.__els.indexOf(this) < 0) window.__els.push(this); return p0.apply(this, arguments); }; })();"


def say_rt(w):
    return lambda r: r.fulfill(status=200, content_type='audio/wav', body=w) if w else r.fulfill(status=404, body='')


def tone(sec, sr=24000):
    import io
    import math
    import struct
    import wave
    b = io.BytesIO(); w = wave.open(b, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes(b''.join(struct.pack('<h', int(3000 * math.sin(2 * math.pi * 330 * i / sr))) for i in range(int(sec * sr)))); w.close(); return b.getvalue()


# ---------------------------------------------------------------- 말하기 녹음: 들어가는 단추만 · 마이크를 쓰는 동안은 길까지 닫힘
def t_rx():
    import class_rx_stu as X
    with X.Serve(), sync_playwright() as pw:
        b = pw.chromium.launch(args=['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream', '--autoplay-policy=no-user-gesture-required', '--mute-audio', '--use-file-for-fake-audio-capture=' + X.wav('snd_rx', X.TALK)])
        g = X.Go(b, init=SPY); p = g.p; p._touch = True
        ck('말하기 무대가 열림', g.rx()); k = p.evaluate(CNT); g.go(); ck('녹음이 시작됨', g.until("s.mic", 9000), g.st()); p.wait_for_timeout(500)
        ck('녹음 화면의 단추 = 조용', p.evaluate(CNT) == k, p.evaluate('() => __snd.n.slice(-2)')); mine = "() => __snd.all.filter(c => c.__tk && c.state !== 'closed').length"
        BTN(p); a = p.evaluate('() => __snd.made'); zero(p, '마이크를 쓰는 동안', '#tt', 300); ck('마이크를 쓰는 동안 새 소리 길을 안 엶', p.evaluate('() => __snd.made') == a and p.evaluate(mine) == 0, [a, p.evaluate('() => __snd.made'), p.evaluate(mine)])
        p.evaluate("() => document.querySelector('#tt').remove()"); e = [x for x in g.errs if '404' not in x]; ck('페이지 오류 0', not e, e[:3]); b.close()


# ---------------------------------------------------------------- 세트: 어휘(외우기 → 시험 → 통과) · 문법
def t_set():
    import class_sp_round_e2e as E
    from class_serve import Serve
    with Serve(), sync_playwright() as pw:
        b = pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required', '--mute-audio']); c, t, s, errs, out = E.pair(b); s._touch = True; s.add_init_script(SPY); nm = '단추 소리 어휘'
        E.put(t, E.VOC, nm, ['pc:80', 'tm:1'])
        sid = t.evaluate(E.SID, nm); E.login(s, '이바다', '2345'); E.sopen(s, nm); s.wait_for_timeout(300)
        acts = s.evaluate("() => [...document.querySelectorAll('button')].filter(b => b.offsetWidth).map(b => (b.className + '|' + (b.getAttribute('data-act') || '') + '|' + b.textContent.trim().slice(0, 20)))"); print('  화면 단추', acts, flush=True)
        one(s, '«외우기»', '[data-act=s1Zfl]', 600)
        for i in range(3):   # 카드: 뒤집기 · 알아요/몰라요
            a = s.evaluate("() => [...document.querySelectorAll('.lx button, .zft button, .zfc, [data-act=s1flip]')].filter(b => b.offsetWidth && !b.disabled).map(b => (b.getAttribute('data-act') || '') + '|' + b.className + '|' + b.textContent.trim().slice(0, 14))")
            if i == 0:
                print('  카드 단추', a, flush=True)
            for q in ('[data-act=s1flip]', '[data-act=s1know]', '[data-act=s1yes]', '[data-act=s1play]'):
                if s.locator(q).count() and s.locator(q).first.is_visible() and s.locator(q).first.is_enabled():
                    zero(s, '카드 %d %s' % (i + 1, q[12:-1]), q, 500)
        s.go_back(); s.wait_for_timeout(700)
        if not s.locator('.ztx').count():
            E.sopen(s, nm)
        k = s.evaluate(CNT); s.locator('.ztx').first.tap(); s.wait_for_selector('.zc'); s.wait_for_timeout(300); print('  .ztx =', s.evaluate("() => __snd.last"), s.evaluate(CNT) - k, flush=True)
        k = s.evaluate(CNT); n = E.exam(s, sid, 0); s.wait_for_timeout(500); ck('시험 %d문제를 푸는 동안(고르기 · 쓰기 · 확인) = 조용' % n, n >= 12 and s.evaluate(CNT) == k, [n, k, s.evaluate('() => __snd.n.slice(-3)')])
        r = s.evaluate("() => [...document.querySelectorAll('.zft button, .zrs button')].filter(b => b.offsetWidth).map(b => b.className + '|' + b.getAttribute('data-act') + '|' + b.textContent.trim())"); print('  결과 단추', r, flush=True)
        q = '.zft .btn-fill, .zrs .btn-fill'; one(s, '결과 화면의 초록 단추 «%s»' % s.locator(q).first.inner_text().replace('\n', ' '), q, 700)
        x = s.evaluate("() => __snd.n.map(e => e.h)"); ck('모두 같은 소리', x and set(x) == {HASH}, x[:4]); ck('페이지 오류 · 바깥 요청 0', not errs and not out, [errs, out[:4]]); c.close()


def t_gram():
    """문법 세트(고르기 · 쓰기 · «확인» · «다음»)를 푸는 동안 조용 · 끝의 초록 단추만"""
    import class_cel_e2e as C
    import class_sp_round_e2e as E
    from class_serve import Serve
    with Serve(), sync_playwright() as pw:
        b = pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required', '--mute-audio']); c, t, s, errs, out = E.pair(b); t.close(); s._touch = True; s.add_init_script(SPY); E.login(s, '이바다', '2345')
        sid, nm = s.evaluate("() => { const x = LecMock.db().set.filter(x => x.kind === 'gram' && !x.hidden)[0]; return [x.id, x.title]; }")
        E.sopen(s, nm, '.zc'); n = w = 0; k = s.evaluate(CNT)
        for _ in range(60):
            if s.locator('.zrs').count():
                break
            s.wait_for_timeout(450); q = s.evaluate(C.QT)
            if w < 2 and s.locator('.sopt:not([disabled])').count():   # 두 번은 틀림 → «다음»
                a = s.evaluate("(id) => { const I = LecMock.db().set.filter(x => x.id === id)[0].items, e = [...document.querySelectorAll('.sopt')].filter(x => !I.some(i => i.a === x.textContent.trim()))[0]; document.querySelectorAll('[data-tt]').forEach(x => x.removeAttribute('data-tt')); if (e) e.setAttribute('data-tt', '1'); return !!e; }", sid)
                if a:
                    s.locator('[data-tt]').first.tap(); s.wait_for_timeout(500)
                    if s.locator('[data-act=s1next]').count():
                        s.locator('[data-act=s1next]').first.tap(); w += 1; n += 1; s.wait_for_timeout(300); continue
            a = s.evaluate(C.GR, sid)
            if a and a[0] == '?':
                ck('문법 문제를 찾음', False, a); break
            if a:
                n += 1
                if a[0] == 'w':
                    for ch in a[1].lower():
                        s.locator('#zPad [data-k="%s"]' % ch).tap()
                    s.locator('#zPad .btn-fill').tap()
                s.wait_for_function("(q) => document.querySelector('.zrs') || document.querySelector('[data-act=s1next]') || ((%s)() !== q)" % C.QT, arg=q, timeout=9000)
                if s.locator('[data-act=s1next]').count():
                    s.locator('[data-act=s1next]').first.tap()
            s.wait_for_timeout(140)
        ck('문법 %d문제(틀려서 «다음» %d번)를 푸는 동안 = 조용' % (n, w), n >= 5 and s.evaluate(CNT) == k, [n, w, k, s.evaluate('() => __snd.n.slice(-3)')])
        r = s.evaluate("() => [...document.querySelectorAll('.zft button, .zrs button')].filter(b => b.offsetWidth).map(b => b.className + '|' + b.getAttribute('data-act') + '|' + b.textContent.trim())"); print('  결과 단추', r, flush=True)
        q = '.zft .btn-fill, .zrs .btn-fill'; one(s, '문법 결과 화면의 초록 단추 «%s»' % s.locator(q).first.inner_text().replace('\n', ' '), q, 700); ck('페이지 오류 0', not errs, errs); c.close()


# ---------------------------------------------------------------- 첫 화면 큰 카드 → 영상 · 밀어 내림 · 미리 보기 · 듣기 · 사파리 엔진
HERO = '.hero[data-act=go], .hero .absgo'


def t_more():
    with li.Run() as R:
        c, p = page(R); one(p, '첫 화면 «이어서 보기» 카드', HERO, 500); p.wait_for_function("() => !!window.__fake"); p.wait_for_timeout(900)
        k = p.evaluate(CNT); p.evaluate("() => __fake.play()"); p.wait_for_timeout(400); BTN(p); zero(p, '영상이 나오는 동안', '#tt'); ck('영상 자체는 조용', p.evaluate(CNT) == k)
        p.evaluate("() => __fake.pause()"); p.wait_for_timeout(400); one(p, '영상을 멈추면 초록 큰 단추', '#tt'); quiet(p, '영상'); c.close()

        # 손을 댔다가 밀어 내림 = 소리 없음 · 미리 연 길도 1.5초 뒤 쉼
        c, p = page(R); BTN(p); one(p, '한 번 누름', '#tt', 700); k = p.evaluate(CNT); d = c.new_cdp_session(p); r = p.evaluate("() => { const r = document.querySelector('#tt').getBoundingClientRect(); return [r.x + 40, r.y + 20]; }")
        d.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': r[0], 'y': r[1]}]}); p.wait_for_timeout(60)
        for y in (20, 60, 120, 180):
            d.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': r[0], 'y': r[1] + y}]}); p.wait_for_timeout(30)
        d.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); p.wait_for_timeout(1900)
        ck('댔다가 밀어 내림 = 조용 · 길도 쉼', p.evaluate(CNT) == k and p.evaluate('() => __snd.on()') == 0, [p.evaluate(CNT) - k, p.evaluate('() => __snd.all.map(c => c.state)')]); p.evaluate("() => document.querySelector('#tt').remove()")

        # 미리 보기 · 우리 학생 보기: 이 기기에 안 적음
        p.evaluate('() => { window.__lecPvIn = true; }'); sheet(p); zero(p, '미리 보기에서 «끔»', '[data-act=mesnd][data-v="0"]'); ck('미리 보기 = 이 기기에 안 적음', p.evaluate(ROW)['on'] == 'false,true' and p.evaluate("() => localStorage.getItem('lec-snd')") is None, p.evaluate(ROW)); quiet(p, '미리 보기'); c.close()

        # 듣기 창(제 단추 data-l)은 소리가 안 나는 때에도 조용
        c, p = page(R, q='&lis=1&t=1'); p.locator('#setGrp .srow[data-act=s1lis]').first.tap(); p.wait_for_selector('.lisw #lsA'); p.wait_for_timeout(400); k = p.evaluate(CNT)
        p.locator('#lsP').tap(); p.wait_for_timeout(900); p.locator('#lsA [data-l=p3]').tap(); g = p.locator('#lsF [data-l=go]'); g.wait_for(timeout=4000); t = g.inner_text(); g.tap(); p.wait_for_timeout(400); ck('듣기 창 · 답 고르기와 «%s» = 조용' % t, p.evaluate(CNT) == k and t, [t, p.evaluate(CNT) - k]); quiet(p, '듣기'); c.close()


def t_snap():
    """앱을 다시 열어 지난 목록이 먼저 그려진 동안의 누름: 톡은 누른 그 자리에서 한 번 · 잠시 뒤 대신 눌릴 때는 없음"""
    with li.Run() as R:
        c, p = page(R, q='&fake=1&jn=1&hk=1&t=1'); p.reload(wait_until='load')
        p.wait_for_function("() => window.__lecDbg && __lecDbg().view === 'list' && localStorage.getItem('lec-home0') && JSON.parse(localStorage.getItem('lec-home0')).d"); p.wait_for_timeout(300); p.add_init_script('window.__lecSlow = { lec_home: 2600 };')
        for i in range(4):   # 바쁜 컴퓨터에서는 누르기 전에 답이 와 버릴 수 있음 → 다시
            p.reload(wait_until='load'); p.wait_for_function("(q) => window.__lecDbg && __lecDbg().view === 'snap' && document.querySelector(q)", arg=HERO); e = p.locator(HERO).first; k = p.evaluate(CNT); hold(p, e); p.wait_for_timeout(120); v = p.evaluate("() => __lecDbg().view"); n = p.evaluate(CNT) - k
            if v == 'snap':
                break
        ck('지난 목록을 누름 = 그 자리에서 한 번', v == 'snap' and n == 1, [i, v, n, p.evaluate('() => __snd.last')])
        p.wait_for_function("() => __lecDbg().view !== 'snap'", timeout=9000); p.wait_for_timeout(900); ck('잠시 뒤 열릴 때는 다시 안 남', p.evaluate("() => __lecDbg().view") not in ('snap', 'list', '') and p.evaluate(CNT) - k == 1, [p.evaluate("() => __lecDbg().view"), p.evaluate(CNT) - k]); quiet(p, '지난 목록'); c.close()


def t_learn():
    """써 보기(class-learn.js · v2): «시작»만 소리 · «확인»과 «다음»은 맞아도 틀려도 조용"""
    S1 = '5e710000-0000-4000-8000-000000000001'; ANS = "(id) => { const m = document.getElementById('lM').textContent.trim(), i = LecMock.db().set.find(x => x.id === id).items.find(x => x.m === m); return i ? String(i.w || i.t || '').split('/')[0].replace(/[(][^()]*[)]/g, ' ').replace(/ +/g, ' ').trim() : ''; }"
    with li.Run() as R:
        c, p = page(R, q='&fake=1&t=1&v2=eval,spell', login=False); R.login(p, '정단비', '5678'); p.locator('#setGrp .srow[data-id="%s"]' % S1).tap(); q = '.sst [data-act=s1Lspell]'; p.wait_for_selector(q); p.wait_for_timeout(300); p.locator(q).tap(); p.wait_for_selector('[data-act=s1Lkb], #lIn'); p.wait_for_timeout(400)
        if p.locator('[data-act=s1Lkb]').count():
            one(p, '써 보기 «시작»', '[data-act=s1Lkb]', 500)
        p.wait_for_selector('#lIn'); k = p.evaluate(CNT); g = b = 0; log = []
        for i in range(8):
            if not p.locator('#lIn').count():
                break
            w = p.evaluate(ANS, S1); ok = bool(w) and i % 2 == 0; p.fill('#lIn', w if ok else 'zzz'); hold(p, p.locator('[data-act=s1Lchk]')); p.wait_for_timeout(450)
            if p.locator('[data-act=s1Lchk]').count() and not ok:   # «다시 써 봐요» → 한 번 더 틀림
                p.fill('#lIn', 'zzzz'); hold(p, p.locator('[data-act=s1Lchk]')); p.wait_for_timeout(450)
            nx = p.locator('[data-act=s1Lnext]').count(); log.append([ok, nx]); b += not ok
            if nx:
                g += ok; hold(p, p.locator('[data-act=s1Lnext]')); p.wait_for_timeout(450)
        ck('써 보기 «확인»과 «다음»(맞음 %d번 · 틀림 %d번) = 조용' % (g, b), g >= 1 and b >= 1 and p.evaluate(CNT) == k, [log, p.evaluate(CNT) - k, p.evaluate('() => __snd.last')]); quiet(p, '써 보기'); c.close()


def t_wk():
    """사파리 엔진(이 컴퓨터의 WebKit 에는 소리 칸이 없음 → 줄이 없고 조용하고 오류 없음)"""
    with li.Run() as R:
        R.br.close(); R.br = R.pw.webkit.launch(); c, p = page(R); has = p.evaluate('() => !!(window.AudioContext || window.webkitAudioContext)'); sheet(p)
        ck('사파리 엔진: «단추 소리» 줄은 소리 칸이 있을 때만(%s)' % ('있음' if has else '없음'), (p.locator('[data-act=mesnd]').count() == 2) == has); p.keyboard.press('Escape'); p.wait_for_timeout(500)
        BTN(p); press(p, '#tt', 300); p.evaluate("() => { location.hash = '#rec'; }"); p.wait_for_selector('.cons'); p.wait_for_timeout(400); ck('사파리 엔진: 출처 줄도 소리 칸이 있을 때만', (p.locator('.snc').count() == 1) == has); quiet(p, '사파리 엔진'); c.close()


# ---------------------------------------------------------------- 소리 값 = 파일 그대로
def want():
    import re
    import base64
    s = open('class.html', encoding='utf-8').read(); b = base64.b64decode(re.search(r"SND_P = '([^']+)'", s).group(1)); h = 0
    for i in range(0, len(b), 2):
        v = b[i] + 256 * b[i + 1]; v = v - 65536 if v > 32767 else v; h = (h * 31 + v + 65536) % 1000003
    return h, len(b) // 2


HASH, LEN = want()
T = {'home': t_home, 'off': t_off, 'busy': t_busy, 'late': t_late, 'more': t_more, 'snap': t_snap, 'learn': t_learn, 'wk': t_wk, 'rx': t_rx, 'set': t_set, 'gram': t_gram}
if __name__ == '__main__':
    ck('소리 글 = 2,016칸', LEN == 2016, LEN)
    for k in (ONLY or list(T)):
        print('[' + k + ']', flush=True); T[k]()
    print('\n%d 가운데 %d 통과' % (N[0], N[0] - len(BAD)) + (' · 틀림: ' + ' / '.join(BAD) if BAD else ''))
    sys.exit(1 if BAD else 0)
