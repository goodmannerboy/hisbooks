/* 히즈클래스 종이 — 시험지 · 정답지 · 외우는 유인물 · 접는 복습지를 그리는 곳. 단위는 pt(A4 595.276 × 841.89).
   모양(쪽수 · 단 · 줄 · 칸 폭 · 글자)을 정하지 않으면 개수에 맞춰 저절로 고른다: 쪽수는 가장 적게, 글자는 그 안에서 가장 크게.
   그리는 부품(어휘 유인물 · 어휘 시험지 · 구문 유인물 · 구문 시험지) → 흘려 담기(여러 종류 · 문법 · 빈칸 · 어순) → 접는 복습지 → job(한 벌)
   밖에서 쓰는 것: ready() 글꼴 읽기 · job(o) 한 벌 · tune(o) 고를 것과 숫자 · doc(쪽들) 인쇄할 글 · code() 시험 코드 · item(세트 문항) 종이 문항
   검정 하나 · 날짜 없음 · ES5 */
(function () {
  'use strict';
  var L = 40, Y0 = 77.5, MM = 0.35278, LAND, W, H, R, Y1, FT, BODY, C3, X2, X3, FISH = 'data:image/png;base64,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';
  function paper(land) {                              // 0 세로 · 1 가로
    LAND = land ? 1 : 0; W = LAND ? 841.89 : 595.276; H = LAND ? 595.276 : 841.89; R = W - 39.996; Y1 = H - 35.89; FT = H - 21.39; BODY = Y1 - Y0;
    C3 = (R - L - 36) / 3; X2 = L + C3 + 18 + 21; X3 = L + 2 * (C3 + 18) + 21;
  }
  var KO = ",Pretendard,'Malgun Gothic',sans-serif";
  var F = { R: 'HisPaperR' + KO, B: 'HisPaperB' + KO, L: 'HisPaperL' + KO, X: 'HisPaperX,HisPaperB' + KO, Y: 'HisPaperY,HisPaperR' + KO, I: 'Georgia,serif' };
  var cx = document.createElement('canvas').getContext('2d'), mem = {}, TINY = 0, LEAST = 99;

  function tw(t, z, f) { var k = f + '|' + t; if (mem[k] === undefined) { cx.font = (f === 'I' ? 'italic ' : '') + '100px ' + F[f]; mem[k] = cx.measureText(t).width / 100; } return mem[k] * z; }
  function hw(t, z, f, ls) { return tw(t, z, f) + ls * z * t.length; }
  function n2(v) { return Math.round(v * 100) / 100; }
  function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }

  /* 글꼴 — 인쇄 창을 처음 열 때만 읽음 */
  var DIR = (function () { var s = document.currentScript; return s && s.src ? s.src.replace(/[^\/]*$/, '') : ''; })() + 'class-font/', FILES = { R: 'sans-400', B: 'sans-700', L: 'sans-300', X: 'serif-600', Y: 'serif-400' }, HAVE = {}, wait = null;   // HAVE = 받아 둔 글꼴 · 인쇄할 새 창은 이것을 그대로 씀(그 사이 인터넷이 끊겨도 글자가 안 바뀜)
  function css() { return Object.keys(FILES).map(function (k) { return '@font-face{font-family:HisPaper' + k + ';src:url("' + (HAVE[k] || DIR + FILES[k] + '.woff') + '") format("woff")}'; }).join(''); }
  function ready() {
    if (!wait) {
      var st = document.createElement('style');
      wait = Promise.all(Object.keys(FILES).map(function (k) {
        return HAVE[k] || fetch(DIR + FILES[k] + '.woff').then(function (r) { if (!r.ok) throw new Error('font'); return r.blob(); }, function () { throw new Error('font'); }).then(function (b) { HAVE[k] = URL.createObjectURL(b); });
      })).then(function () { st.textContent = css(); document.head.appendChild(st); return Promise.all(Object.keys(FILES).map(function (k) { return document.fonts.load('20px HisPaper' + k, k === 'L' ? '0' : k === 'X' || k === 'Y' ? 'a' : '가'); })); }).then(function (a) {
        mem = {}; if (a.some(function (x) { return !x.length; })) throw new Error('font');
      }).catch(function (e) { wait = null; st.remove(); throw e; });
    }
    return wait;
  }

  function weigh(z) { if (z < 6) TINY += (6.4 - z) * (6.4 - z) / 4; if (z < LEAST) LEAST = z; }   // 너무 작아진 글자를 셈 — 모양을 저절로 고를 때 씀

  /* 붓 */
  function txt(o, x, y, s, z, f, a, ls) { o.push('<text x="' + n2(x) + '" y="' + n2(y) + '" font-family="' + F[f] + '" font-size="' + n2(z) + '"' + (f === 'I' ? ' font-style="italic"' : '') + (a ? ' text-anchor="' + a + '"' : '') + (ls ? ' letter-spacing="' + n2(ls * z) + '"' : '') + '>' + esc(s) + '</text>'); }
  function line(o, x1, y1, x2, y2, w) { o.push('<path d="M' + n2(x1) + ' ' + n2(y1) + 'L' + n2(x2) + ' ' + n2(y2) + '" stroke="#000" stroke-width="' + w + '"/>'); }
  function dots(o, x1, x2, y) { o.push('<path d="M' + n2(x1 + 0.3) + ' ' + n2(y) + 'H' + n2(x2) + '" stroke="#000" stroke-width=".6" stroke-dasharray="0 1.56" stroke-linecap="round"/>'); }
  function fit(o, x, y, s, z, f, room, ls) {          // 길면 너비만 14%까지, 그래도 넘치면 글자를 줄임
    ls = ls || 0; var w = hw(s, z, f, ls), k = w > room ? Math.min(1, room / w) : 1;
    if (k < 0.86) { z = z * k / 0.86; k = 0.86; }
    weigh(z);
    if (k === 1) { txt(o, x, y, s, z, f, '', ls); return; }
    o.push('<text transform="translate(' + n2(x) + ',' + n2(y) + ') scale(' + Math.round(k * 1e4) / 1e4 + ',1)" font-family="' + F[f] + '" font-size="' + n2(z) + '"' + (ls ? ' letter-spacing="' + n2(ls * z) + '"' : '') + '>' + esc(s) + '</text>');
  }
  function num(o, x, y, n, z) { txt(o, x, y, String(n), z, n % 10 === 0 ? 'B' : 'R', 'end'); }
  function vlines(o, c, y0, y1, gut) { var cw = (R - L - (c - 1) * gut) / c, i, x; for (i = 1; i < c; i++) { x = L + i * (cw + gut) - gut / 2; line(o, x, y0 + 1, x, y1 - 1, 0.25); } }

  function head(o, h, kind) {
    var NW = tw('420', 34, 'L'), n = String(h.num), w = tw(n, 34, 'L'), room = kind === 'test' ? X2 - L - 14 : R - NW - 103.5 - L - 14, z = 16.5, x0 = R - NW - 103.5, i;
    if (h.book) txt(o, L, 34.5, h.book, 8.6, 'B');
    fit(o, L + tw(h.book, 8.6, 'B'), 34.5, (h.book ? ' · ' : '') + h.rest, 8.6, 'R', (kind === 'test' || h.code ? X2 : x0) - 17.5 - L - tw(h.book, 8.6, 'B'));
    while (tw(h.title, z, 'B') > room && z > 11.5) z -= 0.25;
    if (tw(h.title, z, 'B') > room) fit(o, L, 55.5, h.title, z, 'B', room); else txt(o, L, 55.5, h.title, z, 'B'); txt(o, R, 55.5, n, 34, 'L', 'end');
    if (kind === 'hand') {
      txt(o, x0, 34.5, 'REVIEW', 6.6, 'B'); txt(o, x0 + 73.5, 34.5, '공부한 날짜', 7, 'R', 'end');
      for (i = 0; i < 7; i++) o.push('<circle cx="' + n2(x0 + 3.75 + i * 11) + '" cy="44.6" r="3.75" fill="none" stroke="#000" stroke-width=".6"/>');
    } else if (kind === 'test') {
      line(o, R - w - 15, 57.5, R - w - 6.5, 31.5, 0.5); txt(o, X2, 34.5, '이름', 7, 'R'); dots(o, X2, L + 2 * C3 + 18, 57.5); txt(o, X3, 34.5, '점수', 7, 'R');
      if (h.named) o.push(NAME);
    }
    if (h.code) txt(o, L + 2 * C3 + 18, 34.5, '시험 코드 ' + h.code, 6.6, 'R', 'end');
    TINY = 0; LEAST = 99;
    line(o, L, 70.1, R, 70.1, 0.5);
  }
  var NAME = '\u0001';                                 // 이름이 들어갈 자리 — 쪽은 한 번만 그리고 이름만 바꿔 끼움
  function named(svg, name) {
    var o = [], room = L + 2 * C3 + 18 - X2, i = svg.indexOf(NAME);
    if (i < 0) return svg;
    if (name) fit(o, X2 + 4, 54, name, 10.4, 'R', room - 8);
    return svg.slice(0, i) + o.join('') + svg.slice(i + 1);
  }
  function foot(o, left, pg, tick) {
    txt(o, L, FT, left, 7, 'R');
    if (tick) { var x = L + tw(left, 7, 'R') + 2.6; o.push('<path d="M' + n2(x) + ' ' + n2(FT - 2.2) + 'l1.5 1.9 3-5" fill="none" stroke="#000" stroke-width=".7" stroke-linecap="round" stroke-linejoin="round"/>'); }
    txt(o, W / 2, FT, String(pg), 7.4, 'R', 'middle');
    var s = 'Excellence in English, HIS', w = tw(s, 7.4, 'I'); txt(o, R, FT, s, 7.4, 'I', 'end');
    if (FISH) o.push('<image href="' + FISH + '" x="' + n2(R - w - 18.2) + '" y="' + n2(FT - 6) + '" width="12.4" height="6.1"/>');
  }
  function wrapSvg(o) { return '<svg viewBox="0 0 ' + W + ' ' + H + '" xmlns="http://www.w3.org/2000/svg" fill="#000">' + o.join('') + '</svg>'; }

  /* 어휘와 뜻 한 줄 — 넘치면 ① 너비 10%까지 ② 뜻을 조금 뒤로 ③ 글자를 조금 작게 */
  function pair(o, x, y, a, b, wz, mz, q, gap, room, rh) {
    var ls = -0.02, A = tw(a, wz, 'X'), B = hw(b, mz, 'R', ls), ra = (q + gap - 3) / A, rb = (room - q - gap) / B, k, wa;
    if (rh >= 15 && Math.min(1, (room - 5) / (A + B)) < 0.7) {     // 아주 긴 뜻은 두 줄로
      wa = Math.min(Math.max(Math.min(q, room * 0.4), A * 0.86), room * 0.5); fit(o, x, y, a, wz, 'X', wa); two(o, x + wa + gap, y, b, mz, 'R', room - wa - gap, rh, ls); return;
    }
    if (Math.min(ra, rb) >= 0.9) { fit(o, x, y, a, wz, 'X', q + gap - 3); fit(o, x + q + gap, y, b, mz, 'R', room - q - gap, ls); return; }
    k = Math.min(1, (room - 5) / (A + B)); wa = Math.max(A * k, Math.min(q + gap - 5, room - 5 - B * k));
    fit(o, x, y, a, wz, 'X', A * k); fit(o, x + wa + 5, y, b, mz, 'R', B * k, ls);
  }
  /* 한 줄 높이 안에 두세 줄로 — 글자가 가장 크게 남는 줄 수를 고름 */
  function split(s, z, f, ls, k) {                    // 폭이 고른 k 줄(띄어 쓴 곳에서만, 한 낱말이면 글자에서)
    var W = s.split(' '), lo, hi = hw(s, z, f, ls), q, m, a, glue = ' ';
    if (W.length < k) { W = s.split(''); glue = ''; }
    function go(w) { var o = [''], c; W.forEach(function (t) { c = o[o.length - 1]; if (c && hw(c + glue + t, z, f, ls) > w) o.push(t); else o[o.length - 1] = c ? c + glue + t : t; }); return o; }
    lo = hi / k; for (q = 0; q < 12; q++) { m = (lo + hi) / 2; a = go(m); if (a.length <= k) hi = m; else lo = m; }
    return go(hi);
  }
  function two(o, x, y, s, z, f, room, rh, ls) {
    var k, a, zk, w, v, best = null;
    for (k = 2; k <= (rh >= 21 ? 3 : 2); k++) { zk = Math.min(z, rh * 0.86 / k); a = split(s, zk, f, ls, k); w = 0; a.forEach(function (t) { w = Math.max(w, hw(t, zk, f, ls)); }); v = zk * Math.min(1, room / w / 0.86); if (!best || v > best.v * 1.02) best = { v: v, a: a, z: zk }; }
    zk = Math.min(best.z, best.v); y += (zk - z) * 0.36;
    best.a.forEach(function (t, i) { fit(o, x, y + (i - (best.a.length - 1) / 2) * zk * 1.13, t, zk, f, room, ls); });
  }
  /* 시험지 한 칸 — it = [영어, 뜻, 'en' 이면 뜻을 보고 영어 쓰기]. 물음이 답 칸 자리(q)보다 길면 답 줄을 뒤로, 그래도 길면 두 줄 */
  function cell(o, x, y, it, r, q, key) {
    var en = it[2] === 'en', s = en ? it[1] : it[0], z = en ? r.mz : r.wz, f = en ? 'R' : 'X', ls = en ? -0.02 : 0, w = hw(s, z, f, ls), most;
    if (key && !en) { pair(o, x, y, it[0], it[1], r.wz, r.mz, q, r.gap, r.room, r.rh); return; }
    if (w * 0.72 > q) {
      most = Math.max(q, r.room - r.gap - Math.max(46, Math.min(r.room * 0.45, en ? it[0].length * 6 : 60)));
      q = Math.min(w, most);
      if (w * 0.72 > q && r.rh >= 15) { two(o, x, y, s, z, f, q, r.rh, ls); s = ''; }
    }
    if (s) fit(o, x, y, s, z, f, q, ls);
    if (key) fit(o, x + q + r.gap, y, it[0], r.wz, 'X', r.room - q - r.gap); else dots(o, x + q + r.gap, x + r.room, y + 2.6);
  }
  function colQ(part, r, st) {                        // 답이 시작할 자리: [가장 작은 값, 값]
    var i, w, q0 = 0, qe = 0, qm;
    for (i = 0; i < part.length; i++) if (part[i][2] === 'en') qe = Math.max(qe, hw(part[i][1], r.mz, 'R', -0.02)); else q0 = Math.max(q0, tw(part[i][0], r.wz, 'X'));
    w = [0, 130, 74, 63, 47][r.e] * Math.max(1, r.k);
    if (qe) q0 = Math.max(Math.min(q0, w), Math.min(qe, r.room * 0.44));
    qm = Math.max(26, q0 * 0.86 * Math.min(1, 6.4 / r.wz)); q0 = Math.min(q0, qe ? r.room * 0.44 : w);
    return [Math.min(qm, q0), clamp(q0 + (st.q || 0) * 2.8346, Math.min(qm, q0), r.room - r.gap - 26)];
  }
  function wordCol(items, room, wz, mz, gap) {        // 뜻이 시작할 자리
    var q, i, bad, best = null, a = [], b = [];
    for (i = 0; i < items.length; i++) { a.push(tw(items[i][0], wz, 'X')); b.push(hw(items[i][1], mz, 'R', -0.02)); }
    for (q = 34; q < room - 34; q++) { bad = 0; for (i = 0; i < a.length; i++) bad += Math.max(0, a[i] - q) * 1.6 + Math.max(0, b[i] - (room - q - gap)); if (!best || bad < best[0] - 1e-6) best = [bad, q]; }
    return best[1];
  }
  function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }

  /* ── 어휘 유인물: 단 c, 열 개 묶음 g */
  var PRE = [[60, 2, 3, 11.2, 10.4, 9], [100, 2, 5, 10.4, 9.6, 6], [150, 3, 5, 9.4, 8.7, 6], [180, 3, 6, 9.2, 8.5, 5.5], [210, 3, 7, 8.8, 8.2, 4.5]];
  var PREL = [[60, 3, 2], [90, 3, 3], [120, 4, 3], [160, 4, 4], [200, 5, 4]], GG = [0, 0, 9, 9, 7.5, 6, 5.5, 4.5, 3.6], GL = [0, 0, 9, 9, 6, 4.5];
  /* 한 쪽의 m 개를 c 단으로 — 열 개 묶음은 그대로 두고 가장 긴 단이 가장 짧게(42 = 20 + 22 · 130 = 40 + 40 + 50). 돌려주는 것 = 단마다 개수 */
  var SP = {};
  function deal(m, c) {
    if (SP[m + '/' + c]) return SP[m + '/' + c];
    var t = Math.ceil(m / 10), top = Math.ceil(t / c), best = null, a = [];
    (function go(k, left) {
      var i, v, b;
      if (left > top * (c - k)) return;
      if (k === c - 1) {
        v = left * 10 - (t * 10 - m); if (left < 1) v = 0;
        b = a.concat(v); v = [Math.max.apply(null, b), b.reduce(function (s, x) { return s + x * x; }, 0)];
        if (!best || v[0] < best.v[0] || (v[0] === best.v[0] && v[1] < best.v[1])) best = { v: v, a: b };
        return;
      }
      for (i = Math.min(1, left); i <= Math.min(left, top); i++) { a.push(Math.min(i * 10, m - a.reduce(function (s, x) { return s + x; }, 0))); go(k + 1, left - i); a.pop(); }
    })(0, t);
    return (SP[m + '/' + c] = best.a);
  }
  function layVoc(st, n) {
    var P = LAND ? PREL : PRE, m, t, c, i, p, r, e, sp, tall = function (k) { return (BODY - (Math.ceil(k / 10) - 1) * r.gg) / k; };
    if (st.c) r = { c: st.c, g: st.g, per: 10 * st.c * st.g };
    else {
      m = Math.ceil(n / (st.p || Math.ceil(n / (LAND ? 200 : 210)))); t = Math.ceil(m / 10); c = LAND ? m <= 90 ? 3 : m <= 160 ? 4 : 5 : m <= 100 ? 2 : 3;
      r = { c: c, g: Math.ceil(t / c), per: t * 10, auto: 1 };
    }
    for (i = 0; i < P.length; i++) if (P[i][1] === r.c && P[i][2] === r.g) p = P[i];
    r.gg = p && p[5] || (LAND ? GL : GG)[r.g]; if (p && p[3]) { r.z = p[3]; r.mz = p[4]; } e = LAND ? r.c - 1 : r.c;   // e = 세로 종이의 몇 단만 한 폭인지
    r.gut = r.c > 3 ? 14 : 18; r.rh = (BODY - (r.g - 1) * r.gg) / (r.g * 10); 
    r.pages = Math.ceil(n / r.per); sp = deal(Math.min(n, r.per), r.c); if (r.pages > 1) sp = sp.concat(deal(n - (r.pages - 1) * r.per, r.c));
    if (r.auto) r.rh = Math.min(24, Math.min.apply(null, sp.filter(Boolean).map(tall)));
    if (!r.z) { r.z = e <= 1 ? Math.min(12.6, r.rh * 0.86) : e === 2 ? Math.min(r.rh > 18 ? 11.2 : 10.4, r.rh * 0.878) : e === 3 ? Math.min(10.2, 8.8 + (r.rh - 10.02) * 0.16, r.rh * 0.878) : Math.min(LAND ? 8.4 : 7.8, r.rh * 0.8); r.mz = r.z * 0.932; }
    r.zMax = Math.min(r.z + 2.4, r.rh * 0.93); r.k = clamp(r.z + (st.f || 0) * 0.4, 6.4, r.zMax) / r.z; r.wz = Math.round(r.z * r.k * 0.955 * 10) / 10; r.mz = Math.round(r.mz * r.k * 10) / 10;
    r.cw = (R - L - (r.c - 1) * r.gut) / r.c; r.no = r.c > 2 ? 15 : 17; r.xw = r.no + 6; r.gap = 7; r.room = r.cw - r.xw; return r;
  }
  function drawVoc(items, st, pg, h) {
    var n = items.length, r = layVoc(st, n), part = items.slice((pg - 1) * r.per, pg * r.per), o = [], i, c, gr, row, x, y, q0 = wordCol(part, r.room, r.wz, r.mz, r.gap), q = clamp(q0 + (st.q || 0) * 2.8346, 24, r.room - r.gap - 24);
    head(o, { book: h.book, rest: h.rest, title: h.title, num: n }, 'hand');
    r.sp = deal(part.length, r.c); r.end = Y0 + Math.max.apply(null, r.sp.map(function (k) { return k * r.rh + (Math.ceil(k / 10) - 1) * r.gg; }));
    for (i = 0, c = 0, row = 0; i < part.length; i++, row++) {
      while (row >= r.sp[c]) { c++; row = 0; }
      gr = Math.floor(row / 10); x = L + c * (r.cw + r.gut);
      y = Y0 + row * r.rh + gr * r.gg + r.rh / 2 + r.mz * 0.36;
      num(o, x + r.no, y, (pg - 1) * r.per + i + 1, r.c > 2 ? 6.8 : 7.6); pair(o, x + r.xw, y, part[i][0], part[i][1], r.wz, r.mz, q, r.gap, r.room, r.rh);
    }
    vlines(o, r.c, Y0, r.end, r.gut); foot(o, '뜻을 가리고 외워요 · 모르는 어휘는 번호에', pg, 1);
    r.q = q; r.wide = (r.room - q - r.gap) * MM; r.qLo = q > 24.5; r.qHi = q < r.room - r.gap - 24.5; r.bars = bars(r, q); r.svg = wrapSvg(o); return r;
  }
  function bars(r, q) { var a = [], i; for (i = 0; i < r.c; i++) a.push(L + i * (r.cw + r.gut) + r.xw + q + r.gap / 2); return a; }

  /* ── 어휘 시험지: 다섯 줄마다 숨 */
  function layVt(st, n) {
    var r = {}, pages, m, e;
    if (!st.c) { pages = st.p || Math.ceil(n / (LAND ? n <= 40 ? 40 : n <= 60 ? 60 : 100 : n <= 60 ? 60 : 120)); m = Math.ceil(n / pages); r.c = LAND ? m <= 40 ? 2 : m <= 60 ? 3 : 4 : m <= 60 ? 2 : 3; r.rows = Math.max(5, Math.ceil(m / r.c / 5) * 5); }
    else { r.c = st.c; r.rows = st.rows; }
    r.gg = r.c > 2 ? 6 : 9; r.gut = r.c > 3 ? 14 : 18; r.rh = Math.min(34, (BODY - (r.rows / 5 - 1) * r.gg) / r.rows); r.per = r.c * r.rows; r.pages = Math.ceil(n / r.per);
    e = r.e = LAND ? r.c - 1 : r.c; r.z = Math.min([0, 12, 11, 9.6, 8.2][e], r.rh * 0.68); r.zMax = Math.min(r.z + 2.4, r.rh * 0.72); r.k = clamp(r.z + (st.f || 0) * 0.4, 6.4, Math.max(r.z, r.zMax)) / r.z;
    r.wz = Math.round(r.z * r.k * 0.955 * 10) / 10; r.mz = Math.round(r.z * r.k * 0.925 * 10) / 10; r.cw = (R - L - (r.c - 1) * r.gut) / r.c; r.no = 15; r.xw = 21; r.gap = 7; r.room = r.cw - r.xw; return r;
  }
  function drawVt(items, st, pg, h, key) {
    var n = items.length, r = layVt(st, n), part = items.slice((pg - 1) * r.per, pg * r.per), o = [], i, c, row, x, y, Q = colQ(part, r, st), q = Q[1], bottom;
    head(o, { book: h.book, rest: key ? '정답지' : h.rest, title: h.title, num: n, code: h.code, named: h.named }, key ? 'key' : 'test');
    for (i = 0; i < part.length; i++) {
      c = Math.floor(i / r.rows); row = i % r.rows; x = L + c * (r.cw + r.gut); y = Y0 + row * r.rh + Math.floor(row / 5) * r.gg + r.rh * 0.66;
      num(o, x + r.no, y, (pg - 1) * r.per + i + 1, 7); cell(o, x + r.xw, y, part[i], r, q, key);
    }
    bottom = Math.min(Y1, Y0 + r.rows * r.rh + (r.rows / 5 - 1) * r.gg); vlines(o, r.c, Y0, bottom, r.gut); foot(o, key ? '정답지' : h.foot || '', h.of ? pg + ' / ' + r.pages : pg);
    r.q = q; r.wide = (r.room - q - r.gap) * MM; r.qLo = q > Q[0] + 0.5; r.qHi = q < r.room - r.gap - 26.5; r.bars = bars(r, q); r.svg = wrapSvg(o); return r;
  }

  /* ── 구문 */
  function runs(s) { return s.split(/(\{[^}]*\})/).filter(Boolean).map(function (t) { return t.charAt(0) === '{' ? [t.slice(1, -1), 1] : [t, 0]; }); }
  function fb(b) { return b ? 'X' : 'Y'; }
  function wrapEn(s, z, w) {                          // 굵은 핵심은 가르지 않음
    var toks = [], out = [[]], x = 0;
    runs(s).forEach(function (r) { if (r[1] && tw(r[0], z, 'X') <= w * 0.5) toks.push(r); else (r[0].match(/\S+\s*|\s+/g) || []).forEach(function (m) { toks.push([m, r[1]]); }); });
    toks.forEach(function (t, i) {
      var a = tw(t[0].replace(/\s+$/, ''), z, fb(t[1])), nx = toks[i + 1] ? toks[i + 1][0] : '';
      if (nx && ',.;?!’'.indexOf(nx.charAt(0)) >= 0) a += tw(nx.charAt(0), z, 'Y');
      if (x + a > w && out[out.length - 1].length) { out.push([]); x = 0; }
      if (!out[out.length - 1].length && !t[0].trim()) return;
      out[out.length - 1].push(t); x += tw(t[0], z, fb(t[1]));
    });
    return out;
  }
  function even(go, len, w) {                         // 마지막 줄에 낱말 하나만 남지 않게
    var A = go(w), n = A.length, q = w, B;
    while (n > 1 && len(A[A.length - 1]) < w * 0.34 && q > w * 0.55) { q -= 3; B = go(q); if (B.length > n) break; A = B; }
    return A;
  }
  function en(s, z, w) { return even(function (q) { return wrapEn(s, z, q); }, function (ln) { return ln.reduce(function (v, t) { return v + tw(t[0], z, fb(t[1])); }, 0); }, w); }
  var DEP = /^(것|수|데|때|줄|뿐|채|만큼|적|지)(을|를|이|은|는|도|에|만|로|처럼|이다)?[.,?!]?$/;
  function ko(s, z, w) {                              // 의존 명사와 한 글자 말은 갈라지지 않게
    var T = [], one = false;
    s.split(' ').forEach(function (m) { if (T.length && (one || DEP.test(m))) { T[T.length - 1] += ' ' + m; one = false; } else { T.push(m); one = m.length === 1; } });
    return even(function (q) { var out = ['']; T.forEach(function (m) { var t = (out[out.length - 1] + ' ' + m).trim(); if (out[out.length - 1] && hw(t, z, 'R', -0.02) > q) out.push(m); else out[out.length - 1] = t; }); return out; }, function (ln) { return hw(ln, z, 'R', -0.02); }, w);
  }
  function enLine(o, x, y, ln, z) {
    o.push('<text x="' + n2(x) + '" y="' + n2(y) + '" font-size="' + n2(z) + '">' + ln.map(function (t, i) { return '<tspan font-family="' + F[fb(t[1])] + '">' + esc(i === ln.length - 1 ? t[0].replace(/\s+$/, '') : t[0]) + '</tspan>'; }).join('') + '</text>');
  }
  function laySyn(items, st, pg) {
    var n = items.length, r = { per: st.per || Math.ceil(n / (st.p || Math.ceil(n / 24))) }, s, part, i, first = null, lo, hi;
    r.pages = Math.ceil(n / r.per); lo = L + (R - L) * 0.485, hi = L + (R - L) * 0.776; r.xk = clamp(X3 - 46 - (st.k || 0) * 2.8346, lo, hi);
    function at(s) {
      var z = Math.round(9.1 * s * 10) / 10, kz = Math.round(8.8 * s * 10) / 10, ld = 13.2 * s, need = 0, rows = part.map(function (p) { var A = en(p[0], z, r.xk - 16 - 61), B = ko(p[1], kz, R - r.xk), m = Math.max(A.length, B.length); need += m * ld; return [A, B, m]; });
      return { s: s, z: z, kz: kz, ld: ld, rows: rows, need: need, pad: (BODY - need) / r.per };
    }
    part = items.slice((pg - 1) * r.per, pg * r.per);
    for (s = st.cap || 1.18; s > 0.72; s -= 0.03) { first = at(s); if (part.length < r.per || first.pad >= (s > 1.001 ? 9 : 4.4)) break; }
    if (part.length < r.per) { var keep = part; part = items.slice(0, r.per); for (s = st.cap || 1.18; s > 0.72; s -= 0.03) { first = at(s); if (first.pad >= (s > 1.001 ? 9 : 4.4)) break; } part = keep; r.fixPad = first.pad; first = at(first.s); first.pad = r.fixPad; }
    if (st.f) { var t = at(clamp(first.s + st.f * 0.044, 0.7, 1.4)); if (part.length < r.per) t.pad = Math.max(1.6, first.pad); if (t.pad >= 1.6) first = t; }
    for (i in first) r[i] = first[i];
    r.up = at(clamp(r.s + 0.044, 0.7, 1.4)).pad >= 1.6 && r.s < 1.38; r.dn = r.s > 0.76; r.wide = (R - r.xk) * MM; r.kLo = r.xk < hi - 1; r.kHi = r.xk > lo + 1; return r;
  }
  function drawSyn(items, st, pg, h) {
    var r = laySyn(items, st, pg), o = [], y = Y0; head(o, { book: h.book, rest: h.rest, title: h.title, num: items.length }, 'hand');
    r.rows.forEach(function (w, i) {
      var b = y + r.pad / 2 + r.ld * 0.5 + r.z * 0.33 - 1.4; num(o, 52, b, (pg - 1) * r.per + i + 1, 7.6);
      w[0].forEach(function (ln, j) { enLine(o, 61, b + j * r.ld, ln, r.z); }); w[1].forEach(function (ln, j) { txt(o, r.xk, b + j * r.ld, ln, r.kz, 'R', '', -0.02); });
      y += w[2] * r.ld + r.pad; if (i < r.rows.length - 1) line(o, L, y, R, y, 0.25);
    });
    foot(o, '한쪽을 가리고 영어와 우리말을 번갈아 떠올려요', pg); r.bars = [r.xk - 8]; r.svg = wrapSvg(o); return r;
  }
  function laySt(st, n) {
    var r = { ln: st.ln || (st.d ? 1 : 2) }, B = BODY + 4, max = Math.floor(B / (20.5 + r.ln * 19.5));
    if (st.sp) { r.per = Math.max(1, Math.floor(B / (20.5 + r.ln * st.sp))); r.sp = st.sp; }
    else { r.pages = st.p || Math.ceil(n / max); r.per = Math.ceil(n / r.pages); r.sp = clamp((B / r.per - 20.5) / r.ln, 17, 30); }
    r.pages = Math.ceil(n / r.per); r.rh = Math.min(B / r.per, 20.5 + r.ln * r.sp + 14); r.z = clamp(9.8 + (st.f || 0) * 0.4, 7.8, 13); r.max = max; return r;
  }
  /* 답을 줄 위에 — 줄 수보다 길면 글자를 줄이고, 그래도 길면 줄 사이를 좁혀 그 자리 안에 */
  function answer(o, x, y, s, korean, z, w, ln, sp) {
    function cut(q) { return korean ? (hw(s, q, 'R', -0.02) * 0.86 <= w ? [s] : ko(s, q, w)) : wrapEn(s, q, w); }
    var a = cut(z), m;
    while (a.length > ln && z > 6.5) { z -= 0.3; a = cut(z); }
    while (a.length > ln && (a.length - 1) * z * 1.14 > ln * sp - z - 4.4 && z > 2.6) { z -= 0.2; a = cut(z); }
    m = a.length > ln ? (ln * sp - z - 4.4) / (a.length - 1) : sp; weigh(z);
    a.forEach(function (l, k) { var b = y - 3.4 + ln * sp - (ln - 1 - k) * m; if (a.length > ln) b = y - 3.4 + ln * sp - (a.length - 1 - k) * m; if (korean) fit(o, x, b, l, z, 'R', w, -0.02); else enLine(o, x, b, l, z); });
  }
  function drawSt(items, st, pg, h, key) {
    var n = items.length, r = laySt(st, n), o = [], part = items.slice((pg - 1) * r.per, pg * r.per); head(o, { book: h.book, rest: key ? '정답지' : h.rest, title: h.title, num: n, code: h.code, named: h.named }, key ? 'key' : 'test');
    part.forEach(function (p, i) {
      var y = Y0 + i * r.rh + 13.5, j, z = r.z * 0.99; num(o, 52, y, (pg - 1) * r.per + i + 1, 7.6); if (st.d) fit(o, 61, y, p[0].replace(/[{}]/g, ''), r.z, 'Y', R - 61); else fit(o, 61, y, p[1], r.z, 'R', R - 61, -0.02);
      for (j = 0; j < r.ln; j++) dots(o, 61, R, y + 0.6 + (j + 1) * r.sp);
      if (key) answer(o, 61, y + 0.6, p[st.d ? 1 : 0], st.d, z, R - 61, r.ln, r.sp);
    });
    foot(o, key ? '정답지' : h.foot || '', h.of ? pg + ' / ' + r.pages : pg); r.bars = []; r.svg = wrapSvg(o); return r;
  }
  /* ══ 흘려 담기 — 여러 종류를 한 장에, 문법, 빈칸, 어순.
     t = 넉넉함(-0.35 가장 빽빽 · 1 가장 넉넉 · 추천 쪽수는 -0.15 부터). 정한 쪽수에 들어가는 가장 큰 t 를 찾는다. */
  var T0 = -0.35, TR = -0.15, SAY = {
    voc: { ko: '뜻을 쓰세요', en: '영어로 쓰세요', mix: '빈 곳에 뜻이나 영어를 쓰세요' },
    gu: { write: '영어로 쓰세요', mean: '우리말로 쓰세요', blank: '빈칸을 채우세요', scr: '낱말을 바르게 늘어놓아 쓰세요' }
  }, KN = { voc: '어휘', gu: '구문', gram: '문법' };
  function str(v) { return v === null || v === undefined ? '' : String(v); }
  function one(v) { return str(v).replace(/\s+/g, ' ').trim(); }

  /* 글 조각: {t 글, f 글꼴, s 앞이 띄어짐, o 보기 차례, u 밑줄, b 빈칸 답} */
  function toks(s, f, more) {
    var o = [], re = /(\s*)(\S+)/g, m, t, k;
    while ((m = re.exec(s))) { t = { t: m[2], f: f, s: !!m[1] }; for (k in more || {}) t[k] = more[k]; o.push(t); }
    return o;
  }
  function tkw(k, z) { return k.b !== undefined ? Math.max(46, tw(k.b, z, 'Y') * 1.35 + 14) : tw(k.t, z, k.f); }
  function layTok(T, z, w) {                          // 붙은 조각(앞이 안 띄어진 것)은 함께 옮김
    var out = [[]], x = 0, sp = tw(' ', z, 'Y'), i, j, k, g, gw, a, n, A = [];
    T.forEach(function (k) {                          // 한 줄보다 긴 낱말은 자름
      var c, p; if (k.b !== undefined || tkw(k, z) <= w) { A.push(k); return; }
      for (n = 0; n < k.t.length; n += c) { c = k.t.length - n; while (c > 1 && tw(k.t.substr(n, c), z, k.f) > w) c--; p = {}; for (a in k) p[a] = k[a]; p.t = k.t.substr(n, c); p.s = n ? false : k.s; p.cut = n > 0; A.push(p); }
    });
    for (i = 0; i < A.length; i = j) {
      gw = 0; for (j = i; j < A.length && (j === i || (!A[j].s && !A[j].cut)); j++) gw += tkw(A[j], z);
      g = A.slice(i, j); a = A[i].s && x ? sp * (A[i].s === 2 ? 2 : 1) : 0;
      if (x && x + a + gw > w) { out.push([]); x = 0; a = 0; }
      for (n = 0; n < g.length; n++) {
        k = g[n]; gw = tkw(k, z); if (n) a = 0;
        if (n && x + gw > w) { out.push([]); x = 0; }
        out[out.length - 1].push({ x: x + a, w: gw, k: k, sp: a > 0 ? A[i].s : 0 }); x += a + gw;
      }
    }
    return out;
  }
  /* 한 줄 찍기 — 빈칸에서만 끊고 나머지는 이어서 */
  function putTok(o, x, y, ln, z, key, pick) {
    var run = [], x0 = 0, i, q, e, a, b;
    function flush() { if (run.length) o.push('<text x="' + n2(x + x0) + '" y="' + n2(y) + '" font-size="' + n2(z) + '">' + run.map(function (r) { return '<tspan font-family="' + F[r.f] + '">' + esc(r.t) + '</tspan>'; }).join('') + '</text>'); run = []; }
    for (i = 0; i < ln.length; i++) {
      q = ln[i];
      if (q.k.b !== undefined) { flush(); dots(o, x + q.x + 1, x + q.x + q.w - 1, y + 2.6); if (key) { a = tw(q.k.b, z, 'X'); fit(o, x + q.x + Math.max(2, (q.w - a) / 2), y, q.k.b, z, 'X', q.w - 4); } continue; }
      if (!run.length) x0 = q.x; else if (q.sp) run[run.length - 1].t += q.sp === 2 ? '  ' : ' ';
      a = run[run.length - 1]; if (a && a.f === q.k.f) a.t += q.k.t; else run.push({ t: q.k.t, f: q.k.f });
      if (q.k.u) line(o, x + q.x, y + 2.4, x + q.x + q.w, y + 2.4, 0.5);
    }
    flush();
    if (key && pick >= 0) {                           // 맞는 보기에 동그라미(줄이 갈라지면 밑줄)
      a = ln.filter(function (q) { return q.k.o === pick; });
      if (a.length) {
        b = a[a.length - 1]; e = b.x + b.w; b = a[0].x;
        if (a.length === a[0].k.on) o.push('<rect x="' + n2(x + b - 2.6) + '" y="' + n2(y - z * 0.86) + '" width="' + n2(e - b + 5.2) + '" height="' + n2(z * 1.2) + '" rx="' + n2(z * 0.6) + '" fill="none" stroke="#000" stroke-width=".9"/>');
        else line(o, x + b, y + 2.4, x + e, y + 2.4, 1.1);
      }
    }
  }
  /* 문법 문장: ( a / b ) 고르기 · [ ] 고쳐 쓰기 · 둘 다 없으면 문장과 답 줄 */
  function gramOf(it) {
    var s = one(it.s), a = one(it.a), m = it.f === 'r' ? null : /[(]([^()]*\/[^()]*)[)]/.exec(s), b, T = [], pick = -1, W;
    if (m) {
      W = m[1].split('/').map(one); T = toks(s.slice(0, m.index), 'Y');
      T.push({ t: '(', f: 'Y', s: /\s$/.test(s.slice(0, m.index)) });
      W.forEach(function (w, i) {
        var q = toks(' ' + (w || '-'), 'Y', { o: i }); q.forEach(function (k) { k.on = q.length; }); q[0].s = 2; T = T.concat(q);
        if (i < W.length - 1) T.push({ t: '/', f: 'Y', s: 2 });
        if (pick < 0 && w.toLowerCase() === a.toLowerCase()) pick = i;
      });
      T.push({ t: ')', f: 'Y', s: 2 }); T = T.concat(toks(s.slice(m.index + m[0].length), 'Y'));
      return { f: 'c', T: T, pick: pick, a: a, x: one(it.x) };
    }
    b = /\[([^\]]*)\]/.exec(s);
    if (b && one(b[1])) {
      T = toks(s.slice(0, b.index), 'Y'); W = toks(one(b[1]), 'X', { u: 1 }); W[0].s = false;
      T.push({ t: '[', f: 'Y', s: /\s$/.test(s.slice(0, b.index)) }); T = T.concat(W); T.push({ t: ']', f: 'Y', s: false }); T = T.concat(toks(s.slice(b.index + b[0].length), 'Y'));
    } else T = toks(s, 'Y');
    return { f: 'r', T: T, pick: -1, a: a, x: one(it.x) };
  }
  function chips(en) {                                // 어순: 문장부호를 떼고 짧은 것부터 · 가나다순(답이 드러나지 않게)
    return en.split(' ').map(function (t) { return t.replace(/^["“”(]+|[.,!?;:"“”)]+$/g, ''); }).filter(Boolean).sort(function (x, y) { return x.length - y.length || (x.toLowerCase() < y.toLowerCase() ? -1 : 1); });
  }

  /* 문항 하나의 높이와 그리는 법. z 글자 · w 폭 · t 넉넉함 · ln 답 줄 수 */
  function block(it, kd, z, w, t, ln, no) {
    var A, B, G, pz = Math.round(z * 1.02 * 10) / 10, sp, lead = z * 1.34, h, gap = 9.5 + t * 12, e;
    if (kd === 'gram') {
      G = gramOf(it); A = layTok(G.T, z, w); h = 4 + A.length * lead + gap; sp = 19 + t * 7; if (G.f === 'r') h += sp;
      return { h: h, draw: function (o, x, y, key) {
        var b = y + 4 + z, last = b + (A.length - 1) * lead, k, x0;
        num(o, x - 9, b, no, 7.6); A.forEach(function (l, i) { putTok(o, x, b + i * lead, l, z, key, G.pick); });
        if (G.f === 'r') {
          if (!key) dots(o, x, x + w, last + sp + 0.6); else fit(o, x, last + sp - 2, G.a, z, 'X', w);
          if (!key || !G.x) return;                     // 해설은 자리가 될 때만 작게: 답 오른쪽
          x0 = tw(G.a, z, 'X') + 14; if (x0 < w - 60 && hw(G.x, 6.6, 'R', -0.02) * 0.86 <= w - x0) fit(o, x + x0, last + sp - 2, G.x, 6.6, 'R', w - x0, -0.02);
        } else if (key && (G.x || G.pick < 0)) {        // 고르기: 문장 바로 아래 한 줄
          k = (G.pick < 0 ? '답 ' + G.a + (G.x ? ' · ' : '') : '') + G.x;
          if (G.pick < 0 || hw(k, 6.6, 'R', -0.02) * 0.86 <= w) fit(o, x, last + 10, k, 6.6, 'R', w, -0.02);
        }
      } };
    }
    e = one(it.e); sp = clamp(19.5 + t * 9, 17, 30);
    if (it.f === 'blank') {
      A = [];
      (it.ws || []).forEach(function (q) {
        var m = /^(["“”‘’(]*)(.*?)([.,!?;:"“”’)\]]*)$/.exec(str(q.w));
        if (!q.b || !m || !m[2]) { A.push({ t: str(q.w), f: 'Y', s: true }); return; }
        if (m[1]) A.push({ t: m[1], f: 'Y', s: true }); A.push({ t: '', b: m[2], f: 'Y', s: !m[1] }); if (m[3]) A.push({ t: m[3], f: 'Y', s: false });
      });
      G = 20 + t * 5; B = ko(one(it.t), pz * 0.94, w); A = layTok(A, z, w); h = 5 + A.length * G + B.length * 12 + gap;
      return { h: h, draw: function (o, x, y, key) {
        var b = y + 14; num(o, x - 9, b, no, 7.6); A.forEach(function (l, i) { putTok(o, x, b + i * G, l, z, key, -1); });
        b += (A.length - 1) * G + 14.5; B.forEach(function (l, i) { fit(o, x, b + i * 12, l, pz * 0.94, 'R', w, -0.02); });
      } };
    }
    if (it.f === 'mean') { A = hw(e, z, 'Y', 0) * 0.86 <= w ? [[[e, 0]]] : en(e, z, w); }
    else { A = one(it.t); A = hw(A, pz, 'R', -0.02) * 0.86 <= w ? [A] : ko(A, pz, w); }
    B = it.f === 'scr' ? layTok(toks('(', 'Y').concat(chips(e).reduce(function (a, c, i) { if (i) a.push({ t: '/', f: 'Y', s: true }); a.push({ t: c, f: 'Y', s: true }); return a; }, []), [{ t: ')', f: 'Y', s: true }]), z, w) : [];
    h = 20.5 + (A.length - 1) * lead + B.length * lead + ln * sp;
    return { h: h, draw: function (o, x, y, key) {
      var b = y + 13.5; num(o, x - 9, b, no, 7.6);
      A.forEach(function (l, i) { if (it.f !== 'mean') fit(o, x, b + i * lead, l, pz, 'R', w, -0.02); else if (A.length === 1) fit(o, x, b, e, z, 'Y', w); else enLine(o, x, b + i * lead, l, z); });
      b += (A.length - 1) * lead; B.forEach(function (l, i) { putTok(o, x, b + (i + 1) * lead, l, z, 0, -1); }); b += B.length * lead;
      if (key) answer(o, x, b + 0.6, it.f === 'mean' ? one(it.t) : e, it.f === 'mean', z, w, ln, sp);
      else for (var j = 0; j < ln; j++) dots(o, x, x + w, b + 0.6 + (j + 1) * sp);
    } };
  }
  /* 구문 답 줄: 우리말로 쓰기 한 줄 · 영어로 쓰기 두 줄(가장 긴 문장이 한 줄에 들어갈 만큼 짧으면 한 줄 · 두 줄이 모자라게 길면 세 줄).
     학생 글씨 한 글자를 영어 2.7mm · 우리말 3.4mm 로 어림. 우리말도 한 줄에 못 쓰게 길면 줄을 더함 */
  function autoLn(items, f, w) {
    var m = 0, k = f === 'mean' ? 3.4 : 2.7; items.forEach(function (it) { m = Math.max(m, one(k > 3 ? it.t : it.e).length); });
    if (f === 'blank') return 1;
    if (k > 3) { m = m * k / (w * MM); return m <= 1.6 ? 1 : m <= 2.6 ? 2 : 3; }
    m = m * 2.7 / (w * MM); return m <= 1 ? 1 : m <= 2.2 ? 2 : 3;
  }
  function secs(parts, st, t) {                       // 갈래마다 문항 높이를 셈
    var no = 1, all = 0, ck = [];
    parts.forEach(function (p) { all += p.items.length; });
    var nx = all > 99 ? 14.6 : 12, many = parts.length > 1;
    return parts.map(function (p) {
      var S = { kd: p.kd, n: p.items.length, no: no, items: p.items, gg: 0, say: p.say }, r, z, ln, c = p.kd === 'voc' ? st.c || (LAND ? 4 : 3) : st.gc || (LAND ? 2 : 1), pg;
      no += S.n; S.c = c; S.gut = c > 3 ? 14 : 18; S.cw = (R - L - (c - 1) * S.gut) / c;
      if (p.kd === 'voc') {
        r = S.r = { c: c, gut: S.gut, cw: S.cw, rh: 17.2 + t * 8.6, e: LAND ? Math.max(1, c - 1) : c, no: 15, xw: 21, gap: 7 };
        r.z = Math.min([0, 12, 11, 9.6, 8.2][r.e] || 8.2, r.rh * 0.68); r.k = clamp(r.z + (st.f || 0) * 0.4, 6.4, Math.max(r.z, Math.min(r.z + 2.4, r.rh * 0.72))) / r.z;
        r.wz = Math.round(r.z * r.k * 0.955 * 10) / 10; r.mz = Math.round(r.z * r.k * 0.925 * 10) / 10; r.room = r.cw - r.xw; S.gg = c > 2 ? 6 : 8;
        S.Q = colQ(p.items, r, st); r.q = S.Q[1]; S.h = null; S.ch = r.rh;
      } else {
        z = Math.round(clamp((p.kd === 'gram' ? 9.8 : 9.6) + Math.min(t, 0.6) * 1.8 + (st.f || 0) * 0.4, 7.4, 13.5) * 5) / 5; S.z = z; S.x = nx + 9; pg = S.cw - S.x;
        ln = S.ln = p.kd === 'gu' ? st.ln || autoLn(p.items, p.items[0].f, pg) : 1; S.w = pg;
        S.b = p.items.map(function (it, i) { return block(it, p.kd, z, pg, t, ln, S.no + i); }); S.h = S.b.map(function (b) { return b.h; });
      }
      S.hh = many || p.kd !== 'voc' ? 18 : 0; return S;
    });
  }
  function fill(S, i, A) {                            // i 번째부터 높이 A 인 단들에 몇 개
    var c, y, k = i, r, h, tops = [];
    for (c = 0; c < S.c && k < S.n; c++) for (y = 0, r = 0; k < S.n; k++, r++) { h = S.h ? S.h[k] : S.ch; if (r && r % 5 === 0) y += S.gg; if (y + h > A + 0.01) break; tops.push([c, y]); y += h; }
    tops.end = k - i; tops.h = tops.reduce(function (m, a, j) { return Math.max(m, a[1] + (S.h ? S.h[i + j] : S.ch)); }, 0); return tops;
  }
  function place(P, lim) {                            // 쪽 나누기
    var pages = [[]], y = Y0;
    P.forEach(function (S) {
      var i = 0, first = true, top, A, a, lo, hi, m, q;
      while (i < S.n) {
        top = y + (first ? (y > Y0 ? 10 : 0) + S.hh : 0); A = lim - top; a = A > 0 ? fill(S, i, A) : { end: 0 };
        if (!a.end || (first && y > Y0 && a.end < Math.min(S.n, S.c * (S.h ? 1 : 3)))) {
          if (y > Y0) { pages.push([]); y = Y0; continue; }
          a = fill(S, i, 1e4); a = a.slice(0, 1); a.end = 1; a.h = S.h ? S.h[i] : S.ch;             // 한 쪽보다 큰 문항은 없지만, 있어도 멈추지 않게
        }
        if (i + a.end >= S.n && S.c > 1) {            // 마지막 덩이는 단 높이를 고르게
          lo = 0; hi = a.h; for (q = 0; q < 16; q++) { m = (lo + hi) / 2; if (fill(S, i, m).end >= S.n - i) hi = m; else lo = m; }
          a = fill(S, i, hi);
        }
        pages[pages.length - 1].push({ S: S, i: i, a: a, y: top, head: first });
        y = top + a.h; i += a.end; first = false; if (i < S.n) { pages.push([]); y = Y0; }
      }
    });
    return pages;
  }
  function layMix(parts, st) {
    var o = {}, k, v = st.c, best, p0, p1, lo, hi, m, i, P, memo = {}, nv = 0, s2;
    function at(t) { t = Math.round(t * 100) / 100; if (!memo[t]) { P = secs(parts, o, t); memo[t] = { t: t, S: P, pages: place(P, Y1) }; } return memo[t]; }
    function small() { var q = []; TINY = 0; at(TR).S.forEach(function (S) { if (S.r) S.items.forEach(function (it) { cell(q, 0, 0, it, S.r, S.r.q, 1); cell(q, 0, 0, it, S.r, S.r.q, 0); }); }); return TINY; }
    for (k in st) o[k] = st[k];
    parts.forEach(function (p) { if (p.kd === 'voc') nv += p.items.length; });
    if (!v) {                                         // 어휘 단: 쪽수가 늘지 않으면 넓은 두 단
      o.c = LAND ? 4 : 3; p0 = at(TR).pages.length; memo = {}; o.c = LAND ? 3 : 2; if (nv > (LAND ? 90 : 60) || at(TR).pages.length > p0) { memo = {}; o.c = LAND ? 4 : 3; }
      while (o.c > (LAND ? 2 : 1) && small() > nv * 0.02) { memo = {}; o.c--; }                      // 글자가 너무 작아지면 단을 줄임
    }
    p0 = at(T0).pages.length; p1 = at(TR).pages.length; m = Math.max(p0, st.p || p1);
    lo = 0; hi = 100 - T0 * 100;                      // 그 쪽수에 드는 가장 넉넉한 모양
    while (lo < hi) { i = Math.ceil((lo + hi) / 2); if (at(T0 + i / 100).pages.length <= m) lo = i; else hi = i - 1; }
    best = at(clamp(T0 + lo / 100 + (st.s || 0) * 0.1, T0, 1.4));
    if (best.pages.length > 1) {                      // 마지막 쪽만 비지 않게 고르게
      lo = Y0 + 160; hi = Y1; for (i = 0; i < 12; i++) { s2 = (lo + hi) / 2; if (place(best.S, s2).length <= best.pages.length) hi = s2; else lo = s2; }
      if (place(best.S, hi).length === best.pages.length) best = { t: best.t, S: best.S, pages: place(best.S, hi) };
    }
    return { t: best.t, S: best.S, P: best.pages, pages: best.pages.length, min: p0, rec: p1, c: o.c, sUp: best.t < 1.39, sDn: best.t > T0 + 0.01 };
  }
  function drawMix(r, parts, st, pg, h, key) {
    var o = [], all = 0;
    parts.forEach(function (p) { all += p.items.length; });
    head(o, { book: h.book, rest: key ? '정답지' : h.rest, title: h.title, num: all, code: h.code, named: h.named }, key ? 'key' : 'test');
    r.P[pg - 1].forEach(function (g) {
      var S = g.S, c, x, q;
      if (g.head && S.hh) { if (g.y - S.hh > Y0 + 1) line(o, L, g.y - S.hh - 2, R, g.y - S.hh - 2, 0.25); txt(o, L, g.y - S.hh + 9.6, KN[S.kd], 8.8, 'B'); txt(o, L + tw(KN[S.kd], 8.8, 'B'), g.y - S.hh + 9.6, ' · ' + S.say, 8.8, 'R'); }
      for (q = 0; q < g.a.end; q++) {
        c = g.a[q][0]; x = L + c * (S.cw + S.gut);
        if (S.h) S.b[g.i + q].draw(o, x + S.x, g.y + g.a[q][1], key);
        else { num(o, x + 15, g.y + g.a[q][1] + S.ch * 0.66, S.no + g.i + q, 7); cell(o, x + 21, g.y + g.a[q][1] + S.ch * 0.66, S.items[g.i + q], S.r, S.r.q, key); }
      }
      for (c = 1; c < S.c; c++) { x = L + c * (S.cw + S.gut) - S.gut / 2; line(o, x, g.y + 1, x, g.y + g.a.h - 1, 0.25); }
    });
    foot(o, key ? '정답지' : h.foot || '', h.of ? pg + ' / ' + r.pages : pg); return wrapSvg(o);
  }

  /* ══ 접는 복습지 — 어휘 · 첫 번째 · 두 번째 ┊ 뜻. 점선을 따라 뒤로 접으면 뜻이 가려짐 */
  function layFold(items, st) {
    var n = items.length, r = {}, i, w = 0, m = 0, max = LAND ? 20 : 30, B = Y1 - Y0 - 13;
    r.pages = Math.min(n, st.p || Math.ceil(n / max)); r.per = Math.ceil(n / r.pages); r.pages = Math.ceil(n / r.per); r.gg = 5;
    r.rh = Math.min(36, (B - (Math.ceil(r.per / 5) - 1) * r.gg) / r.per); r.wz = Math.round(clamp(Math.min(11.5, r.rh * 0.46) + (st.f || 0) * 0.4, 7, 13.5) * 10) / 10; r.mz = Math.round(r.wz * 0.93 * 10) / 10;
    for (i = 0; i < n; i++) { w = Math.max(w, tw(items[i][0], r.wz, 'X')); m = Math.max(m, hw(items[i][1], r.mz, 'R', -0.02)); }
    r.x = L + 21; r.q = clamp(w * 0.9 + 4, 66, (R - L) * 0.27); r.mw = clamp(m * 0.9 + 4, 80, (R - L) * 0.27); r.fold = R - r.mw - 10; r.ww = (r.fold - 10 - r.x - r.q - 10 - 14) / 2; return r;
  }
  function drawFold(items, st, pg, h) {
    var r = layFold(items, st), o = [], x1 = r.x + r.q + 10, x2 = x1 + r.ww + 14, y = Y0 + 4.5, xm = r.fold + 10;
    head(o, { book: h.book, rest: h.rest, title: h.title, num: items.length }, 'hand');
    txt(o, r.x, y, '어휘', 7, 'R'); txt(o, x1, y, '첫 번째', 7, 'R'); txt(o, x2, y, '두 번째', 7, 'R'); txt(o, xm, y, '뜻', 7, 'R');
    items.slice((pg - 1) * r.per, pg * r.per).forEach(function (it, i) {
      var b = Y0 + 13 + i * r.rh + Math.floor(i / 5) * r.gg + r.rh * 0.62;
      num(o, r.x - 6, b, (pg - 1) * r.per + i + 1, 7.4);
      if (tw(it[0], r.wz, 'X') * 0.72 > r.q) two(o, r.x, b, it[0], r.wz, 'X', r.q, r.rh, 0); else fit(o, r.x, b, it[0], r.wz, 'X', r.q);
      dots(o, x1, x1 + r.ww, b + 2.8); dots(o, x2, x2 + r.ww, b + 2.8);
      if (hw(it[1], r.mz, 'R', -0.02) * 0.72 > r.mw) two(o, xm, b, it[1], r.mz, 'R', r.mw, r.rh, -0.02); else fit(o, xm, b, it[1], r.mz, 'R', r.mw, -0.02);
    });
    o.push('<path d="M' + n2(r.fold) + ' ' + n2(Y0 - 3) + 'V' + n2(Y1) + '" stroke="#000" stroke-width=".7" stroke-dasharray="3 2.6"/>');
    foot(o, '점선을 뒤로 접고, 뜻을 두 번 써요', pg); r.svg = wrapSvg(o); return r;
  }

  /* ══ 한 벌 — o = {type 'test' · 'key' · 'hand' · 'fold', parts [{kd, f, items}], st 모양, h {book, rest, title, code, named, foot, kn 참 = 유인물의 작은 줄에 그 종류 이름만}}
     돌려주는 것: {n 쪽수, page(쪽) → svg, r 모양 값, tune() 고를 것과 숫자} */
  function copy(a) { var b = {}, k; for (k in a) b[k] = a[k]; return b; }
  function shy(draw, n) { var i, s = 0; for (i = 1; i <= n; i++) { draw(i); s += TINY; } return s; }
  function vocPairs(p) { return p.items.map(function (it, i) { return [one(it.w), one(it.m), (p.f === 'mix' ? i % 2 : p.f === 'en') ? 'en' : 'ko']; }); }
  function gramHand(it) {
    var g = /[(]([^()]*\/[^()]*)[)]|\[([^\]]*)\]/.exec(one(it.s)), s = one(it.s).replace(/[{}]/g, ''), a = one(it.a).replace(/[{}]/g, ''), x = one(it.x) || one(it.p);
    return g ? [s.slice(0, g.index) + '{' + a + '}' + s.slice(g.index + g[0].length), x] : [s, a + (x ? ' · ' + x : '')];
  }
  /* 어휘 유인물 · 시험지의 추천 모양: 쪽수를 가장 적게 하되 글자가 너무 작아지는 어휘가 거의 없게 */
  function easy(st, base, n, lay, draw, more) {
    var p, q, s, b = null, t;
    if (st.p || st.c) return st;
    for (p = base; p <= base * 3 + 1 && p <= n; p++) { s = copy(st); s.p = p; t = lay(s); q = shy(function (i) { draw(s, i); }, t.pages); if (!b || q < b[0] * 0.6) b = [q, s]; if (q <= n * 0.02) break; }
    if (b && b[0] > n * 0.02) more.forEach(function (m) {                                          // 그래도 작으면 한 단으로
      s = copy(st); for (q in m) s[q] = m[q]; t = lay(s); q = shy(function (i) { draw(s, i); }, t.pages); if (q < b[0] * 0.6) b = [q, s];
    });
    return b ? b[1] : st;
  }
  function seen(r, x) { r.bars = x.bars; return x.svg; }   // 칸 경계는 쪽마다 다름 → 방금 그린 쪽의 자리
  var LIB = {
    voc: function (it, st, h) {
      if (st.c) { st = copy(st); st.c = clamp(st.c, LAND ? 2 : 1, LAND ? 5 : 4); st.g = clamp(st.g || Math.ceil(it.length / 10 / st.c), 2, LAND ? 5 : 8); }
      var A = it, n = A.length, base = Math.ceil(n / (LAND ? 200 : 210)), s = st.c ? st : easy(st, base, n, function (q) { return layVoc(q, n); }, function (q, i) { drawVoc(A, q, i, h); }, [{ c: LAND ? 2 : 1, g: LAND ? 3 : 4 }, { c: LAND ? 2 : 1, g: 3 }]), low = Math.ceil(n / (LAND ? 250 : 240));
      if (s.p && s.p < low) { s = copy(s); s.p = low; }
      var r = drawVoc(A, s, 1, h); return { n: r.pages, r: r, st: s, page: function (i) { return seen(r, drawVoc(A, s, i, h)); } };
    },
    vt: function (it, st, h, key) {
      var n = it.length, m = LAND ? n <= 40 ? 40 : n <= 60 ? 60 : 100 : n <= 60 ? 60 : 120, base = Math.ceil(n / m), s, low = Math.ceil(n / (LAND ? 120 : 150)), r;
      if (st.c) { st = copy(st); st.c = clamp(st.c, LAND ? 2 : 1, LAND ? 5 : 4); st.rows = clamp(st.rows || Math.ceil(n / st.c / 5) * 5, LAND ? 10 : 15, LAND ? 30 : 45); }
      s = easy(st, base, n, function (q) { return layVt(q, n); }, function (q, i) { drawVt(it, q, i, h, 1); drawVt(it, q, i, h); }, [{ c: LAND ? 2 : 1, rows: LAND ? 25 : 35 }, { c: LAND ? 2 : 1, rows: LAND ? 20 : 25 }]);
      if (s.p && s.p < low) { s = copy(s); s.p = low; }
      r = layVt(s, n); if (h.of === undefined && r.pages > 1) { h = copy(h); h.of = 1; }
      r = drawVt(it, s, 1, h); return { n: r.pages, r: r, st: s, page: function (i) { return seen(r, drawVt(it, s, i, h, key)); } };
    },
    syn: function (it, st, h) {
      var n = it.length, s = copy(st), i, r, ok, cap; delete s.f;   // 쪽수를 먼저 정하고 글자 크기는 그 안에서
      function sweep() { cap = 9; ok = true; for (i = 1; i <= Math.ceil(n / (s.per || Math.ceil(n / s.p))); i++) { r = laySyn(it, s, i); cap = Math.min(cap, r.s); if (r.pad < 3.2 || (!st.p && !st.per && r.s < 0.85)) ok = false; } }
      if (s.per) { for (; s.per > 1; s.per--) { sweep(); if (ok) break; } }
      else for (s.p = st.p || Math.ceil(n / 24); s.p <= n; s.p++) { sweep(); if (ok) break; }
      if (st.f) s.f = st.f; else s.cap = cap; r = drawSyn(it, s, 1, h); r.pages = Math.ceil(n / r.per);
      return { n: r.pages, r: r, st: s, page: function (i) { return seen(r, drawSyn(it, s, i, h)); } };
    },
    st: function (it, st, h, key) {
      var n = it.length, s = copy(st), r, low = Math.ceil(n / Math.floor((BODY + 4) / (20.5 + (s.ln || 2) * 17)));
      if (s.p && s.p < low) s.p = low; r = laySt(s, n); if (r.pages > 1) { h = copy(h); h.of = 1; }
      r = drawSt(it, s, 1, h); return { n: r.pages, r: r, st: s, page: function (i) { return drawSt(it, s, i, h, key).svg; } };
    }
  };
  function plain(items, f) {                          // 구문 시험지: 물음이 모두 한 줄이면 이미 다듬은 모양 그대로
    return items.every(function (it) { return hw(one(f === 'mean' ? it.e : it.t), 9.8, f === 'mean' ? 'Y' : 'R', f === 'mean' ? 0 : -0.02) * 0.86 <= R - 61; });
  }
  function job(o) {
    var st = copy(o.st || {}), h = copy(o.h || {}), parts = o.parts.filter(function (p) { return p.items.length; }), key = o.type === 'key' ? 1 : 0, list = [], r, p, J;
    paper(st.land); if (!parts.length) return null; if (key) h.named = false;
    if (o.type === 'fold') {
      p = []; parts.forEach(function (q) { if (q.kd === 'voc') p = p.concat(vocPairs(q)); }); if (!p.length) return null;
      r = drawFold(p, st, 1, h); J = { n: r.pages, r: r, lib: 'fold', page: function (i) { return drawFold(p, st, i, h).svg; }, items: p.length };
    } else if (o.type === 'hand') {
      parts.forEach(function (q) {
        var a; if (h.kn) { h = copy(h); h.rest = KN[q.kd]; }
        a = q.kd === 'voc' ? LIB.voc(vocPairs(q), st, h) : LIB.syn(q.items.map(q.kd === 'gram' ? gramHand : function (it) { return [one(it.b || it.e), one(it.t)]; }), st, h);
        a.kd = q.kd; a.items = q.items.length; list.push(a);
      });
      J = { n: 0, r: list[0].r, lib: list[0].kd === 'voc' ? 'voc' : 'syn', list: list, items: list[0].items, page: function (i) { var k = 0; while (i > list[k].n) i -= list[k++].n; return list[k].page(i); } };
      list.forEach(function (a) { J.n += a.n; });
    } else {
      parts.forEach(function (q) { q.say = q.kd === 'gram' ? sayGram(q.items) : SAY[q.kd][q.f]; if (q.kd === 'gu') q.items.forEach(function (it) { it.f = q.f; }); });
      p = parts[0]; J = { items: 0 }; parts.forEach(function (q) { J.items += q.items.length; });
      if (parts.length === 1 && p.kd === 'voc') { r = LIB.vt(vocPairs(p), st, h, key); J.lib = 'vt'; }
      else if (parts.length === 1 && p.kd === 'gu' && !LAND && (p.f === 'write' || p.f === 'mean') && plain(p.items, p.f) && !st.gc) {
        if (!st.ln) st.ln = autoLn(p.items, p.f, R - 61); if (p.f === 'mean') st.d = 1;
        r = LIB.st(p.items.map(function (it) { return [one(it.e), one(it.t)]; }), st, h, key); J.lib = 'st';
      } else {
        parts = parts.map(function (q) { return q.kd === 'voc' ? { kd: 'voc', f: q.f, say: q.say, items: vocPairs(q) } : q; });
        r = layMix(parts, st); if (r.pages > 1) h.of = 1; J.lib = 'mix'; r.c = r.c || st.c; p = r;
        r = { n: p.pages, r: p, page: function (i) { return drawMix(p, parts, st, i, h, key); } };
      }
      J.n = r.n; J.r = r.r; J.page = r.page;
    }
    J.st = st; J.land = LAND; r = J.page;
    J.page = function (i) { paper(st.land); return r(i); };
    J.low = function (i) { J.page(i); return LEAST; };
    return J;
  }
  function sayGram(items) {
    var c = 0; items.forEach(function (it) { if (gramOf(it).f === 'c') c++; });
    return c === items.length ? '알맞은 것에 동그라미' : c ? '알맞은 것에 동그라미, [ ] 안은 고쳐 쓰기' : '[ ] 안을 바르게 고쳐 쓰세요';
  }

  /* ══ 고를 것과 숫자 — 추천이 먼저. o.st 를 바꾸는 함수를 줄마다 돌려줌(dn 줄이기 · up 늘리기 · set 고르기, 못 가는 쪽은 null) */
  var OWN = ['c', 'g', 'rows', 'per', 'sp', 'q', 'k', 'f', 'gc', 's', 'ln'], UNIT = { voc: '개', syn: '문장', vt: '문항', st: '문항', mix: '문항', fold: '개' }, LEAN = { voc: 40, syn: 6, vt: 20, st: 4, mix: 5, fold: 10 };
  function mm(v) { return (v * MM).toFixed(1) + 'mm'; }
  function own(st) { return OWN.some(function (k) { return st[k]; }); }
  function wipe(st, all) { OWN.forEach(function (k) { delete st[k]; }); if (all) delete st.p; }
  function tune(o, J) {
    var st = o.st, b, r, br, rows = [], ch = [], lib, N, p, q, i, base = { land: st.land || 0 }, from;
    J = J || job(o); if (!J) return null; r = J.r; lib = J.lib; N = J.items;
    function mk(s) { var a = copy(o); a.st = s; return job(a); }
    q = mk(base); from = q.n;
    if (!J.list || J.list.length < 2) {
      ch.push({ p: 0, n: q.n, rec: true });
      for (p = lib === 'mix' ? q.r.min : from + 1; p < from + 4; p++) {
        if (p === from || (p > from && N / p < LEAN[lib])) continue;
        if (p > from) { i = mk({ land: base.land, p: p }); if (i.n !== p) continue; }
        ch.push({ p: p, n: p, rec: false });
      }
      ch.forEach(function (c) { c.on = !own(st) && (c.p === (st.p || 0) || (!!st.p && st.p === c.n)); });
    }
    b = mk(st.p ? { land: base.land, p: st.p } : base); br = b.r; paper(st.land);
    function size(z, bz, lo, hi) { return { id: 'f', lab: '글자 크기', val: z.toFixed(1) + 'pt', b: bz.toFixed(1) + 'pt', dn: lo ? function () { st.f = (st.f || 0) - 1; } : null, up: hi ? function () { st.f = (st.f || 0) + 1; } : null }; }
    function wide(lab, k, sg) { return { id: 'q', lab: lab, val: Math.round(r.wide) + 'mm', b: Math.round(br.wide) + 'mm', bar: 1, dn: (k ? r.kLo : r.qHi) ? function () { if (k) st.k = (st.k || 0) - 1; else st.q = (st.q || 0) + 1; } : null, up: (k ? r.kHi : r.qLo) ? function () { if (k) st.k = (st.k || 0) + 1; else st.q = (st.q || 0) - 1; } : null }; }
    function lines(v, bv) { return { id: 'ln', lab: '답 줄', seg: [[1, '1'], [2, '2'], [3, '3']], v: v, b: bv, u: '줄', set: function (x) { st.ln = x; st.sp = 0; } }; }
    var cs = LAND ? [[2, '2'], [3, '3'], [4, '4'], [5, '5']] : [[1, '1'], [2, '2'], [3, '3'], [4, '4']];
    if (lib === 'voc') {
      q = LAND ? 5 : 8; p = function (d) { return function () { st.c = r.c; st.g = r.g + d; st.f = 0; }; };
      rows = [{ id: 'per', lab: '한 쪽에', val: r.per + '개', b: br.per + '개', dn: r.g > 2 ? p(-1) : null, up: r.g < q ? p(1) : null },
        { id: 'c', lab: '가로 단', seg: cs, v: r.c, b: br.c, u: '단', set: function (x) { st.g = Math.max(2, r.g); st.c = x; st.q = 0; st.f = 0; } },
        { id: 'rh', lab: '세로 줄 높이', val: mm(r.rh), b: mm(br.rh), dn: r.g < q ? p(1) : null, up: r.g > 2 ? p(-1) : null },
        wide('뜻 칸 폭'), size(r.wz, br.wz, r.z * r.k > 6.5, r.z * r.k < r.zMax - 0.05)];
    } else if (lib === 'vt') {
      q = LAND ? 30 : 45; i = LAND ? 10 : 15; p = function (d) { return function () { st.c = r.c; st.rows = r.rows + d; st.f = 0; }; };
      rows = [{ id: 'c', lab: '가로 단', seg: cs, v: r.c, b: br.c, u: '단', set: function (x) { st.rows = Math.max(i, r.rows); st.c = x; st.q = 0; st.f = 0; } },
        { id: 'rh', lab: '세로 줄 높이', val: mm(r.rh), b: mm(br.rh), dn: r.rows < q ? p(5) : null, up: r.rows > i ? p(-5) : null },
        wide('답 칸 폭'), size(r.wz, br.wz, r.z * r.k > 6.5, r.z * r.k < r.zMax - 0.05)];
    } else if (lib === 'syn') {
      p = function (d) { return function () { st.per = r.per + d; st.f = 0; }; };
      rows = [{ id: 'per', lab: '한 쪽에', val: r.per + '문장', b: br.per + '문장', dn: r.per > Math.min(6, N) ? p(-1) : null, up: r.per < N && r.pad > 4.4 ? p(1) : null },
        wide('우리말 칸 폭', 1), size(r.z, br.z, r.dn, r.up)];
    } else if (lib === 'st') {
      rows = [lines(r.ln, br.ln),
        { id: 'sp', lab: '세로 답 줄 사이', val: mm(r.sp), b: mm(br.sp), dn: r.sp > 17.1 ? function () { st.sp = Math.max(17, r.sp - 1.417); } : null, up: r.sp < 34 ? function () { st.sp = r.sp + 1.417; } : null },
        size(r.z, br.z, r.z > 7.9, r.z < 12.9)];
    } else if (lib === 'mix') {
      q = {}; r.S.forEach(function (S) { q[S.kd] = S; });
      if (q.voc) rows.push({ id: 'c', lab: '어휘 단', seg: cs, v: q.voc.c, b: br.c, u: '단', set: function (x) { st.c = x; } });
      if (q.gu || q.gram) rows.push({ id: 'gc', lab: '문장 단', seg: [[1, '1'], [2, '2']], v: (q.gu || q.gram).c, b: LAND ? 2 : 1, u: '단', set: function (x) { st.gc = x; } });
      if (q.gu && q.gu.items[0].f !== 'blank') { p = 0; br.S.forEach(function (S) { if (S.kd === 'gu') p = S.ln; }); rows.push(lines(q.gu.ln, p)); }
      rows.push({ id: 's', lab: '세로 줄 사이', val: mm(18.4 + r.t * 9), b: mm(18.4 + br.t * 9), dn: r.sDn ? function () { st.s = (st.s || 0) - 1; } : null, up: r.sUp ? function () { st.s = (st.s || 0) + 1; } : null });
      i = r.S[0]; p = br.S[0]; rows.push(size(i.z || i.r.wz, p.z || p.r.wz, (st.f || 0) > -6, (st.f || 0) < 6));
    } else rows = [size(r.wz, br.wz, r.wz > 7.1, r.wz < 13.4 && r.wz < r.rh * 0.6)];
    rows.push({ id: 'land', lab: '종이 방향', seg: [[0, '세로'], [1, '가로']], v: st.land || 0, set: function (x) { wipe(st, true); st.land = x; } });
    J.page(1); return { ch: ch, rows: rows, own: own(st), unit: UNIT[lib], tiny: LEAST < 6 };
  }

  /* ══ 시험 코드 · 씨앗 난수 · 뽑기(예전 시험지와 같은 셈이라 같은 시험이면 같은 코드) */
  var CODE_CH = 'ACDEFGHJKMNPQRTUVWXY34679';          // 헷갈리는 0 O 1 I L 2 Z 5 S 8 B 뺌
  function code(t) {
    var s = str(t), h = 7, g = 3, i, c, o = '';
    for (i = 0; i < s.length; i++) { c = s.charCodeAt(i); h = (h * 31 + c) % 2147483647; g = (g * 131 + c + 7) % 1000003; }
    h = (h + g * 7919) % 2147483647;
    for (i = 0; i < 4; i++) { o += CODE_CH.charAt(h % CODE_CH.length); h = Math.floor(h / CODE_CH.length) + (i + 1) * g; }
    return o;
  }
  function seeded(t) {
    var h = 7, s = str(t), i;
    for (i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) % 2147483647;
    if (h <= 0) h += 2147483646;
    return function () { h = (h * 16807) % 2147483647; return (h - 1) / 2147483646; };
  }
  function pick(n, m, rnd) {
    var o = [], i, j, t;
    for (i = 0; i < n; i++) o.push(i);
    for (i = n - 1; i > 0; i--) { j = Math.floor(rnd() * (i + 1)); if (!(j >= 0 && j <= i)) j = i; t = o[i]; o[i] = o[j]; o[j] = t; }
    return o.slice(0, m);
  }
  /* 구문 유인물에서 굵게: 구문 칸에 적힌 영어가 문장에 있으면 그 자리 */
  function bold(e, p) {
    var s = one(e).replace(/[{}]/g, ''), a = str(p).match(/[A-Za-z][A-Za-z'’-]*(?: [A-Za-z][A-Za-z'’-]*)*/g) || [], done = [];
    a.forEach(function (w) {
      var m = w.length > 1 && new RegExp('(^|[^A-Za-z])(' + w.replace(/[^A-Za-z ]/g, '.') + ')(?![A-Za-z])', 'i').exec(s), i;
      if (!m) return; i = m.index + m[1].length; if (!done.some(function (d) { return i < d[1] && i + m[2].length > d[0]; })) done.push([i, i + m[2].length]);
    });
    done.sort(function (x, y) { return y[0] - x[0]; }).forEach(function (d) { s = s.slice(0, d[0]) + '{' + s.slice(d[0], d[1]) + '}' + s.slice(d[1]); });
    return s;
  }

  /* ══ 인쇄할 글 — list = [{svg, land}] · 빈 면은 svg 없이 */
  function doc(list, title) {
    return '<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>' + esc(title || '인쇄') + '</title><style>' + css() +
      '@page{size:210mm 297mm;margin:0}@page wide{size:297mm 210mm;margin:0}*{margin:0;padding:0}html,body{background:#fff}' +
      '.pg{width:210mm;height:297mm;overflow:hidden;break-after:page;page-break-after:always;break-inside:avoid}.pg.w{page:wide;width:297mm;height:210mm}.pg:last-child{break-after:auto;page-break-after:auto}' +
      'svg{display:block;width:100%;height:100%}text{white-space:pre;font-kerning:normal}</style></head><body>' +
      list.map(function (p) { return '<div class="pg' + (p.land ? ' w' : '') + '">' + (p.svg || '') + '</div>'; }).join('') + '</body></html>';
  }

  paper(0);
  window.HisPaper = {
    MM: MM, ready: ready, css: css, paper: paper, box: function () { return { W: W, H: H, L: L, R: R, Y0: Y0, Y1: Y1, FT: FT }; }, tw: tw,
    voc: drawVoc, vt: drawVt, syn: drawSyn, st: drawSt, layVoc: layVoc, layVt: layVt, laySt: laySt,
    job: job, tune: tune, named: named, doc: doc, own: own, wipe: wipe, code: code, seeded: seeded, pick: pick, bold: bold, SAY: SAY, KN: KN
  };
})();
