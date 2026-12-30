# -*- coding: utf-8 -*-
# 고치기 전 네 파일을 읽어 고친 판을 씀(자리마다 꼭 한 번만 나와야 함 · LF 그대로 · 하나라도 어긋나면 아무것도 쓰지 않음)
#   python patch.py                       = web/base2 → web
#   python patch.py <base 폴더> <쓸 폴더>  = 같은 폴더여도 됨 · 이미 고친 파일은 그대로 둠
import os
import sys

try:
    sys.stdout.reconfigure(encoding='utf-8'); sys.stderr.reconfigure(encoding='utf-8')
except Exception:
    pass
if len(sys.argv) not in (1, 3):
    raise SystemExit('python patch.py [<base 폴더> <쓸 폴더>]')
if len(sys.argv) == 3:
    B, W = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
else:
    W = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B = os.path.join(W, 'base2')   # 본판의 네 파일(커밋 = web/base2/commit.txt)
OUT = []


def run(name, eds, done):
    """done = 이미 고친 파일에만 있는 글"""
    f = os.path.join(B, name)
    if not os.path.isfile(f) and len(sys.argv) == 1: f = os.path.join(B, 'site', name)
    with open(f, encoding='utf-8', newline='') as h: t = h.read()
    if '\r' in t: raise SystemExit(name + ' 에 CR 이 있음(LF 로 받은 파일이어야 함)')
    if done in t:
        OUT.append((name, t, '이미 고친 파일 · 그대로'))
        return
    for i, (a, b) in enumerate(eds, 1):
        n = t.count(a)
        if n != 1: raise SystemExit('%s %d번 자리가 %d번 나옴: %s' % (name, i, n, a[:90]))
        t = t.replace(a, b)
    OUT.append((name, t, '%d 자리' % len(eds)))


