/* 히즈클래스 · 선생님 화면: 세트 합치기 · 나누기 · 겹침만 빼기(원장님 계정 · 처음 누를 때만 읽음 · ES5)
   LecSetsT.calc(L) = 셈만(화면 없음 · 검사가 그대로 부름) · LecSetsT.create(env) = 창 → {open(o), isOpen(), close()}
   - 원래 세트와 학생 기록은 건드리지 않음: 문항을 베껴 새 세트로 만듦(lec_set_put 을 차례로)
   - 겹침 = L.setNorm 으로 고른 글이 같음(어휘 w · 구문 e · 문법 s)
   - env = class-admin.html 의 spEnv() */
(function (W) {
  'use strict';
  if (W.LecSetsT) return;
  var DAY = 86400000, PER = 30, OPTS = [60, 40, 30, 20], TT = 60, MM = 200;   /* 하루 추천 30개 · 고를 것 · 이름과 뜻의 글자 한도(서버와 같음) */
  var FLD = { voc: ['n', 'w', 'm', 'ex'], gu: ['n', 'e', 't', 'p'], gram: ['n', 's', 'a', 'x', 'p'] }, KEY = { voc: 'w', gu: 'e', gram: 's' };

  function str(v) { return v == null ? '' : String(v); }
  function trim(v) { return str(v).replace(/^\s+|\s+$/g, ''); }
  function has(o, k) { return Object.prototype.hasOwnProperty.call(o, k); }
  function two(n) { return (n < 10 ? '0' : '') + n; }

  function calc(L) {
    function clen(s) { return L.clen ? L.clen(s) : str(s).length; }
    function left(s, n) { return L.left ? L.left(s, n) : str(s).slice(0, Math.max(0, n)); }
    function key(kind, it) { return L.setNorm(it[KEY[kind]]); }
    /* 문항 하나를 새 세트로 베낌(열쇠 k 는 빼고 · 빈 예문은 칸도 없음) */
    function item(kind, it) {
      var o = {}, f = FLD[kind], i;
      for (i = 0; i < f.length; i += 1) {
        if (it[f[i]] == null || (it[f[i]] === '' && f[i] === 'ex')) continue;
        o[f[i]] = it[f[i]];
      }
      return o;
    }
    /* 뜻을 조각으로(쉼표 · 쌍반점 · 빗금 · 가운뎃점 · 괄호 안은 안 나눔) → [{t 글, k 견줄 글}] */
    function means(m) {
      var out = [], cur = '', d = 0, s = str(m), i, c;
      function put() {
        var t = trim(cur), k;
        cur = '';
        if (!t) return;
        k = t.replace(/\([^()]*\)|\[[^\[\]]*\]/g, ' ').replace(/^\s*(n|v|vt|vi|a|ad|adj|adv|prep|conj|pron|int|phr)\.\s*/i, '');
        k = L.setNorm(k).replace(/\s+/g, '');
        out.push({ t: t, k: k || L.setNorm(t).replace(/\s+/g, '') });
      }
      for (i = 0; i < s.length; i += 1) {
        c = s.charAt(i);
        if (c === '(' || c === '[') d += 1;
        if ((c === ')' || c === ']') && d) d -= 1;
        if (!d && /[,;\/·ㆍ]/.test(c)) put(); else cur += c;
      }
      put();
      return out;
    }
    function inAny(a, k) { var i; for (i = 0; i < a.length; i += 1) { if (a[i].k === k) return true; } return false; }

    /* 모으기: join = 겹친 것은 하나만(어휘는 다른 뜻을 뒤에 덧붙임 · 덧붙여 200자를 넘으면 잘라 없애지 않고 따로 한 줄로 남김)
       → {items, all 모두, gone 뺀 수, dup 겹친 문항(합친 뒤)} */
    function gather(on, join, kind) {
      var out = [], from = [], at = {}, dup = [], all = 0;
      function add(h, a) { return a.reduce(function (t, v) { return t ? t + ', ' + v.t : v.t; }, trim(h.m)); }
      on.forEach(function (x, xi) {
        x.items.forEach(function (src) {
          var it = item(kind, src), k = key(kind, it), q, more = [], to;
          all += 1;
          function mark(i) { if (dup.indexOf(i) < 0) dup.push(i); }
          if (join && has(at, k)) {
            q = at[k];
            if (kind !== 'voc') { mark(q[0]); return; }
            means(it.m).forEach(function (v) { if (!inAny(more, v.k) && !q.some(function (i) { return inAny(means(out[i].m), v.k); })) more.push(v); });
            to = more.length ? q.filter(function (i) { return clen(add(out[i], more)) <= MM; })[0] : q[0];
            if (to != null) {
              if (more.length) out[to].m = add(out[to], more);
              if (!out[to].ex && it.ex) out[to].ex = it.ex;
              mark(to); return;
            }
            q.push(out.length);
          } else at[k] = [out.length];
          out.push(it); from.push(xi);
        });
      });
      if (again(out, from)) out.forEach(function (it, i) { it.n = String(i + 1); });
      return { items: out, all: all, gone: all - out.length, dup: dup.map(function (i) { return out[i]; }) };
    }
    /* 번호가 세트마다 1, 2, 1, 2 로 되풀이되나 · 한 세트 안에서 같은 번호를 여럿이 쓰면(지문 번호) 차례 번호가 아니므로 그대로 둠 */
    function again(out, from) {
      var by = {}, twice = false, same = false;
      out.forEach(function (it, i) {
        var n = trim(it.n);
        if (!n) return;
        if (!has(by, n)) by[n] = [];
        if (by[n].indexOf(from[i]) >= 0) same = true; else if (by[n].length) twice = true;
        by[n].push(from[i]);
      });
      return twice && !same;
    }
    /* 겹침만 빼기: 세트는 따로 두고, 앞 세트에 이미 나온 것을 뒤 세트에서 뺌 · 뜻이 하나라도 앞에 없던 어휘는 남김(all = 참이면 그것도 뺌)
       → {sets [{x, items, gone}], other [{w, m}] 뜻이 다른 어휘, n 뺀 수, ch 새로 만들 것, none 모두 겹쳐 남는 것이 없는 세트} */
    function lessen(on, all, kind) {
      var seen = {}, other = [], sets;
      sets = on.map(function (x) {
        var gone = [], mine = [], left1 = x.items.filter(function (it) {
          var k = key(kind, it), had = has(seen, k) ? seen[k] : null, ms = kind === 'voc' ? means(it.m) : [], same;
          mine.push([k, ms, it]);
          if (!had) return true;
          same = kind !== 'voc' || ms.every(function (v) { return inAny(had.ms, v.k); });
          if (!same) other.push({ w: it.w, m: had.t.concat(it.m).filter(function (t) { return trim(t); }).join(' / ') });
          if (same || all) { gone.push(it[KEY[kind]]); return false; }
          return true;
        });
        mine.forEach(function (q) {
          if (!has(seen, q[0])) seen[q[0]] = { ms: [], t: [] };
          seen[q[0]].ms = seen[q[0]].ms.concat(q[1]);
          if (kind === 'voc' && seen[q[0]].t.indexOf(q[2].m) < 0) seen[q[0]].t.push(q[2].m);
        });
        return { x: x, items: left1.map(function (it) { return item(kind, it); }), gone: gone };
      });
      return { sets: sets, other: other, n: sets.reduce(function (v, q) { return v + q.gone.length; }, 0),
        ch: sets.filter(function (q) { return q.gone.length && q.items.length; }), none: sets.filter(function (q) { return !q.items.length; }) };
    }

    /* 이름에서 번호 읽기: 앞말과 뒷말이 모두 같고 번호만 다르면 {p 앞말, s 뒷말, r [[첫, 끝]]} · 아니면 null */
    function nums(on) {
      var ts = on.map(function (x) { return trim(x.title); }), p, r = [], s = null, ok, fr;
      if (ts.length < 2) return null;
      fr = ts.map(function (t) { return /^(.*\S)\s+(\d+)\s*\/\s*(\d+)$/.exec(t); });   /* «이름 1/4 · 이름 2/4» = 앞서 나눈 것 */
      if (fr.every(function (m) { return m && m[1] === fr[0][1] && m[3] === fr[0][3]; })) return { p: fr[0][1], s: '', r: fr.map(function (m) { return [+m[2], +m[2]]; }), part: true };
      p = ts[0];
      ts.forEach(function (t) { while (p && t.slice(0, p.length) !== p) p = p.slice(0, -1); });
      p = p.replace(/(\d+\s*[~〜～–\-]\s*)?\d*$/, '');
      ok = ts.every(function (t) {
        var m = /^(\d+)(?:\s*[~〜～–\-]\s*(\d+))?(.*)$/.exec(t.slice(p.length));
        if (!m || (s !== null && m[3] !== s)) return false;
        s = m[3]; r.push([+m[1], +(m[2] || m[1])]);
        return true;
      });
      return ok ? { p: p, s: s, r: r } : null;
    }
    function clip(t, tail) { return trim(left(trim(t), TT - clen(tail || ''))) + (tail || ''); }
    /* 18~24번 · 29~34번 → 18~34번 · 1강 · 2강 → 1~2강 · 3월 · 6월 → 3·6월 · 번호가 없으면 «첫 이름 외 2세트» */
    function autoName(on) {
      var q, a, r, i, run = true, one = true;
      if (!on.length) return '';
      if (on.length === 1) return trim(on[0].title);
      q = nums(on);
      if (!q) return clip(on[0].title, ' 외 ' + (on.length - 1) + '세트');
      if (q.part) return q.p;
      r = q.r.slice().sort(function (x, y) { return x[0] - y[0]; });
      for (i = 0; i < r.length; i += 1) { if (r[i][0] !== r[i][1]) one = false; if (i && r[i][0] !== r[i - 1][1] + 1) run = false; }
      a = one && !run && r.length < 5 ? r.map(function (x) { return x[0]; }).join('·')
        : r[0][0] + '~' + Math.max.apply(null, r.map(function (x) { return x[1]; }));
      return clip(q.p + a + q.s, '');
    }
    /* 이어 붙이는 차례: 이름의 번호 → 없으면 공개일이 이른 것 먼저 → 같은 날은 먼저 만든 것 먼저(만든 때를 모르면 목록 차례) */
    function order(on) {
      var q = nums(on), a = on.map(function (x, i) { return { x: x, i: i, n: q ? q.r[i][0] : 0, at: Date.parse(str(x.at)) }; }), t = a.every(function (u) { return u.at === u.at; });
      a.sort(function (u, v) {
        if (q && u.n !== v.n) return u.n - v.n;
        if (!q && str(u.x.on) !== str(v.x.on)) return str(u.x.on) < str(v.x.on) ? -1 : 1;
        return (t && u.at - v.at) || u.i - v.i;
      });
      return a.map(function (u) { return u.x; });
    }
    /* 고르게 자르기: [[첫 자리, 개수]] · 많아야 하나 차이 */
    function cut(N, k) {
      var a = [], q = Math.floor(N / k), x = N % k, s = 0, i, n;
      for (i = 0; i < k; i += 1) { n = q + (i < x ? 1 : 0); a.push([s, n]); s += n; }
      return a;
    }
    function each(N, k, u) { return (N % k ? Math.floor(N / k) + '~' + Math.ceil(N / k) : N / k) + u + '씩'; }
    /* 여는 날: day 0 한 번에 · 1 날마다 · 2 주말 빼고 */
    function when(first, day, i) {
      var p = str(first).split('-'), d = new Date(Date.UTC(+p[0], +p[1] - 1, +p[2])), k = 0;
      function off() { return day === 2 && d.getUTCDay() % 6 === 0; }
      function next() { d = new Date(d.getTime() + DAY); }
      if (day) { while (off()) next(); while (k < i) { next(); if (!off()) k += 1; } }
      return d.getUTCFullYear() + '-' + two(d.getUTCMonth() + 1) + '-' + two(d.getUTCDate());
    }
    function over(a) { return !!(L.setBytes && L.setBytes(a) > (L.SET_BYTES || 1048576) * 0.98); }

    /* 지금 고른 것으로 만들 것 · on = [{id, title, kind, on 공개일, at 만든 때, cls, items}] · m = {mode, k, dup, all, day, first, name, names} · lim = 한 세트 한도(0 = 없음)
       → {on, kind, mode 'j' | 'c' | 'x', N, k, low, hi, rec, opts, g, x, name, jobs [{title, on, cls, items, src}]} */
    function plan(on0, m, lim) {
      var on = order(on0), kind = on.length ? on[0].kind : '', P, many = on.length > 1, base, chunks, i, cls = [];
      P = { on: on, kind: kind, mode: m.mode === 'c' || !many ? 'c' : m.mode === 'x' ? 'x' : 'j', jobs: [], k: 0, N: 0, name: '' };
      if (!on.length) return P;
      on.forEach(function (x) { (x.cls || []).forEach(function (c) { if (cls.indexOf(c) < 0) cls.push(c); }); });
      P.cls = m.cls || cls;
      if (P.mode === 'x') {
        P.x = lessen(on, m.all, kind);
        P.k = P.x.ch.length;
        P.need = P.x.ch.filter(function (q) { return !(q.x.cls || []).length; });   /* 볼 반이 모두 지워진 세트 = 고른 반으로 */
        P.cls = P.need.length ? m.cls || [] : cls;
        P.jobs = P.x.ch.map(function (q, j) {
          return { title: m.names && m.names[j] || clip(q.x.title, ' (겹침 뺌)'), on: q.x.on, cls: (q.x.cls || []).length ? q.x.cls : P.cls, items: q.items, src: q.x, was: q.x.items.length };
        });
        return P;
      }
      P.g = gather(on, many && m.dup !== 0, kind);
      P.N = P.g.items.length;
      P.low = lim ? Math.ceil(P.N / lim) : 1;
      function parts(k) { return cut(P.N, k).map(function (c) { return P.g.items.slice(c[0], c[0] + c[1]); }); }
      while (P.low < P.N && parts(P.low).some(over)) P.low += 1;
      P.hi = Math.min(P.N, Math.max(2, P.low, Math.floor(P.N / 5)));
      function fit(k) { return Math.max(1, Math.min(P.hi, Math.max(k, 2, P.low))); }
      P.rec = fit(Math.round(P.N / PER));
      P.opts = [];
      OPTS.forEach(function (n) { var k = fit(Math.round(P.N / n)); if (P.opts.indexOf(k) < 0) P.opts.push(k); });
      P.opts.sort(function (a, b) { return a - b; });
      P.k = P.mode === 'j' ? P.low : m.k ? fit(m.k) : P.rec;
      P.name = trim(m.name) || autoName(on);
      base = P.name; chunks = parts(P.k);
      for (i = 0; i < P.k; i += 1) {
        P.jobs.push({ title: m.names && m.names[i] || clip(base, P.k === 1 ? '' : P.mode === 'c' && m.day ? ' ' + (i + 1) + '일차' : ' ' + (i + 1) + '/' + P.k),
          on: P.mode === 'c' ? when(m.first, m.day, i) : m.first, cls: P.cls, items: chunks[i], src: on[0] });
      }
      return P;
    }
    return { gather: gather, lessen: lessen, autoName: autoName, order: order, cut: cut, each: each, when: when, plan: plan, means: means, clip: clip };
  }

  /* ================================================================ 창 */
  var CSS = '#mz{position:fixed;inset:0;z-index:44;color:var(--ink);font-size:15px;line-height:1.45;word-break:keep-all}' +
    '#mz *{box-sizing:border-box;min-width:0}#mz [hidden]{display:none!important}' +
    '#mz .mz-bk{position:absolute;inset:0;background:rgba(40,34,14,.34)}' +
    '#mz .mz-w{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);display:flex;flex-direction:column;width:min(1080px,calc(100% - 40px));height:min(820px,calc(100% - 40px));border-radius:18px;overflow:hidden;background:#FDFBF4;box-shadow:var(--w3-m);outline:0}' +
    '#mz .mz-h{flex:none;display:flex;align-items:center;justify-content:space-between;gap:12px;padding:14px 14px 14px 24px;border-bottom:1px solid var(--w3-ln)}' +
    '#mz h2{margin:0;font-size:20px;line-height:26px;font-weight:600}#mz h3{margin:0;font-size:20px;line-height:28px;font-weight:600;outline:0;overflow-wrap:anywhere}' +
    '#mz .x{width:40px;height:40px;border:0;border-radius:10px;background:transparent;box-shadow:none;color:var(--ink);font-size:22px}#mz .x:hover{background:rgba(157,129,72,.12)}' +
    '#mz .mz-b{flex:1;display:grid;grid-template-columns:336px minmax(0,1fr);min-height:0}' +
    '#mz .mz-l{display:flex;flex-direction:column;min-height:0;border-right:1px solid var(--w3-ln)}' +
    '#mz .mz-q{flex:none;padding:16px 20px 10px}' +
    '#mz input{width:100%;min-height:40px;margin:0;padding:0 12px;border:1px solid var(--w3-fb);border-radius:10px;background:#FFFFFF;color:#1A1A18;font:inherit;font-size:15px;box-shadow:none}' +
    '#mz input::placeholder{color:#6F6B62;opacity:1}' +
    '#mz .mz-ls{flex:1;overflow-y:auto;overscroll-behavior:contain;padding:0 20px 14px}' +
    '#mz .mz-g{margin:14px 0 2px;font-size:13px;font-weight:400;color:var(--ink2);overflow-wrap:anywhere}#mz .mz-g:first-child{margin-top:4px}' +
    '#mz button{font:inherit;touch-action:manipulation}#mz .btn.sm{min-height:34px;font-size:14px}' +
    '#mz .mz-pk{display:flex;align-items:center;gap:12px;width:100%;min-height:58px;padding:7px 0;border:0;border-bottom:1px solid #EFE8D5;background:none;color:var(--ink);text-align:left;cursor:pointer}' +
    '#mz .mz-pk i{flex:none;display:grid;place-items:center;width:22px;height:22px;border-radius:6px;border:1.5px solid #B3A67F;background:#FFFFFF;color:transparent}' +
    '#mz .mz-pk[aria-checked=true] i{border-color:#0C4631;background:#184932;color:#FFFFFF}' +
    '#mz .mz-pk b{display:block;font-weight:600;overflow-wrap:anywhere}#mz .mz-pk span span{display:block;font-size:13px;color:var(--ink2)}' +
    '#mz .mz-pk[aria-disabled=true]{cursor:default}#mz .mz-pk[aria-disabled=true] b{font-weight:400;color:#6F6B62}#mz .mz-pk[aria-disabled=true] i{border-color:#DDD3BA;background:#F3EEDF}' +
    '#mz .mz-pk[aria-disabled=true][aria-checked=true] b{font-weight:600;color:var(--ink)}#mz .mz-pk[aria-disabled=true][aria-checked=true] i{border-color:#7C9486;background:#7C9486}' +
    '#mz .mz-lf{flex:none;display:flex;align-items:center;justify-content:space-between;gap:8px;min-height:56px;padding:8px 12px 8px 20px;border-top:1px solid var(--w3-ln)}#mz .mz-lf b{font-weight:600}' +
    '#mz .mz-more{display:none}' +
    '#mz .mz-r{display:flex;flex-direction:column;min-height:0;background:#FBF7EB}' +
    '#mz .mz-rb{flex:1;overflow-y:auto;overscroll-behavior:contain;padding:18px 24px 20px}' +
    '#mz .mz-sg{display:flex;gap:2px;padding:3px;border-radius:12px;background:#EFE8D5;box-shadow:inset 0 1px 2px rgba(90,70,30,.18),inset 0 0 0 1px #E0D6BA}' +
    '#mz .mz-sg button{flex:1 1 0;min-height:36px;padding:4px 8px;border:0;border-radius:9px;background:transparent;color:var(--ink2);line-height:1.25;cursor:pointer}' +
    '#mz .mz-sg .on,#mz .mz-op .on{background:linear-gradient(180deg,#FFFEFA,#FAF6E9);color:#1A1A18;font-weight:600;box-shadow:0 0 0 .75px #D9CDA9,0 1px 3px rgba(90,70,30,.22)}' +
    '#mz .mz-sg [aria-disabled=true]{color:#8A826E;cursor:default}' +
    '#mz .mz-sm{padding:18px 0 14px}#mz .mz-sm p{margin:3px 0 0;color:var(--ink2)}' +
    '#mz .mz-op{display:flex;gap:3px;padding:3px;margin:0 0 6px;border-radius:14px;background:#EFE8D5;box-shadow:inset 0 1px 2px rgba(90,70,30,.18),inset 0 0 0 1px #E0D6BA}' +
    '#mz .mz-op button{flex:1 1 0;padding:7px 2px 8px;border:0;border-radius:11px;background:transparent;color:var(--ink);line-height:1.3;cursor:pointer;font-variant-numeric:tabular-nums}' +
    '#mz .mz-op em{display:block;height:19px;font-style:normal;font-size:13px;font-weight:600;color:#1A1A18}#mz .mz-op b{display:block;font-size:17px;font-weight:600}#mz .mz-op span{display:block;font-size:13px;font-weight:400;color:var(--ink2)}' +
    '#mz .mz-rw{display:flex;align-items:center;justify-content:space-between;gap:14px;min-height:60px;padding:9px 0;border-top:1px solid #EAE1C9}' +
    '#mz .mz-rw>.lb{flex:none;margin:0;font-size:15px;font-weight:400;color:var(--ink)}#mz .mz-rw>.mz-sg{flex:0 1 270px}#mz .mz-rw>input{flex:0 1 330px;width:auto}#mz .mz-rw>input[type=date]{flex:0 0 170px}' +
    '#mz .mz-st{display:grid;grid-template-columns:40px 92px 40px;align-items:center;text-align:center;line-height:1.25;font-variant-numeric:tabular-nums}#mz .mz-st b{display:block;font-weight:600}#mz .mz-st span span{display:block;font-size:13px;color:var(--ink2)}' +
    '#mz .mz-sq{width:40px;min-height:36px;padding:0;border-radius:10px}#mz .btn[aria-disabled=true]{opacity:.45;cursor:default;filter:none}' +
    '#mz .mz-cv{flex:1;text-align:right;overflow-wrap:anywhere}#mz .mz-cs{padding:0 0 12px}#mz .mz-nd{margin:0 0 10px;font-size:14px;text-align:left;overflow-wrap:anywhere}' +
    '#mz .mz-du{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:3px 20px;margin:0;padding:0 0 12px;list-style:none;font-size:14px}#mz .mz-du b{margin-right:8px;font-weight:600}#mz .mz-du li{overflow-wrap:anywhere}' +
    '#mz .mz-tl{display:grid;grid-template-columns:repeat(auto-fill,minmax(186px,1fr));gap:10px;padding:12px 0 0}#mz .mz-tl:empty{display:none}' +
    '#mz .mz-t{padding:10px 13px 11px;border-radius:12px;background:#FFFFFF;box-shadow:0 0 0 1px #EAE1C9,0 6px 14px -12px rgba(88,72,36,.5);font-size:13px;color:var(--ink2);font-variant-numeric:tabular-nums}' +
    '#mz .mz-t span{display:block;overflow-wrap:anywhere}#mz .mz-t .q{color:var(--ink)}' +
    '#mz .mz-tn{display:block;width:100%;min-height:36px;margin:0 0 2px;padding:4px 0;border:0;background:none;color:var(--ink);font-size:15px;font-weight:600;line-height:1.35;text-align:left;overflow-wrap:anywhere;cursor:text}' +
    '#mz .mz-tn .nw{display:inline;white-space:nowrap}#mz .mz-tn svg{margin-left:6px;vertical-align:-1px;color:#6F6B62}#mz .mz-tn:hover svg{color:#0C4631}#mz .mz-t b.mz-tn{cursor:default}' +
    '#mz .mz-t input{min-height:36px;margin:0 0 4px;padding:0 8px;font-weight:600}' +
    '#mz .mz-ft{flex:none;padding:12px 24px 14px;border-top:1px solid var(--w3-ln);background:#FDFBF4}#mz .mz-ft .btn{min-height:40px;font-size:14px}' +
    '#mz .mz-ft .btn.go{width:100%;min-height:50px;font-size:16px}#mz .btn.go[aria-disabled=true]{opacity:1;background:#CFC6AE;box-shadow:none;color:#4A463C}' +
    '#mz .mz-tt{margin:9px 0 0;font-size:13px;color:var(--ink2);text-align:center}' +
    '#mz .mz-er{margin:0 0 10px;padding:9px 12px;border-radius:10px;background:#FBE9E3;color:#7C2F25;font-size:14px}' +
    '#mz .mz-bt{display:flex;gap:10px;margin-top:10px}#mz .mz-bt .btn{flex:1 1 0}' +
    '#mz .mz-do{margin:14px 0 0;padding:0;list-style:none;border-top:1px solid #EAE1C9}#mz .mz-do li{display:flex;justify-content:space-between;gap:14px;padding:11px 0;border-bottom:1px solid #EAE1C9}' +
    '#mz .mz-do b{font-weight:600;overflow-wrap:anywhere}#mz .mz-do span{flex:none;color:var(--ink2);font-size:14px;font-variant-numeric:tabular-nums}' +
    '#mz :focus-visible{outline:2px solid #0C4631;outline-offset:2px}#mz h3:focus-visible,#mz .mz-w:focus-visible{outline:0}#mz .mz-pk:focus-visible{outline-offset:-1px;border-radius:8px}' +
    '@media (max-width:899px){#mz .mz-w{left:0;top:0;transform:none;width:100%;height:100%;border-radius:0}#mz .mz-h{padding:8px 8px 8px 18px}#mz .x{width:44px;height:44px}' +
    '#mz .mz-b{display:block;overflow-y:auto;overscroll-behavior:contain;-webkit-overflow-scrolling:touch}#mz[data-ph=done] .mz-l{display:none!important}#mz .mz-l{display:block;border-right:0;border-bottom:10px solid #EFE8D5}#mz .mz-ls,#mz .mz-rb{overflow:visible}' +
    '#mz .mz-q{padding:14px 18px 8px}#mz .mz-ls{padding:0 18px 6px}#mz .mz-lf{position:sticky;bottom:0;z-index:1;padding:4px 10px 4px 18px;background:#FDFBF4}#mz .fold .mz-lf{position:static}#mz .mz-rb{padding:16px 18px 20px}' +
    '#mz .mz-r{display:block}#mz .mz-ft{position:sticky;bottom:0;z-index:2;padding:10px 18px calc(12px + env(safe-area-inset-bottom,0px));box-shadow:0 -8px 18px -14px rgba(60,45,15,.5)}' +
    '#mz .mz-more{display:inline-flex}#mz .fold .mz-q,#mz .fold .mz-g,#mz .fold .mz-pk:not([aria-checked=true]){display:none}#mz .fold .mz-ls{padding-top:6px}' +
    '#mz input{min-height:44px;font-size:16px}#mz .mz-sg button,#mz .mz-tn,#mz .mz-t input{min-height:44px}#mz .mz-st{grid-template-columns:44px 88px 44px}#mz .mz-sq{width:44px;min-height:44px}#mz .chip,#mz .btn.sm,#mz .mz-ft .btn{min-height:44px;min-width:44px}' +
    '#mz .mz-tl{grid-template-columns:1fr 1fr}#mz .mz-rw{gap:12px}}' +
    '@media (max-width:480px){#mz .mz-tl{grid-template-columns:1fr}#mz .mz-tt{text-align:left}#mz .mz-op b{font-size:16px}}';

  function ic(d) { return '<svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="' + d + '"/></svg>'; }
  var IC = { ck: ic('M3.2 8.6l3.2 3.2L12.8 5'), up: ic('M3 8h10M8 3v10'), dn: ic('M3 8h10'),
    pen: '<svg width="12" height="12" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10.6 2.8l2.6 2.6L5.6 13H3v-2.6z"/></svg>' };
  var WAIT = 25000;   /* 답이 이만큼 안 오면 끊긴 것으로 보고 목록으로 확인 */

  function create(env) {
    var L = env.L, C = calc(L), S = env.S, esc = env.esc, doc = document, root = null, ph = 'edit', got = {}, tried = [], run = null, back = '', seq = 0, oldOv = '', m;
    /* ph: edit 고르는 중 · run 만드는 중 · stop 멈춤 · done 끝 · busy 되돌리기와 숨기기 */
    function fresh() { return { on: [], mode: '', k: 0, dup: 1, all: 0, day: 1, first: '', name: '', names: {}, cls: null, cOpen: false, q: '', fold: false, edit: -1, msg: '' }; }
    function q1(s) { return root ? root.querySelector(s) : null; }
    function call(fn) { return Promise.race([Promise.resolve().then(fn), new Promise(function (ok) { setTimeout(function () { ok({ ok: false, err: 'network' }); }, WAIT); })]).then(function (r) { return r || { ok: false, err: 'error' }; }, function () { return { ok: false, err: 'network' }; }); }
    function rpc() { return env.DA().rpc; }
    function day0() { return S.set && S.set.today || env.today(); }
    function md(d) { var p = str(d).split('-'); return (+p[1]) + '월 ' + (+p[2]) + '일'; }
    function rowsAll() { return S.set && env.isArr(S.set.items) ? S.set.items.filter(function (x) { return x && FLD[x.kind]; }) : []; }
    function rowOf(id) { return rowsAll().filter(function (x) { return x.id === id; })[0] || null; }
    function busy() { return ph === 'run' || ph === 'busy'; }
    function noun(k) { return k === 'gu' ? '문장' : k === 'gram' ? '문제' : '어휘'; }
    function reset() { m.k = 0; m.name = ''; m.names = {}; m.edit = -1; m.msg = ''; }

    /* ---- 셈할 것: 고른 세트(목록 차례) + 문항 */
    function chosen() {
      var D = env.D();
      return rowsAll().filter(function (x) { return m.on.indexOf(x.id) >= 0; }).map(function (x) {
        return { id: x.id, title: x.title, kind: x.kind, on: str(x.posted_on), cls: (x.class_ids || []).filter(function (c) { return !!D.cname[c]; }), items: got[x.id] && got[x.id].items, at: x.created_at, row: x };
      });
    }
    function load() {   /* 고른 세트의 문항 받기 */
      m.on.forEach(function (id) {
        var x = rowOf(id);
        if (!x || (got[id] && got[id].at === str(x.updated_at) && !got[id].err)) return;
        got[id] = { at: str(x.updated_at) };
        call(function () { return env.full(id).then(function (s) { return { ok: true, items: s.items }; }); }).then(function (r) {
          got[id] = { at: str(x.updated_at), items: r.ok ? r.items : null, err: !r.ok };
          if (root && ph === 'edit') paintR();
        });
      });
    }
    function plan() {
      var on = chosen(), f, t = day0(), o = {}, k;
      if (!on.length || on.some(function (x) { return !x.items; })) return null;
      for (k in m) o[k] = m[k];
      f = on.map(function (x) { return x.on; }).sort()[0];
      o.first = env.isDay(m.first) ? m.first : (f > t ? f : t);   /* 아직 안 연 세트만 골랐으면 그 가운데 이른 날 */
      f = C.plan(on, o, env.lim(on[0].kind));
      f.first = o.first;
      return f;
    }

    /* ---- 왼쪽: 세트 고르기 */
    function paintL() {
      var a = rowsAll(), kind = m.on.length && rowOf(m.on[0]) ? rowOf(m.on[0]).kind : '', gs = [], by = {}, h = '', n = 0, qq = env.trim(m.q).toLowerCase().replace(/\s+/g, ''), lock = ph !== 'edit' && ph !== 'done';
      a.forEach(function (x) {
        var g = env.clsNames((x.class_ids || []).slice().sort()) || (env.who ? env.who(x) : '반 없음');
        if (m.on.indexOf(x.id) >= 0) n += +x.n || 0; else if (env.skip && env.skip(x)) return;
        if (qq && (str(x.title) + g).toLowerCase().replace(/\s+/g, '').indexOf(qq) < 0 && m.on.indexOf(x.id) < 0) return;
        if (!has(by, g)) { by[g] = []; gs.push(g); }
        by[g].push(x);
      });
      gs.forEach(function (g) {
        h += '<p class="mz-g">' + esc(g) + '</p>' + by[g].map(function (x) {
          var y = m.on.indexOf(x.id) >= 0, no = lock || (!!kind && x.kind !== kind), on = str(x.posted_on);
          return '<button type="button" class="mz-pk" role="checkbox" aria-checked="' + y + '" aria-disabled="' + !!no + '" data-z="pk" data-v="' + esc(x.id) + '" data-f="pk' + esc(x.id) + '"><i>' + IC.ck + '</i><span><b>' + esc(x.title) + '</b><span>' +
            esc(env.kind[x.kind] + ' ' + (+x.n || 0) + env.unit(x.kind)) + (no && !lock ? ' · 같은 종류끼리만' : (env.isDay(on) ? ' · ' + md(on) + (on > day0() ? '에 열림' : '') : '') + (x.hidden ? ' · 숨김' : '')) + '</span></span></button>';
        }).join('');
      });
      if (!a.length) h = '<p class="mz-g">세트가 없어요</p>'; else if (!gs.length) h = '<p class="mz-g">찾는 이름이 없어요</p>';
      keep(function () {
        q1('.mz-ls').innerHTML = h;
        q1('.mz-lf').innerHTML = '<b>' + (m.on.length ? m.on.length + '세트 · ' + n + env.unit(kind) : '고른 세트 없음') + '</b><span>' +
          (ph === 'edit' && m.on.length ? '<button type="button" class="btn sm txt mz-more" data-z="fold" data-f="fold">' + (m.fold ? '더 고르기' : '고르기 끝') + '</button><button type="button" class="btn sm txt" data-z="none" data-f="none">모두 빼기</button>' : '') + '</span>';
        q1('.mz-l').className = 'mz-l' + (m.fold && m.on.length ? ' fold' : '');
      });
    }
    /* 다시 그린 뒤 초점을 같은 자리로 */
    function keep(fn) {
      var e = doc.activeElement, f = e && root.contains(e) ? e.getAttribute('data-f') : '', a, i;
      fn();
      if (!f || root.contains(doc.activeElement) && doc.activeElement !== q1('.mz-w')) return;
      a = root.querySelectorAll('[data-f]');
      for (i = 0; i < a.length; i += 1) { if (a[i].getAttribute('data-f') === f) { try { a[i].focus({ preventScroll: true }); } catch (x) { a[i].focus(); } return; } }
      q1('.mz-w').focus();
    }
    function toHead() { var h = q1('.mz-rb h3'), b = q1('.mz-b'), r = q1('.mz-r'); q1('.mz-rb').scrollTop = 0; if (b.scrollHeight > b.clientHeight + 1) b.scrollTop = r.offsetTop - b.offsetTop; if (h) { try { h.focus({ preventScroll: true }); } catch (e) { h.focus(); } } }

    /* ---- 오른쪽 */
    function seg(z, list, cur, lab) {
      return '<div class="mz-sg" role="group" aria-label="' + lab + '">' + list.map(function (o) {
        var y = o[0] === cur;
        return '<button type="button" class="' + (y ? 'on' : '') + '" aria-pressed="' + y + '"' + (o[2] ? ' aria-disabled="true"' : '') + ' data-z="' + z + '" data-v="' + o[0] + '" data-f="' + z + o[0] + '">' + o[1] + '</button>';
      }).join('') + '</div>';
    }
    function big(t, z, off) { return '<button type="button" class="btn fill go" data-z="' + z + '" data-f="go"' + (off ? ' aria-disabled="true"' : '') + '>' + esc(t) + '</button>'; }
    function errBox(t) { return t ? '<p class="mz-er" role="alert">' + esc(t) + '</p>' : ''; }
    function set(body, foot) { keep(function () { q1('.mz-rb').innerHTML = body; q1('.mz-ft').innerHTML = foot; }); }
    function sum(t, s) { return '<div class="mz-sm"><h3 tabindex="-1">' + esc(t) + '</h3>' + (s ? '<p>' + esc(s) + '</p>' : '') + '</div>'; }
    function dups(a) { return '<ul class="mz-du">' + a.slice(0, 8).map(function (d) { return '<li><b>' + esc(d.w) + '</b>' + esc(d.m) + '</li>'; }).join('') + (a.length > 8 ? '<li>외 ' + (a.length - 8) + '개</li>' : '') + '</ul>'; }
    function paintR() {
      if (ph === 'edit') paintEdit(); else if (ph === 'run') paintRun(); else if (ph === 'stop' || (ph === 'busy' && run.stop)) paintStop(); else paintDone();
      root.setAttribute('data-ph', ph);
    }
    function paintEdit() {
      var P, u, nn, h, t = '', s = '', many = m.on.length > 1, err = m.on.some(function (id) { return got[id] && got[id].err; }), tail = '원래 세트와 학생 기록은 그대로 남아요. 새 세트의 외운 표시는 처음부터예요.', bt;
      if (!m.on.length) { set(sum('세트를 골라 주세요', '둘 이상 고르면 합치고, 하나를 고르면 나눠요.'), big('세트 만들기', 'make', true)); return; }
      P = plan();
      if (!P) {
        set(err ? sum('문항을 불러오지 못했어요', '인터넷 연결을 확인해 주세요.') + '<button type="button" class="btn" data-z="reload" data-f="reload">다시 불러오기</button>' : sum('문항을 불러오는 중이에요', ''), big('세트 만들기', 'make', true));
        return;
      }
      u = env.unit(P.kind); nn = noun(P.kind);
      h = errBox(m.msg) + seg('mode', [['j', '합치기', !many], ['c', '나누기'], ['x', '겹침만 빼기', !many]], P.mode, '할 일');
      if (P.mode === 'x') {
        t = P.x.n ? '겹친 ' + nn + ' ' + P.x.n + '개를 빼요' : '겹친 ' + nn + (nn === '문장' ? '이' : '가') + ' 없어요';
        s = '앞 세트에 이미 나온 ' + nn + env.eul(nn) + ' 뒤 세트에서 빼요';
        h += sum(t, s);
        if (P.x.other.length) h += '<div class="mz-rw"><span class="lb">뜻이 다른 어휘</span>' + seg('all', [[0, '남기기'], [1, '빼기']], m.all ? 1 : 0, '뜻이 다른 어휘') + '</div>' + dups(P.x.other);
        if (P.need.length) h += clsRow(P, true, true);
        bt = P.k ? '겹침 뺀 세트 ' + P.k + '개 만들기' : '겹침 뺀 세트 만들기';
      } else {
        t = P.k === 1 ? (P.on.length > 1 ? P.on.length + '세트를 한 세트로, ' : '') + P.N + u : P.k + '세트로, ' + C.each(P.N, P.k, u);
        s = (P.on.length > 1 ? '모두 ' : '') + P.g.all + u + (P.g.gone ? ', 겹친 ' + P.g.gone + '개는 뺐어요' : '');
        if (P.mode === 'j' && P.k > 1) s = (env.lim(P.kind) ? '한 세트는 ' + env.lim(P.kind) + u + '까지라 나눠 담아요 · ' : '한 세트에 담기에 글이 많아 나눠 담아요 · ') + s;
        if (P.mode === 'c' && P.N < 2) s = '하나라 나눌 수 없어요';
        h += sum(t, s);
        if (P.mode === 'c' && P.opts.length > 1) {
          h += '<div class="mz-op" role="group" aria-label="한 세트에">' + P.opts.map(function (k) {
            var y = k === P.k;
            return '<button type="button" class="' + (y ? 'on' : '') + '" aria-pressed="' + y + '" data-z="k" data-v="' + k + '" data-f="k' + k + '"><em>' + (k === P.rec ? '추천' : '') + '</em><b>' + C.each(P.N, k, u) + '</b><span>' + k + '세트</span></button>';
          }).join('') + '</div>';
        }
        if (P.mode === 'c' && P.N > 1) {
          h += '<div class="mz-rw" style="border-top:0"><span class="lb">세트 수</span><div class="mz-st"><button type="button" class="btn mz-sq" data-z="kd" data-v="-1" data-f="kd" aria-label="세트 수 줄이기" aria-disabled="' + (P.k <= Math.max(2, P.low)) + '">' + IC.dn + '</button><span aria-live="polite"><b>' + P.k + '세트</b><span>' + (P.k === P.rec ? '추천' : '추천 ' + P.rec + '세트') +
            '</span></span><button type="button" class="btn mz-sq" data-z="kd" data-v="1" data-f="ku" aria-label="세트 수 늘리기" aria-disabled="' + (P.k >= P.hi) + '">' + IC.up + '</button></div></div>' +
            '<div class="mz-rw"><span class="lb">여는 날</span>' + seg('day', [[0, '한 번에'], [1, '날마다'], [2, '주말 빼고']], m.day, '여는 날') + '</div>';
        }
        h += '<div class="mz-rw"><label class="lb" for="mz-first">' + (P.mode === 'c' && m.day ? '첫날' : P.mode === 'c' ? '날짜' : '여는 날') + '</label><input type="date" id="mz-first" data-f="first" value="' + P.first + '" min="' + day0() + '"></div>';
        if (P.on.length > 1 && (P.g.gone || !m.dup)) h += '<div class="mz-rw"><span class="lb">겹친 ' + nn + '</span>' + seg('dup', [[1, '빼기'], [0, '그대로']], m.dup, '겹친 ' + nn) + '</div>' + (m.dup && P.kind === 'voc' ? dups(P.g.dup) : '');
        h += clsRow(P, m.cOpen, false);
        h += '<div class="mz-rw"><label class="lb" for="mz-nm">이름</label><input type="text" id="mz-nm" data-f="nm" maxlength="60" autocomplete="off" value="' + esc(P.name) + '"></div>';
        bt = P.k === 1 ? '한 세트로 합치기' : '세트 ' + P.k + '개 만들기';
      }
      set(h + '<div class="mz-tl">' + tiles(P) + '</div>', big(bt, 'make', P.mode === 'x' ? !P.k || (P.need.length && !P.cls.length) : !P.cls.length || (P.mode === 'c' && P.k < 2)) + '<p class="mz-tt">' + tail + '</p>');
    }
    /* 볼 반 한 줄 + 반 칩 · need = 반이 지워진 세트의 반을 고름(늘 펼침) */
    function clsRow(P, op, need) {
      return '<div class="mz-rw"><span class="lb">볼 반</span><span class="mz-cv">' + esc(P.cls.length ? env.clsNames(P.cls) : '골라 주세요') + '</span>' +
        (need ? '' : '<button type="button" class="btn sm" data-z="cOpen" data-f="cOpen" aria-expanded="' + op + '">' + (op ? '접기' : '바꾸기') + '</button>') + '</div>' +
        (need ? '<p class="mz-nd">' + esc(P.need.map(function (q) { return q.x.title; }).join(' · ')) + ' 세트의 반이 지워져 새로 골라요</p>' : '') +
        (op ? '<div class="chips mz-cs" role="group" aria-label="볼 반">' + env.D().my.map(function (c) {
          var y = P.cls.indexOf(c.id) >= 0;
          return '<button type="button" class="chip' + (y ? ' on' : '') + '" aria-pressed="' + y + '" data-z="cls" data-v="' + esc(c.id) + '" data-f="c' + esc(c.id) + '">' + esc(c.name) + '</button>';
        }).join('') + '</div>' : '');
    }
    function tiles(P) {
      var u = env.unit(P.kind);
      function pen(t) {   /* 연필이 혼자 다음 줄로 떨어지지 않게 끝 낱말과 한 덩이로 */
        var i = t.lastIndexOf(' ') + 1, w = t.slice(i);
        return w.length > 12 ? esc(t) + IC.pen : esc(t.slice(0, i)) + '<span class="nw">' + esc(w) + IC.pen + '</span>';
      }
      function name(j, t) {
        return m.edit === j ? '<input type="text" data-z="tin" data-v="' + j + '" data-f="t' + j + '" maxlength="60" autocomplete="off" aria-label="세트 이름" value="' + esc(t) + '">'
          : '<button type="button" class="mz-tn" data-z="tn" data-v="' + j + '" data-f="t' + j + '" aria-label="' + esc(t) + ' 이름 고치기">' + pen(t) + '</button>';
      }
      function ends(a) { var f = a[0], z = a[a.length - 1]; return P.kind === 'voc' && a.length ? '<span>' + esc(a.length > 1 ? f.w + ' … ' + z.w : f.w) + '</span>' : ''; }
      if (P.mode === 'x') {
        return P.x.sets.map(function (q) {
          var j = P.x.ch.indexOf(q), n = q.x.items.length;
          return '<div class="mz-t">' + (j < 0 ? '<b class="mz-tn">' + esc(q.x.title) + '</b>' : name(j, P.jobs[j].title)) + '<span class="q">' + (!q.gone.length ? n + u + ' 그대로' : !q.items.length ? '모두 겹쳐서 만들지 않아요' : n + u + ' → ' + q.items.length + u) + '</span>' +
            (q.gone.length && P.kind === 'voc' ? '<span>' + esc(q.gone.slice(0, 6).join(', ') + (q.gone.length > 6 ? ' 외 ' + (q.gone.length - 6) + '개' : '')) + ' 뺌</span>' : '') + '</div>';
        }).join('');
      }
      if (P.k === 1) return '<div class="mz-t"><span class="q">' + P.N + u + ' · ' + md(P.jobs[0].on) + '</span>' + ends(P.jobs[0].items) + '</div>';
      return P.jobs.map(function (j, i) { return '<div class="mz-t">' + name(i, j.title) + '<span class="q">' + j.items.length + u + ' · ' + md(j.on) + '</span>' + ends(j.items) + '</div>'; }).join('');
    }
    function paintTiles() { var P = plan(), e = q1('.mz-tl'); if (P && e) keep(function () { e.innerHTML = tiles(P); }); }
    /* ---- 만들기: 뒤 세트부터 하나씩(목록은 새로 만든 것이 위라 첫 세트가 맨 위) · 보내기 전 목록(known)에 없던 같은 이름 · 개수 · 반의 세트가 있으면 이미 만들어진 것 ·
       답을 못 받으면 목록을 다시 읽어 확인 · 목록도 못 읽으면 멈추고, 다시 누를 때 먼저 확인(sent) · 창을 닫거나 고치러 가도 tried 에 남김 */
    function list() { return call(function () { return L.setListStaff(rpc()); }).then(function (r) { return r.ok && env.isArr(r.items) ? r.items : null; }); }
    function sig(j) { return JSON.stringify([j.kind, j.title, j.on, j.cls, j.items]); }
    function ids(a) { var o = {}; a.forEach(function (x) { if (x && x.id) o[x.id] = 1; }); return o; }
    function same(a, b) { return (a || []).slice().sort().join('\n') === (b || []).slice().sort().join('\n'); }
    function made() { return run.jobs.filter(function (j) { return j.id; }); }
    function found(a, j) {
      var mine = ids(made()), kn = j.known || run.known || {};
      return (a.filter(function (x) { return x && x.kind === j.kind && !kn[x.id] && !mine[x.id] && env.trim(x.title) === j.title && +x.n === j.items.length && same(x.class_ids, j.cls); })[0] || {}).id || '';
    }
    function hold() { run.jobs.forEach(function (j) { if (j.sent && !j.id) tried.push({ s: sig(j), known: j.known }); }); }
    function start() {
      var P = plan(), src;
      if (!P || !P.jobs.length || P.jobs.some(function (j) { return !j.cls.length; })) { m.msg = '볼 반을 골라 주세요'; paintR(); toHead(); return; }
      src = P.mode === 'x' ? P.x.ch.concat(P.x.none).map(function (q) { return q.x.row; }) : P.on.map(function (x) { return x.row; });
      run = { kind: P.kind, sel: m.on.slice(), known: null, rx: null, msg: '', h: {}, hide: src.filter(function (x) { return !x.hidden; }).map(function (x) { return x.id; }),
        jobs: P.jobs.map(function (j) { return { kind: P.kind, title: j.title, on: j.on, cls: j.cls, items: j.items, src: j.src.row, id: '', sent: false, known: null, todo: null }; }) };
      run.jobs.forEach(function (j) { var s = sig(j); tried.forEach(function (t) { if (t.s === s && !j.sent) { j.sent = true; j.known = t.known; } }); });
      go();
    }
    function rxMap() {   /* 말하기 종류: 받아 둔 것 → 없으면 한 번 읽음 · 모르면 null */
      if (S.rx && S.rx.sets) return Promise.resolve(S.rx.sets);
      if (S.rxOld || !L.rxList) return Promise.resolve({});
      return call(function () { return L.rxList(rpc()); }).then(function (r) { return r.ok ? r.sets : r.err === 'old' ? {} : null; });
    }
    function go() {
      var my;
      if (busy()) return;
      ph = 'run'; my = seq += 1; run.msg = ''; run.uns = false;
      paintL(); paintR(); toHead();
      function off() { if (my !== seq || !root) return true; if (!S.me) { close(true); return true; } return false; }
      function stop(t, uns) { if (off()) return; ph = 'stop'; run.msg = t; run.uns = !!uns; paintL(); paintR(); toHead(); if (made().length) env.reload(); }
      function none(j) { return '«' + j.title + '» 세트가 만들어졌는지 확인하지 못했어요. 인터넷 연결을 확인하고 다시 누르면 먼저 확인하고 이어서 만들어요.'; }
      function ok(j, id) { var s = sig(j); j.id = id; j.sent = false; tried = tried.filter(function (t) { return t.s !== s; }); return extra(j).then(next); }
      function next() {
        var left1, j;
        if (off()) return null;
        left1 = run.jobs.filter(function (x) { return !x.id; }); j = left1[left1.length - 1];
        paintR();
        if (!j) return done();
        if (!j.sent) j.known = null;
        j.sent = true; if (!j.known) { j.known = ids(made()); Object.keys(run.known).forEach(function (k) { j.known[k] = 1; }); }
        return call(function () { return L.setPut(rpc(), { id: null, kind: j.kind, title: j.title, cls: j.cls, on: j.on, items: j.items }); }).then(function (r) {
          if (off()) return null;
          if (r.ok && r.id) return ok(j, str(r.id));
          if (r.err !== 'network' && r.err !== 'error' && !r.ok) {
            j.sent = false;
            return stop(r.err === 'items' ? '«' + j.title + '»의 ' + ((+r.at || 0) + 1) + '번째 ' + noun(j.kind) + ' 내용을 확인해 주세요' : env.err(r));
          }
          return list().then(function (a) {
            var f;
            if (off()) return null;
            if (!a) return stop(none(j), true);
            f = found(a, j);
            return f ? ok(j, f) : stop('인터넷 연결이 끊겼어요. 다시 누르면 이어서 만들어요.');
          });
        });
      }
      function done() {
        ph = 'done'; m.on = []; S.lpPick = {}; S.setSel = run.jobs[0].id; S.setSt = null; S.setStErr = '';
        paintL(); paintR(); toHead();
        return Promise.resolve(env.reload()).then(function () { if (root) paintL(); });
      }
      return rxMap().then(function (x) { run.rx = x; return list(); }).then(function (a) {
        var q;
        if (off()) return null;
        if (!a) return stop(run.jobs.some(function (j) { return j.sent && !j.id; }) ? none(run.jobs.filter(function (j) { return j.sent && !j.id; })[0]) : '세트 목록을 읽지 못했어요. 인터넷 연결을 확인하고 다시 눌러 주세요.', true);
        if (!run.known) run.known = ids(a);
        q = run.jobs.filter(function (j) { return j.sent && !j.id; })[0];
        a = q ? found(a, q) : '';
        return a ? ok(q, a) : next();
      });
    }
    /* 만든 뒤 같게 맞출 것(첫 세트 · 겹침만 빼기는 제 세트의 것): 시험 문항 수 · 통과 기준과 답 시간 · 말하기 · 안 된 것은 todo 에 남아 «다시 하기» */
    function extra(j) {
      var r = j.src, n = j.items.length, x = run.rx && run.rx[r.id], p = Promise.resolve(), bad = [];
      if (!j.todo) {
        j.todo = [];
        if (r.test_n != null && +r.test_n > 0 && +r.test_n < n) j.todo.push({ t: '시험 문항 수', f: function () { return L.setTestN(rpc(), j.id, +r.test_n); } });
        if (j.kind !== 'gu' && L.setPass && (r.pass_pc != null || r.ans_t != null)) j.todo.push({ t: '통과 기준과 답 시간', f: function () { return L.setPass(rpc(), j.id, r.pass_pc == null ? null : r.pass_pc, r.ans_t == null ? null : r.ans_t); } });
        if (j.kind !== 'gram' && run.rx === null) j.todo.push({ t: '말하기 녹음', f: function () { return rxMap().then(function (o) { run.rx = o; if (!o) return { ok: false }; x = o[r.id]; return x && x.kinds && x.kinds.length ? rxGo() : { ok: true }; }); } });
        else if (j.kind !== 'gram' && x && x.kinds && x.kinds.length) j.todo.push({ t: '말하기 녹음', f: rxGo });
        else if (j.kind === 'gu' && +r.rec_n > 0 && +r.rec_n < n && L.setRecN) j.todo.push({ t: '녹음할 문장 수', f: function () { return L.setRecN(rpc(), j.id, +r.rec_n); } });
      }
      function rxGo() {
        var c = x.rn != null && +x.rn > 0 && +x.rn < n ? +x.rn : 0;
        return env.rxPut ? env.rxPut([j.id], x.kinds, c).then(function (t) { return { ok: !t }; }) : L.rxSet(rpc(), [j.id], x.kinds, c);
      }
      j.todo.forEach(function (o) { p = p.then(function () { return call(o.f); }).then(function (q) { if (!q.ok) bad.push(o); }); });
      return p.then(function () { j.todo = bad; });
    }
    function again() {
      var p = Promise.resolve(), my;
      ph = 'busy'; my = seq += 1; run.msg = ''; paintR();
      run.jobs.forEach(function (j) { if (j.id && j.todo && j.todo.length) p = p.then(function () { return extra(j); }); });
      p.then(function () { if (my !== seq || !root) return; ph = 'done'; paintR(); env.reload(); });
    }
    /* 원래 세트 숨기기 · 다시 보이기(기록은 그대로) */
    function hideAll(on) {
      var p = Promise.resolve(), bad = 0, my, from = ph;
      ph = 'busy'; my = seq += 1; run.msg = ''; paintR();
      run.hide.forEach(function (id) {
        if (on ? run.h[id] === 2 : !run.h[id]) return;
        p = p.then(function () { if (on) run.h[id] = 1; return call(function () { return L.setHide(rpc(), id, on); }); }).then(function (r) { if (r.ok || r.err === 'none') run.h[id] = on ? 2 : 0; else bad += 1; });
      });
      return p.then(function () {
        if (my !== seq || !root) return false;
        ph = from; if (bad) run.msg = '원래 세트 ' + bad + '개를 ' + (on ? '숨기지' : '다시 보이게 하지') + ' 못했어요. 다시 눌러 주세요';
        paintR();
        if (from === 'done') Promise.resolve(env.reload()).then(function () { if (root) paintL(); });
        return !bad;
      });
    }
    /* 되돌리기: 방금 만든 것만 지움 · 그 사이 외우기 시작한 학생이 있으면 지우지 않음 */
    function undo() {
      var from = ph, my;
      ph = 'busy'; run.stop = from === 'stop'; my = seq += 1; run.msg = ''; paintR();
      function no(t) { if (my !== seq || !root) return; ph = from; run.msg = t; paintR(); }
      list().then(function (a) {
        var on, p = Promise.resolve(), bad = 0;
        if (!a) return no('세트 목록을 읽지 못했어요. 인터넷 연결을 확인하고 다시 눌러 주세요');
        run.jobs.forEach(function (j) { if (j.sent && !j.id) j.id = found(a, j); });
        on = ids(made());
        if (a.some(function (x) { return on[x.id] && x.cnt && +x.cnt.did > 0; })) return no('벌써 외우기 시작한 학생이 있어 지우지 않았어요. 세트 목록에서 하나씩 지울 수 있어요');
        run.hide.forEach(function (id) { if (run.h[id]) p = p.then(function () { return call(function () { return L.setHide(rpc(), id, false); }); }).then(function (r) { if (r.ok || r.err === 'none') run.h[id] = 0; else bad += 1; }); });
        made().forEach(function (j) {
          p = p.then(function () { return call(function () { return L.setDel(rpc(), j.id); }); }).then(function (r) {
            if (r.ok || r.err === 'none') { j.id = ''; j.todo = null; j.sent = false; j.gone = true; return null; }
            return list().then(function (b) { if (b && !b.some(function (x) { return x.id === j.id; })) { j.id = ''; j.todo = null; j.gone = true; } else bad += 1; });
          });
        });
        return p.then(function () {
          if (my !== seq || !root) return null;
          if (bad) { run.jobs = run.jobs.filter(function (j) { return !j.gone; }); no('다 되돌리지 못했어요. 인터넷 연결을 확인하고 다시 눌러 주세요'); env.reload(); return null; }
          hold(); m.on = run.sel; run = null; ph = 'edit';
          env.toast('되돌렸어요');
          return Promise.resolve(env.reload()).then(function () { if (!root) return; m.on = m.on.filter(rowOf); load(); paintL(); paintR(); toHead(); });
        });
      });
    }
    function act(z) {
      if (z === 'make' && ph === 'edit') start();
      else if (z === 'retry' && ph === 'stop') go();
      else if (z === 'edit' && ph === 'stop') { hold(); run = null; ph = 'edit'; load(); paintL(); paintR(); toHead(); }
      else if (z === 'undo' && run) undo();
      else if (z === 'hide' && run) hideAll(true);
      else if (z === 'show' && run) hideAll(false);
      else if (z === 'again' && run) again();
    }
    function jobs() {
      var u = env.unit(run.kind);
      return '<ul class="mz-do">' + run.jobs.map(function (j) { return '<li><b>' + esc(j.title) + '</b><span>' + (ph === 'done' || ph === 'busy' ? j.items.length + u + ' · ' + md(j.on) : j.id ? '만들었어요' : '남음') + '</span></li>'; }).join('') + '</ul>';
    }
    function paintRun() { var n = made().length, a = run.jobs.length; set(sum('만드는 중이에요', '창을 닫지 말고 기다려 주세요.') + jobs(), big('만드는 중 · ' + n + ' / ' + a + '세트', 'wait', true)); }
    function paintStop() {
      var n = made().length, a = run.jobs.length, off = ph === 'busy';
      set(errBox(run.msg) + sum(n ? a + '세트 가운데 ' + n + '세트를 만들었어요' : '아직 만들지 못했어요', '원래 세트는 그대로예요.') + jobs(),
        big(n ? '남은 ' + (a - n) + '세트 만들기' : '다시 만들기', 'retry', off) + '<div class="mz-bt"><button type="button" class="btn" data-z="' + (n ? 'undo' : 'edit') + '" data-f="b1"' + (off ? ' aria-disabled="true"' : '') + '>' + (n ? '만든 것 되돌리기' : '고치기') + '</button></div>');
    }
    function paintDone() {
      var js = run.jobs, t = day0(), f = js.map(function (j) { return j.on; }).sort()[0], w = [], hid = run.hide.filter(function (id) { return run.h[id] === 2; }).length, off = ph === 'busy' ? ' aria-disabled="true"' : '', cls = [];
      js.forEach(function (j) { (j.todo || []).forEach(function (o) { if (w.indexOf(o.t) < 0) w.push(o.t); }); j.cls.forEach(function (c) { if (cls.indexOf(c) < 0) cls.push(c); }); });
      set(errBox(run.msg) + sum('만들었어요 · 세트 ' + js.length + '개', env.clsNames(cls) + (f > t ? ' · ' + md(f) + '부터 열려요' : ' · 학생 화면에 바로 떠요')) +
        (w.length ? '<p class="mz-er" role="alert">' + esc(w.join(' · ')) + env.eul(w[w.length - 1]) + ' 같게 맞추지 못했어요 <button type="button" class="btn sm" data-z="again" data-f="again"' + off + '>다시 하기</button></p>' : '') + jobs(),
        big('닫기', 'x', ph === 'busy') + '<div class="mz-bt"><button type="button" class="btn" data-z="undo" data-f="b1"' + off + '>되돌리기</button>' +
        (run.hide.length ? '<button type="button" class="btn" data-z="' + (hid === run.hide.length ? 'show' : 'hide') + '" data-f="b2"' + off + '>' + (hid === run.hide.length ? '원래 세트 다시 보이기' : '원래 세트 숨기기') + '</button>' : '') + '</div>' +
        '<p class="mz-tt">' + (hid && hid === run.hide.length ? '원래 세트 ' + hid + '개를 숨겼어요. 학생 기록은 남아 있어요.' : '되돌리기는 방금 만든 세트만 지워요.') + '</p>');
    }

    /* ---- 누름과 자판 */
    function click(ev) {
      var b = ev.target.closest ? ev.target.closest('[data-z]') : null, z, v, i, P;
      if (!b || !root.contains(b)) return;
      z = b.getAttribute('data-z'); v = b.getAttribute('data-v');
      if (z === 'tin') return;
      i = q1('.mz-tl input'); if (i && m.edit >= 0) { tinSave(i); setTimeout(function () { if (root && ph === 'edit' && root.contains(i)) paintTiles(); }, 0); }   /* 이름을 적다가 바로 다른 것을 눌러도 적은 이름이 남음 */
      if (z === 'x') { close(); return; }
      if (b.getAttribute('aria-disabled') === 'true' || busy()) return;
      if (z === 'pk') {
        if (ph === 'done') { ph = 'edit'; run = null; m.on = []; reset(); }
        i = m.on.indexOf(v);
        if (i >= 0) m.on.splice(i, 1); else m.on.push(v);
        m.mode = ''; m.cls = null; m.first = ''; reset(); if (!m.on.length) m.fold = false;
        load(); paintL(); paintR();
      } else if (z === 'none') { m.on = []; m.mode = ''; m.cls = null; m.first = ''; m.fold = false; reset(); paintL(); paintR(); q1('.mz-w').focus(); }
      else if (z === 'fold') { m.fold = !m.fold; paintL(); if (m.fold) toHead(); }
      else if (z === 'reload') { m.on.forEach(function (id) { if (got[id] && got[id].err) delete got[id]; }); load(); paintR(); }
      else if (z === 'mode') { m.mode = v; reset(); paintR(); }
      else if (z === 'k') { m.k = +v; m.names = {}; m.edit = -1; paintR(); }
      else if (z === 'kd') { P = plan(); m.k = P.k + +v; m.names = {}; m.edit = -1; paintR(); }
      else if (z === 'day') { m.day = +v; m.edit = -1; paintR(); }
      else if (z === 'dup') { m.dup = +v; m.k = 0; m.names = {}; m.edit = -1; paintR(); }
      else if (z === 'all') { m.all = +v; m.names = {}; m.edit = -1; paintR(); }
      else if (z === 'cOpen') { m.cOpen = !m.cOpen; paintR(); }
      else if (z === 'cls') { P = plan(); m.cls = P.cls.slice(); i = m.cls.indexOf(v); if (i >= 0) m.cls.splice(i, 1); else if (m.cls.length < 30) m.cls.push(v); paintR(); }
      else if (z === 'tn') { m.edit = +v; paintTiles(); b = q1('.mz-tl input'); if (b) { b.focus(); b.select(); } }
      else act(z);
    }
    function input(ev) {
      var t = ev.target;
      if (t.id === 'mz-q') { m.q = t.value; paintL(); }
      else if (t.id === 'mz-nm') { m.name = t.value; m.edit = -1; paintTiles(); }
    }
    function change(ev) {
      var t = ev.target;
      if (t.id === 'mz-first') { m.first = env.isDay(t.value) && t.value >= day0() ? t.value : ''; paintR(); }
      else if (t.id === 'mz-nm' && !env.trim(t.value)) { m.name = ''; paintR(); }
    }
    function tinDone(t, no) {
      if (m.edit !== +t.getAttribute('data-v')) return;
      if (no) m.edit = -1; else tinSave(t);
      paintTiles();
    }
    function tinSave(t) { var j = +t.getAttribute('data-v'), v = env.trim(t.value); m.edit = -1; if (v) m.names[j] = C.clip(v, ''); else delete m.names[j]; }
    function out(ev) { var t = ev.target; if (t && t.getAttribute && t.getAttribute('data-z') === 'tin') setTimeout(function () { if (root && root.contains(t)) tinDone(t); }, 0); }
    function key(ev) {
      var a, i, t = ev.target;
      if (!root) return;
      if (t && t.getAttribute && t.getAttribute('data-z') === 'tin' && (ev.key === 'Enter' || ev.key === 'Escape' || ev.key === 'Esc') && !ev.isComposing) {
        ev.preventDefault(); ev.stopPropagation(); tinDone(t, ev.key !== 'Enter');
        a = root.querySelector('[data-f="t' + t.getAttribute('data-v') + '"]'); if (a) a.focus();
        return;
      }
      if (ev.key === 'Escape' || ev.key === 'Esc') { ev.preventDefault(); ev.stopPropagation(); if (!ev.isComposing) close(); return; }
      if (ev.key !== 'Tab') return;
      ev.stopPropagation();
      a = Array.prototype.filter.call(root.querySelectorAll('button,input'), function (e) { return e.offsetParent !== null && !e.disabled; });
      i = a.indexOf(doc.activeElement);
      if (!a.length) return;
      if (ev.shiftKey ? i <= 0 : i === a.length - 1 || (i < 0 && !root.contains(doc.activeElement))) { ev.preventDefault(); a[ev.shiftKey ? a.length - 1 : 0].focus(); }
    }

    /* 열려 있는 동안 끌어다 놓은 것은 여기서 삼킴(뒤 화면의 올리기 창도, 브라우저가 파일을 여는 것도 막음 · 글자를 칸에 놓는 것은 그대로) */
    var DRAG = ['dragenter', 'dragover', 'dragleave', 'drop'];
    function eat(ev) {
      var t = ev.target, d = ev.dataTransfer, file = !d || Array.prototype.indexOf.call(d.types || [], 'Files') >= 0;
      ev.stopPropagation();
      if (!file && t && t.tagName === 'INPUT') return;
      ev.preventDefault();
      if (d && ev.type === 'dragover') d.dropEffect = 'none';
    }

    function open(o) {
      var kind = '';
      if (root) return;
      if (!doc.getElementById('mz-css')) { root = doc.createElement('style'); root.id = 'mz-css'; root.textContent = CSS; doc.head.appendChild(root); }
      m = fresh(); ph = 'edit'; run = null; back = str(o && o.back);
      (o && o.ids || []).forEach(function (id) { var x = rowOf(id); if (!x || !FLD[x.kind] || (kind && x.kind !== kind)) return; kind = x.kind; m.on.push(id); });
      m.fold = !!m.on.length;
      root = doc.createElement('div');
      root.id = 'mz'; root.className = 'k2';
      root.innerHTML = '<div class="mz-bk" data-z="x"></div><div class="mz-w" role="dialog" aria-modal="true" aria-labelledby="mz-tt" tabindex="-1"><div class="mz-h"><h2 id="mz-tt">합치기 · 나누기</h2><button type="button" class="x" data-z="x" data-f="x" aria-label="닫기">×</button></div>' +
        '<div class="mz-b"><section class="mz-l" aria-label="세트 고르기"><div class="mz-q"><input type="search" id="mz-q" placeholder="이름으로 찾기" aria-label="이름으로 찾기" autocomplete="off"></div><div class="mz-ls"></div><div class="mz-lf"></div></section>' +
        '<section class="mz-r" aria-label="만들 것"><div class="mz-rb"></div><div class="mz-ft"></div></section></div></div>';
      doc.body.appendChild(root);
      root.addEventListener('click', click); root.addEventListener('input', input); root.addEventListener('change', change); root.addEventListener('focusout', out);
      doc.addEventListener('keydown', key, true); DRAG.forEach(function (n) { doc.addEventListener(n, eat, true); });
      oldOv = doc.documentElement.style.overflow; doc.documentElement.style.overflow = 'hidden';
      if (env.app) env.app.inert = true;
      load(); paintL(); paintR();
      q1('.mz-w').focus();
    }
    function close(force) {
      var e;
      if (!root) return true;
      if (busy() && force !== true) { env.toast(ph === 'run' ? '세트를 만드는 중이에요. 끝날 때까지 기다려 주세요' : '바꾸는 중이에요. 끝날 때까지 기다려 주세요'); return false; }
      if (run && ph === 'stop') hold();
      seq += 1;
      doc.removeEventListener('keydown', key, true); DRAG.forEach(function (n) { doc.removeEventListener(n, eat, true); });
      root.parentNode.removeChild(root); root = null; run = null; ph = 'edit';
      doc.documentElement.style.overflow = oldOv;
      if (env.app) { env.app.inert = false; e = back ? env.app.querySelector('[data-act="' + back + '"]') : null; if (e) { try { e.focus(); } catch (x) { /* 없음 */ } } }
      return true;
    }
    return { open: open, isOpen: function () { return !!root; }, close: close };
  }

  W.LecSetsT = { calc: calc, create: create };
})(window);
