/* 히즈클래스 · 선생님 «학생 화면 미리 보기»(11-17 · ES5)
   class.html 이 주소에 preview=<강의 id> 가 있을 때만 읽음(그 밖의 학생 화면은 이 파일을 아예 안 읽음).
   - 바깥(class.html?preview=<id>): 선생님 세션(@his.kr)을 확인한 뒤에만 위 띠 · 기기 틀(폰 · 태블릿 · PC)을 그리고,
     안쪽 학생 화면을 iframe 으로 띄움. 세션이 없거나 선생님이 아니면 preview 를 버리고 보통 학생 화면(로그인)으로.
   - 안쪽(class.html?preview=<id>&in=1): 학생 화면 코드 그대로 · 자료만 바깥이 읽어 둔 강의로 바꿈(읽기만).
     기록 0: 서버에 쓰지 않음(진도 · 질문 · 동의 · 알림) · 학생 localStorage 키는 건드리지 않음(메모리에만).
     학생 홈 시험 카드(D1 · 11-19)도 바깥이 읽어 둔 반 학생 · 학교 시험 일정 · 범위 줄로 만듦(rngOf · 못 읽으면 카드만 없음).
     첫 화면 성장일지 카드 · 리포트(12-08)는 예시 일지(pjRows · 지어낸 값 · 이름 «자민») — 선생님도 일지 표를 못 읽어서.
   연습 화면(&demo=1)은 LecMock 자료로 같은 흐름. 학생용 «기록 없이 보기» 길은 없음(동의 판은 선생님 세션의 미리 보기에서만 건너뜀).
   세트 미리 보기(11-23 · §8-249): preview=set-<번호> = 관리 화면 세트 시트 «학생 화면으로 보기»(저장 전 초안 그대로 · 아래 «세트 미리 보기» 절). */
