/* 히즈클래스 · 선생님 «학생으로 보기»(SE1 · 12-28 · ES5)
   class.html 이 주소에 preview=stu-… 이 있을 때만 class-preview.js 다음에 읽음(그 밖의 학생 화면은 이 파일을 아예 안 읽음) · 띠 · 기기 틀 = class-preview.js 의 shell 그대로.
   1) 체험 학생(stu-try): 안쪽 = 연습 서버(class-mock.js)의 지어낸 학생 · 무엇이든 눌러 봄 · 저장 곳 = 이 창 메모리(닫으면 사라짐) · 진짜 서버로는 하나도 안 감
   2) 우리 학생(stu-<표>): 선생님 화면이 방금 적어 둔 이름표(his-class-see:<표>)의 학생 · 보기만
      - 바깥: 선생님 세션(@his.kr) 확인 → 서버 lec_see 로 그 학생의 첫 화면을 먼저 읽어 봄(남의 반 · 없는 학생이면 여기서 끝) → 안쪽을 엶 ·
        안쪽이 묻는 것을 선생님 세션으로 대신 물음(__lecSeeB · 글자로만 주고받음)
      - 안쪽: 학생 화면 코드 그대로 · 나가는 길(fetch)만 바꿈 = 읽는 함수 스무 가지는 바깥으로 · 나머지는 {ok:false, err:'preview'}(서버로 안 감)
      - 푸는 일 · 쓰는 일 · 녹음 · 알림은 누르면 한 줄(NOTX · 동의 · 대화 · 나가기는 저마다 까닭) · 서버(lec_see)도 읽는 함수만 받고 부를 때마다 통째로 되돌림 = 두 겹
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
  function set(s) { var o = {}, a = s.split(' '), i; for (i = 0; i < a.length; i += 1) o[a[i]] = 1; return o; }
  function has(o, k) { return Object.prototype.hasOwnProperty.call(o, k); }
  function str(v) { return v === null || v === undefined ? '' : String(v); }
  function now() { return new Date().getTime(); }

  /* 서버 lec_see 가 받는 함수와 같은 스무 가지(읽는 것만) */
  var READ = set('lec_home lec_att lec_mark_me lec_views_me lec_hk_me lec_paper lec_pdf lec_qna_peek lec_qna_list lec_family lec_range_me lec_feed_me ' +
    'lec_more lec_lis_open lec_doc_open lec_set_home lec_set_home_v2 lec_set_items lec_set_more lec_set_open_v2');
  /* 화면이 스스로 부르는 쓰기 = 말없이 넘김(누른 것이 아님) */
  var QUIET = set('lec_beat lec_beat2 lec_feed_seen lec_voice_me lec_push_on lec_push_save lec_push_off lec_lis_save lec_set_log_v2 lec_set_save_v2 lec_set_card lec_logout lec_rec_done');
  /* 우리 학생: 누르면 풀거나 · 쓰거나 · 적히거나 · 시험이 시작되는 단추(data-act). 여기 없는 것은 열고 넘겨 보는 단추 */
  var NOACT = set('agree logout kidout out kid kidadd famc meal alon alstep mark mkundo mkdel hkc hkg hkx hky vonew vosend vosend2 voc voretry voedit vodel post rpost delyes ' +
    'pwa mepwa pwainstall pwakakao s1test s1retake s1due s1aq s1Lspell s1Lguw s1Lgram s1Lgo s1Lsaym s1spk s1mic s1rec s1send s1recn s1torec s1opt s1chk s1kb');
  var WHY = { say: VOTX, agree: AGTX, logout: OUTX, kidout: OUTX, out: OUTX };   /* 까닭이 따로 있는 단추 */
  var NOLIS = set('p1 p2 p3 p4 p5 end');      /* 듣기(class-lis.js data-l): 답 고르기 · 채점 */
  var NOREC = set('go one redo yes');         /* 말하기 무대(class-rec.js data-a): 녹음 · 보내기 */
  var NOTRY = set('logout kidout out kid kidadd pwa mepwa pwainstall pwakakao meal alon alstep dreset dfill dgone');   /* 체험: 들고 나는 · 설치 · 알림 단추만 */

  /* ================================================================ 바깥 */
  function keep() { return (K.flag('fake') ? '&fake=1' : '') + (K.flag('t') ? '&t=1' : ''); }   /* 시험용 꼬리만 이어 줌 */
  /* 체험 학생에 켜 두는 연습 자료: 듣기 · 수업 자료 · 성장일지 · 과제 · 목표 횟수 · 히즈톡(지어낸 값) + 공지 셋(날짜를 적지 않아 언제 열어도 맞음) */
  var TRYQ = '&lis=1&jn=1&hk=1&goal=1&vo=1';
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
    function drop() { try { w.sessionStorage.removeItem(k); } catch (e) { /* 없음 */ } }
    function bye() { drop(); K.plain(); }
    function show(load) {
      K.shell(id, demo, load, null, null, { t: lab ? lab.n + ' 학생 앱' : '학생으로 보기', sub: SUB, end: drop,
        src: 'class.html?preview=' + encodeURIComponent(id) + '&in=1' + (demo ? '&demo=1' : '') + keep() });
    }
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
    function load(cb) {
      var t = setTimeout(function () { t = 0; cb({ ok: false, msg: NETTX }); }, WAIT_MS);
      ask('lec_home', {}, function (st, tx, er) {
        if (!t) return;
        clearTimeout(t); t = 0;
        if (st === 200) { first = { tx: tx, at: now() }; cb({ ok: true, id: id }); return; }
        if (er === 'forbidden') cb({ ok: false, retry: false, msg: '맡은 반 학생만 볼 수 있어요.' });
        else if (er === 'nomatch') cb({ ok: false, retry: false, msg: '명단에 없는 학생이에요. 선생님 화면을 새로 고친 뒤 다시 골라 주세요.' });
        else if (er === 'login') cb({ ok: false, retry: false, msg: '선생님 로그인이 풀렸어요. 선생님 화면에서 다시 들어와 주세요.' });
        else cb({ ok: false, msg: er === 'net' ? NETTX : '학생 앱을 열지 못했어요. 잠시 뒤 다시 해 주세요.' });
      });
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
      if (!has(READ, fn)) { cb(200, NO_JSON); return; }
      if (fn === 'lec_home' && f) { first = null; if (now() - f.at < WAIT_MS) { cb(200, f.tx); return; } }   /* 열기 전에 읽어 본 답을 첫 물음에 한 번 넘김(같은 것을 두 번 안 읽음) */
      ask(fn, args(js), function (st, tx) { cb(st, tx); });
    }
    function bridge() {
      w.__lecSeeB = {
        call: call,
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
        now: function (fn, js) { var o = '{"st":0,"tx":""}'; if (demo) call(fn, js, function (st, tx) { o = JSON.stringify({ st: st, tx: tx }); }); return o; },
        urls: function (bucket, js) { var o = null; if (demo) { try { o = w.LecMock.seeUrls(lab.s, str(bucket), JSON.parse(str(js))); } catch (e) { o = null; } } return o ? JSON.stringify(o) : ''; }
      };
    }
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

  /* ================================================================ 안쪽 */
  function stop(t) {
    var a = d.getElementById('app');
    if (a) a.innerHTML = '<div class="wrap"><div class="end1"><p>' + K.esc(t) + '</p></div></div>';
  }
  function toast(t) { if (w.__lecPvToast) w.__lecPvToast(t); }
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
      var n = e.target, i, v, t, A = ['data-act', 'data-l', 'data-a'];
      while (n && n !== d) {
        for (i = 0; n.getAttribute && i < 3; i += 1) {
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
      w.fetch = function (u) { return SU && str((u && (u.url || u.href)) || u).indexOf(SU) === 0 ? Promise.reject(new TypeError('preview')) : of.apply(w, arguments); };
    }
    guard(true);
    gate(function (a, v) { return a === 'data-act' && has(NOTRY, v) ? TRYTX : ''; });
    begin();
  }

  function innerStu(id) {
    var P = null, B = null, L = w.Lec, of = w.fetch, SU = L ? str(L.SUPA_URL) : '', XO = null;
    try { P = w.parent && w.parent !== w ? w.parent.__lecPv : null; B = P ? w.parent.__lecSeeB : null; } catch (e) { P = null; }
    if (!P || !P.ok || P.id !== id || !B || !L || !SU || typeof w.Response !== 'function' || w.__lecSeeMem !== 1) { stop(AGAIN); return; }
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
      var s = str((u && (u.url || u.href)) || u), m, body = str(init && init.body) || '{}';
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
        var s = str(u);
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
      return has(a === 'data-l' ? NOLIS : NOREC, v) ? NOTX : '';
    });
    w.addEventListener('keydown', function (e) {   /* 듣기: 숫자 1~5 = 답 고르기 */
      if (!/^[1-5]$/.test(str(e.key)) || !d.querySelector('[data-l]')) return;
      e.preventDefault(); e.stopImmediatePropagation(); toast(NOTX);
    }, true);
    w.addEventListener('submit', function (e) { e.preventDefault(); e.stopImmediatePropagation(); }, true);
    begin();
  }

  w.__lecPv0 = function (inner, id) {
    id = str(id);
    if (!/^stu-/.test(id)) { if (old0) old0(inner, id); return; }
    if (id === 'stu-try') { if (inner) innerTry(id); else shellTry(id); return; }
    if (inner) innerStu(id); else shellStu(id);
  };
})(window);
