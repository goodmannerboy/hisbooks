/* RX1(2026-12-26) 말하기 무대 · 학생 화면이 말하기 종류가 켜진 묶음을 열 때만 늦게 읽음(class.html rxGet)
   입해석 ih · 쉐도잉 sh · 영어로 말하기 en · 어휘 말하기 vo — 시작 한 번 → 문장마다 저절로 이어짐 → 제출 한 번 → 정답과 견주기
   짜임: 1 셈(순수 함수 · 시험이 그대로 부름) · 2 폰에 담기(IndexedDB) · 3 마이크 · 4 목소리 줄 그리기 · 5 화면
   부르는 쪽이 주는 것(opt) — 이 파일은 class.html 의 안쪽 이름을 모름
     api Lec(rxSend · setItems(낸 문항의 때를 다시 물음) · rxPairs · koText · rxWave · rxUnwave · rxWhy · RX · rxOrder · RX_R · sayText · sayParts · recMime · recBase · lsGet · lsSet)
     key 학생 열쇠 · set {id, kind, title} · items · rx {kinds, ks, st} · kind 먼저 고를 종류 · back 머리 왼쪽 글
     say {none(), stop(), prime(), one(글, 끝(ms), 막힘(), 소식(이름, 글자 자리)), rate(), setRate(v), rates [[값, 글]]} · sess(꼴) 아이폰 소리 길
     tx {rec 녹음 글, err(까닭) 보내기 실패 글, deny() 허락하는 길, os() } · out() 카톡 밖으로 · hold(±1) 보내는 중
     on {close(), drill()|null, dirty(), gone(답) → true 면 이 화면을 떠남} */