(function (w) {
  'use strict';
  var d = w.document;
  var DEV_KEY = 'his-class-pv-dev';   /* 선생님이 마지막에 고른 기기(학생 키 아님) */
  var NARROW = 1000;                  /* 창이 이보다 좁으면 기기 단추 없이 띠 + 화면만 */
  var BAND = 44;
  var DEVS = {
    phone: { w: 390, h: 844, bz: 12, R: 50, r: 38 },
    'tab-p': { w: 820, h: 1180, bz: 22, R: 38, r: 18 },
    'tab-l': { w: 1180, h: 820, bz: 22, R: 38, r: 18 }
  };

  function isArr(v) { return Object.prototype.toString.call(v) === '[object Array]'; }
  function has(o, k) { return Object.prototype.hasOwnProperty.call(o, k); }
  function str(v) { return v == null ? '' : String(v); }
  function esc(s) { return str(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function flag(n) { return new RegExp('[?&]' + n + '=1(?:&|$)').test(w.location.search); }
  /* preview · in · same(폰에서 같은 창으로 들어옴 · 11-18)을 주소에서 뺌(새 기록 없이) → 보통 학생 화면이 그 주소로 시작 */
  function strip() {
    var q = String(w.location.search || '').replace(/^\?/, '').split('&'), out = [], i;
    for (i = 0; i < q.length; i += 1) { if (q[i] && !/^(preview|in|same)=/.test(q[i])) out.push(q[i]); }
    try { w.history.replaceState(null, '', w.location.pathname + (out.length ? '?' + out.join('&') : '') + w.location.hash); } catch (e) { /* 없음 */ }
    if (w.__hcHeal) w.__hcHeal(w.location.pathname + (out.length ? '?' + out.join('&') : ''));   /* 바뀐 주소로 저장된 옛 판(11-20 · §8-237) */
  }
  function plain() { strip(); if (w.__lecStart) w.__lecStart(); else w.__lecStartQ = 1; }   /* 12-09: 정의 전 = class.html 끝 줄이 시작 */
  function css(id, t) {
    if (d.getElementById(id)) return;
    var s = d.createElement('style');
    s.id = id;
    s.appendChild(d.createTextNode(t));
    d.head.appendChild(s);
  }
  function json(x) { return JSON.parse(JSON.stringify(x)); }   /* 이 창의 객체로 다시 만듦(창끼리 같은 객체를 나눠 쓰지 않게) */

  /* ================================================================ 자료(바깥에서 한 번 만듦) */
  function runnerItems(v) {
    if (typeof v === 'string') { try { v = JSON.parse(v); } catch (e) { v = null; } }
    return v && isArr(v.items) ? v.items : [];
  }
  function filesOf(v) {
    if (typeof v === 'string') { try { v = JSON.parse(v); } catch (e) { v = null; } }
    return isArr(v) ? v : [];
  }
  var PDF_P = /^[0-9a-f]{64}\.pdf$/;
  function nz(v) { return v === undefined ? null : v; }
  function isObj(v) { return !!v && typeof v === 'object' && !isArr(v); }
  /* 강의의 수업일(가장 늦은 수업일 · 없으면 올린 날 · class-api.js lecDay 와 같음) */
  function lastDay(l) {
    var best = '', a = [l.lesson_on].concat(isArr(l.lesson_more) ? l.lesson_more : []), i;
    for (i = 0; i < a.length; i += 1) { if (typeof a[i] === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(a[i]) && a[i] > best) best = a[i]; }
    if (!best && typeof l.posted_on === 'string') best = l.posted_on.slice(0, 10);
    return best;
  }
  /* D1(11-19) 학생 홈 시험 카드: 서버 lec_range_me 의 답(items · sched)을 미리 보기 반 학생으로 만듦(읽어 둔 자료만 · 기록 0)
     sched.me = 그 반(반 없이 «전체»면 모든 반) 명단 학생마다 한 줄(lec__roster 거름 · 볼 학교를 고른 강의면 그 학교 학생만 · 이름은 안 넣음) ·
     sched.rows = main · pt-etc 학교 시험 일정 · items = 그 학생들이 받는 범위 줄(꺼지지 않음 · 끝나지 않음 · 같은 시험 두 줄이면 나중 줄) ·
     줄의 강의 = 범위 강의 + M1(저장 뒤 올린 강의 · 모든 반 아님 · 볼 학교 · 수업일 시험 70일 전 ~ 끝 전날) 중 이 미리 보기 목록에 있는 것(수업일 차례 · done 0) ·
     saved_at 이 없는 줄은 범위 강의만 · 일정이나 범위를 못 읽었으면 null(카드 없음 · 미리 보기는 그대로)
     D2(11-19 · §8-234): 줄마다 nat(examNat) · sn(suneung) · dd(examDday) · me 줄마다 cid(반 id) = 학생 화면과 같은 히즈북스 D-day 목록
     (선생님이 읽은 칸 그대로 넘김 · 고등학생 · 내 반 거름은 화면 셈 L.examList 가 함) */
  function rowOf(id, r) {
    return { id: id, es: r ? nz(r.es) : null, eg: r ? nz(r.eg) : null, nat: r ? nz(r.nat) : null, sn: r ? nz(r.sn) : null, dd: r ? nz(r.dd) : null };
  }
  function rngOf(L, t, classes, cid, sch, pick, ex) {
    if (!ex || !isArr(ex.rows) || !isArr(ex.range) || !L.examMine) return null;
    var me = [], who = {}, rm = null, re = null, by = {}, order = [], items = [], i, j, c, s, rid, nn, g, en, exo, rr, hit, key, cur, ids, sv, ls, l, d, ld;
    for (i = 0; i < classes.length; i += 1) {
      c = classes[i];
      if (!c || !isArr(c.students) || (cid && str(c.id) !== cid)) continue;
      for (j = 0; j < c.students.length; j += 1) {
        s = c.students[j];
        if (!isObj(s)) continue;
        rid = L.jtext(s.id);
        nn = L.norm(L.jtext(s.name));
        if (rid == null || rid === '' || nn === '' || L.truthy(s.withdrawn) || L.truthy(s.pending)) continue;
        if (sch.length && L.schoolKey(L.stuSchool(s)) !== sch[0]) continue;
        me.push({ g: nz(s.grade), ig: isObj(s.intake) ? nz(s.intake.grade) : null, s: nz(s.school), is: isObj(s.intake) ? nz(s.intake.school) : null, cn: nz(c.name), cid: nz(c.id) });
        who['#' + rid] = 1;
        who['#' + rid + '|' + nn] = 1;
      }
    }
    for (i = 0; i < ex.rows.length; i += 1) {
      if (!isObj(ex.rows[i])) continue;
      if (ex.rows[i].id === 'main') rm = ex.rows[i]; else if (ex.rows[i].id === 'pt-etc') re = ex.rows[i];
    }
    function tsOf(v) { var x = v ? L.ts(v) : NaN; return isFinite(x) ? x : NaN; }
    for (i = 0; i < ex.range.length; i += 1) {
      g = ex.range[i];
      if (!isObj(g) || g.off) continue;
      exo = L.isoOf(g.exam_on); en = L.isoOf(g.end_on) || exo;
      if (!exo || en < t) continue;
      rr = isArr(g.rids) ? g.rids : [];
      for (hit = false, j = 0; j < rr.length && !hit; j += 1) hit = has(who, '#' + str(rr[j]));
      if (!hit) continue;
      key = str(g.name) + '|' + exo + '|' + en;
      cur = by[key];
      if (!cur) { by[key] = g; order.push(key); continue; }
      d = (tsOf(g.saved_at) || 0) - (tsOf(cur.saved_at) || 0);
      if (d > 0 || (d === 0 && str(g.id) < str(cur.id))) by[key] = g;
    }
    for (i = 0; i < order.length; i += 1) {
      g = by[order[i]];
      exo = L.isoOf(g.exam_on); en = L.isoOf(g.end_on) || exo;
      ids = isArr(g.lecture_ids) ? g.lecture_ids.map(str) : [];
      sv = tsOf(g.saved_at);
      ls = [];
      for (j = 0; j < pick.length; j += 1) {
        l = pick[j].l;
        if (ids.indexOf(str(l.id)) >= 0 ||
            (isFinite(sv) && tsOf(l.created_at) > sv && !(isArr(l.class_ids) && l.class_ids.indexOf('*') >= 0) &&
             (!isArr(l.school_keys) || !l.school_keys.length || l.school_keys.indexOf(str(g.school_key)) >= 0) &&
             (ld = lastDay(l)) && ld >= L.addDays(exo, -70) && ld <= L.addDays(en, -1))) ls.push(l.id);
      }
      if (!ls.length) continue;
      items.push({ id: g.id, name: str(g.name), exam_on: exo, end_on: en, show_on: g.show_on ? L.isoOf(g.show_on) : null, lectures: ls, done: 0 });
    }
    items.sort(function (a, b) { return a.exam_on < b.exam_on ? -1 : a.exam_on > b.exam_on ? 1 : (str(a.id) < str(b.id) ? -1 : str(a.id) > str(b.id) ? 1 : 0); });
    return {
      ok: true, today: t, items: items,
      sched: {
        rows: [rowOf('main', rm), rowOf('pt-etc', re)],
        me: me
      }
    };
  }
  /* lecs = lec_lecture 줄(SQL 칸 그대로) · classes = 히즈북스 반 [{id, name, students}] · id = 보려는 강의 ·
     ex = {rows: 학교 시험 일정 두 줄, range: 범위 줄}(D1 · 못 읽었으면 null = 시험 카드 없음) */
  function build(L, lecs, classes, id, ex) {
    var t = L.isoDay(), tgt = null, known = {}, i, j, x;
    for (i = 0; i < lecs.length; i += 1) { if (lecs[i] && str(lecs[i].id) === id) { tgt = lecs[i]; break; } }
    if (!tgt) return null;
    for (i = 0; i < classes.length; i += 1) { if (classes[i] && classes[i].id != null) known[str(classes[i].id)] = classes[i]; }
    var ids = isArr(tgt.class_ids) ? tgt.class_ids : [], cid = '', star = ids.indexOf('*') >= 0;
    /* 목록 기준 반 = 이 강의의 반 중 히즈북스에 있는 첫 반(여러 반이면 첫 반) · «전체»만이면 반 없이 «전체» 강의만 */
    for (i = 0; i < ids.length && !cid; i += 1) { if (ids[i] !== '*' && has(known, str(ids[i]))) cid = str(ids[i]); }
    for (i = 0; i < ids.length && !cid; i += 1) { if (ids[i] !== '*') cid = str(ids[i]); }
    var cname = cid ? str(has(known, cid) ? known[cid].name : '') : (star ? '전체 반' : '');
    /* K1(11-18) 볼 학교: 학교를 고른 강의면 그 첫 학교 학생으로 봄(띠에 «반 · 학교») · 반 전체 강의면 학교 거름 없음 */
    var sch = isArr(tgt.school_keys) && tgt.school_keys.length ? [str(tgt.school_keys[0])] : [];
    if (sch.length && cname) cname += ' · ' + (L.schLabel ? L.schLabel(sch[0]) : sch[0]);
    function open(l) {   /* 서버 lec__open_s 와 같은 셈(학생 반 = cid · 학교 = sch) */
      if (!l || l.hidden) return false;
      var po = str(l.posted_on) || t, cs = isArr(l.class_ids) ? l.class_ids : [];
      if (po > t || !cs.length) return false;
      if (L.schOk && !L.schOk(l.school_keys, sch)) return false;
      if (cs.indexOf('*') >= 0) return true;
      return !!cid && cs.indexOf(cid) >= 0;
    }
    function ended(l) { return !!l.until && t > str(l.until); }
    function shape(l) {
      return {
        id: l.id, title: l.title, book: l.book, yt: l.yt, dur: l.dur, chapters: isArr(l.chapters) ? l.chapters : [],
        lesson_on: l.lesson_on || null, posted_on: l.posted_on || null, until: l.until || null, ended: ended(l),
        pct: 0, pos: 0, watched: 0, seen: '', first_at: null, last_at: null, done_at: null, confirmed: false, ans_new: 0
      };
    }
    var pick = [];
    for (i = 0; i < lecs.length; i += 1) { if (open(lecs[i])) pick.push({ l: lecs[i], o: i }); }
    pick.sort(function (A, B) {   /* SQL 차례: coalesce(lesson_on, posted_on) → created_at */
      var a = str(A.l.lesson_on || A.l.posted_on), b = str(B.l.lesson_on || B.l.posted_on), ca = str(A.l.created_at), cb = str(B.l.created_at);
      if (a !== b) return a < b ? -1 : 1;
      if (ca !== cb) return ca < cb ? -1 : 1;
      return A.o - B.o;
    });
    var out = [], inList = false, src = [];
    for (i = 0; i < pick.length; i += 1) { out.push(shape(pick[i].l)); src.push(pick[i].l); if (pick[i].l === tgt) inList = true; }
    if (!inList) { x = shape(tgt); x.__pv = 1; out.push(x); src.push(tgt); }   /* 학생에게 아직 안 보이는 강의 = 영상만(목록에는 안 나옴) */
    var paper = [], pdf = [], ri, p, fs, f, e;
    for (i = 0; i < src.length; i += 1) {
      if (ended(src[i])) continue;   /* 끝난 강의는 영상을 열지 않음(서버와 같음) */
      ri = runnerItems(src[i].runner); p = [];
      for (j = 0; j < ri.length; j += 1) {
        e = ri[j];
        if (!e || typeof e !== 'object' || isArr(e)) continue;
        p.push({
          no: str(e.no).slice(0, 40),
          at: typeof e.at === 'number' && isFinite(e.at) ? e.at : null,
          stop: typeof e.stop === 'number' && isFinite(e.stop) ? e.stop : null,
          wb: str(e.wb).slice(0, 40)
        });
      }
      if (p.length) paper.push({ id: src[i].id, p: p });
      fs = filesOf(src[i].files); f = [];
      for (j = 0; j < fs.length; j += 1) {
        e = fs[j];
        if (e && typeof e === 'object' && typeof e.p === 'string' && PDF_P.test(e.p)) f.push({ p: e.p, b: typeof e.b === 'number' && isFinite(e.b) ? e.b : null });
      }
      if (f.length) pdf.push({ id: src[i].id, f: f });
    }
    var rng = null;
    try { rng = rngOf(L, t, classes, cid, sch, pick, ex); } catch (e9) { rng = null; }   /* 시험 카드 자료가 틀려도 미리 보기는 그대로 */
    return {
      ok: true, id: id, title: str(tgt.title), cname: cname,
      chip: !open(tgt) ? '학생에게 아직 안 보여요' : (ended(tgt) ? '공개 끝' : ''),
      lectures: out, paper: { ok: true, items: paper }, pdf: { ok: true, items: pdf }, rng: rng,
      jr: { cls: cid || 'pv-all', cn: cid && has(known, cid) ? str(known[cid].name) : (star ? '전체 반' : '') },   /* 예시 성장일지의 반(아래 pjRows) */
      nq: { cls: cid, sch: sch.length ? sch[0] : '' },   /* PVN(12-14): 소식을 받을 반 · 학교(아래 nwTake · 서버 lec_feed_pv 의 가짜 학생 한 명) */
      nw: null   /* PVN: 받은 소식(n · nid · un · b) · 못 받음 · 옛 서버 = null(전처럼 소식 없음) */
    };
  }

  /* ================================================================ 세트 미리 보기(11-23 · §8-249)
     관리 화면 세트 시트(새 세트 · 세트 고치기)의 «학생 화면으로 보기» = 저장 전 초안을 학생 세트 화면 그대로 · 쓰기 0
     넘기는 길: 관리 화면이 localStorage 이름표(his-class-pv-set:<번호> · 가득 차면 IndexedDB his-class-pv · class-put.js pvLabPut)에 초안을 적고
       class.html?preview=set-<번호> 를 엶 → 바깥이 선생님 세션을 확인한 뒤 이름표를 이 탭 sessionStorage 로 옮기고 원본은 바로 지움(setTakeA)
       (새로 고침 = 이 탭 사본 · «닫기» = 사본 지움 · 탭을 닫으면 브라우저가 지움 · 남은 것은 관리 화면이 열 때 거둠)
     안쪽 서버 = 이 창 메모리(setSrv): class-setup.sql 의 lec_set_home · items · card · test · due · ans 와 lec__set_qs · lec__set_end · lec__set_me 같은 셈
       (class-mock.js 흉내 서버와 같은 줄 · 시험 판은 서버처럼 이 창에서 무작위로 짬 · 문항 수 test_n 규칙 같음) · 녹음은 해 볼 수 있고 올리지 않음 */
  var SET_ID = /^set-[a-z0-9]{6,40}$/;
  var SET_LS = 'his-class-pv-set:';
  var SET_AGE = 600000;   /* 관리 화면이 적은 뒤 10분 안에 안 가져간 이름표는 버림 */
  var SET_KD = { voc: ['w', 'm'], gu: ['e', 't', 'p'], gram: ['s', 'a', 'x', 'p'] };
  var SET_DB = 'his-class-pv', SET_DBS = 'set';   /* 큰 세트: localStorage 가 가득 차면 관리 화면이 여기에 둠(class-put.js pvLabPut 과 같은 이름 · 같은 열쇠) */
  /* 이름표 열쇠 = his-class-pv-set:<번호>(주소 preview=set-<번호> 의 <번호> · 관리 화면 pvLabPut 과 같음) */
  function setKey(id) { return SET_LS + str(id).replace(/^set-/, ''); }
  function setFresh(o) { return isObj(o) && Math.abs(Date.now() - (+o.at || 0)) < SET_AGE; }
  /* 이름표 가져오기: 이 탭 사본(새로 고침) → 없으면 localStorage 이름표를 이 탭으로 옮기고 지움 · 읽기 · 쓰기 모두 try */
  function setTake(id) {
    var k = setKey(id), raw = null, o = null, ss = true;
    try { raw = w.sessionStorage.getItem(k); } catch (e) { raw = null; }
    if (!raw) {
      ss = false;
      try { raw = w.localStorage.getItem(k); } catch (e1) { raw = null; }
      try { w.localStorage.removeItem(k); } catch (e2) { /* 없음 */ }
    }
    try { o = raw ? JSON.parse(raw) : null; } catch (e3) { o = null; }
    if (!isObj(o) || (!ss && !setFresh(o))) return null;
    if (!ss) { try { w.sessionStorage.setItem(k, raw); } catch (e4) { /* 못 적으면 새로 고침 때 다시 열어야 함 */ } }
    return o;
  }
  /* IndexedDB 이름표를 꺼내며 지움(한 묶음 · 꺼낸 글 또는 null) · 못 열면(사생활 창 따위) null · 5초 넘게 답이 없어도 null.
     5초가 지나 포기한 뒤에는 지우지 않음(늦게 열리면 그냥 닫음 · 묶음이 아직이면 되돌림(abort) → 이름표는 그대로 · 10분 뒤 관리 화면이 거둠) */
  function idbTake(k, cb) {
    var done = false, rq, got = null, tx = null;
    function end(v) { if (done) return; done = true; cb(v); }
    try { if (!w.indexedDB) { end(null); return; } rq = w.indexedDB.open(SET_DB, 1); } catch (e) { end(null); return; }
    rq.onupgradeneeded = function () {
      try { var db = rq.result; if (!db.objectStoreNames.contains(SET_DBS)) db.createObjectStore(SET_DBS); } catch (e1) { /* 없음 */ }
    };
    rq.onerror = function () { end(null); };
    rq.onblocked = function () { end(null); };
    rq.onsuccess = function () {
      var db = null, st, g;
      try { db = rq.result; } catch (e0) { db = null; }
      if (done || !db) { try { if (db) db.close(); } catch (e7) { /* 없음 */ } end(null); return; }
      try {
        tx = db.transaction(SET_DBS, 'readwrite');
        st = tx.objectStore(SET_DBS);
        g = st.get(k);
        g.onsuccess = function () {
          try { got = typeof g.result === 'string' ? g.result : null; } catch (e2) { got = null; }
          if (got && !done) { try { st['delete'](k); } catch (e8) { /* 없음 */ } }
        };
      } catch (e3) {
        try { db.close(); } catch (e4) { /* 없음 */ }
        end(null);
        return;
      }
      tx.oncomplete = function () { try { db.close(); } catch (e5) { /* 없음 */ } end(got); };
      tx.onerror = tx.onabort = function () { try { db.close(); } catch (e6) { /* 없음 */ } end(null); };
    };
    setTimeout(function () {
      if (done) return;
      try { if (tx) tx.abort(); } catch (e9) { /* 이미 끝남 */ }
      end(null);
    }, 5000);
  }
  /* IndexedDB 이름표 지우기(닫기 · 선생님 세션 아님 · 꺼내기 전에 떠남) · 답을 기다리지 않음 */
  function idbDel(k) {
    var rq;
    try { if (!w.indexedDB) return; rq = w.indexedDB.open(SET_DB, 1); } catch (e) { return; }
    rq.onupgradeneeded = function () {
      try { var db = rq.result; if (!db.objectStoreNames.contains(SET_DBS)) db.createObjectStore(SET_DBS); } catch (e1) { /* 없음 */ }
    };
    rq.onsuccess = function () {
      var db = null, tx;
      try {
        db = rq.result;
        tx = db.transaction(SET_DBS, 'readwrite');
        tx.objectStore(SET_DBS)['delete'](k);
        tx.oncomplete = tx.onerror = tx.onabort = function () { try { db.close(); } catch (e2) { /* 없음 */ } };
      } catch (e3) { try { if (db) db.close(); } catch (e4) { /* 없음 */ } }
    };
  }
  /* 이름표 가져오기(바깥 · 차례대로): 이 탭 사본 → localStorage → IndexedDB(큰 세트 · 꺼내며 지움 · 10분 · 이 탭 사본으로).
     IndexedDB 에 없으면 0.4초 뒤 한 번 더(관리 화면 쓰기가 늦게 닿는 브라우저) */
  function setTakeA(id, cb, again) {
    var o, k = setKey(id);
    if (!SET_ID.test(str(id))) { cb(null); return; }   /* 번호 없는 주소(오른쪽 클릭 «새 탭에서 열기» 따위) = «미리 볼 세트가 없어요» */
    o = setTake(id);
    if (o) { cb(o); return; }
    idbTake(k, function (raw) {
      var x = null;
      if (!raw && !again) { setTimeout(function () { setTakeA(id, cb, true); }, 400); return; }
      try { x = raw ? JSON.parse(raw) : null; } catch (e) { x = null; }
      if (!setFresh(x)) { cb(null); return; }
      try { w.sessionStorage.setItem(k, raw); } catch (e1) { /* 못 적으면 새로 고침 때 다시 열어야 함 */ }
      cb(x);
    });
  }
  function setDrop(id) {
    try { w.sessionStorage.removeItem(setKey(id)); } catch (e) { /* 없음 */ }
    try { w.localStorage.removeItem(setKey(id)); } catch (e1) { /* 없음 */ }
    if (SET_ID.test(str(id))) idbDel(setKey(id));   /* 큰 세트 · 같은 창에서 IndexedDB 로 넘긴 것도 */
  }
  /* 이름표 → 미리 보기 자료(세트 40개까지 · 칸 글만 · 열쇠 겹침 뺌) ·
     구문 녹음 문장(pick · §8-252) = 올린 문장 전부 · 스피킹 문장 수(rec_n)를 정했으면 서버와 같은 셈(L.setRk · 진짜 세트 id 는 이름표 sid) ·
     아직 저장하지 않은 세트는 id 가 없어 미리 보기 id 로 고름(고르는 문장은 저장한 뒤와 다를 수 있고 수는 같음) */
  function setBuild(L, o, id) {
    var sets = [], a = isObj(o) && isArr(o.sets) ? o.sets : [], t = L.isoDay(), i, j, q, s, it, its, x, f, pk, seen, pid;
    for (i = 0; i < a.length && sets.length < 40; i += 1) {
      s = a[i];
      if (!isObj(s) || !has(SET_KD, str(s.kind)) || !isArr(s.items)) continue;
      f = SET_KD[s.kind]; its = []; seen = {};
      for (j = 0; j < s.items.length; j += 1) {
        it = s.items[j];
        if (!isObj(it) || !str(it.k) || has(seen, '#' + str(it.k))) continue;
        x = { k: str(it.k), n: str(it.n) };
        for (q = 0; q < f.length; q += 1) x[f[q]] = str(it[f[q]]);
        if (s.kind === 'voc' && str(it.ex)) x.ex = str(it.ex);   /* 예문(SP1 12-29) */
        seen['#' + x.k] = 1;
        its.push(x);
      }
      if (!its.length) continue;
      pid = 'pv' + (sets.length + 1);
      pk = L.setRk(str(s.sid) || pid, s.kind, its, typeof s.rec_n === 'number' && isFinite(s.rec_n) ? s.rec_n : null);
      sets.push({ id: pid, kind: s.kind, title: str(s.title) || '제목 없음', n: its.length, items: its, pick: pk,
                  test_n: typeof s.test_n === 'number' && isFinite(s.test_n) ? s.test_n : null,
                  pass_pc: s.kind !== 'gu' && s.pass_pc >= 70 && s.pass_pc <= 100 ? s.pass_pc : null, ans_t: s.kind !== 'gu' && s.ans_t >= 1 && s.ans_t <= 3 ? s.ans_t : null,
                  on: /^\d{4}-\d{2}-\d{2}$/.test(str(s.on)) ? str(s.on) : t });
    }
    if (!sets.length) return null;
    return {
      ok: true, id: id, set: true, title: sets[0].title, cname: str(o.cname), chip: o.hide ? '학생에게 아직 안 보여요' : '',
      sets: sets, lectures: [], paper: { ok: true, items: [] }, pdf: { ok: true, items: [] }, rng: null
    };
  }
  /* 메모리 서버(학생 한 명 · 이 창이 닫히면 사라짐) · 답은 늘 새 객체(화면이 고쳐도 서버 값은 그대로) */
  function setSrv(L, sets) {
    var PG = {}, T = [], RC = {}, RN = { day: '', n: 0 }, seq = 0;
    function day() { return L.isoDay(); }
    function nowIso() { return new Date(L.now()).toISOString(); }
    function find(id) { var i; for (i = 0; i < sets.length; i += 1) { if (sets[i].id === str(id)) return sets[i]; } return null; }
    function prog(s) { if (!has(PG, s.id)) PG[s.id] = { cards: {}, kn: [], tn: 0, f1: null, last_sc: null, best: 0, pass_at: null, sv_day: '', sv_n: 0 }; return PG[s.id]; }
    function keys(s) { var o = [], i; for (i = 0; i < s.items.length; i += 1) o.push(s.items[i].k); return o; }
    function card(p, k) { return p && isObj(p.cards) && has(p.cards, k) ? p.cards[k] : undefined; }
    function knN(p, ks) { var n = 0, i; for (i = 0; p && i < p.kn.length; i += 1) { if (ks.indexOf(p.kn[i]) >= 0) n += 1; } return n; }
    function tries(s) { return T.filter(function (t) { return t.set_id === s.id; }); }
    function openTry(pred) { var b = null, i; for (i = 0; i < T.length; i += 1) { if (T[i].done_at == null && pred(T[i])) b = T[i]; } return b; }
    function busy(s) { return !!s && !!openTry(function (t) { return t.set_id === s.id && (t.kind === 'test' || t.kind === 'drill'); }); }
    function cps(v) { return str(v).replace(/[\uD800-\uDBFF][\uDC00-\uDFFF]/g, '_').length; }
    function shuf(a) { var i, j, x; for (i = a.length - 1; i > 0; i -= 1) { j = Math.floor(Math.random() * (i + 1)); x = a[i]; a[i] = a[j]; a[j] = x; } return a; }
    /* lec__set_me */
    function me(s) {
      var p = PG[s.id] || null, ks = keys(s), d = day(), seen = 0, known = 0, said = 0, spk = 0, due = 0, open = -1, vday = 0, i, c, t, tr, test, recs, r;
      for (i = 0; i < ks.length; i += 1) {
        c = card(p, ks[i]);
        if (!isObj(c)) continue;
        if (str(c.s) === '1') seen += 1;
        if (L.setMemo(c)) known += 1;
        if (str(c.g) === '1') said += 1;
        if (str(c.v) === '1') spk += 1;
        if (str(c.z) !== '') due += 1;
      }
      tr = tries(s);
      for (i = 0; i < tr.length; i += 1) {
        t = tr[i];
        if (t.done_at == null) open = Math.max(open, t.got);
        if (t.day === d && (t.kind === 'test' || t.kind === 'drill')) vday += 1;
      }
      test = p && p.pass_at != null ? 'pass' : (open >= 0 ? 'open' : (p && p.tn > 0 ? 'fail' : 'none'));
      if (s.kind === 'voc') {
        return { seen: seen, known: known, due: due, test: test, tn: p ? p.tn : 0, kn: knN(p, ks), best: p ? p.best : 0,
                 f1: p ? p.f1 : null, left: Math.max(0, 5 - vday), got: Math.max(open, 0) };
      }
      if (s.kind === 'gram') {
        return { due: due, test: test, tn: p ? p.tn : 0, best: p ? p.best : 0, f1: p ? p.f1 : null, last_sc: p ? p.last_sc : null,
                 next: p && p.pass_at != null ? 'pass' : (open < 0 && vday > 0 ? 'tomorrow' : 'now'), got: Math.max(open, 0) };
      }
      recs = [];
      for (i = 0; i < s.pick.length; i += 1) {
        r = RC[s.id] && RC[s.id][s.pick[i]];
        recs.push({ k: s.pick[i], st: r ? 'sent' : '', why: 0, at: r ? r.at : null });   /* 원장님이 듣지 않으니 «냈어요»까지 */
      }
      return { seen: seen, said: said, spk: spk, recs: recs };
    }
    /* 쌓인 오답 수(보이는 단어 · 문법 세트) */
    function dueN() {
      var n = 0, now = 0, d = day(), i, j, s, p, c;
      for (i = 0; i < sets.length; i += 1) {
        s = sets[i]; p = PG[s.id];
        if ((s.kind !== 'voc' && s.kind !== 'gram') || !p) continue;
        for (j = 0; j < s.items.length; j += 1) {
          c = card(p, s.items[j].k);
          if (!isObj(c) || str(c.z) === '') continue;
          n += 1;
          if (L.setDueOn(c, d) && !busy(s)) now += 1;
        }
      }
      return { n: n, now: now };
    }
    /* 2판 T1(§8-251 · 서버 lec_set_test · 흉내 서버와 같은 셈): 시험 문항 수를 정한 세트 = 지난 판(끝난 시험 · 드릴 가운데 맨 나중)에서
       첫 답이 틀린 열쇠(열쇠 없는 칸 뺌) · 미리 보기엔 고침 줄이 없음 · 처음 판은 빈 목록 = 예전과 같은 뽑기 */
    function firstWrong(s, tq) {
      var prev = null, out = [], i, an;
      if (tq === null) return out;
      for (i = 0; i < T.length; i += 1) {
        if (T[i].set_id === s.id && (T[i].kind === 'test' || T[i].kind === 'drill') && T[i].done_at != null) prev = T[i];
      }
      for (i = 0; prev && i < prev.qs.length; i += 1) {
        an = prev.ans[i];
        if (isObj(an) && an.r === false && prev.qs[i].k != null && out.indexOf(str(prev.qs[i].k)) < 0) out.push(str(prev.qs[i].k));
      }
      return out;
    }
    /* lec__set_qs: 한 판(정답 a · 해설 x · 포인트 pt · 열쇠 k 는 이 메모리에만) · 시험 문항 수(test_n) = 전체에서 그 수만큼 새로 뽑음 ·
       2판(lec__set_qs2): first 가 있으면 그 문항 먼저(열쇠 없는 문항은 맨 뒤) · 흉내 서버 sQs 와 같은 차례로 난수를 씀 */
    function qs(s, kn, retake, first) {
      var out = [], tq = L.setTq(s.n, s.test_n), plan, i, j, it, f, o, idx, fw;
      first = tq !== null && first && first.length ? first : [];
      if (s.kind === 'gram') {
        plan = shuf(s.items.slice());
        if (first.length) {
          fw = plan.filter(function (x) { return x.k != null && first.indexOf(str(x.k)) >= 0; });
          plan = shuf(fw.concat(plan.filter(function (x) { return x.k != null && first.indexOf(str(x.k)) < 0; }),
                                plan.filter(function (x) { return x.k == null; })).slice(0, tq));
        }
        if (tq !== null) plan = plan.slice(0, tq);
        for (i = 0; i < plan.length; i += 1) {
          it = plan[i]; o = L.setOpts(it.s);
          out.push({ k: it.k, f: o ? 'c' : 'r', p: str(it.s), o: o, a: str(it.a), x: str(it.x), pt: str(it.p) });
        }
        return out;
      }
      plan = tq !== null ? (L.setDrawFirst ? L.setDrawFirst(s.items, tq, first) : L.setDraw(s.items, tq)) : (retake ? L.setRetake(s.items, kn) : L.setFirst(s.items));
      for (i = 0; i < plan.length; i += 1) {
        idx = -1;
        for (j = 0; j < s.items.length; j += 1) { if (s.items[j].k === plan[i].k) { idx = j; break; } }
        if (idx < 0) continue;
        it = s.items[idx]; f = plan[i].f; o = null;
        if (f === 'c') { o = L.setChoices(s.items, idx); if (!o) f = 'w'; }
        out.push({ k: plan[i].k, f: f, p: f === 'c' ? str(it.w) : str(it.m), o: o, a: f === 'c' ? str(it.m) : str(it.w), x: '', pt: '' });
      }
      return out;
    }
    function newTry(sid, kind, q, drawn) {
      var t = { id: 'pvt' + (seq += 1), set_id: sid, kind: kind, day: day(), n: q.length, qs: q, ans: [], got: 0, sc: 0, done_at: null, drawn: !!drawn }, i;
      for (i = 0; i < q.length; i += 1) t.ans.push(null);
      T.push(t);
      return t;
    }
    /* lec__set_view: 정답 · 해설 · 열쇠 뺀 판 + 이미 낸 답 */
    function view(t, head) {
      var o = { ok: true, 'try': t.id, kind: t.kind, n: t.n }, q = [], done = [], k, i, x;
      for (k in head) { if (has(head, k)) o[k] = head[k]; }
      for (i = 0; i < t.qs.length; i += 1) {
        x = t.qs[i];
        q.push(t.kind === 'due' ? { f: x.f, p: x.p, o: x.o == null ? null : x.o, kd: x.kd, t: x.t } : { f: x.f, p: x.p, o: x.o == null ? null : x.o });
      }
      for (i = 0; i < t.ans.length; i += 1) {
        x = t.ans[i];
        if (isObj(x)) done.push({ i: i, v: x.v, r: !!x.r, a: t.qs[i].a, x: str(t.qs[i].x), pt: str(t.qs[i].pt) });
      }
      o.q = q; o.done = done;
      return o;
    }
    /* lec__set_end */
    function end(t) {
      var s, p, tot, need, kn = 0, pass, cnt, next, out = 0, res, i, q, c;
      if (t.done_at == null) return null;
      if (t.kind === 'due') {
        for (i = 0; i < t.qs.length; i += 1) {
          q = t.qs[i]; c = card(PG[q.s], q.k);
          if (PG[q.s] && (!isObj(c) || str(c.z) === '')) out += 1;
        }
        return { sc: t.sc, n: t.n, total: t.n, need: 0, kn: 0, pass: false, ever: t.n - t.sc, f1: null, next: 'none', out: out, due: dueN().n };
      }
      s = find(t.set_id); p = s ? PG[s.id] : null;
      tot = t.drawn ? t.n : (s ? s.n : t.n);
      if (t.kind === 'test') {
        need = L.setNeed(tot, s ? s.pass_pc : null);
        kn = s ? knN(p, keys(s)) : 0;
        pass = !!p && p.pass_at != null;
        cnt = T.filter(function (x) { return x.set_id === t.set_id && x.kind === 'test' && x.day === day(); }).length;
        next = pass ? 'pass' : (cnt < 5 ? 'retake' : 'tomorrow');
      } else {
        need = L.setNeed(t.n, s ? s.pass_pc : null);
        pass = t.sc >= need;
        next = pass ? 'pass' : 'tomorrow';
      }
      res = { sc: t.sc, n: t.n, total: tot, need: need, kn: kn, pass: pass, ever: t.n - t.sc, f1: p ? p.f1 : null, next: next };
      if (t.drawn) { res.draw = true; res.all = s ? s.n : t.n; }
      return res;
    }
    /* 통과 기준 · 답 시간은 정한 세트만 칸이 있음(서버와 같음 · SP1 12-29) */
    function passOut(o, s) {
      if (s.pass_pc != null) o.pass_pc = s.pass_pc;
      if (s.ans_t != null) o.ans_t = s.ans_t;
      return o;
    }
    return {
      /* lec_set_home */
      home: function () {
        var out = [], i, s, tq, o;
        for (i = 0; i < sets.length; i += 1) {
          s = sets[i];
          tq = (s.kind === 'voc' || s.kind === 'gram') ? L.setTq(s.n, s.test_n) : null;
          o = { id: s.id, kind: s.kind, title: s.title, n: s.n, need: L.setNeed(tq !== null ? tq : s.n, s.pass_pc), on: s.on, pick: s.pick.length, me: me(s) };
          if (tq !== null) o.test_n = tq;
          out.push(passOut(o, s));
        }
        return json({ ok: true, today: day(), agree: true, sets: out, due: dueN(), rec: { ok: true } });
      },
      /* lec_set_items */
      items: function (id) {
        var s = find(id), p, out = [], i, it, x;
        if (!s) return { ok: false, err: 'none' };
        if (s.kind === 'gram') return { ok: false, err: 'kind' };
        if (s.kind === 'voc' && openTry(function (t) { return t.set_id === s.id && t.kind === 'test'; })) return { ok: false, err: 'testing' };
        p = PG[s.id];
        for (i = 0; i < s.items.length; i += 1) {
          it = s.items[i];
          x = s.kind === 'voc' ? { k: it.k, n: it.n, w: it.w, m: it.m } : { k: it.k, n: it.n, e: it.e, t: it.t, p: it.p };
          if (it.ex) x.ex = it.ex;
          out.push(x);
        }
        if (s.kind === 'voc') return json({ ok: true, id: s.id, kind: s.kind, title: s.title, n: s.n, items: out, cards: p ? p.cards : {} });
        x = me(s);
        return json({ ok: true, id: s.id, kind: s.kind, title: s.title, n: s.n, items: out, pick: s.pick, cards: p ? p.cards : {}, recs: x.recs, rec: { ok: true } });
      },
      /* lec_set_card: 외우기(0 · 1) · 따라 말하기(0 · 1 · 2 = 말해서 확인) · 한 번에 40장 · 하루 200번 */
      card: function (id, m) {
        var s = find(id), d = day(), n = 0, bad = false, kk, p, c, ks, x;
        if (!s) return { ok: false, err: 'none' };
        if (s.kind === 'gram') return { ok: false, err: 'kind' };
        try { if (!isObj(m) || JSON.stringify(m).length > 4096) return { ok: false, err: 'input' }; } catch (e) { return { ok: false, err: 'input' }; }
        for (kk in m) {
          if (!has(m, kk)) continue;
          n += 1;
          if (m[kk] !== 0 && m[kk] !== 1 && !(s.kind === 'gu' && m[kk] === 2)) bad = true;
        }
        if (n > 40 || bad) return { ok: false, err: 'input' };
        p = prog(s);
        if (p.sv_day === d && p.sv_n >= 200) return { ok: false, err: 'limit' };
        ks = keys(s); c = json(p.cards);
        for (kk in m) {
          if (!has(m, kk) || ks.indexOf(kk) < 0) continue;
          c[kk] = L.setMark(c[kk], m[kk] === 1 || m[kk] === 2, s.kind === 'voc' ? 'card' : 'say', d);
          if (m[kk] === 2) c[kk].v = 1;
        }
        p.cards = c;
        p.sv_n = p.sv_day === d ? p.sv_n + 1 : 1;
        p.sv_day = d;
        x = me(s);
        return s.kind === 'voc' ? { ok: true, seen: x.seen, known: x.known } : { ok: true, seen: x.seen, said: x.said };
      },
      /* lec_set_test: 단어 = 하루 5판 · 문법 = 하루 1판 · 시험 문항 수(test_n)면 그 수만큼 새로 뽑은 판 */
      test: function (id) {
        var s = find(id), d = day(), p, kn, t, cnt, q, tq, tot, head;
        if (!s) return { ok: false, err: 'none' };
        if (s.kind === 'gu') return { ok: false, err: 'kind' };
        tq = L.setTq(s.n, s.test_n);
        p = prog(s);
        kn = knN(p, keys(s));
        t = openTry(function (x) { return x.set_id === s.id; });
        if (!t) {
          if (p.pass_at != null) return { ok: false, err: 'pass' };
          if (s.kind === 'voc' && tq === null && p.tn > 0 && kn >= L.setNeed(s.n, s.pass_pc)) {
            p.pass_at = nowIso();
            p.best = Math.max(p.best, Math.floor((kn * 100) / s.n));
            return { ok: false, err: 'pass' };
          }
          cnt = tries(s).filter(function (x) { return x.day === d && (x.kind === 'test' || x.kind === 'drill'); }).length;
          if (s.kind === 'voc' && cnt >= 5) return { ok: false, err: 'limit' };
          if (s.kind === 'gram' && cnt >= 1) return { ok: false, err: 'tomorrow' };
          q = qs(s, p.kn, s.kind === 'voc' && p.tn > 0, firstWrong(s, tq));
          if (!q.length) return { ok: false, err: 'none' };
          t = newTry(s.id, s.kind === 'voc' ? 'test' : 'drill', q, tq !== null);
          p.tn += 1;
        }
        tot = t.drawn ? t.n : s.n;
        head = { set: s.id, title: s.title, total: tot, need: L.setNeed(tot, s.pass_pc), kn: s.kind === 'voc' ? kn : 0, round: p.tn };
        if (t.drawn) { head.draw = true; head.all = s.n; }
        return json(view(t, passOut(head, s)));
      },
      /* lec_set_due: 오늘 쌓인 오답(20문항까지 · 하루 10판) */
      due: function () {
        var d = day(), t = openTry(function (x) { return x.kind === 'due'; }), rows = [], i, j, s, p, it, c, o, q;
        if (!t) {
          if (T.filter(function (x) { return x.kind === 'due' && x.day === d; }).length >= 10) return { ok: false, err: 'limit' };
          for (i = 0; i < sets.length; i += 1) {
            s = sets[i]; p = PG[s.id];
            if ((s.kind !== 'voc' && s.kind !== 'gram') || !p || busy(s)) continue;
            for (j = 0; j < s.items.length; j += 1) {
              it = s.items[j]; c = card(p, it.k);
              if (!L.setDueOn(c, d)) continue;
              o = s.kind === 'voc' ? null : L.setOpts(it.s);
              rows.push({ zz: str(c.z), on: s.on, si: i, o: j, q: { k: it.k, s: s.id, kd: s.kind, t: s.title, f: s.kind === 'voc' ? 'w' : (o ? 'c' : 'r'),
                p: s.kind === 'voc' ? str(it.m) : str(it.s), o: o, a: s.kind === 'voc' ? str(it.w) : str(it.a), x: s.kind === 'voc' ? '' : str(it.x), pt: s.kind === 'voc' ? '' : str(it.p) } });
            }
          }
          rows.sort(function (x, y) {
            if (x.zz !== y.zz) return x.zz < y.zz ? -1 : 1;
            if (x.on !== y.on) return x.on < y.on ? 1 : -1;
            if (x.si !== y.si) return x.si - y.si;
            return x.o - y.o;
          });
          q = rows.slice(0, 20).map(function (x) { return x.q; });
          if (!q.length) return { ok: true, 'try': null, n: 0 };
          t = newTry(null, 'due', q, false);
        }
        return json(view(t, { set: null, title: '쌓인 오답', total: t.n, need: 0, kn: 0, round: 0 }));
      },
      /* lec_set_ans: 첫 답만 점수 · 카드 표시 · 판 끝이면 첫 점수 · 최고 · 통과 */
      ans: function (tid, i, v) {
        var t = null, d = day(), now = nowIso(), q, an, r, s, p, kn, j;
        for (j = 0; j < T.length; j += 1) { if (T[j].id === str(tid)) t = T[j]; }
        if (!t) return { ok: false, err: 'try' };
        if (typeof i !== 'number' || Math.floor(i) !== i || i < 0 || i >= t.n || v == null || str(v).replace(/^\s+|\s+$/g, '') === '' || cps(v) > 200) return { ok: false, err: 'input' };
        q = t.qs[i]; an = t.ans[i];
        if (isObj(an)) return json({ ok: true, i: i, r: !!an.r, a: q.a, x: str(q.x), pt: str(q.pt), again: true, left: t.n - t.got, end: end(t) });
        if (t.done_at != null) return { ok: false, err: 'done' };
        if (t.kind === 'due' && busy(find(q.s))) return { ok: false, err: 'testing' };
        r = q.f === 'c' ? L.setNorm(v) === L.setNorm(q.a) : L.setMatch(v, q.a);
        t.ans[i] = { v: str(v), r: r };
        t.got += 1;
        if (r) t.sc += 1;
        t.done_at = t.got >= t.n ? now : null;
        p = PG[t.kind === 'due' ? q.s : t.set_id] || null;
        if (p) {
          p.cards = json(p.cards);
          p.cards[q.k] = L.setMark(p.cards[q.k], r, t.kind, d);
          if (t.kind === 'test') {
            if (r) { if (p.kn.indexOf(q.k) < 0) p.kn.push(q.k); }
            else p.kn = p.kn.filter(function (x) { return x !== q.k; });
          }
        }
        if (t.done_at != null && t.kind !== 'due') {
          s = find(t.set_id); p = s ? PG[s.id] : null;
          if (p && s) {
            kn = knN(p, keys(s));
            if (p.f1 == null) p.f1 = Math.floor((t.sc * 100) / t.n);
            p.last_sc = t.sc;
            p.best = Math.max(p.best, t.kind === 'test' && !t.drawn ? Math.floor((kn * 100) / Math.max(s.n, 1)) : Math.floor((t.sc * 100) / t.n));
            if (p.pass_at == null && (t.kind === 'test' && !t.drawn ? kn >= L.setNeed(s.n, s.pass_pc) : t.sc >= L.setNeed(t.n, s.pass_pc))) p.pass_at = now;
          }
        }
        return json({ ok: true, i: i, r: r, a: q.a, x: str(q.x), pt: str(q.pt), again: false, left: t.n - t.got, end: end(t) });
      },
      /* 녹음 내기(lec_rec_begin 의 거름 · 내기마다 한 번 · 하루 400번) = 올리지 않고 이 메모리에 «냈어요»만 · 소리는 이 창의 화면이 들고 있다가 버림 */
      rec: function (id, k, size, ms) {
        var s = find(id), d = day();
        if (!s || s.kind !== 'gu') return { ok: false, err: 'none' };
        if (s.pick.indexOf(str(k)) < 0) return { ok: false, err: 'pick' };
        if (!(size >= 1 && size <= 1048576) || !(ms >= 0 && ms <= 46000)) return { ok: false, err: 'size' };
        if (RN.day !== d) { RN.day = d; RN.n = 0; }
        if (RN.n >= 400) return { ok: false, err: 'limit' };
        RN.n += 1;
        if (!has(RC, s.id)) RC[s.id] = {};
        RC[s.id][str(k)] = { at: nowIso(), day: d };
        return { ok: true };
      }
    };
  }

  /* ================================================================ 바깥: 띠 · 기기 틀 */
  var SHELL_CSS =
    'html.pvs,html.pvs body{height:100%;overflow:hidden;background:#E6E2D7}' +
    'html.pvs #app{display:none}' +
    '.pvb{position:fixed;left:0;right:0;top:0;height:44px;z-index:10;display:flex;align-items:center;gap:12px;padding:0 8px 0 16px;background:#1E2420;color:#F4ECD7;font-size:14px;line-height:20px;white-space:nowrap}' +
    '.pvt{display:flex;align-items:center;gap:10px;flex:1 1 auto;min-width:0;overflow:hidden}' +
    '.pvt b{flex:0 0 auto;font-weight:700}' +
    '.pvs2{flex:0 1 auto;min-width:0;overflow:hidden;text-overflow:ellipsis;font-size:12px;color:#B8B4A6}' +
    '.pvc{flex:0 1 auto;min-width:0;overflow:hidden;text-overflow:ellipsis;font-size:12px;font-weight:700;line-height:18px;border-radius:999px;padding:1px 10px;background:#FBF0C9;color:#7A5410}' +
    '.pvc.end{background:#EFEDE5;color:#57534A}' +
    '.pvg{flex:0 0 auto;display:flex;padding:3px;border-radius:999px;background:#343B36}' +
    '.pvb button{position:relative;border:0;margin:0;font:inherit;font-weight:700;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
    '.pvb button:after{content:"";position:absolute;left:0;right:0;top:-8px;bottom:-8px}' +
    '.pvb button:focus-visible{outline:2px solid #E9C46A;outline-offset:2px}' +
    '.pvg button{min-width:44px;height:28px;padding:0 14px;border-radius:999px;background:transparent;color:#F4ECD7;font-size:13px}' +
    '.pvg button[aria-pressed=true]{background:#F4ECD7;color:#0C4631}' +
    '.pvr{flex:0 0 auto;height:28px;padding:0 12px;border-radius:999px;background:transparent;color:#F4ECD7;font-size:13px;box-shadow:inset 0 0 0 1px #5A635C}' +
    '.pvx{flex:0 0 auto;display:inline-flex;align-items:center;gap:4px;height:28px;padding:0 10px;border-radius:999px;background:transparent;color:#F4ECD7;font-size:14px}' +
    '.pvx svg{width:16px;height:16px}' +
    '.pvx:hover,.pvr:hover{background:#343B36}' +
    '.pvb.nar .pvg,.pvb.nar .pvr{display:none}' +
    /* 좁은 창(1000 아래): 높이 44 그대로 · 1줄 = 제목 + 칩 · 2줄 = 반 · 기록 안내(긴 반 이름은 말줄임) */
    '.pvb.nar .pvt{flex-wrap:wrap;align-content:center;row-gap:0;column-gap:6px}' +
    '.pvb.nar .pvt b{line-height:18px}' +
    '.pvb.nar .pvc{order:1;flex:1 1 0;max-width:max-content;line-height:14px;padding:1px 8px}' +
    '.pvb.nar .pvs2{order:2;flex:0 0 100%;line-height:16px}' +
    /* 폰 폭(480 아래): «닫기» 글자를 숨기고 × 만(aria-label · 누르는 곳 44×44) → 칩이 잘리지 않게 */
    '@media (max-width:479px){.pvb.nar{gap:6px}.pvb.nar .pvx{width:44px;padding:0;justify-content:center}.pvb.nar .pvx span{display:none}}' +
    '.pvst{position:fixed;left:0;right:0;top:44px;bottom:0;overflow:hidden;background:#E6E2D7}' +
    '.pvd{position:absolute;left:0;top:0;transform-origin:0 0;background:#141614;box-shadow:0 18px 48px rgba(20,22,20,.22)}' +
    '.pvf{position:absolute;left:0;top:0;border:0;margin:0;display:block;transform-origin:0 0;background:#F4ECD7}' +
    '.pvcap{position:absolute;left:0;right:0;margin:0;text-align:center;font-size:12px;line-height:18px;color:#57534A}' +
    '.pvm{position:absolute;left:16px;right:16px;top:38%;text-align:center;font-size:15px;line-height:22px;color:#3A3F3B}' +
    '.pvm button{margin-top:14px;min-height:44px;padding:0 20px;border:1px solid #CBBF9A;border-radius:12px;background:#FFFDF7;color:#0C4631;font:inherit;font-weight:700;cursor:pointer}' +
    '[hidden]{display:none !important}';

  function shellStart(id) {
    var demo = flag('demo'), L = w.Lec, isSet = /^set-/.test(id);   /* set- 로 시작 = 세트 미리 보기(번호가 틀리면 «미리 볼 세트가 없어요» · 강의 길로 가지 않음) */
    /* 세트 미리 보기: 자료 = 관리 화면이 넘긴 이름표(서버 읽기 없음) · 선생님 세션이 아니면 이름표를 지우고 보통 학생 화면 */
    function setLoad(cb) { setTakeA(id, function (o) { cb({ label: o }); }); }
    function bye() { if (isSet) setDrop(id); plain(); }
    if (!L) { bye(); return; }
    if (demo && isSet) { shell(id, true, setLoad); return; }
    if (demo) {
      var M = w.LecMock, db = null;
      try { db = M && typeof M.db === 'function' ? M.db() : null; } catch (e0) { db = null; }
      if (!db) { plain(); return; }
      shell(id, true, function (cb) {
        var ap = isObj(db.app) ? db.app : {}, rows = [];
        ['main', 'pt-etc'].forEach(function (k) {
          var a = ap[k];
          if (isObj(a)) rows.push({ id: k, es: nz(a.examSchool), eg: nz(a.examSchoolG), nat: nz(a.examNat), sn: nz(a.suneung), dd: nz(a.examDday) });
        });
        cb({ lectures: db.lecture || [], classes: db.classes || [], ex: { rows: rows, range: isArr(db.range) ? db.range : [] } });
      }, function (q, cb) {   /* PVN: 연습 서버의 선생님 함수(서버 답과 같은 꼴) */
        nwTake(M && M.staff && typeof M.staff.rpc === 'function' ? function () { return M.staff.rpc('lec_feed_pv', { p_cls: q.cls, p_sch: q.sch }); } : null, cb);
      }, function (q, cb) {
        hkAsk(M && M.staff && typeof M.staff.rpc === 'function' ? function () { return M.staff.rpc('lec_hk_cls', { p_cls: q.cls, p_dk: L.isoDay() }); } : null, cb);
      });
      return;
    }
    if (!w.supabase || !w.supabase.createClient) { bye(); return; }
    var sb = null;
    try { sb = w.supabase.createClient(L.SUPA_URL, L.SUPA_KEY); } catch (e1) { bye(); return; }
    sb.auth.getSession().then(function (r) {
      var ses = r && r.data ? r.data.session : null, em = ses && ses.user ? str(ses.user.email).toLowerCase() : '';
      if (!/@his\.kr$/.test(em)) { bye(); return; }   /* 선생님 세션이 아님 = 미리 보기 흔적 없이 보통 학생 화면 */
      shell(id, false, isSet ? setLoad : function (cb) { realLoad(sb, cb); }, isSet ? null : function (q, cb) {
        nwTake(function () { return sb.rpc('lec_feed_pv', { p_cls: q.cls, p_sch: q.sch }, { get: true }).then(function (r) { return r && !r.error ? r.data : null; }); }, cb);
      }, isSet ? null : function (q, cb) {
        hkAsk(function () { return sb.rpc('lec_hk_cls', { p_cls: q.cls, p_dk: L.isoDay() }).then(function (r) { return r && !r.error ? r.data : null; }); }, cb);
      });
    }, bye);
  }
  /* PVN(12-14 · §8-277): 미리 보기 소식 = 선생님 함수 lec_feed_pv 한 번(읽기만 · GET) · 학원이 올린 공지 · 블로그 글 가운데 미리 보는 반 · 학교 학생이 받을 것
     답이 {ok:true} 가 아니거나(옛 서버 404 · 권한 · 속 오류) 4초 안에 안 오면 null = 전처럼 소식 없음(학생 화면 코드는 그대로 꺼짐으로 그림)
     n · nid · b 칸은 서버 답 그대로 넘김(꺼짐 = null 그대로 · 학생 lec_feed_me 와 같은 뜻) · np 는 늘 0(알림 카드 없음) */
  function nwTake(call, cb) {
    var done = false, t = 0;
    function end(v) { if (done) return; done = true; if (t) clearTimeout(t); cb(v); }
    function pick(d) {
      if (!isObj(d) || d.ok !== true || !has(d, 'n') || !has(d, 'b')) { end(null); return; }
      end({ n: isArr(d.n) ? d.n : null, nid: isArr(d.nid) ? d.nid : null, un: d.un > 0 ? d.un | 0 : 0, b: isArr(d.b) ? d.b : null });
    }
    if (!call) { end(null); return; }
    t = setTimeout(function () { end(null); }, 4000);
    try { call().then(pick, function () { end(null); }); } catch (e) { end(null); }
  }
  /* HK1(12-20): 과제 칸이 이 반에 켜졌나 = 선생님 함수 lec_hk_cls 의 on(읽기만) · 답 없음 · 옛 서버 · 4초 = 꺼짐(미리 보기에도 칸 없음) */
  function hkAsk(call, cb) {
    var done = false, t = 0;
    function end(d0) { if (done) return; done = true; if (t) clearTimeout(t); cb(isObj(d0) && d0.ok === true && d0.on === true ? 1 : 0); }
    if (!call) { end(null); return; }
    t = setTimeout(function () { end(null); }, 4000);
    try { call().then(end, function () { end(null); }); } catch (e) { end(null); }
  }
  /* lec_lecture 전부(1000줄씩 · 선생님 화면과 같음) + 히즈북스 반 이름 · 읽기만(GET)
     D1(11-19) 학생 홈 시험 카드: 반 학생(명단 거름 · 학교 · 학년 칸만 남김) · 학교 시험 일정 두 줄(main · pt-etc) · 범위 줄(lec_range_staff) ·
     일정이나 범위를 못 읽으면 시험 카드만 없음(미리 보기는 열림) */
  function realLoad(sb, cb) {
    var all = [], size = 1000, out = [], ex = { rows: null, range: null };
    function fail() { cb(null); }
    function done() { cb({ lectures: all, classes: out, ex: ex.rows && ex.range ? ex : null }); }
    function page(from) {
      sb.from('lec_lecture').select('*').order('created_at', { ascending: true }).order('id', { ascending: true }).range(from, from + size - 1).then(function (r) {
        if (!r || r.error) { fail(); return; }
        var a = r.data || [];
        all = all.concat(a);
        if (a.length === size) page(from + size); else cls();
      }, fail);
    }
    function lean(s) {   /* 학생 칸 중 명단 거름 · 학교 · 학년만(연락처 따위는 안 들고 있음) */
      if (!isObj(s)) return null;
      var o = { id: nz(s.id), name: nz(s.name), withdrawn: nz(s.withdrawn), pending: nz(s.pending), grade: nz(s.grade), school: nz(s.school) };
      if (isObj(s.intake)) o.intake = { grade: nz(s.intake.grade), school: nz(s.intake.school) };
      return o;
    }
    function cls() {
      sb.from('app_state').select('classes:data->classes').eq('id', 'main').then(function (r) {
        var row = r && !r.error && r.data ? r.data[0] : null, c = row && isArr(row.classes) ? row.classes : [], i, j, st;
        for (i = 0; i < c.length; i += 1) {
          if (!c[i] || c[i].id == null) continue;
          st = [];
          for (j = 0; isArr(c[i].students) && j < c[i].students.length; j += 1) st.push(lean(c[i].students[j]));
          out.push({ id: c[i].id, name: str(c[i].name), students: st });   /* 반 이름 + 학생(학교 · 학년) */
        }
        exams();
      }, exams);
    }
    function exams() {
      try {
        sb.from('app_state').select('id, es:data->examSchool, eg:data->examSchoolG, nat:data->examNat, sn:data->suneung, dd:data->examDday')
          .in('id', ['pt-etc', 'main']).then(function (r) {
          if (r && !r.error && isArr(r.data)) ex.rows = r.data;
          range();
        }, range);
      } catch (e) { range(); }
    }
    function range() {
      try {
        sb.rpc('lec_range_staff', {}, { get: true }).then(function (r) {
          var d = r && !r.error ? r.data : null;
          if (isObj(d) && d.ok && isArr(d.items)) ex.range = d.items;
          done();
        }, done);
      } catch (e) { done(); }
    }
    page(0);
  }

  /* see(SE1 · 12-28) = 선생님 «학생으로 보기»(class-see.js)가 이 띠 · 기기 틀을 쓸 때만: {t 제목, sub 한 줄, src 안쪽 주소, mic 마이크, end 닫을 때 할 일} ·
     그때 load 의 답 = {ok: true, id} 또는 {ok: false, msg, retry} · 없으면(강의 · 세트 미리 보기) 예전 그대로 */
  function shell(id, demo, load, news, hkq, see) {
    var L = w.Lec, cur = 'phone', fr = null, P = null, isSet = /^set-/.test(id);
    /* 폰 · 홈 화면 앱(11-18 · §8-220): 선생님 화면이 새 창 대신 같은 창으로 엶(&same=1) → «닫기» = 뒤로 한 번(H0 = 들어올 때 기록 길이 · 앞 기록이 있나만 봄) */
    var same = flag('same'), H0 = 0;
    try { H0 = w.history.length || 0; } catch (e0) { H0 = 0; }
    try { var sv = w.localStorage.getItem(DEV_KEY); if (sv && (sv === 'pc' || has(DEVS, sv))) cur = sv; } catch (e) { /* 없음 */ }
    css('pvs-css', SHELL_CSS);
    d.documentElement.className += ' pvs';
    d.title = (see ? '학생으로 보기' : '학생 화면 미리 보기') + ' · 히즈클래스';   /* 학생 이름은 창 제목에 안 적음 */
    var band = d.createElement('div'), st = d.createElement('div');
    band.className = 'pvb';
    band.innerHTML = '<div class="pvt"><b>' + esc(see ? see.t : '학생 화면 미리 보기') + '</b><span class="pvs2" id="pvSub">' + esc(see ? see.sub : '기록은 남지 않아요') + '</span><span class="pvc" id="pvChip" hidden></span></div>' +
      '<div class="pvg" role="group" aria-label="기기 고르기">' +
      '<button type="button" data-pv="phone" aria-pressed="false">폰</button><button type="button" data-pv="tab" aria-pressed="false">태블릿</button><button type="button" data-pv="pc" aria-pressed="false">PC</button></div>' +
      '<button type="button" class="pvr" id="pvRot" data-pv="rot" hidden>가로로</button>' +
      '<button type="button" class="pvx" data-pv="close" aria-label="닫기"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true" focusable="false"><path d="M6 6l12 12M18 6L6 18"/></svg><span>닫기</span></button>';
    st.className = 'pvst';
    st.innerHTML = '<div class="pvd" id="pvDev" hidden></div><p class="pvcap" id="pvCap" hidden></p><div class="pvm" id="pvMsg" role="status"></div>';
    d.body.appendChild(band);
    d.body.appendChild(st);
    function $(x) { return d.getElementById(x); }

    function msg(t, retry) {
      var m = $('pvMsg');
      m.innerHTML = t ? esc(t) + (retry ? '<br><button type="button" data-pv="retry">다시 시도</button>' : '') : '';
    }
    function paintBand() {
      var b, i, bs = band.querySelectorAll('.pvg button'), tab = cur === 'tab-p' || cur === 'tab-l', k;
      for (i = 0; i < bs.length; i += 1) {
        k = bs[i].getAttribute('data-pv');
        bs[i].setAttribute('aria-pressed', (k === 'tab' ? tab : k === cur) ? 'true' : 'false');
      }
      b = $('pvRot');
      b.hidden = !tab;
      b.textContent = cur === 'tab-l' ? '세로로' : '가로로';
    }
    function lay() {
      var W0 = w.innerWidth || d.documentElement.clientWidth, H = (w.innerHeight || d.documentElement.clientHeight) - BAND;
      var W = W0 - (see && see.side ? see.side() : 0);   /* 학생으로 해 보기(class-see.js) = 오른쪽 칸을 뺀 폭의 가운데 */
      var nar = W0 < NARROW, dv = $('pvDev'), cap = $('pvCap'), fs;
      band.className = 'pvb' + (nar ? ' nar' : '');
      if (!fr) return;
      fs = fr.style;
      if (nar || cur === 'pc') {
        dv.hidden = true; cap.hidden = true;
        fs.left = '0'; fs.top = '0'; fs.width = '100%'; fs.height = '100%';
        fs.transform = 'none'; fs.webkitTransform = 'none'; fs.borderRadius = '0';
        return;
      }
      var g = DEVS[cur], ow = g.w + 2 * g.bz, oh = g.h + 2 * g.bz, PAD = 20, CAPH = 30;
      var s = Math.min(1, (W - 2 * PAD) / ow, (H - 2 * PAD - CAPH) / oh);
      if (!(s > 0.15)) s = 0.15;
      var vw = ow * s, vh = oh * s, x = Math.round((W - vw) / 2), y = Math.round(Math.max(PAD, (H - CAPH - vh) / 2)), pc;
      var tr = 'scale(' + s + ')';
      dv.hidden = false;
      dv.style.left = x + 'px'; dv.style.top = y + 'px'; dv.style.width = ow + 'px'; dv.style.height = oh + 'px';
      dv.style.borderRadius = g.R + 'px'; dv.style.transform = tr; dv.style.webkitTransform = tr;
      fs.left = (x + g.bz * s) + 'px'; fs.top = (y + g.bz * s) + 'px'; fs.width = g.w + 'px'; fs.height = g.h + 'px';
      fs.borderRadius = g.r + 'px'; fs.transform = tr; fs.webkitTransform = tr;
      pc = Math.round(s * 100);
      if (s < 1 && pc >= 100) pc = 99;
      cap.hidden = false;
      cap.style.top = Math.round(y + vh + 10) + 'px';
      cap.textContent = g.w + ' × ' + g.h + ' · ' + (s >= 1 ? '실제 크기' : pc + '%로 줄여 보임');
    }
    function pick(k) {
      if (k === 'tab') k = (cur === 'tab-l') ? 'tab-l' : 'tab-p';
      if (k === 'rot') k = cur === 'tab-l' ? 'tab-p' : 'tab-l';
      if (k !== 'pc' && !has(DEVS, k)) return;
      cur = k;
      try { w.localStorage.setItem(DEV_KEY, cur); } catch (e) { /* 저장이 막혀도 그대로 */ }
      paintBand();
      lay();
    }
    function home() {
      var as = demo ? /[?&]as=([A-Za-z0-9_]+)/.exec(w.location.search) : null;   /* 연습 화면: 보던 사람으로 */
      w.location.replace('class-admin.html' + (demo ? '?demo=1' + (as ? '&as=' + as[1] : '') : ''));
    }
    function close() {
      var rf = str(d.referrer);
      if (isSet) setDrop(id);   /* 세트 미리 보기: 이 탭 사본도 지움(뒤로 · 새 탭 모두) */
      if (see && see.end) see.end();
      /* 같은 창(폰 · 홈 화면 앱): 선생님 화면에서 왔으면 뒤로 한 번(선생님 화면이 보던 쪽 · 강의 · 스크롤을 되살림) ·
         안에서 영상을 바꿔도(#v= · #rng · #rec) 기록 없이 바꿔치기라 늘 한 칸 → 기기 «뒤로» · 쓸기도 곧장 선생님 화면 ·
         «들어올 때 길이까지 go(-n)»은 안에서 쓸어 뒤로 간 뒤 누르면 선생님 화면을 지나침(뒤로 가도 길이는 안 줄어듦)이라 안 씀 ·
         대체 이동 타이머도 걸지 않음(느린 폰에서 뒤로 가기와 겹치면 기록이 꼬임) */
      if (same && H0 > 1 && (!rf || /\/class-admin\.html(?:[?#]|$)/.test(rf))) {
        try { w.history.back(); } catch (e2) { home(); }
        return;
      }
      if (!same) { try { w.close(); } catch (e) { /* 없음 */ } }
      /* 스크립트로 닫을 수 없는 창(주소를 직접 친 탭 따위) = 선생님 화면으로 */
      setTimeout(home, 200);
    }
    band.addEventListener('click', function (e) {
      var n = e.target;
      while (n && n !== band && !(n.getAttribute && n.getAttribute('data-pv'))) n = n.parentNode;
      if (!n || n === band) return;
      var k = n.getAttribute('data-pv');
      if (k === 'close') close(); else pick(k);
    });
    st.addEventListener('click', function (e) {
      var n = e.target;
      if (n && n.getAttribute && n.getAttribute('data-pv') === 'retry') go();
    });
    w.addEventListener('resize', lay);

    function go() {
      msg('불러오는 중이에요.');
      load(function (r) {
        if (see) {   /* SE1 */
          if (!r || r.ok !== true) { msg((r && r.msg) || '학생 앱을 열지 못했어요.', !(r && r.retry === false)); return; }
          msg('');
          w.__lecPv = P = r;
          frame();
          return;
        }
        if (!r) { msg('강의를 열지 못했어요.', true); return; }   /* 못 읽음(권한 오류 포함) · 연결 상태를 말하지 않고 할 일(다시 시도)만 */
        P = isSet ? (r.label ? setBuild(L, r.label, id) : null) : build(L, r.lectures || [], r.classes || [], id, r.ex || null);
        if (!P && isSet) { msg('미리 볼 세트가 없어요. 선생님 화면에서 «미리 보기»를 다시 눌러 주세요.'); return; }
        if (!P) { msg('강의를 찾을 수 없어요. 지워졌거나 주소가 바뀌었어요.'); return; }
        msg('');
        var sub = $('pvSub'), chip = $('pvChip');
        sub.textContent = (P.cname ? P.cname + ' · ' : '') + '기록은 남지 않아요';
        sub.title = P.title;
        chip.hidden = !P.chip;
        chip.textContent = P.chip;
        chip.className = 'pvc' + (P.chip === '공개 끝' ? ' end' : '');
        w.__lecPv = P;
        if (fr) return;
        if (!isSet && news && P.nq) {
          msg('불러오는 중이에요.');
          var p0 = P, nn = hkq ? 2 : 1, one = function () { nn -= 1; if (nn > 0 || fr || w.__lecPv !== p0) return; msg(''); frame(); };
          news(P.nq, function (v) { p0.nw = v; one(); });
          if (hkq) hkq(P.nq, function (v) { p0.hk = v; one(); });   /* HK1: 과제 칸 켜짐을 소식과 나란히 물음 */
          return;
        }   /* PVN: 소식을 받은 뒤 학생 화면을 엶(안쪽이 열 때 한 번 복사해 감 · 4초 넘으면 소식 없이) */
        frame();
      });
    }
    function frame() {
      if (fr) return;
      fr = d.createElement('iframe');
      fr.className = 'pvf';
      fr.title = see ? see.t : '학생 화면 미리 보기';
      /* 세트: 마이크 허용(녹음을 해 보게 · 올리지 않음) · 첫 화면 = 목록(학생 화면이 그 세트를 바로 엶) */
      fr.setAttribute('allow', 'autoplay; fullscreen; encrypted-media; picture-in-picture; clipboard-write' + (isSet || (see && see.mic) ? '; microphone' : ''));
      fr.setAttribute('allowfullscreen', '');
      fr.src = see ? see.src : 'class.html?preview=' + encodeURIComponent(id) + '&in=1' + (demo ? '&demo=1' : '') +
        (flag('fake') ? '&fake=1' : '') + (flag('t') ? '&t=1' : '') + (isSet ? '' : '#v=' + encodeURIComponent(id));
      st.appendChild(fr);
      lay();
    }
    paintBand();
    lay();
    go();
  }

  /* ================================================================ 안쪽: 학생 화면 코드 그대로 · 자료만 바꿈 */
  var INNER_CSS =
    '.pvtoast{position:fixed;left:50%;bottom:24px;z-index:99999;max-width:calc(100% - 32px);padding:10px 18px;border-radius:999px;background:#1E2420;color:#F4ECD7;' +
    'font-size:14px;font-weight:700;line-height:20px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;pointer-events:none;opacity:0;' +
    '-webkit-transform:translate(-50%,8px);transform:translate(-50%,8px);transition:opacity .2s,transform .2s}' +
    '.pvtoast.on{opacity:1;-webkit-transform:translate(-50%,0);transform:translate(-50%,0)}' +
    '@media (prefers-reduced-motion:reduce){.pvtoast{transition:none}}' +
    '.pch{min-height:49px}';   /* PC 보기 머리줄: «나가기»가 없어도 학생 화면과 같은 높이(49) */

  /* ================================================================ 미리 보기 성장일지(12-08 · 원장님 «선생님 앱에서 학생 화면 미리 보기하면 안 나오는데»)
     미리 보기는 학생 한 명이 아니고, 선생님 세션도 lec_journal 을 읽지 못함(표는 아무도 못 읽음 · SQL 그대로) →
     예시 일지(일간 3 · 월간 1 · 성적 1)로 학생 화면과 같은 첫 화면 카드 · 리포트를 보여 줌 · 값은 모두 지어낸 것 · 이름 «자민»(머리 «자민이의 성장일지» · 12-09 원장님) ·
     반 = 미리 보는 강의의 첫 반 · 서버 · 기기 저장 0 · 세트 미리 보기에는 없음 · 칸 이름은 선생님 앱 일지 body(공용 §4-1) 그대로 */
  var PJ_KD = ['일', '월', '화', '수', '목', '금', '토'], PJ_NM = '자민', PJ_TT = '자민이의 성장일지', PJ_SIGN = '— from 담당 선생님';
  function pjLab(ds) { var p = ds.split('-'), t = new Date(Date.UTC(+p[0], +p[1] - 1, +p[2])); return (+p[1]) + '.' + (+p[2]) + '(' + PJ_KD[t.getUTCDay()] + ')'; }
  function pjDot(ds) { return ds.replace(/-/g, '.'); }
  function pjMd(ds) { var p = ds.split('-'); return (+p[1]) + '/' + (+p[2]); }
  function pjBodyD(L, ds, cn, n) {
    var sc = [18, 9, 14, 27], tot = [20, 10, 20, 30], names = ['문법', '주요구문', '독해어휘', '히즈어휘'], cells = [], dots = [], pass = 0, i, s, ok;
    for (i = 0; i < 4; i += 1) {
      s = Math.max(0, sc[i] - (n % 3)); ok = s / tot[i] >= 0.9;
      if (ok) pass += 1;
      cells.push({ name: names[i], off: false, taken: true, score: String(s), total: String(tot[i]), borderColor: i < 3 ? '#E7E0CC' : 'transparent',
        pjHas: true, pjLb: ok ? '통과' : '재시험', pjBg: ok ? '#DDF0E5' : '#FBF6E7', pjFg: ok ? '#1E5A3E' : '#8A6520', pjBd: ok ? '#8CC4A6' : '#DCBF73' });
    }
    for (i = 4; i >= 0; i -= 1) dots.push({ lb: pjMd(L.addDays(ds, -i * 2)), a: i === 3 ? '지각' : '출석', td: i === 0 });
    return {
      date: pjDot(ds), hasSessionN: true, sessionNum: String(24 - n), noSessionN: false, sessionLabel: (24 - n) + '회차',
      className: cn, studentTitle: PJ_TT, sinceDate: ds.slice(0, 4) + '.03.02',
      ck: { has: true, tl: true, in: '17:5' + (2 + n), out: '19:5' + (6 + n), hasOut: true, hasMsg: false, msg: '', msgFg: '#6b6350' },
      attendance: '출석', attTone: 'success', homework: '완료', hwTone: 'success',
      hasHwCheckList: true,
      hwCheckList: [{ text: '문법 3단원 풀기', statusIcon: '○', statusColor: 'var(--green-600)' }, { text: '단어 12일차 외우기', statusIcon: '△', statusColor: '#B5882F' }],
      hwLateList: [],
      mileageTotal: String(128 - n * 3), mileageDelta: '+3', deltaColor: 'var(--green-600)', mileagePct: 42,
      hasNextMilestone: true, nextMilestone: '골드까지 22점 남았습니다.', mileageReason: '출결 0.2 · 과제 1 · 시험 1.5',
      tier: { name: '실버', label: '실버', labelColor: '#6A6A72' },
      exPass: { has: true, crit: 90, n: pass, m: 4 },
      cells: cells,
      dday: '', ddayLb: '', ddaySub: '', ddayVal: '', dday2: { has: false, lb: '', val: '' },
      wk: { has: true, n: 5, dots: dots, streak: 5 + n, hasNext: true, nD: pjLab(L.addDays(ds, 2)), nHasT: true, nT: '18:00', nMk: false, nNote: '' },
      wa: { has: false, n: 0, wk: 0, wkHas: false },
      sesMile: { has: false, n: 0, line: '' },
      lessonLines: [{ t: '1. 현재완료 계속 용법 · 예문 12개' }, { t: '2. 지문 구조 읽기 · 04~07번' }],
      prepLines: [{ t: '1. 문법 4단원 1~20번 풀기' }, { t: '2. 단어 13일차 외우기' }, { t: '3. 워크북 08번 쓰기 칸 채우기' }],
      teacherCommentLabel: 'A Note for You',
      comment: n === 0 ? '오늘 집중이 정말 좋았어요. 현재완료 예문을 스스로 만들어 본 것이 특히 훌륭했고, 지문 구조도 빠르게 잡았어요. 다음 시간에도 이 흐름 이어 가요!' : '꾸준히 잘하고 있어요.',
      hasCmtQuote: false, cmtQuote: '', teacherSign: PJ_SIGN
    };
  }
  function pjBodyM(ym, cn) {
    var p = ym.split('-'), mo = +p[1], i, dots = [], sess = [], ys = [128, 104, 86, 98, 70, 62];
    function mlab(k) { return (((mo - 1 + k) % 12 + 12) % 12 + 1) + '월'; }
    for (i = 0; i < 6; i += 1) dots.push({ cx: String(60 + i * 100), cy: String(ys[i]), pct: (90 - Math.round(ys[i] / 4)) + '%', label: mo + '/' + (3 + i * 4), lx: ((60 + i * 100) / 6).toFixed(2), lt: (ys[i] / 1.85).toFixed(2) });
    for (i = 0; i < 12; i += 1) sess.push({ d: mo + '/' + (2 + i * 2), val: String(70 + i * 2), tag: i === 3 ? '지각' : '', bg: i === 3 ? '#FBF0C9' : '#EEF6F1', fg: '#1E5A3E', bd: i === 3 ? '#E9D28A' : '#CFE5D8', vsz: '15px', tip: mo + '월 ' + (2 + i * 2) + '일' });
    return {
      monthLabel: p[0] + '년 ' + mo + '월', totalSessions: 12, className: cn, sinceDate: p[0] + '.03.02', studentTitle: PJ_TT,
      attMain: '12회', attDetail: '출석 11 · 지각 1 · 결석 0', hwRate: 92, overallAvg: 84, praise: '이달 과제 완료율 92%',
      mileageTotal: '128', mileageMonth: '+18', mileageMonthColor: 'var(--green-600)', mileagePct: 42,
      hasNextMilestone: true, nextMilestone: '골드까지 22점 남았습니다.', tier: { name: '실버', label: '실버', labelColor: '#6A6A72' },
      comment: '한 달 동안 정말 성실했어요. 독해 속도가 눈에 띄게 늘었습니다.', teacherCommentLabel: 'A Note for You', teacherSign: PJ_SIGN,
      mExam: { show: true, line: mo + '월 모의고사 84점 · 2등급', hasDelta: true, delta: '+6', deltaFg: '#1E5A3E' },
      mAcad: { show: true, title: '학원 시험 3회', chips: [{ name: '문법', txt: '82 → 90', diff: '+8', bg: '#DDF0E5', fg: '#1E5A3E', bd: '#8CC4A6' }] },
      hasHwSummary: true, hwSummary: [{ icon: '📘', text: '문법 4단원 문제 풀기', doneLabel: '완료 11', partialLabel: '일부 1', noneLabel: '' }],
      bars: [{ name: '문법', pct: 88, label: '88%' }, { name: '주요구문', pct: 76, label: '76%' }, { name: '독해어휘', pct: 91, label: '91%' }, { name: '히즈어휘', pct: 84, label: '84%' }],
      hasTrend: true, gridY: [{ y: 20, gy: 10.81, label: '100' }, { y: 92, gy: 49.73, label: '50' }, { y: 164, gy: 88.65, label: '0' }],
      trendPath: 'M60,128 L160,104 L260,86 L360,98 L460,70 L560,62', trendArea: 'M60,128 L160,104 L260,86 L360,98 L460,70 L560,62 L560,164 L60,164 Z', trendDots: dots,
      hasMoDelta: true, moPrevLabel: '지난달 78%', moCurPct: '84%', moDeltaBg: '#DDF0E5', moDeltaCol: '#1E5A3E', moDeltaTxt: '+6%p',
      moChips: [{ name: '문법', txt: '+8', bg: '#EEF6F1', col: '#1E5A3E' }, { name: '주요구문', txt: '-2', bg: '#FBE9E3', col: '#9A3F33' }],
      hasComp: true, compZoom: '세로축 50~100 확대', compGridPath: 'M 36 20.0 L 550 20.0 M 36 80.0 L 550 80.0 M 36 140.0 L 550 140.0',
      compGridY: [{ label: '100', top: '12.05%' }, { label: '75', top: '48.19%' }, { label: '50', top: '84.34%' }],
      compSeries: [{ name: '문법', color: '#B3A3EA', path: 'M 80 90 L 300 70 L 520 50', dotPath: 'M 77.0 90 a 3 3 0 1 0 6 0 a 3 3 0 1 0 -6 0' },
        { name: '주요구문', color: '#8FB8E3', path: 'M 80 100 L 300 96 L 520 104', dotPath: 'M 517.0 104 a 3 3 0 1 0 6 0 a 3 3 0 1 0 -6 0' }],
      compXLabels: [{ label: mlab(-2), left: '14.29%' }, { label: mlab(-1), left: '53.57%' }, { label: mlab(0), left: '92.86%' }],
      ovPath: 'M 80 95 L 300 80 L 520 70', ovArea: 'M 80 95 L 300 80 L 520 70 L 520 140 L 80 140 Z', ovDotPath: 'M 515.8 70 a 4.2 4.2 0 1 0 8.4 0 a 4.2 4.2 0 1 0 -8.4 0',
      ovEnd: { on: true, top: '33.13%', label: '종합 84' },
      sessions: sess
    };
  }
  function pjBodyX(L, t, cn) {
    var d4 = L.addDays(t, -5), d3 = L.addDays(t, -40), d2 = L.addDays(t, -47), d1 = L.addDays(t, -88);
    return {
      className: cn, examCount: 4, latestDate: pjDot(d4), sinceDate: t.slice(0, 4) + '.03.02', studentTitle: PJ_TT,
      hasTrendCats: true, trendCats: [{ color: '#8CC4A6', fg: '#1E5A3E', name: '모의고사', countLabel: '2회', trendPath: 'M60,120 L310,90' }, { color: '#E9C46A', fg: '#7A5410', name: '학교시험', countLabel: '2회', trendPath: 'M185,110 L560,70' }],
      hasTrendDelta: true, trendDeltas: [{ name: '모의고사', from: '72', to: '84', diff: '+12', bg: '#DDF0E5', fg: '#1E5A3E', bd: '#8CC4A6' }],
      gridY: [{ y: 20, gy: 11.11, label: '100' }, { y: 90, gy: 50, label: '50' }, { y: 160, gy: 88.89, label: '0' }],
      trendPts: [{ cx: '60.0', cy: '120.0', r: '5', color: '#8CC4A6', fill: '#fff', label: pjDot(d1).slice(2), pct: '72', lx: '9.68', lt: '66.67', pbg: '#DDF0E5', pfg: '#1E5A3E', showLbl: true, showVal: true },
        { cx: '185.0', cy: '110.0', r: '5', color: '#E9C46A', fill: '#fff', label: pjDot(d2).slice(2), pct: '78', lx: '29.84', lt: '61.11', pbg: '#FBF0C9', pfg: '#7A5410', showLbl: true, showVal: true },
        { cx: '310.0', cy: '90.0', r: '5', color: '#8CC4A6', fill: '#fff', label: pjDot(d3).slice(2), pct: '84', lx: '50.00', lt: '50.00', pbg: '#DDF0E5', pfg: '#1E5A3E', showLbl: true, showVal: true },
        { cx: '560.0', cy: '70.0', r: '6.5', color: '#E9C46A', fill: '#E9C46A', label: pjDot(d4).slice(2), pct: '91', lx: '90.32', lt: '38.89', pbg: '#FBF0C9', pfg: '#7A5410', showLbl: true, showVal: true }],
      trendLast: { color: '#E9C46A', cx: '560.0', cy: '70.0' }, trendTotalLabel: '전체 4회', trendZoom: '',
      hasWeak: true, weakSummary: '최근 3회 시험 기준', weakTop: '빈칸 추론',
      weakTypes: [{ name: '빈칸 추론', label: '4회 · 38%', hitLabel: '오답 4회', pct: 38, recent: true, color: '#E9A192' }, { name: '어법', label: '2회 · 19%', hitLabel: '오답 2회', pct: 19, recent: false, color: '#E9C46A' }],
      examRows: [{ catTone: 'accent', category: '학교시험', title: '2학기 기말고사', date: pjDot(d4), scoreLabel: '91점', hasGrade: true, gradeLabel: '1등급', hasWrong: true, wrongTypes: [{ label: '빈칸 추론' }] },
        { catTone: 'info', category: '모의고사', title: '전국연합학력평가', date: pjDot(d3), scoreLabel: '84점', hasGrade: true, gradeLabel: '2등급', hasWrong: false, wrongTypes: [] }],
      exNote: { show: true, cardText: '기말고사에서 큰 폭으로 올랐어요. 빈칸 추론만 조금 더 다듬어요.', hasSign: true, sign: PJ_SIGN, cap: '' }
    };
  }
  /* 줄 = 서버 lec_feed_me 의 j 한 줄 꼴({kind, cls, cn, dk, v, at, up, body}) · 가장 최근 = 오늘 일간(20분 전에 올림) */
  function pjRows(L, cls, cn) {
    var t = L.isoDay(), nw = L.now(), rows = [], offs = [0, 2, 4], c2 = cn || '예시 반', i, ds, up, ym;
    function iso(ms) { return new Date(ms).toISOString(); }
    for (i = 0; i < offs.length; i += 1) {
      ds = L.addDays(t, -offs[i]);
      up = iso(nw - offs[i] * 86400000 - 20 * 60000);
      rows.push({ kind: 'd', cls: cls, cn: cn, dk: ds, v: 1, at: up, up: up, body: pjBodyD(L, ds, c2, i) });
    }
    ym = L.addDays(t.slice(0, 8) + '01', -1).slice(0, 7);
    up = iso(nw - 6 * 86400000);
    rows.push({ kind: 'm', cls: cls, cn: cn, dk: ym, v: 1, at: up, up: up, body: pjBodyM(ym, c2) });
    up = iso(nw - 5 * 86400000);
    rows.push({ kind: 'x', cls: cls, cn: cn, dk: '', v: 1, at: up, up: up, body: pjBodyX(L, t, c2) });
    return rows;
  }

  function innerStart(id) {
    var P = null, L0 = w.Lec, A = {}, k, mem = {};
    try { P = w.parent && w.parent !== w ? w.parent.__lecPv : null; } catch (e) { P = null; }
    if (!P || !P.ok || P.id !== id || !L0) { plain(); return; }
    P = json(P);
    for (k in L0) { if (has(L0, k)) A[k] = L0[k]; }
    function ok(v) { return Promise.resolve(v); }
    function no() { return Promise.resolve({ ok: false, err: 'preview' }); }
    function nowIso() { return new Date(L0.now()).toISOString(); }
    /* 저장: 이 화면 안 메모리만(학생 열쇠 · 대기 기록 · 배속 · 설치 안내 표시 모두) */
    mem[L0.LS.key] = JSON.stringify('preview');
    A.lsGet = function (key, dv) {
      if (!has(mem, key)) return dv;
      try { return JSON.parse(mem[key]); } catch (e) { return dv; }
    };
    A.lsSet = function (key, v) { try { mem[key] = JSON.stringify(v); return true; } catch (e) { return false; } };
    A.lsDel = function (key) { delete mem[key]; return true; };
    /* 서버: 읽을 것은 바깥이 읽어 둔 강의로 · 쓰는 것은 모두 보내지 않음 */
    A.rpc = function () { return Promise.reject(new Error('preview')); };
    A.home = function () {
      return ok({ ok: true, me: { name: '미리 보기' }, consent: { choice: 'agree', ver: L0.CONSENT_VER, at: nowIso() }, consent_ver: L0.CONSENT_VER, lectures: json(P.lectures) });
    };
    A.att = function () { return ok(null); };
    A.rngMe = function () { return ok(P.rng ? json(P.rng) : null); };   /* D1(11-19): 미리 보기 반 학생의 시험 카드 자료(바깥이 만들어 둠 · 없으면 카드 없음) */
    A.paper = function () { return ok(json(P.paper)); };
    A.pdf = function () { return ok(json(P.pdf)); };
    A.qna = function () { return ok({ ok: true, items: [] }); };
    A.ask = no; A.qdel = no; A.beat = no; A.login = no; A.consent = no;
    /* DH1 장면 담기(12-13): 미리 보기 = 서버 없음과 같음(담기 단추 · 담아 둔 장면 칸 없음 · 보내지 않음) */
    A.markMe = function () { return ok({ ok: false, err: 'old' }); };
    A.markSet = function () { return ok({ ok: false, err: 'old' }); };
    A.qnPeek = function () { return ok({ ok: false, err: 'old' }); };   /* DH1-5 질문 수 미리 보기도 서버 없음과 같음 */
    /* 새 영상 알림(§8-205): pushOn = null(서버 없음과 같음 → 단계 · 카드 · 켜는 법 줄 없음) · 저장 · 끄기 = 보내지 않음 */
    A.pushOn = function () { return ok(null); };
    A.pushSave = no; A.pushOff = no;
    /* 단어 · 구문 · 문법(S1 · §10): setHome = null(묶음 없음 · 픽셀 0) · 나머지 읽기 · 쓰기 · 녹음 · 올리기 = 보내지 않음 */
    A.setHome = function () { return ok(null); };
    A.setItems = no; A.setCard = no; A.setTest = no; A.setDue = no; A.setAns = no;
    A.recBegin = no; A.recDone = no; A.recPut = no; A.recSend = no;
    /* 세트 미리 보기(§8-249): 세트 함수만 이 창 메모리 서버로(외우기 · 따라 말하기 · 시험 · 쌓인 오답 · 녹음 «냈어요») · 서버 · Storage 로는 하나도 안 감 */
    var SV = P.set && isArr(P.sets) ? setSrv(L0, P.sets) : null;
    if (SV) {
      A.setHome = function () { return ok(SV.home()); };
      A.setItems = function (key, sid) { return ok(SV.items(sid)); };
      A.setCard = function (key, sid, marks) { return ok(SV.card(sid, isObj(marks) ? json(marks) : null)); };
      A.setTest = function (key, sid) { return ok(SV.test(sid)); };
      A.setDue = function () { return ok(SV.due()); };
      A.setAns = function (key, tid, i, v) { return ok(SV.ans(tid, Math.floor(+i || 0), str(v))); };
      A.recSend = function (key, sid, k, blob, mime, ms) {
        if (!L0.recBase(mime)) return ok({ ok: false, err: 'mime' });
        return ok(SV.rec(sid, k, blob && typeof blob.size === 'number' ? blob.size : 0, Math.max(0, Math.round(+ms || 0))));
      };
      w.__lecPvSet = P.sets[0].id;   /* 학생 화면이 첫 목록에서 이 세트를 바로 엶 */
    }
    /* 성장일지(JN1 · 12-08): 강의 미리 보기 = 예시 일지(위 pjRows · 서버 답 꼴 그대로 · p_after 뒤 up 만 · p_pick 한 장) ·
       띠(c) 는 빈 칸 · 세트 미리 보기 = null(서버 없음과 같음 → 부품 0)
       PVN(12-14 · §8-277): 공지(n · nid · un) · 블로그(b) = 바깥이 lec_feed_pv 로 받아 둔 것(P.nw · 학원이 올린 글 그대로) · np 0 ·
       못 받음 · 옛 서버 = n · b null(전과 같음) · «열어 봄»(feedSeen)은 보내지 않음 · 보관(lec-news0)은 학생 화면이 미리 보기에서 안 씀 */
    var NWP = isObj(P.nw) ? P.nw : null;
    A.feedSeen = no;
    /* HK1 과제 칸(12-20): 이 반에 켜져 있으면(P.hk = 바깥이 물어 둔 lec_hk_cls 의 on) 예시 일지의 과제로 그림 · 누르면 이 화면 메모리에서만 바뀜(서버 0) ·
       꺼짐 · 옛 서버 · 세트 미리 보기 = 함수 없음과 같음(칸 없음) */
    var PHK = {}, PHON = P.hk === 1 && !SV;
    A.hkMe = function () { return ok(PHON ? { ok: true, on: true, rows: [] } : { ok: false, err: 'gone' }); };
    A.hkTap = function (key, cls, dk, t, v) {
      var q = cls + '|' + dk + '|' + t, r = PHK[q] || { s: null, e: null };
      if (!PHON) return ok({ ok: false, err: 'gone' });
      r = v === 2 ? { s: r.s, e: r.e || nowIso() } : v === 1 ? { s: r.s || nowIso(), e: null } : { s: null, e: null };
      PHK[q] = r;
      return ok({ ok: true, s: r.s, e: r.e });
    };
    var PJ = null;
    try { PJ = !SV && P.jr ? pjRows(L0, str(P.jr.cls), str(P.jr.cn)) : null; } catch (e5) { PJ = null; }
    A.feedMe = function (key, after, pick) {
      var now = nowIso(), a = after == null ? NaN : L0.ts(after), sel = [], dd = [], mm = [], i, x;
      if (!PJ) return ok(null);
      if (pick && typeof pick === 'object') {
        for (i = 0; i < PJ.length; i += 1) {
          x = PJ[i];
          if (x.kind === pick.kind && x.cls === str(pick.cls) && x.dk === str(pick.dk)) return ok({ ok: true, v: 1, now: now, j: [json(x)] });
        }
        return ok({ ok: true, v: 1, now: now, j: [] });
      }
      for (i = 0; i < PJ.length; i += 1) {
        x = PJ[i];
        if (x.kind === 'd') dd.push([x.dk, x.cls]); else if (x.kind === 'm') mm.push([x.dk, x.cls]);
        if (!isFinite(a) || L0.ts(x.up) > a) sel.push(x);
      }
      return ok({ ok: true, v: 1, now: now, j: json(sel), gone: [], dd: dd, mm: mm, x: 1, c: [], vo: PVO ? { un: PVO.un } : null,
        n: NWP && isArr(NWP.n) ? json(NWP.n) : null, nid: NWP && isArr(NWP.nid) ? json(NWP.nid) : null, un: NWP && NWP.un > 0 ? NWP.un | 0 : 0, np: 0,
        b: NWP && isArr(NWP.b) ? json(NWP.b) : null });
    };
    A.logout = function () { return ok({ ok: true }); };
    /* VC1 히즈톡(12-10 2차 · 원장님 «선생님 미리보기용에서도»): 예시 대화(성장일지처럼 «자민» · 지어낸 값) · 서버 0 ·
       보내기 · 이어 쓰기 · 지우기 = 이 화면 메모리에만(앱이 «미리 보기라 학원에 보내지 않아요» 한 줄) · 세트 미리 보기(SV) = 입구 없음 */
    var PVO = null;
    function pvoAt(dd, hh, mi) { var d = new Date(L0.now() - dd * 86400000); d.setHours(hh, mi, 0, 0); return d.toISOString(); }
    if (!SV) {
      PVO = { un: 1, sq: 0, items: [{ id: 'pv-vo-1', cat: 'ask', who: 'p', whn: '', at: pvoAt(2, 19, 40), st: 'sent', can_more: true, closed: false, last_at: pvoAt(1, 21, 5), rows: [
        { id: 'pv-vo-1a', staff: false, body: PJ_NM + '이 엄마예요. 요즘 ' + PJ_NM + '이가 to부정사를 어려워하는데, 집에서는 어떻게 복습하면 좋을까요?', at: pvoAt(2, 19, 40), by: '' },
        { id: 'pv-vo-1b', staff: true, body: '안녕하세요, 어머니. 이번 주 수업에서 to부정사의 세 가지 쓰임을 다시 짚었어요. 숙제로 낸 문장 다섯 개를 소리 내어 읽어 보게 해 주세요. 다음 수업 때 한 번 더 확인할게요.', at: pvoAt(1, 14, 10), by: 'Joey' },
        { id: 'pv-vo-1c', staff: false, body: '감사합니다. 오늘부터 숙제 문장 같이 읽어 볼게요.', at: pvoAt(1, 21, 5), by: '' }
      ] }] };
      mem['lec-vo-who'] = JSON.stringify('p');   /* 예시는 보호자 글 → 이어 쓰기도 «보호자로» */
    }
    function pvoItem(id) { var i; for (i = 0; PVO && i < PVO.items.length; i += 1) { if (PVO.items[i].id === id) return PVO.items[i]; } return null; }
    A.voicePut = function (key, cat, body, who, whn, par, cid) {
      var at = nowIso(), it, id;
      if (!PVO) return ok({ ok: false, err: 'off' });
      PVO.sq += 1;
      if (par) {
        it = pvoItem(par);
        if (!it) return ok({ ok: false, err: 'chain' });
        it.rows.push({ id: 'pv-vo-r' + PVO.sq, staff: false, body: str(body), at: at, by: '' }); it.st = 'sent'; it.last_at = at;
        return ok({ ok: true, id: it.id, left: 3 });
      }
      id = 'pv-vo-' + (PVO.sq + 1);
      PVO.items.unshift({ id: id, cat: str(cat), who: str(who), whn: str(whn), at: at, st: 'sent', can_more: true, closed: false, last_at: at, rows: [{ id: id + 'a', staff: false, body: str(body), at: at, by: '' }] });
      return ok({ ok: true, id: id, left: 2 });
    };
    A.voiceDel = function (key, id) {
      var i;
      for (i = 0; PVO && i < PVO.items.length; i += 1) { if (PVO.items[i].id === id && id !== 'pv-vo-1') { PVO.items.splice(i, 1); return ok({ ok: true }); } }
      return ok({ ok: false, err: 'seen' });
    };
    A.voiceMe = function (key, seen) {
      if (!PVO) return ok({ ok: true, on: false });
      if (seen) PVO.un = 0;
      return ok({ ok: true, on: true, tel: '054-231-2302', tn: ['Joey'], mute_until: null, items: json(PVO.items) });
    };
    w.Lec = A;
    w.__lecPvIn = true;
    if (w.__hisPwa) w.__hisPwa.done = true;   /* 설치 단추 · 설치 안내 없음 */

    /* 한 겹 더: 이 화면에서는 서버 주소로 아무것도 보내지 않음(나중에 생길 함수도) · 알림 권한도 묻지 않음 */
    var of = w.fetch, SU = str(L0.SUPA_URL);
    if (typeof of === 'function') {
      w.fetch = function (u) {
        var s = '';
        try { s = String(u && (u.url || u.href) || u); } catch (e) { s = ''; }   /* 글 · Request · URL 모두 */
        if (SU && s.indexOf(SU) === 0) return Promise.reject(new Error('preview'));
        return of.apply(w, arguments);
      };
    }
    try { if (w.navigator && w.navigator.sendBeacon) w.navigator.sendBeacon = function () { return true; }; } catch (e1) { /* 없음 */ }
    try {
      if (w.Notification) {
        w.Notification.requestPermission = function (cb) {
          try { if (typeof cb === 'function') cb('default'); } catch (e) { /* 없음 */ }
          return Promise.resolve('default');
        };
      }
    } catch (e2) { /* 없음 */ }
    try { if (w.PushManager && w.PushManager.prototype) w.PushManager.prototype.subscribe = function () { return Promise.reject(new Error('preview')); }; } catch (e3) { /* 없음 */ }
    /* 마이크도 켜지 않음(S1 녹음 · class.html 의 __lecPvIn 막음과 두 겹) · 세트 미리 보기는 녹음을 해 볼 수 있게 켬(소리는 이 창 메모리에만 · 올리지 않음) */
    try {
      if (!SV && w.navigator && w.navigator.mediaDevices) {
        w.navigator.mediaDevices.getUserMedia = function () {
          var er = new Error('preview');
          try { er.name = 'NotAllowedError'; } catch (e6) { /* 없음 */ }
          return Promise.reject(er);
        };
      }
    } catch (e5) { /* 없음 */ }
    /* 말하기 확인(음성 인식 · 11-18)도 끔 = 미리 보기는 «말해 본 뒤 영어 보기»(class.html 의 spkCan 'preview' 와 두 겹) · 말 빠르기 칩은 그대로 */
    try { w.SpeechRecognition = undefined; } catch (e7) { /* 없음 */ }
    try { w.webkitSpeechRecognition = undefined; } catch (e8) { /* 없음 */ }

    /* 안쪽 주소(#v= · #rng)로 가는 링크는 기록 없이 바꿔치기(바깥 탭의 뒤로 가기 기록이 늘지 않게) */
    d.addEventListener('click', function (e) {
      var n = e.target, h, act;
      while (n && n !== d && !(n.tagName === 'A')) n = n.parentNode;
      if (!n || n === d) return;
      h = n.getAttribute('href') || '';
      act = n.getAttribute('data-act');
      if (h.charAt(0) !== '#' || (act && act !== 'go') || n.getAttribute('target')) return;
      e.preventDefault();
      try { w.location.replace(h); } catch (e4) { /* 없음 */ }
    }, true);

    css('pvi-css', INNER_CSS);
    var tt = 0;
    w.__lecPvToast = function (t) {
      var el = d.getElementById('pvToast');
      if (!el) {
        el = d.createElement('div');
        el.id = 'pvToast';
        el.className = 'pvtoast';
        el.setAttribute('role', 'status');
        el.setAttribute('aria-live', 'polite');
        d.body.appendChild(el);
      }
      el.textContent = t;
      void el.offsetWidth;
      el.className = 'pvtoast on';
      clearTimeout(tt);
      tt = setTimeout(function () { el.className = 'pvtoast'; }, 2400);
    };
    if (w.__lecStart) w.__lecStart();
    else w.__lecStartQ = 1;   /* 12-09: 바깥 창이 받아 둔 파일이라 이 문서 끝(__lecStart 정의)보다 먼저 옴 = class.html 맨 끝 줄이 시작 */
  }

  w.__lecPvK = { shell: shell, plain: plain, css: css, json: json, flag: flag, esc: esc, INNER_CSS: INNER_CSS };   /* SE1: class-see.js 가 받아 씀 */
  w.__lecPv0 = function (inner, id) {
    id = str(id);
    if (!id) { plain(); return; }
    if (inner) innerStart(id); else shellStart(id);
  };
  if (w.__lecPvTest) {   /* 시험용(?t=1 시험 파일이 미리 걸어 둔 때만) */
    w.__lecPvTest.build = build;
    w.__lecPvTest.setBuild = setBuild; w.__lecPvTest.setSrv = setSrv; w.__lecPvTest.setTake = setTake; w.__lecPvTest.setDrop = setDrop;
    w.__lecPvTest.setTakeA = setTakeA; w.__lecPvTest.setKey = setKey; w.__lecPvTest.idbTake = idbTake;
  }
})(window);