APP = [
 # 1 맨 위 설정
 ("""(function () {
  'use strict';
  var D = document, W = window, LOC = W.location,""",
  """(function () {
  'use strict';
  var STORE = { and: '', ios: '' };   /* 스토어 앱: and = 안드로이드 앱 번호 · ios = 앱스토어 숫자 번호 · 비어 있는 쪽 폰은 전과 같음 */
  var D = document, W = window, LOC = W.location,"""),
 # 2 스토어로 보내는 폰인가
 ("""  var OS = osOf();
""",
  """  var OS = osOf();
  /* APP = 스토어 앱 안(앱이 붙인 app=1 · 이 창의 기억 · 처음 연 쪽) · SHOP = 이 폰이 쓸 스토어 번호(앱 안이거나 비어 있으면 '') */
  var APP = (function () {
    var y = qs('app') === '1' || (!!STORE.and && OS === 'and' && String(D.referrer || '').indexOf('android-app://' + STORE.and) === 0);
    try { if (y) W.sessionStorage.setItem('lec-store', '1'); else y = W.sessionStorage.getItem('lec-store') === '1'; } catch (e) { /* 없음 */ }
    if (qs('app')) {   /* 복사한 주소로 다른 폰에 가지 않게 지움 */
      try { W.history.replaceState(W.history.state, '', LOC.pathname + LOC.search.replace(/([?&])app=[^&]*(&|$)/, function (m, a, b) { return b ? a : ''; }) + LOC.hash); } catch (e2) { /* 없음 */ }
    }
    return y;
  })();
  var SHOP = APP || standalone() ? '' : OS === 'ios' ? STORE.ios : OS === 'and' ? STORE.and : '';
  var LOGIN = SHOP || APP ? 'class.html' : 'class.html?i=1';   /* ?i=1 = 홈 화면에 추가하는 안내가 저절로 열림 */
"""),
 # 앱이 연 쪽이 끝내 탭으로 남아도(크롬이 없는 폰) 앱 안으로 봄
 ("""  function standalone() {
""", """  function standalone() {
    if (ST.app) return true;   /* 스토어 앱이 연 쪽(탭으로 남은 폰) */
"""),
 # 3 다른 브라우저에서도 스토어로 갈 수 있음
 ("""return OTHER_IOS.test(U) || !/Safari\\//.test(U) ? 'copy' : 'ok';""",
  """return (OTHER_IOS.test(U) && !SHOP) || !/Safari\\//.test(U) ? 'copy' : 'ok';"""),
 ("""    if (/SamsungBrowser\\//.test(U) || OTHER_AND""", """    if (SHOP) return 'ok';
    if (/SamsungBrowser\\//.test(U) || OTHER_AND"""),
 # 4 코드 없는 링크
 ("""return BASE + 'class-app.html?c=' + ST.c + (w ? '&w=' + w : ''); }""",
  """return BASE + 'class-app.html' + (ST.c ? '?c=' + ST.c + (w ? '&w=' + w : '') : ''); }"""),
 # 5 글
 ("""히즈클래스예요', '등하원 알림 · 성장일지 · ' + (ST.v ? '수업 영상' : '학원 소식') + '을<br>이 앱 하나로 받아 보세요.'); }
""",
  """히즈클래스예요', SHOP ? (ST.v ? '수업 영상 · 과제' : '성장일지 · 학원 소식') + ' · 등하원 알림을<br>이름과 번호 없이 바로 받아 보세요.' :
    '등하원 알림 · 성장일지 · ' + (ST.v ? '수업 영상' : '학원 소식') + '을<br>이 앱 하나로 받아 보세요.'); }
  function tip() {   /* 스토어에서 누를 것 */
    var i = OS === 'ios';
    return '<p class="h">누르면 ' + (i ? '앱스토어가' : '플레이 스토어가') + ' 열려요.<br><b>‘' + (i ? '받기' : '설치') + '’</b>를 누르고, 끝나면 <b>‘열기’</b>를 눌러 주세요.' +
      (i && ST.c ? '<br><b>‘붙여넣기’</b>를 누르면 바로 들어가요.' : '') + '</p>' + (i && ST.c ? HAVE.replace('nt', 'h') : '');
  }
"""),
 ("""<br>더 필요하면 선생님께 말해 주세요.</p>' :""", """<br>더 필요하면 선생님께 말해 주세요.</p>' + (SHOP && !ST.inst ? tip() : '') :"""),
 ("""          OS === 'and' && !ST.inst ? '<p class="h">누르면 설치 창이""",
  """          SHOP && !ST.inst ? tip() : OS === 'and' && !ST.inst && !((STORE.and || APP) && standalone()) ? '<p class="h">누르면 설치 창이"""),
 ("""    one: function () { return [mine(), (ST.msg || '<p class="h">' + (ST.lw ? to() + '<br>' : '') + '설치""",
  """    one: function () {
      if (SHOP && !ST.c) return [T('히즈클래스를<br>설치해 주세요', '수업 영상 · 과제 · 등하원 알림을<br>앱 하나로 받아 보세요.'), ST.inst ? open1() : tip() + go('ins', '설치하기') + lnk(LOGIN, '이름과 등원 번호로 들어가기')];
      if (SHOP) return [mine(), (ST.lw ? '<p class="h">' + to() + '</p>' : '') + tip() + go('ins', '설치하기') + FOOT];
      return [mine(), (ST.msg || '<p class="h">' + (ST.lw ? to() + '<br>' : '') + '설치"""),
 ("""go('ins', '설치하기') + FOOT]; },
    hold:""",
  """go('ins', '설치하기') + FOOT];
    },
    shop: function () {   /* 스토어로 보낸 뒤 남는 화면 · 아이폰의 여는 단추는 스토어에 다녀온 뒤에만(앱이 없으면 사파리가 오류 창을 띄움) */
      var i = OS === 'ios', far = i && !ST.back;
      return [T('설치가 끝나면<br>앱을 열어 주세요', !ST.c ? '' : (far ? '‘붙여넣기’를 누르면<br>' : '') + '이름과 번호 없이 바로 들어가요.'),
        far ? go('store', '앱스토어 열기') : go('app', '히즈클래스 열기') + ln('store', (i ? '앱스토어' : '플레이 스토어') + ' 다시 열기')];
    },
    hold:"""),
 ("""lnk('class.html?i=1', '이름과 등원 번호로 들어가기')];""", """(SHOP ? lnk('class-app.html', '앱 설치하기') : '') + lnk(LOGIN, '이름과 등원 번호로 들어가기')];"""),
 ("""encodeURIComponent(BASE + 'class.html?i=1')""", """encodeURIComponent(BASE + LOGIN)"""),
 # 6 스토어로 가기
 ("""  /* ------------------------------------------------ 갤럭시(크롬) 설치 */
""",
  """  /* ------------------------------------------------ 스토어(STORE 가 채워진 폰만) */
  function playUrl() { return 'https://play.google.com/store/apps/details?id=' + SHOP + (ST.c ? '&referrer=hc-' + ST.c + '-' + ST.w : ''); }
  function appUrl() {   /* 갤럭시 = 앱이 있으면 앱이, 없으면 플레이 스토어가 열림 */
    if (OS === 'ios') return 'hisclass://i' + (ST.c ? '?c=' + ST.c + '&w=' + ST.w : '');
    return 'intent://' + link(ST.w).replace(/^https?:\\/\\//, '') + '#Intent;scheme=https;package=' + SHOP + ';S.browser_fallback_url=' + encodeURIComponent(playUrl()) + ';end';
  }
  function put(t) {   /* 누름 안에서 바로 복사: 주소(글 · 주소 갈래) + 우리 표시(아이폰 앱은 갈래 이름만 보고 우리 것인지 앎) · 안 되면 clipboard */
    var x = D.createElement('textarea'), ok = false;
    function on(e) {
      if (!e.clipboardData) return;
      e.clipboardData.setData('text/plain', t); e.clipboardData.setData('text/x-hisclass', t); e.clipboardData.setData('text/uri-list', t); e.preventDefault();
    }
    x.value = t; x.setAttribute('readonly', ''); x.style.cssText = 'position:fixed;top:0;left:0;opacity:0';
    D.body.appendChild(x);
    D.addEventListener('copy', on, true);
    try { x.select(); x.setSelectionRange(0, t.length); ok = D.execCommand('copy'); } catch (e) { ok = false; }
    D.removeEventListener('copy', on, true);
    D.body.removeChild(x);
    if (!ok) { try { navigator.clipboard.writeText(t).then(null, function () { /* 없음 */ }); } catch (e2) { /* 없음 */ } }
  }
  function shop() {   /* 누른 그 자리에서 바로 · 남는 화면은 스토어가 덮은 뒤에 바꿈 */
    if (ST.busy) return;
    ST.busy = ST.went = true;
    if (OS === 'ios') { if (ST.c) put(link(ST.w)); } else mark();
    leave(OS === 'ios' ? 'https://apps.apple.com/kr/app/id' + SHOP : appUrl());
    setTimeout(function () { ST.busy = false; ST.msg = ''; paint('shop', true); }, 500);
  }
  if (SHOP) D.addEventListener('visibilitychange', function () {
    if (!D.hidden || !ST.went || ST.back) return;
    ST.back = true;
    if (ST.k === 'shop') paint('shop');
  });

  /* ------------------------------------------------ 갤럭시(크롬) 설치 */
"""),
 # 이미 깔린 홈 화면 앱만(플레이 앱은 스토어 길이 바로 엶)
 ("""then(function (a) { cb(!!(a && a.length)); },""",
  """then(function (a) { cb(!!(a && (SHOP ? a.length && a.every(function (x) { return x.platform === 'webapp'; }) : a.length))); },"""),
 ("""  function mark() { set(""", """  function mark() { if (ST.c) set("""),
 ("""    if (OS === 'ios') { guide(true); return; }
""", """    if (SHOP && !ST.inst) { shop(); return; }
    if (OS === 'ios') { guide(true); return; }
"""),
 ("""    if (!ST.w) paint('who');
    else if (OS === 'ios')""", """    if (SHOP && !ST.c) paint('one');
    else if (!ST.w) paint('who');
    else if (SHOP) paint('one');
    else if (OS === 'ios')"""),
 ("""    else if (a === 'ins') { ST.msg = ''; ready(); }
""", """    else if (a === 'ins') { ST.msg = ''; if (SHOP) shop(); else ready(); }
    else if (a === 'app') { if (OS === 'and') mark(); leave(appUrl()); }
    else if (a === 'store') { if (OS === 'ios') shop(); else leave(playUrl()); }
"""),
 # 7 처음
 ("""  (function () {
    var c = qs('c').toLowerCase(),""", """  (function boot() {
    var c = qs('c').toLowerCase(),"""),
 ("""    ST.c = c; ST.w = ST.lw = w === 's' || w === 'p' ? w : '';
""", """    ST.c = c; ST.w = ST.lw = w === 's' || w === 'p' ? w : '';
    if (APP && o) { LOC.replace('class.html'); return; }
    if (APP && !standalone()) {   /* 앱이 막 연 쪽 = 앱 화면이 될 때까지 3초까지 기다림 · 끝내 탭이면(크롬이 없는 폰) 그대로 앱 안으로 보고 코드와 함께 넘어감 */
      paint('load');
      (function again(n) {
        if (!n) ST.app = true;
        if (standalone()) boot(); else setTimeout(function () { again(n - 1); }, 200);
      })(15);
      return;
    }
    if (SHOP) { var v = get('lec-inv'); if (v && !(Date.now() - v.t < 14 * 86400000)) { try { W.localStorage.removeItem('lec-inv'); } catch (e) { /* 없음 */ } } }   /* 14일 지난 코드 */
"""),
 ("""    if (!c && !qs('c')) { LOC.replace('class.html'); return; }
    pics();
    if (!c) {""", """    if (!c && !qs('c') && !SHOP) { LOC.replace('class.html'); return; }
    pics();
    if (!c && qs('c')) {"""),
 ("""    if (OS === 'and') rel(""", """    if (OS === 'and' && !(APP && standalone())) rel("""),
 ("""=== 'one')) start(); });
    peek();""", """=== 'one')) start(); });
    if (!c) { start(); return; }
    peek();"""),
]