(function (w) {
  'use strict';

  var d = w.document;

  /* ================================================================ 1 셈 */
  var HOLD = {   /* 말한 시간 ÷ 예상 → 기다리는 조용함(ms): [0.45 미만, 0.8 미만, 그 위] */
    ih: [4000, 2400, 1500], en: [4000, 2400, 1500], sh: [2400, 1600, 1100], vo: [2200, 1400, 900]
  };
  var LEAD = 600, THINK = 3500, SLOW = 2400, REST = 900, SHORT = 350, ONSET = 120, GAP = 300, STEP = 50, CAP = 45000;
  var THR = [[0.008, 3], [0.005, 2.2], [0.003, 1.6]], THR_MAX = 0.05;   /* 두 번 · 세 번 못 들으면 문턱을 낮춤(작게 말하는 학생) · 시끄러운 방에서도 목소리보다 높아지지 않게 위를 막음 */

  function str(v) { return v == null ? '' : String(v); }
  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
  function words(s) { s = str(s).replace(/^\s+|\s+$/g, ''); return s ? s.split(/\s+/) : []; }
  /* 말의 크기: 입해석 = 우리말 글자 · 그 밖 = 영어 낱말 */
  function units(kind, x) { return kind === 'ih' ? str(x.t).replace(/\s+/g, '').length : words(x.e).length; }
  /* 예상 시간(ms) · x = {e 영어(«/» 뺀 것) · t 해석(«/» 뺀 것) · w 어휘 · m 뜻}
     R = 이 판의 앞 문장들에서 잰 «말한 시간 ÷ 글자(낱말)»(첫 문장은 없음 → 느린 학생에 맞춘 값 · 셈은 pace) · flow = 이 판에서 0.9초 넘게 쉰 적이 없음 → 빠른 학생까지 따라감 · nat = 쉐도잉의 폰 목소리가 정말 걸린 시간 */
  var PACE = { ih: [230, 170, 320, 110], en: [520, 380, 700, 260] };   /* 첫 문장 · 가장 작게 · 가장 크게 · 쉰 적 없는 학생의 가장 작게 */
  function expMs(kind, x, R, nat, flow) {
    var p = PACE[kind];
    if (kind === 'vo') return 250 + str(x.w).replace(/[^A-Za-z]/g, '').length * 70 + str(x.m).split(/[,;\/]/)[0].replace(/\s+/g, '').length * 150;
    return Math.max(600, p ? units(kind, x) * (R > 0 ? clamp(R, flow ? p[3] : p[1], p[2]) : p[0]) : Math.max(units(kind, x) * 380, +nat || 0));
  }
  /* rs = 앞 문장마다의 빠르기 · rest = 이 판에서 한 문장 안에 0.9초 넘게 쉰 적이 있음: 있으면 가장 느린 값, 없으면 평균 */
  function pace(rs, rest) {
    var i, n = rs ? rs.length : 0, s = 0, m = 0;
    for (i = 0; i < n; i += 1) { s += rs[i]; m = Math.max(m, rs[i]); }
    return n ? (rest ? m : s / n) : 0;
  }
  /* n = 말한 구간 수 · 어휘: 한 번에 짧게(예상의 85% 미만) 말함 = 낱말만 읽고 뜻을 생각하는 틈 → 넉넉히 */
  function holdMs(kind, spoken, exp, n) {
    var a = HOLD[kind] || HOLD.ih, r = exp > 0 ? spoken / exp : 1;
    if (kind === 'vo' && !(n >= 2) && r < 0.85) return THINK;
    return r < 0.45 ? a[0] : (r < 0.8 ? a[1] : a[2]);
  }
  /* 말 시작 · 끝 판단: 시간(ms)과 소리 크기(0~1)만 받음 */
  function vadNew(o) {
    o = o || {};
    return { kind: o.kind || 'ih', exp: +o.exp || 0, fst: !!o.fst, fail: clamp(+o.fail || 0, 0, 2), base: clamp(+o.base || 0.002, 0.0004, 0.05),
      t0: null, t: 0, on: false, hi: false, cand: null, cl: 0, segs: [], last: 0, first: null, spoken: 0, win: [], lev: [], pre: null, p: 0 };
  }
  /* 말이 멎었을 때 · 틈의 소리가 시끄러운 곳(교실)에서만: 그 문장의 큰 목소리에 견줘 훨씬 작은 소리(옆 사람 말)를 말한 구간에서 걷어 냄
     조용한 곳에서는 안 함 — 여린 첫 음절 · 끝 음절이 깎임(진짜 말소리 파일로 잰 값: 틈 0.006 · 목소리의 0.22) */
  function vadClean(v) {
    var a = [], b = [], i, th, f = -1, pre = null, c = -1, z = 0, L = v.lev, o = [];
    for (i = L.length - 1; i >= 0 && L[i][0] > v.last; i -= 1) a.push(L[i][1]);
    a.sort(function (x, y) { return x - y; });
    if (!a.length || a[a.length >> 1] <= 0.006) return;
    th = vadThr(v) * 0.7;
    for (i = 0; i < L.length; i += 1) { if (L[i][1] >= th) b.push(L[i][1]); }
    b.sort(function (x, y) { return x - y; });
    if (!b.length) return;
    th = Math.max(th, b[Math.floor(b.length * 0.9)] * 0.22);
    /* 진짜 목소리가 처음 이어지는 자리(앞의 짧은 음절은 vadPush 와 같은 규칙) → 그 앞을 걷어 냄 · 끝은 안 건드림(여린 끝 음절이 깎임) */
    for (i = 0; i < L.length && f < 0; i += 1) {
      if (L[i][1] >= th) { if (c < 0) c = i; z = i; if (L[z][0] - L[c][0] >= 100) f = pre && L[c][0] - pre[1] < GAP ? pre[0] : L[c][0]; } else if (c >= 0 && L[i][0] - L[z][0] > 60) { if (L[z][0] - L[c][0] >= 20) pre = [pre && L[c][0] - pre[1] < GAP ? pre[0] : L[c][0], L[z][0]]; c = -1; }
    }
    if (f < 0) return;
    for (i = 0; i < v.segs.length; i += 1) { if (v.segs[i][1] > f) o.push([Math.max(f, v.segs[i][0]), v.segs[i][1]]); }
    if (o.length) { v.segs = o; v.first = o[0][0]; }
  }
  function vadThr(v) { var a = THR[v.fail]; return Math.min(THR_MAX, Math.max(a[0], v.base * a[1])); }
  function vadPush(v, t, r) {
    var dt, thr = vadThr(v), i, m, s;
    if (v.t0 === null) { v.t0 = t; v.t = t; }
    dt = Math.min(200, t - v.t); v.t = t;
    v.hi = r >= (v.on ? thr * 0.7 : thr);
    if (!v.hi && v.cand === null) v.base = clamp(v.base + (r - v.base) * Math.min(1, dt / 1500), 0.0004, 0.05);
    /* 방이 갑자기 시끄러워짐(문턱을 늘 넘음): 3초 동안의 가장 작은 소리까지는 바탕으로 봄 */
    v.win.push([t, r]); v.lev.push([t, r]);
    while (v.win.length && t - v.win[0][0] > 3000) v.win.shift();
    if (t - v.t0 > 3000) {
      m = 1;
      for (i = 0; i < v.win.length; i += 1) { if (v.win[i][1] < m) m = v.win[i][1]; }
      if (m > v.base) v.base = Math.min(0.05, v.base + (m - v.base) * Math.min(1, dt / 500));
    }
    s = v.segs.length ? v.segs[v.segs.length - 1] : null;
    if (v.on) {
      if (v.hi) { v.last = t; s[1] = t; } else if (t - v.last >= GAP) { v.on = false; vadClean(v); }
    } else if (v.hi) {
      if (v.cand === null) v.cand = t;
      v.cl = t;
      if (t - v.cand >= ONSET) {
        v.on = true; v.last = t;
        if (v.pre && v.cand - v.pre[1] < GAP) v.cand = v.pre[0];   /* 바로 앞에 뚝 떨어진 짧은 첫 음절 */
        v.pre = null;
        if (v.first === null) v.first = v.cand;
        if (s && v.cand - s[1] < GAP) s[1] = t; else v.segs.push([v.cand, t]);
        v.cand = null;
      }
    } else if (v.cand !== null && t - v.cl > 60) { if (v.cl - v.cand >= 20) v.pre = [v.pre && v.cand - v.pre[1] < GAP ? v.pre[0] : v.cand, v.cl]; v.cand = null; }
    v.spoken = 0;
    for (i = 0; i < v.segs.length; i += 1) v.spoken += v.segs[i][1] - v.segs[i][0];
    return v;
  }
  /* 이 문장을 생각하며 말하는 중인지(0.9초 넘게 쉬었다 이은 적이 있음) = 다 말한 것처럼 보여도 조금 더 기다림 */
  function vadSlow(v) {
    var i;
    for (i = 1; i < v.segs.length; i += 1) { if (v.segs[i][0] - v.segs[i - 1][1] > REST) return true; }
    return false;
  }
  /* 지금 무엇을 할지: act '' · hint(소리 없음 6초) · stall(15초) · short(너무 짧은 소리 뒤 조용) · next(넘김) · soon(40초) · cap(45초) · p = 단추가 찬 만큼 0~1 */
  function vadAct(v, auto) {
    var el = v.t0 === null ? 0 : v.t - v.t0, q = v.first === null ? 0 : v.t - v.last, need, act = '';
    if (el >= CAP) return { act: 'cap', p: v.p, quiet: q };
    if (v.first === null) { v.p = 0; return { act: el >= 15000 ? 'stall' : (el >= 6000 ? 'hint' : ''), p: 0, quiet: 0 }; }
    if (v.spoken < SHORT) { v.p = 0; return { act: !v.on && v.cand === null && q >= (v.kind === 'vo' ? THINK : 1200) ? 'short' : '', p: 0, quiet: q }; }   /* 어휘: 짧은 낱말(0.3초)만 읽고 뜻을 생각하는 틈일 수 있음 */
    if (v.on && v.hi) v.p = 0;
    else if (auto && v.cand === null) {
      need = holdMs(v.kind, v.spoken, v.exp, v.segs.length);
      if ((v.kind === 'ih' || v.kind === 'en') && need < SLOW && (v.fst || vadSlow(v))) need = SLOW;   /* 첫 두 문장 = 이 학생의 빠르기를 아직 잘 모름 */
      v.p = q <= LEAD ? 0 : Math.min(1, (q - LEAD) / (need - LEAD));
      if (v.p >= 1) act = 'next';
    }
    if (!auto) v.p = 0;
    if (!act && el >= 40000) act = 'soon';
    return { act: act, p: v.p, quiet: q };
  }
  /* 소리 크기 → 줄 높이 0~1(바탕보다 6dB 위부터 · 귀에 들리는 만큼 = dB) */
  function toH(r, base) {
    var f = Math.max(-54, 20 * Math.log(Math.max(1e-6, base || 0)) / Math.LN10 + 6);
    if (f > -24) f = -24;
    return 0.92 * Math.pow(clamp((20 * Math.log(Math.max(1e-6, r)) / Math.LN10 - f) / (-11 - f), 0, 1), 1.6);   /* 천장에 차지 않고 음절의 높낮이가 보이게 벌림 */
  }
  /* 학생 열쇠의 짧은 셈값(FNV-1a 32) */
  function fp(s) {
    var h = 2166136261, i;
    s = str(s);
    for (i = 0; i < s.length; i += 1) {
      h = (h ^ s.charCodeAt(i)) >>> 0;
      h = (h + (h << 1) + (h << 4) + (h << 7) + (h << 8) + (h << 24)) >>> 0;
    }
    return h.toString(16);
  }
  function mmss(ms) { var s = Math.max(1, Math.round(ms / 1000)); return Math.floor(s / 60) + ':' + (s % 60 < 10 ? '0' : '') + (s % 60); }
  function sec1(ms) { return (Math.round(ms / 100) / 10).toFixed(1); }

  /* ================================================================ 2 폰에 담기: IndexedDB lec-rx · 안 되면 메모리(화면을 닫을 때까지) */
  var DB = null, DBP = null, MEM = {}, WEEK = 6048e5;
  function dbOpen() {
    if (DBP) return DBP;
    DBP = new Promise(function (ok) {
      var q, fin = false;
      function end(v) { if (!fin) { fin = true; DB = v; ok(v); } else if (v) DB = v; }
      try {
        q = w.indexedDB.open('lec-rx', 1);
        q.onupgradeneeded = function () { try { q.result.createObjectStore('r', { keyPath: 'id' }); } catch (e) { /* 있음 */ } };
        q.onsuccess = function () { q.result.onversionchange = function () { try { q.result.close(); } catch (e) { /* 없음 */ } DB = null; DBP = null; }; end(q.result); };
        q.onerror = q.onblocked = function () { end(null); };
      } catch (e) { end(null); }
      setTimeout(function () { end(null); }, 1500);   /* 답이 안 오는 폰이 있음 */
    });
    return DBP;
  }
  function dbDo(mode, f) {   /* f(store) → 요청 · 답 = Promise(결과 | null) */
    return dbOpen().then(function () {
      return new Promise(function (ok) {
        var tx, rq;
        if (!DB) { ok(null); return; }
        try {
          tx = DB.transaction('r', mode); rq = f(tx.objectStore('r'));
          tx.oncomplete = function () { ok(rq && 'result' in rq ? rq.result : true); };
          tx.onerror = tx.onabort = function () { ok(null); };
        } catch (e) { ok(null); }
      });
    });
  }
  function keep(r) {   /* 답 null = 폰에 못 담음(메모리뿐) · kp 는 화면을 다시 열 때도 알게 기록에도 적음 */
    MEM[r.id] = r; delete r.kp;
    return dbDo('readwrite', function (s) { return s.put(r); }).then(function (y) { r.kp = y !== null; return y; });
  }
  /* 이 화면을 닫아도 남는 것: SENT[id] = 낸 문항의 그 전 서버 때들(부르는 쪽이 내기 전에 읽은 상태를 주면 알아봄) · JOBS[pre] = 보내는 중 */
  var SENT = {}, JOBS = {};
  function drop(id) { delete MEM[id]; return dbDo('readwrite', function (s) { return s['delete'](id); }); }
  function saved(pre) {   /* 이 학생 · 이 묶음의 것만 · 7일 지난 것은 누구 것이든 지움 */
    return dbDo('readonly', function (s) { return s.getAll(); }).then(function (a) {
      var o = {}, i, r;
      a = Array.isArray(a) ? a : [];
      for (i = 0; i < a.length; i += 1) {
        r = a[i];
        if (!r || !(Date.now() - r.at < WEEK)) { if (r) drop(r.id); continue; }
        if (str(r.id).indexOf(pre) === 0) o[r.id] = r;
      }
      for (i in MEM) { if (MEM.hasOwnProperty(i) && i.indexOf(pre) === 0) o[i] = MEM[i]; }
      return o;
    });
  }
  function toBuf(b) {
    return new Promise(function (ok) {
      var f;
      try { f = new w.FileReader(); f.onload = function () { ok(f.result); }; f.onerror = function () { ok(null); }; f.readAsArrayBuffer(b); } catch (e) { ok(null); }
    });
  }

  /* ================================================================ 3 마이크 */
  function now() { return w.performance && performance.now ? performance.now() : Date.now(); }
  function Mic(o) { this.o = o; this.ac = null; this.st = null; this.src = null; this.an = null; this.buf = null; this.gen = 0; }
  /* 누름 안에서 부름(아이폰은 누름 밖에서 소리 셈을 못 엶) */
  Mic.prototype.wake = function () {
    var AC = w.AudioContext || w.webkitAudioContext, p;
    try {
      if (!this.ac && AC) this.ac = new AC();
      if (this.ac && this.ac.state !== 'running') { p = this.ac.resume(); if (p && p.then) p.then(null, function () { /* 없음 */ }); }
    } catch (e) { this.ac = null; }
  };
  Mic.prototype.open = function (ok, no) {
    var me = this, my, md = w.navigator.mediaDevices;
    me.close(true);
    my = me.gen;
    me.o.sess('play-and-record');
    function ask(c, last) {
      var p;
      try { p = md.getUserMedia({ audio: c }); } catch (e) { p = null; }
      if (!p || !p.then) { no({ name: 'NotSupportedError' }); return; }
      p.then(function (st) {
        if (my !== me.gen) { stopAll(st); return; }   /* 허락 창이 뜬 사이 닫음 */
        me.take(st, my);
        ok();
      }, function (e) {
        var n = str(e && e.name);
        if (my !== me.gen) return;
        if (!last && !/^(NotAllowed|PermissionDenied|Security)Error$/.test(n)) { ask(true, true); return; }
        me.o.sess('playback');
        no(e);
      });
    }
    ask({ echoCancellation: false, noiseSuppression: false, autoGainControl: false }, false);
  };
  Mic.prototype.take = function (st, my) {
    var me = this, tr = st.getAudioTracks()[0];
    me.st = st; me.at = now(); me.gate = false; me.z0 = 0; me.zn = 0;
    function gone() { if (my === me.gen) me.o.lost('track'); }
    if (tr) {
      tr.onended = gone;
      tr.onmute = function () { setTimeout(function () { if (my === me.gen && tr.muted) gone(); }, 400); };   /* 켜자마자 잠깐 꺼졌다 켜지는 폰이 있음 */
    }
    if (!me.ac) return;
    try {
      me.src = me.ac.createMediaStreamSource(st);
      me.an = me.ac.createAnalyser(); me.an.fftSize = 1024; me.an.smoothingTimeConstant = 0;
      me.src.connect(me.an);
      me.buf = me.an.getFloatTimeDomainData ? new Float32Array(1024) : new Uint8Array(1024);
    } catch (e) { me.an = null; }
  };
  /* 지금 소리 크기(RMS) · −1 = 못 잼 */
  Mic.prototype.level = function () {
    var a = this.an, b = this.buf, s = 0, i, x;
    if (!a || !this.ac || this.ac.state !== 'running') return -1;
    if (a.getFloatTimeDomainData) { a.getFloatTimeDomainData(b); for (i = 0; i < 1024; i += 1) s += b[i] * b[i]; } else {
      a.getByteTimeDomainData(b); for (i = 0; i < 1024; i += 1) { x = (b[i] - 128) / 128; s += x * x; }
    }
    return Math.sqrt(s / 1024);
  };
  /* 소리 값이 꼭 0 으로 이어짐 = 마이크가 죽음(아이폰) · 조용하면 0 을 내보내는 폰은 0 뒤에 소리가 돌아온 적이 있으므로(gate) 죽었다고 보지 않음 */
  Mic.prototype.dead = function (r, t) {
    if (r !== 0) { if (this.z0 && t - this.z0 > 150 && this.z0 - this.at > 400) this.gate = true; this.z0 = 0; return false; }   /* 마이크를 막 켠 때의 0 은 켜지는 틈일 뿐 */
    if (!this.z0) this.z0 = t;
    return !this.gate && t - this.z0 >= 2000;
  };
  Mic.prototype.alive = function () { var t = this.st && this.st.getAudioTracks()[0]; return !!t && t.readyState !== 'ended'; };
  Mic.prototype.close = function (quiet) {
    var st = this.st, tr = st && st.getAudioTracks ? st.getAudioTracks()[0] : null;
    this.gen += 1;
    if (tr) { tr.onended = null; tr.onmute = null; }
    if (this.src) { try { this.src.disconnect(); } catch (e) { /* 없음 */ } }
    stopAll(st);
    this.st = null; this.src = null; this.an = null;
    if (!quiet) this.o.sess('playback');
  };
  Mic.prototype.end = function () {
    this.close();
    if (this.ac) { try { this.ac.close(); } catch (e) { /* 없음 */ } }
    this.ac = null;
  };
  function stopAll(st) { var a, i; try { a = st ? st.getTracks() : []; for (i = 0; i < a.length; i += 1) a[i].stop(); } catch (e) { /* 없음 */ } }
  /* 문장 하나 = 녹음기 하나 · go = 정말 담기 시작한 때 · 답 null = 이 폰은 안 됨 */
  Mic.prototype.rec = function (api, go, bad) {
    var MR = w.MediaRecorder, c = { mr: null, parts: [], t0: 0, dead: false, off: false, done: null, mime: '' }, m = api.recMime(MR) || '';
    try { c.mr = new MR(this.st, m ? { mimeType: m, audioBitsPerSecond: 32000 } : { audioBitsPerSecond: 32000 }); } catch (e) {
      try { c.mr = new MR(this.st); } catch (e1) { return null; }
    }
    function start() { if (c.t0 || c.dead || c.off) return; c.t0 = now(); go(c); }
    c.mime = m;
    c.mr.ondataavailable = function (e) { if (e && e.data && e.data.size) c.parts.push(e.data); };
    c.mr.onstart = start;
    c.mr.onerror = function () { if (!c.dead && !c.done) bad(); };
    c.mr.onstop = function () { c.off = true; if (c.done) c.done(); };
    try { c.mr.start(); } catch (e2) { return null; }
    setTimeout(start, 700);   /* start 소식이 안 오는 폰 */
    return c;
  };
  function recEnd(c, tail, cb) {
    var fin = false, to;
    c.done = function () {
      var b = null, t = str(c.mr.mimeType || c.mime);
      if (fin) return;
      fin = true; clearTimeout(to);
      try { b = new w.Blob(c.parts, t ? { type: t } : {}); } catch (e) { b = null; }
      cb(b && b.size ? b : null, t);
    };
    function stop() { if (c.off || c.mr.state === 'inactive') { c.done(); return; } try { c.mr.stop(); } catch (e) { c.done(); } }
    to = setTimeout(function () { if (c.done) c.done(); }, tail + 2500);
    if (tail) setTimeout(stop, tail); else stop();
  }
  function recKill(c) { if (!c) return; c.dead = true; c.done = null; try { if (c.mr.state !== 'inactive') c.mr.stop(); } catch (e) { /* 없음 */ } }

  /* ================================================================ 4 그리기 */
  var GOLD = '#E7D3A0', GRAY = '#8FA196';
  function fitCv(c) {   /* 기기 배율에 맞춤 → {g, w, h} */
    var r = Math.min(3, w.devicePixelRatio || 1), W = c.clientWidth, H = c.clientHeight, g;
    if (c.width !== Math.round(W * r) || c.height !== Math.round(H * r)) { c.width = Math.round(W * r); c.height = Math.round(H * r); }
    g = c.getContext('2d');
    g.setTransform(r, 0, 0, r, 0, 0);
    g.clearRect(0, 0, W, H);
    return { g: g, w: W, h: H };
  }
  /* 담긴 줄(0~1 배열)을 칸에 가득 */
  function drawLv(c, lv, col) {
    var o = fitCv(c), g = o.g, n = Math.max(1, Math.floor((o.w - 2) / (o.w < 90 ? 4 : 5))), i, j, a, b, v, bw = o.w < 90 ? 2 : 3, p = (o.w - bw) / Math.max(1, n - 1), y;
    if (!lv || !lv.length || o.w < 4) return;
    g.strokeStyle = col; g.lineWidth = bw; g.lineCap = 'round';
    g.beginPath();
    for (i = 0; i < n; i += 1) {
      a = Math.floor(i * lv.length / n); b = Math.max(a + 1, Math.floor((i + 1) * lv.length / n)); v = 0;
      for (j = a; j < b && j < lv.length; j += 1) v = Math.max(v, lv[j]);
      y = Math.max(0.01, v * (o.h - bw) / 2);
      g.moveTo(bw / 2 + i * p, o.h / 2 - y); g.lineTo(bw / 2 + i * p, o.h / 2 + y);
    }
    g.stroke();
  }
  /* 말하는 중의 줄: lv = 50ms 마다의 높이 · vi = 보이기 시작한 칸 · t = 지금 칸(소수) · 칸이 차면 촘촘해지다가 둘씩 합쳐 다시 굵어짐 · 답 = 끝 점의 x */
  var LV = { grp: 1, was: 1, at: 0 };
  function drawLive(c, lv, vi, t, al, still, T, bare, ink) {   /* bare = 멈춤: 줄만 · ink = 녹음이 열린 뒤 지난 ms(음수 = 아직: 회색 점) · 없으면 늘 켜진 점 */
    var o = fitCv(c), g = o.g, pad = 20, W = o.w - pad * 2, mid = o.h / 2, n = vi === null ? 0 : Math.max(0, t - vi), G = 1, x = pad, r, mix, k;
    g.lineCap = 'round';
    g.strokeStyle = 'rgba(243,241,234,.16)'; g.lineWidth = 1;
    g.beginPath(); g.moveTo(pad, mid); g.lineTo(o.w - pad, mid); g.stroke();
    if (n > 0) {
      while (W / (n / G) < 2.6) G *= 2;
      if (G !== LV.grp) { LV.was = LV.grp; LV.grp = G; LV.at = T; }
      mix = still ? 1 : clamp((T - LV.at) / 360, 0, 1);
      if (mix < 1 && LV.was < G) { bars(LV.was, 1 - mix); bars(G, mix); } else bars(G, 1);
      x = pad + Math.min(W, n * Math.min(5, W / n));
    } else LV.grp = 1;
    function bars(k, a) {
      var pi = Math.min(5, W / (n / k)), bw = clamp(pi * 0.6, 1.4, 3), i, j, v, m = Math.ceil(n / k), age, y;
      g.globalAlpha = a * al; g.strokeStyle = GOLD; g.lineWidth = bw;
      g.beginPath();
      for (i = 0; i < m; i += 1) {
        v = 0;
        for (j = 0; j < k; j += 1) v = Math.max(v, lv[Math.floor(vi) + i * k + j] || 0);
        age = still ? 1 : clamp((n - i * k) * STEP / 90, 0, 1);
        y = Math.max(0.01, v * (o.h - 10) / 2 * (0.35 + 0.65 * age));
        g.moveTo(pad + (i + 0.5) * pi, mid - y); g.lineTo(pad + (i + 0.5) * pi, mid + y);
      }
      g.stroke();
      g.globalAlpha = 1;
    }
    if (bare) return x;
    /* 끝 점: 말하기 전에는 천천히 숨 쉼 */
    k = ink == null ? 1 : (ink < 0 ? 0 : (still ? 1 : clamp(ink / 160, 0, 1)));
    r = n > 0 || still ? 3 + k : 3 + k + (k < 1 ? 0 : Math.sin((ink == null ? T : ink - 160) / 2400 * 6.283) * 1.1);
    g.fillStyle = k < 1 ? '#9DA9A0' : GOLD; g.beginPath(); g.arc(x, mid, r, 0, 6.2832); g.fill();
    if (k > 0 && k < 1) { g.globalAlpha = k; g.fillStyle = GOLD; g.fill(); g.globalAlpha = 1; }
    return x;
  }
  function drawRing(c, p) {
    var o = fitCv(c), g = o.g, r = o.w / 2 - 3;
    g.lineWidth = 3; g.lineCap = 'round';
    g.strokeStyle = 'rgba(243,241,234,.16)'; g.beginPath(); g.arc(o.w / 2, o.h / 2, r, 0, 6.2832); g.stroke();
    if (p > 0) { g.strokeStyle = GOLD; g.beginPath(); g.arc(o.w / 2, o.h / 2, r, -1.5708, -1.5708 + 6.2832 * Math.min(1, p)); g.stroke(); }
  }

  /* ================================================================ 5 화면 */
  var CSS = '#rx{position:fixed;top:0;right:0;bottom:0;left:0;z-index:55;background:#0D241A;color:#F3F1EA;font-family:"Pretendard",-apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo","Malgun Gothic",sans-serif;font-size:16px;line-height:1.45;word-break:keep-all;overflow-wrap:break-word;color-scheme:dark;-webkit-tap-highlight-color:transparent;-webkit-user-select:none;user-select:none;touch-action:manipulation;overflow:hidden;opacity:0;transition:opacity 240ms cubic-bezier(.4,0,.2,1)}' +
    '#rx.in{opacity:1}html.rx-on,html.rx-on body{overflow:hidden}' +
    '#rx *{box-sizing:border-box}#rx p,#rx h1,#rx h2{margin:0}#rx canvas{display:block}#rx [hidden]{display:none!important}' +
    '#rx button{font:inherit;color:inherit;background:none;border:0;padding:0;margin:0;cursor:pointer;text-align:inherit;border-radius:12px}#rx button:focus{outline:0}#rx button:focus-visible,#rx [tabindex]:focus-visible{outline:2px solid #E7D3A0;outline-offset:2px}' +
    '.rx-w{position:absolute;top:0;bottom:0;left:50%;width:100%;max-width:620px;transform:translateX(-50%);display:flex;flex-direction:column;padding:env(safe-area-inset-top) env(safe-area-inset-right) calc(env(safe-area-inset-bottom) + 6px) env(safe-area-inset-left)}' +
    '.rx-h{flex:none;height:56px;display:grid;grid-template-columns:1fr auto 1fr;align-items:center;padding:0 12px 0 8px}' +
    '#rx .rx-bk{justify-self:start;min-width:44px;height:44px;padding:0 10px;font-size:15px;color:#B9C2BB;display:flex;align-items:center;gap:6px;white-space:nowrap}.rx-bk svg{flex:none}' +
    '#rx .rx-ht{font-size:15px;font-weight:600;line-height:1.3;color:#F3F1EA;outline:0}.rx-hr{justify-self:end;display:flex;align-items:center;gap:4px;padding-right:6px;font-size:15px;color:#B9C2BB;font-variant-numeric:tabular-nums;white-space:nowrap}' +
    '#rx .rx-rt{height:44px;min-width:44px;padding:0 4px;font-size:14px;color:#B9C2BB;text-align:center}.rx-rt span{display:block;padding:0 9px;line-height:30px;border:1px solid rgba(255,255,255,.2);border-radius:10px}' +
    '.rx-m{flex:1 1 0;min-height:0;position:relative}' +
    '.rx-s{position:absolute;top:0;right:0;bottom:0;left:0;overflow-y:auto;overflow-x:hidden;-webkit-overflow-scrolling:touch;overscroll-behavior:contain;padding:0 20px;display:flex;flex-direction:column;scrollbar-width:none}.rx-s::-webkit-scrollbar{width:0;height:0}' +
    '.rx-s>div{margin:auto 0;padding:8px 0;width:100%}.rx-s.top>div{margin:0}.rx-s.fly{overflow:visible;-webkit-mask-image:none!important;mask-image:none!important}.rx-s.ov{-webkit-mask-image:linear-gradient(#000 calc(100% - 44px),transparent);mask-image:linear-gradient(#000 calc(100% - 44px),transparent)}.rx-s.ou{-webkit-mask-image:linear-gradient(transparent,#000 20px);mask-image:linear-gradient(transparent,#000 20px)}.rx-s.ov.ou{-webkit-mask-image:linear-gradient(transparent,#000 20px,#000 calc(100% - 44px),transparent);mask-image:linear-gradient(transparent,#000 20px,#000 calc(100% - 44px),transparent)}' +
    /* 문장 */
    '.rx-e{font-weight:600;line-height:1.45;letter-spacing:-.005em}.rx-ko{margin-top:14px!important;font-size:16px;line-height:1.55;color:#B9C2BB}.rx-sl{font-style:normal;font-weight:400;color:#E7D3A0;opacity:.6;padding:0 .12em}' +
    '.rx-u{text-decoration:underline;text-decoration-color:#E7D3A0;text-decoration-thickness:2px;text-underline-offset:7px}.rx-ag{margin-bottom:12px!important;font-size:14px;font-weight:600;color:#E7D3A0}' +
    '.rx-vo{text-align:center;font-weight:600;line-height:1.25;letter-spacing:-.01em}.rx-l{transition:opacity 160ms linear}.rx-lit .rx-l{opacity:.55}.rx-lit .rx-l.pa{opacity:1}.rx-lit .rx-l.on{opacity:1;color:#E7D3A0}' +
    '.rx-rdy{text-align:center;color:#F3F1EA;font-size:20px;font-weight:600}.rx-rdy canvas{width:56px;height:56px;margin:0 auto 18px}' +
    /* 아래 다섯 줄: 시작 · 말하기 · 끝에서 같은 자리 */
    '#rx .rx-c{flex:none;min-height:24px;padding:0 20px;margin:4px 0;font-size:15px;line-height:24px;color:#B9C2BB;text-align:center}#rx .rx-c.big{font-size:17px;font-weight:600;color:#F3F1EA}.rx-c small{display:block;font-size:15px;line-height:22px;color:#F3F1EA}.rx-c .s2{font-size:13px;line-height:20px;color:#B9C2BB}.rx-m .rx-s>div{transition:opacity 160ms linear}#rx.hold .rx-m .rx-s>div{opacity:.45}' +
    '.rx-v{flex:none;height:104px;position:relative}.rx-v canvas{position:absolute;top:0;left:0;width:100%;height:100%}' +
    '.rx-k{flex:none;height:32px;margin:8px 20px 12px;display:flex;justify-content:center;gap:6px}.rx-k i{position:relative;flex:1 1 0;min-width:0;max-width:120px;border-radius:8px;background:rgba(255,255,255,.07);overflow:hidden}.rx-k canvas{position:absolute;top:6px;left:5px;width:calc(100% - 10px);height:20px;opacity:0}.rx-k i.f canvas{opacity:1}.rx-k u{position:absolute;top:0;right:0;bottom:0;left:0;border-radius:8px;background:rgba(231,211,160,.24);opacity:0}' +
    '.rx-k i:after{content:"";position:absolute;top:0;right:0;bottom:0;left:0;border-radius:8px;box-shadow:inset 0 0 0 1.5px #E7D3A0;opacity:0;transition:opacity 200ms linear}.rx-k i.c:after{opacity:.75}.rx-k i.x:before{content:"";position:absolute;left:50%;top:50%;width:10px;height:2px;margin:-1px 0 0 -5px;border-radius:2px;background:#9DA9A0}' +
    '#rx .rx-go{flex:none;position:relative;height:56px;margin:0 20px;border-radius:14px;overflow:hidden;text-align:center;font-size:17px;font-weight:600;color:#E7D3A0;background:rgba(231,211,160,.14);transition:color 160ms linear,transform 90ms linear}' +
    '.rx-go .a,.rx-go .b{position:absolute;top:0;right:0;bottom:0;left:0}.rx-go .a{background:#E7D3A0;opacity:0;transition:opacity 160ms linear}.rx-go .b{background:#C2AC75;transform:scaleX(0);transform-origin:0 50%}.rx-go span{position:relative}#rx .rx-go.on{color:#0D241A}.rx-go.on .a{opacity:1}#rx .rx-go.off,.rx-go.off .a{transition:none}#rx .rx-go.off{color:#B9C2BB;background:rgba(255,255,255,.07);cursor:default}#rx .rx-go.on:active{transform:scale(.98)}' +
    '.rx-ls{flex:none;min-height:48px;padding:2px 12px 0;display:flex;justify-content:center;gap:4px}#rx .rx-ls button{flex:0 1 auto;min-height:44px;padding:0 12px;font-size:15px;color:#B9C2BB;text-align:center;white-space:nowrap}' +
    '#rx[data-m=start] .rx-v,#rx[data-m=end] .rx-v,#rx[data-m=end] .rx-k{display:none}#rx[data-m=end] .rx-c,#rx[data-m=start] .rx-c{margin-bottom:12px}' +
    '.rx-fly{position:absolute;z-index:3;pointer-events:none;transform-origin:0 0;will-change:transform}' +
    /* 시작 */
    '#rx .rx-tt{font-size:24px;line-height:1.35;font-weight:700;letter-spacing:-.01em;margin:12px 0 20px}#rx .rx-kr{display:flex;width:100%;align-items:center;gap:14px;min-height:72px;padding:12px 14px;border-radius:16px}#rx .rx-kr.on{background:rgba(255,255,255,.07);box-shadow:inset 0 0 0 1.5px #E7D3A0}#rx .rx-kr+.rx-kr{margin-top:6px}' +
    '.rx-kr b,.rx-kr small{display:block}.rx-kr b{font-size:17px;font-weight:600;line-height:1.4}.rx-kr small{font-size:14px;line-height:1.45;color:#B9C2BB}.rx-kn{flex:none;width:16px;font-size:15px;font-weight:600;color:#9DA9A0;text-align:center}.rx-kr.on .rx-kn{color:#E7D3A0}.rx-kt{flex:1 1 auto;min-width:0}.rx-kc{flex:none;max-width:46%;text-align:right}.rx-kc b{font-size:15px;font-variant-numeric:tabular-nums}#rx .rx-kc .g{color:#E7D3A0}' +
    '#rx .rx-sw{display:flex;width:100%;align-items:center;justify-content:space-between;min-height:48px;margin-top:14px;padding:0 14px;font-size:15px;color:#B9C2BB}.rx-sw i{position:relative;flex:none;width:44px;height:26px;border-radius:13px;background:rgba(255,255,255,.2)}.rx-sw i:after{content:"";position:absolute;top:3px;left:3px;width:20px;height:20px;border-radius:50%;background:#F3F1EA;transition:transform 160ms cubic-bezier(.4,0,.2,1)}.rx-sw[aria-checked=true] i{background:#8C7F58}.rx-sw[aria-checked=true] i:after{transform:translateX(18px)}' +
    '.rx-nt{padding:2px 14px 12px!important;font-size:13px;color:#9DA9A0}' +
    /* 끝 · 견주기 */
    '#rx .rx-et{font-size:24px;line-height:1.35;font-weight:700;letter-spacing:-.01em;margin:8px 0 4px;outline:0}.rx-es{font-size:15px;color:#B9C2BB}.rx-li{margin-top:12px}.rx-r{padding:14px 0;border-top:1px solid rgba(255,255,255,.1)}.rx-r:first-child{border-top:0}' +
    '.rx-r.ln{padding:10px 0}.rx-q{font-size:16px;line-height:1.5;font-weight:500}.rx-r.ln .rx-q{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.rx-r.ln.op .rx-q{white-space:normal}.rx-r.ln .rx-pl{margin-top:0}.rx-q.vo{font-size:20px;font-weight:600}.rx-r .rx-pl{display:flex;align-items:center;gap:8px;margin-top:4px}#rx .rx-wv{flex:1 1 0;min-width:0;display:flex;align-items:center;gap:10px;height:44px}.rx-wv svg{flex:none;width:32px;color:#E7D3A0}.rx-cv{position:relative;flex:1 1 0;min-width:0;height:32px;transform-origin:0 0}.rx-cv canvas{position:absolute;top:0;left:0;width:100%;height:100%}.rx-cv .t{opacity:0;transition:opacity 320ms linear}.rx-r.sent .rx-cv .t{opacity:1}.rx-cv u{position:absolute;top:-2px;bottom:-2px;left:0;width:2px;border-radius:2px;background:#F3F1EA;opacity:0}' +
    '.rx-tm{flex:none;min-width:34px;font-size:14px;color:#B9C2BB;font-variant-numeric:tabular-nums;text-align:right}#rx .rx-tb{flex:none;min-width:44px;height:44px;padding:0 8px;font-size:14px;font-weight:500;color:#B9C2BB;text-align:center;white-space:nowrap}#rx .rx-tb svg{vertical-align:-3px;margin-right:5px}.rx-no{flex:1 1 0;font-size:14px;color:#9DA9A0}.rx-er{font-size:14px;color:#F0B9A6}' +
    '.rx-an{margin-top:2px}.rx-pr{display:grid;grid-template-columns:3px 1fr;gap:0 12px;padding:5px 0}.rx-pr:before{content:"";grid-row:1/3;border-radius:2px;background:rgba(231,211,160,.55)}.rx-pr p{font-size:16px;line-height:1.5;font-weight:500}.rx-pr p+p{color:#B9C2BB;font-weight:400;font-size:15px}.rx-one{font-size:16px;line-height:1.55;color:#F3F1EA}.rx-one.k{color:#B9C2BB;font-size:15px}.k-ih .rx-pr p,.k-ih .rx-one{font-size:15px;font-weight:400;color:#B9C2BB}.k-ih .rx-pr p+p,.k-ih .rx-one.k,.k-vo .rx-one.k{font-size:16px;font-weight:500;color:#F3F1EA}#rx.job .rx-tb,#rx.job .rx-wv svg{opacity:.4}#rx.job .rx-li button{cursor:default}.rx-ac{display:flex;flex-wrap:wrap;margin:4px -8px 0}' +
    '.rx-ln{display:grid;grid-template-columns:auto 1fr auto;gap:4px 10px;align-items:center;margin-top:6px;font-size:13px;color:#B9C2BB;font-variant-numeric:tabular-nums}.rx-ln i{height:4px;border-radius:2px;background:#9DA9A0}.rx-ln i.me{background:#E7D3A0}.rx-tg{margin-left:8px;font-size:13px;font-weight:400;color:#9DA9A0;white-space:nowrap}.rx-tg.g{color:#E7D3A0}' +
    /* 물어보기 */
    '.rx-ask{position:absolute;top:0;right:0;bottom:0;left:0;z-index:6;background:rgba(4,14,9,.72);display:flex;align-items:flex-end;justify-content:center}.rx-ask>div{width:100%;max-width:620px;padding:26px 20px calc(env(safe-area-inset-bottom) + 10px);background:#17332A;border-radius:22px 22px 0 0;text-align:center}.rx-ask p{font-size:19px;font-weight:600}.rx-ask p+p{margin-top:6px!important;font-size:15px;font-weight:400;color:#B9C2BB}#rx .rx-ask .rx-go{display:block;width:100%;margin:22px 0 4px}#rx .rx-ask .rx-tb{width:100%;font-size:15px}' +
    '@media (min-width:768px){.rx-s{padding:0 24px}.rx-w{padding-top:16px;padding-bottom:22px}#rx .rx-tt,#rx .rx-et{font-size:28px}}' +
    '@media (max-height:600px){.rx-v{height:84px}}@media (max-height:480px){.rx-v{height:52px}.rx-h{height:46px}.rx-k{margin:4px 20px 8px;height:24px}.rx-k canvas{top:4px;height:16px}#rx .rx-go{height:48px}.rx-s>div{padding:0}#rx .rx-tt,#rx .rx-et{font-size:18px;margin:4px 0 8px}#rx .rx-kr{min-height:52px;padding:6px 12px}#rx .rx-sw{margin-top:2px}}' +
    /* 눕힘: 종류 셋을 나란히(높이가 모자라 세로로는 셋이 다 안 보임) */
    '@media (max-height:480px) and (min-width:560px){.rx-kg{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(0,1fr);gap:8px}#rx .rx-kr{gap:8px}#rx .rx-kr+.rx-kr{margin-top:0}.rx-kr b{font-size:15px}.rx-kt small{display:none}.rx-kc small{font-size:13px}}@media (max-width:340px){#rx .rx-c.big{font-size:16px}}' +
    '@media (prefers-reduced-motion:reduce){#rx,#rx *{transition:none!important}}';

  var X = null, E1 = 'cubic-bezier(.4,0,.2,1)';
  var TX = {
    cue: { ih: '바로 우리말로 말해요', sh: '이제 따라 말해요', en: '영어로 말해요', vo: '읽고 뜻을 말해요' },
    hear: '먼저 들어요', read: '글을 보고 말해요', quiet: '잠깐 조용히', allow: '‹허용›을 눌러 주세요',
    hint: '소리가 안 들려요 · 조금 더 크게', stall: '소리가 안 들렸어요', shrt: '소리가 안 들렸어요 · 다시 말해요', soon: '곧 끝나요',
    lost: '마이크가 잠깐 끊겼어요 · 이 문장부터 다시', lostV: '마이크가 잠깐 끊겼어요 · 이 어휘부터 다시', auto: '조용하면 저절로 넘어가요', blk: '‹듣기›를 눌러 주세요',
    slow: '마이크 허용을 기다리고 있어요', mic: '마이크를 켜는 중', deny: '마이크를 허용해야 녹음할 수 있어요', denyI: ['앱을 껐다 켜고 ‹허용›을 눌러 주세요', '안 되면 설정 › 앱 › Safari › 마이크'], next: '다음 문장', nextV: '다음 어휘', last: '다 말했어요', go: '이어서 말하기', again: '다시 말하기', skip: '모르겠어요', hear2: '다시 듣기'
  };
  var IC = {
    back: '<svg width="9" height="16" viewBox="0 0 9 16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 1 1 8l7 7"/></svg>',
    play: '<svg viewBox="0 0 32 32" height="32" aria-hidden="true"><circle cx="16" cy="16" r="15.2" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M13 10.6v10.8a.8.8 0 0 0 1.2.7l8.8-5.4a.8.8 0 0 0 0-1.4l-8.8-5.4a.8.8 0 0 0-1.2.7z" fill="currentColor"/></svg>',
    stop: '<svg viewBox="0 0 32 32" height="32" aria-hidden="true"><circle cx="16" cy="16" r="15.2" fill="none" stroke="currentColor" stroke-width="1.5"/><rect x="11" y="11" width="10" height="10" rx="2" fill="currentColor"/></svg>',
    vol: '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 9v6h4l5 4V5L8 9z"/><path d="M16.5 8.5a5 5 0 0 1 0 7M19 6a8.5 8.5 0 0 1 0 12"/></svg>'
  };

  function esc(s) { return str(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function q(s) { return X.el.querySelector(s); }
  function qa(s) { return X.el.querySelectorAll(s); }
  function still() { try { return !!w.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) { return false; } }
  function later(f, ms) { var r = X.run; return setTimeout(function () { if (X && X.run === r) f(); }, ms); }   /* 장면이 바뀌면 안 부름 */
  function unit(n) { return X.kind === 'vo' ? n + '개' : n + '문장'; }
  function josa(n) { return X.kind === 'vo' ? n + '개를' : n + '문장을'; }
  function nm(t) { return (X.api.RX && X.api.RX[t] && X.api.RX[t].n) || ''; }
  function it(k) { return X.byK[k] || {}; }
  function eng(k) { return X.api.sayText(str(it(k).e)); }
  function kor(k) { return X.api.koText(str(it(k).t)); }
  function sayT(k) { return X.kind === 'vo' ? str(it(k).w) : eng(k); }
  function sayW(k) { return X.kind === 'vo' ? it(k) : null; }   /* 낱말 = 뜻까지(철자는 같고 소리가 다른 낱말) */
  function st(t, k) { var m = X.st[t]; return (m && m[k]) || {}; }
  function cid(t, k) { return X.pre + t + '|' + k; }
  function sig(t, k) { var x = it(k); return fp(t === 'vo' ? str(x.w) + '\n' + str(x.m) : str(x.e) + '\n' + str(x.t)); }   /* 그 사이 선생님이 문장을 고치면 담아 둔 소리를 안 씀 */
  function clip(k) { return X.clips[cid(X.kind, k)] || null; }
  function told(t, k) { var c = X.clips[cid(t, k)]; return !!c && !c.sent; }   /* 말해 두고 아직 안 냄 */
  function exWd(k) { return { e: eng(k), t: kor(k), w: it(k).w, m: it(k).m }; }
  function exp(k, nat) { return expMs(X.kind, exWd(k), X.R && X.R[0] === X.kind ? pace(X.R[1], X.rest) : 0, nat, !X.rest); }

  /* 서버에 있는 그 문항의 마지막 때를 모름: 방금 냈거나(답에 때가 없음) · 보내기가 끊겨 들어갔는지 모름 */
  function unk(t, k) { var e = st(t, k); return !!X.unk[cid(t, k)] || (e.st === 'sent' && !e.at); }
  /* 그런 문항을 다시 말할 때만 조용히 물어 채움(담아 둔 소리의 base 도) */
  function ask1(ks) {
    var x = X, t = X.kind, a = [], i;
    for (i = 0; i < ks.length; i += 1) { if (unk(t, ks[i])) a.push([ks[i], x.st[t][ks[i]]]); }
    if (!a.length || typeof x.api.setItems !== 'function') return;
    x.api.setItems(x.key, x.set.id).then(function (r) {
      var m = r && r.rx && r.rx.st && r.rx.st[t], j, k, id, c;
      if (!m) return;
      for (j = 0; j < a.length; j += 1) {
        k = a[j][0]; id = x.pre + t + '|' + k; c = x.clips[id];
        if (x.st[t][k] !== a[j][1] || (!m[k] && a[j][1] && a[j][1].st === 'sent')) continue;   /* 그 사이 또 냄 */
        if (m[k]) x.st[t][k] = m[k];
        delete x.unk[id];
        if (c && !c.sent && c.base === '?') rebase(id, c, str(m[k] && m[k].at));
      }
    }, function () { /* 못 물어봄 = 모르는 채로 둠(소리를 지우지 않음) */ });
  }
  function rebase(id, c, b) { c.base = b; if (MEM[id] && MEM[id].at === c.at) { MEM[id].base = b; keep(MEM[id]); } }
  /* 소리 c 가 들어감: 담아 둔 c 를 지움 · 그 사이 새로 말한 것(나갔다 다시 연 화면의 것도)은 남기고 base 만 «모름»으로 */
  function sentOne(x, id, c) {
    var a = [x.clips[id], X && X !== x ? X.clips[id] : null], i;
    for (i = 0; i < 2; i += 1) { if (a[i] && a[i].at !== c.at) a[i].base = '?'; }
    if (MEM[id] && MEM[id].at !== c.at) { MEM[id].base = '?'; keep(MEM[id]); } else drop(id);
  }
  /* 부르는 쪽이 준 상태가 우리가 내기 전 것이면 «냈음»으로 */
  function fixSt() {
    var i, j, a, t;
    for (i = 0; i < X.kinds.length; i += 1) {
      t = X.kinds[i];
      for (j = 0; j < X.ks.length; j += 1) { a = SENT[cid(t, X.ks[j])]; if (a && a.indexOf(str(st(t, X.ks[j]).at)) >= 0) X.st[t][X.ks[j]] = { st: 'sent' }; }
    }
  }
  /* 이번 판의 안 낸 소리 가운데 폰에 못 담은 것(메모리뿐)이 있음 */
  function soft() { var a = X.P ? unsent() : [], i; for (i = 0; i < a.length; i += 1) { if (clip(a[i]).kp === false) return true; } return false; }

  /* 종류 하나의 셈: s 냈고 표시 없음(그 가운데 g = 30일이 지나 이제 들을 수 없음) · o 좋아요 · ag 다시 · need 아직 */
  function stat(t) {
    var r = { n: X.ks.length, s: 0, g: 0, o: 0, ag: [], need: [], w: 0 }, i, x;
    for (i = 0; i < X.ks.length; i += 1) {
      x = st(t, X.ks[i]);
      if (x.st === 'ok') r.o += 1; else if (x.st === 'sent') { r.s += 1; if (Date.parse(x.at) < Date.now() - 2592e6) r.g += 1; } else if (x.st === 'again') { r.ag.push(X.ks[i]); if (!r.w) r.w = +x.why || 0; } else r.need.push(X.ks[i]);
    }
    return r;
  }
  function size() { return (X.api.RX_R && X.api.RX_R[X.set.kind === 'voc' ? 'voc' : 'gu']) || 5; }
  /* 이미 낸 문항을 스스로 다시 말해 두고 아직 안 낸 것 = 먼저 낼 것 */
  function reOne(t, k) { var s = st(t, k).st; return !(X.redo[t] >= 0) && (s === 'sent' || s === 'ok') && told(t, k); }
  function resaid(t) { return X.ks.filter(function (k) { return reOne(t, k); }).slice(0, size()); }
  /* 이번 판 = 다시 온 것이 있으면 그것만 → 아직 안 낸 것을 앞에서부터 */
  function panOf(t) {
    var r = stat(t);
    if (X.redo[t] >= 0) return X.ks.slice(X.redo[t], X.redo[t] + size());
    if (resaid(t).length) return resaid(t);
    return (r.ag.length ? r.ag : r.need).slice(0, size());
  }
  function minutes(ks) {
    var i, s = 0, x;
    for (i = 0; i < ks.length; i += 1) { x = exp(ks[i]); s += X.kind === 'sh' ? x * 2.2 + 2500 : (X.kind === 'vo' ? x + 2000 : x * 1.2 + 3500); }
    s /= 60000;
    return s < 0.75 ? '30초쯤' : Math.max(1, Math.round(s)) + '분쯤';
  }

  /* 목록 답의 me.rx 와 같은 꼴(닫을 때 부르는 쪽이 들고 있던 셈을 고침) */
  function sums() { var o = [], i, r; for (i = 0; i < X.kinds.length; i += 1) { r = stat(X.kinds[i]); o.push({ t: X.kinds[i], n: r.n, s: r.s - r.g, g: r.g, o: r.o, a: r.ag.length, w: r.w }); } return o; }

  var OUT = null;   /* 닫은 뒤 옅어지는 막 */
  function fade() {
    var e = OUT;
    if (!e) return;
    OUT = null; e.classList.remove('in');
    setTimeout(function () { if (e.parentNode) e.parentNode.removeChild(e); }, still() ? 0 : 240);
  }
  function open(opt) {
    var api = opt.api, i, el, m, order = api.rxOrder || ['ih', 'sh', 'en', 'vo'], ks, a, pre;
    close(); fade();
    a = d.getElementById('rx'); if (a) a.parentNode.removeChild(a);
    if (!d.getElementById('rxCss')) { el = d.createElement('style'); el.id = 'rxCss'; el.appendChild(d.createTextNode(CSS)); d.head.appendChild(el); }
    pre = fp(opt.key) + '|' + str(opt.set.id) + '|';
    X = { o: opt, api: api, key: opt.key, set: opt.set, pre: pre, byK: {}, ks: [], st: {}, kinds: [], kind: '', clips: {}, redo: {}, run: 0, mode: '', live: '', P: null,
      auto: api.lsGet('lec-rx-auto', 1) !== 0, err: null, ask: null, job: 0, dl: [], off: 0, fz: null, dm: 0, told: false, au: null, inert: [], unk: {}, R: null };
    for (i = 0; i < opt.items.length; i += 1) { if (opt.items[i] && opt.items[i].k) X.byK[opt.items[i].k] = opt.items[i]; }
    ks = opt.rx.ks || [];
    for (i = 0; i < ks.length; i += 1) { if (X.byK[ks[i]]) X.ks.push(ks[i]); }
    for (i = 0; i < order.length; i += 1) {
      a = order[i];
      if ((opt.rx.kinds || []).indexOf(a) < 0) continue;
      X.kinds.push(a); X.st[a] = {};
      for (m in ((opt.rx.st || {})[a] || {})) { if (opt.rx.st[a].hasOwnProperty(m)) X.st[a][m] = opt.rx.st[a][m]; }
    }
    if (!X.ks.length || !X.kinds.length) { X = null; return false; }
    X.mic = new Mic({ sess: opt.sess, lost: function () { lost(); } });
    el = d.createElement('div');
    el.id = 'rx'; el.setAttribute('role', 'dialog'); el.setAttribute('aria-modal', 'true');
    el.innerHTML = '<div class="rx-w"><div class="rx-h"><button class="rx-bk" type="button" data-a="back">' + IC.back + '<span></span></button><h1 class="rx-ht" tabindex="-1"></h1><div class="rx-hr"></div></div>' +
      '<div class="rx-m"></div><p class="rx-c" role="status"></p><div class="rx-v" aria-hidden="true"><canvas></canvas></div><div class="rx-k" aria-hidden="true"></div>' +
      '<button class="rx-go" type="button" data-a="go"><i class="a"></i><i class="b"></i><span></span></button><div class="rx-ls"></div></div>';
    X.el = el;
    a = d.body.children;
    for (i = 0; i < a.length; i += 1) { if (!a[i].hasAttribute('inert') && !/^(SCRIPT|STYLE)$/.test(a[i].tagName)) { a[i].setAttribute('inert', ''); X.inert.push(a[i]); } }
    d.body.appendChild(el);
    d.documentElement.classList.add('rx-on');
    m = d.querySelector('meta[name="theme-color"]:not([media])');
    if (m) { X.tc = [m, m.getAttribute('content')]; m.setAttribute('content', '#0D241A'); }
    el.addEventListener('click', onClick);
    d.addEventListener('keydown', onKey, true);
    d.addEventListener('visibilitychange', onVis);
    w.addEventListener('pagehide', onHide);
    w.addEventListener('resize', onSize);
    i = X;
    function first() {
      if (X !== i || X.mode) return;
      fixSt();
      if (JOBS[pre]) JOBS[pre].join(); else { X.kind = pickKind(opt.kind); start(); }   /* 보내는 중에 나갔다 옴 = 그 보내기를 이어서 보여 줌 */
      w.requestAnimationFrame(function () { if (X === i) el.classList.add('in'); });
    }
    setTimeout(first, 350);
    saved(pre).then(function (o) {
      var id, p, r, e;
      if (X !== i) return;
      fixSt();
      for (id in o) {
        if (!o.hasOwnProperty(id)) continue;
        p = id.substring(pre.length).split('|'); r = o[id];
        if (X.kinds.indexOf(p[0]) < 0 || X.ks.indexOf(p[1]) < 0 || r.sig !== sig(p[0], p[1])) { drop(id); continue; }
        if (X.clips[id]) continue;   /* 그 사이 새로 말했거나 보내는 중 */
        e = st(p[0], p[1]);
        /* 녹음할 때 서버에 있던 것(base)과 지금이 다름 = 그 뒤에 이미 들어감(보냈는데 답만 잃은 것) → 버림 */
        if (!JOBS[pre] && r.base !== '?' && !(e.st === 'sent' && !e.at) && str(e.at) !== str(r.base)) { drop(id); continue; }
        try { r.blob = new w.Blob([r.buf], { type: r.mime }); } catch (e) { continue; }
        X.clips[id] = r;
      }
      if (!X.mode) first(); else if (X.mode === 'start' && !X.live) { X.kind = pickKind(opt.kind); start(); }   /* 그 사이 시작을 눌렀으면 그대로 */
    });
    return true;
  }
  function close(hold) {   /* hold = 뒤 화면이 준비될 때까지 막을 둠(fade 를 부르거나 1.5초) */
    var x = X, i;
    if (!x) return;
    halt(); hush();
    if (x.mic) x.mic.end();
    wake(false);
    for (i in x.clips) { if (x.clips.hasOwnProperty(i) && x.clips[i].url) { try { URL.revokeObjectURL(x.clips[i].url); } catch (e) { /* 없음 */ } x.clips[i].url = ''; } }
    d.removeEventListener('keydown', onKey, true);
    d.removeEventListener('visibilitychange', onVis);
    w.removeEventListener('pagehide', onHide);
    w.removeEventListener('resize', onSize);
    for (i = 0; i < x.inert.length; i += 1) x.inert[i].removeAttribute('inert');
    d.documentElement.classList.remove('rx-on');
    if (x.tc && x.tc[0].getAttribute('content') === '#0D241A') x.tc[0].setAttribute('content', x.tc[1]);
    X = null;
    OUT = x.el; OUT.setAttribute('aria-hidden', 'true'); OUT.style.pointerEvents = 'none';
    if (hold) setTimeout(function () { if (OUT === x.el) fade(); }, 1500); else fade();
  }
  function pickKind(want) {
    var i, t, r, a = '', b = '', c = '';
    for (i = 0; i < X.kinds.length; i += 1) {
      t = X.kinds[i]; r = stat(t);
      if (!a && r.ag.length) a = t;
      if (!b && left(t)) b = t;
      if (!c && r.need.length) c = t;
    }
    return a || (X.kinds.indexOf(want) >= 0 ? want : '') || b || c || X.kinds[0];
  }
  /* 이번 판 가운데 이미 말해 둔 수 */
  function left(t) { var a = panOf(t), i, n = 0; for (i = 0; i < a.length; i += 1) { if (told(t, a[i])) n += 1; } return n; }

  /* ---------------------------------------------------------------- 틀 */
  function mode(m) {
    var o = q('.rx-m').lastChild, h = o ? o.clientHeight : 0, y = o ? o.scrollTop : 0;
    if (o && X.mode && X.mode !== m) { o.onscroll = null; o.style.height = h + 'px'; o.style.bottom = 'auto'; }   /* 가운데 칸의 높이가 바뀌어도 나가는 글은 제자리 */
    X.mode = m; X.el.setAttribute('data-m', m); X.el.classList.remove('hold');
    if (o && o.scrollTop !== y) o.scrollTop = y;
  }
  function head(back, title, right) {
    q('.rx-bk span').textContent = back; q('.rx-ht').textContent = title; q('.rx-hr').innerHTML = right || '';
    X.el.setAttribute('aria-label', nm(X.kind));
  }
  /* 마이크를 허락하는 길 · 아이폰 = 두 줄(한 번 거절하면 앱을 껐다 켜야 다시 물음) */
  function way() { return X.o.tx.os() === 'ios' ? TX.denyI : X.o.tx.deny(); }
  function cue(t, sub, big) { var c = q('.rx-c'), a = Array.isArray(sub) ? sub : [sub], h = esc(t) + (a[0] ? '<small>' + esc(a[0]) + '</small>' : '') + (a[1] ? '<small class="s2">' + esc(a[1]) + '</small>' : ''); if (X.cue !== h) { X.cue = h; c.innerHTML = h; } c.classList.toggle('big', !!big); }
  function go(t, s) {   /* s: on 채운 단추 · dim 아직(누를 수 있음) · off 못 누름 */
    var b = q('.rx-m~.rx-go');
    if (t !== null) b.querySelector('span').textContent = t;
    if (s !== X.gs) { X.gs = s; b.className = 'rx-go' + (s === 'dim' ? '' : ' ' + s); if (s === 'off') b.setAttribute('aria-disabled', 'true'); else b.removeAttribute('aria-disabled'); }
  }
  function fill(p) {
    var b = q('.rx-m~.rx-go .b'), dr = X.dr;
    if (still()) p = Math.floor(p * 4) / 4;
    if (X.fp === p && !dr) return;
    if (dr) { clearTimeout(dr); X.dr = 0; }
    b.style.transition = p < X.fp && !dr && !still() ? 'transform 180ms cubic-bezier(.4,0,.2,1)' : 'none';   /* 비울 때만 미끄러짐 · 찰 때는 시간 그대로 */
    X.fp = p; b.style.transform = 'scaleX(' + p.toFixed(4) + ')'; b.style.opacity = '';
  }
  /* 넘어갈 때: 찬 채로 옅어지고, 다 꺼진 뒤에 비움(한 프레임 번쩍이지 않게) */
  function drain() {
    var x = X, b = q('.rx-m~.rx-go .b');
    if (still() || !X.fp) { fill(0); return; }
    b.style.transition = 'opacity 160ms linear'; b.style.opacity = '0';
    X.dr = setTimeout(function () { if (X === x && X.dr) fill(0); }, 200);
  }
  function links(a) {
    var h = '', i;
    for (i = 0; i < a.length; i += 1) h += '<button type="button" data-a="' + a[i][0] + '">' + esc(a[i][1]) + '</button>';
    if (X.lk !== h) { X.lk = h; q('.rx-ls').innerHTML = h; }
  }
  /* 가운데 장면 바꾸기: 옛 것이 옅어진 뒤 새 것이 8px 올라옴(글 둘이 겹쳐 보이지 않게) */
  function layer(h, cls, quick) {
    var box = q('.rx-m'), old = box.lastChild, n = d.createElement('div'), s = still();
    n.className = 'rx-s' + (cls ? ' ' + cls : ''); n.innerHTML = '<div>' + h + '</div>';
    while (box.children.length > 1) box.removeChild(box.firstChild);
    if (old && !s) {
      old.style.transition = 'opacity ' + (quick ? 90 : 140) + 'ms linear'; old.style.opacity = '0'; old.setAttribute('aria-hidden', 'true');
      setTimeout(function () { if (old.parentNode) old.parentNode.removeChild(old); }, 160);
      n.style.opacity = '0'; n.style.transform = 'translateY(8px)';
    } else if (old) box.removeChild(old);
    box.appendChild(n);
    if (old && !s) {
      n.getBoundingClientRect();
      n.style.transition = 'opacity 240ms ' + E1 + ' ' + (quick ? 80 : 130) + 'ms,transform 320ms ' + E1 + ' ' + (quick ? 80 : 130) + 'ms';
      n.style.opacity = '1'; n.style.transform = 'none';
      setTimeout(function () { n.style.transition = ''; n.style.transform = ''; }, 520);
    }
    return n;
  }
  function slots(ks, cur) {
    var h = '', i, c, a, box = q('.rx-k');
    for (i = 0; i < ks.length; i += 1) h += '<i><canvas></canvas><u></u></i>';
    box.innerHTML = h; a = box.children;
    for (i = 0; i < ks.length; i += 1) {
      c = told(X.kind, ks[i]) ? clip(ks[i]) : null;
      a[i].className = (c ? 'f' : (X.P && X.P.skip[ks[i]] ? 'x' : '')) + (i === cur ? ' c' : '');
      if (c) drawLv(a[i].firstChild, lvOf(c), GOLD);
    }
  }
  function lvOf(c) { if (!c.lv) c.lv = X.api.rxUnwave(c.wv); return c.lv; }
  function focus(s) { var e = q(s); if (e) { try { e.focus({ preventScroll: true }); } catch (x) { /* 없음 */ } } }

  /* ---------------------------------------------------------------- 시작 */
  function canRec() {
    var md = w.navigator.mediaDevices;
    if (/KAKAOTALK/i.test(str(w.navigator.userAgent))) return 'kakao';
    return md && typeof md.getUserMedia === 'function' && w.MediaRecorder ? 'ok' : 'none';
  }
  function stLine(t) {
    var r = stat(t), n = r.s + r.o;
    if (r.ag.length) return ['다시 ' + r.ag.length + (X.api.rxWhy(t, r.w) ? ' · ' + X.api.rxWhy(t, r.w) : ''), 'g'];
    if (r.o === r.n && !left(t)) return ['좋아요', 'g'];
    if (n === r.n && !left(t)) return ['냈어요', ''];
    if (left(t)) return [unit(left(t)) + ' 말함', ''];   /* 말해 두고 아직 안 낸 것(위의 셈은 낸 수) */
    return [n ? '하는 중' : '아직', ''];
  }
  function start(noAnim) {
    var h, i, t, r, s, ks, lf, can = canRec(), tx = X.o.tx.rec, box, y, re, many = X.kinds.length > 1;
    if (X.mic.st) X.mic.close(); else X.mic.gen += 1;   /* 첫 화면에서는 마이크가 켜져 있지 않음(기다리던 허락도 거둠) */
    X.run += 1; X.P = null; X.live = ''; X.el.classList.remove('job');
    ks = panOf(X.kind); lf = left(X.kind); r = stat(X.kind);
    h = '<h2 class="rx-tt">' + esc(X.set.title) + '</h2><div class="rx-kg" role="radiogroup" aria-label="말하기">';
    for (i = 0; i < X.kinds.length; i += 1) {
      t = X.kinds[i]; s = stLine(t);
      h += '<button class="rx-kr' + (t === X.kind ? ' on' : '') + '" type="button" role="radio" aria-checked="' + (t === X.kind) + '" data-a="kind" data-t="' + t + '">' + (many ? '<span class="rx-kn">' + (i + 1) + '</span>' : '') +
        '<span class="rx-kt"><b>' + esc(nm(t)) + '</b><small>' + esc((X.api.RX[t] || {}).s) + '</small></span><span class="rx-kc"><b>' + (stat(t).s + stat(t).o + stat(t).ag.length) + ' / ' + X.ks.length + '</b><small class="' + s[1] + '">' + esc(s[0]) + '</small></span></button>';
    }
    h += '</div><button class="rx-sw" type="button" role="switch" aria-checked="' + X.auto + '" data-a="auto"><span>조용하면 저절로 넘기기</span><i></i></button><p class="rx-nt">녹음은 원장 선생님만 들어요 · 30일 뒤 지워져요</p>';
    box = q('.rx-m .rx-s'); y = box ? box.scrollTop : 0;
    if (noAnim && box && X.mode === 'start') box.firstChild.innerHTML = h; else { mode('start'); layer(h, 'top'); }
    if (box && noAnim) box.scrollTop = y;
    head(X.o.back || '목록', '', '');
    fill(0);
    slots(ks, -1);
    q('.rx-k').hidden = !lf;   /* 처음 보는 학생에게는 빈 칸이 뜻이 없음 */
    s = [];
    if (can !== 'ok') {
      cue(can === 'kakao' ? tx.kakao.replace(/\.$/, '') : tx.none);
      if (can === 'kakao') go(X.o.tx.os() === 'ios' ? '사파리로 열기' : '다른 브라우저로 열기', 'on'); else go(X.o.on.drill ? '녹음 없이 연습하기' : '돌아가기', 'on');
      if (can === 'kakao' && X.o.on.drill) s.push(['drill', '녹음 없이 연습하기']);
    } else if (X.err) {
      cue(X.err[0], X.err[1]); go('다시 해 보기', 'on');
      if (X.o.on.drill) s.push(['drill', '녹음 없이 연습하기']);
    } else if (!ks.length) {
      cue(r.o === r.n ? '모두 좋아요를 받았어요' : (r.s > r.g ? '모두 냈어요 · 원장 선생님이 듣기 전' : '모두 냈어요')); go('정답과 견주기', 'on');
      s.push(['redo', '처음부터 다시 말하기']);
      if (X.o.on.drill && !many) s.push(['drill', '연습하기']);
    } else {
      re = resaid(X.kind).length;
      if (re) cue('다시 말한 ' + unit(re) + (X.kind === 'vo' ? '가' : '이') + ' 있어요');
      else if (lf) cue(lf === ks.length ? '말해 둔 ' + josa(lf) + ' 아직 제출하지 않았어요' : '말해 둔 ' + unit(lf) + (X.kind === 'vo' ? '가' : '이') + ' 있어요');
      else if (r.ag.length && !(X.redo[X.kind] >= 0)) cue('다시 말할 ' + (X.kind === 'vo' ? '어휘 ' : '문장 ') + r.ag.length + (X.api.rxWhy(X.kind, r.w) ? ' · ' + X.api.rxWhy(X.kind, r.w) : ''));
      else cue(unit(ks.length) + ' · ' + minutes(ks));
      go(re ? '제출하기' : lf === ks.length ? '들어 보고 제출하기' : (lf ? TX.go : nm(X.kind) + ' 시작'), 'on');
      if (re) s.push(['chk', '들어 보기']); else if (X.o.on.drill) s.push(['drill', '녹음 없이 연습하기']);
    }
    links(s);
    if (!noAnim) focus('.rx-m~.rx-go');
  }

  /* ---------------------------------------------------------------- 말하기 */
  function halt() {   /* 말하던 것을 거둠(담지 않음) */
    if (!X) return;
    X.run += 1; X.el.classList.remove('hold');
    if (X.iv) { clearInterval(X.iv); X.iv = 0; }
    if (X.raf) { w.cancelAnimationFrame(X.raf); X.raf = 0; }
    recKill(X.rec); X.rec = null;
    X.o.say.stop();
  }
  function begin(ks, o) {   /* 누름 안 · o.one = 끝 장면에서 한 문장만 다시 */
    var i;
    X.err = null; X.nx = null; X.sen = null; X.sk = ''; if (!o) { X.was = null; X.R = null; X.rest = false; }
    X.all = 0; hush();
    ask1(ks);
    X.bak = X.P;
    X.P = { ks: ks, i: 0, skip: (o && o.skip) || {}, one: (o && o.one) || null, all: (o && o.all) || ks, tries: {} };
    for (i = 0; !X.P.one && i < ks.length && told(X.kind, ks[i]); i += 1) { /* 말해 둔 것은 건너뜀 */ }
    X.P.i = i;
    LV.grp = 1; X.vi = null; X.lv = []; X.va = 1; X.L = null;
    go(TX.mic, 'off');   /* 마이크가 켜질 때까지 앞 장면을 그대로 둠 */
    if (X.mode === 'end') links([]);
    micOn(500, true);
    wake(true);
  }
  /* 마이크가 켜짐: 앞 장면의 글 · 머리 · 안내가 함께 사라진 뒤(120ms) 말하기 장면으로 바꿔 들임 — 두 장면이 섞여 보이지 않게 */
  function enter() {
    var a = [q('.rx-h'), q('.rx-c'), q('.rx-ls'), q('.rx-k'), q('.rx-m').lastChild], i, s = still();
    function fade1(v, ms) { for (i = 0; i < 4; i += 1) { a[i].style.transition = 'opacity ' + ms + 'ms linear'; a[i].style.opacity = v; } }
    function put() {
      var o = a[4];
      if (o && o.parentNode) o.parentNode.removeChild(o);
      mode('speak');
      slots(X.P.ks, X.P.i);
      q('.rx-k').hidden = false;
      paintHead(); go(goTx(), 'off'); links([]); cue('\u00a0');
      layer('<div class="rx-rdy"><canvas></canvas><p>' + TX.quiet + '</p></div>');
      drawRing(q('.rx-rdy canvas'), 0);
      loop();
      if (!s) { q('.rx-h').getBoundingClientRect(); fade1('1', 180); }
      focus('.rx-ht');
    }
    if (s) { put(); return; }
    fade1('0', 110);
    if (a[4]) { a[4].style.transition = 'opacity 110ms linear'; a[4].style.opacity = '0'; }
    later(put, 125);
  }
  function unfade() { var a = [q('.rx-h'), q('.rx-c'), q('.rx-ls'), q('.rx-k')], i; a.push(q('.rx-m').lastChild); for (i = 0; i < 5; i += 1) { if (a[i]) { a[i].style.transition = ''; a[i].style.opacity = ''; } } }
  /* 허락을 기다리다 그만둠 = 있던 장면 그대로 */
  function unmic() {
    halt(); X.mic.close(); wake(false); X.live = ''; unfade();
    if (X.mode === 'end') { X.P = X.bak; cue(''); if (X.done) nextGo(); else endGo(); } else start(X.mode === 'start');
  }
  function goTx() {
    var P = X.P, i, n = 0;
    if (P.one) return TX.last;
    for (i = P.i + 1; i < P.ks.length; i += 1) { if (!told(X.kind, P.ks[i])) n += 1; }
    return n ? (X.kind === 'vo' ? TX.nextV : TX.next) : TX.last;
  }
  function paintHead() {
    var P = X.P, r = X.kind === 'sh' && !mute() ? '<button class="rx-rt" type="button" data-a="rate"><span>속도 ' + rateTx() + '</span></button>' : '';
    head('그만', nm(X.kind), r + '<span>' + (P.one ? '' : (P.i + 1) + ' / ' + P.ks.length) + '</span>');
  }
  function rateTx() { var a = X.o.say.rates, r = X.o.say.rate(), i; for (i = 0; i < a.length; i += 1) { if (a[i][0] === r) return a[i][1]; } return a[1][1]; }
  /* 마이크 켜기 → 조용히 ms 동안 바탕 소리를 잼 → 문장 · tap = 누름 안 */
  function micOn(ms, tap) {
    var run, t0 = 0, a = [], ask, wait;
    X.live = 'ask'; X.run += 1; run = X.run;
    X.o.say.stop();
    if (tap) { X.mic.wake(); if (X.kind === 'sh') X.o.say.prime(); }
    pre(X.P.i);
    ask = later(function () { cue(TX.allow); }, 400);
    wait = later(function () { cue(TX.slow, way()); links([['stop', '그만']]); }, 8000);   /* 8초 넘게 답이 없음 = 길을 알림 · 그 뒤에 허용해도 이어짐 */
    X.mic.open(function () {
      if (!X || X.run !== run) return;
      clearTimeout(ask); clearTimeout(wait);
      if (X.mode === 'speak') links([]);
      X.live = 'ready'; t0 = now();
      if (d.visibilityState === 'hidden' && X.mode !== 'speak') { unmic(); return; }
      if (X.mode !== 'speak') { enter(); X.ring = [t0 + (still() ? 0 : 125), ms - (still() ? 0 : 125)]; } else cue(TX.quiet);
      tick(function (t, r) {
        if (r >= 0) a.push(r);
        if (t - t0 < ms) return;
        a.sort(function (x, y) { return x - y; });
        X.base = clamp(a.length ? a[Math.floor(a.length * 0.4)] : 0.002, 0.0004, 0.03);
        X.man = !a.length;   /* 소리 크기를 못 재는 폰 = 줄 없이 손으로 넘김 */
        X.ring = null;
        sentence(X.kind === 'sh');
      });
    }, function (e) {
      if (!X || X.run !== run) return;
      micErr(str(e && e.name));
    });
  }
  var NO = /^(NotAllowed|PermissionDenied|Security)Error$/;
  function micErr(n) {
    var t = X.o.tx.rec, a;
    halt(); X.mic.close(); wake(false);
    if (NO.test(n)) a = [TX.deny, way()];
    else if (/^(NotReadable|TrackStart|Abort)Error$/.test(n)) a = [t.busy, ''];
    else a = [t.none, ''];
    X.err = a; X.live = '';
    unfade();
    start(X.mode === 'start');
  }
  function tick(f) {   /* 20ms 마다 소리를 잼 */
    var run = X.run;
    if (X.iv) clearInterval(X.iv);
    X.iv = setInterval(function () {
      var t = now(), r;
      if (!X || X.run !== run) return;
      r = X.mic.level();
      if (r >= 0 && X.live === 'live' && X.mic.dead(r, t)) { lost(); return; }
      f(t, r);
    }, 20);
  }
  function senHTML(k) {
    var x = it(k), s = st(X.kind, k), bad = s.st === 'again' && Array.isArray(s.bad) && !(X.kind === 'ih' && +s.why === 1) ? s.bad : [], h = '', i, j, a, p, n = 0, y;
    if (s.st === 'again') h += '<p class="rx-ag">다시' + (X.api.rxWhy(X.kind, s.why) ? ' · ' + esc(X.api.rxWhy(X.kind, s.why)) : '') + '</p>';
    if (X.kind === 'vo') return h.replace('rx-ag"', 'rx-ag" style="text-align:center"') + '<p class="rx-vo">' + esc(x.w) + '</p>';
    if (X.kind === 'sh') {
      a = X.api.sayParts(str(x.e)); h += '<p class="rx-e">';
      for (i = 0; i < a.length; i += 1) {
        p = words(a[i]);
        h += (i ? '\u00a0<i class="rx-sl" aria-hidden="true">/</i> ' : '') + (bad.indexOf(i) >= 0 ? '<span class="rx-u">' : '');
        for (j = 0; j < p.length; j += 1) { h += (j ? ' ' : '') + '<span class="rx-l">' + esc(p[j]) + '</span>'; n += 1; }
        h += bad.indexOf(i) >= 0 ? '</span>' : '';
      }
      return h + '</p><p class="rx-ko">' + esc(kor(k)) + '</p>';
    }
    /* 입해석 = 시험지에 나오는 그대로(끊는 자리도 학생이 찾을 답) · 영어로 말하기 = 해석만 */
    if (!bad.length) return h + '<p class="rx-e">' + esc(X.kind === 'en' ? kor(k) : eng(k)) + '</p>';
    p = X.api.rxPairs(str(x.e), str(x.t));
    a = X.kind === 'ih' ? X.api.sayParts(str(x.e)) : null;
    if (!a) { a = []; if (p.al) { for (i = 0; i < p.p.length; i += 1) a.push(p.p[i][1]); } else { a = [kor(k)]; bad = []; } }
    h += '<p class="rx-e">';
    for (i = 0; i < a.length; i += 1) { y = bad.indexOf(i) >= 0; h += (i ? ' ' : '') + (y ? '<span class="rx-u">' : '') + esc(a[i]) + (y ? '</span>' : ''); }
    return h + '</p>';
  }
  /* 글 크기: 30 → 20 가운데 칸에 들어가는 가장 큰 것 · 그래도 길면 문장 칸 안에서만 밀어 봄 */
  function fit() {
    var s = q('.rx-m').lastChild, e = s && s.querySelector('.rx-e,.rx-vo'), z, i;
    if (!e) return;
    z = /rx-vo/.test(e.className) ? [44, 40, 34, 28, 24] : (w.innerWidth >= 768 ? [34, 30, 28, 26, 24, 22, 20] : [30, 28, 26, 24, 22, 20]);
    for (i = 0; i < z.length; i += 1) {
      e.style.fontSize = z[i] + 'px'; e.style.lineHeight = '';
      if (s.scrollHeight <= s.clientHeight + 1 && e.scrollWidth <= e.clientWidth + 1) break;
    }
    if (i === z.length) e.style.lineHeight = '1.34';
    ovf(s);
  }
  /* 아래 · 위에 더 있을 때만 그쪽 끝을 옅게(반쯤 잘린 줄로 보이지 않게) */
  function ovf(s) {
    function more() { s.classList.toggle('ov', s.scrollHeight - s.clientHeight - s.scrollTop > 3); s.classList.toggle('ou', s.scrollTop > 3); }
    s.onscroll = more; more();
  }
  /* 문장 하나를 보임 · hear = 먼저 듣기(쉐도잉) */
  function sentence(hear) {
    var seen = false;
    X.lv = []; X.vi = null; X.va = 1; X.v = null; X.t0 = 0;
    if (!senOk()) { X.P.nth = (X.P.nth || 0) + 1; X.nat = 0; X.bd = null; } else seen = true;
    senDraw(); go(goTx(), 'dim'); fill(0);
    if (X.kind === 'sh') links(shLs()); else links([['again', TX.again], ['skip', TX.skip]]);
    pre(X.P.i); pre(X.P.i + 1);
    if (hear) listen(!seen && X.P.nth > 1 ? 450 : 250); else record();   /* 새 문장은 소리보다 글을 먼저 만나게 */
  }
  function shLs() { return [['hear', TX.hear2], ['again', TX.again], ['skip', TX.skip]]; }
  function curSlot() { var a = q('.rx-k').children, i; for (i = 0; i < a.length; i += 1) a[i].classList.toggle('c', i === X.P.i); }

  /* 쉐도잉: 마이크를 닫고 듣기 → 끝나면 새로 엶(아이폰은 폰 목소리가 나오는 동안 열어 둔 마이크가 죽음) */
  function mute() { var k = X.P && X.P.ks ? X.P.ks[X.P.i] : ''; return X.o.say.none(k ? eng(k) : '') || !!(X.P && X.P.blk >= 2); }   /* 이 문장을 들을 길이 없음(소리 파일도 영어 목소리도) · 이 판에서 두 번 시작을 못 함 */
  /* 쉐도잉: i번째 문장의 소리를 미리 받음 */
  function pre(i) { var k = X.P && X.P.ks ? X.P.ks[i] : ''; if (k && X.kind === 'sh' && X.o.say.pre) X.o.say.pre(eng(k)); }
  function listen(ms) {
    var run, t = eng(X.k), none = mute();
    halt(); run = X.run; X.live = 'listen';
    X.mic.close();
    loop();
    X.lv = []; X.vi = null; X.v = null;
    go(goTx(), 'off'); fill(0);
    lit(-1);
    X.w = wordAt(X.k);
    if (none) { X.nat = 0; cue(TX.read); micBack(run); return; }
    cue(TX.hear);
    X.L = null;
    later(function () {
      var t0 = 0, bd = [];
      X.o.say.one(t, function (ms) {
        if (!X || X.run !== run) return;
        if (ms < 0) { ms = 0; cue(TX.read); paintHead(); }   /* 파일을 못 받았고 폰 목소리도 없음 */
        X.nat = ms; X.bd = bd.length >= X.w.n * 0.6 ? bd : null;
        X.L = null;
        lit(-1);
        micBack(run);
      }, function () {   /* 누름 밖이라 막힘 · 목소리가 시작을 못 하는 폰 */
        if (!X || X.run !== run) return;
        X.P.blk = (X.P.blk || 0) + 1;
        if (mute()) { X.nat = 0; X.bd = null; X.L = null; lit(-1); cue(TX.read); paintHead(); micBack(run); return; }
        X.live = 'blk'; X.L = null; lit(null); cue(TX.blk); go('듣기', 'on');
      }, function (ev, at, ms) {   /* ms = 파일에 적힌 시각(없으면 지금 잼) */
        var j;
        if (!X || X.run !== run) return;
        if (ev === 'start') { t0 = now(); X.L = { t0: t0, d: expMs('sh', { e: t }) * 0.9 / X.o.say.rate(), i: -1, b: false }; }
        if (ev === 'word' && X.L) {
          for (j = X.w.n - 1; j > 0 && X.w.c[j] > at; j -= 1) { /* 그 글자가 든 낱말 */ }
          bd[j] = ms >= 0 ? ms : now() - t0; X.L.b = true; X.L.i = j; lit(j);
        }
      });
    }, ms || 250);
  }
  function micBack(run) {
    var a = later(function () { cue(TX.allow); }, 1500), b = later(function () { cue(TX.slow, way()); links([['stop', '그만']]); }, 8000);
    function clr() { clearTimeout(a); clearTimeout(b); }
    X.live = 'listen';
    X.mic.open(function () {
      clr();
      if (!X || X.run !== run) return;
      links(shLs());
      if (X.mic.ac && X.mic.ac.state !== 'running') X.mic.wake();
      record();
    }, function (e) {
      clr();
      if (!X || X.run !== run) return;
      if (NO.test(str(e && e.name))) micErr(str(e.name)); else lost();   /* 거절 = 허락하는 길을 알림(되풀이해 묻지 않음) */
    });
  }
  /* 낱말의 시작 자리: 글자 수 비례(0~1) · 글자 차례 c */
  function wordAt(k) {
    var a = words(eng(k)), o = { n: a.length, f: [], c: [] }, i, s = 0, c = 0;
    for (i = 0; i < a.length; i += 1) { o.f.push(s); o.c.push(c); s += a[i].length + 1.5; c += a[i].length + 1; }
    for (i = 0; i < a.length; i += 1) o.f[i] /= s;
    return o;
  }
  /* 빛: i = 지금 낱말 · −1 = 아직 · null = 빛 없음 */
  function lit(i) {
    var a = X.sen ? X.sen.querySelectorAll('.rx-l') : [], j, s, y;
    if (!X.sen) return;
    X.sen.classList.toggle('rx-lit', i !== null);
    for (j = 0; j < a.length; j += 1) a[j].className = 'rx-l' + (i === null ? '' : (j < i ? ' pa' : (j === i ? ' on' : '')));
    /* 칸보다 긴 문장만: 빛이 아래로 나가기 전에 문장 칸이 따라 올라감 */
    s = X.sen;
    if (s.scrollHeight <= s.clientHeight + 1) return;
    if (i === null || i <= 0) { s.scrollTop = 0; return; }
    if (!a[i]) return;
    y = a[i].getBoundingClientRect().bottom - s.getBoundingClientRect().top;
    if (y > s.clientHeight - 50) { try { s.scrollTo({ top: s.scrollTop + y - s.clientHeight * 0.5, behavior: still() ? 'auto' : 'smooth' }); } catch (e) { s.scrollTop += y - s.clientHeight * 0.5; } }
  }

  function record() {
    var run, c;
    X.run += 1; run = X.run; X.live = 'arm';
    X.lv = []; X.vi = null; X.va = 1; X.said = false; X.hint = '';
    c = X.mic.rec(X.api, function () {
      var P;
      if (!X || X.run !== run) return;
      P = X.P;
      X.t0 = c.t0; X.live = 'live'; X.L = null; X.dl = []; X.off = 0; X.fz = null; X.dm = 0;
      X.v = vadNew({ kind: X.kind, exp: exp(X.k, X.nat), fst: !(X.R && X.R[0] === X.kind && X.R[1].length > 1), base: X.base, fail: P.tries[X.k] || 0 });
      X.mic.z0 = 0;
      if (X.miss) { cue(TX.shrt); setTimeout(function () { if (X && X.run === run && X.cue === esc(TX.shrt)) cue(TX.cue[X.kind]); }, 1800); }   /* «다시»를 보인 뒤 안내로 */
      else if (X.kind === 'sh') {   /* 말할 차례가 된 것을 1.2초 크게 */
        c.cue = mute() ? TX.read : TX.cue.sh;
        cue(c.cue, '', true);
        later(function () { if (X.cue === esc(c.cue)) cue(c.cue); }, 1200);
      } else cue(TX.cue[X.kind]);
      if (X.kind === 'sh') lit(0);   /* 첫 낱말을 먼저 켜 둠(빛은 말을 시작해야 움직이므로 서로 기다리지 않게) */
      X.miss = false;
      go(goTx(), X.man ? 'on' : 'dim');
      tick(step);
    }, function () { if (X && X.run === run) lost(); });
    if (!c) { if (X.mic.alive()) micErr('NotSupportedError'); else lost(); return; }   /* 마이크가 끊겨서 못 만든 것은 폰 탓이 아님 */
    X.rec = c;
  }
  function step(t, r) {
    var v = X.v, a, i, j, on0 = v.first;
    if (r < 0) {   /* 소리를 못 잼 = 손으로만 */
      if (!X.man) { X.man = true; go(goTx(), 'on'); }
      if (t - X.t0 >= CAP) next('cap');
      return;
    }
    if (X.man) { X.man = false; go(goTx(), 'dim'); }
    vadPush(v, t, r);
    i = Math.floor((t - X.t0) / STEP);
    X.lv[i] = Math.max(X.lv[i] || 0, toH(r, v.base));
    freeze(t, v);
    if (X.fz === null) { j = Math.floor((t - X.t0 - X.off) / STEP); X.dl[j] = Math.max(X.dl[j] || 0, toH(r, v.base)); }
    X.base = v.base;
    /* 줄은 확인(120ms)을 기다리지 않고 바로 그림 · 말이 아니었으면 옅어짐 */
    if (X.vi === null && v.cand !== null) { X.vi = Math.max(0, i - 1); X.va = 1; X.va0 = 0; }
    if (X.vi !== null && v.first === null && v.cand === null) { if (!X.va0) X.va0 = t; X.va = clamp(1 - (t - X.va0) / 180, 0, 1); if (X.va <= 0) { X.vi = null; X.va0 = 0; } } else if (X.va0) { X.va0 = 0; X.va = 1; }
    a = vadAct(v, X.auto);
    if (!X.rest && vadSlow(v)) X.rest = true;   /* 생각하며 말하는 학생 = 이 판 내내 넉넉히 */
    if (v.first !== null && v.spoken >= SHORT && !X.said) { X.said = true; go(null, 'on'); if (X.hint) { X.hint = ''; cue(TX.cue[X.kind]); } }
    if (on0 === null && v.first !== null && X.kind === 'sh') X.L = { t0: v.first, d: (X.nat || exp(X.k)) * 1.15, i: -1, b: false, bd: X.nat ? X.bd : null, k: 1.15 };
    fillTo(a.p);
    if (a.p > 0 && !X.told) { X.told = true; X.hint = 'auto'; cue(TX.auto); }
    if (a.act === 'next' || a.act === 'cap') next(a.act);
    else if (a.act === 'short') retry(true);
    else if (a.act === 'stall') stall();
    else if (a.act && X.hint !== a.act) { X.hint = a.act; cue(TX[a.act]); }
  }
  function fillTo(p) { fill(p); }
  function bump() { var P = X.P; P.tries[X.k] = Math.min(2, (P.tries[X.k] || 0) + 1); }   /* 못 들었으면 이 문장의 문턱을 한 단 낮춤 */
  function stall() { bump(); pause(TX.stall, true); }
  function retry(miss) {   /* 같은 문장 다시(문장 · 단추는 그대로) */
    if (miss) bump();
    recKill(X.rec); X.rec = null; fill(0); X.L = null;
    if (X.kind === 'sh') lit(0);
    X.miss = miss;
    record();
  }
  /* 다음 문장 · why: tap 누름 · next 저절로 · cap 45초 */
  function next(why) {
    var P = X.P, c = X.rec, v = X.v, k = X.k, kind = X.kind, end, lv, segs = [], i, last, o, fresh = 0, t = now(), id = cid(kind, k), me = X, hi = 0, i2;
    if (X.live !== 'live' || !c) return;
    if (!X.man && v.spoken < SHORT) { if (why === 'cap') stall(); else retry(true); return; }
    X.live = 'move'; X.run += 1;
    clearInterval(X.iv); X.iv = 0;
    /* 이 학생의 빠르기 → 다음 문장의 예상 시간 */
    if (!X.man && PACE[kind]) { if (!X.R || X.R[0] !== kind) X.R = [kind, []]; X.R[1].push(v.spoken / Math.max(1, units(kind, exWd(k)))); }
    end = why === 'tap' ? 250 : 0;
    lv = X.lv.slice(0);
    for (i = 0; i < lv.length; i += 1) { lv[i] = lv[i] || 0; hi = Math.max(hi, lv[i]); }
    for (i = 0; i < lv.length; i += 1) lv[i] = lv[i] * 0.95 / Math.max(hi, 0.3);   /* 작은 목소리도 줄이 보이게 가장 큰 소리에 맞춤 */
    if (!X.man) { for (i = 0; i < v.segs.length && i < 40; i += 1) segs.push([Math.max(0, Math.round(v.segs[i][0] - X.t0 - (!i && vadThr(v) > 0.02 ? 300 : 80))), Math.round(Math.min(t + end, v.segs[i][1] + 150) - X.t0)]); }   /* 여린 끝 음절까지 들리게 앞 0.08 · 뒤 0.15초 여유(틈은 0.3초 위라 안 겹침) · 시끄러운 곳에서는 첫 음절이 문턱에 걸치므로 맨 앞만 0.3초 */
    o = { id: id, sig: sig(kind, k), base: unk(kind, k) ? '?' : str(st(kind, k).at), at: Date.now(), ms: Math.min(CAP, Math.round(t - X.t0 + end)), wv: X.man ? '' : X.api.rxWave(lv, 96), seg: segs.length ? segs : null,
      lat: X.man || !segs.length ? null : Math.max(0, Math.round(v.first - X.t0)), nat: kind === 'sh' ? X.nat || 0 : 0, me: segs.length ? Math.round(v.segs[v.segs.length - 1][1] - v.first) : Math.round(t - X.t0) };
    o.lv = o.wv ? X.api.rxUnwave(o.wv) : [];
    if (X.clips[id] && X.clips[id].url) { try { URL.revokeObjectURL(X.clips[id].url); } catch (e) { /* 없음 */ } }
    X.clips[id] = o; delete P.skip[k];
    X.rec = null;
    fly(P.i, o);
    drain(); go(null, 'dim');   /* 넘어가는 동안 회색으로 번쩍이지 않게(누름은 live 때만 받음) */
    for (i = P.i + 1; i < P.ks.length && told(X.kind, P.ks[i]); i += 1) { /* 말해 둔 것은 건너뜀 */ }
    last = P.one || i >= P.ks.length;
    X.nx = { last: !!last, i: i };
    recEnd(c, end, function (b, mime) {
      if (!b || b.size > (me.api.REC_MAX_BYTES || 1048576)) { delete me.clips[id]; } else {
        o.blob = b; o.mime = mime;
        toBuf(b).then(function (u) { if (!u) { o.kp = false; return; } keep({ id: id, sig: o.sig, base: o.base, at: o.at, buf: u, mime: mime, ms: o.ms, wv: o.wv, seg: o.seg, lat: o.lat, nat: o.nat, me: o.me }).then(function (y) { o.kp = y !== null; }); });
      }
      if (X !== me) return;
      if (last || kind === 'sh') me.mic.close();
      /* 진동은 줄이 칸에 닿을 때(떠난 뒤 0.25초) · 다음 녹음(0.3초)에 걸릴 만큼 늦었으면 뺌 */
      i2 = 250 - (now() - t);
      if (i2 >= 0) setTimeout(function () { try { if (w.navigator.vibrate) w.navigator.vibrate(12); } catch (e) { /* 없음 */ } }, i2);
      go2();
    });
    later(go2, still() ? 0 : 300);
    function go2() {
      fresh += 1;
      if (fresh < 2 || X !== me || X.live !== 'move') return;
      if (last) { P.lost = false; finish(); return; }
      P.i = i;
      if (P.lost) { P.lost = false; X.live = 'arm'; sentenceShow(); pause(kind === 'vo' ? TX.lostV : TX.lost, false); return; }
      sentence(kind === 'sh');
    }
  }
  function skip() {
    var P = X.P, i, last;
    recKill(X.rec); X.rec = null; X.o.say.stop();
    X.el.classList.remove('hold'); cue('\u00a0');
    X.live = 'move'; X.run += 1; clearInterval(X.iv); X.iv = 0;
    P.skip[X.k] = 1; X.vi = null; X.lv = [];
    q('.rx-k').children[P.i].classList.add('x');
    fill(0);
    for (i = P.i + 1; i < P.ks.length && told(X.kind, P.ks[i]); i += 1) { /* 없음 */ }
    last = P.one || i >= P.ks.length;
    if (last) { X.mic.close(); finish(); return; }
    P.i = i;
    if (!X.raf) loop();
    wake(true);
    if (!X.mic.st && X.kind !== 'sh') { micOn(300, true); sentenceShow(); return; }   /* 멈춘 뒤 넘김 = 마이크부터 */
    sentence(X.kind === 'sh');
  }
  function senOk() { return !!X.sen && X.sen === q('.rx-m').lastChild && X.sk === X.P.ks[X.P.i]; }   /* 그 문장이 이미 보임 = 다시 안 그림 */
  function senDraw() { X.k = X.P.ks[X.P.i]; if (!senOk()) { X.sen = layer(senHTML(X.k), '', true); X.sk = X.k; X.sa = now(); fit(); } paintHead(); curSlot(); }
  function sentenceShow() { senDraw(); go(goTx(), 'off'); }
  /* 줄이 작아지며 그 칸에 앉음(380ms) */
  function fly(i, o) {
    var cv = q('.rx-v canvas'), s = q('.rx-k').children[i], f, a, b, wd, root, t = s.firstChild;
    drawLv(t, o.lv, GOLD);
    if (still() || X.vi === null) { s.className = 'f'; X.vi = null; X.lv = []; return; }
    a = cv.getBoundingClientRect(); b = t.getBoundingClientRect(); root = X.el.getBoundingClientRect();
    wd = Math.max(30, Math.min(a.width - 20, (X.hx || a.width) + 6) - 14);   /* 그려진 데까지만 */
    f = d.createElement('canvas'); f.className = 'rx-fly';
    f.style.width = wd + 'px'; f.style.height = a.height + 'px'; f.style.left = (a.left - root.left + 14) + 'px'; f.style.top = (a.top - root.top) + 'px';
    X.el.appendChild(f);
    f.width = Math.round(wd * cv.width / a.width); f.height = cv.height;
    try { f.getContext('2d').drawImage(cv, -Math.round(14 * cv.width / a.width), 0); } catch (e) { /* 없음 */ }
    X.vi = null; X.lv = [];
    f.getBoundingClientRect();
    f.style.transition = 'transform 380ms ' + E1 + ',opacity 110ms linear 280ms';
    f.style.transform = 'translate(' + (b.left - a.left - 14) + 'px,' + (b.top - a.top) + 'px) scale(' + (b.width / wd) + ',' + (b.height / a.height) + ')';
    f.style.opacity = '0';
    t.style.transition = 'opacity 120ms linear 260ms'; s.className = 'f';
    /* 닿는 순간 칸 바탕이 켜졌다가 가라앉음 */
    setTimeout(function () { var u = s.lastChild; u.style.opacity = '1'; u.getBoundingClientRect(); u.style.transition = 'opacity 320ms linear'; u.style.opacity = '0'; }, 300);
    setTimeout(function () { if (f.parentNode) f.parentNode.removeChild(f); t.style.transition = ''; }, 420);
  }
  /* 멈춤: 그 문장만 버림 · 앞에서 말한 것은 그대로 */
  function lost() {
    var l = X && X.live;
    if (!l || l === 'hold') return;
    if (l === 'move') { X.mic.close(); X.P.lost = true; return; }   /* 앞 문장을 담는 중 = 담고 나서 멈춤 */
    if (l === 'listen' || l === 'ask' || l === 'ready' || l === 'arm' || l === 'live' || l === 'blk') pause(X.kind === 'vo' ? TX.lostV : TX.lost, false);
  }
  function pause(t, sk) {
    if (X.live === 'move' && X.nx) { X.P.i = X.nx.i; X.sk = ''; }   /* 넘어가는 사이에 멈춤 = 다음 문장에서 */
    halt(); X.mic.close(); wake(false); unfade();
    X.live = 'hold'; X.vi = null; X.lv = []; X.L = null;
    if (!senOk()) sentenceShow();
    lit(null); fill(0);
    drawLive(q('.rx-v canvas'), [], null, 0, 1, true, 0, true);
    X.el.classList.add('hold');
    cue(t, '', true); go(TX.go, 'on');
    links(sk ? [['skip', TX.skip]] : []);
  }
  function resume() {
    X.el.classList.remove('hold');
    go(goTx(), 'off'); links([]);
    if (X.kind === 'sh') { X.mic.wake(); X.o.say.prime(); X.run += 1; wake(true); loop(); sentence(true); return; }
    loop(); micOn(300, true); wake(true);
  }
  /* 줄에 보이는 시간(ms): 0.6초 넘게 조용하면 멈췄다가 다시 말하면 이어짐 — 그림만(녹음 · 담는 줄 X.lv · 구간은 그대로) */
  function shown(t) {
    var s = X.fz !== null ? X.fz : t - X.t0 - X.off;
    X.dm = Math.max(X.dm, s);
    return X.dm;
  }
  function freeze(t, v) {
    var on = v.first !== null && !v.hi && v.cand === null && t - v.last > LEAD;
    if (on && X.fz === null) X.fz = Math.max(X.dm, t - X.t0 - X.off);
    else if (!on && X.fz !== null) { X.off = t - X.t0 - X.fz; X.fz = null; }
  }
  /* 그리기 한 바퀴(멈춤 장면 · 다른 장면에서는 안 돎) */
  function loop() {
    var x = X;
    if (X.raf) w.cancelAnimationFrame(X.raf);
    function f() {
      var t, L, p, j, ink;
      if (X !== x || X.mode !== 'speak' || X.live === 'hold') { if (X === x) X.raf = 0; return; }
      X.raf = w.requestAnimationFrame(f);
      t = now();
      if (X.ring && q('.rx-rdy canvas')) drawRing(q('.rx-rdy canvas'), (t - X.ring[0]) / X.ring[1]);
      ink = X.kind !== 'sh' ? null : (X.live === 'live' ? t - X.t0 : -1);   /* 쉐도잉: 듣는 동안은 회색 점 → 녹음이 열리면 금색으로 숨 쉼 */
      if (!X.man) X.hx = drawLive(q('.rx-v canvas'), X.dl, X.vi, X.vi === null ? 0 : shown(t) / STEP, X.va, still(), t, false, ink);
      else drawLive(q('.rx-v canvas'), [], null, 0, 1, still(), t, false, ink);
      L = X.L;
      if (L && !L.b && X.w) {
        p = (t - L.t0) / L.d; j = L.i;
        if (L.bd) { while (j + 1 < X.w.n && (L.bd[j + 1] == null || L.bd[j + 1] * L.k <= t - L.t0)) j += 1; } else { while (j + 1 < X.w.n && X.w.f[j + 1] <= p) j += 1; }
        if (L.k && p > 1.05) j = X.w.n;   /* 다 지나감 */
        if (j !== L.i) { L.i = j; lit(j); }
      }
    }
    X.raf = w.requestAnimationFrame(f);
  }
  /* 말하는 동안 화면 꺼짐 막기 */
  function wake(on) {
    var x = X, p;
    if (!on) { x.wk = 0; if (x.wl) { try { p = x.wl.release(); if (p && p.then) p.then(null, function () { /* 없음 */ }); } catch (e) { /* 없음 */ } x.wl = null; } return; }
    x.wk = 1;
    try { p = w.navigator.wakeLock && w.navigator.wakeLock.request('screen'); } catch (e1) { p = null; }
    if (p && p.then) p.then(function (s) { if (X === x && x.wk) { if (x.wl) s.release(); else x.wl = s; } else s.release(); }, function () { /* 없음 */ });
  }

  /* ---------------------------------------------------------------- 끝 → 제출 → 견주기 */
  function finish() {
    var P = X.P, a = q('.rx-k').children, pos = {}, i;
    X.live = ''; wake(false);
    if (X.raf) { w.cancelAnimationFrame(X.raf); X.raf = 0; }
    for (i = 0; i < P.ks.length; i += 1) { if (a[i]) pos[P.ks[i]] = a[i].firstChild.getBoundingClientRect(); }
    if (P.one) { X.P = { ks: P.all, i: 0, skip: P.skip, one: null, all: P.all, tries: {} }; }
    setTimeout(function () {
      if (!X || X.mode !== 'speak' || X.live !== '') return;
      if (P.one && X.was && !unsent().length) compare(X.was[0], X.was[1]); else endScene(P.one ? null : pos);   /* 다시 말하려다 넘김 = 새로 낼 것이 없음 → 견주던 자리로 */
    }, still() || P.one ? 0 : 160);
  }
  function said() { var a = X.P.ks, o = [], i; for (i = 0; i < a.length; i += 1) { if (clip(a[i])) o.push(a[i]); } return o; }
  function unsent() { var a = said(), o = [], i; for (i = 0; i < a.length; i += 1) { if (!clip(a[i]).sent) o.push(a[i]); } return o; }
  function sumTx(a) {
    var i, c, n = 0, s = 0, o = 0, m = 0;
    for (i = 0; i < a.length; i += 1) { c = clip(a[i]); if (X.kind === 'sh') { if (c.nat) { o += c.nat; m += c.me; } } else if (c.lat != null) { n += 1; s += c.lat; } }
    if (o) return '원래 소리 ' + Math.max(1, Math.round(o / 1000)) + '초 · 내 소리 ' + Math.max(1, Math.round(m / 1000)) + '초';
    if (n) return '평균 ' + sec1(s / n) + '초 만에 말을 시작했어요';
    return '';
  }
  function rowHTML(k, done) {
    var c = clip(k), s = st(X.kind, k), x = it(k), h, p, i, b, t = X.kind, tag = '';
    if (done && !(c && c.sent)) tag = s.st === 'ok' ? '<span class="rx-tg g">좋아요</span>' : (s.st === 'sent' ? '<span class="rx-tg">냈어요</span>' : '');
    h = '<div class="rx-r' + (done ? '' : ' ln') + (c && c.sent ? ' sent' : '') + '" data-k="' + esc(k) + '">';
    if (!done || t === 'vo') h += '<p class="rx-q' + (t === 'vo' ? ' vo' : '') + '">' + esc(t === 'vo' ? x.w : (t === 'en' ? kor(k) : eng(k))) + tag + '</p>';
    if (done) {
      h += '<div class="rx-an k-' + t + '">';
      if (t === 'vo') h += '<p class="rx-one k">' + esc(x.m) + '</p>';
      else {
        p = X.api.rxPairs(str(x.e), str(x.t));
        if (p.al && p.p.length > 1) { for (i = 0; i < p.p.length; i += 1) h += '<div class="rx-pr"><p>' + esc(p.p[i][0]) + (i ? '' : tag) + '</p><p>' + esc(p.p[i][1]) + '</p></div>'; } else h += '<p class="rx-one">' + esc(eng(k)) + tag + '</p><p class="rx-one k">' + esc(kor(k)) + '</p>';
      }
      h += '</div>';
    }
    if (c) {
      h += '<div class="rx-pl"><button class="rx-wv" type="button" data-a="play" data-k="' + esc(k) + '" aria-label="내 소리 듣기">' + IC.play + '<span class="rx-cv"><canvas></canvas><canvas class="t"></canvas><u></u></span><span class="rx-tm">' + mmss(c.ms) + '</span></button>' +
        (done ? '' : '<button class="rx-tb" type="button" data-a="one" data-k="' + esc(k) + '">다시 말하기</button>') + '</div>';
      if (c.er) h += '<p class="rx-er" role="alert">' + esc(c.er) + '</p>';
      if (done && t === 'sh' && c.nat) {
        b = Math.max(c.nat, c.me);
        h += '<div class="rx-ln" aria-label="원래 ' + sec1(c.nat) + '초 · 나 ' + sec1(c.me) + '초"><span>원래</span><i style="width:' + (c.nat * 100 / b).toFixed(1) + '%"></i><span>' + sec1(c.nat) + '초</span><span>나</span><i class="me" style="width:' + (c.me * 100 / b).toFixed(1) + '%"></i><span>' + sec1(c.me) + '초</span></div>';
      }
    } else if (!done) h += '<div class="rx-pl"><span class="rx-no">아직 안 말했어요</span><button class="rx-tb" type="button" data-a="one" data-k="' + esc(k) + '">말하기</button></div>';
    if (done) {
      h += '<div class="rx-ac">' + (X.o.say.none(sayT(k), sayW(k)) ? '' : (t === 'sh' && c ? '<button class="rx-tb" type="button" data-a="pair" data-k="' + esc(k) + '">' + IC.vol + '원래 → 나</button>' : '') + '<button class="rx-tb" type="button" data-a="orig" data-k="' + esc(k) + '">' + (t === 'sh' && c ? '' : IC.vol) + (t === 'ih' ? '영어 듣기' : '원래 소리') + '</button>') +
        '<button class="rx-tb" type="button" data-a="one" data-k="' + esc(k) + '">다시 말하기</button></div>';
    }
    return h + '</div>';
  }
  function paintRows() {
    var a = qa('.rx-r'), i, c, v;
    ovf(q('.rx-m').lastChild);
    for (i = 0; i < a.length; i += 1) {
      c = clip(a[i].getAttribute('data-k')); v = a[i].querySelectorAll('.rx-cv canvas');
      if (!c || !v.length) continue;
      drawLv(v[0], c.wv ? lvOf(c) : [0, 0], GRAY); drawLv(v[1], c.wv ? lvOf(c) : [0, 0], GOLD);
    }
  }
  function endScene(pos) {
    var P = X.P, a = said(), n = a.length, h, i, r, c, b, e, low = 0;
    X.run += 1;
    h = '<h2 class="rx-et" tabindex="-1">' + (!n ? '아직 말한 ' + (X.kind === 'vo' ? '어휘가' : '문장이') + ' 없어요' : (!X.job && (unsent().length < n || unsent().every(function (k) { return reOne(X.kind, k); })) ? '다시 말한 ' + unit(unsent().length) : josa(n) + (n === P.ks.length ? ' 다' : '') + ' 말했어요')) + '</h2><p class="rx-es">' + esc(sumTx(a)) + '</p><div class="rx-li">';
    for (i = 0; i < P.ks.length; i += 1) h += rowHTML(P.ks[i], false);
    mode('end'); X.done = false;
    r = layer(h + '</div>', 'top');
    head(X.o.back || '목록', nm(X.kind), '');
    X.cue = null; cue('');
    fill(0); endGo();
    paintRows();
    if (pos && !still()) {   /* 쌓인 칸이 줄로 펼쳐짐 */
      r.style.transition = 'none'; r.style.opacity = '1'; r.style.transform = 'none';
      e = r.querySelectorAll('.rx-et,.rx-es,.rx-q,.rx-tm,.rx-tb,.rx-wv svg,.rx-no');
      for (i = 0; i < e.length; i += 1) { e[i].style.opacity = '0'; }
      c = r.querySelectorAll('.rx-r');
      for (i = 0; i < c.length; i += 1) {
        e = c[i].querySelector('.rx-cv'); b = pos[c[i].getAttribute('data-k')];
        if (!e || !b || !b.width) continue;
        a = e.getBoundingClientRect();
        e.style.transform = 'translate(' + (b.left - a.left) + 'px,' + (b.top - a.top) + 'px) scale(' + (b.width / a.width) + ',' + (b.height / a.height) + ')';
        e.querySelector('.t').style.cssText = 'transition:none;opacity:1';   /* 칸에 있던 색 그대로 떠나 자리에 앉으며 옅어짐 */
        low = Math.max(low, b.bottom);
      }
      for (i = 0; i < c.length; i += 1) { c[i].style.transition = 'none'; c[i].style.borderTopColor = 'transparent'; }
      /* 칸은 스크롤 칸 바깥(아래)에 있음 → 날아오는 동안만 거기까지 보이게 */
      r.classList.add('fly'); r.style.clipPath = r.style.webkitClipPath = 'inset(0 0 ' + Math.min(0, r.getBoundingClientRect().bottom - low - 4) + 'px 0)';
      later(function () { r.classList.remove('fly'); r.style.clipPath = r.style.webkitClipPath = ''; ovf(r); for (var j = 0; j < c.length; j += 1) { c[j].style.transition = ''; c[j].style.borderTopColor = ''; } }, 460 + c.length * 30);
      r.getBoundingClientRect();
      for (i = 0; i < c.length; i += 1) { e = c[i].querySelector('.rx-cv'); if (e) { e.style.transition = 'transform 420ms ' + E1 + ' ' + (i * 30) + 'ms'; e.style.transform = 'none'; e.querySelector('.t').style.cssText = 'transition:opacity 400ms linear ' + (990 + c.length * 30) + 'ms;opacity:0'; } c[i].style.transition = 'border-color 220ms linear 260ms'; c[i].style.borderTopColor = ''; }
      e = r.querySelectorAll('.rx-et,.rx-es,.rx-q,.rx-tm,.rx-tb,.rx-wv svg,.rx-no');
      for (i = 0; i < e.length; i += 1) { e[i].style.transition = 'opacity 260ms linear 360ms'; e[i].style.opacity = '1'; }
      later(bare, 1500 + c.length * 30);
    }
    focus('.rx-et');
  }
  /* 끝 장면이 들어올 때 붙인 인라인 값을 걷음(다 앉은 뒤 · 그 전에 제출을 누르면 그때) */
  function bare() {
    var e = qa('.rx-et,.rx-es,.rx-q,.rx-tm,.rx-tb,.rx-wv svg,.rx-no'), i;
    for (i = 0; i < e.length; i += 1) { e[i].style.transition = ''; e[i].style.opacity = ''; }
    e = qa('.rx-cv .t');
    for (i = 0; i < e.length; i += 1) e[i].style.cssText = '';
  }
  function endGo() {
    var u = unsent(), i, er = false;
    for (i = 0; i < u.length; i += 1) { if (clip(u[i]).er) er = true; }
    q('.rx-m~.rx-go span').setAttribute('aria-live', X.job ? 'polite' : 'off');
    if (X.job) { cue(''); go(X.jt, 'off'); links([]); return; }
    if (!said().length) { go('다시 말해 보기', 'on'); links([]); return; }
    go(er ? '다시 보내기' : '원장 선생님께 제출', 'on');
    links([['all', '모두 듣기']]);
  }
  /* 보내는 동안 줄의 단추는 옅게 · 안 눌림 */
  function dimRows(on) {
    var a = qa('.rx-li button'), i;
    X.el.classList.toggle('job', on);
    for (i = 0; i < a.length; i += 1) { if (on) a[i].setAttribute('aria-disabled', 'true'); else a[i].removeAttribute('aria-disabled'); }
  }
  var LIMIT = 45000;
  function send() {
    var x = X, kind = X.kind, list = unsent(), i = 0, on = 0, ok = 0, lamp = [], at = 0, seen = 0, pt = 0, fin = false, last = 0, tot = list.length, o = X.o, gone = null, api = X.api, cs = list.map(clip), P0 = X.P, J = { join: join };
    if (X.job || !list.length) return;
    X.all = 0; hush(); bare();
    JOBS[x.pre] = J;
    X.job = 1; o.on.dirty(); o.hold(1);
    for (i = 0; i < list.length; i += 1) { if (clip(list[i]).er) { clip(list[i]).er = ''; } }
    i = 0;
    X.jt = '0 / ' + tot + ' 보내는 중'; endGo(); dimRows(true);
    var er = qa('.rx-er');
    for (var j = 0; j < er.length; j += 1) er[j].parentNode.removeChild(er[j]);
    function row(k) { var a = X === x ? qa('.rx-r') : [], n; for (n = 0; n < a.length; n += 1) { if (a[n].getAttribute('data-k') === k) return a[n]; } return null; }
    function one(n) {
      var k = list[n];
      var id = x.pre + kind + '|' + k, c = cs[n], b = c.mime ? api.recBase(c.mime) : '', late = false, to;
      on += 1;
      function good() {
        var e = x.st[kind][k];
        if (!SENT[id]) SENT[id] = [];
        if (!e || e.at) SENT[id].push(str(e && e.at));
        x.st[kind][k] = { st: 'sent' };
        c.sent = 1; c.er = ''; ok += 1;
        sentOne(x, id, c);
      }
      new Promise(function (fine) {
        to = setTimeout(function () { late = true; fine({ ok: false, err: 'network' }); }, LIMIT);   /* 답이 영영 안 오는 때 */
        (b && c.blob ? api.rxSend(x.key, x.set.id, kind, k, c.blob, b, { ms: c.ms, wv: c.wv, seg: c.seg }) : Promise.resolve({ ok: false, err: 'mime' })).then(null, function () { return { ok: false, err: 'network' }; }).then(function (r) {
          clearTimeout(to);
          if (!late) { fine(r); return; }
          if (!r || !r.ok || c.sent) return;
          good();   /* 늦게 들어감 */
          if (X === x && X.kind === kind && X.mode === 'end' && !X.done && !X.job && !X.live) done();
        });
      }).then(function (r) {
        var e = r && r.err;
        lamp[n] = 2;
        on -= 1;
        if (r && r.ok) {
          good();
          lamp[n] = 1;
        } else if (e === 'pick') { delete x.clips[id]; drop(id); x.gone = 1; x.ks = x.ks.filter(function (y) { return y !== k; }); if (x.P) x.P.ks = x.P.ks.filter(function (y) { return y !== k; });
        } else if (e === 'key' || e === 'consent' || e === 'old' || e === 'preview' || e === 'none') gone = r;
        else { c.er = o.tx.err(e || 'error'); x.unk[id] = 1; }   /* 답만 잃고 들어갔을 수도 있음 */
        light();
        more();
      });
    }
    function more() {
      while (!gone && i < list.length && on < 3) { i += 1; one(i - 1); }
      if (on || (!gone && i < list.length)) return;
      o.hold(-1); fin = true;
      if (gone || X !== x || X.mode !== 'end') { clearTimeout(pt); done(); } else light();
    }
    /* 올라간 줄을 위에서부터 0.14초씩 벌려 켬 · 단추의 숫자도 함께(아직 안 올라간 줄은 기다리고, 못 올라간 줄은 건너뜀) */
    function light() {
      var el, t = now(), wait = still() ? 0 : 140;
      clearTimeout(pt); pt = 0;
      if (X !== x || X.mode !== 'end') { if (fin) done(); return; }   /* 줄이 켜지는 사이에 나감 */
      while (at < list.length && lamp[at]) {
        if (lamp[at] === 1) {
          if (last && t - last < wait) { pt = setTimeout(light, wait - (t - last)); return; }
          el = row(list[at]); if (el) el.classList.add('sent');
          seen += 1; last = t; go(seen + ' / ' + tot + ' 보내는 중', 'off');
        }
        at += 1;
      }
      if (fin && at >= list.length) pt = setTimeout(done, still() || !last ? 0 : Math.max(0, 400 - (t - last)));
    }
    function done() {
      x.job = 0; if (JOBS[x.pre] === J) delete JOBS[x.pre];
      if (X !== x) return;
      if (gone && x.o.on.gone(gone)) return;
      if (gone) { X.err = [o.tx.err(gone.err), '']; start(); return; }
      if (!unsent().length && said().length) {
        if (X.redo[kind] >= 0 && !X.was) { X.redo[kind] += size(); if (X.redo[kind] >= X.ks.length) delete X.redo[kind]; }
        X.was = null;
        if (X.mode === 'end' && !X.done) reveal();
        return;
      }
      cue(ok >= tot ? '' : (ok ? josa(tot - ok) + ' 못 보냈어요' : '보내지 못했어요') + (soft() ? ' · 나가면 사라져요' : ' · 폰에 남아 있어요'));   /* 다 들어갔는데 남은 것 = 그 사이 새로 말한 것 */
      if (!said().length) { cue(''); start(); return; }
      reRows(false); dimRows(false);
      endGo();
    }
    /* 보내는 중에 나갔다 다시 엶: 새로 보내지 않고 이 보내기를 새 화면에 이음 */
    function join() {
      var y = x, n;
      x = X; X.kind = kind; X.redo = y.redo; X.unk = y.unk;
      for (n = 0; n < P0.ks.length; n += 1) { if (y.clips[cid(kind, P0.ks[n])]) X.clips[cid(kind, P0.ks[n])] = y.clips[cid(kind, P0.ks[n])]; }
      X.P = { ks: P0.ks.slice(0), i: 0, skip: P0.skip, one: null, all: P0.ks, tries: {} };
      X.job = 1; X.jt = seen + ' / ' + tot + ' 보내는 중';
      endScene(null); dimRows(true); light();
    }
    more();
  }
  /* 줄을 다시 그림(있던 줄은 제자리에서 새 자리로 미끄러짐) */
  function reRows(done) {
    var box = q('.rx-li'), a = qa('.rx-r'), top = {}, i, h = '', y, ks = X.P.ks;
    for (i = 0; i < a.length; i += 1) top[a[i].getAttribute('data-k')] = a[i].getBoundingClientRect().top;
    for (i = 0; i < ks.length; i += 1) { if (!done || !X.cmpSent || clip(ks[i])) h += rowHTML(ks[i], done); }
    box.innerHTML = h;
    paintRows();
    if (still()) return;
    a = qa('.rx-r');
    for (i = 0; i < a.length; i += 1) {
      y = top[a[i].getAttribute('data-k')];
      if (y == null) continue;
      a[i].style.transform = 'translateY(' + (y - a[i].getBoundingClientRect().top) + 'px)';
    }
    y = qa('.rx-an,.rx-ln,.rx-ac');
    for (i = 0; i < y.length; i += 1) y[i].style.opacity = '0';
    box.getBoundingClientRect();
    for (i = 0; i < a.length; i += 1) { a[i].style.transition = 'transform 380ms ' + E1; a[i].style.transform = 'none'; }
    for (i = 0; i < y.length; i += 1) { y[i].style.transition = 'opacity 280ms linear 180ms'; y[i].style.opacity = '1'; }
    setTimeout(function () { for (i = 0; i < a.length; i += 1) { a[i].style.transition = ''; a[i].style.transform = ''; } }, 440);
  }
  /* 옛 글과 제목이 옅어진 뒤 정답이 열림 */
  function reveal() {
    var a, i;
    if (still()) { compare(X.P.ks, true); return; }
    a = qa('.rx-et,.rx-es,.rx-li .rx-q,.rx-li .rx-tb');
    for (i = 0; i < a.length; i += 1) { a[i].style.transition = 'opacity 120ms linear'; a[i].style.opacity = '0'; }
    later(function () { if (X.mode === 'end' && !X.done) compare(X.P.ks, true); }, 125);
  }
  /* 견주기: fresh = 방금 냄(같은 줄이 열림) · 아니면 냈던 것 모두 */
  function compare(ks, fresh) {
    var h, i;
    X.run += 1; X.done = true; X.cmpSent = fresh;
    X.P = { ks: ks, i: 0, skip: {}, one: null, all: ks, tries: {} };
    if (fresh && X.mode === 'end') {
      h = [q('.rx-et'), q('.rx-es')];
      q('.rx-et').textContent = '냈어요'; q('.rx-es').textContent = X.kind === 'sh' ? '원래 소리와 견줘 봐요' : '정답과 견줘 봐요';
      reRows(true); dimRows(false);
      q('.rx-m .rx-s:last-child').scrollTop = 0;
      for (i = 0; i < 2 && !still(); i += 1) { h[i].style.transition = 'none'; h[i].style.opacity = '0'; h[i].getBoundingClientRect(); h[i].style.transition = 'opacity 200ms linear'; h[i].style.opacity = '1'; }
    } else {
      mode('end');
      h = '<h2 class="rx-et" tabindex="-1">정답과 견주기</h2><p class="rx-es">' + esc(nm(X.kind) + ' · ' + unit(ks.length)) + '</p><div class="rx-li">';
      for (i = 0; i < ks.length; i += 1) h += rowHTML(ks[i], true);
      layer(h + '</div>', 'top'); paintRows();
    }
    head(X.o.back || '목록', nm(X.kind), '');
    fill(0);
    cue(X.gone ? '녹음할 ' + (X.kind === 'vo' ? '어휘가' : '문장이') + ' 바뀌었어요 · 목록에서 다시 열어 주세요' : '');
    nextGo(fresh && !still() ? 900 : 0);   /* 정답이 열린 뒤에 단추가 켜짐(그 전에도 눌림) */
    focus('.rx-et');
  }
  function plan() {   /* 다음에 할 것 하나 */
    var n = panOf(X.kind).length, i, j, t;
    if (X.gone) return ['out', '목록으로'];
    if (n) return ['more', (!(X.redo[X.kind] >= 0) && stat(X.kind).need.length + stat(X.kind).ag.length <= size() ? '남은 ' : '다음 ') + unit(n) + ' 말하기'];
    j = X.kinds.indexOf(X.kind);
    for (i = 1; i < X.kinds.length; i += 1) { t = X.kinds[(j + i) % X.kinds.length]; if (panOf(t).length) return ['kind', (t === 'en' ? '영어로 말하러 가기' : nm(t) + ' 하러 가기'), t]; }
    return ['out', X.o.back && X.o.back !== '목록' ? '돌아가기' : '목록으로'];
  }
  function nextGo(late) { var p = plan(); go(p[1], late ? 'dim' : 'on'); if (late) later(function () { if (X.gs === 'dim' && X.done) go(null, 'on'); }, late); links(p[0] === 'out' || !X.cmpSent ? [] : [['home', '그만하기']]); }

  /* ---------------------------------------------------------------- 듣기(내 소리 · 원래 소리) */
  function hush() {
    var a = X && X.au;
    if (!a) return;
    X.au = null;
    if (a.a) { a.a.onended = null; a.a.onerror = null; try { a.a.pause(); } catch (e) { /* 없음 */ } }
    if (a.raf) w.cancelAnimationFrame(a.raf);
    X.o.say.stop();
    mark(a.k, false, 0);
  }
  function unfold(row, on) {
    var a, i, y = [];
    if (!row.classList.contains('ln') || row.classList.contains('op') === on) return;
    a = qa('.rx-r');
    for (i = 0; i < a.length; i += 1) y.push(a[i].getBoundingClientRect().top);
    row.classList.toggle('op', on);
    ovf(q('.rx-m').lastChild);
    if (still()) return;
    for (i = 0; i < a.length; i += 1) { a[i].style.transition = 'none'; a[i].style.transform = 'translateY(' + (y[i] - a[i].getBoundingClientRect().top) + 'px)'; }
    row.getBoundingClientRect();
    for (i = 0; i < a.length; i += 1) { a[i].style.transition = 'transform 220ms ' + E1; a[i].style.transform = 'none'; }
  }
  function mark(k, on, p) {
    var a = qa('.rx-r'), i, b, u;
    for (i = 0; i < a.length; i += 1) {
      if (a[i].getAttribute('data-k') !== k) continue;
      unfold(a[i], on);
      b = a[i].querySelector('.rx-wv'); if (!b) return;
      if (b.getAttribute('data-on') !== str(on)) { b.setAttribute('data-on', str(on)); b.setAttribute('aria-label', on ? '멈추기' : '내 소리 듣기'); b.replaceChild(d.createRange().createContextualFragment(on ? IC.stop : IC.play), b.firstChild); }
      u = b.querySelector('u'); u.style.opacity = on ? '1' : '0'; u.style.transform = 'translateX(' + (p * (u.parentNode.clientWidth - 2)).toFixed(1) + 'px)';
    }
  }
  function mine(k, then) {
    var c = clip(k), a, me, p;
    if (!c || !c.blob) { if (then) then(); return; }
    hush();
    try { if (!c.url) c.url = URL.createObjectURL(c.blob); a = new w.Audio(c.url); } catch (e) { return; }
    X.o.sess('playback');
    me = X.au = { a: a, k: k, raf: 0 };
    function end() { if (!X || X.au !== me) return; hush(); if (then) then(); }
    function run() { if (!X || X.au !== me) return; mark(k, true, clamp(a.currentTime * 1000 / c.ms, 0, 1)); me.raf = w.requestAnimationFrame(run); }
    a.onended = end; a.onerror = end;
    mark(k, true, 0);
    p = a.play(); if (p && p.then) p.then(null, end);
    run();
  }
  function orig(k, then) {
    var me;
    hush();
    me = X.au = { a: null, k: k, raf: 0 };
    X.o.say.one(sayT(k), function () { if (!X || X.au !== me) return; X.au = null; if (then) then(); }, null, null, sayW(k));
  }
  function playAll() {
    var a = said(), i = 0;
    if (X.all) { X.all = 0; hush(); endGo(); return; }
    X.all = 1; links([['all', '멈추기']]);
    function nx() {
      if (!X || !X.all) return;
      if (i >= a.length) { X.all = 0; if (X.mode === 'end' && !X.done && !X.job) endGo(); return; }
      i += 1; mine(a[i - 1], nx);
    }
    nx();
  }

  /* ---------------------------------------------------------------- 누름 · 뒤로 */
  function ask(t, s, yes, no, onYes, onNo) {
    var e = d.createElement('div');
    if (X.ask) return;
    e.className = 'rx-ask'; e.setAttribute('role', 'alertdialog'); e.setAttribute('aria-label', t);
    e.innerHTML = '<div><p>' + esc(t) + '</p><p>' + esc(s) + '</p><button class="rx-go on" type="button" data-a="yes"><i class="a"></i><span>' + esc(yes) + '</span></button><button class="rx-tb" type="button" data-a="no">' + esc(no) + '</button></div>';
    X.ask = { el: e, yes: onYes, no: onNo };
    X.el.appendChild(e);
    q('.rx-w').setAttribute('inert', '');
    if (!still()) {
      e.style.opacity = '0'; e.firstChild.style.transform = 'translateY(40px)'; e.getBoundingClientRect();
      e.style.transition = 'opacity 200ms linear'; e.firstChild.style.transition = 'transform 320ms ' + E1; e.style.opacity = '1'; e.firstChild.style.transform = 'none';
    }
    try { e.querySelector('button').focus(); } catch (x) { /* 없음 */ }
  }
  function unask() { var a = X.ask; if (!a) return; X.ask = null; q('.rx-w').removeAttribute('inert'); if (a.el.parentNode) a.el.parentNode.removeChild(a.el); }
  function leave() { X.o.on.close(sums()); }
  function toStart() { hush(); X.all = 0; halt(); X.mic.close(); wake(false); unfade(); start(); }
  /* 뒤로(머리 단추 · 기기 뒤로) → true = 이 화면 안에서 씀 */
  var USED = false;
  function back() { USED = !!X && back1(); return USED; }
  function back1() {
    var n, x;
    if (X.ask) { x = X.ask; unask(); x.no(); return true; }
    if (X.live === 'ask' || (X.live === 'ready' && X.mode !== 'speak')) { if (X.mode === 'speak') toStart(); else unmic(); return true; }
    if (X.mode === 'speak') {
      if (X.live === '' || (X.live === 'move' && X.nx && X.nx.last)) return true;   /* 끝 장면으로 넘어가는 사이 */
      n = said().length;
      if (X.live !== 'hold') pause('잠깐 멈췄어요', true);
      if (X.P.one) { X.P = { ks: X.P.all, i: 0, skip: X.P.skip, one: null, all: X.P.all, tries: {} }; X.live = ''; if (X.was && !unsent().length) compare(X.was[0], X.was[1]); else endScene(null); return true; }
      ask('그만할까요?', n ? '말한 ' + unit(n) + (X.kind === 'vo' ? '는' : '은') + (soft() ? ' 제출해야 남아요' : ' 이 폰에 남아 있어요') : '아직 말한 ' + (X.kind === 'vo' ? '어휘가' : '문장이') + ' 없어요', TX.go, '그만', resume, toStart);
      return true;
    }
    if (X.mode === 'end' && !X.done && !X.job && unsent().length) {
      hush(); X.all = 0; endGo();
      ask('아직 제출하지 않았어요', soft() ? '지금 나가면 말한 것이 사라져요' : '이 폰에 7일 동안 남아 있어요', '원장 선생님께 제출', '나중에', send, leave);
      return true;
    }
    return false;
  }
  function onClick(e) {
    var b = e.target.closest ? e.target.closest('[data-a]') : null, a, k, p, t;
    if (!b || !X) return;
    a = b.getAttribute('data-a'); k = b.getAttribute('data-k');
    if (b.getAttribute('aria-disabled') === 'true') return;
    if (a === 'yes' || a === 'no') { p = X.ask; unask(); if (p) p[a](); return; }
    if (X.ask) return;
    if (a === 'back') { if (!back()) leave(); return; }
    if (X.job) return;
    if (X.mode !== 'speak' && (X.live === 'ask' || X.live === 'ready')) { if (a === 'stop' || a === 'drill') unmic(); if (a === 'drill') X.o.on.drill(sums()); return; }   /* 마이크를 켜는 중 */
    if (a === 'kind') { t = b.getAttribute('data-t'); X.kind = t; X.err = null; start(true); focus('.rx-kr.on'); return; }
    if (a === 'auto') { X.auto = !X.auto; X.api.lsSet('lec-rx-auto', X.auto ? 1 : 0); b.setAttribute('aria-checked', str(X.auto)); return; }
    if (a === 'drill') { X.o.on.drill(sums()); return; }
    if (a === 'redo') { X.redo[X.kind] = 0; start(true); return; }
    if (a === 'chk') { endOf(panOf(X.kind)); return; }
    if (a === 'stop' || a === 'home') { toStart(); return; }
    if (a === 'rate') { rate(); return; }
    if (a === 'play') { if (X.au && X.au.k === k && X.au.a) { hush(); if (X.all) { X.all = 0; endGo(); } } else { if (X.all) { X.all = 0; endGo(); } mine(k); } return; }
    if (a === 'orig') { orig(k); return; }
    if (a === 'pair') { orig(k, function () { mine(k); }); return; }
    if (a === 'all') { playAll(); return; }
    if (a === 'one') { X.was = X.done ? [X.P.ks, X.cmpSent] : null; X.all = 0; begin([k], { one: k, all: X.done && !X.cmpSent ? [k] : X.P.ks, skip: X.P.skip }); return; }
    if (X.mode === 'speak') { spk(a); return; }
    if (a === 'go') goTap();
  }
  function spk(a) {
    var l = X.live;
    if (a === 'go') {
      if (l === 'hold') resume();
      else if (l === 'blk') { X.o.say.prime(); listen(); }
      else if (l === 'live' && now() - X.t0 > 350) next('tap');
      return;
    }
    if (l === 'move' || l === 'ask' || l === 'ready') return;
    if (a === 'skip') { if (now() - X.sa > 350) skip(); }   /* 두 번 누름이 다음 문장까지 건너뛰지 않게 */
    else if (a === 'hear') listen();
    else if (a === 'again' && (l === 'live' || l === 'arm')) retry(false);
    else if (a === 'again' && (l === 'listen' || l === 'blk')) { X.mic.wake(); go(goTx(), 'off'); cue(TX.quiet); halt(); X.L = null; loop(); lit(-1); X.nat = X.nat || 0; micBack(X.run); }   /* 듣지 않고 바로 */
  }
  function rate() {
    var a = X.o.say.rates, r = X.o.say.rate(), i, l = X.live;
    if (l === 'move' || l === 'ask' || l === 'ready') return;
    for (i = 0; i < a.length && a[i][0] !== r; i += 1) { /* 지금 자리 */ }
    X.o.say.setRate(a[(i + 1) % a.length][0]);
    paintHead(); focus('.rx-rt');
    if (l === 'listen' || l === 'arm' || (l === 'live' && !X.said)) listen();
  }
  function endOf(ks) { X.P = { ks: ks, i: 0, skip: {}, one: null, all: ks, tries: {} }; endScene(null); }
  function goTap() {
    var ks, p;
    if (X.mode === 'start') {
      p = canRec();
      if (p === 'kakao') { X.o.out(); return; }
      if (p === 'none') { if (X.o.on.drill) X.o.on.drill(sums()); else leave(); return; }
      ks = panOf(X.kind);
      if (!ks.length) { compare(X.ks.slice(0), false); return; }
      if (left(X.kind) === ks.length) { p = resaid(X.kind).length; endOf(ks); if (p) send(); return; }
      begin(ks);
      return;
    }
    if (!X.done) {
      if (!said().length) { begin(X.P.ks); return; }
      if (!unsent().length) { compare(X.P.ks, true); return; }
      send(); return;
    }
    p = plan();
    if (p[0] === 'out') { leave(); return; }
    if (p[0] === 'kind') { hush(); X.kind = p[2]; X.err = null; start(); return; }
    begin(panOf(X.kind));
  }
  function onKey(e) {
    var k = e.key, a, i;
    if (!X) return;
    if (k === 'Escape' || k === 'Esc') { e.preventDefault(); e.stopPropagation(); if (!back()) leave(); return; }
    if ((k === ' ' || k === 'Enter') && !X.ask && X.mode === 'speak' && !(e.target && e.target.closest && e.target.closest('#rx button'))) { e.preventDefault(); if (!e.repeat) spk('go'); return; }
    if (k !== 'Tab') return;
    a = (X.ask ? X.ask.el : X.el).querySelectorAll('button');
    i = d.activeElement;
    if (!a.length) return;
    if (e.shiftKey ? i === a[0] : i === a[a.length - 1]) { e.preventDefault(); a[e.shiftKey ? a.length - 1 : 0].focus(); }
  }
  function onVis() { if (X && d.visibilityState === 'hidden') { if (X.live === 'ready' && X.mode !== 'speak') { unmic(); return; } hush(); X.all = 0; if (X.mode === 'end' && !X.done && !X.job) endGo(); if (X.mode === 'speak') lost(); } }
  function onHide() { if (X && X.mode === 'speak') lost(); }
  function onSize() {
    if (!X || !X.mode) return;
    if (X.mode === 'speak') fit();
    if (X.mode === 'end') paintRows(); else slotsAgain();
    if (X.live === 'hold') drawLive(q('.rx-v canvas'), [], null, 0, 1, true, 0, true);
  }
  function slotsAgain() { var a = q('.rx-k').children, ks = X.P ? X.P.ks : panOf(X.kind), i, c; for (i = 0; i < a.length; i += 1) { c = clip(ks[i]); if (c && !c.sent) drawLv(a[i].firstChild, lvOf(c), GOLD); } }

  w.LecRec = {
    open: open, close: close, back: back, fade: fade,
    used: function () { return USED; },   /* 바로 앞의 back() 을 이 화면 안에서 썼는지 */
    isOpen: function () { return !!X; },
    core: { expMs: expMs, pace: pace, holdMs: holdMs, vadNew: vadNew, vadThr: vadThr, vadPush: vadPush, vadAct: vadAct, toH: toH, fp: fp },
    /* 시험이 보는 지금 값(바꾸지 않음) */
    st: function () {
      var v = X && X.v;
      return X ? { mode: X.mode, live: X.live, kind: X.kind, i: X.P ? X.P.i : -1, k: X.k || '', n: X.P ? X.P.ks.length : 0, said: X.P ? said() : [], done: !!X.done, job: X.job, man: !!X.man, p: X.fp || 0, vis: X.vi !== null, hx: X.hx || 0,
        base: X.base || 0, spoken: v ? v.spoken : 0, t0: X.t0 || 0, thr: v ? vadThr(v) : 0, first: v && v.first !== null ? v.first - X.t0 : -1, raf: !!X.raf, mic: !!(X.mic && X.mic.st), ask: !!X.ask } : null;
    }
  };
})(window);
