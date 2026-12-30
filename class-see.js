/* 히즈클래스 · 선생님 «학생으로 보기»(SE1 · 12-28 · ES5)
   class.html 이 주소에 preview=stu-… 이 있을 때만 class-preview.js 다음에 읽음(그 밖의 학생 화면은 이 파일을 아예 안 읽음) · 띠 · 기기 틀 = class-preview.js 의 shell 그대로.
   1) 체험 학생(stu-try): 안쪽 = 연습 서버(class-mock.js)의 지어낸 학생 · 무엇이든 눌러 봄 · 저장 곳 = 이 창 메모리(닫으면 사라짐) · 진짜 서버로는 하나도 안 감
   2) 우리 학생(stu-<표>): 선생님 화면이 방금 적어 둔 이름표(his-class-see:<표>)의 학생 · 서버에 lec_see_try 가 있으면 «해 보기»(아래 3) · 없으면(404) 지금부터 적는 «보기만»
      - 바깥: 선생님 세션(@his.kr) 확인 → 서버 lec_see 로 그 학생의 첫 화면을 먼저 읽어 봄(남의 반 · 없는 학생이면 여기서 끝) → 안쪽을 엶 ·
        안쪽이 묻는 것을 선생님 세션으로 대신 물음(__lecSeeB · 글자로만 주고받음)
      - 안쪽: 학생 화면 코드 그대로 · 나가는 길(fetch)만 바꿈 = 읽는 함수(READ)는 바깥으로 · 나머지는 {ok:false, err:'preview'}(서버로 안 감)
      - 푸는 일 · 쓰는 일 · 녹음 · 알림은 누르면 한 줄(NOTX · 동의 · 대화 · 나가기는 저마다 까닭) · 서버(lec_see)도 읽는 함수만 받고 부를 때마다 통째로 되돌림 = 두 겹
   3) 우리 학생 «해 보기»(12-29): 시험 · 외우기 · 녹음 · 질문까지 그대로 해 봄 · 그 학생 기록에는 아무것도 안 남음
      - 서버 lec_see_try 가 학생 함수를 부른 뒤 통째로 되돌리고 «연습 상태»만 답에 실어 줌 → 바깥 창 변수 하나(st)에 두었다가 다음 부름에 그대로 넣음 ·
        부름은 한 번에 하나씩 차례로(해 본 것이 아직 없을 때의 읽기만 겹쳐 물음 · busy = 0.8초 뒤 한 번 더 · state = 상태를 비우고 한 번 더) · «처음부터» = 상태를 비우고 안쪽을 처음 화면으로 · 닫으면 사라짐
      - 안쪽은 체험 학생처럼 학생 화면 그대로(__lecPvTry) · 막는 것은 NODO 목록(동의 · 나가기 · 자녀 · 알림 · 설치)뿐 = 새 단추 이름(세트 새 화면의 s1Z… 도)은 저절로 통함 · 녹음 파일은 올리지 않고 받은 것으로 답함
      - 바깥 옆 칸 두 장(좁으면 띠 아래 한 줄): 이 창에서 해 본 것 · 학생의 실제 기록(보기 전용 lec_see 로 따로 읽은 값만 · 해 보기의 목록은 횟수 · 진도가 해 본 것과 섞임)
   안쪽 창의 저장 곳 셋(localStorage · sessionStorage · indexedDB)은 class.html 이 다른 파일보다 먼저 메모리로 바꿈(seeMem · __lecSeeMem) = 이 기기에 남은 학생 · 선생님 자료를 안 건드림.
   주소 · 창 제목 · 방문 기록에 학생 이름과 열쇠말을 적지 않음. */