CLS = [
 # 맨 앞: 스토어 앱 번호 · 스토어 앱 안인지
 ("""  var q = String(location.search || ''), m = q.match(/[?&]c=([0-9a-f]{32})""", """  var STORE = window.__hisStore = { and: '', ios: '' };   /* class-app.html 의 STORE 와 늘 같은 값 */
  /* __hisInApp = 스토어 앱 안: 아이폰 = UA 의 HisClass/ · 안드로이드 = 앱이 붙인 app=1(아래에서 주소는 지움) 이나 처음 연 쪽 · 이 창에 기억(class-app.html 도 같은 칸) */
  var inApp = /HisClass\\//.test(String(navigator.userAgent || '')) || /[?&]app=1(?:&|$)/.test(location.search);
  try {
    if (inApp || /^android-app:\\/\\/io\\.github\\.goodmannerboy\\.hisclass(\\/|$)/.test(document.referrer)) window.sessionStorage.setItem('lec-store', '1');
    inApp = window.sessionStorage.getItem('lec-store') === '1';
  } catch (e0) { /* 없음 */ }
  window.__hisInApp = inApp;
  var q = String(location.search || ''), m = q.match(/[?&]c=([0-9a-f]{32})"""),
 ("""catch (e) { st = false; }
  try { r = """, """catch (e) { st = false; }
  st = st || inApp;
  /* 카톡 안에서 연 주소(강의 · 앱 화면)를 한 번만 밖으로 넘김 = 스토어 앱이 깔린 폰은 앱이, 없으면 사파리 · 크롬이 같은 주소로 열림 · 이 화면은 그대로 씀
     스토어 번호가 빈 폰 · 카톡 안에서 이미 로그인한 폰(밖에서는 다시 로그인해야 함) · 개인 링크(#k=) · 설치 화면으로 가는 주소(?c= · ?o= · ?i= = class-app.html 이 스스로 넘김)는 넘기지 않음 */
  (function () {
    var ua = String(navigator.userAgent || ''), to = location.href, gone = false;
    var no = /iPhone|iPad|iPod/.test(ua) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1) ? STORE.ios : /Android/i.test(ua) ? STORE.and : '';
    if (!no || !/KAKAOTALK/i.test(ua) || st || /[?&](?:demo|trial|[cio])=/.test(q) || /^#k=/.test(location.hash)) return;
    function out() {
      setTimeout(function () {
        if (gone) return;
        gone = true;
        try {
          if (JSON.parse(window.localStorage.getItem('lec-key') || '""') || window.sessionStorage.getItem('lec-out')) return;
          window.sessionStorage.setItem('lec-out', '1');
        } catch (e3) { return; }
        to = 'kakaotalk://web/openExternal?url=' + encodeURIComponent(to);
        if (typeof window.__appGo === 'function') window.__appGo(to); else location.href = to;
      }, 60);
    }
    window.addEventListener('load', out);   /* 다 읽은 뒤에 넘김(읽는 중에 넘기면 남은 화면이 덜 읽힌 채 멈춤) · 늦으면 4초 */
    setTimeout(out, 4000);
  })();
  try { r = """),
 ("""n = ['추가', '이름', '알림']""", """n = [window.__hisInApp === true ? '설치' : '추가', '이름', '알림']"""),
 ("""  /* IV1(12-28 · §8-320) 설치 링크: 이 기기에 적는 것 셋""",
  """  function inStore() { return window.__hisInApp === true; }   /* 스토어 앱 안(맨 앞에서 정함) */
  /* 스토어 앱이 있는 폰의 브라우저 = 홈 화면에 추가하는 안내 대신 설치 화면으로 */
  function shopOn() {
    var s = window.__hisStore || {}, o = pwaOs();
    return !pvAny() && !PVT && !pwaStandalone() && !inStore() && !!(o === 'ios' ? s.ios : o === 'android' ? s.and : '');
  }
  function pwaNm() { return shopOn() ? '히즈클래스 앱 설치' : '홈 화면에 앱으로 추가'; }
  /* IV1(12-28 · §8-320) 설치 링크: 이 기기에 적는 것 셋"""),
 ("""else if (!/^n(=|$)/.test(a[i])) b.push(a[i]);""", """else if (!/^(?:n|app)(=|$)/.test(a[i])) b.push(a[i]);"""),
 ("""test(w) && pwaStandalone() && !ivUsed(c)""", """test(w) && (pwaStandalone() || inStore()) && !ivUsed(c)"""),
 ("""pwa.auto = on && !pwaStandalone();""", """pwa.auto = on && !pwaStandalone() && !inStore();"""),
 ("""  function pwaOpen(btn, kind) {
    if (pwa.el) return;
""", """  function pwaOpen(btn, kind) {
    if (pwa.el) return;
    if (!kind && shopOn()) { location.href = 'class-app.html'; return; }
"""),
 ("""if (window.__lecPvIn || window.__lecPvTry) return false;""", """if (window.__lecPvIn || window.__lecPvTry || TR) return false;"""),
 ("""if (!window.__lecPvIn && !window.__lecPvTry && navigator.serviceWorker""", """if (!window.__lecPvIn && !window.__lecPvTry && !TR && navigator.serviceWorker"""),
 ("""if (pvAny() || !pwaStandalone() || pwaOs() === ''""", """if (pvAny() || !(pwaStandalone() || inStore()) || pwaOs() === ''"""),
 ("""return !pvAny() && pwaStandalone() && pwaOs() !== '' && (IVALL""", """return !pvAny() && (pwaStandalone() || inStore()) && pwaOs() !== '' && (IVALL"""),
 ("""touch: +nv.maxTouchPoints || 0, standalone: sa, off: spkOffGet() };""",
  """touch: +nv.maxTouchPoints || 0, standalone: sa && !/HisClass\\//.test(String(nv.userAgent || '')), off: spkOffGet() };   /* 우리 아이폰 앱은 말하기 확인이 됨(안 되는 것은 홈 화면 앱) */"""),
 ("""if (PW.done || pwaStandalone()) return '';""", """if (PW.done || pwaStandalone() || inStore()) return '';"""),
 ("""icon('phone', 18) + '<span>홈 화면에 앱으로 추가</span></button>';""", """icon('phone', 18) + '<span>' + pwaNm() + '</span></button>';"""),
 ("""icon('phone', 22) + '<span class="ct">홈 화면에 앱으로 추가</span>' + ch""", """icon('phone', 22) + '<span class="ct">' + pwaNm() + '</span>' + ch"""),
 ("""if (pwaStandalone() || PW.done) return false;""", """if (pwaStandalone() || PW.done || inStore()) return false;"""),
 ("""<span class="ct">기록 안내</span>' + ch + '</a></div>'""", """<span class="ct">기록 안내</span>' + ch + '</a>' +
        '<a class="cell" href="class-privacy.html"' + (pvAny() ? ' target="_blank" rel="noopener"' : '') + '>' + AL_LOCK + '<span class="ct">개인정보 안내</span>' + ch + '</a></div>'"""),
 ("""    denyI: '앱을 껐다""", """    denyI: inStore() ? '설정에서 히즈클래스를 찾아 마이크를 켜 주세요' : '앱을 껐다"""),
 # 기록 안내의 글(listing 의 표 그대로 · STORE 와 상관없이 보임)
 ("""  /* 기록 안내 네 줄(한 곳 · 동의 판과 링크로 들어온 첫 화면이 같이 씀) */
  function recHTML() {
""",
  """  /* 기록 안내(한 곳 · 동의 판과 링크로 들어온 첫 화면이 같이 씀) · why = 링크로 들어온 첫 화면(같은 말이 위에 있어 «왜 남기나» 줄을 뺌) */
  function recHTML(why) {
"""),
 ("""ci('기록하는 것', '영상을 언제·어디까지 봤는지(재생 위치·본 칸·본 시간·배속), 어휘·구문·문법 연습과 시험 기록, 구문 녹음, 듣기에서 고른 답과 들은 곳, OMR 채점에서 고른 답과 걸린 시간과 쓴 근거, 연 수업 자료, 남긴 질문과 받은 답, 과제를 시작·완료로 누른 시간, 들어온 기기 종류') +""",
  """ci('기록하는 것', '영상을 언제·어디까지 봤는지(재생 위치·본 칸·본 시간·배속), 담아 둔 장면, 어휘·구문·문법 연습과 시험의 답·결과·걸린 시간, 말하기 녹음과 선생님의 확인 표시, 듣기에서 고른 답과 들은 곳, OMR 채점에서 고른 답과 걸린 시간, 다시 풀며 누른 것과 쓴 근거, 연 수업 자료, 남긴 질문과 받은 답, 히즈톡에서 주고받은 글과 쓴 사람(학생 또는 보호자), 하루 한마디, 과제를 시작·완료로 누른 시간. 기록에는 날짜와 시각도 함께 남아요') +
      (why ? '' : ci('왜 남기나', '보던 곳부터 이어 보고, 선생님이 학습을 살피고 도와 드리려고요')) +"""),
 ("""ci('보는 사람', '원장 선생님과 담당 선생님') +""",
  """ci('보는 사람', '원장 선생님과 담당 선생님. 말하기 녹음은 원장 선생님만 들어요') +"""),
 ("""ci('보관', '강의를 지우면 그 강의 기록도 함께 지우고, 학원을 그만두면 30일 안에 지워요') +""",
  """ci('보관', '강의를 지우면 그 강의 기록도 함께 지우고, 학원을 그만두면 원장 선생님이 30일 안에 지워요. 말하기 녹음은 내고 30일이 지나면 들을 수 없고, 그 뒤 파일도 지워요') +"""),
 ("""ci('지우기', '지워 달라고 하면 30일 안에 지워요') +""",
  """ci('지우기', '지워 달라고 하면 바로 지우고, 10일 안에 결과를 알려 드려요') +
      ci('동의', '동의하지 않을 수 있어요. 그러면 히즈클래스를 쓸 수 없어요') +
      ci('앱에 꼭 필요한 것', '동의와 상관없이 다뤄요. 학생 이름과 등원 번호, 학교와 반, 들어온 때와 기기 종류, 학생 폰인지 학부모님 폰인지, 동의한 때, 로그인을 틀린 때와 그때 넣은 이름, 알림을 보낼 폰 정보와 보낸 기록, 읽은 공지, 학원이 적은 성장일지(출결·등하원 시각·과제·성적·선생님이 쓴 글)') +"""),
 ("""선생님이 학습을 살펴요.</p>' + recHTML() :""",
  """선생님이 학습을 살펴요.</p>' + recHTML(true) :"""),
 # 아이폰: 홈 화면 앱과 스토어 앱이 함께 있으면 같은 알림이 두 번 옴 → 홈 화면 앱에 «바꿔 주세요» 카드(알림 카드와 같은 꼴 · 보이는 동안은 알림 카드 자리를 대신함)
 ("""  /* JN1(12-08 · §8-JN1) 알림 넓히기: 서버가 news""", """  /* 아이폰 · 아이패드의 홈 화면 앱: 앱스토어 앱이 나온 뒤에만(STORE.ios) · 둘 다 두면 같은 알림이 두 번 옴 · 닫으면 7일 쉼(lec-swap-x = 닫은 때) */
  var SWX = 'lec-swap-x', SWT = 0;
  function swCardHTML() {
    var n = (window.__hisStore || {}).ios, t = Math.max(SWT, +L.lsGet(SWX, 0) || 0), d = Date.now() - t;
    if (!n || pvAny() || PVT || TR || pwaOs() !== 'ios' || !pwaStandalone() || inStore() || (d >= 0 && d < 7 * 86400000)) return '';
    return '<section class="card alc" id="swCard" aria-labelledby="swT"><div class="alh">' + icon('phone', 20) + '<h2 id="swT">앱스토어 앱으로 바꿔 주세요</h2></div>' +
      '<p class="als">말하기 확인까지 할 수 있어요.<br>받은 뒤 이 아이콘은 지워 주세요.</p>' +
      '<div class="alb"><a class="btn-fill" href="https://apps.apple.com/kr/app/id' + esc(n) + '">앱 받기</a><button class="btn-line" type="button" data-act="swx" style="flex:none;align-self:stretch;width:auto;min-height:44px;padding:0 20px;border-radius:999px">닫기</button></div></section>';
  }
  /* JN1(12-08 · §8-JN1) 알림 넓히기: 서버가 news"""),
 ("""    h += alCardHTML(); /* N1""", """    h += swCardHTML() || alCardHTML(); /* N1"""),
 # 휴대폰의 새 첫 화면(§8-348 nfList)은 알림 카드를 스스로 부름 → 같은 자리에도
 ("""nfVid(arr, o.rec, v, o.today) + alCardHTML() + nfSet(""", """nfVid(arr, o.rec, v, o.today) + (swCardHTML() || alCardHTML()) + nfSet("""),
 ("""    else if (act === 'alon') {""", """    else if (act === 'swx') { SWT = Date.now(); L.lsSet(SWX, SWT); var sw = $('swCard'); if (sw) sw.outerHTML = alCardHTML(); }
    else if (act === 'alon') {"""),
 # 체험 로그인(이름 «체험학생» · 번호 «0000»)
 ("""  function next() {
    if (!list.length) {
""", """  /* 체험 로그인(이름 «체험학생» · 번호 «0000» → ?demo=1&trial=1&hk=1&lis=1&jn=1&nt=2&omr=1&vo=1 = 과제 · 듣기 · 일지 · 소식 · OMR 채점 · 히즈톡 자료까지): 연습 서버에 이바다로 이미 들어간 채 시작 · 저장 곳은 이 창 메모리(이 폰에 남은 것을 읽지도 쓰지도 않음 · 새로 고치면 처음 자료) */
  var trial = demo && !pv && /[?&]trial=1(?:&|$)/.test(Q);
  if (trial && !seeMem()) { location.replace('class.html'); return; }
  function trialIn() {
    var r;
    try {
      r = window.LecMock.rpc('lec_login', { p_name: '이바다', p_pin: '2345', p_dev: '체험' });
      window.LecMock.rpc('lec_consent', { p_key: r.key, p_choice: 'agree', p_ver: window.Lec.CONSENT_VER });
      window.localStorage.setItem(window.Lec.LS.key, JSON.stringify(r.key));
    } catch (eT) { r = null; }
    window.__hcTrial = !!(r && r.key);
    return window.__hcTrial;
  }
  function next() {
    if (!list.length) {
      if (trial && !trialIn()) { location.replace('class.html'); return; }
"""),
 ("""  function pvHide() {""", """  var TR = window.__hcTrial === true;   /* 체험 로그인으로 들어온 화면 */
  function pvHide() {"""),
 ("""  function showLogin(err) {
""", """  function showLogin(err) {
    if (TR) { location.replace('class.html'); return; }   /* 체험에서 나가기 = 보통 로그인 화면으로 */
"""),
 ("""    if (!name || pin.length !== 4) { setHTML('lgErr', esc(M.input)); return; }
""", """    if (!name || pin.length !== 4) { setHTML('lgErr', esc(M.input)); return; }
    if (pin === '0000' && name.replace(/\\s+/g, '') === '체험학생' && !L.DEMO && !pvAny() && !PVT) { b.disabled = true; location.replace('class.html?demo=1&trial=1&hk=1&lis=1&jn=1&nt=2&omr=1&vo=1'); return; }   /* 체험 로그인 = 서버를 부르지 않음 */
"""),
 ("""    if (!pvAny() && ka.length < KIDS_MAX) kadd""", """    if (!pvAny() && !TR && ka.length < KIDS_MAX) kadd"""),
]

