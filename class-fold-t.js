/* 히즈클래스 관리 — FD1(12-29) 세트를 반별로 보기 · 보관함 폴더에 볼 사람 정하기(원장님 화면 · 세트 탭을 처음 열 때만 읽음)
   LecFoldT.create(o) → 화면 조각과 부름 · 새 판(표) = 반 하나의 세트 × 학생 · 15초마다 이 반 것만 다시 읽어 바뀐 칸만 바꿔 넣음 ·
   볼 사람 = 누른 즉시 칩이 바뀌고, 서버에는 차례대로 하나씩(잇달아 눌러도 마지막 상태가 남음 · 안 되면 되돌리고 까닭을 알림) */
(function () {
  'use strict';
  var W = window;

  function create(o) {
    var S = o.S, L = o.L, esc = o.esc, str = o.str, isArr = o.isArr, has = o.has;
    var MS = 15000;
    /* B = 지금 반의 결과 {c 반, at, m {세트 id: {학생: 칸}}} · K = 표에 그려 둔 칸 {줄: {학생: 글}} · SG = 표의 짜임(줄 · 학생이 바뀌면 통째로 다시 그림) */
    var B = null, K = {}, SG = '', gen = 0, busy = false, err = false, at0 = 0, listAt = 0, tm = 0;
    var pos = null, hid = false, noc = false, op = {}, ord = null, pk = null, nw = false, hot = {};
    var Q = {}, sending = false, held = 0;

    function $(id) { return document.getElementById(id); }
    function D() { return o.D(); }
    function rpc() { return o.DA().rpc; }
    function ko(a, b) { return str(a).localeCompare(str(b), 'ko', { numeric: true }); }
    function items() { return S.set && isArr(S.set.items) ? S.set.items : []; }
    function lis() { var LT = o.LT(); return LT ? LT.setMix([]).map(function (x) { return x.__lis; }) : []; }
    function stu(c) { return o.stu([c]); }
    function bf(v) { return ' data-bf="' + esc(v) + '"'; }

    /* ======== 반 ======== */
    /* 내 반 = 히즈북스에서 담당이 나인 반 · 하나도 없으면 모두 내 반으로 봄 */
    function mineIds() {
      var a = [];
      (D().classes || []).forEach(function (c) { if (c && c.id != null && o.trim(c.owner) === S.me.name) a.push(String(c.id)); });
      return a.length ? a : D().myIds;
    }
    function byMine(ids) {
      var m = mineIds();
      return ids.filter(function (c) { return m.indexOf(c) >= 0; }).concat(ids.filter(function (c) { return m.indexOf(c) < 0; }));
    }
    /* 이 반이 보는 세트인가: 볼 반에 들었거나, 고른 학생 가운데 이 반 학생이 있음 */
    function sees(it, c, rs) {
      if ((it.class_ids || []).indexOf(c) >= 0) return true;
      if (!isArr(it.sids) || !it.sids.length) return false;
      rs = rs || stu(c).map(function (r) { return r.skey; });
      return it.sids.some(function (x) { return rs.indexOf(str(x)) >= 0; });
    }
    function openMap() {
      var m = {}, r = {}, d = D();
      items().forEach(function (it) {
        if (!it || it.hidden) return;
        (it.class_ids || []).forEach(function (c) { m[c] = 1; });
        (it.sids || []).forEach(function (x) { r[x] = 1; });
      });
      lis().forEach(function (x) { if (!x.hidden) (x.class_ids || []).forEach(function (c) { m[c] = 1; }); });
      d.rosterAll.forEach(function (s) { if (r[s.skey]) s.cls.forEach(function (c) { m[c] = 1; }); });
      return m;
    }
    /* 지금 보는 반: 고른 반 → 없으면 세트가 있는 첫 반 → 첫 반 */
    function cur() {
      var a, m;
      if (S.sxC && has(D().cname, S.sxC)) return S.sxC;
      a = byMine(D().myIds); m = openMap();
      return a.filter(function (c) { return m[c]; })[0] || a[0] || '';
    }
    function clsLeft() {
      var a = byMine(D().myIds), m = openMap(), c = cur(), y = a.filter(function (x) { return m[x]; }), n = a.filter(function (x) { return !m[x]; }), op1 = noc || n.indexOf(c) >= 0 || !y.length;
      function row(x) {
        var on = x === c;
        return '<button type="button" class="sx-it fd-c' + (on ? ' on' : '') + '" data-act="fdCls" data-c="' + esc(x) + '"' + bf('c:' + x) + ' aria-pressed="' + (on ? 'true' : 'false') + '"><span class="t">' + esc(D().cname[x]) + '</span><span class="n">' + stu(x).length + '명</span></button>';
      }
      return '<div class="fd-cl" role="group" aria-label="반">' + y.map(row).join('') +
        (n.length ? (y.length ? '<button type="button" class="fd-x" data-act="fdNoc"' + bf('noc') + ' aria-expanded="' + (op1 ? 'true' : 'false') + '">세트 없는 반 ' + n.length + '</button>' : '') + (op1 ? n.map(row).join('') : '') : '') +
        (a.length ? '' : '<p class="empty">반이 없어요. 히즈북스에서 반을 먼저 만들어 주세요.</p>') +
        '</div><button type="button" class="fd-x fd-all" data-act="fdAll"' + bf('all*') + '>모든 세트</button>';
    }

    /* ======== 표 ======== */
    /* 이름에서 폴더 이름과 겹치는 앞부분은 뺌(폴더 줄 아래라 거듭 적지 않음 · 온 이름은 화면 읽기와 풍선 글에) */
    function shortT(t, f) {
      var r;
      t = str(t); f = str(f);
      if (!f || t.length <= f.length || t.indexOf(f) !== 0 || !/^[\s·:_\-]/.test(t.slice(f.length))) return t;
      r = t.slice(f.length).replace(/^[\s·:_\-]+/, '');
      return r || t;
    }
    function kd(it) { return it.__l ? 'lis' : it.kind; }
    function cellOf(it, sid) { var m = B && B.c === cur() ? B.m[it.id] : null; return m && has(m, sid) ? m[sid] : null; }
    /* 묶음 [{k 갈래, n 이름, a [줄]}] · 줄 = {k 열쇠, x [세트(같은 보관함 세트면 둘 이상)], it 이름을 누르면 열 세트, t 이름} */
    function rows() {
      var c = cur(), rs = stu(c).map(function (r) { return r.skey; }), g = {}, gs = [], no = [], li = [], hd = [], by = {};
      function add(a, it, key, t) {
        var r = key ? by[key] : null;
        if (r) { r.x.push(it); return r; }
        r = { k: key || it.id, x: [it], it: it, t: t };
        if (key) by[key] = r;
        a.push(r);
        return r;
      }
      items().forEach(function (it, i) {
        var f, at;
        if (!it || !sees(it, c, rs)) return;
        if (it.hidden) { add(hd, it, '', it.title); return; }
        f = str(it.fd); at = str(it.posted_on) + ' ' + str(it.created_at);
        if (!f) { add(no, it, it.box ? 'b:' + it.box : '', it.title); return; }
        if (!has(g, '#' + f)) { g['#' + f] = { k: 'f', n: f, a: [], at: at, i: i }; gs.push(g['#' + f]); }
        if (at > g['#' + f].at) g['#' + f].at = at;
        add(g['#' + f].a, it, it.box ? 'b:' + it.box : '', shortT(it.title, f));
      });
      lis().forEach(function (x) {
        if ((x.class_ids || []).indexOf(c) < 0) return;
        var it = { __l: x, id: 'lis:' + x.id, title: x.title, n: x.n, class_ids: x.class_ids, posted_on: x.posted_on };
        add(x.hidden ? hd : li, it, '', x.title);
      });
      gs.sort(function (a, b) { return a.at < b.at ? 1 : (a.at > b.at ? -1 : a.i - b.i); });
      gs.forEach(function (x) { x.a.sort(function (a, b) { return (+a.it.fi || 0) - (+b.it.fi || 0); }); });
      if (no.length) gs.push({ k: 'n', n: '폴더 없이 올린 세트', a: no });
      if (li.length) gs.push({ k: 'l', n: '듣기', a: li });
      if (hd.length) gs.push({ k: 'h', n: '숨긴 세트 ' + hd.length, a: hd });
      gs.forEach(function (x) {
        x.a.forEach(function (r) { if (r.x.length > 1) r.x.slice().sort(function (a, b) { return (a.fold ? 1 : 0) - (b.fold ? 1 : 0); }).forEach(function (y, j) { if (!j) r.it = y; }); });   /* 대표 = 손으로 올린 것 먼저(기록이 모이는 쪽) */
      });
      return gs;
    }
    /* 같은 세트가 두 줄이면 더 좋은 결과: 통과 → 점수 → 보는 중 → 기록만 */
    function rank(k, d) {
      if (!d) return -1;
      if (k === 'gu') return (+d.d || 0) * 1000 + (+d.k || 0);
      if (k === 'lis') return d.g ? 1000 + (+d.ok || 0) : +d.p || 0;
      return d.t === 'pass' ? 2000 + (+d.b || 0) : (d.t === 'fail' ? 1000 + (+d.b || 0) : (d.t === 'open' ? 500 : 0));
    }
    /* 이 학생의 칸 {id 누르면 열 세트(기록이 다른 쌍둥이 세트에 있으면 그것 = d.x), d 기록 | null, o 보이는 세트인가} */
    function pick(r, s) {
      var best = null;
      r.x.forEach(function (it) {
        var d = cellOf(it, s.skey), on = !!d || (it.class_ids || []).indexOf(cur()) >= 0 || (it.sids || []).indexOf(s.skey) >= 0;
        if (on && (!best || rank(kd(it), d) > rank(kd(it), best.d))) best = { id: d && d.x ? str(d.x) : it.id, d: d, k: kd(it), it: it };
      });
      return best;
    }
    var CK = '<i aria-hidden="true">✓</i>';
    /* 칸 하나 {h 그림, c 모양, t 말} */
    function cell(p) {
      var d, n, x, a, y;
      if (!p) return { h: '<span class="sr">안 연 세트</span>', c: 'q0', t: '' };
      if (!B || B.c !== cur()) return { h: '', c: 'q1', t: '' };
      d = p.d;
      function no(t) { return { h: '<span aria-hidden="true">–</span><span class="sr">' + (t || '안 함') + '</span>', c: 'qn', t: t || '안 함' }; }
      function ok(v, m, t, c) { return { h: '<span aria-hidden="true">' + esc(v) + '</span>' + m + '<span class="sr">' + esc(t) + '</span>', c: c || '', t: t }; }
      if (!d) return no();
      if (p.k === 'gu') {
        n = +d.m || 0; x = +d.d || 0;
        if (!x) return no('안 냄');
        a = n > 0 && x - (+d.a || 0) >= n;   /* 모두 냄 = 완료(원장님 12-30: 듣지 않아도 · 학생 앱의 setDone 과 같은 셈) · 점 = 안 들은 녹음이 있음 */
        y = +d.y ? '<u aria-hidden="true"></u>' : '';
        return ok(x + '/' + n, a ? CK.replace('</i>', y + '</i>') : y, n + '개 가운데 ' + x + '개 냄' + (n > 0 && (+d.k || 0) >= n ? ' · 모두 좋아요' : (+d.y ? ' · 안 들은 녹음 ' + (+d.y) : '') + (+d.a ? ' · 다시 ' + (+d.a) : '')));
      }
      if (p.k === 'lis') {
        n = +d.m || +p.it.n || 0;
        if (d.g) return ok((+d.ok || 0) + '/' + n, '', n + '문항 가운데 ' + (+d.ok || 0) + '문항 맞힘');
        return { h: '듣는 중', c: 'qi', t: '듣는 중' + (+d.p ? ' · ' + (+d.p) + '번까지 고름' : '') };
      }
      a = +d.n ? ' · 시험 ' + (+d.n) + '번' : '';
      if (d.t === 'open') return { h: '보는 중', c: 'qi', t: '시험 보는 중' + (d.b != null && +d.n ? ' · 가장 높은 점수 ' + (+d.b) + '점' : '') };
      if (d.t === 'pass') return ok(String(+d.b || 0), CK, (+d.b || 0) + '점 통과' + a);
      if (d.t === 'fail') return ok(String(+d.b || 0), '', (+d.b || 0) + '점 · 아직' + a);
      x = no(+d.s ? '시험 전 · ' + (+d.s) + '개 외우는 중' : '시험 전');
      return x;
    }
    function td(r, s, hit) {
      var p = pick(r, s), y = cell(p);
      return { k: y.c + '|' + y.t, i: p ? p.id : '', t: y.t, h: y.h, c: 'fc' + (y.c ? ' ' + y.c : '') + (hit ? ' hit' : '') };
    }
    function sig(gs, st) {
      return JSON.stringify([cur(), hid, st.map(function (s) { return s.skey; }), gs.map(function (g) { return [g.k, g.n, g.a.map(function (r) { return [r.k, r.t, r.it.id, r.x.length]; })]; })]);
    }
    function tdHtml(y, s, r) {
      return '<td class="' + y.c + '"' + (y.i ? ' data-act="fdCell" data-s="' + esc(y.i) + '" data-c="' + esc(s.skey) + '" title="' + esc(s.sname + (y.t ? ' · ' + y.t : '')) + '"' : '') + '>' + y.h + '</td>';
    }
    function noTx() {
      var c = cur(), a = (S.box && isArr(S.box.folds) ? S.box.folds : []).filter(function (f) { return f.cls.indexOf(c) >= 0; }).map(function (f) { return f.f; });
      if (!a.length) return '아직 연 폴더가 없어요';
      return o.folders().some(function (x) { return x.sets.length && a.indexOf(x.name) >= 0; }) ? '세트를 불러오는 중이에요' : '연 폴더에 아직 세트가 없어요';
    }
    function tblHtml() {
      var gs = rows(), st = stu(cur()), n = st.length, w = n > 5 ? (gs.some(function (g) { return g.a.some(function (r) { return kd(r.it) === 'gu'; }); }) ? 64 : (n > 8 ? 54 : 56)) : 76, h, wait = !B || B.c !== cur();
      SG = sig(gs, st); K = {};
      if (!gs.length) return '<p class="empty">' + noTx() + '</p>';
      if (!n) return '<p class="empty">이 반에 학생이 없어요.</p>';
      h = (wait ? '<p class="' + (err ? 'fd-er' : 'sr') + '" role="status">' + (err ? '결과를 불러오지 못했어요. <button type="button" class="btn sm" data-act="fdRe">다시 불러오기</button>' : '결과를 불러오는 중이에요') + '</p>' : '') +
        '<div class="fd-w" id="fd-w" tabindex="-1"><table class="fd-t" style="min-width:' + (190 + n * w) + 'px"><caption class="sr">' + esc(D().cname[cur()] + ' 세트 결과') + '</caption><colgroup><col>' + new Array(n + 1).join('<col style="width:' + w + 'px">') + '</colgroup><thead><tr><th scope="col"><span class="sr">세트</span></th>' +
        st.map(function (s) { return '<th scope="col" title="' + esc(s.sname) + '"><span>' + esc(s.sname) + '</span></th>'; }).join('') + '</tr></thead>';
      gs.forEach(function (g) {
        var shut = g.k === 'h' && !hid;
        h += '<tbody><tr class="f"><th scope="rowgroup" colspan="' + (n + 1) + '"><span class="fd-g">' +
          (g.k === 'f' ? '<button type="button" data-act="fdGoF" data-v="' + esc(g.n) + '"' + bf('gf:' + g.n) + ' title="보관함에서 이 폴더 열기">' + esc(g.n) + '</button>' :
            (g.k === 'h' ? '<button type="button" class="fd-x" data-act="fdHid"' + bf('hid') + ' aria-expanded="' + (hid ? 'true' : 'false') + '">' + esc(g.n) + '</button>' : esc(g.n))) + '</span></th></tr>';
        if (!shut) {
          g.a.forEach(function (r) {
            var it = r.it, k = kd(it), full = it.title, y = K[r.k] = {};
            h += '<tr data-r="' + esc(r.k) + '"><th scope="row"><span class="fd-n">' +
              (k === 'lis' ? '<span class="ck"></span>' : '<label class="ck"><input type="checkbox" data-chg="lpPick" data-s="' + esc(it.id) + '" data-kd="' + esc(k) + '"' + bf('ck:' + it.id) + (o.picked(k, it.id) ? ' checked' : '') + ' aria-label="' + esc(full + ' 고르기') + '"></label>') +
              '<button type="button" data-act="fdSet" data-s="' + esc(it.id) + '"' + bf('s:' + it.id) + ' title="' + esc(o.kind(k) + ' · ' + full) + '"' + (r.t === full ? '' : ' aria-label="' + esc(full) + '"') + '>' + esc(r.t) + '</button></span></th>';
            st.forEach(function (s) { var x = td(r, s, has(hot, r.k + '\n' + s.skey)); y[s.skey] = x.k; h += tdHtml(x, s, r); });
            h += '</tr>';
          });
        }
        h += '</tbody>';
      });
      return h + '</table></div>';
    }
    /* 새로 온 결과: 짜임이 같으면 바뀐 칸만 · 새 점수 칸은 바탕이 잠깐 들었다 사라짐 */
    function patch(first) {
      var gs = rows(), st = stu(cur()), t = document.querySelector('#fd-w table'), say = [], rm = {}, a, i;
      a = t && t.parentNode.previousSibling;   /* «불러오는 중» · «불러오지 못했어요» 줄이 있으면 통째로 */
      if (!t || sig(gs, st) !== SG || (a && a.getAttribute && a.getAttribute('role') === 'status')) { paintR(); return; }
      gs.forEach(function (g) { g.a.forEach(function (r) { rm[r.k] = r; }); });
      a = t.querySelectorAll('tr[data-r]');
      for (i = 0; i < a.length; i += 1) one(a[i], rm[a[i].getAttribute('data-r')]);
      function one(tr, r) {
        if (!r) return;
        st.forEach(function (s, j) {
          var x = td(r, s, false), el = tr.cells[j + 1], q = document.createElement('tbody'), n;
          if (!el || K[r.k][s.skey] === x.k) return;
          K[r.k][s.skey] = x.k;
          q.innerHTML = '<tr>' + tdHtml(x, s, r) + '</tr>';
          n = q.querySelector('td');
          tr.replaceChild(n, el);
          if (first || !x.t || /^(안 함|안 냄|시험 전)/.test(x.t)) return;
          n.className += ' hit';
          hot[r.k + '\n' + s.skey] = 1;
          setTimeout(function () { delete hot[r.k + '\n' + s.skey]; n.className = n.className.replace(' hit', ''); }, 4200);
          say.push(s.sname + ' ' + r.t + ' ' + x.t);
        });
      }
      if (say.length && $('fd-live')) $('fd-live').textContent = say.slice(0, 5).join(', ');
    }
    function shut() { return !!S.fdOld; }
    function live() { return !!S.me && !!D() && S.tab === 'set' && S.bxV !== 'box' && !o.all() && !S.sxO && !shut(); }
    function load(force) {
      var c = cur(), my;
      if (!live() || !c || !L.setBoard) return Promise.resolve();
      if (!force && B && B.c === c && new Date().getTime() - B.at < 3000) return Promise.resolve();
      my = ++gen; busy = true; at0 = new Date().getTime();
      return Promise.resolve().then(function () { return L.setBoard(rpc(), c); }).then(null, function () { return { ok: false, err: 'network' }; }).then(function (r) {
        var first, m = {}, un = false, ids = {};
        if (my !== gen) return;
        busy = false;
        if (r && r.err === 'old') { o.old(); return; }   /* 옛 서버 = 예전 목록으로 */
        if (!r || !r.ok) { err = !B || B.c !== c; if (err && live()) paintR(); return; }
        err = false;
        first = !B || B.c !== c;
        (isArr(r.sets) ? r.sets : []).forEach(function (x) { m[x.id] = x.c || {}; ids[x.id] = 1; });
        (isArr(r.lis) ? r.lis : []).forEach(function (x) { m['lis:' + x.id] = x.c || {}; });
        B = { c: c, at: new Date().getTime(), m: m };
        if (!live()) return;
        patch(first);
        /* 목록에 없는 세트가 왔거나 있던 세트가 안 옴(다른 창에서 올리거나 지움) → 목록을 조용히 다시 읽음 */
        items().forEach(function (it) { if (it && sees(it, c) && !ids[it.id]) un = true; delete ids[it && it.id]; });
        for (c in ids) { if (has(ids, c)) un = true; }
        if (un && new Date().getTime() - listAt > 20000) { listAt = new Date().getTime(); o.reload(); }
      });
    }
    /* 15초마다: 이 표를 보고 있을 때만(탭이 안 보이거나 서랍 · 창이 열려 있으면 쉼) */
    function tick() { if (!live() || busy || document.hidden || o.covered() || sending) return; load(true); }
    function clock() {
      if (tm) return;
      tm = setInterval(tick, MS);
      document.addEventListener('visibilitychange', function () { if (!document.hidden && new Date().getTime() - at0 > 5000) tick(); });
    }

    /* ======== «반» 화면 ======== */
    function headHtml() {
      var c = cur(), e = has(op, c) ? op[c] : !rows().length;
      if (!c) return '';
      return '<div class="sx-hd fd-hd"><h2>' + esc(D().cname[c]) + '</h2><span class="mut">학생 ' + stu(c).length + '명</span><span class="sp"></span>' +
        '<button type="button" class="btn sm txt" data-act="fdOpen"' + bf('open') + ' aria-expanded="' + (e ? 'true' : 'false') + '">폴더 열기</button></div>' + (e ? foldsHtml(c) : '');
    }
    function foldsHtml(c) {
      var a = o.folders();
      if (!S.box) return '<p class="mut fd-fl">' + (S.boxErr ? '보관함을 불러오지 못했어요. «다시 불러오기»를 눌러 주세요.' : '폴더를 불러오는 중이에요') + '</p>';
      if (!a.length) return '<p class="mut fd-fl">보관함에 아직 폴더가 없어요. <button type="button" class="btn sm txt" data-act="bxSeg" data-v="box">보관함으로</button></p>';
      return '<div class="chips fd-fl" role="group" aria-label="이 반에 열 폴더">' + a.map(function (x) {
        var f = fold(x.name), on = !!f && f.cls.indexOf(c) >= 0;
        return '<button type="button" class="chip' + (on ? ' on' : '') + '" data-act="fdTog" data-v="' + esc(x.name) + '"' + bf('ft:' + x.name) + ' aria-pressed="' + (on ? 'true' : 'false') + '">' + esc(x.name) + '</button>';
      }).join('') + '</div>';
    }
    function rightHtml() { return cur() ? headHtml() + tblHtml() + '<p class="sr" id="fd-live" role="status" aria-live="polite"></p>' : '<p class="empty">반이 없어요.</p>'; }
    /* card = 연 세트의 카드(있으면 표 대신) */
    function page(left, card) {
      clock();
      return '<div class="sx fd"><section class="sx-l" aria-label="반 목록">' + left + clsLeft() + '</section><section class="card sx-r" aria-label="반 결과">' + (card || '<div id="fd-r">' + rightHtml() + '</div>') + '</section></div>';
    }
    function keep() {
      var w = $('fd-w');
      return w ? { c: w.getAttribute('data-c') || cur(), l: w.scrollLeft, t: w.scrollTop } : null;
    }
    function back(p) {
      var w = $('fd-w');
      if (w) w.setAttribute('data-c', cur());
      if (w && p && p.c === cur()) { w.scrollLeft = p.l; w.scrollTop = p.t; }
    }
    function paintR(foc) {
      var r = $('fd-r'), p = keep(), f = foc || o.keepF();
      if (!r) return;
      o.paint(r, rightHtml());
      back(p);
      if (f) o.focus(f);
    }

    /* ======== 볼 사람 ======== */
    function fold(n) { return S.box && isArr(S.box.folds) ? S.box.folds.filter(function (f) { return f.f === n; })[0] || null : null; }
    function mk(n) {
      var f = fold(n);
      if (!f && S.box && isArr(S.box.folds)) { f = { f: n, cls: [], sids: [], opt: {} }; S.box.folds.push(f); }
      return f;
    }
    function stuBy() { var m = {}; D().rosterAll.forEach(function (r) { if (!has(m, r.skey)) m[r.skey] = r; }); return m; }
    function nmOf(k) { return str(k).slice(str(k).indexOf('|') + 1); }   /* 학생 열쇠 «번호|이름» 의 이름 */
    var names = o.names, short = o.short;
    function line(n) { var f = fold(n), a = f ? names(f.cls, f.sids) : []; return short(a) || '아직 닫혀 있어요'; }
    function seen(n) { var f = fold(n); return !!f && names(f.cls, f.sids).length > 0; }
    function chip(act, k, v, lb, on, more, ti) {
      return '<button type="button" class="chip' + (on ? ' on' : '') + '" data-act="' + act + '" data-' + k + '="' + esc(v) + '"' + bf(act + ':' + v) + ' aria-pressed="' + (on ? 'true' : 'false') + '"' + (ti ? ' title="' + esc(ti) + '"' : '') + '>' + esc(lb) + (more ? ' <span class="cnt">' + esc(more) + '</span>' : '') + '</button>';
    }
    /* 칩 차례는 폴더를 연 때 한 번 정함(켠 반 → 고른 학생 → 내 반 → 다른 반 · 새로 고른 학생은 맨 뒤) = 누르는 동안 칩이 자리를 옮기지 않음 */
    function order(n) {
      var f = fold(n), c = f ? f.cls : [], my, all;
      if (ord && ord.n === n) return ord;
      my = mineIds(); all = D().myIds;
      ord = { n: n, on: all.filter(function (x) { return c.indexOf(x) >= 0; }), my: all.filter(function (x) { return c.indexOf(x) < 0 && my.indexOf(x) >= 0; }), et: all.filter(function (x) { return c.indexOf(x) < 0 && my.indexOf(x) < 0; }), more: false, st: f ? f.sids.slice() : [], ad: [], out: {} };
      pk = null;
      return ord;
    }
    function whoHtml(n) {
      var f = fold(n) || { cls: [], sids: [], opt: {} }, q = order(n), m = stuBy(), dup = {}, h, any = names(f.cls, f.sids).length > 0;
      function cc(c) { return chip('fdWho', 'c', c, D().cname[c], f.cls.indexOf(c) >= 0); }
      function sc(r) {
        var x = m[r], c = x ? o.clsNames(x.cls) : '', on = f.sids.indexOf(r) >= 0;
        if (!x) return on ? chip('fdStu', 'v', r, nmOf(r), true, '명단에 없음', '이름을 고쳤거나 그만둔 학생이에요. 누르면 빠져요')   /* 저장된 것은 숨기지 않음 · 눌러 뺀 뒤에도 자리는 지킴(옆 칩이 그 자리로 와 함께 눌리지 않게) */
          : !has(q.out, r) ? '' : '<button type="button" class="chip" aria-disabled="true" style="min-width:' + q.out[r] + 'px"' + bf('fdStu:' + r) + ' title="명단에 없는 학생은 다시 고를 수 없어요">' + esc(nmOf(r)) + ' <span class="cnt">뺐어요</span></button>';
        return chip('fdStu', 'v', r, x.sname, on, dup[x.sname] > 1 ? c : '', c);
      }
      D().rosterAll.forEach(function (r) { dup[r.sname] = (dup[r.sname] || 0) + 1; });
      f.sids.forEach(function (r) {
        /* 이름을 고친 학생을 서버가 새 이름으로 바꿔 줌 → 옛 칩의 자리를 이어받음 */
        function took(a) { return a.some(function (y, i) { if (f.sids.indexOf(y) >= 0 || has(m, y) || has(q.out, y) || y.split('|')[0] !== r.split('|')[0]) return false; a[i] = r; return true; }); }
        if (q.st.indexOf(r) < 0 && q.ad.indexOf(r) < 0 && !took(q.st) && !took(q.ad)) q.ad.push(r);
      });
      h = '<section class="fd-who" aria-labelledby="fd-wl"><h3 id="fd-wl">볼 사람</h3><div class="chips" role="group" aria-labelledby="fd-wl">' + q.on.map(cc).join('') +
        q.st.map(sc).join('') + q.my.map(cc).join('') +
        q.et.filter(function (c) { return q.more || f.cls.indexOf(c) >= 0; }).map(cc).join('') +
        (q.et.length && !q.more ? '<button type="button" class="btn sm txt" data-act="fdMore"' + bf('more') + '>다른 반 ' + q.et.length + '</button>' : '') + q.ad.map(sc).join('') +
        '<button type="button" class="chip fd-pk" data-act="fdPk"' + bf('pk') + ' aria-expanded="' + (pk ? 'true' : 'false') + '">＋ 학생 고르기</button></div>';
      if (pk) h += pkHtml(f, dup);
      return h + '<p class="mut fd-nt">' + (any ? '폴더 이름도 학생 폰에 그대로 보여요' : '볼 반을 누르면 이 폴더의 세트가 학생 폰에 바로 나와요') + '</p></section>' +
        '<section class="fd-opt" aria-labelledby="fd-ol"><h3 id="fd-ol">시험 방식</h3><span>' + esc(o.optTx(f.opt || {})) + '</span><button type="button" class="btn sm txt" data-act="bxFo"' + bf('opt') + '>바꾸기</button></section>';
    }
    function pkHtml(f, dup) {
      var a = byMine(D().myIds), c = pk.c, s = c ? stu(c) : [];
      return '<div class="fd-pn"><div class="chips" role="group" aria-label="반 고르기">' + a.map(function (x) { return '<button type="button" class="fd-tb' + (x === c ? ' on' : '') + '" data-act="fdPc" data-c="' + esc(x) + '"' + bf('pc:' + x) + ' aria-pressed="' + (x === c ? 'true' : 'false') + '">' + esc(D().cname[x]) + '</button>'; }).join('') + '</div>' +
        (!c ? '' : (f.cls.indexOf(c) >= 0 ? '<p class="mut">이 반은 모두 볼 수 있어요</p>' : (s.length ? '<div class="chips" role="group" aria-label="학생 고르기">' + s.map(function (r) { return chip('fdStu', 'v', r.skey, r.sname, f.sids.indexOf(r.skey) >= 0, dup[r.sname] > 1 && s.filter(function (y) { return y.sname === r.sname; }).length > 1 ? r.skey.split('|')[0] : ''); }).join('') + '</div>' : '<p class="mut">이 반에 학생이 없어요</p>'))) + '</div>';
    }
    function tog(n, k, id, el) {
      var f = mk(n), was, a, i, nm, on;
      if (!f) return;
      was = { cls: f.cls.slice(), sids: f.sids.slice() };
      a = f[k]; i = a.indexOf(id); on = i < 0;
      if (on && k === 'cls' && a.length >= 30) { o.toast('한 폴더에는 30개 반까지 열 수 있어요', true); return; }
      if (on && k === 'sids' && a.length >= 200) { o.toast('한 폴더에는 학생 200명까지 고를 수 있어요', true); return; }
      if (on) a.push(id); else a.splice(i, 1);
      if (k === 'cls') nm = str(D().cname[id]); else { nm = stuBy()[id]; if (!nm && !on && ord && ord.n === n) ord.out[id] = el ? Math.ceil(el.getBoundingClientRect().width) : 0; nm = (nm ? nm.sname : nmOf(id)) + ' 학생'; }
      if (!Q[n]) Q[n] = { srv: was };
      Q[n].go = true;
      Q[n].say = on ? nm + (k === 'cls' ? '에 열었어요' : '에게 열었어요') : (k === 'cls' ? nm + o.eul(nm) + ' 닫았어요' : nm + '에게는 닫았어요') + '. 기록은 남아 있어요';
      show();
      pump();
    }
    function show() { if (S.tab !== 'set') return; if (S.bxV === 'box') o.boxPaint(); else if (live()) paintR(); }
    function set(n, v) {
      var f = mk(n);
      if (!f) return;
      f.cls = (v.cls || []).slice(); f.sids = (v.sids || []).slice();
      if (v.opt) f.opt = v.opt;
      if (ord && ord.n === n) f.sids.forEach(function (r) { delete ord.out[r]; });   /* 빼기가 안 되어 되돌아온 학생은 «뺐어요» 자리도 거둠 */
    }
    /* 보낼 것을 하나씩: 보내는 사이 또 누른 것은 그다음에 온 목록으로 한 번 더 · 안 되면 서버의 마지막 상태로 되돌림 */
    function pump() {
      var n = '', k, q, f;
      if (sending || held) return;
      for (k in Q) { if (has(Q, k) && Q[k].go) { n = k; break; } }
      if (!n) { k = Object.keys(Q).length; Q = {}; if (k) { o.stale(); o.reload(); } return; }   /* 다 보냄 = 목록을 다시 읽어 맞춤 */
      q = Q[n]; q.go = false; sending = true; f = fold(n);
      Promise.resolve().then(function () { return L.foldPut(rpc(), n, { cls: f.cls.slice(), sids: f.sids.slice() }); }).then(null, function () { return { ok: false, err: 'network' }; }).then(function (r) {
        sending = false;
        if (r && r.ok) q.srv = { cls: isArr(r.cls) ? r.cls : f.cls, sids: isArr(r.sids) ? r.sids : f.sids, opt: r.opt || null };
        if (!q.go) {
          set(n, q.srv);
          o.toast(r && r.ok ? q.say : '바꾸지 못했어요. ' + o.err(r), !(r && r.ok));
          show();
        }
        pump();
      });
    }
    /* 폴더를 통째로 바꾸는 부름(이름 · 옮기기 · 지우기)은 볼 사람을 보내는 중이면 끝난 뒤에 · 하는 동안 누른 볼 사람은 그다음에 보냄 */
    function alone(fn) {
      held += 1;
      return new Promise(function (ok) { (function w() { if (sending) setTimeout(w, 40); else ok(); }()); }).then(fn).then(function (r) { held -= 1; pump(); return r; }, function (e) { held -= 1; pump(); throw e; });
    }
    /* 이름을 바꾼 폴더: 화면의 폴더와 보낼 것도 새 이름으로 · 지운 폴더(b 없음): 보낼 것도 거둠 */
    function ren(a, b) {
      var f = fold(a);
      if (f && b) f.f = b;
      if (has(Q, a)) { if (b) Q[b] = Q[a]; delete Q[a]; }
    }
    /* 목록을 다시 읽은 답에, 아직 보내는 중인 폴더는 화면의 것을 그대로 둠 */
    function over(folds, old) {
      var k;
      function find(a, n) { return (a || []).filter(function (f) { return f.f === n; })[0]; }
      function put(n) {
        var a = find(folds, n), b = find(old, n);
        if (!b) return;
        if (a) { a.cls = b.cls; a.sids = b.sids; } else folds.push(b);
      }
      for (k in Q) { if (has(Q, k)) put(k); }
      return folds;
    }
    function pending(n) { return has(Q, n); }

    /* ======== 새 폴더 ======== */
    function newHtml() {
      if (!nw) return '';
      return '<div class="fd-new"><label class="sr" for="fd-nm">새 폴더 이름</label><input id="fd-nm" type="text" data-k="fd:nm" maxlength="60" autocomplete="off" placeholder="새 폴더 이름">' +
        '<div class="sx-row"><button type="button" class="btn sm strong" data-act="fdNewGo"' + bf('nwGo') + '>만들기</button><button type="button" class="btn sm" data-act="fdNew"' + bf('nwNo') + '>그만두기</button></div><p class="msg bad" id="fd-nmm" role="alert"></p></div>';
    }
    function newMsg(t) { var m = $('fd-nmm'); if (m) m.textContent = t; if (t && $('fd-nm')) $('fd-nm').focus(); }
    function newGo(btn) {
      var n = o.nm(S.inputs['fd:nm']);
      if (!n) { newMsg('폴더 이름을 적어 주세요'); return; }
      if (o.folders().some(function (x) { return x.name === n; })) { newMsg('이미 있는 폴더 이름이에요'); return; }
      if (S.busy.fdNew) return;
      S.busy.fdNew = 1;
      if (btn) btn.disabled = true;
      Promise.resolve().then(function () { return L.foldPut(rpc(), n, { 'new': true }); }).then(null, function () { return { ok: false, err: 'network' }; }).then(function (r) {
        S.busy.fdNew = 0;
        if (btn) btn.disabled = false;
        if (!r || !r.ok) { newMsg(r && r.err === 'dup' ? '이미 있는 폴더 이름이에요' : '만들지 못했어요. ' + o.err(r)); if (r && r.err === 'dup') o.boxRe(); return; }
        nw = false; delete S.inputs['fd:nm']; ord = null;
        o.stale(); mk(n); o.goF(n);
        o.toast('폴더를 만들었어요');
        o.render(); o.focus('f:' + n);
        o.boxRe();
      });
    }

    /* ======== 누르기 ======== */
    function setCls(c) {
      if (S.sxC !== c) { S.lpPick = {}; pos = null; hid = false; }
      S.sxC = c; S.sxO = ''; S.setAsk = ''; S.bxFrom = '';
      o.save(c);
    }
    function click(a, el, s, v, c) {
      var n = S.bxF;
      if (a !== 'fdCls' && S.bxV !== 'box' && S.sxC !== '*' && !(S.sxC && has(D().cname, S.sxC))) S.sxC = cur();   /* 저절로 고른 반도 한 번 누르면 그 반에 머묾(그 반의 마지막 폴더를 꺼도 다른 반으로 안 넘어감) */
      switch (a) {
        case 'fdCls': setCls(c); o.render(); o.focus('c:' + c); o.see(); load(true); break;
        case 'fdNoc': noc = !noc; o.render(); break;
        case 'fdHid': hid = !hid; paintR(); break;
        case 'fdRe': err = false; paintR(); load(true); break;
        case 'fdOpen': n = cur(); op[n] = !(has(op, n) ? op[n] : !rows().length); paintR('open'); break;
        case 'fdTog': op[cur()] = true; tog(v, 'cls', cur()); break;   /* 저절로 펼쳐진 칩도 누른 뒤에는 그대로 둠 */
        case 'fdSet': pos = { c: cur(), p: keep(), f: 's:' + s, y: W.pageYOffset || 0 }; o.open(s, ''); break;
        case 'fdCell': pos = { c: cur(), p: keep(), f: 's:' + el.parentNode.querySelector('[data-act=fdSet]').getAttribute('data-s'), y: W.pageYOffset || 0 }; o.open(s, c); break;
        case 'fdWho': tog(n, 'cls', c); break;
        case 'fdStu': tog(n, 'sids', v, el); break;
        case 'fdMore': ord.more = true; o.boxPaint(); break;
        case 'fdPk': pk = pk ? null : { c: '' }; o.boxPaint('pk'); break;
        case 'fdPc': pk = { c: c }; o.boxPaint(); break;
        case 'fdNew': nw = !nw; if (!nw) delete S.inputs['fd:nm']; o.render(); if (nw && $('fd-nm')) $('fd-nm').focus(); else o.focus('nw'); break;
        case 'fdNewGo': newGo(el); break;
        default: break;
      }
    }
    /* 카드에서 표로 돌아옴: 밀어 둔 자리와 누르던 이름 그대로 */
    function backTo() {
      if (!pos || pos.c !== cur()) return;
      back({ c: pos.c, l: pos.p ? pos.p.l : 0, t: pos.p ? pos.p.t : 0 });
      try { W.scrollTo(0, pos.y); } catch (e) { /* 없음 */ }
      o.focus(pos.f);
    }
    function key(ev, k) {
      var en = (ev.key === 'Enter' || ev.keyCode === 13) && !ev.isComposing && ev.keyCode !== 229;
      if (k !== 'fd:nm') return false;
      if (en) { ev.preventDefault(); newGo(null); return true; }
      if ((ev.key === 'Escape' || ev.keyCode === 27) && !ev.isComposing) { ev.preventDefault(); click('fdNew'); return true; }
      return false;
    }

    return { page: page, load: load, keep: keep, back: back, backTo: backTo, cur: cur, sees: sees, names: names, short: short, fold: fold, line: line, seen: seen, who: whoHtml, over: over, pending: pending, alone: alone, ren: ren,
      newHtml: newHtml, reord: function () { ord = null; }, click: click, key: key, set: set, sending: function () { return sending; } };
  }

  W.LecFoldT = { create: create };
}());