(function (w) {
  'use strict';
  var d = w.document, K = w.__lecPvK, old0 = w.__lecPv0;
  if (!K) return;
  var LK = 'his-class-see:', OLD_MS = 600000, WAIT_MS = 20000;
  var SUB = '보기만 해요 · 이 학생 기록에 남지 않아요';
  /* 학부모와 함께 보는 화면이라 선생님에게 하는 말은 적지 않음 · 폰에는 띠의 닫기가 × 만 보임 */
  var NOTX = '보기만 하는 화면이에요.';
  var VOTX = '대화는 학생 휴대폰에서만 보여요.';
  var AGTX = '아직 동의 전이에요. 학생이 자기 휴대폰에서 동의하면 볼 수 있어요.';
  var OUTX = '닫으려면 맨 위 ×를 눌러 주세요.';
  var TRYTX = '체험에서는 쓰지 않는 단추예요. 닫으려면 맨 위 ×를 눌러 주세요.';
  var AGAIN = '선생님 화면에서 다시 열어 주세요.';
  var NETTX = '지금 서버에 닿지 않아요. 잠시 뒤 다시 해 주세요.';
  var NO_JSON = '{"ok":false,"err":"preview"}';
  /* 해 보기 */
  var TSUB = '무엇이든 해 보세요 · 이 학생 기록에 남지 않아요';
  var BLKTX = '이 단추는 학생 휴대폰에서만 돼요.';
  var OWNTX = '학생이 직접 쓴 글은 지울 수 없어요.';
  var LOGTX = '선생님 로그인이 풀렸어요. 선생님 화면에서 다시 들어와 주세요.';
  var STTX = '해 본 것을 이어 갈 수 없어요. 맨 위 ‘처음부터’를 눌러 주세요.';
  var BUSYTX = '잠시 뒤 다시 눌러 주세요.', BUSY_MS = 800;   /* 그 학생이 지금 앱을 쓰고 있어 서버가 자리를 못 냄 */
  var SIDE_W = 264, WIDE = 900;   /* 옆 칸 폭 · 이보다 좁으면 띠 아래 한 줄 */
  function set(s) { var o = {}, a = s.split(' '), i; for (i = 0; i < a.length; i += 1) o[a[i]] = 1; return o; }
  function has(o, k) { return Object.prototype.hasOwnProperty.call(o, k); }
  function str(v) { return v === null || v === undefined ? '' : String(v); }
  function now() { return new Date().getTime(); }

  /* 서버 lec_see 가 받는 함수와 같은 스물두 가지(읽는 것만 · 12-30 OM1 둘 더함) */
  var READ = set('lec_home lec_att lec_mark_me lec_views_me lec_hk_me lec_paper lec_pdf lec_qna_peek lec_qna_list lec_family lec_range_me lec_feed_me ' +
    'lec_more lec_lis_open lec_doc_open lec_set_home lec_set_home_v2 lec_set_items lec_set_more lec_set_open_v2 lec_omr_open lec_omr_chk_open');
  /* 화면이 스스로 부르는 쓰기 = 말없이 넘김(누른 것이 아님) */
  var QUIET = set('lec_beat lec_beat2 lec_feed_seen lec_voice_me lec_push_on lec_push_save lec_push_off lec_lis_save lec_set_log_v2 lec_set_save_v2 lec_set_card lec_logout lec_rec_done lec_omr_save lec_omr_chk_save');
  /* 우리 학생: 누르면 풀거나 · 쓰거나 · 적히거나 · 시험이 시작되는 단추(data-act). 여기 없는 것은 열고 넘겨 보는 단추 */
  var NOACT = set('agree logout kidout out kid kidadd famc meal alon alstep mark mkundo mkdel hkc hkg hkx hky vonew vosend vosend2 voc voretry voedit vodel post rpost delyes ' +
    'pwa mepwa pwainstall pwakakao s1test s1retake s1due s1aq s1Lspell s1Lguw s1Lgram s1Lgo s1Lsaym s1spk s1mic s1rec s1send s1recn s1torec s1opt s1chk s1kb');
  /* 해 보기(12-29): 서버 lec_see_try 가 읽기(READ)에 더해 받는 함수 */
  var DOFN = set('lec_set_card lec_set_test lec_set_ans lec_set_due lec_lis_save lec_rec_begin lec_rx_begin lec_rec_done lec_mark_set lec_hk_tap lec_ask lec_qdel ' +
    'lec_voice_put lec_voice_me lec_voice_del lec_cheer_put lec_omr_save lec_omr_chk_save');
  var NEED = set('lec_set_ans lec_rec_done lec_qdel lec_voice_del lec_omr_save lec_omr_chk_save');   /* 앞 부름이 만든 것을 이어서 쓰는 부름 = 상태가 깨졌으면 비우고 다시 보내지 않고 까닭(STTX)을 알림 */
  /* 해 보기에서 막는 단추 = 이것뿐(여기 없으면 새 이름도 통함): 동의 · 들고 나기 · 자녀 · 알림 · 설치 */
  var NODO = set('agree logout kidout out kid kidadd meal alon alstep alhow pwa mepwa pwainstall pwakakao ivgo ivre ivlog ivend dreset dfill dgone');
  var WHY = { say: VOTX, agree: AGTX, logout: OUTX, kidout: OUTX, out: OUTX };   /* 까닭이 따로 있는 단추 */
  var NOLIS = set('p1 p2 p3 p4 p5 end');      /* 듣기(class-lis.js data-l): 답 고르기 · 채점 */
  /* OMR(class-omr.js data-o · 12-30): 시작 · 멈춤 · 답과 깃발 · 다시 고르기 · 확인 시험의 답과 어휘(w0_1 …) · 채점 */
  var NOOMR = set('s1 s0 run fl d0 d1 d2 d3 d4 d5 r0 r1 r2 r3 r4 r5 o1 o2 o3 o4 o5 end endy');
  var NOREC = set('go one redo yes');         /* 말하기 무대(class-rec.js data-a): 녹음 · 보내기 */
  var NOTRY = set('logout kidout out kid kidadd pwa mepwa pwainstall pwakakao meal alon alstep dreset dfill dgone');   /* 체험: 들고 나는 · 설치 · 알림 단추만 */

  /* ================================================================ 바깥 */
  function keep() { return (K.flag('fake') ? '&fake=1' : '') + (K.flag('t') ? '&t=1' : ''); }   /* 시험용 꼬리만 이어 줌 */
  /* 체험 학생에 켜 두는 연습 자료: 듣기 · 수업 자료 · 성장일지 · 과제 · 목표 횟수 · 히즈톡(지어낸 값) + 공지 셋(날짜를 적지 않아 언제 열어도 맞음) */
  var TRYQ = '&lis=1&jn=1&hk=1&goal=1&vo=1&omr=1';
  var TRYNT = [
    { k: 'must', t: '토요일 보강 안내', b: '이번 주 토요일에 보강이 있어요. 시간은 표를 보세요.', r: [['시간', '오후 2시 ~ 4시'], ['준비물', '교재 · 필기구']], ago: 7200000 },
    { k: 'info', t: '수업 시간 안내', b: '다음 주 수요일은 한 시간 늦게 시작해요.', ago: 90000000 },
    { k: 'news', t: '어휘 시험 소식', b: '이번 달 어휘 시험을 꾸준히 본 학생이 많았어요. 다음 달도 함께해요.', ago: 180000000 }
  ];
  function shellTry(id) {
    K.shell(id, K.flag('demo'), function (cb) { cb({ ok: true, id: id }); }, null, null,
      { t: '체험 학생 앱', sub: '무엇이든 눌러 보세요 · 기록은 남지 않아요', mic: 1, src: 'class.html?preview=' + id + '&in=1&demo=1' + TRYQ + keep() });
  }
  /* 이름표: 새 탭 = localStorage(읽자마자 지우고 이 탭 사본으로) · 같은 창(폰)과 새로 고침 = sessionStorage */
  function labRead(get, k) {
    var o = null;
    try { o = JSON.parse(get().getItem(k) || 'null'); } catch (e) { o = null; }
    return o && o.v === 1 && typeof o.s === 'string' && o.s ? { at: +o.at || 0, s: o.s, n: str(o.n) || '학생' } : null;
  }
  function labTake(k) {
    var o = labRead(function () { return w.sessionStorage; }, k);
    if (o) return o;
    o = labRead(function () { return w.localStorage; }, k);
    try { w.localStorage.removeItem(k); } catch (e) { /* 없음 */ }
    if (!o || !(Math.abs(now() - o.at) < OLD_MS)) return null;
    try { w.sessionStorage.setItem(k, JSON.stringify({ v: 1, at: o.at, s: o.s, n: o.n })); } catch (e1) { /* 새로 고침이면 다시 고르게 */ }
    return o;
  }
  function hex(s) {   /* 글 → UTF-8 → 16진수(요청 머리글에는 한글을 못 실음) */
    var b = unescape(encodeURIComponent(s)), o = '', i;
    for (i = 0; i < b.length; i += 1) o += ('0' + b.charCodeAt(i).toString(16)).slice(-2);
    return o;
  }
  function shellStu(id) {
    var demo = K.flag('demo'), L = w.Lec, k = LK + id.slice(4), lab = labTake(k), sb = null, first = null;
    var see = { t: lab ? lab.n + ' 학생 앱' : '학생으로 보기', sub: lab ? '' : SUB, end: drop,   /* 띠의 한 줄은 서버가 해 보기를 받는지 안 뒤에 적음 */
      src: 'class.html?preview=' + encodeURIComponent(id) + '&in=1' + (demo ? '&demo=1' : '') + keep() };
    var way = '', gen = 0, st = null, q = [], run = null;   /* way '' 아직 모름 · 'try' 해 보기 · 'see' 보기만 | st 연습 상태(서버가 준 그대로) | q · run 줄 세우기 */
    function drop() { try { w.sessionStorage.removeItem(k); } catch (e) { /* 없음 */ } }
    function bye() { drop(); K.plain(); }
    function show(load) {
      K.shell(id, demo, load, null, null, see);
    }
    function sub(t) { var e = d.getElementById('pvSub'); if (e && e.textContent !== t) e.textContent = t; }
    /* 서버에 한 번 묻기 → cb(상태, 글, 까닭) · 200 = 학생 함수의 답 그대로 · 0 = 서버에 안 닿음 · 503 = 그 밖(404 · 401 로 넘기면 학생 화면이 «옛 서버»로 알고 칸을 접음) */
    function ask(fn, a, cb) {
      function got(v) {
        if (v && v.ok === true) cb(200, JSON.stringify(v.r === undefined ? null : v.r), '');
        else cb(503, '', str(v && v.err) || 'http');
      }
      var v;
      if (demo) {
        try { v = w.LecMock.see(lab.s, fn, a); } catch (e) { cb(503, '', 'http'); return; }
        got(v);
        return;
      }
      sb.rpc('lec_see', { p_sid: lab.s, p_fn: fn, p_args: a }).then(function (r) {
        var st = r && r.error ? +r.status || 0 : 0;
        if (r && !r.error) { got(r.data); return; }
        cb(st ? 503 : 0, '', st === 401 ? 'login' : (st ? 'http' : 'net'));
      }, function () { cb(0, '', 'net'); });
    }
    /* 해 보기 한 번 → cb(상태, 글, 까닭) · 까닭 'gone' = 함수가 없는 서버 · 상태(st)는 잘 받은 답의 것으로 통째로 바꿈 */
    function one(fn, a, cb, live, keep) {   /* live = 아직 기다리는 물음인가(늦게 온 답이 새 상태를 덮지 않게) · keep = 답에 실린 상태를 안 받음(겹쳐 물은 읽기) */
      function got(v) {
        if (live && !live()) return;
        if (v && v.ok === true) {
          if (!keep) st = v.st === undefined ? null : v.st;
          if (v.r && typeof v.r === 'object') { if (v.r.v2) v.r.v2 = null; note(fn, a, v.r); }   /* v2 = 새 평가 길의 스위치(연습 서버가 안 받는 함수를 부름) → 지금 길로 */
          cb(200, JSON.stringify(v.r === undefined ? null : v.r), v.r && v.r.err === 'preview' ? 'own' : '');
        } else if (v && v.err === 'fn') cb(200, NO_JSON, 'fn');
        else cb(503, '', str(v && v.err) || 'http');
      }
      function gone(e, s) { return s === 404 || str(e && e.code) === 'PGRST202'; }
      var v;
      if (demo) {
        if (typeof w.LecMock.seeTry !== 'function') { cb(503, '', 'gone'); return; }
        try { v = w.LecMock.seeTry(lab.s, fn, a, st); } catch (e) { cb(503, '', gone(e, e && e.status) ? 'gone' : 'http'); return; }
        got(v);
        return;
      }
      sb.rpc('lec_see_try', { p_sid: lab.s, p_fn: fn, p_args: a, p_st: st }).then(function (r) {
        var s = r && r.error ? +r.status || 0 : 0;
        if (r && !r.error) { got(r.data); return; }
        cb(s ? 503 : 0, '', gone(r && r.error, s) ? 'gone' : (s === 401 ? 'login' : (s ? 'http' : 'net')));
      }, function () { cb(0, '', 'net'); });
    }
    /* one + 서버가 못 받은 두 가지는 저절로 한 번 더: busy = 상태 그대로 0.8초 뒤(연습 화면은 바로 답해야 해서 없음) · state = 해 본 것을 비우고 바로 */
    function twice(fn, a, cb, live, keep) {
      var b = 0, z = 0;
      function go() {
        one(fn, a, function (s, tx, er) {
          if (er === 'busy' && !b && !demo) { b = 1; setTimeout(function () { if (!live || live()) go(); }, BUSY_MS); return; }
          if (er === 'state' && !z && !keep && !has(NEED, fn)) { z = 1; st = null; zero(); side(); go(); return; }
          cb(s, tx, er);
        }, live, keep);
      }
      go();
    }
    /* 한 번에 하나씩 차례로(겹치면 뒤의 상태가 앞의 것을 덮음) · «처음부터»를 누르면 앞 부름의 답은 버림 */
    function line(fn, a, cb) { q.push([fn, a, cb]); pump(); }
    function pump() {
      var j, g = gen, t = 0;
      if (run || !q.length) return;
      j = run = q.shift();
      function fin(s, tx, er) {
        if (run !== j || g !== gen) return;
        clearTimeout(t);
        run = null;
        try { j[2](s, tx, er); } catch (e) { /* 닫힌 안쪽 창 */ }
        pump();
      }
      t = setTimeout(function () { if (run === j) fin(0, '', 'net'); }, WAIT_MS);
      twice(j[0], j[1], fin, function () { return run === j && g === gen; });
    }
    /* 아직 해 본 것이 없고 쓰는 부름도 없으면 읽기는 겹쳐 물음 = 첫 화면이 학생 앱처럼 한꺼번에 뜸(서버도 이때는 그 학생 줄을 안 건드림) */
    function bare() {
      var i, x;
      for (x in st || {}) { if (has(st, x)) return false; }   /* 서버는 해 본 것이 있는 칸만 실어 줌 */
      if (run && run[0] !== 'lec_voice_me') return false;
      for (i = 0; i < q.length; i += 1) { if (q[i][0] !== 'lec_voice_me') return false; }
      return true;
    }
    function loose(fn, a, cb) {
      var g = gen, t = setTimeout(function () { fin(0, '', 'net'); }, WAIT_MS);
      function fin(s, tx, er) {
        if (!t) return;
        clearTimeout(t); t = 0;
        if (g !== gen) return;
        try { cb(s, tx, er); } catch (e) { /* 닫힌 안쪽 창 */ }
      }
      twice(fn, a, fin, function () { return !!t && g === gen; }, true);
    }
    /* ---- 옆 칸: 이 창에서 해 본 것 · 학생의 실제 기록 */
    var SETS = {}, REAL = {}, RS = 0, RB = false, TRYS = {}, cur = '', DID = null;   /* RS 실제 기록 0 아직 · 1 읽음 · -1 못 읽음 | RB 읽는 중 */
    function zero() { TRYS = {}; DID = { n: 0, on: false, pc: 0, ok: false, rec: 0, l: [] }; }
    function did(t) { if (DID.l.indexOf(t) < 0) DID.l.push(t); }
    function note(fn, a, r) {
      var i, x, t, e, id1 = str(a && a.p_set);
      if (r.sets) {
        for (i = 0; i < r.sets.length; i += 1) { x = r.sets[i]; if (x && x.id) SETS[x.id] = { k: x.kind, t: str(x.title) }; }
        real(fn === 'lec_set_more' ? fn : 'lec_set_home', fn === 'lec_set_more' ? a : {});
      }
      if (r.ok === true) {
        if (fn === 'lec_set_test' && r['try']) { cur = id1; TRYS[r['try']] = r.kind || 'test'; DID.on = true; }
        else if (fn === 'lec_set_due' && r['try']) TRYS[r['try']] = 'due';
        else if (fn === 'lec_set_items') at(id1);
        else if (fn === 'lec_set_ans') {
          t = TRYS[str(a.p_try)]; e = r.end;
          if (t === 'due') did('쌓인 오답');
          else if (t && t !== 'end' && e) {   /* 결과 화면과 같은 셈: 전체를 보는 어휘 시험 = 맞힌 어휘 / 전체 · 그 밖 = 이 판 첫 답 */
            i = t === 'test' && !e.draw ? [+e.kn || 0, +e.total || 0] : [+e.sc || 0, +e.n || 0];
            DID.n += 1; DID.on = false; DID.pc = i[1] ? Math.floor(i[0] * 100 / i[1]) : 0; DID.ok = !!e.pass;
            TRYS[str(a.p_try)] = 'end';
          }
        } else if (fn === 'lec_set_card') did(SETS[id1] && SETS[id1].k === 'gu' ? '따라 말하기' : '외우기');
        else if (fn === 'lec_rec_done') { DID.rec += 1; did('녹음'); }
        else if (fn === 'lec_lis_save') did('듣기');
        else if (fn === 'lec_omr_save' || fn === 'lec_omr_chk_save') { t = a && a.p_d || {}; if (t.start || t.pick || t.vp || t.fix || t.end) did(fn === 'lec_omr_save' ? 'OMR 채점' : '확인 시험'); }   /* 빈 저장(시각 맞추기)은 안 적음 */
        else if (fn === 'lec_mark_set') did('장면 담기');
        else if (fn === 'lec_hk_tap') did('과제');
        else if (fn === 'lec_ask') did('질문');
        else if (fn === 'lec_voice_put') did('히즈톡');
        else if (fn === 'lec_cheer_put') did('한마디');
      }
      side();
    }
    /* 실제 기록 = 화면이 목록을 새로 받을 때마다 lec_see 로 한 번 더 읽음(연습 상태를 싣지 않음) */
    function real(fn, a) {
      var g = gen;
      if (RB) return;
      RB = true;
      ask(fn, a || {}, function (s, tx) {
        var r = null, i, x, m;
        if (g !== gen) return;
        RB = false;
        try { r = s === 200 ? JSON.parse(tx) : null; } catch (e) { r = null; }
        if (r && r.ok === true && r.sets) {
          RS = 1;
          for (i = 0; i < r.sets.length; i += 1) {
            x = r.sets[i]; m = x && x.me;
            if (!m || !x.id || (x.kind !== 'voc' && x.kind !== 'gram')) continue;
            SETS[x.id] = { k: x.kind, t: str(x.title) };
            REAL[x.id] = { tn: +m.tn || 0, best: +m.best || 0, test: str(m.test) };
            if (!cur && REAL[x.id].tn > 0) cur = x.id;
          }
        } else if (!RS) RS = -1;
        side();
      });
    }
    function at(x) { x = str(x); if (x !== cur && has(SETS, x) && SETS[x].k !== 'gu') { cur = x; side(); } }   /* 지금 연 세트(어휘 · 문법만 · 구문에는 시험이 없음) */
    function brief(e, l) {   /* 좁은 화면(한 줄)에 안 들어가면 앞의 것과 «외 몇 가지» */
      var c = d.createElement('canvas').getContext('2d'), f = w.getComputedStyle(e), i = l.length, t = l.join(' · ');
      if (!c || f.whiteSpace !== 'nowrap') return t;
      c.font = f.fontWeight + ' ' + f.fontSize + ' ' + f.fontFamily;
      while (i > 1 && c.measureText(t).width > e.clientWidth - 1) { i -= 1; t = l.slice(0, i).join(' · ') + ' 외 ' + (l.length - i) + '가지'; }
      return t;
    }
    function side() {
      var b = d.getElementById('pvHere'), m = REAL[cur], t = '', o = '', l;
      function put(k, v) { var e = d.getElementById(k); if (e && e.textContent !== v) e.textContent = v; if (e && k !== 'pvHere') e.hidden = !v; }
      if (!b) return;
      if (DID.on) t = '시험 보는 중';
      else if (DID.n) t = '시험 ' + DID.n + '번 · ' + DID.pc + '점' + (DID.ok ? ' 통과' : '');
      l = DID.l.map(function (x) { return x === '녹음' ? '녹음 ' + DID.rec + '번' : x; });
      o = l.join(' · ');
      put('pvHere', t || brief(b, l) || '아직 없음');
      put('pvHere2', t ? o : '');
      put('pvReal', !RS ? '불러오는 중' : (RS < 0 ? '지금 읽지 못했어요' : (!m || !(m.tn > 0) ? '아직 시험 기록 없음' : (m.test === 'open' && !m.best ? '시험 보는 중' : '시험 ' + m.best + '점' + (m.test === 'pass' ? ' 통과' : '') + ' · ' + m.tn + '번'))));
      put('pvRealT', m && m.tn > 0 && SETS[cur] ? SETS[cur].t : '');
    }
    /* 해 보기로 정해짐: 띠에 «처음부터» · 옆 칸 두 장 */
    function dress() {
      var b = d.querySelector('.pvb'), x = b && b.querySelector('.pvx'), r, e;
      sub(TSUB);
      see.mic = 1;
      see.side = function () { return (w.innerWidth || d.documentElement.clientWidth) >= WIDE ? SIDE_W : 0; };
      if (!b || d.getElementById('pvSide')) return;
      K.css('pvtry-css', TRY_CSS);
      d.documentElement.className += ' pvtry';
      r = d.createElement('button');
      r.type = 'button'; r.className = 'pvre'; r.id = 'pvRe'; r.textContent = '처음부터';
      r.addEventListener('click', again);
      b.insertBefore(r, x);
      e = d.createElement('aside');
      e.className = 'pvside'; e.id = 'pvSide';
      e.setAttribute('aria-label', '해 본 것과 실제 기록');
      e.innerHTML = '<div class="pvc1"><p class="l">이 창에서 해 본 것</p><p class="v" id="pvHere" aria-live="polite" aria-atomic="true"></p><p class="m" id="pvHere2" hidden></p><p class="f">닫으면 사라져요</p></div>' +
        '<div class="pvc1"><p class="l">학생의 실제 기록</p><p class="v" id="pvReal"></p><p class="m" id="pvRealT" hidden></p><p class="f">그대로예요</p></div>';
      d.body.appendChild(e);
      w.addEventListener('resize', side);
      side();
    }
    /* «처음부터» = 해 본 것을 모두 비우고 안쪽을 처음 화면으로(기록 없이 바꿔치기) */
    function again() {
      var f = d.querySelector('iframe.pvf');
      gen += 1; st = null; q = []; run = null; first = null; cur = ''; RB = false; RS = 0;
      zero(); side();
      bridge();
      if (!f) return;
      try { f.contentWindow.location.replace(see.src); } catch (e) { f.src = see.src; }
    }
    function load(cb) {
      var t = setTimeout(function () { t = 0; if (!way) sub(SUB); cb({ ok: false, msg: NETTX }); }, WAIT_MS);
      if (way === 'see') { ask('lec_home', {}, done); return; }
      twice('lec_home', {}, function (s, tx, er) {
        if (!t) return;
        if (er === 'gone') { way = 'see'; sub(SUB); ask('lec_home', {}, done); return; }   /* 옛 서버 = 지금까지의 «보기만» 그대로 */
        if (s === 200) { way = 'try'; dress(); bridge(); } else sub(er === 'forbidden' || er === 'nomatch' || er === 'busy' ? TSUB : SUB);
        done(s, tx, er);
      }, function () { return !!t; });
      function done(st, tx, er) {
        if (!t) return;
        clearTimeout(t); t = 0;
        if (st === 200) { first = { tx: tx, at: now() }; cb({ ok: true, id: id }); return; }
        if (er === 'forbidden') cb({ ok: false, retry: false, msg: '맡은 반 학생만 볼 수 있어요.' });
        else if (er === 'nomatch') cb({ ok: false, retry: false, msg: '명단에 없는 학생이에요. 선생님 화면을 새로 고친 뒤 다시 골라 주세요.' });
        else if (er === 'login') cb({ ok: false, retry: false, msg: LOGTX });
        else if (er === 'busy') cb({ ok: false, msg: BUSYTX });
        else cb({ ok: false, msg: er === 'net' ? NETTX : '학생 앱을 열지 못했어요. 잠시 뒤 다시 해 주세요.' });
      }
    }
    function args(js) {   /* 학생 열쇠와 밀린 기록(p_box)은 싣지 않음 */
      var o = null, a = {}, x;
      try { o = JSON.parse(str(js) || '{}'); } catch (e) { o = null; }
      for (x in o || {}) { if (has(o, x) && x !== 'p_key' && x !== 'p_box') a[x] = o[x]; }
      return a;
    }
    function call(fn, js, cb) {
      var f = first;
      fn = str(fn);
      if (!has(READ, fn) && !(way === 'try' && has(DOFN, fn))) { cb(200, NO_JSON); return; }
      if (fn === 'lec_home' && f) { first = null; if (now() - f.at < WAIT_MS) { cb(200, f.tx); return; } }   /* 열기 전에 읽어 본 답을 첫 물음에 한 번 넘김(같은 것을 두 번 안 읽음) */
      if (way === 'try') { (demo ? twice : (has(READ, fn) && bare() ? loose : line))(fn, args(js), function (s, tx, er) { cb(s, tx, er); }); return; }   /* 연습 화면 = 바로 답함이라 줄이 없음 */
      ask(fn, args(js), function (st, tx) { cb(st, tx); });
    }
    function bridge() {
      var g = gen;   /* «처음부터» 뒤에 앞 안쪽 창이 떠나며 묻는 것은 버림 */
      w.__lecSeeB = {
        go: way === 'try' ? 1 : 0,
        at: function (x) { if (way === 'try' && g === gen) at(x); },
        call: function (fn, js, cb) { if (g !== gen) { cb(200, NO_JSON); return; } call(fn, js, cb); },
        /* 듣기 소리 · 해설 · 수업 자료의 잠깐 주소 = 선생님 세션 + 누구를 보는지(x-lec-see) · 저장 곳의 문(정책 lec_aud_see)이 그 학생에게 열린 것만 내줌 */
        sign: function (bucket, js, cb) {
          if (bucket !== 'lec-aud' && bucket !== 'lec-doc') { cb(0, ''); return; }
          sb.auth.getSession().then(function (r) {
            var t = r && r.data && r.data.session ? str(r.data.session.access_token) : '';
            if (!t) { cb(503, ''); return null; }
            return w.fetch(L.SUPA_URL + '/storage/v1/object/sign/' + bucket, {
              method: 'POST', cache: 'no-store', body: str(js),
              headers: { 'apikey': L.SUPA_KEY, 'Authorization': 'Bearer ' + t, 'Content-Type': 'application/json', 'x-lec-see': hex(lab.s) }
            }).then(function (x) { return x.text().then(function (tx) { cb(x.status, tx); }); });
          }).then(null, function () { cb(0, ''); });
        },
        /* 연습 화면: 바로 답함(글자로) */
        now: function (fn, js) { var o = '{"st":0,"tx":""}'; if (demo) w.__lecSeeB.call(fn, js, function (st, tx, er) { o = JSON.stringify({ st: st, tx: tx, er: str(er) }); }); return o; },
        urls: function (bucket, js) { var o = null; if (demo) { try { o = w.LecMock.seeUrls(lab.s, str(bucket), JSON.parse(str(js))); } catch (e) { o = null; } } return o ? JSON.stringify(o) : ''; }
      };
    }
    zero();
    if (!L) { bye(); return; }
    if (!lab) { show(function (cb) { cb({ ok: false, retry: false, msg: '선생님 화면의 ‘학생으로 보기’에서 다시 골라 주세요.' }); }); return; }
    if (demo) {
      var M = w.LecMock, as = /[?&]as=([A-Za-z0-9_]+)/.exec(w.location.search);
      if (!M || !M.staff || typeof M.see !== 'function') { bye(); return; }
      M.staff.setMe({ email: (as ? as[1].toLowerCase() : 'benjamin') + '@his.kr' });
      bridge();
      show(load);
      return;
    }
    if (!w.supabase || !w.supabase.createClient) { bye(); return; }
    try { sb = w.supabase.createClient(L.SUPA_URL, L.SUPA_KEY); } catch (e1) { bye(); return; }
    sb.auth.getSession().then(function (r) {
      var ses = r && r.data ? r.data.session : null, em = ses && ses.user ? str(ses.user.email).toLowerCase() : '';
      if (!/@his\.kr$/.test(em)) { bye(); return; }   /* 선생님 세션이 아님 = 흔적 없이 보통 학생 화면 */
      bridge();
      show(load);
    }, bye);
  }

  var TRY_CSS =
    'html.pvtry,html.pvtry body,html.pvtry .pvst{background:#EFE8D8}html.pvtry .pvb{background:#0C4631;color:#F8F4E5}html.pvtry .pvs2{color:#DCE5DC}' +
    'html.pvtry .pvg{background:#0A3A29}html.pvtry .pvr{box-shadow:inset 0 0 0 1px #8FA898}html.pvtry .pvx:hover,html.pvtry .pvr:hover,.pvre:hover{background:#0A3A29!important}' +
    '.pvb .pvre{flex:0 0 auto;height:32px;padding:0 12px;border-radius:8px;background:transparent;color:#F8F4E5;font-size:13px;box-shadow:inset 0 0 0 1px #8FA898}.pvb .pvre:after{top:-6px;bottom:-6px}' +
    '.pvside{position:fixed;z-index:9;box-sizing:border-box;color:#1A1A18}.pvside p{margin:0;font-size:13px;line-height:19px}' +
    '.pvside .v{font-size:16px;line-height:23px;font-weight:600}' +
    '@media (min-width:900px){html.pvtry .pvst{right:264px}.pvside{top:44px;right:0;bottom:0;width:264px;padding:20px 20px 20px 4px;overflow:auto;background:#EFE8D8}' +
    '.pvc1{padding:14px 16px;margin-bottom:12px;border:1px solid #D8CFBA;border-radius:12px;background:#FFFDF8}.pvc1 .v{margin-top:4px}.pvc1 .m{margin-top:2px}.pvc1 .f{margin-top:6px}}' +
    '@media (max-width:899px){html.pvtry .pvst{top:96px}.pvside{top:44px;left:0;right:0;height:52px;display:flex;background:#FFFDF8;border-bottom:1px solid #D8CFBA}' +
    '.pvc1{flex:1 1 0;min-width:0;padding:6px 12px}.pvc1+.pvc1{border-left:1px solid #E2DAC7}.pvc1 p{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
    '.pvc1 .l{font-size:12px;line-height:17px}.pvc1 .v{font-size:14px;line-height:21px}.pvside .m,.pvside .f{display:none}}' +
    '@media (max-width:479px){html.pvtry .pvb{padding-left:12px}.pvb .pvre{padding:0 9px}}@media (max-width:374px){.pvb .pvre{padding:0 6px}}';

  /* ================================================================ 안쪽 */
  function stop(t) {
    var a = d.getElementById('app');
    if (a) a.innerHTML = '<div class="wrap"><div class="end1"><p>' + K.esc(t) + '</p></div></div>';
  }
  function toast(t) { if (w.__lecPvToast) w.__lecPvToast(t); }
  /* 어디로 나가는지 = 브라우저가 고친 꼴로 견줌(대문자 · 앞 빈칸으로 적은 주소도 같은 곳) */
  function adr(u) { var s = str((u && (u.url || u.href)) || u); try { return new w.URL(s, d.baseURI).href; } catch (e) { return s; } }
  /* 두 갈래 모두: 알림 · 일꾼 · 떠날 때 보내기 · 홈 화면 설치 없음 · 마이크는 체험만 · 안쪽 주소는 기록 없이 바꿔치기(바깥 창의 «뒤로»가 늘지 않게) */
  function guard(mic) {
    var tt = 0;
    function rej(name) { var er = new Error('preview'); try { er.name = name; } catch (e) { /* 없음 */ } return Promise.reject(er); }
    try { w.navigator.sendBeacon = function () { return true; }; } catch (e1) { /* 없음 */ }
    try {
      if (w.Notification) w.Notification.requestPermission = function (cb) { try { if (typeof cb === 'function') cb('default'); } catch (e) { /* 없음 */ } return Promise.resolve('default'); };
    } catch (e2) { /* 없음 */ }
    try { if (w.PushManager && w.PushManager.prototype) w.PushManager.prototype.subscribe = function () { return rej('NotAllowedError'); }; } catch (e3) { /* 없음 */ }
    try { if (w.ServiceWorkerContainer && w.ServiceWorkerContainer.prototype) w.ServiceWorkerContainer.prototype.register = function () { return rej('SecurityError'); }; } catch (e4) { /* 없음 */ }
    if (!mic) {
      try { if (w.navigator.mediaDevices) w.navigator.mediaDevices.getUserMedia = function () { return rej('NotAllowedError'); }; } catch (e5) { /* 없음 */ }
      try { w.SpeechRecognition = undefined; } catch (e6) { /* 없음 */ }
      try { w.webkitSpeechRecognition = undefined; } catch (e7) { /* 없음 */ }
    }
    if (w.__hisPwa) w.__hisPwa.done = true;
    d.addEventListener('click', function (e) {
      var n = e.target, h, act;
      while (n && n !== d && n.tagName !== 'A') n = n.parentNode;
      if (!n || n === d) return;
      h = n.getAttribute('href') || '';
      act = n.getAttribute('data-act');
      if (h.charAt(0) !== '#' || (act && act !== 'go') || n.getAttribute('target')) return;
      e.preventDefault();
      try { w.location.replace(h); } catch (e8) { /* 없음 */ }
    }, true);
    K.css('pvi-css', K.INNER_CSS);
    K.css('see-css', '.pvtoast{width:max-content;white-space:normal;text-align:center;border-radius:18px;box-sizing:border-box}' + (mic ? '.demo{display:none!important}' : ''));
    w.__lecPvToast = function (t) {
      var el = d.getElementById('pvToast');
      if (!el) {
        el = d.createElement('div');
        el.id = 'pvToast'; el.className = 'pvtoast';
        el.setAttribute('role', 'status'); el.setAttribute('aria-live', 'polite');
        d.body.appendChild(el);
      }
      el.textContent = t;
      void el.offsetWidth;
      el.className = 'pvtoast on';
      clearTimeout(tt);
      tt = setTimeout(function () { el.className = 'pvtoast'; }, Math.max(3200, t.length * 110));   /* 긴 글은 읽을 만큼 */
    };
  }
  /* 누르기 문지기: 가장 가까운 단추 이름을 보고 no(이름표, 이름) 이 글을 돌려주면 그 글만 띄우고 멈춤(학생 화면 코드까지 가지 않음) */
  function gate(no) {
    w.addEventListener('click', function (e) {
      var n = e.target, i, v, t, A = ['data-act', 'data-l', 'data-a', 'data-o'];
      while (n && n !== d) {
        for (i = 0; n.getAttribute && i < A.length; i += 1) {
          v = n.getAttribute(A[i]);
          if (!v) continue;
          t = no(A[i], v);
          if (t) { e.preventDefault(); e.stopImmediatePropagation(); toast(t); }
          return;
        }
        n = n.parentNode;
      }
    }, true);
  }
  function begin() { if (w.__lecStart) w.__lecStart(); else w.__lecStartQ = 1; }

  function innerTry(id) {
    var i, P = null, L = w.Lec, M = w.LecMock, r = null, of = w.fetch, SU = L ? str(L.SUPA_URL) : '';
    try { P = w.parent && w.parent !== w ? w.parent.__lecPv : null; } catch (e) { P = null; }
    if (!P || !P.ok || P.id !== id || !L || !L.DEMO || !M || w.__lecSeeMem !== 1) { stop(AGAIN); return; }
    try {
      r = M.rpc('lec_login', { p_name: '김하늘', p_pin: '1234', p_dev: '체험' });
      M.rpc('lec_consent', { p_key: r.key, p_choice: 'agree', p_ver: L.CONSENT_VER });
      for (i = 0; i < TRYNT.length; i += 1) M.ntPut(TRYNT[i]);
    } catch (e1) { r = null; }
    if (!r || !r.key) { stop(AGAIN); return; }
    w.__lecPvTry = true;
    w.localStorage.setItem(L.LS.key, JSON.stringify(r.key));
    if (typeof of === 'function') {   /* 연습 서버라 부를 일이 없지만 한 겹 더 */
      w.fetch = function (u) { return SU && adr(u).indexOf(SU) === 0 ? Promise.reject(new TypeError('preview')) : of.apply(w, arguments); };
    }
    guard(true);
    gate(function (a, v) { return a === 'data-act' && has(NOTRY, v) ? TRYTX : ''; });
    begin();
  }

  function innerStu(id) {
    var P = null, B = null, L = w.Lec, of = w.fetch, SU = L ? str(L.SUPA_URL) : '', XO = null;
    try { P = w.parent && w.parent !== w ? w.parent.__lecPv : null; B = P ? w.parent.__lecSeeB : null; } catch (e) { P = null; }
    if (!P || !P.ok || P.id !== id || !B || !L || !SU || typeof w.Response !== 'function' || w.__lecSeeMem !== 1) { stop(AGAIN); return; }
    if (B.go) { innerGo(B, L, SU, of); return; }
    w.__lecPvIn = true;
    w.__lecPvSee = true;
    w.__lecPvNoTx = NOTX;
    w.localStorage.setItem(L.LS.key, JSON.stringify('0000000000000000000000000000000000000000000000000000000000000000'));   /* 자리만 채운 열쇠(바깥이 떼고 보냄) */
    function no(fn) { if (!has(QUIET, fn)) toast(NOTX); return NO_JSON; }
    function via(f) {
      return new Promise(function (res, rej) {
        function end(st, tx) { if (st) res(new w.Response(tx, { status: st, headers: { 'Content-Type': 'application/json' } })); else rej(new TypeError('network')); }
        try { f(end); } catch (e1) { rej(new TypeError('network')); }
      });
    }
    function safe(path, m) { return /^\/storage\/v1\/object\/(?:public|sign)\//.test(path) && /^(?:get|head)?$/i.test(str(m)); }   /* 받은 잠깐 주소 · 공개 PDF 를 여는 것(읽기) */
    w.fetch = function (u, init) {
      var s = adr(u), m, body = str(init && init.body) || '{}';
      if (s.indexOf(SU) !== 0) return of.apply(w, arguments);
      s = s.slice(SU.length);
      m = /^\/rest\/v1\/rpc\/([a-z0-9_]+)$/.exec(s);
      if (m) return via(function (end) { if (has(READ, m[1])) B.call(m[1], body, end); else end(200, no(m[1])); });
      m = /^\/storage\/v1\/object\/sign\/(lec-aud|lec-doc)$/.exec(s);
      if (m) return via(function (end) { B.sign(m[1], body, end); });
      return safe(s, (init && init.method) || (u && u.method)) ? of.apply(w, arguments) : Promise.reject(new TypeError('preview'));
    };
    try {
      XO = w.XMLHttpRequest.prototype.open;
      w.XMLHttpRequest.prototype.open = function (m, u) {
        var s = adr(u);
        if (s.indexOf(SU) === 0 && !safe(s.slice(SU.length), m)) throw new Error('preview');
        return XO.apply(this, arguments);
      };
    } catch (e2) { /* 없음 */ }
    if (L.DEMO) {   /* 연습 화면: 바깥 연습 서버의 lec_see 로 */
      w.LecMock = {
        rpc: function (fn, a) {
          var r, er;
          if (!has(READ, fn)) return JSON.parse(no(fn));
          r = JSON.parse(B.now(fn, JSON.stringify(a || {})));
          if (r.st !== 200) { er = new Error('http'); er.status = r.st || 503; throw er; }
          return JSON.parse(r.tx || 'null');
        },
        fileUrls: function (bucket, paths) { var t = B.urls(bucket, JSON.stringify(paths || [])); return t ? JSON.parse(t) : null; }
      };
    }
    guard(false);
    gate(function (a, v) {
      if (a === 'data-act') return has(WHY, v) ? WHY[v] : (has(NOACT, v) ? NOTX : '');
      if (a === 'data-o') return has(NOOMR, v) || /^w\d+_\d$/.test(v) ? NOTX : '';
      return has(a === 'data-l' ? NOLIS : NOREC, v) ? NOTX : '';
    });
    w.addEventListener('keydown', function (e) {   /* 듣기 · OMR: 숫자 = 답 고르기(0 = OMR 비움) */
      if (!/^[0-5]$/.test(str(e.key)) || !d.querySelector('[data-l],[data-o]')) return;
      e.preventDefault(); e.stopImmediatePropagation(); toast(NOTX);
    }, true);
    w.addEventListener('submit', function (e) { e.preventDefault(); e.stopImmediatePropagation(); }, true);
    begin();
  }

  /* 해 보기 안쪽(12-29): 학생 화면 그대로(__lecPvTry) · 서버로 나가는 길만 바깥의 연습 부름으로 · 본 시간 · 알림은 말없이 안 보냄 */
  function innerGo(B, L, SU, of) {
    var XO = null, REC = '/storage/v1/object/lec-rec/';
    w.__lecPvTry = true;
    w.__lecPvSee = true;
    w.localStorage.setItem(L.LS.key, JSON.stringify('0000000000000000000000000000000000000000000000000000000000000000'));   /* 자리만 채운 열쇠(바깥이 떼고 보냄) */
    /* 까닭 한 줄 · 세트(lec_set_…)의 busy 는 그 화면에 글과 «다시» 단추가 있어 덮지 않음 */
    function why(er, fn) { if (er === 'own') toast(OWNTX); else if (er === 'fn') toast(BLKTX); else if (er === 'state') toast(STTX); else if (er === 'login') toast(LOGTX); else if (er === 'busy' && str(fn).indexOf('lec_set_')) toast(BUSYTX); }
    function pass(fn) { return has(READ, fn) || has(DOFN, fn); }
    function no(fn) {
      if (fn === 'lec_feed_seen') return '{"ok":true}';   /* 소식을 읽은 표시 = 이 창에서만 */
      if (!has(QUIET, fn)) toast(BLKTX);
      return NO_JSON;
    }
    function rsp(st, tx) { return new w.Response(tx, { status: st, headers: { 'Content-Type': 'application/json' } }); }
    function via(f, fn) {
      return new Promise(function (res, rej) {
        function end(st, tx, er) { why(er, fn); if (st) res(rsp(st, tx)); else rej(new TypeError('network')); }
        try { f(end); } catch (e1) { rej(new TypeError('network')); }
      });
    }
    function safe(path, m) { return /^\/storage\/v1\/object\/(?:public|sign)\//.test(path) && /^(?:get|head)?$/i.test(str(m)); }
    w.fetch = function (u, init) {
      var s = adr(u), m, me = str((init && init.method) || (u && u.method)), body;
      if (s.indexOf(SU) !== 0) return /^head$/i.test(me) ? Promise.reject(new TypeError('preview')) : of.apply(w, arguments);   /* HEAD = 새 배포를 보고 스스로 새로 읽는 것(해 보는 중에 처음으로 돌아가지 않게) */
      s = s.slice(SU.length);
      if (s.indexOf(REC) === 0 && /^post$/i.test(me)) return Promise.resolve(rsp(200, '{"Key":"' + s.slice(19).replace(/[^\w.\/-]/g, '') + '"}'));   /* 녹음 파일은 어디에도 올리지 않음 */
      body = str(init && init.body) || '{}';
      m = /^\/rest\/v1\/rpc\/([a-z0-9_]+)$/.exec(s);
      if (m) return via(function (end) { if (pass(m[1])) B.call(m[1], body, end); else end(200, no(m[1])); }, m[1]);
      m = /^\/storage\/v1\/object\/sign\/(lec-aud|lec-doc)$/.exec(s);
      if (m) return via(function (end) { B.sign(m[1], body, end); });
      return safe(s, me) ? of.apply(w, arguments) : Promise.reject(new TypeError('preview'));
    };
    try {
      XO = w.XMLHttpRequest.prototype.open;
      w.XMLHttpRequest.prototype.open = function (m, u) {
        var s = adr(u);
        if (s.indexOf(SU) === 0 && !safe(s.slice(SU.length), m)) throw new Error('preview');
        return XO.apply(this, arguments);
      };
    } catch (e2) { /* 없음 */ }
    if (L.DEMO) {
      w.LecMock = {
        rpc: function (fn, a) {
          var r, er;
          if (!pass(fn)) return JSON.parse(no(fn));
          r = JSON.parse(B.now(fn, JSON.stringify(a || {})));
          why(r.er, fn);
          if (r.st !== 200) { er = new Error('http'); er.status = r.st || 503; throw er; }
          return JSON.parse(r.tx || 'null');
        },
        recPut: function () { return Promise.resolve({ ok: true }); },
        fileUrls: function (bucket, paths) { var t = B.urls(bucket, JSON.stringify(paths || [])); return t ? JSON.parse(t) : null; }
      };
    }
    guard(true);
    w.addEventListener('click', function (e) {   /* 어느 세트를 여는지(옆 칸의 실제 기록) = 번호가 붙은 단추면 이름과 상관없이 알림 */
      var n = e.target;
      while (n && n !== d && !(n.getAttribute && n.getAttribute('data-id'))) n = n.parentNode;
      if (n && n !== d) { try { B.at(n.getAttribute('data-id')); } catch (e3) { /* 없음 */ } }
    }, true);
    gate(function (a, v) { return a === 'data-act' && has(NODO, v) ? (has(WHY, v) ? WHY[v] : BLKTX) : ''; });
    begin();
  }

  w.__lecPv0 = function (inner, id) {
    id = str(id);
    if (!/^stu-/.test(id)) { if (old0) old0(inner, id); return; }
    if (id === 'stu-try') { if (inner) innerTry(id); else shellTry(id); return; }
    if (inner) innerStu(id); else shellStu(id);
  };
})(window);
