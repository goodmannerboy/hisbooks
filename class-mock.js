/* 히즈 강의실 · 연습용 가짜 서버 (window.LecMock)
   ?demo=1 일 때 class-api.js 의 Lec.rpc 가 이 파일을 부릅니다. 서버 없이 화면을 시험하는 용도입니다.
   ES5 문법만 씁니다. 규칙(검사 순서 · 오류 이름 · 한도 · 가림 · 보이는 범위 · 돌려주는 모양)은
   class-setup.sql 과 똑같이 맞췄습니다. 둘이 다르면 SQL 이 기준입니다.
   - 저장: localStorage 'lec-demo-v1'(안 되면 메모리 · 자료 판 VER 이 다르면 처음 상태로) · LecMock.reset() = 처음 상태로
   - 이 파일은 class-api.js 보다 먼저 불러도 됩니다(Lec 은 부를 때 찾습니다)
   - 학생 이름은 모두 지어낸 이름입니다(저장소가 공개라 실제 학생 정보를 넣지 않습니다)
   - 시연 자료: 김하늘 = 동의 전(첫 화면이 동의 화면) · 박구름 = 기록 안 함 · 이바다 13강 = 선생님 확인 ·
     12강 = 공개 끝 · 14강 ANALYSIS~06번 = 사흘 뒤 공개 끝 · 질문 세 상태 × 두 종류 · 오가을 = 명단에서 빠진 학생 ·
     강노을 = 로그인이 하루 잠긴 학생(선생님 «잠금 풀기»)
   - 선생님 판정은 SQL lec__staff 처럼 로그인 이메일만 봅니다(staff.setMe({email}) · user_metadata 는 보지 않음).
     선생님이 아닌 로그인(setMe(null) 또는 다른 주소)은 강의실 표가 빈 것처럼 보이고(읽기 []) 쓰면 막히며,
     선생님 함수는 'forbidden'. 학생 기기 열쇠는 sha256 해시(kh)로만 저장 · 기기 목록은 lec_keys 함수로만 */
(function (w) {
  'use strict';

  var STORE = 'lec-demo-v1';
  var VER = 5;
  var CONSENT_VER = 'v1-2026-11';   /* class-setup.sql lec__consent_ver() 와 같게 */
  var SEOUL = 9 * 3600000;
  var MINUTE = 60000, HOUR = 3600000, DAY = 86400000;
  var MAX_DUR = 21600, MAX_BITS = 2160;
  var ME = { name: 'Benjamin', admin: true };

  var ID = {
    L1: '5eed0000-0000-4000-8000-000000000001',
    L2: '5eed0000-0000-4000-8000-000000000002',
    L3: '5eed0000-0000-4000-8000-000000000003',
    L4: '5eed0000-0000-4000-8000-000000000004',
    L5: '5eed0000-0000-4000-8000-000000000005',
    L6: '5eed0000-0000-4000-8000-000000000006',
    L7: '5eed0000-0000-4000-8000-000000000007',
    TEST: '5eed0000-0000-4000-8000-000000000099',
    Q1: '5eedc0de-0000-4000-8000-000000000001',
    A1: '5eedc0de-0000-4000-8000-000000000002',
    Q2: '5eedc0de-0000-4000-8000-000000000003',
    Q3: '5eedc0de-0000-4000-8000-000000000004',
    A3: '5eedc0de-0000-4000-8000-000000000005',
    Q4: '5eedc0de-0000-4000-8000-000000000006',
    A4: '5eedc0de-0000-4000-8000-000000000007',
    Q5: '5eedc0de-0000-4000-8000-000000000008',
    Q6: '5eedc0de-0000-4000-8000-000000000009',
    A6: '5eedc0de-0000-4000-8000-000000000010'
  };

  var mem = null;
  var memOnly = false;

  function L() {
    var x = w.Lec;
    if (!x) throw new Error('Lec missing');
    return x;
  }
  function isArr(v) { return Object.prototype.toString.call(v) === '[object Array]'; }
  function has(o, k) { return Object.prototype.hasOwnProperty.call(o, k); }
  function clone(v) { return v === undefined ? undefined : JSON.parse(JSON.stringify(v)); }
  function pad(n, k) { var s = String(n); while (s.length < k) s = '0' + s; return s; }
  function str(v) { return v == null ? '' : String(v); }

  /* ---------------------------------------------- 열쇠 해시(SQL lec__kh = sha256(UTF-8) 16진 64자) */

  var SHA_K = [
    0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
    0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
    0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
    0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
    0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
    0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
    0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
    0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2
  ];
  var SHA_H = [0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19];

  function utf8(s) {
    var out = [], i, c, c2;
    for (i = 0; i < s.length; i += 1) {
      c = s.charCodeAt(i);
      if (c >= 0xd800 && c <= 0xdbff && i + 1 < s.length) {
        c2 = s.charCodeAt(i + 1);
        if (c2 >= 0xdc00 && c2 <= 0xdfff) { c = 0x10000 + ((c - 0xd800) << 10) + (c2 - 0xdc00); i += 1; }
      }
      if (c < 0x80) out.push(c);
      else if (c < 0x800) out.push(0xc0 | (c >> 6), 0x80 | (c & 63));
      else if (c < 0x10000) out.push(0xe0 | (c >> 12), 0x80 | ((c >> 6) & 63), 0x80 | (c & 63));
      else out.push(0xf0 | (c >> 18), 0x80 | ((c >> 12) & 63), 0x80 | ((c >> 6) & 63), 0x80 | (c & 63));
    }
    return out;
  }
  function rotr(x, n) { return (x >>> n) | (x << (32 - n)); }
  function sha256hex(s) {
    var b = utf8(s), n = b.length, h = SHA_H.slice(), wv = [], i, j, o;
    var a, bb, c, dd, e, f, g, hh, s0, s1, t1, t2, hi, lo, out = '', x;
    b.push(0x80);
    while (b.length % 64 !== 56) b.push(0);
    hi = Math.floor(n / 0x20000000); lo = (n * 8) >>> 0;
    b.push((hi >>> 24) & 255, (hi >>> 16) & 255, (hi >>> 8) & 255, hi & 255,
           (lo >>> 24) & 255, (lo >>> 16) & 255, (lo >>> 8) & 255, lo & 255);
    for (i = 0; i < b.length; i += 64) {
      for (j = 0; j < 16; j += 1) {
        o = i + 4 * j;
        wv[j] = (b[o] << 24) | (b[o + 1] << 16) | (b[o + 2] << 8) | b[o + 3];
      }
      for (j = 16; j < 64; j += 1) {
        s0 = rotr(wv[j - 15], 7) ^ rotr(wv[j - 15], 18) ^ (wv[j - 15] >>> 3);
        s1 = rotr(wv[j - 2], 17) ^ rotr(wv[j - 2], 19) ^ (wv[j - 2] >>> 10);
        wv[j] = (wv[j - 16] + s0 + wv[j - 7] + s1) | 0;
      }
      a = h[0]; bb = h[1]; c = h[2]; dd = h[3]; e = h[4]; f = h[5]; g = h[6]; hh = h[7];
      for (j = 0; j < 64; j += 1) {
        s1 = rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25);
        t1 = (hh + s1 + ((e & f) ^ (~e & g)) + SHA_K[j] + wv[j]) | 0;
        s0 = rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22);
        t2 = (s0 + ((a & bb) ^ (a & c) ^ (bb & c))) | 0;
        hh = g; g = f; f = e; e = (dd + t1) | 0; dd = c; c = bb; bb = a; a = (t1 + t2) | 0;
      }
      h[0] = (h[0] + a) | 0; h[1] = (h[1] + bb) | 0; h[2] = (h[2] + c) | 0; h[3] = (h[3] + dd) | 0;
      h[4] = (h[4] + e) | 0; h[5] = (h[5] + f) | 0; h[6] = (h[6] + g) | 0; h[7] = (h[7] + hh) | 0;
    }
    for (i = 0; i < 8; i += 1) {
      x = (h[i] >>> 0).toString(16);
      out += '00000000'.slice(x.length) + x;
    }
    return out;
  }
  /* lec__kh(null) = null */
  function kh(s) { return s == null ? null : sha256hex(String(s)); }

  /* Postgres 의 round(반올림은 0에서 먼 쪽) */
  function rhaz(x) { return x < 0 ? -Math.round(-x) : Math.round(x); }

  /* ---------------------------------------------------------------- 시각 */

  function nowMs() {   /* V2-1: window.__lecSrvOff = 서버 시각 − 폰 시각(ms · 처음 0 = 예전 그대로) */
    var off = 0;
    try { off = typeof w.__lecSrvOff === 'number' && isFinite(w.__lecSrvOff) ? w.__lecSrvOff : 0; } catch (e) { off = 0; }
    return Math.floor(L().now() + off);
  }
  function today() { return L().isoDay(nowMs()); }

  /* 서버(PostgREST)가 주는 timestamptz 꼴: 2026-11-15T07:12:33.123+00:00 (소수 끝 0 은 뺌) */
  function pgts(ms) {
    var d = new Date(Math.floor(ms));
    var s = d.getUTCFullYear() + '-' + pad(d.getUTCMonth() + 1, 2) + '-' + pad(d.getUTCDate(), 2) +
            'T' + pad(d.getUTCHours(), 2) + ':' + pad(d.getUTCMinutes(), 2) + ':' + pad(d.getUTCSeconds(), 2);
    var f = d.getUTCMilliseconds();
    if (f) s += '.' + pad(f, 3).replace(/0+$/, '');
    return s + '+00:00';
  }
  function tms(v) {
    var t = L().ts(v);
    return isFinite(t) ? t : NaN;
  }
  /* 오늘(서울)에서 off 일 뒤의 날짜 */
  function dayStr(off) {
    var p = today().split('-');
    var d = new Date(Date.UTC(+p[0], +p[1] - 1, +p[2] + off));
    return d.getUTCFullYear() + '-' + pad(d.getUTCMonth() + 1, 2) + '-' + pad(d.getUTCDate(), 2);
  }
  /* 오늘에서 off 일 뒤, 서울 hh:mm 의 ms */
  function atMs(off, hh, mm) {
    var p = dayStr(off).split('-');
    return Date.UTC(+p[0], +p[1] - 1, +p[2], hh, mm) - SEOUL;
  }

  /* ---------------------------------------------------------- 저장소 */

  /* 열쇠 줄은 해시(kh)만 둠: 누가 열쇠 글자(key)로 줄을 넣어도 저장할 때 해시로 바꾸고 key 는 뺌
     (class-setup.sql 의 옛 key 열 → kh 옮기기와 같음 · 연습 화면이 직접 넣는 줄도 이 길로) */
  function hashKeys(d) {
    var i, k;
    if (!d || !isArr(d.key)) return;
    for (i = 0; i < d.key.length; i += 1) {
      k = d.key[i];
      if (k && typeof k === 'object' && has(k, 'key')) {
        if (k.kh == null) k.kh = kh(k.key);
        delete k.key;
      }
    }
    d.key = d.key.filter(function (x) { return x && x.kh != null; });
  }

  function save(d) {
    hashKeys(d);
    mem = d;
    if (memOnly) return;
    try { w.localStorage.setItem(STORE, JSON.stringify(d)); } catch (e) { memOnly = true; }
  }

  function load() {
    var d = null, raw = null;
    if (!memOnly) {
      try { raw = w.localStorage.getItem(STORE); } catch (e) { memOnly = true; }
    }
    if (memOnly) d = mem;
    else if (raw) {
      try { d = JSON.parse(raw); } catch (e2) { d = null; }
    }
    if (!d || d.v !== VER) { d = seed(); save(d); }
    if (ensureTest(d)) save(d);
    if (c2Ensure(d)) save(d);   /* C2 시연 자료(아래 C2 절) */
    if (c2Many(d)) save(d);     /* ?manyexams=1 = 시험 여럿(아래 C2 절) · 아니면 넣었던 것을 걷어 냄 */
    if (pdfEnsure(d)) save(d);  /* P1: files 칸 · 저장 곳 목록 */
    if (skEnsure(d)) save(d);   /* K1: school_keys 칸(서버 기본값 '{}' 과 같게) */
    if (s1Ensure(d)) save(d);   /* S1: 단어 · 구문 · 문법 시연 자료(아래 S1 절) */
    if (bxEnsure(d)) save(d);   /* BX1: 보관함 시연 자료(아래 BX1 절) */
    if (rxEnsure(d)) save(d);   /* RX1: 말하기 무대 시연 자료(아래 RX1 절) · ?rx=0 = 넣었던 것을 걷어 냄 */
    if (fdEnsure(d)) save(d);   /* FD1: 볼 사람을 정한 폴더(아래 FD1 절) · ?fold=1 일 때만 */
    if (liEnsure(d)) save(d);   /* LI1: 듣기 · 수업 자료 연습 자료(아래 LI1 절) · ?lis=1 */
    if (omEnsure(d)) save(d);   /* OM1: OMR 채점 연습 자료(파일 끝 OM1 절) · ?omr=1 일 때만 */
    if (cdlEnsure(d)) save(d);  /* CDL: 목표 표 · 본 횟수(아래 CDL 절) */
    if (cdlGoal(d)) save(d);    /* CDL: ?goal=1 = 목표 · 여러 번 본 연습 자료 · 아니면 넣었던 것을 걷어 냄 */
    return d;
  }
  function skEnsure(d) {
    var ch = false, i;
    for (i = 0; i < d.lecture.length; i += 1) {
      if (!isArr(d.lecture[i].school_keys)) { d.lecture[i].school_keys = []; ch = true; }
    }
    return ch;
  }
  function pdfEnsure(d) {
    var ch = false, i;
    if (!isArr(d.objects)) { d.objects = []; ch = true; }
    for (i = 0; i < d.lecture.length; i += 1) {
      if (!has(d.lecture[i], 'files')) { d.lecture[i].files = []; ch = true; }
    }
    return ch;
  }

  /* &t=1 이면 길이 0 강의가 있게(없을 때만 넣음) · t=1 이 아니면 그 강의와 딸린 기록을 걷어 냄
     (같은 브라우저에서 t=1 을 한 번 열었더라도 그냥 ?demo=1 목록에 «길이 0 시험 강의»가 보이지 않게) */
  function ensureTest(d) {
    var i;
    if (!L().TEST) {
      var n0 = d.lecture.length + d.progress.length + d.session.length + d.qna.length;
      var keep = function (x) { return x.id !== ID.TEST && x.lecture_id !== ID.TEST; };
      d.lecture = d.lecture.filter(keep);
      d.progress = d.progress.filter(keep);
      d.session = d.session.filter(keep);
      d.qna = d.qna.filter(keep);
      return d.lecture.length + d.progress.length + d.session.length + d.qna.length !== n0;
    }
    for (i = 0; i < d.lecture.length; i += 1) { if (d.lecture[i].id === ID.TEST) return false; }
    d.lecture.push(lectureRow({
      id: ID.TEST, title: '길이 0 시험 강의', book: '시험용', yt: 'Tloen4cudDo', dur: 0,
      chapters: [{ t: 0, title: '처음' }, { t: 20, title: '중간' }],
      class_ids: ['*'], lesson_on: dayStr(-1), posted_on: dayStr(-1), created_by: 'Benjamin',
      created_at: pgts(atMs(-1, 17, 30)), updated_at: pgts(atMs(-1, 17, 30))
    }));
    return true;
  }

  /* ---------------------------------------------------------- 처음 자료 */

  function lectureRow(o) {
    var t = pgts(nowMs());
    return {
      id: o.id, title: str(o.title), book: str(o.book), yt: str(o.yt), dur: o.dur | 0,
      chapters: o.chapters || [], class_ids: o.class_ids || [],
      lesson_on: o.lesson_on || null, posted_on: o.posted_on || today(), until: o.until || null,
      hidden: !!o.hidden, created_by: str(o.created_by),
      created_at: o.created_at || t, updated_at: o.updated_at || t,
      lesson_more: o.lesson_more || [], runner: o.runner || {}, lesson_cls: o.lesson_cls || {},
      files: o.files || [],   /* P1(11-16) 필기 PDF [{p, n, b}] */
      school_keys: o.school_keys || []   /* K1(11-18) 볼 학교 */
    };
  }

  function stu(id, name, tel) { return { id: id, name: name, intake: { parentContact: '010-0000-' + tel } }; }

  function seed() {
    var X = L();
    var d = { v: VER, seededAt: pgts(nowMs()), classes: [], lecture: [], progress: [], session: [], qna: [], key: [], fail: [], consent: [] };

    d.classes = [
      { id: 'c-g1a', name: '고1 A반', owner: 'Joey', students: [
        stu('s1001', '김하늘', '1234'), stu('s1002', '이바다', '2345'), stu('s1003', '박구름', '3456'),
        stu('s1004', '최새봄', '4567'), stu('s1005', '정단비', '5678')
      ] },
      /* 서은별은 일부러 정단비와 같은 id(s1005): 학원 자료에 실제로 있는 «같은 번호 다른 학생»을 시험하려고 */
      { id: 'c-g2b', name: '고2 B반', owner: 'Dana', students: [
        stu('s2001', '한겨울', '1111'), stu('s2002', '윤가람', '2222'), stu('s1005', '서은별', '3333'),
        stu('s2003', '강노을', '4444')
      ] }
    ];
    /* 강노을 = 지금 로그인이 하루 잠긴 학생(선생님 «잠금 풀기» 시연): 3분 간격으로 15번 틀림 · 마지막이 40분 전 */
    (function () {
      var i, t0 = nowMs() - 40 * MINUTE;
      for (i = 0; i < 15; i += 1) {
        d.fail.push({ who: 'k:s2003|강노을', at: pgts(t0 - (14 - i) * 3 * MINUTE), lock: i === 14 ? 'day' : '' });
      }
    })();

    function lec(id, off, title, book, dur, cls, by, chs, until) {
      var ch = [], i;
      for (i = 0; i < chs.length; i += 1) ch.push({ t: chs[i][0], title: chs[i][1] });
      var made = pgts(atMs(off >= 0 ? -1 : off, off >= 0 ? 21 : 17, 0));
      d.lecture.push(lectureRow({
        id: id, title: title, book: book, yt: 'Tloen4cudDo', dur: dur, chapters: ch, class_ids: cls,
        lesson_on: dayStr(off), posted_on: dayStr(off), until: until == null ? null : dayStr(until),
        created_by: by, created_at: made, updated_at: made
      }));
    }
    lec(ID.L1, -5, '4과 01~06번', '공통영어2 YBM(박) 교과서 본문', 2820, ['c-g1a'], 'Benjamin', [
      [0, '오늘 볼 지문'], [11, '01번 · 과학을 모두에게: 1달러 미만 종이 현미경'],
      [612, '02번 · 현미경이 방치된 이유와 새로운 만남'], [1213, '03번 · 최소 요구 사항과 가격·성능 사이의 선택'],
      [1707, '04번 · 종이로 만든 현미경의 뛰어난 장점'], [2163, '05번 · 진단 외의 쓰임과 과학의 역할'],
      [2567, '06번 · 공동체를 위한 기술: 3D 프린팅 인공 팔다리']
    ]);
    lec(ID.L2, -5, '13강 04~16번', '올림포스 기출 고1', 6064, ['c-g1a'], 'Benjamin', [
      [0, '오늘 볼 지문'], [11, '04번 · 착시를 만들어 다른 생물로 변신하는 문어'],
      [541, '05번 · 당대엔 낯설었던 위대한 작곡가들의 독창성'], [914, '06~07번 · 미완성 작품과 생산성 · 뇌의 재구조화'],
      [1841, '08~09번 · 살 곳을 찾아 이동하는 생물 종 · 반전 안경 실험'], [2624, '10~11번 · 관심사에 열정적인 독자들 · 탁월함의 연결'],
      [3680, '12~13번 · 도시의 경제 같은 뇌 · 시간에 과제 맞추기'], [4742, '14~15번 · 마감일 실험 · 판단력까지 빼앗는 로봇'],
      [5644, '16번 · 가상 회의의 제약과 창의성']
    ]);
    lec(ID.L3, -3, '4회 33~40번', '능수능란 실력', 4757, ['c-g2b'], 'Dana', [
      [0, '오늘 볼 지문'], [11, '33번 · 자연에서 영감을 얻은 혁신적인 설계'],
      [514, '34번 · 시민 저널리즘에 관한 비판과 옹호'], [1080, '35번 · 성공적인 관리자의 주요 역량'],
      [1548, '36번 · 차용어가 받아들여지는 과정'], [2224, '37번 · 윤년의 도입 이유와 역법의 변천'],
      [3008, '38번 · 주제를 섞어 배우는 학습법의 이점'], [3562, '39번 · 법 집행의 정부 감독에 관한 관점들'],
      [4206, '40번 · 기후 변화 교육의 효과를 높이는 방법']
    ]);
    lec(ID.L4, -2, '18~32번', '고1 10월 전국연합학력평가', 4502, ['*'], 'Benjamin', [
      [0, '오늘 볼 지문'], [11, '18번 · 연수 비용 지원 요청'],
      [407, '19번 · 방학 직전 나의 심경 변화'], [774, '20~21번 · 세계 시민 정체성 · 경력을 바꾸는 새 접근'],
      [1673, '22번 · 전통과 문화가 만든 시간 인식'], [2057, '23~24번 · 내부 고발자 보호 · 미래에 대한 환상'],
      [2927, '29~30번 · 불멸 생물 연구 · 발전소 보조금'], [3772, '31번 · 생성형 AI 가 열 수 있는 미래'],
      [4193, '32번 · 귀 기울였음을 보여 주기']
    ]);
    lec(ID.L5, -2, '14강 ANALYSIS~06번', '올림포스 기출 고1', 3131, ['c-g1a'], 'Joey', [
      [0, '오늘 볼 지문'], [11, 'ANALYSIS · 더 천천히 번식하는 인간의 전략'],
      [25, '01번 · 재생 가능 에너지 시설에 필요한 화석 연료'], [634, '02번 · 과학적 발견의 공유와 의존'],
      [1091, '03번 · 냄새와 소리로 하는 식물의 의사소통'], [1712, '04번 · 세 가지 버전 가격 전략'],
      [2234, '05번 · 없는 것을 보게 하는 개념'], [2692, '06번 · 경쟁과 갈등 속 인간 생각의 진화']
    ], 3);   /* 사흘 뒤 공개 끝(«M.D까지 볼 수 있어요») */
    /* 공개 예정(모레): 학생에게는 안 보임 */
    lec(ID.L6, 2, '14강 07~12번', '올림포스 기출 고1', 3420, ['c-g1a'], 'Benjamin', [
      [0, '오늘 볼 지문'], [11, '07번'], [590, '08번'], [1160, '09번'], [1730, '10번'], [2300, '11번'], [2870, '12번']
    ]);
    /* 공개 끝(어제까지): 목록에는 남고 볼 수는 없음 */
    lec(ID.L7, -20, '12강 01~08번', '올림포스 기출 고1', 3900, ['c-g1a'], 'Benjamin', [
      [0, '오늘 볼 지문'], [11, '01번'], [480, '02번'], [960, '03번'], [1450, '04번'], [1980, '05번'],
      [2520, '06~07번'], [3300, '08번']
    ], -1);
    if (X.TEST) ensureTest(d);

    /* C1 · 출결(히즈북스 자료를 흉내 · 읽기만): 두 반 모두 날마다 수업(고1 A 18:00~19:30 · 고2 B 19:00~20:30) */
    (function () {
      var wk = ['일', '월', '화', '수', '목', '금', '토'];
      function sched(st, en) {
        var tm = {}, i;
        for (i = 0; i < wk.length; i += 1) tm[wk[i]] = { start: st, end: en };
        return { days: wk.slice(), times: tm };
      }
      d.classes[0].schedule = sched('18:00', '19:30');
      d.classes[1].schedule = sched('19:00', '20:30');
      function dk(off) { return dayStr(off).replace(/-/g, '.'); }
      function ym(off) { return dayStr(off).slice(0, 7); }
      function cin(off, hh, mm) { return { 'in': pad(hh, 2) + ':' + pad(mm, 2), t: atMs(off, hh, mm) }; }
      function row(id, k) { if (!d.app[id]) d.app[id] = {}; if (!d.app[id][k]) d.app[id][k] = (k === 'records' ? [] : {}); return d.app[id][k]; }
      var main, ck, i, sid;
      d.app = { main: { records: [], checkins: {}, noShowExcused: {}, sessions: {}, mkup: {}, closedDays: [dk(-1)] } };
      main = d.app.main;
      /* 20일 전(L7 · 공개 끝): 고1 A 다섯 모두 등원(달 줄 pt-ck) */
      ck = row('pt-ck-' + ym(-20), 'checkins');
      for (i = 1; i <= 5; i += 1) ck['s100' + i + '|' + dk(-20)] = cin(-20, 17, 50);
      /* 5일 전(L1 · L2): 김하늘 · 이바다 · 최새봄 등원 · 박구름 안 옴 · 정단비 결석 예정(달 줄 pt-old) */
      ['s1001', 's1002', 's1004'].forEach(function (s) { main.checkins[s + '|' + dk(-5)] = cin(-5, 17, 55); });
      row('pt-old-' + ym(-5), 'noShowExcused')['s1005|' + dk(-5)] = { reason: '병원', t: atMs(-6, 20, 0) };
      /* 4일 전(L2 의 둘째 수업일): 이바다만 안 옴 */
      ['s1001', 's1003', 's1004', 's1005'].forEach(function (s) { main.checkins[s + '|' + dk(-4)] = cin(-4, 17, 52); });
      /* 3일 전(L3): 윤가람만 안 옴 */
      ['s2001', 's1005', 's2003'].forEach(function (s) { main.checkins[s + '|' + dk(-3)] = cin(-3, 18, 50); });
      /* 2일 전(L4 · L5): 최새봄은 등원을 찍었다가 지움(달 줄의 지움 표식이 더 늦음) · 한겨울은 안 왔지만 보강이 잡힘 ·
         강노을은 등원 기록 없이 일지에 «지각» */
      ['s1001', 's1002', 's1003', 's1005', 's2002'].forEach(function (s) { main.checkins[s + '|' + dk(-2)] = cin(-2, 17, 55); });
      main.checkins['s1004|' + dk(-2)] = cin(-2, 17, 50);
      row('pt-ck-' + ym(-2), 'checkins')['s1004|' + dk(-2)] = { del: 1, t: atMs(-2, 18, 5) };
      main.mkup['s2001|' + dk(1)] = { cid: 'c-g2b', start: '16:00', end: '17:30', from: dk(-2), t: atMs(-1, 12, 0) };
      row('pt-rec-' + ym(-2), 'records').push({
        classId: 'c-g2b', studentId: 's2003', date: dk(-2), attendance: '지각', editT: atMs(-2, 20, 40)
      });
      for (i = 0; i < d.lecture.length; i += 1) {
        sid = d.lecture[i].id;
        /* L2 는 이틀에 나눠 한 수업(5일 전 · 4일 전) */
        if (sid === ID.L2) d.lecture[i].lesson_more = [dayStr(-4)];
        /* L1 은 워크북 번호가 지문 이름과 다른 지문이 있는 강의(C3 회색 표 · C7 멈춤 · 보기용 값) */
        if (sid === ID.L1) {
          d.lecture[i].runner = {
            days: [dayStr(-5)], start: '19:02', items: [
              { no: '01', at: 11, stop: 600, board: 1, wb: '01' },
              { no: '02', at: 612, stop: 1200, board: 2, wb: '02' },
              { no: '03', at: 1213, stop: 1695, board: 3, wb: '5-6' },
              { no: '04', at: 1707, stop: 2150, board: 4, wb: '3,5' },
              { no: '05', at: 2163, stop: 2555, board: 5, wb: '' },
              { no: '06', at: 2567, stop: 2810, board: 6, wb: '06' }
            ]
          };
        }
        /* L5 는 실행기 txt 의 [온라인 클래스] 묶음이 들어온 강의(보기용 값) */
        if (sid === ID.L5) {
          d.lecture[i].runner = {
            days: [dayStr(-2)], start: '22:52', items: [
              { no: 'ANALYSIS', at: 11, stop: 16, board: 1, wb: 'ANALYSIS' },
              { no: '01', at: 25, stop: 625, board: 2, wb: '01', q: [ 
                ['evident', '분명히 나타나는', '포괄적인', '현대의', '중추적인'],
                ['predation', '포식', '활용', '피난처', '착각'],
                ['insecurity', '불안', '주인공', '소음', '결핍']] },
              { no: '02', at: 634, stop: 1082, board: 3, wb: '02', q: [ 
                ['glean', '얻다', '넘어서다', '유도하다', '돌리다'],
                ['comprehensive', '포괄적인', '분명히 나타나는', '재미없는', '청각적인'],
                ['holistic', '전체적인', '주관식의', '불리한', '근본적인']] },
              { no: '03', at: 1091, stop: 1703, board: 4, wb: '03', q: [ 
                ['exceed', '넘어서다', '유도하다', '울림을 주다', '배제시키다'],
                ['utilization', '활용', '어린 동물', '안도감', '정밀 농업']] },
              { no: '04', at: 1712, stop: 2225, board: 5, wb: '04', q: [ 
                ['take advantage of', '이용하다', '참여하다', '설명하다', '돌아가다']] },
              { no: '05', at: 2234, stop: 2683, board: 6, wb: '05' },
              { no: '06', at: 2692, stop: 3122, board: 7, wb: '06' }
            ]
          };
        }
      }
    })();

    /* 진도 · 보기 기록: [며칠 전, 시, 분, 시작 비율, 끝 비율, 배속, 기기] */
    var sn = 0;
    function watch(sid, sname, lid, list) {
      var l = null, i, dur, secs = [], watched = 0, first = null, last = null, done = null, pos = 0, bits, pct;
      for (i = 0; i < d.lecture.length; i += 1) { if (d.lecture[i].id === lid) l = d.lecture[i]; }
      dur = l.dur;
      for (i = 0; i < list.length; i += 1) {
        var s = list[i];
        var a = Math.round(s[3] * dur), b = Math.round(s[4] * dur);
        var real = Math.round((b - a) / s[5]);
        var t0 = atMs(s[0], s[1], s[2]), t1 = t0 + real * 1000;
        secs = X.addSpan(secs, a, b);
        watched += real;
        first = first === null ? t0 : Math.min(first, t0);
        last = last === null ? t1 : Math.max(last, t1);
        pos = b;
        bits = X.bmFromSecs(secs, dur);
        pct = X.bmPct(bits, dur);
        if (done === null && pct >= 90) done = t1;
        sn += 1;
        d.session.push({
          id: '5eed5e55-0000-4000-8000-' + pad(sn, 12), sid: sid, sname: sname, lecture_id: lid,
          started_at: pgts(t0), ended_at: pgts(t1), watched: real, from_s: a, to_s: b, dev: s[6], rate: s[5]
        });
      }
      bits = X.bmFromSecs(secs, dur);
      d.progress.push({
        sid: sid, lecture_id: lid, sname: sname, seen: bits, watched: watched, pos: pos,
        pct: X.bmPct(bits, dur), sessions: list.length,
        first_at: pgts(first), last_at: pgts(last), done_at: done === null ? null : pgts(done),
        done_by: null, done_note: '', done_by_at: null
      });
    }
    var HN = 's1001|김하늘', BD = 's1002|이바다', GR = 's1003|박구름', SB = 's1004|최새봄', GW = 's2001|한겨울', GR2 = 's2002|윤가람';
    watch(HN, '김하늘', ID.L1, [[-4, 20, 10, 0, 0.55, 1, '아이폰'], [-3, 21, 0, 0.55, 0.96, 1, '윈도우 PC']]);
    watch(HN, '김하늘', ID.L2, [[-1, 19, 30, 0, 0.45, 1, '아이폰']]);
    watch(BD, '이바다', ID.L1, [[-4, 21, 0, 0, 1, 1.5, '안드로이드 폰']]);
    watch(BD, '이바다', ID.L2, [[-3, 20, 0, 0, 0.30, 1, '안드로이드 폰']]);
    watch(BD, '이바다', ID.L4, [[-1, 18, 40, 0, 0.62, 1.25, '안드로이드 폰']]);
    watch(GR, '박구름', ID.L1, [[-2, 22, 0, 0, 0.30, 1, '아이패드'], [-1, 21, 30, 0.45, 0.70, 1, '아이패드']]);
    watch(SB, '최새봄', ID.L1, [[-3, 19, 0, 0, 0.92, 1, '윈도우 PC']]);
    watch(SB, '최새봄', ID.L2, [[-2, 18, 30, 0, 0.90, 1.25, '윈도우 PC']]);
    watch(SB, '최새봄', ID.L5, [[-1, 20, 0, 0, 0.25, 1, '윈도우 PC']]);
    watch(GW, '한겨울', ID.L3, [[-2, 21, 0, 0, 0.60, 1, '윈도우 PC'], [-1, 20, 30, 0.60, 0.97, 1, '아이폰']]);
    watch(GW, '한겨울', ID.L4, [[-1, 22, 0, 0, 0.48, 1, '아이폰']]);
    watch(GR2, '윤가람', ID.L3, [[-2, 19, 30, 0, 0.35, 1, '안드로이드 태블릿']]);
    /* 명단에서 빠진 학생(할 일 띠 «그만둔 학생 기록»): 다른 줄 뒤에 넣어 위 보기 기록 id 가 그대로 */
    var GA = 's0901|오가을';
    watch(GA, '오가을', ID.L4, [[-4, 19, 0, 0, 0.40, 1, '아이폰']]);

    /* 이바다 13강 = 선생님 확인(교실에서 워크북 확인) · 자동 완료와 따로 */
    var pi;
    for (pi = 0; pi < d.progress.length; pi += 1) {
      if (d.progress[pi].sid === BD && d.progress[pi].lecture_id === ID.L2) {
        d.progress[pi].done_by = 'Joey';
        d.progress[pi].done_note = '교실에서 워크북 확인';
        d.progress[pi].done_by_at = pgts(atMs(-2, 15, 0));
      }
    }

    /* 기록 동의: 김하늘 · 정단비 · 서은별 = 동의 전 · 박구름 = 기록 안 함 · 나머지 = 기록함(지금 판) */
    function agree(sid, choice, off, hh, mm) {
      d.consent.push({ sid: sid, choice: choice, ver: CONSENT_VER, at: pgts(atMs(off, hh, mm)) });
    }
    agree(BD, 'agree', -4, 20, 52);
    agree(GR, 'none', -2, 21, 58);
    agree(SB, 'agree', -3, 18, 56);
    agree(GW, 'agree', -3, 9, 5);
    agree(GR2, 'agree', -2, 19, 25);
    agree(GA, 'agree', -4, 18, 58);

    /* 질문 · 답변: 세 상태(답변 대기 · 답 있음 안 읽음 · 읽음) × 두 종류(content · tech) */
    function qa(o) {
      d.qna.push({
        id: o.id, lecture_id: o.l, parent: o.p || null, sid: o.sid || null, sname: o.sn || null,
        teacher: o.t || null, at_s: o.at == null ? null : o.at, body: o.b,
        private: !!o.pv, kind: o.k || 'content', stu_seen: !!o.seen, deleted: false, created_at: pgts(o.c)
      });
    }
    qa({ id: ID.Q1, l: ID.L1, sid: BD, sn: '이바다', at: 560, c: atMs(-4, 21, 20),
         b: '01번에서 which 앞에 쉼표가 있을 때와 없을 때 해석이 어떻게 달라지나요?' });
    qa({ id: ID.A1, l: ID.L1, p: ID.Q1, t: 'Joey', seen: true, c: atMs(-3, 10, 30),
         b: '쉼표가 있으면 앞 내용을 덧붙여 설명하는 쓰임이라 «그리고 그것은»처럼 이어서 해석해요. 쉼표가 없으면 바로 앞 명사를 꾸며 줍니다.' });
    qa({ id: ID.Q2, l: ID.L1, sid: HN, sn: '김하늘', at: 1265, pv: true, c: atMs(-3, 22, 5),
         b: '03번 마지막 문장에서 it 이 가리키는 것이 무엇인지 잘 모르겠어요.' });
    qa({ id: ID.Q3, l: ID.L2, sid: BD, sn: '이바다', at: 1900, k: 'tech', c: atMs(-3, 20, 40),
         b: '08번에서 영상이 자꾸 멈춰요. 다시 열어도 같아요.' });
    qa({ id: ID.A3, l: ID.L2, p: ID.Q3, t: 'Joey', c: atMs(-2, 9, 0),
         b: '영상 파일을 다시 올려 두었어요. 지금은 끊기지 않으니 다시 열어 보세요.' });
    qa({ id: ID.Q4, l: ID.L2, sid: SB, sn: '최새봄', at: 3700, pv: true, c: atMs(-2, 19, 10),
         b: '12번에서 뇌를 도시의 경제에 빗댄 부분이 무슨 뜻인지 다시 설명해 주실 수 있나요?' });
    qa({ id: ID.A4, l: ID.L2, p: ID.Q4, t: 'Joey', pv: true, c: atMs(-1, 10, 0),
         b: '뇌가 쓸 수 있는 에너지를 도시의 예산처럼 나눠 쓴다는 비유예요. 다음 수업에서 그림으로 다시 볼게요.' });
    qa({ id: ID.Q5, l: ID.L5, sid: SB, sn: '최새봄', at: 780, k: 'tech', c: atMs(-1, 20, 30),
         b: '끝까지 봤는데 진도가 25%에서 더 올라가지 않아요.' });
    qa({ id: ID.Q6, l: ID.L3, sid: GW, sn: '한겨울', at: 1500, k: 'tech', c: atMs(-2, 21, 50),
         b: '35번부터 소리가 작아요. 제 기기 문제일까요?' });
    qa({ id: ID.A6, l: ID.L3, p: ID.Q6, t: 'Dana', seen: true, c: atMs(-1, 9, 30),
         b: '영상 소리를 조금 키워 두었어요. 그래도 작으면 수업 때 말해 주세요.' });

    /* 들어가기 열쇠(가짜 값 · 표에는 해시만 · 시험은 'dede' + 60자리 번호를 열쇠로 씀) */
    function dkey(n) { return 'dede' + pad(n, 60); }
    function key(n, sid, rid, pin, sname, cls, dev, by, c0, l0) {
      d.key.push({ kh: kh(dkey(n)), sid: sid, rid: rid, pin: pin, sname: sname, cls: cls, dev: dev, made_by: by, created_at: pgts(c0), last_at: pgts(l0) });
    }
    key(1, HN, 's1001', '1234', '김하늘', ['c-g1a'], '아이폰', '', atMs(-4, 20, 5), atMs(-1, 19, 30));
    key(2, HN, 's1001', '1234', '김하늘', ['c-g1a'], '윈도우 PC', '', atMs(-3, 20, 55), atMs(-3, 22, 10));
    key(3, BD, 's1002', '2345', '이바다', ['c-g1a'], '안드로이드 폰', '', atMs(-4, 20, 50), atMs(-1, 18, 40));
    key(4, SB, 's1004', '4567', '최새봄', ['c-g1a'], '윈도우 PC', '', atMs(-3, 18, 55), atMs(-1, 20, 0));
    key(5, GW, 's2001', '', '한겨울', ['c-g2b'], '개인 링크', 'Dana', atMs(-3, 9, 0), atMs(-1, 22, 0));
    return d;
  }

  /* ---------------------------------------------------------- 서버 도움 함수 */

  function roster(d) { return L().rosterFrom(d.classes); }

  /* 받은 열쇠를 해시해서 찾음(SQL: where kh = lec__kh(p_key)) */
  function findKey(d, k) {
    var i, h;
    if (k == null) return null;
    h = kh(k);
    for (i = 0; i < d.key.length; i += 1) { if (d.key[i].kh === h) return d.key[i]; }
    return null;
  }
  function findLecture(d, id) {
    var i;
    for (i = 0; i < d.lecture.length; i += 1) { if (d.lecture[i].id === id) return d.lecture[i]; }
    return null;
  }
  function findProgress(d, sid, lid) {
    var i;
    for (i = 0; i < d.progress.length; i += 1) {
      if (d.progress[i].sid === sid && d.progress[i].lecture_id === lid) return d.progress[i];
    }
    return null;
  }
  function findQna(d, id) {
    var i;
    if (id == null) return null;
    for (i = 0; i < d.qna.length; i += 1) { if (d.qna[i].id === id) return d.qna[i]; }
    return null;
  }

  /* K1(11-18) 볼 학교: 학생 열쇠 → 학교 열쇠(lec__sch_of · lec__schs) · 강의 칸과 맞대기(lec__sch_ok · 빈 칸 = 반 전체 · 학교 빈칸 학생은 다 보임) */
  function schMapOf(d) { return L().schMap ? L().schMap(d.classes) : {}; }
  function schOf(d, skey) { return schMapOf(d)[skey] || []; }
  function schOk(l, sch) { return !L().schOk || L().schOk(l && l.school_keys, sch || []); }

  /* lec__open_s(K1 · 옛 lec__open + 볼 학교 · sch 를 안 주면 학교 빈칸처럼 다 보임) */
  function isOpen(l, cls, sch) {
    if (!l || l.hidden) return false;
    var t = today(), po = l.posted_on || t, ids = l.class_ids || [], i;
    if (po > t) return false;
    if (!cls || !cls.length) return false;
    if (!schOk(l, sch)) return false;
    if (ids.indexOf('*') >= 0) return true;
    for (i = 0; i < cls.length; i += 1) { if (ids.indexOf(cls[i]) >= 0) return true; }
    return false;
  }

  /* 기록 동의 한 줄(학생 열쇠마다 하나) */
  function findConsent(d, sid) {
    var c = d.consent || [], i;
    for (i = 0; i < c.length; i += 1) { if (c[i].sid === sid) return c[i]; }
    return null;
  }
  /* lec__agreed: 지금 판에 «기록함» */
  function agreed(d, sid) {
    var c = findConsent(d, sid);
    return !!c && c.choice === 'agree' && c.ver === CONSENT_VER;
  }
  /* lec__ended: 한국 시각 오늘 > until */
  function ended(l) { return !!l && l.until != null && today() > l.until; }

  /* 답이 달렸나(질문 목록 answered · lec_qdel 과 같은 규칙):
     처음 질문 = 지우지 않은 선생님 답이 하나라도 · 덧붙인 글 = 그 뒤에 달린 선생님 답이 있으면 */
  function answered(d, x) {
    var i, t;
    if (x.teacher != null) return false;
    for (i = 0; i < d.qna.length; i += 1) {
      t = d.qna[i];
      if (t.teacher == null || t.deleted) continue;
      if (x.parent == null) {
        if (t.parent === x.id) return true;
      } else if (t.parent === x.parent && tms(t.created_at) > tms(x.created_at)) {
        return true;
      }
    }
    return false;
  }

  /* lec__classes 의 담당 선생님 칸처럼 앞뒤 빈칸(띄어쓰기 · 탭 · 줄바꿈)을 뺌 */
  function trimWs(s) { return str(s).replace(/^[ \t\n\v\f\r]+|[ \t\n\v\f\r]+$/g, ''); }
  function myClassIds(d, name) {
    var out = [], i, c, id;
    for (i = 0; i < d.classes.length; i += 1) {
      c = d.classes[i];
      if (!c || typeof c !== 'object' || isArr(c)) continue;
      id = L().jtext(c.id);
      if (id == null || id === '') continue;
      if (trimWs(L().jtext(c.owner)) === name && out.indexOf(id) < 0) out.push(id);
    }
    return out;
  }
  /* lec__can: 관리자는 모두 · 선생님은 그 학생이 내 반에 있고 그 반이 이 강의를 보는 반(또는 «전체»)일 때 */
  function can(d, l, skey) {
    if (!ME) return false;
    if (ME.admin) return true;
    var mine = myClassIds(d, ME.name), rs = roster(d), ids = l.class_ids || [], i, j, cid;
    for (i = 0; i < rs.length; i += 1) {
      if (rs[i].skey !== skey) continue;
      for (j = 0; j < rs[i].cls.length; j += 1) {
        cid = rs[i].cls[j];
        if (mine.indexOf(cid) >= 0 && (ids.indexOf(cid) >= 0 || ids.indexOf('*') >= 0)) return true;
      }
    }
    return false;
  }

  /* Postgres least/greatest 는 null 을 건너뜀 */
  function tsPick(a, b, wantMin) {
    if (a == null) return b == null ? null : b;
    if (b == null) return a;
    var x = tms(a), y = tms(b);
    if (wantMin) return y < x ? b : a;
    return y > x ? b : a;
  }

  /* 강의 길이가 바뀌면 그 강의 진도를 다시 계산(lec__dur_changed) */
  function durChanged(d, lid, dur) {
    var X = L(), i, p, pc, now = pgts(nowMs());
    for (i = 0; i < d.progress.length; i += 1) {
      p = d.progress[i];
      if (p.lecture_id !== lid) continue;
      pc = X.bmPct(p.seen, dur);
      p.pct = pc;
      p.done_at = pc >= 90 ? (p.done_at || now) : null;
    }
    if (cdlOn()) cdlDur(d, lid);   /* CDL: 본 횟수도 다시 셈(아래 CDL 절) */
  }

  /* lec__move: 이름이 바뀐 학생의 기록을 새 열쇠로 */
  function move(d, oldSid, newSid, sname) {
    var X = L(), i, j, p, q, now = pgts(nowMs());
    if (oldSid == null || newSid == null || oldSid === newSid) return;
    var s1b = s1Before(d, oldSid, newSid);   /* S1 트리거 흉내(아래 S1 절) */
    for (i = 0; i < d.progress.length; i += 1) {
      p = d.progress[i];
      if (p.sid !== newSid) continue;
      q = null;
      for (j = 0; j < d.progress.length; j += 1) {
        if (d.progress[j].sid === oldSid && d.progress[j].lecture_id === p.lecture_id) q = d.progress[j];
      }
      if (!q) continue;
      var ql = q.last_at == null ? -Infinity : tms(q.last_at), pl = p.last_at == null ? -Infinity : tms(p.last_at);
      var nv = {
        seen: X.bmOr(q.seen, p.seen, MAX_BITS),
        watched: p.watched + q.watched,
        sessions: p.sessions + q.sessions,
        pos: ql > pl ? q.pos : p.pos,
        first_at: tsPick(p.first_at, q.first_at, true),
        last_at: tsPick(p.last_at, q.last_at, false),
        done_at: tsPick(p.done_at, q.done_at, true),
        done_by: p.done_by != null ? p.done_by : (q.done_by == null ? null : q.done_by),
        done_note: p.done_by == null ? (q.done_note == null ? '' : q.done_note) : p.done_note,
        done_by_at: p.done_by == null ? (q.done_by_at == null ? null : q.done_by_at) : p.done_by_at
      };
      p.seen = nv.seen; p.watched = nv.watched; p.sessions = nv.sessions; p.pos = nv.pos;
      p.first_at = nv.first_at; p.last_at = nv.last_at; p.done_at = nv.done_at;
      p.done_by = nv.done_by; p.done_note = nv.done_note; p.done_by_at = nv.done_by_at;
    }
    for (i = 0; i < d.progress.length; i += 1) {
      p = d.progress[i];
      if (p.sid === oldSid && !findProgress(d, newSid, p.lecture_id)) p.sid = newSid;
    }
    d.progress = d.progress.filter(function (x) { return x.sid !== oldSid; });
    for (i = 0; i < d.progress.length; i += 1) {
      p = d.progress[i];
      if (p.sid !== newSid) continue;
      var l = findLecture(d, p.lecture_id), pc = X.bmPct(p.seen, l ? l.dur : 0);
      p.sname = sname == null ? p.sname : sname;
      p.pct = pc;
      p.done_at = pc >= 90 ? (p.done_at || now) : p.done_at;
    }
    var tabs = [d.session, d.qna, d.key], t;
    for (t = 0; t < tabs.length; t += 1) {
      for (i = 0; i < tabs[t].length; i += 1) {
        if (tabs[t][i].sid === oldSid) {
          tabs[t][i].sid = newSid;
          tabs[t][i].sname = sname == null ? tabs[t][i].sname : sname;
        }
      }
    }
    /* 동의는 새 열쇠에 이미 있으면 그것을 두고, 없으면 옮김 */
    var cs = d.consent || [];
    if (!findConsent(d, newSid)) {
      for (i = 0; i < cs.length; i += 1) { if (cs[i].sid === oldSid) cs[i].sid = newSid; }
    }
    d.consent = cs.filter(function (c) { return c.sid !== oldSid; });
    for (i = 0; i < d.fail.length; i += 1) {
      if (d.fail[i].who === 'k:' + oldSid) d.fail[i].who = 'k:' + newSid;
    }
    s1After(d, oldSid, newSid, s1b);
    if (cdlOn()) cdlMove(d, oldSid, newSid);   /* CDL 트리거 lec__goal_mv(아래 CDL 절) */
  }

  /* ---------------------------------------------------------- 학생 화면 함수(SQL 과 같은 차례) */

  function lec_login(d, a) {
    var X = L();
    var name = X.norm(a.p_name), pin = str(a.p_pin).replace(/[^0-9]/g, '');
    var n = X.clen(name);
    if (n < 1 || n > 40 || X.clen(pin) !== 4) return { ok: false, err: 'input' };
    var now = nowMs(), i;
    d.fail = d.fail.filter(function (f) { return !(tms(f.at) < now - DAY); });
    d.key = d.key.filter(function (k) { return !(k.made_by === '' && tms(k.last_at) < now - 365 * DAY); });
    /* 잠금을 세는 대상: 친 이름이 명단의 한 학생에게만 맞으면 그 학생 열쇠(k:), 아니면 친 이름(n:) */
    var rs = roster(d), cnt = 0, one = null;
    for (i = 0; i < rs.length; i += 1) {
      if (rs[i].nname === name) { cnt += 1; one = rs[i].skey; }
    }
    var who = cnt === 1 ? 'k:' + one : 'n:' + name;
    var dayAt = null, minAt = null, f10 = 0, f24 = 0, f, t;
    for (i = 0; i < d.fail.length; i += 1) {
      f = d.fail[i];
      if (f.who !== who) continue;
      t = tms(f.at);
      if (t > now - 10 * MINUTE) f10 += 1;
      if (t > now - DAY) f24 += 1;
      if (f.lock === 'day' && t > now - DAY) dayAt = dayAt === null ? t : Math.max(dayAt, t);
      if ((f.lock === 'min' || f.lock === 'day') && t > now - 10 * MINUTE) minAt = minAt === null ? t : Math.max(minAt, t);
    }
    if (dayAt !== null) return { ok: false, err: 'locked', day: true, secs: Math.max(1, Math.ceil((dayAt + DAY - now) / 1000)) };
    if (minAt !== null) return { ok: false, err: 'locked', day: false, secs: Math.max(1, Math.ceil((minAt + 10 * MINUTE - now) / 1000)) };
    var hit = [], r;
    for (i = 0; i < rs.length; i += 1) {
      if (rs[i].nname === name && rs[i].pins.indexOf(pin) >= 0) hit.push(rs[i]);
    }
    if (hit.length === 0) {
      var lock = f24 + 1 >= 15 ? 'day' : (f10 + 1 >= 5 ? 'min' : '');
      d.fail.push({ who: who, at: pgts(now), lock: lock });
      if (lock === 'day') return { ok: false, err: 'locked', day: true, secs: 86400 };
      if (lock === 'min') return { ok: false, err: 'locked', day: false, secs: 600 };
      return { ok: false, err: 'nomatch' };
    }
    if (hit.length > 1) return { ok: false, err: 'many' };
    r = hit[0];
    d.fail = d.fail.filter(function (x) { return x.who !== who && x.who !== 'k:' + r.skey; });
    var key = X.hex64();
    d.key.push({
      kh: kh(key), sid: r.skey, rid: r.rid, pin: pin, sname: r.sname, cls: (r.cls || []).slice(), sch: schOf(d, r.skey),
      dev: X.left(str(a.p_dev), 40), made_by: '', created_at: pgts(now), last_at: pgts(now)
    });
    return { ok: true, key: key, name: r.sname };
  }

  function lec_home(d, a) {
    var k = findKey(d, a.p_key);
    if (!k) return { ok: false, err: 'key' };
    var rs = roster(d), i, x, hit = false, sname = null, cls = null, same = 0, c = null;
    for (i = 0; i < rs.length; i += 1) {
      x = rs[i];
      if (!(x.skey === k.sid || (k.rid !== '' && x.rid === k.rid))) continue;
      if (x.skey === k.sid) { hit = true; sname = x.sname; cls = x.cls; }
      else { same += 1; c = x; }
    }
    if (!hit && same === 1) {
      if (k.pin !== '' && c.pins.indexOf(k.pin) >= 0) {
        move(d, k.sid, c.skey, c.sname);
        hit = true; sname = c.sname; cls = c.cls;
      }
    }
    var now = pgts(nowMs());
    if (!hit) {
      k.cls = [];
      k.last_at = now;
      return { ok: false, err: 'gone' };
    }
    k.sname = sname;
    k.cls = (cls || []).slice();
    k.sch = schOf(d, k.sid);   /* K1: cls 처럼 앱을 열 때 맞춤 */
    k.last_at = now;

    var list = [], l, p, n, j, q, mine = false;
    for (i = 0; i < d.lecture.length; i += 1) {
      l = d.lecture[i];
      if (!isOpen(l, cls, k.sch)) continue;
      /* §8-227 al_mine = 내 반을 겨눈 열린 강의가 있음(위 isOpen 이 학교까지 봄 · lec_push_on 의 show 와 같은 강의 규칙 · 켬 · 열쇠는 안 봄 · «전체» 강의는 안 셈) */
      if (!mine && pCls(l.class_ids).some(function (c) { return (cls || []).indexOf(c) >= 0; })) mine = true;
      p = findProgress(d, k.sid, l.id);
      n = 0;
      for (j = 0; j < d.qna.length; j += 1) {
        x = d.qna[j];
        if (x.lecture_id !== l.id || x.teacher == null || x.stu_seen || x.deleted || x.parent == null) continue;
        q = findQna(d, x.parent);
        if (q && q.sid === k.sid && !q.deleted) n += 1;
      }
      list.push({
        o: i, ord: l.lesson_on || l.posted_on, ca: tms(l.created_at),
        v: {
          id: l.id, title: l.title, book: l.book, yt: l.yt, dur: l.dur, chapters: l.chapters,
          lesson_on: l.lesson_on, posted_on: l.posted_on,
          until: l.until == null ? null : extUntil(d, l, k), ended: endedK(d, l, k),
          pct: p ? p.pct : 0, pos: p ? p.pos : 0, watched: p ? p.watched : 0, seen: p ? p.seen : '',
          first_at: p ? p.first_at : null, last_at: p ? p.last_at : null, done_at: p ? p.done_at : null,
          confirmed: !!p && p.done_by != null,
          ans_new: n
        }
      });
    }
    /* SQL 차례: coalesce(lesson_on, posted_on) 오름차순 → created_at 오름차순 */
    list.sort(function (A, B) {
      if (A.ord !== B.ord) return A.ord < B.ord ? -1 : 1;
      if (A.ca !== B.ca) return A.ca - B.ca;
      return A.o - B.o;
    });
    var out = [];
    for (i = 0; i < list.length; i += 1) out.push(list[i].v);
    var cs = findConsent(d, k.sid);
    var res = {
      ok: true, me: { name: sname },
      consent: cs ? { choice: cs.choice, ver: cs.ver, at: cs.at } : null,
      consent_ver: CONSENT_VER,
      lectures: out,
      al_mine: mine
    };
    if (r1On()) res.srv = 2;   /* R1: 성공 답에만 서버 표시(실패 답 key · gone 에는 없음) */
    return res;
  }

  function lec_consent(d, a) {
    var k = findKey(d, a.p_key);
    if (!k) return { ok: false, err: 'key' };
    var ch = a.p_choice == null ? '' : a.p_choice;
    /* R1: agree 만 받음(있던 none 줄은 그대로) · R1 전 서버는 none 도 받음 */
    if (ch !== 'agree' && (r1On() || ch !== 'none')) return { ok: false, err: 'input' };
    if (a.p_ver !== CONSENT_VER) return { ok: false, err: 'ver', ver: CONSENT_VER };
    if (!d.consent) d.consent = [];
    var c = findConsent(d, k.sid), now = pgts(nowMs());
    if (!c) {
      c = { sid: k.sid, choice: ch, ver: a.p_ver, at: now };
      d.consent.push(c);
    } else {
      c.choice = ch; c.ver = a.p_ver; c.at = now;
    }
    return { ok: true, choice: c.choice, ver: c.ver, at: c.at };
  }

  /* R1: lec_beat = lec_beat2(…, 늦은 줄 아님 · 벽시계 없음 · 어디서 없음) 껍데기 · R1 전 서버는 옛 lec_beat 그대로(보기 칸 셋 없음) */
  function lec_beat(d, a) { return beatCore(d, a, false, null, null); }
  function lec_beat2(d, a) { return beatCore(d, a, a.p_late, a.p_wall, a.p_via); }

  function beatCore(d, a, pLate, pWall, pVia) {
    var X = L();
    var R1 = r1On();
    var k = findKey(d, a.p_key);
    if (!k) return { ok: false, err: 'key' };
    var l = findLecture(d, a.p_lecture);
    if (!l || !isOpen(l, k.cls, k.sch)) return { ok: false, err: 'lecture' };
    if (endedK(d, l, k)) return { ok: false, err: 'ended' };
    if (!agreed(d, k.sid)) return { ok: false, err: 'no_consent' };
    if (a.p_session == null) return { ok: false, err: 'input' };

    /* 배속은 0.25~2 로 자름. 인정 초 상한 = 경과 × 배속(이번 보기에서 가장 빠른 배속 · 1 아래는 1) + 30,
       새로 켜지는 칸 상한은 배속과 상관없이 벽시계 2배 그대로(1배일 때는 지난 결과와 같음) */
    var rate = a.p_rate == null ? 1 : +a.p_rate;
    rate = Math.min(2, Math.max(0.25, rate));
    var nowN = nowMs(), now = pgts(nowN);
    var dur = l.dur || 0, pd = a.p_dur == null ? 0 : a.p_dur;
    if (dur <= 0 && pd >= 30 && pd <= MAX_DUR) {
      l.dur = pd;               /* updated_at 은 그대로(SQL 에 갱신 장치가 없음) */
      durChanged(d, l.id, pd);  /* 길이 바뀜 처리는 아래 «session» 오류가 나도 남음 */
      dur = pd;
    }
    var n = dur > 0 ? Math.ceil(dur / 10) : 0;
    var seenIn = str(a.p_seen);
    var vin = /^[01]{0,2160}$/.test(seenIn) ? seenIn : '';
    /* CDL(12-01) 보기 칸: p_mine = 글자열('' 포함 · 0/1 · 2160자까지)이면 새 앱 길 · 없거나 틀린 꼴이면 옛 앱 길(아래) */
    var CDL = cdlOn();
    var vMine = CDL && typeof a.p_mine === 'string' && /^[01]*$/.test(a.p_mine) && a.p_mine.length <= 2160 ? a.p_mine : null;
    var vSm = null, sSeen0;

    var s = null, i, isNew = false;
    for (i = 0; i < d.session.length; i += 1) { if (d.session[i].id === a.p_session) s = d.session[i]; }
    if (!s) {
      var f0 = Math.max(a.p_from == null ? 0 : a.p_from, 0);
      s = {
        id: a.p_session, sid: k.sid, sname: k.sname, lecture_id: l.id, started_at: now, ended_at: now,
        watched: 0, from_s: f0, to_s: f0, dev: X.left(str(a.p_dev), 40), rate: rate
      };
      if (R1) { s.asked = null; s.via = null; s.late = false; }
      d.session.push(s);
      isNew = true;
    }
    if (s.sid !== k.sid || s.lecture_id !== l.id) return { ok: false, err: 'session' };
    s.rate = Math.max(s.rate == null ? 1 : s.rate, rate);

    var r = Math.max(1, s.rate);
    var ela = (nowN - tms(s.ended_at)) / 1000;
    /* R1 늦은 줄(새 보기 + p_late + 폰이 잰 벽시계 초 > 0): W = least(벽시계, 길이×4+600, 21600) · 인정 W×배속+30 · 새 칸 W+30 */
    var late = R1 && isNew && pLate === true && (pWall == null ? 0 : pWall) > 0;
    var wl = Math.min(Math.max(pWall == null ? 0 : pWall, 0), Math.max(dur, 0) * 4 + 600, MAX_DUR);
    var capW = late ? wl + 30 : (isNew ? 150 : Math.max(90, rhaz(ela) + 30));
    var cap = late ? rhaz(wl * r) + 30 : (isNew ? rhaz(120 * r) + 30 : Math.max(90, rhaz(ela * r) + 30));
    var scale = a.p_scale == null ? 1 : +a.p_scale;
    if (!(isFinite(scale) && scale > 0)) scale = 1;
    if (scale !== 1) { /* 연습용만: 빨리 도는 가짜 재생기 */
      cap = Math.max(0, Math.round(cap * scale));
      capW = Math.max(0, Math.round(capW * scale));
    }
    var delta = Math.min(Math.max((a.p_total == null ? 0 : a.p_total) - s.watched, 0), cap);

    var old = { watched: s.watched, from_s: s.from_s, to_s: s.to_s };
    if (isNew) s.started_at = pgts(nowN - delta * 1000);
    s.ended_at = now;
    s.watched = old.watched + delta;
    s.from_s = Math.min(old.from_s, Math.max(a.p_from == null ? old.from_s : a.p_from, 0));
    s.to_s = Math.max(old.to_s, Math.min(a.p_to == null ? 0 : a.p_to, MAX_DUR));
    if (R1) {   /* 보기 칸: asked = 청한 초의 가장 큰 값 · via = 처음 온 값(소문자 · 숫자 · _ 1~12자) · late = 늦은 줄로 인정 */
      s.asked = Math.max(s.asked == null ? 0 : s.asked, a.p_total == null ? 0 : a.p_total, 0);
      if (s.via == null) s.via = typeof pVia === 'string' && /^[a-z0-9_]{1,12}$/.test(pVia) ? pVia : null;
      s.late = !!s.late || late;
    }
    sSeen0 = s.seen == null ? null : s.seen;
    if (vMine !== null) {   /* CDL: 이 보기에서 본 칸을 진도 칸과 같은 새 칸 상한으로 합침 */
      vSm = X.bmOr(s.seen, vMine, Math.ceil(Math.min(delta, capW) / 5) + 2);
      if (n > 0) vSm = vSm.slice(0, n);
      s.seen = vSm;
    }

    var p = findProgress(d, k.sid, l.id);
    if (!p) {
      p = {
        sid: k.sid, lecture_id: l.id, sname: k.sname, seen: '', watched: 0, pos: 0, pct: 0, sessions: 0,
        first_at: now, last_at: now, done_at: null, done_by: null, done_note: '', done_by_at: null
      };
      if (cdlCols()) p.laps = 0;   /* CDL 칸 기본값 */
      d.progress.push(p);
    }
    var vOld = p.seen == null ? '' : str(p.seen), vOpct = p.pct;
    var seen = X.bmOr(p.seen, vin, Math.ceil(Math.min(delta, capW) / 5) + 2);
    if (n > 0) seen = seen.slice(0, n);
    var pct = X.bmPct(seen, dur);
    if (CDL && vMine === null && seen.indexOf('1') >= 0 && seen !== vOld) {   /* CDL 옛 앱: 이번에 진도에 새로 켜진 칸만 보기 칸에 */
      var vAdd = '', j;
      for (j = 0; j < seen.length; j += 1) vAdd += seen.charAt(j) === '1' && vOld.charAt(j) !== '1' ? '1' : '0';
      if (vAdd.indexOf('1') >= 0) {
        vSm = X.bmOr(s.seen, vAdd, 2160);
        s.seen = vSm;
      }
    }
    var pos = Math.max(0, Math.min(a.p_pos == null ? 0 : a.p_pos, dur > 0 ? dur : MAX_DUR));
    p.sname = k.sname;
    p.seen = seen;
    p.watched = p.watched + delta;
    p.pos = pos;
    p.pct = pct;
    p.sessions = p.sessions + (isNew ? 1 : 0);
    p.last_at = now;
    p.done_at = p.done_at || (pct >= 90 ? now : null);
    if (!CDL) return { ok: true, pct: pct, watched: p.watched, done: pct >= 90, dur: dur, seen: seen };
    /* CDL 본 횟수: 보기 칸이나 진도(%)가 바뀐 때만 다시 셈 · 바닥 = 영상으로 90% 이상이면 1회
       (셈 = 아래 CDL 절 cdlLaps · 앞 칸 pre_seen 은 beat 가 안 고침) */
    if ((vSm !== null && vSm !== sSeen0) || pct !== vOpct) p.laps = cdlStored(d, p);
    else if (typeof p.laps !== 'number') p.laps = 0;
    return { ok: true, pct: pct, watched: p.watched, done: pct >= 90, dur: dur, seen: seen, laps: p.laps };
  }

  function lec_qna_list(d, a) {
    var X = L();
    var k = findKey(d, a.p_key);
    if (!k) return { ok: false, err: 'key' };
    var l = findLecture(d, a.p_lecture);
    if (!l || !isOpen(l, k.cls, k.sch)) return { ok: false, err: 'lecture' };
    var i, x, q, unread = [];
    /* 이번에 처음 읽는 답이 달린 내 질문(unread): 읽음 표시와 함께 모음 */
    for (i = 0; i < d.qna.length; i += 1) {
      x = d.qna[i];
      if (x.parent == null || x.lecture_id !== l.id || x.teacher == null || x.stu_seen) continue;
      q = findQna(d, x.parent);
      if (q && q.sid === k.sid) {
        x.stu_seen = true;
        if (!x.deleted && unread.indexOf(x.parent) < 0) unread.push(x.parent);
      }
    }
    var rows = [];
    for (i = 0; i < d.qna.length; i += 1) {
      x = d.qna[i];
      if (x.lecture_id !== l.id || x.deleted) continue;
      q = x.parent == null ? null : findQna(d, x.parent);
      if (q && q.deleted) continue;
      var mine = x.sid != null && x.sid === k.sid;
      if (x.parent == null ? !mine : !(q && q.sid != null && q.sid === k.sid)) continue;   /* 내 질문과 거기 달린 글만 */
      rows.push({
        o: i, ca: tms(x.created_at),
        v: {
          id: x.id, parent: x.parent, at_s: x.at_s, body: x.body,
          private: true,
          kind: q && q.kind != null ? q.kind : (x.kind != null ? x.kind : 'content'),
          created_at: x.created_at, mine: mine, teacher: x.teacher != null,
          who: x.teacher != null ? x.teacher : (mine ? '나' : X.mask(x.sname)),
          answered: answered(d, x),
          unread: x.parent == null && unread.indexOf(x.id) >= 0
        }
      });
    }
    rows.sort(function (A, B) { return (A.ca - B.ca) || (A.o - B.o); });
    var out = [];
    for (i = 0; i < rows.length; i += 1) out.push(rows[i].v);
    return { ok: true, items: out };
  }

  function lec_ask(d, a) {
    var X = L();
    var k = findKey(d, a.p_key);
    if (!k) return { ok: false, err: 'key' };
    var l = findLecture(d, a.p_lecture);
    if (!l || !isOpen(l, k.cls, k.sch)) return { ok: false, err: 'lecture' };
    if (endedK(d, l, k)) return { ok: false, err: 'ended' };
    if (!agreed(d, k.sid)) return { ok: false, err: 'no_consent' };
    var body = X.btrim(str(a.p_body)), bn = X.clen(body);
    var kind = a.p_kind == null ? 'content' : a.p_kind;
    if (bn < 1 || bn > 1000 || (kind !== 'content' && kind !== 'tech')) return { ok: false, err: 'input' };
    var nowN = nowMs(), cnt = 0, i;
    for (i = 0; i < d.qna.length; i += 1) {
      if (d.qna[i].sid === k.sid && tms(d.qna[i].created_at) > nowN - HOUR) cnt += 1;
    }
    if (cnt >= 20) return { ok: false, err: 'many' };
    var q = null;
    if (a.p_parent != null) {
      q = findQna(d, a.p_parent);
      if (q && !(q.lecture_id === l.id && q.parent == null && !q.deleted)) q = null;
      if (!q || q.sid !== k.sid) return { ok: false, err: 'parent' };
    }
    var top = a.p_parent == null;
    var id = X.uuid();
    d.qna.push({
      id: id, lecture_id: l.id, parent: top ? null : a.p_parent, sid: k.sid, sname: k.sname, teacher: null,
      at_s: top && a.p_at != null && a.p_at >= 0 && a.p_at <= MAX_DUR ? a.p_at : null,
      body: body,
      private: true,   /* p_private 는 받기만 함 */
      kind: top ? kind : (q.kind == null ? 'content' : q.kind),
      stu_seen: false, deleted: false, created_at: pgts(nowN)
    });
    return { ok: true, id: id };
  }

  function lec_qdel(d, a) {
    var k = findKey(d, a.p_key);
    if (!k) return { ok: false, err: 'key' };
    var i, x = null, y;
    for (i = 0; i < d.qna.length; i += 1) {
      y = d.qna[i];
      if (a.p_id != null && y.id === a.p_id && y.sid === k.sid && !y.deleted) x = y;
    }
    if (!x) return { ok: false, err: 'none' };
    if (answered(d, x)) return { ok: false, err: 'answered' };
    x.deleted = true;
    if (r1On()) x.body = '';   /* R1(P7): 지울 때 본문도 비움 */
    return { ok: true };
  }

  function lec_logout(d, a) {
    var h = kh(a.p_key);
    d.key = d.key.filter(function (k) { return !(h != null && k.kh === h && k.made_by === ''); });
    return { ok: true };
  }

  /* ------------------------------------- C1 결석한 날 수업(class-setup.sql 의 C1 묶음과 같은 규칙)
     출결은 히즈북스 자료를 읽기만 합니다(영상을 봐도 출결은 그대로 · 아무것도 쓰지 않음).
     연습 자료 d.app = { main: {records, checkins, noShowExcused, sessions, mkup, closedDays},
                         'pt-rec-YYYY-MM': {records}, 'pt-ck-YYYY-MM': {checkins}, 'pt-old-YYYY-MM': {noShowExcused, sessions, mkup} }
     반 · 학생 명단은 main.classes 자리에 d.classes 를 씁니다(lec__roster 와 같은 자료) */

  var ATT_FROM = '2026.07.15';
  var ATT_WK = ['일', '월', '화', '수', '목', '금', '토'];

  function isObj(v) { return !!v && typeof v === 'object' && !isArr(v); }
  /* jsonb -> 'k' : 객체가 아니거나 열쇠가 없으면 undefined(= SQL null) */
  function jget(o, k) { return isObj(o) && has(o, k) ? o[k] : undefined; }
  function objOr(v) { return isObj(v) ? v : {}; }
  function arrOr(v) { return isArr(v) ? v : []; }
  /* lec__num: 숫자면 그 값 · 아니면 0 */
  function attNum(v) { return typeof v === 'number' && isFinite(v) ? v : 0; }
  /* lec__pint: 앞쪽 숫자만(없으면 null) */
  function attPint(t) {
    var m = str(t).match(/^[ \t\n\v\f\r]*([+\-]?[0-9]+)/);
    return m ? Number(m[1]) : null;
  }
  /* lec__dnum: 2026-11-1 · 2026/11/01 → 2026.11.01 · 못 읽으면 '' */
  function attDnum(p) {
    var a = str(p).replace(/-/g, '.').replace(/\//g, '.').split('.'), y, m, dd;
    if (a.length < 3) return '';
    y = attPint(a[0]); m = attPint(a[1]); dd = attPint(a[2]);
    if (y == null || m == null || dd == null || y <= 0 || m <= 0 || dd <= 0) return '';
    return String(y) + '.' + ('0' + m).slice(-2) + '.' + ('0' + dd).slice(-2);
  }
  /* lec__closed: 휴원일(날짜 목록 또는 날짜 → {v}) */
  function attClosed(cd, dk) {
    if (isArr(cd)) return cd.indexOf(dk) >= 0;
    if (isObj(cd)) { var o = jget(cd, dk); return isObj(o) && L().truthy(o.v); }
    return false;
  }
  /* lec__held: 그 반 그날 보강 수업이 열림 */
  function attHeld(ses, cid, dk) {
    var X = L(), o = jget(ses, cid + '|' + dk);
    return X.truthy(o) && !X.truthy(jget(o, 'del')) && !X.truthy(jget(o, 'off')) && X.truthy(jget(o, 'start'));
  }
  /* lec__ctime: 그 반 그날 수업 시작(isEnd 거짓) · 끝(참) · 수업 없으면 '' */
  function attCtime(c, wd, dk, ses, isEnd) {
    var X = L(), cid, ov, sc, ds, tm, v, dy;
    if (!isObj(c)) return '';
    cid = X.jtext(jget(c, 'id'));
    if (str(dk) !== '' && isObj(ses) && cid != null && cid !== '') {
      ov = jget(ses, cid + '|' + dk);
      if (X.truthy(ov) && !X.truthy(jget(ov, 'del'))) {
        if (X.truthy(jget(ov, 'off'))) return '';
        if (isEnd) {
          if (X.truthy(jget(ov, 'end'))) return X.jtext(ov.end);
          if (X.truthy(jget(ov, 'start'))) return '';
        } else if (X.truthy(jget(ov, 'start'))) {
          return X.jtext(ov.start);
        }
      }
    }
    if (wd == null || wd < 0 || wd > 6) return '';
    dy = ATT_WK[wd];
    sc = jget(c, 'schedule');
    if (!sc || typeof sc !== 'object') sc = {};
    v = isArr(sc) ? sc[wd] : jget(sc, String(wd));
    ds = jget(sc, 'days');
    if (isArr(ds) && ds.length > 0) {
      if (ds.indexOf(dy) < 0) return '';
    } else if (typeof ds === 'string' && ds !== '') {
      if (ds.indexOf(dy) < 0) return '';
    } else if (v === undefined || v === null || v === '') {
      return '';
    }
    tm = jget(jget(sc, 'times'), dy);
    if (isEnd) {
      if (X.truthy(jget(tm, 'end'))) return X.jtext(tm.end);
      if (X.truthy(jget(sc, 'end'))) return X.jtext(sc.end);
      if (X.truthy(jget(c, 'endTime'))) return X.jtext(c.endTime);
    } else {
      if (X.truthy(jget(tm, 'start'))) return X.jtext(tm.start);
      if (X.truthy(v)) return X.jtext(v);
      if (X.truthy(jget(c, 'startTime'))) return X.jtext(c.startTime);
    }
    return '';
  }
  /* lec__stu: 학생 id 로 학생 찾기 — 모든 반에서 마지막 것 */
  function attStu(classes, rid) {
    var i, j, ss;
    classes = arrOr(classes);
    for (i = classes.length - 1; i >= 0; i -= 1) {
      ss = arrOr(jget(classes[i], 'students'));
      for (j = ss.length - 1; j >= 0; j -= 1) {
        if (isObj(ss[j]) && L().jtext(ss[j].id) === rid) return ss[j];
      }
    }
    return undefined;
  }
  /* lec__notyet: 그날 아직 시작 전 학생(반배정 대기 · 시작일/등록일이 그날보다 뒤) */
  function attNotYet(stu, dk) {
    var X = L(), sd, td;
    if (!isObj(stu)) return false;
    if (X.truthy(stu.pending)) return true;
    sd = attDnum(X.truthy(stu.startPlan) ? X.jtext(stu.startPlan) : (X.truthy(stu.registeredAt) ? X.jtext(stu.registeredAt) : ''));
    td = attDnum(dk);
    return sd !== '' && td !== '' && sd > td;
  }
  function dotDay(iso) { return str(iso).replace(/-/g, '.'); }
  function nextYm(ym) {
    var y = +ym.slice(0, 4), m = +ym.slice(5, 7) + 1;
    if (m > 12) { m = 1; y += 1; }
    return y + '-' + pad(m, 2);
  }
  /* 서울 지금 HH:MM */
  function nowHM() {
    var t = new Date(nowMs() + SEOUL);
    return pad(t.getUTCHours(), 2) + ':' + pad(t.getUTCMinutes(), 2);
  }
  /* 강의의 수업일(lesson_on + lesson_more) 중 lo..hi 안 · 겹침 없이 오름차순 */
  function attWin(l, lo, hi) {
    var a = arrOr(l.lesson_more).concat([l.lesson_on]), out = [], i;
    for (i = 0; i < a.length; i += 1) {
      if (a[i] && a[i] >= lo && a[i] <= hi && out.indexOf(a[i]) < 0) out.push(a[i]);
    }
    out.sort();
    return out;
  }
  /* lec__lcls: 그 수업일에 든 반(lesson_cls 의 'YYYY-MM-DD' 줄 · 빈 글자는 뺌) · 없거나 비면 null(= 강의의 모든 반) */
  function lcls(l, dISO) {
    var m = l && isObj(l.lesson_cls) ? l.lesson_cls : null, a, out = [], i, v;
    if (!m || !has(m, dISO) || !isArr(m[dISO])) return null;
    a = m[dISO];
    for (i = 0; i < a.length; i += 1) {
      v = a[i];
      if (v == null) continue;
      v = typeof v === 'string' ? v : (typeof v === 'object' ? JSON.stringify(v) : String(v));
      if (v !== '') out.push(v);
    }
    return out.length ? out : null;
  }
  function lcOk(lc, cid) { return lc == null || lc.indexOf(cid) >= 0; }
  /* 학생에게 보이는 강의 수업일: 그날 반이 정해져 있으면 내 반이 든 날만(SQL lec 의 lc && v_cls) */
  function lecDays(l, dd, cls) {
    var out = [], i, j, lc, ok;
    for (i = 0; i < dd.length; i += 1) {
      lc = LEGACY ? null : lcls(l, dd[i]);
      ok = lc == null;
      for (j = 0; !ok && j < cls.length; j += 1) { if (lc.indexOf(cls[j]) >= 0) ok = true; }
      if (ok) out.push(dd[i]);
    }
    return out;
  }
  function covers(ids, cid) { return ids.indexOf(cid) >= 0 || ids.indexOf('*') >= 0; }
  /* 반마다 수업일(SQL 의 cd → p_cdays): 반이 강의에 들고 그날 반이 정해져 있으면 그 반일 때만 · 옛 셈(LEGACY)은 모든 반에 모든 날 */
  function attCdays(lecs, cids) {
    var o = {}, i, j, q, l, ids, dd, lc, c;
    for (q = 0; q < cids.length; q += 1) {
      c = cids[q];
      if (has(o, c)) continue;
      o[c] = [];
      for (i = 0; i < lecs.length; i += 1) {
        l = lecs[i].l; ids = l.class_ids || []; dd = lecs[i].days;
        if (!covers(ids, c)) continue;
        for (j = 0; j < dd.length; j += 1) {
          lc = LEGACY ? null : lcls(l, dd[j]);
          if (lcOk(lc, c) && o[c].indexOf(dd[j]) < 0) o[c].push(dd[j]);
        }
      }
      o[c].sort();
      if (!o[c].length) delete o[c];
    }
    return o;
  }

  /* lec__att_data: 출결에 필요한 것만 한 묶음으로(학생 · 날짜에 걸리는 것만) · 같은 열쇠는 시각 도장 큰 쪽 · 같으면 달 줄
     달 줄: 일지 · 등하원 · 결석 예정 · 날짜별 수업 = 수업일이 든 달만 / 개인 보강 = 가장 이른 수업일 한 달 앞 ~ 이번 달(C1 고침 L-3) */
  function attData(d, rids, days) {
    var app = objOr(d.app), main = objOr(app.main), t = today();
    var dks = [], yms = [], mym = [], minD = null, i, x, ym, k, id;
    for (i = 0; i < days.length; i += 1) {
      x = days[i];
      if (!x) continue;
      if (dks.indexOf(dotDay(x)) < 0) dks.push(dotDay(x));
      if (yms.indexOf(x.slice(0, 7)) < 0) yms.push(x.slice(0, 7));
      if (minD == null || x < minD) minD = x;
    }
    ym = (minD == null || minD > t ? t : minD).slice(0, 7);
    ym = (+ym.slice(5, 7) === 1) ? (+ym.slice(0, 4) - 1) + '-12' : ym.slice(0, 5) + pad(+ym.slice(5, 7) - 1, 2);
    while (ym <= t.slice(0, 7)) { mym.push(ym); ym = nextYm(ym); }

    function pick(best, key, val, tt, pri) {
      var b = best[key];
      if (!b || tt > b.t || (tt === b.t && pri > b.pri)) best[key] = { v: val, t: tt, pri: pri };
    }
    function flat(best) { var o = {}, kk; for (kk in best) { if (has(best, kk)) o[kk] = best[kk].v; } return o; }

    /* 일지: '반|학생|날짜' */
    var rb = {}, rsrc = [{ pri: 0, a: arrOr(main.records) }];
    for (i = 0; i < yms.length; i += 1) {
      id = 'pt-rec-' + yms[i];
      if (has(app, id)) rsrc.push({ pri: 1, a: arrOr(jget(app[id], 'records')) });
    }
    rsrc.forEach(function (s) {
      var j, v, cid, sid, dt;
      for (j = 0; j < s.a.length; j += 1) {
        v = s.a[j];
        if (!isObj(v)) continue;
        cid = L().jtext(v.classId); sid = L().jtext(v.studentId); dt = L().jtext(v.date);
        if (cid == null || cid === '' || rids.indexOf(sid) < 0 || dks.indexOf(dt) < 0) continue;
        pick(rb, cid + '|' + sid + '|' + dt, v, attNum(v.editT), s.pri);
      }
    });

    /* 등하원: '학생|날짜' */
    var cb = {}, csrc = [{ pri: 0, o: objOr(main.checkins) }];
    for (i = 0; i < yms.length; i += 1) {
      id = 'pt-ck-' + yms[i];
      if (has(app, id)) csrc.push({ pri: 1, o: objOr(jget(app[id], 'checkins')) });
    }
    csrc.forEach(function (s) {
      var kk, p;
      for (kk in s.o) {
        if (!has(s.o, kk)) continue;
        p = kk.split('|');
        if (rids.indexOf(p[0]) < 0 || dks.indexOf(p.length > 1 ? p[1] : '') < 0) continue;
        pick(cb, kk, s.o[kk], attNum(jget(s.o[kk], 't')), s.pri);
      }
    });

    /* 결석 예정 · 날짜별 수업 · 개인 보강 */
    var nb = {}, sb = {}, mb = {}, osrc = [{ pri: 0, o: main, q: [0, 1, 2] }], ol = [], qs;
    for (i = 0; i < yms.length; i += 1) { if (ol.indexOf(yms[i]) < 0) ol.push(yms[i]); }
    for (i = 0; i < mym.length; i += 1) { if (ol.indexOf(mym[i]) < 0) ol.push(mym[i]); }
    for (i = 0; i < ol.length; i += 1) {
      id = 'pt-old-' + ol[i];
      if (!has(app, id)) continue;
      qs = [];
      if (yms.indexOf(ol[i]) >= 0) { qs.push(0); qs.push(1); }
      if (mym.indexOf(ol[i]) >= 0) qs.push(2);
      osrc.push({ pri: 1, o: objOr(app[id]), q: qs });
    }
    osrc.forEach(function (s) {
      var parts = [['noShowExcused', nb], ['sessions', sb], ['mkup', mb]], q, m, kk, p, ok;
      for (q = 0; q < parts.length; q += 1) {
        if (s.q.indexOf(q) < 0) continue;
        m = objOr(jget(s.o, parts[q][0]));
        for (kk in m) {
          if (!has(m, kk)) continue;
          p = kk.split('|');
          if (q === 0) ok = rids.indexOf(p[0]) >= 0 && dks.indexOf(p.length > 1 ? p[1] : '') >= 0;
          else if (q === 1) ok = dks.indexOf(p.length > 1 ? p[1] : '') >= 0;
          else ok = rids.indexOf(p[0]) >= 0;
          if (ok) pick(parts[q][1], kk, m[kk], attNum(jget(m[kk], 't')), s.pri);
        }
      }
    });
    k = has(main, 'closedDays') ? main.closedDays : null;
    return { classes: arrOr(d.classes), rec: flat(rb), ck: flat(cb), nse: flat(nb), ses: flat(sb), mk: flat(mb), cd: k === undefined ? null : k };
  }

  /* lec__att_core: (학생 rids[i], 반 cids[i]) 마다 그 반의 수업일(cdays[반] · 오늘까지)마다 {rid, cid, day, att: in|abs|sub|'', mk}
     cdays 가 배열이면 모든 반에 같은 날들(옛 셈) */
  function attCore(p, rids, cids, cdays, tISO, now) {
    var X = L(), cls = arrOr(p.classes), rec = objOr(p.rec), ck = objOr(p.ck), nse = objOr(p.nse),
        ses = objOr(p.ses), mk = objOr(p.mk), cd = p.cd, tk = dotDay(tISO), ds, out = [];
    var i, j, rid, cid, c, stu, mkf, kk, e, dISO, dk, a, x, wd, st, en, att, pp, src;
    for (i = 0; i < rids.length; i += 1) {
      rid = rids[i]; cid = cids[i];
      if (str(rid) === '' || str(cid) === '') continue;
      src = isArr(cdays) ? cdays : (isObj(cdays) && isArr(cdays[cid]) ? cdays[cid] : []);
      ds = [];
      for (j = 0; j < src.length; j += 1) {
        if (typeof src[j] === 'string' && src[j] && src[j] <= tISO && ds.indexOf(src[j]) < 0) ds.push(src[j]);
      }
      ds.sort();
      if (!ds.length) continue;
      c = null;
      for (j = 0; j < cls.length; j += 1) {
        if (isObj(cls[j]) && X.jtext(cls[j].id) === cid) { c = cls[j]; break; }
      }
      stu = attStu(cls, rid);
      mkf = [];
      for (kk in mk) {
        if (!has(mk, kk)) continue;
        e = mk[kk];
        if (kk.split('|')[0] !== rid || !isObj(e) || X.truthy(e.del) || X.truthy(e.free)) continue;
        x = X.jtext(e.from);
        if (x != null && x !== '' && mkf.indexOf(x) < 0) mkf.push(x);
      }
      for (j = 0; j < ds.length; j += 1) {
        dISO = ds[j]; dk = dotDay(dISO); a = '';
        x = jget(rec, cid + '|' + rid + '|' + dk);
        if (isObj(x) && X.truthy(x.attendance)) {
          a = X.jtext(x.attendance);
        } else if (!attNotYet(stu, dk)) {
          x = jget(mk, rid + '|' + dk);
          if (X.truthy(x) && !X.truthy(jget(x, 'del'))) {
            a = '보강';
          } else {
            x = jget(ck, rid + '|' + dk);
            if (X.truthy(x) && !X.truthy(jget(x, 'del')) && X.truthy(jget(x, 'in'))) {
              a = '출석';
            } else if (attClosed(cd, dk) && !attHeld(ses, cid, dk)) {
              a = '';
            } else {
              x = jget(nse, rid + '|' + dk);
              if (X.truthy(x) && !X.truthy(jget(x, 'del')) && dk >= ATT_FROM) {
                a = '결석';
              } else if (c) {
                pp = dISO.split('-');
                wd = new Date(Date.UTC(+pp[0], +pp[1] - 1, +pp[2])).getUTCDay();
                st = attCtime(c, wd, dk, ses, false);
                if (st !== '' && dk >= ATT_FROM) {
                  if (dk < tk) {
                    a = '결석';
                  } else if (dk === tk) {
                    en = attCtime(c, wd, dk, ses, true);
                    if (en !== '' && str(now) > en) a = '결석';
                  }
                }
              }
            }
          }
        }
        att = (a === '출석' || a === '지각') ? 'in' : (a === '결석' ? 'abs' : (a === '보강' ? 'sub' : ''));
        out.push({ rid: rid, cid: cid, day: dISO, att: att, mk: att === 'abs' && mkf.indexOf(dk) >= 0 });
      }
    }
    return out;
  }

  /* 한 강의 · 한 학생(또는 학생 하나의 줄들)을 날짜별로 모아 강의 하나의 판정으로(SQL per → agg) */
  function attAgg(rows, ldays, ids, rowOk, l) {
    var per = [], i, j, r, ins, abs, mkd, n, out, lc;
    for (i = 0; i < ldays.length; i += 1) {
      ins = false; abs = false; mkd = false; n = 0;
      lc = (l && !LEGACY) ? lcls(l, ldays[i]) : null;
      for (j = 0; j < rows.length; j += 1) {
        r = rows[j];
        if (r.day !== ldays[i] || !(ids.indexOf(r.cid) >= 0 || ids.indexOf('*') >= 0) || !lcOk(lc, r.cid) || (rowOk && !rowOk(r))) continue;
        n += 1;
        if (r.att === 'in') ins = true;
        if (r.att === 'abs') abs = true;
        if (r.mk) mkd = true;
      }
      if (n) per.push({ day: ldays[i], att: ins ? 'in' : (abs ? 'abs' : ''), mk: mkd });
    }
    if (!per.length) return null;
    out = { att: '', day: null, mk: false };
    var anyAbs = false, anyIn = false, maxAbs = null, maxIn = null, allMk = true;
    for (i = 0; i < per.length; i += 1) {
      if (per[i].att === 'abs') { anyAbs = true; if (maxAbs == null || per[i].day > maxAbs) maxAbs = per[i].day; if (!per[i].mk) allMk = false; }
      if (per[i].att === 'in') { anyIn = true; if (maxIn == null || per[i].day > maxIn) maxIn = per[i].day; }
    }
    out.att = anyAbs ? 'abs' : (anyIn ? 'in' : '');
    out.day = maxAbs != null ? maxAbs : maxIn;
    out.mk = anyAbs ? allMk : false;
    return out;
  }

  /* lec_att: 학생 화면 · 내가 볼 수 있는 강의마다 «결석한 날 수업»(abs) · «교실에서 들음»(in) · 모름은 뺌 */
  function lec_att(d, a) {
    var k = findKey(d, a.p_key);
    if (!k) return { ok: false, err: 'key' };
    var t = today(), lo = dayStr(-62), rs = roster(d), r = null, i, j, l, opens = [], days = [], items = [], rows, g, rids;
    for (i = 0; i < rs.length; i += 1) { if (rs[i].skey === k.sid) r = rs[i]; }
    if (r && r.cls.length) {
      for (i = 0; i < d.lecture.length; i += 1) {
        l = d.lecture[i];
        if (!isOpen(l, r.cls, schOf(d, r.skey))) continue;
        opens.push({ l: l, days: attWin(l, lo, t) });
        for (j = 0; j < opens[opens.length - 1].days.length; j += 1) {
          if (days.indexOf(opens[opens.length - 1].days[j]) < 0) days.push(opens[opens.length - 1].days[j]);
        }
      }
    }
    /* C1 고침(11-16): 반마다 그 반의 수업일만(수업일마다 반이 정해져 있으면 그 반일 때만) */
    var cdays = LEGACY ? days : attCdays(opens, r ? r.cls : []), ad = [], kk;
    if (!LEGACY) {
      for (kk in cdays) { if (has(cdays, kk)) { for (j = 0; j < cdays[kk].length; j += 1) { if (ad.indexOf(cdays[kk][j]) < 0) ad.push(cdays[kk][j]); } } }
      days = ad;
    }
    if (days.length) {
      rids = [];
      for (i = 0; i < r.cls.length; i += 1) rids.push(r.rid);
      rows = attCore(attData(d, [r.rid], days), rids, r.cls, cdays, t, nowHM());
      for (i = 0; i < opens.length; i += 1) {
        g = attAgg(rows, opens[i].days, opens[i].l.class_ids || [], null, opens[i].l);
        if (!g || g.att === '') continue;
        items.push({ id: opens[i].l.id, att: g.att, day: g.day, days: lecDays(opens[i].l, opens[i].days, r.cls), mk: g.mk });
      }
      items.sort(function (x, y) { return cmpC(y.day, x.day) || cmpC(x.id, y.id); });
    }
    return { ok: true, today: t, items: items };
  }

  /* GM1(12-23) lec_paper 의 q: 낱말 셋까지 · 글자 다섯 칸짜리만 · 칸마다 40자(SQL 과 같음) */
  function paperQ(v) {
    var out = [], i, j, x;
    for (i = 0; isArr(v) && i < v.length && out.length < 3; i += 1) {
      x = v[i];
      if (!isArr(x) || x.length !== 5) continue;
      for (j = 0; j < 5 && typeof x[j] === 'string'; j += 1) { /* 글자만 */ }
      if (j === 5) out.push(x.map(function (w) { return L().left(w, 40); }));
    }
    return out;
  }
  /* lec_paper (C3 · C7): 열린 강의마다 실행기 묶음의 지문 줄 [{no, at, stop, wb}] · 판서 쪽은 안 보냄 · 줄 없는 강의는 뺌 */
  function lec_paper(d, a) {
    var k = findKey(d, a.p_key);
    if (!k) return { ok: false, err: 'key' };
    var items = [], i, j, l, ri, e, p;
    for (i = 0; i < d.lecture.length; i += 1) {
      l = d.lecture[i];
      if (!isOpen(l, k.cls, k.sch)) continue;
      if (endedK(d, l, k)) continue;   // 끝난 강의는 플레이어를 열지 않으므로 지문 줄도 안 보냄(검수 B2 L-8 · SQL 과 같음) · 시험 범위 강의는 끝 날까지(M2)
      ri = l.runner && isArr(l.runner.items) ? l.runner.items : [];
      if (!ri.length) continue;
      p = [];
      for (j = 0; j < ri.length; j += 1) {
        e = ri[j];
        if (!e || typeof e !== 'object' || isArr(e)) continue;
        p.push({
          no: L().left(e.no == null ? '' : String(e.no), 40),
          at: typeof e.at === 'number' && isFinite(e.at) ? e.at : null,
          stop: typeof e.stop === 'number' && isFinite(e.stop) ? e.stop : null,
          wb: L().left(e.wb == null ? '' : String(e.wb), 40)
        });
        if (paperQ(e.q).length) p[p.length - 1].q = paperQ(e.q);   // GM1(12-23) 낱말 문제가 있는 지문만
      }
      items.push({ id: l.id, p: p });
    }
    items.sort(function (x, y) { return cmpC(x.id, y.id); });
    return { ok: true, items: items };
  }

  /* lec_pdf (P1 · 11-16): 열린 강의마다 필기 PDF [{p, b}] · 올린 파일 이름(n)은 안 보냄 · PDF 없는 강의는 뺌(SQL 과 같음) */
  var PDF_P = /^[0-9a-f]{64}\.pdf$/;
  function lec_pdf(d, a) {
    var k = findKey(d, a.p_key);
    if (!k) return { ok: false, err: 'key' };
    var items = [], i, j, l, fs, e, f;
    for (i = 0; i < d.lecture.length; i += 1) {
      l = d.lecture[i];
      if (!isOpen(l, k.cls, k.sch)) continue;
      if (endedK(d, l, k)) continue;   // 끝난 강의는 플레이어를 열지 않으므로 PDF 도 안 보냄 · 시험 범위 강의는 끝 날까지(M2)
      fs = isArr(l.files) ? l.files : [];
      f = [];
      for (j = 0; j < fs.length; j += 1) {
        e = fs[j];
        if (!e || typeof e !== 'object' || isArr(e)) continue;
        if (typeof e.p !== 'string' || !PDF_P.test(e.p)) continue;
        f.push({ p: e.p, b: typeof e.b === 'number' && isFinite(e.b) ? e.b : null });
      }
      if (f.length) items.push({ id: l.id, f: f });
    }
    items.sort(function (x, y) { return cmpC(x.id, y.id); });
    return { ok: true, items: items };
  }

  /* lec_att_staff: 선생님 화면 · 내 반(관리자는 모든 반) 학생 × 수업일이 62일 안인 강의의 출결 ·
     시작 전 학생 · «결석한 날 수업 덜 본 학생» 띠 */
  function lec_att_staff(d) {
    if (!ME) return { ok: false, err: 'forbidden' };
    var name = ME.name, admin = !!ME.admin, t = today(), lo = dayStr(-62), b13 = dayStr(-13), tk = dotDay(t);
    var cl = classRows(d).filter(function (c) { return admin || c.owner === name; });
    var scope = cl.map(function (c) { return c.id; });
    function inScope(cs) { for (var q = 0; q < cs.length; q += 1) { if (scope.indexOf(cs[q]) >= 0) return true; } return false; }
    function covers(ids, cid) { return ids.indexOf(cid) >= 0 || ids.indexOf('*') >= 0; }
    var ro = roster(d).filter(function (r) { return inScope(r.cls); }), sm = schMapOf(d);
    var pairs = [], seen = {}, i, j, l, ids, days = [], lecs = [], ns = [], cells = [], lectures = [], bandN = 0, items = [];
    for (i = 0; i < ro.length; i += 1) {
      for (j = 0; j < ro[i].cls.length; j += 1) {
        if (has(seen, ro[i].rid + '\u0001' + ro[i].cls[j])) continue;
        seen[ro[i].rid + '\u0001' + ro[i].cls[j]] = 1;
        pairs.push({ rid: ro[i].rid, cid: ro[i].cls[j] });
      }
    }
    pairs.sort(function (x, y) { return cmpC(x.rid, y.rid) || cmpC(x.cid, y.cid); });
    for (i = 0; i < d.lecture.length; i += 1) {
      l = d.lecture[i];
      ids = l.class_ids || [];
      if (!(inScope(ids) || ids.indexOf('*') >= 0)) continue;
      lecs.push({ l: l, days: attWin(l, lo, t) });
      for (j = 0; j < lecs[lecs.length - 1].days.length; j += 1) {
        if (days.indexOf(lecs[lecs.length - 1].days[j]) < 0) days.push(lecs[lecs.length - 1].days[j]);
      }
    }
    for (i = 0; i < ro.length; i += 1) {
      if (attNotYet(attStu(d.classes, ro[i].rid), tk)) ns.push(ro[i].skey);
    }
    ns.sort(cmpC);

    /* C1 고침(11-16): 학생 · 반 짝마다 그 반의 수업일만 */
    var cdays = LEGACY ? days : attCdays(lecs, pairs.map(function (p) { return p.cid; })), kd;
    if (!LEGACY) {
      days = [];
      for (kd in cdays) { if (has(cdays, kd)) { for (j = 0; j < cdays[kd].length; j += 1) { if (days.indexOf(cdays[kd][j]) < 0) days.push(cdays[kd][j]); } } }
    }
    if (days.length && pairs.length) {
      var rows = attCore(attData(d, pairs.map(function (p) { return p.rid; }), days),
        pairs.map(function (p) { return p.rid; }), pairs.map(function (p) { return p.cid; }), cdays, t, nowHM());
      lecs.forEach(function (L1) {
        var lids = L1.l.class_ids || [];
        ro.forEach(function (s) {
          var hit = false, q;
          for (q = 0; q < s.cls.length; q += 1) { if (scope.indexOf(s.cls[q]) >= 0 && covers(lids, s.cls[q])) hit = true; }
          if (!hit || !schOk(L1.l, sm[s.skey])) return;   /* K1: 볼 학교 학생만 */
          var g = attAgg(rows, L1.days, lids, function (r) { return r.rid === s.rid && s.cls.indexOf(r.cid) >= 0; }, L1.l);
          if (g && g.att !== '') cells.push({ l: L1.l.id, s: s.skey, a: g.att, d: g.day, mk: g.mk });
        });
      });
      var by = {}, order = [];
      cells.forEach(function (c) {
        if (!has(by, c.l)) { by[c.l] = { l: c.l, ins: [], abss: [] }; order.push(c.l); }
        if (c.a === 'in') by[c.l].ins.push(c.s);
        if (c.a === 'abs') by[c.l].abss.push({ s: c.s, d: c.d, mk: c.mk });
      });
      order.sort(cmpC);
      lectures = order.map(function (id) {
        var g = by[id];
        g.ins.sort(cmpC);
        g.abss.sort(function (x, y) { return cmpC(x.s, y.s); });
        return { l: id, 'in': g.ins, abs: g.abss };
      });

      var st = [];
      cells.forEach(function (c) {
        if (c.a !== 'abs' || c.mk || !(c.d >= b13 && c.d <= t) || ns.indexOf(c.s) >= 0) return;
        var lec = findLecture(d, c.l), s = null, q;
        if (!lec) return;
        for (q = 0; q < ro.length; q += 1) { if (ro[q].skey === c.s) s = ro[q]; }
        if (!s) return;
        if (lec.hidden || (lec.posted_on || t) > t || ended(lec)) return;
        var p = findProgress(d, s.skey, lec.id), cs = findConsent(d, s.skey);
        if (!((p ? p.pct || 0 : 0) < 90) || (p && p.done_by != null)) return;
        if (!r1On() && cs && cs.choice === 'none') return;   /* R1(F3 2단): none 학생도 띠에 셈 */
        var blc = LEGACY ? null : lcls(lec, c.d);
        cl.forEach(function (k) {
          if (s.cls.indexOf(k.id) < 0 || !covers(lec.class_ids || [], k.id) || !lcOk(blc, k.id)) return;
          st.push({ lid: lec.id, title: lec.title, lca: lec.created_at, d: c.d, cid: k.id, cname: k.name, skey: s.skey, sname: s.sname });
        });
      });
      var stu = {}, gb = {}, gk = [];
      st.forEach(function (x) {
        stu[x.skey] = 1;
        var key = [x.lid, x.title, x.lca, x.cid, x.cname].join('\u0001');
        if (!has(gb, key)) { gb[key] = { lid: x.lid, title: x.title, lca: x.lca, cid: x.cid, cname: x.cname, day: x.d, rows: [] }; gk.push(key); }
        if (x.d > gb[key].day) gb[key].day = x.d;
        gb[key].rows.push(x);
      });
      for (var sk in stu) { if (has(stu, sk)) bandN += 1; }
      var grp = gk.map(function (key) { return gb[key]; });
      grp.sort(function (x, y) {
        return cmpC(y.day, x.day) || cmpAtDesc(x.lca, y.lca) || cmpC(x.cname, y.cname) || cmpC(x.cid, y.cid) || cmpC(x.lid, y.lid);
      });
      items = grp.map(function (g) {
        g.rows.sort(function (x, y) { return cmpC(x.sname, y.sname) || cmpC(x.skey, y.skey); });
        return {
          cls: g.cid, cname: g.cname, lecture: g.lid, title: g.title, day: g.day, n: g.rows.length,
          names: g.rows.map(function (x) { return x.sname; })
        };
      });
    }
    return { ok: true, today: t, lectures: lectures, notstarted: ns, band: { n: bandN, items: items } };
  }

  var IMPL = {
    lec_login: lec_login, lec_home: lec_home, lec_consent: lec_consent, lec_beat: lec_beat, lec_qna_list: lec_qna_list,
    lec_ask: lec_ask, lec_qdel: lec_qdel, lec_logout: lec_logout, lec_att: lec_att, lec_paper: lec_paper,
    lec_pdf: lec_pdf, lec_beat2: lec_beat2
  };

  /* 함수 모양(PostgREST 와 같게: 이름이 모자라거나 남으면 404 PGRST202 · 값 꼴이 틀리면 400) */
  var SIG = {
    lec_login: { p_name: 'text', p_pin: 'text', p_dev: 'text?' },
    lec_home: { p_key: 'text' },
    lec_consent: { p_key: 'text', p_choice: 'text', p_ver: 'text' },
    lec_beat: {
      p_key: 'text', p_lecture: 'uuid', p_session: 'uuid', p_seen: 'text', p_total: 'int', p_pos: 'int',
      p_from: 'int', p_to: 'int', p_dur: 'int', p_dev: 'text', p_rate: 'num?', p_scale: 'num?'
    },
    /* R1(11-21): 진도 기록 v2 = lec_beat 인자 + 늦은 줄 · 벽시계 초 · 어디서(R1 전 서버 = 404) */
    lec_beat2: {
      p_key: 'text', p_lecture: 'uuid', p_session: 'uuid', p_seen: 'text', p_total: 'int', p_pos: 'int',
      p_from: 'int', p_to: 'int', p_dur: 'int', p_dev: 'text', p_rate: 'num?', p_late: 'bool?', p_wall: 'int?', p_via: 'text?',
      p_scale: 'num?', p_mine: 'text?'   /* p_mine = CDL(12-01 · CDL 전 서버 = 이 인자가 붙으면 404 · 아래 checkArgs) */
    },
    lec_qna_list: { p_key: 'text', p_lecture: 'uuid' },
    lec_ask: {
      p_key: 'text', p_lecture: 'uuid', p_body: 'text', p_at: 'int', p_private: 'bool', p_parent: 'uuid', p_kind: 'text?'
    },
    lec_qdel: { p_key: 'text', p_id: 'uuid' },
    lec_logout: { p_key: 'text' },
    lec_att: { p_key: 'text' },
    lec_paper: { p_key: 'text' },
    lec_pdf: { p_key: 'text' },
    /* 선생님 함수(로그인한 선생님만 · LecMock.staff.rpc 로) */
    lec_todo: {},
    lec_att_staff: {},
    lec_confirm: { p_lecture: 'uuid', p_skey: 'text', p_note: 'text?' },
    lec_unconfirm: { p_lecture: 'uuid', p_skey: 'text' },
    lec_forget: { p_skey: 'text' },
    lec_unlock: { p_skey: 'text' },
    lec_keys: {},
    lec_link: { p_skey: 'text' },
    lec_logout_all: { p_skey: 'text' }
  };
  /* CDL 전 서버의 lec_beat2 모양(p_mine 없음) */
  var SIG_B2_OLD = (function () {
    var o = {}, k;
    for (k in SIG.lec_beat2) { if (has(SIG.lec_beat2, k) && k !== 'p_mine') o[k] = SIG.lec_beat2[k]; }
    return o;
  })();

  function httpErr(status, code, msg) {
    var e = new Error('http');
    e.status = status;
    e.code = code;
    e.detail = msg;
    return e;
  }

  var UUID = /^\{?([0-9a-fA-F]{8})-?([0-9a-fA-F]{4})-?([0-9a-fA-F]{4})-?([0-9a-fA-F]{4})-?([0-9a-fA-F]{12})\}?$/;
  var BOOLS = { 't': true, 'true': true, 'y': true, 'yes': true, 'on': true, '1': true, 'f': false, 'false': false, 'n': false, 'no': false, 'off': false, '0': false };

  function coerce(type, v, name) {
    if (v === null || v === undefined) return null;
    var s, m;
    if (type === 'text') {
      if (typeof v === 'string') return v;
      if (typeof v === 'number' || typeof v === 'boolean') return String(v);
      return JSON.stringify(v);
    }
    if (type === 'int') {
      if (typeof v === 'number') {
        if (!isFinite(v) || Math.floor(v) !== v) throw httpErr(400, '22P02', 'invalid input syntax for type integer: ' + name);
      } else if (typeof v === 'string' && /^\s*[+\-]?\d+\s*$/.test(v)) {
        v = parseInt(v, 10);
      } else {
        throw httpErr(400, '22P02', 'invalid input syntax for type integer: ' + name);
      }
      if (v > 2147483647 || v < -2147483648) throw httpErr(400, '22003', 'integer out of range: ' + name);
      return v;
    }
    if (type === 'big') {   /* bigint · 화면이 보내는 값(밀리초 시각)은 2^53 안 */
      if (typeof v === 'number') {
        if (!isFinite(v) || Math.floor(v) !== v) throw httpErr(400, '22P02', 'invalid input syntax for type bigint: ' + name);
      } else if (typeof v === 'string' && /^\s*[+\-]?\d{1,18}\s*$/.test(v)) {
        v = parseInt(v, 10);
      } else {
        throw httpErr(400, '22P02', 'invalid input syntax for type bigint: ' + name);
      }
      if (Math.abs(v) > 9007199254740991) throw httpErr(400, '22003', 'bigint out of range: ' + name);
      return v;
    }
    if (type === 'num') {
      s = typeof v === 'number' ? v : (typeof v === 'string' && /^\s*[+\-]?(\d+\.?\d*|\.\d+)([eE][+\-]?\d+)?\s*$/.test(v) ? parseFloat(v) : NaN);
      if (!isFinite(s)) throw httpErr(400, '22P02', 'invalid input syntax for type numeric: ' + name);
      return s;
    }
    if (type === 'uuid') {
      m = typeof v === 'string' ? v.match(UUID) : null;
      if (!m) throw httpErr(400, '22P02', 'invalid input syntax for type uuid: ' + name);
      return (m[1] + '-' + m[2] + '-' + m[3] + '-' + m[4] + '-' + m[5]).toLowerCase();
    }
    if (type === 'bool') {
      if (typeof v === 'boolean') return v;
      s = String(v).replace(/^\s+|\s+$/g, '').toLowerCase();
      if (typeof v !== 'object' && has(BOOLS, s)) return BOOLS[s];
      throw httpErr(400, '22P02', 'invalid input syntax for type boolean: ' + name);
    }
    return v;
  }

  function checkArgs(fn, args) {
    var sig = SIG[fn], k, t, out = {};
    if (OLD && (fn === 'lec_att' || fn === 'lec_att_staff')) sig = null;
    if ((OLD || NOPAPER) && fn === 'lec_paper') sig = null;
    if ((OLD || NOPDF) && fn === 'lec_pdf') sig = null;   /* P1 을 아직 안 넣은 서버(아래 NOPDF) */
    if ((OLD || NORANGE) && /^lec_range_/.test(fn)) sig = null;   /* C2 함수가 없는 서버(아래 C2 절) */
    if ((OLD || NOSET) && /^lec_(set|rec)_/.test(fn)) sig = null;   /* S1 함수가 없는 서버(아래 S1 절) */
    if ((OLD || NOSK) && fn === 'lec_push_count') sig = null;   /* K1 을 아직 안 넣은 서버(위 NOSK) */
    if ((OLD || NOSET || NOV2) && (/_v2$/.test(fn) || fn === 'lec_v2_watch')) sig = null;   /* V2-1 을 아직 안 넣은 서버(아래 V2-1 절) */
    if (!r1On() && fn === 'lec_beat2') sig = null;   /* R1 을 아직 안 넣은 서버(아래 NOR1) */
    if (!cdlOn() && (fn === 'lec_views_me' || fn === 'lec_goal_set')) sig = null;   /* CDL 이 없는 서버(아래 CDL 절) */
    if (!cdlOn() && fn === 'lec_beat2' && sig) sig = SIG_B2_OLD;   /* CDL 전 lec_beat2 = p_mine 없음(붙이면 404) */
    if ((OLD || NOJN) && fn === 'lec_feed_me') sig = null;   /* JN1 을 아직 안 넣은 서버(아래 JN1 절 · ?nojn=1) */
    if ((OLD || NOJN || NOPV) && fn === 'lec_feed_pv') sig = null;   /* PVN 을 아직 안 넣은 서버(아래 PVN 절 · ?nopv=1) */
    if ((OLD || HKGONE) && /^lec_hk_/.test(fn)) sig = null;   /* HK1 을 아직 안 넣은 서버(아래 HK1 절 · ?nohk=1) */
    if ((OLD || FAMGONE) && (fn === 'lec_family' || fn === 'lec_cheer_put')) sig = null;   /* GM1 을 아직 안 넣은 서버(아래 GM1 절 · ?nofam=1) */
    if ((OLD || NOSET || NOSP) && (fn === 'lec_set_pass' || fn === 'lec_see_try')) sig = null;   /* SP1 을 아직 안 넣은 서버(12-29 · ?nosp=1) */
    if ((OLD || NOSET || NOBOX) && /^lec_box_/.test(fn)) sig = null;   /* BX1 을 아직 안 넣은 서버(아래 BX1 절 · ?nobox=1) */
    if (!fdOn() && (/^lec_fold_/.test(fn) || fn === 'lec_set_board')) sig = null;   /* FD1 을 아직 안 넣은 서버(12-29 · 아래 FD1 절 · ?nofold=1) */
    if ((OLD || NOSET || NORX) && /^lec_rx_/.test(fn)) sig = null;   /* RX1 을 아직 안 넣은 서버(아래 RX1 절 · ?rx=0) */
    if ((OLD || NOSET || LIQ === 0) && /^lec_(more$|lis_|doc_|aud_)/.test(fn)) sig = null;   /* LI1 을 아직 안 넣은 서버(아래 LI1 절 · ?lis=0) */
    if ((OLD || NOINV) && /^lec_inv_/.test(fn)) sig = null;   /* IV1 을 아직 안 넣은 서버(아래 IV1 절 · ?inv=0) */
    if (OLD && /^lec_omr_/.test(fn)) sig = null;   /* OM1 을 아직 안 넣은 서버(?omr=1 이 없으면 함수 이름부터 없음 · 파일 끝 OM1 절) */
    if (!sig) throw httpErr(404, 'PGRST202', 'Could not find the function public.' + fn);
    args = args && typeof args === 'object' && !isArr(args) ? args : {};
    for (k in args) {
      if (has(args, k) && args[k] !== undefined && !has(sig, k)) {
        throw httpErr(404, 'PGRST202', 'Could not find the function public.' + fn + ' with argument ' + k);
      }
    }
    for (k in sig) {
      if (!has(sig, k)) continue;
      t = sig[k];
      var opt = t.charAt(t.length - 1) === '?';
      if (opt) t = t.slice(0, -1);
      if (!has(args, k) || args[k] === undefined) {
        if (!opt) throw httpErr(404, 'PGRST202', 'Could not find the function public.' + fn + ' without argument ' + k);
        out[k] = fn === 'lec_login' && k === 'p_dev' ? '' : null;
        continue;
      }
      out[k] = coerce(t, args[k], k);
    }
    return out;
  }

  function rpc(fn, args) {
    v2Note(fn);   /* V2-1: 부름 기록(LecMock.callLog) */
    var a = checkArgs(fn, args);
    /* 선생님 함수는 로그인 없는 부름(anon)에 열려 있지 않음(PostgREST: 42501 → 401) */
    if (has(STAFF, fn)) throw httpErr(401, '42501', 'permission denied for function ' + fn);
    if (v2Knob('__lec503', fn)) throw httpErr(503, '', 'Service Unavailable');   /* V2-1 손잡이: 저장 전에 503 */
    var d = load();
    var r = IMPL[fn](d, a);
    save(d);
    if (v2Knob('__lecLoseResp', fn)) throw httpErr(504, '', 'response lost');   /* V2-1 손잡이: 저장한 뒤 응답만 잃음 */
    return clone(r);
  }

  /* ---------------------------------------------------------- 선생님 화면(연습용) */

  var COLS = {
    id: 'uuid', title: 'text', book: 'text', yt: 'text', dur: 'int', chapters: 'json', class_ids: 'textarr',
    lesson_on: 'date?', posted_on: 'date', until: 'date?', hidden: 'bool', created_by: 'text', created_at: 'ts', updated_at: 'ts',
    /* C1(덧붙인 칸): 더 있는 수업일 · 실행기 txt 의 [온라인 클래스] 묶음 */
    lesson_more: 'datearr', runner: 'json',
    /* C1 고침(11-16): 수업일마다 반 {"YYYY-MM-DD": [반 id]} · 없거나 빈 날 = 강의의 모든 반 */
    lesson_cls: 'json',
    /* P1(11-16): 필기 PDF [{p: sha256 64자 + '.pdf', n: 올린 파일 이름, b: 바이트}] · 둘까지(SQL check lec_lecture_files_ok) */
    files: 'json',
    /* K1(11-18): 볼 학교(학교 열쇠 목록 · 빈 = 반 전체) */
    school_keys: 'textarr'
  };

  /* 옛 SQL 흉내(?oldsql=1 또는 LecMock.oldSql(true)): 새 칸 · 새 함수가 없는 서버 */
  var OLD = false;
  try { OLD = /[?&]oldsql=1(&|$)/.test(w.location.search); } catch (e) { OLD = false; }
  /* C1 SQL 은 있고 C3 · C7 함수(lec_paper)만 없는 서버(?nopaper=1 또는 LecMock.noPaper(true)) */
  var NOPAPER = false;
  try { NOPAPER = /[?&]nopaper=1(&|$)/.test(w.location.search); } catch (e) { NOPAPER = false; }
  /* 수업일마다 반 칸(lesson_cls)만 없는 서버(11-16 고치기 전 C1 SQL · ?nolcls=1 또는 LecMock.noLcls(true)) */
  var NOLCLS = false;
  try { NOLCLS = /[?&]nolcls=1(&|$)/.test(w.location.search); } catch (e) { NOLCLS = false; }
  /* P1 을 아직 안 넣은 서버(지금 운영과 같음 · 6·9 판까지): files 칸 · lec_pdf 가 없음(?nopdf=1 또는 LecMock.noPdf(true)) */
  var NOPDF = false;
  try { NOPDF = /[?&]nopdf=1(&|$)/.test(w.location.search); } catch (e) { NOPDF = false; }
  /* 저장 곳(Storage 버킷 lec-pdf)을 못 만든 서버: 올리기가 «Bucket not found»(LecMock.storeFail(true)) */
  var STOREFAIL = false;
  /* 시험용(M-2 맞대기): 고치기 전 셈(모든 짝에 모든 날 · 수업일마다 반 안 봄) · LecMock.legacyAtt(true) */
  var LEGACY = false;
  /* K1(11-18) 볼 학교 칸(school_keys)만 없는 서버(지금 운영과 같음 · ?nosk=1 또는 LecMock.noSk(true)) */
  var NOSK = false;
  try { NOSK = /[?&]nosk=1(&|$)/.test(w.location.search); } catch (e) { NOSK = false; }
  /* R1(11-21)을 아직 안 넣은 서버(지금 운영과 같음 · ?nor1=1 · ?oldsql=1 또는 LecMock.noR1(true)):
     lec_home 에 srv 없음 · lec_beat2 없음(404) · 옛 상한 · 보기 칸 셋(asked · via · late) 없음 · 동의가 none 도 받음 ·
     덜 본 학생 · 결석 띠가 none 학생을 뺌 · 지운 질문 본문 그대로 · 선생님 표 = 선생님이면 모두 읽고 씀(반 범위 없음) */
  var NOR1 = false;
  try { NOR1 = /[?&]nor1=1(&|$)/.test(w.location.search); } catch (e) { NOR1 = false; }
  function r1On() { return !(NOR1 || OLD); }
  /* CDL(12-01) 본 횟수 · 목표 횟수 서버(아래 CDL 절):
     ?oldsrv=1 또는 LecMock.oldSrv(1) = CDL 을 안 넣은 서버(지금 운영 · lec_views_me · lec_goal_set 404 · lec_beat2 에 p_mine 붙이면 404 ·
       lec_goal 표 없음(PGRST205) · 진도 줄에 laps 칸 없음) · ?oldsrv=2 또는 LecMock.oldSrv(2) = 넣었다가 되돌린 서버
       (함수는 404 그대로 · laps 칸은 남아 멈춘 값 · lec_goal 표는 남고 정책만 없어 빈 줄 []) · ?nor1=1 · ?oldsql=1 도 CDL 없음
     ?goal=1 또는 LecMock.goalSeed(true) = 목표 · 여러 번 본 연습 자료(아래 cdlGoal) · 없으면 목표 줄 없음 = 화면이 예전과 같음 */
  var OLDSRV = 0;
  try { OLDSRV = /[?&]oldsrv=1(&|$)/.test(w.location.search) ? 1 : (/[?&]oldsrv=2(&|$)/.test(w.location.search) ? 2 : 0); } catch (e) { OLDSRV = 0; }
  var GOAL = false;
  try { GOAL = /[?&]goal=1(&|$)/.test(w.location.search); } catch (e) { GOAL = false; }
  function cdlOn() { return r1On() && !OLDSRV; }
  /* 표에 CDL 칸(laps)이 있나: 새 서버 · 되돌린 서버 */
  function cdlCols() { return r1On() && OLDSRV !== 1; }
  function isNewCol(k) { return k === 'lesson_more' || k === 'runner' || k === 'lesson_cls' || k === 'files' || k === 'school_keys'; }
  function noCol(k) { return (OLD && isNewCol(k)) || (NOLCLS && k === 'lesson_cls') || (NOPDF && k === 'files') || (NOSK && k === 'school_keys'); }
  function stripNew(l) {
    if (!(OLD || NOLCLS || NOPDF || NOSK) || !l) return l;
    var o = {}, k;
    for (k in l) { if (has(l, k) && !noCol(k)) o[k] = l[k]; }
    return o;
  }

  function colVal(c, v) {
    var t = COLS[c], opt = t.charAt(t.length - 1) === '?';
    if (opt) t = t.slice(0, -1);
    if (v === null) {
      if (opt) return null;
      throw httpErr(400, '23502', 'null value in column "' + c + '" violates not-null constraint');
    }
    if (t === 'text' || t === 'int' || t === 'uuid' || t === 'bool') return coerce(t, v, c);
    if (t === 'json') return clone(v);
    if (t === 'textarr') {
      if (!isArr(v)) throw httpErr(400, '22P02', 'malformed array literal: ' + c);
      var o = [], i;
      for (i = 0; i < v.length; i += 1) o.push(v[i] == null ? null : coerce('text', v[i], c));
      return o;
    }
    if (t === 'datearr') {
      if (!isArr(v)) throw httpErr(400, '22P02', 'malformed array literal: ' + c);
      var da = [], j, mm, okd;
      for (j = 0; j < v.length; j += 1) {
        if (v[j] == null) { da.push(null); continue; }
        mm = typeof v[j] === 'string' ? v[j].match(/^(\d{4})-(\d{2})-(\d{2})$/) : null;
        okd = mm && new Date(Date.UTC(+mm[1], +mm[2] - 1, +mm[3])).getUTCDate() === +mm[3] && +mm[2] >= 1 && +mm[2] <= 12;
        if (!okd) throw httpErr(400, '22007', 'invalid input syntax for type date: ' + c);
        da.push(v[j]);
      }
      return da;
    }
    if (t === 'date') {
      var m = typeof v === 'string' ? v.match(/^(\d{4})-(\d{2})-(\d{2})$/) : null;
      var ok = m && new Date(Date.UTC(+m[1], +m[2] - 1, +m[3])).getUTCDate() === +m[3] && +m[2] >= 1 && +m[2] <= 12;
      if (!ok) throw httpErr(400, '22007', 'invalid input syntax for type date: ' + c);
      return v;
    }
    if (t === 'ts') {
      var x = tms(v);
      if (!isFinite(x)) throw httpErr(400, '22007', 'invalid input syntax for type timestamp: ' + c);
      return pgts(x);
    }
    return v;
  }

  function later(fn) {
    return new Promise(function (res, rej) {
      setTimeout(function () {
        try { res(clone(fn())); } catch (e) { rej(e); }
      }, 120);
    });
  }

  function withDb(fn) {
    return later(function () {
      var d = load();
      var r = fn(d);
      save(d);
      return r;
    });
  }

  function dropLecture(d, id) {
    var keep = function (x) { return x.lecture_id !== id; };
    d.lecture = d.lecture.filter(function (x) { return x.id !== id; });
    d.progress = d.progress.filter(keep);
    d.session = d.session.filter(keep);
    d.qna = d.qna.filter(keep);
    if (isArr(d.goal)) d.goal = d.goal.filter(keep);   /* CDL: lec_goal 도 on delete cascade */
  }

  /* ------------------------------------------- 선생님 함수(class-setup.sql 과 같은 규칙) */

  /* collate "C" 정렬(글자 번호 순) */
  function cmpC(a, b) { a = str(a); b = str(b); return a < b ? -1 : (a > b ? 1 : 0); }
  /* 시각 내림차순 · 빈 값은 뒤(desc nulls last) */
  function cmpAtDesc(a, b) {
    var x = a == null ? NaN : tms(a), y = b == null ? NaN : tms(b);
    if (!isFinite(x)) return isFinite(y) ? 1 : 0;
    if (!isFinite(y)) return -1;
    return y - x;
  }
  /* substring(sid from '[^|]*$') = 마지막 | 뒤 */
  function tailName(sid) { var s = str(sid), i = s.lastIndexOf('|'); return i < 0 ? s : s.slice(i + 1); }
  function rosterName(d, skey) {
    var rs = roster(d), i;
    for (i = 0; i < rs.length; i += 1) { if (rs[i].skey === skey) return rs[i].sname; }
    return null;
  }
  /* lec__classes(): 반 id 가 있는 줄마다 {id, name, owner} */
  function classRows(d) {
    var out = [], i, c, id, X = L();
    for (i = 0; i < d.classes.length; i += 1) {
      c = d.classes[i];
      if (!c || typeof c !== 'object' || isArr(c)) continue;
      id = X.jtext(c.id);
      if (id == null || id === '') continue;
      out.push({ id: id, name: str(X.jtext(c.name)), owner: trimWs(X.jtext(c.owner)) });
    }
    return out;
  }

  function lec_confirm(d, a) {
    if (!ME) return { ok: false, err: 'forbidden' };
    var l = findLecture(d, a.p_lecture);
    if (!l) return { ok: false, err: 'lecture' };
    var sk = a.p_skey, X = L();
    if (X.btrim(sk) === '') return { ok: false, err: 'input' };
    if (!can(d, l, sk)) return { ok: false, err: 'forbidden' };
    var note = X.left(X.btrim(a.p_note == null ? '' : a.p_note), 60);
    var p = findProgress(d, sk, l.id);
    if (!p) {
      var nm = rosterName(d, sk);
      p = {
        sid: sk, lecture_id: l.id, sname: nm == null ? tailName(sk) : nm, seen: '', watched: 0, pos: 0, pct: 0,
        sessions: 0, first_at: null, last_at: null, done_at: null, done_by: null, done_note: '', done_by_at: null
      };
      d.progress.push(p);
    }
    p.done_by = ME.name;
    p.done_note = note;
    p.done_by_at = pgts(nowMs());
    return { ok: true, done_by: p.done_by, done_note: p.done_note, done_by_at: p.done_by_at };
  }

  function lec_unconfirm(d, a) {
    if (!ME) return { ok: false, err: 'forbidden' };
    var l = findLecture(d, a.p_lecture);
    if (!l) return { ok: false, err: 'lecture' };
    var sk = a.p_skey;
    if (L().btrim(sk) === '') return { ok: false, err: 'input' };
    if (!can(d, l, sk)) return { ok: false, err: 'forbidden' };
    var p = findProgress(d, sk, l.id);
    if (p) {
      p.done_by = null;
      p.done_note = '';
      p.done_by_at = null;
      if (!(p.sessions > 0) && !(p.watched > 0) && str(p.seen).indexOf('1') < 0) {
        d.progress = d.progress.filter(function (x) { return x !== p; });
      }
    }
    return { ok: true };
  }

  /* 관리자만 · 질문을 지우면 그 아래 선생님 답도(on delete cascade) */
  function lec_forget(d, a) {
    if (!ME || !ME.admin) return { ok: false, err: 'forbidden' };
    var sk = a.p_skey, i, n = 0, m = 0, gone = {}, more;
    if (L().btrim(sk) === '') return { ok: false, err: 'input' };
    d.progress = d.progress.filter(function (x) { if (x.sid === sk) { n += 1; return false; } return true; });
    d.session = d.session.filter(function (x) { return x.sid !== sk; });
    var s1c = !!findConsent(d, sk);
    d.consent = (d.consent || []).filter(function (x) { return x.sid !== sk; });
    if (s1c) s1Gone(d, sk);   /* 트리거 lec__set_gone(아래 S1 절) */
    famMove(d, sk, null);   /* 트리거 lec__cheer_gone(아래 GM1 절) */
    if (cdlOn()) cdlGone(d, sk);   /* CDL: 목표 줄도 지움(동의 줄이 없어도 · '*' 줄은 그대로 · 아래 CDL 절) */
    for (i = 0; i < d.qna.length; i += 1) {
      if (d.qna[i].sid === sk) {
        if (d.qna[i].parent == null) m += 1;
        gone[d.qna[i].id] = true;
      }
    }
    do {
      more = false;
      for (i = 0; i < d.qna.length; i += 1) {
        if (!gone[d.qna[i].id] && d.qna[i].parent != null && gone[d.qna[i].parent]) { gone[d.qna[i].id] = true; more = true; }
      }
    } while (more);
    d.qna = d.qna.filter(function (x) { return !gone[x.id]; });
    d.fail = (d.fail || []).filter(function (x) { return x.who !== 'k:' + sk; });
    if (rosterName(d, sk) == null) {
      d.key = d.key.filter(function (k) { return k.sid !== sk; });
      fTab(d).concat(d.set).forEach(function (x) { if (isArr(x.sids) && x.sids.indexOf(sk) >= 0) x.sids = x.sids.filter(function (c) { return c !== sk; }); });   /* FD1: 볼 사람 목록의 이름도 */
    }
    return { ok: true, progress: n, questions: m };
  }

  /* 로그인 잠금 상태(lec_login 과 같은 셈): 하루 잠금이 먼저 · 없으면 null */
  function lockOf(d, who, now) {
    var dayAt = null, minAt = null, i, f, t, fs = d.fail || [];
    for (i = 0; i < fs.length; i += 1) {
      f = fs[i];
      if (f.who !== who) continue;
      t = tms(f.at);
      if (f.lock === 'day' && t > now - DAY) dayAt = dayAt === null ? t : Math.max(dayAt, t);
      if ((f.lock === 'min' || f.lock === 'day') && t > now - 10 * MINUTE) minAt = minAt === null ? t : Math.max(minAt, t);
    }
    if (dayAt !== null) return { day: true, secs: Math.max(1, Math.ceil((dayAt + DAY - now) / 1000)) };
    if (minAt !== null) return { day: false, secs: Math.max(1, Math.ceil((minAt + 10 * MINUTE - now) / 1000)) };
    return null;
  }
  /* 선생님 범위: 그 학생(명단 줄)이 내 반에 있나 */
  function inMine(r, mine) {
    var j;
    for (j = 0; j < r.cls.length; j += 1) { if (mine.indexOf(r.cls[j]) >= 0) return true; }
    return false;
  }

  /* 잠금 풀기: 그 학생의 로그인 실패 기록(k:학생키 · n:그 학생 이름)을 지우고 지운 수를 돌려줌.
     관리자는 모두 · 선생님은 내 반 학생만(명단에 없으면 'forbidden') */
  function lec_unlock(d, a) {
    if (!ME) return { ok: false, err: 'forbidden' };
    var sk = a.p_skey, rs = roster(d), i, r = null, nn, n = 0;
    if (L().btrim(sk) === '') return { ok: false, err: 'input' };
    for (i = 0; i < rs.length; i += 1) { if (rs[i].skey === sk) { r = rs[i]; break; } }
    if (!ME.admin && !(r && inMine(r, myClassIds(d, ME.name)))) return { ok: false, err: 'forbidden' };
    nn = r ? r.nname : tailName(sk);
    d.fail = (d.fail || []).filter(function (f) {
      if (f.who === 'k:' + sk || (nn !== '' && f.who === 'n:' + nn)) { n += 1; return false; }
      return true;
    });
    return { ok: true, cleared: n };
  }

  function lec_todo(d) {
    if (!ME) return { ok: false, err: 'forbidden' };
    var name = ME.name, admin = !!ME.admin, rs = roster(d), t = today(), from = dayStr(-13);
    var i, j, k, q, x, l, w = [], stuAt, tchAt;

    /* waiting */
    for (i = 0; i < d.qna.length; i += 1) {
      q = d.qna[i];
      if (q.parent != null || q.teacher != null || q.deleted) continue;
      stuAt = null; tchAt = null;
      for (j = 0; j < d.qna.length; j += 1) {
        x = d.qna[j];
        if (x.deleted) continue;
        if (x.teacher == null && (x.id === q.id || x.parent === q.id)) {
          if (stuAt == null || tms(x.created_at) > tms(stuAt)) stuAt = x.created_at;
        } else if (x.teacher != null && x.parent === q.id) {
          if (tchAt == null || tms(x.created_at) > tms(tchAt)) tchAt = x.created_at;
        }
      }
      if (tchAt != null && !(tms(tchAt) < tms(stuAt))) continue;
      l = findLecture(d, q.lecture_id);
      if (!l) continue;
      if (!admin && !can(d, l, q.sid)) continue;
      w.push({
        id: q.id, lecture: q.lecture_id, title: l.title, sid: q.sid, sname: q.sname,
        kind: q.kind == null ? 'content' : q.kind, body: q.body, created_at: q.created_at, at: stuAt
      });
    }
    w.sort(function (a, b) { return cmpAtDesc(a.at, b.at) || cmpC(a.id, b.id); });

    /* behind */
    var cl = classRows(d).filter(function (c) { return admin || c.owner === name; });
    var pr = [], behind = [], day, ids, cons, p, c, names, list, sm = schMapOf(d);
    for (i = 0; i < d.lecture.length; i += 1) {
      l = d.lecture[i];
      if (l.hidden || (l.posted_on || t) > t || ended(l)) continue;
      day = l.lesson_on || l.posted_on;
      if (day == null || day < from || day > t) continue;
      ids = l.class_ids || [];
      for (j = 0; j < cl.length; j += 1) {
        if (ids.indexOf(cl[j].id) >= 0 || ids.indexOf('*') >= 0) pr.push({ l: l, day: day, c: cl[j] });
      }
    }
    for (i = 0; i < pr.length; i += 1) {
      list = [];
      for (j = 0; j < rs.length; j += 1) {
        if (rs[j].cls.indexOf(pr[i].c.id) < 0) continue;
        if (!schOk(pr[i].l, sm[rs[j].skey])) continue;   /* K1 */
        p = findProgress(d, rs[j].skey, pr[i].l.id);
        cons = findConsent(d, rs[j].skey);
        if (p && (p.pct || 0) >= 90) continue;
        if (p && p.done_by != null) continue;
        if (!r1On() && cons && cons.choice === 'none') continue;   /* R1(F3 2단): none 학생도 덜 본 학생으로 셈 */
        list.push(rs[j]);
      }
      if (!list.length) continue;
      list.sort(function (a, b) { return cmpC(a.sname, b.sname) || cmpC(a.skey, b.skey); });
      names = [];
      for (k = 0; k < list.length; k += 1) names.push(list[k].sname);
      c = pr[i].c;
      behind.push({
        cls: c.id, cname: c.name, lecture: pr[i].l.id, title: pr[i].l.title, day: pr[i].day, n: list.length, names: names,
        _lca: pr[i].l.created_at
      });
    }
    behind.sort(function (a, b) {
      return cmpC(b.day, a.day) || cmpAtDesc(a._lca, b._lca) || cmpC(a.cname, b.cname) || cmpC(a.cls, b.cls) ||
        cmpC(a.lecture, b.lecture);
    });
    for (i = 0; i < behind.length; i += 1) delete behind[i]._lca;

    /* left(관리자만) */
    var left = [];
    if (admin) {
      var rec = [], by = {}, order = [], s, r;
      for (i = 0; i < d.progress.length; i += 1) rec.push({ sid: d.progress[i].sid, sname: d.progress[i].sname, at: d.progress[i].last_at });
      for (i = 0; i < d.session.length; i += 1) rec.push({ sid: d.session[i].sid, sname: d.session[i].sname, at: d.session[i].ended_at });
      for (i = 0; i < d.qna.length; i += 1) {
        if (d.qna[i].sid != null) rec.push({ sid: d.qna[i].sid, sname: d.qna[i].sname, at: d.qna[i].created_at });
      }
      cons = d.consent || [];
      for (i = 0; i < cons.length; i += 1) rec.push({ sid: cons[i].sid, sname: null, at: cons[i].at });
      for (i = 0; i < rec.length; i += 1) {
        r = rec[i];
        if (!has(by, r.sid)) { by[r.sid] = []; order.push(r.sid); }
        by[r.sid].push(r);
      }
      for (i = 0; i < order.length; i += 1) {
        s = order[i];
        var inRoster = false, rid = s.split('|')[0], last = null, best = null, rows = by[s];
        for (j = 0; j < rs.length; j += 1) { if (rs[j].skey === s || rs[j].rid === rid) inRoster = true; }
        if (inRoster) continue;
        for (j = 0; j < rows.length; j += 1) {
          if (rows[j].at != null && (last == null || tms(rows[j].at) > tms(last))) last = rows[j].at;
        }
        rows = rows.filter(function (y) { return str(y.sname) !== ''; });
        rows.sort(function (a, b) { return cmpAtDesc(a.at, b.at) || cmpC(a.sname, b.sname); });
        best = rows.length ? rows[0].sname : tailName(s);
        left.push({ skey: s, sname: best, last_at: last });
      }
      left.sort(function (a, b) { return cmpAtDesc(a.last_at, b.last_at) || cmpC(a.skey, b.skey); });
    }

    /* locked: 지금 로그인이 잠긴 학생. 잠금 대상은 로그인과 같게 셈(이름이 명단에 한 명뿐이면 k:학생키, 아니면 n:이름) */
    var locked = [], nowN = nowMs(), mine = admin ? null : myClassIds(d, name), cnt = {}, crow = classRows(d), st, cs, ci, cn, r;
    for (i = 0; i < rs.length; i += 1) cnt[' ' + rs[i].nname] = (cnt[' ' + rs[i].nname] || 0) + 1;
    for (i = 0; i < rs.length; i += 1) {
      r = rs[i];
      if (!admin && !inMine(r, mine)) continue;
      st = lockOf(d, cnt[' ' + r.nname] === 1 ? 'k:' + r.skey : 'n:' + r.nname, nowN);
      if (!st) continue;
      cs = [];
      for (j = 0; j < r.cls.length; j += 1) {
        cn = '';
        for (ci = 0; ci < crow.length; ci += 1) { if (crow[ci].id === r.cls[j]) { cn = crow[ci].name; break; } }
        cs.push({ id: r.cls[j], name: cn });
      }
      cs.sort(function (a, b) { return cmpC(a.name, b.name) || cmpC(a.id, b.id); });
      locked.push({
        skey: r.skey, sname: r.sname, cls: cs.map(function (x) { return x.id; }), cnames: cs.map(function (x) { return x.name; }),
        secs: st.secs, day: st.day
      });
    }
    locked.sort(function (a, b) { return cmpC(a.sname, b.sname) || cmpC(a.skey, b.skey); });

    return { ok: true, waiting: { count: w.length, items: w.slice(0, 20) }, behind: behind, left: left, locked: locked };
  }

  /* 학생 기기 목록(선생님만 · 열쇠·해시·번호 빼고) · 학생키 → 만든 때 → 해시 순 */
  function lec_keys(d) {
    if (!ME) return { ok: false, err: 'forbidden' };
    var rows = d.key.slice().sort(function (x, y) {
      var ta = tms(x.created_at), tb = tms(y.created_at);
      return cmpC(x.sid, y.sid) || (ta < tb ? -1 : (ta > tb ? 1 : 0)) || cmpC(x.kh, y.kh);
    });
    return {
      ok: true,
      items: rows.map(function (k) {
        return {
          sid: k.sid, rid: k.rid, sname: k.sname, cls: (k.cls || []).slice(), dev: k.dev,
          made_by: k.made_by, created_at: k.created_at, last_at: k.last_at
        };
      })
    };
  }

  /* 개인 링크 만들기(선생님만): 명단의 그 학생 열쇠를 새로 만들어 한 번 돌려줌(표에는 해시만) */
  function lec_link(d, a) {
    if (!ME) return { ok: false, err: 'forbidden' };
    var X = L(), sk = a.p_skey, rs, i, r = null;
    if (X.btrim(sk) === '') return { ok: false, err: 'input' };
    rs = roster(d);
    for (i = 0; i < rs.length; i += 1) { if (rs[i].skey === sk) { r = rs[i]; break; } }
    if (!r) return { ok: false, err: 'nomatch' };
    var key = X.hex64(), now = pgts(nowMs());
    d.key.push({
      kh: kh(key), sid: r.skey, rid: r.rid, pin: '', sname: r.sname, cls: (r.cls || []).slice(), sch: schOf(d, r.skey),
      dev: '개인 링크', made_by: ME.name, created_at: now, last_at: now
    });
    return { ok: true, key: key };
  }

  /* 그 학생의 모든 기기에서 로그아웃(선생님만 · 개인 링크도) · 지운 수 */
  function lec_logout_all(d, a) {
    if (!ME) return { ok: false, err: 'forbidden' };
    var sk = a.p_skey;
    if (L().btrim(sk) === '') return { ok: false, err: 'input' };
    var before = d.key.length;
    d.key = d.key.filter(function (k) { return k.sid !== sk; });
    return { ok: true, n: before - d.key.length };
  }

  var STAFF = {
    lec_todo: lec_todo, lec_confirm: lec_confirm, lec_unconfirm: lec_unconfirm, lec_forget: lec_forget, lec_unlock: lec_unlock,
    lec_keys: lec_keys, lec_link: lec_link, lec_logout_all: lec_logout_all, lec_att_staff: lec_att_staff
  };

  // VC1 선생님 — 히즈톡(12-10) 선생님 함수 흉내: lec_voice_list · lec_voice_reply(p_cid) · lec_voice_mark · lec_todo voice 칸
  /* 약속 = voice_build_brief.md «서버 ↔ 앱 약속» · 표 d.voice = 아래 «VC1 학생» 흉내와 같은 한 표(줄 하나 = 글 한 줄 · 처음 글은 parent null ·
     이어 쓰기 · 학원 답은 parent = 처음 글 id · 서버 lec_voice 와 같은 꼴) — 학생 앱에서 쓴 글이 관리 앱 목록에 그대로 보이고 답이 학생 앱으로 감(12-10 합치기)
     d.voice_mute {sid: 풀리는 ms}
     옛 서버(함수 없음) = ?novo=1 또는 window.__lecNoVoice = true 또는 ?oldsql=1 → 세 함수 404 · lec_todo 에 voice 칸 없음
     학생 쪽 함수(lec_voice_put · lec_voice_me …)는 아래 «VC1 학생» 절에 */
  function voNo() {
    var q = '';
    try { q = w.location.search; } catch (e) { q = ''; }
    return OLD || /[?&]novo=1(&|$)/.test(q) || w.__lecNoVoice === true;
  }
  function voRootsT(d) { return voDb(d).filter(function (x) { return !x.parent && !x.gone; }); }
  function voKidsT(d, id) { return d.voice.filter(function (y) { return y.parent === id && !y.gone; }).sort(function (a, b) { return tms(a.at) - tms(b.at); }); }
  /* 시험 손잡이: 가정이 이어 쓴 것처럼(서버 보고 8 · st 'sent' · seen_at 지움) — LecMock.staff.rpc 밖에서 부름 */
  w.__lecVoFamily = function (name, body) {
    var d = load(), a = voRootsT(d), i;
    for (i = 0; i < a.length; i += 1) {
      if (voName(d, a[i]) !== name) continue;
      d.voice.push({ id: L().uuid(), sid: a[i].sid, kh: a[i].kh, cat: a[i].cat, tgt: a[i].tgt, who: a[i].who, whn: '', body: body, parent: a[i].id, staff: false, by: '', at: pgts(nowMs()), cid: null });
      a[i].st = 'sent'; a[i].seen_at = null;
      save(d);
      return true;
    }
    return false;
  };
  function voGoneM(fn) { if (voNo()) throw httpErr(404, 'PGRST202', 'Could not find the function public.' + fn); }
  function voSeed(d) {
    var rs = roster(d), by = {}, i, now = nowMs(), out = [];
    for (i = 0; i < rs.length; i += 1) by[rs[i].sname] = rs[i];
    function row(nm, o) {
      var r = by[nm];
      if (!r) return;
      var x = { id: L().uuid(), sid: r.skey, sname: r.sname, kh: o.kh || null, cat: o.cat, tgt: o.cat === 'ask' ? 't' : 'b', who: o.who, dev: o.dev || '아이폰', whn: o.whn || '',
        body: o.body, parent: null, staff: false, by: '', at: pgts(now - o.ago), cid: null, st: o.st || 'sent', seen_at: o.seen ? pgts(now - o.seen) : null, hidden: false, closed: !!o.closed };
      out.push(x);
      (o.more || []).forEach(function (m) {
        out.push({ id: L().uuid(), sid: x.sid, kh: x.kh, cat: x.cat, tgt: x.tgt, who: m.by ? '' : x.who, whn: '', body: m.body, parent: x.id, staff: !!m.by, by: m.by || '', at: pgts(now - m.ago), cid: null, stu_seen: true });
      });
    }
    row('김하늘', { who: 'p', cat: 'ask', ago: 30 * MINUTE, body: '하늘이가 어제 수업 13번 지문 요지를 잘 모르겠다고 합니다. 다음 수업 때 한 번 더 짚어 주실 수 있을까요?' });
    row('이바다', { who: 's', cat: 'ask', ago: 26 * HOUR, dev: '갤럭시', body: '선생님 워크북 12번 빈칸 답이 해설이랑 달라요. 제가 쓴 게 틀린 건지 궁금해요.' });
    row('한겨울', { who: 'p', cat: 'talk', whn: 'eve', ago: 3 * HOUR, kh: 'gone-kh', body: '겨울이 진도 상담을 한 번 받고 싶습니다. 저녁 시간이 편합니다.' });
    row('박구름', { who: 'p', cat: 'thx', ago: 2 * DAY, st: 'ans', seen: 2 * DAY - HOUR, body: '구름이가 요즘 영어 시간이 즐겁다고 해요. 늘 감사합니다.',
      more: [{ by: '원장', ago: 2 * DAY - 2 * HOUR, body: '말씀 감사합니다. Joey 선생님께도 꼭 전하겠습니다.' }] });
    row('최새봄', { who: 's', cat: 'idea', ago: 5 * DAY, st: 'ans', seen: 5 * DAY, closed: true, body: '단어 시험 범위를 조금 일찍 알려 주시면 좋겠어요.',
      more: [{ by: '원장', ago: 5 * DAY - HOUR, body: '좋은 생각이에요. 다음 주부터 수업 전날 반 카톡방에 올릴게요.' }, { ago: 5 * DAY - 2 * HOUR, body: '고마워요!' }] });
    row('정단비', { who: 'p', cat: 'ask', ago: DAY + 2 * HOUR, st: 'ok', seen: DAY, body: '단비가 다음 주 화요일 수업에 늦을 것 같습니다.' });
    return out;
  }
  /* 한 표: 없으면 씨앗(학생 쪽 흉내가 먼저 [] 로 만들었으면 씨앗 없음) · 예전 판(줄마다 thread 를 품은 꼴)이 저장소에 남아 있으면 납작하게 풀어 둠 */
  function voDb(d) {
    var i, j, x, t, flat;
    if (!isArr(d.voice)) d.voice = voSeed(d);
    for (i = 0; i < d.voice.length; i += 1) { if (isArr(d.voice[i].thread)) break; }
    if (i < d.voice.length) {
      flat = [];
      for (i = 0; i < d.voice.length; i += 1) {
        x = d.voice[i];
        if (!isArr(x.thread)) { flat.push(x); continue; }
        t = x.thread; delete x.thread;
        x.parent = null; x.staff = false; x.by = ''; x.tgt = x.cat === 'ask' ? 't' : 'b'; x.body = t.length ? t[0].body : '';
        flat.push(x);
        for (j = 1; j < t.length; j += 1) flat.push({ id: t[j].id, sid: x.sid, kh: x.kh, cat: x.cat, tgt: x.tgt, who: '', whn: '', body: t[j].body, parent: x.id, staff: !!t[j].staff, by: t[j].by || '', at: t[j].at, cid: t[j].cid || null, stu_seen: true });
      }
      d.voice = flat;
    }
    if (!d.voice_mute || typeof d.voice_mute !== 'object' || isArr(d.voice_mute)) d.voice_mute = {};
    return d.voice;
  }
  function voName(d, x) { return x.sname || rosterName(d, x.sid) || ''; }
  function voDev(d, x) {
    var i;
    if (x.dev) return x.dev;
    for (i = 0; i < d.key.length; i += 1) { if (x.kh && d.key[i].kh === x.kh) return str(d.key[i].dev); }
    return '';
  }
  /* 처음 글 + 이어진 줄(시각 차례) */
  function voThreadT(d, x) { return [x].concat(voKidsT(d, x.id)); }
  /* 범위: 원장님 = 모두 · 선생님 = ask 이고 내 반 학생(mySids · R1 전 서버 = 선생님이면 모두) */
  function voSees(d, x) {
    if (!ME) return false;
    if (ME.admin) return true;
    if (x.cat !== 'ask') return false;
    var s = mySids(d);
    return s == null || s.indexOf(x.sid) >= 0;
  }
  function voLastMs(d, x) { var t = voThreadT(d, x); return tms(t[t.length - 1].at); }
  function voOpen(d, x) { return !x.closed && nowMs() - voLastMs(d, x) < 14 * DAY; }
  function voLate(d, x) {
    if (x.st !== 'sent' || x.seen_at) return false;
    if (voKidsT(d, x.id).some(function (y) { return y.staff; })) return false;
    return nowMs() - tms(x.at) > DAY;
  }
  function voWaits(d, x) { return x.st === 'sent' && !x.hidden && voOpen(d, x); }
  function voClsName(d, sid) {
    var rs = roster(d), cr = classRows(d), i, j;
    for (i = 0; i < rs.length; i += 1) {
      if (rs[i].skey !== sid) continue;
      for (j = 0; j < cr.length; j += 1) { if (rs[i].cls.indexOf(cr[j].id) >= 0) return cr[j].name; }
    }
    return '';
  }
  function voKeyless(d, x) {
    if (!x.kh) return false;
    return !d.key.some(function (k) { return k.kh === x.kh; });
  }
  function lec_voice_list(d) {
    voGoneM('lec_voice_list');
    if (!ME) return { ok: false, err: 'forbidden' };
    var a = voRootsT(d), boss = !!ME.admin, now = nowMs(), rows = [], wait = 0;
    a.forEach(function (x) {
      if (!voSees(d, x) || (now - voLastMs(d, x) > 60 * DAY && x.st !== 'sent')) return;   /* 답 기다리는 대화는 60일 지나도 나옴(서버 보고 7) */
      if (!boss && x.hidden) return;
      var mu = d.voice_mute[x.sid];
      if (voWaits(d, x)) wait += 1;
      rows.push({
        id: x.id, sid: x.sid, sname: voName(d, x), cls: voClsName(d, x.sid), who: x.who, dev: voDev(d, x), cat: x.cat, whn: x.whn || '', at: x.at, st: x.st || 'sent',
        seen_at: x.seen_at || null, late: boss && voLate(d, x), keyless: voKeyless(d, x), muted_until: mu && mu > now ? pgts(mu) : null,
        hidden: boss && !!x.hidden, can_reply: voOpen(d, x), last_at: pgts(voLastMs(d, x)), closed: !!x.closed,
        thread: voThreadT(d, x).map(function (t) { return { id: t.id, staff: !!t.staff, body: t.body, at: t.at, by: t.staff ? t.by : null }; })
      });
    });
    rows.sort(function (p, q) { return (p.st === 'sent' && !p.hidden && p.can_reply ? 0 : 1) - (q.st === 'sent' && !q.hidden && q.can_reply ? 0 : 1) || cmpAtDesc(p.at, q.at); });
    return { ok: true, boss: boss, rows: rows.slice(0, 200), wait: wait };
  }
  function voFind(d, id) {
    var a = voRootsT(d), i;
    for (i = 0; i < a.length; i += 1) { if (a[i].id === id) return voSees(d, a[i]) ? a[i] : null; }
    return null;
  }
  function lec_voice_reply(d, a) {
    voGoneM('lec_voice_reply');
    if (w.__lecVoReplyFail === true) throw httpErr(503, '', 'Service Unavailable');   /* 시험 손잡이: 답 보내기만 실패(글을 잃지 않는지 · 다시 보내기) */
    if (!ME) return { ok: false, err: 'forbidden' };
    var x = voFind(d, a.p_id), body = L().btrim(str(a.p_body)), i, now = pgts(nowMs()), ln, all = d.voice;
    var cid = typeof a.p_cid === 'string' && /^[A-Za-z0-9_-]{8,64}$/.test(a.p_cid) ? a.p_cid : null;   /* 꼴이 틀리면 null(서버 보고 2) */
    if (!x) return { ok: false, err: 'nf' };
    if (cid) {   /* 같은 cid = 처음 답 그대로 again:true · 다른 대화에서 온 같은 cid = dup */
      for (i = 0; i < all.length; i += 1) {
        if (all[i].cid !== cid) continue;
        return all[i].staff && all[i].parent === x.id ? { ok: true, id: all[i].id, st: x.st, again: true } : { ok: false, err: 'dup' };
      }
    }
    if (body.length < 1 || body.length > 1000) return { ok: false, err: 'len' };
    if (!voOpen(d, x)) return { ok: false, err: 'chain' };
    ln = { id: L().uuid(), sid: x.sid, kh: x.kh, cat: x.cat, tgt: x.tgt, who: '', whn: '', body: body, parent: x.id, staff: true, by: ME.admin ? '원장' : ME.name, at: now, cid: cid, stu_seen: false };
    all.push(ln);
    x.st = 'ans';
    if (!x.seen_at) x.seen_at = now;
    return { ok: true, id: ln.id, st: x.st };
  }
  function lec_voice_mark(d, a) {
    voGoneM('lec_voice_mark');
    if (!ME) return { ok: false, err: 'forbidden' };
    var p = a.p && typeof a.p === 'object' && !isArr(a.p) ? a.p : {}, op = str(p.op), now = nowMs(), x, n = 0;
    voDb(d);
    if (op === 'seen') {
      (isArr(p.ids) ? p.ids : []).forEach(function (id) { var y = voFind(d, str(id)); if (y && !y.seen_at) { y.seen_at = pgts(now); n += 1; } });
      return { ok: true, n: n };
    }
    if (op === 'ok' || op === 'close' || op === 'hide') {
      x = voFind(d, str(p.id));
      if (!x) return { ok: false, err: 'nf' };
      if (op === 'hide' && !ME.admin) return { ok: false, err: 'forbidden' };
      if (op === 'ok') { if (x.st === 'sent') x.st = 'ok'; if (!x.seen_at) x.seen_at = pgts(now); }
      if (op === 'close') { x.closed = true; if (!x.seen_at) x.seen_at = pgts(now); }
      if (op === 'hide') x.hidden = p.on !== false;   /* on:false = 숨김 풀기 */
      return { ok: true };
    }
    if (op === 'mute' || op === 'unmute') {
      if (!ME.admin) return { ok: false, err: 'forbidden' };
      if (!str(p.sid)) return { ok: false, err: 'input' };
      if (op === 'mute') d.voice_mute[str(p.sid)] = now + Math.max(1, Math.min(30, +p.days || 7)) * DAY;
      else delete d.voice_mute[str(p.sid)];
      return { ok: true };
    }
    return { ok: false, err: 'input' };
  }
  SIG.lec_voice_list = { p: 'json?' };
  SIG.lec_voice_reply = { p_id: 'uuid', p_body: 'text', p_cid: 'text?' };
  SIG.lec_voice_mark = { p: 'json' };
  STAFF.lec_voice_list = lec_voice_list;
  STAFF.lec_voice_reply = lec_voice_reply;
  STAFF.lec_voice_mark = lec_voice_mark;
  /* lec_todo 답에 voice:{count, late}(waiting 칸은 그대로 · late = 원장님만 · 선생님 0) */
  STAFF.lec_todo = function (d, a) {
    var r = lec_todo(d, a), n = 0, late = 0;
    if (!r || r.ok === false || voNo()) return r;
    voRootsT(d).forEach(function (x) {
      if (!voSees(d, x) || !voWaits(d, x)) return;
      n += 1;
      if (ME.admin && voLate(d, x)) late += 1;
    });
    r.voice = { count: n, late: late };
    return r;
  };

  /* 선생님 판정(class-setup.sql lec__staff 와 같게): 로그인 이메일만 · user_metadata 는 보지 않음.
     아이디@his.kr 만 · benjamin = 관리자 · joey · dana · 선생님 목록(teacherAccounts)의 이름 · 그 밖은 아이디 */
  function staffByEmail(d, email) {
    var X = L(), e = trimWs(email).toLowerCase(), at = e.indexOf('@'), un, ta, t;
    if (at < 0 || e.slice(at) !== '@his.kr') return null;
    un = e.slice(0, at);
    if (un === 'benjamin') return { name: 'Benjamin', admin: true };
    if (un === 'joey') return { name: 'Joey', admin: false };
    if (un === 'dana') return { name: 'Dana', admin: false };
    ta = d && d.teacherAccounts && typeof d.teacherAccounts === 'object' && !isArr(d.teacherAccounts) ? d.teacherAccounts : {};
    t = has(ta, un) ? ta[un] : null;
    if (t && typeof t === 'object' && !isArr(t) && !X.truthy(t.del) && X.truthy(t.name)) return { name: str(t.name), admin: false };
    return { name: un, admin: false };
  }
  /* 선생님이 아닌 로그인: 표는 읽어도 빈 것처럼([]) · 넣기는 403(행 보안) · 고치기·지우기는 0줄 */
  function denyInsert() { return httpErr(403, '42501', 'new row violates row-level security policy'); }

  /* R1(Q1 · F7) 선생님 표 범위(class-setup.sql lec__my_sids · lec__my_qids 와 같음):
     원장님(admin) = 모두(null) · 다른 선생님 = 내 반(반 담당 = 내 이름) 학생 열쇠 · R1 전 서버 = 선생님이면 모두(null) */
  function mySids(d) {
    if (!ME) return [];
    if (!r1On() || ME.admin) return null;
    var mine = classRows(d).filter(function (c) { return c.owner === ME.name; }).map(function (c) { return c.id; });
    var out = [];
    roster(d).forEach(function (r) {
      if ((r.cls || []).some(function (c) { return mine.indexOf(c) >= 0; }) && out.indexOf(r.skey) < 0) out.push(r.skey);
    });
    return out;
  }
  function myQids(d, sids) {
    if (sids == null) return null;
    return d.qna.filter(function (q) { return q.sid != null && sids.indexOf(q.sid) >= 0; }).map(function (q) { return q.id; });
  }
  /* 표 줄을 이 선생님이 볼 수 있나(질문 표는 내 학생 줄 또는 내 학생 질문에 달린 줄) */
  function seeRow(x, sids, qids) {
    if (sids == null) return true;
    if (x.sid != null && sids.indexOf(x.sid) >= 0) return true;
    return !!qids && x.parent != null && qids.indexOf(x.parent) >= 0;
  }
  function staffRows(d, rows, qna) {
    if (!ME) return [];
    var sids = mySids(d), qids = qna ? myQids(d, sids) : null;
    return (rows || []).filter(function (x) { return seeRow(x, sids, qids); });
  }
  /* lec_session 칸: R1 = asked · via · late 있음(R1 전 보기는 null · null · false) · R1 전 서버 = 세 칸 없음 */
  function sessRow(x) {
    var o = {}, k;
    for (k in x) { if (has(x, k) && k !== 'asked' && k !== 'via' && k !== 'late' && k !== 'seen') o[k] = x[k]; }   /* CDL 보기 칸(seen)은 선생님 화면이 안 읽음 */
    if (r1On()) {
      o.asked = x.asked == null ? null : x.asked;
      o.via = x.via == null ? null : x.via;
      o.late = !!x.late;
    }
    return o;
  }

  /* 선생님 함수 부르기(진짜 화면의 sb.rpc 와 같은 꼴 · 값 꼴 검사 포함) */
  function staffRpc(fn, args) {
    return withDb(function (d) {
      var a = checkArgs(fn, args);
      if (!has(STAFF, fn)) throw httpErr(404, 'PGRST202', 'Could not find the function public.' + fn);
      return clone(STAFF[fn](d, a));
    });
  }

  /* P1 files 칸 검사(SQL check lec_lecture_files_ok 와 같음) */
  function filesOk(v) {
    var i, e;
    if (!isArr(v) || v.length > 2) return false;
    for (i = 0; i < v.length; i += 1) {
      e = v[i];
      if (!e || typeof e !== 'object' || isArr(e)) return false;
      if (typeof e.p !== 'string' || !PDF_P.test(e.p) || typeof e.n !== 'string' || typeof e.b !== 'number') return false;
    }
    return true;
  }
  function storeChk(d, key) {
    if (STOREFAIL) throw httpErr(400, '404', 'Bucket not found');
    if (!ME) throw httpErr(403, '403', 'new row violates row-level security policy');
    if (typeof key !== 'string' || !PDF_P.test(key)) throw httpErr(400, 'InvalidKey', 'Invalid key: ' + key);
    if (!isArr(d.objects)) d.objects = [];
  }

  var staff = {
    me: function () { return later(function () { return ME; }); },
    /* 시험용: 지금 로그인 바꾸기
       - {email, user_metadata} = 진짜 서버처럼 이메일만 보고 정함(선생님이 아니면 null · user_metadata 는 무시)
       - {name, admin} = 이미 정해진 선생님(연습 화면이 쓰는 꼴) · null = 히즈북스 선생님이 아닌 로그인 */
    setMe: function (o) {
      if (o && has(o, 'email')) ME = staffByEmail(load(), o.email);
      else ME = o ? { name: str(o.name), admin: !!o.admin } : null;
      return ME ? clone(ME) : null;
    },
    rpc: staffRpc,
    todo: function () { return staffRpc('lec_todo', {}); },
    /* C1: 결석한 날 수업 · 교실에서 들음 · 덜 본 학생 띠 */
    att: function () { return staffRpc('lec_att_staff', {}); },
    confirm: function (lecture, skey, note) {
      var a = { p_lecture: lecture, p_skey: skey };
      if (note !== undefined) a.p_note = note;
      return staffRpc('lec_confirm', a);
    },
    unconfirm: function (lecture, skey) { return staffRpc('lec_unconfirm', { p_lecture: lecture, p_skey: skey }); },
    forget: function (skey) { return staffRpc('lec_forget', { p_skey: skey }); },
    /* 잠금 풀기 → {ok, cleared} */
    unlock: function (skey) { return staffRpc('lec_unlock', { p_skey: skey }); },
    /* 기록 동의 표(선생님은 읽기만) */
    consents: function () { return withDb(function (d) { return staffRows(d, d.consent || [], false); }); },
    classes: function () { return withDb(function (d) { return d.classes; }); },
    lectures: function () { return withDb(function (d) { return ME ? d.lecture.map(stripNew) : []; }); },

    /* 새 강의(id 가 없거나 처음 보는 id) = 넣기 · 있는 id = 고치기. 고친 줄을 돌려줌
       (선생님이 아니면: 넣기 403 · 고치기는 고칠 줄이 안 보여 406 PGRST116 — .update().select().single() 과 같게) */
    saveLecture: function (o) {
      return withDb(function (d) {
        o = o || {};
        if (!ME) {
          if (o.id && findLecture(d, o.id)) throw httpErr(406, 'PGRST116', 'JSON object requested, multiple (or no) rows returned');
          throw denyInsert();
        }
        var k, v = {};
        for (k in o) {
          if (!has(o, k) || o[k] === undefined) continue;
          if (!has(COLS, k) || noCol(k)) throw httpErr(400, 'PGRST204', 'Could not find the \'' + k + '\' column of \'lec_lecture\'');
          v[k] = colVal(k, o[k]);
          if (k === 'files' && !filesOk(v[k])) throw httpErr(400, '23514', 'new row for relation "lec_lecture" violates check constraint "lec_lecture_files_ok"');
        }
        var l = v.id ? findLecture(d, v.id) : null, now = pgts(nowMs());
        if (!l) {
          l = {
            id: v.id || L().uuid(), title: '', book: '', yt: '', dur: 0, chapters: [], class_ids: [],
            lesson_on: null, posted_on: today(), until: null, hidden: false, created_by: '', created_at: now, updated_at: now,
            lesson_more: [], runner: {}, lesson_cls: {}, files: [], school_keys: []
          };
          for (k in v) { if (has(v, k)) l[k] = v[k]; }
          d.lecture.push(l);
          return stripNew(l);
        }
        var oldDur = l.dur;
        for (k in v) { if (has(v, k) && k !== 'id') l[k] = v[k]; }
        if (!has(v, 'updated_at')) l.updated_at = now; /* 진짜 화면도 updated_at 을 직접 넣어야 함(SQL 에 갱신 장치 없음) */
        if (has(v, 'dur') && l.dur !== oldDur) durChanged(d, l.id, l.dur);
        return stripNew(l);
      });
    },

    /* P1 저장 곳 lec-pdf 흉내: 올리기(upsert 없음 · 같은 이름 409) · 지우기 · 목록(시험용) */
    pdfPut: function (key, size, type) {
      return withDb(function (d) {
        storeChk(d, key);
        if (type !== undefined && type !== 'application/pdf') throw httpErr(415, '415', 'mime type ' + type + ' is not supported');
        if (+size > 31457280) throw httpErr(413, '413', 'The object exceeded the maximum allowed size');
        var i;
        for (i = 0; i < d.objects.length; i += 1) {
          if (d.objects[i].name === key) throw httpErr(409, '409', 'The resource already exists');
        }
        d.objects.push({ name: key, size: +size || 0, created_at: pgts(nowMs()) });
        return { path: key };
      });
    },
    pdfDel: function (keys) {
      return withDb(function (d) {
        if (STOREFAIL) throw httpErr(400, '404', 'Bucket not found');
        if (!ME) return [];
        if (!isArr(d.objects)) d.objects = [];
        keys = isArr(keys) ? keys : [keys];
        var out = [];
        d.objects = d.objects.filter(function (o) {
          if (keys.indexOf(o.name) >= 0) { out.push({ name: o.name }); return false; }
          return true;
        });
        return out;
      });
    },
    pdfList: function () { return withDb(function (d) { return isArr(d.objects) ? d.objects : []; }); },

    /* 지우면 진도 · 보기 기록 · 질문도 함께(SQL 의 on delete cascade) */
    deleteLecture: function (id) {
      return withDb(function (d) {
        if (!ME) return false;
        var had = !!findLecture(d, id);
        dropLecture(d, id);
        return had;
      });
    },

    /* R1: 원장님 = 모두 · 다른 선생님 = 내 반 학생 줄만(질문은 + 그 학생 질문에 달린 답) · 보기 표는 칸 셋(asked · via · late) */
    progress: function () {   /* CDL: 새 서버 · 되돌린 서버 = laps 칸(0 이상 정수) · CDL 전 서버 = laps 칸 없음 */
      return withDb(function (d) { return staffRows(d, d.progress, false).map(function (x) { return cdlProg(d, x); }); });
    },
    sessions: function () { return withDb(function (d) { return staffRows(d, d.session, false).map(sessRow); }); },
    qna: function () { return withDb(function (d) { return staffRows(d, d.qna, true); }); },

    /* 답변: 질문(q = 줄 또는 id) 아래에 선생님 이름으로 · 공개 여부는 질문을 따름
       R1(F7 · 행 보안 lec_staff_add): teacher = 로그인한 선생님 이름(다르면 42501 · 시험용 셋째 인자) · 그 질문이 내 범위(다른 선생님 = 내 학생 질문) */
    answer: function (q, body, teacher) {
      return withDb(function (d) {
        if (!ME) throw denyInsert();
        var row = findQna(d, q && typeof q === 'object' ? q.id : q);
        if (r1On()) {
          if (teacher !== undefined && teacher !== ME.name) throw denyInsert();
          var sids = mySids(d);
          if (sids != null && (!row || myQids(d, sids).indexOf(row.id) < 0)) throw denyInsert();
        }
        if (!row) throw httpErr(400, '23503', 'parent question not found');
        if (body == null) throw httpErr(400, '23502', 'null value in column "body" violates not-null constraint');
        var x = {
          id: L().uuid(), lecture_id: row.lecture_id, parent: row.id, sid: null, sname: null, teacher: ME.name, at_s: null,
          body: str(body), private: !!row.private, stu_seen: false, deleted: false, created_at: pgts(nowMs()),
          kind: row.kind || 'content'
        };
        d.qna.push(x);
        return x;
      });
    },

    /* 질문 · 답변 지우기 = deleted 표시(R1: deleted 칸만 · 읽는 범위 밖 줄은 0줄 = false · 본문은 그대로) */
    qdelete: function (id) {
      return withDb(function (d) {
        if (!ME) return false;
        var x = findQna(d, id);
        if (!x) return false;
        var sids = mySids(d);
        if (!seeRow(x, sids, myQids(d, sids))) return false;
        x.deleted = true;
        return true;
      });
    },

    /* 학생 기기 목록 → {ok, items}(열쇠·해시·번호 없음) · sid 를 주면 그 학생 것만.
       기기 표(lec_key)는 선생님도 표로 못 읽음 → 함수(lec_keys)로만 */
    keys: function (sid) {
      return staffRpc('lec_keys', {}).then(function (r) {
        if (r && r.ok && sid != null) r.items = r.items.filter(function (k) { return k.sid === sid; });
        return r;
      });
    },

    /* 개인 링크 열쇠 만들기 → {ok, key} · 명단에 없으면 {ok:false, err:'nomatch'}.
       student = 명단 줄({skey}) · 학생({id, name}) · skey 글자 */
    makeLink: function (student) {
      var sk = null;
      if (typeof student === 'string') sk = student;
      else if (student && student.skey) sk = student.skey;
      else if (student) sk = L().skey(student.id, student.name);
      return staffRpc('lec_link', { p_skey: sk });
    },

    /* 모든 기기 로그아웃 = 그 학생의 열쇠를 모두 지움(개인 링크 포함) → {ok, n} */
    logoutAll: function (sid) { return staffRpc('lec_logout_all', { p_skey: sid }); }
  };

  function reset() {
    var d = seed();
    save(d);
    ME = { name: 'Benjamin', admin: true };
    return true;
  }

  w.LecMock = {
    rpc: rpc,
    staff: staff,
    reset: reset,
    CONSENT_VER: CONSENT_VER,
    /* 열쇠 해시(SQL lec__kh 와 같음) */
    kh: kh,
    /* 시험용: 지금 상태(살아 있는 객체 · 고친 뒤 save 로 저장) */
    db: function () { return load(); },
    save: function (d) { save(d); },
    ids: ID,
    STORE: STORE,
    /* 시험용: 옛 SQL 흉내 켜기·끄기(새 칸 lesson_more · runner 와 새 함수 lec_att · lec_att_staff 가 없는 서버) */
    oldSql: function (on) { if (on !== undefined) OLD = !!on; return OLD; },
    /* 시험용: lec_paper 만 없는 서버 켜기·끄기 */
    noPaper: function (on) { if (on !== undefined) NOPAPER = !!on; return NOPAPER; },
    /* 시험용: 고치기 전 출결 셈 켜기·끄기(M-2 결과 맞대기) */
    legacyAtt: function (on) { if (on !== undefined) LEGACY = !!on; return LEGACY; },
    noLcls: function (on) { if (on !== undefined) NOLCLS = !!on; return NOLCLS; },
    /* 시험용: P1(files 칸 · lec_pdf)을 안 넣은 서버 · 저장 곳을 못 만든 서버 켜기·끄기 */
    noPdf: function (on) { if (on !== undefined) NOPDF = !!on; return NOPDF; },
    /* 시험용: K1 볼 학교 칸(school_keys)을 안 넣은 서버 켜기·끄기 */
    noSk: function (on) { if (on !== undefined) NOSK = !!on; return NOSK; },
    /* 시험용: R1(진도 v2 · srv · 동의 agree 만 · 선생님 표 범위 · 지운 질문 본문)을 안 넣은 서버 켜기·끄기(?nor1=1 과 같음) */
    noR1: function (on) { if (on !== undefined) NOR1 = !!on; return NOR1; },
    storeFail: function (on) { if (on !== undefined) STOREFAIL = !!on; return STOREFAIL; }
  };

  /* ======================================================= C2 (11-16) 학교 시험 D-day · 시험 범위 영상
     class-setup.sql C2 절(lec_range 표 · lec_range_me · lec_range_staff · lec_range_save · lec_range_sync)과 같은 규칙.
     ?norange=1 또는 LecMock.noRange(true) = C2 함수만 없는 서버(?oldsql=1 도 없음) · 위 checkArgs 의 한 줄이 404 PGRST202 로.
     시연 자료(c2Ensure · 저장소에 한 번만 · d.c2 표시): 학생 학교 · 학년, 히즈북스 학교 시험 일정(app 'pt-etc' 줄 · main 에 옛 값),
     저장된 범위 두 줄. 오늘을 D 라 하면
       한빛여고 1학년 = 학교 일정 «2학기 기말고사» D+9~D+12 · 범위 저장됨(Joey · L1 L2 L5 L7) → 김하늘 · 최새봄 · 정단비 카드
         (정단비는 학년 칸 없이 학교 칸 «한빛여고 1학년» · 같은 id s1005 를 서은별도 써서 학생 열쇠로 들어감)
       바다고 1학년(이바다) = «2학기 기말» D+12 · 저장 안 됨 → 선생님 띠 · 학생 카드 없음
       푸른고(박구름) = 일정 지움 → 시험 없음 · 강노을 = 학교 없음 · 서은별 = 한빛여고 학년 모름
       새솔고 2학년(한겨울) = «기말고사» D+25 · 범위 저장됨(Dana · L3 L4) → 아직 D-20 밖이라 카드 없음
       한빛여고 2학년(윤가람) = 학년 예외 D+26(켬) · 저장 안 됨 → 선생님 띠(D-30 안)
     'pt-etc' 줄의 급여 · 금전 칸은 학생 쪽으로 새지 않는지 보려는 가짜 값
     ?manyexams=1 = 위에 더해 시험 다섯(c2Many · 띠가 여럿일 때) · 그냥 ?demo=1 은 위 그대로
     D2(11-19): ?nod2=1 또는 LecMock.noD2(true) = lec__sched 가 D1 판인 서버(모의고사 · 수능 · 반 D-day · cid 없음) ·
     시연 자료에 모의고사 · 반 D-day 는 넣지 않음(시연 학생 카드 그대로 · 검사가 저장소에 넣고 되돌림) */
  var NORANGE = false;
  try { NORANGE = /[?&]norange=1(&|$)/.test(w.location.search); } catch (e) { NORANGE = false; }
  var NOSCHED = false;   /* D1(11-19): lec_range_me 를 D1 앞 판으로(?nosched=1 · LecMock.noSched) */
  try { NOSCHED = /[?&]nosched=1(&|$)/.test(w.location.search); } catch (e) { NOSCHED = false; }
  var NOD2 = false;   /* D2(11-19): lec__sched 를 D2 앞 판(D1)으로(?nod2=1 · LecMock.noD2 · nat · sn · dd · cid 없음) */
  try { NOD2 = /[?&]nod2=1(&|$)/.test(w.location.search); } catch (e) { NOD2 = false; }
  var C2ID = {
    R1: '5eedc2a0-0000-4000-8000-000000000001',
    R2: '5eedc2a0-0000-4000-8000-000000000002'
  };

  /* lec__date: 'YYYY-MM-DD' · 있는 날 · 2000~2100 → 그 글자 · 아니면 null */
  function c2Date(v) {
    var m = typeof v === 'string' ? v.match(/^(\d{4})-(\d{2})-(\d{2})$/) : null, dt;
    if (!m || +m[1] < 2000 || +m[1] > 2100) return null;
    dt = new Date(Date.UTC(+m[1], +m[2] - 1, +m[3]));
    if (dt.getUTCFullYear() !== +m[1] || dt.getUTCMonth() + 1 !== +m[2] || dt.getUTCDate() !== +m[3]) return null;
    return v;
  }
  function c2Add(iso, n) {
    var p = str(iso).split('-'), dt = new Date(Date.UTC(+p[0], +p[1] - 1, +p[2] + n));
    return dt.getUTCFullYear() + '-' + pad(dt.getUTCMonth() + 1, 2) + '-' + pad(dt.getUTCDate(), 2);
  }
  /* 서버가 받는 date 인자(PostgREST): null · 'YYYY-MM-DD' 만(그 밖은 400 · 화면은 늘 이 꼴로 보냄) */
  function c2DateArg(v, name) {
    var m, dt;
    if (v === null || v === undefined) return null;
    m = typeof v === 'string' ? v.match(/^(\d{4})-(\d{2})-(\d{2})$/) : null;
    dt = m ? new Date(Date.UTC(+m[1], +m[2] - 1, +m[3])) : null;
    if (!m || dt.getUTCMonth() + 1 !== +m[2] || dt.getUTCDate() !== +m[3]) {
      throw httpErr(400, '22007', 'invalid input syntax for type date: ' + name);
    }
    return v;
  }
  /* 서버가 받는 배열 인자(text[] · uuid[]): null · 배열만(칸마다 꼴 검사 · 빈 칸은 그대로) */
  function c2ArrArg(v, type, name) {
    var o = [], i;
    if (v === null || v === undefined) return null;
    if (!isArr(v)) throw httpErr(400, '22P02', 'malformed array literal: ' + name);
    for (i = 0; i < v.length; i += 1) o.push(v[i] == null ? null : coerce(type, v[i], name));
    return o;
  }
  function c2Uniq(a) {
    var o = [], i;
    for (i = 0; i < a.length; i += 1) { if (a[i] != null && o.indexOf(a[i]) < 0) o.push(a[i]); }
    o.sort(cmpC);
    return o;
  }
  /* lec__range_ok: 명단에서 한 학생만 쓰는 rid · 모든 학생 열쇠(같은 rid 를 두 학생이 쓰면 그 rid 는 빠짐) */
  function c2Ids(d) {
    var rs = roster(d), o = {}, n = {}, i;
    for (i = 0; i < rs.length; i += 1) n['#' + rs[i].rid] = (n['#' + rs[i].rid] || 0) + 1;
    for (i = 0; i < rs.length; i += 1) {
      if (n['#' + rs[i].rid] === 1 && str(rs[i].rid) !== '') o['#' + rs[i].rid] = 1;
      o['#' + rs[i].skey] = 1;
    }
    return o;
  }
  /* 규칙 판 · 일정 시각: 서버와 같은 범위(판은 지금 1 뿐 · 시각 0 ~ 지금 + 5분 · C2 검수 L-2) */
  function c2Ver(v) { v = +v || 1; return Math.min(Math.max(Math.floor(v), 1), 1); }
  function c2T(v) { v = +v || 0; return Math.min(Math.max(Math.floor(v), 0), nowMs() + 5 * MINUTE); }
  /* 화면이 본 강의의 가장 늦은 만든 시각(ms · 0 ~ 지금 · 마지막 검수 L-2) */
  function c2Seen(v) { v = +v || 0; return Math.min(Math.max(Math.floor(v), 0), nowMs()); }
  /* 줄에 있던 받는 학생(rid · 학생 열쇠)의 반(마지막 검수 L-1 · M1 강의가 실제로 학생에게 가는지 보는 기준) */
  function c2RCls(d, ids) {
    var rs = roster(d), o = [], i, j;
    ids = isArr(ids) ? ids : [];
    for (i = 0; i < rs.length; i += 1) {
      if (ids.indexOf(rs[i].rid) < 0 && ids.indexOf(rs[i].skey) < 0) continue;
      for (j = 0; j < rs[i].cls.length; j += 1) { if (o.indexOf(rs[i].cls[j]) < 0) o.push(rs[i].cls[j]); }
    }
    return o;
  }
  /* 강의의 수업일(가장 늦은 수업일 · 없으면 올린 날) */
  function c2Day(l) {
    var a = arrOr(l.lesson_more).concat([l.lesson_on]), best = '', i;
    for (i = 0; i < a.length; i += 1) { if (typeof a[i] === 'string' && a[i] > best) best = a[i]; }
    return best || str(l.posted_on).slice(0, 10);
  }
  /* 저장한 뒤 올린 강의(C2 검수 M1 · 서버 lec_range_me 와 같음): 줄 저장(saved_at) 뒤에 만듦 · «모든 반» 아님 ·
     수업일이 시험 첫날 70일 전 ~ 시험 끝 날 전(볼 수 있는지 · 숨김 · 공개 끝은 부르는 쪽이 봄) */
  function c2New(g, l) {
    var day = c2Day(l);
    return !!(g && g.saved_at && isFinite(tms(l.created_at)) && isFinite(tms(g.saved_at)) && tms(l.created_at) > tms(g.saved_at) &&
      (l.class_ids || []).indexOf('*') < 0 && day && day >= c2Add(g.exam_on, -70) && day < g.end_on &&
      (!isArr(l.school_keys) || !l.school_keys.length || l.school_keys.indexOf(g.school_key) >= 0));   /* K1 M1 */
  }
  /* M2(11-16 원장님 «6·9 바꿔» · 서버 lec__ext_to 와 같음): 시험 범위 강의는 시험 끝 날까지(한국 날짜 · 그날 포함)
     내 rid(또는 학생 열쇠)가 든 꺼지지 않은 줄 가운데 오늘 <= 끝 날인 줄(같은 이름 · 같은 날짜면 나중에 저장한 줄 하나)에
     강의가 들었거나 저장한 뒤 올라온 강의(c2New)면 그 줄의 끝 날 · 여럿이면 가장 늦은 날 · 없으면 null
     강의의 until 은 고치지 않음 · 숨김 · 공개 전 · 남의 반은 부르는 쪽(isOpen)이 그대로 막음 */
  function extTo(d, l, k) {
    var t = today(), rid = str(k.rid) !== '' ? str(k.rid) : str(k.sid).split('|')[0], pick = {}, key, g, best = null;
    (d.range || []).forEach(function (r) {
      var rids = r && r.rids ? r.rids : [], cur, kk;
      if (!r || r.off || !(t <= r.end_on)) return;
      if (!((rid !== '' && rids.indexOf(rid) >= 0) || rids.indexOf(k.sid) >= 0)) return;
      kk = str(r.name) + '|' + r.exam_on + '|' + r.end_on;
      cur = pick[kk];
      if (!cur || c2Ts(r.saved_at, cur.saved_at) > 0 || (c2Ts(r.saved_at, cur.saved_at) === 0 && cmpC(r.id, cur.id) < 0)) pick[kk] = r;
    });
    for (key in pick) {
      if (!has(pick, key)) continue;
      g = pick[key];
      if (((g.lecture_ids || []).indexOf(l.id) >= 0 || c2New(g, l)) && (best == null || g.end_on > best)) best = g.end_on;
    }
    return best;
  }
  /* lec__ended_k: 공개 끝이 지났고 늘어난 끝 날도 없음 */
  function endedK(d, l, k) { return ended(l) && extTo(d, l, k) == null; }
  /* lec_home 의 until: 늘어난 끝 날이 더 늦으면 그 날(학생 화면이 지난 날짜를 보지 않게 · until 이 없으면 부르지 않음) */
  function extUntil(d, l, k) { var e = extTo(d, l, k); return e != null && e > l.until ? e : l.until; }
  function c2Meets(a, b) {
    var i;
    a = isArr(a) ? a : []; b = isArr(b) ? b : [];
    for (i = 0; i < a.length; i += 1) { if (b.indexOf(a[i]) >= 0) return true; }
    return false;
  }
  /* lec__range_json 과 같은 칸 · 같은 차례 */
  function c2Row(o) {
    return {
      id: o.id, school_key: str(o.school_key), grade: str(o.grade), term: str(o.term), name: str(o.name),
      school_nm: str(o.school_nm), exam_on: o.exam_on, end_on: o.end_on, show_on: o.show_on || c2Add(o.exam_on, -20),
      rids: o.rids || [], lecture_ids: o.lecture_ids || [], off: !!o.off,
      saved_by: str(o.saved_by), saved_at: o.saved_at || pgts(nowMs()), synced_at: o.synced_at || null,
      rule_ver: o.rule_ver || 1, src_t: o.src_t || 0
    };
  }
  function c2Ts(a, b) {
    var x = tms(a), y = tms(b);
    x = isFinite(x) ? x : 0; y = isFinite(y) ? y : 0;
    return x - y;
  }

  function c2Ensure(d) {
    if (!d || d.c2 === 1) return false;
    var X = w.Lec;
    if (!X || typeof X.examName !== 'function') return false;
    var info = {
      's1001|김하늘': { school: '한빛여고', grade: '1' },
      's1002|이바다': { school: '바다고등학교', grade: '1' },
      's1003|박구름': { school: '푸른고', grade: '1' },
      's1004|최새봄': { intake: { school: '한빛여자고등학교', grade: '1학년' } },
      's1005|정단비': { school: '한빛여고 1학년' },
      's2001|한겨울': { school: '새솔고', grade: '2' },
      's2002|윤가람': { school: '한빛여고', grade: '2' },
      's1005|서은별': { school: '한빛여고' }
    };
    var i, j, s, x, k, t0 = nowMs() - DAY;
    for (i = 0; i < (d.classes || []).length; i += 1) {
      for (j = 0; j < ((d.classes[i] && d.classes[i].students) || []).length; j += 1) {
        s = d.classes[i].students[j];
        x = s ? info[s.id + '|' + s.name] : null;
        if (!x) continue;
        if (x.school != null) s.school = x.school;
        if (x.grade != null) s.grade = x.grade;
        if (x.intake) {
          if (!s.intake || typeof s.intake !== 'object') s.intake = {};
          for (k in x.intake) { if (has(x.intake, k)) s.intake[k] = x.intake[k]; }
        }
      }
    }
    function dk(off) { return dayStr(off).replace(/-/g, '.'); }
    if (!d.app || typeof d.app !== 'object') d.app = {};
    if (!d.app.main || typeof d.app.main !== 'object') d.app.main = {};
    /* 줄 나누기 전에 main 에 남은 옛 값(시각 도장이 더 작아 pt-etc 것이 이김 · 옛길고는 끝난 시험) */
    d.app.main.examSchool = {
      '한빛여고': { label: '2학기 중간고사', date: dk(-40), t: t0 - HOUR },
      '옛길고': { label: '기말고사', date: dk(-100), end: dk(-98) }
    };
    d.app['pt-etc'] = {
      examSchool: {
        '한빛여고': { label: '2학기 기말고사', date: dk(9), end: dayStr(12), name: '한빛여고', by: 'Joey', t: t0 },
        '새솔고': { label: '기말고사', date: dayStr(25), by: 'Dana', t: t0 },
        '바다고': { label: '2학기 기말', date: dk(12), end: dk(13), t: t0 },
        '푸른고': { del: 1, t: t0 }
      },
      examSchoolG: {
        '한빛여고|2': { label: '2학기 기말고사', date: dk(26), end: dk(27), on: 1, by: 'Dana', t: t0 }
      },
      payroll: { 'Joey|C2-FAKE': { amount: 1234567, note: 'C2-FAKE-PAYROLL' } },
      cash: { 'C2-FAKE': { amount: 7654321, note: 'C2-FAKE-CASH' } }
    };
    var n1 = X.examName('2학기 기말고사', dayStr(9)), n2 = X.examName('기말고사', dayStr(25));
    d.range = [
      c2Row({
        id: C2ID.R1, school_key: '한빛여고', grade: '1', term: n1.term, name: n1.name, school_nm: '한빛여고',
        exam_on: dayStr(9), end_on: dayStr(12), rids: ['s1001', 's1004', 's1005|정단비'],
        lecture_ids: [ID.L1, ID.L2, ID.L5, ID.L7], saved_by: 'Joey', saved_at: pgts(atMs(-1, 21, 10)), src_t: t0
      }),
      c2Row({
        id: C2ID.R2, school_key: '새솔고', grade: '2', term: n2.term, name: n2.name, school_nm: '새솔고',
        exam_on: dayStr(25), end_on: dayStr(25), rids: ['s2001'],
        lecture_ids: [ID.L3, ID.L4], saved_by: 'Dana', saved_at: pgts(atMs(-1, 22, 0)), src_t: t0
      })
    ];
    d.c2 = 1;
    return true;
  }

  /* ?manyexams=1 = 시험이 여럿 몰린 때(C2 검수 M3 · L1 · L5 화면 확인용): 고1 A반(Joey)에 학생 다섯 + 학교 시험 일정 다섯
       동해고 «2학기 기말고사» D+5 · 솔빛여자고등학교(솔빛여고) «기말고사» D+7(긴 이름) · 한결고 시험 이름 없음 D+15 ·
       가람중학교 3학년 «2학기 기말고사» D+20 · 은하고 «2학기 기말고사» D-1 ~ D+2(시험 중)
     → 바다고까지 Joey 띠 여섯(셋만 보이고 «시험 범위 3개 더 고르기») · 그냥 ?demo=1 로 돌아가면 넣은 것을 걷어 냄 */
  var MANY = false;
  try { MANY = /[?&]manyexams=1(&|$)/.test(w.location.search); } catch (e) { MANY = false; }
  var C2MANY = [
    { id: 's1101', name: '남동해', tel: '6101', school: '동해고', grade: '1', key: '동해고', rec: { label: '2학기 기말고사', d: 5 } },
    { id: 's1102', name: '오솔빛', tel: '6102', school: '솔빛여자고등학교', grade: '1', key: '솔빛여고',
      rec: { label: '기말고사', d: 7, name: '솔빛여자고등학교' } },
    { id: 's1103', name: '문한결', tel: '6103', school: '한결고', grade: '1', key: '한결고', rec: { label: '', d: 15 } },
    { id: 's1104', name: '장가람', tel: '6104', school: '가람중학교', grade: '3', key: '가람중', rec: { label: '2학기 기말고사', d: 20 } },
    { id: 's1105', name: '하은하', tel: '6105', school: '은하고', grade: '1', key: '은하고', rec: { label: '2학기 기말고사', d: -1, e: 2 } }
  ];
  function c2Many(d) {
    var cls = null, es, ids = {}, keys = {}, i, x, s, t0 = nowMs() - DAY, ch = false;
    if (!d || d.c2 !== 1) return false;
    for (i = 0; i < (d.classes || []).length; i += 1) { if (d.classes[i] && d.classes[i].id === 'c-g1a') cls = d.classes[i]; }
    if (!d.app || typeof d.app !== 'object') d.app = {};
    if (!d.app['pt-etc'] || typeof d.app['pt-etc'] !== 'object') d.app['pt-etc'] = {};
    if (!d.app['pt-etc'].examSchool || typeof d.app['pt-etc'].examSchool !== 'object') d.app['pt-etc'].examSchool = {};
    es = d.app['pt-etc'].examSchool;
    for (i = 0; i < C2MANY.length; i += 1) { ids[C2MANY[i].id] = 1; keys[C2MANY[i].key] = 1; }
    if (MANY && d.c2many !== 1) {
      for (i = 0; i < C2MANY.length; i += 1) {
        x = C2MANY[i];
        if (cls) {
          s = stu(x.id, x.name, x.tel);
          s.school = x.school; s.grade = x.grade;
          cls.students.push(s);
        }
        es[x.key] = { label: x.rec.label, date: dayStr(x.rec.d).replace(/-/g, '.'), t: t0 };
        if (x.rec.e != null) es[x.key].end = dayStr(x.rec.e).replace(/-/g, '.');
        if (x.rec.name) es[x.key].name = x.rec.name;
      }
      d.c2many = 1;
      return true;
    }
    if (!MANY && d.c2many === 1) {
      if (cls) cls.students = cls.students.filter(function (q) { return !(q && ids[q.id]); });
      for (x in keys) { if (has(keys, x)) delete es[x]; }
      d.range = (d.range || []).filter(function (g) { return !(g && keys[g.school_key]); });
      if (isArr(d.key)) d.key = d.key.filter(function (k) { return !(k && ids[str(k.sid).split('|')[0]]); });
      delete d.c2many;
      ch = true;
    }
    return ch;
  }

  /* D1(11-19) lec__sched 와 같음: 내 반 줄(명단 거름 = rosterFrom · 나 = id|맞춘 이름) · 내 학교 열쇠 칸만(examSchool · «열쇠|» 로 시작하는 examSchoolG) ·
     칸 값 = label · date · end · del · on · t 만(빈 칸 뺌) · 묶음이 아니면 null · 고른 칸이 없으면 null · rows 는 늘 두 줄
     D2(11-19 · §8-234): 줄마다 nat(examNat · 고등학교 학생만) · sn(suneung · 고등학교 학생만 · 묶음이 아니면 false) · dd(examDday 중 내 반 칸만) ·
     지운 칸 = del · t 만 · 묶음이 아닌 칸 = 참이면 true · 아니면 null · me 줄마다 cid · NOD2 = D1 서버(이 넷 없음) */
  function schedOf(d, sid) {
    var X = L(), me = [], ks = [], mc = [], app = d.app && typeof d.app === 'object' ? d.app : {}, F = ['label', 'date', 'end', 'del', 'on', 't'], hs = false;
    function nz(v) { return v === undefined ? null : v; }
    function obj(v) { return !!v && typeof v === 'object' && !isArr(v); }
    (isArr(d.classes) ? d.classes : []).forEach(function (c) {
      (c && isArr(c.students) ? c.students : []).forEach(function (s) {
        var rid, nn, k, row, ct;
        if (!obj(s)) return;
        rid = X.jtext(s.id);
        nn = X.norm(X.jtext(s.name));
        if (rid == null || rid === '' || nn === '' || X.truthy(s.withdrawn) || X.truthy(s.pending) || rid + '|' + nn !== sid) return;
        row = { g: nz(s.grade), ig: obj(s.intake) ? nz(s.intake.grade) : null, s: nz(s.school), is: obj(s.intake) ? nz(s.intake.school) : null, cn: nz(c.name) };
        if (!NOD2) row.cid = nz(c.id);
        me.push(row);
        k = X.schoolKey(X.stuSchool(s));
        if (k && ks.indexOf(k) < 0) ks.push(k);
        if (k && k.charAt(k.length - 1) === '고') hs = true;
        ct = X.jtext(c.id);
        if (ct != null && ct !== '' && mc.indexOf(ct) < 0) mc.push(ct);
      });
    });
    function val(v) {
      var o = {}, i;
      if (!obj(v)) return null;
      for (i = 0; i < F.length; i += 1) { if (has(v, F[i]) && v[F[i]] != null) o[F[i]] = v[F[i]]; }
      return o;
    }
    function val2(v, f) {   /* D2 모의고사 · 반 D-day 칸 */
      var o = {}, i;
      if (obj(v) && X.truthy(v.del)) { o.del = true; if (has(v, 't') && v.t != null) o.t = v.t; return o; }
      if (!obj(v)) return X.truthy(v) ? true : null;
      for (i = 0; i < f.length; i += 1) { if (has(v, f[i]) && v[f[i]] != null) o[f[i]] = v[f[i]]; }
      return o;
    }
    function map2(m, keep, f) {
      var out = {}, n = 0, key;
      if (!obj(m)) return null;
      for (key in m) {
        if (!has(m, key) || !keep(key)) continue;
        out[key] = val2(m[key], f);
        n += 1;
      }
      return n ? out : null;
    }
    function sn2(v) {
      var o = {};
      if (!hs || v === undefined || v === null) return null;
      if (!obj(v)) return false;
      if (has(v, 'date') && v.date != null) o.date = v.date;
      if (has(v, 'on') && v.on != null) o.on = v.on;
      if (has(v, 'del') && v.del != null) o.del = v.del;
      return o;
    }
    function pickOf(m, g) {
      var out = {}, n = 0, key, i, ok;
      if (!obj(m)) return null;
      for (key in m) {
        if (!has(m, key)) continue;
        ok = false;
        for (i = 0; i < ks.length && !ok; i += 1) ok = g ? key.indexOf(ks[i] + '|') === 0 : key === ks[i];
        if (ok) { out[key] = val(m[key]); n += 1; }
      }
      return n ? out : null;
    }
    return {
      rows: ['main', 'pt-etc'].map(function (id) {
        var r = obj(app[id]) ? app[id] : {}, o = { id: id, es: pickOf(r.examSchool, false), eg: pickOf(r.examSchoolG, true) };
        if (NOD2) return o;
        o.nat = hs ? map2(r.examNat, function () { return true; }, ['label', 'date', 'end', 'g', 'on', 't']) : null;
        o.sn = sn2(r.suneung);
        o.dd = map2(r.examDday, function (key) { return mc.indexOf(key) >= 0; }, ['label', 'date', 'end', 'on', 't']);
        return o;
      }),
      me: me
    };
  }

  /* lec_range_me: 내 rid(또는 학생 열쇠)가 든 줄 · 꺼지지 않음 · 시험 끝 날까지(D1 · 보이기 시작한 날 전 줄도) · 볼 수 있는 강의만 · 빈 줄 뺌
     같은 이름 · 같은 날짜 줄이 둘이면 나중에 저장한 줄 하나(C2 검수 L-3) · 저장한 뒤 올린 강의도 들어감(M1 · c2New) ·
     D1: 줄마다 show_on · 답에 sched(내 학교 시험 일정) · ?nosched=1 또는 LecMock.noSched(true) = D1 을 안 넣은 서버(show_on ~ end_on 줄만 · show_on · sched 없음) */
  function lec_range_me(d, a) {
    var k = findKey(d, a.p_key), t = today(), items = [], pick = {}, order = [], out;
    if (!k) return { ok: false, err: 'key' };
    var rid = str(k.rid) !== '' ? str(k.rid) : str(k.sid).split('|')[0];
    (d.range || []).forEach(function (g) {
      var rids = g.rids || [], key, cur;
      if (g.off || !(t <= g.end_on) || (NOSCHED && !(t >= g.show_on))) return;
      if (!((rid !== '' && rids.indexOf(rid) >= 0) || rids.indexOf(k.sid) >= 0)) return;
      key = str(g.name) + '|' + g.exam_on + '|' + g.end_on;
      cur = pick[key];
      if (!cur) { pick[key] = g; order.push(key); return; }
      if (c2Ts(g.saved_at, cur.saved_at) > 0 || (c2Ts(g.saved_at, cur.saved_at) === 0 && cmpC(g.id, cur.id) < 0)) pick[key] = g;
    });
    order.forEach(function (key) {
      var g = pick[key], ls = [], done = 0;
      d.lecture.forEach(function (l) {
        if (((g.lecture_ids || []).indexOf(l.id) >= 0 || c2New(g, l)) && isOpen(l, k.cls, k.sch) && !endedK(d, l, k)) ls.push(l);
      });
      if (!ls.length) return;
      ls.sort(function (x, y) {
        return cmpC(x.lesson_on || x.posted_on, y.lesson_on || y.posted_on) || c2Ts(x.created_at, y.created_at) || cmpC(x.id, y.id);
      });
      ls.forEach(function (l) {
        var p = findProgress(d, k.sid, l.id);
        if (p && (p.done_at != null || p.done_by != null)) done += 1;
      });
      out = { id: g.id, name: g.name, exam_on: g.exam_on, end_on: g.end_on, lectures: ls.map(function (l) { return l.id; }), done: done };
      if (!NOSCHED) out.show_on = g.show_on;
      items.push(out);
    });
    items.sort(function (x, y) { return cmpC(x.exam_on, y.exam_on) || cmpC(x.id, y.id); });
    if (NOSCHED) return { ok: true, today: t, items: items };
    return { ok: true, today: t, items: items, sched: schedOf(d, k.sid) };
  }

  /* lec_range_staff: 끝난 지 90일이 안 된 줄(꺼진 줄 포함) */
  function lec_range_staff(d) {
    if (!ME) return { ok: false, err: 'forbidden' };
    var t = today(), from = c2Add(t, -90);
    var items = (d.range || []).filter(function (g) { return g.end_on >= from; }).map(function (g) { return clone(g); });
    items.sort(function (x, y) {
      return cmpC(x.exam_on, y.exam_on) || cmpC(x.school_key, y.school_key) || cmpC(x.grade, y.grade) || cmpC(x.term, y.term);
    });
    return { ok: true, today: t, items: items };
  }

  /* lec_range_save: 같은 학교 · 학년 · 시험이면 덮어씀 · 받는 학생은 명단만 · 관리자 아닌 선생님은 볼 수 있는 강의만 바꿈 */
  function lec_range_save(d, a) {
    var X = L();
    var ex = c2DateArg(a.p_exam, 'p_exam'), en = c2DateArg(a.p_end, 'p_end');
    var rids = c2ArrArg(a.p_rids, 'text', 'p_rids'), lecs = c2ArrArg(a.p_lectures, 'uuid', 'p_lectures');
    if (!ME) return { ok: false, err: 'forbidden' };
    var school = X.btrim(str(a.p_school)), grade = X.btrim(str(a.p_grade)), term = X.btrim(str(a.p_term));
    if (X.clen(school) < 1 || X.clen(school) > 40 || !/^[1-6]$/.test(grade) || X.clen(term) < 1 || X.clen(term) > 40 ||
        ex == null || ex < '2000-01-01' || ex > '2100-12-31' || (rids ? rids.length : 0) > 2000 || (lecs ? lecs.length : 0) > 200) {
      return { ok: false, err: 'input' };
    }
    var end = en == null || en < ex ? ex : en;
    if (end > c2Add(ex, 31)) return { ok: false, err: 'input' };
    var ok = c2Ids(d);
    var rr = c2Uniq((rids || []).filter(function (x) { return x != null && has(ok, '#' + x); }));
    var mine = myClassIds(d, ME.name), row = null, i;
    for (i = 0; i < (d.range || []).length; i += 1) {
      if (d.range[i].school_key === school && d.range[i].grade === grade && d.range[i].term === term) row = d.range[i];
    }
    var old = row ? (row.lecture_ids || []) : [];
    var ver = c2Ver(a.p_ver), tt = c2T(a.p_t);
    /* 옛 판(p_ver) · 옛 일정(p_t) 화면 = 날짜 · 이름 · 켜고 끄기는 줄에 있던 대로 */
    var fresh = !row || (tt >= (+row.src_t || 0) && ver >= (+row.rule_ver || 1));
    var vis = function (l) {
      return ME.admin || l.created_by === ME.name || (l.class_ids || []).indexOf('*') >= 0 || c2Meets(l.class_ids, mine);
    };
    var lv = [], rc = row ? c2RCls(d, row.rids) : [], seen = c2Seen(a.p_seen);
    /* 이 선생님이 못 보는 강의는 줄에 있던 대로 · 줄 저장 뒤 올라와 받는 학생에게 저절로 들어가던 강의(M1 · L-1)는
       못 보는 강의면 그대로 · 볼 수 있는 강의면 화면이 본 적 없는 강의(만든 시각이 p_seen 뒤)만 그대로(L-2) */
    d.lecture.forEach(function (l) {
      var m1 = !!row && !l.hidden && (!ended(l) || today() <= row.end_on) && c2New(row, l) && c2Meets(l.class_ids, rc);
      if (((lecs || []).indexOf(l.id) >= 0 && vis(l)) || (old.indexOf(l.id) >= 0 && !vis(l)) ||
          (m1 && (!vis(l) || Math.floor(tms(l.created_at)) > seen))) lv.push(l.id);
    });
    var o = c2Row({
      id: row ? row.id : X.uuid(), school_key: school, grade: grade, term: term,
      name: fresh ? X.left(X.btrim(str(a.p_name)), 40) : row.name,
      school_nm: fresh ? X.left(X.btrim(str(a.p_school_nm)), 40) : str(row.school_nm),
      exam_on: fresh ? ex : row.exam_on, end_on: fresh ? end : row.end_on,
      show_on: fresh ? c2Add(ex, -20) : row.show_on, rids: rr, lecture_ids: c2Uniq(lv), off: fresh ? false : !!row.off,
      saved_by: ME.name, saved_at: pgts(nowMs()), synced_at: row ? row.synced_at : null,
      rule_ver: fresh ? ver : (+row.rule_ver || 1), src_t: fresh ? tt : (+row.src_t || 0)
    });
    if (!d.range) d.range = [];
    if (row) d.range[d.range.indexOf(row)] = o;
    else d.range.push(o);
    return { ok: true, id: o.id, item: clone(o), stale: !fresh };
  }

  /* lec_range_sync: 있는 줄만 · 끄기 · 날짜 · 이름 · 받는 학생(명단만) · 강의 · 저장한 사람은 그대로
     t(일정 고친 시각) · p_ver(규칙 판)가 줄의 src_t · rule_ver 보다 낮으면 그 줄은 건너뜀 */
  var C2UUID = /^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$/;
  function lec_range_sync(d, a) {
    if (!ME) return { ok: false, err: 'forbidden' };
    var rows = a.p_rows, X = L(), n = 0, ok, now = pgts(nowMs()), ver = c2Ver(a.p_ver);
    if (!isArr(rows) || rows.length > 500) return { ok: false, err: 'input' };
    ok = c2Ids(d);
    rows.forEach(function (e) {
      var id, row = null, i, ex, en, tx, tt;
      if (!e || typeof e !== 'object' || isArr(e)) return;
      id = X.jtext(e.id);
      if (!C2UUID.test(str(id))) return;
      id = id.toLowerCase();
      for (i = 0; i < (d.range || []).length; i += 1) { if (d.range[i].id === id) row = d.range[i]; }
      tx = X.jtext(e.t);
      tt = /^[0-9]{1,15}$/.test(str(tx)) ? c2T(+tx) : 0;
      var can = function () { return row && (+row.rule_ver || 1) <= ver && (+row.src_t || 0) <= tt; };
      var bump = function () {
        row.src_t = Math.max(+row.src_t || 0, tt); row.rule_ver = Math.max(+row.rule_ver || 1, ver);
      };
      if (X.truthy(e.off)) {
        if (can() && !row.off) { row.off = true; row.synced_at = now; bump(); n += 1; }
        return;
      }
      ex = c2Date(X.jtext(e.exam));
      if (!ex) return;
      en = c2Date(X.jtext(e.end));
      en = en && en > ex ? en : ex;
      if (en > c2Add(ex, 31) || !can()) return;
      row.exam_on = ex; row.end_on = en; row.show_on = c2Add(ex, -20);
      if (typeof e.name === 'string' && X.btrim(e.name) !== '') row.name = X.left(X.btrim(e.name), 40);
      if (isArr(e.rids)) {
        row.rids = c2Uniq(e.rids.map(function (x) { return X.jtext(x); }).filter(function (x) { return x != null && has(ok, '#' + x); }));
      }
      row.off = false; row.synced_at = now; bump(); n += 1;
    });
    return { ok: true, n: n };
  }

  IMPL.lec_range_me = lec_range_me;
  SIG.lec_range_me = { p_key: 'text' };
  SIG.lec_range_staff = {};
  SIG.lec_range_save = {
    p_school: 'text', p_grade: 'text', p_term: 'text', p_name: 'text', p_exam: 'date', p_end: 'date',
    p_rids: 'textarr', p_lectures: 'uuidarr', p_school_nm: 'text?', p_ver: 'int?', p_t: 'big?', p_seen: 'big?'
  };
  SIG.lec_range_sync = { p_rows: 'json', p_ver: 'int?' };
  STAFF.lec_range_staff = lec_range_staff;
  STAFF.lec_range_save = lec_range_save;
  STAFF.lec_range_sync = lec_range_sync;

  /* 선생님 화면(연습용): 저장된 범위 · 저장 · 조용히 맞추기 · 히즈북스 학교 시험 일정 줄
     exams() = 진짜 화면의 app_state 읽기(id in (pt-etc, main) · id · data->examSchool · data->examSchoolG 만)와 같은 꼴 */
  staff.ranges = function () { return staffRpc('lec_range_staff', {}); };
  staff.saveRange = function (args) { return staffRpc('lec_range_save', args); };
  staff.syncRange = function (rows, ver) {
    var a = { p_rows: rows };
    if (ver !== undefined) a.p_ver = ver;
    return staffRpc('lec_range_sync', a);
  };
  staff.exams = function () {
    return withDb(function (d) {
      var out = [], ids = ['pt-etc', 'main'], i, r;
      if (!ME) return out;
      for (i = 0; i < ids.length; i += 1) {
        r = d.app && d.app[ids[i]];
        if (!r || typeof r !== 'object') continue;
        out.push({
          id: ids[i],
          es: r.examSchool === undefined ? null : r.examSchool,
          eg: r.examSchoolG === undefined ? null : r.examSchoolG,
          /* D2(11-19): 관리 화면 범위 서랍 안내 글(모의고사 · 수능 · 반 D-day) */
          nat: r.examNat === undefined ? null : r.examNat,
          sn: r.suneung === undefined ? null : r.suneung,
          dd: r.examDday === undefined ? null : r.examDday
        });
      }
      return out;
    });
  };
  w.LecMock.c2ids = C2ID;
  /* 시험용: C2 함수만 없는 서버 켜기·끄기 */
  w.LecMock.noRange = function (on) { if (on !== undefined) NORANGE = !!on; return NORANGE; };
  w.LecMock.noSched = function (on) { if (on !== undefined) NOSCHED = !!on; return NOSCHED; };
  w.LecMock.noD2 = function (on) { if (on !== undefined) NOD2 = !!on; return NOD2; };

  /* ======================================================= N1 (11-17) 새 영상 알림(CLAUDE.md §8-205)
     class-setup.sql N1 절(lec_push_cfg · lec_push_sub · lec_push_queue · 트리거 lec__push_mark · lec_push_on · lec_push_save ·
     lec_push_off · lec_push_state)과 같은 규칙을 줄여서. 보내기(lec-push 함수)는 흉내만(LecMock.push.tick).
     주소로 고르기(연습용 · 이 파일에서만 · 페이지를 열 때마다 주소대로):
       ?push=on|test|off|none   알림 설정(없으면 off = 운영 처음과 같음) · none = N1 SQL 을 안 넣은 서버(함수 404 · ?oldsql=1 도)
       ?pushn=0                 알림을 켠 학생 수를 그 수로(0 = 서랍 «아직 없어요» 줄)
       ?pushclock=02:30         알림 때를 셀 서울 시각(새벽 1시~8:00 = 아침 8:00 · 날짜는 오늘 그대로)
       ?pushsent=1              사흘 안에 올라온 보이는 강의를 오늘 아침에 보낸 것으로(고치기 서랍 «보냄» 줄)
       ?pushtest=김하늘,이바다   시험 학생 이름(시험 중 · 없으면 김하늘 · 이바다)
       ?pwa=1                   홈 화면 앱 흉내(display-mode standalone · Notification · 구독 · 알림 일꾼 모두 가짜)
                                &perm=grant|deny = 처음 허락 상태(없으면 아직 안 물음) · &ask=grant|deny|close = 허락 창에서 누를 답(없으면 grant)
                                &ask=hang = 대답 없는 허락 창(LecMock.pwa.answer(p) 로 대답) · &pwaep=bad = 허용 목록 밖 푸시 주소(저장 'bad')
     알림을 켠 학생(흉내): 이바다 · 최새봄(고1 A반) · 한겨울(고2 B반) · 학생 화면에서 켜면 그 열쇠도 더해짐
     시험용: LecMock.push = {mode(m), tick(), queue(), subs(), clock('HH:MM'|null), none(on)} ·
             LecMock.pwa = {on, perm(), setPerm(p), sub(), asked(), subN(), answer(p), reg(), post(ids), drop()} */
  var PQS = '';
  try { PQS = String(w.location.search || ''); } catch (e) { PQS = ''; }
  function pq(k) {
    var m = new RegExp('[?&]' + k + '=([^&]*)').exec(PQS);
    if (!m) return null;
    try { return decodeURIComponent(m[1]); } catch (e) { return m[1]; }
  }
  var PMODE0 = pq('push');
  var PNONE = PMODE0 === 'none';
  var PN = /^\d+$/.test(pq('pushn') || '') ? +pq('pushn') : null;
  var PCLOCK = /^\d{1,2}:\d{2}$/.test(pq('pushclock') || '') ? pq('pushclock') : null;
  var PSENT = pq('pushsent') === '1';
  var PNOSIB = pq('nosib') === '1';   /* 합친 판 검수 지적 2(12-14): SIB1 앞 서버 흉내 = lec_push_on · lec_push_save 가 cm 을 안 줌 · 저장은 한 폰 한 줄(같은 주소 = 열쇠만 바뀜) */
  var PTEST = pq('pushtest') ? pq('pushtest').split(',').map(trimWs).filter(function (x) { return x !== ''; }) : ['김하늘', '이바다'];
  var PKEY = 'B' + new Array(22).join('Mock') + 'Mo';   /* 공개 열쇠 흉내(87자 · 첫 바이트 04) */
  var PEP = /^https:\/\/(fcm\.googleapis\.com|android\.googleapis\.com|[a-z0-9-]+(\.[a-z0-9-]+)*\.push\.apple\.com|updates\.push\.services\.mozilla\.com|[a-z0-9-]+(\.[a-z0-9-]+)*\.notify\.windows\.com)\/\S+$/;
  var pPage = false;

  function pGone() { if (PNONE || OLD) throw httpErr(404, 'PGRST202', 'Could not find the function'); }
  function pCls(ids) {
    var o = [], i, c;
    ids = isArr(ids) ? ids : [];
    for (i = 0; i < ids.length; i += 1) { c = ids[i]; if (c != null && c !== '*' && o.indexOf(c) < 0) o.push(c); }
    return o;
  }
  function pMinus(a, b) { return a.filter(function (x) { return b.indexOf(x) < 0; }); }
  function pUnion(a, b) { var o = a.slice(); b.forEach(function (x) { if (o.indexOf(x) < 0) o.push(x); }); return o; }
  function pNow() {
    if (!PCLOCK) return nowMs();
    var p = PCLOCK.split(':');
    return atMs(0, +p[0], +p[1]);
  }
  function pKst(ms) {
    var t = new Date(ms + SEOUL);
    return { day: t.getUTCFullYear() + '-' + pad(t.getUTCMonth() + 1, 2) + '-' + pad(t.getUTCDate(), 2), min: t.getUTCHours() * 60 + t.getUTCMinutes() };
  }
  function pAt(day, min) { var p = day.split('-'); return Date.UTC(+p[0], +p[1] - 1, +p[2], 0, min) - SEOUL; }
  function pHm(min) { return Math.floor(min / 60) + '시' + (min % 60 ? ' ' + (min % 60) + '분' : ''); }
  function pClock(min) { return Math.floor(min / 60) + ':' + pad(min % 60, 2); }
  /* lec_push_due: 공개일이 앞날 = 그날 아침 · 서울 1시~8시 = 그날 아침 8시 · 그 밖 = 지금 */
  function pDue(cf, posted) {
    var now = pNow(), k = pKst(now);
    if (posted && posted > k.day) return pAt(posted, cf.at);
    if (k.min >= cf.from && k.min < cf.at) return pAt(k.day, cf.at);
    return now;
  }
  function pSetMode(P, m) {
    if (m !== 'on' && m !== 'test' && m !== 'off') return;
    if (P.cfg.mode === m) return;
    P.cfg.mode = m;
    if (m === 'off') {
      Object.keys(P.q).forEach(function (id) { var q = P.q[id]; if (q.status === 'wait') { q.status = 'off'; q.due = null; } });
    }
  }
  function pEnsure(d) {
    var P = d.push && typeof d.push === 'object' ? d.push : null, rs, i;
    if (!P) {
      P = d.push = { cfg: { mode: 'off', test: PTEST.slice(), from: 60, at: 480 }, sub: [], q: {} };
      rs = roster(d);
      for (i = 0; i < rs.length; i += 1) {
        if (['이바다', '최새봄', '한겨울'].indexOf(rs[i].sname) >= 0) P.sub.push({ kh: null, sid: rs[i].skey, ep: 'https://fcm.googleapis.com/fcm/send/seed-' + i });
      }
    }
    if (!pPage) {   /* 페이지마다 한 번 = 주소대로 */
      pPage = true;
      pSetMode(P, PMODE0 === 'on' || PMODE0 === 'test' ? PMODE0 : 'off');
      P.cfg.test = PTEST.slice();
      if (PSENT) {
        d.lecture.forEach(function (l) {
          var eff = pCls(l.class_ids);
          if (l.hidden || !eff.length || P.q[l.id] || l.posted_on > today() || l.posted_on < dayStr(-3)) return;
          P.q[l.id] = { status: 'sent', due: null, cls: [], done: eff, sent: Math.min(nowMs(), atMs(0, 8, 0)) };
        });
      }
    }
    return P;
  }
  /* 트리거 lec__push_mark 와 같은 차례(old = 고치기 전 줄 · 없으면 새로 올림) */
  function pMark(d, old, nw) {
    var P = pEnsure(d), cf = P.cfg, eff = pCls(nw.class_ids), end = ended(nw), q = P.q[nw.id] || null, done, tg, fresh;
    if (!old) {
      if (!eff.length || q) return;
      P.q[nw.id] = {
        status: nw.hidden ? 'hold' : (cf.mode === 'off' ? 'off' : (end ? 'late' : 'wait')),
        due: !nw.hidden && cf.mode !== 'off' && !end ? pDue(cf, nw.posted_on) : null,
        cls: eff, done: [], sent: null
      };
      return;
    }
    done = q ? q.done : [];
    /* K1 볼 학교를 넓힘(빈 = 반 전체): 이미 보낸 반도 다시 줄에(서버는 받은 폰 · 연 학생을 빼서 새로 든 학생에게만) · 좁히면 그대로 */
    var osk = isArr(old.school_keys) ? old.school_keys : [], nsk = isArr(nw.school_keys) ? nw.school_keys : [];
    var wide = osk.length > 0 && (!nsk.length || nsk.some(function (x) { return osk.indexOf(x) < 0; })), skip = wide ? [] : done;
    if (q && q.status === 'wait') {
      tg = pMinus(eff, skip);
      q.status = nw.hidden ? 'hold' : (!tg.length ? (done.length ? 'sent' : 'gone') : (end ? 'late' : 'wait'));
      q.due = nw.hidden || !tg.length || end ? null : pDue(cf, nw.posted_on);
      q.cls = tg;
      return;
    }
    if (nw.hidden) {
      if (q && q.status === 'hold') q.cls = pMinus(eff, skip);
      return;
    }
    tg = (q && q.status === 'hold') || old.hidden || wide ? pMinus(eff, skip) : pMinus(pMinus(eff, pCls(old.class_ids)), done);
    fresh = nw.posted_on >= dayStr(-3) && !end;
    if (!tg.length || cf.mode === 'off' || !fresh) {
      if (q && q.status === 'hold') {
        q.status = !tg.length ? (done.length ? 'sent' : 'gone') : (cf.mode === 'off' ? 'off' : (done.length ? 'sent' : 'late'));
        q.cls = cf.mode === 'off' && tg.length ? tg : [];
      }
      return;
    }
    if (!q) q = P.q[nw.id] = { done: [], sent: null };
    q.status = 'wait';
    q.due = pDue(cf, nw.posted_on);
    q.cls = tg;
  }
  function pOnFor(P, k) { return P.cfg.mode === 'on' || (P.cfg.mode === 'test' && P.cfg.test.indexOf(trimWs(k.sname)) >= 0); }
  /* 알림을 켠 학생 수(lec__push_n): 그 반 학생 가운데 폰을 저장한 학생 · 시험 중이면 시험 학생만 */
  function pCount(d, P, tg, sk) {
    if (PN != null) return PN;
    var rs = roster(d), sids = {}, n = 0, i, j, s, k, sm = schMapOf(d);
    for (i = 0; i < P.sub.length; i += 1) {
      s = P.sub[i];
      if (s.sid) sids[s.sid] = 1;
      else if (s.kh) { for (j = 0; j < d.key.length; j += 1) { k = d.key[j]; if (k.kh === s.kh) sids[k.sid] = 1; } }
    }
    for (i = 0; i < rs.length; i += 1) {
      if (!sids[rs[i].skey]) continue;
      if (!(rs[i].cls || []).some(function (c) { return tg.indexOf(c) >= 0; })) continue;
      if (P.cfg.mode === 'test' && P.cfg.test.indexOf(trimWs(rs[i].sname)) < 0) continue;
      if (!schOk({ school_keys: sk }, sm[rs[i].skey])) continue;   /* K1 lec__push_n_s */
      sids[rs[i].skey] = 0;
      n += 1;
    }
    return n;
  }
  function lec_push_on(d, a) {
    pGone();
    var k = findKey(d, a.p_key), P, ep = null, show = false, i, l;
    if (!k) return { ok: false, err: 'key' };
    P = pEnsure(d);
    if (!pOnFor(P, k)) return { ok: true, on: false, show: false };
    for (i = P.sub.length - 1; i >= 0; i -= 1) { if (P.sub[i].kh === k.kh) { ep = P.sub[i].ep.split('#')[0]; break; } }   /* SIB1: 저장 주소의 '#k…' 꼬리표는 떼고 줌 */
    for (i = 0; i < d.lecture.length; i += 1) {
      l = d.lecture[i];
      if (isOpen(l, k.cls, k.sch) && pCls(l.class_ids).some(function (c) { return (k.cls || []).indexOf(c) >= 0; })) { show = true; break; }
    }
    if (OLD || NOJN) return { ok: true, on: true, show: show, key: PKEY, ep: ep, at: pHm(P.cfg.at) };
    if (PNOSIB) return { ok: true, on: true, show: show || jnNews(), key: PKEY, ep: ep, at: pHm(P.cfg.at), news: jnNews() };
    /* JN1: news(알림 넓히기 끄개 · 기본 거짓) 가 참이면 영상 없는 반 학생에게도 show */
    return { ok: true, on: true, show: show || jnNews(), key: PKEY, ep: ep, at: pHm(P.cfg.at), news: jnNews(), cm: pCm(k.kh) };
  }
  /* SIB1(12-13 · class-setup.sql lec__push_cm): 자녀 표식 = '00000000-0009-' + kh 앞 20자를 UUID 꼴로 */
  function pCm(h) { h = String(h || ''); return '00000000-0009-' + h.slice(0, 4) + '-' + h.slice(4, 8) + '-' + h.slice(8, 20); }
  function lec_push_save(d, a) {
    pGone();
    var k = findKey(d, a.p_key), P;
    if (!k) return { ok: false, err: 'key' };
    P = pEnsure(d);
    if (!pOnFor(P, k)) return { ok: false, err: 'off' };
    if (str(a.p_ep).length > 1000 || !PEP.test(str(a.p_ep)) || str(a.p_ep).indexOf('#') >= 0 || !/^[A-Za-z0-9_-]{87}$/.test(str(a.p_p256dh)) || !/^[A-Za-z0-9_-]{22}$/.test(str(a.p_auth))) {
      return { ok: false, err: 'bad' };
    }
    if (PNOSIB) {   /* SIB1 앞 서버: 같은 주소 줄을 이 열쇠로 바꿈(한 폰 한 줄) · cm 없음 */
      P.sub = P.sub.filter(function (s) { return s.ep !== a.p_ep && s.kh !== k.kh; });
      P.sub.push({ kh: k.kh, sid: null, ep: a.p_ep });
      return { ok: true };
    }
    /* SIB1(12-13): 저장 주소 = 폰 주소 + '#k' + kh 앞 16자(자녀마다 한 줄 · 같은 폰의 다른 자녀 줄은 그대로) · 이 자녀의 다른 줄은 지움 · 같은 폰 주소는 최근 6줄까지 */
    var ep = a.p_ep + '#k' + k.kh.slice(0, 16), base = a.p_ep, same;
    P.sub = P.sub.filter(function (s) { return s.ep !== ep && s.kh !== k.kh; });
    P.sub.push({ kh: k.kh, sid: null, ep: ep });
    same = P.sub.filter(function (s) { return s.ep.split('#')[0] === base; });
    if (same.length > 6) { same = same.slice(0, same.length - 6); P.sub = P.sub.filter(function (s) { return same.indexOf(s) < 0; }); }
    return { ok: true, cm: pCm(k.kh) };
  }
  function lec_push_off(d, a) {
    pGone();
    var h = kh(a.p_key), P = pEnsure(d), before = P.sub.length;
    P.sub = P.sub.filter(function (s) { return s.kh !== h; });
    return { ok: true, n: before - P.sub.length };
  }
  function lec_push_state(d, a) {
    pGone();
    if (!ME) return { ok: false, err: 'forbidden' };
    var P = pEnsure(d), cf = P.cfg, l, eff, q, left, tg, now, dk, sk, X = L();
    if (cf.mode === 'off' || (cf.mode === 'test' && !ME.admin)) return { ok: true, mode: cf.mode, show: false };
    l = findLecture(d, a.p_lecture);
    if (!l) return { ok: false, err: 'none' };
    eff = pCls(l.class_ids);
    if (!eff.length) return { ok: true, mode: cf.mode, show: false };
    q = P.q[l.id] || null;
    left = pMinus(eff, q ? q.done : []);
    tg = q && q.status === 'wait' ? q.cls : left;
    now = pNow();
    dk = q && q.due != null ? pKst(q.due) : null;
    sk = q && q.sent != null ? pKst(q.sent) : null;
    return {
      ok: true, mode: cf.mode, show: true,
      status: q ? q.status : null,
      hidden: !!l.hidden,
      when: !q || q.status !== 'wait' ? null : (q.due <= now + 90000 ? 'now' : (dk.day === pKst(now).day ? 'today' : 'day')),
      due: dk ? pgts(q.due) : null,
      due_day: dk ? X.fmtDay(dk.day) : null,
      due_hm: dk ? pClock(dk.min) : null,
      sent: sk ? pgts(q.sent) : null,
      sent_day: sk ? X.fmtDay(sk.day) : null,
      sent_hm: sk ? pClock(sk.min) : null,
      cls: tg,
      n: pCount(d, P, tg, l.school_keys),
      again: left.length > 0 && l.posted_on >= dayStr(-3) && !ended(l)
    };
  }
  IMPL.lec_push_on = lec_push_on;
  IMPL.lec_push_save = lec_push_save;
  IMPL.lec_push_off = lec_push_off;
  SIG.lec_push_on = { p_key: 'text' };
  SIG.lec_push_save = { p_key: 'text', p_ep: 'text', p_p256dh: 'text', p_auth: 'text' };
  SIG.lec_push_off = { p_key: 'text' };
  SIG.lec_push_state = { p_lecture: 'uuid' };
  STAFF.lec_push_state = lec_push_state;
  /* K1(11-18) lec_push_count: 새 강의 서랍 저장 옆 «알림 N명»(고른 반 · 볼 학교) · 꺼짐 · 시험 중 관리자 아님 = show false */
  function lec_push_count(d, a) {
    pGone();
    if (!ME) return { ok: false, err: 'forbidden' };
    var P = pEnsure(d), cf = P.cfg;
    if (cf.mode === 'off' || (cf.mode === 'test' && !ME.admin)) return { ok: true, mode: cf.mode, show: false };
    return { ok: true, mode: cf.mode, show: true, n: pCount(d, P, pCls(a.p_cls || []), a.p_sk || []) };
  }
  SIG.lec_push_count = { p_cls: 'textarr', p_sk: 'textarr' };
  STAFF.lec_push_count = lec_push_count;

  /* 강의 저장 · 지우기 뒤 트리거 흉내(트리거가 틀려도 저장은 그대로 · SQL 과 같음) */
  var pSave0 = staff.saveLecture, pDel0 = staff.deleteLecture;
  staff.saveLecture = function (o) {
    var before = null;
    try { if (o && o.id) before = clone(findLecture(load(), o.id)); } catch (e) { before = null; }
    return pSave0(o).then(function (row) {
      try {
        if (!PNONE && !OLD && row && row.id) {
          var d = load(), l = findLecture(d, row.id);
          if (l) { pMark(d, before, l); save(d); }
        }
      } catch (e2) { /* 없음 */ }
      return row;
    });
  };
  staff.deleteLecture = function (id) {
    return pDel0(id).then(function (had) {
      try {
        var d = load(), P = pEnsure(d);
        if (P.q[id]) { delete P.q[id]; save(d); }
      } catch (e) { /* 없음 */ }
      return had;
    });
  };
  staff.pushState = function (id) { return staffRpc('lec_push_state', { p_lecture: id }); };

  w.LecMock.push = {
    mode: function (m) { var d = load(), P = pEnsure(d); if (m !== undefined) { pSetMode(P, m); save(d); } return P.cfg.mode; },
    /* 보내기 흉내: 때가 된 대기 줄 = 보냄(보낸 반을 done 에) · 보낸 수 */
    tick: function () {
      var d = load(), P = pEnsure(d), now = pNow(), n = 0;
      Object.keys(P.q).forEach(function (id) {
        var q = P.q[id];
        if (q.status !== 'wait' || q.due > now) return;
        q.status = 'sent'; q.sent = now; q.done = pUnion(q.done || [], q.cls || []); q.cls = []; q.due = null; n += 1;
      });
      save(d);
      return n;
    },
    queue: function () { return clone(pEnsure(load()).q); },
    subs: function () { return clone(pEnsure(load()).sub); },
    clock: function (c) { if (c !== undefined) PCLOCK = c; return PCLOCK; },
    none: function (on) { if (on !== undefined) PNONE = !!on; return PNONE; }
  };
  w.LecMock.push.nosib = function (on) { if (on !== undefined) PNOSIB = !!on; return PNOSIB; };   /* 합친 판 검수 지적 2: SIB1 앞 서버 흉내 끄개 */

  /* ?pwa=1 홈 화면 앱 흉내(화면 코드는 진짜 API 처럼 씀 · 실제 알림 · 구독 · 일꾼 등록은 하지 않음)
     허락 상태 · 구독 주소 · 등록은 이 탭의 sessionStorage 에 남김(다시 열어도 실제 폰처럼 그대로 · &perm= 은 처음 한 번만) */
  var PWA = pq('pwa') === '1';
  var PWS_KEY = 'lecmock-pwa';
  var PWS = {
    perm: pq('perm') === 'grant' ? 'granted' : (pq('perm') === 'deny' ? 'denied' : 'default'),
    ask: pq('ask') === 'deny' || pq('ask') === 'close' || pq('ask') === 'hang' ? pq('ask') : 'grant',
    bad: pq('pwaep') === 'bad', /* 허용 목록 밖 푸시 주소(저장하면 'bad') */
    asked: 0, sub: null, reg: null, regs: 0, url: '', scope: '', lis: [], n: 0, readyRes: null, subN: 0, hang: []
  };
  var pwsKeep = function () {};
  if (PWA) {
    (function () {
      var st0 = null;
      try { st0 = JSON.parse(w.sessionStorage.getItem(PWS_KEY) || 'null'); } catch (e0) { st0 = null; }
      pwsKeep = function () {
        try {
          w.sessionStorage.setItem(PWS_KEY, JSON.stringify({ perm: PWS.perm, ep: PWS.sub ? PWS.sub.endpoint : null, regd: !!PWS.reg, n: PWS.n }));
        } catch (e1) { /* 없음 */ }
      };
      var mm0 = w.matchMedia;
      w.matchMedia = function (q) {
        if (/display-mode\s*:\s*standalone/.test(String(q))) {
          return { matches: true, media: String(q), onchange: null, addListener: function () {}, removeListener: function () {},
            addEventListener: function () {}, removeEventListener: function () {}, dispatchEvent: function () { return false; } };
        }
        return mm0.call(w, q);
      };
      function FakeNotification(t, o) { this.title = t; this.options = o; }
      try { Object.defineProperty(FakeNotification, 'permission', { get: function () { return PWS.perm; } }); } catch (e) { FakeNotification.permission = PWS.perm; }
      FakeNotification.requestPermission = function (cb) {
        PWS.asked += 1;
        if (PWS.ask === 'hang' && PWS.perm === 'default') { /* 조용한 권한 창 흉내: LecMock.pwa.answer(p) 를 부를 때까지 대답 없음 */
          return new Promise(function (res) { PWS.hang.push(function (r) { if (typeof cb === 'function') cb(r); res(r); }); });
        }
        if (PWS.perm === 'default') PWS.perm = PWS.ask === 'deny' ? 'denied' : (PWS.ask === 'close' ? 'default' : 'granted');
        var r = PWS.perm;
        pwsKeep();
        if (typeof cb === 'function') setTimeout(function () { cb(r); }, 0);
        return new Promise(function (res) { setTimeout(function () { res(r); }, 20); });
      };
      w.Notification = FakeNotification;
      if (!w.PushManager) w.PushManager = function () {};
      function bytes(n, first) {
        var a = new Uint8Array(n), i;
        for (i = 0; i < n; i += 1) a[i] = (i * 37 + 11 + PWS.n) & 255;
        if (first != null) a[0] = first;
        return a.buffer;
      }
      function mkSub(key, ep) {
        if (!ep) PWS.n += 1;
        var s = {
          endpoint: ep || (PWS.bad ? 'https://push.example.com/send/mock-' : 'https://fcm.googleapis.com/fcm/send/mock-') + PWS.n + '-' + Math.floor(Math.random() * 1e9).toString(36),
          expirationTime: null,
          options: { userVisibleOnly: true, applicationServerKey: key && key.buffer ? key.buffer.slice(0) : key },
          getKey: function (nm) { return nm === 'p256dh' ? bytes(65, 4) : (nm === 'auth' ? bytes(16) : null); },
          unsubscribe: function () { if (PWS.sub === s) PWS.sub = null; pwsKeep(); return Promise.resolve(true); }
        };
        return s;
      }
      var pm = {
        getSubscription: function () { return Promise.resolve(PWS.sub); },
        subscribe: function (o) {
          PWS.subN += 1;
          if (PWS.perm !== 'granted') return Promise.reject(new Error('NotAllowedError'));
          if (!PWS.sub) PWS.sub = mkSub(o && o.applicationServerKey);
          pwsKeep();
          return Promise.resolve(PWS.sub);
        }
      };
      var reg = { scope: '', active: { state: 'activated' }, pushManager: pm, unregister: function () { PWS.reg = null; pwsKeep(); return Promise.resolve(true); } };
      var swc = {
        controller: null,
        ready: new Promise(function (res) { PWS.readyRes = res; }),
        register: function (u, o) {
          PWS.regs += 1; PWS.url = String(u); PWS.scope = String((o && o.scope) || ''); reg.scope = PWS.scope; PWS.reg = reg;
          if (PWS.readyRes) PWS.readyRes(reg);
          pwsKeep();
          return Promise.resolve(reg);
        },
        getRegistration: function () { return Promise.resolve(PWS.reg || undefined); },
        getRegistrations: function () { return Promise.resolve(PWS.reg ? [PWS.reg] : []); },
        addEventListener: function (t, f) { if (t === 'message' && typeof f === 'function') PWS.lis.push(f); },
        removeEventListener: function () {}
      };
      try { Object.defineProperty(w.navigator, 'serviceWorker', { configurable: true, get: function () { return swc; } }); } catch (e2) { /* 없음 */ }
      /* 다시 열기: 앞서 남긴 허락 · 등록 · 구독 그대로 */
      if (st0 && typeof st0 === 'object') {
        if (st0.perm === 'granted' || st0.perm === 'denied' || st0.perm === 'default') PWS.perm = st0.perm;
        PWS.n = +st0.n || 0;
        if (st0.regd) {
          PWS.url = 'class-sw.js'; PWS.scope = './class.html'; reg.scope = PWS.scope; PWS.reg = reg;
          if (PWS.readyRes) PWS.readyRes(reg);
        }
        if (st0.ep && PWS.reg) {
          var kb = w.atob(PKEY.replace(/-/g, '+').replace(/_/g, '/') + '='), ka = new Uint8Array(kb.length), ki;
          for (ki = 0; ki < kb.length; ki += 1) ka[ki] = kb.charCodeAt(ki);
          PWS.sub = mkSub(ka, st0.ep);
        }
      }
    })();
  }
  w.LecMock.pwa = {
    on: PWA,
    perm: function () { return PWS.perm; },
    setPerm: function (p) { PWS.perm = p; pwsKeep(); return PWS.perm; },
    sub: function () { return PWS.sub ? { endpoint: PWS.sub.endpoint } : null; },
    asked: function () { return PWS.asked; },
    subN: function () { return PWS.subN; },
    /* &ask=hang 일 때 기다리는 허락 창에 대답(granted|denied|default) · 돌려줌 = 대답한 창 수 */
    answer: function (p) {
      var a = PWS.hang, i;
      PWS.hang = [];
      if (p === 'granted' || p === 'denied') PWS.perm = p;
      pwsKeep();
      for (i = 0; i < a.length; i += 1) a[i](PWS.perm);
      return a.length;
    },
    reg: function () { return PWS.reg ? { url: PWS.url, scope: PWS.scope, n: PWS.regs } : null; },
    /* 앱이 열려 있을 때 알림을 누름(일꾼이 보내는 것과 같은 말) */
    post: function (ids) {
      var e = { data: { type: 'lec-open', ids: ids } }, i;
      for (i = 0; i < PWS.lis.length; i += 1) { try { PWS.lis[i](e); } catch (x) { /* 없음 */ } }
      return PWS.lis.length;
    },
    /* 시험용: 이 폰 구독이 사라짐(푸시 서버가 지움 · 앱 데이터 지움) */
    drop: function () { PWS.sub = null; pwsKeep(); }
  };

  /* ======================================================= S1 (11-17) 단어 · 구문 · 문법
     class-setup.sql S1 절(lec_set · lec_set_prog · lec_set_try · lec_set_rec)과 같은 규칙 · 둘이 다르면 SQL 이 기준.
     S1-b(11-17 원장님 «동의서 필요없어»): 세트 동의 · 녹음 동의 · 학교급 없음 → 히즈클래스 기록 동의만 보고 세트가 바로 열리고 녹음도 바로 ·
       옛 화면이 읽던 lec_set_home 의 agree · rec.ok 와 lec_set_items 의 rec.ok 는 늘 true(서버와 같음) · lec_rec_ok · lec_consent.sv 흉내 없음
     판정(맞춤 글 · 채점 · 카드 · 열쇠 · 문항 짜기)은 class-api.js 순수 함수(L().setNorm …)를 그대로 씀.
     ?noset=1 또는 LecMock.noSet(true) = S1 함수가 없는 서버(?oldsql=1 도 같음 · 위 checkArgs 의 한 줄이 404 PGRST202 로)
     녹음 저장 곳(Storage 버킷 lec-rec) 흉내: LecMock.recPut(path, size, mime) · staff.recUrl(path) · staff.recDel(paths) ·
       LecMock.recFail(true) = 버킷이 없는 서버 · 파일은 d.recobj · 소리는 LecMock.tone(path)(8 kHz · 16비트 · 1.2초 WAV)
     구문 녹음(§8-252): 녹음할 문장 = 올린 문장 전부 · 스피킹 문장 수(set.rec_n)를 정했으면 md5(세트 id|열쇠)가 작은 것부터 그 수(sRk = SQL lec__set_rk) ·
       예전 ★(set.pick)은 안 읽음(새로 저장하면 []) · 하루 400개 · 녹음 줄은 문장마다(lec_set_recs_staff)
       ?recn=N(처음 한 번) 또는 LecMock.recN(N | null, 세트 id) = 시연 구문 세트(id 를 주면 그 세트)의 스피킹 문장 수를 정하고 {id, rec_n, pick} 을 돌려줌
       (시연 구문 세트는 하나뿐이라 처음은 비움 = 전부 · 새 세트 · 세트 수 · 차례 · 제목 · 날짜는 그대로)
     시연 자료(s1Ensure · 저장소에 한 번만 · d.s1 표시 · 반 c-g1a 고1 A반 · 지어낸 글):
       단어 «고1 11월 모의 18~24번» 42개(그제) · 구문 «11월 주요 구문» 8문장(어제 · 스피킹 문장 수 비움 = 전부) · 문법 «분사 · 수일치 드릴» 12문항(어제)
       이바다 = 단어 tn 2 f1 74 kn 35 · 어제 쌓인 오답 4 · 구문 말하기 5 · k1 낸 것(안 들음) · k2 다시(끊어 읽기) ·
                문법 tn 1 f1 83 last_sc 10(쌓인 오답 2)
       최새봄 = 단어 통과(tn 1 f1 93 kn 40 · 쌓인 오답 2) · 구문 k1 좋아요 · k2 낸 것(안 들음)
       김하늘 · 정단비 = 기록 동의 전 · 박구름 = 기록 안 함('consent') */
  var NOSET = false;
  try { NOSET = /[?&]noset=1(&|$)/.test(w.location.search); } catch (e) { NOSET = false; }
  var NOSP = false;   /* SP1(통과 기준 · 답 시간 · 학생으로 해 보기 · 12-29)을 아직 안 넣은 서버 */
  try { NOSP = /[?&]nosp=1(&|$)/.test(w.location.search); } catch (e) { NOSP = false; }
  var RECFAIL = false;
  var RECN = null;   /* ?recn=N(§8-252 · 시연 구문 세트의 스피킹 문장 수 · 처음 한 번) */
  try { RECN = +((/[?&]recn=([0-9]{1,5})(&|$)/.exec(w.location.search) || [])[1]) || null; } catch (e) { RECN = null; }
  var S_LIM = { voc: 300, gu: 0, gram: 50 };   /* 구문 0 = 문장 수 한도 없음(11-23 · SQL lec_set_put 과 같음 · 글은 1MB 까지) */
  var R_TYPES = ['audio/webm', 'audio/mp4', 'audio/ogg'];
  var S1ID = {
    SV: '5e710000-0000-4000-8000-000000000001',
    SG: '5e710000-0000-4000-8000-000000000002',
    SR: '5e710000-0000-4000-8000-000000000003',
    R1: '5e720000-0000-4000-8000-000000000001',
    R2: '5e720000-0000-4000-8000-000000000002',
    R3: '5e720000-0000-4000-8000-000000000003',
    R4: '5e720000-0000-4000-8000-000000000004'
  };

  function sGone() { if (NOSET || OLD) throw httpErr(404, 'PGRST202', 'Could not find the function'); }
  function sAdmin() { return !!(ME && ME.admin); }
  function sNow() { return pgts(nowMs()); }
  function sp(s) { return str(s).replace(/^ +| +$/g, ''); }   /* SQL btrim(빈칸만) */
  function cps(s) { return L().clen(str(s)); }                /* char_length(글자 수) */
  function cpLeft(s, n) {                                      /* left(s, n)(글자 수 · 짝 서로게이트는 한 글자) */
    var t = str(s), o = '', i = 0, c = 0, h;
    while (i < t.length && c < n) {
      h = t.charCodeAt(i);
      if (h >= 0xD800 && h <= 0xDBFF && i + 1 < t.length) { o += t.substr(i, 2); i += 2; } else { o += t.charAt(i); i += 1; }
      c += 1;
    }
    return o;
  }
  function sTabs(d) {
    var a = ['set', 'sprog', 'stry', 'srec'], i;
    for (i = 0; i < a.length; i += 1) { if (!isArr(d[a[i]])) d[a[i]] = []; }
    if (!d.recobj || typeof d.recobj !== 'object' || isArr(d.recobj)) d.recobj = {};
    return d;
  }
  /* jsonb::text 의 바이트 수(octet_length · 쉼표 · 쌍점 뒤 빈칸) */
  function pgText(v) {
    var o = [], k;
    if (v === null || v === undefined) return 'null';
    if (typeof v === 'string') return JSON.stringify(v);
    if (typeof v === 'number' || typeof v === 'boolean') return String(v);
    if (isArr(v)) { for (k = 0; k < v.length; k += 1) o.push(pgText(v[k])); return '[' + o.join(', ') + ']'; }
    for (k in v) { if (has(v, k) && v[k] !== undefined) o.push(JSON.stringify(k) + ': ' + pgText(v[k])); }
    return '{' + o.join(', ') + '}';
  }
  function octets(s) {
    try { return unescape(encodeURIComponent(s)).length; } catch (e) { return s.length * 3; }
  }
  function sFind(d, id) {
    var i;
    for (i = 0; i < d.set.length; i += 1) { if (d.set[i].id === id) return d.set[i]; }
    return null;
  }
  /* lec__set_open: 숨김 아님 · 공개일 지남 · 반이 겹치거나 고른 학생(FD1 12-29 · 반이 하나도 없는 학생은 닫힘) */
  function sOpen(s, cls, sid) {
    var i;
    if (!s || s.hidden || !(s.posted_on <= today())) return false;
    if (!isArr(cls) || !cls.length) return false;
    for (i = 0; i < cls.length; i += 1) { if (cls[i] != null && s.class_ids.indexOf(cls[i]) >= 0) return true; }
    return sid != null && fdOn() && sSids(s).indexOf(sid) >= 0;
  }
  function sSids(s) { return isArr(s.sids) ? s.sids : []; }
  function sProg(d, sid, setId) {
    var i;
    for (i = 0; i < d.sprog.length; i += 1) { if (d.sprog[i].sid === sid && d.sprog[i].set_id === setId) return d.sprog[i]; }
    return null;
  }
  function sProgMake(d, sid, setId) {
    var p = sProg(d, sid, setId), t = sNow();
    if (p) return p;
    p = { sid: sid, set_id: setId, cards: {}, kn: [], tn: 0, f1: null, last_sc: null, best: 0, pass_at: null,
          sv_day: null, sv_n: 0, first_at: t, last_at: t };
    d.sprog.push(p);
    return p;
  }
  function sKeys(s) {
    var o = [], i;
    for (i = 0; i < s.items.length; i += 1) o.push(str(s.items[i].k));
    return o;
  }
  function sCard(p, k) { return p && isObj(p.cards) && has(p.cards, k) ? p.cards[k] : undefined; }
  function sOrd(a, b) {   /* posted_on desc, created_at desc, id(2판 11-23 · 서버 목록 · 지난 세트 쪽이 안 겹치게) */
    if (a.posted_on !== b.posted_on) return a.posted_on < b.posted_on ? 1 : -1;
    return (tms(b.created_at) - tms(a.created_at)) || cmpC(a.id, b.id);
  }
  function sKnN(p, keys) {
    var n = 0, i, kn = p && isArr(p.kn) ? p.kn : [];
    for (i = 0; i < kn.length; i += 1) { if (keys.indexOf(kn[i]) >= 0) n += 1; }
    return n;
  }
  function sTries(d, sid, setId) {
    return d.stry.filter(function (t) { return t.sid === sid && t.set_id === setId; });
  }
  /* 한 학생 · 한 세트의 문장마다 최신 낸 줄(done · gone · done_at 내림차순 · null 뒤 · 녹음 줄을 한 번만 훑음 · §8-252) */
  function rLatestMap(d, sid, setId) {
    var o = {}, i, r, a, b;
    for (i = 0; i < d.srec.length; i += 1) {
      r = d.srec[i];
      if (r.sid !== sid || r.set_id !== setId || (r.st !== 'done' && r.st !== 'gone')) continue;
      if (!has(o, r.k)) { o[r.k] = r; continue; }
      a = r.done_at == null ? -Infinity : tms(r.done_at);
      b = o[r.k].done_at == null ? -Infinity : tms(o[r.k].done_at);
      if (a > b) o[r.k] = r;
    }
    return o;
  }
  /* SQL md5(글) · class-api.js md5 와 따로 씀(옛 화면 + 새 서버 시험에서도 돌고 · 두 셈이 같은지 견주게 · _check/class_rec_test.js) */
  var RK_T = 'd76aa478e8c7b756242070dbc1bdceeef57c0faf4787c62aa8304613fd469501698098d88b44f7afffff5bb1895cd7be6b901122fd987193a679438e49b40821' +
             'f61e2562c040b340265e5a51e9b6c7aad62f105d02441453d8a1e681e7d3fbc821e1cde6c33707d6f4d50d87455a14eda9e3e905fcefa3f8676f02d98d2a4c8a' +
             'fffa39428771f6816d9d6122fde5380ca4beea444bdecfa9f6bb4b60bebfbc70289b7ec6eaa127fad4ef308504881d05d9d4d039e6db99e51fa27cf8c4ac5665' +
             'f4292244432aff97ab9423a7fc93a039655b59c38f0ccc92ffeff47d85845dd16fa87e4ffe2ce6e0a30143144e0811a1f7537e82bd3af2352ad7d2bbeb86d391';
  var RK_S = [[7, 12, 17, 22], [5, 9, 14, 20], [4, 11, 16, 23], [6, 10, 15, 21]];
  function rkMd5(t) {
    var s = unescape(encodeURIComponent(str(t))), b = [], h = [0x67452301, 0xefcdab89, 0x98badcfe, 0x10325476], i, j, rd, q, w4, f, x, A, B, C, D, o = '';
    for (i = 0; i < s.length; i += 1) b.push(s.charCodeAt(i));
    b.push(128);
    while (b.length % 64 !== 56) b.push(0);
    for (i = 0; i < 8; i += 1) b.push(i < 4 ? ((s.length * 8) >>> (8 * i)) & 255 : 0);
    for (j = 0; j < b.length; j += 64) {
      A = h[0]; B = h[1]; C = h[2]; D = h[3];
      for (i = 0; i < 64; i += 1) {
        rd = Math.floor(i / 16);
        if (rd === 0) { f = (B & C) | (~B & D); q = i; }
        else if (rd === 1) { f = (B & D) | (C & ~D); q = (i * 5 + 1) % 16; }
        else if (rd === 2) { f = B ^ C ^ D; q = (i * 3 + 5) % 16; }
        else { f = C ^ (B | ~D); q = (i * 7) % 16; }
        w4 = b[j + q * 4] + b[j + q * 4 + 1] * 256 + b[j + q * 4 + 2] * 65536 + b[j + q * 4 + 3] * 16777216;
        x = (A + (f >>> 0) + w4 + parseInt(RK_T.substr(i * 8, 8), 16)) % 4294967296;
        q = RK_S[rd][i % 4];
        A = D; D = C; C = B;
        B = (B + (((x << q) | (x >>> (32 - q))) >>> 0)) % 4294967296;
      }
      h = [(h[0] + A) % 4294967296, (h[1] + B) % 4294967296, (h[2] + C) % 4294967296, (h[3] + D) % 4294967296];
    }
    for (i = 0; i < 4; i += 1) { for (j = 0; j < 4; j += 1) { x = (h[i] >>> (8 * j)) & 255; o += (x < 16 ? '0' : '') + x.toString(16); } }
    return o;
  }
  /* lec__set_rk(§8-252): 녹음할 문장 열쇠(문항 차례) · 구문이 아니면 [] · rec_n 이 비었거나 문장 수 이상이면 전부 ·
     아니면 md5(세트 id|열쇠)(같으면 열쇠 글자 · 차례)가 작은 것부터 rec_n 개 */
  function sRk(s) { return s.kind === 'gu' ? sRkAny(s) : []; }
  function sRkAny(s) {   /* 종류를 안 봄(RX1 lec__rx_rk 가 어휘에도 씀) */
    var a = [], i, k, n = s.rec_n == null ? 0 : s.rec_n;
    if (!isArr(s.items)) return a;
    for (i = 0; i < s.items.length; i += 1) {
      k = isObj(s.items[i]) && s.items[i].k != null ? str(s.items[i].k) : '';
      if (/^k[0-9]+$/.test(k)) a.push({ k: k, o: i });
    }
    if (n >= 1) {
      for (i = 0; i < a.length; i += 1) a[i].h = rkMd5(s.id + '|' + a[i].k);
      a.sort(function (x, y) { return cmpC(x.h, y.h) || cmpC(x.k, y.k) || x.o - y.o; });
      a = a.slice(0, n);
      a.sort(function (x, y) { return x.o - y.o; });
    }
    return a.map(function (x) { return x.k; });
  }
  /* lec__set_me · 말하기를 고른 세트만 끝에 rx 를 더함(RX1 · 안 고른 세트는 예전 그대로) */
  function sMe(d, s, sid, day) {
    var o = sMe0(d, s, sid, day);
    if (rxOf(s)) o.rx = rxMe(d, s, sid, false);
    return o;
  }
  function sMe0(d, s, sid, day) {
    var X = L(), p = sProg(d, sid, s.id), keys = sKeys(s), seen = 0, known = 0, said = 0, spk = 0, due = 0, open = -1, vday = 0, i, c, t, tr, test, recs, r, rk, lm;
    for (i = 0; i < keys.length; i += 1) {
      c = sCard(p, keys[i]);
      if (!isObj(c)) continue;
      if (str(c.s) === '1') seen += 1;
      if (X.setMemo(c)) known += 1;
      if (str(c.g) === '1') said += 1;
      if (str(c.v) === '1') spk += 1;
      if (str(c.z) !== '') due += 1;
    }
    tr = sTries(d, sid, s.id);
    for (i = 0; i < tr.length; i += 1) {
      t = tr[i];
      if (t.done_at == null) open = Math.max(open, t.got);
      if (t.day === day && (t.kind === 'test' || t.kind === 'drill')) vday += 1;
    }
    test = p && p.pass_at != null ? 'pass' : (open >= 0 ? 'open' : (p && p.tn > 0 ? 'fail' : 'none'));
    if (s.kind === 'voc') {
      return { seen: seen, known: known, due: due, test: test, tn: p ? p.tn : 0, kn: sKnN(p, keys), best: p ? p.best : 0,
               f1: p ? p.f1 : null, left: Math.max(0, 5 - vday), got: Math.max(open, 0) };
    }
    if (s.kind === 'gram') {
      return { due: due, test: test, tn: p ? p.tn : 0, best: p ? p.best : 0, f1: p ? p.f1 : null, last_sc: p ? p.last_sc : null,
               next: p && p.pass_at != null ? 'pass' : (open < 0 && vday > 0 ? 'tomorrow' : 'now'), got: Math.max(open, 0) };
    }
    recs = []; rk = sRk(s); lm = rLatestMap(d, sid, s.id);
    for (i = 0; i < rk.length; i += 1) {
      r = has(lm, rk[i]) ? lm[rk[i]] : null;
      recs.push({ k: rk[i], st: !r ? '' : (r.mark === 'again' ? 'again' : (r.mark === 'ok' ? 'ok' : 'sent')),
                  why: r ? r.why : 0, at: r ? r.done_at : null });
    }
    /* spk = 말해서 확인한 문장 수(카드 v 1 · 구문 ② 음성 인식 통과) */
    return { seen: seen, said: said, spk: spk, recs: recs };
  }
  /* lec__set_view: 정답 · 해설 · 열쇠 뺀 한 판 */
  function sView(t, head) {
    var o = { ok: true, 'try': t.id, kind: t.kind, n: t.n }, k, q = [], done = [], i, x;
    for (k in head) { if (has(head, k)) o[k] = head[k]; }
    for (i = 0; i < t.qs.length; i += 1) {
      x = t.qs[i];
      q.push(t.kind === 'due' ? { f: x.f, p: x.p, o: x.o == null ? null : x.o, kd: x.kd, t: x.t } : { f: x.f, p: x.p, o: x.o == null ? null : x.o });
    }
    for (i = 0; i < t.ans.length; i += 1) {
      x = t.ans[i];
      if (!isObj(x)) continue;
      done.push({ i: i, v: x.v, r: !!x.r, a: t.qs[i].a, x: str(t.qs[i].x), pt: str(t.qs[i].pt) });
    }
    o.q = q;
    o.done = done;
    return o;
  }
  /* 보이는 voc · gram 세트에 남은 쌓인 오답 수(lec_set_home due.n · lec__set_end due) */
  function sDueN(d, sid, cls, day) {
    var n = 0, now = 0, i, j, s, p, c;
    for (i = 0; i < d.set.length; i += 1) {
      s = d.set[i];
      if ((s.kind !== 'voc' && s.kind !== 'gram') || !sOpen(s, cls, sid)) continue;
      p = sProg(d, sid, s.id);
      if (!p) continue;
      for (j = 0; j < s.items.length; j += 1) {
        c = sCard(p, str(s.items[j].k));
        if (!isObj(c) || str(c.z) === '') continue;
        n += 1;
        if (L().setDueOn(c, day) && !sBusy(d, sid, s.id)) now += 1;
      }
    }
    return { n: n, now: now };
  }
  /* lec__set_busy: 그 세트에 열린 시험 · 드릴 판이 있음(쌓인 오답에서 빠짐 · 답 'testing') */
  function sBusy(d, sid, setId) {
    var i, t;
    for (i = 0; i < d.stry.length; i += 1) {
      t = d.stry[i];
      if (t.sid === sid && t.set_id === setId && (t.kind === 'test' || t.kind === 'drill') && t.done_at == null) return true;
    }
    return false;
  }
  /* lec__set_end */
  function sEnd(d, t, sid, cls) {
    var s, p, tot, need, kn = 0, pass, cnt, next, out = 0, i, q, pp, c, res;
    if (t.done_at == null) return null;
    if (t.kind === 'due') {
      for (i = 0; i < t.qs.length; i += 1) {
        q = t.qs[i];
        pp = sProg(d, sid, q.s);
        if (!pp) continue;
        c = sCard(pp, q.k);
        if (!isObj(c) || str(c.z) === '') out += 1;
      }
      return { sc: t.sc, n: t.n, total: t.n, need: 0, kn: 0, pass: false, ever: t.n - t.sc, f1: null, next: 'none',
               out: out, due: sDueN(d, sid, cls, today()).n };
    }
    s = sFind(d, t.set_id);
    p = sProg(d, sid, t.set_id);
    /* 뽑아서 낸 판(drawn · test_n)은 이 판 문항 수가 전체 · 통과 수도 그 수로 */
    tot = t.drawn ? t.n : (s ? s.n : t.n);
    if (t.kind === 'test') {
      need = L().setNeed(tot, s ? s.pass_pc : null);
      kn = s ? sKnN(p, sKeys(s)) : 0;
      pass = !!p && p.pass_at != null;
      cnt = d.stry.filter(function (x) { return x.sid === sid && x.set_id === t.set_id && x.kind === 'test' && x.day === today(); }).length;
      next = pass ? 'pass' : (cnt < 5 ? 'retake' : 'tomorrow');
    } else {
      need = L().setNeed(t.n, s ? s.pass_pc : null);
      pass = t.sc >= need;
      next = pass ? 'pass' : 'tomorrow';
    }
    res = { sc: t.sc, n: t.n, total: tot, need: need, kn: kn, pass: pass, ever: t.n - t.sc, f1: p ? p.f1 : null, next: next };
    if (t.drawn) { res.draw = true; res.all = s ? s.n : t.n; }
    return res;
  }
  function shuf(a) {
    var i, j, x;
    for (i = a.length - 1; i > 0; i -= 1) { j = Math.floor(Math.random() * (i + 1)); x = a[i]; a[i] = a[j]; a[j] = x; }
    return a;
  }
  /* lec__set_qs: 서버만 아는 한 판(정답 a · 해설 x · 포인트 pt · 열쇠 k)
     시험 문항 수(test_n · setTq 가 null 아님): 전체에서 그 수만큼 새로 뽑음(다시 볼 때도 · 단어는 뽑은 차례로 고르기 · 쓰기 번갈아)
     2판(11-23 · lec__set_qs2): first = 지난 판 첫 답 틀린 열쇠 · test_n 이 있으면 그 문항 먼저(test_n 까지) · 나머지 무작위 · 판 차례 섞음 · 단어 꼴 = 판 차례대로 고르기 · 쓰기 번갈아(예전과 같음) */
  function sQs(s, kn, retake, first) {
    var X = L(), out = [], plan, i, j, it, f, o, idx, tq = X.setTq(s.n, s.test_n), fw;
    first = tq !== null && isArr(first) ? first : [];
    if (s.kind === 'gram') {
      plan = shuf(s.items.slice());
      if (first.length) {
        /* 열쇠 없는 문항은 맨 뒤(서버 nulls last · §8-251) */
        fw = plan.filter(function (x) { return x.k != null && first.indexOf(str(x.k)) >= 0; });
        plan = shuf(fw.concat(plan.filter(function (x) { return x.k != null && first.indexOf(str(x.k)) < 0; }),
                              plan.filter(function (x) { return x.k == null; })).slice(0, tq));
      }
      if (tq !== null) plan = plan.slice(0, tq);
      for (i = 0; i < plan.length; i += 1) {
        it = plan[i];
        o = X.setOpts(it.s);
        out.push({ k: str(it.k), f: o ? 'c' : 'r', p: str(it.s), o: o, a: str(it.a), x: str(it.x), pt: str(it.p) });
      }
      return out;
    }
    plan = tq !== null ? X.setDrawFirst(s.items, tq, first) : (retake ? X.setRetake(s.items, kn) : X.setFirst(s.items));
    for (i = 0; i < plan.length; i += 1) {
      idx = -1;
      for (j = 0; j < s.items.length; j += 1) { if (str(s.items[j].k) === plan[i].k) { idx = j; break; } }
      it = s.items[idx];
      f = plan[i].f;
      o = null;
      if (f === 'c') {
        o = X.setChoices(s.items, idx);
        if (!o) f = 'w';
      }
      out.push({ k: plan[i].k, f: f, p: f === 'c' ? str(it.w) : str(it.m), o: o, a: f === 'c' ? str(it.m) : str(it.w), x: '', pt: '' });
    }
    return out;
  }
  function sNewTry(d, sid, setId, kind, qs, drawn) {
    var t = { id: L().uuid(), sid: sid, set_id: setId, kind: kind, day: today(), n: qs.length, qs: qs, ans: [], got: 0, sc: 0,
              created_at: sNow(), done_at: null, drawn: !!drawn }, i;
    for (i = 0; i < qs.length; i += 1) t.ans.push(null);
    d.stry.push(t);
    return t;
  }
  function sOpenTry(d, sid, pred) {
    var best = null, i, t;
    for (i = 0; i < d.stry.length; i += 1) {
      t = d.stry[i];
      if (t.sid !== sid || t.done_at != null || !pred(t)) continue;
      if (!best || tms(t.created_at) >= tms(best.created_at)) best = t;
    }
    return best;
  }
  /* 학생 함수 공통 시작: 열쇠 · 히즈클래스 기록 동의(세트 동의는 S1-b 에서 뺌) */
  function sStart(d, key) {
    var k = findKey(d, key);
    if (!k) return { e: { ok: false, err: 'key' } };
    if (!agreed(d, k.sid)) return { e: { ok: false, err: 'consent' } };
    return { k: k };
  }

  /* ---------------------------------------------------------- S1 학생 함수 */

  /* agree · rec.ok 는 늘 true(옛 화면이 동의 단계 없이 바로 열게 · 새 화면은 안 읽음) */
  function lec_set_home(d, a) {
    sGone(); sTabs(d);
    var st = sStart(d, a.p_key), k, day = today(), all, r;
    if (st.e) return st.e;
    k = st.k;
    all = sHomeOrd(d, k);
    r = { ok: true, today: day, agree: true, sets: sHomeRows(d, all.all.slice(0, all.f), k.sid, day, all.x), due: sDueN(d, k.sid, k.cls, day), rec: { ok: true } };
    if (all.all.length > all.f) r.more = all.all.length - all.f;   /* 2판(11-23): 40개보다 지난 세트가 있을 때만 */
    return r;
  }
  /* FD1(12-29) lec__set_order: 목록과 «지난 세트»가 함께 쓰는 차례 {all 보이는 세트(앞부분 + 뒷부분), f 앞부분 수, x 연 폴더의 세트마다 {fo 폴더 이름, fi 폴더 안 차례}} ·
     연 폴더가 없으면 공개일 새것부터 그대로 · f 40 · 있으면 앞부분 = 앞 40개와 연 폴더의 세트(새것부터 300개) ·
     같은 보관함 세트가 두 장 열리면 한 장만(통과한 것 → 마지막에 공부한 것 → 손으로 올린 것 → 새것) */
  function sHomeOrd(d, k) {
    var all = d.set.filter(function (x) { return sOpen(x, k.cls, k.sid); }).sort(sOrd), fd = {}, any = false, x = {}, gone = {}, n = 0, front, back;
    if (fdOn() && isArr(k.cls) && k.cls.length) {
      fTab(d).forEach(function (f) {
        if (f.sids.indexOf(k.sid) >= 0 || f.class_ids.some(function (c) { return k.cls.indexOf(c) >= 0; })) { fd[f.folder] = 1; any = true; }
      });
    }
    if (!any) return { all: all, f: 40, x: {} };
    bTab(d).slice().sort(function (a, b) { return tms(a.created_at) - tms(b.created_at) || cmpC(a.id, b.id); }).forEach(function (b) {
      var tw;
      if (!has(fd, b.folder)) return;
      tw = all.filter(function (s) { return b.set_ids.indexOf(s.id) >= 0 && !has(x, s.id); });
      tw.forEach(function (s) { x[s.id] = { fo: b.folder, fi: bNo(d, b) }; });
      if (tw.length < 2) return;
      tw = fBest(d, tw, k.sid);
      tw.slice(1).forEach(function (s) { gone[s.id] = 1; });
    });
    all = all.filter(function (s) { return !has(gone, s.id); });
    front = []; back = [];
    all.forEach(function (s, i) {
      if (has(x, s.id)) n += 1;
      if (i < 40 || (has(x, s.id) && n <= 300)) front.push(s); else back.push(s);
    });
    return { all: front.concat(back), f: front.length, x: x };
  }
  /* 같은 보관함 세트에서 나온 세트들의 차례: 통과한 것 → 마지막에 공부한 것 → 손으로 올린 것 → 새것 */
  function fBest(d, list, sid, self) {
    function at(s) {
      var p = sProg(d, sid, s.id), m = p && p.last_at != null ? tms(p.last_at) : -Infinity;
      d.stry.concat(d.srec).forEach(function (y) { if (y.sid === sid && y.set_id === s.id) m = Math.max(m, tms(y.done_at != null ? y.done_at : (y.created_at || y.at))); });
      return m;
    }
    function ps(s) { var p = sProg(d, sid, s.id); return p && p.pass_at != null ? 0 : 1; }
    return list.slice().sort(function (a, b) {
      var u = at(a), v = at(b);
      return ps(a) - ps(b) || (u === v ? 0 : (u > v ? -1 : 1)) || (a.box_id == null ? 0 : 1) - (b.box_id == null ? 0 : 1) || (a === self ? 0 : 1) - (b === self ? 0 : 1) || sOrd(a, b);
    });
  }
  /* SP1(12-29): 통과 기준 pass_pc · 답 시간 ans_t 는 정한 세트만 칸이 있음(서버와 같음) */
  function sPassOut(o, s) {
    if (s.pass_pc != null) o.pass_pc = s.pass_pc;
    if (s.ans_t != null) o.ans_t = s.ans_t;
    return o;
  }
  function sHomeRows(d, list, sid, day, x) {
    var sets = [], i, s, tq, o;
    for (i = 0; i < list.length; i += 1) {
      s = list[i];
      /* 시험 문항 수(test_n · 11-18)를 정한 단어 · 문법 세트만 test_n(한 번에 낼 수) · 통과 수도 그 수로(구문 test_n 은 11-23 부터 종이 시험지 몫 · 학생 목록에 안 감) */
      tq = (s.kind === 'voc' || s.kind === 'gram') ? L().setTq(s.n, s.test_n) : null;
      o = { id: s.id, kind: s.kind, title: s.title, n: s.n, need: L().setNeed(tq !== null ? tq : s.n, s.pass_pc), on: s.posted_on, pick: sRk(s).length,
            me: sMe(d, s, sid, day) };
      if (tq !== null) o.test_n = tq;
      sPassOut(o, s);
      if (x && has(x, s.id)) { o.fo = x[s.id].fo; o.fi = x[s.id].fi; }   /* FD1: 이 학생에게 열린 폴더의 세트만 */
      sets.push(o);
    }
    return sets;
  }
  /* 2판(11-23) lec_set_more: 목록과 같은 차례로 p_from 개 다음 40개 · more = 그 뒤에 남은 수 */
  function lec_set_more(d, a) {
    sGone(); sTabs(d);
    var st = sStart(d, a.p_key), k, day = today(), all, f = a.p_from, r;
    if (st.e) return st.e;
    k = st.k;
    if (f == null || typeof f !== 'number' || !(f >= 0 && f <= 100000) || Math.floor(f) !== f) return { ok: false, err: 'input' };
    all = sHomeOrd(d, k);
    r = { ok: true, today: day, from: f, sets: sHomeRows(d, all.all.slice(f, f + 40), k.sid, day, all.x), more: Math.max(0, all.all.length - f - 40) };
    /* §8-251: v2 eval · guw 를 켰을 때만 이 쪽 세트의 gw(목록 v2 와 같음 · 끄면 칸 없음) · 스위치 표가 없으면 안 만듦(읽기만) */
    if (isObj(d.v2cfg) && v2Sw(d)['eval'] && v2Sw(d).guw) r.gw = v3Gw(d, k.sid, r.sets);
    return r;
  }

  /* 말하기를 고른 세트만 끝에 rx {kinds, ks, st}(RX1) */
  function lec_set_items(d, a) {
    var r = lec_set_items0(d, a), s = r.ok ? sFind(d, a.p_set) : null, k;
    if (!s || !rxOf(s)) return r;
    k = findKey(d, a.p_key);
    r.rx = { kinds: rxOf(s).slice(), ks: sRkAny(s), st: rxMe(d, s, k.sid, true) };
    return r;
  }
  function lec_set_items0(d, a) {
    sGone(); sTabs(d);
    var st = sStart(d, a.p_key), k, s, p, items = [], i, it, me;
    if (st.e) return st.e;
    k = st.k;
    s = sFind(d, a.p_set);
    if (!s || !sOpen(s, k.cls, k.sid)) return { ok: false, err: 'none' };
    if (s.kind === 'gram') return { ok: false, err: 'kind' };
    if (s.kind === 'voc' && sOpenTry(d, k.sid, function (t) { return t.set_id === s.id && t.kind === 'test'; })) {
      return { ok: false, err: 'testing' };
    }
    p = sProg(d, k.sid, s.id);
    for (i = 0; i < s.items.length; i += 1) {
      it = s.items[i];
      me = s.kind === 'voc' ? { k: it.k, n: str(it.n), w: it.w, m: it.m } : { k: it.k, n: str(it.n), e: it.e, t: it.t, p: str(it.p) };
      if (s.kind === 'voc' && it.ex != null) me.ex = it.ex;   /* 예문은 있는 줄만(SP1 12-29) */
      items.push(me);
    }
    if (s.kind === 'voc') {
      return { ok: true, id: s.id, kind: s.kind, title: s.title, n: s.n, items: items, cards: p ? p.cards : {} };
    }
    me = sMe(d, s, k.sid, today());
    return { ok: true, id: s.id, kind: s.kind, title: s.title, n: s.n, items: items, pick: sRk(s), cards: p ? p.cards : {},
             recs: me.recs, rec: { ok: true } };
  }

  function lec_set_card(d, a) {
    sGone(); sTabs(d);
    var st = sStart(d, a.p_key), k, s, p, day = today(), m = a.p_marks, keys, kk, n = 0, bad = false, me, c;
    if (st.e) return st.e;
    k = st.k;
    s = sFind(d, a.p_set);
    if (!s || !sOpen(s, k.cls, k.sid)) return { ok: false, err: 'none' };
    if (s.kind === 'gram') return { ok: false, err: 'kind' };
    if (!isObj(m) || octets(pgText(m)) > 4096) return { ok: false, err: 'input' };
    for (kk in m) {
      if (!has(m, kk)) continue;
      n += 1;
      /* 구문만 2 = 알아요 + 말해서 확인(카드 v 1 · 남음) · 단어에 2 는 'input' */
      if (m[kk] !== 0 && m[kk] !== 1 && !(s.kind === 'gu' && m[kk] === 2)) bad = true;
    }
    if (n > 40 || bad) return { ok: false, err: 'input' };
    p = sProgMake(d, k.sid, s.id);
    if (p.sv_day === day && p.sv_n >= 200) return { ok: false, err: 'limit' };
    keys = sKeys(s);
    c = clone(p.cards || {});
    for (kk in m) {
      if (!has(m, kk) || keys.indexOf(kk) < 0) continue;
      c[kk] = L().setMark(c[kk], m[kk] === 1 || m[kk] === 2, s.kind === 'voc' ? 'card' : 'say', day);
      if (m[kk] === 2) c[kk].v = 1;
    }
    p.cards = c;
    p.sv_n = p.sv_day === day ? p.sv_n + 1 : 1;
    p.sv_day = day;
    p.last_at = sNow();
    me = sMe(d, s, k.sid, day);
    if (s.kind === 'voc') return { ok: true, seen: me.seen, known: me.known };
    return { ok: true, seen: me.seen, said: me.said };
  }

  function lec_set_test(d, a) {
    sGone(); sTabs(d);
    var X = L(), st = sStart(d, a.p_key), k, s, p, t, day = today(), kn, cnt, qs, tq, head, tot, first, prev;
    if (st.e) return st.e;
    k = st.k;
    s = sFind(d, a.p_set);
    if (!s || !sOpen(s, k.cls, k.sid)) return { ok: false, err: 'none' };
    if (s.kind === 'gu') return { ok: false, err: 'kind' };
    tq = X.setTq(s.n, s.test_n);   /* 시험 문항 수(11-18 · null = 전부 · 예전 그대로) */
    p = sProgMake(d, k.sid, s.id);
    kn = sKnN(p, sKeys(s));
    t = sOpenTry(d, k.sid, function (x) { return x.set_id === s.id; });
    if (!t) {
      if (p.pass_at != null) return { ok: false, err: 'pass' };
      if (s.kind === 'voc' && tq === null && p.tn > 0 && kn >= X.setNeed(s.n, s.pass_pc)) {
        p.pass_at = sNow();
        p.best = Math.max(p.best, Math.floor((kn * 100) / s.n));
        return { ok: false, err: 'pass' };
      }
      cnt = sTries(d, k.sid, s.id).filter(function (x) { return x.day === day && (x.kind === 'test' || x.kind === 'drill'); }).length;
      if (s.kind === 'voc' && cnt >= 5) return { ok: false, err: 'limit' };
      if (s.kind === 'gram' && cnt >= 1) return { ok: false, err: 'tomorrow' };
      /* 2판(11-23): 시험 문항 수를 정한 세트 = 지난 판(끝난 시험 · 드릴 가운데 맨 나중)에서 첫 답이 틀린 열쇠 → 새 판에 먼저 */
      first = [];
      if (tq !== null) {
        prev = null;
        sTries(d, k.sid, s.id).forEach(function (x) {
          if ((x.kind === 'test' || x.kind === 'drill') && x.done_at != null &&
              (!prev || tms(x.created_at) > tms(prev.created_at) || (tms(x.created_at) === tms(prev.created_at) && tms(x.done_at) > tms(prev.done_at)))) prev = x;
        });
        if (prev) {
          prev.qs.forEach(function (q, i) {
            var an = prev.ans[i];
            /* 서버 = 열쇠 null 뺌 · 맞음 = 마지막 고침 줄 · 없으면 처음 판정(§8-251) */
            if (isObj(an) && sFixR(d, prev, i, an.r) === false && q.k != null && first.indexOf(str(q.k)) < 0) first.push(str(q.k));
          });
        }
      }
      qs = sQs(s, p.kn, s.kind === 'voc' && p.tn > 0, first);
      if (!qs.length) return { ok: false, err: 'none' };
      t = sNewTry(d, k.sid, s.id, s.kind === 'voc' ? 'test' : 'drill', qs, tq !== null);
      p.tn += 1;
      p.last_at = sNow();
    }
    /* 뽑아서 낸 판(drawn)은 이 판 문항 수가 전체 · draw · all(세트 문항 수)을 더 줌(연 판은 만든 그대로) */
    tot = t.drawn ? t.n : s.n;
    head = { set: s.id, title: s.title, total: tot, need: X.setNeed(tot, s.pass_pc), kn: s.kind === 'voc' ? kn : 0, round: p.tn };
    if (t.drawn) { head.draw = true; head.all = s.n; }
    return sView(t, sPassOut(head, s));
  }

  function lec_set_due(d, a) {
    sGone(); sTabs(d);
    var X = L(), st = sStart(d, a.p_key), k, t, day = today(), cnt, rows = [], i, j, s, p, it, c, o, qs;
    if (st.e) return st.e;
    k = st.k;
    t = sOpenTry(d, k.sid, function (x) { return x.kind === 'due'; });
    if (!t) {
      cnt = d.stry.filter(function (x) { return x.sid === k.sid && x.kind === 'due' && x.day === day; }).length;
      if (cnt >= 10) return { ok: false, err: 'limit' };
      for (i = 0; i < d.set.length; i += 1) {
        s = d.set[i];
        if ((s.kind !== 'voc' && s.kind !== 'gram') || !sOpen(s, k.cls, k.sid) || sBusy(d, k.sid, s.id)) continue;
        p = sProg(d, k.sid, s.id);
        if (!p) continue;
        for (j = 0; j < s.items.length; j += 1) {
          it = s.items[j];
          c = sCard(p, str(it.k));
          if (!X.setDueOn(c, day)) continue;
          o = s.kind === 'voc' ? null : X.setOpts(it.s);
          rows.push({ zz: str(c.z), on: s.posted_on, cr: tms(s.created_at), o: j, q: {
            k: str(it.k), s: s.id, kd: s.kind, t: s.title,
            f: s.kind === 'voc' ? 'w' : (o ? 'c' : 'r'),
            p: s.kind === 'voc' ? str(it.m) : str(it.s),
            o: o,
            a: s.kind === 'voc' ? str(it.w) : str(it.a),
            x: s.kind === 'voc' ? '' : str(it.x),
            pt: s.kind === 'voc' ? '' : str(it.p) } });
        }
      }
      rows.sort(function (x, y) {
        if (x.zz !== y.zz) return x.zz < y.zz ? -1 : 1;
        if (x.on !== y.on) return x.on < y.on ? 1 : -1;
        if (x.cr !== y.cr) return y.cr - x.cr;
        return x.o - y.o;
      });
      qs = rows.slice(0, 20).map(function (x) { return x.q; });
      if (!qs.length) return { ok: true, 'try': null, n: 0 };
      t = sNewTry(d, k.sid, null, 'due', qs);
    }
    return sView(t, { set: null, title: '쌓인 오답', total: t.n, need: 0, kn: 0, round: 0 });
  }

  function lec_set_ans(d, a) {
    sGone(); sTabs(d);
    var X = L(), st = sStart(d, a.p_key), k, t = null, s, p, day = today(), q, an, r, sid2, kk, kn, i, now = sNow(), v = a.p_v;
    if (st.e) return st.e;
    k = st.k;
    for (i = 0; i < d.stry.length; i += 1) { if (d.stry[i].id === a.p_try && d.stry[i].sid === k.sid) t = d.stry[i]; }
    if (!t) return { ok: false, err: 'try' };
    if (a.p_i == null || a.p_i < 0 || a.p_i >= t.n || v == null || sp(v) === '' || cps(v) > 200) return { ok: false, err: 'input' };
    q = t.qs[a.p_i];
    an = t.ans[a.p_i];
    if (isObj(an)) {
      return { ok: true, i: a.p_i, r: !!an.r, a: q.a, x: str(q.x), pt: str(q.pt), again: true, left: t.n - t.got,
               end: sEnd(d, t, k.sid, k.cls) };
    }
    if (t.done_at != null) return { ok: false, err: 'done' };
    if (t.kind === 'due' && sBusy(d, k.sid, q.s)) return { ok: false, err: 'testing' };
    r = q.f === 'c' ? X.setNorm(v) === X.setNorm(q.a) : X.setMatch(v, q.a);
    t.ans[a.p_i] = { v: v, r: r, at: now };
    t.got += 1;
    if (r) t.sc += 1;
    t.done_at = t.got >= t.n ? now : null;
    sid2 = t.kind === 'due' ? q.s : t.set_id;
    kk = q.k;
    p = sProg(d, k.sid, sid2);
    if (p) {
      p.cards = clone(p.cards || {});
      p.cards[kk] = X.setMark(p.cards[kk], r, t.kind, day);
      if (t.kind === 'test') {
        if (r) { if (p.kn.indexOf(kk) < 0) p.kn.push(kk); }
        else p.kn = p.kn.filter(function (x) { return x !== kk; });
      }
      p.last_at = now;
    }
    if (t.done_at != null && t.kind !== 'due') {
      s = sFind(d, t.set_id);
      p = sProg(d, k.sid, t.set_id);
      if (p && s) {
        kn = sKnN(p, sKeys(s));
        if (p.f1 == null) p.f1 = Math.floor((t.sc * 100) / t.n);
        p.last_sc = t.sc;
        /* 뽑아서 낸 판(drawn · test_n)은 단어도 이 판 첫 답 맞힌 수로 셈(kn 은 위에서 쌓기만) */
        p.best = Math.max(p.best, t.kind === 'test' && !t.drawn ? Math.floor((kn * 100) / Math.max(s.n, 1)) : Math.floor((t.sc * 100) / t.n));
        if (p.pass_at == null && (t.kind === 'test' && !t.drawn ? kn >= X.setNeed(s.n, s.pass_pc) : t.sc >= X.setNeed(t.n, s.pass_pc))) p.pass_at = now;
      }
    }
    return { ok: true, i: a.p_i, r: r, a: q.a, x: str(q.x), pt: str(q.pt), again: false, left: t.n - t.got,
             end: sEnd(d, t, k.sid, k.cls) };
  }

  function lec_rec_begin(d, a) {
    sGone(); sTabs(d);
    var st = sStart(d, a.p_key), k, s;
    if (st.e) return st.e;
    k = st.k;
    s = sFind(d, a.p_set);
    if (!s || s.kind !== 'gu' || !sOpen(s, k.cls, k.sid)) return { ok: false, err: 'none' };
    if (a.p_k == null || sRk(s).indexOf(a.p_k) < 0) return { ok: false, err: 'pick' };   /* 고른 문장이 아님(지운 문장 포함 · §8-252) */
    return recNew(d, k, s, a.p_k, a, null);
  }
  /* 꼴 · 크기 · 하루 한도(예전 녹음 400 · 말하기 800 · 셈은 둘을 함께)를 보고 올리기 표 한 줄(lec_rec_begin · lec_rx_begin 이 같이 씀) · key = 녹음 줄의 열쇠 · more = 말하기 칸 {wv, seg, was} */
  function recNew(d, k, s, key, a, more) {
    var n, i, hex = '', path, r, mid = atMs(0, 0, 0), ms = nowMs();
    if (a.p_mime == null || R_TYPES.indexOf(a.p_mime) < 0) return { ok: false, err: 'mime' };
    if (a.p_bytes == null || a.p_bytes < 1 || a.p_bytes > 1048576 || a.p_ms == null || a.p_ms < 0 || a.p_ms > 46000) {
      return { ok: false, err: 'size' };
    }
    n = d.srec.filter(function (x) { return x.sid === k.sid && tms(x.at) >= mid; }).length;
    if (n >= (more ? 800 : 400)) return { ok: false, err: 'limit' };
    /* 같은 문장을 다시 보내면(올리기 실패 뒤 다시 보내기) 앞 올리기 표는 지울 것(old) · 다음 정리에서 파일까지 지움 */
    for (i = 0; i < d.srec.length; i += 1) {
      if (d.srec[i].sid === k.sid && d.srec[i].set_id === s.id && d.srec[i].k === key && d.srec[i].st === 'wait') d.srec[i].st = 'old';
    }
    for (i = 0; i < 32; i += 1) hex += '0123456789abcdef'.charAt(Math.floor(Math.random() * 16));
    path = s.id + '/' + hex + (a.p_mime === 'audio/webm' ? '.webm' : (a.p_mime === 'audio/mp4' ? '.m4a' : '.ogg'));
    r = { id: L().uuid(), sid: k.sid, set_id: s.id, k: key, path: path, mime: a.p_mime, bytes: a.p_bytes, ms: a.p_ms, st: 'wait',
          exp_at: pgts(ms + 10 * MINUTE), at: pgts(ms), done_at: null, mark: '', why: 0, heard_by: '', heard_at: null };
    if (more) { r.wv = more.wv; r.seg = more.seg; r.bad = []; r.was = more.was; }
    d.srec.push(r);
    return { ok: true, id: r.id, path: path, exp_at: r.exp_at };
  }

  function lec_rec_done(d, a) {
    sGone(); sTabs(d);
    var k = findKey(d, a.p_key), rr = null, i, x;
    if (!k) return { ok: false, err: 'key' };
    for (i = 0; i < d.srec.length; i += 1) { if (d.srec[i].id === a.p_id && d.srec[i].sid === k.sid) rr = d.srec[i]; }
    if (!rr || rr.st !== 'wait') return { ok: false, err: 'none' };
    if (nowMs() > tms(rr.exp_at) + 5 * MINUTE) return { ok: false, err: 'late' };
    if (!has(d.recobj, rr.path)) return { ok: false, err: 'file' };
    for (i = 0; i < d.srec.length; i += 1) {
      x = d.srec[i];
      if (x.sid === rr.sid && x.set_id === rr.set_id && x.k === rr.k && x.st === 'done' && x.id !== rr.id) x.st = 'old';
    }
    rr.st = 'done'; rr.done_at = sNow(); rr.mark = ''; rr.why = 0; rr.heard_by = ''; rr.heard_at = null;
    return { ok: true, st: 'sent' };
  }

  /* Storage 정책 전용: 이 이름이 지금 열린 올리기 표인가 */
  function rSlot(d, name) {
    var i, x;
    for (i = 0; i < d.srec.length; i += 1) {
      x = d.srec[i];
      if (x.path === name && x.st === 'wait' && tms(x.exp_at) > nowMs()) return true;
    }
    return false;
  }
  function lec_rec_slot(d, a) { sGone(); sTabs(d); return rSlot(d, a.p_name); }

  /* ---------------------------------------------------------- S1 선생님(관리자) 함수 */

  function sSetOut(d, s, withItems) {
    var o = { id: s.id, kind: s.kind, title: s.title, class_ids: s.class_ids, posted_on: s.posted_on, hidden: s.hidden, n: s.n,
              need: L().setNeed(s.n, s.pass_pc), pick: sRk(s), test_n: s.test_n == null ? null : s.test_n, rec_n: s.rec_n == null ? null : s.rec_n,
              pass_pc: s.pass_pc == null ? null : s.pass_pc, ans_t: s.ans_t == null ? null : s.ans_t };   /* pass_pc · ans_t = SP1 12-29 */
    if (withItems === 'all') o.items = s.items;
    else if (withItems === 'gu') o.items = s.kind === 'gu' ? s.items : null;
    return fdOut(d, s, o);
  }
  /* FD1(12-29): fold 폴더가 올린 세트 · sids 고른 학생 · 보관함 자리 box · fd 폴더 · fi 폴더 안 차례(보관함에 없는 세트는 이 셋이 없음) */
  function fdOut(d, s, o) {
    var b;
    if (!fdOn()) return o;
    o.fold = s.box_id != null; o.sids = sSids(s).slice();
    b = bOf(d, s.id);
    if (b) { o.box = b.id; o.fd = b.folder; o.fi = bNo(d, b); }
    return o;
  }

  function lec_set_is_admin() { sGone(); return sAdmin(); }

  function lec_set_list_staff(d) {
    sGone(); sTabs(d);
    if (!sAdmin()) return { ok: false, err: 'forbidden' };
    var items = [], list = d.set.slice().sort(sOrd), i, s, o, did, open, recs, pass = 0, fail = 0, j, p, t, r, un, all = 0, seen, rk;
    function unheard(set, ks) {
      var latest = {}, keys = [], n = 0, x, q, kk;
      for (q = 0; q < d.srec.length; q += 1) {
        x = d.srec[q];
        if (x.set_id !== set.id || x.st !== 'done' || x.sid === '' || !has(ks, x.k)) continue;
        kk = x.sid + '\u0000' + x.k;
        if (!has(latest, kk)) { latest[kk] = x; keys.push(kk); continue; }
        if ((x.done_at == null ? -Infinity : tms(x.done_at)) > (latest[kk].done_at == null ? -Infinity : tms(latest[kk].done_at))) latest[kk] = x;
      }
      for (q = 0; q < keys.length; q += 1) { if (latest[keys[q]].mark === '') n += 1; }
      return n;
    }
    for (i = 0; i < list.length; i += 1) {
      s = list[i];
      did = {}; open = {}; recs = {}; pass = 0; fail = 0; rk = {};
      sRk(s).forEach(function (x) { rk[x] = 1; });
      for (j = 0; j < d.sprog.length; j += 1) {
        p = d.sprog[j];
        if (p.set_id !== s.id) continue;
        seen = false;
        for (r in p.cards) { if (has(p.cards, r)) { seen = true; break; } }
        if (p.tn > 0 || seen) did[p.sid] = 1;
        if (p.pass_at != null) pass += 1;
        if (p.tn > 0 && p.pass_at == null) fail += 1;
      }
      for (j = 0; j < d.stry.length; j += 1) {
        t = d.stry[j];
        if (t.set_id !== s.id) continue;
        did[t.sid] = 1;
        if (t.done_at == null) open[t.sid] = 1;
      }
      for (j = 0; j < d.srec.length; j += 1) {
        r = d.srec[j];
        if (r.set_id !== s.id || (r.st !== 'done' && r.st !== 'gone') || r.sid === '') continue;
        did[r.sid] = 1;
        if (has(rk, r.k)) recs[r.sid] = 1;   /* 낸 학생도 고른 문장만(§8-252) */
      }
      un = unheard(s, rk);
      all += un;
      o = sSetOut(d, s, null);
      o.made_by = s.made_by; o.created_at = s.created_at; o.updated_at = s.updated_at;
      o.cnt = { did: Object.keys(did).length, pass: pass, open: Object.keys(open).length, fail: fail, recs: Object.keys(recs).length, unheard: un };
      items.push(o);
    }
    return { ok: true, today: today(), unheard: all, items: items };
  }

  function lec_set_get(d, a) {
    sGone(); sTabs(d);
    if (!sAdmin()) return { ok: false, err: 'forbidden' };
    var s = sFind(d, a.p_set), o;
    if (!s) return { ok: false, err: 'none' };
    o = sSetOut(d, s, 'all');
    o.made_by = s.made_by; o.created_at = s.created_at; o.updated_at = s.updated_at;
    return { ok: true, set: o };
  }

  /* lec__set_txt · lec__set_check(서버와 같은 차례 · 첫 틀린 원소에서 멈춤) */
  function sTxt(e, f) {
    var v = isObj(e) ? e[f] : undefined;
    if (typeof v !== 'string' && !(typeof v === 'number' && isFinite(v))) return '';
    return sp(String(v).replace(/[\t\n\u000B\f\r]/g, ' '));
  }
  /* 어휘 문항의 예문 ex(줄바꿈 그대로 · 앞뒤 빈칸 뗌 · 600자까지 · 보관함 예문과 같은 규칙) · 없으면 칸도 없음(SP1 12-29) */
  function sEx(e, o) {
    var x = isObj(e) && typeof e.ex === 'string' ? e.ex.replace(/\r\n?/g, '\n') : '';
    x = cpLeft(x.replace(/^[ \t\n\r]+|[ \t\n\r]+$/g, ''), 600).replace(/^[ \t\n\r]+|[ \t\n\r]+$/g, '');
    if (x !== '') o.ex = x;
    return o;
  }
  function sCheck(kind, items) {
    var X = L(), out = [], i, e, why, n, va, vb, vc, vd, pg, bk, op, m, re;
    for (i = 0; i < items.length; i += 1) {
      e = items[i];
      why = '';
      n = sTxt(e, 'n');
      if (kind === 'voc') {
        va = sTxt(e, 'w'); vb = sTxt(e, 'm');
        if (!isObj(e) || cps(va) < 1 || cps(va) > 100) why = 'w';
        else if (cps(vb) < 1 || cps(vb) > 200) why = 'm';
        else if (cps(n) > 8) why = 'len';
        out.push(sEx(e, { n: n, w: va, m: vb }));
      } else if (kind === 'gu') {
        va = sTxt(e, 'e'); vb = sTxt(e, 't'); vc = sTxt(e, 'p');
        if (!isObj(e) || cps(va) < 1 || cps(va) > 300) why = 'e';
        else if (cps(vb) < 1 || cps(vb) > 300) why = 't';
        else if (cps(n) > 8 || cps(vc) > 60) why = 'len';
        out.push({ n: n, e: va, t: vb, p: vc });
      } else {
        va = sTxt(e, 's'); vb = sTxt(e, 'a'); vc = sTxt(e, 'x'); vd = sTxt(e, 'p');
        pg = 0; bk = [];
        re = /[(]([^()]*\/[^()]*)[)]/g;
        while ((m = re.exec(va)) !== null) pg += 1;
        re = /\[([^\]]*)\]/g;
        while ((m = re.exec(va)) !== null) bk.push(m[1]);
        if (!isObj(e) || cps(va) < 1 || cps(va) > 300) why = 's';
        else if (cps(vb) < 1 || cps(vb) > 100) why = 'a';
        else if (pg + bk.length !== 1) why = 'opt';
        else if (pg === 1) {
          op = X.setOpts(va);
          if (op.length < 2 || op.length > 5 || op.indexOf('') >= 0 || op.indexOf(vb) < 0) why = 'opt';
        } else if (sp(bk[0]) === '') why = 'blank';
        if (why === '' && (cps(n) > 8 || cps(vc) > 300 || cps(vd) > 40)) why = 'len';
        out.push({ n: n, s: va, a: vb, x: vc, p: vd });
      }
      if (why !== '') return { ok: false, err: 'items', at: i, why: why };
    }
    return { ok: true, items: out };
  }

  /* lec__set_khi(§8-251): 문항(items) · 그 세트 학생 기록이 쓴 열쇠 가운데 가장 큰 번호(없으면 0) · d 가 null 이면 문항만
     기록 = 카드(prog.cards 열쇠 · kn) · 시험 · 드릴 판(try.qs · 세트 없는 판은 문항 s) · ★ 녹음(rec.k) · v2 판(run.qs) · 답 줄(log.k) · 인정 답(ok2.k)
     답 줄은 서버가 확인한 줄만(판에 묶이고 why 가 gone · log 아님 · 검수 고침 11-23 · SQL 과 같음) */
  function sKhi(d, setId, items) {
    var hi = 0;
    function see(k) {
      var m = /^k([0-9]{1,6})$/.exec(k == null ? '' : String(k));
      if (m && +m[1] > hi) hi = +m[1];
    }
    function each(a, f) { var i; if (isArr(a)) { for (i = 0; i < a.length; i += 1) { if (isObj(a[i])) f(a[i]); } } }
    function qsOf(r) {
      each(r.qs, function (q) { if (r.set_id === setId || (r.set_id == null && str(q.s) === str(setId))) see(q.k); });
    }
    function ofSet(r) { if (r.set_id === setId) see(r.k); }
    function ofRec(r) { if (r.set_id === setId) see(str(r.k).replace(/^(ih|sh|en|vo):/, '')); }   /* RX1: 'ih:k12' 도 12 */
    each(items, function (e) { see(e.k); });
    if (!d) return hi;
    each(d.sprog, function (p) {
      var k;
      if (p.set_id !== setId) return;
      if (isObj(p.cards)) { for (k in p.cards) { if (has(p.cards, k)) see(k); } }
      if (isArr(p.kn)) p.kn.forEach(see);
    });
    each(d.stry, qsOf);
    each(d.srec, ofRec);
    each(d.srun, qsOf);
    each(d.slog, function (r) { if (r.bk !== 'log' && r.why !== 'gone' && r.why !== 'log') ofSet(r); });
    each(d.sok2, ofSet);
    return hi;
  }

  function lec_set_put(d, a) {
    sGone(); sTabs(d);
    if (!sAdmin()) return { ok: false, err: 'forbidden' };
    var X = L(), s = null, title = sp(a.p_title == null ? '' : a.p_title), raw, cls = [], i, c, items = a.p_items, n, chk, keyed,
        on, now = sNow(), id, hi;
    raw = c2ArrArg(a.p_cls, 'text', 'p_cls');
    on = c2DateArg(a.p_on, 'p_on');
    c2ArrArg(a.p_pick, 'int', 'p_pick');   /* ★(옛 화면)은 받는 꼴만 보고 안 씀(§8-252 · pick 칸은 늘 []) */
    if (a.p_id != null) {
      s = sFind(d, a.p_id);
      if (!s) return { ok: false, err: 'none' };
      if (s.kind !== a.p_kind) return { ok: false, err: 'kind' };
    }
    if (a.p_kind == null || !has(S_LIM, a.p_kind)) return { ok: false, err: 'kind' };
    if (cps(title) < 1 || cps(title) > 60) return { ok: false, err: 'title' };
    raw = raw || [];
    for (i = 0; i < raw.length; i += 1) {
      c = sp(raw[i] == null ? '' : raw[i]);
      if (c === '' || c === '*' || cls.indexOf(c) >= 0) continue;
      cls.push(c);
    }
    if (!(s && s.box_id != null) && (raw.indexOf('*') >= 0 || cls.length < (s && s.fold && !(s.class_ids || []).length && (s.sids || []).length ? 0 : 1) || cls.length > 30)) return { ok: false, err: 'cls' };   /* 폴더 세트는 반을 안 봄(FD1) */
    if (!isArr(items) || octets(pgText(items)) > 1048576) return { ok: false, err: 'input' };
    n = items.length;
    if (n === 0) return { ok: false, err: 'items' };
    if (S_LIM[a.p_kind] && n > S_LIM[a.p_kind]) return { ok: false, err: 'limit' };
    chk = sCheck(a.p_kind, items);
    if (!chk.ok) return chk;
    if (s && s.box_id != null) return fSetPut(d, s, a.p_title, chk.items);   /* FD1: 폴더 세트 = 보관함 세트를 고치고 맞춤(볼 사람 · 공개일은 폴더에서만) */
    /* 열쇠 상한(§8-251 · 서버 lec_set.k_hi): 한 번 쓴 열쇠는 다시 안 씀 · 빈 옛 세트는 처음 고칠 때 문항 · 학생 기록에서 채움 */
    hi = s ? (s.k_hi != null ? +s.k_hi : sKhi(d, s.id, s.items)) : 0;
    keyed = X.setKeys(s ? s.items : [], chk.items, a.p_kind, hi);
    hi = Math.max(hi, sKhi(null, null, keyed));
    /* 고칠 때 스피킹 문장 수(rec_n) · 시험 문항 수(test_n)는 그대로 · 새 세트는 둘 다 비움 */
    if (!s) {
      id = X.uuid();
      s = { id: id, kind: a.p_kind, title: title, class_ids: cls, posted_on: on == null ? today() : on, hidden: false,
            items: keyed, n: n, pick: [], test_n: null, rec_n: null, pass_pc: null, ans_t: null, rx: null, made_by: 'Benjamin', created_at: now, updated_at: now, k_hi: hi,
            box_id: null, sids: [], fold: false };
      d.set.push(s);
    } else {
      id = s.id;
      s.title = title; s.class_ids = cls; s.posted_on = on == null ? s.posted_on : on; s.items = keyed; s.n = n; s.pick = [];
      s.updated_at = now; s.k_hi = hi; s.fold = !cls.length; if (!s.fold) s.sids = [];   /* 고른 학생만 있는 세트(OMR «틀린 어휘»)는 그대로 */
    }
    return { ok: true, id: id, n: n, pick: sRk(s), items: keyed };
  }

  function lec_set_hide(d, a) {
    sGone(); sTabs(d);
    if (!sAdmin()) return { ok: false, err: 'forbidden' };
    var s = sFind(d, a.p_set);
    if (!s) return { ok: false, err: 'none' };
    s.hidden = a.p_hidden == null ? true : a.p_hidden;
    s.updated_at = sNow();
    return { ok: true, hidden: s.hidden };
  }

  /* 시험 문항 수(test_n · 11-18 · null = 전부 · 문항 수 이상도 받아 둠 = 전부와 같음 · 새로 여는 판부터) ·
     구문(11-23): 종이 시험지 문항 수 · 한도 = 어휘 · 문법 1 ~ 300 · 구문 1 ~ (300 과 문장 수 가운데 큰 수) · SQL lec_set_testn 과 같음 */
  function lec_set_testn(d, a) {
    sGone(); sTabs(d);
    if (!sAdmin()) return { ok: false, err: 'forbidden' };
    var s, n = a.p_n;
    if (n != null && n < 1) return { ok: false, err: 'input' };
    s = sFind(d, a.p_set);
    if (!s) return { ok: false, err: 'none' };
    if (n != null && n > (s.kind === 'gu' ? Math.max(300, s.n) : 300)) return { ok: false, err: 'input' };
    s.test_n = n == null ? null : n;
    s.updated_at = sNow();
    return { ok: true, test_n: s.test_n };
  }

  /* 통과 기준 pass_pc(70 ~ 100 · null = 90) · 답 시간 ans_t(0 ~ 3 · null = 없음)(SP1 12-29 · 어휘 · 문법만 · 둘을 함께 받음) · SQL lec_set_pass 와 같음 ·
     낮추면 이미 그 점수를 넘은 학생은 바로 통과(up = 그 수) · 올려도 이미 통과한 학생은 그대로 */
  function lec_set_pass(d, a) {
    sGone(); sTabs(d);
    if (!sAdmin()) return { ok: false, err: 'forbidden' };
    var X = L(), s, pc = a.p_pc, t = a.p_t, up = 0, ks;
    if ((pc != null && (pc < 70 || pc > 100)) || (t != null && (t < 0 || t > 3))) return { ok: false, err: 'input' };
    s = sFind(d, a.p_set);
    if (!s) return { ok: false, err: 'none' };
    if (s.kind === 'gu') return { ok: false, err: 'input' };
    s.pass_pc = pc == null ? null : pc;
    s.ans_t = t == null ? null : t;
    s.updated_at = sNow();
    ks = sKeys(s);
    d.sprog.forEach(function (p) {
      var kn;
      if (p.set_id !== s.id || p.pass_at != null) return;
      kn = sKnN(p, ks);
      if (sTries(d, p.sid, s.id).some(function (y) {
        return (y.kind === 'test' || y.kind === 'drill') && y.done_at != null &&
          (y.kind === 'test' && !y.drawn ? kn >= X.setNeed(s.n, s.pass_pc) : y.sc >= X.setNeed(y.n, s.pass_pc));
      })) { p.pass_at = sNow(); up += 1; }
    });
    return { ok: true, pass_pc: s.pass_pc, ans_t: s.ans_t, up: up };
  }

  /* 스피킹 문장 수(rec_n · §8-252 · 구문만 · null · 0 = 전부 · 문장 수 이상도 받아 둠 = 전부와 같음) · SQL lec_set_recn 과 같음 */
  function lec_set_recn(d, a) {
    sGone(); sTabs(d);
    if (!sAdmin()) return { ok: false, err: 'forbidden' };
    var s, n = a.p_n;
    if (n != null && (n < 0 || n > 99999)) return { ok: false, err: 'input' };
    s = sFind(d, a.p_set);
    if (!s) return { ok: false, err: 'none' };
    if (s.kind !== 'gu') return { ok: false, err: 'input' };
    s.rec_n = n ? n : null;
    s.updated_at = sNow();
    return { ok: true, rec_n: s.rec_n };
  }

  function lec_set_del(d, a) {
    sGone(); sTabs(d);
    if (!sAdmin()) return { ok: false, err: 'forbidden' };
    var id = a.p_set, n = 0, i;
    if (!sFind(d, id)) return { ok: false, err: 'none' };
    if (fdOn() && sFind(d, id).box_id != null) return { ok: false, err: 'fold' };   /* FD1: 폴더 세트는 보관함에서만 지움 */
    for (i = 0; i < d.srec.length; i += 1) {
      if (d.srec[i].set_id === id && (d.srec[i].st === 'wait' || d.srec[i].st === 'done')) { d.srec[i].st = 'old'; n += 1; }
    }
    d.srec = d.srec.filter(function (x) { return !(x.set_id === id && x.st === 'gone'); });
    d.set = d.set.filter(function (x) { return x.id !== id; });
    d.sprog = d.sprog.filter(function (x) { return x.set_id !== id; });
    d.stry = d.stry.filter(function (x) { return x.set_id !== id; });
    return { ok: true, recs: n };
  }

  /* 학생 이름 = 가장 최근에 쓴 열쇠의 이름(없으면 sid 의 | 뒤) */
  function sName(d, sid) {
    var nm = null, best = -Infinity, j;
    for (j = 0; j < d.key.length; j += 1) {
      if (d.key[j].sid === sid && (nm === null || tms(d.key[j].last_at) > best)) { nm = d.key[j].sname; best = tms(d.key[j].last_at); }
    }
    return nm == null ? (sid.indexOf('|') >= 0 ? sid.slice(sid.indexOf('|') + 1) : sid) : nm;
  }
  /* 녹음이 있는 고른 문장(§8-252): [{k, no 세트 안 문장 번호(1부터), n 낸 학생 수, un 안 들은 수}] */
  function sRkRows(d, s, rk) {
    var by = {}, out = [], i, x, kk, no = {};
    for (i = 0; i < s.items.length; i += 1) { if (!has(no, str(s.items[i].k))) no[str(s.items[i].k)] = i + 1; }
    for (i = 0; i < rk.length; i += 1) by[rk[i]] = { sid: {}, last: {} };
    for (i = 0; i < d.srec.length; i += 1) {
      x = d.srec[i];
      if (x.set_id !== s.id || x.sid === '' || (x.st !== 'done' && x.st !== 'gone') || !has(by, x.k)) continue;
      by[x.k].sid[x.sid] = 1;
      if (x.st !== 'done') continue;
      kk = by[x.k].last;
      if (!has(kk, x.sid) || (x.done_at == null ? -Infinity : tms(x.done_at)) > (kk[x.sid].done_at == null ? -Infinity : tms(kk[x.sid].done_at))) kk[x.sid] = x;
    }
    for (i = 0; i < rk.length; i += 1) {
      x = by[rk[i]];
      if (!Object.keys(x.sid).length) continue;
      out.push({ k: rk[i], no: no[rk[i]], n: Object.keys(x.sid).length,
                 un: Object.keys(x.last).filter(function (q) { return x.last[q].mark === ''; }).length });
    }
    return out;
  }

  function lec_set_staff(d, a) {
    sGone(); sTabs(d);
    if (!sAdmin()) return { ok: false, err: 'forbidden' };
    var s = sFind(d, a.p_set), day = today(), sids = [], rows = [], often = [], i, j, sid, me, last, nm, kk, x, r, cnt, p, rk, lm, rc;
    if (!s) return { ok: false, err: 'none' };
    rk = sRk(s);
    function add(v) { if (sids.indexOf(v) < 0) sids.push(v); }
    for (i = 0; i < d.sprog.length; i += 1) { if (d.sprog[i].set_id === s.id) add(d.sprog[i].sid); }
    for (i = 0; i < d.stry.length; i += 1) { if (d.stry[i].set_id === s.id) add(d.stry[i].sid); }
    for (i = 0; i < d.srec.length; i += 1) { if (d.srec[i].set_id === s.id && d.srec[i].sid !== '') add(d.srec[i].sid); }
    sids.sort(cmpC);
    for (i = 0; i < sids.length; i += 1) {
      sid = sids[i];
      nm = sName(d, sid);
      last = -Infinity;
      p = sProg(d, sid, s.id);
      if (p) last = Math.max(last, tms(p.last_at));
      for (j = 0; j < d.stry.length; j += 1) { if (d.stry[j].set_id === s.id && d.stry[j].sid === sid) last = Math.max(last, tms(d.stry[j].created_at)); }
      for (j = 0; j < d.srec.length; j += 1) { if (d.srec[j].set_id === s.id && d.srec[j].sid === sid) last = Math.max(last, tms(d.srec[j].at)); }
      me = sMe(d, s, sid, day);
      if (s.kind === 'gu') {
        /* §8-252: 녹음 줄 대신 수만(x 낸 문장 · y 안 들음 · z 다시 · w 좋아요 · 고른 문장만) · 녹음 줄은 문장마다 lec_set_recs_staff */
        rc = { x: 0, y: 0, z: 0, w: 0 };
        lm = rLatestMap(d, sid, s.id);
        for (j = 0; j < rk.length; j += 1) {
          if (!has(lm, rk[j])) continue;
          r = lm[rk[j]];
          rc.x += 1;
          if (r.st === 'done' && r.mark === '') rc.y += 1;
          if (r.mark === 'again') rc.z += 1;
          if (r.mark === 'ok') rc.w += 1;
        }
        delete me.recs;
        me.rc = rc;
      }
      x = { sid: sid, sname: nm, last: isFinite(last) ? pgts(last) : null };
      x[s.kind] = me;
      rows.push(x);
    }
    if (s.kind === 'voc' || s.kind === 'gram') {
      x = [];
      for (i = 0; i < s.items.length; i += 1) {
        kk = str(s.items[i].k);
        cnt = 0;
        for (j = 0; j < d.sprog.length; j += 1) {
          p = d.sprog[j];
          if (p.set_id === s.id && isObj(sCard(p, kk)) && has(p.cards[kk], 'w')) cnt += 1;
        }
        x.push({ k: kk, w: cpLeft(s.kind === 'voc' ? s.items[i].w : s.items[i].s, 40), n: cnt, o: i });
      }
      x.sort(function (u, v) { return u.n !== v.n ? v.n - u.n : u.o - v.o; });
      x = x.slice(0, 5);
      for (i = 0; i < x.length; i += 1) { if (x[i].n > 0) often.push({ k: x[i].k, w: x[i].w, n: x[i].n }); }
    }
    return { ok: true, today: day, set: sSetOut(d, s, 'gu'), rows: rows, often: often, rk: s.kind === 'gu' ? sRkRows(d, s, rk) : [] };
  }

  /* 구문 세트 한 문장의 녹음(§8-252 · 듣기 서랍이 문장마다 부름): 학생마다 가장 새 냄 하나(sid 차례) ·
     지운 녹음 · 30일 지난 녹음은 들을 길(path) 없음 · 고른 문장이 아니면 'pick' · no = 세트 안 문장 번호 · SQL lec_set_recs_staff 와 같음 */
  function lec_set_recs_staff(d, a) {
    sGone(); sTabs(d);
    if (!sAdmin()) return { ok: false, err: 'forbidden' };
    var s = sFind(d, a.p_set), no = 0, by = {}, rows = [], i, r, x, y;
    if (!s) return { ok: false, err: 'none' };
    if (a.p_k == null || sRk(s).indexOf(a.p_k) < 0) return { ok: false, err: 'pick' };
    for (i = 0; i < s.items.length && !no; i += 1) { if (str(s.items[i].k) === a.p_k) no = i + 1; }
    for (i = 0; i < d.srec.length; i += 1) {
      r = d.srec[i];
      if (r.set_id !== s.id || r.k !== a.p_k || r.sid === '' || (r.st !== 'done' && r.st !== 'gone')) continue;
      if (!has(by, r.sid)) { by[r.sid] = r; continue; }
      x = r.done_at == null ? -Infinity : tms(r.done_at);
      y = by[r.sid].done_at == null ? -Infinity : tms(by[r.sid].done_at);
      if (x > y) by[r.sid] = r;
    }
    Object.keys(by).sort(cmpC).forEach(function (sid) {
      r = by[sid];
      rows.push({ sid: sid, sname: sName(d, sid), id: r.id, k: r.k,
                  path: r.st === 'gone' || (r.done_at != null && tms(r.done_at) < nowMs() - 30 * DAY) ? '' : r.path,
                  mime: r.mime, ms: r.ms, at: r.done_at, st: r.st, mark: r.mark, why: r.why, heard_at: r.heard_at });
    });
    return { ok: true, k: a.p_k, no: no, rows: rows };
  }

  /* 2판(11-23) lec_set_tries_staff: 한 학생 · 한 세트의 시험 · 드릴 판(새것부터 20 · 읽기만 · 서버와 같은 꼴) */
  /* §8-251 판 칸 j 의 지금 맞음(서버 lec_set_test 2판 · lec_set_tries_staff 와 같음): 마지막 고침 줄(옛 판 칸 = try_id · i ·
     v2 평가 칸 = 그 줄 id(b = 판 · ev · i = j+1 · why '' · late)) · 없으면 처음 판정 r0 · 고침 표가 없으면 r0 그대로(읽기만) */
  function sFixR(d, t, j, r0) {
    var best = null, ids = {}, i, x;
    if (!isArr(d.sfix) || !d.sfix.length) return r0;
    if (isArr(d.slog)) {
      for (i = 0; i < d.slog.length; i += 1) {
        x = d.slog[i];
        if (x.b === t.id && x.bk === 'ev' && x.i === j + 1 && (x.why === '' || x.why === 'late')) ids['#' + x.id] = 1;
      }
    }
    for (i = 0; i < d.sfix.length; i += 1) {
      x = d.sfix[i];
      if ((x.try_id === t.id && x.i === j) || (x.log_id != null && ids['#' + x.log_id])) { if (!best || x.id > best.id) best = x; }
    }
    return best ? best.ok : r0;
  }
  function lec_set_tries_staff(d, a) {
    sGone(); sTabs(d);
    if (!sAdmin()) return { ok: false, err: 'forbidden' };
    var s = sFind(d, a.p_set), sid = a.p_sid, p, all, tries = [], i, j, t, q, an;
    if (!s) return { ok: false, err: 'none' };
    if (sid == null || str(sid).trim() === '' || str(sid).length > 200) return { ok: false, err: 'input' };
    p = sProg(d, sid, s.id);
    all = sTries(d, sid, s.id).filter(function (x) { return x.kind === 'test' || x.kind === 'drill'; })
      .sort(function (u, v) { return (tms(v.created_at) - tms(u.created_at)) || cmpC(u.id, v.id); });
    for (i = 0; i < all.length && i < 20; i += 1) {
      t = all[i];
      q = [];
      for (j = 0; j < t.qs.length; j += 1) {
        an = t.ans[j];
        q.push({ p: str(t.qs[j].p), a: str(t.qs[j].a), f: str(t.qs[j].f), pt: str(t.qs[j].pt),
                 v: isObj(an) ? an.v : null, r: sFixR(d, t, j, isObj(an) ? an.r : null) });   /* §8-251 r = 마지막 고침 줄 · 없으면 처음 판정 */
      }
      tries.push({ id: t.id, kind: t.kind, day: t.day, at: t.created_at, done_at: t.done_at, n: t.n, got: t.got, sc: t.sc, drawn: !!t.drawn, q: q });
    }
    return { ok: true, sid: sid, set: { id: s.id, kind: s.kind, title: s.title, n: s.n, test_n: s.test_n == null ? null : s.test_n },
             prog: p ? { f1: p.f1 == null ? null : p.f1, best: p.best, last_sc: p.last_sc == null ? null : p.last_sc, tn: p.tn, pass_at: p.pass_at || null } : null,
             tries: tries, total: all.length };
  }

  /* 선생님 종이 «쌓인 오답 시험»: 반 하나에 낸 단어 · 문법 세트(숨김 · 앞날 뺌)에서 학생마다 z 가 있는 카드 · 읽기만(서버와 같음) */
  function lec_set_wrong_staff(d, a) {
    sGone(); sTabs(d);
    if (!sAdmin()) return { ok: false, err: 'forbidden' };
    var X = L(), cls = sp(a.p_cls), day = today(), by = {}, sids = [], rows = [], i, j, q, s, p, it, c, sid, nm, best, list, ro = {}, hand;
    if (cls === '' || cls === '*') return { ok: false, err: 'cls' };
    roster(d).forEach(function (r) { if ((r.cls || []).indexOf(cls) >= 0) ro[r.skey] = r.cls; });
    for (i = 0; i < d.set.length; i += 1) {
      s = d.set[i];
      if ((s.kind !== 'voc' && s.kind !== 'gram') || s.hidden || str(s.posted_on) > day || !isArr(s.class_ids)) continue;
      hand = s.box_id == null && s.class_ids.indexOf(cls) >= 0;
      if (!hand && !(fdOn() && (s.class_ids.indexOf(cls) >= 0 || sSids(s).some(function (x) { return has(ro, x); })))) continue;
      for (j = 0; j < d.sprog.length; j += 1) {
        p = d.sprog[j];
        if (p.set_id !== s.id) continue;
        if (!hand && !(has(ro, p.sid) && sOpen(s, ro[p.sid], p.sid))) continue;   /* FD1: 폴더 세트의 줄은 이 반 학생에게 보이는 것만 */
        for (q = 0; q < s.items.length; q += 1) {
          it = s.items[q];
          c = sCard(p, str(it.k));
          if (!isObj(c) || str(c.z) === '') continue;
          if (!has(by, p.sid)) { by[p.sid] = []; sids.push(p.sid); }
          by[p.sid].push({ zz: str(c.z), on: s.posted_on, cr: tms(s.created_at), o: q, q: {
            k: str(it.k), s: s.id, kd: s.kind, t: s.title,
            f: s.kind === 'voc' ? 'w' : (X.setOpts(it.s) ? 'c' : 'r'),
            q: s.kind === 'voc' ? str(it.m) : str(it.s),
            a: s.kind === 'voc' ? str(it.w) : str(it.a),
            pt: s.kind === 'voc' ? '' : str(it.p),
            z: str(c.z) } });
        }
      }
    }
    sids.sort(cmpC);
    for (i = 0; i < sids.length; i += 1) {
      sid = sids[i];
      nm = null; best = -Infinity;
      for (j = 0; j < d.key.length; j += 1) {
        if (d.key[j].sid === sid && (nm === null || tms(d.key[j].last_at) > best)) { nm = d.key[j].sname; best = tms(d.key[j].last_at); }
      }
      if (nm == null) nm = sid.indexOf('|') >= 0 ? sid.slice(sid.indexOf('|') + 1) : sid;
      list = by[sid];
      list.sort(function (x, y) {
        if (x.zz !== y.zz) return x.zz < y.zz ? -1 : 1;
        if (x.on !== y.on) return x.on < y.on ? 1 : -1;
        if (x.cr !== y.cr) return y.cr - x.cr;
        return x.o - y.o;
      });
      rows.push({ sid: sid, sname: nm, n: list.length, items: list.map(function (x) { return x.q; }) });
    }
    return { ok: true, today: day, cls: cls, rows: rows };
  }

  function lec_rec_mark(d, a) {
    sGone(); sTabs(d);
    if (!sAdmin()) return { ok: false, err: 'forbidden' };
    var r = null, i, m = a.p_mark, y = a.p_why;
    if (m == null || (m !== '' && m !== 'ok' && m !== 'again')) return { ok: false, err: 'mark' };
    if (y == null || y < 0 || y > 4 || (m === 'ok' && y !== 0)) return { ok: false, err: 'input' };
    for (i = 0; i < d.srec.length; i += 1) {
      if (d.srec[i].id === a.p_id && (d.srec[i].st === 'done' || d.srec[i].st === 'gone')) r = d.srec[i];
    }
    if (!r) return { ok: false, err: 'none' };
    r.mark = m; r.why = y; r.heard_by = m === '' ? '' : 'Benjamin'; r.heard_at = m === '' ? null : sNow();
    return { ok: true, mark: m, why: y };
  }

  function lec_rec_expired(d) {
    sGone(); sTabs(d);
    if (!sAdmin()) return { ok: false, err: 'forbidden' };
    var t = nowMs(), list;
    list = d.srec.filter(function (x) {
      return x.st === 'old' ||
        (x.st === 'wait' && tms(x.exp_at) < t - 10 * MINUTE) ||
        (x.st === 'done' && x.done_at != null && tms(x.done_at) < t - 30 * DAY) ||
        ((x.st === 'wait' || x.st === 'done') && !sFind(d, x.set_id));
    });
    list.sort(function (u, v) { return tms(u.at) - tms(v.at); });
    /* f = 파일이 저장 곳에 아직 있음(lec__rec_has) · false 면 지울 파일 없이 줄만 정리 */
    return { ok: true, items: list.slice(0, 500).map(function (x) { return { id: x.id, path: x.path, f: rHas(d, x.path) }; }) };
  }
  /* lec__rec_has: 빈 이름 = 없음 */
  function rHas(d, path) {
    return typeof path === 'string' && path !== '' && has(d.recobj, path);
  }

  function lec_rec_gone(d, a) {
    sGone(); sTabs(d);
    if (!sAdmin()) return { ok: false, err: 'forbidden' };
    var ids = c2ArrArg(a.p_ids, 'uuid', 'p_ids'), n = 0, keep = 0, i, x;
    if (ids == null || ids.length > 1000) return { ok: false, err: 'input' };
    /* 파일이 아직 남은 줄은 그대로(지우기가 조용히 빈손이었던 것 · 다음 정리에서 다시) */
    for (i = 0; i < d.srec.length; i += 1) {
      x = d.srec[i];
      if (ids.indexOf(x.id) >= 0 && (x.st === 'old' || x.st === 'wait' || x.st === 'done') && rHas(d, x.path)) keep += 1;
    }
    d.srec = d.srec.filter(function (y) {
      if (ids.indexOf(y.id) >= 0 && (y.st === 'old' || y.st === 'wait' || y.sid === '' || !sFind(d, y.set_id)) && !rHas(d, y.path)) {
        n += 1;
        return false;
      }
      return true;
    });
    for (i = 0; i < d.srec.length; i += 1) {
      if (ids.indexOf(d.srec[i].id) >= 0 && d.srec[i].st === 'done' && !rHas(d, d.srec[i].path)) { d.srec[i].st = 'gone'; n += 1; }
    }
    return { ok: true, n: n, keep: keep };
  }

  /* ---------------------------------------------------------- 이름 옮김 · 동의 지움(트리거 lec__set_move · lec__set_gone) */

  function s1Move(d, oldSid, newSid) {
    var i;
    if (oldSid == null || newSid == null || oldSid === newSid || oldSid === '' || newSid === '') return;
    sTabs(d);
    d.sprog = d.sprog.filter(function (x) { return !(x.sid === oldSid && sProg(d, newSid, x.set_id)); });
    for (i = 0; i < d.sprog.length; i += 1) { if (d.sprog[i].sid === oldSid) d.sprog[i].sid = newSid; }
    for (i = 0; i < d.stry.length; i += 1) { if (d.stry[i].sid === oldSid) d.stry[i].sid = newSid; }
    for (i = 0; i < d.srec.length; i += 1) { if (d.srec[i].sid === oldSid) d.srec[i].sid = newSid; }
    v2Move(d, oldSid, newSid);   /* 트리거 lec__v2_mv(아래 V2-1 절) */
    fTab(d).concat(d.set).forEach(function (x) {   /* FD1 lec__fold_move: 고른 학생 열쇠도 새 이름으로 */
      if (!isArr(x.sids) || x.sids.indexOf(oldSid) < 0) return;
      x.sids = x.sids.indexOf(newSid) >= 0 ? x.sids.filter(function (y) { return y !== oldSid; }) : x.sids.map(function (y) { return y === oldSid ? newSid : y; });
    });
  }
  function s1Gone(d, sid) {
    var i, x;
    sTabs(d);
    v2Drop(d, sid);   /* 트리거 lec__v2_gone(아래 V2-1 절) */
    d.sprog = d.sprog.filter(function (y) { return y.sid !== sid; });
    d.stry = d.stry.filter(function (y) { return y.sid !== sid; });
    d.srec = d.srec.filter(function (y) { return !(y.sid === sid && y.st === 'gone'); });
    for (i = 0; i < d.srec.length; i += 1) {
      x = d.srec[i];
      if (x.sid !== sid) continue;
      if (x.st === 'wait' || x.st === 'done') x.st = 'old';
      x.sid = '';
    }
  }
  /* move() 앞뒤(lec__move: 열쇠 sid 바꿈 → 동의 줄 옮김 또는 옛 줄 지움 · 트리거가 그때마다 부름) */
  function s1Before(d, oldSid, newSid) {
    var i, key = false;
    for (i = 0; i < (d.key || []).length; i += 1) { if (d.key[i].sid === oldSid) key = true; }
    return { key: key, oc: !!findConsent(d, oldSid), nc: !!findConsent(d, newSid) };
  }
  function s1After(d, oldSid, newSid, b) {
    if (!b) return;
    if (b.key || (b.oc && !b.nc)) famMove(d, oldSid, newSid);   /* 트리거 lec__cheer_mv(아래 GM1 절) */
    if (b.oc && b.nc) famMove(d, oldSid, null);   /* 트리거 lec__cheer_gone */
    if (b.key) s1Move(d, oldSid, newSid);
    if (b.oc) { if (b.nc) s1Gone(d, oldSid); else s1Move(d, oldSid, newSid); }
  }

  /* ---------------------------------------------------------- 녹음 저장 곳(Storage 버킷 lec-rec 흉내) */

  /* 소리 만들기: 8 kHz · 16비트 · 1.2초 · 높이는 path 로 정함(바깥 파일 0) */
  /* o = {ms, seg}(RX1 말하기 녹음만 · recUrl 이 줌): 길이 = 그 줄의 ms · 말한 구간에서만 소리 남(건너뛰기 · 자리 옮기기 시험용) · 안 주면 예전 그대로 */
  function tone(path, o) {
    var s = str(path), h = 0, i, sr = 8000, n = o ? Math.max(1600, Math.min(46000, +o.ms || 1200) * 8) : 9600, f, v, env, parts, j, g;
    function u16(x) { return String.fromCharCode(x & 255, (x >>> 8) & 255); }
    function u32(x) { return String.fromCharCode(x & 255, (x >>> 8) & 255, (x >>> 16) & 255, (x >>> 24) & 255); }
    for (i = 0; i < s.length; i += 1) h = (h * 31 + s.charCodeAt(i)) % 1000;
    f = 330 + h * 0.5;
    parts = ['RIFF' + u32(36 + n * 2) + 'WAVE' + 'fmt ' + u32(16) + u16(1) + u16(1) + u32(sr) + u32(sr * 2) + u16(2) + u16(16) +
             'data' + u32(n * 2)];
    for (i = 0; i < n; i += 1) {
      env = Math.min(1, i / 400, (n - i) / 400);
      if (o && isArr(o.seg) && o.seg.length) {
        for (g = 0, j = 0; j < o.seg.length; j += 1) g = Math.max(g, Math.min(1, (i - o.seg[j][0] * 8) / 200, (o.seg[j][1] * 8 - i) / 200));
        env = Math.min(env, g);
      }
      v = Math.round(Math.sin(2 * Math.PI * f * i / sr) * 8000 * env);
      if (v < 0) v += 65536;
      parts.push(u16(v));
    }
    return 'data:audio/wav;base64,' + w.btoa(parts.join(''));
  }
  function rBucket() { if (RECFAIL || NOSET || OLD) throw httpErr(400, '404', 'Bucket not found'); }

  /* ---------------------------------------------------------- 시연 자료(한 번만) */

  function s1Ensure(d) {
    if (!d || d.s1 === 1) return false;
    var X = w.Lec;
    if (!X || typeof X.setKeys !== 'function' || typeof X.uuid !== 'function') return false;
    var BD = 's1002|이바다', SB = 's1004|최새봄', i, c, p, k, cards, kn, d1 = dayStr(-1), d2 = dayStr(-2), d3 = dayStr(-3);
    sTabs(d);
    var W = ('abandon 버리다|accurate 정확한|achieve 이루다|adapt 적응하다|affect 영향을 주다|ancient 고대의|annual 해마다의|' +
             'anxious 불안한|appreciate 고마워하다|approach 다가가다|assume 가정하다|attempt 시도하다|available 이용할 수 있는|' +
             'avoid 피하다|behavior 행동|benefit 이익|capable 할 수 있는|challenge 도전|compare 비교하다|complex 복잡한|' +
             'concern 걱정|consider 고려하다|contain 담고 있다|contribute 기여하다|convince 설득하다|crucial 아주 중요한|' +
             'decline 줄어들다|define 정의하다|demand 요구하다|depend 의존하다|determine 결정하다|efficient 효율적인|' +
             'encourage 격려하다|enormous 거대한|environment 환경|essential 꼭 필요한|evidence 증거|expand 넓히다|' +
             'familiar 익숙한|flexible 유연한|generate 만들어 내다|identify 확인하다').split('|');
    /* 예문(SP1 12-29 · 지어낸 문장 · 앞 12개만 = 예문이 있는 줄과 없는 줄을 다 보임) · ' / ' 앞 영어 · 뒤 우리말 */
    var EX = ('The crew had to {abandon} the sinking ship. / 선원들은 가라앉는 배를 버려야 했다.|This old clock is still {accurate}. / 이 오래된 시계는 지금도 정확하다.|' +
              'She worked hard to {achieve} her goal. / 그녀는 목표를 이루려고 열심히 노력했다.|Birds {adapt} quickly to cold weather. / 새들은 추운 날씨에 빨리 적응한다.|' +
              'Lack of sleep can {affect} your memory. / 잠이 모자라면 기억력에 영향을 줄 수 있다.|We visited an {ancient} temple on the hill. / 우리는 언덕 위의 고대 사원을 찾아갔다.|' +
              'The town holds its {annual} festival in May. / 그 마을은 해마다 여는 축제를 5월에 연다.|He felt {anxious} before the interview. / 그는 면접을 앞두고 불안했다.|' +
              'I really {appreciate} your help. / 도와주셔서 정말 고맙습니다.|A small boat slowly {approached} the island. / 작은 배 한 척이 천천히 섬에 다가갔다.|' +
              'Do not {assume} that everyone agrees. / 모두가 같은 생각이라고 가정하지 마라.|They will {attempt} to climb the mountain. / 그들은 그 산에 오르려고 시도할 것이다.').split('|');
    var voc = [];
    for (i = 0; i < W.length; i += 1) {
      c = W[i].indexOf(' ');
      voc.push({ n: String(18 + Math.floor(i / 6)), w: W[i].slice(0, c), m: W[i].slice(c + 1) });
      if (EX[i]) voc[i].ex = EX[i].replace(' / ', '\n');
    }
    var gu = [
      { n: '1', e: 'Reading every day / makes your vocabulary richer.', t: '날마다 읽으면 어휘가 풍부해진다.', p: '동명사 주어 · 5형식' },
      { n: '2', e: 'The book / that I borrowed yesterday / is very interesting.', t: '내가 어제 빌린 책은 아주 재미있다.', p: '관계대명사 that' },
      { n: '3', e: 'It is important / to keep a promise.', t: '약속을 지키는 것은 중요하다.', p: '가주어 it · 진주어 to부정사' },
      { n: '4', e: 'She was so tired / that she fell asleep early.', t: '그녀는 너무 피곤해서 일찍 잠들었다.', p: 'so 형용사 that' },
      { n: '5', e: 'Not only did he help us, / but he also gave us advice.', t: '그는 우리를 도왔을 뿐 아니라 조언도 해 주었다.', p: '부정어 도치' },
      { n: '6', e: 'If I had more time, / I would learn to play the guitar.', t: '시간이 더 있다면 기타 치는 법을 배울 텐데.', p: '가정법 과거' },
      { n: '7', e: 'The more you practice, / the easier it becomes.', t: '연습할수록 더 쉬워진다.', p: 'the 비교급, the 비교급' },
      { n: '8', e: 'Having finished his homework, / he went out to play.', t: '숙제를 끝낸 뒤 그는 놀러 나갔다.', p: '완료 분사구문' }
    ];
    var gram = [
      { n: '1', s: 'The girl (sitting / sat) on the bench is my sister.', a: 'sitting', x: '소녀가 앉아 있는 것이므로 능동의 현재분사', p: '현재분사' },
      { n: '2', s: 'I had my bike (repair / repaired) yesterday.', a: 'repaired', x: '자전거는 고쳐지는 것이므로 과거분사', p: '사역동사 have' },
      { n: '3', s: 'The news was very (surprising / surprised).', a: 'surprising', x: '소식이 놀라움을 주므로 현재분사', p: '감정 분사' },
      { n: '4', s: 'Each of the students (has / have) a laptop.', a: 'has', x: 'each of 뒤 복수 명사가 와도 단수 취급', p: '수일치' },
      { n: '5', s: 'The number of tourists (is / are) increasing.', a: 'is', x: 'the number of 는 단수 취급', p: '수일치' },
      { n: '6', s: 'Neither he nor I (was / were) ready.', a: 'was', x: '동사는 가까운 주어 I 에 맞춤', p: '상관접속사 수일치' },
      { n: '7', s: 'A lot of the money (is / are) gone.', a: 'is', x: 'a lot of 뒤 셀 수 없는 명사 money 에 맞춤', p: '수일치' },
      { n: '8', s: 'This is a letter [writing] in English.', a: 'written', x: '편지는 쓰이는 것이므로 과거분사', p: '과거분사' },
      { n: '9', s: 'I was [exciting] about the trip.', a: 'excited', x: '내가 신나는 감정을 느끼므로 과거분사', p: '감정 분사' },
      { n: '10', s: 'The books on the desk [is] mine.', a: 'are', x: '주어는 복수 books', p: '수일치' },
      { n: '11', s: 'Everyone in my class [are] kind.', a: 'is', x: 'everyone 은 단수 취급', p: '수일치' },
      { n: '12', s: '[Seeing] from the hill, the town looks beautiful.', a: 'Seen', x: '마을이 보이는 것이므로 과거분사로 시작', p: '분사구문' }
    ];
    function mk(id, kind, title, items, off, hh, pick) {
      var ks = X.setKeys([], items, kind), t = pgts(atMs(off, hh, 0));
      d.set = d.set.filter(function (x) { return x.id !== id; });
      d.set.push({ id: id, kind: kind, title: title, class_ids: ['c-g1a'], posted_on: dayStr(off), hidden: false, items: ks, n: ks.length,
                   pick: pick, rec_n: kind === 'gu' ? RECN : null, made_by: 'Benjamin', created_at: t, updated_at: t });
    }
    mk(S1ID.SV, 'voc', '고1 11월 모의 18~24번', voc, -2, 21, []);
    mk(S1ID.SG, 'gu', '11월 주요 구문', gu, -1, 21, ['k1', 'k2']);
    mk(S1ID.SR, 'gram', '분사 · 수일치 드릴', gram, -1, 22, []);
    function prog(sid, setId, o) {
      var t = pgts(atMs(-1, 20, 30)), q = { sid: sid, set_id: setId, cards: {}, kn: [], tn: 0, f1: null, last_sc: null, best: 0,
            pass_at: null, sv_day: null, sv_n: 0, first_at: pgts(atMs(-2, 20, 0)), last_at: t }, x;
      for (x in o) { if (has(o, x)) q[x] = o[x]; }
      d.sprog = d.sprog.filter(function (y) { return !(y.sid === sid && y.set_id === setId); });
      d.sprog.push(q);
    }
    /* 이바다 단어: tn 2 · f1 74 · kn k1~k35 · k1~k20 외움 · k36~k39 어제 쌓인 오답 */
    cards = {}; kn = [];
    for (i = 1; i <= 42; i += 1) {
      k = 'k' + i;
      if (i <= 20) cards[k] = { s: 1, d: [d2, d1], t: d1 };
      else if (i <= 35) cards[k] = { s: 1, d: [d2], t: d2 };
      else if (i <= 39) cards[k] = { s: 1, w: 1, z: d1 };
      else cards[k] = { s: 1 };
      if (i <= 35) kn.push(k);
    }
    prog(BD, S1ID.SV, { cards: cards, kn: kn, tn: 2, f1: 74, last_sc: 15, best: 83 });
    /* 이바다 구문: 따라 말하기 k1~k5 */
    cards = {};
    for (i = 1; i <= 5; i += 1) cards['k' + i] = { s: 1, g: 1 };
    prog(BD, S1ID.SG, { cards: cards, sv_day: d1, sv_n: 1 });
    /* 이바다 문법: 어제 드릴 10/12 · k3 · k9 쌓인 오답 */
    cards = {};
    for (i = 1; i <= 12; i += 1) cards['k' + i] = i === 3 || i === 9 ? { w: 1, z: d1 } : { d: [d1], t: d1 };
    prog(BD, S1ID.SR, { cards: cards, tn: 1, f1: 83, last_sc: 10, best: 83 });
    /* 최새봄 단어: 통과(tn 1 · f1 93 · kn 40) · k41 k42 쌓인 오답 */
    cards = {}; kn = [];
    for (i = 1; i <= 42; i += 1) {
      k = 'k' + i;
      if (i <= 40) { cards[k] = { s: 1, d: [d3, d1], t: d1 }; kn.push(k); } else cards[k] = { s: 1, w: 1, z: d1 };
    }
    prog(SB, S1ID.SV, { cards: cards, kn: kn, tn: 1, f1: 93, last_sc: 40, best: 95, pass_at: pgts(atMs(-1, 19, 40)) });
    /* 최새봄 구문: k1 k2 말함 */
    prog(SB, S1ID.SG, { cards: { k1: { s: 1, g: 1 }, k2: { s: 1, g: 1 } }, sv_day: d1, sv_n: 1 });
    /* 녹음 넷: 이바다 k1 낸 것(안 들음) · k2 다시(끊어 읽기) / 최새봄 k1 좋아요 · k2 낸 것(안 들음) */
    function rec(id, n, sid, k2, off, hh, mm, mark, why) {
      var path = S1ID.SG + '/5e72' + pad(String(n), 28) + '.webm', at = atMs(off, hh, mm);
      d.srec = d.srec.filter(function (x) { return x.id !== id; });
      d.srec.push({ id: id, sid: sid, set_id: S1ID.SG, k: k2, path: path, mime: 'audio/webm', bytes: 28000 + n * 1000, ms: 4000 + n * 300,
                    st: 'done', exp_at: pgts(at + 10 * MINUTE), at: pgts(at), done_at: pgts(at + MINUTE), mark: mark, why: why,
                    heard_by: mark ? 'Benjamin' : '', heard_at: mark ? pgts(atMs(off, hh + 1, mm)) : null });
      d.recobj[path] = { size: 28000 + n * 1000, mime: 'audio/webm', at: pgts(at) };
    }
    rec(S1ID.R1, 1, BD, 'k1', -1, 21, 20, '', 0);
    rec(S1ID.R2, 2, BD, 'k2', -1, 21, 24, 'again', 1);
    rec(S1ID.R3, 3, SB, 'k1', -1, 20, 10, 'ok', 0);
    rec(S1ID.R4, 4, SB, 'k2', -1, 20, 14, '', 0);
    d.s1 = 1;
    return true;
  }

  IMPL.lec_set_home = lec_set_home;
  IMPL.lec_set_items = lec_set_items;
  IMPL.lec_set_card = lec_set_card;
  IMPL.lec_set_test = lec_set_test;
  IMPL.lec_set_due = lec_set_due;
  IMPL.lec_set_ans = lec_set_ans;
  IMPL.lec_rec_begin = lec_rec_begin;
  IMPL.lec_rec_done = lec_rec_done;
  IMPL.lec_rec_slot = lec_rec_slot;
  IMPL.lec_set_more = lec_set_more;   /* 2판(11-23) */
  SIG.lec_set_more = { p_key: 'text', p_from: 'int' };
  SIG.lec_set_tries_staff = { p_set: 'uuid', p_sid: 'text' };
  STAFF.lec_set_tries_staff = lec_set_tries_staff;
  SIG.lec_set_home = { p_key: 'text' };
  SIG.lec_set_items = { p_key: 'text', p_set: 'uuid' };
  SIG.lec_set_card = { p_key: 'text', p_set: 'uuid', p_marks: 'json' };
  SIG.lec_set_test = { p_key: 'text', p_set: 'uuid' };
  SIG.lec_set_due = { p_key: 'text' };
  SIG.lec_set_ans = { p_key: 'text', p_try: 'uuid', p_i: 'int', p_v: 'text' };
  SIG.lec_rec_begin = { p_key: 'text', p_set: 'uuid', p_k: 'text', p_mime: 'text', p_bytes: 'int', p_ms: 'int' };
  SIG.lec_rec_done = { p_key: 'text', p_id: 'uuid' };
  SIG.lec_rec_slot = { p_name: 'text' };
  SIG.lec_set_is_admin = {};
  SIG.lec_set_list_staff = {};
  SIG.lec_set_get = { p_set: 'uuid' };
  SIG.lec_set_put = { p_id: 'uuid', p_kind: 'text', p_title: 'text', p_cls: 'textarr', p_on: 'date', p_items: 'json', p_pick: 'intarr' };
  SIG.lec_set_hide = { p_set: 'uuid', p_hidden: 'bool' };
  SIG.lec_set_testn = { p_set: 'uuid', p_n: 'int' };
  SIG.lec_set_recn = { p_set: 'uuid', p_n: 'int' };             /* §8-252 */
  SIG.lec_set_pass = { p_set: 'uuid', p_pc: 'int', p_t: 'int' };   /* SP1 12-29 */
  SIG.lec_set_recs_staff = { p_set: 'uuid', p_k: 'text' };
  SIG.lec_set_del = { p_set: 'uuid' };
  SIG.lec_set_staff = { p_set: 'uuid' };
  SIG.lec_set_wrong_staff = { p_cls: 'text' };
  SIG.lec_rec_mark = { p_id: 'uuid', p_mark: 'text', p_why: 'int' };
  SIG.lec_rec_expired = {};
  SIG.lec_rec_gone = { p_ids: 'uuidarr' };
  STAFF.lec_set_is_admin = lec_set_is_admin;
  STAFF.lec_set_list_staff = lec_set_list_staff;
  STAFF.lec_set_get = lec_set_get;
  STAFF.lec_set_put = lec_set_put;
  STAFF.lec_set_hide = lec_set_hide;
  STAFF.lec_set_testn = lec_set_testn;
  STAFF.lec_set_recn = lec_set_recn;
  STAFF.lec_set_pass = lec_set_pass;
  STAFF.lec_set_recs_staff = lec_set_recs_staff;
  STAFF.lec_set_del = lec_set_del;
  STAFF.lec_set_staff = lec_set_staff;
  STAFF.lec_set_wrong_staff = lec_set_wrong_staff;
  STAFF.lec_rec_mark = lec_rec_mark;
  STAFF.lec_rec_expired = lec_rec_expired;
  STAFF.lec_rec_gone = lec_rec_gone;

  /* 녹음 듣기(관리자 · 서명 주소 흉내 = 소리 data URL) · 없는 파일 · 지운 줄('') · 관리자 아님 = 거절 */
  staff.recUrl = function (path) {
    return withDb(function (d) {
      rBucket();
      sTabs(d);
      if (!sAdmin()) throw httpErr(400, 'not_found', 'Object not found');
      if (typeof path !== 'string' || path === '' || !has(d.recobj, path)) throw httpErr(400, 'not_found', 'Object not found');
      return tone(path, rxRow(d, path));
    });
  };
  /* 녹음 파일 지우기(관리자 · 지운 것 [{name}] · 관리자 아님 = [](행 보안)) */
  staff.recDel = function (paths) {
    return withDb(function (d) {
      var out = [], i, p;
      rBucket();
      sTabs(d);
      if (!sAdmin()) return out;
      paths = isArr(paths) ? paths : [];
      for (i = 0; i < paths.length; i += 1) {
        p = paths[i];
        if (typeof p === 'string' && has(d.recobj, p)) { delete d.recobj[p]; out.push({ name: p }); }
      }
      return out;
    });
  };
  /* 학생 녹음 올리기(Storage POST 흉내): 버킷 · 꼴 · 크기 · 열린 표(lec_rec_slot) · 덮어쓰기 없음 */
  w.LecMock.recPut = function (path, size, mime) {
    return withDb(function (d) {
      rBucket();
      sTabs(d);
      if (R_TYPES.indexOf(mime) < 0) throw httpErr(415, 'invalid_mime_type', 'mime type ' + mime + ' is not supported');
      if (!(size >= 0) || size > 1048576) throw httpErr(413, 'EntityTooLarge', 'The object exceeded the maximum allowed size');
      if (!rSlot(d, path)) throw httpErr(403, 'Unauthorized', 'new row violates row-level security policy');
      if (has(d.recobj, path)) throw httpErr(409, 'Duplicate', 'The resource already exists');
      d.recobj[path] = { size: size, mime: mime, at: sNow() };
      return { Key: 'lec-rec/' + path };
    });
  };
  /* ======================================================= V2-1 (11-20) 세트 학습 v2 저장 · 채점 바탕
     class-setup.sql V2-1 절(lec_v2_cfg · lec_set_run · lec_set_log · lec_v2_box)과 같은 규칙 · 둘이 다르면 SQL 이 기준.
     표: d.v2cfg(스위치 · lim) · d.srun(v2 연습 판) · d.slog(답 한 줄) · d.sbox(폰 보관함 남은 줄) · d.v2bn(부름 묶음 번호)
     다른 점: 판 씨앗(seed)은 PG hashtext 가 아니라 FNV 32 비트(같은 학생 · 세트 · 판 번호면 늘 같음은 같음)
     시험용 손잡이(연습 화면에서만):
       ?nov2=1 또는 LecMock.noV2(true) = v2 함수가 없는 서버(404 PGRST202) · ?v2=eval,log = 처음 한 번 그 스위치를 켬 ·
       LecMock.v2Cfg({eval: true, lim: 3000}) = 스위치 바꿈 · LecMock.v2Dump() = v2 표 사본 · LecMock.callLog(true) = 부름 기록(true = 비움)
       window.__lecLoseResp = «서버는 저장했는데 응답만 잃음»(저장한 뒤 504) · window.__lec503 = 저장 전에 503
         (둘 다 true = 늘 · 수 N = 다음 N 번 · {함수 이름: true | N} = 그 함수만)
       window.__lecSrvOff = 서버 시각 − 폰 시각(ms · 폰 시계가 틀린 것 흉내 · 처음 0) */
  var NOV2 = false;
  try { NOV2 = /[?&]nov2=1(&|$)/.test(w.location.search); } catch (e) { NOV2 = false; }
  var V2URL = null;
  try { V2URL = (/[?&]v2=([a-z,]*)(&|$)/.exec(w.location.search) || [])[1] || null; } catch (e) { V2URL = null; }
  var V2SW = ['log', 'eval', 'spell', 'guw', 'gram', 'review'];
  var V2_UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/;
  var V2_DAY = /^[0-9]{4}-[0-9]{2}-[0-9]{2}$/;
  var V2CALLS = [];

  function v2Gone() { if (NOV2 || NOSET || OLD) throw httpErr(404, 'PGRST202', 'Could not find the function'); }
  function v2Tabs(d) {
    var a = ['srun', 'slog', 'sbox'], i;
    sTabs(d);
    for (i = 0; i < a.length; i += 1) { if (!isArr(d[a[i]])) d[a[i]] = []; }
    if (!isObj(d.v2cfg)) d.v2cfg = { log: false, 'eval': false, spell: false, guw: false, gram: false, review: false, lim: 3000 };
    if (V2URL !== null) {
      for (i = 0; i < V2SW.length; i += 1) { if ((',' + V2URL + ',').indexOf(',' + V2SW[i] + ',') >= 0) d.v2cfg[V2SW[i]] = true; }
      V2URL = null;
    }
    if (V3RONQ !== undefined) { d.v2cfg.review_on = V3RONQ; V3RONQ = undefined; save(d); }   /* V2-3 ?revon= 켠 날(한 번 넣고 저장) */
    if (typeof d.v2bn !== 'number') d.v2bn = 0;
    return d;
  }
  /* lec__v2_sw */
  function v2Sw(d) {
    var o = {}, i;
    for (i = 0; i < V2SW.length; i += 1) o[V2SW[i]] = d.v2cfg[V2SW[i]] === true;
    return o;
  }
  /* jsonb ->> 글(없으면 null) */
  function pgTxt(v) {
    if (v === null || v === undefined) return null;
    if (typeof v === 'string') return v;
    if (typeof v === 'number' || typeof v === 'boolean') return String(v);
    return pgText(v);
  }
  /* lec__v2_num */
  function v2Num(v, max) {
    var t = pgTxt(v);
    if (t !== null && /^[0-9]{1,15}$/.test(t)) return Math.min(+t, max);
    return null;
  }
  /* lec__v2_row: 폰이 보낸 한 줄 → 고른 칸만 · 꼴이 틀리면 null */
  function v2Row(e) {
    var id, b, i, s, v, n, st;
    if (!isObj(e)) return null;
    id = str(pgTxt(e.id));
    b = str(pgTxt(e.b));
    i = v2Num(e.i, 100000);
    if (!/^[0-9a-f]{32}$/.test(id) || !V2_UUID.test(b) || !(i >= 1 && i <= 1000)) return null;
    s = str(pgTxt(e.s));
    v = typeof e.v === 'string' || typeof e.v === 'number' ? str(pgTxt(e.v)) : '';
    n = v2Num(e.n, 100000);
    st = str(pgTxt(e.st));
    return {
      id: id, b: b, i: i, n: n !== null && n >= 1 && n <= 1000 ? n : null, s: V2_UUID.test(s) ? s : null,
      k: typeof e.k === 'string' ? cpLeft(e.k, 20) : '', f: typeof e.f === 'string' ? cpLeft(e.f, 4) : '',
      v: cpLeft(v, 400), lg: cps(v) > 400, h: e.h === true || e.h === 1,
      ms: v2Num(e.ms, 3600000), nx: v2Num(e.nx, 600000), om: v2Num(e.om, 600000),
      pr: typeof e.pr === 'boolean' ? e.pr : null, ago: v2Num(e.ago, 1209600000) || 0,
      pt: v2Num(e.pt, 999999999999999), st: V2_DAY.test(st) ? st : ''
    };
  }
  /* lec__v2_ta: 답한 때(ms) = 받은 때 − ago(0~14일) · 판 연 때보다 앞이면 판 연 때 */
  function v2Ta(ago, bo) {
    var t = nowMs() - Math.min(Math.max(+ago || 0, 0), 1209600000);
    return bo == null || !isFinite(bo) ? t : Math.max(t, bo);
  }
  /* lec__v2_last: 카드에 적힌 가장 늦은 날 */
  function v2Last(c) {
    var o = '', a = [], i;
    if (!isObj(c)) return '';
    if (isArr(c.d)) a = a.concat(c.d);
    if (isArr(c.y)) a = a.concat(c.y);
    a.push(c.t, c.z);
    for (i = 0; i < a.length; i += 1) {
      if (typeof a[i] === 'string' && V2_DAY.test(a[i]) && a[i] > o) o = a[i];
    }
    return o;
  }
  /* lec__v2_mk */
  function v2Mk(c, ok, src, v1, day) {
    var r = L().setMark(c, ok, src, day);
    if (v1 && src === 'say') r.v = 1;
    return r;
  }
  function v2Log(d, id) {
    var i;
    for (i = 0; i < d.slog.length; i += 1) { if (d.slog[i].id === id) return d.slog[i]; }
    return null;
  }
  /* 반영 차례(판 연 때 · 판 · 순번 · id) */
  function v2Cmp(a, b) {
    if (a.bo !== b.bo) return a.bo < b.bo ? -1 : 1;
    if (a.b !== b.b) return a.b < b.b ? -1 : 1;
    if (a.i !== b.i) return a.i - b.i;
    if (a.id !== b.id) return a.id < b.id ? -1 : 1;
    return 0;
  }
  /* 한 판 안 줄 차례(순번 · ago 큰 것 먼저 · id) */
  function v2RowOrd(x, y) {
    if (x.i !== y.i) return x.i - y.i;
    if (x.ago !== y.ago) return y.ago - x.ago;
    return x.id < y.id ? -1 : (x.id > y.id ? 1 : 0);
  }
  /* lec__v2_apply */
  function v2Apply(d, id) {
    var r = v2Log(d, id), p, c, cs, i;
    if (!r || r.done || r.why !== '' || r.set_id == null || r.k === '' || r.src === '') return 'skip';
    p = sProgMake(d, r.sid, r.set_id);
    c = sCard(p, r.k);
    if (v2Last(c) > r.day) { r.late = true; r.why = 'late'; return 'late'; }
    cs = d.slog.filter(function (x) {
      return x.sid === r.sid && x.set_id === r.set_id && x.k === r.k && x.day === r.day && x.done && v2Cmp(x, r) > 0;
    }).sort(v2Cmp);
    if (cs.length) c = cs[0].c0;
    r.done = true;
    r.c0 = c === undefined ? null : clone(c);
    c = v2Mk(c, r.ok, r.src, r.v1, r.day);
    for (i = 0; i < cs.length; i += 1) {
      cs[i].c0 = clone(c);
      c = v2Mk(c, cs[i].ok, cs[i].src, cs[i].v1, cs[i].day);
    }
    p.cards = clone(p.cards || {});
    p.cards[r.k] = c;
    p.last_at = sNow();
    return 'ok';
  }
  function v2Put(d, o) {
    if (v2Log(d, o.id)) return false;
    o.at = nowMs();
    o.bn = d.v2bn;
    o.done = false;
    o.late = false;
    o.c0 = null;
    d.slog.push(o);
    return true;
  }
  /* lec__v2_ev: 평가 판 빈 칸만 채우기 · 채점은 lec_set_ans 와 같음 */
  function v2Ev(d, sid, cl, tryId, rows) {
    var X = L(), t = null, i, e, vi, ta, v, why, r, q, kk, p, was, n = 0, s, kn, bo, now;
    var o2 = null;   /* V2-5 */
    for (i = 0; i < d.stry.length; i += 1) {
      if (d.stry[i].id === tryId && d.stry[i].sid === sid && (d.stry[i].kind === 'test' || d.stry[i].kind === 'drill')) t = d.stry[i];
    }
    if (!t) return 0;
    was = t.done_at == null;
    bo = tms(t.created_at);
    rows = (rows || []).filter(function (x) { return x.b === tryId; }).sort(v2RowOrd);
    for (i = 0; i < rows.length; i += 1) {
      e = rows[i];
      vi = e.i - 1;
      ta = v2Ta(e.ago, bo);
      v = e.v;
      why = '';
      r = null;
      o2 = null;   /* V2-5 */
      q = vi < t.n ? t.qs[vi] : null;
      if (!q || sp(v) === '') why = 'gone';
      else if (isObj(t.ans[vi]) || t.done_at != null) why = 'done';
      else {
        r = q.f === 'c' ? X.setNorm(v) === X.setNorm(q.a) : X.setMatch(v, q.a);
        r = !!r && cps(v) <= 200;
        /* V2-5: 쓰기 답이 틀렸으면 켜진 인정 답 */
        if (!r && (q.f === 'w' || q.f === 'r')) {
          o2 = v5Id(d, t.set_id, str(q.k), t.kind === 'test' ? 'voc' : 'gram', v);
          r = o2 !== null;
        }
      }
      kk = q ? str(q.k) : '';
      if (!v2Put(d, { id: e.id, sid: sid, cl: cl, b: t.id, bk: 'ev', i: vi + 1, n: null, set_id: t.set_id, k: kk, f: q ? str(q.f) : '',
                      v: v, h: e.h, ms: e.ms, nx: e.nx, om: e.om, pr: e.pr, sr: r, ok: !!r, src: t.kind, v1: false, ago: e.ago,
                      ta: ta, day: L().isoDay(ta), pt: e.pt, st: e.st, bo: bo, why: why })) continue;
      if (why !== '') continue;
      if (o2 !== null) v5G(d, o2, e.id);   /* V2-5: 채점 때 인정 답으로 맞음 표시 */
      now = sNow();
      t.ans[vi] = { v: v, r: r, at: pgts(ta) };
      t.got += 1;
      if (r) t.sc += 1;
      t.done_at = t.got >= t.n ? now : null;
      if (t.kind === 'test') {
        p = sProg(d, sid, t.set_id);
        if (p) {
          if (r) { if (p.kn.indexOf(kk) < 0) p.kn.push(kk); }
          else p.kn = p.kn.filter(function (x) { return x !== kk; });
          p.last_at = now;
        }
      }
      v2Apply(d, e.id);
      n += 1;
    }
    if (was && t.done_at != null) {
      s = sFind(d, t.set_id);
      p = sProg(d, sid, t.set_id);
      if (p && s) {
        kn = sKnN(p, sKeys(s));
        if (p.f1 == null) p.f1 = Math.floor((t.sc * 100) / t.n);
        p.last_sc = t.sc;
        p.best = Math.max(p.best, t.kind === 'test' && !t.drawn ? Math.floor((kn * 100) / Math.max(s.n, 1)) : Math.floor((t.sc * 100) / t.n));
        if (p.pass_at == null && (t.kind === 'test' && !t.drawn ? kn >= X.setNeed(s.n, s.pass_pc) : t.sc >= X.setNeed(t.n, s.pass_pc))) p.pass_at = sNow();
      }
    }
    return n;
  }
  /* 꼴 검사(lec__v2_row) → {ok: [고른 줄], bad: [id]} */
  function v2Split(rows) {
    var ok = [], bad = [], i, r, e;
    for (i = 0; i < rows.length; i += 1) {
      e = rows[i];
      r = v2Row(e);
      if (!r) { if (isObj(e) && typeof e.id === 'string') bad.push(cpLeft(e.id, 40)); }
      else ok.push(r);
    }
    return { ok: ok, bad: bad };
  }
  function v2Got(d, sid, ok) {
    var ids = ok.map(function (x) { return x.id; });
    return d.slog.filter(function (x) { return x.sid === sid && ids.indexOf(x.id) >= 0; }).map(function (x) { return x.id; });
  }
  /* lec__v2_take */
  function v2Take(d, sid, cl, tryId, rows) {
    var sp2;
    if (!isArr(rows)) return { ok: false, err: 'input' };
    if (rows.length > 300 || octets(pgText(rows)) > 262144) return { ok: false, err: 'input' };
    d.v2bn += 1;
    sp2 = v2Split(rows);
    sp2.ok = sp2.ok.filter(function (x) { return x.b === tryId; });
    v2Ev(d, sid, cl, tryId, sp2.ok);
    return { ok: true, got: v2Got(d, sid, sp2.ok), bad: sp2.bad };
  }
  /* lec__v2_head */
  function v2Head(rn) {
    return { b: rn.id, md: rn.md, no: rn.no, seed: rn.seed, last: rn.last_i, today: today(), ts: nowMs(), bo: tms(rn.created_at) };
  }
  /* 판 씨앗(FNV-1a 32 비트 · 부호 있는 정수) */
  function v2Seed(s) {
    var t = unescape(encodeURIComponent(str(s))), h = -2128831035, i;
    for (i = 0; i < t.length; i += 1) {
      h ^= t.charCodeAt(i);
      h = (h + (h << 1) + (h << 4) + (h << 7) + (h << 8) + (h << 24)) | 0;
    }
    return h;
  }
  function v2Merge(a, b) {
    var o = clone(a), k;
    for (k in b) { if (has(b, k)) o[k] = b[k]; }
    return o;
  }
  function v2Run(d, sid, pred) {
    var best = null, i, x;
    for (i = 0; i < d.srun.length; i += 1) {
      x = d.srun[i];
      if (x.sid !== sid || !pred(x)) continue;
      if (!best || tms(x.created_at) >= tms(best.created_at)) best = x;
    }
    return best;
  }
  function v2Empty(o) { var k; for (k in o) { if (has(o, k)) return false; } return true; }
  function v2NewRun(d, sid, setId, md, no, qs, seed) {
    var rn = { id: L().uuid(), sid: sid, set_id: setId, md: md, no: no, day: today(), n: qs.length, qs: qs, seed: seed, shut: {},
               last_i: 0, end_n: null, created_at: sNow() };
    d.srun.push(rn);
    return rn;
  }
  /* 구문 쓰기 · 단어 쓰기 «뜻 여럿»(class-api.js 순수 함수 = SQL 과 같은 셈) */
  function v2Sent(v, ans) { return typeof L().setSentV2 === 'function' ? L().setSentV2(v, ans) : false; }
  function v2Spell(v, items, k) { return typeof L().setSpellV2 === 'function' ? L().setSpellV2(v, items, k) : false; }

  /* ---------------------------------------------------------- V2-1 학생 함수 */

  function lec_set_home_v2(d, a) {
    v2Gone();
    var r = lec_set_home(d, { p_key: a.p_key }), k, n, age, i, o;
    if (!isObj(r) || r.ok !== true) return r;
    v2Tabs(d);
    k = findKey(d, a.p_key);
    if (isObj(a.p_box)) {
      n = v2Num(a.p_box.n, 1000000);
      age = v2Num(a.p_box.age, 31536000000);
      d.sbox = d.sbox.filter(function (x) { return x.sid !== k.sid; });
      if ((n || 0) > 0) d.sbox.push({ sid: k.sid, n: n, age: age || 0, at: sNow() });
    }
    i = isObj(r.due) && r.due.n != null ? r.due.n : 0;
    o = { v2: v2Sw(d), ts: nowMs(), todo: v2Sw(d)['eval'] && v2Sw(d).review ? v3Sum(d, k.sid, k.cls) : { n: i } };   /* V2-3 오늘 볼 것 */
    if (v2Sw(d)['eval'] && v2Sw(d).guw) o.gw = v3Gw(d, k.sid, r.sets);   /* 11-23 구문 써 보기 진도(켰을 때만 · 끄면 그대로) */
    return v2Merge(r, o);
  }

  function lec_set_open_v2(d, a) {
    v2Gone(); v2Tabs(d);
    var X = L(), k, rn, r, day = today(), no, cnt, rows = [], qs, q = [], i, j, s, p, it, c, x, o;
    if (!v2Sw(d)['eval']) return { ok: false, err: 'off' };
    k = findKey(d, a.p_key);
    if (!k) return { ok: false, err: 'key' };
    if (!agreed(d, k.sid)) return { ok: false, err: 'consent' };
    if (a.p_md !== 'mem' && a.p_md !== 'due' && ['spell', 'guw', 'gram', 'review'].indexOf(a.p_md) < 0) return { ok: false, err: 'input' };   /* V2-3 */
    if (['spell', 'guw', 'gram', 'review'].indexOf(a.p_md) >= 0) return v3Open3(d, k, a.p_set, a.p_md);   /* V2-3 새 판 = v3Open3 */
    if (a.p_md === 'mem') {
      r = lec_set_items(d, { p_key: a.p_key, p_set: a.p_set });
      if (!isObj(r) || r.ok !== true) return r;
      rn = v2Run(d, k.sid, function (y) { return y.set_id === a.p_set && y.md === 'mem' && y.day === day && y.end_n == null && v2Empty(y.shut); });
      if (!rn) {
        no = 0;
        for (i = 0; i < d.srun.length; i += 1) {
          x = d.srun[i];
          if (x.sid === k.sid && x.set_id === a.p_set && x.md === 'mem') no = Math.max(no, x.no);
        }
        no += 1;
        rn = v2NewRun(d, k.sid, a.p_set, 'mem', no, [], v2Seed(k.sid + '|' + a.p_set + '|' + no));
      }
      o = v5Map(d, a.p_set);   /* V2-5: 켜진 인정 답(있을 때만) */
      if (!v2Empty(o)) r.ok2 = o;
      return v2Merge(r, v2Head(rn));
    }
    rn = v2Run(d, k.sid, function (y) { return y.md === 'due' && y.day === day && y.end_n == null && v2Empty(y.shut); });
    if (!rn) {
      cnt = d.srun.filter(function (y) { return y.sid === k.sid && y.md === 'due' && y.day === day; }).length;
      if (cnt >= 10) return { ok: false, err: 'limit' };
      for (i = 0; i < d.set.length; i += 1) {
        s = d.set[i];
        if ((s.kind !== 'voc' && s.kind !== 'gram') || !sOpen(s, k.cls, k.sid) || sBusy(d, k.sid, s.id)) continue;
        p = sProg(d, k.sid, s.id);
        if (!p) continue;
        for (j = 0; j < s.items.length; j += 1) {
          it = s.items[j];
          c = sCard(p, str(it.k));
          if (!X.setDueOn(c, day)) continue;
          rows.push({ zz: str(c.z), on: s.posted_on, cr: tms(s.created_at), o: j,
                      q: { k: str(it.k), s: s.id, f: s.kind === 'voc' ? 'w' : (X.setOpts(it.s) ? 'c' : 'r') } });
        }
      }
      rows.sort(function (m1, m2) {
        if (m1.zz !== m2.zz) return m1.zz < m2.zz ? -1 : 1;
        if (m1.on !== m2.on) return m1.on < m2.on ? 1 : -1;
        if (m1.cr !== m2.cr) return m2.cr - m1.cr;
        return m1.o - m2.o;
      });
      qs = rows.slice(0, 20).map(function (y) { return y.q; });
      if (!qs.length) return { ok: true, b: null, n: 0, q: [], today: day };
      no = d.srun.filter(function (y) { return y.sid === k.sid && y.md === 'due'; }).length + 1;
      rn = v2NewRun(d, k.sid, null, 'due', no, qs, v2Seed(k.sid + '||' + no));
    }
    for (i = 0; i < rn.qs.length; i += 1) {
      x = rn.qs[i];
      s = sFind(d, x.s);
      if (!s || !sOpen(s, k.cls, k.sid) || sBusy(d, k.sid, s.id) || has(rn.shut, s.id)) continue;
      it = null;
      for (j = 0; j < s.items.length; j += 1) { if (str(s.items[j].k) === x.k) { it = s.items[j]; break; } }
      if (!it) continue;
      o = s.kind === 'voc' ? null : X.setOpts(it.s);
      q.push({ s: s.id, k: x.k, kd: s.kind, t: s.title, f: x.f,
               p: s.kind === 'voc' ? str(it.m) : str(it.s), o: o,
               a: s.kind === 'voc' ? str(it.w) : str(it.a), x: s.kind === 'voc' ? '' : str(it.x),
               pt: s.kind === 'voc' ? '' : str(it.p) });
    }
    q = v5Q(d, q);   /* V2-5: 쓰기 문항에 켜진 인정 답 a2(있을 때만) */
    return v2Merge({ ok: true, n: q.length, q: q, title: '쌓인 오답' }, v2Head(rn));
  }

  function lec_set_log_v2(d, a) {
    v2Gone(); v2Tabs(d);
    var X = L(), k, rows = a.p_rows, cl, lim, sp2, bs = [], i, j, b, rn, tr, rws, e, s, it, q, ta, why, sr, okr, src, v1, f, v,
        setId, nw = [], news, lday = null, lcnt = 0, sets = [], me = {}, mi, mn, bo, x;
    var o2 = null, pu;   /* V2-5 */
    var lk, ls;   /* 11-23 검수 고침: 판 없는 줄의 세트 → 지금 문항 열쇠 */
    k = findKey(d, a.p_key);
    if (!k) return { ok: false, err: 'key' };
    if (!agreed(d, k.sid)) return { ok: false, err: 'consent' };
    if (!isArr(rows)) return { ok: false, err: 'input' };
    if (rows.length > 100 || octets(pgText(rows)) > 61440) return { ok: false, err: 'input' };
    cl = isArr(k.cls) && k.cls.length && k.cls[0] != null ? str(k.cls[0]) : '';
    lim = typeof d.v2cfg.lim === 'number' ? d.v2cfg.lim : 3000;
    d.v2bn += 1;
    /* 1) 꼴 검사 */
    sp2 = v2Split(rows);
    for (i = 0; i < sp2.ok.length; i += 1) { if (bs.indexOf(sp2.ok[i].b) < 0) bs.push(sp2.ok[i].b); }
    /* 2) 판마다 */
    for (j = 0; j < bs.length; j += 1) {
      b = bs[j];
      rws = sp2.ok.filter(function (y) { return y.b === b; });
      rn = null;
      for (i = 0; i < d.srun.length; i += 1) { if (d.srun[i].id === b && d.srun[i].sid === k.sid) rn = d.srun[i]; }
      if (!rn) {
        tr = null;
        for (i = 0; i < d.stry.length; i += 1) {
          x = d.stry[i];
          if (x.id === b && x.sid === k.sid && (x.kind === 'test' || x.kind === 'drill')) tr = x;
        }
        if (tr) v2Ev(d, k.sid, cl, b, rws);
        else {
          /* 11-23 검수 고침(SQL 과 같음): 넣는 줄 = 둘 가운데 하나 · 아니면 넣지 않고 bad · 세트마다 문항을 한 번만 풂
             ① k 를 댔으면 s 가 이 학생이 볼 수 있는 세트(sOpen) · k 가 그 세트 문항에 지금 있는 열쇠(운영 열쇠는 늘 k + 숫자 = 꼴을 따로 안 봄)
             ② k 가 빈 칸(옛 시험 · 드릴 · 쌓인 오답 판 = 폰에 열쇠 없음 · log 기록)이고 s 가 비었거나 볼 수 있는 세트 */
          lk = {};
          for (i = 0; i < rws.length; i += 1) {
            e = rws[i];
            if (e.s == null || has(lk, e.s)) continue;
            ls = sFind(d, e.s);
            lk[e.s] = null;
            if (ls && sOpen(ls, k.cls, k.sid)) {
              lk[e.s] = {};
              (isArr(ls.items) ? ls.items : []).forEach(function (y) { if (isObj(y) && typeof y.k === 'string') lk[e.s][y.k] = true; });
            }
          }
          for (i = 0; i < rws.length; i += 1) {
            e = rws[i];
            if (str(e.k) === '' ? (e.s != null && !lk[e.s])
                                : (e.s == null || !lk[e.s] || !has(lk[e.s], e.k))) { sp2.bad.push(e.id); continue; }
            ta = v2Ta(e.ago, null);
            v2Put(d, { id: e.id, sid: k.sid, cl: cl, b: b, bk: 'log', i: e.i, n: e.n, set_id: e.s, k: e.k, f: e.f, v: e.v, h: e.h,
                       ms: e.ms, nx: e.nx, om: e.om, pr: e.pr, sr: null, ok: false, src: '', v1: false, ago: e.ago, ta: ta,
                       day: L().isoDay(ta), pt: e.pt, st: e.st, bo: ta, why: 'log' });
          }
        }
        continue;
      }
      s = rn.md === 'mem' ? sFind(d, rn.set_id) : null;
      bo = tms(rn.created_at);
      rws.sort(v2RowOrd);
      for (i = 0; i < rws.length; i += 1) {
        e = rws[i];
        ta = v2Ta(e.ago, bo);
        why = ''; sr = null; okr = false; src = ''; v1 = false; it = null; f = e.f; v = e.v;
        if (rn.md === 'mem') {
          setId = rn.set_id;
          if (!s || !sOpen(s, k.cls, k.sid) || s.kind === 'gram') why = 'gone';
          else {
            it = sItem(s, e.k);
            if (!it) why = 'gone';
            else if (f === 'k' && (v === '0' || v === '1' || (s.kind === 'gu' && v === '2'))) {
              okr = v === '1' || v === '2';
              sr = okr;
              v1 = v === '2';
              src = s.kind === 'voc' ? 'card' : 'say';
            } else if (f === 'sp' && s.kind === 'voc') {
              sr = !e.lg && v2Spell(v, s.items, e.k);
              okr = sr && !e.h;
              src = 'card';
            } else if (f === 'se' && s.kind === 'gu') {
              sr = !e.lg && v2Sent(v, it.e);
              okr = sr && !e.h;
              src = 'say';
            } else why = 'gone';
          }
        } else if (rn.md !== 'due') {   /* V2-3 새 판(spell · guw · gram · review) 채점 = v3Judge 한 곳 */
          q = v3Judge(d, rn, k.cls, e);
          setId = q.s; why = q.why; f = q.f; sr = q.sr; okr = q.ok; src = q.src;
          if (why === '') s = sFind(d, setId);   /* V2-35 아래 V2-5 인정 답(sp · se · r)이 세트 종류(s.kind)를 읽음 · 이 판 줄의 세트로 */
        } else {
          setId = e.s;
          q = null;
          for (mi = 0; mi < rn.qs.length; mi += 1) {
            if (e.s !== null && rn.qs[mi].s === e.s && rn.qs[mi].k === e.k) { q = rn.qs[mi]; break; }
          }
          if (!q) why = 'gone';
          else {
            s = sFind(d, setId);
            if (!s || !sOpen(s, k.cls, k.sid)) why = 'gone';
            else {
              it = sItem(s, e.k);
              if (!it) why = 'gone';
              else {
                f = q.f;
                sr = f === 'c' ? X.setNorm(v) === X.setNorm(it.a) : X.setMatch(v, s.kind === 'voc' ? it.w : it.a);
                sr = !!sr && !e.lg && sp(v) !== '';
                okr = sr && !e.h;
                src = 'due';
              }
            }
          }
        }
        /* V2-5: 쓰기 답(sp · se · w · r)이 틀렸으면 켜진 인정 답(400자 넘는 답 빼고) */
        o2 = null;
        if (why === '' && sr === false && (f === 'sp' || f === 'se' || f === 'w' || f === 'r') && !e.lg) {
          o2 = v5Id(d, setId, e.k, s.kind, v);
          if (o2 !== null) { sr = true; okr = !e.h; }
        }
        /* 평가를 연 세트(닫은 뒤 답 · 지금 열린 시험 · 드릴) = 기록만 */
        if (why === '' && setId != null && ((has(rn.shut, setId) && ta >= tms(rn.shut[setId])) || sBusy(d, k.sid, setId))) why = 'shut';
        pu = v2Put(d, { id: e.id, sid: k.sid, cl: cl, b: rn.id, bk: rn.md, i: e.i, n: e.n, set_id: setId, k: e.k, f: str(f), v: v, h: e.h,
                       ms: e.ms, nx: e.nx, om: e.om, pr: e.pr, sr: sr, ok: okr, src: src, v1: v1, ago: e.ago, ta: ta,
                       day: L().isoDay(ta), pt: e.pt, st: e.st, bo: bo, why: why });   /* V2-5: pu */
        if (pu && o2 !== null) v5G(d, o2, e.id);   /* V2-5: 채점 때 인정 답으로 맞음 표시 */
        if (pu && why === '') nw.push(e.id);
      }
      mi = 0;
      mn = null;
      for (i = 0; i < rws.length; i += 1) {
        mi = Math.max(mi, rws[i].i);
        if (rws[i].n != null) mn = mn == null ? rws[i].n : Math.max(mn, rws[i].n);
      }
      rn.last_i = Math.max(rn.last_i, mi);
      if (mn != null) rn.end_n = rn.end_n == null ? mn : Math.max(rn.end_n, mn);
    }
    /* 3) 새 줄만 (판 연 때 · 판 · 순번) 차례로 카드에 반영 · 하루 반영 한도 */
    news = d.slog.filter(function (y) { return nw.indexOf(y.id) >= 0; }).sort(v2Cmp);
    for (i = 0; i < news.length; i += 1) {
      x = news[i];
      if (lday !== x.day) {
        lcnt = d.slog.filter(function (y) { return y.day === x.day && y.sid === k.sid && y.done && ['mem', 'due', 'spell', 'guw', 'gram', 'review'].indexOf(y.bk) >= 0; }).length;   /* V2-3 */
        lday = x.day;
      }
      if (lcnt >= lim) x.why = 'lim';
      else if (v2Apply(d, x.id) === 'ok') {
        lcnt += 1;
        if (sets.indexOf(x.set_id) < 0) sets.push(x.set_id);
      }
    }
    /* 4) 답(바른 답 0) */
    for (i = 0; i < sets.length; i += 1) {
      s = sFind(d, sets[i]);
      if (s) me[s.id] = sMe(d, s, k.sid, today());
    }
    return { ok: true, got: v2Got(d, k.sid, sp2.ok), bad: sp2.bad, me: me, due: sDueN(d, k.sid, k.cls, today()) };
  }
  function sItem(s, k) {
    var i;
    for (i = 0; i < s.items.length; i += 1) { if (str(s.items[i].k) === k) return s.items[i]; }
    return null;
  }

  function lec_set_test_v2(d, a) {
    v2Gone(); v2Tabs(d);
    var r, k, t = null, i, x, at, sv = [], lo = dayStr(-14), out;
    if (!v2Sw(d)['eval']) return { ok: false, err: 'off' };
    r = lec_set_test(d, { p_key: a.p_key, p_set: a.p_set });
    if (!isObj(r) || r.ok !== true) return r;
    k = findKey(d, a.p_key);
    for (i = 0; i < d.stry.length; i += 1) { if (d.stry[i].id === r['try']) t = d.stry[i]; }
    at = sNow();
    for (i = 0; i < d.srun.length; i += 1) {
      x = d.srun[i];
      if (x.sid !== k.sid || !(x.day >= lo) || has(x.shut, a.p_set)) continue;
      if (x.set_id === a.p_set || ((x.md === 'due' || x.md === 'review') && x.qs.some(function (y) { return y.s === a.p_set; }))) x.shut[a.p_set] = at;   /* V2-3 오늘 볼 것 판도 */
    }
    for (i = 0; i < t.ans.length; i += 1) { if (isObj(t.ans[i])) sv.push({ i: i, v: str(t.ans[i].v) }); }
    out = clone(r);
    delete out.done;
    out.sv = sv;
    out.ts = nowMs();
    out.bo = tms(t.created_at);
    return out;
  }

  function v2Try(d, sid, id) {
    var i, t;
    for (i = 0; i < d.stry.length; i += 1) {
      t = d.stry[i];
      if (t.id === id && t.sid === sid && (t.kind === 'test' || t.kind === 'drill')) return t;
    }
    return null;
  }
  function v2Cl(k) { return isArr(k.cls) && k.cls.length && k.cls[0] != null ? str(k.cls[0]) : ''; }

  function lec_set_save_v2(d, a) {
    v2Gone(); v2Tabs(d);
    var st = sStart(d, a.p_key), k, t, r;
    if (st.e) return st.e;
    k = st.k;
    t = v2Try(d, k.sid, a.p_try);
    if (!t) return { ok: false, err: 'try' };
    r = v2Take(d, k.sid, v2Cl(k), a.p_try, a.p_rows);
    if (r.ok !== true) return r;
    return v2Merge(r, { left: t.n - t.got, done: t.done_at != null });
  }

  function lec_set_send_v2(d, a) {
    v2Gone(); v2Tabs(d);
    var st = sStart(d, a.p_key), k, t, r, s, miss = [], i;
    if (st.e) return st.e;
    k = st.k;
    t = v2Try(d, k.sid, a.p_try);
    if (!t) return { ok: false, err: 'try' };
    r = v2Take(d, k.sid, v2Cl(k), a.p_try, a.p_rows);
    if (r.ok !== true) return r;
    if (t.done_at == null) {
      for (i = 0; i < t.ans.length; i += 1) { if (!isObj(t.ans[i])) miss.push(i); }
      return v2Merge(r, { done: false, left: t.n - t.got, miss: miss });
    }
    s = sFind(d, t.set_id);
    return v2Merge(r, { done: true, end: sEnd(d, t, k.sid, k.cls), ans: sView(t, {}).done,
                        me: s ? sMe(d, s, k.sid, today()) : null, due: sDueN(d, k.sid, k.cls, today()) });
  }

  /* ======================================================= V2-3 (11-20) 세트 학습 v2 학습 흐름(다시 보기 일정 · 오늘 볼 것 · 새 연습 판)
     class-setup.sql V2-3 절(lec__v2_* 속 함수 열다섯)과 같은 규칙 · 둘이 다르면 SQL 이 기준 · 사례표 _check/class_v3_cases.json
     새 RPC 이름 없음: V2-1 의 lec_set_home_v2(todo) · lec_set_open_v2(spell · guw · gram · review) · lec_set_log_v2(새 판 채점) ·
       lec_set_test_v2(오늘 볼 것 판도 닫음)를 넓힘(그 자리마다 V2-3 꼬리표)
     다른 점: 일정 칸 고친 시각 t 가 '5' 꼴 글자면 앱(examMerge)처럼 수로 읽음(SQL 은 0 · 히즈북스는 늘 수로 씀) · 판 씨앗 FNV(문항 차례는 같음)
     손잡이: ?dayoff=N 또는 LecMock.dayOff(N) = 폰 · 서버 «지금»을 N 일 옮김(window.__lecNow · 0 = 돌려놓음) ·
       window.__lecSrvOff(서버만 옮김 · V2-1) · LecMock.v3 = 셈 함수(plan · enorm · grade · exams · examOf · todo · pan · sum · 시험용)
     켠 날(review_on · SQL lec_v2_cfg 칸 + 트리거 lec__v2_revon 흉내): 다시 보기를 마지막으로 켠 날 · 그 앞 일정 날은 볼 날 아님(놓친 날도 그 뒤만) ·
       LecMock.v2Cfg 로 review 가 끔 → 켬이 되면 오늘 · 끄면 그대로 · 비면 자르지 않음 · ?revon=YYYY-MM-DD 또는 LecMock.v3.revOn(날 | null) 로 정함 ·
       ?v2=review(처음 불러올 때 켬)는 날을 적지 않음(칸 빔 = 예전 그대로) */
  var V3KO = { voc: 1, gu: 2, gram: 3 };
  var V3OFF = 0, V3BASE = null, V3HOOK = false;
  var V3RONQ;   /* ?revon= 값(undefined = 없음 · null = 칸 비움 · 날 글) · v2Tabs 가 한 번 넣음 */
  try {
    (function (m) { if (m) V3RONQ = m[1] === '' ? null : m[1]; })(/[?&]revon=([0-9-]{0,10})(&|$)/.exec(w.location.search));
  } catch (e) { V3RONQ = undefined; }

  /* 날짜 글 ↔ 날 수 */
  function v3N(s) { var p = str(s).split('-'); return Math.round(Date.UTC(+p[0], +p[1] - 1, +p[2]) / 86400000); }
  function v3Add(s, n) { return L().addDays(s, n); }
  /* lec__date: 'YYYY-MM-DD' 이고 2000~2100 · 있는 날이면 그대로 · 아니면 null */
  function v3Ld(s) {
    var p, t;
    if (typeof s !== 'string' || !V2_DAY.test(s)) return null;
    p = s.split('-');
    if (+p[0] < 2000 || +p[0] > 2100) return null;
    t = new Date(Date.UTC(+p[0], +p[1] - 1, +p[2]));
    return t.getUTCMonth() + 1 === +p[1] && t.getUTCDate() === +p[2] ? s : null;
  }
  function v3Min(a, b) { return a == null ? b : (b == null ? a : (b < a ? b : a)); }
  function v3Max(a, b) { return a == null ? b : (b == null ? a : (b > a ? b : a)); }
  /* lec__v2_first: 카드에 적힌 가장 이른 날 */
  function v3First(c) {
    var o = '', a = [], i;
    if (!isObj(c)) return '';
    if (isArr(c.d)) a = a.concat(c.d);
    if (isArr(c.y)) a = a.concat(c.y);
    a.push(c.t, c.z);
    for (i = 0; i < a.length; i += 1) {
      if (typeof a[i] === 'string' && V2_DAY.test(a[i]) && (o === '' || a[i] < o)) o = a[i];
    }
    return o;
  }
  /* lec__v2_enorm: 일정 날짜 칸 → 'YYYY-MM-DD' · 아니면 null(앱 examNorm) */
  function v3Enorm(v) {
    var t = typeof v === 'string' || typeof v === 'number' ? String(v) : (isArr(v) ? pgText(v) : '');
    return L().isoOf(t) || null;
  }
  /* lec__v2_grade: 반 줄 {g, ig, s, is, cn} → 학년(앱 stuGrade) */
  function v3Grade(me) {
    if (!isObj(me)) return '';
    return str(L().stuGrade({ grade: me.g, school: me.s, intake: { grade: me.ig, school: me.is } }, { name: me.cn }));
  }
  /* lec__v2_exams: lec__sched 답 → [{cid, k, g, e, end}](학년 예외가 끝나지 않았으면 그것 → 학교 일정 → 지난 학년 예외 → 지난 학교 일정) */
  function v3Exams(sc, day) {
    var X = L(), m = X.examMerge(isObj(sc) ? sc.rows : null), out = [], me = isObj(sc) && isArr(sc.me) ? sc.me : [], i, r, k, g, rg, rs,
        gd, ge, sd, se, pd, pe;
    if (!m) return out;
    for (i = 0; i < me.length; i += 1) {
      r = me[i];
      if (!isObj(r)) continue;
      k = X.schoolKey(X.stuSchool({ school: r.s, intake: { school: r.is } }));
      if (!k) continue;
      g = v3Grade(r);
      rg = g !== '' && has(m.eg, k + '|' + g) ? m.eg[k + '|' + g] : null;
      rs = has(m.es, k) ? m.es[k] : null;
      gd = isObj(rg) && !X.truthy(rg.del) ? v3Enorm(rg.date) : null;
      ge = gd ? v3Max(gd, v3Enorm(rg.end) || gd) : null;
      sd = isObj(rs) && !X.truthy(rs.del) ? v3Enorm(rs.date) : null;
      se = sd ? v3Max(sd, v3Enorm(rs.end) || sd) : null;
      if (gd && ge >= day) { pd = gd; pe = ge; } else if (sd && se >= day) { pd = sd; pe = se; } else if (gd) { pd = gd; pe = ge; } else { pd = sd; pe = se; }
      if (pd) out.push({ cid: typeof r.cid === 'string' || typeof r.cid === 'number' ? String(r.cid) : null, k: k, g: g, e: pd, end: pe });
    }
    return out;
  }
  /* lec__v2_ex: 이 학생의 학교 시험(본앱 일정 = schedOf 한 번) */
  function v3Ex(d, sid) { return v3Exams(schedOf(d, sid), today()); }
  /* lec__v2_exam_of: 세트 하나의 시험(공개일 on · 세트 반 cls) → {e, end} · 없으면 null */
  function v3ExamOf(ex, on, cls, day) {
    var c = isArr(ex) ? ex : [], mine, w2;
    cls = isArr(cls) ? cls : [];
    mine = c.filter(function (x) { return x.cid != null && cls.indexOf(x.cid) >= 0; });
    w2 = (mine.length ? mine : c).filter(function (x) { return on >= v3Add(x.e, -70) && on <= v3Add(x.end, -1); });
    if (!w2.length) return null;
    w2.sort(function (a, b) {
      var fa = a.e > day, fb = b.e > day;
      if (fa !== fb) return fa ? -1 : 1;
      if (a.e !== b.e) return fa ? (a.e < b.e ? -1 : 1) : (a.e > b.e ? -1 : 1);
      return a.end > b.end ? -1 : (a.end < b.end ? 1 : 0);
    });
    return { e: w2[0].e, end: w2[0].end };
  }
  /* lec__v2_plan: 다시 볼 날(f 처음 배운 날 · e 시험 날 · r 처음 배운 차례(0부터) · n 그 수) → 날짜 글 차례 · 같은 날 하나 */
  function v3Plan(f, e, r, n) {
    var R, lo, out = [], s, o = [], i;
    if (!f) return [];
    if (!e) return [v3Add(f, 1), v3Add(f, 3), v3Add(f, 7)];
    R = v3N(e) - v3N(f);
    if (R <= 0) return [];
    lo = f;
    if (R > 5) {
      lo = v3Add(f, Math.max(1, Math.floor(2 * R / 3)));
      out = [v3Add(f, Math.max(1, Math.min(Math.floor(R / 3), 7))), lo];
    }
    if (n != null && n > 0 && r != null) {
      s = v3Add(e, -6 + Math.floor(r * 5 / n));
      if (s <= lo) s = v3Add(lo, 1);
      if (s <= v3Add(e, -2)) out.push(s);
    }
    out.sort();
    for (i = 0; i < out.length; i += 1) { if (!i || out[i] !== out[i - 1]) o.push(out[i]); }
    return o;
  }
  /* 문항 한 칸의 기록 줄 날짜(지운 문항 줄 뺌) */
  function v3Days(d, sid, setId, k) {
    var lo = null, hi = null, i, x;
    for (i = 0; i < d.slog.length; i += 1) {
      x = d.slog[i];
      if (x.sid !== sid || x.set_id !== setId || x.k !== k || x.why === 'gone') continue;
      lo = v3Min(lo, x.day);
      hi = v3Max(hi, x.day);
    }
    return { lo: lo, hi: hi };
  }
  function v3Fm(s, it) { return s.kind === 'voc' ? 'sp' : (s.kind === 'gu' ? 'se' : (L().setOpts(it.s) ? 'c' : 'r')); }
  /* lec__v2_todo: 오늘 볼 것 줄 [{s, k, kd, o, gr, sk, on, cr, z, f}](차례대로 · 종류 · gr · sk · 공개일 늦은 것 · 만든 때 늦은 것 · 문항 차례) */
  /*   ron = 다시 보기를 마지막으로 켠 날(그 앞 일정 날은 볼 날 아님 · null = 자르지 않음) */
  function v3Todo(d, sid, cls, ex, day, ron) {
    var X = L(), rows = [], grp = {}, out = [], i, j, s, p, xe, e, it, k, c, lg, f, r, a, g, pl, pd, zd, gr;
    for (i = 0; i < d.set.length; i += 1) {
      s = d.set[i];
      p = sProg(d, sid, s.id);
      if (!p || !sOpen(s, cls, sid) || sBusy(d, sid, s.id)) continue;
      xe = v3ExamOf(ex, s.posted_on, s.class_ids, day);
      e = xe ? xe.e : null;
      for (j = 0; j < s.items.length; j += 1) {
        it = s.items[j];
        k = str(it.k);
        c = sCard(p, k);
        lg = v3Days(d, sid, s.id, k);
        f = v3Min(lg.lo, v3Ld(v3First(c)));
        if (f == null && isObj(c) && p.first_at != null) f = X.isoDay(p.first_at) || null;
        if (f == null) continue;
        r = { s: s, it: it, k: k, o: j + 1, c: c, f: f, ls: v3Max(lg.hi, v3Ld(v2Last(c))), e: e, cr: tms(s.created_at) };
        r.ge = e && e > day && f < e ? e : null;
        if (r.ge) (grp[r.ge] = grp[r.ge] || []).push(r);
        rows.push(r);
      }
    }
    for (g in grp) {
      if (!has(grp, g)) continue;
      a = grp[g];
      a.sort(function (x, y) {
        if (x.f !== y.f) return x.f < y.f ? -1 : 1;
        if (x.s.posted_on !== y.s.posted_on) return x.s.posted_on < y.s.posted_on ? -1 : 1;
        if (x.cr !== y.cr) return x.cr - y.cr;
        if (x.s.id !== y.s.id) return x.s.id < y.s.id ? -1 : 1;
        return x.o - y.o;
      });
      for (j = 0; j < a.length; j += 1) { a[j].r = j; a[j].n = a.length; }
    }
    for (i = 0; i < rows.length; i += 1) {
      r = rows[i];
      pl = !r.e || r.e > day ? v3Plan(r.f, r.e, r.ge ? r.r : null, r.ge ? r.n : null) : [];
      pd = null;
      for (j = 0; j < pl.length; j += 1) { if (pl[j] <= day && (r.ls == null || r.ls < pl[j]) && (ron == null || pl[j] >= ron)) { pd = pl[j]; break; } }
      zd = (r.s.kind === 'voc' || r.s.kind === 'gram') && X.setDueOn(r.c, day);
      if (pd == null && !zd) continue;
      gr = pd != null && pd < day ? 0 : (zd && !(r.e && r.e <= day) ? 1 : (pd != null ? 2 : 3));
      out.push({ s: r.s.id, k: r.k, kd: r.s.kind, o: r.o, gr: gr,
                 sk: pd != null && pd < day ? pd : (zd ? str(r.c.z) : r.f), on: r.s.posted_on, cr: r.cr, z: zd, f: v3Fm(r.s, r.it) });
    }
    out.sort(function (x, y) {
      if (x.kd !== y.kd) return V3KO[x.kd] - V3KO[y.kd];
      if (x.gr !== y.gr) return x.gr - y.gr;
      if (x.sk !== y.sk) return x.sk < y.sk ? -1 : 1;
      if (x.on !== y.on) return x.on < y.on ? 1 : -1;
      if (x.cr !== y.cr) return y.cr - x.cr;
      return x.o - y.o;
    });
    return out;
  }
  /* 켠 날(lec_v2_cfg.review_on · 꼴이 틀리거나 없으면 null) */
  function v3Ron(d) { return isObj(d.v2cfg) ? v3Ld(d.v2cfg.review_on) : null; }
  /* lec__v2_sum: 목록에 더하는 오늘 볼 것 {n, day, ex, kd} */
  function v3Sum(d, sid, cls) {
    var day = today(), ex = v3Ex(d, sid), z = v3Todo(d, sid, cls, ex, day, v3Ron(d)), kd = { voc: 0, gu: 0, gram: 0 }, sx = {}, i, s, w2;
    for (i = 0; i < z.length; i += 1) kd[z[i].kd] += 1;
    for (i = 0; i < d.set.length; i += 1) {
      s = d.set[i];
      if (!sOpen(s, cls, sid)) continue;
      w2 = v3ExamOf(ex, s.posted_on, s.class_ids, day);
      if (w2 && w2.end >= day) sx[s.id] = w2.e;
    }
    return { n: z.length, day: day, ex: sx, kd: kd };
  }
  /* lec__v2_q: 판 문항 한 칸(V2-1 쌓인 오답 판과 같은 꼴 + 구문) */
  function v3Q(s, it, f) {
    return { s: s.id, k: str(it.k), kd: s.kind, t: s.title, f: f,
             p: s.kind === 'voc' ? str(it.m) : (s.kind === 'gu' ? str(it.t) : str(it.s)),
             o: s.kind === 'gram' ? L().setOpts(it.s) : null,
             a: s.kind === 'voc' ? str(it.w) : (s.kind === 'gu' ? str(it.e) : str(it.a)),
             x: s.kind === 'gram' ? str(it.x) : '', pt: s.kind === 'voc' ? '' : str(it.p) };
  }
  /* lec__v2_pan: 판 꾸리기(세트 하나 · [{s, k, f(, z)}]) */
  function v3Pan(d, sid, s, md, day) {
    var X = L(), F = md === 'spell' ? ['sp'] : ['ar', 'se'], a = [], p, its = [], pts = {}, hp = false, nw = null, blk = [], mx = [], out = [],
        i, j, it, k, l, x, c, lg, g, q, zd;
    if (md === 'spell' || md === 'guw') {
      p = md === 'guw' ? sProg(d, sid, s.id) : null;   /* 11-23 구문: 안 쓴 문장은 따라 말한 문장(카드 g 1) 먼저 · spell 은 그대로 */
      for (i = 0; i < s.items.length; i += 1) {
        k = str(s.items[i].k);
        l = null;
        for (j = 0; j < d.slog.length; j += 1) {
          x = d.slog[j];
          if (x.sid !== sid || x.set_id !== s.id || x.k !== k || x.why === 'gone' || x.why === 'log' || F.indexOf(x.f) < 0) continue;
          if (!l || tms(x.ta) > tms(l.ta) || (tms(x.ta) === tms(l.ta) && (x.i > l.i || (x.i === l.i && x.id > l.id)))) l = x;
        }
        c = p ? sCard(p, k) : undefined;
        if (!l) a.push({ st: 1, ns: md === 'guw' && !(isObj(c) && str(c.g) === '1') ? 1 : 0, lt: null, o: i, k: k });
        else if (l.ok && (md === 'spell' || l.f === 'se')) a.push({ st: 2, ns: 0, lt: tms(l.ta), o: i, k: k });
        else a.push({ st: 0, ns: 0, lt: null, o: i, k: k });
      }
      a.sort(function (m1, m2) {
        if (m1.st !== m2.st) return m1.st - m2.st;
        if (m1.ns !== m2.ns) return m1.ns - m2.ns;
        if (m1.lt !== m2.lt) return m1.lt == null ? -1 : (m2.lt == null ? 1 : m1.lt - m2.lt);
        return m1.o - m2.o;
      });
      return a.slice(0, 20).map(function (y) { return { s: s.id, k: y.k, f: md === 'spell' ? 'sp' : 'gw' }; });
    }
    p = sProg(d, sid, s.id);
    for (i = 0; i < s.items.length; i += 1) {
      it = s.items[i];
      k = str(it.k);
      c = sCard(p, k);
      lg = v3Days(d, sid, s.id, k);
      zd = X.setDueOn(c, day);
      x = { k: k, o: i + 1, pt: str(it.p), zd: zd, zz: zd ? str(c.z) : '', ls: v3Max(lg.hi, v3Ld(v2Last(c))), seen: lg.hi != null || isObj(c),
            f: X.setOpts(it.s) ? 'c' : 'r' };
      its.push(x);
      if (!has(pts, x.pt)) pts[x.pt] = { po: x.o, lrn: false };
      pts[x.pt].lrn = pts[x.pt].lrn || x.seen;
      if (x.pt !== '') hp = true;
    }
    if (hp) {
      for (g in pts) { if (has(pts, g) && !pts[g].lrn && (nw === null || pts[g].po < pts[nw].po)) nw = g; }
    }
    if (nw !== null) blk = its.filter(function (y) { return y.pt === nw; }).slice(0, 8);
    if (!blk.length) {
      for (g in pts) {
        if (!has(pts, g) || (hp && !pts[g].lrn)) continue;
        q = its.filter(function (y) { return y.pt === g; });
        q.sort(function (m1, m2) {
          if (m1.zd !== m2.zd) return m1.zd ? -1 : 1;
          if (m1.zz !== m2.zz) return m1.zz < m2.zz ? -1 : 1;
          if (m1.seen !== m2.seen) return m1.seen ? 1 : -1;
          if (m1.ls !== m2.ls) return m1.ls == null ? -1 : (m2.ls == null ? 1 : (m1.ls < m2.ls ? -1 : 1));
          return m1.o - m2.o;
        });
        for (j = 0; j < q.length; j += 1) mx.push({ rk: j, po: pts[g].po, x: q[j] });
      }
      mx.sort(function (m1, m2) { return m1.rk - m2.rk || m1.po - m2.po || m1.x.o - m2.x.o; });
      blk = mx.slice(0, 20).map(function (y) { return y.x; });
    }
    for (i = 0; i < blk.length; i += 1) {
      x = { s: s.id, k: blk[i].k, f: blk[i].f };
      if (blk[i].zd) x.z = true;
      out.push(x);
    }
    return out;
  }
  /* 11-23 lec__v2_open3 'gu'(구문 써 보기만): 이 판 밖에 남은 따라 말한 안 쓴 문장(sl) · 아직 안 따라 말한 문장(ul · 판 안도) · 따라 말한 문장(sd)
     (써 보기 · 다시 보기 맞음은 따라 말하기가 아님 = 판 안 안 따라 말한 문장은 판 끝에도 남음) */
  function v3Gu(d, sid, s, rn) {
    var p = sProg(d, sid, s.id), wr = {}, pq = {}, sl = 0, ul = 0, sd = 0, i, x, k, c;
    for (i = 0; i < d.slog.length; i += 1) {
      x = d.slog[i];
      if (x.sid === sid && x.set_id === s.id && x.why !== 'gone' && x.why !== 'log' && (x.f === 'ar' || x.f === 'se')) wr[str(x.k)] = true;
    }
    for (i = 0; i < rn.qs.length; i += 1) { if (rn.qs[i].s === s.id) pq[str(rn.qs[i].k)] = true; }
    for (i = 0; i < s.items.length; i += 1) {
      k = str(s.items[i].k);
      c = sCard(p, k);
      if (!(isObj(c) && str(c.g) === '1')) ul += 1;
      else {
        sd += 1;
        if (!has(wr, k) && !has(pq, k)) sl += 1;
      }
    }
    return { sl: sl, ul: ul, sd: sd };
  }
  /* 11-23 lec__v2_gw(lec_set_home_v2 'gw' · eval 과 guw 가 켜졌을 때만): 구문 세트마다 써 본 문장 수(w) · 첫 답(빈칸 아닌 첫 줄) 맞음 수(f1) */
  function v3Gw(d, sid, sets) {
    var out = {}, i, j, s, ks, wk, fa, x, key, w0, f1;
    if (!isArr(sets)) return out;
    for (i = 0; i < sets.length; i += 1) {
      if (!isObj(sets[i]) || sets[i].kind !== 'gu') continue;
      s = sFind(d, str(sets[i].id));
      if (!s || s.kind !== 'gu' || has(out, s.id)) continue;
      ks = {}; wk = {}; fa = {}; w0 = 0; f1 = 0;
      for (j = 0; j < s.items.length; j += 1) ks[str(s.items[j].k)] = true;
      for (j = 0; j < d.slog.length; j += 1) {
        x = d.slog[j];
        if (x.sid !== sid || x.set_id !== s.id || (x.f !== 'ar' && x.f !== 'se') || x.why === 'gone' || x.why === 'log') continue;
        key = str(x.k);
        wk[key] = true;
        if (sp(x.v) !== '' && (!has(fa, key) || v5Before(x, fa[key]))) fa[key] = x;
      }
      for (key in wk) {
        if (!has(wk, key) || !has(ks, key)) continue;
        w0 += 1;
        if (has(fa, key) && fa[key].ok === true) f1 += 1;
      }
      out[s.id] = { w: w0, f1: f1 };
    }
    return out;
  }
  /* lec__v2_open3: 새 판 열기(lec_set_open_v2 가 열쇠 · 동의 뒤에 부름) */
  function v3Open3(d, k, setId, md) {
    var day = today(), s = null, vs = null, all = [], rn, cnt, qs, no, q = [], left = null, i, j, x, it, o, kd0;
    if (!v2Sw(d)[md]) return { ok: false, err: 'off' };
    if (md !== 'review') {
      s = sFind(d, setId);
      if (!s || !sOpen(s, k.cls, k.sid)) return { ok: false, err: 'none' };
      if (s.kind !== (md === 'spell' ? 'voc' : (md === 'guw' ? 'gu' : 'gram'))) return { ok: false, err: 'kind' };
      if (sBusy(d, k.sid, s.id)) return { ok: false, err: 'testing' };
      vs = s.id;
    } else {
      all = v3Todo(d, k.sid, k.cls, v3Ex(d, k.sid), day, v3Ron(d));
    }
    rn = v2Run(d, k.sid, function (y) { return y.md === md && y.set_id === vs && y.day === day && y.end_n == null && v2Empty(y.shut); });
    if (!rn) {
      cnt = d.srun.filter(function (y) { return y.sid === k.sid && y.md === md && y.day === day; }).length;
      if (cnt >= 200) return { ok: false, err: 'limit' };
      if (md === 'review') {
        kd0 = all.length ? all[0].kd : null;
        qs = all.filter(function (y) { return y.kd === kd0; }).slice(0, 20).map(function (y) {
          return y.z ? { s: y.s, k: y.k, f: y.f, z: true } : { s: y.s, k: y.k, f: y.f };
        });
      } else qs = v3Pan(d, k.sid, s, md, day);
      if (!qs.length) {
        o = { ok: true, b: null, n: 0, q: [], today: day, kd: null };
        if (md === 'review') o.left = { voc: 0, gu: 0, gram: 0 };
        return o;
      }
      no = 0;
      for (i = 0; i < d.srun.length; i += 1) {
        x = d.srun[i];
        if (x.sid === k.sid && x.md === md && x.set_id === vs) no = Math.max(no, x.no);
      }
      no += 1;
      rn = v2NewRun(d, k.sid, vs, md, no, qs, v2Seed(k.sid + '|' + (vs || '') + '|' + md + '|' + no));
    }
    for (i = 0; i < rn.qs.length; i += 1) {
      x = rn.qs[i];
      o = sFind(d, x.s);
      if (!o || !sOpen(o, k.cls, k.sid) || sBusy(d, k.sid, o.id) || has(rn.shut, o.id)) continue;
      it = sItem(o, x.k);
      if (!it) continue;
      it = v3Q(o, it, x.f);
      if (x.z) it.z = true;
      q.push(it);
    }
    q = v5Q(d, q);   /* V2-35 쓰기 문항(sp · gw · se · r)에 켜진 인정 답 a2(있을 때만 · 폰 채점 = 서버 채점) */
    if (md === 'review') {
      left = { voc: 0, gu: 0, gram: 0 };
      for (i = 0; i < all.length; i += 1) {
        for (j = 0; j < rn.qs.length; j += 1) { if (rn.qs[j].s === all[i].s && rn.qs[j].k === all[i].k) break; }
        if (j === rn.qs.length) left[all[i].kd] += 1;
      }
    }
    o = { ok: true, n: q.length, q: q, title: md === 'review' ? '오늘 볼 것' : s.title, kd: md === 'review' ? (q.length ? q[0].kd : null) : s.kind };
    if (left) o.left = left;
    if (md === 'guw') o.gu = v3Gu(d, k.sid, s, rn);   /* 11-23 */
    return v2Merge(o, v2Head(rn));
  }
  /* lec__v2_judge: 새 판 한 줄 채점 → {why, s, f, sr, ok, src} */
  function v3Judge(d, rn, cls, e) {
    var X = L(), q = null, s, it, f, v = str(e.v), sr, i;
    for (i = 0; i < rn.qs.length; i += 1) { if (e.s !== null && rn.qs[i].s === e.s && rn.qs[i].k === e.k) { q = rn.qs[i]; break; } }
    if (!q) return { why: 'gone', s: e.s, f: str(e.f), sr: null, ok: false, src: '' };
    s = sFind(d, q.s);
    if (!s || !sOpen(s, cls, rn.sid)) return { why: 'gone', s: q.s, f: str(e.f), sr: null, ok: false, src: '' };
    it = sItem(s, e.k);
    if (!it) return { why: 'gone', s: s.id, f: str(e.f), sr: null, ok: false, src: '' };
    f = q.f;
    if (f === 'sp') sr = v2Spell(v, s.items, e.k);
    else if (f === 'gw' || f === 'se') {
      f = f === 'gw' && e.f === 'ar' ? 'ar' : 'se';
      sr = v2Sent(v, it.e);
    } else if (f === 'c') sr = X.setNorm(v) === X.setNorm(it.a);
    else sr = X.setMatch(v, it.a);
    sr = !!sr && !e.lg && sp(v) !== '';
    return { why: '', s: s.id, f: f, sr: sr, ok: sr && !e.h, src: q.z ? 'due' : 'card' };   /* 11-23 구문도 card(써 보기 · 다시 보기 맞음 ≠ 따라 말하기 · g 안 세움) */
  }
  /* 오늘 날짜 옮기기(폰 · 서버 함께 · window.__lecNow) */
  function v3DayOff(n) {
    n = Math.floor(+n);
    if (!isFinite(n)) n = 0;
    if (!V3HOOK) {
      V3BASE = typeof w.__lecNow === 'function' ? w.__lecNow : null;
      V3HOOK = true;
      w.__lecNow = function () { return (V3BASE ? +V3BASE() : new Date().getTime()) + V3OFF * 86400000; };
    }
    V3OFF = n;
    return V3OFF;
  }
  try {
    (function (m) { if (m) v3DayOff(+m[1]); })(/[?&]dayoff=(-?[0-9]{1,4})(&|$)/.exec(w.location.search));
  } catch (e) { /* 없음 */ }
  w.LecMock.dayOff = function (n) { return n === undefined ? V3OFF : v3DayOff(n); };
  w.LecMock.v3 = {
    plan: v3Plan, enorm: v3Enorm, grade: v3Grade, exams: v3Exams, examOf: v3ExamOf, first: v3First,
    todo: function (db, sid, cls, ex, day, ron) { return v3Todo(db, sid, cls, ex, day, ron == null ? null : ron); },
    /* 켠 날: revOn() = 읽기 · revOn('YYYY-MM-DD' | null) = 정함(트리거 없이 칸만 · 저장) */
    revOn: function (day) {
      var d = load();
      v2Tabs(d);
      if (arguments.length) { d.v2cfg.review_on = day == null ? null : str(day); save(d); }
      return d.v2cfg.review_on == null ? null : d.v2cfg.review_on;
    },
    pan: function (db, sid, s, md, day) { return v3Pan(db, sid, s, md, day); },
    gu: function (db, sid, s, rn) { return v3Gu(db, sid, s, rn); },   /* 11-23 */
    gw: function (db, sid, sets) { return v3Gw(db, sid, sets); },   /* 11-23 */
    sum: function (sid, cls) { var d = load(); v2Tabs(d); return v3Sum(d, sid, cls); },
    ex: function (sid) { var d = load(); return v3Ex(d, sid); }
  };

  /* ---------------------------------------------------------- V2-1 선생님 함수(지켜보기 · 읽기만 · 이름 없음) */

  function v2P95(a) {
    var x = a.filter(function (y) { return typeof y === 'number'; }).sort(function (m, n) { return m - n; }), pos, lo, hi;
    if (!x.length) return null;
    pos = 0.95 * (x.length - 1);
    lo = Math.floor(pos);
    hi = Math.ceil(pos);
    return x[lo] + (x[hi] - x[lo]) * (pos - lo);
  }
  function lec_v2_watch(d, a) {
    if (!ME) return { ok: false, err: 'forbidden' };
    v2Tabs(d);
    var to = today(), nd = Math.min(Math.max(a.p_days == null ? 14 : a.p_days, 1), 60), from = dayStr(-nd), lo7 = dayStr(-nd - 7),
        to7 = dayStr(-7), lo14 = dayStr(-nd - 14), byDay = {}, days = [], lost = {}, byB = {}, calls = {}, cl = [], i, x, g, k, m, box;
    for (i = 0; i < d.slog.length; i += 1) {
      x = d.slog[i];
      if (x.day >= from) {
        if (!has(byDay, x.day)) byDay[x.day] = [];
        byDay[x.day].push(x);
      }
      if (x.day >= lo7) {
        if (!has(byB, x.b)) byB[x.b] = { day: x.day, n: 0, i: 0, is: {} };
        g = byB[x.b];
        if (x.day < g.day) g.day = x.day;
        if (typeof x.n === 'number') g.n = Math.max(g.n, x.n);
        g.i = Math.max(g.i, x.i);
        g.is['#' + x.i] = 1;
      }
      if (x.day >= lo14 && L().isoDay(x.at) >= from) {
        k = x.cl + '|' + L().isoDay(x.at);
        if (!has(calls, k)) calls[k] = { cl: x.cl, day: L().isoDay(x.at), bn: {} };
        calls[k].bn['#' + x.bn] = 1;
      }
    }
    for (k in byB) {
      if (!has(byB, k)) continue;
      g = byB[k];
      m = Math.max(g.n, g.i) - Object.keys(g.is).length;
      if (g.day < to7 && m > 0) lost[g.day] = (lost[g.day] || 0) + m;
    }
    for (k in byDay) {
      if (!has(byDay, k)) continue;
      g = byDay[k];
      days.push({
        day: k, rows: g.length,
        done: g.filter(function (y) { return y.done; }).length,
        late: g.filter(function (y) { return y.late; }).length,
        why: { log: cntWhy(g, 'log'), lim: cntWhy(g, 'lim'), shut: cntWhy(g, 'shut'), gone: cntWhy(g, 'gone'), done: cntWhy(g, 'done') },
        cmp: g.filter(function (y) { return y.pr != null && y.sr != null; }).length,
        diff: g.filter(function (y) { return y.pr != null && y.sr != null && y.pr !== y.sr; }).length,
        lost: lost[k] || 0,
        om95: v2P95(g.map(function (y) { return y.om; })),
        nx95: v2P95(g.map(function (y) { return y.nx; }))
      });
    }
    days.sort(function (m1, m2) { return m1.day < m2.day ? -1 : (m1.day > m2.day ? 1 : 0); });
    for (k in calls) { if (has(calls, k)) cl.push({ cl: calls[k].cl, day: calls[k].day, n: Object.keys(calls[k].bn).length }); }
    cl.sort(function (m1, m2) {
      if (m1.day !== m2.day) return m1.day < m2.day ? -1 : 1;
      return m1.cl < m2.cl ? -1 : (m1.cl > m2.cl ? 1 : 0);
    });
    box = { who: d.sbox.length, n: 0, age: 0, at: null };
    for (i = 0; i < d.sbox.length; i += 1) {
      box.n += d.sbox[i].n;
      box.age = Math.max(box.age, d.sbox[i].age);
      if (box.at === null || tms(d.sbox[i].at) > tms(box.at)) box.at = d.sbox[i].at;
    }
    return { ok: true, from: from, to: to, sw: v2Sw(d), days: days, calls: cl, box: box };
  }
  function cntWhy(g, w2) { return g.filter(function (y) { return y.why === w2; }).length; }

  /* ---------------------------------------------------------- 이름 옮김 · 동의 지움(트리거 lec__v2_mv · lec__v2_gone) */

  function v2Move(d, oldSid, newSid) {
    var i;
    v2Tabs(d);
    for (i = 0; i < d.slog.length; i += 1) { if (d.slog[i].sid === oldSid) d.slog[i].sid = newSid; }
    for (i = 0; i < d.srun.length; i += 1) { if (d.srun[i].sid === oldSid) d.srun[i].sid = newSid; }
    /* box(sid 한 줄) = 새 sid 에 이미 있으면 새 것을 두고 옛 줄 지움 · 없으면 옮김(SQL on conflict do nothing) */
    if (d.sbox.some(function (x) { return x.sid === newSid; })) d.sbox = d.sbox.filter(function (x) { return x.sid !== oldSid; });
    else { for (i = 0; i < d.sbox.length; i += 1) { if (d.sbox[i].sid === oldSid) d.sbox[i].sid = newSid; } }
  }
  function v2Drop(d, sid) {
    v2Tabs(d);
    d.slog = d.slog.filter(function (x) { return x.sid !== sid; });
    d.srun = d.srun.filter(function (x) { return x.sid !== sid; });
    d.sbox = d.sbox.filter(function (x) { return x.sid !== sid; });
  }

  /* 부름 기록 · 손잡이 */
  function v2Note(fn) {
    V2CALLS.push({ fn: fn, t: Date.now() });
    if (V2CALLS.length > 5000) V2CALLS.splice(0, V2CALLS.length - 5000);
  }
  function v2Knob(name, fn) {
    var v;
    try { v = w[name]; } catch (e) { return false; }
    if (!v) return false;
    if (v === true) return true;
    if (typeof v === 'number') {
      if (v >= 1) { w[name] = v - 1; return true; }
      return false;
    }
    if (typeof v === 'object' && has(v, fn)) {
      if (v[fn] === true) return true;
      if (typeof v[fn] === 'number' && v[fn] >= 1) { v[fn] -= 1; return true; }
    }
    return false;
  }

  IMPL.lec_set_home_v2 = lec_set_home_v2;
  IMPL.lec_set_open_v2 = lec_set_open_v2;
  IMPL.lec_set_log_v2 = lec_set_log_v2;
  IMPL.lec_set_test_v2 = lec_set_test_v2;
  IMPL.lec_set_save_v2 = lec_set_save_v2;
  IMPL.lec_set_send_v2 = lec_set_send_v2;
  SIG.lec_set_home_v2 = { p_key: 'text', p_box: 'json?' };
  SIG.lec_set_open_v2 = { p_key: 'text', p_set: 'uuid', p_md: 'text' };
  SIG.lec_set_log_v2 = { p_key: 'text', p_rows: 'json' };
  SIG.lec_set_test_v2 = { p_key: 'text', p_set: 'uuid' };
  SIG.lec_set_save_v2 = { p_key: 'text', p_try: 'uuid', p_rows: 'json' };
  SIG.lec_set_send_v2 = { p_key: 'text', p_try: 'uuid', p_rows: 'json' };
  SIG.lec_v2_watch = { p_days: 'int?' };
  STAFF.lec_v2_watch = lec_v2_watch;

  w.LecMock.noV2 = function (on) { if (on !== undefined) NOV2 = !!on; return NOV2; };
  w.LecMock.v2Cfg = function (o) {
    var d = load(), i, n, rv;
    v2Tabs(d);
    if (isObj(o)) {
      rv = d.v2cfg.review === true;   /* V2-3 */
      for (i = 0; i < V2SW.length; i += 1) { if (has(o, V2SW[i])) d.v2cfg[V2SW[i]] = !!o[V2SW[i]]; }
      if (has(o, 'lim')) { n = Math.floor(+o.lim); if (n >= 0 && n <= 100000) d.v2cfg.lim = n; }
      if (!rv && d.v2cfg.review === true) d.v2cfg.review_on = today();   /* V2-3 트리거 lec__v2_revon 흉내: 끔 → 켬 = 그날(끄면 그대로) */
    }
    save(d);
    return clone(d.v2cfg);
  };
  w.LecMock.v2Dump = function () {
    var d = load();
    v2Tabs(d);
    return clone({ cfg: d.v2cfg, srun: d.srun, slog: d.slog, sbox: d.sbox, sprog: d.sprog, stry: d.stry });
  };
  w.LecMock.callLog = function (clear) {
    var o = clone(V2CALLS);
    if (clear) V2CALLS.length = 0;
    return o;
  };

  /* ======================================================= V2-5 (11-20) 선생님 현황 · 첫 답 · 인정 답
     class-setup.sql V2-5 절(lec_set_ok2 · lec_set_fix · lec__v2_* · lec_set_staff_v2 · lec_set_wrong1_v2 · lec_set_ok2_v2)과 같은 규칙 ·
     둘이 다르면 SQL 이 기준. 표: d.sok2(인정 답 · 되돌림도 줄 하나 더) · d.sfix(고침 줄 · 원래 답은 그대로) · d.v5seq(번호)
     지운 세트 · 판 · 줄을 따라 지움(SQL on delete cascade)은 선생님 함수를 부를 때 한꺼번에(v5Tabs)
     시험용 손잡이: LecMock.regradeV2(세트 id | null) = lec__v2_regrade(SQL Editor 에서만 부르는 재기 · 화면 0) */
  var V5_W = ['sp', 'se', 'w', 'r'];
  function v5Ensure(d) {
    if (!isArr(d.sok2)) d.sok2 = [];
    if (!isArr(d.sfix)) d.sfix = [];
    if (typeof d.v5seq !== 'number') d.v5seq = 0;
    return d;
  }
  function v5Try(d, id) {
    var i;
    for (i = 0; i < d.stry.length; i += 1) { if (d.stry[i].id === id) return d.stry[i]; }
    return null;
  }
  function v5Tabs(d) {
    var ok = {}, i;
    v2Tabs(d);
    v5Ensure(d);
    d.sok2 = d.sok2.filter(function (o) { return !!sFind(d, o.set_id); });
    for (i = 0; i < d.sok2.length; i += 1) ok[d.sok2[i].id] = true;
    d.sfix = d.sfix.filter(function (x) {
      if (!ok[x.ok2]) return false;
      return x.try_id != null ? !!v5Try(d, x.try_id) : !!v2Log(d, x.log_id);
    });
    return d;
  }
  /* lec__v2_ok2nm: 단어 · 문법 = lec__set_norm(1~200 글자) · 구문 = lec__set_snorm_v2(1~400 글자) · 꼴이 틀리면 '' */
  function v5Nm(kd, v) {
    var X = L(), n = cps(v);
    if (kd === 'gu') return n >= 1 && n <= 400 && typeof X.setSNormV2 === 'function' ? X.setSNormV2(str(v)) : '';
    return n >= 1 && n <= 200 ? X.setNorm(str(v)) : '';
  }
  function v5Last(d, setId, k, nm) {
    var o = null, i, x;
    for (i = 0; i < d.sok2.length; i += 1) {
      x = d.sok2[i];
      if (x.set_id === setId && x.k === k && x.nm === nm && (!o || x.id > o.id)) o = x;
    }
    return o;
  }
  /* lec__v2_ok2id: 이 답과 맞는 켜진 인정 답 id · 없으면 null */
  function v5Id(d, setId, k, kd, v) {
    var nm, o;
    v5Ensure(d);
    nm = v5Nm(kd, v);
    if (nm === '' || setId == null) return null;
    o = v5Last(d, setId, str(k), nm);
    return o && !o.undo ? o.id : null;
  }
  /* 켜진 인정 답(세트 · 넣은 차례) */
  function v5Act(d, setId) {
    var last = {}, out = [], i, x, key;
    v5Ensure(d);
    for (i = 0; i < d.sok2.length; i += 1) {
      x = d.sok2[i];
      if (x.set_id !== setId) continue;
      key = JSON.stringify([x.k, x.nm]);
      if (!has(last, key) || x.id > last[key].id) last[key] = x;
    }
    for (key in last) { if (has(last, key) && !last[key].undo) out.push(last[key]); }
    out.sort(function (p, q) { return p.id - q.id; });
    return out;
  }
  /* lec__v2_ok2s: {열쇠: [맞춤 글 …]} */
  function v5Map(d, setId) {
    var a = v5Act(d, setId), o = {}, i;
    for (i = 0; i < a.length; i += 1) {
      if (!has(o, a[i].k)) o[a[i].k] = [];
      o[a[i].k].push(a[i].m);
    }
    return o;
  }
  /* lec__v2_ok2q: 쌓인 오답 판 쓰기 문항에 a2(있을 때만) · V2-35 V2-3 새 판(v3Open3)도 · sp · gw · se 더함 */
  function v5Q(d, q) {
    var out = [], i, m;
    for (i = 0; i < q.length; i += 1) {
      if (['w', 'r', 'sp', 'gw', 'se'].indexOf(q[i].f) >= 0) {   /* V2-35 */
        m = v5Map(d, q[i].s);
        if (has(m, q[i].k)) { out.push(v2Merge(q[i], { a2: m[q[i].k] })); continue; }
      }
      out.push(q[i]);
    }
    return out;
  }
  /* 채점 때 인정 답으로 맞음 표시(g) */
  function v5G(d, ok2, logId) {
    v5Ensure(d);
    d.v5seq += 1;
    d.sfix.push({ id: d.v5seq, ok2: ok2, try_id: null, i: null, log_id: logId, ok: true, g: true, ch: {}, at: sNow() });
  }
  function v5HasG(d, logId) {
    var i;
    for (i = 0; i < d.sfix.length; i += 1) { if (d.sfix[i].log_id === logId && d.sfix[i].g) return true; }
    return false;
  }
  /* lec__v2_r0: 규칙 판정(인정 답 없이 · 서버가 매기지 않은 줄) */
  function v5R0(s, k, f, v) {
    var X = L(), it;
    if (f === 'sp' && s.kind === 'voc') return !!v2Spell(v, s.items, k);
    it = sItem(s, k);
    if (!it) return false;
    if ((f === 'se' || f === 'ar') && s.kind === 'gu') return !!v2Sent(v, str(it.e));   /* V2-35 구문 배열 ar(v3Judge 와 같은 셈) */
    if (f === 'c' && s.kind === 'gram') return X.setNorm(v) === X.setNorm(str(it.a));
    if ((f === 'w' || f === 'r') && (s.kind === 'voc' || s.kind === 'gram')) return !!X.setMatch(v, str(s.kind === 'voc' ? it.w : it.a)) && cps(v) <= 200;
    return false;
  }
  /* 줄 차례(답한 때 · 판 연 때 · 판 · 순번 · id) */
  function v5Before(a, b) {
    if (a.ta !== b.ta) return a.ta < b.ta;
    if (a.bo !== b.bo) return a.bo < b.bo;
    if (a.b !== b.b) return a.b < b.b;
    if (a.i !== b.i) return a.i < b.i;
    return a.id < b.id;
  }
  /* lec__v2_ans1(V2-35 이름 · 옛 lec__v2_first(uuid)): 학생 · 문항마다 첫 답(새 기록 표에서 · V2-3 새 판 줄도 · 구문 배열 ar 첫 답) */
  function v5First(d, s) {
    var rows = d.slog.filter(function (x) { return x.set_id === s.id; }), bmin = {}, bl = [], rno = {}, fa = {}, out = [], i, x, key, hh, b0, o2;
    for (i = 0; i < rows.length; i += 1) {
      x = rows[i];
      key = JSON.stringify([x.sid, x.b]);
      if (!has(bmin, key) || x.bo < bmin[key].bo) bmin[key] = { sid: x.sid, b: x.b, bo: x.bo };
    }
    for (key in bmin) { if (has(bmin, key)) bl.push(bmin[key]); }
    bl.sort(function (p, q) {
      if (p.sid !== q.sid) return cmpC(p.sid, q.sid);
      if (p.bo !== q.bo) return p.bo - q.bo;
      return cmpC(p.b, q.b);
    });
    for (i = 0; i < bl.length; i += 1) {
      rno[JSON.stringify([bl[i].sid, bl[i].b])] = i > 0 && bl[i - 1].sid === bl[i].sid ? rno[JSON.stringify([bl[i - 1].sid, bl[i - 1].b])] + 1 : 1;
    }
    for (i = 0; i < rows.length; i += 1) {
      x = rows[i];
      if (x.k === '' || x.why === 'gone' || x.why === 'done' || ['sp', 'se', 'w', 'r', 'c', 'ar'].indexOf(x.f) < 0 || sp(x.v) === '') continue;   /* V2-35 ar */
      key = JSON.stringify([x.sid, x.k]);
      if (!has(fa, key) || v5Before(x, fa[key])) fa[key] = x;
    }
    for (key in fa) {
      if (!has(fa, key)) continue;
      x = fa[key];
      hh = !!x.h && x.bk !== 'ev';
      b0 = (x.sr == null ? v5R0(s, x.k, x.f, x.v) : !!x.sr && !v5HasG(d, x.id)) && !hh;
      o2 = V5_W.indexOf(x.f) >= 0 && !hh ? v5Id(d, s.id, x.k, s.kind, x.v) : null;
      out.push({ sid: x.sid, k: x.k, f: x.f, v: x.v, bk: x.bk, h: !!x.h, b0: b0, o2: o2, ok: b0 || o2 !== null,
                 rno: rno[JSON.stringify([x.sid, x.b])], ta: x.ta, id: x.id });
    }
    return out;
  }
  /* lec__v2_zy: z · y 다시 접기(날짜 차례) */
  function v5Zy(es, sid, f) {
    var days = {}, ds = [], z = '', y = [], i, e;
    for (i = 0; i < es.length; i += 1) {
      e = es[i];
      if (e.sid !== sid || !e.cd) continue;
      if (!has(days, e.day)) { days[e.day] = true; ds.push(e.day); }
      days[e.day] = days[e.day] && !!e[f];
    }
    ds.sort(cmpC);
    for (i = 0; i < ds.length; i += 1) {
      if (!days[ds[i]]) { z = ds[i]; y = []; }
      else if (z !== '' && ds[i] > z) {
        if (y.length >= 1) { z = ''; y = []; } else y = [ds[i]];
      }
    }
    return { z: z, y: y };
  }
  function v5Cur(d, e) {
    var o = null, i, x;
    for (i = 0; i < d.sfix.length; i += 1) {
      x = d.sfix[i];
      if ((e.src === 't' ? x.try_id === e.tid && x.i === e.ix : x.log_id === e.lid) && (!o || x.id > o.id)) o = x;
    }
    return o ? o.ok : e.st;
  }
  function v5Done(t) { return (t.kind === 'test' || t.kind === 'drill') && t.done_at != null; }
  function v5TOrd(p, q) {   /* (done_at, id) */
    var a = tms(p.done_at), b = tms(q.done_at);
    if (a !== b) return a < b ? -1 : 1;
    return cmpC(p.id, q.id);
  }
  /* lec__v2_fix: 다시 셈(그 세트 · 문항만) · 돌려줌 = 고친 줄 수 */
  function v5Fix(d, s, k, ok2) {
    var X = L(), es = [], ents = [], sids = [], n = 0, i, j, t, q, an, x, e, cur, tg, fid, sid, p, la, b, c, c0, grp, g, tr,
        kn, ok, pa, ch, lf, ys, w0, w1, wc, wk;
    for (i = 0; i < d.stry.length; i += 1) {
      t = d.stry[i];
      if (!((t.kind === 'test' || t.kind === 'drill') && t.set_id === s.id) && t.kind !== 'due') continue;
      for (j = 0; j < t.qs.length; j += 1) {
        q = t.qs[j];
        an = t.ans[j];
        if (str(q.k) !== k || (q.f !== 'w' && q.f !== 'r') || (t.kind === 'due' && q.s !== s.id) || !isObj(an)) continue;
        if (d.slog.some(function (y) { return y.b === t.id && y.bk === 'ev' && y.i === j + 1 && (y.why === '' || y.why === 'late'); })) continue;
        ents.push({ src: 't', tid: t.id, ix: j, lid: null, sid: t.sid, tk: t.kind, at: tms(an.at), day: X.isoDay(tms(an.at)),
                    st: !!an.r, b0: !!an.r, hh: false, v: str(an.v), cd: true });
      }
    }
    for (i = 0; i < d.slog.length; i += 1) {
      x = d.slog[i];
      if (x.set_id !== s.id || x.k !== k || (x.f !== 'w' && x.f !== 'r' && x.f !== 'sp')) continue;   /* V2-35 sp = V2-3 오늘 볼 것 판의 단어 쌓인 오답 */
      if (!((x.bk === 'ev' && (x.why === '' || x.why === 'late')) || (x.bk === 'due' && x.done) ||
            (['spell', 'guw', 'gram', 'review'].indexOf(x.bk) >= 0 && x.src === 'due' && x.done))) continue;   /* V2-35 V2-3 새 판의 쌓인 오답 줄 */
      ents.push({ src: 'l', tid: x.bk === 'ev' ? x.b : null, ix: x.bk === 'ev' ? x.i - 1 : null, lid: x.id, sid: x.sid, tk: x.src,
                  at: x.ta, day: x.day, st: x.bk === 'ev' ? !!x.sr : !!x.ok,
                  b0: !!x.sr && !(x.h && x.bk !== 'ev') && !v5HasG(d, x.id), hh: !!x.h && x.bk !== 'ev', v: str(x.v), cd: !!x.done });
    }
    ents.sort(function (p1, p2) {
      if (p1.sid !== p2.sid) return cmpC(p1.sid, p2.sid);
      if (p1.day !== p2.day) return cmpC(p1.day, p2.day);
      if (p1.at !== p2.at) return p1.at - p2.at;
      if (p1.src !== p2.src) return cmpC(p1.src, p2.src);
      return cmpC(str(p1.lid) + str(p1.tid) + ':' + p1.ix, str(p2.lid) + str(p2.tid) + ':' + p2.ix);
    });
    for (i = 0; i < ents.length; i += 1) {
      e = ents[i];
      cur = v5Cur(d, e);
      tg = e.b0 || (!e.hh && v5Id(d, s.id, k, s.kind, e.v) !== null);
      fid = null;
      if (cur !== tg) {
        d.v5seq += 1;
        fid = d.v5seq;
        d.sfix.push({ id: fid, ok2: ok2, try_id: e.src === 't' ? e.tid : null, i: e.src === 't' ? e.ix : null,
                      log_id: e.src === 'l' ? e.lid : null, ok: tg, g: false, ch: {}, at: sNow() });
        if (e.tid != null) { tr = v5Try(d, e.tid); if (tr) tr.sc += tg ? 1 : -1; }
        if (sids.indexOf(e.sid) < 0) sids.push(e.sid);
        n += 1;
      }
      es.push({ sid: e.sid, tid: e.tid, tk: e.tk, day: e.day, at: e.at, cur: cur, tg: tg, cd: e.cd, fid: fid });
    }
    for (i = 0; i < sids.length; i += 1) {
      sid = sids[i];
      ch = null;
      p = sProg(d, sid, s.id);
      if (!p) continue;
      /* kn: 단어 시험에서 이 문항 마지막 답(뒤에 고르기 답이 있으면 그대로) */
      la = null;
      for (j = 0; j < es.length; j += 1) { if (es[j].sid === sid && es[j].tk === 'test' && (!la || es[j].at > la.at)) la = es[j]; }
      if (la && la.cur !== la.tg && (p.kn.indexOf(k) >= 0) === la.cur &&
          !d.stry.some(function (y) {
            return y.sid === sid && y.set_id === s.id && y.kind === 'test' && y.qs.some(function (yq, yi) {
              return str(yq.k) === k && isObj(y.ans[yi]) && tms(y.ans[yi].at) > la.at;
            });
          })) {
        if (la.tg) { if (p.kn.indexOf(k) < 0) p.kn.push(k); } else p.kn = p.kn.filter(function (y) { return y !== k; });
      }
      /* z · y: 지금 카드가 고치기 전 접기와 같을 때만 */
      b = v5Zy(es, sid, 'cur');
      c = v5Zy(es, sid, 'tg');
      c0 = isObj(sCard(p, k)) ? clone(sCard(p, k)) : {};
      if (JSON.stringify(b) !== JSON.stringify(c) && str(c0.z) === b.z && JSON.stringify(isArr(c0.y) ? c0.y : []) === JSON.stringify(b.y)) {
        delete c0.z;
        delete c0.y;
        if (c.z !== '') {
          c0.z = c.z;
          if (c.y.length) c0.y = c.y;
        }
        p.cards = clone(p.cards || {});
        p.cards[k] = c0;
      }
      /* w(덧고침 11-20 · «자주 틀린 문제»): 카드에 반영한 줄의 고치기 전 틀린 수 ≠ 고친 뒤 틀린 수이고 지금 카드 w(없으면 0)가
         고치기 전 틀린 수와 같을 때만 고친 뒤 수로(0 이면 뺌) · 다르면 그대로 */
      w0 = 0;
      w1 = 0;
      for (j = 0; j < es.length; j += 1) {
        if (es[j].sid !== sid || !es[j].cd) continue;
        if (!es[j].cur) w0 += 1;
        if (!es[j].tg) w1 += 1;
      }
      if (w0 !== w1) {
        c0 = isObj(sCard(p, k)) ? clone(sCard(p, k)) : {};
        if ((typeof c0.w === 'number' ? c0.w : 0) === w0) {
          if (w1 <= 0) delete c0.w;
          else if (has(c0, 'w')) c0.w = w1;
          else {   /* 흉내 열쇠 차례(진도 JSON 견줌)를 setMark 와 같게: w 는 z 앞(SQL jsonb 는 차례 없음) */
            wc = {};
            for (wk in c0) { if (has(c0, wk)) { if (wk === 'z') wc.w = w1; wc[wk] = c0[wk]; } }
            if (!has(wc, 'w')) wc.w = w1;
            c0 = wc;
          }
          p.cards = clone(p.cards || {});
          p.cards[k] = c0;
        }
      }
      /* 점수가 바뀐 끝난 시험 · 드릴: 첫 판 f1 · 마지막 판 last_sc(고치기 전 값과 같을 때만) */
      grp = {};
      for (j = 0; j < es.length; j += 1) {
        if (es[j].sid !== sid || es[j].fid == null || es[j].tid == null) continue;
        if (!has(grp, es[j].tid)) grp[es[j].tid] = 0;
        grp[es[j].tid] += es[j].tg ? 1 : -1;
      }
      ys = d.stry.filter(function (y) { return y.sid === sid && y.set_id === s.id && v5Done(y); });
      for (g in grp) {
        if (!has(grp, g)) continue;
        tr = v5Try(d, g);
        if (!tr || !v5Done(tr)) continue;
        if (p.f1 === Math.floor(((tr.sc - grp[g]) * 100) / tr.n) && !ys.some(function (y) { return v5TOrd(y, tr) < 0; })) {
          p.f1 = Math.floor((tr.sc * 100) / tr.n);
        }
        if (p.last_sc === tr.sc - grp[g] && !ys.some(function (y) { return v5TOrd(y, tr) > 0; })) p.last_sc = tr.sc;
      }
      /* 통과: 조건을 채우면 넣고 · 깨지면 고침이 넣은 때만 지움 */
      kn = sKnN(p, sKeys(s));
      ok = ys.some(function (y) {
        return (y.kind === 'test' && !y.drawn && kn >= X.setNeed(s.n, s.pass_pc)) || ((y.kind === 'drill' || y.drawn) && y.sc >= X.setNeed(y.n, s.pass_pc));
      });
      if (p.pass_at == null && ok) {
        pa = sNow();
        p.pass_at = pa;
        ch = { pa: pa };
      } else if (p.pass_at != null && !ok) {
        lf = null;
        for (j = 0; j < d.sfix.length; j += 1) {
          x = d.sfix[j];
          if (!isObj(x.ch) || !has(x.ch, 'pa') || (lf && x.id < lf.id)) continue;
          if (!d.sok2.some(function (o) { return o.id === x.ok2 && o.set_id === s.id; })) continue;
          tr = x.try_id != null ? v5Try(d, x.try_id) : v2Log(d, x.log_id);
          if (tr && tr.sid === sid) lf = x;
        }
        if (lf && tms(p.pass_at) === tms(lf.ch.pa)) p.pass_at = null;
      }
      if (ch) {
        for (j = 0; j < es.length; j += 1) {
          if (es[j].sid !== sid || es[j].fid == null) continue;
          for (g = 0; g < d.sfix.length; g += 1) { if (d.sfix[g].id === es[j].fid) d.sfix[g].ch = clone(ch); }
        }
      }
    }
    return n;
  }
  /* lec__v2_regrade(재는 데에만 · 화면 0) */
  function v5Regrade(d, setId) {
    var o = { n: 0, same: 0, up: 0, fixed: 0, sets: [] }, per = {}, i, j, t, q, an, s, r, r2, sid0, key;
    v5Tabs(d);
    for (i = 0; i < d.stry.length; i += 1) {
      t = d.stry[i];
      for (j = 0; j < t.qs.length; j += 1) {
        q = t.qs[j];
        an = t.ans[j];
        if ((q.f !== 'w' && q.f !== 'r') || !isObj(an)) continue;
        sid0 = t.kind === 'due' ? q.s : t.set_id;
        s = sFind(d, sid0);
        if (!s || (setId != null && s.id !== setId)) continue;
        if (d.slog.some(function (y) { return y.b === t.id && y.bk === 'ev' && y.i === j + 1 && (y.why === '' || y.why === 'late'); })) continue;
        r = !!an.r;
        r2 = r || v5Id(d, s.id, str(q.k), s.kind, str(an.v)) !== null;
        o.n += 1;
        if (r === r2) o.same += 1;
        if (r2 && !r) o.up += 1;
        if (d.sfix.some(function (x) { return x.try_id === t.id && x.i === j; })) o.fixed += 1;
        key = s.id;
        if (!has(per, key)) per[key] = { set: s.id, n: 0, up: 0 };
        per[key].n += 1;
        if (r2 && !r) per[key].up += 1;
      }
    }
    for (key in per) { if (has(per, key)) o.sets.push(per[key]); }
    o.sets.sort(function (p1, p2) { return p2.up - p1.up || p2.n - p1.n || cmpC(p1.set, p2.set); });
    return o;
  }

  function lec_set_staff_v2(d, a) {
    var r = lec_set_staff(d, a), s, fa, g = {}, pts = [], fx = [], i, j, it, p, key, tot, okc, st, f;
    if (!isObj(r) || r.ok !== true) return r;
    v5Tabs(d);
    s = sFind(d, a.p_set);
    fa = v5First(d, s);
    if (s.kind === 'gu' || s.kind === 'gram') {
      for (i = 0; i < s.items.length; i += 1) {
        it = s.items[i];
        p = sp(str(it.p));
        if (p === '') continue;
        if (!has(g, p)) g[p] = { ks: [], n: 0 };
        g[p].ks.push(str(it.k));
        g[p].n += 1;
      }
      for (key in g) {
        if (!has(g, key)) continue;
        tot = 0; okc = 0; st = [];
        for (j = 0; j < fa.length; j += 1) {
          if (g[key].ks.indexOf(fa[j].k) < 0) continue;
          tot += 1;
          if (fa[j].ok) okc += 1;
          if (st.indexOf(fa[j].sid) < 0) st.push(fa[j].sid);
        }
        if (tot > 0) pts.push({ p: key, r: Math.floor((okc * 100) / tot), n: g[key].n, st: st.length });
      }
      pts.sort(function (x1, x2) { return x1.r - x2.r || x2.st - x1.st || cmpC(x1.p, x2.p); });
    }
    for (i = 0; i < s.items.length; i += 1) {
      key = str(s.items[i].k);
      tot = 0; f = 0;
      for (j = 0; j < fa.length; j += 1) {
        if (fa[j].k !== key) continue;
        tot += 1;
        if (fa[j].ok && !fa[j].b0) f += 1;
      }
      it = s.items[i];
      if (tot > 0 && f * 20 > tot) fx.push({ k: key, w: cpLeft(str(pgTxt(s.kind === 'voc' ? it.w : (s.kind === 'gu' ? it.e : it.s))), 40), n: tot, f: f });
    }
    return v2Merge(r, { pts: pts, fx: fx });
  }
  function lec_set_wrong1_v2(d, a) {
    sGone(); v5Tabs(d);
    if (!sAdmin()) return { ok: false, err: 'forbidden' };
    var s = sFind(d, a.p_set), fa, out = [], i, j, it, x;
    if (!s) return { ok: false, err: 'none' };
    if (sp(str(a.p_sid)) === '') return { ok: false, err: 'input' };
    fa = v5First(d, s).filter(function (y) { return y.sid === a.p_sid && !y.b0; });
    for (i = 0; i < s.items.length; i += 1) {
      it = s.items[i];
      for (j = 0; j < fa.length; j += 1) {
        x = fa[j];
        if (x.k !== str(it.k)) continue;
        out.push({ k: x.k, n: it.n == null ? '' : pgTxt(it.n),
                   q: pgTxt(s.kind === 'voc' ? it.m : (s.kind === 'gu' ? it.t : it.s)),
                   a: pgTxt(s.kind === 'voc' ? it.w : (s.kind === 'gu' ? it.e : it.a)),
                   v: x.v, f: x.f, no: x.rno, at: pgts(x.ta), acc: x.o2 !== null,
                   can: V5_W.indexOf(x.f) >= 0 && !(x.h && x.bk !== 'ev') });
      }
    }
    return { ok: true, set: s.id, sid: a.p_sid, items: out };
  }
  function lec_set_ok2_v2(d, a) {
    sGone(); v5Tabs(d);
    if (!sAdmin()) return { ok: false, err: 'forbidden' };
    var X = L(), s = sFind(d, a.p_set), it, nm, cur, row, n;
    if (!s) return { ok: false, err: 'none' };
    it = a.p_k == null ? null : sItem(s, a.p_k);
    nm = v5Nm(s.kind, a.p_v);
    if (!it || a.p_on == null || nm === '' || (s.kind === 'gram' && X.setOpts(it.s))) return { ok: false, err: 'input' };
    cur = v5Last(d, s.id, a.p_k, nm);
    if ((!!cur && !cur.undo) === a.p_on) return { ok: true, on: a.p_on, n: 0, again: true };
    d.v5seq += 1;
    row = { id: d.v5seq, set_id: s.id, k: a.p_k, m: cpLeft(sp(a.p_v), 400), nm: nm, who: ME && ME.name ? str(ME.name) : '',   /* V2-35 who = 선생님 이름(lec__staff) */
            at: sNow(), undo: !a.p_on };
    d.sok2.push(row);
    n = v5Fix(d, s, a.p_k, row.id);
    return { ok: true, on: a.p_on, n: n, again: false };
  }
  SIG.lec_set_staff_v2 = { p_set: 'uuid' };
  SIG.lec_set_wrong1_v2 = { p_set: 'uuid', p_sid: 'text' };
  SIG.lec_set_ok2_v2 = { p_set: 'uuid', p_k: 'text', p_v: 'text', p_on: 'bool' };
  STAFF.lec_set_staff_v2 = lec_set_staff_v2;
  STAFF.lec_set_wrong1_v2 = lec_set_wrong1_v2;
  STAFF.lec_set_ok2_v2 = lec_set_ok2_v2;
  w.LecMock.regradeV2 = function (setId) { var d = load(), o = v5Regrade(d, setId == null ? null : setId); save(d); return clone(o); };
  w.LecMock.v5Dump = function () { var d = load(); v5Tabs(d); return clone({ sok2: d.sok2, sfix: d.sfix }); };

  w.LecMock.tone = tone;
  w.LecMock.s1ids = S1ID;
  w.LecMock.recN = function (n, id) {   /* §8-252 시험용: 스피킹 문장 수(null · 0 = 전부) · 안 주면 지금 값만 */
    var d = load(), s;
    sTabs(d);
    s = sFind(d, id || S1ID.SG);
    if (!s || s.kind !== 'gu') return null;
    if (n !== undefined) { s.rec_n = +n >= 1 ? Math.floor(+n) : null; save(d); }
    return { id: s.id, rec_n: s.rec_n == null ? null : s.rec_n, pick: sRk(s) };
  };
  w.LecMock.noSet = function (on) { if (on !== undefined) NOSET = !!on; return NOSET; };
  w.LecMock.noSp = function (on) { if (on !== undefined) NOSP = !!on; return NOSP; };
  w.LecMock.recFail = function (on) { if (on !== undefined) RECFAIL = !!on; return RECFAIL; };

  /* ======================================================= CDL (12-01) 본 횟수 · 목표 횟수(class-setup.sql CDL 절 흉내)
     - 보기 줄 seen = 그 보기에서 본 10초 칸(lec_beat2 p_mine · 옛 앱 = 진도에 새로 켜진 칸) · 진도 줄 laps = 본 횟수 저장값
     - 셈(cdlLaps = lec__laps): 칸 수 c = ceil(길이/10) · 앞 칸(진도 줄 pre_seen = 넣을 때 진도 칸 가운데 어느 보기 칸에도 없던 칸 · 넣을 때만 채움)을
       «모든 날보다 앞선 묶음»으로 먼저(90% 이상이면 1회 · 비움 · 이 1회는 날이 없음 = today 아님) → 날(한국 시각 새벽 5시 경계 · 보기 시작 때)마다
       그날 보기 칸 OR 을 차례로 누적 → 90%(lec__pct) 이상이면 1회 · 그날 = last · 비움 · 남은 누적 = cur · 저장값 = max(셈, 진도 90% 이상이면 1)
       (씨앗 없음 · 기본 연습 자료는 보기 칸이 없어 앞 칸 = 진도 칸 → 횟수 = 바닥 규칙과 같음)
     - lec_goal 줄 {sid, lecture_id, n 0~9, by, at} · sid '*' = 강의 기본값 · 학생 줄 0 = 이 학생은 목표 없음
     - ?goal=1(LecMock.goalSeed(true)) 연습 자료 = 아래 CDLG_GOALS · CDLG_PLAYS(넣은 날 기준 · 날을 바꿔 다시 넣으려면 goalSeed(false) → goalSeed(true)) */
  function cdlDay(ms) { return L().isoDay(ms - 5 * HOUR); }
  function cdlFrom(day) {   /* 그날(새벽 5시 경계 날짜)의 시작 = 서울 05:00 */
    var p = str(day).split('-');
    return Date.UTC(+p[0], +p[1] - 1, +p[2], 5, 0) - SEOUL;
  }
  function cdlAdd(day, k) {
    var p = str(day).split('-'), t = new Date(Date.UTC(+p[0], +p[1] - 1, +p[2] + k));
    return t.getUTCFullYear() + '-' + pad(t.getUTCMonth() + 1, 2) + '-' + pad(t.getUTCDate(), 2);
  }
  function cdlZero(c) { var s = '', i; for (i = 0; i < c; i += 1) s += '0'; return s; }
  function cdlFit(s, c) { s = str(s).slice(0, c); return s + cdlZero(c - s.length); }   /* rpad(left(s, c), c, '0') */
  function cdlOr(a, b) {
    var o = '', i;
    for (i = 0; i < a.length; i += 1) o += a.charAt(i) === '1' || b.charAt(i) === '1' ? '1' : '0';
    return o;
  }
  /* lec__laps(학생, 강의) → {n, last('YYYY-MM-DD' 또는 null), cur} */
  function cdlLaps(d, sid, lid) {
    var X = L(), l = findLecture(d, lid), dur = l ? +l.dur || 0 : 0, out = { n: 0, last: null, cur: '' };
    var c, by = {}, days = [], i, s, b, dy, p, acc;
    if (!(dur > 0)) return out;
    c = Math.ceil(dur / 10);
    acc = cdlZero(c);
    p = findProgress(d, sid, lid);
    if (p && typeof p.pre_seen === 'string' && /^[01]*1[01]*$/.test(p.pre_seen)) {   /* 앞 칸 = 모든 날보다 앞선 묶음 */
      acc = cdlFit(p.pre_seen, c);
      if (X.bmPct(acc, dur) >= 90) { out.n = 1; acc = cdlZero(c); }
    }
    for (i = 0; i < d.session.length; i += 1) {
      s = d.session[i];
      if (s.sid !== sid || s.lecture_id !== lid || typeof s.seen !== 'string' || !/^[01]*1[01]*$/.test(s.seen)) continue;
      b = cdlFit(s.seen, c);
      dy = cdlDay(tms(s.started_at));
      if (has(by, dy)) by[dy] = cdlOr(by[dy], b);
      else { by[dy] = b; days.push(dy); }
    }
    days.sort();
    for (i = 0; i < days.length; i += 1) {
      acc = cdlOr(acc, by[days[i]]);
      if (X.bmPct(acc, dur) >= 90) { out.n += 1; out.last = days[i]; acc = cdlZero(c); }
    }
    out.cur = acc;
    return out;
  }
  /* 저장값 = max(셈, 진도 90% 이상이면 1) */
  function cdlStored(d, p) { return Math.max(cdlLaps(d, p.sid, p.lecture_id).n, p.pct >= 90 ? 1 : 0); }
  function cdlSet(d, p) { var v = cdlStored(d, p); if (p.laps !== v) p.laps = v; }
  /* 선생님 진도 줄(관리 앱이 칸 이름으로 고른 «옛 칸 + laps» 와 같게): laps 는 CDL 칸이 있는 서버만 · pre_seen 은 안 줌 */
  function cdlProg(d, x) {
    var o = {}, k;
    for (k in x) { if (has(x, k) && k !== 'laps' && k !== 'pre_seen') o[k] = x[k]; }
    if (cdlCols()) o.laps = typeof x.laps === 'number' ? x.laps : cdlStored(d, x);
    return o;
  }
  /* 앞 칸 채우기(SQL CDL 4번 · 넣을 때 · 다시 해도 같음): 진도 칸 가운데 그 학생 × 강의의 어느 보기 칸에도 없는 칸을 pre_seen 에 더함 */
  function cdlPre(d, p) {
    var X = L(), n, u = null, i, s, b, r, j, v;
    if (typeof p.seen !== 'string' || !/^[01]*1[01]*$/.test(p.seen)) return;
    n = p.seen.length;
    for (i = 0; i < d.session.length; i += 1) {
      s = d.session[i];
      if (s.sid !== p.sid || s.lecture_id !== p.lecture_id || typeof s.seen !== 'string' || !/^[01]*1[01]*$/.test(s.seen)) continue;
      b = cdlFit(s.seen, n);
      u = u === null ? b : cdlOr(u, b);
    }
    if (u === null) r = p.seen;
    else { r = ''; for (j = 0; j < n; j += 1) r += p.seen.charAt(j) === '1' && u.charAt(j) !== '1' ? '1' : '0'; }
    v = X.bmOr(p.pre_seen, r, 2160);
    if (v.indexOf('1') >= 0 && p.pre_seen !== v) p.pre_seen = v;
  }
  /* 넣을 때(한 번 · d.cdl 표시): 목표 표 · 앞 칸 · 모든 진도 줄의 본 횟수 */
  function cdlEnsure(d) {
    var ch = false, i;
    if (!isArr(d.goal)) { d.goal = []; ch = true; }
    if (d.cdl !== 2) {
      for (i = 0; i < d.progress.length; i += 1) cdlPre(d, d.progress[i]);
      for (i = 0; i < d.progress.length; i += 1) d.progress[i].laps = cdlStored(d, d.progress[i]);
      d.cdl = 2;
      ch = true;
    }
    return ch;
  }
  /* lec__dur_changed 의 본 횟수(진도 % 를 고친 뒤) */
  function cdlDur(d, lid) {
    var i, p;
    for (i = 0; i < d.progress.length; i += 1) {
      p = d.progress[i];
      if (p.lecture_id === lid && (str(p.seen).indexOf('1') >= 0 || (p.laps || 0) !== 0)) cdlSet(d, p);
    }
  }
  /* lec__goal_mv: 목표 줄 옮김(새 sid 에 같은 강의 줄이 있으면 새 것을 둠) + 새 sid 본 횟수 다시 셈 */
  function cdlMove(d, oldSid, newSid) {
    var i, g, keep = [];
    if (oldSid == null || newSid == null || oldSid === newSid || oldSid === '' || oldSid === '*' || newSid === '' || newSid === '*') return;
    if (!isArr(d.goal)) d.goal = [];
    for (i = 0; i < d.goal.length; i += 1) {
      g = d.goal[i];
      if (g.sid !== oldSid) { keep.push(g); continue; }
      if (!cdlGoalRow(d, newSid, g.lecture_id)) { g.sid = newSid; keep.push(g); }
    }
    d.goal = keep;
    for (i = 0; i < d.progress.length; i += 1) { if (d.progress[i].sid === newSid) cdlSet(d, d.progress[i]); }
  }
  /* lec__goal_gone: 동의 줄이 지워지면 그 sid 의 목표 줄을 지움(강의 기본값 '*' 은 그대로) */
  function cdlGone(d, sid) {
    if (sid == null || sid === '' || sid === '*' || !isArr(d.goal)) return;
    d.goal = d.goal.filter(function (g) { return g.sid !== sid; });
  }
  function cdlGoalRow(d, sid, lid) {
    var i, g = isArr(d.goal) ? d.goal : [];
    for (i = 0; i < g.length; i += 1) { if (g[i].sid === sid && g[i].lecture_id === lid) return g[i]; }
    return null;
  }
  /* 학생 줄 → 강의 기본값 줄 · 0 이나 없음 = null */
  function cdlGoalOf(d, sid, lid) {
    var g = cdlGoalRow(d, sid, lid) || cdlGoalRow(d, '*', lid);
    return g && g.n !== 0 ? g.n : null;
  }

  /* 학생: lec_views_me(p_key, p_lecture default null) */
  function lec_views_me(d, a) {
    var k = findKey(d, a.p_key), nowN = nowMs(), day = cdlDay(nowN), items = [], ls, i, j, l, z, p, from, hit;
    if (!k) return { ok: false, err: 'key' };
    if (a.p_lecture != null) {
      l = findLecture(d, a.p_lecture);
      if (!l || !isOpen(l, k.cls, k.sch)) return { ok: false, err: 'lecture' };
      z = cdlLaps(d, k.sid, l.id);
      p = findProgress(d, k.sid, l.id);
      return { ok: true, day: day, items: [{
        id: l.id, laps: p && typeof p.laps === 'number' ? p.laps : 0, goal: cdlGoalOf(d, k.sid, l.id), today: z.last === day, cur: z.cur
      }] };
    }
    from = cdlFrom(day);
    ls = d.lecture.filter(function (x) { return isOpen(x, k.cls, k.sch); }).sort(function (x, y) { return cmpC(x.id, y.id); });
    for (i = 0; i < ls.length; i += 1) {
      l = ls[i];
      p = findProgress(d, k.sid, l.id);
      hit = false;
      for (j = 0; j < d.session.length; j += 1) {
        var s = d.session[j];
        if (s.sid === k.sid && s.lecture_id === l.id && tms(s.started_at) >= from && typeof s.seen === 'string' && s.seen.indexOf('1') >= 0) { hit = true; break; }
      }
      items.push({
        id: l.id, laps: p && typeof p.laps === 'number' ? p.laps : 0, goal: cdlGoalOf(d, k.sid, l.id),
        today: hit && cdlLaps(d, k.sid, l.id).last === day
      });
    }
    return { ok: true, day: day, items: items };
  }

  /* jsonb 열쇠 차례(짧은 바이트 길이 먼저 · 같으면 바이트 차례) */
  function cdlU8(s) { try { return unescape(encodeURIComponent(s)); } catch (e) { return s; } }
  function cdlKeys(o) {
    var ks = [], k;
    for (k in o) { if (has(o, k)) ks.push(k); }
    return ks.sort(function (a, b) {
      var x = cdlU8(a), y = cdlU8(b);
      if (x.length !== y.length) return x.length - y.length;
      return x < y ? -1 : (x > y ? 1 : 0);
    });
  }
  /* 선생님: lec_goal_set(p_lecture, p_goals) → {ok, prev, n} · 오류 forbidden · lecture · input · 통째로(하나라도 안 되면 아무것도 안 씀) */
  function lec_goal_set(d, a) {
    var l, g = a.p_goals, ks, i, k, v, mine, prev = {}, cnt = 0, row, nowS;
    if (!ME) return { ok: false, err: 'forbidden' };
    l = a.p_lecture == null ? null : findLecture(d, a.p_lecture);
    if (!l) return { ok: false, err: 'lecture' };
    if (!g || typeof g !== 'object' || isArr(g)) return { ok: false, err: 'input' };
    ks = cdlKeys(g);
    if (ks.length < 1 || ks.length > 500) return { ok: false, err: 'input' };
    mine = myClassIds(d, ME.name);
    for (i = 0; i < ks.length; i += 1) {
      k = ks[i];
      v = g[k];
      if (!(v === null || (typeof v === 'number' && /^[0-9]$/.test(String(v)))) ||
          !(k === '*' || (k.indexOf('|') >= 1 && L().clen(k) <= 200))) return { ok: false, err: 'input' };
      if (k === '*') {
        if (!(ME.admin || l.created_by === ME.name || (l.class_ids || []).indexOf('*') >= 0 ||
              (l.class_ids || []).some(function (c) { return mine.indexOf(c) >= 0; }))) return { ok: false, err: 'forbidden' };
      } else if (!can(d, l, k)) {
        return { ok: false, err: 'forbidden' };
      }
    }
    if (!isArr(d.goal)) d.goal = [];
    nowS = pgts(nowMs());
    for (i = 0; i < ks.length; i += 1) {
      k = ks[i];
      v = g[k];
      row = cdlGoalRow(d, k, l.id);
      prev[k] = row ? row.n : null;
      if (v === null) {
        if (row) { d.goal = d.goal.filter(function (x) { return x !== row; }); cnt += 1; }
      } else if (!row) {
        d.goal.push({ sid: k, lecture_id: l.id, n: v, by: ME.name, at: nowS });
        cnt += 1;
      } else if (row.n !== v) {
        row.n = v; row.by = ME.name; row.at = nowS;
        cnt += 1;
      }
    }
    return { ok: true, prev: prev, n: cnt };
  }

  IMPL.lec_views_me = lec_views_me;
  SIG.lec_views_me = { p_key: 'text', p_lecture: 'uuid?' };
  SIG.lec_goal_set = { p_lecture: 'uuid', p_goals: 'json' };
  STAFF.lec_goal_set = lec_goal_set;
  /* 선생님 lec_goal 표 읽기(select('*') · 원장님 = 모두 · 다른 선생님 = 내 반 학생 줄 + 기본값 줄) · CDL 전 = 표 없음 404 PGRST205 · 되돌린 서버 = [] */
  staff.goals = function () {
    return later(function () {
      var d = load(), sids;
      if (!r1On() || OLDSRV === 1) throw httpErr(404, 'PGRST205', "Could not find the table 'public.lec_goal' in the schema cache");
      if (OLDSRV === 2 || !ME) return [];
      sids = mySids(d);
      return (d.goal || []).filter(function (x) { return x.sid === '*' || seeRow(x, sids, null); });
    });
  };
  staff.goalSet = function (lecture, goals) { return staffRpc('lec_goal_set', { p_lecture: lecture, p_goals: goals }); };

  /* ?goal=1 연습 자료(연습 이름만) — 목표: L1 4과 · L2 13강 · L3 4회 · L5 14강 = 모두 3회 · 이바다 × L1 = 0(이 학생은 목표 없음) · L4 = 목표 없음
     여러 번 봄(예전 보기 = 앞 칸의 1회 · 예전 보기와 다른 날에 다시 끝까지 본 보기 줄(보기 칸 = 진도 칸)을 더함 · 진도 % 는 그대로):
       최새봄 × L1 = 앞 이틀 + 오늘 → 4회(오늘 셈) · 김하늘 × L1 = 앞 이틀 → 3회 · 이바다 × L1 = 앞 하루 → 2회 · 한겨울 × L3 = 오늘 → 2회(오늘 셈) */
  var CDLG_GOALS = [['*', 'L1', 3], ['*', 'L2', 3], ['*', 'L3', 3], ['*', 'L5', 3], ['s1002|이바다', 'L1', 0]];
  var CDLG_PLAYS = [['s1004|최새봄', 'L1', 2, true], ['s1001|김하늘', 'L1', 2, false], ['s1002|이바다', 'L1', 1, false], ['s2001|한겨울', 'L3', 0, true]];
  function cdlGoal(d) {
    if (GOAL && !d.cdlg) { cdlGoalOn(d); return true; }
    if (!GOAL && d.cdlg) { cdlGoalOff(d); return true; }
    return false;
  }
  function cdlGoalOn(d) {
    var nowN = nowMs(), dT = cdlDay(nowN), g = { day: dT, at: pgts(nowN), sess: [], prog: [], goals: [] };
    var i, j, q, lid, l, p, used, list, kk, dy, s, dev, cnt, wsec, t0, t1, sq = 0, wsum, last1, c, bits, toS;
    if (!isArr(d.goal)) d.goal = [];
    for (i = 0; i < CDLG_GOALS.length; i += 1) {
      q = CDLG_GOALS[i];
      lid = ID[q[1]];
      if (!findLecture(d, lid) || cdlGoalRow(d, q[0], lid)) continue;
      d.goal.push({ sid: q[0], lecture_id: lid, n: q[2], by: 'Benjamin', at: g.at });
      g.goals.push([q[0], lid, q[2]]);
    }
    for (i = 0; i < CDLG_PLAYS.length; i += 1) {
      q = CDLG_PLAYS[i];
      lid = ID[q[1]];
      l = findLecture(d, lid);
      p = findProgress(d, q[0], lid);
      if (!l || !p || !(l.dur > 0)) continue;
      c = Math.ceil(l.dur / 10);
      bits = cdlFit(p.seen, c);
      used = {};
      dev = '윈도우 PC';
      for (j = 0; j < d.session.length; j += 1) {
        s = d.session[j];
        if (s.sid !== q[0] || s.lecture_id !== lid) continue;
        used[cdlDay(tms(s.started_at))] = true;   /* 예전 보기 줄과 다른 날에만(예전 보기 = 앞 칸의 1회) */
        if (s.dev) dev = s.dev;
      }
      list = q[3] ? [dT] : [];
      for (kk = -1; list.length < q[2] + (q[3] ? 1 : 0) && kk > -60; kk -= 1) {
        dy = cdlAdd(dT, kk);
        if (!used[dy]) list.push(dy);
      }
      cnt = bits.replace(/0/g, '').length;
      wsec = Math.max(60, Math.round(cnt * 10 / 1.5));
      toS = Math.min(l.dur, (bits.lastIndexOf('1') + 1) * 10);
      wsum = 0;
      last1 = null;
      for (j = 0; j < list.length; j += 1) {
        if (list[j] === dT) {
          t0 = Math.max(cdlFrom(dT), nowN - wsec * 1000 - 60000);
          t1 = Math.min(nowN, t0 + wsec * 1000);
        } else {
          t0 = cdlFrom(list[j]) + 17 * HOUR;   /* 서울 22:00 */
          t1 = t0 + wsec * 1000;
        }
        sq += 1;
        s = {
          id: '5eed5e55-0000-4000-8000-c0a1' + pad(sq, 8), sid: q[0], sname: p.sname, lecture_id: lid,
          started_at: pgts(t0), ended_at: pgts(t1), watched: wsec, from_s: 0, to_s: toS, dev: dev, rate: 1.5,
          asked: null, via: null, late: false, seen: bits
        };
        d.session.push(s);
        g.sess.push(s.id);
        wsum += wsec;
        if (last1 === null || t1 > last1) last1 = t1;
      }
      var pr = { sid: q[0], lid: lid, n: list.length, w: wsum, last0: p.last_at, last1: null };
      p.sessions += list.length;
      p.watched += wsum;
      if (last1 !== null && (p.last_at == null || last1 > tms(p.last_at))) { p.last_at = pgts(last1); pr.last1 = p.last_at; }
      g.prog.push(pr);
      cdlSet(d, p);
    }
    d.cdlg = g;
  }
  function cdlGoalOff(d) {
    var g = d.cdlg, i, p, x;
    if (!g || typeof g !== 'object') { delete d.cdlg; return; }
    d.session = d.session.filter(function (y) { return (g.sess || []).indexOf(y.id) < 0; });
    if (isArr(d.goal)) {
      d.goal = d.goal.filter(function (y) {
        for (var k = 0; k < (g.goals || []).length; k += 1) {
          x = g.goals[k];
          if (y.sid === x[0] && y.lecture_id === x[1] && y.n === x[2] && y.at === g.at) return false;
        }
        return true;
      });
    }
    for (i = 0; i < (g.prog || []).length; i += 1) {
      x = g.prog[i];
      p = findProgress(d, x.sid, x.lid);
      if (!p) continue;
      p.sessions = Math.max(0, p.sessions - x.n);
      p.watched = Math.max(0, p.watched - x.w);
      if (x.last1 != null && p.last_at === x.last1) p.last_at = x.last0;
      cdlSet(d, p);
    }
    delete d.cdlg;
  }

  /* ======================================================= JN1 (12-08 · §8-JN1) lec_feed_me — 내 성장일지 · 휴원/휴강 띠(흉내)
     답 꼴 = jn1_spec-common §3-4(p_after · gone · p_pick 까지). 기본 = 빈 답 · lec_push_on news 거짓 → 지금 시험은 그대로.
     ?jn=1 일지 있는 학생(일간 7날 · 같은 날 두 반 하루 · 결석한 날 하루 · 월간 1 · 성적 1) · ?jn=2 띠만(다섯 사건 + 4일 뒤 하나) ·
     ?jn=3 둘 다 + news 참 · ?nojn=1 / LecMock.noJn(true) JN1 을 안 넣은 서버(lec_feed_me 404 · news 칸 없음) ·
     LecMock.jn({j, c, news}) 자료 갈아 끼움(null = 처음대로) · LecMock.jnTouch(골라, 고침) 한 줄 고침(up = 지금) · 이름은 모두 가짜 */
  var JN = 0, NOJN = false, JNO = null, JNSTORE = {}, JNCALLS = [], JNERR = false;
  try { JN = +((/[?&]jn=([123])(&|$)/.exec(w.location.search) || [])[1]) || 0; } catch (e) { JN = 0; }
  try { NOJN = /[?&]nojn=1(&|$)/.test(w.location.search); } catch (e) { NOJN = false; }
  function jnNews() {
    if (JNO && JNO.news !== undefined) return !!JNO.news;
    return JN === 3;
  }
  var JN_KD = ['일', '월', '화', '수', '목', '금', '토'];
  function jnLab(ds) {
    var p = ds.split('-'), t = new Date(Date.UTC(+p[0], +p[1] - 1, +p[2]));
    return (+p[1]) + '.' + (+p[2]) + '(' + JN_KD[t.getUTCDay()] + ')';
  }
  function jnDot(ds) { return ds.replace(/-/g, '.'); }
  function jnCn(d, id) {
    var i;
    for (i = 0; i < d.classes.length; i += 1) { if (d.classes[i].id === id) return str(d.classes[i].name); }
    return id === 'c-jx2' ? '토요 특강반' : '나빈반';
  }
  function jnFirst(nm) { var s = trimWs(nm); return s.length >= 3 ? s.slice(1) : s; }
  function jnTitle(nm) { var c = nm ? nm.charCodeAt(nm.length - 1) - 0xAC00 : -1; return nm + (c >= 0 && c < 11172 && c % 28 ? '이의' : '의') + ' 성장일지'; }   /* 선생님 앱 studentTitle() 과 같은 꼴(받침이면 «하늘이의») · 12-09 */
  /* 일간 body(공용 §4-1 칸 이름 · 값은 가짜) · abs = 결석한 날(선생님 카드가 결석 학생을 그리는 꼴: 출결 «결석» · 시험 미실시 · 적립 0) */
  function jnBodyD(k, ds, cn, n, abs, two) {
    var nm = jnFirst(k.sname), i, dots = [], sc = [18, 9, 14, 27], tot = [20, 10, 20, 30], names = ['문법', '주요구문', '독해어휘', '히즈어휘'];
    var cells = [], pass = 0;
    for (i = 0; i < 4; i += 1) {
      if (abs) { cells.push({ name: names[i], off: true, taken: false, score: '', total: '', borderColor: i < 3 ? '#E7E0CC' : 'transparent', pjHas: false, pjLb: '', pjBg: 'transparent', pjFg: 'transparent', pjBd: 'transparent' }); continue; }
      var s = Math.max(0, sc[i] - (n % 3)), ok = s / tot[i] >= 0.9;
      if (ok) pass += 1;
      cells.push({ name: names[i], off: false, taken: true, score: String(s), total: String(tot[i]), borderColor: i < 3 ? '#E7E0CC' : 'transparent',
        pjHas: true, pjLb: ok ? '통과' : '재시험', pjBg: ok ? '#DDF0E5' : '#FBF6E7', pjFg: ok ? '#1E5A3E' : '#8A6520', pjBd: ok ? '#8CC4A6' : '#DCBF73' });
    }
    for (i = 4; i >= 0; i -= 1) {
      var dd = dayStr(-(n * 2 + i * 2)), p = dd.split('-');
      dots.push({ lb: (+p[1]) + '/' + (+p[2]), a: i === 0 ? (abs ? '결석' : '출석') : (i === 3 ? '지각' : '출석'), td: i === 0 });
    }
    return {
      date: jnDot(ds), hasSessionN: true, sessionNum: String(40 - n), noSessionN: false, sessionLabel: (40 - n) + '회차',
      className: cn, studentTitle: jnTitle(nm), sinceDate: '2026.03.02',
      ck: abs ? { has: true, tl: false, in: '', out: '', hasOut: false, hasMsg: true, msg: '등원 기록이 없는 날이에요', msgFg: '#B23A2C' }
        : { has: true, tl: true, in: '17:5' + (n % 10), out: n === 0 ? '' : '20:0' + (n % 10), hasOut: n !== 0, hasMsg: false, msg: '', msgFg: '#6b6350' },
      attendance: abs ? '결석' : '출석', attTone: abs ? 'danger' : 'success',
      homework: abs ? '미완료' : '완료', hwTone: abs ? 'danger' : 'success',
      hasHwCheckList: !abs,
      hwCheckList: abs ? [] : [{ text: '문법 3단원 풀기', statusIcon: '○', statusColor: 'var(--green-600)' }, { text: '단어 12일차 외우기', statusIcon: '△', statusColor: '#B5882F' }],
      hwLateList: abs ? [] : [{ text: '단어 11일차 · 늦게 완료' }],
      mileageTotal: String(128 - n * 3), mileageDelta: abs ? '0' : '+3', deltaColor: 'var(--green-600)', mileagePct: abs ? 26 : 42,
      hasNextMilestone: true, nextMilestone: '골드까지 22점 남았습니다.', mileageReason: abs ? '출결 0 · 과제 0 · 시험 0' : '출결 0.2 · 과제 1 · 시험 1.5',
      tier: { name: '실버', label: '실버', labelColor: '#6A6A72' },
      exPass: { has: !abs, crit: 90, n: abs ? 0 : pass, m: abs ? 0 : 4 },
      cells: cells,
      dday: n === 0 ? '기말고사 D-12' : '', ddayLb: n === 0 ? '기말고사' : '', ddaySub: n === 0 ? '시험 대비 중입니다' : '', ddayVal: n === 0 ? 'D-12' : '',
      dday2: { has: false, lb: '', val: '' },
      wk: { has: true, n: 5, dots: dots, streak: abs ? 0 : 5 + n, hasNext: true, nD: jnLab(dayStr(2)), nHasT: true, nT: '18:00', nMk: n === 1, nNote: '' },
      wa: { has: n === 0, n: 46, wk: 3, wkHas: n === 0 },
      sesMile: { has: false, n: 0, line: '' },
      lessonLines: two ? [{ t: '[특강] 듣기 모의고사 1회 풀이' }] : [{ t: '1. 현재완료 계속 용법 · 예문 12개' }, { t: '2. 올림포스 13강 04~07번 지문 구조 읽기' }],
      prepLines: two ? [{ t: '듣기 2회 받아쓰기' }] : [{ t: '1. 문법 4단원 1~20번 풀기' }, { t: '2. 단어 13일차 외우기' }, { t: '3. 워크북 08번 쓰기 칸 채우기' }],
      teacherCommentLabel: 'A Note for You',
      comment: abs ? '오늘은 결석했어요. 다음 수업 과제를 꼭 확인하고 와요.' : (n === 0 ? '오늘 집중이 정말 좋았어요. 현재완료 예문을 스스로 만들어 본 것이 특히 훌륭했고, 지문 구조도 빠르게 잡았어요. 다음 시간에도 이 흐름 이어 가요!' : '꾸준히 잘하고 있어요.'),
      hasCmtQuote: false, cmtQuote: '', teacherSign: '— from Dana'
    };
  }
  function jnBodyM(k, ym, cn) {
    var nm = jnFirst(k.sname), p = ym.split('-'), i, dots = [], sess = [];
    var ys = [128, 104, 86, 98, 70, 62];
    for (i = 0; i < 6; i += 1) dots.push({ cx: String(60 + i * 100), cy: String(ys[i]), pct: (90 - Math.round(ys[i] / 4)) + '%', label: (+p[1]) + '/' + (3 + i * 4), lx: ((60 + i * 100) / 6).toFixed(2), lt: (ys[i] / 1.85).toFixed(2) });
    for (i = 0; i < 12; i += 1) sess.push({ d: (+p[1]) + '/' + (2 + i * 2), val: i === 5 ? '결석' : String(70 + i * 2), tag: i === 3 ? '지각' : '', bg: i === 5 ? '#FBE9E3' : (i === 3 ? '#FBF0C9' : '#EEF6F1'), fg: i === 5 ? '#9A3F33' : '#1E5A3E', bd: i === 5 ? '#E9A192' : (i === 3 ? '#E9D28A' : '#CFE5D8'), vsz: i === 5 ? '12px' : '15px', tip: (+p[1]) + '월 ' + (2 + i * 2) + '일' });
    return {
      monthLabel: p[0] + '년 ' + (+p[1]) + '월', totalSessions: 12, className: cn, sinceDate: '2026.03.02', studentTitle: jnTitle(nm),
      attMain: '11회', attDetail: '출석 10 · 지각 1 · 결석 1', hwRate: 92, overallAvg: 84, praise: '이달 과제 완료율 92%',
      mileageTotal: '128', mileageMonth: '+18', mileageMonthColor: 'var(--green-600)', mileagePct: 42,
      hasNextMilestone: true, nextMilestone: '골드까지 22점 남았습니다.', tier: { name: '실버', label: '실버', labelColor: '#6A6A72' },
      comment: '한 달 동안 정말 성실했어요. 독해 속도가 눈에 띄게 늘었습니다.', teacherCommentLabel: 'A Note for You', teacherSign: '— from Dana',
      mExam: { show: true, line: '11월 모의고사 84점 · 2등급', hasDelta: true, delta: '+6', deltaFg: '#1E5A3E' },
      mAcad: { show: true, title: '학원 시험 3회', chips: [{ name: '문법', txt: '82 → 90', diff: '+8', bg: '#DDF0E5', fg: '#1E5A3E', bd: '#8CC4A6' }] },
      hasHwSummary: true, hwSummary: [{ icon: '📘', text: '문법 4단원 문제 풀기', doneLabel: '완료 9', partialLabel: '일부 1', noneLabel: '' }],
      bars: [{ name: '문법', pct: 88, label: '88%' }, { name: '주요구문', pct: 76, label: '76%' }, { name: '독해어휘', pct: 91, label: '91%' }, { name: '히즈어휘', pct: 84, label: '84%' }],
      hasTrend: true, gridY: [{ y: 20, gy: 10.81, label: '100' }, { y: 92, gy: 49.73, label: '50' }, { y: 164, gy: 88.65, label: '0' }],
      trendPath: 'M60,128 L160,104 L260,86 L360,98 L460,70 L560,62', trendArea: 'M60,128 L160,104 L260,86 L360,98 L460,70 L560,62 L560,164 L60,164 Z', trendDots: dots,
      hasMoDelta: true, moPrevLabel: '지난달 78%', moCurPct: '84%', moDeltaBg: '#DDF0E5', moDeltaCol: '#1E5A3E', moDeltaTxt: '+6%p',
      moChips: [{ name: '문법', txt: '+8', bg: '#EEF6F1', col: '#1E5A3E' }, { name: '주요구문', txt: '-2', bg: '#FBE9E3', col: '#9A3F33' }],
      hasComp: true, compZoom: '세로축 50~100 확대', compGridPath: 'M 36 20.0 L 550 20.0 M 36 80.0 L 550 80.0 M 36 140.0 L 550 140.0',
      compGridY: [{ label: '100', top: '12.05%' }, { label: '75', top: '48.19%' }, { label: '50', top: '84.34%' }],
      compSeries: [{ name: '문법', color: '#B3A3EA', path: 'M 80 90 L 300 70 L 520 50', dotPath: 'M 77.0 90 a 3 3 0 1 0 6 0 a 3 3 0 1 0 -6 0' },
        { name: '주요구문', color: '#8FB8E3', path: 'M 80 100 L 300 96 L 520 104', dotPath: 'M 517.0 104 a 3 3 0 1 0 6 0 a 3 3 0 1 0 -6 0' }],
      compXLabels: [{ label: '9월', left: '14.29%' }, { label: '10월', left: '53.57%' }, { label: '11월', left: '92.86%' }],
      ovPath: 'M 80 95 L 300 80 L 520 70', ovArea: 'M 80 95 L 300 80 L 520 70 L 520 140 L 80 140 Z', ovDotPath: 'M 515.8 70 a 4.2 4.2 0 1 0 8.4 0 a 4.2 4.2 0 1 0 -8.4 0',
      ovEnd: { on: true, top: '33.13%', label: '종합 84' },
      sessions: sess
    };
  }
  function jnBodyX(k, cn) {
    var nm = jnFirst(k.sname);
    return {
      className: cn, examCount: 4, latestDate: jnDot(dayStr(-4)), sinceDate: '2026.03.02', studentTitle: jnTitle(nm),
      hasTrendCats: true, trendCats: [{ color: '#8CC4A6', fg: '#1E5A3E', name: '모의고사', countLabel: '2회', trendPath: 'M60,120 L310,90' }, { color: '#E9C46A', fg: '#7A5410', name: '학교시험', countLabel: '2회', trendPath: 'M185,110 L560,70' }],
      hasTrendDelta: true, trendDeltas: [{ name: '모의고사', from: '72', to: '84', diff: '+12', bg: '#DDF0E5', fg: '#1E5A3E', bd: '#8CC4A6' }],
      gridY: [{ y: 20, gy: 11.11, label: '100' }, { y: 90, gy: 50, label: '50' }, { y: 160, gy: 88.89, label: '0' }],
      trendPts: [{ cx: '60.0', cy: '120.0', r: '5', color: '#8CC4A6', fill: '#fff', label: '26.09.03', pct: '72', lx: '9.68', lt: '66.67', pbg: '#DDF0E5', pfg: '#1E5A3E', showLbl: true, showVal: true },
        { cx: '185.0', cy: '110.0', r: '5', color: '#E9C46A', fill: '#fff', label: '26.10.14', pct: '78', lx: '29.84', lt: '61.11', pbg: '#FBF0C9', pfg: '#7A5410', showLbl: true, showVal: true },
        { cx: '310.0', cy: '90.0', r: '5', color: '#8CC4A6', fill: '#fff', label: '26.10.21', pct: '84', lx: '50.00', lt: '50.00', pbg: '#DDF0E5', pfg: '#1E5A3E', showLbl: true, showVal: true },
        { cx: '560.0', cy: '70.0', r: '6.5', color: '#E9C46A', fill: '#E9C46A', label: jnDot(dayStr(-4)).slice(2), pct: '91', lx: '90.32', lt: '38.89', pbg: '#FBF0C9', pfg: '#7A5410', showLbl: true, showVal: true }],
      trendLast: { color: '#E9C46A', cx: '560.0', cy: '70.0' }, trendTotalLabel: '전체 4회', trendZoom: '',
      hasWeak: true, weakSummary: '최근 3회 시험 기준', weakTop: '빈칸 추론',
      weakTypes: [{ name: '빈칸 추론', label: '4회 · 38%', hitLabel: '오답 4회', pct: 38, recent: true, color: '#E9A192' }, { name: '어법', label: '2회 · 19%', hitLabel: '오답 2회', pct: 19, recent: false, color: '#E9C46A' }],
      examRows: [{ catTone: 'accent', category: '학교시험', title: '2학기 기말고사', date: jnDot(dayStr(-4)), scoreLabel: '91점', hasGrade: true, gradeLabel: '1등급', hasWrong: true, wrongTypes: [{ label: '빈칸 추론' }] },
        { catTone: 'info', category: '모의고사', title: '10월 전국연합', date: '2026.10.21', scoreLabel: '84점', hasGrade: true, gradeLabel: '2등급', hasWrong: false, wrongTypes: [] }],
      exNote: { show: true, cardText: '기말고사에서 큰 폭으로 올랐어요. 빈칸 추론만 조금 더 다듬어요.', hasSign: true, sign: '— from Dana', cap: '' }
    };
  }
  function jnSeed(d, k) {
    var c1 = (k.cls && k.cls[0]) || 'c-none', cn1 = jnCn(d, c1), rows = [], offs = [2, 3, 5, 7, 9, 12, 14], i, ds, up;
    for (i = 0; i < offs.length; i += 1) {
      ds = dayStr(-offs[i]);
      up = pgts(atMs(-offs[i], 21, 10));
      rows.push({ kind: 'd', cls: c1, cn: cn1, dk: ds, v: 1, at: up, up: up, off: false, body: jnBodyD(k, ds, cn1, i, offs[i] === 9, false) });
      if (offs[i] === 3) {
        up = pgts(atMs(-3, 21, 40));
        rows.push({ kind: 'd', cls: 'c-jx2', cn: jnCn(d, 'c-jx2'), dk: ds, v: 1, at: up, up: up, off: false, body: jnBodyD(k, ds, jnCn(d, 'c-jx2'), i, false, true) });
      }
    }
    var ym = dayStr(-35).slice(0, 7);
    up = pgts(atMs(-6, 20, 0));
    rows.push({ kind: 'm', cls: c1, cn: cn1, dk: ym, v: 1, at: up, up: up, off: false, body: jnBodyM(k, ym, cn1) });
    up = pgts(atMs(-4, 22, 0));
    rows.push({ kind: 'x', cls: c1, cn: cn1, dk: '', v: 1, at: up, up: up, off: false, body: jnBodyX(k, cn1) });
    return rows;
  }
  function jnEvents(d, k) {
    var c1 = (k.cls && k.cls[0]) || 'c-none', cn1 = jnCn(d, c1);
    if (JNO && JNO.c) return JNO.c;
    if (JN !== 2 && JN !== 3) return [];
    return [
      { k: 'time', dk: dayStr(0), cls: c1, cn: cn1, st: '19:00', en: '21:00', ost: '18:00', oen: '20:00', why: '' },
      { k: 'off', dk: dayStr(1), cls: c1, cn: cn1, why: '학교 시험' },
      { k: 'move', dk: dayStr(1), to: dayStr(3), cls: c1, cn: cn1, st: '19:00', en: '21:00', why: '' },
      { k: 'closed', dk: dayStr(2), why: '개교기념일' },
      { k: 'held', dk: dayStr(3), cls: c1, cn: cn1, why: '성탄절', st: '10:00', en: '12:00' },
      { k: 'closed', dk: dayStr(4), why: '학원 행사' }
    ];
  }
  function jnRowsOf(d, k) {
    if (JNO && JNO.j) return JNO.j;
    if (JN !== 1 && JN !== 3) return [];
    if (!JNSTORE[k.sid]) JNSTORE[k.sid] = jnSeed(d, k);
    return JNSTORE[k.sid];
  }
  function jnOut(r) { return { kind: r.kind, cls: r.cls, cn: r.cn, dk: r.dk, v: r.v, at: r.at, up: r.up, body: r.body }; }
  function lec_feed_me(d, a) {
    var k = findKey(d, a.p_key), now = pgts(nowMs()), rows, live, dd, mm, x, sel = [], i, j, after, nn, m0, gone = [], hit;
    JNCALLS.push({ after: a.p_after, n: a.p_n, pick: a.p_pick ? clone(a.p_pick) : null });
    if (!k) return { ok: false, err: 'key' };
    /* 운영 함수의 속 오류 답(12-08 SQL 보고 §1-3): 빈 답 · now = 받은 p_after 그대로(처음이면 null) */
    if (JNERR) return a.p_pick ? { ok: true, v: 1, now: a.p_after || null, j: [] } :
      { ok: true, v: 1, now: a.p_after || null, j: [], gone: [], dd: [], mm: [], x: 0, c: [], n: null, b: null, un: 0 };
    rows = jnRowsOf(d, k);
    live = rows.filter(function (r) { return r && !r.off; });
    if (a.p_pick && typeof a.p_pick === 'object') {
      hit = live.filter(function (r) { return r.kind === a.p_pick.kind && r.cls === str(a.p_pick.cls) && r.dk === str(a.p_pick.dk); });
      return { ok: true, v: 1, now: now, j: hit.length ? [jnOut(hit[0])] : [] };
    }
    function byDk(p, q) { if (p.dk !== q.dk) return p.dk < q.dk ? 1 : -1; return tms(q.up) - tms(p.up); }
    dd = live.filter(function (r) { return r.kind === 'd'; }).sort(byDk);
    mm = live.filter(function (r) { return r.kind === 'm'; }).sort(byDk);
    x = live.filter(function (r) { return r.kind === 'x'; });
    nn = a.p_n == null ? 6 : Math.max(1, Math.min(12, a.p_n | 0));
    sel = dd.slice(0, nn);
    if (mm.length) { m0 = mm[0].dk; for (i = 0; i < mm.length; i += 1) { if (mm[i].dk === m0) sel.push(mm[i]); } }
    for (i = 0; i < x.length; i += 1) sel.push(x[i]);
    after = a.p_after == null ? null : tms(a.p_after);
    if (after != null) {
      sel = sel.filter(function (r) { return tms(r.up) > after; });
      for (j = 0; j < rows.length; j += 1) { if (rows[j].off && tms(rows[j].up) > after) gone.push({ kind: rows[j].kind, cls: rows[j].cls, dk: rows[j].dk }); }
    }
    return {
      ok: true, v: 1, now: now, j: sel.map(jnOut), gone: gone,
      dd: dd.slice(0, 60).map(function (r) { return [r.dk, r.cls]; }),
      mm: mm.slice(0, 12).map(function (r) { return [r.dk, r.cls]; }),
      x: x.length ? 1 : 0, c: clone(jnEvents(d, k)), n: null, b: null, un: 0
    };
  }
  IMPL.lec_feed_me = lec_feed_me;
  SIG.lec_feed_me = { p_key: 'text', p_after: 'text?', p_n: 'int?', p_pick: 'json?' };
  w.LecMock.noJn = function (on) { if (on !== undefined) NOJN = !!on; return NOJN; };
  w.LecMock.jnErr = function (on) { if (on !== undefined) JNERR = !!on; return JNERR; };   /* 속 오류 빈 답 흉내 */
  w.LecMock.jn = function (o) {
    if (o === null) { JNO = null; JNSTORE = {}; return null; }
    if (o && typeof o === 'object') JNO = { j: o.j ? clone(o.j) : (JNO && JNO.j) || undefined, c: o.c ? clone(o.c) : (JNO && JNO.c) || undefined, news: o.news !== undefined ? !!o.news : (JNO ? JNO.news : undefined) };
    return clone(JNO);
  };
  /* 한 줄 고침: sel = {kind, cls?, dk} · fix = {body: {덮을 칸}, off: 참/거짓} · up = 지금(다음 p_after 부름에 실려 감) */
  w.LecMock.jnTouch = function (sel, fix) {
    var lists = [], n = 0, s;
    if (JNO && JNO.j) lists.push(JNO.j);
    for (s in JNSTORE) { if (has(JNSTORE, s)) lists.push(JNSTORE[s]); }
    lists.forEach(function (L0) {
      L0.forEach(function (r) {
        if (r.kind !== sel.kind || r.dk !== sel.dk || (sel.cls != null && r.cls !== sel.cls)) return;
        if (fix && fix.body) { for (var q in fix.body) { if (has(fix.body, q)) r.body[q] = fix.body[q]; } }
        if (fix && fix.off !== undefined) r.off = !!fix.off;
        r.up = pgts(nowMs() + 1000);
        n += 1;
      });
    });
    return n;
  };
  w.LecMock.jnCalls = function (clear) { var o = clone(JNCALLS); if (clear) JNCALLS = []; return o; };
  /* 2판 시험용: 지금 줄 목록 사본(LecMock.jn 이 준 것 · 없으면 처음 받은 학생의 ?jn 씨앗) · 새 줄 하나 더함(up = 지금 · body · 반을 안 주면 같은 종류 첫 줄에서) */
  function jnList() { var s; if (JNO && JNO.j) return JNO.j; for (s in JNSTORE) { if (has(JNSTORE, s)) return JNSTORE[s]; } return null; }
  w.LecMock.jnRows = function () { var L0 = jnList(); return L0 ? clone(L0) : null; };
  w.LecMock.jnAdd = function (r) {
    var L0 = jnList(), t = null, i, q;
    if (!L0 || !r || typeof r !== 'object') return 0;
    for (i = 0; i < L0.length && !t; i += 1) { if (L0[i].kind === r.kind) t = L0[i]; }
    r = clone(r);
    if (r.cls == null) r.cls = t ? t.cls : 'c-none';
    if (r.cn == null) r.cn = t ? t.cn : '';
    if (!r.body) r.body = t ? clone(t.body) : {};
    if (r.fix) { for (q in r.fix) { if (has(r.fix, q)) r.body[q] = r.fix[q]; } delete r.fix; }
    r.v = 1; r.off = false; r.up = r.at = pgts(nowMs() + 1000);
    L0.push(r);
    return L0.length;
  };

  /* ======================================================= JN2 (12-08 · §8-JN2) 학원 공지 · 소식함(흉내)
     답 꼴 = repo-jn2-sql class-setup.sql 의 lec__ntc_feed · lec_feed_seen 그대로:
       lec_feed_me(한 장 받기 p_pick 아님 · ok 답) 에 n(바뀐 것만 · p_after 뒤 up) · nid([[id, 읽음]] · 최근 30 · 읽음은 꼭 확인만 뜻 있음) · un(안 읽은 꼭 확인 14일 안) · np 를 덧붙임
       꺼짐 = n:null · nid:null · un:0 · np:0 · 속 오류 = n:null · un:0 · nid · np 열쇠 없음 / lec_feed_seen(p_key, p_ids uuid[]) → {ok:true, n:새로 적은 수} · 열쇠 없음 {ok:false, err:'key'} · 꺼짐 {ok:true, n:0}
     기본 = 켜짐 · 0건 · ?nont=1 / LecMock.noNt(true) 꺼짐 · ?nt=1 안 읽은 꼭 확인 + 안내(표 · 고침) + 소식 · np 1 · ?nt=2 읽은 꼭 확인 + 안내 ·
     ?nt=3 30건(제목 60자 · 본문 1000자 · 긴 낱말) · ?nt=4 = ?nt=1 + 본문이 늘 안 오는 id 하나(빠진 본문 메우기 시험) ·
     ?nojn=1 · ?oldsql=1 = lec_feed_seen 도 없음(404) · 이름 · 글은 모두 가짜 · id 는 00000000- 으로 시작하지 않음 */
  var NT = 0, NONT = false, NTL = [], NTREAD = {}, NTMISS = {}, NTNP = -1, NTCALLS = [], NTFAIL = '', NTSEQ = 0, NTERR = 0;
  try { NT = +((/[?&]nt=([1234])(&|$)/.exec(w.location.search) || [])[1]) || 0; } catch (e) { NT = 0; }
  try { NONT = /[?&]nont=1(&|$)/.test(w.location.search); } catch (e) { NONT = false; }
  var NT_UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/;
  function ntId() { var s = String(++NTSEQ); while (s.length < 12) s = '0' + s; return '7e570000-0000-4000-8000-' + s; }
  function ntMk(o, ago) {
    var t = nowMs() - (ago || 0), x = {
      id: o.id || ntId(), kind: o.k || 'info', title: str(o.t), body: o.b == null ? '' : str(o.b), rows: isArr(o.r) ? clone(o.r) : [],
      by: o.by === undefined ? '히즈어학원' : str(o.by), made: t, upd: o.up != null ? o.up : t, ed: o.ed ? 1 : 0, del: false,
      cls: isArr(o.cls) ? o.cls.slice(0) : null, rdAll: !!o.rdAll
    };
    return x;
  }
  function ntSeed() {
    var H = 3600000, D = 86400000, i, w0 = '', b0 = '';
    NTL = []; NTREAD = {}; NTMISS = {};
    if (NT === 1 || NT === 4) {
      NTL.push(ntMk({ k: 'must', t: '12월 24일(목) 휴원 안내', b: '성탄절 전날이라 하루 쉽니다.\n보강은 반마다 따로 알려 드려요.', r: [['날짜', '12월 24일(목)'], ['보강', '반마다 따로 안내']] }, 2 * H));
      NTL.push(ntMk({ k: 'info', t: '겨울방학 시간표 안내', b: '방학 동안은 오후 반으로 모입니다.\n자세한 반별 시간은 표를 보세요.', r: [['기간', '12.29 ~ 2.27'], ['수업', '오후 2시 ~ 6시'], ['준비물', '영어노트 · 필기구']], by: '이연습 선생님', ed: 1, up: nowMs() - 3 * H }, D));
      NTL.push(ntMk({ k: 'news', t: '12월 단어왕 소식', b: '이번 달 단어 시험을 꾸준히 본 학생이 많았어요. 다음 달도 함께해요.' }, 2 * D));
      NTNP = NTNP < 0 ? 1 : NTNP;
    }
    if (NT === 4) { NTL.unshift(ntMk({ k: 'must', t: '본문이 늦게 오는 공지', b: '이 글은 빠진 본문 메우기 시험용이에요.' }, H)); NTMISS[NTL[0].id] = 'all'; }
    if (NT === 2) {
      NTL.push(ntMk({ k: 'must', t: '학부모 상담 주간 안내', b: '다음 주는 학부모 상담 주간입니다.', rdAll: true }, 5 * H));
      NTL.push(ntMk({ k: 'info', t: '교재 대금 안내', b: '새 교재가 들어왔어요.', r: [['금액', '15,000원']] }, 8 * H));
    }
    if (NT === 3) {
      for (i = 0; i < 6; i += 1) w0 += 'Supercalifragilistic';
      while (b0.length < 1000) b0 += '긴 본문 시험 줄입니다. ' + (b0.length % 300 < 40 ? w0 + ' ' : '') + '\n';
      b0 = b0.slice(0, 1000);
      for (i = 0; i < 30; i += 1) {
        NTL.push(ntMk({ k: i % 3 === 0 ? 'must' : (i % 3 === 1 ? 'info' : 'news'), t: ('제목이 아주 긴 공지 ' + (i + 1) + '번 · 넘침 시험 · 가나다라마바사아자차카타파하 가나다라마바사아자차카타파하').slice(0, 60),
          b: b0, r: [['항목이 꽤 긴 이름', 'https://example.com/' + w0], ['둘째', '값']], by: i % 2 ? '이연습 선생님' : '히즈어학원' }, i * 6 * 3600000 + 60000));
      }
    }
  }
  var NTINIT = false;   /* 처음 쓸 때 심음(불러올 때는 Lec 이 아직 없음) */
  function ntInit() { if (!NTINIT) { NTINIT = true; ntSeed(); if (NTNP < 0) NTNP = 0; } }
  function ntVis(k) {
    var lim = nowMs() - 90 * 86400000;
    return NTL.filter(function (x) {
      var i;
      if (x.del || x.made <= lim) return false;
      if (!x.cls) return true;
      for (i = 0; i < x.cls.length; i += 1) { if (k.cls && k.cls.indexOf(x.cls[i]) >= 0) return true; }
      return false;
    }).sort(function (p, q) { return q.made - p.made || (p.id < q.id ? -1 : 1); }).slice(0, 30);
  }
  function ntRd(x, k) { return x.rdAll || !!NTREAD[x.id + '|' + k.sid]; }
  function ntOut(x) {
    return { id: x.id, k: x.kind, t: x.title, b: x.body, r: clone(x.rows), by: x.by, at: pgts(x.made), up: pgts(x.upd), ed: x.ed };
  }
  /* 1차 lec_feed_me 답에 공지 칸을 덧붙임(SQL: p_pick 없음 · 1차 ok 일 때만 v_r || lec__ntc_feed) */
  function ntAdd(r, d, a) {
    var k, v, after, lim14 = nowMs() - 14 * 86400000, nid = [], n = [], un = 0, i, x;
    if (!r || r.ok !== true || a.p_pick) return r;
    if (JNERR) return r;   /* 2판(검수 R9 ②): 바깥 속 오류 빈 답 = n:null · nid 열쇠 없음(SQL 그대로) */
    r.now = pgts(nowMs() - 10000);   /* 2판(검수 R9 ③): SQL = now() − 10초 */
    ntInit();
    if (NONT) { r.n = null; r.nid = null; r.un = 0; r.np = 0; return r; }
    if (NTERR) { if (NTERR > 0) NTERR -= 1; r.n = null; r.un = 0; delete r.nid; delete r.np; return r; }   /* 공지 쪽 속 오류(SQL: 안쪽 예외 = 1차 답 그대로 = n:null · un:0 · nid · np 열쇠 없음 — 검수 R9 ①) */
    k = findKey(d, a.p_key);
    if (!k) return r;
    v = ntVis(k);
    after = a.p_after == null ? null : tms(a.p_after);
    for (i = 0; i < v.length; i += 1) {
      x = v[i];
      nid.push([x.id, x.kind === 'must' && ntRd(x, k) ? 1 : 0]);
      if ((after == null || x.upd > after) && !(NTMISS[x.id] === 'all' || (NTMISS[x.id] === 'after' && after != null))) n.push(ntOut(x));
      if (x.kind === 'must' && !ntRd(x, k) && x.made > lim14) un += 1;
    }
    r.n = n; r.nid = nid; r.un = un; r.np = NTNP === 1 ? 1 : 0;
    return r;
  }
  function lec_feed_seen(d, a) {
    var k, v, ok = {}, n = 0, i, ids;
    NTCALLS.push({ ids: isArr(a.p_ids) ? a.p_ids.slice(0) : a.p_ids });
    if (OLD || NOJN) throw httpErr(404, 'PGRST202', 'Could not find the function public.lec_feed_seen');
    if (NTFAIL === 'old') throw httpErr(404, 'PGRST202', 'Could not find the function public.lec_feed_seen');
    if (NTFAIL === 'net') throw httpErr(503, '', 'Service Unavailable');
    ntInit();
    ids = isArr(a.p_ids) ? a.p_ids : [];
    for (i = 0; i < ids.length; i += 1) { if (typeof ids[i] !== 'string' || !NT_UUID.test(ids[i].toLowerCase())) throw httpErr(400, '22P02', 'invalid input syntax for type uuid: p_ids'); }
    k = findKey(d, a.p_key);
    if (!k) return { ok: false, err: 'key' };
    if (NONT) return { ok: true, n: 0 };
    v = ntVis(k);
    for (i = 0; i < v.length; i += 1) { if (v[i].kind === 'must') ok[v[i].id] = 1; }
    for (i = 0; i < ids.length && i < 30; i += 1) {
      if (ok[ids[i].toLowerCase()] && !NTREAD[ids[i].toLowerCase() + '|' + k.sid]) { NTREAD[ids[i].toLowerCase() + '|' + k.sid] = 1; n += 1; }
    }
    return { ok: true, n: n };
  }
  IMPL.lec_feed_me = function (d, a) { return blAdd(ntAdd(lec_feed_me(d, a), d, a), d, a); };

  /* ======================================================= JN3 (12-08) 학원 블로그 카드(흉내)
     답 꼴 = repo-jn3-sql 49f17cb class-setup.sql 의 lec__blog_feed · lec_feed_me 그대로:
       한 장 받기(p_pick) · 열쇠 없음 = b 칸 없음 / 바깥 속 오류(jnErr) = b:null / 공지 꺼짐 · 공지 속 오류여도 블로그는 따로 채움
       꺼짐 = b:null · 켜짐 0건 = [] · 있으면 [{no, t, s, g, u, at}] (최근순 · 8줄까지 · t 120자 · s 90자(넘치면 89자 + …) · g = https://blogthumb.pstatic.net/… 또는 '' ·
       u = https://blog.naver.com/his-language/ + no · at = YYYY-MM-DDTHH:MI:SS.MSZ)
     스위치: (없음) 꺼짐(b:null) · ?bl=1 네 장(그림 셋 · 그림 없음 하나 · 긴 제목 · 빈 요약) · ?bl=2 켜짐 0장 · ?bl=3 여덟 장 + 나쁜 줄 셋
       (번호가 글자 · 번호 없음 · 제목 빔 / 좋은 줄 가운데 그림 http:// · 그림 다른 곳 · 제목에 <script> · 요약에 <img> · 이상한 u · m.blog u) ·
       ?bl=4 b 칸 없음(이상한 답) · ?bl=5 한 장 · ?bl=6 여덟 장(모두 그림) / LecMock.bl(n) · LecMock.blRows([…]) · LecMock.blCalls()
     그림 주소는 실제 네이버를 부르지 않게 없는 길(…/mock/…) — 시험은 그림 요청을 가로채 답함 · 글은 모두 지어낸 것 */
  var BL = 0, BLROWS = null;
  try { BL = +((/[?&]bl=([1-6])(&|$)/.exec(w.location.search) || [])[1]) || 0; } catch (e) { BL = 0; }
  function blIso(ms) { return new Date(Math.floor(ms)).toISOString(); }
  function blRow(no, t, s, g, ago, u) {
    return { no: no, t: t, s: s, g: g === undefined ? 'https://blogthumb.pstatic.net/mock/' + no + '.jpg?type=s3' : g,
      u: u === undefined ? 'https://blog.naver.com/his-language/' + no : u, at: blIso(nowMs() - (ago || 0)) };
  }
  function blSum(x) { return x.length > 90 ? x.slice(0, 89) + '…' : x; }
  function blMake(m) {
    var D = 86400000, o = [], i, tt = ['포항이동고 내신, 고1 영어 수행평가 비율과 시험 범위', '2027 수능 영어, 지금부터 준비할 세 가지', '히즈어학원 겨울방학 특강 안내',
      '포항제철중 2학년 기말 영어 분석', '고2 모의고사 영어 빈칸 문항 다시 보기', '중학생 영어 단어, 매일 20개면 충분할까', '수행평가 영어 말하기 준비하는 법', '12월 학원 소식 모음'];
    if (m === 1) {
      o.push(blRow('224507551710', tt[0], blSum('이번 2학기 기말은 수행평가 비율이 높아져서 지필 범위와 함께 꼼꼼히 챙겨야 합니다. 범위와 준비 순서를 정리했어요. 끝까지 읽어 보세요.'), undefined, 3 * 3600000));
      o.push(blRow('224506000001', '제목이 아주 긴 글 — 포항 고등학교 영어 내신 대비, 학교별로 어디가 다르고 무엇부터 준비하면 좋을지 한 번에 정리했습니다', '', undefined, D));
      o.push(blRow('224505000002', tt[1], '수능 영어는 절대평가라도 1등급 비율이 해마다 달라요.', '', 2 * D));
      o.push(blRow('224504000003', tt[2], '겨울방학 동안 학년별 특강을 엽니다. 시간표와 신청 방법을 알려 드려요.', undefined, 4 * D));
      return o;
    }
    if (m === 2) return [];
    if (m === 5) return [blRow('224507551710', tt[0], '이번 2학기 기말은 수행평가 비율이 높아졌어요.', undefined, 3 * 3600000)];
    if (m === 6) { for (i = 0; i < 8; i += 1) o.push(blRow(String(224507551710 - i * 1000), tt[i], '요약 ' + (i + 1) + ' · 이 글에서 다루는 내용을 짧게 줄였어요.', undefined, i * D + 3600000)); return o; }
    if (m === 3) {
      o.push({ no: 'abc12345', t: '번호가 글자인 줄', s: '', g: '', u: 'https://blog.naver.com/his-language/abc12345', at: blIso(nowMs()) });
      o.push({ t: '번호가 없는 줄', s: '', g: '', u: '', at: blIso(nowMs()) });
      o.push(blRow('224509999999', '', '제목이 빈 줄', undefined, 0));
      o.push(blRow('224508000001', '<script>window.__blx = 1;</script>제목에 태그 꼴 글자', '<img src=x onerror="window.__blx=2">요약에도 태그 꼴', undefined, 3600000));
      o.push(blRow('224508000002', '그림이 http:// 인 글', '그림 자리는 종이색 칸', 'http://blogthumb.pstatic.net/mock/224508000002.jpg?type=s3', 2 * 3600000));
      o.push(blRow('224508000003', '그림이 다른 곳인 글', '그림 자리는 종이색 칸', 'https://evil.example/x.jpg', 3 * 3600000));
      o.push(blRow('224508000004', '주소가 이상한 글(누를 수 없음)', '이 카드는 누를 수 없어요', undefined, 4 * 3600000, 'javascript:alert(1)'));
      o.push(blRow('224508000005', '모바일 주소로 온 글', '누르면 네이버 블로그로', undefined, 5 * 3600000, 'https://m.blog.naver.com/his-language/224508000005'));
      o.push(blRow('224508000006', '분류 &lt;b&gt; 꼴 &amp; 3 < 5 글자', '«<올림포스 기본2>» 같은 꺾쇠 글은 그대로', undefined, 6 * 3600000));
      o.push(blRow('224508000007', tt[3], '평범한 카드', undefined, D));
      o.push(blRow('224508000008', tt[4], '평범한 카드', undefined, 2 * D));
      return o;
    }
    return null;
  }
  /* 공지 칸 뒤에 블로그 칸(SQL: 제 begin … exception 안 · 공지 꺼짐 · 공지 속 오류와 상관없음) */
  function blAdd(r, d, a) {
    if (!r || r.ok !== true || a.p_pick) return r;
    if (JNERR) return r;   /* 바깥 속 오류 빈 답 = b:null 그대로 */
    if (!findKey(d, a.p_key)) return r;
    if (BL === 4 && !BLROWS) { delete r.b; return r; }
    r.b = BLROWS ? clone(BLROWS) : blMake(BL);
    return r;
  }
  /* 스위치 바꿈(0 = 꺼짐 · 1~6 = 위 꼴) · BLROWS 는 비움 */
  w.LecMock.bl = function (m) { if (m !== undefined) { BL = m | 0; BLROWS = null; } return BL; };
  /* 줄을 직접 줌(null = 스위치로 되돌림) · 들어간 그대로 답에 실림 */
  w.LecMock.blRows = function (rows) { BLROWS = rows === null ? null : clone(rows); return clone(BLROWS); };
  w.LecMock.blMake = function (m) { return blMake(m); };
  IMPL.lec_feed_seen = lec_feed_seen;
  SIG.lec_feed_seen = { p_key: 'text', p_ids: 'uuidarr' };

  /* ======================================================= PVN (12-14 · §8-277) lec_feed_pv — 학생 화면 미리 보기의 소식(흉내 · 선생님 함수)
     답 꼴 = class-setup.sql PVN 절 lec_feed_pv 그대로: 선생님 아님 {ok:false, err:'auth'} · {ok, v, n, nid, un, np 0, b}
       미리 보는 반(p_cls)의 가짜 학생 한 명 = 그 반 공지 + 전체 공지 · 읽음 없음(nid 둘째 = 0 · un = 14일 안 꼭 확인 수) · 꺼짐(?nont=1) = n · nid null
       블로그 = 학생 흉내(blAdd)와 같은 줄(?bl= · 학교 거름은 흉내에 없음 · 학생 흉내와 같음) · 쓰지 않음(읽음 · 대기열 0)
     ?nopv=1 / LecMock.noPv(true) = PVN 을 안 넣은 서버(404 · 미리 보기는 전처럼 소식 없음) */
  var NOPV = false, PVCALLS = [];
  try { NOPV = /[?&]nopv=1(&|$)/.test(w.location.search); } catch (e) { NOPV = false; }
  function lec_feed_pv(d, a) {
    var cls = str(a.p_cls).replace(/^\s+|\s+$/g, '').slice(0, 80), v, nid = [], n = [], un = 0, lim14 = nowMs() - 14 * 86400000, i, x, b;
    PVCALLS.push({ cls: a.p_cls, sch: a.p_sch });
    if (!ME) return { ok: false, err: 'auth' };
    ntInit();
    b = BLROWS ? clone(BLROWS) : blMake(BL);
    if (NONT) return { ok: true, v: 1, n: null, nid: null, un: 0, np: 0, b: b };
    v = ntVis({ cls: cls ? [cls] : [] });
    for (i = 0; i < v.length; i += 1) {
      x = v[i];
      nid.push([x.id, 0]);
      n.push(ntOut(x));
      if (x.kind === 'must' && x.made > lim14) un += 1;
    }
    return { ok: true, v: 1, n: n, nid: nid, un: un, np: 0, b: b };
  }
  STAFF.lec_feed_pv = lec_feed_pv;
  SIG.lec_feed_pv = { p_cls: 'text?', p_sch: 'text?' };
  w.LecMock.noPv = function (on) { if (on !== undefined) NOPV = !!on; return NOPV; };
  w.LecMock.pvCalls = function (clear) { var o = clone(PVCALLS); if (clear) PVCALLS = []; return o; };
  function ntFind(id) { var i; ntInit(); for (i = 0; i < NTL.length; i += 1) { if (NTL[i].id === id) return NTL[i]; } return null; }
  /* 공지 쪽 속 오류 흉내: n = 다음 n 번 답을 n:null 로(-1 = 풀 때까지 늘) · 0 = 풂 */
  w.LecMock.ntErr = function (n) { if (n !== undefined) NTERR = n === true ? -1 : (n | 0); return NTERR; };
  w.LecMock.noNt = function (on) { if (on !== undefined) NONT = !!on; return NONT; };
  w.LecMock.ntNp = function (v) { ntInit(); if (v !== undefined) NTNP = v ? 1 : 0; return NTNP === 1 ? 1 : 0; };
  /* 새 공지 · o = {k, t, b, r, by, cls, ago(ms 전)} → id */
  w.LecMock.ntPut = function (o) { ntInit(); var x = ntMk(o || {}, (o && o.ago) || 0); x.upd = Math.max(x.upd, nowMs() + 1000); NTL.push(x); return x.id; };
  /* 내림(다음 답의 nid 에서 빠짐) */
  w.LecMock.ntDel = function (id) { var x = ntFind(id); if (!x) return false; x.del = true; return true; };
  /* 고침(제목 · 본문 · 표 · up = 지금 + 1초 · ed 1 · 올린 때 그대로) */
  w.LecMock.ntEdit = function (id, o) {
    var x = ntFind(id);
    if (!x) return false;
    o = o || {};
    if (o.t !== undefined) x.title = str(o.t);
    if (o.b !== undefined) x.body = str(o.b);
    if (o.r !== undefined) x.rows = clone(o.r);
    x.ed = 1; x.upd = nowMs() + 1000;
    return true;
  };
  /* 본문을 안 보냄: mode 'all'(늘) · 'after'(p_after 가 있을 때만) · null(풂) */
  w.LecMock.ntMiss = function (id, mode) { if (mode) NTMISS[id] = mode; else delete NTMISS[id]; return clone(NTMISS); };
  /* lec_feed_seen 실패 흉내: 'net'(503) · 'old'(404) · ''(풂) */
  w.LecMock.ntSeenFail = function (m) { if (m !== undefined) NTFAIL = m || ''; return NTFAIL; };
  w.LecMock.ntCalls = function (clear) { var o = clone(NTCALLS); if (clear) NTCALLS = []; return o; };
  w.LecMock.ntReads = function () { ntInit(); return clone(NTREAD); };
  w.LecMock.ntList = function () { ntInit(); return NTL.map(function (x) { return { id: x.id, k: x.kind, t: x.title, del: x.del }; }); };
  /* 처음대로(m = 0~4 · 없으면 지금 스위치) */
  w.LecMock.ntReset = function (m) {   /* 새 id · up = 지금 + 1초(다음 p_after 답에 실려 감) */
    var i;
    NTINIT = true; if (m !== undefined) NT = m | 0; NTNP = -1; ntSeed(); if (NTNP < 0) NTNP = 0;
    for (i = 0; i < NTL.length; i += 1) NTL[i].upd = Math.max(NTL[i].upd, nowMs() + 1000);
    return NTL.length;
  };

  // VC1 학생
  /* ======================================================= VC1 히즈톡(12-09 · 12-10) 학생 쪽 흉내 — lec_voice_put · lec_voice_me · lec_voice_del · lec_feed_me 의 vo 칸
     답 꼴 = voice_build_brief.md «서버 ↔ 앱 약속(VC1)» + 12-10 p_cid(같은 열쇠 + 같은 보냄 번호 = 같은 답 · 줄은 하나)
     스위치: (없음) 꺼짐(feed 에 vo 칸 없음 · me = {on:false} · put = 'off') · ?vo=1 켬(담당 선생님 = 반 owner) · ?vo=2 켬 + 담당 없음(tn [])
     손잡이: LecMock.vo(m) · voReply(id, body, by) · voOk(id) · voClose(id) · voSeen(id) · voCfg({tel, mute, tn}) · voFail(err | null) · voNoCid(on) · voRows() · voCalls(clear) · voReset()
     12-30 HT1: 답을 기다리지 않고 이어 쓰기 · 글 1~500자 · 새 대화 하루 10 · 기다리는 대화 10(14일 안) · 이어 쓴 글 하루 100 · 같은 글 10초 · 한 시간 300 · 대화마다 who · 줄은 새것 200 — LecMock.voOld(true) = HT1 앞의 서버(VC1 규칙 · who 없음) · voReset 이 되돌림
     줄 = d.voice[{id, sid, kh, cat, tgt, who, whn, body, parent, staff, by, at, cid, st, closed, seen_at, stu_seen}] · 글은 모두 지어낸 것 */
  var VOM = 0, VOCFG = { tel: '054-231-2302', mute: {}, tn: null }, VOFAIL = '', VOCALLS = [], VOOLD = false;
  try { VOM = +((/[?&]vo=([12])(&|$)/.exec(w.location.search) || [])[1]) || 0; } catch (e) { VOM = 0; }
  var VO_KINDS = { ask: 't', idea: 'b', thx: 'b', talk: 'b' }, VO_WH = { '': 1, am: 1, pm: 1, eve: 1, any: 1 }, VO_D14 = 14 * 86400000;
  function voUuid() {
    var h = '0123456789abcdef', s = '', i;
    for (i = 0; i < 32; i += 1) s += h.charAt(i === 12 ? 4 : (i === 16 ? 8 + Math.floor(Math.random() * 4) : Math.floor(Math.random() * 16)));
    return s.slice(0, 8) + '-' + s.slice(8, 12) + '-' + s.slice(12, 16) + '-' + s.slice(16, 20) + '-' + s.slice(20);
  }
  function voArr(d) { if (!isArr(d.voice)) d.voice = []; return d.voice; }
  function voRoots(d, kh0) { return voArr(d).filter(function (x) { return !x.parent && x.kh === kh0 && !x.gone; }); }
  function voKids(d, id) { return voArr(d).filter(function (x) { return x.parent === id && !x.gone; }); }
  function voThread(d, r) { return [r].concat(voKids(d, r.id)).sort(function (a, b) { return tms(a.at) - tms(b.at); }); }
  function voLastAt(d, r) { var t = voThread(d, r); return tms(t[t.length - 1].at); }
  /* 이어 쓸 수 있나 = 숨김 · 마무리 아님 · 마지막 줄이 14일 안(예전 서버는 마지막 줄이 학원 글이어야) */
  function voMore(d, r) {
    var t = voThread(d, r), l = t[t.length - 1];
    return (!VOOLD || !!l.staff) && !r.hidden && !r.closed && nowMs() - tms(l.at) <= VO_D14;
  }
  /* 서버가 글을 다듬는 꼴(lec__voice_clean) · 글자 수는 이모지 하나 = 하나 */
  function voClean(s) {
    return str(s).replace(/\r\n?/g, '\n').replace(/\t/g, ' ').replace(/[\u0001-\u0008\u000b\u000c\u000e-\u001f\u007f\u200b-\u200d\u2028\u2029\ufeff]/g, '').replace(/^[ \n\u3000]+|[ \n\u3000]+$/g, '');
  }
  function voLen(s) { return s.replace(/[\ud800-\udbff][\udc00-\udfff]/g, '.').length; }
  function voDayOf(ms) { return L().isoDay(ms); }
  function voOff(d, k) { return !VOM; }
  function lec_voice_put(d, a) {
    var k = findKey(d, a.p_key), body = voClean(a.p_body), cat = str(a.p_cat), now = nowMs(), i, x, r = null, n, rows, par = a.p_parent, row, t;
    VOCALLS.push({ fn: 'put', cid: a.p_cid, parent: par || null, cat: cat, who: a.p_who, whn: a.p_whn });
    if (OLD) throw httpErr(404, 'PGRST202', 'Could not find the function public.lec_voice_put');
    if (!k) return { ok: false, err: 'key' };
    if (VOFAIL === 'net') throw httpErr(503, '', 'Service Unavailable');
    rows = voArr(d);
    /* 12-10 서버 차례: key → 같은 cid 다시 = 처음 답 + again(꺼짐 · 하루 수가 찼어도) · 다른 기기의 같은 cid = dup → off → agree → mute → input → len → … */
    if (a.p_cid && !/^[A-Za-z0-9_-]{8,64}$/.test(str(a.p_cid))) a.p_cid = null;
    if (a.p_cid) { for (i = 0; i < rows.length; i += 1) { x = rows[i]; if (x.cid === a.p_cid) return x.kh === k.kh && !x.staff ? { ok: true, id: x.id, left: voLeft(d, k, now), again: true } : { ok: false, err: 'dup' }; } }
    if (voOff(d, k)) return { ok: false, err: 'off' };
    if (VOFAIL) return { ok: false, err: VOFAIL };
    if (!agreed(d, k.sid)) return { ok: false, err: 'agree' };
    t = VOCFG.mute[k.sid];
    if (t && tms(t) > now) return { ok: false, err: 'mute' };
    /* 여기부터 서버 차례 그대로: 값(처음 글만) → 글자 → 한 시간 → 이어 쓸 수 있나 → 같은 글 → 하루 · 기다리는 대화 */
    if (!par && (!has(VO_KINDS, cat) || (a.p_who !== 's' && a.p_who !== 'p') || !has(VO_WH, str(a.p_whn)))) return { ok: false, err: 'input' };
    n = voLen(body);
    if (n < (VOOLD ? 2 : 1) || n > (VOOLD && par ? 300 : 500)) return { ok: false, err: 'len' };
    if (rows.filter(function (y) { return !y.staff && now - tms(y.at) < 3600000; }).length >= (VOOLD ? 60 : 300)) return { ok: false, err: 'busy' };
    if (par) {
      for (i = 0; i < rows.length; i += 1) { if (rows[i].id === par && !rows[i].parent && rows[i].kh === k.kh && !rows[i].gone) r = rows[i]; }
      if (!r || !voMore(d, r)) return { ok: false, err: 'chain' };
    }
    for (i = 0; i < rows.length; i += 1) { x = rows[i]; if (x.sid === k.sid && !x.staff && !x.gone && x.body === body && now - tms(x.at) < (VOOLD ? 600000 : 10000)) return { ok: false, err: 'dup' }; }
    if (par) {
      n = rows.filter(function (y) { return y.parent && !y.staff && y.sid === k.sid && voDayOf(tms(y.at)) === voDayOf(now); }).length;
      if (n >= (VOOLD ? 20 : 100)) return { ok: false, err: 'day' };
      row = { id: voUuid(), sid: k.sid, kh: k.kh, cat: r.cat, tgt: r.tgt, who: r.who, whn: '', body: body, parent: r.id, staff: false, by: '', at: pgts(Math.max(now, voLastAt(d, r))), cid: a.p_cid || null };   /* 종류 · 쓴 사람은 첫 글 것 */
      rows.push(row);
      r.st = 'sent'; r.seen_at = null;   /* 12-10 서버: 이어 쓰기 = 선생님 목록에 다시 «새 글» */
      return { ok: true, id: row.id, left: voLeft(d, k, now) };
    }
    n = rows.filter(function (y) { return !y.parent && y.sid === k.sid && voDayOf(tms(y.at)) === voDayOf(now); }).length;
    if (n >= (VOOLD ? 3 : 10)) return { ok: false, err: 'day' };
    n = rows.filter(function (y) { return !y.parent && y.sid === k.sid && y.st === 'sent' && !y.closed && !y.gone && !y.hidden && (VOOLD || now - voLastAt(d, y) <= VO_D14); }).length;
    if (n >= (VOOLD ? 3 : 10)) return { ok: false, err: 'open' };
    row = { id: voUuid(), sid: k.sid, kh: k.kh, cat: cat, tgt: VO_KINDS[cat], who: a.p_who, whn: cat === 'talk' ? str(a.p_whn) : '', body: body, parent: null, staff: false, by: '', at: pgts(now), cid: a.p_cid || null, st: 'sent', closed: false, seen_at: null };
    rows.push(row);
    return { ok: true, id: row.id, left: voLeft(d, k, now) };
  }
  function voLeft(d, k, now) { return Math.max(0, (VOOLD ? 3 : 10) - voArr(d).filter(function (y) { return !y.parent && y.sid === k.sid && voDayOf(tms(y.at)) === voDayOf(now); }).length); }
  function voTn(d, k) {
    var o = [], i, c;
    if (VOCFG.tn) return VOCFG.tn.slice(0);
    if (VOM === 2) return [];
    for (i = 0; i < d.classes.length; i += 1) { c = d.classes[i]; if (c && (k.cls || []).indexOf(c.id) >= 0 && c.owner && c.owner !== 'Benjamin' && c.owner !== '관리자' && o.indexOf(c.owner) < 0) o.push(c.owner); }
    return o;
  }
  function lec_voice_me(d, a) {
    var k = findKey(d, a.p_key), rs, out = [], i, th, r, mu, it;
    VOCALLS.push({ fn: 'me', seen: !!a.p_seen });
    if (OLD) throw httpErr(404, 'PGRST202', 'Could not find the function public.lec_voice_me');
    if (!k) return { ok: false, on: false, err: 'key' };
    if (voOff(d, k)) return { on: false };
    if (VOFAIL === 'net') throw httpErr(503, '', 'Service Unavailable');
    rs = voRoots(d, k.kh).map(function (x) { var t = voThread(d, x); return { r: x, th: t, last: tms(t[t.length - 1].at) }; });
    rs.sort(function (x, y) { return y.last - x.last; });
    for (i = 0; i < rs.length && out.length < 20; i += 1) {
      r = rs[i].r; th = rs[i].th;
      if (a.p_seen) th.forEach(function (y) { if (y.staff) y.stu_seen = true; });
      it = { id: r.id, cat: r.cat, whn: r.whn || '', at: r.at, last_at: th[th.length - 1].at, st: r.st || 'sent', closed: !!r.closed || nowMs() - rs[i].last > VO_D14, can_more: voMore(d, r),
        rows: (VOOLD ? th : th.slice(-200)).map(function (y) { return y.staff ? { id: y.id, staff: true, body: y.body, at: y.at, by: y.by } : { id: y.id, staff: false, body: y.body, at: y.at }; }) };
      if (!VOOLD) it.who = r.who;
      out.push(it);
    }
    mu = VOCFG.mute[k.sid];
    return { on: true, tel: VOCFG.tel, left: voLeft(d, k, nowMs()), tn: voTn(d, k), mute_until: mu && tms(mu) > nowMs() ? mu : null, items: out };
  }
  function lec_voice_del(d, a) {
    var k = findKey(d, a.p_key), rows, i, r = null;
    VOCALLS.push({ fn: 'del', id: a.p_id });
    if (OLD) throw httpErr(404, 'PGRST202', 'Could not find the function public.lec_voice_del');
    if (!k) return { ok: false, err: 'key' };
    rows = voArr(d);
    for (i = 0; i < rows.length; i += 1) { if (rows[i].id === a.p_id && !rows[i].parent && rows[i].kh === k.kh && !rows[i].gone) r = rows[i]; }
    if (!r) return { ok: false, err: 'none' };
    if (r.seen_at || (r.st && r.st !== 'sent') || voKids(d, r.id).length) return { ok: false, err: 'seen' };
    r.gone = true;
    return { ok: true };
  }
  function voUn(d, k) { var n = 0; voRoots(d, k.kh).forEach(function (r) { voKids(d, r.id).forEach(function (y) { if (y.staff && !y.stu_seen) n += 1; }); }); return n; }
  IMPL.lec_voice_put = lec_voice_put;
  IMPL.lec_voice_me = lec_voice_me;
  IMPL.lec_voice_del = lec_voice_del;
  SIG.lec_voice_put = { p_key: 'text', p_cat: 'text', p_body: 'text', p_who: 'text', p_whn: 'text?', p_parent: 'uuid?', p_cid: 'text?' };
  SIG.lec_voice_me = { p_key: 'text', p_seen: 'bool?' };
  SIG.lec_voice_del = { p_key: 'text', p_id: 'uuid' };
  (function () {
    var feed0 = IMPL.lec_feed_me;
    IMPL.lec_feed_me = function (d, a) {
      var r = feed0(d, a), k;
      if (!VOM || !r || r.ok !== true || a.p_pick) return r;
      k = findKey(d, a.p_key);
      if (k) r.vo = { un: voUn(d, k) };
      return r;
    };
  })();
  function voRoot(id) { var d = load(), rows = voArr(d), i; for (i = 0; i < rows.length; i += 1) { if (rows[i].id === id && !rows[i].parent) return { d: d, r: rows[i] }; } return null; }
  w.LecMock.vo = function (m) { if (m !== undefined) VOM = m | 0; return VOM; };
  /* 학원 답(by = 'Joey' · '원장' …) · 처음 본 때도 찍힘 · 쓴 글 st = 'ans' */
  w.LecMock.voReply = function (id, body, by) {
    var o = voRoot(id), y;
    if (!o) return false;
    y = { id: voUuid(), sid: o.r.sid, kh: o.r.kh, cat: o.r.cat, tgt: o.r.tgt, who: '', whn: '', body: str(body), parent: o.r.id, staff: true, by: by || 'Joey', at: pgts(nowMs()), cid: null, stu_seen: false };
    voArr(o.d).push(y); o.r.st = 'ans'; o.r.seen_at = o.r.seen_at || pgts(nowMs()); save(o.d);
    return y.id;
  };
  w.LecMock.voOk = function (id) { var o = voRoot(id); if (!o) return false; o.r.st = 'ok'; o.r.seen_at = o.r.seen_at || pgts(nowMs()); save(o.d); return true; };
  w.LecMock.voClose = function (id) { var o = voRoot(id); if (!o) return false; o.r.closed = true; save(o.d); return true; };
  w.LecMock.voSeen = function (id) { var o = voRoot(id); if (!o) return false; o.r.seen_at = pgts(nowMs()); save(o.d); return true; };
  /* 한 대화의 모든 줄 시각을 ms 만큼 앞으로(14일 닫힘 시험) */
  w.LecMock.voAge = function (id, ms) { var o = voRoot(id); if (!o) return false; voThread(o.d, o.r).forEach(function (y) { y.at = pgts(tms(y.at) - ms); }); save(o.d); return true; };
  w.LecMock.voCfg = function (c) { if (c) { if (c.tel !== undefined) VOCFG.tel = c.tel; if (c.mute !== undefined) VOCFG.mute = clone(c.mute) || {}; if (c.tn !== undefined) VOCFG.tn = c.tn ? clone(c.tn) : null; } return clone(VOCFG); };
  w.LecMock.voFail = function (e) { if (e !== undefined) VOFAIL = e || ''; return VOFAIL; };
  w.LecMock.voNoCid = function (on) { if (on) delete SIG.lec_voice_put.p_cid; else SIG.lec_voice_put.p_cid = 'text?'; return !has(SIG.lec_voice_put, 'p_cid'); };
  w.LecMock.voRows = function () { return clone(voArr(load())); };
  w.LecMock.voCalls = function (clear) { var o = clone(VOCALLS); if (clear) VOCALLS = []; return o; };
  /* 예전 서버(HT1 앞 · VC1 규칙) 흉내 */
  w.LecMock.voOld = function (on) { if (on !== undefined) VOOLD = !!on; return VOOLD; };
  w.LecMock.voReset = function () { var d = load(); d.voice = []; save(d); VOCALLS = []; VOFAIL = ''; VOOLD = false; VOCFG = { tel: '054-231-2302', mute: {}, tn: null }; return true; };

  // DH1 장면 담기
  /* ======================================================= DH1 장면 담기(12-13) 학생 쪽 흉내 — lec_mark_me · lec_mark_set(class-setup.sql DH1 절과 같은 규칙)
     줄 = d.mark[{sid, l, t, at}] · 같은 곳 = ±15초 · 한 강의 12곳 · 담기만 공개 끝 · 동의를 봄(빼기는 늘 됨) · 길이(dur)보다 뒤 = 길이로
     스위치: ?oldsql=1 · ?nomark=1 · LecMock.markOff(1) = 함수 없는 서버(404 → 앱은 담기 단추를 안 그림) · 손잡이: markRows() · markReset() · markFail(err | null) */
  var MKOFF = false, MKFAIL = '';
  try { MKOFF = /[?&]nomark=1(&|$)/.test(w.location.search); } catch (e) { MKOFF = false; }
  function mkArr(d) { if (!isArr(d.mark)) d.mark = []; return d.mark; }
  function mkGone(fn) { if (OLD || MKOFF) throw httpErr(404, 'PGRST202', 'Could not find the function public.' + fn); }
  function mkOf(d, sid, lid) { return mkArr(d).filter(function (x) { return x.sid === sid && x.l === lid; }).map(function (x) { return x.t; }).sort(function (a, b) { return a - b; }); }
  function lec_mark_me(d, a) {
    var k, out;
    mkGone('lec_mark_me');
    k = findKey(d, a.p_key);
    if (!k) return { ok: false, err: 'key' };
    if (MKFAIL === 'net') throw httpErr(503, '', 'Service Unavailable');
    out = mkArr(d).filter(function (x) { return x.sid === k.sid && isOpen(findLecture(d, x.l), k.cls, k.sch); });
    out.sort(function (x, y) { return tms(y.at) - tms(x.at) || (x.l < y.l ? -1 : (x.l > y.l ? 1 : x.t - y.t)); });
    return { ok: true, items: out.slice(0, 200).map(function (x) { return { l: x.l, t: x.t, at: x.at }; }) };
  }
  function lec_mark_set(d, a) {
    var k, l, at, rows, hit = null, bd = Infinity, i, x, dd;
    mkGone('lec_mark_set');
    k = findKey(d, a.p_key);
    if (!k) return { ok: false, err: 'key' };
    l = findLecture(d, a.p_lecture);
    if (!l || !isOpen(l, k.cls, k.sch)) return { ok: false, err: 'lecture' };
    if (a.p_at == null || a.p_at < 0 || a.p_on == null) return { ok: false, err: 'input' };
    if (MKFAIL === 'net') throw httpErr(503, '', 'Service Unavailable');
    if (MKFAIL) return { ok: false, err: MKFAIL };
    at = Math.min(a.p_at, +l.dur > 0 ? +l.dur : 86400);
    rows = mkArr(d);
    for (i = 0; i < rows.length; i += 1) {
      x = rows[i];
      if (x.sid !== k.sid || x.l !== l.id) continue;
      dd = Math.abs(x.t - at);
      if (dd <= 15 && (dd < bd || (dd === bd && x.t < hit))) { bd = dd; hit = x.t; }
    }
    if (a.p_on) {
      if (endedK(d, l, k)) return { ok: false, err: 'ended' };
      if (!agreed(d, k.sid)) return { ok: false, err: 'no_consent' };
      if (hit == null) {
        if (mkOf(d, k.sid, l.id).length >= 12) return { ok: false, err: 'many' };
        rows.push({ sid: k.sid, l: l.id, t: at, at: pgts(nowMs()) });
        hit = at;
      }
    } else if (hit != null) {
      d.mark = rows.filter(function (y) { return !(y.sid === k.sid && y.l === l.id && y.t === hit); });
    }
    return { ok: true, at: hit, marks: mkOf(d, k.sid, l.id) };
  }
  /* DH1-5 질문 수 미리 보기(검수 지적 1 · class-setup.sql lec_qna_peek 와 같은 규칙): 읽음 표시 없음 · lec_qna_list 가 보여 주는 처음 질문(내 것) 가운데
     선생님 글 아님 · 내용 질문 · 장면 초 있음 · 지운 것 아님 → {ok, ats:[초 차례]} · 손잡이 qnPeekN() = 부른 수 */
  var QPN = 0;
  function lec_qna_peek(d, a) {
    var k, l, i, x, out = [];
    mkGone('lec_qna_peek');
    QPN += 1;
    k = findKey(d, a.p_key);
    if (!k) return { ok: false, err: 'key' };
    l = findLecture(d, a.p_lecture);
    if (!l || !isOpen(l, k.cls, k.sch)) return { ok: false, err: 'lecture' };
    for (i = 0; i < d.qna.length; i += 1) {
      x = d.qna[i];
      if (x.lecture_id !== l.id || x.deleted || x.parent != null || x.teacher != null || x.at_s == null) continue;
      if ((x.kind != null ? x.kind : 'content') === 'tech') continue;
      if (x.sid == null || x.sid !== k.sid) continue;
      out.push(x.at_s);
    }
    out.sort(function (p, q) { return p - q; });
    return { ok: true, ats: out };
  }
  IMPL.lec_qna_peek = lec_qna_peek;
  SIG.lec_qna_peek = { p_key: 'text', p_lecture: 'uuid' };
  w.LecMock.qnPeekN = function () { return QPN; };
  IMPL.lec_mark_me = lec_mark_me;
  IMPL.lec_mark_set = lec_mark_set;
  SIG.lec_mark_me = { p_key: 'text' };
  SIG.lec_mark_set = { p_key: 'text', p_lecture: 'uuid', p_at: 'int', p_on: 'bool' };
  w.LecMock.markOff = function (on) { if (on !== undefined) MKOFF = !!on; return MKOFF; };
  w.LecMock.markFail = function (e) { if (e !== undefined) MKFAIL = e || ''; return MKFAIL; };
  w.LecMock.markRows = function () { return clone(mkArr(load())); };
  w.LecMock.markReset = function () { var d = load(); d.mark = []; save(d); MKFAIL = ''; return true; };

  // HK1 과제 칸
  /* ======================================================= HK1 과제 칸(12-20) 흉내 — 학생 lec_hk_me · lec_hk_tap · 선생님 lec_hk_cls(hisbooks-hk spec §2 와 같은 규칙)
     기본 = 함수는 있고 꺼짐(on false · 지금 화면 그대로) · ?hk=1 / LecMock.hk(true) 켬 · ?nohk=1 / LecMock.hkGone(true) 함수 없는 서버(404)
     손잡이: hkNames([이름…]) 이름만 켬 · hkFail('net'|'lose'|err|null) 누름이 계속 실패('lose' = 저장은 되고 답만 잃음) · hkNext([…]) 누름마다 하나씩 차례로 ·
       hkMeFail(참) 읽기만 실패 · hkSeed([{cls, dk, t, s, e}]) · hkRows() · hkCalls(clear) · hkClear() · 늦은 답 = window.__lecSlow = {lec_hk_tap: ms, lec_hk_me: ms} */
  var HKON = false, HKGONE = false, HKNM = [], HKFAIL = '', HKNEXT = [], HKCALLS = [], HKMEF = false;
  try { HKON = /[?&]hk=1(&|$)/.test(w.location.search); HKGONE = /[?&]nohk=1(&|$)/.test(w.location.search); } catch (e) { HKON = false; }
  function hkArr(d) { if (!isArr(d.hk)) d.hk = []; return d.hk; }
  function hkNormM(t) {
    var s = String(t).replace(/^\s+|\s+$/g, '').replace(/^[0-9]+\.(?![0-9])\s*/, '').replace(/\s+/g, ' ');
    return (s.match(/[\uD800-\uDBFF][\uDC00-\uDFFF]|[\s\S]/g) || []).slice(0, 400).join('');
  }
  function hkLinesM(p) {
    var out = [];
    (isArr(p) ? p : []).forEach(function (x) {
      var t = x && typeof x === 'object' ? x.t : x;
      if (typeof t !== 'string') return;
      t = hkNormM(t);
      if (t && '-=*#※—'.indexOf(t.charAt(0)) < 0 && out.indexOf(t) < 0 && out.length < 12) out.push(t);
    });
    return out;
  }
  function hkOnM(k) { return HKON || HKNM.indexOf(k.sname) >= 0; }
  /* 반마다 가장 최근 일간 일지 {반: 줄} */
  function hkTopM(d, k) {
    var o = {};
    jnRowsOf(d, k).forEach(function (r) { if (r && !r.off && r.kind === 'd' && (!o[r.cls] || r.dk > o[r.cls].dk)) o[r.cls] = r; });
    return o;
  }
  function lec_hk_me(d, a) {
    var k, top;
    HKCALLS.push({ fn: 'me' });
    if (HKMEF) throw httpErr(503, '', 'Service Unavailable');
    k = findKey(d, a.p_key);
    if (!k) return { ok: false, err: 'key' };
    if (!hkOnM(k)) return { ok: true, on: false, rows: [] };
    top = hkTopM(d, k);
    return { ok: true, on: true, rows: hkArr(d).filter(function (x) { return x.sid === k.sid && top[x.cls] && top[x.cls].dk === x.dk; }).map(function (x) { return { cls: x.cls, dk: x.dk, t: x.t, s: x.s, e: x.e }; }) };
  }
  function lec_hk_tap(d, a) {
    var k, top, rows, r = null, f, i, now = pgts(nowMs());
    HKCALLS.push({ fn: 'tap', cls: a.p_cls, dk: a.p_dk, t: a.p_t, v: a.p_v });
    f = HKNEXT.length ? HKNEXT.shift() || '' : HKFAIL;
    if (f === 'net') throw httpErr(503, '', 'Service Unavailable');
    k = findKey(d, a.p_key);
    if (!k) return { ok: false, err: 'key' };
    if ([0, 1, 2].indexOf(a.p_v) < 0 || !a.p_cls || String(a.p_cls).length > 80 || !/^\d{4}-\d{2}-\d{2}$/.test(a.p_dk || '') || !a.p_t) return { ok: false, err: 'input' };
    if (!hkOnM(k)) return { ok: false, err: 'off' };
    if (f && f !== 'lose') return { ok: false, err: f };
    top = hkTopM(d, k)[a.p_cls];
    if (!top || top.dk !== a.p_dk) return { ok: false, err: 'old' };
    if (hkLinesM(top.body.prepLines).indexOf(a.p_t) < 0) return { ok: false, err: 'line' };
    rows = hkArr(d);
    for (i = 0; i < rows.length; i += 1) { if (rows[i].sid === k.sid && rows[i].cls === a.p_cls && rows[i].dk === a.p_dk && rows[i].t === a.p_t) r = rows[i]; }
    if (a.p_v === 0) { if (r) rows.splice(rows.indexOf(r), 1); r = { s: null, e: null }; } else {
      if (!r) { r = { sid: k.sid, cls: a.p_cls, dk: a.p_dk, t: a.p_t, s: null, e: null }; rows.push(r); }
      if (a.p_v === 2) r.e = r.e || now; else { r.e = null; r.s = r.s || now; }
    }
    if (f === 'lose') { save(d); throw httpErr(504, '', 'response lost'); }
    return { ok: true, s: r.s, e: r.e };
  }
  function lec_hk_cls(d, a) {
    var out = [], on = HKON;
    HKCALLS.push({ fn: 'cls', cls: a.p_cls, dk: a.p_dk });
    if (!ME) return { ok: false, err: 'forbidden' };
    if (!a.p_cls || !/^\d{4}-\d{2}-\d{2}$/.test(a.p_dk || '')) return { ok: false, err: 'input' };
    d.key.forEach(function (k) {
      var best = null;
      if ((k.cls || []).indexOf(a.p_cls) < 0) return;
      if (HKNM.indexOf(k.sname) >= 0) on = true;
      if (!hkOnM(k)) return;
      jnRowsOf(d, k).forEach(function (r) { if (r && !r.off && r.kind === 'd' && r.cls === a.p_cls && r.dk < a.p_dk && (!best || r.dk > best.dk)) best = r; });
      if (best) hkArr(d).forEach(function (x) { if (x.sid === k.sid && x.cls === a.p_cls && x.dk === best.dk) out.push({ rid: k.rid, nn: k.sname, dk: x.dk, t: x.t, s: x.s, e: x.e }); });
    });
    return { ok: true, on: on, rows: out };
  }
  IMPL.lec_hk_me = lec_hk_me;
  IMPL.lec_hk_tap = lec_hk_tap;
  STAFF.lec_hk_cls = lec_hk_cls;
  SIG.lec_hk_me = { p_key: 'text' };
  SIG.lec_hk_tap = { p_key: 'text', p_cls: 'text', p_dk: 'text', p_t: 'text', p_v: 'int' };
  SIG.lec_hk_cls = { p_cls: 'text', p_dk: 'text' };
  w.LecMock.hk = function (on) { if (on !== undefined) HKON = !!on; return HKON; };
  w.LecMock.hkGone = function (on) { if (on !== undefined) HKGONE = !!on; return HKGONE; };
  w.LecMock.hkNames = function (a) { if (isArr(a)) HKNM = a.slice(0); return HKNM.slice(0); };
  w.LecMock.hkFail = function (e) { if (e !== undefined) HKFAIL = e || ''; return HKFAIL; };
  w.LecMock.hkNext = function (a) { if (isArr(a)) HKNEXT = a.slice(0); return HKNEXT.slice(0); };
  w.LecMock.hkMeFail = function (on) { if (on !== undefined) HKMEF = !!on; return HKMEF; };
  w.LecMock.hkCalls = function (clear) { var o = clone(HKCALLS); if (clear) HKCALLS = []; return o; };
  w.LecMock.hkRows = function () { return clone(hkArr(load())); };
  w.LecMock.hkClear = function () { var d = load(); d.hk = []; save(d); return true; };
  w.LecMock.hkSeed = function (a) { var d = load(); (a || []).forEach(function (x) { hkArr(d).push({ sid: x.sid, cls: x.cls, dk: x.dk, t: x.t, s: x.s || null, e: x.e || null }); }); save(d); return hkArr(d).length; };

  /* ======================================================= GM1 보호자 한 장(12-23) 흉내 — lec_family · lec_cheer_put(class-setup.sql GM1 절과 같은 규칙 · 그 주의 셈만 정해 둔 보기 값)
     기본 = 김하늘은 되찾은 단어 9개 · 다른 학생은 아무것도 없음(카드 없음) · ?nofam=1 / LecMock.famGone(true) = 함수 없는 서버(404)
     손잡이: fam(이름, {kind, n, ask}|null) 그 학생의 한 주 · famFail('net'|'lose'|err|null) 한마디가 계속 실패('lose' = 저장은 되고 답만 잃음) · famMeFail(참) 읽기 실패 ·
       famCalls(clear) · cheerRows() · cheerSeed(이름, w, 날) · 늦은 답 = window.__lecSlow = {lec_family: ms, lec_cheer_put: ms} */
  var FAMGONE = false, FAMV = { '김하늘': { kind: 'back', n: 9, ask: [{ w: 'evident', m: '분명히 나타나는' }, { w: 'predation', m: '포식' }, { w: 'gaze', m: '응시하다' }] } },
    FAMFAIL = '', FAMMEF = false, FAMCALLS = [];
  try { FAMGONE = /[?&]nofam=1(&|$)/.test(w.location.search); } catch (e) { FAMGONE = false; }
  function chArr(d) { if (!isArr(d.cheer)) d.cheer = []; return d.cheer; }
  /* 이름 바뀜 · 합침 = 옮김(새 sid 에 같은 날이 있으면 그것을 둠) · to 가 null = 지움 */
  function famMove(d, from, to) {
    var a = chArr(d), i, x;
    if (!from || from === to) return;
    for (i = a.length - 1; i >= 0; i -= 1) {
      x = a[i];
      if (x.sid !== from) continue;
      if (to && !a.some(function (y) { return y.sid === to && y.day === x.day; })) x.sid = to; else a.splice(i, 1);
    }
  }
  function famStart(d, key) {
    var k = findKey(d, key), c;
    if (!k) return { e: { ok: false, err: 'key' } };
    c = d.consent.filter(function (x) { return x.sid === k.sid; })[0];
    return c && c.choice === 'agree' ? { k: k } : { e: { ok: false, err: 'consent' } };
  }
  function lec_family(d, a) {
    var s, p = a.p_who === 'p', t = today(), c = null, v, wd, to;
    FAMCALLS.push({ fn: 'me', who: a.p_who });
    if (FAMMEF) throw httpErr(503, '', 'Service Unavailable');
    s = famStart(d, a.p_key);
    if (s.e) return s.e;
    chArr(d).forEach(function (x) { if (x.sid === s.k.sid && x.w && x.day <= t && x.day > L().addDays(t, p ? -1 : -7) && (!c || x.day > c.day)) c = x; });
    c = c ? { w: c.w, day: c.day } : null;
    if (!p) return { ok: true, cheer: c };
    wd = new Date(t + 'T00:00:00Z').getUTCDay() || 7;
    to = L().addDays(t, -wd);
    v = FAMV[s.k.sname] || { kind: '', n: 0, ask: [] };
    return { ok: true, cheer: c, from: L().addDays(to, -6), to: to, kind: v.kind, n: v.n, ask: v.ask || [] };
  }
  function lec_cheer_put(d, a) {
    var s, t = today(), r = null, v = a.p_w, rows = chArr(d);
    FAMCALLS.push({ fn: 'put', w: v });
    if (FAMFAIL === 'net') throw httpErr(503, '', 'Service Unavailable');
    s = famStart(d, a.p_key);
    if (s.e) return s.e;
    if ([0, 1, 2, 3].indexOf(v) < 0) return { ok: false, err: 'input' };
    if (FAMFAIL && FAMFAIL !== 'lose') return { ok: false, err: FAMFAIL };
    d.cheer = rows = rows.filter(function (x) { return x.sid !== s.k.sid || x.day >= L().addDays(t, -60); });
    rows.forEach(function (x) { if (x.sid === s.k.sid && x.day === t) r = x; });
    if ((r ? r.w : 0) !== v) {
      if (r && r.n >= 30) return { ok: false, err: 'many' };
      if (!r) { r = { sid: s.k.sid, day: t, w: 0, n: 0 }; rows.push(r); }
      r.w = v; r.n += 1;
    }
    if (FAMFAIL === 'lose') { save(d); throw httpErr(504, '', 'response lost'); }
    return { ok: true, cheer: v ? { w: v, day: t } : null };
  }
  IMPL.lec_family = lec_family;
  IMPL.lec_cheer_put = lec_cheer_put;
  SIG.lec_family = { p_key: 'text', p_who: 'text' };
  SIG.lec_cheer_put = { p_key: 'text', p_w: 'int' };
  w.LecMock.famGone = function (on) { if (on !== undefined) FAMGONE = !!on; return FAMGONE; };
  w.LecMock.fam = function (n, v) { if (v === null) delete FAMV[n]; else if (v) FAMV[n] = v; return clone(FAMV[n] || null); };
  w.LecMock.famFail = function (e) { if (e !== undefined) FAMFAIL = e || ''; return FAMFAIL; };
  w.LecMock.famMeFail = function (on) { if (on !== undefined) FAMMEF = !!on; return FAMMEF; };
  w.LecMock.famCalls = function (clear) { var o = clone(FAMCALLS); if (clear) FAMCALLS = []; return o; };
  w.LecMock.cheerRows = function () { return clone(chArr(load())); };
  w.LecMock.cheerSeed = function (n, v, day) {
    var d = load(), k = d.key.filter(function (x) { return x.sname === n; })[0];
    if (!k) return false;
    d.cheer = chArr(d).filter(function (x) { return x.sid !== k.sid || x.day !== day; });
    if (v) d.cheer.push({ sid: k.sid, day: day, w: v, n: 1 });
    save(d);
    return true;
  };

  /* ======================================================= BX1 세트 보관함(12-25) 흉내 — lec_box_*(class-setup.sql BX1 절과 같은 규칙 · 둘이 다르면 SQL 이 기준)
     표 = d.box [{id, folder, title, kind, items, ex, n, ord, set_ids, created_at, updated_at}] · 원장님(관리자)만
     시연 자료(bxEnsure · 저장소에 한 번만 · d.bx 표시 · 지어낸 글): 폴더 «고1 11월 모의»(단어 셋 · 첫 세트는 시연 단어 세트와 이어짐) · «교과서 2과»(단어 · 구문 · 문법)
     ?nobox=1 / LecMock.noBox(true) = 함수가 없는 서버(404) · ?box=0 / LecMock.boxClear() = 빈 보관함 · LecMock.boxRows() = 표 그대로 */
  var NOBOX = false, BOX0 = false;
  try { NOBOX = /[?&]nobox=1(&|$)/.test(w.location.search); BOX0 = /[?&]box=0(&|$)/.test(w.location.search); } catch (e) { NOBOX = false; BOX0 = false; }
  var BXID = 'b0c00000-0000-4000-8000-00000000000';
  function bTab(d) { sTabs(d); if (!isArr(d.box)) d.box = []; return d.box; }
  function bFind(d, id) { return bTab(d).filter(function (b) { return b.id === id; })[0] || null; }
  function bName(d, folder, title) { return bTab(d).filter(function (b) { return b.folder === folder && b.title === title; })[0] || null; }
  function bOrd(d, folder) { return bTab(d).reduce(function (m, b) { return b.folder === folder && b.ord >= m ? b.ord + 1 : m; }, 0); }
  /* 이름 = 모아 쓴 한글(NFC) · 탭과 줄바꿈은 빈칸 · 앞뒤 빈칸 뺌(서버 lec__box_nm) */
  function bText(v) { v = String(v == null ? '' : v); if (v.normalize) v = v.normalize('NFC'); v = sp(v.replace(/[\t\n\v\f\r\u00a0]/g, ' ')); return cps(v) >= 1 && cps(v) <= 60 ? v : null; }
  function bUp(d, b) {
    return b.set_ids.map(function (id) { return sFind(d, id); }).filter(function (s) {
      return s && !s.hidden && (s.box_id == null || s.class_ids.length + sSids(s).length > 0);   /* FD1: 볼 사람이 없는 폴더 세트는 올린 것이 아님 */
    }).sort(sOrd);
  }
  function bStrip(items) {   /* 열쇠 k 는 보관함에 안 둠 */
    return items.map(function (e) { var o = {}, k; for (k in e) { if (has(e, k) && k !== 'k') o[k] = e[k]; } return o; });
  }
  /* 문항에 붙은 예문을 옆 칸으로(보관함은 items 옆에 ex 줄 · 하나도 없으면 null)(SP1 12-29 · 서버 lec__box_split 과 같음) */
  function bSplit(items) {
    var ex = items.map(function (e) { return typeof e.ex === 'string' ? e.ex : ''; });
    return { items: items.map(function (e) { var o = {}, k; for (k in e) { if (has(e, k) && k !== 'ex') o[k] = e[k]; } return o; }),
             ex: ex.some(function (t) { return t !== ''; }) ? ex : null };
  }
  /* 통째로 되돌리기: 하나라도 틀리면 두 표를 처음대로 */
  function bAll(d, fn) {
    var b = clone(bTab(d)), s = clone(d.set), f = clone(fTab(d)), p = clone(d.sprog), r;
    try { r = fn(); } catch (e) { d.box = b; d.set = s; d.fold = f; d.sprog = p; throw e; }
    if (!r.ok) { d.box = b; d.set = s; d.fold = f; d.sprog = p; }
    return r;
  }
  function bIds(v, max) {
    var a = c2ArrArg(v, 'uuid', 'p_ids') || [], o = [];
    a.forEach(function (x) { if (x != null && o.indexOf(x) < 0) o.push(x); });
    return !o.length ? null : (max && o.length > max ? 'limit' : o);
  }
  function lec_box_list(d) {
    if (!sAdmin()) return { ok: false, err: 'forbidden' };
    var rows = bTab(d).slice().sort(function (a, b) {
      return cmpC(a.folder, b.folder) || a.ord - b.ord || tms(a.created_at) - tms(b.created_at) || cmpC(a.id, b.id);
    });
    var out = { ok: true, today: today(), items: rows.map(function (b) {
      return { id: b.id, folder: b.folder, title: b.title, kind: b.kind, n: b.n, ord: b.ord, ex: !!b.ex, created_at: b.created_at, updated_at: b.updated_at,
               up: bUp(d, b).map(function (s) {
                 var u = { set: s.id, cls: s.class_ids, on: s.posted_on };
                 if (s.box_id != null) { u.fold = true; u.sids = sSids(s).slice(); }
                 return u;
               }) };
    }) };
    if (fdOn()) {   /* FD1: 볼 사람 표(빈 폴더도) */
      out.folds = fTab(d).slice().sort(function (a, b) { return cmpC(a.folder, b.folder); }).map(function (f) { return { f: f.folder, cls: f.class_ids.slice(), sids: f.sids.slice(), opt: clone(f.opt) }; });
    }
    return out;
  }
  function lec_box_get(d, a) {
    if (!sAdmin()) return { ok: false, err: 'forbidden' };
    var b = bFind(d, a.p_id);
    if (!b) return { ok: false, err: 'none' };
    return { ok: true, set: { id: b.id, folder: b.folder, title: b.title, kind: b.kind, n: b.n, items: b.items, ex: b.ex, updated_at: b.updated_at } };
  }
  /* 예문을 안 보내고 문항만 바꿈(서버 lec__box_exkeep): ① 단어 · 뜻이 같은 줄 ② 단어만 같은 줄 ③ 뜻이 같고 옛 예문에 새 단어의 앞 세 글자가 있는 줄(철자만 고침)
     같은 것이 여럿이면 남은 줄끼리 차례대로 짝 */
  function bExKeep(b, items) {
    var ex = items.map(function () { return ''; }), used = {}, got = {};
    function w(e) { return sp(e.w == null ? '' : e.w).toLowerCase(); }
    function m(e) { return sp(e.m == null ? '' : e.m); }
    function pass(key, ok) {
      var q = {}, hit = [];
      b.items.forEach(function (e, j) { var k = '=' + key(e); if (!used[j]) (q[k] = q[k] || []).push(j); });
      items.forEach(function (e, i) {
        var k = '=' + key(e), j;
        if (got[i] || !q[k] || !q[k].length) return;
        j = q[k].shift();
        if (!ok || ok(e, b.ex[j] || '')) hit.push([i, j]);
      });
      hit.forEach(function (x) { got[x[0]] = 1; used[x[1]] = 1; ex[x[0]] = b.ex[x[1]] || ''; });
    }
    pass(function (e) { return w(e) + '\n' + m(e); });
    pass(w);
    pass(m, function (e, t) { return t.toLowerCase().indexOf(cpLeft(w(e), 3)) >= 0; });
    return ex.some(function (t) { return t !== ''; }) ? ex : null;
  }
  function lec_box_put(d, a) {
    if (!sAdmin()) return { ok: false, err: 'forbidden' };
    var folder = a.p_folder == null ? null : bText(a.p_folder), sets = a.p_sets, res = [], done = [];
    if (a.p_folder != null && !folder) return { ok: false, err: 'folder' };
    if (!isArr(sets) || !sets.length || octets(pgText(sets)) > 1048576) return { ok: false, err: 'input' };
    if (sets.length > 60) return { ok: false, err: 'limit' };
    function one(x, i) {
      var b = null, by, to, title, kind, chk = null, ex, r, old, n, now = sNow(), sx = null;
      function no(err, why) { var o = { ok: false, err: err, s: i }; if (why) o.why = why; return o; }
      if (!isObj(x)) return no('input');
      by = x.id != null;
      if (by) {
        if (!/^[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$/i.test(String(x.id))) return no('input');
        b = bFind(d, String(x.id).toLowerCase());
        if (!b) return no('none');
      } else if (!folder) return no('folder');
      title = typeof x.title === 'string' || typeof x.title === 'number' ? bText(x.title) : (by ? b.title : null);
      if (!title) return no('title');
      to = folder || b.folder;
      old = bName(d, to, title);
      if (by && old && old !== b) return no('dup');
      if (!by) b = old;
      kind = x.kind == null ? (by ? b.kind : 'voc') : x.kind;
      if (!has(S_LIM, String(kind)) || (b && b.kind !== kind)) return no('kind');
      if (x.items != null || !by) {
        if (!isArr(x.items) || !x.items.length) return no('items');
        if (S_LIM[kind] && x.items.length > S_LIM[kind]) return no('limit');
        chk = sCheck(kind, x.items);
        if (!chk.ok) return { ok: false, err: chk.err, s: i, at: chk.at, why: chk.why };
        if (kind === 'voc') { sx = bSplit(chk.items); chk.items = sx.items; sx = sx.ex; }   /* 문항에 붙어 온 예문 → 옆 칸 */
      }
      n = chk ? chk.items.length : b.n;
      if (x.ex == null && sx) ex = sx;
      else if (x.ex == null) ex = !b || !b.ex ? null : (!chk || pgText(chk.items) === pgText(b.items) ? b.ex : bExKeep(b, chk.items));
      else {
        if (!isArr(x.ex) || (x.ex.length !== n && !(kind !== 'voc' && !x.ex.length)) || x.ex.some(function (t) { return t != null && typeof t !== 'string'; })) return no('input', 'ex');
        ex = x.ex.map(function (t) { return cpLeft((t || '').replace(/^[ \t\n\r]+|[ \t\n\r]+$/g, ''), 600).replace(/^[ \t\n\r]+|[ \t\n\r]+$/g, ''); });
        if (!ex.some(function (t) { return t !== ''; })) ex = null;
        if (ex && kind !== 'voc') return no('input', 'ex');
      }
      if (!b) {
        if (d.box.length >= 5000) return no('limit');
        b = { id: L().uuid(), folder: to, title: title, kind: kind, items: chk.items, ex: ex, n: n, ord: bOrd(d, to), set_ids: [], created_at: now, updated_at: now };
        d.box.push(b);
        r = 'new';
      } else if (b.folder === to && b.title === title && (!chk || pgText(chk.items) === pgText(b.items)) && pgText(ex) === pgText(b.ex)) r = 'same';
      else if (done.indexOf(b.id) >= 0) return no('dup');   /* 한 부름에 같은 이름을 다른 내용으로 두 번 */
      else {
        if (b.folder !== to) b.ord = bOrd(d, to);
        b.folder = to; b.title = title; b.ex = ex; b.updated_at = now;
        if (chk) { b.items = chk.items; b.n = n; }
        r = 'upd';
      }
      done.push(b.id);
      res.push({ id: b.id, title: title, r: r, n: n });
      return null;
    }
    return bAll(d, function () {
      var i, e;
      for (i = 0; i < sets.length; i += 1) { e = one(sets[i], i); if (e) return e; }
      e = fSync(d, done, false);   /* FD1: 볼 사람을 정한 폴더면 학생 쪽도 바로 맞춤 */
      if (e.bad != null) return { ok: false, err: 'items', title: e.bad };
      return { ok: true, res: res };
    });
  }
  function lec_box_move(d, a) {
    if (!sAdmin()) return { ok: false, err: 'forbidden' };
    var ids = bIds(a.p_ids), folder = bText(a.p_folder), rows, from, whole, o, i, x;
    if (!folder) return { ok: false, err: 'folder' };
    if (!ids) return { ok: false, err: 'input' };
    rows = ids.map(function (id) { return bFind(d, id); });
    if (rows.indexOf(null) >= 0) return { ok: false, err: 'none' };
    rows = rows.filter(function (b) { return b.folder !== folder; });
    for (i = 0; i < rows.length; i += 1) {
      x = rows.filter(function (b) { return b.title === rows[i].title; }).length > 1 || bName(d, folder, rows[i].title);
      if (x) return { ok: false, err: 'dup', title: rows[i].title };
    }
    if (!rows.length) return { ok: true, n: 0 };
    from = rows[0].folder;
    whole = rows.every(function (b) { return b.folder === from; }) && d.box.filter(function (b) { return b.folder === from; }).length === rows.length &&
      !d.box.some(function (b) { return b.folder === folder; });
    o = bOrd(d, folder);
    return bAll(d, function () {
      var f, r;
      rows = rows.map(function (b) { return bFind(d, b.id); });
      rows.forEach(function (b, j) { if (!whole) b.ord = o + j; b.folder = folder; b.updated_at = sNow(); });
      /* FD1: 모두를 없는 이름으로 = 폴더 이름 바꾸기 → 볼 사람도 함께(이미 있는 빈 폴더로 옮긴 것이면 그 폴더의 볼 사람을 따름) */
      f = whole ? fFind(d, from) : null;
      if (f && !fFind(d, folder)) { f.folder = folder; f.updated_at = sNow(); }
      r = fSync(d, rows.map(function (b) { return b.id; }), false);
      if (r.bad != null) return { ok: false, err: 'items', title: r.bad };
      return { ok: true, n: rows.length };
    });
  }
  function lec_box_del(d, a) {
    if (!sAdmin()) return { ok: false, err: 'forbidden' };
    var ids = bIds(a.p_ids), n;
    if (!ids) return { ok: false, err: 'input' };
    n = bRm(d, ids);   /* FD1: 폴더 세트는 학생 기록이 있으면 숨긴 세트로 남김 */
    return n.l > 0 ? { ok: true, n: n.n, kept: n.kept } : { ok: true, n: n.n };
  }
  function lec_box_post(d, a) {
    if (!sAdmin()) return { ok: false, err: 'forbidden' };
    var ids = bIds(a.p_ids, 40), cls = [], raw = c2ArrArg(a.p_cls, 'text', 'p_cls') || [], tn = a.p_test_n, rows, made = [], skip = [], t0 = nowMs();
    if (!ids || (tn != null && tn < 1)) return { ok: false, err: 'input' };
    if (ids === 'limit') return { ok: false, err: 'limit' };
    raw.forEach(function (c) { c = sp(c == null ? '' : c); if (c !== '' && cls.indexOf(c) < 0) cls.push(c); });
    if (!cls.length || cls.length > 30 || cls.indexOf('*') >= 0) return { ok: false, err: 'cls' };
    rows = ids.map(function (id) { return bFind(d, id); });
    if (rows.indexOf(null) >= 0) return { ok: false, err: 'none' };
    return bAll(d, function () {
      var i, b, on, rest, r, s;
      for (i = 0; i < rows.length; i += 1) {
        b = bFind(d, rows[i].id);
        on = [];
        bUp(d, b).forEach(function (u) { u.class_ids.forEach(function (c) { if (on.indexOf(c) < 0) on.push(c); }); });
        rest = cls.filter(function (c) { return on.indexOf(c) < 0; });
        if (rest.length < cls.length) skip.push({ box: b.id, title: b.title, cls: cls.filter(function (c) { return on.indexOf(c) >= 0; }) });
        if (!rest.length) continue;
        r = lec_set_put(d, { p_id: null, p_kind: b.kind, p_title: b.title, p_cls: rest, p_on: a.p_on, p_pick: null,
                             p_items: clone(b.items).map(function (e, j) { if (b.kind === 'voc' && b.ex && b.ex[j]) e.ex = b.ex[j]; return e; }) });   /* 예문도 함께(SP1 12-29) */
        if (!r.ok) return { ok: false, err: r.err, title: b.title };
        s = sFind(d, r.id);
        s.created_at = pgts(t0 - i);   /* 보낸 차례의 첫 세트가 목록 맨 위 */
        if (tn != null && b.kind !== 'gu' && b.n > tn) s.test_n = tn;
        b.set_ids.push(r.id);
        made.push({ box: b.id, set: r.id, title: b.title, kind: b.kind, n: r.n, cls: rest });
      }
      return { ok: true, made: made, skip: skip };
    });
  }
  function lec_box_from(d, a) {
    if (!sAdmin()) return { ok: false, err: 'forbidden' };
    var folder = bText(a.p_folder), s, b, t, i, now = sNow();
    if (!folder) return { ok: false, err: 'folder' };
    bTab(d);
    s = sFind(d, a.p_set);
    if (!s) return { ok: false, err: 'none' };
    b = d.box.filter(function (x) { return x.set_ids.indexOf(s.id) >= 0; })[0];
    if (b) return { ok: false, err: 'dup', folder: b.folder, title: b.title };
    if (d.box.length >= 5000) return { ok: false, err: 'limit' };
    t = s.title;
    for (i = 2; bName(d, folder, t); i += 1) t = cpLeft(s.title, 60 - (' (' + i + ')').length) + ' (' + i + ')';
    b = s.kind === 'voc' ? bSplit(bStrip(s.items)) : { items: bStrip(s.items), ex: null };
    b = { id: L().uuid(), folder: folder, title: t, kind: s.kind, items: b.items, ex: b.ex, n: s.n, ord: bOrd(d, folder),
          set_ids: [s.id], created_at: now, updated_at: now };
    d.box.push(b);
    fSync(d, [b.id], false);   /* FD1 */
    return { ok: true, id: b.id };
  }
  function bxEnsure(d) {
    if (!d || d.bx === 1 || d.s1 !== 1) return false;
    var W2 = ('harvest 거두다|orchard 과수원|ripen 익다|basket 바구니|soil 흙|shade 그늘|path 오솔길|gate 문|bloom 꽃이 피다|breeze 산들바람').split('|');
    var W3 = ('lantern 등불|harbor 항구|anchor 닻|sail 돛|tide 밀물과 썰물|crew 선원들|voyage 항해|compass 나침반').split('|');
    var W4 = ('recipe 조리법|stir 젓다|slice 얇게 썰다|bake 굽다|flour 밀가루|dough 반죽|oven 오븐|taste 맛보다|serve 차려 내다').split('|');
    function voc(a, from) { return a.map(function (x, i) { var c = x.indexOf(' '); return { n: String(from + i), w: x.slice(0, c), m: x.slice(c + 1) }; }); }
    var s0 = sFind(d, S1ID.SV), rows = BOX0 ? [] : [
      ['고1 11월 모의', '고1 11월 모의 18~24번', 'voc', s0 ? bStrip(s0.items) : voc(W2, 1), null, s0 ? [s0.id] : []],
      ['고1 11월 모의', '고1 11월 모의 29~35번', 'voc', voc(W2, 1), ['We harvest apples in fall.\n우리는 가을에 사과를 거둔다.', '', 'Peaches ripen in the sun.\n복숭아는 햇볕에 익는다.'].concat(['', '', '', '', '', '', '']), []],
      ['고1 11월 모의', '고1 11월 모의 36~40번', 'voc', voc(W3, 1), null, []],
      ['교과서 2과', '2과 본문 단어', 'voc', voc(W4, 1), null, []],
      ['교과서 2과', '2과 본문 구문', 'gu', [
        { n: '1', e: 'The dough / that she made / was soft.', t: '그녀가 만든 반죽은 부드러웠다.', p: '관계대명사 that' },
        { n: '2', e: 'It is fun / to bake bread together.', t: '함께 빵을 굽는 것은 재미있다.', p: '가주어 it' }], null, []],
      ['교과서 2과', '2과 문법', 'gram', [
        { n: '1', s: 'The bread (baked / baking) this morning is gone.', a: 'baked', x: '빵은 구워지는 것이므로 과거분사', p: '과거분사' },
        { n: '2', s: 'Each of the cooks (has / have) a knife.', a: 'has', x: 'each of 는 단수 취급', p: '수일치' }], null, []]
    ];
    d.box = rows.map(function (r, i) {
      var t = pgts(atMs(-2, 20, i));
      return { id: BXID + (i + 1), folder: r[0], title: r[1], kind: r[2], items: r[3], ex: r[4], n: r[3].length, ord: i % 3, set_ids: r[5], created_at: t, updated_at: t };
    });
    d.bx = 1;
    return true;
  }
  SIG.lec_box_list = {};
  SIG.lec_box_get = { p_id: 'uuid' };
  SIG.lec_box_put = { p_folder: 'text', p_sets: 'json' };
  SIG.lec_box_move = { p_ids: 'uuidarr', p_folder: 'text' };
  SIG.lec_box_del = { p_ids: 'uuidarr' };
  SIG.lec_box_post = { p_ids: 'uuidarr', p_cls: 'textarr', p_on: 'date', p_test_n: 'int' };
  SIG.lec_box_from = { p_set: 'uuid', p_folder: 'text' };
  STAFF.lec_box_list = lec_box_list;
  STAFF.lec_box_get = lec_box_get;
  STAFF.lec_box_put = lec_box_put;
  STAFF.lec_box_move = lec_box_move;
  STAFF.lec_box_del = lec_box_del;
  STAFF.lec_box_post = lec_box_post;
  STAFF.lec_box_from = lec_box_from;
  w.LecMock.noBox = function (on) { if (on !== undefined) NOBOX = !!on; return NOBOX; };
  w.LecMock.boxClear = function () { var d = load(); d.box = []; save(d); return true; };
  w.LecMock.boxRows = function () { return clone(bTab(load())); };

  /* ======================================================= FD1 보관함 폴더에 볼 사람(12-29) 흉내 — lec_fold_* · lec_set_board(class-setup.sql FD1 절과 같은 규칙 · 둘이 다르면 SQL 이 기준)
     표 = d.fold [{folder, class_ids, sids, opt{tn, pc, at, rx, vn}, created_at, updated_at}] · 세트 칸 box_id(폴더가 올린 세트) · sids(고른 학생) · fold
     시연 기본 = 볼 사람을 정한 폴더 없음 · ?fold=1 / LecMock.foldSeed() = «고1 11월 모의»를 고1 A반과 고2 B반 윤가람에게 열고 결과 몇 줄
     ?nofold=1 / LecMock.noFold(true) = 함수가 없는 서버(404 · 새 칸 없음) · LecMock.foldRows() = 표 그대로 */
  var NOFOLD = false, FOLDQ = false;
  try { NOFOLD = /[?&]nofold=1(&|$)/.test(w.location.search); FOLDQ = /[?&]fold=1(&|$)/.test(w.location.search); } catch (e) { NOFOLD = false; FOLDQ = false; }
  function fdOn() { return !(OLD || NOSET || NOBOX || NOFOLD); }
  function fTab(d) { sTabs(d); if (!isArr(d.fold)) d.fold = []; return d.fold; }
  function fFind(d, folder) { return fTab(d).filter(function (f) { return f.folder === folder; })[0] || null; }
  function bOf(d, setId) {   /* lec__box_of: 이 세트를 가진 보관함 세트(먼저 만든 것) */
    return bTab(d).filter(function (b) { return b.set_ids.indexOf(setId) >= 0; }).sort(function (a, b) { return tms(a.created_at) - tms(b.created_at) || cmpC(a.id, b.id); })[0] || null;
  }
  function bCmp(a, b) { return cmpC(a.folder, b.folder) || a.ord - b.ord || tms(a.created_at) - tms(b.created_at) || cmpC(a.id, b.id); }
  function bNo(d, b) { return bTab(d).filter(function (x) { return x.folder === b.folder; }).sort(bCmp).indexOf(b) + 1; }
  function bJoin(b) { return clone(b.items).map(function (e, j) { if (b.kind === 'voc' && b.ex && b.ex[j]) e.ex = b.ex[j]; return e; }); }
  function fUniq(a) { return a.filter(function (x, i) { return a.indexOf(x) === i; }); }
  function fSame(a, b) { return pgText(a) === pgText(b); }
  /* lec__fold_opt: 시험 방식 다듬기(빈 칸은 뺌 · 틀리면 null) */
  function fOpt(p) {
    var o = {}, bad = false, rx;
    if (!isObj(p)) return null;
    [['at', 1, 3], ['pc', 70, 100], ['tn', 1, 300], ['vn', 1, 99999]].forEach(function (t) {
      var v = p[t[0]];
      if (v == null) return;
      if (typeof v !== 'number' || Math.floor(v) !== v || v < t[1] || v > t[2]) { bad = true; return; }
      o[t[0]] = v;
    });
    if (bad) return null;
    if (p.rx != null) {
      if (!isArr(p.rx) || p.rx.some(function (e) { return ['ih', 'sh', 'en', 'vo'].indexOf(e) < 0; })) return null;
      rx = ['ih', 'sh', 'en', 'vo'].filter(function (e) { return p.rx.indexOf(e) >= 0; });
      if (rx.length) o.rx = rx;
    }
    return o;
  }
  /* lec__fold_sync: 보관함 세트마다 폴더 세트 한 줄을 폴더의 볼 사람 · 이름 · 문항에 맞춤(몇 번을 불러도 같음) · opt = 시험 방식을 다시 적용 · 답 {made, bad 문항이 잘못된 세트 이름} */
  function fSync(d, ids, opt) {
    var made = 0, bad = null, t0 = nowMs(), X = L();
    if (!fdOn()) return { made: 0 };
    bTab(d).filter(function (b) { return ids.indexOf(b.id) >= 0; }).sort(bCmp).some(function (b) {
      var f = fFind(d, b.folder), cls = f ? f.class_ids.slice() : [], sids = f ? f.sids.slice() : [], o = f ? f.opt : {}, gu = b.kind === 'gu',
          l = d.set.filter(function (s) { return s.box_id === b.id; })[0] || null, raw, chk, items, hi, rx, tn, pc, at, rn, id;
      if (!l && !cls.length && !sids.length) return false;
      tn = !gu && o.tn != null ? o.tn : null;   /* 문항보다 커도 그대로 적어 둠(setTq = 전부) · 세트가 커지면 저절로 먹음 */
      pc = !gu && o.pc != null ? o.pc : null;
      at = !gu && o.at != null ? o.at : null;
      rx = (o.rx || []).filter(function (k) { return k === 'vo' ? b.kind === 'voc' : gu; });
      if (!rx.length) rx = null;
      rn = b.kind === 'voc' && rx && o.vn != null ? o.vn : null;
      raw = bJoin(b);
      if (!l) {
        chk = sCheck(b.kind, raw);
        if (!chk.ok) { bad = b.title; return true; }
        items = X.setKeys([], chk.items, b.kind, 0);
        id = X.uuid();
        d.set.push({ id: id, kind: b.kind, title: b.title, class_ids: cls, sids: sids, fold: true, box_id: b.id, posted_on: today(), hidden: false, items: items, n: b.n, pick: [],
                     test_n: tn, rec_n: rn, pass_pc: pc, ans_t: at, rx: rx, made_by: 'Benjamin', created_at: pgts(t0 - made), updated_at: pgts(t0), k_hi: sKhi(null, null, items) });   /* 폴더 차례 = 목록 차례 */
        b.set_ids.push(id);
        made += 1;
        return false;
      }
      items = l.items; hi = l.k_hi;
      if (!fSame(raw, bStrip(l.items))) {
        chk = sCheck(b.kind, raw);
        if (!chk.ok) { bad = b.title; return true; }
        hi = l.k_hi != null ? +l.k_hi : sKhi(d, l.id, l.items);
        items = X.setKeys(l.items, chk.items, b.kind, hi);
        hi = Math.max(hi, sKhi(null, null, items));
      }
      if (l.title !== b.title || l.n !== b.n || !fSame(l.items, items) || !fSame(l.class_ids, cls) || !fSame(sSids(l), sids)) {
        if (l.class_ids.length + sSids(l).length === 0 && cls.length + sids.length > 0) l.posted_on = today();
        l.title = b.title; l.items = items; l.n = b.n; l.k_hi = hi; l.class_ids = cls; l.sids = sids; l.updated_at = pgts(t0);
      }
      if (opt) {
        if (l.test_n != tn || !fSame(l.rx || null, rx) || (l.rec_n == null ? null : l.rec_n) !== rn) { l.test_n = tn; l.rx = rx; l.rec_n = rn; l.updated_at = pgts(t0); }
        if (!gu && ((l.pass_pc == null ? null : l.pass_pc) !== pc || (l.ans_t || 0) !== (at || 0))) lec_set_pass(d, { p_set: l.id, p_pc: pc, p_t: at });   /* 새 기준을 이미 넘은 학생은 바로 통과 */
      }
      return false;
    });
    return bad == null ? { made: made } : { made: made, bad: bad };
  }
  /* lec__box_rm: 폴더 세트는 학생 기록이 하나라도 있으면 숨긴 보통 세트로 남기고 · 없으면 지움 · 손으로 올린 세트는 그대로 */
  function bRm(d, ids) {
    var n = bTab(d).length, l = 0, kept = 0;
    d.set = d.set.filter(function (s) {
      function mine(y) { return y.set_id === s.id; }
      if (s.box_id == null || ids.indexOf(s.box_id) < 0) return true;
      l += 1;
      if (!d.sprog.some(mine) && !d.stry.some(mine) && !d.srec.some(mine)) return false;
      s.hidden = true; s.box_id = null; s.updated_at = sNow();
      kept += 1;
      return true;
    });
    d.box = d.box.filter(function (b) { return ids.indexOf(b.id) < 0; });
    return { n: n - d.box.length, l: l, kept: kept };
  }
  /* lec_set_put 의 폴더 세트 갈래: 보관함 세트의 이름 · 문항을 고치고 맞춤 */
  function fSetPut(d, s, title, items) {
    var b = bFind(d, s.box_id), t = bText(title), sx;
    if (!t) return { ok: false, err: 'title' };
    if (bTab(d).some(function (x) { return x !== b && x.folder === b.folder && x.title === t; })) return { ok: false, err: 'dup' };
    sx = s.kind === 'voc' ? bSplit(items) : { items: items, ex: null };
    if (b.title !== t || !fSame(b.items, sx.items) || !fSame(b.ex, sx.ex)) { b.title = t; b.items = sx.items; b.ex = sx.ex; b.n = items.length; b.updated_at = sNow(); }
    fSync(d, [b.id], false);
    s = sFind(d, s.id);
    return { ok: true, id: s.id, n: s.n, pick: sRk(s), items: s.items };
  }
  /* 폴더 만들기 · 이름 바꾸기 · 볼 반 · 고른 학생 · 시험 방식(p_d 에 있는 칸만 바꿈) */
  function lec_fold_put(d, a) {
    sGone(); sTabs(d);
    if (!sAdmin()) return { ok: false, err: 'forbidden' };
    var folder = bText(a.p_folder), p = a.p_d, fresh, to = null, cls = null, sids = null, opt = null, n, ro = {};
    if (!folder) return { ok: false, err: 'folder' };
    if (!isObj(p) || octets(pgText(p)) > 65536) return { ok: false, err: 'input' };
    fresh = p['new'] === true;
    if (!fresh && p.name != null) {
      to = typeof p.name === 'string' ? bText(p.name) : null;
      if (!to) return { ok: false, err: 'folder' };
    }
    if (p.cls != null) {
      if (!isArr(p.cls) || p.cls.some(function (c) { return typeof c !== 'string' || sp(c) === '' || sp(c) === '*'; })) return { ok: false, err: 'cls' };
      cls = fUniq(p.cls.map(sp));
      if (cls.length > 30) return { ok: false, err: 'cls' };
    }
    if (p.sids != null) {
      if (!isArr(p.sids) || p.sids.some(function (c) { return typeof c !== 'string'; })) return { ok: false, err: 'sid' };
      sids = fUniq(p.sids);
    }
    if (p.opt != null) {
      opt = fOpt(p.opt);
      if (!opt) return { ok: false, err: 'input' };
    }
    n = bTab(d).filter(function (b) { return b.folder === folder; }).length;
    if (fresh && (fFind(d, folder) || n)) return { ok: false, err: 'dup' };
    if (!fresh && !fFind(d, folder) && !n) return { ok: false, err: 'none' };
    if (to && to !== folder && (fFind(d, to) || d.box.some(function (b) { return b.folder === to; }))) return { ok: false, err: 'dup' };
    if (sids) {   /* 명단에 있는 학생은 그대로 · 이름을 고친 학생(lec_home 과 같은 규칙)은 새 이름으로 · 이미 적혀 있던 학생은 명단에 없어도 남김 · 옛 화면이 보낸 옛 이름은 그 학생이 새 이름으로 이미 있을 때만 · 처음 온 모르는 학생은 뺌 */
      ro = roster(d); n = fFind(d, folder); n = n ? n.sids : [];
      sids = fUniq(sids.map(function (c) {
        var q;
        if (ro.some(function (r) { return r.skey === c; })) return c;
        q = ro.filter(function (r) { return r.rid !== '' && r.rid === c.split('|')[0]; });
        if (q.length === 1 && d.key.some(function (k) { return k.sid === c && k.pin !== '' && q[0].pins.indexOf(k.pin) >= 0; })) return q[0].skey;
        if (n.indexOf(c) >= 0) return c;
        return q.length === 1 && n.indexOf(q[0].skey) >= 0 ? q[0].skey : null;
      }).filter(function (c) { return c != null; }));
      if (sids.length > 200) return { ok: false, err: 'sid' };
    }
    return bAll(d, function () {
      var f = fFind(d, folder), now = sNow(), re, r;
      if (!f) { f = { folder: folder, class_ids: [], sids: [], opt: {}, created_at: now, updated_at: now }; d.fold.push(f); }
      if (to && to !== folder) {
        d.box.forEach(function (b) { if (b.folder === folder) { b.folder = to; b.updated_at = now; } });
        f.folder = to; f.updated_at = now; folder = to;
      }
      re = !!opt;   /* 같은 값이어도 이 폴더 세트에 모두 다시 적용 */
      if ((cls && !fSame(cls, f.class_ids)) || (sids && !fSame(sids, f.sids)) || (opt && !fSame(opt, f.opt))) {
        if (cls) f.class_ids = cls;
        if (sids) f.sids = sids;
        if (opt) f.opt = opt;
        f.updated_at = now;
      }
      r = fSync(d, d.box.filter(function (b) { return b.folder === folder; }).map(function (b) { return b.id; }), re);
      if (r.bad != null) return { ok: false, err: 'items', t: r.bad };
      return { ok: true, folder: folder, cls: f.class_ids.slice(), sids: f.sids.slice(), opt: clone(f.opt), made: r.made,
               open: d.box.filter(function (b) {
                 return b.folder === folder && b.set_ids.some(function (id) { var s = sFind(d, id); return s && !s.hidden && s.posted_on <= today() && s.class_ids.length + sSids(s).length > 0; });
               }).length };
    });
  }
  function lec_fold_del(d, a) {
    sGone(); sTabs(d);
    if (!sAdmin()) return { ok: false, err: 'forbidden' };
    var folder = bText(a.p_folder), ids, r;
    if (!folder) return { ok: false, err: 'folder' };
    ids = bTab(d).filter(function (b) { return b.folder === folder; }).map(function (b) { return b.id; });
    if (!fFind(d, folder) && !ids.length) return { ok: false, err: 'none' };
    d.fold = d.fold.filter(function (f) { return f.folder !== folder; });
    r = bRm(d, ids);
    return { ok: true, n: r.n, kept: r.kept };
  }
  /* 한 반의 결과 칸(그 반 학생 것만 · 기록이 있는 칸만) · 같은 보관함 세트에서 나온 세트들은 한 세트로 봄(칸 x = 기록이 있는 다른 세트) */
  function lec_set_board(d, a) {
    sGone(); sTabs(d);
    if (!sAdmin()) return { ok: false, err: 'forbidden' };
    var cls = sp(a.p_cls == null ? '' : a.p_cls), day = today(), ro, sets, lis;
    if (cls === '' || cls === '*') return { ok: false, err: 'cls' };
    ro = roster(d).filter(function (r) { return (r.cls || []).indexOf(cls) >= 0; }).map(function (r) { return r.skey; });
    function hit(s, sid) {   /* 이 학생의 기록이 있나 */
      var ks;
      if (sProg(d, sid, s.id)) return true;
      if (s.kind !== 'gu') return d.stry.some(function (t) { return t.sid === sid && t.set_id === s.id; });
      ks = fKs(s);
      return Object.keys(rLatestMap(d, sid, s.id)).some(function (k) { return ks.indexOf(k) >= 0; });
    }
    function cell(s, sid) {
      var m, p, lm, o, ks;
      if (s.kind !== 'gu') {
        m = sMe0(d, s, sid, day); p = sProg(d, sid, s.id);
        o = { t: m.test, b: p ? p.best : 0, n: p ? p.tn : 0 };
        if (s.kind === 'voc') o.s = m.seen;
        return o;
      }
      lm = rLatestMap(d, sid, s.id); ks = fKs(s);
      o = { d: 0, k: 0, a: 0, m: ks.length, y: 0 };
      ks.forEach(function (k) {
        var r = has(lm, k) ? lm[k] : null;
        if (!r) return;
        o.d += 1;
        if (r.mark === 'ok') o.k += 1;
        else if (r.mark === 'again') o.a += 1;
        else if (!(r.st === 'gone' || (r.done_at != null && tms(r.done_at) < nowMs() - 30 * DAY))) o.y += 1;
      });
      return o;
    }
    sets = d.set.filter(function (s) { return s.class_ids.indexOf(cls) >= 0 || sSids(s).some(function (x) { return ro.indexOf(x) >= 0; }); }).sort(sOrd).map(function (s) {
      var tw = [s], c = {};   /* 자기 + 같은 보관함 세트에서 나온 것(이 반에 안 열린 것도) */
      bTab(d).forEach(function (b) {
        if (b.set_ids.indexOf(s.id) >= 0) b.set_ids.forEach(function (id) { var t = sFind(d, id); if (t && tw.indexOf(t) < 0) tw.push(t); });
      });
      ro.forEach(function (sid) {
        var t = fBest(d, tw.filter(function (x) { return hit(x, sid); }), sid, s)[0], o;
        if (!t) return;
        o = cell(t, sid);
        if (t !== s) o.x = t.id;
        c[sid] = o;
      });
      return { id: s.id, c: c };
    });
    lis = !d.li || !isArr(d.li.lis) ? [] : d.li.lis.filter(function (x) { return x.class_ids.indexOf(cls) >= 0; }).sort(liOrd).map(function (x) {
      var au = liOf(d.li.aud, x.aud), c = {};
      ro.forEach(function (sid) {
        var m = liMe((d.li.tr || {})[x.id + '|' + sid] || null, au);
        if (m) c[sid] = { g: m.g, ok: m.ok == null ? null : m.ok, m: au.ans.length, p: m.p };
      });
      return { id: x.id, c: c };
    });
    return { ok: true, today: day, at: sNow(), sets: sets, lis: lis };
  }
  function fKs(s) {   /* 구문의 녹음 문장 열쇠(말하기를 고른 세트는 종류마다) */
    var o = [];
    if (!rxOf(s)) return sRkAny(s);
    rxOf(s).forEach(function (t) { sRkAny(s).forEach(function (k) { o.push(t + ':' + k); }); });
    return o;
  }
  /* 연습 자료: 저장소에 한 번만(d.fds) */
  function fdEnsure(d) { return FOLDQ && fdOn() && d.fds !== 1 && d.bx === 1 && fSeed(d); }
  function fSeed(d) {
    var me = ME, F = '고1 11월 모의', t = pgts(atMs(-1, 21, 0)), r, A = 's1001|김하늘', B = 's1003|박구름', C = 's1004|최새봄', G = 's2002|윤가람', L2, L3;
    if (!bTab(d).some(function (b) { return b.folder === F; })) return false;
    ME = { name: 'Benjamin', admin: true };
    try { r = lec_fold_put(d, { p_folder: F, p_d: { cls: ['c-g1a'], sids: [G] } }); } finally { ME = me; }
    if (!r.ok) return false;
    function put(sid, s, best, pass, tn) {
      var cards = {}, kn = [], n = Math.round(best * s.n / 100);
      if (!s || sProg(d, sid, s.id)) return;
      s.items.forEach(function (e, i) { cards[e.k] = i < n ? { s: 1, d: [dayStr(-1)], t: dayStr(-1) } : { s: 1, w: 1, z: dayStr(-1) }; if (i < n) kn.push(e.k); });
      d.sprog.push({ sid: sid, set_id: s.id, cards: cards, kn: kn, tn: tn, f1: best, last_sc: n, best: best, pass_at: pass ? t : null, sv_day: null, sv_n: 0, first_at: t, last_at: t });
    }
    L2 = d.set.filter(function (s) { return s.box_id != null && s.title === '고1 11월 모의 29~35번'; })[0];
    L3 = d.set.filter(function (s) { return s.box_id != null && s.title === '고1 11월 모의 36~40번'; })[0];
    if (L2) { put(A, L2, 100, true, 1); put(C, L2, 90, true, 2); put(B, L2, 60, false, 1); }
    if (L3) { put(C, L3, 100, true, 1); put(G, L3, 75, false, 1); }
    d.fds = 1;
    return true;
  }
  SIG.lec_fold_put = { p_folder: 'text', p_d: 'json' };
  SIG.lec_fold_del = { p_folder: 'text' };
  SIG.lec_set_board = { p_cls: 'text' };
  STAFF.lec_fold_put = lec_fold_put;
  STAFF.lec_fold_del = lec_fold_del;
  STAFF.lec_set_board = lec_set_board;
  w.LecMock.noFold = function (on) { if (on !== undefined) NOFOLD = !!on; return NOFOLD; };
  w.LecMock.foldRows = function () { return clone(fTab(load())); };
  w.LecMock.foldSeed = function () { var d = load(), r = d.fds === 1 || fSeed(d); save(d); return !!r; };

  /* ======================================================= RX1 말하기 무대(12-26) 흉내 — lec_rx_*(class-setup.sql RX1 절과 같은 규칙 · 둘이 다르면 SQL 이 기준)
     세트 칸 rx = 고른 종류(구문 ih · sh · en · 어휘 vo) | null · 녹음 줄(srec)의 열쇠 = '종류:문항'(ih:k12) + wv · seg · bad · was(지난번 다시) · 녹음할 수 = rec_n 을 함께 씀
     ?rx=0 / LecMock.noRx(true) = RX1 전 서버(함수 404 · rx 칸 없음 · 아래 시연 자료도 걷어 냄 = 옛 시험이 보던 답 그대로)
     시연 자료(rxEnsure · d.rxs 표시 · 지어낸 값):
       구문 «11월 주요 구문» = ih · sh · en · 8문장 가운데 5문장(?recn=N 이면 N) · 어휘 «고1 11월 모의 18~24번» = vo · 12개 → 이 두 세트의 rec_n · pick · recs 도 그 수로 바뀜(서버와 같음)
       구문: 정단비 = 아직 안 냄 · 이바다 = 입해석 좋아요 4 + 다시 1(끊는 자리 · 덩어리 1) · 쉐도잉 5 듣기 전 · 영어로 말하기 전 · 최새봄 = 입해석 · 쉐도잉 좋아요 · 영어로 말하기 듣기 전 ·
             김하늘 = 입해석 3만 · 박구름 = 입해석 5 · 쉐도잉 2 · 한겨울 = 입해석 다시 2 · 영어로 말하기 다시 1 · 윤가람 = 셋 다 듣기 전 · 강노을 = 40일 전 것(들을 길 없음)
             (한겨울 · 윤가람 · 강노을 = 고2 B반 = 반을 옮긴 학생 흉내)
       어휘: 정단비 = 아직 안 냄 · 이바다 = 7개만 듣기 전 · 최새봄 = 좋아요 11 + 다시 1(발음) · 윤가람 = 12 듣기 전 */
  var NORX = false;
  try { NORX = /[?&]rx=0(&|$)/.test(w.location.search); } catch (e) { NORX = false; }
  /* ?rxal=1(처음 한 번) = 시연 구문의 해석에도 양옆이 빈칸인 «/» 를 넣음 = 덩어리 짝(rxPairs al true) 시험용 · 기본은 해석이 통글(al false) */
  var RXAL = false;
  try { RXAL = /[?&]rxal=1(&|$)/.test(w.location.search); } catch (e) { RXAL = false; }
  var RXALT = ['날마다 읽는 것은 / 어휘를 풍부하게 만든다.', '그 책은 / 내가 어제 빌린 / 아주 재미있다.', '중요하다 / 약속을 지키는 것은.', '그녀는 너무 피곤했다 / 그래서 일찍 잠들었다.',
               '그는 우리를 도왔을 뿐 아니라 / 우리에게 조언도 해 주었다.', '시간이 더 있다면 / 나는 기타 치는 법을 배울 텐데.', '더 많이 연습할수록 / 더 쉬워진다.', '숙제를 끝낸 뒤 / 그는 놀러 나갔다.'];
  var RXK = ['ih', 'sh', 'en', 'vo'], RXKEY = /^(ih|sh|en|vo):/;
  function rxOf(s) { return !NORX && s && isArr(s.rx) && s.rx.length ? s.rx : null; }
  function rxSt(r) { return r.mark === 'again' ? 'again' : (r.mark === 'ok' ? 'ok' : 'sent'); }
  function rxRow(d, path) {
    var i;
    for (i = 0; i < d.srec.length; i += 1) { if (d.srec[i].path === path) return RXKEY.test(d.srec[i].k) ? d.srec[i] : null; }
    return null;
  }
  /* lec__rx_me: 짧게 = [{t, n, s 듣기 전(들을 수 있는 것만), o, a, w, g 냈지만 들을 수 없는 것}] · 자세히 = {종류: {문항: {st, why, bad, at, ms}}} */
  function rxMe(d, s, sid, full) {
    var kinds = rxOf(s) || [], ks = sRkAny(s), lm = rLatestMap(d, sid, s.id), out = full ? {} : [], i, j, r, o, t;
    for (i = 0; i < kinds.length; i += 1) {
      t = kinds[i];
      o = full ? {} : { t: t, n: ks.length, s: 0, o: 0, a: 0, w: 0, g: 0 };
      for (j = 0; j < ks.length; j += 1) {
        r = has(lm, t + ':' + ks[j]) ? lm[t + ':' + ks[j]] : null;
        if (!r) continue;
        if (full) { o[ks[j]] = { st: rxSt(r), why: r.why, bad: r.mark === 'again' ? (r.bad || []).slice() : [], at: r.done_at, ms: r.ms }; continue; }
        if (r.mark === 'again') { if (!o.a) o.w = r.why; o.a += 1; } else if (r.mark === 'ok') o.o += 1; else if (r.st === 'gone' || (r.done_at != null && tms(r.done_at) < nowMs() - 30 * DAY)) o.g += 1; else o.s += 1;
      }
      if (full) out[t] = o; else out.push(o);
    }
    return out;
  }
  function rxSegIn(v) {
    var o = [], i, a, b;
    if (!isArr(v) || v.length > 40) return null;
    for (i = 0; i < v.length; i += 1) {
      if (!isArr(v[i]) || v[i].length !== 2 || typeof v[i][0] !== 'number' || typeof v[i][1] !== 'number') return null;
      a = v[i][0]; b = v[i][1];
      if (!(a >= 0 && b >= a && b <= 60000)) return null;
      o.push([Math.round(a), Math.round(b)]);
    }
    return o;
  }
  function lec_rx_begin(d, a) {
    sGone(); sTabs(d);
    var st = sStart(d, a.p_key), s;
    if (st.e) return st.e;
    s = sFind(d, a.p_set);
    if (!s || !sOpen(s, st.k.cls, st.k.sid) || !rxOf(s) || rxOf(s).indexOf(a.p_kind) < 0) return { ok: false, err: 'none' };
    if (a.p_k == null || sRkAny(s).indexOf(a.p_k) < 0) return { ok: false, err: 'pick' };
    var pv = rLatestMap(d, st.k.sid, s.id)[a.p_kind + ':' + a.p_k];   /* 바로 앞 냄이 «다시»였나(안 들은 냄이면 그 줄의 was 를 이어받음) */
    return recNew(d, st.k, s, a.p_kind + ':' + a.p_k, a, { was: !!pv && (pv.mark === 'again' || (pv.mark === '' && !!pv.was)), wv: /^[0-9a-z]{0,120}$/.test(str(a.p_wv)) ? str(a.p_wv) : '', seg: rxSegIn(a.p_seg) });
  }
  function lec_rx_set(d, a) {
    sGone(); sTabs(d);
    if (!sAdmin()) return { ok: false, err: 'forbidden' };
    var ids = c2ArrArg(a.p_sets, 'uuid', 'p_sets'), ks = c2ArrArg(a.p_kinds, 'text', 'p_kinds') || [], n = a.p_n, seen = [], out = [], skip = 0, i, s, my;
    if (!ids || !ids.length || ids.length > 60 || ids.indexOf(null) >= 0) return { ok: false, err: 'input' };
    if (n != null && (n < 0 || n > 99999)) return { ok: false, err: 'input' };
    for (i = 0; i < ks.length; i += 1) { if (RXK.indexOf(ks[i]) < 0) return { ok: false, err: 'input' }; }
    ids = ids.filter(function (x) { if (seen.indexOf(x) >= 0) return false; seen.push(x); return true; });
    for (i = 0; i < ids.length; i += 1) { if (!sFind(d, ids[i])) return { ok: false, err: 'none' }; }
    ids.forEach(function (id) {
      s = sFind(d, id);
      my = RXK.filter(function (k) { return ks.indexOf(k) >= 0 && (k === 'vo' ? s.kind === 'voc' : s.kind === 'gu'); });
      if (s.kind === 'gram' || (ks.length && !my.length)) { skip += 1; return; }
      s.rx = my.length ? my : null;
      if (n != null) s.rec_n = n ? n : null;
      s.updated_at = sNow();
      out.push({ id: s.id, kinds: my, rn: s.rec_n == null ? null : s.rec_n });
    });
    return { ok: true, n: out.length, skip: skip, sets: out };
  }
  function lec_rx_staff(d, a) {
    sGone(); sTabs(d);
    if (!sAdmin()) return { ok: false, err: 'forbidden' };
    var s = sFind(d, a.p_set), kinds, ks, items = [], rows = [], sids = [];
    if (!s) return { ok: false, err: 'none' };
    kinds = rxOf(s) || [];
    ks = kinds.length ? sRkAny(s) : [];
    s.items.forEach(function (it, i) {
      if (ks.indexOf(it.k) < 0) return;
      items.push(s.kind === 'voc' ? { k: it.k, no: i + 1, w: it.w, m: it.m } : { k: it.k, no: i + 1, e: it.e, t: it.t });
    });
    d.srec.forEach(function (r) { if (r.set_id === s.id && r.sid !== '' && sids.indexOf(r.sid) < 0) sids.push(r.sid); });
    sids.sort(cmpC).forEach(function (sid) {
      var lm = rLatestMap(d, sid, s.id), o = { sid: sid, sname: sName(d, sid), last: null, r: [] };
      kinds.forEach(function (t) {
        ks.forEach(function (k) {
          var r = has(lm, t + ':' + k) ? lm[t + ':' + k] : null;
          if (!r) return;
          if (o.last === null || tms(r.done_at) > tms(o.last)) o.last = r.done_at;
          o.r.push({ id: r.id, t: t, k: k, path: r.st === 'gone' || (r.done_at != null && tms(r.done_at) < nowMs() - 30 * DAY) ? '' : r.path,
                     mime: r.mime, ms: r.ms, at: r.done_at, st: rxSt(r), mark: r.mark, why: r.why, bad: (r.bad || []).slice(),
                     wv: str(r.wv), seg: r.seg == null ? null : r.seg, heard_at: r.heard_at, was: r.was ? 'again' : '' });
        });
      });
      if (o.r.length) rows.push(o);
    });
    return { ok: true, today: today(), set: { id: s.id, kind: s.kind, title: s.title, class_ids: s.class_ids, kinds: kinds, rn: s.rec_n == null ? null : s.rec_n },
             ks: ks, items: items, rows: rows };
  }
  function lec_rx_mark(d, a) {
    sGone(); sTabs(d);
    if (!sAdmin()) return { ok: false, err: 'forbidden' };
    var p = a.p_rows, i, x, r, go = [], ids = [], now = sNow(), b;
    function find(id) { return d.srec.filter(function (y) { return y.id === id && (y.st === 'done' || y.st === 'gone'); })[0] || null; }
    if (!isArr(p) || p.length < 1 || p.length > 200) return { ok: false, err: 'input' };
    for (i = 0; i < p.length; i += 1) {
      x = p[i];
      if (!isObj(x) || typeof x.id !== 'string' || !/^[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$/i.test(x.id) || ids.indexOf(x.id.toLowerCase()) >= 0) return { ok: false, err: 'input', at: i };
      ids.push(x.id.toLowerCase());
      if (x.m !== '' && x.m !== 'ok' && x.m !== 'again') return { ok: false, err: 'mark', at: i };
      if (x.w != null && [0, 1, 2, 3, 4].indexOf(x.w) < 0) return { ok: false, err: 'input', at: i };
      if (x.m === 'ok' && x.w) return { ok: false, err: 'input', at: i };
      b = x.b == null ? [] : x.b;
      if (!isArr(b) || b.length > 20 || b.some(function (v) { return typeof v !== 'number' || Math.floor(v) !== v || v < 0 || v > 99; })) return { ok: false, err: 'input', at: i };
      b = x.m === 'again' ? b.filter(function (v, j) { return b.indexOf(v) === j; }).sort(function (u, v) { return u - v; }) : [];
      r = find(ids[i]);
      if (!r) return { ok: false, err: 'none', at: i };
      go.push({ r: r, m: x.m, w: x.m === 'again' ? (x.w || 0) : 0, b: b });
    }
    go.forEach(function (g) {
      g.r.mark = g.m; g.r.why = g.w; g.r.bad = g.b; g.r.heard_by = g.m === '' ? '' : 'Benjamin'; g.r.heard_at = g.m === '' ? null : now;
    });
    return { ok: true, n: go.length };
  }
  function lec_rx_list(d) {
    sGone(); sTabs(d);
    if (!sAdmin()) return { ok: false, err: 'forbidden' };
    var sets = {}, un = 0, ro = {};
    roster(d).forEach(function (r) { ro[r.skey] = r.cls || []; });
    d.set.forEach(function (s) {
      var kinds = rxOf(s), ks = {}, sid = {}, last = {}, n = 0;
      if (!kinds) return;
      sRkAny(s).forEach(function (k) { kinds.forEach(function (t) { ks[t + ':' + k] = 1; }); });
      d.srec.forEach(function (r) {
        var kk = r.sid + '\u0000' + r.k;
        if (r.set_id !== s.id || r.sid === '' || (r.st !== 'done' && r.st !== 'gone') || !has(ks, r.k)) return;
        if (has(ro, r.sid) && (ro[r.sid].some(function (c) { return s.class_ids.indexOf(c) >= 0; }) || sSids(s).indexOf(r.sid) >= 0)) sid[r.sid] = 1;   /* 지금 이 세트의 반에 있는 학생과 고른 학생만 */
        if (r.st === 'done' && tms(r.done_at) >= nowMs() - 30 * DAY && (!has(last, kk) || tms(r.done_at) > tms(last[kk].done_at))) last[kk] = r;
      });
      Object.keys(last).forEach(function (kk) { if (last[kk].mark === '') n += 1; });
      un += n;
      sets[s.id] = { kinds: kinds.slice(), rn: s.rec_n == null ? null : s.rec_n, st: Object.keys(sid).length, un: n };
    });
    return { ok: true, un: un, sets: sets };
  }
  function rxEnsure(d) {
    if (!d || d.s1 !== 1 || (NORX ? d.rxs !== 1 : d.rxs === 1)) return false;
    var sg = sFind(d, S1ID.SG), sv = sFind(d, S1ID.SV), no = 0;
    if (NORX) {   /* 걷어 냄: 종류 · 녹음할 수 · 말하기 녹음 줄과 파일 */
      d.set.forEach(function (s) { if (s.rx) { s.rx = null; s.rec_n = s.id === S1ID.SG ? RECN : null; } });
      d.srec = d.srec.filter(function (r) { if (!RXKEY.test(str(r.k))) return true; delete d.recobj[r.path]; return false; });
      d.rxs = 0;
      return true;
    }
    function rnd(seed) { var h = 7; str(seed).split('').forEach(function (c) { h = (h * 131 + c.charCodeAt(0)) % 2147483647; }); return function () { h = (h * 48271) % 2147483647; return h / 2147483647; }; }
    /* 한 줄 = 문항 글에서 셈한 길이 · 덩어리마다 말한 구간 하나 · 그 구간에서만 목소리 줄이 솟음 */
    function rec(s, sid, t, k, day, hh, mm, m, y, b) {
      var it = s.items.filter(function (x) { return x.k === k; })[0], R = rnd(sid + t + k), P = L().rxPairs, prt, len, seg = [], at = Math.round(400 + R() * 1400), ms, wv = '', i, j, id, path, tm, on, c;
      no += 1;
      prt = t === 'vo' ? [it.w, it.m] : P(it.e, it.t).p.map(function (x) { return t === 'ih' ? x[1] : x[0]; });
      if (t === 'ih' && prt.length === 1) prt = L().sayParts(it.e).map(function (x, i2, a2) { return it.t.slice(Math.floor(it.t.length * i2 / a2.length), Math.floor(it.t.length * (i2 + 1) / a2.length)); });
      for (i = 0; i < prt.length; i += 1) {
        len = t === 'ih' ? prt[i].replace(/\s/g, '').length * 170 : (t === 'vo' ? 300 + prt[i].length * 90 : prt[i].split(' ').length * 380);
        len = Math.max(320, Math.round(len * (0.85 + R() * 0.4)));
        seg.push([at, at + len]);
        at += len + Math.round(220 + R() * 700);
      }
      ms = seg[seg.length - 1][1] + 900;
      for (i = 0; i < 96; i += 1) {
        c = (i + 0.5) * ms / 96; on = false;
        for (j = 0; j < seg.length; j += 1) { if (c >= seg[j][0] && c <= seg[j][1]) on = true; }
        j = on ? 9 + Math.floor((0.35 + 0.65 * Math.abs(Math.sin(i * 0.9))) * (14 + R() * 11)) : Math.floor(R() * 2);
        wv += '0123456789abcdefghijklmnopqrstuvwxyz'.charAt(Math.min(35, j));
      }
      id = '5e740000-0000-4000-8000-' + pad(String(no), 12);
      path = s.id + '/5e74' + pad(String(no), 28) + '.webm';
      tm = day === 0 ? nowMs() - 30 * MINUTE + no * 1000 : atMs(day, hh, mm) + no * 1000;
      d.srec.push({ id: id, sid: sid, set_id: s.id, k: t + ':' + k, path: path, mime: 'audio/webm', bytes: ms * 4, ms: ms, st: 'done', exp_at: pgts(tm + 10 * MINUTE), at: pgts(tm),
                    done_at: pgts(tm + 2000), mark: m, why: y || 0, bad: b || [], wv: wv, seg: seg, heard_by: m ? 'Benjamin' : '', heard_at: m ? pgts(tm + HOUR) : null });
      d.recobj[path] = { size: ms * 4, mime: 'audio/webm', at: pgts(tm) };
    }
    /* m = 문항마다 한 글자: o 좋아요 · . 듣기 전 · 1~4 다시(까닭) · 빈칸 = 안 냄 */
    function many(s, sid, t, m, day, hh, bad) {
      sRkAny(s).forEach(function (k, i) {
        var c = m.charAt(i % Math.max(m.length, 1));
        if (!m || i >= m.length || c === ' ') return;
        rec(s, sid, t, k, day, hh, 10, c === 'o' ? 'ok' : (c === '.' ? '' : 'again'), +c || 0, +c ? bad || [] : []);
      });
    }
    var BD = 's1002|이바다', SB = 's1004|최새봄', HN = 's1001|김하늘', GR = 's1003|박구름', GW = 's2001|한겨울', YG = 's2002|윤가람', KN = 's2003|강노을';
    if (sg) {
      sg.rx = ['ih', 'sh', 'en'];
      sg.rec_n = RECN || 5;
      if (RXAL && sg.items.length === RXALT.length) sg.items.forEach(function (it, i) { it.t = RXALT[i]; });
      many(sg, BD, 'ih', 'o1ooo', -1, 20, [1]); many(sg, BD, 'sh', '.....', 0, 0);
      many(sg, SB, 'ih', 'ooooo', -1, 19); many(sg, SB, 'sh', 'ooooo', -1, 19); many(sg, SB, 'en', '.....', 0, 0);
      many(sg, HN, 'ih', '...', -1, 21);
      many(sg, GR, 'ih', '.....', -1, 22); many(sg, GR, 'sh', '..', -1, 22);
      many(sg, GW, 'ih', '2oo3o', -1, 18, [0]); many(sg, GW, 'sh', 'ooooo', -1, 18); many(sg, GW, 'en', 'oo3oo', -1, 18);
      many(sg, YG, 'ih', '.....', -1, 23); rLatestMap(d, YG, sg.id)['ih:' + sRkAny(sg)[1]].was = true; many(sg, YG, 'sh', '.....', -1, 23); many(sg, YG, 'en', '.....', -1, 23);
      many(sg, KN, 'ih', 'ooooo', -40, 20);
    }
    if (sv) {
      sv.rx = ['vo'];
      sv.rec_n = 12;
      many(sv, BD, 'vo', '.......', -1, 20);
      many(sv, SB, 'vo', 'ooo1oooooooo', -1, 19);
      many(sv, YG, 'vo', '............', -1, 23);
    }
    d.rxs = 1;
    return true;
  }
  IMPL.lec_rx_begin = lec_rx_begin;
  SIG.lec_rx_begin = { p_key: 'text', p_set: 'uuid', p_kind: 'text', p_k: 'text', p_mime: 'text', p_bytes: 'int', p_ms: 'int', p_wv: 'text', p_seg: 'json' };
  SIG.lec_rx_set = { p_sets: 'uuidarr', p_kinds: 'textarr', p_n: 'int' };
  SIG.lec_rx_staff = { p_set: 'uuid' };
  SIG.lec_rx_mark = { p_rows: 'json' };
  SIG.lec_rx_list = {};
  STAFF.lec_rx_set = lec_rx_set;
  STAFF.lec_rx_staff = lec_rx_staff;
  STAFF.lec_rx_mark = lec_rx_mark;
  STAFF.lec_rx_list = lec_rx_list;
  w.LecMock.noRx = function (on) { if (on !== undefined) { NORX = !!on; load(); } return NORX; };

  /* ================================================================ LI1(12-27) 듣기(풀고 채점) · 수업 자료 연습 서버
     ?lis=1 = 올라온 듣기 · 자료가 있는 연습 자료 · ?lis=0 = 함수를 아직 안 넣은 서버 · 없으면 듣기 파일만 있고 올린 것은 없음(전 그대로)
     문항 · 해설 · 쪽 그림과 소리는 모두 여기서 지어내 그림(실제 시험 내용 없음) · d.li = {aud, lis, tr, doc, see} */
  var LIQ = -1;
  try { LIQ = /[?&]lis=1(&|$)/.test(w.location.search) ? 1 : /[?&]lis=0(&|$)/.test(w.location.search) ? 0 : -1; } catch (e) { LIQ = -1; }
  w.LecMock.lis = function (v) { if (v !== undefined) { LIQ = v; load(); } return LIQ; };
  var LI_TY = ['목적', '의견', '요지', '그림과 다른 것', '할 일', '지불할 금액', '못 하는 까닭', '언급되지 않은 것', '내용과 다른 것', '표에서 고르기', '알맞은 응답', '알맞은 응답', '긴 대화의 응답', '긴 대화의 응답', '상황에 맞는 말', '긴 담화 · 주제', '긴 담화 · 언급되지 않은 것'];
  var LI_ANS = [3, 1, 5, 2, 4, 1, 3, 5, 2, 4, 3, 1, 2, 5, 4, 2, 3], LI_F = {};
  function liId(k, n) { return 'a11d0000-0' + k + '00-4000-8000-' + ('000000000000' + n).slice(-12); }
  /* 문장 자료 {s: [[시작 초, 끝 초, 줄마다 [x0, y0, x1, y1]]], b: [[문장, x0, y0, x1, y1]]} — 연습 회차 하나(고1 10월)만 넣어 둠(없는 회차 = «5초 뒤로»).
     낱말마다 자리를 먼저 정하고 그 자리에 맞춰 그려서(liX) 표시가 글과 꼭 맞음 · 문장은 여기서 지음 */
  var LI_SAY = [['W:', 0, 'Hello, this is a sample talk.'], ['', 1, 'It was written for this page,'], ['', 1, 'so no real test is here.'], ['M:', 2, 'You can tap any sentence.'], ['', 3, 'Then it plays from there.']], LI_BL = /^(sample|written|sentence\.|plays)$/;
  function liWords(l) { var a = l[2].split(' '), i, x = 84, r = []; for (i = 0; i < a.length; i += 1) { r.push([a[i], x, x + a[i].length * 22]); x += a[i].length * 22 + 14; } return r; }
  function liSay(t) {
    var o = { s: [], b: [] }, i, j, k, a, y;
    for (i = 0; i < LI_SAY.length; i += 1) {
      k = LI_SAY[i][1]; a = liWords(LI_SAY[i]); y = 135 + i * 75;
      if (!o.s[k]) o.s[k] = [t + 2 + k * 2, t + 3.6 + k * 2];
      o.s[k].push([a[0][1], y - 42, a[a.length - 1][2], y + 14]);
      for (j = 0; j < a.length; j += 1) if (LI_BL.test(a[j][0])) o.b.push([k, a[j][1], y - 42, a[j][2], y + 14]);
    }
    return o;
  }
  /* 중학 듣기평가(20문항 · 해설 없이 영어 대본만) 연습 회차 하나 — 이름과 순서는 우리가 고른 유형 이름이고 문항 · 소리는 지어낸 것 */
  var LI_TM = ['알맞은 그림', '하지 않은 것', '목적', '숫자 정보', '언급되지 않은 것', '장래 희망', '심정', '할 일', '제안', '이유', '방법', '장소', '위치', '부탁한 일', '제안', '숫자 정보', '한 일', '직업', '알맞은 응답', '알맞은 응답'];
  function liAum(n, g, yy, mm, no) {
    var i, at = [], qs = [], xs = [], an = [];
    for (i = 0; i < 20; i += 1) { at.push(i * 10); an.push((i * 3 + 1) % 5 + 1); qs.push([984, i === 0 || i === 12 ? 830 : 460 + (i % 3) * 30]); xs.push([984, 460, liSay(at[i])]); xs[i][2].z = at[i] + 9; }
    return { id: liId(1, n), grade: g, yy: yy, mm: mm, title: yy + '년 ' + no + '회 ' + g + ' 듣기평가', dur: 210, at: at, ans: an, ty: LI_TM.slice(), q: qs, x: xs, st: 'ok' };
  }
  function liAud(n, g, yy, mm, q) {
    var i, at = [], qs = [], xs = [];
    for (i = 0; i < 17; i += 1) { at.push(i === 16 ? 180 : i * 12); qs.push(q ? [984, i === 3 || i === 9 ? 830 : 500 + (i % 3) * 30] : null); xs.push(q ? n === 1 ? [984, 640, liSay(at[i])] : [984, 400 + (i % 4) * 40] : null); }
    return { id: liId(1, n), grade: g, yy: yy, mm: mm, title: yy + '년 ' + mm + '월 ' + g, dur: 210, at: at, ans: LI_ANS.slice(), ty: LI_TY.slice(), q: qs, x: xs, st: 'ok' };
  }
  function liEnsure(d) {
    var on = LIQ === 1, t0, ch = false, r;
    if (!d.li) { d.li = { aud: [liAud(1, '고1', 2026, 10, true), liAud(2, '고1', 2026, 9, true), liAud(3, '고2', 2026, 10, true), liAud(4, '고3', 2026, 9, false), liAum(5, '중2', 2026, 9, 2)].concat([2025, 2024, 2023, 2022, 2021].map(function (y, i) { return liAud(6 + i, '고1', y, 9, true); })), lis: [], tr: {}, doc: [], see: {}, seed: 0 }; ch = true; }
    if (on === !!d.li.seed) return ch;   /* 연습 자료의 날짜는 처음 넣은 날 그대로 */
    d.li.seed = on ? 1 : 0;
    d.li.lis = d.li.lis.filter(function (x) { return !x.demo; });
    d.li.doc = d.li.doc.filter(function (x) { return !x.demo; });
    if (!on) return true;
    r = roster(d).filter(function (x) { return (x.cls || []).indexOf('c-g1a') >= 0; });
    d.li.lis.push({ id: liId(2, 1), aud: liId(1, 1), title: '2026년 10월 고1', class_ids: ['c-g1a'], posted_on: dayStr(0), hidden: false, by: 'Benjamin', demo: 1, at: 2 },
      { id: liId(2, 2), aud: liId(1, 2), title: '2026년 9월 고1', class_ids: ['c-g1a'], posted_on: dayStr(-9), hidden: false, by: 'Benjamin', demo: 1, at: 1 });
    d.li.doc.push(liDoc(1, '관계대명사 정리', 'doc', 4, 0), liDoc(2, '분사구문 연습 문제', 'doc', 2, -4), liDoc(3, '수업 판서', 'img', 1, -6), liDoc(4, '시제 한눈에', 'doc', 1, -12), liDoc(5, '접속사 정리', 'doc', 3, -20));
    t0 = pgts(nowMs() - 2 * 3600000);
    function tr(n, i, p, g, mins, fx) { if (r[i]) d.li.tr[liId(2, n) + '|' + r[i].skey] = { pick: p, fix: fx || null, seen: liSeen(mins * 60), first_at: t0, last_at: t0, graded_at: g ? t0 : null }; }
    function mix(bad, upto) { return LI_ANS.map(function (a, i) { return i >= upto ? 0 : bad.indexOf(i + 1) >= 0 ? a % 5 + 1 : a; }); }
    d.li.tr = {};
    tr(1, 1, mix([8, 11, 15], 17), true, 3.5);
    tr(1, 2, mix([], 17), true, 1);
    tr(1, 3, mix([], 6), false, 1.2);
    tr(1, 4, mix([8, 13], 17), true, 3.5, mix([], 17));
    tr(2, 0, mix([4], 17), true, 3.5);
    return true;
  }
  function liSeen(sec) { var s = '', i; for (i = 0; i < 21; i += 1) s += i * 10 < sec ? '1' : '0'; return s; }
  function liDoc(n, t, k, pn, off) {
    var pg = [], i;
    for (i = 0; i < pn; i += 1) pg.push(k === 'img' ? [1200, 900] : [1240, 1754]);
    return { id: liId(3, n), title: t, kind: k, pg: pg, f: { e: k === 'img' ? 'webp' : 'pdf', b: 240000 }, save_on: n !== 2, class_ids: ['c-g1a'], posted_on: dayStr(off), hidden: false, st: 'ok', by: 'Benjamin', demo: 1, at: 100 - n };
  }
  function liNew() { var s = '', i; for (i = 0; i < 12; i += 1) s += '0123456789abcdef'.charAt(Math.floor(Math.random() * 16)); return 'a11d9999-0000-4000-8000-' + s; }
  function liOf(a, id) { var i; for (i = 0; i < a.length; i += 1) { if (a[i].id === id) return a[i]; } return null; }
  function liVis(x, cls) { return !x.hidden && (!x.st || x.st === 'ok') && x.posted_on <= today() && x.class_ids.some(function (c) { return (cls || []).indexOf(c) >= 0; }); }
  function liOrd(a, b) { return a.posted_on === b.posted_on ? (b.at || 0) - (a.at || 0) : a.posted_on < b.posted_on ? 1 : -1; }
  function liMe(t, au) {
    var m, i, p, bad = [];
    if (!t) return null;
    p = t.pick || [];
    m = { p: p.filter(function (v) { return v > 0; }).length, g: !!t.graded_at, hs: 10 * (String(t.seen || '').split('1').length - 1) };
    if (m.g) { for (i = 0; i < au.ans.length; i += 1) { if (p[i] !== au.ans[i]) bad.push(i + 1); } m.bad = bad; m.ok = au.ans.length - bad.length; m.fx = bad.filter(function (n) { return t.fix && t.fix[n - 1] === au.ans[n - 1]; }).length; }
    return m;
  }
  function liOpen(d, r, sid) {
    var au = liOf(d.li.aud, r.aud), t = d.li.tr[r.id + '|' + sid] || null, o = { ok: true, id: r.id, title: r.title, n: au.ans.length, dur: au.dur, at: au.at, q: au.q, aud: au.id, pick: t && t.pick || null, seen: t && t.seen || '', me: liMe(t, au) };
    if (t && t.graded_at) { o.ans = au.ans; o.ty = au.ty; o.x = au.x; o.fix = t.fix || null; }
    return o;
  }
  IMPL.lec_more = function (d, a) {
    var st = sStart(d, a.p_key);
    if (st.e) return st.e;
    return { ok: true, today: today(),
      lis: d.li.lis.filter(function (x) { return liVis(x, st.k.cls); }).sort(liOrd).slice(0, 60).map(function (x) { return { id: x.id, title: x.title, on: x.posted_on, n: liOf(d.li.aud, x.aud).ans.length, me: liMe(d.li.tr[x.id + '|' + st.k.sid], liOf(d.li.aud, x.aud)) }; }),
      doc: d.li.doc.filter(function (x) { return liVis(x, st.k.cls); }).sort(liOrd).slice(0, 60).map(function (x) { return { id: x.id, title: x.title, k: x.kind, on: x.posted_on, n: x.pg.length, seen: !!d.li.see[x.id + '|' + st.k.sid] }; }) };
  };
  IMPL.lec_lis_open = function (d, a) {
    var st = sStart(d, a.p_key), r;
    if (st.e) return st.e;
    r = liOf(d.li.lis, a.p_id);
    return r && liVis(r, st.k.cls) ? liOpen(d, r, st.k.sid) : { ok: false, err: 'none' };
  };
  IMPL.lec_lis_save = function (d, a) {
    var st = sStart(d, a.p_key), r, t, k, p = a.p_d || {}, s, i, o;
    if (st.e) return st.e;
    r = liOf(d.li.lis, a.p_id);
    if (!r || !liVis(r, st.k.cls)) return { ok: false, err: 'none' };
    k = r.id + '|' + st.k.sid;
    t = d.li.tr[k] || (d.li.tr[k] = { pick: null, fix: null, seen: '', first_at: pgts(nowMs()), graded_at: null });
    /* 0 으로 온 칸 = 앞 답 그대로 · 다시 맞힌 문항은 틀린 답이 덮지 않음(서버와 같음) */
    if (isArr(p.pick) && p.pick.length === liOf(d.li.aud, r.aud).ans.length && !t.graded_at) t.pick = p.pick.map(function (v, j) { return v >= 1 && v <= 5 ? v : (t.pick && t.pick[j]) || 0; });
    if (p.seen) { s = ''; o = String(p.seen); for (i = 0; i < 21; i += 1) s += o.charAt(i) === '1' || String(t.seen).charAt(i) === '1' ? '1' : '0'; t.seen = s; }
    if (isArr(p.fix) && p.fix.length === liOf(d.li.aud, r.aud).ans.length && t.graded_at) { i = liOf(d.li.aud, r.aud).ans; t.fix = p.fix.map(function (v, j) { var f = (t.fix && t.fix[j]) || 0; return v >= 1 && v <= 5 && f !== i[j] ? v : f; }); }
    t.last_at = pgts(nowMs());
    if (p.end && !t.graded_at) {
      if (!t.pick || t.pick.indexOf(0) >= 0) return { ok: false, err: 'left' };
      t.graded_at = pgts(nowMs());
    }
    return liOpen(d, r, st.k.sid);
  };
  IMPL.lec_doc_open = function (d, a) {
    var st = sStart(d, a.p_key), r;
    if (st.e) return st.e;
    r = liOf(d.li.doc, a.p_id);
    if (!r || !liVis(r, st.k.cls)) return { ok: false, err: 'none' };
    d.li.see[r.id + '|' + st.k.sid] = { at: d.li.see[r.id + '|' + st.k.sid] ? d.li.see[r.id + '|' + st.k.sid].at : pgts(nowMs()), last: pgts(nowMs()), n: 1 };
    return { ok: true, id: r.id, title: r.title, k: r.kind, on: r.posted_on, pg: r.pg, f: r.save_on ? r.f : null };
  };
  /* 선생님: 듣기 = 관리자만 · 자료 = 모든 선생님 */
  function liDay(v) { return /^\d{4}-\d{2}-\d{2}$/.test(v || '') && Math.abs(Date.parse(v) - Date.parse(today())) <= 400 * 86400000; }
  function liRows(d, m, id, fn) {   /* 기록이 있는 학생 모두(명단 밖 = 이름표의 뒤) */
    var o = [], k, s, r = roster(d), i, n;
    for (k in m) {
      if (!Object.prototype.hasOwnProperty.call(m, k) || k.indexOf(id + '|') !== 0) continue;
      s = k.slice(id.length + 1); n = s.slice(s.indexOf('|') + 1);
      for (i = 0; i < r.length; i += 1) { if (r[i].skey === s) n = r[i].name; }
      o.push(fn(s, n, m[k]));
    }
    return o.sort(function (a, b) { return a.sid < b.sid ? -1 : 1; });
  }
  function liCls(d, c) { return isArr(c) && c.length > 0 && c.every(function (x) { return d.classes.some(function (y) { return y.id === x; }); }); }
  function liIn(d, cls) { return roster(d).filter(function (r) { return (r.cls || []).some(function (c) { return cls.indexOf(c) >= 0; }); }); }
  function liAdm(fn) { return function (d, a) { return sAdmin() ? fn(d, a) : { ok: false, err: 'forbidden' }; }; }
  function liStf(fn) { return function (d, a) { return ME ? fn(d, a) : { ok: false, err: 'forbidden' }; }; }
  /* LT1(12-28): 듣기 올리기 = 선생님 누구나 자기 반에(운영 서버와 같은 규칙) · 정답 고치기는 원장님만 · 남의 반만 있는 줄은 선생님께 안 보임 */
  function liMy(d) { return sAdmin() ? null : d.classes.filter(function (c) { return !!ME && trimWs(c.owner) === ME.name; }).map(function (c) { return c.id; }); }
  function liKeep(d, x) { var my = liMy(d); return my ? x.class_ids.filter(function (c) { return my.indexOf(c) >= 0; }) : x.class_ids; }
  function liSee(d, x) { return sAdmin() || x.by === ME.name || liKeep(d, x).length > 0; }
  STAFF.lec_aud_list = liStf(function (d) {
    return { ok: true, aud: d.li.aud.map(function (x) { return { id: x.id, grade: x.grade, yy: x.yy, mm: x.mm, title: x.title, dur: x.dur, ans: x.ans, q: x.q.some(function (v) { return v; }), x: x.x.some(function (v) { return v; }) }; }).sort(function (a, b) { return a.grade < b.grade ? -1 : a.grade > b.grade ? 1 : b.yy * 100 + b.mm - a.yy * 100 - a.mm; }) };
  });
  STAFF.lec_aud_ans = liAdm(function (d, a) { var x = liOf(d.li.aud, a.p_id); if (!x) return { ok: false, err: 'none' }; if (!isArr(a.p_ans) || a.p_ans.length !== x.ans.length) return { ok: false, err: 'input' }; x.ans = a.p_ans; return { ok: true, ans: x.ans }; });
  STAFF.lec_lis_put = liStf(function (d, a) {
    var p = a.p_d || {}, x = p.id ? liOf(d.li.lis, p.id) : null, au, my = liMy(d);
    if (p.id && !x) return { ok: false, err: 'none' };
    if (x && my && x.by !== ME.name) return { ok: false, err: 'owner' };
    if (my && isArr(p.class_ids) && p.class_ids.some(function (c) { return my.indexOf(c) < 0 && !(x && x.class_ids.indexOf(c) >= 0); })) return { ok: false, err: 'cls' };
    if (!x && (!liCls(d, p.class_ids) || !liDay(p.posted_on))) return { ok: false, err: 'input' };
    if (!x) { au = liOf(d.li.aud, p.aud); if (!au) return { ok: false, err: 'none' }; x = { id: liNew(), aud: au.id, title: au.title, by: ME.name, at: nowMs() }; d.li.lis.push(x); }
    if (liCls(d, p.class_ids)) x.class_ids = p.class_ids;
    if (liDay(p.posted_on)) x.posted_on = p.posted_on;
    x.hidden = !!p.hidden;
    return { ok: true, id: x.id };
  });
  STAFF.lec_lis_del = liStf(function (d, a) {
    var x = liOf(d.li.lis, a.p_id);
    if (!x) return { ok: false, err: 'none' };
    if (!sAdmin() && x.by !== ME.name) return { ok: false, err: 'owner' };
    d.li.lis = d.li.lis.filter(function (y) { return y !== x; });
    return { ok: true };
  });
  STAFF.lec_lis_list = liStf(function (d) {
    return { ok: true, today: today(), lis: d.li.lis.filter(function (x) { return liSee(d, x); }).sort(liOrd).map(function (x) {
      var r = liIn(d, liKeep(d, x)), g = 0, t = 0;
      r.forEach(function (s) { var y = d.li.tr[x.id + '|' + s.skey]; if (y && y.graded_at) g += 1; if (y) t += 1; });
      return { id: x.id, aud: x.aud, title: x.title, class_ids: x.class_ids, posted_on: x.posted_on, hidden: x.hidden, by: x.by || '', n: liOf(d.li.aud, x.aud).ans.length, d: g, t: t };
    }) };
  });
  STAFF.lec_lis_staff = liStf(function (d, a) {
    var x = liOf(d.li.lis, a.p_id), au, my = liMy(d), mk = {};
    if (!x || !liSee(d, x)) return { ok: false, err: 'none' };
    if (my) liIn(d, my).forEach(function (s) { mk[s.skey] = 1; });
    au = liOf(d.li.aud, x.aud);
    return { ok: true, today: today(), lis: { id: x.id, aud: x.aud, title: x.title, class_ids: x.class_ids, posted_on: x.posted_on, hidden: x.hidden, by: x.by || '', n: au.ans.length, need: Math.max(1, au.dur - au.at[0]), ans: au.ans, ty: au.ty },
      rows: liRows(d, d.li.tr, x.id, function (s, n, t) { var m = liMe(t, au); m.sid = s; m.sname = n; m.last = t.last_at; return m; }).filter(function (m) { return !my || mk[m.sid]; }) };
  });
  STAFF.lec_doc_put = liStf(function (d, a) {
    var p = a.p_d || {}, x = p.id ? liOf(d.li.doc, p.id) : null;
    if (p.id && (!x || x.st === 'gone')) return { ok: false, err: 'none' };
    if (x && !sAdmin() && x.by !== ME.name) return { ok: false, err: 'owner' };
    if (p.done) { x.st = 'ok'; return { ok: true, id: x.id }; }
    if (!str(p.title).replace(/\s+/g, '') || (!x && (!liCls(d, p.class_ids) || !liDay(p.posted_on)))) return { ok: false, err: 'input' };
    if (x && x.st !== 'ok') return { ok: false, err: 'none' };
    if (!x) { if (!isArr(p.pg) || !p.pg.length || p.pg.length > 200) return { ok: false, err: 'input' }; x = { id: liNew(), kind: p.kind, pg: p.pg, f: p.f || null, st: 'wait', by: ME.name, at: nowMs() }; d.li.doc.push(x); }
    if (liCls(d, p.class_ids)) x.class_ids = p.class_ids;
    if (liDay(p.posted_on)) x.posted_on = p.posted_on;
    x.title = p.title; x.save_on = !!p.save; x.hidden = !!p.hidden;
    return { ok: true, id: x.id };
  });
  STAFF.lec_doc_del = liStf(function (d, a) {
    var x = liOf(d.li.doc, a.p_id);
    if (!x || (a.p_done && x.st !== 'gone')) return { ok: false, err: 'none' };
    if (!a.p_done && x.st === 'ok' && !sAdmin() && x.by !== ME.name) return { ok: false, err: 'owner' };
    if (!a.p_done) { x.st = 'gone'; return { ok: true }; }
    d.li.doc = d.li.doc.filter(function (y) { return y !== x; });
    return { ok: true };
  });
  STAFF.lec_doc_list = liStf(function (d) {
    return { ok: true, today: today(), doc: d.li.doc.filter(function (x) { return x.st === 'ok'; }).sort(liOrd).map(function (x) {
      var r = liIn(d, x.class_ids);
      return { id: x.id, title: x.title, k: x.kind, n: x.pg.length, f: x.f, save: x.save_on, class_ids: x.class_ids, posted_on: x.posted_on, hidden: x.hidden, by: x.by, s: r.filter(function (s) { return d.li.see[x.id + '|' + s.skey]; }).length };
    }), trash: d.li.doc.filter(function (x) { return x.st === 'gone'; }).map(function (x) { return { id: x.id, n: x.pg.length, f: x.f }; }) };
  });
  STAFF.lec_doc_staff = liStf(function (d, a) {
    var x = liOf(d.li.doc, a.p_id);
    if (!x) return { ok: false, err: 'none' };
    return { ok: true, id: x.id, title: x.title, pg: x.pg, f: x.f, rows: liRows(d, d.li.see, x.id, function (s, n, t) { return { sid: s, sname: n, at: t.at, last: t.last, n: t.n }; }) };
  });
  SIG.lec_more = { p_key: 'text' };
  SIG.lec_lis_open = { p_key: 'text', p_id: 'uuid' };
  SIG.lec_lis_save = { p_key: 'text', p_id: 'uuid', p_d: 'json' };
  SIG.lec_doc_open = { p_key: 'text', p_id: 'uuid' };
  SIG.lec_aud_list = {};
  SIG.lec_aud_ans = { p_id: 'uuid', p_ans: 'json' };
  SIG.lec_lis_put = { p_d: 'json' };
  SIG.lec_lis_del = { p_id: 'uuid' };
  SIG.lec_lis_list = {};
  SIG.lec_lis_staff = { p_id: 'uuid' };
  SIG.lec_doc_put = { p_d: 'json' };
  SIG.lec_doc_del = { p_id: 'uuid', p_done: 'bool' };
  SIG.lec_doc_list = {};
  SIG.lec_doc_staff = { p_id: 'uuid' };
  /* 지어낸 그림: q 문항 · x 해설 · p 쪽 */
  function liPic(wd, ht, fn) { var c = w.document.createElement('canvas'), g; c.width = wd; c.height = ht; g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, wd, ht); g.fillStyle = '#1A1A18'; fn(g); return c.toDataURL('image/webp', 0.8); }
  function liTx(g, a, x, y, size, gap) { var i; g.font = size + 'px "Pretendard Variable",sans-serif'; for (i = 0; i < a.length; i += 1) g.fillText(a[i], x, y + i * gap); }
  function liQ(i, z) {
    return liPic(z[0], z[1], function (g) {
      liTx(g, [(i + 1) + '. 연습 문항입니다. 알맞은 답을 고르시오.'], 10, 56, 44, 0);
      if (z[1] > 700) { g.lineWidth = 3; g.strokeRect(150, 100, 680, 330); g.beginPath(); g.arc(340, 270, 90, 0, 7); g.moveTo(690, 180); g.lineTo(570, 350); g.lineTo(760, 360); g.stroke(); }
      liTx(g, ['① 첫째 보기', '② 둘째 보기', '③ 셋째 보기', '④ 넷째 보기', '⑤ 다섯째 보기'], 30, z[1] > 700 ? 500 : 140, 44, 75);
    });
  }
  function liX(i, z, a) { return liPic(z[0], z[1], function (g) {
    if (z[2]) {
      liTx(g, [(i + 1) + '. [정답] ' + '①②③④⑤'.charAt(a - 1)], 10, 60, 44, 0);
      LI_SAY.forEach(function (l, n) { liTx(g, [l[0]], 10, 135 + n * 75, 44, 0); liWords(l).forEach(function (o) { g.save(); g.translate(o[1], 135 + n * 75); g.scale((o[2] - o[1]) / Math.max(1, g.measureText(o[0]).width), 1); g.fillText(o[0], 0, 0); g.restore(); }); });
      liTx(g, ['sample 견본', 'sentence 문장'], 10, 515, 44, 75);
      return;
    }
    liTx(g, [(i + 1) + '. [정답] ' + '①②③④⑤'.charAt(a - 1), 'W: This is a sample line for the practice page.', 'M: Every word here was written for this demo.', '여: 연습 화면에 쓰려고 지은 문장입니다.', '남: 실제 시험 문장은 들어 있지 않습니다.'], 10, 60, 40, 75); }); }
  function liP(t, i, z) { return liPic(z[0], z[1], function (g) { var k; liTx(g, [t], 110, 170, 54, 0); liTx(g, [(i + 1) + '쪽'], z[0] - 190, 170, 32, 0); g.fillStyle = '#D9D4C6'; for (k = 0; k * 58 + 260 < z[1] - 120; k += 1) g.fillRect(110, 250 + k * 58, (z[0] - 220) * (k % 4 === 3 ? 0.55 : 1), 16); }); }
  function liWav(dur, at) {   /* 번호마다 다른 높이의 짧은 소리 · 사이는 조용함 */
    var sr = 8000, n = dur * sr, b = new Uint8Array(44 + n), v = new DataView(b.buffer), i, j, k, f;
    function s4(o, s) { for (var q = 0; q < 4; q += 1) b[o + q] = s.charCodeAt(q); }
    s4(0, 'RIFF'); v.setUint32(4, 36 + n, true); s4(8, 'WAVE'); s4(12, 'fmt '); v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 1, true); v.setUint32(24, sr, true); v.setUint32(28, sr, true); v.setUint16(32, 1, true); v.setUint16(34, 8, true); s4(36, 'data'); v.setUint32(40, n, true);
    for (i = 44; i < 44 + n; i += 1) b[i] = 128;
    for (j = 0; j < at.length; j += 1) { if (j && at[j] === at[j - 1]) continue; f = 300 + j * 30; for (k = 0; k < 10; k += 1) { for (i = 0; i < 2400; i += 1) b[44 + (at[j] + k) * sr + i] = 128 + Math.round(22 * Math.sin(2 * Math.PI * f * i / sr) * Math.min(1, i / 200, (2400 - i) / 200)); } }
    return w.URL.createObjectURL(new w.Blob([b], { type: 'audio/wav' }));
  }
  function liUrl(d, bk, p, sid, cls, staffOn, xOpen) {
    var id = p.split('/')[0], f = p.split('/')[1] || '', r, i, t, ok;
    if (LI_F[p]) return LI_F[p];
    if (bk === 'lec-aud') {
      r = liOf(d.li.aud, id) || (OM && OM.aud(d, id));   /* SF1: 종이 없는 시험의 소리 */
      if (!r) return null;
      i = +f.slice(1, 3) - 1;
      ok = staffOn || d.li.lis.some(function (x) { return x.aud === id && liVis(x, cls); }) || (OM && OM.audOk(d, id, cls, sid, false));   /* OM1: 열린 OMR 과제의 회차도 */
      if (!ok) return null;
      if (f === 'a.m4a') return (LI_F[p] = liWav(r.dur, r.at));
      if (f.charAt(0) === 'q') return r.q[i] ? (LI_F[p] = liQ(i, r.q[i])) : null;
      t = staffOn || xOpen || d.li.lis.some(function (x) { return x.aud === id && d.li.tr[x.id + '|' + sid] && d.li.tr[x.id + '|' + sid].graded_at; }) || (OM && OM.audOk(d, id, cls, sid, i + 1));   /* 해설 = 채점한 뒤에만(xOpen = 해 보기 서버의 선생님은 그 전에도) */
      return t && r.x[i] ? liX(i, r.x[i], r.ans[i]) : null;
    }
    r = liOf(d.li.doc, id);
    if (!r || !(staffOn || liVis(r, cls))) return null;
    if (f.charAt(0) === 'p') { i = +f.replace(/\D/g, '') - 1; return r.pg[i] ? (LI_F[p] = liP(r.title, i, r.pg[i])) : null; }
    if (!r.save_on && !staffOn) return null;
    return r.kind === 'img' ? liP(r.title, 0, r.pg[0]) : w.URL.createObjectURL(new w.Blob(['%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj 2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj 3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 595 842]>>endobj trailer<</Root 1 0 R>>'], { type: 'application/pdf' }));
  }
  w.LecMock.fileUrls = function (bucket, paths, key) {
    return withDb(function (d) {
      var k = findKey(d, key), o = {}, i, u;
      if (!k) return null;
      for (i = 0; i < paths.length; i += 1) { u = liUrl(d, bucket, paths[i], k.sid, k.cls, false); if (u) o[paths[i]] = u; }
      return o;
    });
  };
  /* 선생님 화면: 자료 올리기 · 지우기 · 주소 */
  staff.filePut = function (bucket, path, blob) { return new Promise(function (ok, no) { setTimeout(function () { if (w.__lecOffline || w.__lecUpFail) { no(httpErr(500, 'upload', 'upload')); return; } LI_F[path] = w.URL.createObjectURL(blob); ok({ path: path }); }, 60); }); };
  staff.fileDel = function (bucket, paths) { return withDb(function () { paths.forEach(function (p) { delete LI_F[p]; }); return paths; }); };
  staff.fileUrls = function (bucket, paths) { return withDb(function (d) { var o = {}; paths.forEach(function (p) { var u = liUrl(d, bucket, p, '', [], true); if (u) o[p] = u; }); return o; }); };

  /* 시험용 손잡이 */
  w.LecMock.oldSrv = function (v) { if (v !== undefined) OLDSRV = v === 2 ? 2 : (v ? 1 : 0); return OLDSRV; };
  w.LecMock.goalSeed = function (on) { if (on !== undefined) { GOAL = !!on; load(); } return GOAL; };
  w.LecMock.cdlLaps = function (sid, lid) { return clone(cdlLaps(load(), sid, lid)); };
  w.LecMock.cdlDay = function () { return cdlDay(nowMs()); };

  /* ======================================================= SE1 (12-28) 선생님 «학생으로 보기»
     class-setup.sql SE1 절(lec_see · lec_see_ok · 파일 정책 lec_aud_see)과 같은 규칙: 선생님만 · 읽는 함수 스무 가지만 · 내 반 학생만(원장님 = 모두) ·
     부르는 동안만 쓰는 열쇠를 넣고 학생 함수를 부른 뒤 저장소를 통째로 되돌림 = 아무것도 안 남음 · 답 = {ok: true, r: 학생 함수의 답}
     ?nosee=1 = SE1 을 아직 안 넣은 서버(404) */
  var SEE_FN = {}, SEE_N = 0;
  ['lec_home', 'lec_att', 'lec_mark_me', 'lec_views_me', 'lec_hk_me', 'lec_paper', 'lec_pdf', 'lec_qna_peek', 'lec_qna_list', 'lec_family', 'lec_range_me', 'lec_feed_me',
    'lec_more', 'lec_lis_open', 'lec_doc_open', 'lec_set_home', 'lec_set_home_v2', 'lec_set_items', 'lec_set_more', 'lec_set_open_v2'].forEach(function (f) { SEE_FN[f] = 1; });
  function seeGone() { var q = ''; try { q = w.location.search; } catch (e) { q = ''; } return OLD || /[?&]nosee=1(?:&|$)/.test(q); }
  /* 이 선생님이 볼 수 있는 학생이면 명단 줄 · 아니면 까닭 글 */
  function seeWho(d, sid) {
    var sids = mySids(d), r = roster(d), i;
    if (sids && sids.indexOf(sid) < 0) return 'forbidden';
    for (i = 0; i < r.length; i += 1) { if (r[i].skey === sid) return r[i]; }
    return 'nomatch';
  }
  function seeRun(sid, fn, args) {
    var d, x, raw, a = {}, k, r = null, er = null, at = new Date(nowMs()).toISOString();
    if (seeGone()) throw httpErr(404, 'PGRST202', 'Could not find the function public.lec_see');
    if (!ME) return { ok: false, err: 'forbidden' };
    if (!has(SEE_FN, fn)) return { ok: false, err: 'fn' };
    d = load();
    x = seeWho(d, sid);
    if (typeof x === 'string') return { ok: false, err: x };
    for (k in args || {}) { if (has(args, k) && k !== 'p_key' && k !== 'p_box') a[k] = args[k]; }
    raw = JSON.stringify(d);
    SEE_N += 1;
    a.p_key = 'see-' + SEE_N + '-' + Math.random().toString(16).slice(2);
    d.key.push({ key: a.p_key, sid: sid, rid: x.rid, pin: '', sname: x.sname, cls: (x.cls || []).slice(), sch: schOf(d, sid), dev: '학생으로 보기', made_by: ME.name, created_at: at, last_at: at });
    save(d);
    try { r = rpc(fn, a); } catch (e) { er = e; }
    save(JSON.parse(raw));
    if (er) throw er;
    return { ok: true, r: r };
  }
  SIG.lec_see = { p_sid: 'text', p_fn: 'text', p_args: 'json?' };
  STAFF.lec_see = function (d, a) {
    var raw = JSON.stringify(d), o, k;
    try { return seeRun(a.p_sid, a.p_fn, a.p_args || {}); } finally {   /* 저장소를 못 쓰는 창 = d 가 곧 저장소라 그 자리에서 되돌림 */
      o = JSON.parse(raw);
      for (k in d) { if (has(d, k)) delete d[k]; }
      for (k in o) { if (has(o, k)) d[k] = o[k]; }
    }
  };
  /* ---- 우리 학생 «해 보기»(12-29) — class-setup.sql 의 lec_see_try 와 같은 약속: 학생 함수를 부른 뒤 저장소를 통째로 되돌리고 연습 상태(st)만 돌려줌
     상태 칸 = prog(set_id) · try(id) · lis(lis) · rec(id) · qna(id) · voice(id · 이 창에서 쓴 것만) · cheer(day) · mark · hk(이 학생 줄 전부) · 모두 선택 · 돌려주는 것은 «지금까지의 전부»
     연습에서만 다름: 통과한 세트도 처음부터 전체 문항 · 오늘 본 횟수를 안 셈(목록의 남은 횟수 · 문법 «내일»도 · 판이 끝난 답의 next 는 실제 그대로) · 녹음 파일을 안 봄 · 진짜로 쓴 질문 · 히즈톡은 못 지움({ok: false, err: 'preview'})
     지금 안 열린 세트 · 없는 듣기 · 없는 강의의 줄은 말없이 뺌 · 꼴이 틀림 · 남의 줄 = state · LecMock.seeBusy(몇 번) = 학생이 쓰는 중이라 자리가 안 남(busy)
     ?notry=1 · ?nosp=1 · window.__lecNoTry = 함수가 없는 서버(404 → 화면은 «보기만») */
  var TRY_FN = {}, TRY_BUSY = 0, TRY_MAX = 1500000, TRY_ID = { 'try': 'stry', rec: 'srec', qna: 'qna', voice: 'voice' };
  ['lec_set_card', 'lec_set_test', 'lec_set_ans', 'lec_set_due', 'lec_lis_save', 'lec_rec_begin', 'lec_rx_begin', 'lec_rec_done', 'lec_mark_set', 'lec_hk_tap', 'lec_ask', 'lec_qdel',
    'lec_voice_put', 'lec_voice_me', 'lec_voice_del', 'lec_cheer_put'].forEach(function (f) { TRY_FN[f] = 1; });
  var TRY_YD = { lec_set_home: 1, lec_set_home_v2: 1, lec_set_more: 1, lec_set_card: 1, lec_set_test: 1, lec_set_ans: 1, lec_set_due: 1 };   /* 오늘 끝낸 판을 어제 것으로 치는 함수 */
  function tryGone() { var q = ''; try { q = w.location.search; } catch (e) { q = ''; } return seeGone() || NOSET || NOSP || !!w.__lecNoTry || /[?&]notry=1(?:&|$)/.test(q); }
  function noSid(x, k2) { var o = {}, k; for (k in x) { if (has(x, k) && k !== 'sid' && k !== k2) o[k] = x[k]; } return o; }
  function tryTabs(d) {
    sTabs(d); voArr(d); mkArr(d); hkArr(d); chArr(d);
    if (!isArr(d.qna)) d.qna = [];
    if (!isObj(d.li)) d.li = {};
    if (!isObj(d.li.tr)) d.li.tr = {};
  }
  /* 상태 줄을 저장소에 겹침 → 꼴이 이상하거나 남의 줄이면 false */
  function tryPut(d, who, st, h) {
    var sid = who.skey, k, i, a, x, y, t, s, KEYS = ['prog', 'try', 'lis', 'rec', 'qna', 'voice', 'cheer', 'mark', 'hk'].concat(OM ? OM.stKeys : []);
    function at(arr, f) { var j; for (j = 0; j < arr.length; j += 1) { if (f(arr[j])) return j; } return -1; }
    function mine(id, arr) { var j = at(arr, function (z) { return z.id === id; }); return j >= 0 && arr[j].sid === sid && !arr[j].parent; }
    for (k in st) {
      if (!has(st, k)) continue;
      if (KEYS.indexOf(k) < 0 || !isArr(st[k]) || !st[k].every(isObj)) return false;
      if (st[k].some(function (z) { return has(z, 'sid') || has(z, 'kh'); })) return false;
    }
    a = st.prog || [];
    for (i = 0; i < a.length; i += 1) {
      x = clone(a[i]); x.sid = sid;
      if (!isObj(x.cards) || !isArr(x.kn)) return false;
      s = sFind(d, x.set_id);
      if (!s || !sOpen(s, who.cls, who.skey)) continue;
      y = at(d.sprog, function (z) { return z.sid === sid && z.set_id === x.set_id; });
      if (y >= 0) d.sprog[y] = x; else d.sprog.push(x);
    }
    for (k in TRY_ID) {
      if (!has(TRY_ID, k)) continue;
      a = st[k] || []; t = d[TRY_ID[k]];
      for (i = 0; i < a.length; i += 1) {
        x = clone(a[i]); x.sid = sid;
        if (typeof x.id !== 'string' || !x.id) return false;
        if (k === 'try' && (!isArr(x.qs) || !isArr(x.ans))) return false;
        if (k === 'voice') { x.kh = h; x.staff = false; x.by = ''; }
        if (k === 'qna') { x.sname = who.sname; x.teacher = null; }
        y = at(t, function (z) { return z.id === x.id; });
        if (y >= 0 && (t[y].sid !== sid || k === 'voice')) return false;
        s = (k === 'try' && x.set_id != null) || k === 'rec' ? sFind(d, x.set_id) : null;
        if (((k === 'try' && x.set_id != null) || k === 'rec') && (!s || !sOpen(s, who.cls, who.skey))) continue;
        if (k === 'qna' && !findLecture(d, x.lecture_id)) continue;
        if (y >= 0) t[y] = x; else t.push(x);
      }
      for (i = 0; i < a.length; i += 1) { if ((k === 'qna' || k === 'voice') && a[i].parent != null && !mine(a[i].parent, t)) return false; }
    }
    a = st.lis || [];
    for (i = 0; i < a.length; i += 1) {
      if (!liOf(d.li.lis || [], a[i].lis)) continue;
      x = clone(a[i]); delete x.lis;
      d.li.tr[a[i].lis + '|' + sid] = x;
    }
    if (OM) OM.tryPut(d, who, st);
    a = st.cheer || [];
    for (i = 0; i < a.length; i += 1) {
      x = clone(a[i]); x.sid = sid;
      if (!/^\d{4}-\d{2}-\d{2}$/.test(str(x.day))) return false;
      y = at(d.cheer, function (z) { return z.sid === sid && z.day === x.day; });
      if (y >= 0) d.cheer[y] = x; else d.cheer.push(x);
    }
    ['mark', 'hk'].forEach(function (c) {
      if (!has(st, c)) return;
      d[c] = d[c].filter(function (z) { return z.sid !== sid; }).concat(st[c].filter(function (z) { return c === 'hk' || !!findLecture(d, z.l); }).map(function (z) { z = clone(z); z.sid = sid; return z; }));
    });
    return true;
  }
  /* 부른 뒤의 저장소에서 처음과 달라진 이 학생 줄을 모음(그대로인 칸은 싣지 않음) */
  function tryGet(d, d0, sid, h, all) {   /* all = {mark, hk} 켜고 끈 칸은 처음과 같아도 통째로 */
    var o = {}, k, m, a;
    function dif(arr, arr0, key, drop) {
      var was = {};
      arr0.forEach(function (x) { if (x.sid === sid) was[x[key]] = JSON.stringify(x); });
      return arr.filter(function (x) { return x.sid === sid && was[x[key]] !== JSON.stringify(x); }).map(function (x) { return noSid(x, drop); });
    }
    function put(c, v) { if (v.length) o[c] = v; }
    put('prog', dif(d.sprog, d0.sprog, 'set_id'));
    put('try', dif(d.stry, d0.stry, 'id'));
    put('rec', dif(d.srec, d0.srec, 'id'));
    put('qna', dif(d.qna, d0.qna, 'id', 'sname'));
    put('voice', dif(d.voice.filter(function (x) { return x.kh === h; }), [], 'id', 'kh'));
    put('cheer', dif(d.cheer, d0.cheer, 'day'));
    a = [];
    for (k in d.li.tr) {
      if (!has(d.li.tr, k) || k.slice(k.indexOf('|') + 1) !== sid || JSON.stringify(d.li.tr[k]) === JSON.stringify(d0.li.tr[k])) continue;
      m = clone(d.li.tr[k]); m.lis = k.slice(0, k.indexOf('|')); a.push(m);
    }
    put('lis', a);
    if (OM) OM.tryGet(d, d0, sid, put);
    ['mark', 'hk'].forEach(function (c) {
      function my(q) { return q[c].filter(function (x) { return x.sid === sid; }).map(function (x) { return noSid(x); }); }
      if (all[c]) o[c] = my(d);
    });
    return o;
  }
  function seeTry(sid, fn, args, st) {
    var d, d0, x, raw, a = {}, k, r = null, er = null, at = new Date(nowMs()).toISOString(), key, h, dy = today(), back = [], out = {}, s, p, i;
    if (tryGone()) throw httpErr(404, 'PGRST202', 'Could not find the function public.lec_see_try');
    if (!ME) return { ok: false, err: 'forbidden' };
    if (!has(SEE_FN, fn) && !has(TRY_FN, fn)) return { ok: false, err: 'fn' };
    d = load();
    x = seeWho(d, sid);
    if (typeof x === 'string') return { ok: false, err: x };
    if (st === null || st === undefined) st = {};
    if (!isObj(st) || octets(pgText(st)) > TRY_MAX) return { ok: false, err: 'state' };
    for (k in args || {}) { if (has(args, k) && k !== 'p_key' && k !== 'p_box') a[k] = args[k]; }
    if (TRY_BUSY > 0) { TRY_BUSY -= 1; return { ok: false, err: 'busy' }; }
    raw = JSON.stringify(d);
    d = JSON.parse(raw);
    SEE_N += 1;
    key = a.p_key = 'see-' + SEE_N + '-' + Math.random().toString(16).slice(2);
    h = kh(key);
    tryTabs(d);
    d0 = clone(d);
    if (!tryPut(d, x, st, h)) return { ok: false, err: 'state' };
    d.key.push({ key: key, sid: sid, rid: x.rid, pin: '', sname: x.sname, cls: (x.cls || []).slice(), sch: schOf(d, sid), dev: '학생으로 보기', made_by: ME.name, created_at: at, last_at: at });
    if (has(TRY_YD, fn)) d.stry.forEach(function (t) {   /* 오늘 끝낸 시험 = 어제 것으로 치고 부름(횟수를 안 세게) · 아래에서 되돌림 */
      if (t.sid === sid && t.day === dy && t.done_at != null) { back.push(t.id); t.day = L().addDays(dy, -1); }
    });
    if (fn === 'lec_set_test' && !sOpenTry(d, sid, function (t) { return t.set_id === a.p_set; })) {   /* 통과한 세트 = 통과와 맞힌 것을 비워 처음부터 */
      s = sFind(d, a.p_set); p = s ? sProg(d, sid, s.id) : null;
      if (p && (p.pass_at != null || (s.kind === 'voc' && L().setTq(s.n, s.test_n) === null && p.tn > 0 && sKnN(p, sKeys(s)) >= L().setNeed(s.n, s.pass_pc)))) { p.pass_at = null; p.kn = []; p.tn = 0; p.f1 = null; p.last_sc = null; p.best = 0; }
    }
    if (fn === 'lec_rec_done') d.srec.forEach(function (t) { if (t.id === a.p_id && t.sid === sid) d.recobj[t.path] = { size: 1, mime: t.mime, at: at }; });
    if ((fn === 'lec_qdel' && !(st.qna || []).some(function (q) { return q.id === a.p_id; })) ||
        (fn === 'lec_voice_del' && !(st.voice || []).some(function (q) { return q.id === a.p_id; }))) r = { ok: false, err: 'preview' };
    try {
      if (!r) { save(d); r = rpc(fn, a); }
      d = r && r.err === 'preview' ? d : load();
      tryTabs(d);
      for (i = 0; i < d.stry.length; i += 1) { if (back.indexOf(d.stry[i].id) >= 0) d.stry[i].day = dy; }
      out = tryGet(d, d0, sid, h, { mark: has(st, 'mark') || fn === 'lec_mark_set', hk: has(st, 'hk') || fn === 'lec_hk_tap' });
    } catch (e) { er = e; }
    save(JSON.parse(raw));
    if (er) throw er;
    return { ok: true, r: r, st: clone(out) };
  }
  SIG.lec_see_try = { p_sid: 'text', p_fn: 'text', p_args: 'json?', p_st: 'json?' };
  STAFF.lec_see_try = function (d, a) {
    var raw = JSON.stringify(d), o, k;
    try { return seeTry(a.p_sid, a.p_fn, a.p_args || {}, a.p_st); } finally {   /* lec_see 와 같음 */
      o = JSON.parse(raw);
      for (k in d) { if (has(d, k)) delete d[k]; }
      for (k in o) { if (has(o, k)) d[k] = o[k]; }
    }
  };
  w.LecMock.seeBusy = function (n) { TRY_BUSY = +n || 0; return TRY_BUSY; };
  w.LecMock.seeTry = function (sid, fn, args, st) { return clone(seeTry(String(sid), String(fn), args || {}, st)); };
  /* class-see.js 의 연습 화면 다리(바로 답함) */
  w.LecMock.see = function (sid, fn, args) { return clone(seeRun(String(sid), String(fn), args || {})); };
  w.LecMock.seeUrls = function (sid, bucket, paths) {
    var d = load(), x, o = {}, i, u, ag;
    if (seeGone() || !ME) return null;
    x = seeWho(d, sid);
    ag = (d.consent || []).some(function (c) { return c.sid === sid && c.choice === 'agree'; });
    if (typeof x === 'string' || (bucket === 'lec-aud' && !ag)) return null;   /* 듣기 파일 = 동의한 학생만(lec_see_ok 와 같음) */
    for (i = 0; i < paths.length; i += 1) { u = liUrl(d, bucket, paths[i], sid, x.cls, false, !tryGone()); if (u) o[paths[i]] = u; }
    return o;
  };

  /* ======================================================= IV1 (12-28 · §8-320) 학생마다 자기 설치 링크
     class-setup.sql IV1 절과 같은 규칙: 표 d.inv(링크 · 코드는 해시만) · d.inv_in(링크로 들어온 폰) · 14일째 밤까지 · 살아 있는 링크를 합쳐 학생 폰 3대 · 학부모님 폰 3대
     ?inv=0 = IV1 을 아직 안 넣은 서버(404) · LecMock.inv.mode('off' | 'me' | 'all') = 끄개 · LecMock.inv.make(학생 열쇠, 시험) = 선생님이 만든 링크의 코드 */
  var NOINV = false, IVMODE = 'me';
  try { NOINV = /[?&]inv=0(?:&|$)/.test(w.location.search); } catch (e) { NOINV = false; }
  function ivDb(d) {
    if (!isArr(d.inv)) d.inv = [];
    if (!isArr(d.inv_in)) d.inv_in = [];
  }
  function ivBy(a, k, v) { var i; for (i = 0; i < a.length; i += 1) { if (a[i][k] === v) return a[i]; } return null; }
  function ivLive(x) { return !x.off_at && tms(x.exp_at) > nowMs(); }
  /* lec__inv_of */
  function ivOf(d, code) {
    var o = { i: null, r: null, err: 'code', n: 0, np: 0 };
    ivDb(d);
    if (!/^[0-9a-f]{32}$/.test(str(code))) return o;
    o.i = ivBy(d.inv, 'ch', kh('inv:' + code));
    if (!o.i) return o;
    o.err = '';
    if (o.i.off_at || IVMODE === 'off') o.err = 'off';
    else if (!ivLive(o.i)) o.err = 'old';
    else if (o.i.test) o.n = o.np = d.inv_in.filter(function (y) { return y.inv === o.i.id; }).length;
    else {
      o.r = ivBy(roster(d), 'skey', o.i.sid);
      if (!o.r) { o.err = 'gone'; return o; }
      var seen = {};
      d.inv_in.forEach(function (y) {
        var l = ivBy(d.inv, 'id', y.inv);
        if (!y.nw || !l || l.test || l.sid !== o.i.sid || !ivLive(l) || !ivBy(d.key, 'kh', y.kh) || seen[y.who + y.kh]) return;
        seen[y.who + y.kh] = 1;
        if (y.who === 'p') o.np += 1; else o.n += 1;
      });
    }
    return o;
  }
  function lec_inv_peek(d, a) {
    var o = ivOf(d, a.p_code), m;
    if (o.err) return { ok: false, err: o.err };
    m = o.i.test ? 20 : 3;
    if ((o.n >= m && o.np >= m) || (!o.i.test && o.n + o.np >= 2 * m)) return { ok: false, err: 'full' };
    return {
      ok: true, name: o.r ? o.r.sname : '', t: o.i.test, f: o.n >= m ? 's' : (o.np >= m ? 'p' : ''),
      v: o.i.test || d.lecture.some(function (l) { return isOpen(l, o.r.cls, schOf(d, o.r.skey)) && (l.class_ids || []).some(function (c) { return (o.r.cls || []).indexOf(c) >= 0; }); })
    };
  }
  function lec_inv_take(d, a) {
    var who = a.p_who == null ? 's' : a.p_who, dev = L().left(str(a.p_dev), 40), h, o, k, y, now = pgts(nowMs()), ans;
    if (!/^[0-9a-f]{64}$/.test(str(a.p_key)) || (who !== 's' && who !== 'p')) return { ok: false, err: 'input' };
    h = kh(a.p_key);
    o = ivOf(d, a.p_code);
    if (o.err) return { ok: false, err: o.err };
    ans = { ok: true, name: o.r ? o.r.sname : '', w: who, t: o.i.test };
    y = d.inv_in.filter(function (z) { return z.inv === o.i.id && z.kh === h; })[0] || null;
    if (o.i.test && y) { y.who = who; y.at = now; return ans; }
    k = ivBy(d.key, 'kh', h);
    if (k) {
      if (o.i.test || k.sid !== o.i.sid) return { ok: false, err: 'input' };
      if (y) { y.who = who; y.at = now; } else d.inv_in.push({ id: L().uuid(), inv: o.i.id, kh: h, who: who, nw: false, dev: dev, at: now });
      return ans;
    }
    if (a.p_has === true) return { ok: false, err: 'input' };
    if ((who === 'p' ? o.np : o.n) >= (o.i.test ? 20 : 3) || (!o.i.test && o.n + o.np >= 6)) return { ok: false, err: 'full' };
    if (!o.i.test) {
      d.key.push({ kh: h, sid: o.r.skey, rid: o.r.rid, pin: o.r.pins[0] || '', sname: o.r.sname, cls: (o.r.cls || []).slice(), sch: schOf(d, o.r.skey), dev: dev, made_by: '', created_at: now, last_at: now });
    }
    if (!y) d.inv_in.push({ id: L().uuid(), inv: o.i.id, kh: h, who: who, nw: true, dev: dev, at: now });
    return ans;
  }
  function ivCan() { return !!ME && (IVMODE === 'all' || (IVMODE === 'me' && !!ME.admin)); }
  function ivMine(d, sid) { var s = mySids(d); return !s || s.indexOf(sid) >= 0; }
  function ivSweep(d) {
    ivDb(d);
    d.inv = d.inv.filter(function (x) { return tms(x.made_at) >= nowMs() - 30 * DAY || d.inv_in.some(function (y) { return y.inv === x.id && !!ivBy(d.key, 'kh', y.kh); }); });
    d.inv_in = d.inv_in.filter(function (y) { return !!ivBy(d.inv, 'id', y.inv); });
  }
  function lec_inv_make(d, a) {
    var test = a.p_test === true, r = null, c;
    if (!ivCan() || (test && !ME.admin)) return { ok: false, err: 'forbidden' };
    ivSweep(d);
    if (!test) {
      if (!ivMine(d, a.p_sid)) return { ok: false, err: 'forbidden' };
      r = ivBy(roster(d), 'skey', a.p_sid);
      if (!r) return { ok: false, err: 'nomatch' };
    }
    c = L().hex64().slice(0, 32);
    d.inv.push({ id: L().uuid(), ch: kh('inv:' + c), sid: r ? r.skey : '', test: test, made_by: ME.name, made_at: pgts(nowMs()), exp_at: pgts(atMs(15, 0, 0)), off_at: null });
    return { ok: true, code: c, name: r ? r.sname : '', until: dayStr(14) };
  }
  function lec_inv_list(d) {
    var P, un = {}, ln = {}, ph = {}, nw = {}, k;
    function al(h) { return P.sub.some(function (s) { return s.kh === h; }); }
    function vals(o) { return Object.keys(o).sort(cmpC).map(function (x) { return o[x]; }); }
    if (!ME) return { ok: false, err: 'forbidden' };
    if (!ivCan()) return { ok: true, can: false };
    ivSweep(d);
    P = pEnsure(d);
    d.key.forEach(function (x) {
      if (x.made_by !== '' || !ivMine(d, x.sid) || ivBy(d.inv_in, 'kh', x.kh)) return;
      if (!un[x.sid]) un[x.sid] = { sid: x.sid, n: 0, a: 0 };
      un[x.sid].n += 1;
      if (al(x.kh)) un[x.sid].a += 1;
    });
    d.inv.forEach(function (x) {
      if (x.test || !ivLive(x) || !ivMine(d, x.sid)) return;
      if (!ln[x.sid] || tms(ln[x.sid].at) < tms(x.made_at)) ln[x.sid] = { sid: x.sid, at: x.made_at, until: L().isoDay(tms(x.exp_at) - DAY) };
    });
    d.inv_in.forEach(function (y) {
      var i = ivBy(d.inv, 'id', y.inv);
      k = ivBy(d.key, 'kh', y.kh);
      if (i.test ? (!ME.admin || i.off_at) : (!k || !ivMine(d, k.sid))) return;
      if (y.nw) nw[y.kh] = true;
      if (ph[y.kh] && tms(ph[y.kh].at) >= tms(y.at)) { ph[y.kh].nw = nw[y.kh] === true; return; }
      ph[y.kh] = { id: y.id, sid: k ? k.sid : '', name: k ? k.sname : '', w: y.who, dev: y.dev, at: y.at, t: i.test, al: al(y.kh), nw: nw[y.kh] === true };
    });
    return {
      ok: true, can: true, test: !!ME.admin, un: vals(un), ln: vals(ln),
      ph: vals(ph).sort(function (x, y) { return tms(y.at) - tms(x.at) || cmpC(x.id, y.id); })
    };
  }
  function lec_inv_off(d, a) {
    var sid = str(a.p_sid), y = null, k = null, n = 0, p = 0;
    if (!ME) return { ok: false, err: 'forbidden' };
    ivDb(d);
    if (sid === '') {
      if (!ME.admin) return { ok: false, err: 'forbidden' };
      n = d.inv.filter(function (x) { return x.test; }).length;
      d.inv = d.inv.filter(function (x) { return !x.test; });
      ivSweep(d);
      return { ok: true, links: n, phones: 0 };
    }
    if (!ivMine(d, sid)) return { ok: false, err: 'forbidden' };
    if (a.p_in != null) {
      y = ivBy(d.inv_in, 'id', a.p_in);
      k = y && ivBy(d.key, 'kh', y.kh);
      if (!k || k.sid !== sid) return { ok: false, err: 'nomatch' };
      d.key = d.key.filter(function (x) { return x !== k; });
      P1gone(d, k.kh);
      p = 1;
    }
    d.inv.forEach(function (x) {
      var on = k && d.inv_in.some(function (z) { return z.inv === x.id && z.kh === k.kh; });
      if (x.off_at || x.test || !(x.sid === sid || on)) return;
      x.off_at = pgts(nowMs());
      n += 1;
    });
    return { ok: true, links: n, phones: p };
  }
  /* 열쇠 줄이 지워지면 알림 신청도 함께(lec_push_sub.kh 가 물려 있음) */
  function P1gone(d, h) { var P = pEnsure(d); P.sub = P.sub.filter(function (s) { return s.kh !== h; }); }
  SIG.lec_inv_peek = { p_code: 'text' };
  SIG.lec_inv_take = { p_code: 'text', p_key: 'text', p_dev: 'text?', p_who: 'text?', p_has: 'bool?' };
  SIG.lec_inv_make = { p_sid: 'text', p_test: 'bool?' };
  SIG.lec_inv_list = {};
  SIG.lec_inv_off = { p_sid: 'text', p_in: 'uuid?' };
  IMPL.lec_inv_peek = lec_inv_peek;
  IMPL.lec_inv_take = lec_inv_take;
  STAFF.lec_inv_make = lec_inv_make;
  STAFF.lec_inv_list = lec_inv_list;
  STAFF.lec_inv_off = lec_inv_off;
  /* 방아쇠 lec__inv_gone: 학생 기록을 지우면(동의 줄) 그 학생 링크도 */
  STAFF.lec_forget = function (d, a) {
    var r = lec_forget(d, a);
    if (r && r.ok) { ivDb(d); d.inv = d.inv.filter(function (x) { return x.sid !== a.p_skey; }); ivSweep(d); }
    return r;
  };
  w.LecMock.inv = {
    mode: function (m) { if (m !== undefined) IVMODE = m; return IVMODE; },
    make: function (sid, test) { var d = load(), r = lec_inv_make(d, { p_sid: sid, p_test: test === true }); save(d); return r.ok ? r.code : r; },
    list: function () { var d = load(), r = lec_inv_list(d); save(d); return clone(r); },
    age: function (days) { var d = load(); ivDb(d); d.inv.forEach(function (x) { x.exp_at = pgts(tms(x.exp_at) - days * DAY); }); save(d); }
  };

  /* ================================================================ OM1 (12-30) OMR 채점 연습 서버 — 주소에 ?omr=1 이 있을 때만
     함수 · 자료 · 지문 카드 = class-mock-omr.js(여기서 바로 읽어 옴 · 화면은 이 파일 하나만 읽으면 됨) · 없으면 함수가 없는 서버(404) · lec_more 에 omr · chk 칸 없음 · 넣었던 자료는 걷어 냄 */
  var OM = omLoad();
  function omLoad() {
    var q = '', x, s;
    try { q = w.location.search; } catch (e) { q = ''; }
    if (!/[?&]omr=1(?:&|$)/.test(q)) return null;
    if (!w.LecMockOmr) {
      try {
        x = new w.XMLHttpRequest();
        x.open('GET', 'class-mock-omr.js' + (w.__hcV ? '?v=' + w.__hcV : ''), false);
        x.send();
        if (x.status !== 200) return null;
        s = w.document.createElement('script');
        s.text = x.responseText;
        w.document.head.appendChild(s);
      } catch (e2) { if (w.console) w.console.error(e2); }
    }
    return w.LecMockOmr ? w.LecMockOmr({
      isArr: isArr, isObj: isObj, has: has, clone: clone, str: str, utf8: utf8, trimWs: trimWs, uuid: function () { return L().uuid(); }, L: L,
      nowMs: nowMs, today: today, dayStr: dayStr, pgts: pgts, tms: tms, load: load, save: save, me: function () { return ME; }, sAdmin: sAdmin, sStart: sStart,
      roster: roster, classRows: classRows, mySids: mySids, liOf: liOf, liVis: liVis, liOrd: liOrd, liIn: liIn, liCls: liCls, liDay: liDay, liMy: liMy, liKeep: liKeep, liSee: liSee
    }) : null;
  }
  function omEnsure(d) {
    if (OM === undefined) return false;
    if (OM) return OM.ensure(d);
    if (!d.om) return false;
    delete d.om;
    return true;
  }
  if (OM) (function () {
    var k, more0 = IMPL.lec_more;
    for (k in OM.sig) if (has(OM.sig, k)) SIG[k] = OM.sig[k];
    for (k in OM.stu) if (has(OM.stu, k)) IMPL[k] = OM.stu[k];
    for (k in OM.staff) if (has(OM.staff, k)) STAFF[k] = OM.staff[k];
    IMPL.lec_more = function (d, a) {
      var r = more0(d, a), st;
      if (!r.ok) return r;
      st = sStart(d, a.p_key);
      return OM.more(d, st.k.sid, st.k.cls, r);
    };
    SEE_FN.lec_omr_open = SEE_FN.lec_omr_chk_open = 1;
    if (OM.stu.lec_omr_self) SEE_FN.lec_omr_self = 1;   /* SF1 */
    TRY_FN.lec_omr_save = TRY_FN.lec_omr_chk_save = 1;
    w.LecMock.omr = OM.api;
  }());
})(window);
