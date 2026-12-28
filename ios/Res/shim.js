/* 히즈클래스 아이폰 앱 다리(문서 시작 · 맨 위 틀 · 우리 주소만)
   웹이 부르는 이름(Notification · PushManager · navigator.serviceWorker · navigator.standalone · navigator.wakeLock)을 앱이 대신 답함.
   앱이 바로 앞에서 window.__hcInit = {perm, keep, env, ver} 를 넣어 줌. 없으면 아무것도 하지 않음. */
(function () {
  'use strict';
  var w = window, n = navigator, d = document, I = w.__hcInit;
  if (!I || w.top !== w || w.__hcOpen) return;

  var KEYS = ['lec-key', 'lec-kids', 'lec-inv-x'];
  var OUT = 'hc-out';   /* 나가기로 열쇠를 지웠다는 표시(저장이 통째로 지워진 것과 가름) */
  var UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/;
  var TOK = /^(?:[0-9a-f]{2}){16,200}$/;

  function noop() { /* 없음 */ }
  function def(o, k, v) { try { Object.defineProperty(o, k, { configurable: true, enumerable: true, writable: true, value: v }); } catch (e) { /* 없음 */ } }
  function get(o, k, f) { try { Object.defineProperty(o, k, { configurable: true, enumerable: true, get: f }); } catch (e) { /* 없음 */ } }
  function err(name, msg) { try { return new DOMException(msg, name); } catch (e) { var x = new Error(msg); x.name = name; return x; } }
  /* 앱에 말하기: 늘 약속을 돌려줌 */
  function tell(f, o) {
    var m = o || {};
    m.f = f;
    try { return Promise.resolve(w.webkit.messageHandlers.hc.postMessage(m)); } catch (e) { return Promise.reject(e); }
  }
  /* 한 듣는 이의 오류가 다른 이를 막지 않게 */
  function call(f, self, a) { try { f.call(self, a); } catch (e) { setTimeout(function () { throw e; }, 0); } }

  get(n, 'standalone', function () { return true; });

  /* ---------------------------------------------------------------- 알림 허락 */
  function pm3(p) { return p === 'granted' || p === 'denied' ? p : 'default'; }
  var perm = pm3(I.perm), asking = 0;
  function Note() { throw new TypeError('Illegal constructor'); }   /* 아이폰 사파리와 같음(알림은 등록의 showNotification 으로만) */
  get(Note, 'permission', function () { return perm; });
  Note.requestPermission = function (cb) {
    asking += 1;
    return tell('ask').then(function (p) { perm = pm3(p); }, noop).then(function () {
      asking -= 1;
      if (typeof cb === 'function') call(cb, undefined, perm);
      return perm;
    });
  };
  def(w, 'Notification', Note);

  /* ---------------------------------------------------------------- 구독 */
  function host(env) { return env === 'dev' ? 'api.sandbox.push.apple.com' : 'api.push.apple.com'; }
  function mkSub(r) {
    var t = String((r && r.tok) || '').toLowerCase(), ep;
    if (!TOK.test(t)) return null;
    ep = 'https://' + host(r.env || I.env) + '/3/device/' + t;
    return {
      endpoint: ep,
      expirationTime: null,
      options: { userVisibleOnly: true, applicationServerKey: null },
      /* 자리만 채움(서버는 길이만 봄 · 애플 주소에는 쓰지 않음): 65바이트 = 87자 · 16바이트 = 22자 */
      getKey: function (k) {
        var b;
        if (k === 'p256dh') { b = new Uint8Array(65); b[0] = 4; return b.buffer; }
        return k === 'auth' ? new Uint8Array(16).buffer : null;
      },
      unsubscribe: function () { return tell('unsub').then(function () { return true; }); },
      toJSON: function () { return { endpoint: ep, expirationTime: null, keys: {} }; }
    };
  }
  function PushManager() { throw new TypeError('Illegal constructor'); }
  var push = Object.create(PushManager.prototype);
  push.getSubscription = function () { return tell('cur').then(mkSub, function () { return null; }); };
  push.subscribe = function () {
    if (perm !== 'granted') return Promise.reject(err('NotAllowedError', 'permission'));
    return tell('sub').then(mkSub).then(function (s) { if (!s) throw err('AbortError', 'token'); return s; });
  };
  push.permissionState = function () { return Promise.resolve(perm === 'default' ? 'prompt' : perm); };
  def(w, 'PushManager', PushManager);

  /* ---------------------------------------------------------------- 알림 일꾼 자리 */
  function ids(v) {
    var o = [], i;
    if (Object.prototype.toString.call(v) !== '[object Array]') return o;
    for (i = 0; i < v.length && o.length < 10; i += 1) { if (typeof v[i] === 'string' && UUID.test(v[i])) o.push(v[i]); }
    return o;
  }
  var lis = [], onmsg = null;
  var worker = { state: 'activated', scriptURL: '', onstatechange: null, postMessage: noop, addEventListener: noop, removeEventListener: noop };
  var reg = {
    scope: '', active: worker, installing: null, waiting: null, pushManager: push, onupdatefound: null,
    showNotification: function (t, o) {
      o = o || {};
      if (perm !== 'granted') return Promise.reject(new TypeError('permission'));
      return tell('note', { t: String(t == null ? '' : t), b: String(o.body == null ? '' : o.body), ids: ids(o.data && o.data.ids) }).then(noop);
    },
    getNotifications: function () { return Promise.resolve([]); },
    update: function () { return Promise.resolve(reg); },
    unregister: function () { return Promise.resolve(true); },
    addEventListener: noop, removeEventListener: noop
  };
  var sw = {
    controller: null,
    ready: Promise.resolve(reg),
    register: function (u, o) {
      try {
        worker.scriptURL = new URL(String(u), d.baseURI).href;
        reg.scope = new URL(String((o && o.scope) || './'), d.baseURI).href;
      } catch (e) { /* 없음 */ }
      return Promise.resolve(reg);
    },
    getRegistration: function () { return Promise.resolve(reg); },
    getRegistrations: function () { return Promise.resolve([reg]); },
    startMessages: noop,
    addEventListener: function (t, f) { if (t === 'message' && f && lis.indexOf(f) < 0) lis.push(f); },
    removeEventListener: function (t, f) { var i = t === 'message' ? lis.indexOf(f) : -1; if (i >= 0) lis.splice(i, 1); }
  };
  try { Object.defineProperty(sw, 'onmessage', { configurable: true, enumerable: true, get: function () { return onmsg; }, set: function (f) { onmsg = typeof f === 'function' ? f : null; } }); } catch (e0) { /* 없음 */ }
  get(n, 'serviceWorker', function () { return sw; });

  /* 앱이 부름: 알림을 누름 → 돌려줌 true = 웹이 받음 · false = 들을 화면이 아님(앱이 주소로 엶) */
  def(w, '__hcOpen', function (v) {
    var e = { type: 'message', data: { type: 'lec-open', ids: ids(v) }, origin: w.location.origin, lastEventId: '', source: null, ports: [] }, a = lis.slice(), i;
    if (onmsg) a.push(onmsg);
    for (i = 0; i < a.length; i += 1) { if (typeof a[i] === 'function') call(a[i], sw, e); else if (a[i] && typeof a[i].handleEvent === 'function') call(a[i].handleEvent, a[i], e); }
    return a.length > 0;
  });
  /* 앱이 부름: 앞으로 왔을 때의 허락 상태(설정에서 바꿨을 수 있음) · 달라졌거나 again(토큰이 바뀜)이면 «돌아옴»을 한 번 알림
     웹의 pageshow(persisted) 듣기 = 돌아왔을 때 하는 일만 함. 허락 창의 답은 웹이 따로 받으므로 묻는 중에는 값만 바꿈 */
  def(w, '__hcPerm', function (p, again) {
    var was = perm, e;
    perm = pm3(p);
    if ((perm === was && !again) || asking || d.visibilityState !== 'visible') return perm;
    try { e = new PageTransitionEvent('pageshow', { persisted: true }); } catch (x) { e = new Event('pageshow'); get(e, 'persisted', function () { return true; }); }
    w.dispatchEvent(e);
    return perm;
  });

  /* ---------------------------------------------------------------- 화면 켜 둠(없는 폰만) */
  if (!n.wakeLock) {
    (function () {
      var held = [];
      function drop(s) {
        var i = held.indexOf(s), a, j, e;
        if (i < 0) return;
        held.splice(i, 1);
        s.released = true;
        if (!held.length) tell('awake', { on: false }).then(noop, noop);
        e = { type: 'release', target: s };
        a = s._l.slice();
        if (typeof s.onrelease === 'function') a.push(s.onrelease);
        for (j = 0; j < a.length; j += 1) call(a[j], s, e);
      }
      def(n, 'wakeLock', {
        request: function () {
          var s;
          if (d.visibilityState !== 'visible') return Promise.reject(err('NotAllowedError', 'hidden'));
          s = {
            type: 'screen', released: false, onrelease: null,
            release: function () { drop(s); return Promise.resolve(); },
            addEventListener: function (t, f) { if (t === 'release' && typeof f === 'function') s._l.push(f); },
            removeEventListener: function (t, f) { var i = s._l.indexOf(f); if (t === 'release' && i >= 0) s._l.splice(i, 1); }
          };
          Object.defineProperty(s, '_l', { value: [] });
          held.push(s);
          return (held.length === 1 ? tell('awake', { on: true }) : Promise.resolve(true)).then(function () { return s; }, function (e) { drop(s); throw e; });
        }
      });
      d.addEventListener('visibilitychange', function () { if (d.visibilityState === 'hidden') held.slice().forEach(drop); });
    })();
  }

  /* ---------------------------------------------------------------- 로그인 지킴이 */
  (function () {
    var ls, P, si, ri, cl, last = '', due = false, had = false, K = I.keep && typeof I.keep === 'object' ? I.keep : {};
    try { ls = w.localStorage; P = w.Storage.prototype; si = P.setItem; ri = P.removeItem; cl = P.clear; } catch (e) { return; }
    if (!ls) return;
    function rd(k) { try { return ls.getItem(k); } catch (e) { return null; } }
    function wr(k, v) { try { si.call(ls, k, v); } catch (e) { /* 없음 */ } }
    function rm(k) { try { ri.call(ls, k); } catch (e) { /* 없음 */ } }
    function live(v) { try { v = JSON.parse(v); return typeof v === 'string' && v !== ''; } catch (e) { return false; } }
    function now() { var o = {}; KEYS.forEach(function (k) { var v = rd(k); o[k] = typeof v === 'string' ? v : null; }); return o; }
    function same(o) { return JSON.stringify(KEYS.map(function (k) { return typeof o[k] === 'string' ? o[k] : null; })); }
    function send() {
      var o = now(), s = same(o);
      due = false;
      if (s === last) return;
      if (!live(o['lec-key']) && rd(OUT) === null && had) return;   /* 나가기가 아닌데 열쇠가 안 읽힘(저장이 잠깐 막힘) = 앱 것을 지우지 않음 */
      had = live(o['lec-key']);
      last = s;
      tell('keep', { v: o }).then(noop, function () { if (last === s) last = ''; });
    }
    /* 한 번에 여러 칸을 바꿔도(나가기 · 자녀 바꾸기) 끝난 뒤 한 번만 알림 */
    function soon() { if (!due) { due = true; Promise.resolve().then(send); } }
    function hit(self, k) { return self === ls && KEYS.indexOf(String(k)) >= 0; }

    last = same(K);
    if (!live(rd('lec-key')) && live(K['lec-key']) && rd(OUT) === null) {   /* 저장이 지워짐 = 되돌림 */
      KEYS.forEach(function (k) { if (typeof K[k] === 'string' && (k === 'lec-key' || rd(k) === null)) wr(k, K[k]); });
    }
    if (live(rd('lec-key'))) rm(OUT);
    had = live(K['lec-key']) || live(rd('lec-key'));

    P.setItem = function (k, v) {
      var r = si.apply(this, arguments);
      if (hit(this, k)) { if (String(k) === 'lec-key' && live(String(v))) rm(OUT); soon(); }
      return r;
    };
    P.removeItem = function (k) {
      var had = hit(this, k) && String(k) === 'lec-key' && rd('lec-key') !== null, r = ri.apply(this, arguments);
      if (had) wr(OUT, '1');
      if (hit(this, k)) soon();
      return r;
    };
    P.clear = function () {
      var had = this === ls && rd('lec-key') !== null, r = cl.apply(this, arguments);
      if (had) wr(OUT, '1');
      if (this === ls) soon();
      return r;
    };
    soon();
    d.addEventListener('visibilitychange', function () { if (d.visibilityState === 'hidden') send(); });
    w.addEventListener('pagehide', send);
    try { delete I.keep; } catch (e) { /* 없음 */ }
  })();

  /* ---------------------------------------------------------------- 첫 그림이 나왔음(앱의 시작 화면을 걷음) */
  (function () {
    var fin = false, t0 = Date.now();
    function up() { if (!fin) { fin = true; tell('up').then(noop, noop); } }
    function look() {
      var a = d.getElementById('app') || d.getElementById('ap');
      if (fin) return;
      if ((a ? a.firstChild : d.readyState !== 'loading' && d.body) || Date.now() - t0 > 20000) {
        w.requestAnimationFrame(function () { w.requestAnimationFrame(up); });
        setTimeout(up, 4000);
      } else setTimeout(look, 40);
    }
    look();
  })();
})();