# 말하기 무대: 아이폰 앱이면 마이크를 켜는 길이 다름
REC = [
 ("""denyI: ['앱을""", """denyI: /HisClass\\//.test(String(w.navigator.userAgent || '')) ? ['설정에서 히즈클래스를 찾아 마이크를 켜 주세요'] : ['앱을"""),
]
# 선생님 화면: 반 공지 · 세트 공지 · TV 화면 · 카톡 그림 · 종이 카드의 설치 안내(번호가 비면 전과 같음 · 한쪽만 채우면 그 폰 칸만)
ADM = [
 ("""  var STU_URL = 'https://goodmannerboy.github.io/hisbooks/class.html';
""", """  var STU_URL = 'https://goodmannerboy.github.io/hisbooks/class.html';
  var STORE = { and: '', ios: '' };   /* class.html · class-app.html 의 STORE 와 늘 같은 값 · 학생과 학부모님께 보내는 설치 안내에만 씀 */
  var SHOP2 = !!(STORE.and && STORE.ios);   /* 두 폰 모두 스토어로 설치 */
  var LINKTIP = SHOP2 ? '\\n히즈클래스 앱을 설치했다면 앱에서 여세요.' : '\\n홈 화면에 히즈클래스를 추가했다면 이 링크 말고 아이콘으로 여세요.';
"""),
 ("""(lid ? '#v=' + lid : '') + '\\n홈 화면에 히즈클래스를 추가했다면 이 링크 말고 아이콘으로 여세요.';""", """(lid ? '#v=' + lid : '') + LINKTIP;"""),
 ("""    return a.join('\\n') + '\\n히즈클래스 주소 ' + STU_URL + '\\n홈 화면에 히즈클래스를 추가했다면 이 링크 말고 아이콘으로 여세요.';""", """    return a.join('\\n') + '\\n히즈클래스 주소 ' + STU_URL + LINKTIP;"""),
 ("""'<span>히즈클래스 · 홈 화면에 앱으로 추가</span>""", """'<span>' + (SHOP2 ? '히즈클래스 앱 설치' : '히즈클래스 · 홈 화면에 앱으로 추가') + '</span>"""),
 ("""  /* 학부모 카톡 그림(QR 없음)""", """  /* 카톡 그림의 스토어 차례(st = 스토어 이름 · b = 스토어의 단추) · 단추 이름은 class.html 과 class-app.html 에 나오는 그대로 */
  function insShop(st, b) { return [[{ k: '히즈클래스 앱 설치' }], [{ k: '설치하기' }], [st, { k: b }, '→', { k: '열기' }], ['자녀 이름과 등원 번호']]; }
  /* 학부모 카톡 그림(QR 없음)"""),
 ("""      { t: '아이폰', s: [[{ k: '사파리로""", """      { t: '아이폰', s: STORE.ios ? insShop('앱스토어', '받기') : [[{ k: '사파리로"""),
 ("""      { t: '갤럭시', s: [[{ k: '다른""", """      { t: '갤럭시', s: STORE.and ? insShop('플레이 스토어', '설치') : [[{ k: '다른"""),
 ("""c.fillText('히즈클래스를 홈 화면에', P, P + 17);""", """c.fillText(SHOP2 ? '히즈클래스 앱 설치' : '히즈클래스를 홈 화면에', P, P + 17);"""),
 ("""c.fillText('부모님 폰 · 자녀 폰 모두, 자녀 이름과 등원 번호로 · 반 카톡 링크를 누른 뒤',""", """c.fillText(SHOP2 ? '부모님 폰 · 자녀 폰 모두 · 반 카톡 링크를 누른 뒤' : '부모님 폰 · 자녀 폰 모두, 자녀 이름과 등원 번호로 · 반 카톡 링크를 누른 뒤',"""),
 ("""c.fillText('설치하기가 안 보이면 폰 화면 안내대로 하면 돼요.',""", """c.fillText(SHOP2 ? '스토어에 ‘열기’가 먼저 보이면 ‘열기’를 누르세요.' : '설치하기가 안 보이면 폰 화면 안내대로 하면 돼요.',"""),
 ("""c.fillText('앱으로 처음 열면 이름과 번호를 한 번 더 넣어요.',""", """c.fillText(SHOP2 ? '들어간 뒤 ‘알림 받기’까지 눌러 주세요.' : '앱으로 처음 열면 이름과 번호를 한 번 더 넣어요.',"""),
 ("""a.download = '히즈클래스_홈화면_안내.png';""", """a.download = SHOP2 ? '히즈클래스_설치_안내.png' : '히즈클래스_홈화면_안내.png';"""),
 ("""'<div class="iph">히즈클래스 · 홈 화면에 앱으로</div>' +""", """'<div class="iph">' + (SHOP2 ? '히즈클래스 앱 설치' : '히즈클래스 · 홈 화면에 앱으로') + '</div>' +"""),
 ("""'<div class="ipl">아이폰: ≡ 또는 ⋯ → 공유 → 더 보기 → 홈 화면에 추가 → 추가</div>' +""", """'<div class="ipl">아이폰: ' + (STORE.ios ? '설치하기 → 받기 → 열기 → 이름과 등원 번호' : '≡ 또는 ⋯ → 공유 → 더 보기 → 홈 화면에 추가 → 추가') + '</div>' +"""),
 ("""'<div class="ipl">갤럭시: 설치하기 → 설치 · 없으면 화면 안내대로</div>';""", """'<div class="ipl">갤럭시: ' + (STORE.and ? '설치하기 → 설치 → 열기 → 이름과 등원 번호' : '설치하기 → 설치 · 없으면 화면 안내대로') + '</div>';"""),
]
run('class-app.html', APP, 'var STORE = {')
run('class.html', CLS, 'window.__hisInApp = ')
run('class-rec.js', REC, 'HisClass')
run('class-admin.html', ADM, 'var STORE = {')
for name, t, say in OUT:
    with open(os.path.join(W, name), 'w', encoding='utf-8', newline='') as h: h.write(t)
    print(name, say)
