/* 히즈클래스 · 선생님 «말하기 녹음 듣기» 서랍(RX1 · ES5 · class-admin.html 이 처음 열 때만 부름)
   한 학생이 낸 문장을 저절로 이어 듣고, 틀린 문장에서만 숫자(까닭)를 누르고, Enter 한 번 = «나머지 좋아요 · 다음 학생».
   나눔: ① 셈(화면 없음 · 시험이 바로 부름) ② 받아 두기 ③ 소리 ④ 서랍(그리기 · 누름 · 저장 줄)
   window.LecRecT = { 셈 함수들, create(o) } · 색은 관리 앱 토큰만 · 기계가 판정하지 않음(«짧음» 표시만)
   create(o): o = { host 서랍 칸, L, rpc, recUrl(path) → 주소, set {id, title}, cls 반 이름, roster [{sid, name}], toast(글, 나쁨), close() } */
(function (w) {
  'use strict';
  var KINDS = ['ih', 'sh', 'en', 'vo'], RATES = [1, 1.25, 1.5, 2];
  var GAP = 1200;        /* 이보다 긴 빈틈은 건너뜀(ms) */
  var PRE = 160, POST = 260;   /* 말 앞뒤에 남기는 여유(ms) · 첫소리 · 끝소리가 잘리지 않게 */
  var REST = 600;        /* 문장과 문장 사이(ms) = 방금 들은 문장에 숫자를 누를 틈 */
  var HOLD = 700;        /* 마지막 Enter 뒤 이만큼 쉬어야 다음 Enter 를 받음(ms) = 잇달아 눌러 안 들은 학생이 넘어가지 않게 */
  var LATE = 600;        /* 저절로 넘어간 뒤 이 안에 누른 숫자는 방금 들은 문장 몫(ms) */
  var LOT = 200;         /* 한 번에 보내는 확인 줄 수(서버 한도) */
  var AHEAD = 2;         /* 미리 받는 녹음 수 */
  var FEW = 3;           /* 골라 듣기 = 학생마다 이만큼 */
  var WAIT = 12000;      /* 녹음 하나를 기다리는 시간(ms) */
  var KEEP = 300;        /* 들고 있는 녹음 수 */

  function str(v) { return v == null ? '' : String(v); }
  function isArr(a) { return Object.prototype.toString.call(a) === '[object Array]'; }
  function has(o, k) { return Object.prototype.hasOwnProperty.call(o, k); }
  function esc(s) { return str(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function now() { return new Date().getTime(); }

  /* ================================================================ ① 셈 */

  /* 말한 구간 → 틀 구간 [[시작, 끝], …](ms) · 1.2초 넘는 빈틈에서 나눔 · 구간을 모르면 null(처음부터 끝까지) */
  function plan(seg, ms) {
    var a = [], out = [], i, s, e, x;
    ms = +ms || 0;
    for (i = 0; isArr(seg) && i < seg.length; i += 1) {
      s = isArr(seg[i]) ? +seg[i][0] : NaN; e = isArr(seg[i]) ? +seg[i][1] : NaN;
      if (isFinite(s) && isFinite(e) && s >= 0 && e > s && (!ms || s < ms)) a.push([s, e]);
    }
    if (!a.length) return null;
    a.sort(function (p, q) { return p[0] - q[0]; });
    for (i = 0; i < a.length; i += 1) {
      x = out[out.length - 1];
      if (x && a[i][0] - x[1] <= GAP) x[1] = Math.max(x[1], a[i][1]);
      else out.push([a[i][0], a[i][1]]);
    }
    for (i = 0; i < out.length; i += 1) {
      out[i][0] = Math.max(0, out[i][0] - PRE);
      out[i][1] = ms ? Math.min(ms, out[i][1] + POST) : out[i][1] + POST;
    }
    return out;
  }
  /* 지금 자리 t(ms)에서 어디를 틀까: {t: 틀 자리, end: 다 들음} */
  function planAt(pl, t) {
    var i;
    if (!pl) return { t: t, end: false };
    for (i = 0; i < pl.length; i += 1) { if (t < pl[i][1]) return { t: Math.max(t, pl[i][0]), end: false }; }
    return { t: t, end: true };
  }
  function planLen(pl, ms) {
    var n = 0, i;
    if (!pl) return +ms || 0;
    for (i = 0; i < pl.length; i += 1) n += pl[i][1] - pl[i][0];
    return n;
  }
  /* 말한 시간(ms) = 구간 합 · 모르면 녹음 길이 */
  function spoke(r) {
    var n = 0, i, a = r && isArr(r.seg) ? r.seg : [];
    for (i = 0; i < a.length; i += 1) { if (isArr(a[i]) && +a[i][1] > +a[i][0]) n += a[i][1] - a[i][0]; }
    return n || +(r && r.ms) || 0;
  }
  /* 짧음 = 말한 시간이 예상(class-put.js rxEst · 학생 화면과 같은 셈)의 1/3 미만 */
  function isShort(kind, it, r) { var e = w.Lec && w.Lec.rxEst ? w.Lec.rxEst(kind, it) : 0, s = spoke(r); return e > 0 && s > 0 && s < e / 3; }
  /* 말을 시작하기까지(ms) · 모르면 null */
  function lead(r) { var a = r && r.seg; return isArr(a) && isArr(a[0]) && +a[0][0] >= 0 ? +a[0][0] : null; }

  /* 서버 답 → 학생들: 새 녹음이 있는 학생 먼저 → 다시를 받은 학생 → 다 확인한 학생(같으면 이름 차례) · 문장은 종류 차례 · 번호 차례
     줄 l = {r 서버 줄, kind, k, it 문항, no, live 틀 수 있음, mk · mw · mb 저장된 표시, fl · why · b 지금 표시, bad 못 받음, hd 들음, sh 짧음, was 지난번 다시, pl 틀 구간} */
  function build(d, names) {
    var it = {}, out = [], i, j, x, r, l, a;
    names = names || {};
    for (i = 0; d && isArr(d.items) && i < d.items.length; i += 1) { x = d.items[i]; if (x && x.k != null) it['#' + x.k] = { x: x, i: i }; }
    for (i = 0; d && isArr(d.rows) && i < d.rows.length; i += 1) {
      x = d.rows[i];
      a = [];
      for (j = 0; x && isArr(x.r) && j < x.r.length; j += 1) {
        r = x.r[j];
        if (!r || !r.id || KINDS.indexOf(r.t) < 0 || !has(it, '#' + r.k)) continue;
        l = { r: r, kind: r.t, k: str(r.k), it: it['#' + r.k].x, ord: it['#' + r.k].i, live: !!r.path, mk: str(r.mark), mw: +r.why || 0, mb: isArr(r.bad) ? r.bad.slice() : [],
          fl: false, why: 0, b: [], bad: false, nh: false, hd: false, was: r.was === 'again' };
        l.fl = l.mk === 'again';
        if (l.fl) { l.why = l.mw; l.b = l.mb.slice(); }
        l.no = +l.it.no || l.ord + 1;
        l.pl = plan(r.seg, r.ms);
        l.sh = isShort(l.kind, l.it, r);
        a.push(l);
      }
      if (!a.length) continue;
      a.sort(function (p, q) { return KINDS.indexOf(p.kind) - KINDS.indexOf(q.kind) || p.ord - q.ord; });
      out.push({ sid: str(x.sid), name: str(has(names, '#' + x.sid) ? names['#' + x.sid] : x.sname) || str(x.sid).split('|').pop(), lines: a, sv: '', due: false, dt: {} });
    }
    out.sort(function (p, q) { return rank(p) - rank(q) || p.name.localeCompare(q.name, 'ko') || (p.sid < q.sid ? -1 : 1); });
    return out;
  }
  function count(st) {
    var o = { nw: 0, ag: 0, ok: 0, bad: 0 }, i, l;
    for (i = 0; i < st.lines.length; i += 1) {
      l = st.lines[i];
      if (l.mk === 'again') o.ag += 1;
      else if (l.mk === 'ok') o.ok += 1;
      else if (l.live) { o.nw += 1; if (l.bad) o.bad += 1; }
    }
    return o;
  }
  function rank(st) { var c = count(st); return c.nw ? 0 : (c.ag ? 1 : 2); }
  /* 저절로 이어 들을 문장 자리(줄 차례): 새 것만 · 새 것이 없으면 들을 수 있는 것 모두 ·
     few = 골라 듣기: 짧음 → 지난번 «다시» → 나머지에서 고르게(앞 · 가운데 · 뒤)로 셋 */
  function queue(st, few) {
    var a = [], b = [], i;
    for (i = 0; st && i < st.lines.length; i += 1) {
      if (!st.lines[i].live) continue;
      b.push(i);
      if (!st.lines[i].mk) a.push(i);
    }
    a = a.length ? a : b;
    return few ? fewOf(st, a) : a;
  }
  function fewOf(st, a) {
    var out = [], rest, n, i;
    if (a.length <= FEW) return a;
    function take(f) { a.forEach(function (x) { if (out.length < FEW && out.indexOf(x) < 0 && f(st.lines[x])) out.push(x); }); }
    take(function (l) { return l.sh; });
    take(function (l) { return l.was; });
    rest = a.filter(function (x) { return out.indexOf(x) < 0; });
    n = FEW - out.length;
    if (n === 1) out.push(rest[Math.floor((rest.length - 1) / 2)]);
    for (i = 0; n > 1 && i < n; i += 1) out.push(rest[Math.round(i * (rest.length - 1) / (n - 1))]);
    return out.sort(function (p, q) { return p - q; });
  }
  function same(a, b) { return a.slice().sort().join() === b.slice().sort().join(); }
  /* 저장할 줄: all = Enter(표시한 것 = 다시 · 나머지 = 좋아요) · 아니면 표시를 바꾼 것만(다른 학생으로 옮기거나 닫을 때) ·
     못 받은 녹음은 «다시»를 직접 단 것만(들을 수 없던 것을 좋아요로 치지 않음 · l.nh = Enter 때 못 받은 줄 → 실제로 듣거나 다시 Enter 할 때까지) */
  function rowsOf(st, all) {
    var out = [], i, l, m, wy, b;
    for (i = 0; i < st.lines.length; i += 1) {
      l = st.lines[i];
      if (!l.live) continue;
      if (l.fl) { m = 'again'; wy = l.why; b = l.b.slice(); }
      else if (l.mk === 'again' || (all && !l.bad && !l.nh)) { m = 'ok'; wy = 0; b = []; }
      else continue;
      if (m === l.mk && (m === 'ok' || (wy === l.mw && same(b, l.mb)))) continue;
      out.push({ l: l, id: l.r.id, m: m, w: wy, b: b });
    }
    return out;
  }
  /* 아직 안 들은 새 녹음 수(표시를 단 것 · 못 받은 것은 뺌) */
  function unheard(st) { return st.lines.filter(function (l) { return l.live && !l.mk && !l.fl && !l.bad && !l.hd; }).length; }
  /* 다시 말할 문장: 종류 · 문장마다 «다시»인 학생들과 가장 많은 까닭 · 앞 n */
  function worst(sts, n) {
    var m = {}, a = [], i, j, l, k, x, y;
    for (i = 0; i < sts.length; i += 1) {
      for (j = 0; j < sts[i].lines.length; j += 1) {
        l = sts[i].lines[j];
        if (l.mk !== 'again') continue;
        k = l.kind + ':' + l.k;
        if (!has(m, k)) { m[k] = { kind: l.kind, k: l.k, it: l.it, no: l.no, n: 0, who: [], w: {} }; a.push(m[k]); }
        m[k].n += 1; m[k].who.push(sts[i].name);
        if (l.mw) m[k].w[l.mw] = (m[k].w[l.mw] || 0) + 1;
      }
    }
    for (i = 0; i < a.length; i += 1) {
      x = a[i]; x.why = 0; y = 0;
      for (j = 1; j <= 4; j += 1) { if ((x.w[j] || 0) > y) { y = x.w[j]; x.why = j; } }
    }
    a.sort(function (p, q) { return q.n - p.n || KINDS.indexOf(p.kind) - KINDS.indexOf(q.kind) || p.no - q.no; });
    return a.slice(0, n || 5);
  }
  /* 새 녹음을 (고른 만큼) 듣는 데 걸릴 시간(ms) */
  function leftMs(sts, rate, skip, few) {
    var n = 0;
    sts.forEach(function (s) {
      if (!count(s).nw) return;
      queue(s, few).forEach(function (i) { var l = s.lines[i]; if (!l.bad) n += planLen(skip ? l.pl : null, l.r.ms) / (rate || 1) + REST; });
    });
    return n;
  }
  /* 누른 글쇠 → 할 일 이름('' = 우리 것이 아님) · Shift + 숫자 = 덩어리 */
  function keyOf(ev) {
    var c = str(ev.code), k = str(ev.key), m;
    if (ev.ctrlKey || ev.metaKey || ev.altKey) return '';
    m = /^Digit([1-9])$/.exec(c);
    if (ev.shiftKey) return m ? 'b' + m[1] : '';
    if (c === 'Space' || k === ' ' || k === 'Spacebar') return 'sp';
    if (k === 'ArrowLeft' || k === 'Left') return 'lt';
    if (k === 'ArrowRight' || k === 'Right') return 'rt';
    if (k === 'ArrowUp' || k === 'Up') return 'up';
    if (k === 'ArrowDown' || k === 'Down') return 'dn';
    if (k === 'Enter' || c === 'Enter' || c === 'NumpadEnter') return 'en';
    if (c === 'KeyZ' || k === 'z' || k === 'Z') return 'z';
    if (/^(Digit|Numpad)[1-4]$/.test(c)) return c.charAt(c.length - 1);
    return /^[1-4]$/.test(k) ? k : '';
  }

  /* ================================================================ ② 받아 두기
     한 번 받은 녹음은 다시 받지 않음(이 화면을 연 동안) · 받는 중이면 같은 약속을 나눠 씀 · 두 번 해 보고 안 되면 실패(남기지 않음 = 다시 누르면 새로) */
  var CA = {}, CO = [];
  function grab(path, mime, urlOf) {
    var c = has(CA, path) ? CA[path] : null;
    if (c) return c.p;
    c = CA[path] = { u: '', p: null };
    CO.push(path);
    c.p = once(path, mime, urlOf).then(null, function () { return once(path, mime, urlOf); }).then(function (u) {
      c.u = u;
      trimCa();
      return u;
    }, function (e) {
      if (CA[path] === c) { delete CA[path]; CO = CO.filter(function (p) { return p !== path; }); }
      throw e;
    });
    return c.p;
  }
  function trimCa() {
    var p;
    while (CO.length > KEEP) {
      p = CO.shift();
      if (CA[p] && CA[p].u) { try { w.URL.revokeObjectURL(CA[p].u); } catch (e) { /* 없음 */ } }
      delete CA[p];
    }
  }
  function once(path, mime, urlOf) {
    return new Promise(function (ok, no) {
      var fin = false, ab = null, t;
      function end(f, v) { if (fin) return; fin = true; clearTimeout(t); f(v); }
      t = setTimeout(function () { end(no, new Error('late')); if (ab) { try { ab.abort(); } catch (e) { /* 없음 */ } } }, WAIT);
      Promise.resolve().then(function () { return urlOf(path); }).then(function (u) {
        var ty = '';
        if (fin) return null;
        try { ab = w.AbortController ? new w.AbortController() : null; } catch (e) { ab = null; }
        return w.fetch(u, ab ? { signal: ab.signal } : {}).then(function (r) {
          if (!r.ok) throw new Error('http ' + r.status);
          ty = str(r.headers && r.headers.get('content-type'));
          return r.arrayBuffer();
        }).then(function (b) {
          if (!b || !b.byteLength) throw new Error('empty');
          end(ok, w.URL.createObjectURL(new w.Blob([b], { type: /^audio\//.test(ty) ? ty : str(mime) || 'audio/webm' })));
        });
      }).then(null, function (e) { end(no, e); });
    });
  }

  /* ================================================================ ③ 소리
     <audio> 하나 · 폰에서 바로 녹음한 파일은 길이가 Infinity 이거나 자리를 못 옮기는 때가 있어 길이는 서버가 준 ms 로 셈하고,
     옮기기가 안 되면 처음부터 그대로 틂 · 속도를 바꿔도 목소리 높이는 그대로 */
  function Player(cb) {
    var au = new w.Audio(), tok = 0, tm = 0, cur = null, rate = 1;
    au.preload = 'auto';
    function setRate() {
      try { au.preservesPitch = true; au.webkitPreservesPitch = true; } catch (e) { /* 없음 */ }
      try { au.defaultPlaybackRate = rate; au.playbackRate = rate; } catch (e2) { /* 없음 */ }
    }
    /* 한 번만 기다림: 이름 가운데 하나가 오거나 시간이 지나면 */
    function until(names, ms, f) {
      var a = names.split(' '), t, i, fin = false;
      function go(ev) {
        var j;
        if (fin) return;
        fin = true; clearTimeout(t);
        for (j = 0; j < a.length; j += 1) au.removeEventListener(a[j], go);
        f(ev ? ev.type : '');
      }
      for (i = 0; i < a.length; i += 1) au.addEventListener(a[i], go);
      t = setTimeout(function () { go(null); }, ms);
    }
    function near(t) { return Math.abs(au.currentTime - t) < 0.4; }
    function seek(t, my, f) {
      function put(v, ms, g) {
        try { au.currentTime = v; } catch (e) { /* 못 옮김 */ }
        until('seeked', ms, function () { if (my === tok) g(); });
      }
      put(t, 600, function () {
        if (near(t)) { f(true); return; }
        if (isFinite(au.duration)) { f(false); return; }
        /* 길이를 모르는 파일: 끝으로 한 번 보내 길이를 알게 한 뒤 다시 */
        put(1e7, 900, function () { put(t, 700, function () { f(near(t)); }); });
      });
    }
    function tick() {
      var x, t;
      if (!cur || au.paused) return;
      t = au.currentTime * 1000;
      x = cur.no ? { t: t, end: false } : planAt(cur.pl, t);
      if (x.end) { done(); return; }
      if (x.t - t > 80) {
        if (cur.j && now() - cur.j < 500) return;        /* 옮기는 중 */
        if (cur.jt === x.t) { cur.no = true; return; }   /* 옮겨지지 않음 = 그대로 이어 틂 */
        cur.j = now(); cur.jt = x.t;
        try { au.currentTime = x.t / 1000; } catch (e) { cur.no = true; }
        return;
      }
      cb.tick(cur.ms ? Math.min(1, t / cur.ms) : 0, t);
    }
    function done() {
      if (!cur || cur.fin) return;
      cur.fin = true; clearInterval(tm);
      try { au.pause(); } catch (e) { /* 없음 */ }
      cb.end();
    }
    function fail(e) { clearInterval(tm); cb.stop(e && e.name === 'NotAllowedError' ? 'block' : 'bad'); }
    function go(my) {
      var p = null;
      setRate();
      if (cur) cur.run = true;
      try { p = au.play(); } catch (e) { fail(e); return; }
      clearInterval(tm); tm = setInterval(tick, 50);
      if (p && typeof p.then === 'function') p.then(function () { if (my === tok) cb.play(); }, function (e2) { if (my === tok && !(e2 && e2.name === 'AbortError')) fail(e2); });
      else cb.play();
    }
    au.addEventListener('ended', function () { if (cur && cur.on) done(); });
    au.addEventListener('error', function () { if (cur && !cur.fin && au.getAttribute('src')) { cur.fin = true; fail(null); } });
    /* 우리가 멈춘 것이 아님(이어폰을 뺌 · 전화 · 자판의 멈춤 글쇠) → 단추를 맞춤 · 바깥에서 다시 틀면 이어서 */
    au.addEventListener('pause', function () {
      if (!cur || !cur.on || cur.fin || !cur.run || !au.paused || au.ended) return;
      cur.run = false; clearInterval(tm);
      cb.stop('ext');
    });
    au.addEventListener('play', function () {
      if (!cur || !cur.on || cur.fin || cur.run || au.paused) return;
      cur.run = true; clearInterval(tm); tm = setInterval(tick, 50);
      cb.play();
    });
    return {
      au: au,
      /* 새 녹음: u 주소 · pl 틀 구간(null = 통째) · ms 길이 · at 시작 자리(ms) */
      load: function (u, pl, ms, at) {
        var my = ++tok, c, t;
        clearInterval(tm);
        try { au.pause(); } catch (e) { /* 없음 */ }
        c = cur = { pl: pl, ms: +ms || 0, no: false, fin: false, on: false, run: false, j: 0, jt: -1 };
        t = planAt(pl, Math.max(0, +at || 0));
        if (t.end) t = planAt(pl, 0);
        until('loadedmetadata error', 4000, function (ty) {
          if (my !== tok || c.fin) return;
          if (ty !== 'loadedmetadata' && !(au.readyState >= 1)) { if (ty !== 'error') { c.fin = true; fail(null); } return; }
          if (t.t < 60) { c.on = true; go(my); return; }
          seek(t.t / 1000, my, function (ok) {
            if (!ok) { c.no = true; try { au.currentTime = 0; } catch (e) { /* 없음 */ } }
            c.on = true;
            go(my);
          });
        });
        au.src = u;
        setRate();
      },
      resume: function () { if (cur && cur.on && !cur.fin) { go(tok); return true; } return false; },
      pause: function () { clearInterval(tm); if (cur) cur.run = false; try { au.pause(); } catch (e) { /* 없음 */ } },
      /* 멈추고 잊음(받는 중 · 옮기는 중인 것도) */
      stop: function () { tok += 1; clearInterval(tm); cur = null; try { au.pause(); } catch (e) { /* 없음 */ } },
      rate: function (r) { rate = r; setRate(); },
      noseek: function () { return !!(cur && cur.no); }
    };
  }

  /* ================================================================ ④ 서랍 */
  var CSS = '#sd.rxt{width:min(1120px,calc(100% - 48px));height:calc(100vh - 68px);max-height:none;display:flex;flex-direction:column;overflow:hidden}' +
    '#sd.rxt[hidden]{display:none}#sd.rxt:focus{outline:none}' +
    '.rxt-hd{flex:none}.rxt-b{flex:1 1 0;min-height:0;display:grid;grid-template-columns:208px minmax(0,1fr)}.rxt-b.one{grid-template-columns:minmax(0,1fr)}' +
    '.rxt-s{position:relative;min-height:0;overflow-y:auto;padding:10px 8px;border-right:1px solid var(--sep);background:var(--bg)}' +
    '.rxt-su{display:grid;grid-template-columns:minmax(0,1fr) auto;align-items:center;gap:0 8px;width:100%;min-height:44px;padding:6px 10px;border:0;border-radius:8px;background:transparent;font:inherit;font-size:14px;line-height:20px;color:var(--ink);text-align:left;cursor:pointer}' +
    '.rxt-su:hover{background:var(--fill2)}.rxt-su.on{background:var(--side-sel);font-weight:600}' +
    '.rxt-su .n{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.rxt-su .c{font-size:13px;font-weight:400;color:var(--ink2);white-space:nowrap;font-variant-numeric:tabular-nums}' +
    '.rxt-su .c b{font-weight:600;color:var(--acc)}.rxt-su .c i{font-style:normal;color:var(--warn)}.rxt-su .c .ng{color:var(--err)}.rxt-su .c .sv{color:var(--ink2)}' +
    '.rxt-su.none{margin-top:8px;color:var(--ink2)}' +
    '.rxt-m{min-width:0;min-height:0;overflow-y:auto;padding:14px 20px 24px;position:relative}' +
    '.rxt-mh{display:flex;align-items:baseline;gap:4px 12px;flex-wrap:wrap;margin:0 0 4px}.rxt-mh h3{margin:0;font-size:20px;line-height:26px;font-weight:700;letter-spacing:-.01em}.rxt-mh p{margin:0;font-size:13px;line-height:18px;color:var(--ink2);font-variant-numeric:tabular-nums}' +
    '.rxt-g{margin:14px 0 4px;font-size:13px;line-height:18px;font-weight:600;color:var(--ink2)}' +
    '.rxt-l{position:relative;display:grid;grid-template-columns:36px minmax(0,1fr) auto;gap:0 8px;align-items:center;padding:7px 12px 7px 4px;border:1px solid transparent;border-radius:12px;cursor:pointer}' +
    '.rxt-l+.rxt-l{margin-top:2px}.rxt-l:hover{background:var(--fill)}.rxt-l.gone{cursor:default}' +
    '.rxt-no{width:36px;min-height:32px;padding:0;border:0;border-radius:8px;background:transparent;font:inherit;font-size:14px;font-weight:400;color:var(--ink3);font-variant-numeric:tabular-nums;cursor:pointer}.rxt-l.q .rxt-no{font-weight:700;color:var(--acc)}.rxt-l.q.hd .rxt-no{font-weight:400;color:var(--ink2)}' +
    '.rxt-tx{min-width:0;font-size:14px;line-height:20px;color:var(--ink2)}.rxt-tx .o{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.rxt-tx .o.k{font-size:13px;line-height:18px;color:var(--ink3)}' +
    '.rxt-e{display:flex;align-items:center;gap:10px;font-size:13px;line-height:18px;color:var(--ink2);white-space:nowrap;font-variant-numeric:tabular-nums}' +
    '.rxt-e .rxt-w{width:112px;height:22px}' +
    '.rxt-tag{display:inline-block;padding:1px 8px;border-radius:999px;font-size:12px;line-height:18px;white-space:nowrap}.rxt-tag.g{background:var(--mute-bg);color:var(--ink2)}.rxt-tag.o{background:var(--org-tint);color:var(--warn);font-weight:600}.rxt-tag.k{padding:0;color:var(--done)}' +
    /* 지금 듣는 문장: 그 줄만 크게 */
    '.rxt-l.cur{grid-template-columns:44px minmax(0,1fr) auto;align-items:start;margin:8px 0;padding:14px 16px 14px 8px;background:var(--card);border-color:var(--acc);cursor:default}' +
    '.rxt-l.cur .rxt-no{width:44px;font-size:20px;line-height:30px;font-weight:700;color:var(--acc)}' +
    '.rxt-l.cur .rxt-tx{font-size:21px;line-height:30px;font-weight:600;color:var(--ink)}.rxt-l.cur .ko{font-size:16px;line-height:24px;font-weight:400;color:var(--ink2)}.rxt-l.cur .rxt-e{min-height:30px}' +
    '.rxt-x{grid-column:2/-1;min-width:0}' +
    '.rxt-x .rxt-w{height:52px;margin:10px 0 2px}' +
    '.rxt-t{display:flex;flex-wrap:wrap;gap:2px 12px;font-size:13px;line-height:18px;color:var(--ink2);font-variant-numeric:tabular-nums}' +
    '.rxt-y{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}.rxt-y .chip{min-height:36px;font-size:14px}' +
    /* 덩어리: 영어 위 · 우리말 아래 */
    '.rxt-ps{display:flex;flex-wrap:wrap;gap:6px 18px}.rxt-p{display:inline-flex;flex-direction:column;max-width:100%}' +
    '.rxt-c{display:inline;padding:0;border:0;border-bottom:3px solid transparent;border-radius:0;background:transparent;font:inherit;color:inherit;text-align:left;cursor:inherit}' +
    '.rxt-l.fl .rxt-c{cursor:pointer}.rxt-l.fl .rxt-c:hover{border-bottom-color:var(--line2)}.rxt-l.fl .rxt-c.on{border-bottom-color:var(--warn-dot);color:var(--warn)}' +
    '.rxt-c sup{margin-right:3px;font-size:12px;line-height:1;font-weight:400;color:var(--ink3)}.rxt-sl{margin:0 6px;color:var(--ink3);font-weight:400}' +
    '.rxt-l.fl:not(.cur) .rxt-tx{color:var(--ink)}.rxt-l.fl:not(.cur) .ko{font-size:13px;line-height:18px;color:var(--ink2)}' +
    /* 목소리 줄 */
    '.rxt-w{position:relative;display:block;width:100%;padding:0;border:0;background:transparent;cursor:pointer;touch-action:manipulation}.rxt-w svg{position:absolute;left:0;top:0;width:100%;height:100%;display:block;overflow:visible}' +
    '.rxt-w path{fill:none;stroke-linecap:round;stroke-width:2;vector-effect:non-scaling-stroke}.rxt-w .a path{stroke:#CFC6AE}.rxt-w .z path{stroke:var(--acc)}.rxt-x .rxt-w path{stroke-width:3}' +
    '.rxt-f{flex:none;display:flex;align-items:center;gap:8px 12px;flex-wrap:wrap;padding:10px 20px;border-top:1px solid var(--sep);background:var(--bg)}' +
    '.rxt-f .sp{flex:1}.k2 .rxt-f .btn{min-height:40px}.k2 .rxt-f .btn.pp{min-width:104px}.rxt-seg{display:inline-flex;padding:2px;border-radius:9px;background:var(--fill2);flex:none}' +
    '.rxt-seg button{min-width:44px;min-height:36px;padding:0 8px;border:1px solid transparent;border-radius:7px;background:transparent;font:inherit;font-size:13px;color:var(--ink2);cursor:pointer;white-space:nowrap;font-variant-numeric:tabular-nums}.rxt-seg button.on{background:var(--card);border-color:var(--line2);color:var(--ink);font-weight:700}' +
    '.rxt-sk{display:inline-flex;align-items:center;gap:6px;min-height:40px;font-size:13px;color:var(--ink2);cursor:pointer}.rxt-sk input{width:18px;height:18px;margin:0;accent-color:#0C4631}' +
    '.rxt-nt{flex:1 1 100%;margin:0;min-height:20px;font-size:13px;line-height:20px;color:var(--ink2)}.rxt-nt.bad{color:var(--err)}.rxt-nt .kb{margin:0 5px 0 14px}.rxt-nt .kb:first-child{margin-left:0}.rxt-nt b{font-size:15px;font-weight:700;color:var(--ink)}.rxt-z{display:inline-flex}.rxt-z .btn{max-width:220px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
    /* 초록 단추 너비 = 가장 긴 글에 맞춰 잡아 둠(글이 바뀌어도 단추가 안 움직임) */
    '.rxt-go{display:inline-grid;text-align:center;white-space:nowrap}.rxt-go:before{content:attr(data-w);height:0;overflow:hidden;visibility:hidden}' +
    '#sd.rxt :focus-visible{outline:2px solid var(--focus);outline-offset:2px}' +
    '.rxt-end h3{margin:6px 0 2px;font-size:24px;line-height:32px;font-weight:700;letter-spacing:-.015em}.rxt-end h4{margin:24px 0 6px;font-size:14px;line-height:20px;font-weight:600}.rxt-end p{margin:0;font-size:14px;line-height:20px;color:var(--ink2)}.rxt-end p.ng{color:var(--err)}' +
    '.rxt-end ul{margin:0;padding:0;list-style:none;border-top:1px solid var(--sep)}.rxt-end li{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:0 16px;align-items:center;min-height:44px;padding:8px 2px;border-bottom:1px solid var(--sep);font-size:14px;line-height:20px}.rxt-end li span{color:var(--ink2);font-size:13px}.rxt-end li b{margin-right:6px;font-weight:600;color:var(--acc)}' +
    '.rxt-end p.nm{font-size:15px;line-height:26px;color:var(--ink)}' +
    '@media (max-width:760px){#sd.rxt{width:100%;height:auto;top:0;bottom:0}#sd .rxt-hd{display:grid;grid-template-columns:minmax(0,1fr) 44px;gap:8px 10px}.rxt-hd .dt{grid-area:1/1}.rxt-hd .x{grid-area:1/2;width:44px;height:44px}.rxt-hd .rxt-seg{grid-area:2/1/3/3;justify-self:start}.rxt-b{grid-template-columns:minmax(0,1fr);grid-template-rows:auto minmax(0,1fr)}.rxt-b.one{grid-template-rows:minmax(0,1fr)}' +
    '.rxt-s{display:flex;gap:4px;overflow-x:auto;overflow-y:hidden;padding:6px 12px;border-right:0;border-bottom:1px solid var(--sep)}.rxt-su{width:auto;flex:none;grid-template-columns:auto auto}.rxt-su.none{margin-top:0}' +
    '.rxt-m{padding:12px 12px 20px}.rxt-l{grid-template-columns:32px minmax(0,1fr) auto}.rxt-no{width:32px;min-height:44px}.rxt-l:not(.cur) .rxt-w{display:none}' +
    '.rxt-l.cur{grid-template-columns:32px minmax(0,1fr);padding:12px 12px 12px 4px}.rxt-l.cur .rxt-no{width:32px;min-height:44px;padding:0 0 18px;font-size:17px;line-height:26px}.rxt-l.cur .rxt-tx{font-size:18px;line-height:26px}.rxt-l.cur .ko{font-size:15px;line-height:21px}.rxt-l.cur .rxt-e{grid-column:2;min-height:0;margin-top:4px}' +
    '.rxt-x{grid-column:1/-1;padding-left:8px}.rxt-ps{gap:4px 14px}.rxt-y .chip{min-height:44px}.rxt-end li{grid-template-columns:minmax(0,1fr)}' +
    '.rxt-f{padding:8px 12px 10px}.rxt-f .sp{display:none}.k2 .rxt-f .btn{min-height:44px}.k2 .rxt-f .btn.pp{min-width:76px}.rxt-seg button{min-height:44px;min-width:44px;padding:0 5px}.k2 .rxt-f .btn.fill{flex:1 1 100%}.rxt-f .kb,.rxt-c sup{display:none}.rxt-sk{min-height:44px}.rxt-z{flex:1 1 0;justify-content:flex-end;min-height:44px;min-width:0}.rxt-z .btn{max-width:100%}}';
  function css() {
    var s;
    if (w.document.getElementById('rxt-css')) return;
    s = w.document.createElement('style');
    s.id = 'rxt-css'; s.textContent = CSS;
    w.document.head.appendChild(s);
  }
  function lsGet(k) { try { return w.localStorage.getItem(k); } catch (e) { return null; } }
  function lsPut(k, v) { try { w.localStorage.setItem(k, v); } catch (e) { /* 막힘 */ } }
  function sec(ms) { var s = Math.round((+ms || 0) / 1000); return Math.floor(s / 60) + ':' + (s % 60 < 10 ? '0' : '') + s % 60; }
  function mins(ms) { return ms < 45000 ? '1분 안' : Math.max(1, Math.round(ms / 60000)) + '분쯤'; }

  function create(o) {
    var L = o.L, host = o.host, C, P, alive = true, undo = [], jobs = [], busy = false, sent = false, settle = [], gapT = 0, comAt = now(), seen = {}, gen = 0, noteBad = false;
    /* C.v = 'w' 부르는 중 · 'x' 못 부름 · 'p' 듣기 · 'e' 끝 · 'n' 안 낸 학생 · C.pl = 트는 중(받는 중 · 문장 사이도) · C.ld 받는 중 ·
       C.gap = 문장 사이에서 멈춤 · C.fin = 이 학생을 다 들음 · C.q = 저절로 이어 들을 자리 · C.lf = 방금 «다시»를 단 자리 ·
       C.dn = 이번에 들은 자리(다시 안 틂) · C.wrap = 안 들은 줄을 위에서부터 찾음 · C.pv = 방금 저절로 넘어온 {li 앞 문장, at} · C.at = 멈춘 자리(ms) · C.nb = 아래 글의 큰 말
       학생 s.sv = '' | 'wait' 저장 중 | 'fail' 저장 못 함 · s.due = Enter 로 확인했는데 아직 저장이 안 끝남 · s.dt = 저장됐는지 모르는 줄(녹음 id → 줄) */
    C = { v: 'w', er: '', d: null, sts: [], none: [], si: 0, li: 0, pl: false, ld: false, gap: false, fin: false, pr: 0, ms: 0, rate: 1, skip: true, few: false, note: '', nb: '', q: [], lf: -1, dn: {}, wrap: false, pv: null, at: 0 };
    C.rate = RATES.indexOf(+lsGet('lec-rxt-rate')) >= 0 ? +lsGet('lec-rxt-rate') : 1;
    C.skip = lsGet('lec-rxt-skip') !== '0';
    C.few = lsGet('lec-rxt-few') === '1';
    css();
    host.className = host.className.replace(/\s*\brxt\b/g, '') + ' rxt';
    P = new Player({
      tick: function (p, ms) { C.pr = p; C.ms = ms; meter(); },
      play: function () { C.ld = false; C.pl = true; if (/^소리가 멈췄어요/.test(C.note)) C.note = ''; foot(); meter(); },
      end: function () { C.pr = 1; heard(); meter(); foot(); rest(); },
      stop: function (why) {
        if (why === 'bad' && line()) { lost(C.li); return; }
        C.pl = false; C.ld = false;
        say(why === 'block' ? (cmp() ? '«듣기»를 누르면 들려요' : 'Space 를 누르면 들려요') : (why === 'ext' ? '소리가 멈췄어요 · ' + (cmp() ? '«듣기»를 누르면' : 'Space 를 누르면') + ' 이어서 들려요' : ''));
        foot();
      }
    });
    P.rate(C.rate);
    host.addEventListener('click', onClick);
    host.addEventListener('change', onChange);
    w.addEventListener('beforeunload', ask);

    function stu() { return C.sts[C.si] || null; }
    function line() { var s = stu(); return s ? s.lines[C.li] || null : null; }
    /* 어휘 세트면 «문장» 대신 «어휘» · 세는 말은 «개» */
    function vo() { return o.set.kind === 'voc'; }
    function fews() { return seg('few', vo() ? '들을 어휘' : '들을 문장', [['0', '모두'], ['1', FEW + (vo() ? '개씩' : '문장씩')]], C.few ? '1' : '0'); }
    function kindN(k) { return L.RX && L.RX[k] ? str(L.RX[k].n) : k; }
    function whyN(k, n) { return n && L.rxWhy ? str(L.rxWhy(k, n)) : ''; }
    function $q(s) { return host.querySelector(s); }
    /* 좁은 화면 · 손가락 화면 = 글쇠 이야기를 하지 않음 */
    function cmp() { return !!w.matchMedia && (w.matchMedia('(max-width:760px)').matches || !w.matchMedia('(pointer: fine)').matches); }
    /* 아래 한 줄 · big = 앞에 크게 쓰는 말(«4번 다시») 뒤에 덩어리 밑줄 안내 */
    function say(t, bad, big) {
      var n = $q('.rxt-nt');
      C.note = t; C.nb = big || ''; noteBad = !!bad && !!t;
      if (n) { n.className = 'rxt-nt' + (noteBad ? ' bad' : ''); n.innerHTML = (C.nb ? '<b>' + esc(C.nb) + '</b>' : '') + (t ? esc(t) : '') + (C.nb ? tip() : (t ? '' : hint())); }
    }
    function tip() { return target() < 0 ? '' : (cmp() ? ' · 틀린 덩어리를 누르면 밑줄' : '<span class="kb">Shift+숫자</span>덩어리 밑줄'); }
    /* 지금 문장을 들음(끝까지 · 또는 거의 끝에서 넘김) */
    function heard() { var l = line(); if (l) { l.hd = true; l.nh = false; C.dn[C.li] = 1; } }
    /* 저장이 안 끝났거나 표시만 하고 Enter 전인데 창을 닫거나 새로 고침 → 브라우저가 물음 */
    function ask(ev) {
      if (!(busy || jobs.length || (alive && (failed().length || (C.v === 'p' && stu() && rowsOf(stu(), false).length))))) return undefined;
      ev.preventDefault(); ev.returnValue = '';
      return '';
    }
    function failed() { return C.sts.filter(function (s) { return s.sv === 'fail'; }); }
    /* 글이 그대로면 다시 그리지 않음(누르는 사이 단추가 바뀌지 않게) */
    function html(el, h) { if (el.__h === h) return false; el.__h = h; el.innerHTML = h; return true; }

    /* ---- 부르기 */
    function load() {
      C.v = 'w'; paint();
      Promise.resolve().then(function () { return L.rxStaff(o.rpc, o.set.id); }).then(null, function () { return null; }).then(function (r) {
        var nm = {}, i, got = {}, nw;
        if (!alive) return;
        if (!r || !r.ok || !isArr(r.rows)) { C.v = 'x'; C.er = r && r.err === 'network' ? '인터넷 연결을 확인해 주세요' : (r && r.err === 'none' ? '지워진 세트예요' : '잠시 뒤 다시 해 주세요'); paint(); focus(); return; }
        for (i = 0; i < o.roster.length; i += 1) nm['#' + o.roster[i].sid] = o.roster[i].name;
        C.d = r; C.sts = build(r, nm); C.si = 0;
        for (i = 0; i < C.sts.length; i += 1) got['#' + C.sts[i].sid] = 1;
        C.none = o.roster.filter(function (x) { return !has(got, '#' + x.sid); });
        if (!C.sts.length) { C.v = 'n'; paint(); focus(); return; }
        nw = count(C.sts[0]).nw > 0;
        open(0, nw);
        if (!nw && live(C.sts[0])) say('새 녹음은 없어요 · ' + (cmp() ? '«듣기»를' : 'Space 를') + ' 누르면 다시 들어요');
        focus();
      });
    }

    /* ---- 옮기기 */
    /* 학생 열기 · play = 바로 틂 */
    function open(si, play) {
      if (C.v === 'p' && si !== C.si) leave();
      show(si, -1);
      say('');
      if (play && C.q.length) hear(C.li, 0); else ahead();
    }
    function live(s) { return s.lines.some(function (l) { return l.live; }); }
    /* 화면만 그 학생 · 그 문장으로(li -1 = 안 들은 첫 문장 · 모두 들은 학생이면 처음부터 다시 · 소리는 멈춤) */
    function show(si, li) {
      var s, a;
      halt();
      C.v = 'p'; C.si = si; C.lf = -1; C.dn = {}; C.wrap = false; C.pv = null; C.at = 0;
      C.fin = false; C.pr = 0; C.ms = 0;
      s = stu(); C.q = queue(s, C.few);
      a = C.q.filter(function (i) { return !s.lines[i].hd; });
      if (a.length) s.lines.forEach(function (l, i) { if (l.hd) C.dn[i] = 1; });
      C.li = li >= 0 ? li : (a.length ? a[0] : (C.q.length ? C.q[0] : 0));
      paint();
    }
    function halt() { if (C.v === 'p' && C.pr >= 0.8) heard(); clearTimeout(gapT); gapT = 0; gen += 1; P.stop(); C.pl = false; C.ld = false; C.gap = false; }
    /* 이 문장을 at(ms)부터 틂 · my = 이 부름의 번호(늦게 받은 소리가 다른 학생 · 다른 문장에 붙지 않게) */
    function hear(li, at) {
      var s = stu(), l = s ? s.lines[li] : null, my, mv = li !== C.li;
      if (!l || !l.live) return;
      halt(); my = gen;
      C.li = li; C.fin = false; C.pv = null; C.at = 0; C.ms = at || 0; C.pr = l.r.ms ? Math.min(1, C.ms / l.r.ms) : 0;
      C.pl = true; C.ld = true;
      if (l.bad) { l.bad = false; list(); }
      lines(mv || !at); foot();
      grab(l.r.path, l.r.mime, o.recUrl).then(function (u) {
        if (!alive || my !== gen) return;
        P.load(u, C.skip ? l.pl : null, l.r.ms, at || 0);
        ahead();
      }, function () {
        if (!alive) return;
        if (my === gen) lost(li); else { l.bad = true; list(); }
      });
    }
    /* 못 받은 녹음 = 그 줄에 «못 받음 · 다시 받기»를 남기고 다음 문장으로 */
    function lost(li) {
      var l = stu().lines[li];
      l.bad = true;
      halt();
      C.pl = true;
      list();
      say(l.no + '번 녹음을 받지 못해서 건너뛰었어요', true);
      next();
      lines(false);
    }
    function rest() {
      clearTimeout(gapT);
      C.ld = false;
      gapT = setTimeout(function () {
        var f = C.li;
        gapT = 0; next();
        if (C.li !== f) C.pv = { li: f, at: now() };
      }, REST);
    }
    /* 이어서 들을 자리: 아래로 내려가며 이번에 안 들은 것 · «모두»로 바꾼 뒤에는 위에서부터 · 없으면 -1 */
    function to() {
      var i, s = stu();
      for (i = 0; s && i < C.q.length; i += 1) { if ((C.wrap || C.q[i] > C.li) && C.q[i] !== C.li && !C.dn[C.q[i]] && !s.lines[C.q[i]].bad) return C.q[i]; }
      return -1;
    }
    /* 이어서 다음 문장 · 없으면 멈추고 Enter 를 기다림 */
    function next() {
      var i = to();
      if (i >= 0) { hear(i, 0); return; }
      halt(); C.fin = true;
      if (!noteBad && !C.nb) say('다 들었어요');
      lines(false); foot(); ahead();
    }
    function step(d) {
      var s = stu(), i = C.li + d;
      while (s && i >= 0 && i < s.lines.length && !s.lines[i].live) i += d;
      if (s && i >= 0 && i < s.lines.length) { say(''); hear(i, 0); }
    }
    function hop(d) {
      var i = C.v === 'p' ? C.si + d : (d < 0 ? C.sts.length - 1 : 0);
      if (i >= 0 && i < C.sts.length) open(i, true);
    }
    /* 다음 둘 미리 받기: 이 학생의 남은 문장 → 다음에 열릴 학생의 앞 문장 */
    function ahead() {
      var a = [], i, s = stu(), n;
      if (C.v !== 'p' || !s) return;
      for (i = 0; i < C.q.length; i += 1) { if (((C.wrap || C.q[i] > C.li) && C.q[i] !== C.li && !C.dn[C.q[i]]) || (!C.pl && !C.fin && C.q[i] === C.li)) a.push(s.lines[C.q[i]]); }
      n = nextNew(C.si);
      if (a.length < AHEAD && n >= 0) queue(C.sts[n], C.few).forEach(function (j) { a.push(C.sts[n].lines[j]); });
      a.slice(0, AHEAD).forEach(function (l) {
        if (seen['#' + l.r.path]) return;
        seen['#' + l.r.path] = 1;
        grab(l.r.path, l.r.mime, o.recUrl).then(null, function () { delete seen['#' + l.r.path]; });   /* 못 받은 것은 그 차례에 한 번 더 */
      });
    }
    /* 다음에 들을 학생: 아래로 내려가며 새 녹음이 있는 학생(못 받은 것만 남은 학생 · 확인했는데 저장만 못 한 학생은 뺌) · 끝이면 위에서부터 */
    function nextNew(from) {
      var i, j, c;
      for (i = 1; i < C.sts.length; i += 1) { j = (from + i) % C.sts.length; c = count(C.sts[j]); if (c.nw > c.bad && !(C.sts[j].due && C.sts[j].sv === 'fail')) return j; }
      return -1;
    }

    /* ---- 표시 · 저장 · 되돌리기 */
    /* 저절로 넘어간 바로 뒤 = 귀에 남은 것은 앞 문장 → 숫자도 그 문장 몫 · 아니면 -1 */
    function just() { return C.pv && now() - C.pv.at <= LATE ? C.pv.li : -1; }
    /* li = 표시할 줄(누른 칩의 줄 · 숫자는 방금 들은 문장이나 지금 문장) */
    function mark(n, li) {
      var s = stu(), l = s ? s.lines[li] : null;
      if (!l || !l.live) return;
      undo.push({ t: 'm', si: C.si, li: li, fl: l.fl, why: l.why, b: l.b.slice() });
      if (l.fl && l.why === n) { l.fl = false; l.why = 0; l.b = []; say(l.no + '번 표시를 지웠어요'); }
      else { l.fl = true; l.why = n; l.hd = true; C.lf = li; say(' · ' + whyN(l.kind, n), false, l.no + '번 다시'); }
      lines(false, true); foot();
    }
    /* «다시»를 단 문장의 영어 덩어리 i 에 밑줄(차례 = sayParts · 학생 화면과 같음) */
    function chunk(li, i) {
      var s = stu(), l = s ? s.lines[li] : null, n = l ? parts(l).length : 0, at;
      if (!l || !l.fl || l.kind === 'vo' || !(i >= 0 && i < n) || (l.b.length >= 20 && l.b.indexOf(i) < 0)) return;
      undo.push({ t: 'm', si: C.si, li: li, fl: l.fl, why: l.why, b: l.b.slice() });
      at = l.b.indexOf(i);
      if (at >= 0) l.b.splice(at, 1); else { l.b.push(i); l.b.sort(function (p, q) { return p - q; }); }
      C.lf = li;
      say(l.no + '번 «' + parts(l)[i] + '»' + (at >= 0 ? ' 밑줄을 지웠어요' : '에 밑줄을 그었어요'));
      lines(false); foot();
    }
    /* 숫자로 덩어리를 짚을 문장 = 지금 문장이 «다시»면 그 문장 · 아니면 방금 «다시»를 단 문장 */
    function target() {
      var s = stu(), l = line(), j = just(), i = s && j >= 0 && s.lines[j].fl ? j : (l && l.fl ? C.li : C.lf);
      return s && i >= 0 && s.lines[i] && s.lines[i].fl && s.lines[i].kind !== 'vo' && parts(s.lines[i]).length > 1 ? i : -1;
    }
    /* 줄마다 표시를 바꾸고 저장 줄에 세움(한 번에 200줄까지) · 저장됐는지 모르는 줄(s.dt)이 있으면 지금 값으로 함께 보냄 · 돌려줌 = 바꾸기 전 */
    function put(s, rows) {
      var before, i, id, in1 = {};
      rows = rows.filter(function (x) { return x.l.live; });
      rows.forEach(function (x) { in1['#' + x.id] = 1; });
      before = rows.map(function (x) { return { l: x.l, id: x.id, m: x.l.mk, w: x.l.mw, b: x.l.mb.slice() }; });
      rows.forEach(function (x) { x.l.mk = x.m; x.l.mw = x.w; x.l.mb = x.b.slice(); });
      rows = rows.slice(); id = before.slice();
      for (i in s.dt) {
        if (has(s.dt, i) && !in1[i] && s.dt[i].live) {
          rows.push({ l: s.dt[i], id: s.dt[i].r.id, m: s.dt[i].mk, w: s.dt[i].mw, b: s.dt[i].mb.slice() });
          id.push({ l: s.dt[i], id: s.dt[i].r.id, m: s.dt[i].mk, w: s.dt[i].mw, b: s.dt[i].mb.slice() });
        }
      }
      if (rows.length) {
        s.sv = 'wait'; sent = true;
        for (i = 0; i < rows.length; i += LOT) jobs.push({ s: s, rows: rows.slice(i, i + LOT), before: id.slice(i, i + LOT), tries: 0 });
        pump();
      }
      return before;
    }
    /* Enter: 표시한 것 = 다시 · 나머지 = 좋아요 → 다음 학생이 바로 재생 ·
       마지막 Enter 에서 잠깐 쉬어야 받음(막힌 Enter 도 새로 셈 = 계속 두드려도 안 들은 학생이 넘어가지 않음) */
    function commit() {
      var s = stu(), n, bad;
      if (C.v !== 'p' || !s) return;
      if (quick()) { say(cmp() ? '한 번 더 누르면 넘어가요' : '한 번 더 Enter 를 누르면 넘어가요'); return; }
      bad = count(s).bad;
      s.due = true;
      s.lines.forEach(function (l) { l.nh = l.bad; });
      undo.push({ t: 'c', si: C.si, li: C.li, rows: put(s, rowsOf(s, true)) });
      if (s.sv !== 'wait') s.due = false;   /* 보낼 것이 없었음 */
      n = nextNew(C.si);
      if (n >= 0) { open(n, true); if (bad) say(s.name + ' · 못 받은 녹음 ' + bad + '개는 새 녹음으로 남겨 뒀어요', true); return; }
      halt();
      C.v = 'e';
      paint(); focus();
    }
    function quick() { var t = now(), q = t - comAt < HOLD; comAt = t; return q; }
    /* 다른 학생으로 옮기거나 닫을 때: 바꾼 표시만 저장(나머지는 새 녹음으로 남음 · 앞서 Enter 한 것이 저장되지 않았으면 그 확인까지) */
    function leave() {
      var s = stu(), rows = s ? rowsOf(s, s.due) : [];
      if (rows.length) undo.push({ t: 'c', si: C.si, li: C.li, rows: put(s, rows) });
      else if (s && s.sv === 'fail') put(s, rows);
    }
    function back() {
      var u = undo.pop(), s, l;
      if (!u) { say('되돌릴 것이 없어요'); return; }
      s = C.sts[u.si];
      if (u.t === 'm') {
        l = s.lines[u.li];
        l.fl = u.fl; l.why = u.why; l.b = u.b;
        if (C.v !== 'p' || C.si !== u.si) show(u.si, u.li);
        else { lines(false); foot(); }
        say(l.no + '번 표시를 되돌렸어요');
        foot();
        return;
      }
      if (C.v === 'p' && C.si !== u.si) leaveQuiet();
      s.due = false;
      put(s, u.rows);
      show(u.si, u.li);
      ahead(); foot();
      say(s.name + ' 확인을 되돌렸어요 · 표시를 고치고 ' + (cmp() ? '초록 단추를' : 'Enter 를') + ' 누르세요');
    }
    /* 단추 글: 무엇이 풀리는지 */
    function backT() {
      var u = undo[undo.length - 1];
      if (!u) return '';
      return (u.t === 'm' && C.v === 'p' && u.si === C.si ? C.sts[u.si].lines[u.li].no + '번' : C.sts[u.si].name) + ' 되돌리기';
    }
    /* 되돌리며 떠나는 학생의 바꾼 표시 저장(되돌리기 차례에는 넣지 않음 = Z 를 잇달아 눌러도 앞으로만) */
    function leaveQuiet() { var s = stu(), rows = s ? rowsOf(s, s.due) : []; if (rows.length || (s && s.sv === 'fail')) put(s, rows); }
    /* 저장 줄: 하나씩 차례로(되돌리기가 먼저 닿지 않게) · 끊기면 두 번 더 · 그 사이 바뀐 녹음(서버가 알려 준 at 줄)은 그 줄만 빼고 다시 */
    function pump() {
      var j = jobs[0];
      if (busy) return;
      if (!j) { settle.splice(0).forEach(function (f) { f(); }); return; }
      busy = true;
      Promise.resolve().then(function () {
        return L.rxMark(o.rpc, j.rows.map(function (x) { return { id: x.id, m: x.m, w: x.w, b: x.b }; }));
      }).then(null, function () { return null; }).then(function (r) {
        var e = r && r.err, x;
        if (r && r.ok) { fin(j, true); return; }
        if (!r || e === 'network' || e === 'error') {
          if (j.tries >= 2) { fin(j, false, true); return; }
          j.tries += 1;
          setTimeout(function () { busy = false; pump(); }, 1200 * j.tries);
          return;
        }
        if (e === 'none' && r.at != null && j.rows[+r.at]) {
          x = j.rows.splice(+r.at, 1)[0]; j.before.splice(+r.at, 1);
          x.l.live = false; x.l.off = true;
          delete j.s.dt['#' + x.id];
          o.toast(j.s.name + ' ' + x.l.no + '번은 그 사이 바뀐 녹음이라 뺐어요', true);
          if (j.rows.length) { busy = false; pump(); } else fin(j, true);
          return;
        }
        fin(j, false, false);
      });
    }
    /* 한 묶음이 끝남 · 못 했으면: 화면의 표시(fl)는 두고 저장된 값만 앞으로 되돌림 + 저장됐는지 모르는 줄로 적어 둠 ·
       같은 줄을 뒤에 또 보내면 그것이 마지막 뜻이므로 건드리지 않고 «바꾸기 전»만 넘겨줌 */
    function fin(j, ok, net) {
      var s = j.s, more, k;
      jobs.shift(); busy = false;
      more = jobs.filter(function (x) { return x.s === s; });
      j.rows.forEach(function (x, i) {
        var b = j.before[i], y = null;
        if (ok) { delete s.dt['#' + x.id]; return; }
        s.dt['#' + x.id] = x.l;
        more.forEach(function (m) { if (!y) y = m.before.filter(function (z) { return z.id === x.id; })[0] || null; });
        if (y) { y.m = b.m; y.w = b.w; y.b = b.b.slice(); }
        else { x.l.mk = b.m; x.l.mw = b.w; x.l.mb = b.b.slice(); }
      });
      if (!more.length) {
        s.sv = '';
        for (k in s.dt) { if (has(s.dt, k) && s.dt[k].live) s.sv = 'fail'; }
        if (s.sv) o.toast(s.name + ' 확인을 저장하지 못했어요. ' + (net || ok ? '인터넷 연결을 확인해 주세요' : (alive ? '잠시 뒤 «저장 다시 하기»를 눌러 주세요' : '녹음 듣기를 다시 열어 주세요')), true);
        else s.due = false;
      }
      if (alive) {
        list();
        if (C.v === 'e') paint();
        else if (C.v === 'p') { if (stu() === s) lines(false); foot(); }
      }
      pump();
    }
    /* 저장 못 한 학생을 지금 표시로 다시 보냄(그때 보내려던 줄을 그대로 다시 보내지 않음) */
    function again() {
      failed().forEach(function (s) { put(s, rowsOf(s, s.due)); });
      if (C.v === 'e') paint(); else { list(); foot(); }
    }

    /* ---- 그리기 */
    function parts(l) {
      if (!l.ps) { l.ps = L.sayParts(str(l.it.e)); if (!l.ps.length) l.ps = [str(l.it.e)]; }
      return l.ps;
    }
    function ko(l) { return L.koText ? L.koText(l.it.t) : str(l.it.t); }
    function chunkHtml(l, li, i, nums) {
      var on = l.b.indexOf(i) >= 0, x = (nums && i < 9 ? '<sup>⇧' + (i + 1) + '</sup>' : '') + esc(parts(l)[i]);
      if (!l.fl) return '<span class="rxt-c">' + x + '</span>';
      return '<button type="button" class="rxt-c' + (on ? ' on' : '') + '" data-rx="b" data-i="' + li + '" data-n="' + i + '" aria-pressed="' + (on ? 'true' : 'false') + '">' + x + '</button>';
    }
    function textHtml(l, li, cur) {
      var ps, p, i, h, nums;
      if (l.kind === 'vo') return cur ? '<div>' + esc(l.it.w) + '</div><div class="ko">' + esc(l.it.m) + '</div>' : '<div class="o">' + esc(l.it.w) + '</div><div class="o k">' + esc(l.it.m) + '</div>';
      ps = parts(l);
      if (!cur && !l.fl) return '<div class="o">' + esc(ps.join(' ')) + '</div><div class="o k">' + esc(ko(l)) + '</div>';
      nums = target() === li;
      p = l.kind === 'ih' && L.rxPairs ? L.rxPairs(l.it.e, l.it.t) : null;
      if (p && p.al && p.p.length === ps.length) {
        h = '<div class="rxt-ps">';
        for (i = 0; i < ps.length; i += 1) h += '<span class="rxt-p"><span>' + chunkHtml(l, li, i, nums) + '</span><span class="ko">' + esc(p.p[i][1]) + '</span></span>';
        return h + '</div>';
      }
      h = '<div>';
      for (i = 0; i < ps.length; i += 1) h += (i ? '<span class="rxt-sl">/</span>' : '') + chunkHtml(l, li, i, nums);
      return h + '</div><div class="ko">' + esc(ko(l)) + '</div>';
    }
    /* 목소리 줄: 0~1 높이들 → 막대(큰 줄 96 · 작은 줄 40) · 없으면 가는 줄 */
    function waveHtml(l, li, big) {
      var n = big ? 96 : 40, d = '', i, j, k, m, y, v;
      if (!l.wv) l.wv = l.r.wv && L.rxUnwave ? L.rxUnwave(l.r.wv) : [];
      v = l.wv;
      for (i = 0; i < n; i += 1) {
        m = 0;
        if (v.length) { j = Math.floor(i * v.length / n); k = Math.max(j + 1, Math.floor((i + 1) * v.length / n)); for (; j < k && j < v.length; j += 1) m = Math.max(m, v[j]); }
        y = Math.max(0.6, m * 14);
        d += 'M' + (i + 0.5) + ' ' + (15 - y).toFixed(1) + 'V' + (15 + y).toFixed(1);
      }
      function svg(c, st) { return '<svg class="' + c + '" viewBox="0 0 ' + n + ' 30" preserveAspectRatio="none" aria-hidden="true"' + st + '><path d="' + d + '"/></svg>'; }
      return '<button type="button" class="rxt-w" data-rx="w" data-i="' + li + '" tabindex="-1" aria-label="' + l.no + '번 목소리 줄 · 누른 자리부터 듣기">' + svg('a', '') + (big ? svg('z', ' style="clip-path:inset(0 100% 0 0)"') : '') + '</button>';
    }
    function tags(l, li) {
      var h = '';
      if (!l.live) return '<span class="rxt-tag g">' + (l.off ? '그 사이 바뀐 녹음이에요' : '30일이 지나 지워졌어요') + '</span>';
      if (l.bad) h += '<button type="button" class="btn sm" data-rx="re" data-i="' + li + '">못 받음 · 다시 받기</button>';
      if (l.sh) h += '<span class="rxt-tag g">짧음</span>';
      if (l.was && !l.mk) h += '<span class="rxt-tag g">고쳐서 냄</span>';
      if (l.fl) h += '<span class="rxt-tag o">' + esc('다시' + (l.why ? ' · ' + whyN(l.kind, l.why) : '')) + '</span>';
      else if (l.mk === 'ok') h += '<span class="rxt-tag k">좋아요</span>';
      return h;
    }
    function lineHtml(l, li) {
      var cur = li === C.li, s = lead(l.r), h, i, wy, on;
      h = '<div class="rxt-l' + (cur ? ' cur' : '') + (l.fl ? ' fl' : '') + (C.q.indexOf(li) >= 0 ? ' q' : '') + (l.hd ? ' hd' : '') + (l.live ? '' : ' gone') + '" data-rx="l" data-i="' + li + '"' + (cur ? ' aria-current="true"' : '') + '>' +
        '<button type="button" class="rxt-no" data-rx="p" data-i="' + li + '"' + (l.live ? '' : ' disabled') + ' aria-label="' + l.no + '번 듣기">' + l.no + '</button>' +
        '<div class="rxt-tx">' + textHtml(l, li, cur) + '</div><div class="rxt-e">' + tags(l, li);
      if (!cur || !l.live) return h + (l.live ? waveHtml(l, li, false) + '<span>' + sec(l.r.ms) + '</span>' : '') + '</div></div>';
      h += '</div><div class="rxt-x">' + waveHtml(l, li, true) + '<div class="rxt-t"><span class="rxt-ti"></span>' + (s != null ? '<span>말 꺼내기까지 ' + (s / 1000).toFixed(1) + '초</span>' : '') + '</div>' +
        '<div class="rxt-y" role="group" aria-label="다시 까닭">';
      for (i = 1; i <= 4; i += 1) {
        wy = whyN(l.kind, i); on = l.fl && l.why === i;
        if (wy) h += '<button type="button" class="chip' + (on ? ' on' : '') + '" data-rx="y" data-n="' + i + '" aria-pressed="' + (on ? 'true' : 'false') + '"><span class="kb">' + i + '</span>' + esc(wy) + '</button>';
      }
      return h + '</div></div></div>';
    }
    /* mv = 지금 문장이 바뀜 → 그 줄을 위에서 1/4 자리로(앞 · 다음 문장이 함께 보이게) */
    /* mv = 지금 문장으로 옮겨 보여 줌 · sh = 표시를 달아 길어진 카드의 아래가 잘리면 그만큼만 올림 */
    function lines(mv, sh) {
      var m = $q('.rxt-m'), s = stu(), h, i, k = '', a, y, t;
      if (!m || C.v !== 'p' || !s) return;
      h = '<div class="rxt-mh"><h3>' + esc(s.name) + '</h3><p>' + esc(kinds(s) + (C.few && C.q.length < s.lines.length ? ' · ' + C.q.length + (vo() ? '개만 골라 들어요' : '문장만 골라 들어요') : '')) + '</p></div>';
      for (i = 0; i < s.lines.length; i += 1) {
        if (s.lines[i].kind !== k) { k = s.lines[i].kind; h += '<p class="rxt-g">' + esc(kindN(k)) + '</p>'; }
        h += lineHtml(s.lines[i], i);
      }
      y = m.scrollTop;
      m.innerHTML = h;
      a = m.querySelector('.rxt-l.cur');
      m.scrollTop = y;
      if (a && sh && a.offsetTop >= y && a.offsetHeight + 16 < m.clientHeight) { t = a.offsetTop + a.offsetHeight + 8 - m.clientHeight; if (t > y) m.scrollTop = t; }
      if (a && mv) {
        t = Math.max(0, a.offsetTop - Math.round(Math.max(0, m.clientHeight - a.offsetHeight) / 4));
        if (C.li === 0) t = 0;
        if (Math.abs(t - y) > 4) {
          if (m.scrollTo && w.matchMedia && w.matchMedia('(prefers-reduced-motion: no-preference)').matches) m.scrollTo({ top: t, behavior: 'smooth' });
          else m.scrollTop = t;
        }
      }
      meter();
    }
    function kinds(s) {
      var c = {}, T = C.d.ks ? C.d.ks.length : 0;
      s.lines.forEach(function (l) { c[l.kind] = (c[l.kind] || 0) + 1; });
      return KINDS.filter(function (k) { return c[k]; }).map(function (k) { return kindN(k) + ' ' + c[k] + (T ? '/' + T : ''); }).join(' · ');
    }
    function meter() {
      var a = $q('.rxt-l.cur .z'), t = $q('.rxt-ti'), l = line();
      if (!l) return;
      if (a) a.style.clipPath = 'inset(0 ' + (100 - C.pr * 100).toFixed(2) + '% 0 0)';
      if (t) t.textContent = sec(C.pr >= 1 ? l.r.ms : C.ms) + ' / ' + sec(l.r.ms);
    }
    function list() {
      var b = $q('.rxt-s'), h = '', a = w.document.activeElement, fo = a && b && b.contains(a) ? a.getAttribute('data-i') : null, y, x;
      if (!b) return;
      C.sts.forEach(function (s, i) {
        var c = count(s), t = [], on = C.v === 'p' && i === C.si;
        if (s.sv === 'fail') t.push('<span class="ng">저장 못 함</span>');
        else if (s.sv === 'wait' && !on) t.push('<span class="sv">저장 중</span>');
        else {
          if (c.nw) t.push('<b>새 ' + c.nw + '</b>');
          if (c.ag) t.push('<i>다시 ' + c.ag + '</i>');
          if (!c.nw) t.push(c.ag || c.ok ? '✓' : '–');
        }
        h += '<button type="button" class="rxt-su' + (on ? ' on' : '') + '" data-rx="s" data-i="' + i + '"' + (on ? ' aria-current="true"' : '') + '><span class="n">' + esc(s.name) + '</span><span class="c">' + t.join(' ').replace('✓', '<span role="img" aria-label="확인함">✓</span>') + '</span></button>';
      });
      if (C.none.length) h += '<button type="button" class="rxt-su none' + (C.v === 'n' ? ' on' : '') + '" data-rx="none" data-i="n"><span class="n">안 낸 학생</span><span class="c">' + C.none.length + '</span></button>';
      y = b.scrollTop; x = b.scrollLeft;
      if (html(b, h)) {
        b.scrollTop = y; b.scrollLeft = x;
        a = b.querySelector('.on');
        if (a) {
          if (a.offsetTop < y || a.offsetTop + a.offsetHeight > y + b.clientHeight) b.scrollTop = a.offsetTop - 60;
          if (a.offsetLeft < x || a.offsetLeft + a.offsetWidth > x + b.clientWidth) b.scrollLeft = a.offsetLeft - 12;
        }
        a = fo != null ? b.querySelector('[data-i="' + fo + '"]') : null;
        if (a) { try { a.focus({ preventScroll: true }); } catch (e) { /* 없음 */ } }
      }
      sub();
    }
    function sub() {
      var p = $q('.rxt-sub'), n = 0, t;
      if (!p) return;
      C.sts.forEach(function (s) { n += count(s).nw; });
      t = C.v === 'w' ? '불러오는 중이에요' : (n ? '새 녹음 ' + n + '개 · 듣는 데 ' + mins(leftMs(C.sts, C.rate, C.skip, C.few)) : (C.sts.length ? '새 녹음 없음' : (C.v === 'x' ? '' : '아직 낸 녹음이 없어요')));
      p.textContent = [o.cls, t].filter(function (x) { return !!x; }).join(' · ');
    }
    function hint() {
      if (C.v !== 'p' || !live(stu())) return '';
      if (cmp()) return target() >= 0 ? '틀린 덩어리를 누르면 밑줄' : '';
      return '<span class="kb">Space</span>듣기 · 멈춤<span class="kb">← →</span>' + (vo() ? '어휘' : '문장') + '<span class="kb">↑ ↓</span>학생<span class="kb">1~4</span>듣는 ' + (vo() ? '어휘' : '문장') + ' «다시»' + (target() >= 0 ? '<span class="kb">Shift+숫자</span>덩어리 밑줄' : '');
    }
    function seg(act, lab, a, cur) {
      return '<span class="rxt-seg" role="group" aria-label="' + lab + '">' + a.map(function (x) {
        return '<button type="button" class="' + (x[0] === cur ? 'on' : '') + '" data-rx="' + act + '" data-n="' + x[0] + '" aria-pressed="' + (x[0] === cur ? 'true' : 'false') + '">' + x[1] + '</button>';
      }).join('') + '</span>';
    }
    /* 아래 줄: 단추는 그대로 두고 글만 바꿈(누르는 사이 단추가 바뀌거나 움직이지 않게) · «되돌리기» 자리는 늘 비워 둠 */
    function foot() {
      var f = $q('.rxt-f'), s = stu(), a = w.document.activeElement, fo = a && f && f.contains(a) ? a.getAttribute('data-rx') : null, h, t = '', zb, last, n, m = 0, dead = false, g;
      if (!f) return;
      f.style.display = C.v === 'p' || C.v === 'e' || (C.v === 'n' && C.sts.length) ? '' : 'none';
      zb = '<span class="rxt-z"><button type="button" class="btn txt" data-rx="z"><span class="kb">Z</span><span class="rxt-zt"></span></button></span>';
      if (C.v === 'n') h = '<span class="sp"></span><button type="button" class="btn" data-rx="bk">듣던 학생으로</button>';
      else if (C.v === 'e') h = (failed().length ? '<button type="button" class="btn" data-rx="sv">저장 다시 하기</button>' : '') + '<span class="sp"></span>' + zb + '<button type="button" class="btn fill" data-rx="x">닫기 <span class="kb">Enter</span></button>';
      else if (C.v === 'p') {
        last = nextNew(C.si) < 0; dead = !live(s); n = unheard(s);
        C.sts.forEach(function (x) { m = Math.max(m, x.lines.length); });
        t = rowsOf(s, true).length ? (n ? '안 들은 ' + n + '개도 «좋아요»로' : (s.lines.some(function (l) { return l.fl; }) ? '나머지 좋아요' : '모두 좋아요')) + (last ? ' · 끝' : ' · 다음 학생') : (last ? '끝' : '다음 학생');
        h = (dead ? '' : '<button type="button" class="btn pp" data-rx="sp"><span class="rxt-pt"></span> <span class="kb">Space</span></button>' + seg('r', '속도', RATES.map(function (x) { return [x, x + '배']; }), C.rate) +
          '<label class="rxt-sk"><input type="checkbox" data-rx="k"' + (C.skip ? ' checked' : '') + '>조용한 데 건너뛰기</label>') + (failed().length ? '<button type="button" class="btn" data-rx="sv">저장 다시 하기</button>' : '') + '<span class="sp"></span>' + zb +
          '<button type="button" class="btn fill" data-rx="go"><span class="rxt-go"' + (dead ? '' : ' data-w="안 들은 ' + str(m).replace(/[0-9]/g, '8') + '개도 «좋아요»로 · 다음 학생"') + '></span> <span class="kb">Enter</span></button><p class="rxt-nt" role="status"></p>';
      } else h = '';
      if (html(f, h) && fo) { a = f.querySelector('[data-rx="' + fo + '"]' + (fo === 'r' ? '.on' : '')); if (a) { try { a.focus(); } catch (e) { /* 없음 */ } } }
      text('.rxt-go', t); text('.rxt-pt', C.pl ? '멈춤' : '듣기'); text('.rxt-zt', backT());
      g = $q('.rxt-z .btn'); if (g) g.style.visibility = undo.length ? '' : 'hidden';
      say(C.note, noteBad, C.nb);
      sub();
    }
    function text(q, t) { var e = $q(q); if (e && e.textContent !== t) e.textContent = t; }
    function noneHtml(tag) { return '<' + tag + '>안 낸 학생 ' + C.none.length + '명</' + tag + '><p class="nm">' + C.none.map(function (x) { return esc(x.name); }).join(' · ') + '</p>'; }
    function endHtml() {
      var n = 0, g = 0, bad = 0, a = worst(C.sts, 5), h, ng = [];
      C.sts.forEach(function (s) {
        var c = count(s);
        g += c.ag; bad += c.nw;
        if (s.sv === 'fail') ng.push(s.name); else if (!c.nw) n += 1;
      });
      h = '<div class="rxt-end"><h3>' + n + '명 확인</h3>' + (g ? '<p>«다시» ' + g + '개는 까닭과 함께 그 학생 화면에 떠요</p>' : (n ? '<p>모두 «좋아요»로 표시했어요</p>' : ''));
      if (ng.length) h += '<p class="ng">' + esc(ng.join(' · ')) + ' 확인을 저장하지 못했어요</p>';
      if (bad && !ng.length) h += '<p>새 녹음 ' + bad + '개는 받지 못해서 남겨 뒀어요</p>';
      if (a.length) {
        h += '<h4>다시 말할 ' + (vo() ? '어휘' : '문장') + '</h4><ul>' + a.map(function (x) {
          return '<li><div><b>' + x.no + '</b>' + esc(x.kind === 'vo' ? str(x.it.w) + ' — ' + str(x.it.m) : L.sayText(x.it.e)) + '</div><span>' + esc(kindN(x.kind) + ' · ' + (x.n > 3 ? x.who[0] + ' 외 ' + (x.n - 1) + '명' : x.who.join(', ')) + (x.why ? ' · ' + whyN(x.kind, x.why) : '')) + '</span></li>';
        }).join('') + '</ul>';
      }
      return h + (C.none.length ? noneHtml('h4') : '') + '</div>';
    }
    function paint() {
      var m, one = !C.sts.length;
      host.innerHTML = '<div class="dh rxt-hd"><div class="dt"><h2 id="sd-t">' + esc('녹음 듣기 · ' + o.set.title) + '</h2><p class="mut rxt-sub"></p></div>' +
        (one ? '' : fews()) +
        '<button type="button" class="x" data-act="sdClose" aria-label="닫기">×</button></div>' +
        '<div class="rxt-b' + (one ? ' one' : '') + '">' + (one ? '' : '<nav class="rxt-s" aria-label="학생"></nav>') + '<div class="rxt-m"></div></div><div class="rxt-f"></div>';
      m = $q('.rxt-m');
      if (C.v === 'w') m.innerHTML = '<p class="mut" role="status">녹음을 불러오는 중이에요</p>';
      else if (C.v === 'x') m.innerHTML = '<p class="mut" role="alert">' + esc('녹음을 불러오지 못했어요. ' + C.er) + '</p><p><button type="button" class="btn" data-rx="ld">다시 불러오기</button></p>';
      else if (C.v === 'e') m.innerHTML = endHtml();
      else if (C.v === 'n') m.innerHTML = '<div class="rxt-end">' + (C.none.length ? noneHtml('h3') : '<p>아직 낸 녹음이 없어요</p>') + '</div>';
      else lines(true);
      list(); foot();
    }
    function focus() { try { host.focus({ preventScroll: true }); } catch (e) { /* 없음 */ } }

    /* ---- 누름 · 글쇠 */
    function toggle() {
      var l;
      if (C.pl) {
        if (gapT) { clearTimeout(gapT); gapT = 0; C.gap = true; }
        else if (C.ld) { l = C.ms; halt(); C.at = l; }
        else P.pause();
        C.pl = false; foot();
        return;
      }
      say('');
      if (C.gap) { C.gap = false; next(); return; }
      if (!C.fin && P.resume()) { C.pl = true; foot(); return; }
      hear(C.li, C.fin ? 0 : C.at);
    }
    function onClick(ev) {
      var e = ev.target, a, i, l, r;
      while (e && e !== host && !(e.getAttribute && e.getAttribute('data-rx'))) e = e.parentNode;
      if (!e || e === host) return;
      a = e.getAttribute('data-rx'); i = +e.getAttribute('data-i');
      if (a === 'k') return;   /* 네모 칸 = change */
      if (a === 's') open(i, true);
      else if (a === 'none') { if (C.v === 'p') leave(); halt(); C.v = 'n'; paint(); }
      else if (a === 'bk') show(C.si, C.li);
      else if (a === 'w') {
        l = stu().lines[i]; r = e.getBoundingClientRect();
        if (l && l.live) { say(''); hear(i, Math.max(0, Math.min(0.98, (ev.clientX - r.left) / Math.max(1, r.width))) * (+l.r.ms || 0)); }
      } else if (a === 'p' || a === 're') { say(''); hear(i, 0); }
      else if (a === 'l') { if (i !== C.li) { say(''); hear(i, 0); } }
      else if (a === 'b') chunk(i, +e.getAttribute('data-n'));
      else if (a === 'y') mark(+e.getAttribute('data-n'), C.li);
      else if (a === 'r') { C.rate = +e.getAttribute('data-n'); lsPut('lec-rxt-rate', String(C.rate)); P.rate(C.rate); foot(); }
      else if (a === 'few') few(e.getAttribute('data-n') === '1');
      else if (a === 'sp') toggle();
      else if (a === 'z') back();
      else if (a === 'go') commit();
      else if (a === 'sv') again();
      else if (a === 'ld') load();
      else if (a === 'x') { if (!quick()) o.close(); return; }
      /* 마우스로 누른 뒤에는 초점을 서랍으로 → Space · Enter 가 늘 듣기 · 다음 학생(글쇠로 누른 단추는 초점 그대로) */
      if (ev.detail > 0 || !host.contains(w.document.activeElement)) focus();
    }
    function few(on) {
      var b = $q('.rxt-hd .rxt-seg');
      if (on === C.few) return;
      C.few = on; lsPut('lec-rxt-few', on ? '1' : '0');
      if (b) b.outerHTML = fews();
      if (C.v === 'p') {
        C.q = queue(stu(), on);
        C.wrap = !on;   /* 골라 듣다 «모두»로 = 건너뛴 문장도 위에서부터 이어 들음 */
        if (C.fin && to() >= 0) { say(''); hear(to(), 0); return; }
        lines(false); foot(); ahead();
      }
      sub();
    }
    function onChange(ev) {
      if (!ev.target || ev.target.getAttribute('data-rx') !== 'k') return;
      C.skip = !!ev.target.checked; lsPut('lec-rxt-skip', C.skip ? '1' : '0');
      if (C.pl && !gapT) hear(C.li, C.ms); else if (!C.pl && !C.gap && !C.fin) { P.stop(); C.at = C.ms; }   /* 멈춘 자리는 그대로 */
      sub(); focus();
    }
    /* 서랍이 열린 동안의 글쇠(class-admin 이 넘김) · 돌려줌 참 = 우리가 씀 */
    function key(ev) {
      var k = keyOf(ev), t = ev.target, tag = t && t.tagName, btn = (tag === 'BUTTON' || tag === 'A') && host.contains(t);
      if (!k || C.v === 'w' || /^(TEXTAREA|SELECT)$/.test(tag || '') || (tag === 'INPUT' && (t.type !== 'checkbox' || k === 'sp'))) return false;
      if (k === 'en' && btn && !/^(go|x)$/.test(str(t.getAttribute('data-rx')))) return false;   /* Tab 으로 고른 단추의 Enter 는 그 단추 몫 */
      if (C.v === 'x') { if (k !== 'en') return false; ev.preventDefault(); load(); return true; }
      if (C.v !== 'p' && !/^(up|dn|en|z)$/.test(k)) return false;
      ev.preventDefault();
      if (ev.repeat && !/^(lt|rt|up|dn)$/.test(k)) return true;
      if (k === 'sp') toggle();
      else if (k === 'lt') step(-1);
      else if (k === 'rt') step(1);
      else if (k === 'up') hop(-1);
      else if (k === 'dn') hop(1);
      else if (k === 'z') back();
      else if (k === 'en') {
        if (C.v === 'p') commit();
        else if (C.v === 'n') { if (C.sts.length) show(C.si, C.li); }
        else if (!quick()) o.close();
      } else if (k.charAt(0) === 'b') chunk(target(), +k.charAt(1) - 1);
      else mark(+k, just() >= 0 ? just() : C.li);
      return true;
    }
    /* 닫기: 바꾼 표시만 마저 저장하고 치움 · 돌려줌 = 저장이 다 끝나면 풀리는 약속(참 = 바뀐 것이 있음 → 목록을 다시 읽음) */
    function close() {
      if (!alive) return Promise.resolve(false);
      if (C.v === 'p') leave();
      halt();
      again();
      alive = false;
      host.removeEventListener('click', onClick);
      host.removeEventListener('change', onChange);
      settle.push(function () { w.removeEventListener('beforeunload', ask); });
      host.className = host.className.replace(/\s*\brxt\b/g, '');
      try { P.au.removeAttribute('src'); P.au.load(); } catch (e) { /* 없음 */ }
      return new Promise(function (ok) { settle.push(function () { ok(sent); }); if (!busy && !jobs.length) pump(); });
    }
    load();
    return { key: key, close: close, state: function () { return C; }, player: P, saving: function () { return busy || jobs.length > 0; } };
  }

  w.LecRecT = { create: create, plan: plan, planAt: planAt, planLen: planLen, spoke: spoke, isShort: isShort, lead: lead, build: build, count: count,
    queue: queue, rowsOf: rowsOf, unheard: unheard, worst: worst, leftMs: leftMs, keyOf: keyOf, grab: grab, Player: Player, REST: REST, HOLD: HOLD, LATE: LATE, LOT: LOT };
})(window);
