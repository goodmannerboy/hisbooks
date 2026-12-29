# -*- coding: utf-8 -*-
"""낱말 소리 파일(SF1 · class-say/*.mp3) 검사 · 흉내 서버(?demo=1&fake=1&t=1)
python _check/class_say_e2e.py            (전부)
python _check/class_say_e2e.py 목소리     (이름이 든 것만)
python _check/class_say_e2e.py webkit     (WebKit · 소리 요소는 흉내)
- Chromium = 진짜 소리를 진짜 <audio> 로 냄(크기만 끔) · 폰 목소리는 흉내(__say) → 어느 쪽으로 났는지 가름
- 화면 시험의 소리는 이 파일이 만든 0.6초 소리(낱말 = 시연 세트에서 읽음) · 진짜 class-say/ 는 «파일 목록»이 봄
"""
import io, json, math, os, re, struct, sys, time, traceback, wave

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding='utf-8')
import class_sn1_e2e as E
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WK = 'webkit' in sys.argv[1:]
ARGS = [a for a in sys.argv[1:] if a != 'webkit']
SAYD = os.path.join(ROOT, 'class-say')
LIST = {}   # 시연 세트의 낱말(main 이 채움)


def tone(sec=.6, sr=24000):
    b = io.BytesIO(); w = wave.open(b, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes(b''.join(struct.pack('<h', int(3000 * math.sin(2 * math.pi * 330 * i / sr))) for i in range(int(sec * sr)))); w.close()
    return b.getvalue()


SND = tone()
RES, CUR = [], ['']

# 소리 요소 엿보기: __aud = [{src, tap, t, on, end, err, rate}] · deny = 누름 밖 play 를 막음(한 번 누름 안에서 연 요소는 됨)
AUD = r"""(function (o) {
  var M = window.__aud = { log: [], deny: !!o.deny, fake: !!o.fake, tap: false, broke: !!o.broke, stall: !!o.stall }, mc = new MessageChannel(), P = HTMLMediaElement.prototype, op = P.play;
  mc.port1.onmessage = function () { M.tap = false; };
  ['click', 'touchend', 'pointerup', 'keydown'].forEach(function (e) { document.addEventListener(e, function () { M.tap = true; mc.port2.postMessage(0); }, true); });
  function note(a, src) { var r = { src: src, t: Date.now(), tap: M.tap, on: 0, end: 0, rate: a.playbackRate, err: '' }; M.log.push(r); return r; }
  function nm(s) { s = String(s || ''); return s.indexOf('data:') === 0 ? 'nil' : (s.indexOf('blob:') === 0 ? (M.blob && M.blob[s]) || 'blob' : decodeURIComponent(s.split('/').pop().replace(/\?.*$/, ''))); }
  /* blob 주소가 어느 파일인지 */
  M.blob = {};
  var f0 = window.fetch, cu = URL.createObjectURL.bind(URL), last = new WeakMap();
  var bufs = new WeakMap(), B0 = window.Blob;   /* 문장 파일 = arrayBuffer → Blob */
  window.fetch = function (u) { return f0.apply(this, arguments).then(function (r) { var b0 = r.blob.bind(r), a0 = r.arrayBuffer.bind(r), n = decodeURIComponent(String(u).split('/').pop()); r.blob = function () { return b0().then(function (b) { last.set(b, n); return b; }); }; r.arrayBuffer = function () { return a0().then(function (b) { bufs.set(b, n); return b; }); }; return r; }); };
  window.Blob = function (p, o) { var x = new B0(p || [], o || {}); if (p && p[0] && bufs.has(p[0])) last.set(x, bufs.get(p[0])); return x; }; window.Blob.prototype = B0.prototype;
  URL.createObjectURL = function (b) { var x = cu(b); if (last.has(b)) M.blob[x] = last.get(b); return x; };
  if (!M.fake) {
    P.play = function () {
      var a = this, r = note(a, nm(a.src)), p;
      a.volume = 0;
      if (M.deny && !M.tap && !a.__open) { r.err = 'NotAllowedError'; return Promise.reject(new DOMException('no', 'NotAllowedError')); }
      if (M.tap) a.__open = true;
      a.addEventListener('playing', function () { if (!r.on && M.log[M.log.length - 1] === r) r.on = Date.now(); });
      a.addEventListener('ended', function () { if (r.on && !r.end && M.log[M.log.length - 1] === r) r.end = Date.now(); });
      p = op.apply(a, arguments);
      if (p) p.then(null, function (e) { r.err = r.err || e.name; });
      return p;
    };
    return;
  }
  function A(s) { this.src = s || ''; this.paused = true; this.playbackRate = 1; }
  Object.defineProperty(A.prototype, 'duration', { get: function () { return M.dur || .6; } });
  Object.defineProperty(A.prototype, 'currentTime', { get: function () { return this.__r && this.__r.on && !this.paused ? (Date.now() - this.__r.on) * this.playbackRate / 1000 : 0; }, set: function () {} });
  A.prototype.play = function () {
    var a = this, r = note(a, nm(a.src)), g = (a.__g = (a.__g || 0) + 1);
    if (M.deny && !M.tap && !a.__open) { r.err = 'NotAllowedError'; return Promise.reject(new DOMException('no', 'NotAllowedError')); }
    if (M.tap) a.__open = true;
    if (M.broke) { setTimeout(function () { if (a.__g === g && a.onerror) a.onerror({}); }, 20); return Promise.reject(new DOMException('no', 'NotSupportedError')); }
    a.paused = false; a.__r = r;
    setTimeout(function () { if (a.__g !== g || a.paused) return; r.on = Date.now(); if (a.onplaying) a.onplaying({}); }, 30);
    if (!M.stall) setTimeout(function () { if (a.__g !== g || a.paused) return; r.end = Date.now(); a.paused = true; if (a.onended) a.onended({}); }, 30 + (M.dur || .6) * 1000 / a.playbackRate);
    return Promise.resolve();
  };
  A.prototype.pause = function () { if (!this.paused && this.__r && !this.__r.cut) this.__r.cut = Date.now(); this.paused = true; };
  window.Audio = A;
})(%s);"""
KO = [{'name': 'Microsoft Heami', 'lang': 'ko-KR', 'voiceURI': 'heami', 'localService': True, 'default': True}]
NOSS = "try { Object.defineProperty(window, 'speechSynthesis', { configurable: true, get: function () { return undefined; } }); delete window.SpeechSynthesisUtterance; } catch (e) {}"


def ok(name, cond, info=''):
    RES.append((CUR[0], name, bool(cond)))
    if not cond:
        print('  실패 · %s · %s · %s' % (CUR[0], name, str(info)[:400]), flush=True)
    return bool(cond)


def fn(w):
    v = LIST.get(' '.join(w.split()).lower())
    return (' '.join(w.split()).lower() if v == 1 else str(v)) + '.mp3'


def start(br, url, aud=None, voices=None, pre='', route=None, name='정단비', pin='5678', mem=True, w=390, h=844, dsf=1):
    a = dict(aud or {})
    if WK:
        a['fake'] = True
    c, p = E.ctx(br, w=w, h=h, dsf=dsf, say={'voices': voices} if voices is not None else None, pre=pre, files=True)
    c.add_init_script(AUD % json.dumps(a))
    c.route('**/class-say/list.json*', lambda r: r.fulfill(status=200, content_type='application/json', body=json.dumps({'v': 1, 'w': LIST})))
    c.route('**/class-say/*.mp3', lambda r: r.fulfill(status=200, content_type='audio/wav', body=SND))
    if route:
        route(c)
    E.login(p, url, name, pin)
    if mem:
        E.opn(p, '어휘')
    return c, p


def last(p, w, ms=2500):
    """지금 카드의 파일이 정말 났는지"""
    try:
        p.wait_for_function("f => { var a = __aud.log.filter(x => x.src === f); return a.length && a[a.length - 1].on; }", arg=fn(w), timeout=ms)
        return True
    except Exception:
        return False


LOG = lambda p: p.evaluate('() => __aud.log.map(x => [x.src, x.tap ? 1 : 0, x.on ? 1 : 0, x.end ? 1 : 0, x.err])')
CNT = lambda p: p.evaluate("() => __aud.log.filter(x => x.src !== 'nil').length")
VIS = lambda p: p.evaluate("() => { var v = function (i) { var e = document.getElementById(i); return !!(e && !e.hidden && e.offsetHeight); }; return { say: v('vSay'), auto: v('vAuto'), nos: v('vNos') }; }")
tts = lambda p: [t for t in E.HT(p) if t.strip()] if p.evaluate('() => !!window.speechSynthesis') else []


def yes(p):
    w = E.word(p)
    p.wait_for_timeout(360); p.click('.vbtns [data-act=s1yes]')   # SP1: 카드가 그려지고 0.35초 안의 누름은 앱이 안 받음
    p.wait_for_function("w => { var e = document.querySelector('#vCard .vw'); return e && e.textContent.trim() !== w; }", arg=w)
    return E.word(p)


def fin(c, p):
    ok('페이지 오류 0', not p._er, p._er[:2])
    c.close()


# ------------------------------------------------------------------ 시나리오
def s_play(br, url):
    """목소리가 있는 폰: 파일이 먼저 · 폰 목소리는 안 씀 · 넘김 · 누름 · 🔊"""
    c, p = start(br, url)
    w = E.word(p)
    ok('첫 카드가 저절로 남', last(p, w), LOG(p))
    ok('폰 목소리는 안 씀', not tts(p), tts(p))
    a = p.evaluate("() => __aud.log[0]")
    ok('여는 누름 안에서 소리 요소를 엶', a and a['src'] in ('nil', fn(w)) and a['tap'], LOG(p))   # SP1: 문항을 미리 받아 두었으면 첫 카드의 소리를 그 누름 안에서 바로 냄
    for i in range(3):
        t = time.time(); w = yes(p)
        ok('넘긴 카드 %d 바로 남' % (i + 1), last(p, w, 1200), LOG(p)[-3:])
        d = p.evaluate("() => { var x = __aud.log[__aud.log.length - 1]; return x.on - x.t; }")
        ok('넘긴 카드 %d 소리 시작 0.35초 안' % (i + 1), 0 <= d < 350, d)
    p.wait_for_function('() => __aud.log[__aud.log.length - 1].end', timeout=4000)
    p.evaluate('() => { __aud.dur = 2; }')   # 가짜 소리(웹킷)는 0.6초라 느린 컴퓨터에서는 둘째 누름 전에 끝남 → 이 자리만 길게
    n = CNT(p); p.click('#vCard'); p.wait_for_timeout(250)
    ok('카드를 누르면 다시 남', CNT(p) == n + 1 and last(p, w), LOG(p)[-3:])
    n = CNT(p); p.click('#vCard'); p.wait_for_timeout(120)
    ok('나오는 중에 누르면 끊지 않음', CNT(p) == n, LOG(p)[-3:]); p.evaluate('() => { __aud.dur = 0; }')
    p.wait_for_function('() => __aud.log[__aud.log.length - 1].end', timeout=4000)
    n = CNT(p); p.click('#vSay'); p.wait_for_timeout(200)
    ok('🔊 를 누르면 남', CNT(p) == n + 1 and last(p, w), LOG(p)[-3:])
    ok('여태 폰 목소리 0', not tts(p), tts(p))
    v = VIS(p); ok('🔊 · 자동 발음 보임 · 안내 글 없음', v == {'say': True, 'auto': True, 'nos': False}, v)
    fin(c, p)


def s_novoice(br, url):
    """영어 목소리가 없는 기기 · 말소리 기능이 아예 없는 화면(카톡 안)"""
    for tag, vo, pre in (('한국어 목소리뿐', KO, ''), ('말소리 기능 없음', None, NOSS)):
        c, p = start(br, url, voices=vo, pre=pre)
        w = E.word(p)
        ok('%s: 첫 카드 남' % tag, last(p, w), LOG(p))
        v = VIS(p); ok('%s: 단추 보임 · 안내 글 없음' % tag, v == {'say': True, 'auto': True, 'nos': False}, v)
        w = yes(p); ok('%s: 넘긴 카드 남' % tag, last(p, w), LOG(p)[-2:])
        p.wait_for_function('() => __aud.log[__aud.log.length - 1].end', timeout=4000)
        p.click('#vSay'); ok('%s: 🔊 남' % tag, last(p, w) and CNT(p) >= 3, LOG(p)[-2:])
        fin(c, p)


def s_nofile(br, url):
    """파일이 없는 말: 폰 목소리로(품사 표시 · 한글 · ~ 는 안 읽음) · 목소리도 없으면 안내 글"""
    def rt(c):
        c.route('**/class-say/list.json*', lambda r: r.fulfill(status=200, content_type='application/json', body='{"w":{"zzz":1}}'))
    c, p = start(br, url, route=rt)
    w = E.word(p)
    ok('폰 목소리로 남', E.heard(p, 1) is not False and tts(p)[:1] == [w], tts(p))
    ok('파일은 안 부름', not [x for x in LOG(p) if x[0].endswith('.mp3')], LOG(p))
    fin(c, p)
    want = {'force(동사)': 'force', 'set ~ apart': 'set, apart', 'the 비교급, the 비교급': 'the, the', 'present (형용사)': 'present', 'as well as': 'as well as'}
    c, p = start(br, url, route=rt, mem=False)
    p.evaluate("""(ws) => { var o = Lec.setItems; Lec.setItems = function () { return o.apply(Lec, arguments).then(function (r) { ((r && r.items) || []).forEach(function (i, j) { i.w = ws[j % ws.length]; }); return r; }); }; }""", list(want))
    E.opn(p, '어휘')
    seen = {}
    for i in range(6):
        w = E.word(p); p.wait_for_timeout(300)
        seen[w] = tts(p)[-1:]
        p.click('.vbtns [data-act=s1yes]'); p.wait_for_timeout(380)
    for w, t in seen.items():
        ok('읽는 글 다듬음: %s' % w, t == [want.get(w)], t)
    ok('다듬는 꼴을 셋 넘게 봄', len(seen) >= 3, list(seen))
    fin(c, p)
    c, p = start(br, url, route=rt, voices=KO)
    v = VIS(p); p.wait_for_timeout(300); v = VIS(p)
    ok('파일도 목소리도 없음 = 단추 숨김 · 안내 글', v == {'say': False, 'auto': False, 'nos': True}, v)
    fin(c, p)


def s_neterr(br, url):
    """목록을 못 받음 · 소리 파일을 못 받음 = 폰 목소리로"""
    c, p = start(br, url, route=lambda c: c.route('**/class-say/list.json*', lambda r: r.fulfill(status=404, body='x')))
    w = E.word(p); E.heard(p, 1)
    ok('목록 404: 폰 목소리로 남', tts(p)[:1] == [w], tts(p))
    fin(c, p)
    c, p = start(br, url, aud={'broke': True}, route=lambda c: c.route('**/class-say/*.mp3', lambda r: r.abort()))
    w = E.word(p); E.heard(p, 1)
    ok('소리 파일 못 받음: 폰 목소리로 남', tts(p)[:1] == [w], [tts(p), LOG(p)])
    w = yes(p); p.wait_for_timeout(900)
    ok('다음 카드도 남', tts(p)[-1:] == [w], [tts(p), LOG(p)])
    fin(c, p)


def s_late(br, url):
    """소리 목록이 늦게 옴: 영어 목소리가 없는 기기의 첫 카드도 목록이 오면 남"""
    hold = []
    c, p = start(br, url, voices=KO, route=lambda c: c.route('**/class-say/list.json*', lambda r: hold.append(r)))
    w = E.word(p); p.wait_for_timeout(300)
    v = VIS(p); ok('목록 전 = 안내 글', v['nos'] and not v['say'], v)
    ok('목록을 부름', len(hold) == 1, len(hold))
    hold[0].fulfill(status=200, content_type='application/json', body=json.dumps({'v': 1, 'w': LIST}))
    ok('목록이 오면 첫 카드가 남', last(p, w), LOG(p))
    v = VIS(p); ok('단추가 나오고 안내 글이 없어짐', v == {'say': True, 'auto': True, 'nos': False}, v)
    fin(c, p)


def s_deny(br, url):
    """아이폰처럼 누름 밖 소리를 막는 폰: 여는 누름에서 열어 두어 첫 카드도 남 · 자동 발음을 끄고 열었다가 켜도 남"""
    c, p = start(br, url, aud={'deny': True}, voices=KO)
    w = E.word(p)
    ok('첫 카드 남(누름 밖)', last(p, w), LOG(p))
    w = yes(p); ok('다음 카드 남', last(p, w), LOG(p)[-2:])
    p.click('#vAuto'); p.wait_for_timeout(100); n = CNT(p)
    w = yes(p); p.wait_for_timeout(400)
    ok('자동 발음 끔 = 저절로 안 남', CNT(p) == n, LOG(p)[-2:])
    p.click('#vSay'); ok('🔊 는 남', last(p, w), LOG(p)[-2:])
    fin(c, p)
    c, p = start(br, url, aud={'deny': True}, voices=KO, pre="try { localStorage.setItem('lec-say-auto', '0'); } catch (e) {}")
    w = E.word(p); p.wait_for_timeout(500)
    ok('끈 채로 열면 조용함', CNT(p) == 0, LOG(p))
    p.click('#vAuto'); ok('켜면 바로 남', last(p, w), LOG(p))
    w = yes(p); ok('그다음 카드도 남', last(p, w), LOG(p)[-2:])
    fin(c, p)


def s_leave(br, url):
    """나가면 멈춤 · 빠르기"""
    c, p = start(br, url, pre="try { localStorage.setItem('lec-say-rate', '0.7'); } catch (e) {}")
    w = E.word(p); last(p, w)
    x = p.evaluate("() => { var a = __aud.log.filter(x => x.src !== 'nil').pop(); return a.rate; }")
    ok('느리게 = 0.78배', abs(x - 0.7 / 0.9) < .01, x)
    p.click('#vSay'); p.wait_for_timeout(60)
    p.click('.sw [data-act=s1back], .sw .sback, [data-act=s1back]'); p.wait_for_timeout(1500)
    a = p.evaluate("() => __aud.log.filter(x => x.src !== 'nil').pop()")
    ok('나가면 소리가 멈춤(끝까지 안 감)', not a['end'], a)
    fin(c, p)


def s_list(br, url):
    """진짜 class-say/: 목록과 파일이 짝이 맞음 · 크기 · 이름"""
    W = json.load(open(os.path.join(SAYD, 'list.json'), encoding='utf-8'))['w']
    fs = {f for f in os.listdir(SAYD) if f.endswith('.mp3')}
    want = {(k if v == 1 else v) + '.mp3' for k, v in W.items()}
    ok('목록에 있는 파일이 모두 있음', want <= fs, sorted(want - fs)[:5])
    ok('목록에 없는 파일 0', fs <= want, sorted(fs - want)[:5])
    ok('낱말은 작은 글자 · 빈칸 하나', all(k == ' '.join(k.split()).lower() for k in W), [k for k in W if k != ' '.join(k.split()).lower()][:5])
    ok('파일 이름은 a-z 0-9 -', all(re.fullmatch(r'[a-z0-9-]+\.mp3', f) for f in want), [f for f in want if not re.fullmatch(r'[a-z0-9-]+\.mp3', f)][:5])
    sz = {f: os.path.getsize(os.path.join(SAYD, f)) for f in fs}
    ok('파일 1~40KB', all(1000 < x < 40000 for x in sz.values()), [x for x in sz.items() if not 1000 < x[1] < 40000][:5])
    bad = [f for f in fs if open(os.path.join(SAYD, f), 'rb').read(2)[:1] != b'\xff' and open(os.path.join(SAYD, f), 'rb').read(3) != b'ID3']
    ok('mp3 꼴', not bad, bad[:5])
    print('    낱말 %d · 파일 %d · %.1fMB' % (len(W), len(fs), sum(sz.values()) / 1e6), flush=True)


PLAN = [('파일 목록', s_list), ('차례', s_play), ('목소리 없음', s_novoice), ('파일 없음', s_nofile), ('망', s_neterr), ('늦음', s_late), ('막힘', s_deny), ('나가기', s_leave)]


def main():
    t0 = time.time()
    s, url = E.serve(ROOT)
    with sync_playwright() as pw:
        br = pw.webkit.launch() if WK else pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
        CUR[0] = '낱말'
        c, p = E.ctx(br); E.login(p, url)
        p.evaluate("() => { var o = Lec.setItems; Lec.setItems = function () { return o.apply(Lec, arguments).then(function (r) { window.__ws = ((r && r.items) || []).map(function (i) { return i.w; }); return r; }); }; }")
        E.opn(p, '어휘')
        LIST.update({' '.join(w.split()).lower(): 1 for w in p.evaluate('() => window.__ws || []')}); c.close()
        ok('시연 세트의 낱말을 읽음', len(LIST) > 9, len(LIST))
        for name, f in PLAN:
            if ARGS and not any(a in name for a in ARGS):
                continue
            CUR[0] = name; t = time.time()
            try:
                f(br, url)
            except Exception:
                ok('끝까지 돎', False, ' '.join(re.findall(r'class_say_e2e.py", line (\d+)', traceback.format_exc())) + ' ' + traceback.format_exc()[-300:])
            r = [x for x in RES if x[0] == name]
            print('%-8s 통과 %2d · 실패 %d · %.0f초' % (name, sum(x[2] for x in r), sum(not x[2] for x in r), time.time() - t), flush=True)
        br.close()
    s.shutdown()
    bad = sum(not x[2] for x in RES)
    print('모두 %d · 실패 %d · %.0f초' % (len(RES), bad, time.time() - t0))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
