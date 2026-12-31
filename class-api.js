/* 히즈 강의실 · 학생 화면과 선생님 화면이 함께 쓰는 도구 (window.Lec)
   ES5 문법만 씁니다(var · function). 서버 규칙의 기준은 class-setup.sql 입니다.
   - ?demo=1 : class-mock.js 의 가짜 서버(window.LecMock)로 움직임
   - &t=1    : 시험용(길이 0 강의 등)   &fake=1 : 가짜 재생기(화면 쪽에서 사용)
   - window.__lecNow : 함수이면 그 값을 «지금»(ms)으로 씀(시험에서 시간을 빨리 감을 때
   - window.__lecOffline : 참이면 서버 부르기가 Error('network') 로 실패함(시험용) */
(function (w) {
  'use strict';

  var SUPA_URL = 'https://vcfhttzbzgtszpuahibe.supabase.co';
  var SUPA_KEY = 'sb_publishable_d-X3ubJw6n4P1zumfRZgrQ_rWDfhmWj';
  var DAY = 86400000;
  var SEOUL = 9 * 3600000; /* 한국은 일광 절약 시간이 없어 늘 +9시간 */
  var WK = ['일', '월', '화', '수', '목', '금', '토'];

  var Q = '';
  try { Q = String((w.location && w.location.search) || ''); } catch (e0) { Q = ''; }
  function qflag(name) { return new RegExp('[?&]' + name + '=1(?:&|$)').test(Q); }

  function isArr(v) { return Object.prototype.toString.call(v) === '[object Array]'; }
  function has(o, k) { return Object.prototype.hasOwnProperty.call(o, k); }
  function str(v) { return v == null ? '' : String(v); }
  function pad2(n) { n = Math.floor(Math.abs(n)); return (n < 10 ? '0' : '') + n; }
  function rep(s, n) { var o = ''; while (n > 0) { o += s; n -= 1; } return o; }
  function err(m) { return new Error(m); }

  /* ---------------------------------------------------------------- 시각 */

  function now() {
    var f = w.__lecNow;
    if (typeof f === 'function') {
      var v = +f();
      if (isFinite(v)) return v;
    }
    return new Date().getTime();
  }

  /* 시각 → ms. 서버의 "2026-11-15T07:12:33.123456+00:00" 꼴(소수 6자리)도 읽음 */
  function ts(v) {
    if (v == null || v === '') return NaN;
    if (typeof v === 'number') return v;
    if (v instanceof Date) return v.getTime();
    var s = String(v).replace(/^\s+|\s+$/g, '');
    var m = s.match(/^(\d{4})-(\d{2})-(\d{2})$/);
    if (m) return Date.UTC(+m[1], +m[2] - 1, +m[3]) - SEOUL; /* 날짜만 = 서울 0시 */
    s = s.replace(/^(\d{4}-\d{2}-\d{2}) (\d)/, '$1T$2');
    s = s.replace(/\.(\d+)/, function (m0, f) { return '.' + (f + '00').slice(0, 3); }); /* 소수 자리를 3자리로 */
    s = s.replace(/([+-]\d{2})$/, '$1:00');
    s = s.replace(/([+-]\d{2})(\d{2})$/, '$1:$2');
    var t = Date.parse(s);
    return isFinite(t) ? t : NaN;
  }

  function seoulParts(ms) {
    var d = new Date(ms + SEOUL);
    return { y: d.getUTCFullYear(), m: d.getUTCMonth() + 1, d: d.getUTCDate(), hh: d.getUTCHours(), mi: d.getUTCMinutes(), wd: d.getUTCDay() };
  }

  /* 서울 날짜 'YYYY-MM-DD' */
  function isoDay(v) {
    var ms;
    if (v === undefined || v === null) ms = now();
    else if (typeof v === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(v)) return v;
    else ms = ts(v);
    if (!isFinite(ms)) return '';
    var p = seoulParts(ms);
    return p.y + '-' + pad2(p.m) + '-' + pad2(p.d);
  }

  function dayParts(v) {
    var s = typeof v === 'string' ? v.replace(/^\s+|\s+$/g, '') : '';
    var m = s.match(/^(\d{4})[-.\/](\d{1,2})[-.\/](\d{1,2})$/);
    if (!m) { s = isoDay(v); m = s.match(/^(\d{4})-(\d{2})-(\d{2})$/); }
    if (!m) return null;
    var y = +m[1], mo = +m[2], d = +m[3];
    var wd = new Date(Date.UTC(y, mo - 1, d)).getUTCDay();
    if (!isFinite(wd)) return null;
    return { y: y, m: mo, d: d, wd: wd };
  }

  /* '2026-11-12' → '11.12(목)' */
  function fmtDay(v) {
    var p = dayParts(v);
    if (!p) return '';
    return p.m + '.' + p.d + '(' + WK[p.wd] + ')';
  }

  /* 초 → 'm:ss' 또는 'h:mm:ss' */
  function fmtDur(sec) {
    sec = Math.floor(+sec || 0);
    if (sec < 0) sec = 0;
    var h = Math.floor(sec / 3600), m = Math.floor((sec % 3600) / 60), s = sec % 60;
    return h > 0 ? h + ':' + pad2(m) + ':' + pad2(s) : m + ':' + pad2(s);
  }

  /* 초 → 'n분' · 60분부터 'n시간 m분'(딱 맞으면 'n시간') */
  function fmtMin(sec) {
    var m = Math.round((+sec || 0) / 60);
    if (m < 0) m = 0;
    if (m < 60) return m + '분';
    var h = Math.floor(m / 60), r = m % 60;
    return r ? h + '시간 ' + r + '분' : h + '시간';
  }

  /* 시각 → '방금' · 'n분 전' · '오늘 14:05' · '어제 14:05' · '11.12(목) 14:05' */
  function fmtWhen(v) {
    var t = ts(v);
    if (!isFinite(t)) return '';
    var n = now(), d = n - t;
    if (d < 60000) return '방금';
    if (d < 3600000) return Math.floor(d / 60000) + '분 전';
    var p = seoulParts(t), hm = pad2(p.hh) + ':' + pad2(p.mi);
    var day = isoDay(t);
    if (day === isoDay(n)) return '오늘 ' + hm;
    if (day === isoDay(n - DAY)) return '어제 ' + hm;
    return fmtDay(day) + ' ' + hm;
  }

  /* ---------------------------------------------------- 서버 도움 함수와 같은 규칙 */

  /* 글자를 코드 포인트로 나눔(서버의 char_length · left 와 같은 셈) */
  function cps(s) {
    s = str(s);
    var out = [], i = 0, c, d;
    while (i < s.length) {
      c = s.charCodeAt(i);
      if (c >= 0xD800 && c <= 0xDBFF && i + 1 < s.length) {
        d = s.charCodeAt(i + 1);
        if (d >= 0xDC00 && d <= 0xDFFF) { out.push(s.substr(i, 2)); i += 2; continue; }
      }
      out.push(s.charAt(i));
      i += 1;
    }
    return out;
  }
  function clen(s) { return cps(s).length; }
  function left(s, n) { return cps(s).slice(0, Math.max(0, n)).join(''); }

  /* lec__nows: NFC 로 모은 뒤 띄어쓰기·안 보이는 칸을 모두 뺌 */
  /* 소스에 보이지 않는 글자를 두지 않으려고 문자 번호로 만든다 (SQL lec__nows 와 같은 목록) */
  var WS = (function () {
    var c = [9, 10, 11, 12, 13, 32, 160, 5760], k;
    for (k = 8192; k <= 8203; k += 1) c.push(k);
    c.push(8232, 8233, 8239, 8287, 12288, 65279);
    return new RegExp('[' + String.fromCharCode.apply(null, c) + ']+', 'g');
  }());
  function nfc(s) {
    try { return typeof s.normalize === 'function' ? s.normalize('NFC') : s; } catch (e) { return s; }
  }
  function nows(s) { return nfc(str(s)).replace(WS, ''); }

  /* lec__norm: nows + 영어 대문자 A–Z 만 소문자로 */
  function norm(s) { return nows(s).replace(/[A-Z]+/g, function (m) { return m.toLowerCase(); }); }

  function skey(rid, name) { return str(rid) + '|' + norm(name); }

  /* lec__mask: 김하늘 → 김○○ · 한 글자 이하 → 학생 */
  function mask(name) {
    var a = cps(nows(name));
    if (a.length < 2) return '학생';
    return a[0] + rep('○', a.length - 1);
  }

  /* lec__truthy: 히즈북스 앱의 «참»과 같게 */
  function truthy(v) {
    if (v === true) return true;
    if (typeof v === 'number') return v !== 0 && v === v;
    if (typeof v === 'string') return v !== '';
    if (v && typeof v === 'object') return true;
    return false;
  }

  /* jsonb ->> 처럼 글자로 */
  function jtext(v) {
    if (v === undefined || v === null) return null;
    if (typeof v === 'string') return v;
    if (typeof v === 'number' || typeof v === 'boolean') return String(v);
    try { return JSON.stringify(v); } catch (e) { return null; }
  }
  function btrim(s) { return str(s).replace(/^ +| +$/g, ''); } /* 서버 btrim 은 보통 칸만 */
  function last4(v) {
    var d = str(v).replace(/[^0-9]/g, '');
    return d.length > 4 ? d.slice(d.length - 4) : d;
  }
  function pathText(o, k) {
    if (!o || typeof o !== 'object' || isArr(o)) return null;
    return jtext(o[k]);
  }

  /* 학생의 등원 번호 4자리들(보호자 · 학생 휴대폰 뒤 4자리) */
  function pinsOf(st) {
    var it = st && typeof st === 'object' && !isArr(st) ? st.intake : null;
    var a = [last4(pathText(it, 'parentContact')), last4(pathText(it, 'studentContact'))];
    var out = [], i;
    for (i = 0; i < a.length; i += 1) {
      if (a[i].length === 4 && out.indexOf(a[i]) < 0) out.push(a[i]);
    }
    out.sort();
    return out;
  }

  /* lec__roster: 퇴원 · 반배정 대기 빼고, 같은 열쇠(skey)는 한 사람으로 */
  function rosterFrom(classes) {
    var map = {}, list = [], i, j;
    if (!isArr(classes)) return list;
    for (i = 0; i < classes.length; i += 1) {
      var c = classes[i];
      var isObj = c && typeof c === 'object' && !isArr(c);
      var studs = isObj && isArr(c.students) ? c.students : [];
      var cid = isObj ? jtext(c.id) : null;
      for (j = 0; j < studs.length; j += 1) {
        var s = studs[j];
        if (!s || typeof s !== 'object' || isArr(s)) continue;
        var rid = jtext(s.id);
        if (rid === null || rid === '') continue;
        var name = jtext(s.name);
        var nn = norm(name);
        if (nn === '') continue;
        if (truthy(s.withdrawn) || truthy(s.pending)) continue;
        var sk = rid + '|' + nn, mk = '#' + sk, sn = btrim(name);
        var e = map[mk];
        if (!e) {
          e = { skey: sk, rid: rid, sname: sn, nname: nn, pins: [], cls: [] };
          map[mk] = e;
          list.push(e);
        } else if (sn > e.sname) {
          e.sname = sn;
        }
        var ps = [last4(pathText(s.intake, 'parentContact')), last4(pathText(s.intake, 'studentContact'))];
        var x;
        for (x = 0; x < ps.length; x += 1) {
          if (ps[x].length === 4 && e.pins.indexOf(ps[x]) < 0) e.pins.push(ps[x]);
        }
        if (cid !== null && cid !== '' && e.cls.indexOf(cid) < 0) e.cls.push(cid);
      }
    }
    for (i = 0; i < list.length; i += 1) { list[i].pins.sort(); list[i].cls.sort(); }
    list.sort(function (a, b) { return a.skey < b.skey ? -1 : (a.skey > b.skey ? 1 : 0); });
    return list;
  }

  /* ---------------------------------------------------------- 본 구간(10초 칸) */

  function bmLen(dur) { dur = +dur || 0; return Math.max(1, Math.ceil(dur / 10)); }

  /* bmOr(a, b) = 두 표시 합치기. bmOr(a, b, cap) = lec__or(새로 켜는 칸은 앞에서부터 cap 개까지) */
  function bmOr(a, b, cap) {
    a = str(a); b = str(b);
    var lim = Infinity;
    if (arguments.length > 2 && cap !== undefined) {
      lim = cap === null ? 0 : +cap;
      if (!isFinite(lim) && lim !== Infinity) lim = 0;
      if (lim < 0) lim = 0;
    }
    var n = Math.max(a.length, b.length), out = [], run = 0, i, was, add;
    for (i = 0; i < n; i += 1) {
      was = a.charAt(i) === '1';
      add = !was && b.charAt(i) === '1';
      if (add) run += 1;
      out.push(was || (add && run <= lim) ? '1' : '0');
    }
    return out.join('');
  }

  /* 앞 n칸 안의 켜진 칸 수(n 을 안 주면 전체) */
  function bmCount(s, n) {
    s = str(s);
    if (n !== undefined && n !== null) s = s.slice(0, Math.max(0, +n || 0));
    var c = 0, i;
    for (i = 0; i < s.length; i += 1) { if (s.charAt(i) === '1') c += 1; }
    return c;
  }

  /* lec__pct 와 같은 값: 길이 0 이하 → 0, 아니면 round(100 × 켜진 칸 / 전체 칸) */
  function bmPct(seen, dur) {
    dur = +dur || 0;
    if (!(dur > 0)) return 0;
    var n = Math.ceil(dur / 10);
    return Math.min(100, Math.round(100 * bmCount(seen, n) / n));
  }

  /* i번째 칸의 길이(마지막 칸은 짧을 수 있음) */
  function bucketLen(i, dur) {
    dur = +dur || 0;
    if (!(dur > 0)) return 10;
    var n = bmLen(dur);
    if (i < n - 1) return 10;
    return Math.max(0, dur - 10 * (n - 1));
  }

  /* 칸마다 인정된 초 [s0, s1, …] → '0101…'(칸 길이의 절반, 최대 5초 이상이면 켬) */
  function bmFromSecs(secs, dur) {
    var n = bmLen(dur), out = [], i, need, v;
    secs = secs || [];
    for (i = 0; i < n; i += 1) {
      need = Math.min(5, bucketLen(i, dur) / 2);
      v = +secs[i] || 0;
      out.push(v > 0 && v >= need ? '1' : '0');
    }
    return out.join('');
  }

  /* 인정된 구간 [a, b](강의 초)를 칸마다 초로 더함 · secs 를 고쳐서 돌려줌 */
  function addSpan(secs, a, b) {
    secs = secs || [];
    a = +a; b = +b;
    if (!isFinite(a) || !isFinite(b) || b <= a) return secs;
    if (a < 0) a = 0;
    var i = Math.floor(a / 10), lo, hi;
    while (i * 10 < b) {
      lo = Math.max(a, i * 10); hi = Math.min(b, i * 10 + 10);
      if (hi > lo) secs[i] = (+secs[i] || 0) + (hi - lo);
      i += 1;
    }
    for (i = 0; i < secs.length; i += 1) { if (secs[i] === undefined) secs[i] = 0; }
    return secs;
  }

  /* [from, to) 구간의 칸 가운데 켜진 칸 → {on, n, pct} (목차별 표시용) */
  function bmRange(seen, from, to) {
    seen = str(seen);
    from = Math.max(0, +from || 0); to = +to || 0;
    if (!(to > from)) return { on: 0, n: 0, pct: 0 };
    var i0 = Math.floor(from / 10), i1 = Math.ceil(to / 10) - 1, on = 0, i;
    for (i = i0; i <= i1; i += 1) { if (seen.charAt(i) === '1') on += 1; }
    var n = i1 - i0 + 1;
    return { on: on, n: n, pct: n ? Math.round(100 * on / n) : 0 };
  }

  /* ---------------------------------------------------------------- 목차 */

  function chapterAt(ch, t) {
    if (!isArr(ch)) return -1;
    t = +t || 0;
    var best = -1, bt = -Infinity, i, ct;
    for (i = 0; i < ch.length; i += 1) {
      ct = ch[i] ? +ch[i].t : NaN;
      if (!isFinite(ct)) continue;
      if (ct <= t && ct >= bt) { best = i; bt = ct; }
    }
    return best;
  }

  function chapterRanges(ch, dur) {
    var a = [], i;
    dur = +dur || 0;
    if (!isArr(ch)) return a;
    for (i = 0; i < ch.length; i += 1) {
      var t = ch[i] ? +ch[i].t : NaN;
      if (!isFinite(t)) continue;
      a.push({ i: i, from: Math.max(0, t), to: 0, title: str(ch[i].title) });
    }
    a.sort(function (x, y) { return x.from - y.from || x.i - y.i; });
    for (i = 0; i < a.length; i += 1) {
      var nx = i + 1 < a.length ? a[i + 1].from : (dur > 0 ? dur : a[i].from);
      if (dur > 0) nx = Math.min(nx, dur);
      a[i].to = Math.max(a[i].from, nx);
    }
    return a;
  }

  /* 지문 이름 앞의 번호 두 자리: '04번 …' · '4번' → '04' · '04~05번' → '04' · 없으면 '' */
  function chapterNo(title) {
    var m = str(title).match(/^\s*(\d{1,3})(?:\s*[~\-]\s*\d{1,3})?\s*번/);
    if (!m) return '';
    var n = parseInt(m[1], 10);
    return n < 10 ? '0' + n : String(n);
  }

  /* 11-22 (가) 보이는 글의 번호 덩어리: 묶인 지문 '10~11번 …' → '10~11' · '4~5번' → '04~05'(두 자리 맞춤 = 띠 아래 숫자와 같은 꼴 · 띄어쓰기는 뺌) · 하나면 chapterNo 와 같음('4번' → '04') · 없으면 ''
     «지금 10~11번» · 장면 칩에만 · 정렬 · 띠 번호는 chapterNo 그대로 */
  function chapterTag(title) {
    var m = str(title).match(/^\s*(\d{1,3})(?:\s*([~\-])\s*(\d{1,3}))?\s*번/), a, b;
    if (!m) return '';
    if (!m[3]) return chapterNo(title);
    a = parseInt(m[1], 10);
    b = parseInt(m[3], 10);
    return (a < 10 ? '0' + a : String(a)) + m[2] + (b < 10 ? '0' + b : String(b));
  }

  /* 장면 칩: 그 시각이 든 지문 번호 + 시각('04번 · 17:39' · 묶인 지문 '10~11번 · 45:26') · 번호를 모르면 '17:39' */
  function sceneLabel(t, chapters) {
    var i = chapterAt(chapters, t), no = i >= 0 ? chapterTag(chapters[i].title) : '';
    return no ? no + '번 · ' + fmtDur(t) : fmtDur(t);
  }

  /* 지문마다 본 비율(0~1) · chapters 와 같은 차례(시각이 없는 줄은 0) · 길이 0 이하면 모두 0
     칸 세기는 bmRange(목차 표시와 같음) · 길이가 0인 지문은 그 시각이 든 칸 하나로 */
  function chapterSeen(bits, chapters, dur) {
    var out = [], r = chapterRanges(chapters, dur), i, x, k, last;
    dur = +dur || 0;
    if (!isArr(chapters)) return out;
    for (i = 0; i < chapters.length; i += 1) out.push(0);
    if (!(dur > 0)) return out;
    last = bmLen(dur) - 1;
    for (i = 0; i < r.length; i += 1) {
      if (r[i].to > r[i].from) {
        x = bmRange(bits, r[i].from, r[i].to);
        out[r[i].i] = x.n ? x.on / x.n : 0;
      } else {
        k = Math.min(Math.floor(r[i].from / 10), last);
        out[r[i].i] = str(bits).charAt(k) === '1' ? 1 : 0;
      }
    }
    return out;
  }

  /* 학부모 안내의 «NN번부터»: 시각 차례로 본 비율 0.9 미만인 첫 «번호 있는» 지문 · 없으면 '' */
  function nextNo(bits, chapters, dur) {
    var seen = chapterSeen(bits, chapters, dur), r = chapterRanges(chapters, dur), i, no;
    for (i = 0; i < r.length; i += 1) {
      no = chapterNo(r[i].title);
      if (no && seen[r[i].i] < 0.9) return no;
    }
    return '';
  }

  /* ------------------------------------------------------------- 그 밖의 도움 */

  /* 유튜브 주소 → 11자 영상 id(못 찾으면 '') */
  function ytId(v) {
    var s = str(v).replace(/^\s+|\s+$/g, '');
    if (!s) return '';
    if (/^[A-Za-z0-9_-]{11}$/.test(s)) return s;
    if (!/(?:^|[\/.])(?:youtube\.com|youtube-nocookie\.com|youtu\.be)(?:[\/:?#]|$)/i.test(s)) return '';
    var m = s.match(/youtu\.be\/([A-Za-z0-9_-]{11})(?![A-Za-z0-9_-])/i) ||
            s.match(/\/(?:embed|shorts|live|v|video)\/([A-Za-z0-9_-]{11})(?![A-Za-z0-9_-])/) ||
            s.match(/[?&#]v=([A-Za-z0-9_-]{11})(?![A-Za-z0-9_-])/);
    return m ? m[1] : '';
  }

  /* 11-18 썸네일(원장님 «썸네일로 넣어»): 영상 그림 주소(열쇠 · 요금 없음 · 두 앱이 같이 씀)
     size = mqdefault(320×180) · sddefault(640×480 · 위아래 검은 띠라 16:9 로 잘라 씀) · maxresdefault(1280×720 · 없을 수 있음) · 영상 id 를 못 찾으면 '' */
  function ytThumb(v, size) {
    var id = ytId(v);
    return id ? 'https://i.ytimg.com/vi/' + id + '/' + (/^(?:mq|hq|sd|maxres)default$/.test(size || '') ? size : 'mqdefault') + '.jpg' : '';
  }
  /* 그림이 안 뜨면(받기 실패 · 없는 영상 = 120×90 회색 그림) data-thq 의 다음 크기로 · 다 안 되면 그림을 떼어 밑의 크림 칸이 보이게(두 앱 한 곳) */
  function thumbFix(e) {
    var im = e.target, q, nx, p;
    if (!im || im.tagName !== 'IMG' || !im.hasAttribute('data-thq')) return;
    if (e.type === 'load' && im.naturalWidth > 120) return;
    q = im.getAttribute('data-thq').split(' ').filter(function (x) { return !!x; });
    if (q.length) {
      nx = q.shift();
      im.setAttribute('data-thq', q.join(' '));
      im.src = im.src.replace(/[^\/]+\.jpg$/, nx + '.jpg');
      return;
    }
    p = im.parentNode;
    if (p) { p.classList.remove('has-i'); p.removeChild(im); }
  }
  if (typeof document !== 'undefined' && document.addEventListener) {
    document.addEventListener('load', thumbFix, true);
    document.addEventListener('error', thumbFix, true);
  }

  function hms(s) {
    var p = s.split(':'), t = 0, i, v;
    for (i = 0; i < p.length; i += 1) {
      v = parseInt(p[i], 10);
      if (!isFinite(v) || (i > 0 && v > 59)) return NaN;
      t = t * 60 + v;
    }
    return t;
  }

  /* «수업 영상 만들기» 가 쓴 txt → {title, book, lessonOn, chapters} */
  function parseRunner(txt) {
    var out = { title: '', book: '', lessonOn: '', chapters: [] };
    var s = str(txt);
    if (s.charCodeAt(0) === 65279) s = s.slice(1);
    s = s.replace(/\r\n?/g, '\n');
    var hasDesc = /\[\s*설\s*명\s*\]/.test(s);
    var lines = s.split('\n'), blk = '', tline = '', i, ln, h, m, t, list = [];
    for (i = 0; i < lines.length; i += 1) {
      ln = lines[i].replace(/^\s+|\s+$/g, '');
      if (ln.charCodeAt(0) === 65279) ln = ln.slice(1).replace(/^\s+/, '');
      h = ln.match(/^\[([^\]]*)\]\s*(.*)$/);
      if (h) { blk = nows(h[1]); ln = h[2]; }
      if (!ln) continue;
      if (blk === '제목') { if (!tline) tline = ln; continue; }
      if (blk === '설명' || (!hasDesc && blk === '')) {
        m = ln.match(/^(\d{1,3}(?::\d{1,2}){1,2})(?=\s|$)\s*(?:[-–—·|]\s+)?(.*)$/);
        if (m) {
          t = hms(m[1]);
          if (isFinite(t)) list.push({ t: t, title: m[2].replace(/^\s+|\s+$/g, ''), k: list.length });
        }
      }
    }
    list.sort(function (a, b) { return a.t - b.t || a.k - b.k; });
    for (i = 0; i < list.length; i += 1) out.chapters.push({ t: list[i].t, title: list[i].title });

    if (tline) {
      var parts = tline.split(/\s+[·•|]\s+/), last = parts[parts.length - 1], dm;
      dm = parts.length > 1 ? last.match(/^(?:(\d{4})[.\-\/])?(\d{1,2})[.\-\/](\d{1,2})\.?$/) : null;
      if (dm && +dm[2] >= 1 && +dm[2] <= 12 && +dm[3] >= 1 && +dm[3] <= 31) {
        var today = isoDay(now()), y = dm[1] ? +dm[1] : +today.slice(0, 4);
        var day = y + '-' + pad2(+dm[2]) + '-' + pad2(+dm[3]);
        if (!dm[1] && ts(day) > ts(today) + 31 * DAY) day = (y - 1) + day.slice(4); /* 1월에 12월 수업 txt 를 읽을 때 */
        out.lessonOn = day;
        parts.pop();
      }
      out.title = parts.length ? parts[0] : '';
      out.book = parts.slice(1).join(' · ');
    }
    return out;
  }

  /* 실행기 txt 끝의 [온라인 클래스] 묶음(없어도 됨 · 머리줄 [히즈클래스] · [히즈 클래스] · [히즈 온라인] 도 받음 · 띄어쓰기 상관없음) → {has, days, start, items}
       수업일 | 2026-11-10 · 2026-11-11        (교실에서 이 수업을 한 날 · 여러 날 · 2026.11.10 도 받음)
       녹화 시작 | 19:02
       01 | 시작 0:25 | 멈춤 10:25 | 판서 2 | 워크북 01   (칸은 빠져도 됨 · 번호 자리에 ANALYSIS 같은 글도)
     items = [{no, at, stop, board, wb}] · at · stop = 초(m:ss · h:mm:ss) · board = 판서 PDF 쪽(1부터 · 그대로) ·
     wb = 워크북 글자 그대로(«5-6» · «3,5» · «ANALYSIS») · 못 읽은 칸은 null('')
     시험지 수업(만들기 1.9.19 · 원장님 12-23)은 워크북 칸 대신 «종이 시험지» · «종이 초록 밑줄 13문장» → wb = '시험지' · '시험지 초록 밑줄 13문장'
     (lec_paper 가 돌려주는 칸이 wb 뿐이라 여기 담음 · examStop 이 다시 읽음)
     GM1(12-23) … | 낱말 evident=분명히 나타나는;포괄적인;현대의;중추적인 / predation=…   → q = [[영어, 바른 뜻, 틀린 뜻 셋], …] · 없거나 못 읽으면 q 자체가 없음 */
  function parseOnline(txt) {
    var out = { has: false, days: [], start: '', items: [] };
    var s = str(txt);
    if (s.charCodeAt(0) === 65279) s = s.slice(1);
    s = s.replace(/\r\n?/g, '\n');
    var lines = s.split('\n'), blk = '', i, j, ln, h, parts, k, rest, m, it, kv, key, val, dre, y, mo, d, iso;
    for (i = 0; i < lines.length; i += 1) {
      ln = lines[i].replace(/^\s+|\s+$/g, '');
      if (ln.charCodeAt(0) === 65279) ln = ln.slice(1).replace(/^\s+/, '');
      h = ln.match(/^\[([^\]]*)\]\s*(.*)$/);
      if (h) {
        blk = nows(h[1]);
        ln = h[2];
        if (blk === '히즈온라인' || blk === '히즈클래스') blk = '온라인클래스'; /* 머리줄이 [히즈 온라인] · [히즈 클래스] · [히즈클래스] 로 바뀌어도 같은 묶음(nows 가 띄어쓰기를 뺌) */
        if (blk === '온라인클래스') out.has = true;
      }
      if (blk !== '온라인클래스' || !ln) continue;
      parts = ln.split('|');
      for (j = 0; j < parts.length; j += 1) parts[j] = parts[j].replace(/^\s+|\s+$/g, '');
      k = nows(parts[0]);
      rest = parts.slice(1).join(' ');
      if (k === '수업일') {
        dre = /(\d{4})[.\-\/](\d{1,2})[.\-\/](\d{1,2})/g;
        while ((m = dre.exec(rest))) {
          y = +m[1]; mo = +m[2]; d = +m[3];
          if (mo < 1 || mo > 12 || d < 1 || new Date(Date.UTC(y, mo - 1, d)).getUTCDate() !== d) continue;
          iso = y + '-' + pad2(mo) + '-' + pad2(d);
          if (out.days.indexOf(iso) < 0) out.days.push(iso);
        }
        continue;
      }
      if (k === '녹화시작') {
        m = rest.match(/^(\d{1,2}):(\d{2})(?::\d{2})?$/);
        if (m && +m[1] <= 23 && +m[2] <= 59) out.start = pad2(+m[1]) + ':' + m[2];
        continue;
      }
      if (!parts[0] || parts.length < 2) continue;
      it = { no: parts[0], at: null, stop: null, board: null, wb: '' };
      for (j = 1; j < parts.length; j += 1) {
        kv = parts[j].match(/^(\S+)\s*(.*)$/);
        if (!kv) continue;
        key = kv[1]; val = kv[2].replace(/^\s+|\s+$/g, '');
        if (key === '시작' || key === '멈춤') {
          if (/^\d{1,3}(?::\d{1,2}){1,2}$/.test(val) && isFinite(hms(val))) it[key === '시작' ? 'at' : 'stop'] = hms(val);
        } else if (key === '판서') {
          if (/^\d{1,4}$/.test(val) && +val >= 1) it.board = +val;
        } else if (key === '워크북') {
          it.wb = val;
        } else if (key === '종이' && !it.wb && /^(?:시험지|초록 밑줄 \d{1,4}(?:문장|곳))$/.test(nfc(val))) {
          it.wb = nfc(val) === '시험지' ? '시험지' : '시험지 ' + nfc(val);
        } else if (key === '낱말') {   /* GM1(12-23) 지문 끝 세 문제 */
          kv = quizItems(val.split('/').map(function (w) { var n = w.indexOf('='); return n < 0 ? null : [w.slice(0, n)].concat(w.slice(n + 1).split(';')); }));
          if (kv.length) it.q = kv;
        }
      }
      out.items.push(it);
    }
    out.days.sort();
    return out;
  }

  /* ---------------------------------------------------------------- C3 · C7 지문 줄(종이 자리 · 멈추고 풀기) */

  /* 번호 글자 → [[from] 또는 [from, to]] · '04' · '04번' · '5-6' · '5~6' · '3,5' · '3·5' · 숫자가 아니면 null */
  function noParts(s) {
    var c = nfc(str(s)).replace(WS, '').replace(/번$/, ''), toks, out = [], i, m;
    if (!c) return null;
    toks = c.split(/[,，、·]/);
    for (i = 0; i < toks.length; i += 1) {
      m = toks[i].match(/^(\d{1,3})(?:[~\-–—〜～](\d{1,3}))?$/);
      if (!m) return null;
      out.push(m[2] != null ? [m[1], m[2]] : [m[1]]);
    }
    return out;
  }
  /* 두 강을 한 영상에 담은 이름 '15강 01' → ['15강', '01'] · '16강 ANALYSIS' → ['16강', 'ANALYSIS'] · 강 머리가 없으면 ['', 이름] (검수 A M3) */
  function noGang(s) {
    var c = nfc(str(s)).replace(/^\s+|\s+$/g, ''), m = c.match(/^(\d{1,3})\s*강(?:\s+|(?=[0-9A-Za-z]))(.+)$/);
    return m ? [(+m[1]) + '강', m[2].replace(/^\s+/, '')] : ['', c];
  }
  function noPartsLabel(p) {
    var out = [], i;
    for (i = 0; i < p.length; i += 1) out.push(p[i].join('~'));
    return out.join('·') + '번';
  }
  function noPartsKey(p) {
    var out = [], i;
    for (i = 0; i < p.length; i += 1) out.push(+p[i][0] + (p[i].length > 1 ? '~' + (+p[i][1]) : ''));
    return out.join('·');
  }
  /* 이름 끝 낱말이 번호면 [앞, 번호 조각] · 아니면 null ('Day 3' → ['Day', [['3']]]) */
  function noTail(c) {
    var m = c.match(/^(.*\S)\s+(\S+)$/), p;
    if (!m) return null;
    p = noParts(m[2]);
    return p ? [m[1], p] : null;
  }
  /* 학생에게 보이는 번호: '04' → '04번' · '5-6' → '5~6번' · '3,5' → '3·5번' · '15강 01' → '15강 01번' · 끝이 번호인 이름도 '번'
     (앞말이 영어 낱말이면 '번' 없이: 'Day 3' · 'Lesson 4' · 'Further Reading 1' · C2 검수 L9)
     · 숫자가 아닌 이름(ANALYSIS)은 적힌 그대로 · 빈 것 '' */
  function noLabel(s) {
    var g = noGang(s), p = noParts(g[1]), c, t;
    if (p) c = noPartsLabel(p);
    else {
      c = g[1].replace(/[–—]/g, '-');
      t = noTail(c);
      if (t) c = t[0] + ' ' + (/[A-Za-z]$/.test(t[0]) ? noPartsLabel(t[1]).replace(/번$/, '') : noPartsLabel(t[1]));
    }
    return g[0] ? (c ? g[0] + ' ' + c : g[0]) : c;
  }
  /* 견주기용: '04' = '4' = '4번' = '15강 01' · 'ANALYSIS' = 'analysis' = '16강 ANALYSIS' (강 머리는 떼고 견줌) */
  function noKey(s) {
    var g = noGang(s), p = noParts(g[1]), t;
    if (p) return noPartsKey(p);
    t = noTail(g[1]);
    if (t) return nows(t[0]).toLowerCase() + ' ' + noPartsKey(t[1]);
    return nows(g[1]).toLowerCase();
  }
  /* 강 머리까지 넣은 열쇠('15강|1') · 머리가 없으면 noKey 와 같음 — 두 강에 같은 번호가 있을 때 목차 짝 찾기에 먼저 씀 */
  function noFullKey(s) {
    var g = noGang(s);
    return g[0] ? g[0] + '|' + noKey(s) : noKey(s);
  }
  /* 워크북 번호가 지문 이름과 다른가(워크북이 비면 다르지 않다고 봄 · 빈 워크북 = 워크북 없음) */
  function wbDiff(no, wb) { return !!nows(wb) && noKey(no) !== noKey(wb); }

  /* GM1(12-23) 멈춤에서 묻는 낱말: [[영어, 바른 뜻, 틀린 뜻 1, 2, 3], …] 셋까지 · 다섯 칸이 다 차고 뜻 넷이 서로 다를 때만(아니면 그 낱말만 뺌) */
  function quizItems(list) {
    var out = [], i, j, k, x, w, seen;
    if (!isArr(list)) return out;
    for (i = 0; i < list.length && out.length < 3; i += 1) {
      x = list[i];
      if (!isArr(x) || x.length !== 5) continue;
      w = []; seen = [];
      for (j = 0; j < 5; j += 1) {
        if (typeof x[j] !== 'string') break;
        w.push(left(x[j].replace(/^\s+|\s+$/g, ''), 40));
        k = nows(w[j]);
        if (!k || (j && seen.indexOf(k) >= 0)) break;
        if (j) seen.push(k);
      }
      if (j === 5) out.push(w);
    }
    return out;
  }
  /* 지문 줄 다듬기: [{no, at, stop, wb}] · 이름 없는 줄은 뺌 · 시각은 0 이상 숫자만(아니면 null) · 판서 쪽은 담지 않음 */
  function paperItems(list) {
    var out = [], i, x, at, st, q;
    if (!isArr(list)) return out;
    for (i = 0; i < list.length; i += 1) {
      x = list[i];
      if (!x || typeof x !== 'object' || !nows(x.no)) continue;
      at = typeof x.at === 'number' && isFinite(x.at) && x.at >= 0 ? x.at : null;
      st = typeof x.stop === 'number' && isFinite(x.stop) && x.stop > 0 ? x.stop : null;
      out.push({ no: left(str(x.no).replace(/^\s+|\s+$/g, ''), 40), at: at, stop: st, wb: left(str(x.wb).replace(/^\s+|\s+$/g, ''), 40) });
      q = quizItems(x.q);
      if (q.length) out[out.length - 1].q = q;   /* GM1(12-23) 낱말이 있는 지문만 */
    }
    return out;
  }
  /* lec_paper 답 → {강의 id: 지문 줄들} (줄이 없는 강의는 뺌) · 못 읽으면 {} */
  function paperMap(r) {
    var out = {}, i, x, p;
    if (!r || !isArr(r.items)) return out;
    for (i = 0; i < r.items.length; i += 1) {
      x = r.items[i];
      if (!x || !x.id) continue;
      p = paperItems(x.p);
      if (p.length) out[str(x.id)] = p;
    }
    return out;
  }
  /* 시험지 수업의 멈춤 줄(12-23): wb 가 '시험지' = 문항 풀이 끝 · '시험지 초록 밑줄 13문장' = 주요 구문 끝
     → {b: 굵은 줄, s: 작은 줄, green: 주요 구문 끝인가} · 글은 영상 카드와 같음(«시험지 30번 답과 근거 말해 보기») · 시험지 줄이 아니면 null */
  function examStop(it) {
    var m = it ? nfc(str(it.wb)).replace(/^\s+|\s+$/g, '').match(/^시험지(?:\s+(초록 밑줄 \d{1,4}(?:문장|곳)))?$/) : null;
    if (!m) return null;
    return m[1] ? { b: '시험지 ' + m[1], s: '해석해 보고 계속 봐요', green: true } :
      { b: '시험지 ' + noLabel(it.no), s: '답과 근거 말해 보고 계속 봐요', green: false };
  }
  /* 목차 줄의 회색 표: 워크북 번호가 다를 때만 '워크북 5~6번' · 같으면 '' · 시험지 수업은 '' */
  function paperTag(it) { return it && !examStop(it) && wbDiff(it.no, it.wb) ? '워크북 ' + noLabel(it.wb) : ''; }
  /* 영상 위 한 줄(검수 A M2): 워크북이 있는 지문이 없으면 '종이: 판서' · 빈 워크북이나 다른 번호가 하나라도 있으면 괄호 없이
     · 모두 워크북이 있고 번호가 같을 때만 '(지문 번호 그대로)' · 시험지 수업은 '종이: 시험지'(12-23) */
  function paperLine(items) {
    var i, has = 0, odd = 0;
    if (!isArr(items) || !items.length) return '';
    for (i = 0; i < items.length; i += 1) {
      if (examStop(items[i])) return '종이: 시험지';
      if (!nows(items[i].wb)) odd = 1;
      else { has = 1; if (wbDiff(items[i].no, items[i].wb)) odd = 1; }
    }
    if (!has) return '종이: 판서';
    return odd ? '종이: 판서 · 워크북' : '종이: 판서 · 워크북(지문 번호 그대로)';
  }
  /* 멈춤 판이 서는 지문: 시작 · 멈춤이 다 있고 멈춤 - 시작이 60초 이상 · 워크북이 있는 지문만(빈 워크북 = 워크북 없음 · 검수 A M2) */
  function canStop(it) { return !!it && it.at != null && it.stop != null && it.stop - it.at >= 60 && !!nows(it.wb); }
  /* 옆 판 글: '04번 워크북 풀어 보고 계속 봐요' · 다르면 '04번 · 워크북 5~6번 풀어 보고 계속 봐요' · 워크북이 비면 '04번 풀어 보고 계속 봐요'
     시험지 수업: '시험지 30번 답과 근거 말해 보고 계속 봐요' · '시험지 초록 밑줄 13문장 해석해 보고 계속 봐요' */
  function stopText(it) {
    var ex;
    if (!it) return '';
    ex = examStop(it);
    if (ex) return ex.b + ' ' + ex.s;
    if (!nows(it.wb)) return noLabel(it.no) + ' 풀어 보고 계속 봐요';
    return noLabel(it.no) + (wbDiff(it.no, it.wb) ? ' · 워크북 ' + noLabel(it.wb) : ' 워크북') + ' 풀어 보고 계속 봐요';
  }
  /* 멈춤 판 «계속 보기» 뒤 이어 볼 자리(강의 초) · -1 = 멈춘 자리에서 그대로(12-22 원장님 · 누르면 바로 정답)
     수업 영상(만들기 1.9.18부터)은 멈춤 카드 8~9초의 끝 3초에 낱말 셋의 정답이 나옴 → 멈춰 풀고 온 학생에게 남은 질문 5초를 다시 보이지 않음
     그 카드가 분명할 때만: 지금 자리가 카드 안 · 다음 지문이 멈춤 7~10초 뒤(만든 영상 76곳 모두 8~9초) ·
     마지막 지문은 영상 끝이 멈춤 15~19초 뒤(카드 8초 + 맺음 8.1초)
     시험지 수업(만들기 1.9.19 · 12-23)은 카드가 10초이고 뒤 5초가 노란 형광 문장 → 그 5초부터 · 주요 구문 끝 카드에는 답이 없어 바로 다음 문항 */
  function stopTo(items, x, now, dur) {
    var nx = null, to = -1, i, a, ex = examStop(x);
    if (!x || x.stop == null || !isArr(items)) return -1;
    for (i = 0; i < items.length; i += 1) {
      a = items[i] ? items[i].at : null;
      if (a != null && a > x.stop && (nx === null || a < nx)) nx = a;
    }
    if (ex) {
      if (nx !== null) { if (nx - x.stop >= 9 && nx - x.stop <= 13) to = ex.green ? nx : nx - 5; }
      else if (!ex.green && dur > 0 && dur - x.stop >= 17 && dur - x.stop <= 21) to = x.stop + 5;
    } else if (nx !== null) { if (nx - x.stop >= 7 && nx - x.stop <= 10) to = nx - 3; }
    else if (dur > 0 && dur - x.stop >= 15 && dur - x.stop <= 19) to = x.stop + 5;
    return to > 0 && now >= x.stop - 1 && now < to - 0.5 ? to : -1;
  }
  /* 반 공지에 붙는 한 줄(검수 A M1): 워크북 번호가 다른 지문만 '워크북: 03번 → 5~6번 · 07번 → 9번' · 다른 지문이 없으면 '' */
  function paperNotice(items) {
    var out = [], i, it;
    items = paperItems(items);
    for (i = 0; i < items.length; i += 1) {
      it = items[i];
      if (!examStop(it) && wbDiff(it.no, it.wb)) out.push(noLabel(it.no) + ' → ' + noLabel(it.wb));
    }
    return out.length ? '워크북: ' + out.join(' · ') : '';
  }
  /* 목차(chapters) 줄마다 맞는 지문 줄(없으면 null): 시작 시각이 3초 안이면 먼저 · 아니면 이름 앞부분('01번 · …' → 01)으로
     (이름은 강 머리까지 같은 것 '15강 01번' = '15강 01' 을 먼저 · 없으면 강 머리를 뗀 번호로 · 검수 A L17) */
  function paperMatch(chapters, items) {
    var out = [], used = [], i, j, c, best, bd, d, key, full, head;
    chapters = isArr(chapters) ? chapters : [];
    items = isArr(items) ? items : [];
    for (i = 0; i < chapters.length; i += 1) {
      c = chapters[i] || {};
      best = -1; bd = 3.0001;
      for (j = 0; j < items.length; j += 1) {
        if (used[j] || items[j].at == null || typeof c.t !== 'number' || !isFinite(c.t)) continue;
        d = Math.abs(items[j].at - c.t);
        if (d < bd) { bd = d; best = j; }
      }
      if (best < 0) {
        head = str(c.title).split(/\s*[·•|:]\s*/)[0];
        key = noKey(head); full = noFullKey(head);
        for (j = 0; j < items.length && key; j += 1) {
          if (!used[j] && noFullKey(items[j].no) === full) { best = j; break; }
        }
        for (j = 0; j < items.length && key && best < 0; j += 1) {
          if (!used[j] && noKey(items[j].no) === key) { best = j; break; }
        }
      }
      if (best >= 0) used[best] = true;
      out.push(best >= 0 ? items[best] : null);
    }
    return out;
  }

  /* 'HH:MM' → 분(못 읽으면 NaN) */
  function hmMin(v) {
    var m = str(v).match(/^\s*(\d{1,2}):(\d{2})/);
    return m && +m[1] <= 47 && +m[2] <= 59 ? +m[1] * 60 + +m[2] : NaN;
  }
  /* 반 시간표(히즈북스 classes[].schedule)에서 요일 wd(0 = 일)의 시작(isEnd 거짓)·끝 'HH:MM' · 수업 없는 요일은 ''
     (히즈북스 _classStart · _classEnd 와 같은 차례: days → times[요일] → 숫자 칸 → startTime/endTime · 날짜별 바꿈은 안 봄) */
  function classTime(c, wd, isEnd) {
    var WK = ['일', '월', '화', '수', '목', '금', '토'];
    if (!c || typeof c !== 'object' || !(wd >= 0 && wd <= 6)) return '';
    var dy = WK[wd], sc = c.schedule && typeof c.schedule === 'object' ? c.schedule : {};
    var isA = Object.prototype.toString.call(sc) === '[object Array]';
    var v = isA ? sc[wd] : sc[String(wd)], ds = sc.days, tm;
    if (Object.prototype.toString.call(ds) === '[object Array]' && ds.length) {
      if (ds.indexOf(dy) < 0) return '';
    } else if (typeof ds === 'string' && ds) {
      if (ds.indexOf(dy) < 0) return '';
    } else if (v === undefined || v === null || v === '') {
      return '';
    }
    tm = sc.times && typeof sc.times === 'object' ? sc.times[dy] : null;
    if (isEnd) {
      if (tm && truthy(tm.end)) return jtext(tm.end);
      if (truthy(sc.end)) return jtext(sc.end);
      if (truthy(c.endTime)) return jtext(c.endTime);
    } else {
      if (tm && truthy(tm.start)) return jtext(tm.start);
      if (truthy(v)) return jtext(v);
      if (truthy(c.startTime)) return jtext(c.startTime);
    }
    return '';
  }
  /* 녹화가 어느 반 수업인지: 그 요일에 수업이 있는 반 중 (시작 − 20분, 끝 + 20분) 안에 녹화 시작이 든 반이 꼭 하나일 때만 pick.
     아니면 pick '' · cands = 그 요일에 수업이 있는 반 id(선생님이 고름 · 알림 없음). 새벽 5시 전 녹화는 그 수업일 밤으로 봄 */
  function pickClass(classes, day, start) {
    var out = { pick: '', cands: [] }, p = dayParts(day), sm = hmMin(start), hits = [], i, c, a, b;
    if (!p) return out;
    if (sm < 300) sm += 1440;
    classes = Object.prototype.toString.call(classes) === '[object Array]' ? classes : [];
    for (i = 0; i < classes.length; i += 1) {
      c = classes[i];
      if (!c || typeof c !== 'object' || !truthy(c.id)) continue;
      a = hmMin(classTime(c, p.wd, false));
      if (!isFinite(a)) continue;
      out.cands.push(jtext(c.id));
      b = hmMin(classTime(c, p.wd, true));
      if (!isFinite(b)) b = a;
      if (b < a) b += 1440;
      if (isFinite(sm) && sm > a - 20 && sm < b + 20) hits.push(jtext(c.id));
    }
    if (hits.length === 1) out.pick = hits[0];
    return out;
  }

  /* 유튜브 IFrame API 를 한 번만 불러 옴(이미 있는 onYouTubeIframeAPIReady 는 이어서 부름) */
  var ytP = null;
  function loadYT() {
    if (w.YT && typeof w.YT.Player === 'function') return Promise.resolve(w.YT);
    if (ytP) return ytP;
    ytP = new Promise(function (res, rej) {
      var done = false;
      var prev = w.onYouTubeIframeAPIReady;
      w.onYouTubeIframeAPIReady = function () {
        try { if (typeof prev === 'function') prev.apply(this, arguments); } catch (e) { /* 앞 처리기의 오류는 무시 */ }
        if (!done) { done = true; res(w.YT); }
      };
      function fail() {
        if (done) return;
        done = true; ytP = null; rej(err('yt'));
      }
      var have = null;
      try { have = document.querySelector('script[src*="youtube.com/iframe_api"]'); } catch (e1) { have = null; }
      if (!have) {
        var sc = document.createElement('script');
        sc.src = 'https://www.youtube.com/iframe_api';
        sc.onerror = fail;
        (document.head || document.documentElement).appendChild(sc);
      }
      setTimeout(function () {
        if (!done && w.YT && typeof w.YT.Player === 'function') { done = true; res(w.YT); return; }
        fail();
      }, 20000);
    });
    return ytP;
  }

  function devName() {
    var n = w.navigator || {}, ua = str(n.userAgent), tp = +n.maxTouchPoints || 0;
    if (/iPad/.test(ua) || (/Macintosh/.test(ua) && tp > 1)) return '아이패드';
    if (/iPhone|iPod/.test(ua)) return '아이폰';
    if (/Android/i.test(ua)) return /Mobile/i.test(ua) ? '안드로이드 폰' : '안드로이드 태블릿';
    if (/CrOS/.test(ua)) return '크롬북';
    if (/Windows/i.test(ua)) return '윈도우 PC';
    if (/Macintosh|Mac OS X/.test(ua)) return '맥';
    return '기기';
  }

  function rnd(n) {
    var a = [], i, c = w.crypto || w.msCrypto;
    try {
      if (c && typeof c.getRandomValues === 'function' && typeof Uint8Array !== 'undefined') {
        var u = new Uint8Array(n);
        c.getRandomValues(u);
        for (i = 0; i < n; i += 1) a.push(u[i]);
        return a;
      }
    } catch (e) { a = []; }
    for (i = 0; i < n; i += 1) a.push(Math.floor(Math.random() * 256));
    return a;
  }
  function hx(b) { return (b < 16 ? '0' : '') + b.toString(16); }
  function uuid() {
    var b = rnd(16), s = '', i;
    b[6] = (b[6] & 15) | 64;
    b[8] = (b[8] & 63) | 128;
    for (i = 0; i < 16; i += 1) {
      s += hx(b[i]);
      if (i === 3 || i === 5 || i === 7 || i === 9) s += '-';
    }
    return s;
  }
  function hex64() {
    var b = rnd(32), s = '', i;
    for (i = 0; i < 32; i += 1) s += hx(b[i]);
    return s;
  }

  function lsGet(k, d) {
    try {
      var v = w.localStorage.getItem(k);
      if (v === null || v === undefined) return d;
      return JSON.parse(v);
    } catch (e) { return d; }
  }
  function lsSet(k, v) {
    try { w.localStorage.setItem(k, JSON.stringify(v)); return true; } catch (e) { return false; }
  }
  function lsDel(k) {
    try { w.localStorage.removeItem(k); return true; } catch (e) { return false; }
  }

  var ESC = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
  function esc(s) { return str(s).replace(/[&<>"']/g, function (c) { return ESC[c]; }); }

  /* ------------------------------------------------- 화면 문구(학생 · 학부모 · 선생님) */

  var CONSENT_VER = 'v1-2026-11'; /* class-setup.sql lec__consent_ver() 와 같게 */
  var MEMO_CHIPS = ['교실에서 워크북 확인', '기록 오류'];

  /* '2026-11-18' → '11.18' */
  function fmtMD(v) {
    var p = dayParts(v);
    return p ? p.m + '.' + p.d : '';
  }

  /* 부르는 이름: 세 글자면 뒤 두 글자(김민준 → 민준) · 아니면 그대로 */
  function callName(name) {
    var s = str(name).replace(/^\s+|\s+$/g, ''), a = cps(s);
    return a.length === 3 ? a[1] + a[2] : s;
  }
  /* 받침 있으면 '이는'(민준이는) · 없으면 '는'(지우는) */
  function josaNeun(word) {
    var a = cps(str(word).replace(/\s+$/, '')), c = a.length ? a[a.length - 1].charCodeAt(0) : 0;
    return c >= 0xAC00 && c <= 0xD7A3 && (c - 0xAC00) % 28 !== 0 ? '이는' : '는';
  }

  /* 학부모 안내 한 문단. o = {name, day:'YYYY-MM-DD' 또는 ''(날짜 빼고 씀), title, pct, nextNo:'07' 또는 '', done, absent, conf, note, inClass}
     pct 90 이상 = 끝까지 봄 · 선생님 확인(conf) + 90% 미만 = «선생님이 (교실에서 워크북으로) 확인했습니다»(끝까지 봤다고 쓰지 않음) ·
     conf 없이 done 만 = 예전 글(끝까지 봄) · pct 0 = 아직 안 엶(기록 안 함이면 «본 기록이 없습니다»)
     cdl-13: conf(선생님 확인) · note(확인 메모) · inClass(그날 교실에 출석 · 결석 칩이 켜지면 안 봄) — 없으면 예전 글 그대로 */
  function parentMsg(o) {
    o = o || {};
    /* 날짜가 없으면 빼고 씀(fmtDay 는 빈 값이면 오늘을 주므로 오늘로 지어내지 않게) */
    var nm = callName(o.name), dd = o.day ? fmtDay(o.day) : '', pct = Math.round(+o.pct || 0);
    if (pct < 0) pct = 0;
    if (pct > 100) pct = 100;
    var who = nm + josaNeun(nm) + ' ' + (dd ? dd + ' ' : '');
    var head = who + (o.absent ? '결석한 ' : '') + '수업 영상(' + str(o.title) + ')을 ';
    /* cdl-13: 출석한 학생 = 출석 사실 먼저 · 복습 영상은 본 만큼만(부탁 문장은 선생님이 덧붙임) */
    if (o.inClass && !o.absent) {
      var att = who + '수업(' + str(o.title) + ')에 출석했';
      if (pct >= 90) return att + '고, 복습 영상도 끝까지 봤습니다. 다음 수업에서 이어서 확인하겠습니다.';
      /* cdl 나-1: 출석 + 선생님 확인 + 90% 미만 = 확인 사실을 씀(영상을 끝까지 봤다고는 쓰지 않음) */
      if (o.conf) return att + '고, 선생님이 ' + (str(o.note) === MEMO_CHIPS[0] ? '교실에서 워크북으로 확인했습니다. 다음 수업에서 이어서 확인하겠습니다.' : '확인했습니다.');
      if (pct === 0) return att + '습니다. 복습 영상은 ' + (o.noRec ? '본 기록이 없습니다.' : '아직 열지 않았습니다.');
      return att + '고, 복습 영상은 ' + pct + '%까지 봤습니다.';
    }
    /* cdl-13: 선생님 확인 · 90% 미만 = 영상을 끝까지 봤다고 쓰지 않음 */
    if (o.conf && pct < 90) {
      return who + (o.absent ? '결석한 ' : '') + '수업(' + str(o.title) + ')을 선생님이 ' +
        (str(o.note) === MEMO_CHIPS[0] ? '교실에서 워크북으로 확인했습니다. 다음 수업에서 이어서 확인하겠습니다.' : '확인했습니다.');
    }
    if (o.done || pct >= 90) return head + '끝까지 봤습니다. 다음 수업에서 이어서 확인하겠습니다.';
    /* F3(11-21): 예전 «기록 안 함» 학생은 기록 없이 봤을 수도 있음 → «열지 않았다»고 지어내지 않고 «본 기록이 없다»(noRec) */
    if (pct === 0 && o.noRec) return head + '본 기록이 없습니다. 다음 등원 전까지 볼 수 있도록 말씀 부탁드립니다.';
    if (pct === 0) return head + '아직 열지 않았습니다. 다음 등원 전까지 볼 수 있도록 말씀 부탁드립니다.';
    return head + pct + '%까지 봤습니다. 다음 등원 전까지 ' + (o.nextNo ? str(o.nextNo) + '번부터' : '남은 부분을') +
           ' 마저 보도록 말씀 부탁드립니다.';
  }

  /* 로그인 잠금 문구(lec_login 이 {err:'locked', day, secs} 를 줄 때) · 아니면 '' */
  function lockMsg(r) {
    if (!r || r.err !== 'locked') return '';
    if (r.day) return '여러 번 틀려서 오늘은 잠겼어요. 선생님께 말씀해 주세요.';
    return '다섯 번 틀려서 잠겼어요. ' + Math.max(1, Math.ceil((+r.secs || 0) / 60)) + '분 뒤 다시 해 보세요.';
  }

  /* 유튜브 재생기 오류 번호 → 문구(staff = 선생님 화면) */
  function ytErr(code, staff) {
    code = +code;
    if (staff) {
      if (code === 100) return '비공개이거나 지워진 영상이에요. 유튜브에서 일부공개인지 확인해 주세요';
      if (code === 101 || code === 150) return '유튜브 스튜디오에서 퍼가기 허용을 켜 주세요';
      if (code === 2) return '링크 모양이 맞지 않아요';
    } else {
      if (code === 100) return '지금 볼 수 없는 영상이에요. 선생님께 알려 주세요'; /* J09(11-19): 학생이 선생님께 알리게(101·150과 같은 글) */
      if (code === 101 || code === 150) return '지금 볼 수 없는 영상이에요. 선생님께 알려 주세요';
    }
    return '영상을 불러오지 못했어요. 다시 열어 보세요';
  }

  /* 선생님 현황의 기록 상태: 동의 표(lec_consent 줄들)에서 그 학생 → 'agree' · 'pending'(동의 전)
     F3(11-21): 예전 «기록 안 함»(none) 줄도 동의 전으로 셈(학생 앱도 동의 판을 다시 띄움 · 동의 전까지 본 기록 0) · 꼬리표는 wasNone */
  function consentRow(rows, skey) {
    var i;
    if (isArr(rows)) {
      for (i = 0; i < rows.length; i += 1) { if (rows[i] && rows[i].sid === skey) return rows[i]; }
    }
    return null;
  }
  function recOf(rows, skey) {
    var c = consentRow(rows, skey);
    if (c && c.choice === 'agree' && c.ver === CONSENT_VER) return 'agree';
    return 'pending';
  }
  /* 예전에 «기록 안 함»을 고른 학생(관리 화면 꼬리표 «예전에 기록 안 함»만) */
  function wasNone(rows, skey) {
    var c = consentRow(rows, skey);
    return !!(c && c.choice === 'none');
  }

  /* 학생 질문 상태(lec_qna_list 항목) */
  var QSTATE = {
    wait: { k: 'wait', label: '답변 대기', bg: '#FBF0C9', fg: '#7A5410' },
    'new': { k: 'new', label: '답변 완료', bg: '#DDF0E5', fg: '#1E5A3E' },
    read: { k: 'read', label: '읽음', bg: '#F2F1EA', fg: '#6B6E62' }
  };
  function qState(item) {
    if (!item || !item.answered) return QSTATE.wait;
    return item.unread ? QSTATE['new'] : QSTATE.read;
  }

  /* 공개 끝이 오늘부터 7일 안이면 'M.D까지 볼 수 있어요' · 아니면(끝 없음 · 더 남음 · 이미 끝남) '' */
  function untilNote(until) {
    var p = dayParts(until), q = dayParts(isoDay());
    if (!p || !q || typeof until !== 'string' || !until) return '';
    var n = Math.round((Date.UTC(p.y, p.m - 1, p.d) - Date.UTC(q.y, q.m - 1, q.d)) / DAY);
    return n >= 0 && n <= 7 ? p.m + '.' + p.d + '까지 볼 수 있어요' : '';
  }

  /* ------------------------------------------------------------- 서버 부르기 */

  /* F6(11-21): 실패 글의 까닭만 가름(연결 상태 표시가 아님) — 이 폰이 인터넷에 안 붙었을 때만 «인터넷 연결을 확인해 주세요.»
     그 밖(서버가 멈춤 · 500대 · 시간 초과) = «지금 서버에 닿지 않아요. 잠시 뒤 다시 해 주세요.»(관리 로그인 J13 과 같은 말) · __lecOffline = 연습 화면 시험용 «끊김» */
  var NET_OFF = '인터넷 연결을 확인해 주세요.', NET_SRV = '지금 서버에 닿지 않아요. 잠시 뒤 다시 해 주세요.';
  function netMsg() {
    var off = false;
    try { off = !!w.__lecOffline || (!!w.navigator && w.navigator.onLine === false); } catch (e) { off = false; }
    return off ? NET_OFF : NET_SRV;
  }
  /* F6: 기다림 끝 — 집 정보 · 로그인 12초 · 나머지 20초 · keepalive(진도 · 나가기)는 안 걸음(페이지가 닫혀도 가야 함)
     넘으면 지금의 network 실패와 같은 길(이미 있는 «다시 해 보기» 등) · 저절로 다시 하지 않음 · 한 번 끝난 부름에 늦게 온 답은 버림
     __lecTo = {함수 이름: ms} 연습 화면 시험용(기다림 끝을 짧게) */
  var RPC_MS = { lec_home: 12000, lec_login: 12000, lec_inv_take: 12000 }, RPC_MS0 = 20000;
  /* 기다림 끝을 안 거는 쓰기(합친 뒤 11-21): 서버가 실은 받았는데 기다림 끝으로 «실패»가 뜨면 다시 눌러 두 번 들어가는 것 ·
     질문 · 다시 묻기(lec_ask = 같은 글이 두 줄) · 녹음 보내기(lec_rec_begin = 하루 10번에 셈 · lec_rec_done) ·
     v2 묶음 저장(lec_set_save_v2 · lec_set_log_v2 = 제 8초 끊기가 따로 있고 요청은 끝까지 감 · 큰 묶음을 도중에 거두지 않음) → 예전처럼 답을 끝까지 기다림 */
  var RPC_NO_TO = { lec_ask: 1, lec_rec_begin: 1, lec_rec_done: 1, lec_set_save_v2: 1, lec_set_log_v2: 1, lec_voice_put: 1 };   /* VC1 히즈톡(12-09): 보내기도(같은 글 두 줄 막음 · 보냄 번호 p_cid 와 함께) */
  function rpcMs(fn, opt) {
    var t;
    if (opt.keepalive) return 0;
    if (RPC_NO_TO[fn] === 1) return 0;
    if (Lec.DEMO) { try { t = w.__lecTo && typeof w.__lecTo === 'object' ? w.__lecTo[fn] : null; } catch (e) { t = null; } if (t != null && isFinite(+t)) return Math.max(0, +t); }
    return RPC_MS[fn] || RPC_MS0;
  }
  function rpcTo(p, ms, ac) {
    if (!(ms > 0)) return p;
    return new Promise(function (res, rej) {
      var on = true, tm = setTimeout(function () {
        if (!on) return;
        on = false;
        var x = err('network');
        x.timeout = true;
        if (ac) { try { ac.abort(); } catch (e) { /* 없음 */ } }
        rej(x);
      }, ms);
      p.then(function (v) { if (!on) return; on = false; clearTimeout(tm); res(v); }, function (e) { if (!on) return; on = false; clearTimeout(tm); rej(e); });
    });
  }

  function rpc(fn, args, opt) {
    opt = opt || {};
    args = args || {};
    var ms = rpcMs(fn, opt), ac = null;   /* F6 기다림 끝 */
    if (w.__lecOffline) return Promise.reject(err('network'));
    if (Lec.DEMO) {
      /* 시험용(연습 화면에서만): window.__lecSlow = {함수 이름: 더 늦출 ms} · 느린 망에서 답이 늦게 오는 것 흉내 */
      var slow = 0;
      try { slow = w.__lecSlow && typeof w.__lecSlow === 'object' ? Math.max(0, Math.min(10000, +w.__lecSlow[fn] || 0)) : 0; } catch (e0) { slow = 0; }
      return rpcTo(new Promise(function (res, rej) {
        setTimeout(function () {
          if (w.__lecOffline) { rej(err('network')); return; }
          var M = w.LecMock, r, x;
          if (!M || typeof M.rpc !== 'function') { rej(err('network')); return; }
          try {
            r = M.rpc(fn, JSON.parse(JSON.stringify(args)));
          } catch (e) {
            x = err('http');
            x.status = (e && e.status) || 500;
            if (e && e.code) x.code = e.code;
            if (e && e.detail) x.detail = e.detail;
            if (!(e && e.status)) {
              x.cause = e;
              try { if (w.console) w.console.error(e); } catch (e2) { /* 없음 */ }
            }
            rej(x);
            return;
          }
          res(r === undefined ? null : JSON.parse(JSON.stringify(r)));
        }, 120 + slow);
      }), ms, null);
    }
    if (typeof w.fetch !== 'function') return Promise.reject(err('network'));
    var init = {
      method: 'POST',
      headers: { 'apikey': SUPA_KEY, 'Authorization': 'Bearer ' + SUPA_KEY, 'Content-Type': 'application/json' },
      body: JSON.stringify(args),
      cache: 'no-store'
    };
    if (opt.keepalive) init.keepalive = true;
    else if (ms > 0 && typeof w.AbortController === 'function') { try { ac = new w.AbortController(); init.signal = ac.signal; } catch (e5) { ac = null; } }   /* F6: 기다림 끝에 요청도 거둠 */
    var p;
    try { p = w.fetch(SUPA_URL + '/rest/v1/rpc/' + fn, init); } catch (e3) { return Promise.reject(err('network')); }
    return rpcTo(p.then(function (r) {
      return r.text().then(function (t) {
        var x;
        if (!r.ok) { x = err('http'); x.status = r.status; x.body = t; throw x; }
        try { return JSON.parse(t); } catch (e4) { x = err('http'); x.status = r.status; x.body = t; throw x; }
      }, function () {
        var x = err(r.ok ? 'network' : 'http');
        if (!r.ok) x.status = r.status;
        throw x;
      });
    }, function () { throw err('network'); }), ms, ac);
  }

  function toInt(v) {
    if (v === null || v === undefined || v === '') return null;
    v = +v;
    return isFinite(v) ? Math.round(v) : null;
  }

  function login(name, pin, dev) {
    return rpc('lec_login', { p_name: str(name), p_pin: str(pin), p_dev: dev == null ? devName() : str(dev) });
  }
  /* IV1(12-28 · §8-320) 설치 링크: 링크의 코드(32글자)를 이 폰이 만든 열쇠로 바꿈 = 이름과 번호 없이 그 학생으로 들어감 · who 's' 학생 폰 / 'p' 학부모님 폰 · has = 폰에 전부터 있던 열쇠(서버에 없으면 되살리지 않고 input)
     → {ok, name, w, t(시험 링크)} · {ok:false, err: code · off · old · gone · full · input(이 학생에게 쓸 수 없는 열쇠 = 새 열쇠로 다시)} */
  function invTake(code, key, who, dev, has) {
    return rpc('lec_inv_take', { p_code: str(code), p_key: str(key), p_dev: dev == null ? devName() : str(dev), p_who: who === 'p' ? 'p' : 's', p_has: has === true });
  }
  /* F1(11-21) 서버 판: lec_home 답 맨 위 정수 srv(R1 을 넣은 서버 = 2) → Lec.srv · 없으면 0(옛 서버 = 진도는 오늘과 같은 lec_beat)
     이번 실행에서 서버가 실제로 준 답으로만 정함(저장해 둔 지난 목록 · 미리 보기 가짜 home 에서는 안 정함) · Lec.homeN = 이번 실행에서 받은 답 수
     답이 올 때마다 afterHome 에 건 함수를 한 번씩(답을 그린 뒤 · setTimeout 0) = 밀린 진도 보내기는 서버 판을 안 뒤에(class.html pendFlush) */
  var homeFns = [];
  function afterHome(fn) { if (typeof fn === 'function' && homeFns.indexOf(fn) < 0) homeFns.push(fn); }
  function homeGot(r) {
    var v, i;
    if (!r || typeof r !== 'object' || isArr(r)) return;
    v = +r.srv;
    Lec.srv = isFinite(v) && v >= 1 ? Math.floor(v) : 0;
    Lec.homeN += 1;
    for (i = 0; i < homeFns.length; i += 1) {
      (function (f) { setTimeout(function () { try { f(r); } catch (e) { /* 없음 */ } }, 0); })(homeFns[i]);
    }
  }
  function home(key) {
    return rpc('lec_home', { p_key: key == null ? null : str(key) }).then(function (r) {
      try { homeGot(r); } catch (e) { /* 없음 */ }
      return r;
    });
  }

  /* 기록 동의: choice = 'agree'(기록함) · 'none'(기록 없이 보기) · ver 를 안 주면 지금 판 */
  function consent(key, choice, ver) {
    return rpc('lec_consent', {
      p_key: key == null ? null : str(key),
      p_choice: str(choice),
      p_ver: ver == null ? CONSENT_VER : str(ver)
    });
  }

  /* 실제 배속 → 서버가 받는 값(0.25~2 로 자름 · 모르면 1) */
  function rateOf(v) {
    var r = +v;
    if (!isFinite(r) || r <= 0) return 1;
    return Math.min(2, Math.max(0.25, r));
  }

  /* o = {key, lecture, session, seen, total, pos, from, to, dur, dev, rate, scale} · 늘 keepalive
     total = «이번 보기(session)»에서 실제로 튼 누적 초. 서버는 lec_session.watched 와 견줘 늘어난 만큼만 더함
     (강의 전체 누적을 보내면 새 보기마다 최대 120 × 배속 + 30초(1배 150초 · 2배 270초)가 더 붙음 · class-setup.sql lec_beat 기준)
     F1 · Q5(11-21): o.late · o.wall · o.via 를 더 받음 — Lec.srv 가 2 이상일 때만 lec_beat2(같은 11개 + p_late · p_wall · p_via) ·
       late = 밀려 있다가 다시 보내는 줄(class.html pendFlush · 나가기 · 앞 기록이 못 간 보기) · wall = 그 보기에서 흐른 벽시계 초(late 일 때만 · 1 이상)
       via = 어디서 눌러 시작했나(VIA_RE 꼴만 · 아니면 null)
     옛 서버(srv 0)는 오늘과 글자 그대로 같은 lec_beat(같은 인자) · lec_beat2 가 없다고 하면(404 · 권한) 이번 실행은 옛 길로 내리고(b2Gone · Lec.srv 는 그대로) 같은 줄을 lec_beat 로 한 번
     cdl-1(12-01) o.mine = 이 보기(session)에서 이 화면이 실제로 튼 10초 칸('0'/'1' · 2160자까지 · 누적이어도 됨) → lec_beat2 에만 p_mine ·
       글자열이면('' 포함 · 늘 보냄 — 빼거나 null 이면 서버가 «옛 앱»으로 보고 진도에 새로 켜진 칸을 보기 칸에 넣음) 그대로 · undefined/null 일 때만 뺌 ·
       답은 서버 것 그대로(새 서버 = laps 있음) · p_mine 을 붙인 부름이 «함수 없음»(noFn)이면 이 쪽이 열려 있는 동안 옛 서버(Lec.cdl = false ·
       저장 안 함)로 보고 p_mine 만 빼서 한 번 다시 보냄(그것도 없으면 위 옛 길) · 옛 서버로 알아본 뒤에는 늘 뺌 */
  var VIA_RE = /^[a-z0-9_]{1,12}$/, b2Gone = false;
  function noFn(e) {
    return !!e && (e.status === 404 || e.status === 401 || e.status === 403 || e.code === 'PGRST202' || e.code === '42883');
  }
  /* cdl-1 성공 답으로 새/옛 서버를 앎(새 서버 lec_beat2 · lec_beat 답에는 늘 laps 가 있음) */
  function beatSeen(r) {
    if (r && r.ok === true && Lec) Lec.cdl = has(r, 'laps');
    return r;
  }
  function beat2(a, b) {
    return rpc('lec_beat2', b, { keepalive: true }).then(null, function (e) {
      if (!noFn(e)) throw e;
      b2Gone = true;
      return rpc('lec_beat', a, { keepalive: true });
    });
  }
  function beat(o) {
    o = o || {};
    var a = {
      p_key: o.key == null ? null : str(o.key),
      p_lecture: o.lecture || null,
      p_session: o.session || null,
      p_seen: str(o.seen),
      p_total: toInt(o.total),
      p_pos: toInt(o.pos),
      p_from: toInt(o.from),
      p_to: toInt(o.to),
      p_dur: toInt(o.dur),
      p_dev: o.dev == null ? devName() : str(o.dev),
      p_rate: rateOf(o.rate)
    };
    if (Lec.DEMO) {
      var sc = +o.scale;
      a.p_scale = isFinite(sc) && sc > 0 ? sc : 1;
    }
    if (!(Lec.srv >= 2) || b2Gone) return rpc('lec_beat', a, { keepalive: true });
    var b = {}, k, wl = toInt(o.wall);
    for (k in a) { if (has(a, k)) b[k] = a[k]; }
    b.p_late = !!o.late;
    b.p_wall = o.late && wl != null && wl > 0 ? wl : null;
    b.p_via = typeof o.via === 'string' && VIA_RE.test(o.via) ? o.via : null;
    if (Lec.cdl === false || typeof o.mine !== 'string') return beat2(a, b).then(beatSeen);
    var c = {};
    for (k in b) { if (has(b, k)) c[k] = b[k]; }
    c.p_mine = o.mine;
    return rpc('lec_beat2', c, { keepalive: true }).then(null, function (e) {
      if (!noFn(e)) throw e;
      Lec.cdl = false;   /* cdl-1 옛 서버(CDL 전 · 되돌린 뒤): 이 쪽에서는 p_mine 을 다시 안 붙임 */
      return beat2(a, b);
    }).then(beatSeen);
  }
  function qna(key, lecture) {
    return rpc('lec_qna_list', { p_key: key == null ? null : str(key), p_lecture: lecture || null });
  }
  /* kind = 'content'(내용 · 기본) · 'tech'(영상·진도 문제) · 덧붙인 글은 서버가 처음 질문의 종류를 씀 */
  function ask(key, lecture, body, at, priv, parent, kind) {
    return rpc('lec_ask', {
      p_key: key == null ? null : str(key),
      p_lecture: lecture || null,
      p_body: str(body),
      p_at: toInt(at),
      p_private: !!priv,
      p_parent: parent || null,
      p_kind: kind == null ? 'content' : str(kind)
    });
  }
  function qdel(key, id) { return rpc('lec_qdel', { p_key: key == null ? null : str(key), p_id: id || null }); }
  function logout(key) { return rpc('lec_logout', { p_key: key == null ? null : str(key) }, { keepalive: true }); }
  /* C1 결석한 날 수업: {ok, today, items:[{id, att:'abs'|'in', day, days, mk}]} · 실패는 조용히 null
     (서버에 lec_att 가 아직 없으면(404) 이 화면에서는 다시 묻지 않음 · 목록은 전과 같게) */
  var attGone = false;
  function att(key) {
    if (attGone) return Promise.resolve(null);
    return rpc('lec_att', { p_key: key == null ? null : str(key) }).then(function (r) {
      return r && r.ok && Object.prototype.toString.call(r.items) === '[object Array]' ? r : null;
    }, function (e) {
      if (e && e.status === 404) attGone = true;
      return null;
    });
  }
  /* C3 · C7 지문 줄: {ok, items:[{id, p:[{no, at, stop, wb}]}]} · 판서 쪽은 오지 않음 · 실패는 조용히 null
     (서버에 lec_paper 가 아직 없으면(404) 이 화면에서는 다시 묻지 않음 · 종이 줄 · 멈춤 판은 숨김) */
  var paperGone = false;
  function paper(key) {
    if (paperGone) return Promise.resolve(null);
    return rpc('lec_paper', { p_key: key == null ? null : str(key) }).then(function (r) {
      return r && r.ok && isArr(r.items) ? r : null;
    }, function (e) {
      if (e && e.status === 404) paperGone = true;
      return null;
    });
  }

  /* P1 강의 필기 PDF(11-16 · 내용은 필기 없는 원본 판서의 영상 범위 쪽): {ok, items:[{id, f:[{p, b}]}]} · 올린 파일 이름은 오지 않음 · 실패는 조용히 null
     (서버에 lec_pdf 가 없거나(404) 막혀 있으면(401 · 403) 이 화면에서는 다시 묻지 않음 · 단추는 숨김) */
  var pdfGone = false;
  function pdf(key) {
    if (pdfGone) return Promise.resolve(null);
    return rpc('lec_pdf', { p_key: key == null ? null : str(key) }).then(function (r) {
      return r && r.ok && isArr(r.items) ? r : null;
    }, function (e) {
      if (e && (e.status === 404 || e.status === 401 || e.status === 403)) pdfGone = true;
      return null;
    });
  }
  var PDF_P = /^[0-9a-f]{64}\.pdf$/;
  function pdfOk(p) { return typeof p === 'string' && PDF_P.test(p); }
  /* lec_pdf 응답 → {강의 id: [{p, b}]} · 꼴이 틀린 경로는 버림 */
  function pdfMap(r) {
    var out = {}, i, j, it, f, a;
    if (!r || !isArr(r.items)) return out;
    for (i = 0; i < r.items.length; i += 1) {
      it = r.items[i];
      if (!it || it.id == null || !isArr(it.f)) continue;
      a = [];
      for (j = 0; j < it.f.length; j += 1) {
        f = it.f[j];
        if (f && pdfOk(f.p)) a.push({ p: f.p, b: typeof f.b === 'number' && isFinite(f.b) ? f.b : null });
      }
      if (a.length) out[str(it.id)] = a;
    }
    return out;
  }
  /* 학생이 받는 파일 이름 «HIS MM.DD {교재} {제목} 필기.pdf» · 파일 이름에 못 쓰는 글자는 띄어쓰기로 ·
     앞부분은 낱말 끝에서 46자 안으로 자름(올린 파일 이름은 학생에게 가지 않음) */
  var PDF_BAD = /[\\\/:*?"<>|\u0000-\u001f\u007f]+/g;
  function pdfName(l, day) {
    var p = day ? dayParts(day) : null, bits = ['HIS'], base, cut, sp;
    if (p) bits.push(pad2(p.m) + '.' + pad2(p.d));
    if (l && l.book) bits.push(str(l.book));
    if (l && l.title) bits.push(str(l.title));
    base = bits.join(' ').replace(PDF_BAD, ' ').replace(/\s+/g, ' ').replace(/^\s+|\s+$/g, '');
    if (clen(base) > 46) {
      cut = left(base, 47);
      sp = cut.lastIndexOf(' ');
      base = (sp > 12 ? cut.slice(0, sp) : left(base, 46)).replace(/[\s.]+$/, '');
    }
    return base + ' 필기.pdf';
  }
  /* 여는 길: 카카오톡 안(두 폰 모두) · 안드로이드 = 'dl'(같은 창 · 받기) / 아이폰 · 홈 화면 앱 · PC = 'open'(새 창) */
  function pdfWay(ua) {
    ua = str(ua);
    return /KAKAOTALK/i.test(ua) || /Android/i.test(ua) ? 'dl' : 'open';
  }
  function pdfUrl(p, name, way) {
    if (!pdfOk(p)) return '';
    var u = SUPA_URL + '/storage/v1/object/public/lec-pdf/' + p;
    return way === 'dl' ? u + '?download=' + encodeURIComponent(str(name) || 'HIS 필기.pdf') : u;
  }
  /* 누른 뒤 단추 아래 한 줄(os = 'ios' · 'android' · '') · PC 는 없음 */
  function pdfNote(os, kakao) {
    if (os === 'android') return '받기 시작했어요. 다 받으면 알림이나 ‘다운로드’에서 열 수 있어요.';
    if (kakao) return '받기 시작했어요.';
    if (os === 'ios') return '열린 PDF에서 공유 단추를 누르면 ‘파일에 저장’이나 ‘프린트’를 고를 수 있어요.';
    return '';
  }
  /* PDF 쪽 수 · text = 바이트를 한 글자씩 옮긴 글
     ① 트레일러 /Root → 카탈로그 /Pages → 그 묶음의 /Count(덧붙여 고친 PDF 는 뒤에 나온 정의가 이김)
     ② 없으면 /Parent 없는 맨 위 «/Type /Pages» 의 /Count(마지막 것)
     ③ 그래도 없으면 «/Type /Page» 셈 — 쪽 나무 밖에 버려진 쪽까지 세어 많게 나올 수 있다
        (실행기가 원본 판서에서 영상 범위만 자른 «…_필기.pdf» 가 그렇다: 13쪽인데 17개)
     압축 객체(ObjStm)라 셋 다 못 읽으면 0 → 화면은 쪽 칸을 뺌 */
  function pdfPages(text) {
    var t = str(text), re = /(\d+)\s+\d+\s+obj\b/g, objs = {}, top = 0, last = '', m, end, st, body, c, all, rr;
    while ((m = re.exec(t))) {
      end = t.indexOf('endobj', re.lastIndex);
      if (end < 0) end = t.length;
      st = t.indexOf('stream', re.lastIndex);
      body = t.slice(re.lastIndex, st >= 0 && st < end ? st : end);
      objs[m[1]] = body;
      if (/\/Type\s*\/Pages(?![A-Za-z])/.test(body) && !/\/Parent(?![A-Za-z])/.test(body) && (c = /\/Count\s+(\d+)/.exec(body))) top = +c[1];
      re.lastIndex = end;
    }
    rr = /\/Root\s+(\d+)\s+\d+\s+R/g;
    while ((m = rr.exec(t))) last = m[1];
    m = last && has(objs, last) ? /\/Pages\s+(\d+)\s+\d+\s+R/.exec(objs[last]) : null;
    c = m && has(objs, m[1]) ? /\/Count\s+(\d+)/.exec(objs[m[1]]) : null;
    if (c && +c[1] > 0) return +c[1];
    if (top > 0) return top;
    all = t.match(/\/Type\s*\/Page(?![A-Za-z])/g);
    return all ? all.length : 0;
  }
  /* 서랍 코랄 줄(막지 않음): 파일 이름의 날짜가 수업일과 안 맞으면 한 줄 · 아니면 ''
     ① 실행기 이름 «YYYY-MM-DD(요일) …_필기.pdf»(영상 날짜): 수업일 가운데 같은 날이 없으면
     ② 삼성 노트 이름 «…_YYMMDD_…»(내보낸 날): 어느 수업일보다도 앞이거나 3일 넘게 뒤면
     days = 수업일 하나('YYYY-MM-DD') 또는 여럿(배열 · 앞의 것이 글에 나옴) */
  function pdfStamp(fileName, days) {
    var nm = str(fileName), ds = isArr(days) ? days : [days], ps = [], first = '', i, p, m, a, b, g, lead;
    for (i = 0; i < ds.length; i += 1) {
      p = ds[i] ? dayParts(ds[i]) : null;
      if (p) { ps.push(p); if (!first) first = ds[i]; }
    }
    if (!ps.length) return '';
    m = /^(\d{4})-(\d{1,2})-(\d{1,2})(?!\d)/.exec(nm);
    lead = !!m;
    if (m) a = { y: +m[1], m: +m[2], d: +m[3] };
    else {
      m = /_(\d{2})(\d{2})(\d{2})(?=_|\.pdf$|$)/i.exec(nm);
      if (!m) return '';
      a = { y: 2000 + +m[1], m: +m[2], d: +m[3] };
    }
    if (a.m < 1 || a.m > 12 || a.d < 1 || a.d > 31) return '';
    b = Date.UTC(a.y, a.m - 1, a.d);
    if (new Date(b).getUTCDate() !== a.d) return '';
    for (i = 0; i < ps.length; i += 1) {
      g = Math.round((b - Date.UTC(ps[i].y, ps[i].m - 1, ps[i].d)) / DAY);
      if (lead ? g === 0 : (g >= 0 && g <= 3)) return '';
    }
    return '이 PDF 는 ' + a.m + '.' + a.d + (lead ? ' 수업 영상에서 만든 것이에요' : '에 내보낸 것이에요') + ' · 수업일 ' + fmtDay(first) + ' 필기가 맞는지 봐 주세요';
  }
  /* 3342000 → '3.2MB' · 51200 → '50KB' */
  function fmtBytes(n) {
    n = +n;
    if (!isFinite(n) || n < 0) return '';
    if (n < 1024 * 1024) return Math.max(1, Math.round(n / 1024)) + 'KB';
    return (Math.round(n / 104857.6) / 10) + 'MB';
  }

  var Lec = {
    SUPA_URL: SUPA_URL,
    SUPA_KEY: SUPA_KEY,
    DEMO: qflag('demo'),
    TEST: qflag('t'),
    FAKE: qflag('fake'),
    LS: { key: 'lec-key', pend: 'lec-pend', sess: 'lec-sess', rate: 'lec-rate' },
    DONE: 90,
    MAX_BITS: 2160,
    MAX_DUR: 21600,
    CONSENT_VER: CONSENT_VER,
    MEMO_CHIPS: MEMO_CHIPS,
    srv: 0,     /* F1(11-21) 서버 판(이번 실행 lec_home 답의 srv · 없으면 0) */
    homeN: 0,   /* 이번 실행에서 받은 lec_home 답 수 */
    cdl: null,  /* cdl-1(12-01) 본 횟수 · 목표 서버: null = 아직 모름 · true = 새 서버 · false = 옛 서버(이 쪽이 열려 있는 동안만 · 저장 안 함) */

    rpc: rpc,
    netMsg: netMsg,   /* F6(11-21) 실패 글: 끊김 / 서버 */
    login: login,
    invTake: invTake,
    home: home,
    afterHome: afterHome,
    consent: consent,
    beat: beat,
    rateOf: rateOf,
    qna: qna,
    ask: ask,
    qdel: qdel,
    logout: logout,
    att: att,
    paper: paper,
    pdf: pdf,

    nows: nows,
    norm: norm,
    skey: skey,
    mask: mask,
    truthy: truthy,
    rosterFrom: rosterFrom,
    pinsOf: pinsOf,
    jtext: jtext,
    btrim: btrim,
    clen: clen,
    left: left,

    now: now,
    ts: ts,
    isoDay: isoDay,
    fmtDay: fmtDay,
    fmtDur: fmtDur,
    fmtMin: fmtMin,
    fmtWhen: fmtWhen,

    bmLen: bmLen,
    bmOr: bmOr,
    bmCount: bmCount,
    bmPct: bmPct,
    bucketLen: bucketLen,
    bmFromSecs: bmFromSecs,
    addSpan: addSpan,
    bmRange: bmRange,

    chapterAt: chapterAt,
    chapterRanges: chapterRanges,
    chapterNo: chapterNo,
    chapterTag: chapterTag,
    sceneLabel: sceneLabel,
    chapterSeen: chapterSeen,
    nextNo: nextNo,

    fmtMD: fmtMD,
    callName: callName,
    josaNeun: josaNeun,
    parentMsg: parentMsg,
    lockMsg: lockMsg,
    ytErr: ytErr,
    recOf: recOf,
    wasNone: wasNone,
    qState: qState,
    untilNote: untilNote,

    ytId: ytId,
    ytThumb: ytThumb,
    parseRunner: parseRunner,
    parseOnline: parseOnline,
    noLabel: noLabel,
    noKey: noKey,
    noFullKey: noFullKey,
    wbDiff: wbDiff,
    paperItems: paperItems,
    paperMap: paperMap,
    paperTag: paperTag,
    paperLine: paperLine,
    canStop: canStop,
    stopText: stopText,
    stopTo: stopTo,
    examStop: examStop,
    paperNotice: paperNotice,
    paperMatch: paperMatch,
    pdfOk: pdfOk,
    pdfMap: pdfMap,
    pdfName: pdfName,
    pdfWay: pdfWay,
    pdfUrl: pdfUrl,
    pdfNote: pdfNote,
    pdfPages: pdfPages,
    pdfStamp: pdfStamp,
    fmtBytes: fmtBytes,
    classTime: classTime,
    pickClass: pickClass,
    hmMin: hmMin,
    loadYT: loadYT,
    devName: devName,
    uuid: uuid,
    hex64: hex64,
    lsGet: lsGet,
    lsSet: lsSet,
    lsDel: lsDel,
    esc: esc
  };

  w.Lec = Lec;
})(window);

/* ======================================================= C2 (11-16) 학교 시험 D-day · 시험 범위 영상
   - 히즈북스 앱(index.html)의 학교 시험 일정 함수를 ES5 로 옮김: _examNorm · _examCalc · _schoolKeyRaw · _schoolDispRaw ·
     _stuSchool · _gradeFromClass · _stuGradeRaw(같은 값을 줌 · _check/class_c2test.js 가 앱 소스를 꺼내 견줌)
     앱의 today() 는 'YYYY.MM.DD' · 여기서는 오늘을 인자로 받음('YYYY-MM-DD' 도 됨 · 없으면 서울 오늘)
   - 학교 시험 일정은 선생님 화면만 읽음(app_state 의 main · pt-etc 줄에서 examSchool · examSchoolG 만) → examMerge 로 앱처럼 합침
     (두 줄을 다 읽었을 때만 값을 줌 · 한 줄만 읽힌 화면은 범위 띠 · 조용히 맞추기를 하지 않음)
   - 시험 고르기 = 앱 _examRecFor 와 같음: 학년 예외(examSchoolG «학교|학년»)가 D-20 안 · 켬(on) · 시험 중일 때만 먼저 →
     학교 일정 → 학년 예외(앞에서 못 쓴 것)
   - RNG_VER = 시험 이름(examName) · 학교 키 · 시험 고르기 · 묶기 규칙의 판 · 규칙을 바꾸면 올림 → 서버는 더 낮은 판 화면의 고침을 받지 않음
   - 범위 줄 = 학교 · 학년 · 시험(term = 학년도-학기-종류) 하나 · 받는 학생 = 명단 학생 id(같은 id 를 두 학생이 쓰면 학생 열쇠)
   - 서버 함수: lec_range_me(학생) · lec_range_staff · lec_range_save · lec_range_sync(선생님) — class-setup.sql C2 절
     서버에 아직 없으면(옛 SQL · 404 · PGRST202) 조용히 넘어감 · 감싼 함수는 모두 실패해도 거절하지 않고 값으로 돌려줌
   - D2(11-19 · CLAUDE.md §8-234) 학생 홈 시험 카드 = 히즈북스 D-day 목록(_examDdayList)과 같은 셈: examList(학교 시험 · 모의고사 · 수능 ·
     반 D-day · 3개까지) · examMine = 그 첫째 · 앱 _natMap · _natG · _natLabel · _hsGrade · _natFor 를 옮김(class_c2test.js 가 앱과 견줌) */
(function (w) {
  'use strict';

  var Lec = w.Lec;
  if (!Lec) return;
  var DAY = 86400000;

  function isArr(v) { return Object.prototype.toString.call(v) === '[object Array]'; }
  function has(o, k) { return Object.prototype.hasOwnProperty.call(o, k); }
  function str(v) { return v == null ? '' : String(v); }
  function isObj(v) { return !!v && typeof v === 'object' && !isArr(v); }
  function pad2(n) { return (n < 10 ? '0' : '') + n; }
  function cmpS(a, b) { a = str(a); b = str(b); return a < b ? -1 : (a > b ? 1 : 0); }

  /* ------------------------------------------------ 앱 함수 옮김(글자 그대로의 규칙) */

  /* 앱 _examNorm: 여러 꼴의 날짜 글자 → 'YYYY.MM.DD' · 아니면 null */
  function examNorm(rawD) {
    try {
      var pz = String(rawD || '').trim().split(/[^0-9]+/).filter(function (x) { return x.length > 0; });
      var py9, pm9, pd9, t9;
      if (pz.length === 1 && pz[0].length === 8) {
        py9 = pz[0].slice(0, 4); pm9 = pz[0].slice(4, 6); pd9 = pz[0].slice(6, 8);
      } else if (pz.length === 3 && pz[0].length === 4 && pz[1].length <= 2 && pz[2].length <= 2) {
        py9 = pz[0]; pm9 = ('0' + pz[1]).slice(-2); pd9 = ('0' + pz[2]).slice(-2);
      } else {
        return null;
      }
      if (!(+pm9 >= 1 && +pm9 <= 12 && +pd9 >= 1 && +pd9 <= 31)) return null;
      if (!(+py9 >= 2000 && +py9 <= 2100)) return null;
      t9 = new Date(+py9, +pm9 - 1, +pd9);
      if (t9.getFullYear() !== +py9 || (t9.getMonth() + 1) !== +pm9 || t9.getDate() !== +pd9) return null;
      return py9 + '.' + pm9 + '.' + pd9;
    } catch (e) { return null; }
  }

  /* 오늘('YYYY.MM.DD' · 'YYYY-MM-DD' · 없으면 서울 오늘) → 'YYYY.MM.DD' */
  function tdDot(today) { return examNorm(today == null ? Lec.isoDay() : today); }

  /* 앱 _examCalc(v, force) · 앱의 this.today() 대신 today 인자 */
  function examCalc(v, today, force) {
    try {
      if (!v || v.del || !v.date) return null;
      var d = examNorm(v.date);
      if (!d) return null;
      var d2 = (examNorm(v.end) || d);
      if (d2 < d) d2 = d;
      var td = tdDot(today);
      if (!td) return null;
      if (d2 < td) return null;
      var lb = ((v.label || '').trim() || '학교 시험');
      var dtx = (function () {
        try {
          var q9 = String(d).split('.');
          var o9 = new Date(+q9[0], +q9[1] - 1, +q9[2]);
          return ((+q9[1]) + '월 ' + (+q9[2]) + '일(' + '일월화수목금토'.charAt(o9.getDay()) + ')');
        } catch (e9) { return ''; }
      })();
      if (td >= d) {
        return { label: lb, date: d, end: d2, n: 0, during: true, sub: dtx, val: '시험 중', badge: (lb + ' 시험 중') };
      }
      var p1 = d.split('.');
      var p2 = td.split('.');
      var n = Math.round((new Date(+p1[0], +p1[1] - 1, +p1[2]) - new Date(+p2[0], +p2[1] - 1, +p2[2])) / 86400000);
      var armed = !!v.on;
      if (!armed && !force && n > 20) return null;
      return {
        label: lb, date: d, end: d2, n: n, during: false, armed: armed, sub: dtx,
        val: (n === 0 ? 'D-DAY' : ('D-' + n)), badge: (lb + ' ' + (n === 0 ? 'D-DAY' : ('D-' + n)))
      };
    } catch (e) { return null; }
  }

  /* 앱 _schoolKey(_schoolKeyRaw): 띄어쓰기 빼고 «고등학교 → 고» 줄임 · 끝의 숫자 · 학년 · 반 떼기 */
  function schoolKey(s) {
    var k9 = String(s || '');
    if (!k9) return '';
    try {
      var x = String(k9 || '').split(' ').join('');
      if (!x) return '';
      x = x.split('여자고등학교').join('여고').split('여자중학교').join('여중')
        .split('고등학교').join('고').split('중학교').join('중').split('초등학교').join('초');
      var g9 = true, ch, pv, ok9, i9, c9;
      while (g9 && x.length > 1) {
        g9 = false;
        ch = x.charAt(x.length - 1);
        if ((ch >= '0' && ch <= '9') || ch === '-' || ch === '.' || ch === '/' || ch === ',' || ch === '(' || ch === ')' || ch === '[' || ch === ']') {
          x = x.slice(0, -1); g9 = true; continue;
        }
        if (x.length > 2 && x.slice(-2) === '학년') { x = x.slice(0, -2); g9 = true; continue; }
        if (x.length > 2 && ch === '년') {
          pv = x.charAt(x.length - 2);
          if (pv >= '0' && pv <= '9') { x = x.slice(0, -1); g9 = true; continue; }
        }
        if (x.length > 2 && ch === '반') {
          pv = x.charAt(x.length - 2);
          if (pv >= '0' && pv <= '9') { x = x.slice(0, -1); g9 = true; continue; }
          if (x.length > 3 && pv >= '가' && pv <= '하') { x = x.slice(0, -2); g9 = true; continue; }
        }
      }
      ok9 = false;
      for (i9 = 0; i9 < x.length; i9++) {
        c9 = x.charAt(i9);
        if ((c9 >= '가' && c9 <= '힣') || (c9 >= 'A' && c9 <= 'Z') || (c9 >= 'a' && c9 <= 'z')) { ok9 = true; break; }
      }
      if (!ok9 || x.length < 2) return '';
      return x;
    } catch (e) { return ''; }
  }

  /* 앱 _schoolDisp(_schoolDispRaw): 보이는 학교 이름(끝의 숫자 · 학년 · 반만 뗌) */
  function schoolDisp(s) {
    var k9 = String(s || '');
    if (!k9) return '';
    try {
      var x = String(k9 || '').trim();
      if (!x) return '';
      var g9 = true, ch, pv;
      while (g9 && x.length > 1) {
        g9 = false;
        ch = x.charAt(x.length - 1);
        if ((ch >= '0' && ch <= '9') || ch === '-' || ch === '.' || ch === ' ') { x = x.slice(0, -1); g9 = true; continue; }
        if (x.length > 2 && x.slice(-2) === '학년') { x = x.slice(0, -2); g9 = true; continue; }
        if (x.length > 2 && ch === '반') {
          pv = x.charAt(x.length - 2);
          if (pv >= '0' && pv <= '9') { x = x.slice(0, -1); g9 = true; continue; }
        }
      }
      return x.trim();
    } catch (e) { return String(k9 || ''); }
  }
  /* 띠 · 칩 · 서랍 머리에 쓰는 짧은 학교 이름: schoolKey 와 같은 줄임(여자고등학교 → 여고 · 고등학교 → 고 …) 뒤 schoolDisp
     ('바다고등학교' → '바다고' · '한빛여자고등학교' → '한빛여고' · '한빛여고 1학년' → '한빛여고' · 띄어쓰기는 그대로 · C2 검수 L1) */
  function schoolShort(s) {
    var x = String(s || '');
    if (!x) return '';
    x = x.split('여자고등학교').join('여고').split('여자중학교').join('여중')
      .split('고등학교').join('고').split('중학교').join('중').split('초등학교').join('초');
    return schoolDisp(x);
  }

  /* 앱 _stuSchool */
  function stuSchool(stu) {
    try { return String((stu && (stu.school || (stu.intake && stu.intake.school))) || '').trim(); } catch (e) { return ''; }
  }

  /* K1(11-18) 강의마다 볼 학교 — 서버 lec__schs · lec__sch_ok 와 같은 셈(class-setup.sql 맨 앞 K1 · CLAUDE.md 학교 칸 절)
     schMap(classes) = {학생 열쇠(skey): [학교 열쇠 · 겹침 없이 · 차례]} · 명단 거름은 rosterFrom 과 같음 · 빈 목록 = 학교 빈칸
     (같은 학생이 두 반에 다른 학교로 적히면 둘 다 · 학교 열쇠 = schoolKey(stuSchool(학생)))
     schOk(keys, sch) = 강의 칸이 비었거나(반 전체) · 학생 학교가 빈칸이거나 · 겹치면 보임(틀려도 «더 보이는» 쪽)
     schLabel(k) = 칩 · 캡슐 글: 맨 앞 «포항»은 남는 글이 3자 이상일 때만 뗌(포항대동고 → 대동고 · 포항고 · 포항여고는 그대로) */
  function schMap(classes) {
    var out = {}, i, j, c, studs, s, rid, nn, sk, k;
    if (!isArr(classes)) return out;
    for (i = 0; i < classes.length; i += 1) {
      c = classes[i];
      studs = isObj(c) && isArr(c.students) ? c.students : [];
      for (j = 0; j < studs.length; j += 1) {
        s = studs[j];
        if (!isObj(s)) continue;
        rid = Lec.jtext(s.id);
        if (rid === null || rid === '') continue;
        nn = Lec.norm(Lec.jtext(s.name));
        if (nn === '') continue;
        if (Lec.truthy(s.withdrawn) || Lec.truthy(s.pending)) continue;
        sk = rid + '|' + nn;
        if (!has(out, sk)) out[sk] = [];
        k = schoolKey(stuSchool(s));
        if (k && out[sk].indexOf(k) < 0) out[sk].push(k);
      }
    }
    for (sk in out) { if (has(out, sk)) out[sk].sort(cmpS); }
    return out;
  }
  function schOk(keys, sch) {
    var i;
    if (!isArr(keys) || !keys.length || !isArr(sch) || !sch.length) return true;
    for (i = 0; i < keys.length; i += 1) { if (sch.indexOf(keys[i]) >= 0) return true; }
    return false;
  }
  function schLabel(k) {
    k = str(k);
    return k.indexOf('포항') === 0 && k.length - 2 >= 3 ? k.slice(2) : k;
  }

  /* 앱 _gradeFromClass: 반 이름의 H2 · M3 · E5 · «2학년» */
  function gradeFromClass(cls, school) {
    try {
      var nm = String((cls && cls.name) || '');
      if (!nm) return '';
      var k = schoolKey(school || '');
      var last = (k ? k.charAt(k.length - 1) : '');
      var m = nm.match(/([HME])\s*([1-6])/i);
      if (m) {
        var t = m[1].toUpperCase();
        var g = m[2];
        if (t === 'H' && g > '3') return '';
        if (t === 'M' && g > '3') return '';
        if (last) {
          if (t === 'H' && last !== '고') return '';
          if (t === 'M' && last !== '중') return '';
          if (t === 'E' && last !== '초') return '';
        }
        return g;
      }
      var m2 = nm.match(/([1-6])\s*학년/);
      if (m2) return m2[1];
      return '';
    } catch (e) { return ''; }
  }

  /* 앱 _stuGrade(_stuGradeRaw): 학년 칸(접수 학년) 끝 숫자 → 학교 이름 뒤 숫자 → 반 이름 */
  function stuGrade(stu, cls) {
    try {
      var r = String((stu && (stu.grade || (stu.intake && stu.intake.grade))) || '');
      var out = '', i, ch;
      for (i = r.length - 1; i >= 0; i--) {
        ch = r.charAt(i);
        if (ch >= '0' && ch <= '9') { out = ch + out; } else if (out) break;
      }
      var g0 = out.slice(-1);
      if (g0) return g0;
      try {
        var raw = String(stuSchool(stu) || '');
        var disp = String(schoolDisp(raw) || '');
        var tail = ((disp && raw.indexOf(disp) === 0) ? raw.slice(disp.length) : '');
        for (i = 0; i < tail.length; i++) {
          ch = tail.charAt(i);
          if (ch >= '1' && ch <= '6') return ch;
        }
      } catch (e1) { /* 없음 */ }
      try {
        var g9 = gradeFromClass(cls, stuSchool(stu));
        if (g9) return g9;
      } catch (e2) { /* 없음 */ }
      return '';
    } catch (e) { return ''; }
  }

  /* ------------------------------------------------ 학교 시험 일정 합치기 · 고르기 */

  /* 앱 mergeAppData 의 examSchool · examSchoolG 규칙: 같은 학교 칸은 시각 도장(t) 큰 쪽 · 같으면 나중 것(pt-etc) ·
     둘 다 도장이 없으면 main */
  function pickT(b, o) {
    var bt = ((b && b.t) || 0) * 1, ot = ((o && o.t) || 0) * 1;
    if (bt || ot) return (ot >= bt) ? o : b;
    return b || o;
  }
  function mapMerge(base, over) {
    var out = {}, k;
    for (k in base) { if (has(base, k)) out[k] = base[k]; }
    for (k in over) { if (has(over, k)) out[k] = has(out, k) ? pickT(out[k], over[k]) : over[k]; }
    return out;
  }
  /* 앱 _ptJoin 의 'v' 칸: pt-etc 에 없으면 main 것 · main 에 없으면 pt-etc 것 · 둘 다 있으면 칸마다 합침 */
  function joinV(mv, val) {
    if (val === undefined || val === null) return isObj(mv) ? mv : {};
    if (mv === undefined || mv === null) return isObj(val) ? val : {};
    return mapMerge(isObj(mv) ? mv : {}, isObj(val) ? val : {});
  }
  /* D2(11-19) 앱 _ptJoin 의 suneung('v' 칸 · mergeAppData 가 따로 합치지 않음): main 값이 있으면(null 아님) main · 없으면 pt-etc */
  function joinSn(mv, val) {
    if (mv !== undefined && mv !== null) return mv;
    return val === undefined ? null : val;
  }
  /* rows = [{id:'main'|'pt-etc', es: data->examSchool, eg: data->examSchoolG, nat: data->examNat, sn: data->suneung, dd: data->examDday}]
     → {es, eg, nat, sn, dd} · 두 줄을 다 읽었을 때만 합침 · 한 줄이라도 못 읽었으면 null(모름 · 조용히 맞추기를 하지 않음)
     D2: nat · dd 는 examSchool 과 같은 칸마다 합침 · sn 은 joinSn · 옛 서버(nat · sn · dd 없음) = 빈 것(학교 시험만) */
  function examMerge(rows) {
    var m = null, e = null, i;
    if (!isArr(rows)) return null;
    for (i = 0; i < rows.length; i += 1) {
      if (!isObj(rows[i])) continue;
      if (rows[i].id === 'main') m = rows[i];
      else if (rows[i].id === 'pt-etc') e = rows[i];
    }
    if (!m || !e) return null;
    return {
      es: joinV(m.es, e.es), eg: joinV(m.eg, e.eg),
      nat: joinV(m.nat, e.nat), sn: joinSn(m.sn, e.sn), dd: joinV(m.dd, e.dd)
    };
  }

  /* 날짜 글자 → 'YYYY-MM-DD'(아니면 '') */
  function isoOf(v) {
    var d = examNorm(v);
    return d ? d.split('.').join('-') : '';
  }
  function dayNum(iso) {
    var p = str(iso).split('-');
    return Math.round(Date.UTC(+p[0], +p[1] - 1, +p[2]) / DAY);
  }
  function addDays(iso, n) {
    var p = str(iso).split('-'), d = new Date(Date.UTC(+p[0], +p[1] - 1, +p[2] + n));
    return d.getUTCFullYear() + '-' + pad2(d.getUTCMonth() + 1) + '-' + pad2(d.getUTCDate());
  }
  function dayDiff(a, b) { return dayNum(a) - dayNum(b); }

  function recDays(rec) {
    var d = examNorm(rec && rec.date), d2;
    if (!d) return null;
    d2 = examNorm(rec.end) || d;
    if (d2 < d) d2 = d;
    return { d: d, d2: d2 };
  }
  function recOk(rec) { return isObj(rec) && !rec.del && !!examNorm(rec.date); }

  /* 범위 규칙 판 번호 · examName · schoolKey · examPick · examGroups 규칙을 바꾸면 올림
     (서버는 이보다 낮은 판이 보낸 날짜 · 이름 · 받는 학생 바꾸기를 받지 않음 · 옛 화면이 새 규칙 줄을 되돌리지 못하게) */
  var RNG_VER = 1;
  /* 일정 한 줄의 고친 시각(ms · 없으면 0) */
  function tOf(rec) {
    var v = isObj(rec) ? +rec.t : 0;
    return isFinite(v) && v > 0 ? Math.min(Math.floor(v), 999999999999999) : 0;
  }
  /* 학교 · 학년 묶음의 일정 시각 = 학교 일정과 학년 예외 중 늦은 것 */
  function grpT(es, eg, k, g) {
    var a = isObj(es) && has(es, k) ? tOf(es[k]) : 0;
    var b = (g && isObj(eg) && has(eg, k + '|' + g)) ? tOf(eg[k + '|' + g]) : 0;
    return Math.max(a, b);
  }

  /* 학교 key · 학년 g 의 시험 한 줄 → {src:'G'|'S', rec} · 없으면 null
     앱 _examRecFor 와 같음: 학년 예외가 배지에 뜨면(D-20 안 · 대비 시작 · 시험 중) 학년 예외
     → 학교 일정(날짜만 맞으면) → 학년 예외(날짜만 맞으면) */
  function examPick(es, eg, k, g, today) {
    var td = tdDot(today), rg = null, rs = null;
    if (!k || !td) return null;
    es = isObj(es) ? es : {};
    eg = isObj(eg) ? eg : {};
    if (g && has(eg, k + '|' + g)) rg = eg[k + '|' + g];
    if (has(es, k)) rs = es[k];
    if (recOk(rg) && examCalc(rg, td)) return { src: 'G', rec: rg };
    if (recOk(rs)) return { src: 'S', rec: rs };
    if (recOk(rg)) return { src: 'G', rec: rg };
    return null;
  }

  /* 시험 이름 → {name:'2학기 기말', term:'2026-2-기말', kind:'기말', sem:'2', year:2026}
     학년도 = 시험 해(1·2월 시험은 앞 해) · 학기를 안 적었으면 시험 달로(중간 3~6월 · 기말 5~8월 = 1학기)
     꼴을 모르면 name = 적은 이름(20자) · term = 시험 해-달-이름(40자) */
  function semOf(kind, mo) {
    if (kind === '중간') return (mo >= 3 && mo <= 6) ? '1' : '2';
    return (mo >= 5 && mo <= 8) ? '1' : '2';
  }
  function examName(label, date) {
    var d = examNorm(date), lb, s, y, mo, sy, sem = '', kind = '', m;
    if (!d) return null;
    lb = str(label).trim();
    s = Lec.nows(lb);
    y = +d.slice(0, 4);
    mo = +d.slice(5, 7);
    sy = mo <= 2 ? y - 1 : y;
    if ((m = s.match(/([12])학기(중간|기말)/))) { sem = m[1]; kind = m[2]; }
    else if ((m = s.match(/(?:^|[^0-9])[1-3]-([12])(중간|기말)/))) { sem = m[1]; kind = m[2]; }
    else if ((m = s.match(/([12])학기([12])차지필/))) { sem = m[1]; kind = m[2] === '1' ? '중간' : '기말'; }
    else if ((m = s.match(/(?:^|[^0-9])([12])차지필/))) { kind = m[1] === '1' ? '중간' : '기말'; sem = semOf(kind, mo); }
    else if ((m = s.match(/(중간|기말)/))) { kind = m[1]; sem = semOf(kind, mo); }
    if (kind) return { name: sem + '학기 ' + kind, term: sy + '-' + sem + '-' + kind, kind: kind, sem: sem, year: sy };
    return {
      name: Lec.left(lb, 20) || '학교 시험',
      term: Lec.left(y + '-' + pad2(mo) + '-' + (s || '시험'), 40),
      kind: '', sem: '', year: sy
    };
  }

  function addUniq(a, v) { if (v != null && v !== '' && a.indexOf(v) < 0) a.push(v); }
  function meets(a, b) {
    var i;
    if (!isArr(a) || !isArr(b)) return false;
    for (i = 0; i < a.length; i += 1) { if (b.indexOf(a[i]) >= 0) return true; }
    return false;
  }

  /* 반 목록 + 학교 시험 일정 → 학교 · 학년 · 시험마다 한 묶음(끝나지 않은 시험만 · 날짜 차례)
     → {groups:[{k, g, src, name, term, kind, label, exam_on, end_on, show_on, school_nm, disp, rids, cids, t}], unknown:{학교: 학년 모름 수}}
     t = 그 학교 · 학년 일정을 마지막으로 고친 시각(grpT) · disp = 띠 · 칩 · 서랍 머리의 짧은 학교 이름(schoolShort · C2 검수 L1)
     학생 거르기는 서버 명단(lec__roster)과 같음(퇴원 · 반배정 대기 · id 나 이름이 빈 학생 뺌) · 학교를 모르는 학생은 빠짐
     rids = 명단 학생 id · 같은 id 를 이름이 다른 두 학생이 쓰면 그 학생의 학생 열쇠(rid|맞춘 이름) */
  function examGroups(classes, es, eg, today) {
    var td = tdDot(today), out = { groups: [], unknown: {} };
    if (!td || !isArr(classes)) return out;
    var ro = Lec.rosterFrom(classes), cnt = {}, by = {}, order = [], unk = {}, i, j;
    for (i = 0; i < ro.length; i += 1) cnt['#' + ro[i].rid] = (cnt['#' + ro[i].rid] || 0) + 1;
    for (i = 0; i < classes.length; i += 1) {
      var c = classes[i];
      if (!isObj(c) || !isArr(c.students)) continue;
      var cid = Lec.jtext(c.id);
      for (j = 0; j < c.students.length; j += 1) {
        var s = c.students[j];
        if (!isObj(s)) continue;
        var rid = Lec.jtext(s.id);
        if (rid === null || rid === '') continue;
        var nn = Lec.norm(Lec.jtext(s.name));
        if (nn === '' || Lec.truthy(s.withdrawn) || Lec.truthy(s.pending)) continue;
        var raw = stuSchool(s), k = schoolKey(raw);
        if (!k) continue;
        var who = (cnt['#' + rid] || 0) > 1 ? rid + '|' + nn : rid;
        var g = stuGrade(s, c);
        if (!/^[1-6]$/.test(g)) {   /* 앱은 학년 칸 끝 숫자를 그대로 씀('0' · '7' 도) · 범위는 1~6학년만 */
          if (!has(unk, k)) unk[k] = [];
          addUniq(unk[k], rid + '|' + nn);
          continue;
        }
        var pk = examPick(es, eg, k, g, td);
        if (!pk) continue;
        var x = recDays(pk.rec);
        if (x.d2 < td) continue;
        var nm = examName(pk.rec.label, x.d);
        var gk = k + '|' + g + '|' + nm.term;
        if (!has(by, gk)) {
          var exi = x.d.split('.').join('-');
          var snm = typeof pk.rec.name === 'string' && pk.rec.name.trim() ? pk.rec.name.trim() : (schoolDisp(raw) || k);
          by[gk] = {
            k: k, g: g, src: pk.src, name: nm.name, term: nm.term, kind: nm.kind, label: str(pk.rec.label).trim(),
            exam_on: exi, end_on: x.d2.split('.').join('-'), show_on: addDays(exi, -20),
            school_nm: Lec.left(snm, 40), disp: Lec.left(schoolShort(snm) || k, 40), rids: [], cids: [], t: grpT(es, eg, k, g),
            on: !!pk.rec.on   /* D1(11-19): 히즈북스 D-day 켬 = 학생 화면에 날짜 없이 보임(관리 화면 안내 글만 씀 · 묶기 규칙 그대로) */
          };
          order.push(gk);
        }
        addUniq(by[gk].rids, who);
        addUniq(by[gk].cids, cid);
      }
    }
    for (i = 0; i < order.length; i += 1) {
      out.groups.push(by[order[i]]);
      by[order[i]].rids.sort(cmpS);
      by[order[i]].cids.sort(cmpS);
    }
    out.groups.sort(function (a, b) { return cmpS(a.exam_on, b.exam_on) || cmpS(a.k, b.k) || cmpS(a.g, b.g) || cmpS(a.term, b.term); });
    /* 학년 모름은 시험이 있는 학교만(학교 일정이 끝나지 않았거나 그 학교 묶음이 있을 때) */
    for (var uk in unk) {
      if (!has(unk, uk)) continue;
      var live = false, pk2 = examPick(es, eg, uk, '', td);
      if (pk2 && recDays(pk2.rec).d2 >= td) live = true;
      for (i = 0; i < out.groups.length && !live; i += 1) { if (out.groups[i].k === uk) live = true; }
      if (live) out.unknown[uk] = unk[uk].length;
    }
    return out;
  }

  /* ------------------------------------------------ D2(11-19) 히즈북스 D-day 목록(_examDdayList) 옮김
     원장님(11-19) «모의고사나 직접 넣은 D-day도 들어가도록 해 히즈북스랑 똑같이» · 앱 함수를 글자 그대로 옮기고 앱 this.today() 대신 td 인자 */

  /* 앱 _natMap: examNat(합친 것) + 수능(examNat.csat 가 없을 때만 옛 suneung 칸으로 · 3학년) */
  function natMap(nat, sn) {
    var m = {}, k, s9;
    try {
      if (isObj(nat)) { for (k in nat) { if (has(nat, k)) m[k] = nat[k]; } }
      if (!m.csat) {
        s9 = sn || {};
        if (!s9.del && (s9.date || s9.on)) m.csat = { label: '대학수학능력시험', date: (s9.date || ''), on: (s9.on ? 1 : 0), g: '3', t: (s9.t || 0) };
      }
      return m;
    } catch (e) { return {}; }
  }
  /* 앱 _natG: 모의고사를 보는 학년(수능 = 3학년만 · 빈 칸이면 1~3학년) */
  function natG(rec, key) {
    try {
      if (key === 'csat') return ['3'];
      var g = String((rec && rec.g) || '1,2,3').split(',').filter(function (x) { return (x === '1' || x === '2' || x === '3'); });
      return (g.length ? g : ['1', '2', '3']);
    } catch (e) { return ['1', '2', '3']; }
  }
  /* 앱 _natLabel: 수능 = «대학수학능력시험» · 적은 이름 · 없으면 «N월 모의고사» */
  function natLabel(rec, key) {
    try {
      if (key === 'csat') return '대학수학능력시험';
      var l = String((rec && rec.label) || '').trim();
      if (l) return l;
      var d = examNorm(rec && rec.date);
      if (d) return (parseInt(d.split('.')[1], 10) + '월 모의고사');
      return '모의고사';
    } catch (e) { return '모의고사'; }
  }
  /* 앱 _hsGrade: 고등학교 학생의 학년('1'~'3') · 아니면 '' */
  function hsGrade(stu, cls) {
    try {
      var k = schoolKey(stuSchool(stu));
      if (!k || k.charAt(k.length - 1) !== '고') return '';
      var g = String(stuGrade(stu, cls) || '');
      return ((g === '1' || g === '2' || g === '3') ? g : '');
    } catch (e) { return ''; }
  }
  function cp(o, add) {
    var out = {}, k;
    if (o && typeof o === 'object') { for (k in o) { if (has(o, k)) out[k] = o[k]; } }
    for (k in add) { if (has(add, k)) out[k] = add[k]; }
    return out;
  }
  /* 앱 _natFor: 내 학년이 보는 모의고사 · 수능 → [셈 + nat] */
  function natFor(nm, stu, cls, td) {
    var out = [];
    try {
      var g = hsGrade(stu, cls);
      if (!g) return [];
      Object.keys(nm).forEach(function (k) {
        var r = nm[k];
        if (!r || r.del || !examNorm(r.date)) return;
        if (natG(r, k).indexOf(g) < 0) return;
        var c = examCalc(cp(r, { label: natLabel(r, k) }), td);
        if (c) out.push({ c: c, src: 'nat', nat: k, g: g, rec: r });
      });
      return out;
    } catch (e) { return []; }
  }
  function ddSort(u) {   /* 앱과 같음: 시험 중 먼저 · 가까운 것(같으면 넣은 차례 · 안정 정렬) */
    var i;
    for (i = 0; i < u.length; i += 1) u[i].ix = i;
    u.sort(function (a, b) { return ((a.c.during ? 0 : 1) - (b.c.during ? 0 : 1)) || (a.c.n - b.c.n) || (a.ix - b.ix); });
    return u;
  }
  function ddUniq(out) {   /* 앱과 같음: 같은 이름 · 날짜는 한 번(앞의 것) */
    var seen = {}, u = [], i, kk;
    for (i = 0; i < out.length; i += 1) {
      kk = '#' + out[i].c.label + '|' + out[i].c.date;
      if (seen[kk]) continue;
      seen[kk] = 1;
      u.push(out[i]);
    }
    return u;
  }
  /* 앱 _examDdayListRaw(반 하나): 학교 시험(학년 예외가 보이면 그것 · 아니면 학교 일정) + 모의고사 · 수능 + (둘 다 없으면) 반 D-day
     → 같은 이름 · 날짜 한 번 → 시험 중 먼저 · 가까운 차례 → 3개까지 */
  function ddOne(m, o, td) {
    var out = [], sch = null, stu, cls, k, g, rg, rec, cg, cc, lg, cid;
    stu = { grade: o.g, school: o.s, intake: { grade: o.ig, school: o.is } };
    cid = (o.cid === undefined || o.cid === null) ? null : String(o.cid);
    cls = { id: cid, name: o.cn };
    k = schoolKey(stuSchool(stu));
    if (k) {
      try {
        g = stuGrade(stu, cls);
        if (g) {
          rg = has(m.eg, k + '|' + g) ? m.eg[k + '|' + g] : undefined;
          if (rg && !rg.del && examNorm(rg.date)) { cg = examCalc(rg, td); if (cg) sch = { c: cg, src: 'school', pick: 'G', k: k, g: g, rec: rg }; }
        }
      } catch (e0) { /* 앱과 같음 */ }
      if (!sch) {
        rec = has(m.es, k) ? m.es[k] : undefined;
        if (rec && !rec.del && examNorm(rec.date)) { cc = examCalc(rec, td); if (cc) sch = { c: cc, src: 'school', pick: 'S', k: k, g: g || '', rec: rec }; }
      }
    }
    if (sch) out.push(sch);
    natFor(natMap(m.nat, m.sn), stu, cls, td).forEach(function (x) { out.push(x); });
    if (!out.length && cid !== null && has(m.dd, cid)) {
      lg = examCalc(m.dd[cid], td);
      if (lg) out.push({ c: lg, src: 'class', rec: m.dd[cid] });
    }
    out.forEach(function (x) { x.cid = cid; });
    return ddSort(ddUniq(out)).slice(0, 3);
  }
  /* 목록 한 칸(화면 · 관리 화면이 씀) · label = 앱 D-day 글(학교 시험 = 적은 이름 · 없으면 «학교 시험» · 모의고사 = _natLabel · 반 = 적은 이름) ·
     name = 카드 이름(학교 시험 = examName 의 «2학기 기말» 꼴 · 모의고사 · 수능 · 반 D-day = label · 20자) */
  function ddItem(x) {
    var nm = x.src === 'school' ? examName(x.rec.label, x.c.date) : null;
    return {
      src: x.src, k: x.k || '', g: x.g || '', pick: x.pick || null, nat: x.nat || null, cid: x.cid,
      on: !!(x.rec && x.rec.on), name: nm ? nm.name : Lec.left(x.c.label, 20), label: x.c.label,
      exam_on: x.c.date.split('.').join('-'), end_on: x.c.end.split('.').join('-'), n: x.c.n, during: !!x.c.during
    };
  }
  /* m = examMerge 결과 · me = 내 반 줄 [{g, ig, s, is, cn, cid}](반마다 앱 목록 → 합쳐 같은 이름 · 날짜 한 번 · 같은 차례 · 3개까지)
     → [{src:'school'|'nat'|'class', k, g, pick:'S'|'G'|null, nat, cid, on, name, label, exam_on, end_on, n, during}](날짜 'YYYY-MM-DD') */
  function examListOf(m, me, today) {
    var td = tdDot(today), all = [], i;
    if (!td || !isObj(m) || !isArr(me)) return [];
    m = { es: isObj(m.es) ? m.es : {}, eg: isObj(m.eg) ? m.eg : {}, nat: m.nat, sn: m.sn, dd: isObj(m.dd) ? m.dd : {} };
    for (i = 0; i < me.length; i += 1) {
      if (!isObj(me[i])) continue;
      all = all.concat(ddOne(m, me[i], td));
    }
    return ddSort(ddUniq(all)).slice(0, 3).map(ddItem);
  }
  /* 학생 홈 시험 카드의 시험 목록 = 히즈북스 D-day 목록(_examDdayList)과 같은 셈(3개까지)
     sched = 서버 lec_range_me 의 sched {rows:[{id:'main', es, eg, nat, sn, dd}, {id:'pt-etc', …}], me:[{g, ig, s, is, cn, cid}]}
     없음 · 옛 서버(sched 없음) · 두 줄 못 읽음 = [] · D1 서버(nat · sn · dd · cid 없음) = 학교 시험만 */
  function examList(sched, today) {
    var m;
    if (!tdDot(today) || !isObj(sched) || !isArr(sched.me)) return [];
    m = examMerge(sched.rows);
    if (!m) return [];
    return examListOf(m, sched.me, today);
  }
  /* D1 이름 그대로: 목록의 첫째(시험 중 먼저 · 가까운 것) · 없으면 null
     칸 = {k, g, src, on, name, label, exam_on, end_on, n, during} + pick · nat · cid(src 는 D2 부터 'school'|'nat'|'class' · 학교 시험의 S/G = pick) */
  function examMine(sched, today) {
    var l = examList(sched, today);
    return l.length ? l[0] : null;
  }
  /* GM1(12-23) «막 끝난 시험»: 끝난 다음 날부터 7일 동안 그 시험 한 칸(examList 의 칸 그대로) · 학교 시험 · 반 D-day 만(모의고사 · 수능 없음) · 없으면 null
     서버 값(sched)에는 끝난 시험의 날짜가 남아 있음 → k 일 전의 목록에서 그날 끝나는 시험을 찾음(가까운 날부터 · 같은 날이면 학교 시험 먼저) */
  function examJust(sched, today) {
    var td = isoOf(today == null ? Lec.isoDay() : today), k, i, l, d, hit;
    if (!td) return null;
    for (k = 1; k <= 7; k += 1) {
      d = addDays(td, -k);
      l = examList(sched, d);
      for (hit = null, i = 0; i < l.length; i += 1) {
        if (l[i].end_on !== d || (l[i].src !== 'school' && l[i].src !== 'class')) continue;
        if (!hit || (hit.src !== 'school' && l[i].src === 'school')) hit = l[i];
      }
      if (hit) return hit;
    }
    return null;
  }
  /* 관리 화면용: 반 목록에서 학생 열쇠(rid|맞춘 이름)의 반 줄(서버 lec__sched 의 me 와 같은 거름 · 같은 꼴) */
  function examSeats(classes, skey) {
    var out = [], i, j, c, s, rid, nn;
    if (!isArr(classes)) return out;
    for (i = 0; i < classes.length; i += 1) {
      c = classes[i];
      if (!isObj(c) || !isArr(c.students)) continue;
      for (j = 0; j < c.students.length; j += 1) {
        s = c.students[j];
        if (!isObj(s)) continue;
        rid = Lec.jtext(s.id);
        if (rid === null || rid === '') continue;
        nn = Lec.norm(Lec.jtext(s.name));
        if (nn === '' || Lec.truthy(s.withdrawn) || Lec.truthy(s.pending)) continue;
        if (rid + '|' + nn !== skey) continue;
        out.push({
          g: s.grade === undefined ? null : s.grade, ig: isObj(s.intake) && s.intake.grade !== undefined ? s.intake.grade : null,
          s: s.school === undefined ? null : s.school, is: isObj(s.intake) && s.intake.school !== undefined ? s.intake.school : null,
          cn: c.name === undefined ? null : c.name, cid: c.id === undefined ? null : c.id
        });
      }
    }
    return out;
  }

  /* 강의의 수업일(가장 늦은 수업일 · 없으면 올린 날) */
  function lecDay(l) {
    var best = '', a = [l.lesson_on].concat(isArr(l.lesson_more) ? l.lesson_more : []), i;
    for (i = 0; i < a.length; i += 1) {
      if (typeof a[i] === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(a[i]) && a[i] > best) best = a[i];
    }
    if (!best && typeof l.posted_on === 'string') best = l.posted_on.slice(0, 10);
    return best;
  }

  /* 범위 고르기 후보: 그 묶음 반의 강의(전체 강의 포함 · 숨김 · 공개 끝 뺌) · 수업일 늦은 차례
     → [{id, title, book, day, all, near, checked, until, at}]
     near = 수업일이 시험 첫날 70일 전 ~ 시험 끝 날 전(endOn 을 주면) · checked = near 이면서 «모든 반»이 아님(처음부터 체크 · C2 검수 L7)
     until = 공개 끝 날(없으면 null · 서랍의 «MM.DD까지») · at = 올린 시각(created_at · 저장 뒤 올린 강의 고르기 · M1)
     row = 저장한 줄(주면 · M2): 공개 끝이 지난 강의도 줄의 시험 끝 날까지(그날 포함)는 남김 — 줄에 든 강의이거나 저장 뒤 올라온
     처음부터 체크 강의(M1 · 서버 lec__ext_to 와 같은 뜻) · 남긴 것은 ext = true(서버가 학생에게 시험 끝 날까지 보여 주는 강의)
     sk = 묶음의 학교 열쇠(주면 · K1 11-18): 볼 학교를 골라 그 학교가 빠진 강의는 후보에서 뺌(그 학교 학생에게 안 보이는 강의 · 서버 M1 과 같은 뜻) */
  function rngCands(lectures, cids, examOn, today, endOn, row, sk) {
    var td = isoOf(today == null ? Lec.isoDay() : today), ex = isoOf(examOn), en = isoOf(endOn), from = ex ? addDays(ex, -70) : '',
      out = [], i, l, ids, all, day, near, ext, keep = {}, rex = '', ren = '', st = NaN, at;
    if (!isArr(lectures)) return out;
    cids = isArr(cids) ? cids : [];
    if (isObj(row) && isArr(row.lecture_ids)) {
      for (i = 0; i < row.lecture_ids.length; i += 1) keep[row.lecture_ids[i]] = 1;
      rex = isoOf(row.exam_on) || ex;
      ren = isoOf(row.end_on) || en || rex;
      st = Lec.ts(row.saved_at);
    }
    for (i = 0; i < lectures.length; i += 1) {
      l = lectures[i];
      if (!isObj(l) || l.hidden || !l.id) continue;
      ids = isArr(l.class_ids) ? l.class_ids : [];
      all = ids.indexOf('*') >= 0;
      if (!all && !meets(ids, cids)) continue;
      if (sk && !schOk(l.school_keys, [str(sk)])) continue;
      day = lecDay(l);
      near = !!(ex && day && day >= from && (!en || day < en));
      ext = false;
      if (l.until != null && td && td > str(l.until)) {
        at = Lec.ts(l.created_at);
        if (!(ren && td <= ren && (has(keep, l.id) ||
            (!all && rex && day && day >= addDays(rex, -70) && day < ren && isFinite(st) && isFinite(at) && at > st)))) continue;
        ext = true;
      }
      out.push({ id: l.id, title: str(l.title), book: str(l.book), day: day, all: all, near: near, checked: near && !all,
        until: isoOf(l.until) || null, at: l.created_at == null ? null : l.created_at, ext: ext });
    }
    out.sort(function (a, b) {
      var ta = Lec.ts(a.at), tb = Lec.ts(b.at);
      ta = isFinite(ta) ? ta : 0; tb = isFinite(tb) ? tb : 0;
      return cmpS(b.day, a.day) || (tb - ta) || cmpS(a.id, b.id);
    });
    return out;
  }
  /* 서랍이 처음 고른 강의(사람이 켜고 끈 것은 그 위에 얹음 · C2 검수 M1 · L6)
     저장한 줄이 없으면 처음부터 체크(checked) 강의 · 있으면 줄의 강의 + 저장 뒤 올라온 처음부터 체크 강의(created_at > saved_at)
     → {강의 id: true} */
  function rngBase(cands, row) {
    var sel = {}, i, c, st;
    cands = isArr(cands) ? cands : [];
    if (isObj(row) && isArr(row.lecture_ids)) {
      for (i = 0; i < row.lecture_ids.length; i += 1) sel[row.lecture_ids[i]] = true;
      st = Lec.ts(row.saved_at);
      for (i = 0; i < cands.length; i += 1) {
        c = cands[i];
        if (c.checked && isFinite(st) && isFinite(Lec.ts(c.at)) && Lec.ts(c.at) > st) sel[c.id] = true;
      }
      return sel;
    }
    for (i = 0; i < cands.length; i += 1) { if (cands[i].checked) sel[cands[i].id] = true; }
    return sel;
  }

  function rowKey(r) { return str(r.school_key) + '|' + str(r.grade) + '|' + str(r.term); }

  /* 선생님 띠: 범위를 아직 저장하지 않은 묶음 · 시험 30일 전 ~ 시험 끝 날
     rows = lec_range_staff 의 items(배열이 아니면 서버에 함수가 없는 것 → 띠 없음) · mine = 반 id 목록(주면 그 반 학생이 든 묶음만)
     → [{g, n, during, val, text}] · 가까운 시험 먼저(시험 중 = 0 · 같은 날이면 학교 · 학년 차례 · C2 검수 M3) */
  /* 묶음 이름: 짧은 학교 이름 + 학년 + 시험(«바다고 1학년 기말» · 시험 이름을 모르면 «바다고 1학년 시험» · C2 검수 L1 · L5) */
  function rngName(g) {
    if (!isObj(g)) return '';
    var nm = str(g.kind) || (str(g.name) && str(g.name) !== '학교 시험' ? str(g.name) : '시험');
    return str(g.disp || g.school_nm || g.k) + ' ' + str(g.g) + '학년 ' + nm;
  }
  function rngBandText(g) {
    return rngName(g) + ' · 범위 고르기';
  }
  function rngBand(groups, rows, today, mine) {
    var td = isoOf(today == null ? Lec.isoDay() : today), out = [], have = {}, i, g, n, dd;
    if (!isArr(groups) || !isArr(rows) || !td) return out;
    for (i = 0; i < rows.length; i += 1) { if (isObj(rows[i])) have[rowKey(rows[i])] = 1; }
    for (i = 0; i < groups.length; i += 1) {
      g = groups[i];
      if (!isObj(g) || has(have, g.k + '|' + g.g + '|' + g.term)) continue;
      if (td > g.end_on) continue;
      n = dayDiff(g.exam_on, td);
      if (n > 30) continue;
      if (isArr(mine) && !meets(g.cids, mine)) continue;
      dd = ddayOf(g.exam_on, g.end_on, td);
      out.push({ g: g, n: dd ? dd.n : 0, during: !!(dd && dd.during), val: dd ? dd.val : '', text: rngBandText(g) });
    }
    out.sort(function (a, b) {
      return (a.n - b.n) || cmpS(a.g.exam_on, b.g.exam_on) || cmpS(a.g.k, b.g.k) || cmpS(a.g.g, b.g.g) || cmpS(a.g.term, b.g.term);
    });
    return out;
  }

  function anyExam(m) {
    var k;
    if (!isObj(m)) return false;
    for (k in m) { if (has(m, k) && recOk(m[k])) return true; }
    return false;
  }
  function sameSet(a, b) {
    var i;
    a = isArr(a) ? a : []; b = isArr(b) ? b : [];
    for (i = 0; i < a.length; i += 1) { if (b.indexOf(a[i]) < 0) return false; }
    for (i = 0; i < b.length; i += 1) { if (a.indexOf(b[i]) < 0) return false; }
    return true;
  }

  /* 조용히 맞추기: 저장한 범위 줄 중 학교 시험 일정 · 받는 학생이 바뀐 줄만 → lec_range_sync 의 p_rows
     [{id, off:true, t}(끄기) | {id, exam, end, name, rids?, t}(고치기 · 다시 켜기)] · t = 그 학교 · 학년 일정의 고친 시각(grpT)
     es · eg = examMerge 결과(main · pt-etc 두 줄을 다 읽은 것)만 넘길 것 · 하나라도 객체가 아니면 아무것도 보내지 않음
     건드리지 않는 줄: 끝난 줄 · 더 새 규칙 판(rule_ver > RNG_VER)이 맞춘 줄 · 그 학교 · 학년 일정이 이 화면에 아예 없는 줄(모름) ·
       이 화면이 본 일정이 줄이 따른 일정보다 옛것인 줄(grpT < src_t) · 날짜를 잘못 적은 채 지우지 않은 일정
     끄는 줄: 일정이 지움 표식(del)만 남은 묶음 · 같은 학교 · 학년이 다른 시험으로 바뀐 묶음
     받는 학생이 없는 묶음(그 학교 · 학년 학생이 다 빠짐 · 시험이 이미 끝남)은 날짜 · 이름만 맞춤(받는 학생은 그대로) */
  function rngSyncRows(rows, classes, es, eg, today) {
    var td = isoOf(today == null ? Lec.isoDay() : today), out = [], by = {}, gs, i, r, g, k, gr, rs, rg, t, pk, x, nm, exi, eni;
    if (!isArr(rows) || !rows.length || !td) return out;
    if (!isObj(es) || !isObj(eg)) return out;
    if (!isArr(classes) || !classes.length) return out;
    if (!anyExam(es) && !anyExam(eg)) return out;
    gs = examGroups(classes, es, eg, td).groups;
    for (i = 0; i < gs.length; i += 1) by[gs[i].k + '|' + gs[i].g + '|' + gs[i].term] = gs[i];
    for (i = 0; i < rows.length; i += 1) {
      r = rows[i];
      if (!isObj(r) || !r.id || str(r.end_on) < td) continue;
      if ((+r.rule_ver || 1) > RNG_VER) continue;
      k = str(r.school_key);
      gr = str(r.grade);
      rs = has(es, k) ? es[k] : null;
      rg = (gr && has(eg, k + '|' + gr)) ? eg[k + '|' + gr] : null;
      if (!isObj(rs) && !isObj(rg)) continue;
      t = grpT(es, eg, k, gr);
      if (t < (+r.src_t || 0)) continue;
      g = has(by, rowKey(r)) ? by[rowKey(r)] : null;
      if (g) {
        if (r.off || str(r.exam_on) !== g.exam_on || str(r.end_on) !== g.end_on || str(r.name) !== g.name || !sameSet(r.rids, g.rids)) {
          out.push({ id: r.id, exam: g.exam_on, end: g.end_on, name: g.name, rids: g.rids.slice(), t: t });
        }
        continue;
      }
      if (r.off) continue;
      pk = examPick(es, eg, k, gr, td);
      if (!pk) {
        if ((!isObj(rs) || rs.del) && (!isObj(rg) || rg.del)) out.push({ id: r.id, off: true, t: t });
        continue;
      }
      x = recDays(pk.rec);
      nm = examName(pk.rec.label, x.d);
      if (nm.term !== str(r.term)) {
        out.push({ id: r.id, off: true, t: t });
        continue;
      }
      exi = x.d.split('.').join('-');
      eni = x.d2.split('.').join('-');
      if (str(r.exam_on) !== exi || str(r.end_on) !== eni || str(r.name) !== nm.name) {
        out.push({ id: r.id, exam: exi, end: eni, name: nm.name, t: t });
      }
    }
    return out;
  }

  /* ------------------------------------------------ 학생 카드 */

  /* 시험까지 → {n, during, val:'D-9'|'시험 중'} · 끝났으면 null(앱 _examCalc 처럼 시험 첫날부터 «시험 중») */
  function ddayOf(examOn, endOn, today) {
    var ex = isoOf(examOn), en = isoOf(endOn) || ex, td = isoOf(today == null ? Lec.isoDay() : today), n;
    if (!ex || !td) return null;
    if (en < ex) en = ex;
    if (td > en) return null;
    if (td >= ex) return { n: 0, during: true, val: '시험 중' };
    n = dayDiff(ex, td);
    return { n: n, during: false, val: n === 0 ? 'D-DAY' : 'D-' + n };
  }

  /* 학생 카드에 띄울 한 시험: 시험 중이 먼저 · 다음은 가까운 시험 */
  function rngPickItem(items, today) {
    var best = null, bd = null, i, it, dd;
    if (!isArr(items)) return null;
    for (i = 0; i < items.length; i += 1) {
      it = items[i];
      if (!isObj(it) || !isArr(it.lectures) || !it.lectures.length) continue;
      dd = ddayOf(it.exam_on, it.end_on, today);
      if (!dd) continue;
      if (!best || (dd.during && !bd.during) || (dd.during === bd.during && (dd.n < bd.n ||
          (dd.n === bd.n && (cmpS(it.exam_on, best.exam_on) || cmpS(it.name, best.name) || cmpS(it.id, best.id)) < 0)))) {
        best = it; bd = dd;
      }
    }
    return best;
  }

  /* 카드 글: title «2학기 기말 D-9 · 11.25(수)» · sub «범위 영상 4편 중 2편 학습 완료»(기록 동의 안 했으면 «범위 영상 4편»)
     시험 이름을 모르면(«학교 시험» · 빈 이름) 이름 없이 «D-9 · 11.25(수)» · «시험 중 · 11.28(토)까지»(C2 검수 L5) */
  function rngCard(item, today, agreed) {
    if (!isObj(item) || !isArr(item.lectures)) return null;
    var dd = ddayOf(item.exam_on, item.end_on, today), td = isoOf(today == null ? Lec.isoDay() : today);
    if (!dd) return null;
    var nm = str(item.name).trim(), total = item.lectures.length, done = Math.max(0, Math.min(total, Math.floor(+item.done || 0)));
    var en = isoOf(item.end_on), pre = (nm && nm !== '학교 시험') ? nm + ' ' : '';
    var title = dd.during
      ? pre + '시험 중' + (en && en > td ? ' · ' + Lec.fmtDay(en) + '까지' : '')
      : pre + dd.val + ' · ' + Lec.fmtDay(isoOf(item.exam_on));
    var sub = agreed ? '범위 영상 ' + total + '편 중 ' + done + '편 학습 완료' : '범위 영상 ' + total + '편';
    return { title: title, sub: sub, n: dd.n, during: dd.during, val: dd.val, total: total, done: done };
  }

  /* ------------------------------------------------ 서버 부르기(실패해도 거절하지 않음) */

  /* 서버에 함수(또는 표)가 아직 없음: 404 · PGRST202(함수 없음) · PGRST205(표 없음) · 42883 · 42P01 */
  function rngGoneErr(e) {
    return !!e && (e.status === 404 || e.code === 'PGRST202' || e.code === 'PGRST205' || e.code === '42883' || e.code === '42P01');
  }

  /* 학생: 내 시험 범위 {ok, today, items} · 실패 · 열쇠 틀림 · 옛 서버는 null(옛 서버면 이 화면에서는 다시 묻지 않음) */
  var rngGone = false;
  function rngMe(key) {
    var p;
    if (rngGone) return Promise.resolve(null);
    try {
      p = Lec.rpc('lec_range_me', { p_key: key == null ? null : str(key) });
    } catch (e0) { return Promise.resolve(null); }
    return Promise.resolve(p).then(function (r) {
      return r && r.ok && isArr(r.items) ? r : null;
    }, function (e) {
      if (rngGoneErr(e)) rngGone = true;
      return null;
    }).then(null, function () { return null; });
  }

  /* 선생님: call(fn, args) = 선생님 화면의 서버 부르기(Promise) · 늘 {ok, ...} 로 돌려줌
     실패 = {ok:false, err:'old'(서버에 함수 없음) | 'network' | 'error' | 'forbidden' | 'input'} */
  function staffCall(call, fn, args) {
    var p;
    if (typeof call !== 'function') return Promise.resolve({ ok: false, err: 'network' });
    try { p = call(fn, args); } catch (e0) { return Promise.resolve(rngGoneErr(e0) ? { ok: false, err: 'old' } : { ok: false, err: 'error' }); }
    return Promise.resolve(p).then(function (r) {
      return isObj(r) ? r : { ok: false, err: 'error' };
    }, function (e) {
      if (rngGoneErr(e)) return { ok: false, err: 'old' };
      return { ok: false, err: e && e.message === 'network' ? 'network' : 'error' };
    }).then(null, function () { return { ok: false, err: 'error' }; });
  }
  /* 저장된 범위 줄 모두 → {ok, today, items} */
  function rngStaff(call) {
    return staffCall(call, 'lec_range_staff', {}).then(function (r) {
      return r.ok && !isArr(r.items) ? { ok: false, err: 'error' } : r;
    }).then(null, function () { return { ok: false, err: 'error' }; });
  }
  /* 범위 저장: g = examGroups 의 묶음 · lectures = 고른 강의 id 들 → {ok, id, item, stale}
     p_ver · p_t = 이 화면의 규칙 판 · 본 일정의 고친 시각 → 줄이 더 새 일정을 따르고 있으면(stale) 서버가 날짜 · 이름은 그대로 둠
     seen = rngSeen(화면이 들고 있는 강의 목록) → p_seen(없으면 0) */
  function rngSave(call, g, lectures, seen) {
    if (!isObj(g)) return Promise.resolve({ ok: false, err: 'input' });
    seen = +seen;
    return staffCall(call, 'lec_range_save', {
      p_school: str(g.k), p_grade: str(g.g), p_term: str(g.term), p_name: str(g.name),
      p_exam: isoOf(g.exam_on) || null, p_end: isoOf(g.end_on) || null,
      p_rids: isArr(g.rids) ? g.rids.slice() : [], p_lectures: isArr(lectures) ? lectures.slice() : [],
      p_school_nm: str(g.school_nm), p_ver: RNG_VER, p_t: tOf(g),
      p_seen: isFinite(seen) && seen > 0 ? Math.min(Math.floor(seen), 999999999999999) : 0
    });
  }
  /* 화면이 들고 있는 강의 목록에서 가장 늦은 만든 시각(ms · 없으면 0 · 마지막 검수 L-2)
     → rngSave 의 seen: 서버는 그 뒤에 만든 강의만 «화면이 본 적 없는 강의»로 보고 줄에 남김(체크하지 않아도 학생에게 그대로) */
  function rngSeen(lectures) {
    var best = 0, i, t;
    if (!isArr(lectures)) return 0;
    for (i = 0; i < lectures.length; i += 1) {
      if (!isObj(lectures[i]) || lectures[i].created_at == null) continue;
      t = Lec.ts(lectures[i].created_at);
      if (isFinite(t) && t > best) best = t;
    }
    return Math.floor(best);
  }
  /* 조용히 맞추기: rows = rngSyncRows 결과 · 빈 목록이면 부르지 않음 → {ok, n}
     보내기에 성공한 내용만 «보냄»으로 적고 10분 안에는 다시 보내지 않음(서버와 끝내 안 맞는 줄이 있어도 새로 고칠 때마다 쓰지 않게) ·
     실패하면 적지 않아 다음에 다시 보냄 · 같은 내용을 보내는 중이면 겹쳐 보내지 않음 */
  var syncSent = {}, syncBusy = {};
  function rngSync(call, rows) {
    var sig, t = Lec.now(), k;
    if (!isArr(rows) || !rows.length) return Promise.resolve({ ok: true, n: 0, skip: true });
    rows = rows.slice(0, 500);
    try { sig = JSON.stringify(rows); } catch (e0) { return Promise.resolve({ ok: false, err: 'input' }); }
    for (k in syncSent) { if (has(syncSent, k) && t - syncSent[k] > 600000) delete syncSent[k]; }
    if (has(syncSent, sig) || has(syncBusy, sig)) return Promise.resolve({ ok: true, n: 0, skip: true });
    syncBusy[sig] = 1;
    return staffCall(call, 'lec_range_sync', { p_rows: rows, p_ver: RNG_VER }).then(function (r) {
      delete syncBusy[sig];
      if (r && r.ok) syncSent[sig] = Lec.now();
      return r;
    });
  }
  /* 시험용: 옛 서버 표시 · 보낸 기록 지우기 */
  function rngReset() { rngGone = false; syncSent = {}; syncBusy = {}; }

  var api = {
    examNorm: examNorm, examCalc: examCalc, schoolKey: schoolKey, schoolDisp: schoolDisp, schoolShort: schoolShort, stuSchool: stuSchool,
    schMap: schMap, schOk: schOk, schLabel: schLabel,
    gradeFromClass: gradeFromClass, stuGrade: stuGrade,
    RNG_VER: RNG_VER, grpT: grpT,
    examMerge: examMerge, examPick: examPick, examName: examName, examGroups: examGroups, examMine: examMine, isoOf: isoOf, addDays: addDays,
    examList: examList, examJust: examJust, examListOf: examListOf, examSeats: examSeats, natMap: natMap, natG: natG, natLabel: natLabel, hsGrade: hsGrade,
    rngCands: rngCands, rngBase: rngBase, rngName: rngName, rngBand: rngBand, rngBandText: rngBandText, rngSyncRows: rngSyncRows,
    ddayOf: ddayOf, rngPickItem: rngPickItem, rngCard: rngCard,
    rngGoneErr: rngGoneErr, rngMe: rngMe, rngStaff: rngStaff, rngSave: rngSave, rngSeen: rngSeen, rngSync: rngSync, rngReset: rngReset
  };
  for (var name in api) { if (has(api, name)) Lec[name] = api[name]; }
})(window);

/* ======================================================= N1 (11-17) 새 영상 알림(CLAUDE.md §8-205)
   - 학생(홈 화면 앱에서만 부름): pushOn(key) = {ok, on, show, key(알림 공개 열쇠), ep(이 열쇠에 저장된 푸시 주소), at('8시')}
     서버에 없거나(옛 SQL) 실패하면 null = 카드 · 첫 로그인 단계 안 보임 · pushSave(key, sub) · pushOff(key) 는 실패해도 값으로
   - 선생님: pushState(call, id) = lec_push_state 답(줄이 없거나 실패 · 옛 서버 = null) ·
     pushLine(r, names) = 올린 뒤 카드 한 줄 {cls, b, t, m} · pushEditLine(r) = 고치기 서랍 숨김 칩 아래 한 줄(글)
     시각 글은 서버가 준 값(due_day · due_hm · sent_day · sent_hm)만 씀(화면 시계 안 씀)
   - 글: 학생 카드 = pushCardText(at) · 켠 순간 한 번 = PUSH_ON_TOAST */
(function (w) {
  'use strict';

  var Lec = w.Lec;
  if (!Lec) return;

  function str(v) { return v == null ? '' : String(v); }
  function isArr(v) { return Object.prototype.toString.call(v) === '[object Array]'; }
  function isObj(v) { return !!v && typeof v === 'object' && !isArr(v); }
  /* 서버에 함수가 아직 없거나 막힘: 404 · 401 · 403 · PGRST202 · 42883 → 이 화면에서는 다시 묻지 않음 */
  function gone(e) {
    return !!e && (e.status === 404 || e.status === 401 || e.status === 403 || e.code === 'PGRST202' || e.code === '42883');
  }
  function b64u(buf) {
    var b = new Uint8Array(buf), s = '', i;
    for (i = 0; i < b.length; i += 1) s += String.fromCharCode(b[i]);
    return w.btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
  }
  function unb64u(s) {
    var t = str(s).replace(/-/g, '+').replace(/_/g, '/'), bin, o, i;
    while (t.length % 4) t += '=';
    bin = w.atob(t);
    o = new Uint8Array(bin.length);
    for (i = 0; i < bin.length; i += 1) o[i] = bin.charCodeAt(i);
    return o;
  }
  function call(fn, args) {
    var p;
    try { p = Lec.rpc(fn, args); } catch (e0) { return Promise.reject(e0); }
    return Promise.resolve(p);
  }

  var onGone = false;
  function pushOn(key) {
    if (w.__lecPvIn) return Promise.resolve(null); /* 미리 보기 안쪽 = 부르지 않음 */
    if (onGone || !key) return Promise.resolve(null);
    return call('lec_push_on', { p_key: str(key) }).then(function (r) {
      return isObj(r) && r.ok === true ? r : null;
    }, function (e) {
      if (gone(e)) onGone = true;
      return null;
    }).then(null, function () { return null; });
  }
  function pushSave(key, sub) {
    if (w.__lecPvIn) return Promise.resolve({ ok: false, err: 'preview' });
    var ep, p, a;
    try {
      ep = str(sub.endpoint);
      p = b64u(sub.getKey('p256dh'));
      a = b64u(sub.getKey('auth'));
    } catch (e0) { return Promise.resolve({ ok: false, err: 'sub' }); }
    return call('lec_push_save', { p_key: str(key), p_ep: ep, p_p256dh: p, p_auth: a }).then(function (r) {
      return isObj(r) ? r : { ok: false, err: 'error' };
    }, function () { return { ok: false, err: 'network' }; });
  }
  function pushOff(key) {
    if (w.__lecPvIn) return Promise.resolve({ ok: false, err: 'preview' });
    if (!key) return Promise.resolve({ ok: false, err: 'key' });
    return call('lec_push_off', { p_key: str(key) }).then(function (r) {
      return isObj(r) ? r : { ok: false, err: 'error' };
    }, function () { return { ok: false, err: 'network' }; });
  }

  var stGone = false;
  function pushState(dcall, id) {
    var p;
    if (stGone || typeof dcall !== 'function' || !id) return Promise.resolve(null);
    try { p = dcall('lec_push_state', { p_lecture: str(id) }); } catch (e0) { return Promise.resolve(null); }
    return Promise.resolve(p).then(function (r) {
      return isObj(r) && r.ok === true && r.show === true ? r : null;
    }, function (e) {
      if (gone(e)) stGone = true;
      return null;
    }).then(null, function () { return null; });
  }
  /* 올린 뒤 카드 한 줄 · names(ids) = 반 이름(«·» 로 이은 글) · 보일 줄이 없으면 null
     바로 «1분 안에 {반} 학생 폰으로 알림이 가요.» + «알림을 켠 학생 N명» ·
     아침 «오늘 아침 8:00에 …» / 앞날 «11.20(금) 아침 8:00에 …» + «… · 그 전에 숨기거나 지우면 안 가요.» ·
     숨김 «숨김 강의라 알림이 가지 않아요. 숨김을 풀면 그때 한 번 가요.»(again 거짓 = «숨김을 풀어도 알림은 가지 않아요.») · 0명 «알림을 켠 학생이 아직 없어요. 반 공지는 지금처럼 붙여 주세요.» ·
     시험 중(관리자만 줄이 옴) = 회색 «시험 중 · 알림을 켠 시험 학생 N명» */
  function pushLine(r, names) {
    var who, n, test, m;
    if (!isObj(r) || r.show !== true) return null;
    test = r.mode === 'test';
    if (r.hidden === true || r.status === 'hold') {
      /* 풀면 가는지는 서버의 again(pushEditLine 과 같음 · 공개일 4일 넘음 · 끝난 강의 · 남은 반 없음 = 거짓) */
      return { cls: 'off', b: '숨김 강의라 알림이 가지 않아요.', t: '', m: r.again === true ? '숨김을 풀면 그때 한 번 가요.' : '숨김을 풀어도 알림은 가지 않아요.' };
    }
    if (r.status !== 'wait') return null;
    n = Math.max(0, Math.floor(+r.n || 0));
    if (!test && n === 0) return { cls: 'off', b: '', t: '알림을 켠 학생이 아직 없어요. 반 공지는 지금처럼 붙여 주세요.', m: '' };
    who = typeof names === 'function' ? str(names(isArr(r.cls) ? r.cls : [])) : '';
    who = (who ? who + ' ' : '') + '학생 폰으로 알림이 가요.';
    m = (test ? '시험 중 · 알림을 켠 시험 학생 ' : '알림을 켠 학생 ') + n + '명';
    if (r.when === 'now' || !r.due_hm) return { cls: '', b: '1분 안에', t: ' ' + who, m: m };
    return { cls: '', b: (r.when === 'today' ? '오늘' : str(r.due_day)) + ' 아침 ' + str(r.due_hm), t: '에 ' + who, m: m + ' · 그 전에 숨기거나 지우면 안 가요.' };
  }
  /* 고치기 서랍 숨김 칩 아래 한 줄: 보냄 · 아침 대기 · 숨김(풀면 감 / 안 감) · 그 밖은 '' */
  function pushEditLine(r) {
    var pre;
    if (!isObj(r) || r.show !== true) return '';
    pre = r.mode === 'test' ? '시험 중 · ' : '';
    if (r.hidden === true) return pre + (r.again === true ? '숨김을 풀면 그때 한 번 알림이 가요' : '숨김을 풀어도 알림은 가지 않아요');
    if (r.status === 'wait') {
      return pre + (r.when === 'now' || !r.due_hm ? '알림이 1분 안에 가요'
        : '알림 ' + str(r.due_day) + ' 아침 ' + str(r.due_hm) + '에 가요 · 그 전에 숨기거나 지우면 안 가요');
    }
    if (r.sent_day && r.sent_hm) return pre + '알림 ' + str(r.sent_day) + ' ' + str(r.sent_hm) + '에 보냄 · 고쳐 저장해도 다시 안 가요';
    return '';
  }
  /* 학생 카드 · 첫 로그인 단계 글(at = 서버가 준 «8시» · 없으면 «아침 8시») */
  function pushCardText(at) {
    var a = str(at);
    if (!/^\d{1,2}시( \d{1,2}분)?$/.test(a)) a = '8시';
    return '수업 영상이 올라오면 이 폰으로 바로 알려 드려요. 새벽에 올라오면 아침 ' + a + '에 알려 드려요.';
  }
  /* JN1(12-08 · §8-JN1): 알림 넓히기 — 영상 없는 반(J = 일지) · 영상 있는 반(VJ = 영상 · 일지) 글. at 다루기는 pushCardText 와 같음 */
  function pushAt(at) {
    var a = str(at);
    return /^\d{1,2}시( \d{1,2}분)?$/.test(a) ? a : '8시';
  }
  function pushCardTextJ(at) {
    return '성장일지가 도착하면 이 폰으로 바로 알려 드려요. 새벽에 도착하면 아침 ' + pushAt(at) + '에 알려 드려요.';
  }
  function pushCardTextVJ(at) {
    return '수업 영상과 성장일지가 도착하면 이 폰으로 바로 알려 드려요. 새벽에 도착하면 아침 ' + pushAt(at) + '에 알려 드려요.';
  }

  Lec.LS.seen = 'lec-seen';
  Lec.LS.alstep = 'lec-alstep';   /* 첫 로그인 «새 영상 알림» 단계를 이 기기에서 띄웠음(기기당 한 번 · 나가기에도 안 지움) */
  var api = {
    pushOn: pushOn, pushSave: pushSave, pushOff: pushOff, pushState: pushState, pushLine: pushLine, pushEditLine: pushEditLine,
    pushCardText: pushCardText, b64u: b64u, unb64u: unb64u,
    PUSH_TITLE: '새 수업 영상 알림', PUSH_ON_TOAST: '새 영상이 올라오면 알려 드릴게요.',
    pushCardTextJ: pushCardTextJ, pushCardTextVJ: pushCardTextVJ,
    PUSH_TITLE_J: '새 일지 알림', PUSH_TITLE_VJ: '새 영상 · 일지 알림',
    PUSH_ON_TOAST_J: '새 일지가 도착하면 알려 드릴게요.', PUSH_ON_TOAST_VJ: '새 영상과 일지가 도착하면 알려 드릴게요.'
  };
  for (var name in api) { if (Object.prototype.hasOwnProperty.call(api, name)) Lec[name] = api[name]; }
})(window);

/* ======================================================= S1 (11-17) 단어 · 구문 · 문법
   - 학생(첫 인자 key · 모두 Promise · throw 없음): setHome(key) = 공부 묶음 목록(서버에 함수가 없거나 실패 = null ·
     함수가 없으면 이 화면에서 다시 안 부름) · setItems · setCard · setTest · setDue · setAns ·
     recBegin · recDone · recPut · recSend(실패 = {ok:false, err})
   - 선생님(관리자 · 첫 인자 call = 화면의 서버 부르기): setListStaff · setGet · setPut · setHide · setDel · setStaff ·
     setWrongStaff(종이 «쌓인 오답 시험» · 11-18) · setRecN(스피킹 문장 수) · setPass(통과 기준 · 답 시간 · 12-29) · setRecsStaff(한 문장 녹음 · §8-252) · recMark · recClean
   - S1-b(11-17 원장님 «동의서 필요없어»): 세트 동의 · 녹음 동의 · 학교급 갈래 없음(setAgree · recAgree · recOff · recGuard · recLvl ·
     SET_NOTE · REC_NOTE · stuLevel · levelsFrom 뺌) · 히즈클래스 기록 동의(lec_consent)는 그대로
   - 판정(class-setup.sql S1 절과 같은 셈 · 같은 값 표 _check/class_set_vectors.json): setNorm · setMatch · setNeed · setMark …
   - 미리 보기 안쪽(w.__lecPvIn) = 학생 함수는 서버도 가짜 서버도 부르지 않음(setHome null · 나머지 {ok:false, err:'preview'}) */
(function (w) {
  'use strict';

  var Lec = w.Lec;
  if (!Lec) return;

  var SET_LIM = { voc: 300, gu: 0, gram: 50 };   /* 한 세트 문항 수 · 구문 0 = 한도 없음(11-23 원장님 «구문 올리는 갯수는 제한없이» · 글 크기만 1MB · class-put.js SET_BYTES) */
  var REC_MAX_BYTES = 1048576, REC_MAX_MS = 45000;
  var REC_TYPES = ['audio/webm', 'audio/mp4', 'audio/ogg'];
  var REC_PATH = /^[0-9a-f-]{36}\/[0-9a-f]{32}\.(webm|m4a|ogg)$/;
  var REC_WHY = ['', '끊어 읽기', '강세 · 억양', '빠진 말 · 틀린 말', '소리'];
  /* 학생 오류 → 학생 화면 한 줄(계약서 §4-13 · 녹음 limit 은 화면이 따로 «오늘은 녹음을 더 보낼 수 없어요.») */
  var SET_ERR = {
    testing: '시험을 마치면 외우기를 볼 수 있어요.',
    limit: '오늘은 여기까지예요. 내일 다시 해요.',
    rec_limit: '오늘은 녹음을 더 보낼 수 없어요.',
    tomorrow: '내일 다시 볼 수 있어요.',
    pass: '이미 통과했어요.',
    none: '지금은 열 수 없어요.',
    kind: '지금은 열 수 없어요.',
    'try': '지금은 열 수 없어요.',
    done: '지금은 열 수 없어요.',
    pick: '이제 녹음하지 않아도 되는 문장이에요. 다시 열어 주세요.',
    size: '45초 안으로 다시 녹음해 주세요.',
    mime: '이 폰에서는 녹음을 보낼 수 없어요.',
    upload: '보내지 못했어요.',
    file: '보내지 못했어요.',
    late: '보내지 못했어요.',
    network: '보내지 못했어요.',
    other: '잠시 뒤 다시 해 주세요.'
  };

  function str(v) { return v == null ? '' : String(v); }
  function isArr(v) { return Object.prototype.toString.call(v) === '[object Array]'; }
  function isObj(v) { return !!v && typeof v === 'object' && !isArr(v); }
  function has(o, k) { return Object.prototype.hasOwnProperty.call(o, k); }
  function sp(s) { return str(s).replace(/^ +| +$/g, ''); }          /* 서버 btrim(보통 칸만) */
  function clen(s) { return Lec.clen ? Lec.clen(str(s)) : str(s).length; }
  function copy(o) { var r = {}, k; for (k in o) { if (has(o, k)) r[k] = o[k]; } return r; }
  function rndOf(r) { return typeof r === 'function' ? r : Math.random; }
  function shuffle(a, rnd) {
    var i, j, t;
    rnd = rndOf(rnd);
    for (i = a.length - 1; i > 0; i -= 1) {
      j = Math.floor(rnd() * (i + 1));
      if (!(j >= 0 && j <= i)) j = i;
      t = a[i]; a[i] = a[j]; a[j] = t;
    }
    return a;
  }

  /* ------------------------------------------------------------- 판정(서버와 같은 셈) */

  function nfc(t) {
    var s = str(t);
    try { return s.normalize ? s.normalize('NFC') : s; } catch (e) { return s; }
  }
  /* 둥근 따옴표 · 프라임 → ' " · 붙는 빈칸(NBSP · 전각) → 빈칸 · 물결 셋 지움(SQL translate 와 같은 목록) */
  var NQ = {};
  NQ[String.fromCharCode(8217)] = "'"; NQ[String.fromCharCode(8216)] = "'"; NQ[String.fromCharCode(700)] = "'";
  NQ[String.fromCharCode(8242)] = "'"; NQ[String.fromCharCode(8220)] = '"'; NQ[String.fromCharCode(8221)] = '"';
  NQ[String.fromCharCode(8243)] = '"'; NQ[String.fromCharCode(160)] = ' '; NQ[String.fromCharCode(12288)] = ' ';
  NQ['~'] = ''; NQ[String.fromCharCode(8764)] = ''; NQ[String.fromCharCode(12316)] = '';
  /* 쓰기 답 맞추기 글: NFC → 따옴표 · 빈칸 · 물결 → A~Z 만 소문자 → 빈칸 무리(여섯 글자) 하나로 → 앞뒤 빈칸 → 끝 마침표 → 앞뒤 빈칸 */
  function setNorm(t) {
    var s = nfc(t), o = '', i, c, n;
    for (i = 0; i < s.length; i += 1) {
      c = s.charAt(i);
      if (has(NQ, c)) { o += NQ[c]; continue; }
      n = s.charCodeAt(i);
      o += n >= 65 && n <= 90 ? String.fromCharCode(n + 32) : c;
    }
    o = o.replace(/[ \t\n\u000B\f\r]+/g, ' ').replace(/^ +| +$/g, '');
    return o.replace(/\.+$/, '').replace(/^ +| +$/g, '');
  }
  /* 한 답의 꼴: 괄호와 그 안을 뺀 것 · 괄호 글자만 뺀 것(빈 것 뺌) */
  function setVars(t) {
    var s = str(t), a = setNorm(s.replace(/[(][^()]*[)]/g, ' ')), b = setNorm(s.replace(/[()]/g, '')), o = [];
    if (a !== '') o.push(a);
    if (b !== '' && b !== a) o.push(b);
    return o;
  }
  /* 정답 글의 모든 꼴(«/» 로 나눈 조각마다) */
  function setAlts(ans) {
    var parts = str(ans).split('/'), o = [], i, v, j;
    for (i = 0; i < parts.length; i += 1) {
      v = setVars(parts[i]);
      for (j = 0; j < v.length; j += 1) { if (o.indexOf(v[j]) < 0) o.push(v[j]); }
    }
    return o;
  }
  /* 학생 답(나누지 않음)의 꼴 하나가 정답 꼴 하나와 같으면 맞음 */
  function setMatch(v, ans) {
    var a = setVars(v), b = setAlts(ans), i;
    for (i = 0; i < a.length; i += 1) { if (b.indexOf(a[i]) >= 0) return true; }
    return false;
  }
  /* 통과 수 = 통과 기준(%) 올림(정수 셈) · pc 가 비거나 70 ~ 100 밖 = 90(SP1 12-29 · 서버 lec__set_needp(n, pc) 와 같은 셈) */
  function setPc(pc) {
    pc = pc == null || pc === '' ? 90 : Math.floor(+pc);
    return pc >= 70 && pc <= 100 ? pc : 90;
  }
  function setNeed(n, pc) {
    n = Math.floor(+n || 0);
    return n <= 0 ? 0 : Math.floor((n * setPc(pc) + 99) / 100);
  }
  /* 답 시간(SP1): ans_t 1 넉넉히 · 2 보통 · 3 빠르게 → 이 문항에 쓸 초(고르기 c · 쓰기 그 밖) · 비거나 0 = 없음(0) */
  var SET_SEC = { 1: [15, 40], 2: [10, 25], 3: [6, 15] };
  function setSec(t, f) { var x = SET_SEC[+t || 0]; return x ? x[f === 'c' ? 0 : 1] : 0; }
  /* 문법 고르기 보기: 첫 ( a / b ) 묶음을 «/» 로 나눔 · 없으면 null */
  function setOpts(s) {
    var m = /[(]([^()]*\/[^()]*)[)]/.exec(str(s)), o, i;
    if (!m) return null;
    o = m[1].split('/');
    for (i = 0; i < o.length; i += 1) o[i] = sp(o[i]);
    return o;
  }
  /* 화면 칸 그리기: 고르기 = ( / ) 묶음 자리(o 보기) · 고쳐 쓰기 = [낱말] 자리(mid) · 둘 다 없으면 f '' */
  function gramParts(s) {
    var t = str(s), m = /[(]([^()]*\/[^()]*)[)]/.exec(t), b;
    if (m) return { f: 'c', pre: t.slice(0, m.index), mid: m[1], post: t.slice(m.index + m[0].length), o: setOpts(t) };
    b = /\[([^\]]*)\]/.exec(t);
    if (b) return { f: 'r', pre: t.slice(0, b.index), mid: sp(b[1]), post: t.slice(b.index + b[0].length), o: null };
    return { f: '', pre: t, mid: '', post: '', o: null };
  }

  /* 쓰기 답 · 고르기 문항의 꼴: 세트 안 문항 차례 i(0부터) 짝수 = 'c'(뜻 고르기) · 홀수 = 'w'(영어 쓰기) */
  function setFm(i) { return (Math.floor(+i || 0) % 2 === 0) ? 'c' : 'w'; }
  /* 첫 시도: 모든 문항 · 꼴 fm(i) · 섞음 */
  function setFirst(items, rnd) {
    var o = [], i;
    items = isArr(items) ? items : [];
    for (i = 0; i < items.length; i += 1) o.push({ k: str(items[i] && items[i].k), f: setFm(i) });
    return shuffle(o, rnd);
  }
  /* 다시 보기: 틀린 것(kn 에 없는 것) 전부 'w' + 맞힌 것 가운데 무작위 min(틀린 수, 맞힌 수)개(꼴 fm(i)) · 섞음 */
  function setRetake(items, kn, rnd) {
    var ks = {}, wr = [], kk = [], i, k;
    items = isArr(items) ? items : [];
    kn = isArr(kn) ? kn : [];
    for (i = 0; i < kn.length; i += 1) ks['#' + str(kn[i])] = 1;
    for (i = 0; i < items.length; i += 1) {
      k = str(items[i] && items[i].k);
      if (ks['#' + k]) kk.push({ k: k, f: setFm(i) }); else wr.push({ k: k, f: 'w' });
    }
    shuffle(kk, rnd);
    return shuffle(wr.concat(kk.slice(0, Math.min(wr.length, kk.length))), rnd);
  }
  /* 시험 문항 수(test_n · 11-18): 1 ~ 문항 수-1 일 때만 그 수 · 비었거나 문항 수 이상이면 null(= 전부 · 예전 그대로) · 서버 lec__set_tq 와 같은 셈 */
  function setTq(n, tn) {
    var t = (tn == null || tn === '') ? NaN : +tn;
    n = Math.floor(+n || 0);
    if (!(t >= 1 && t <= n - 1) || Math.floor(t) !== t) return null;
    return t;
  }
  /* md5(영문 · 숫자 · | · - 글만 · 소문자 16진 32자) = 서버 md5() 와 같은 값(§8-252 setRk 몫) */
  var MD5_S = [7, 12, 17, 22, 5, 9, 14, 20, 4, 11, 16, 23, 6, 10, 15, 21], MD5_T = null;
  function md5(t) {
    var s = str(t), n = s.length, m = [], len = (((n + 8) >> 6) + 1) * 16, a = 1732584193, b = -271733879, c = -1732584194, d = 271733878,
        i, j, f, g, x, aa, bb, cc, dd, o = '';
    if (!MD5_T) {
      MD5_T = [];
      for (i = 0; i < 64; i += 1) MD5_T.push(Math.floor(Math.abs(Math.sin(i + 1)) * 4294967296) | 0);
    }
    function add(p, q) { var l = (p & 65535) + (q & 65535); return (((p >> 16) + (q >> 16) + (l >> 16)) << 16) | (l & 65535); }
    for (i = 0; i < len; i += 1) m.push(0);
    for (i = 0; i < n; i += 1) m[i >> 2] |= (s.charCodeAt(i) & 255) << ((i % 4) * 8);
    m[n >> 2] |= 128 << ((n % 4) * 8);
    m[len - 2] = n * 8;
    for (j = 0; j < len; j += 16) {
      aa = a; bb = b; cc = c; dd = d;
      for (i = 0; i < 64; i += 1) {
        if (i < 16) { f = (b & c) | (~b & d); g = i; }
        else if (i < 32) { f = (d & b) | (~d & c); g = (5 * i + 1) % 16; }
        else if (i < 48) { f = b ^ c ^ d; g = (3 * i + 5) % 16; }
        else { f = c ^ (b | ~d); g = (7 * i) % 16; }
        x = add(add(a, f), add(MD5_T[i], m[j + g]));
        g = MD5_S[(i >> 4) * 4 + (i % 4)];
        a = d; d = c; c = b;
        b = add(b, (x << g) | (x >>> (32 - g)));
      }
      a = add(a, aa); b = add(b, bb); c = add(c, cc); d = add(d, dd);
    }
    m = [a, b, c, d];
    for (i = 0; i < 16; i += 1) { x = (m[i >> 2] >> ((i % 4) * 8)) & 255; o += (x < 16 ? '0' : '') + x.toString(16); }
    return o;
  }
  /* 구문 세트에서 녹음할 문장(§8-252 · 원장님 «올린 문장 전부» + «스피킹 문장 수») = 열쇠 배열(문항 차례) · 서버 lec__set_rk 와 글자까지 같은 결과:
     구문이 아니면 [] · 열쇠가 k 숫자 꼴인 문항만 · recN(스피킹 문장 수)이 비었거나(0 포함) 문장 수 이상이면 전부 ·
     아니면 md5(세트 id|열쇠)가 작은 것부터 recN 개 = 반 학생 모두 같은 문장 · 수를 늘리면 먼저 고른 문장은 그대로 남음 */
  function setRk(id, kind, items, recN) {
    var a = [], o = [], i, k, n = (recN == null || recN === '') ? 0 : Math.floor(+recN), sid = str(id).toLowerCase();
    if (str(kind) !== 'gu' || !isArr(items)) return o;
    for (i = 0; i < items.length; i += 1) {
      k = isObj(items[i]) ? str(items[i].k) : '';
      if (/^k[0-9]+$/.test(k)) a.push({ k: k, o: i, h: '' });
    }
    if (n >= 1 && n < a.length) {
      for (i = 0; i < a.length; i += 1) a[i].h = md5(sid + '|' + a[i].k);
      a.sort(function (p, q) { return p.h !== q.h ? (p.h < q.h ? -1 : 1) : (p.k !== q.k ? (p.k < q.k ? -1 : 1) : p.o - q.o); });
      a = a.slice(0, n).sort(function (p, q) { return p.o - q.o; });
    }
    for (i = 0; i < a.length; i += 1) o.push(a[i].k);
    return o;
  }
  /* 시험 문항 수만큼 새로 뽑기: 전체에서 무작위 tn 개 · 뽑은 차례 i 의 꼴 fm(i)(고르기 · 쓰기 번갈아) · 다시 볼 때도 새로(다시 보기 규칙 안 씀) */
  function setDraw(items, tn, rnd) {
    var ks = [], o = [], i;
    items = isArr(items) ? items : [];
    for (i = 0; i < items.length; i += 1) ks.push(str(items[i] && items[i].k));
    shuffle(ks, rnd);
    ks = ks.slice(0, Math.max(0, Math.min(ks.length, Math.floor(+tn || 0))));
    for (i = 0; i < ks.length; i += 1) o.push({ k: ks[i], f: setFm(i) });
    return o;
  }
  /* 2판(11-23) 다시 볼 때 틀린 것 먼저(서버 lec__set_qs2 와 같은 셈): first = 지난 판에서 첫 답이 틀린 열쇠 ·
     그 문항 전부 먼저(tn 까지 · 넘으면 그 가운데 무작위) + 나머지 무작위 · 판 차례는 섞음 ·
     꼴 = setDraw 와 같이 판 차례 i 의 fm(i)(고르기 · 쓰기 번갈아 · 먼저 넣은 문항도 같은 규칙) · first 가 비면 setDraw 그대로 ·
     열쇠 없는 문항은 맨 뒤(서버 nulls last · §8-251 · 저장된 세트는 모두 열쇠가 있어 보통은 없음) */
  function setDrawFirst(items, tn, first, rnd) {
    var fs = {}, fw = [], ot = [], nl = [], pick, o = [], i, k;
    items = isArr(items) ? items : [];
    first = isArr(first) ? first : [];
    if (!first.length) return setDraw(items, tn, rnd);
    for (i = 0; i < first.length; i += 1) fs['#' + str(first[i])] = 1;
    for (i = 0; i < items.length; i += 1) {
      k = str(items[i] && items[i].k);
      if (!isObj(items[i]) || items[i].k == null) nl.push(k); else if (fs['#' + k]) fw.push(k); else ot.push(k);
    }
    shuffle(fw, rnd);
    shuffle(ot, rnd);
    shuffle(nl, rnd);
    pick = shuffle(fw.concat(ot, nl).slice(0, Math.max(0, Math.min(items.length, Math.floor(+tn || 0)))), rnd);
    for (i = 0; i < pick.length; i += 1) o.push({ k: pick[i], f: setFm(i) });
    return o;
  }
  /* 'c' 보기 넷: 맞는 뜻 + 맞춤 글이 서로 다르고 맞는 뜻과도 다른 뜻 셋(무작위) · 섞음 · 셋이 안 되면 null */
  function setChoices(items, idx, rnd) {
    var it, me, groups = {}, keys = [], i, g, out;
    items = isArr(items) ? items : [];
    it = items[idx];
    if (!isObj(it)) return null;
    me = setNorm(it.m);
    for (i = 0; i < items.length; i += 1) {
      if (!isObj(items[i])) continue;
      g = setNorm(items[i].m);
      if (g === me) continue;
      if (!has(groups, '#' + g)) { groups['#' + g] = []; keys.push('#' + g); }
      groups['#' + g].push(str(items[i].m));
    }
    if (keys.length < 3) return null;
    shuffle(keys, rnd);
    out = [str(it.m)];
    for (i = 0; i < 3; i += 1) {
      g = groups[keys[i]];
      out.push(g[Math.min(g.length - 1, Math.floor(rndOf(rnd)() * g.length))]);
    }
    return shuffle(out, rnd);
  }

  /* 카드 날짜 칸: 날을 더하고 겹침 빼고 오름차순 · 마지막 n 개 */
  function addDay(arr, day, n) {
    var a = isArr(arr) ? arr : [], o = [], i, v;
    for (i = 0; i < a.length; i += 1) { v = str(a[i]); if (o.indexOf(v) < 0) o.push(v); }
    if (o.indexOf(day) < 0) o.push(day);
    o.sort();
    return o.slice(Math.max(0, o.length - n));
  }
  /* 카드 한 칸 고치기(새 객체): card = 외우기 · say = 따라 말하기 · test · drill · due = 시험 · 드릴 · 쌓인 오답 */
  function setMark(card, ok, src, day) {
    var c = copy(isObj(card) ? card : {}), y;
    day = str(day);
    if (src === 'card' || src === 'say') {
      c.s = 1;
      if (ok && src === 'say') c.g = 1;
      else if (ok) c.d = addDay(c.d, day, 3);
      return c;
    }
    if (!ok) {
      delete c.d; delete c.t; delete c.y;
      c.w = (typeof c.w === 'number' && isFinite(c.w) ? Math.floor(c.w) : 0) + 1;
      c.z = day;
      return c;
    }
    c.d = addDay(c.d, day, 3);
    if (src !== 'due') c.t = day;
    if (str(c.z) !== '' && day > str(c.z)) {
      y = addDay(c.y, day, 2);
      if (y.length >= 2) { delete c.z; delete c.y; } else c.y = y;
    }
    return c;
  }
  /* 외움 = 맞힌 날 둘 이상 + 시험 · 드릴에서 맞힌 날 있음 */
  function setMemo(c) { return isObj(c) && isArr(c.d) && c.d.length >= 2 && str(c.t) !== ''; }
  /* 쌓인 오답에 있음 */
  function setInDue(c) { return isObj(c) && str(c.z) !== ''; }
  /* 오늘 쌓인 오답에 나옴 = 들어간 날이 오늘 앞 · 오늘 아직 안 맞힘 */
  function setDueOn(c, day) {
    var z;
    if (!isObj(c)) return false;
    z = str(c.z);
    day = str(day);
    return z !== '' && z < day && !(isArr(c.y) && c.y.indexOf(day) >= 0);
  }

  /* 문항 칸 글(서버 lec__set_txt: 글자 · 숫자만 · 탭 · 줄바꿈 → 빈칸 · 앞뒤 빈칸 지움) */
  function itxt(e, f) {
    var v = isObj(e) ? e[f] : undefined;
    if (typeof v !== 'string' && !(typeof v === 'number' && isFinite(v))) return '';
    return sp(String(v).replace(/[\t\n\u000B\f\r]/g, ' '));
  }
  function guessKind(a) {
    var i;
    a = isArr(a) ? a : [];
    for (i = 0; i < a.length; i += 1) {
      if (isObj(a[i]) && has(a[i], 'w')) return 'voc';
      if (isObj(a[i]) && has(a[i], 'e')) return 'gu';
    }
    return 'gram';
  }
  /* 열쇠 맞춤 글: 단어 = 단어 · 구문 = 영어(«/» 지움) · 문법 = 문제 */
  function ktext(kind, e) {
    if (kind === 'voc') return setNorm(itxt(e, 'w'));
    if (kind === 'gu') return setNorm(itxt(e, 'e').replace(/\//g, ' '));
    return setNorm(itxt(e, 's'));
  }
  /* 문항 열쇠 매기기(서버 lec__set_keys 와 같은 셈): 새 문항마다 아직 안 쓴 옛 문항 가운데 맞춤 글이 같은 첫 것의 열쇠 ·
     없으면 가장 큰 번호 + 1 · kind 를 안 주면 문항 칸으로 짐작 ·
     hi(11-23 §8-251) = 그 세트가 지금까지 쓴 가장 큰 번호(서버 lec_set.k_hi) · 새 열쇠는 옛 문항 · hi 둘 다보다 큼(지운 맨 끝 열쇠를 다시 안 씀) */
  function setKeys(oldItems, newItems, kind, hi) {
    var ok = [], ot = [], used = [], max = Math.max(0, Math.floor(+hi || 0)), out = [], i, j, e, k, t, r;
    oldItems = isArr(oldItems) ? oldItems : [];
    newItems = isArr(newItems) ? newItems : [];
    kind = kind === 'voc' || kind === 'gu' || kind === 'gram' ? kind : guessKind(newItems.length ? newItems : oldItems);
    for (i = 0; i < oldItems.length; i += 1) {
      e = oldItems[i];
      k = isObj(e) ? str(e.k) : '';
      if (/^k[0-9]{1,6}$/.test(k)) {
        max = Math.max(max, parseInt(k.slice(1), 10));
        ok.push(k); ot.push(ktext(kind, e)); used.push(false);
      }
    }
    for (i = 0; i < newItems.length; i += 1) {
      e = newItems[i];
      t = ktext(kind, e);
      k = null;
      for (j = 0; j < ok.length; j += 1) {
        if (!used[j] && ot[j] === t) { k = ok[j]; used[j] = true; break; }
      }
      if (k === null) { max += 1; k = 'k' + max; }
      r = isObj(e) ? copy(e) : {};
      r.k = k;
      out.push(r);
    }
    return out;
  }
  /* 2판(11-23) 고치기 전 한 줄 «기록 남음 · 새 문항 · 빠짐»: setKeys(서버 lec__set_keys)와 같은 맞춤(맞춤 글이 같은 옛 문항 하나씩) · 셈만(맞춤 글마다 남은 수 · O(n))
     keep = 옛 열쇠를 그대로 받는 새 문항(학생 기록 남음) · add = 새 열쇠를 받는 문항 · drop = 짝이 없는 옛 문항 · 해석 · 뜻 · 해설만 고친 줄은 keep */
  function setKeyDiff(oldItems, newItems, kind) {
    var left = {}, keep = 0, nk = 0, i, e, t;
    oldItems = isArr(oldItems) ? oldItems : [];
    newItems = isArr(newItems) ? newItems : [];
    kind = kind === 'voc' || kind === 'gu' || kind === 'gram' ? kind : guessKind(newItems.length ? newItems : oldItems);
    for (i = 0; i < oldItems.length; i += 1) {
      e = oldItems[i];
      if (!isObj(e) || !/^k[0-9]{1,6}$/.test(str(e.k))) continue;
      t = '#' + ktext(kind, e);
      left[t] = (left[t] || 0) + 1;
      nk += 1;
    }
    for (i = 0; i < newItems.length; i += 1) {
      t = '#' + ktext(kind, newItems[i]);
      if (left[t] > 0) { left[t] -= 1; keep += 1; }
    }
    /* drop = 열쇠 있는 옛 문항 가운데 짝이 없는 것(§8-251 · 열쇠 없는 줄은 서버도 짝 맞추기에 안 씀) */
    return { keep: keep, add: newItems.length - keep, drop: nk - keep };
  }

  /* 붙여 넣기 읽기(SET_RS · setParse · setDetect · setWarn · setItemsFrom · setGramFix · setPt · setCut) = class-put.js(관리 화면만 읽음 · 11-20) */

  /* ------------------------------------------------------------- 외우기 한 판 */

  /* 아직 모르는 것(12-22 · 결론안 3번) = 처음 보는 것(차례) → 본 것 가운데 오늘 «알아요»도 외움도 아닌 것(차례)
     오늘 «알아요»를 눌렀거나 오늘 시험에서 맞힌 것 · 외움은 뺌(카드로 안 넘겼어도) · 판 고르기와 «남은 수»가 같은 셈을 씀
     ag = 이번에 연 동안 «다시»로 끝난 것({열쇠: 1}) → 오늘 날짜가 이미 있어도 다시 나옴(카드의 날짜는 줄이지 않으므로) */
  function setLeft(items, cards, day, ag) {
    var a = [], b = [], i, k, cd;
    items = isArr(items) ? items : [];
    cards = isObj(cards) ? cards : {};
    ag = isObj(ag) ? ag : {};
    day = str(day);
    for (i = 0; i < items.length; i += 1) {
      k = str(items[i] && items[i].k);
      if (!k) continue;
      cd = has(cards, k) && isObj(cards[k]) ? cards[k] : {};
      if (!(has(ag, k) && ag[k]) && (setMemo(cd) || (day && isArr(cd.d) && cd.d.indexOf(day) >= 0))) continue;
      if (+cd.s !== 1) a.push(k); else b.push(k);
    }
    return a.concat(b);
  }
  /* 안 넘긴 것(차례) → 넘겼으나 외움 아님 → 외움 · 앞 size(기본 20)
     day 를 주면(12-22 · 결론안 3번) 아직 모르는 것(setLeft)만 앞에서부터 · 다 알면 처음부터 한 번 더(from = 어디부터 · 20장씩 이어짐) */
  function setDeck(items, cards, size, day, ag, from) {
    var a = [], b = [], c = [], i, k, cd;
    items = isArr(items) ? items : [];
    cards = isObj(cards) ? cards : {};
    size = size == null ? 20 : Math.max(0, Math.floor(+size || 0));
    if (day != null) {
      a = setLeft(items, cards, day, ag);
      if (a.length) return a.slice(0, size);
      for (i = 0; i < items.length; i += 1) { k = str(items[i] && items[i].k); if (k) c.push(k); }
      i = Math.max(0, Math.floor(+from || 0));
      return c.slice(i < c.length ? i : 0).slice(0, size);
    }
    for (i = 0; i < items.length; i += 1) {
      k = str(items[i] && items[i].k);
      if (!k) continue;
      cd = has(cards, k) ? cards[k] : null;
      if (!isObj(cd) || +cd.s !== 1) a.push(k);
      else if (!setMemo(cd)) b.push(k);
      else c.push(k);
    }
    return a.concat(b, c).slice(0, size);
  }
  /* 판 안 «다시»: 맨 앞을 빼고 · 다시면(이 판 3번 아래) 5장 뒤(남은 것이 적으면 끝)에 다시 넣음 */
  function setNextQ(q, again, times) {
    var rest = isArr(q) ? q.slice(1) : [], t = {}, k = isArr(q) && q.length ? q[0] : null, n, x;
    if (isObj(times)) { for (x in times) { if (has(times, x)) t[x] = times[x]; } }
    if (again && k != null) {
      n = +t[k] || 0;
      if (n < 3) {
        t[k] = n + 1;
        rest.splice(Math.min(5, rest.length), 0, k);
      }
    }
    return { q: rest, times: t };
  }

  /* ------------------------------------------------------------- 인쇄 */

  /* 구문 영어: «/» 를 빈칸으로 · 빈칸 무리 하나로 */
  function sayText(e) { return str(e).replace(/\//g, ' ').replace(/\s+/g, ' ').replace(/^\s+|\s+$/g, ''); }
  /* 따라 말하기 덩어리: «/» 로 나눔(빈 것 뺌) */
  function sayParts(e) {
    var a = str(e).split('/'), o = [], i, v;
    for (i = 0; i < a.length; i += 1) {
      v = a[i].replace(/\s+/g, ' ').replace(/^\s+|\s+$/g, '');
      if (v) o.push(v);
    }
    return o;
  }
  /* 히즈북스 구문 시험지와 같은 낱말 나눔 */
  function words(en) {
    var a = str(en).split(' '), o = [], i;
    for (i = 0; i < a.length; i += 1) { if (a[i].trim().length) o.push(a[i]); }
    return o;
  }
  var PR_LABEL = {
    voc: { ko: '뜻 쓰기', en: '영어 쓰기', mix: '섞어서' },
    gu: { mean: '의미 쓰기', write: '영작 (한글 → 영어)', blank: '빈칸 채우기', scr: '어순 배열' },
    gram: { gram: '괄호 고르기 · 고쳐 쓰기' }
  };
  /* 시험지 문항 · 정답: opt = {keys(기본 전부) · shuffle(기본 참) · rnd} · 섞은 뒤 번호 1부터 */
  function setPrint(set, mode, opt) {
    var kind, items, keys, list = [], q = [], a = [], i, it, no, f, en, ws, nb, idx, mk, wl, j, sw, label;
    set = isObj(set) ? set : {};
    opt = isObj(opt) ? opt : {};
    kind = str(set.kind);
    items = isArr(set.items) ? set.items : [];
    keys = isArr(opt.keys) ? opt.keys : null;
    if (kind === 'voc') { if (!has(PR_LABEL.voc, mode)) mode = 'ko'; }
    else if (kind === 'gu') { if (!has(PR_LABEL.gu, mode)) mode = 'mean'; }
    else { kind = 'gram'; mode = 'gram'; }
    label = PR_LABEL[kind][mode];
    for (i = 0; i < items.length; i += 1) {
      it = items[i];
      if (!isObj(it)) continue;
      if (keys && keys.indexOf(it.k) < 0) continue;
      list.push(it);
    }
    if (opt.shuffle !== false) shuffle(list, opt.rnd);
    for (i = 0; i < list.length; i += 1) {
      it = list[i];
      no = i + 1;
      if (kind === 'voc') {
        f = mode === 'mix' ? (i % 2 === 0 ? 'ko' : 'en') : mode;
        if (f === 'ko') {
          q.push(mode === 'mix' ? { no: no, f: f, show: str(it.w) } : { no: no, show: str(it.w) });
          a.push(mode === 'mix' ? { no: no, f: f, show: str(it.w), ans: str(it.m) } : { no: no, show: str(it.w), ans: str(it.m) });
        } else {
          q.push(mode === 'mix' ? { no: no, f: f, show: str(it.m) } : { no: no, show: str(it.m) });
          a.push(mode === 'mix' ? { no: no, f: f, show: str(it.m), ans: str(it.w) } : { no: no, show: str(it.m), ans: str(it.w) });
        }
      } else if (kind === 'gu') {
        en = sayText(it.e);
        if (mode === 'mean') {
          q.push({ no: no, show: en });
          a.push({ no: no, show: en, ans: str(it.t) });
        } else if (mode === 'write') {
          q.push({ no: no, show: str(it.t) });
          a.push({ no: no, show: str(it.t), ans: en });
        } else if (mode === 'blank') {
          ws = words(en);
          nb = Math.max(1, Math.round(ws.length * 0.4));
          idx = [];
          for (j = 1; j < ws.length; j += 1) idx.push(j);
          shuffle(idx, opt.rnd);
          idx = idx.slice(0, nb);
          mk = {};
          for (j = 0; j < idx.length; j += 1) mk[idx[j]] = 1;
          wl = [];
          for (j = 0; j < ws.length; j += 1) wl.push({ w: ws[j], b: !!mk[j] });
          q.push({ no: no, words: wl, ko: str(it.t) });
          a.push({ no: no, words: wl.map(function (x) { return { w: x.w, b: x.b }; }), ko: str(it.t) });
        } else {
          ws = words(en);
          sw = shuffle(ws.slice(), opt.rnd);
          if (sw.length > 1 && sw.join(' ') === ws.join(' ')) { j = sw[0]; sw[0] = sw[1]; sw[1] = j; }
          q.push({ no: no, ko: str(it.t), toks: sw });
          a.push({ no: no, ans: en });
        }
      } else {
        f = gramParts(it.s).f;
        q.push({ no: no, s: str(it.s), f: f });
        a.push({ no: no, s: str(it.s), f: f, ans: str(it.a), x: str(it.x) });
      }
    }
    return { label: label, count: q.length, q: q, a: a };
  }

  /* ------------------------------------------------------------- 소리 · 녹음 꼴 */

  /* 소리(11-18 점수로 고름): 영어 목소리만 · en-US +40 · 다른 en +20 · 좋은 이름 +15 · 사람에 가까운 판(고급 · 자연스러운 목소리) +10(12-26) · 폰 안 목소리 +5 · 기본 +3 ·
     장난 · 기계 목소리(아이폰 · 맥 목록에 en-US 로 들어 있음) -100(다른 영어 목소리가 하나도 없을 때만 걸림) · 같으면 목록 차례 · 없으면 null(소리 단추 숨김)
     말 빠르기는 화면(느리게 0.7 · 보통 0.9 · 빠르게 1.0) */
  var SAY_JOKE = /\b(albert|bad news|bahh|bells|boing|bubbles|cellos|good news|jester|organ|pipe organ|superstar|trinoids|whisper|wobble|zarvox|deranged|hysterical|princess|ralph|fred|junior|kathy|eddy|flo|grandma|grandpa|reed|rocko|sandy|shelley)\b/i;
  var SAY_GOOD = /\b(google|samantha|enhanced|premium|natural|neural|siri|ava|allison|aaron|nicky|susan|zoe|evan|nathan|tom|joelle|noelle)\b/i;
  var SAY_BEST = /premium|enhanced|natural|neural/i;
  function sayScore(v) {
    var lang = str(v && v.lang), nm = str(v && v.name), s;
    if (!v || !/^en/i.test(lang)) return null;
    s = /^en[-_]us/i.test(lang) ? 40 : 20;
    if (SAY_GOOD.test(nm)) s += 15;
    if (SAY_BEST.test(nm + ' ' + str(v.voiceURI))) s += 10;
    if (v.localService) s += 5;
    if (v['default']) s += 3;
    if (SAY_JOKE.test(nm)) s -= 100;
    return s;
  }
  function sayVoice(voices) {
    var best = null, bs = 0, i, s, n;
    n = voices && typeof voices.length === 'number' ? voices.length : 0;
    for (i = 0; i < n; i += 1) {
      s = sayScore(voices[i]);
      if (s === null) continue;
      if (best === null || s > bs) { best = voices[i]; bs = s; }
    }
    return best;
  }
  /* 녹음 꼴: webm(opus) → mp4 → ''(기본) */
  function recMime(MR) {
    var c = ['audio/webm;codecs=opus', 'audio/mp4'], i;
    if (!MR || typeof MR.isTypeSupported !== 'function') return '';
    for (i = 0; i < c.length; i += 1) {
      try { if (MR.isTypeSupported(c[i])) return c[i]; } catch (e) { /* 없음 */ }
    }
    return '';
  }
  /* 올릴 꼴: codecs 뗀 셋 가운데 하나 · 밖이면 ''(못 올림) */
  function recBase(mime) {
    var m = str(mime).split(';')[0].replace(/\s+/g, '').toLowerCase();
    return REC_TYPES.indexOf(m) >= 0 ? m : '';
  }

  /* ------------------------------------------------------------- 말하기 확인(11-18 · 폰 안 음성 인식 · 돈 0 · 우리 셈)
     spkCan(env) = 'ok' 또는 안 되는 까닭 · spkWords(글) = 맞춘 낱말 · spkScore(목표, 들린 후보들, 몇 번째) = 낱말마다 맞음/빠짐 */

  /* env = {api(SpeechRecognition 있음) · pv(미리 보기) · ua · platform · touch(maxTouchPoints) · standalone(홈 화면 앱) · off(이 탭에서 실패함)}
     아이폰 · 아이패드 홈 화면 앱은 애플이 음성 인식을 아직 안 엶(WebKit bug 225298) · 앱 안 브라우저(카톡 · 네이버 · 라인 · 인스타 · 페북 · 다음 · 에브리타임 · 안드로이드 wv) 안 씀 */
  function spkCan(e) {
    var ua, ios;
    e = isObj(e) ? e : {};
    if (!e.api) return 'api';
    if (e.pv) return 'preview';
    ua = str(e.ua);
    if (/KAKAOTALK|NAVER\(inapp|Line\/|Instagram|FBAN|FBAV|DaumApps|everytimeApp/i.test(ua) || (/Android/i.test(ua) && /; wv\)/.test(ua))) return 'inapp';
    ios = /iPhone|iPad|iPod/.test(ua) || (str(e.platform) === 'MacIntel' && (+e.touch || 0) > 1);
    if (ios && e.standalone) return 'pwa';
    if (e.off) return 'off';
    return 'ok';
  }
  var SPK_ONES = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve', 'thirteen',
                  'fourteen', 'fifteen', 'sixteen', 'seventeen', 'eighteen', 'nineteen'];
  var SPK_TENS = ['', '', 'twenty', 'thirty', 'forty', 'fifty', 'sixty', 'seventy', 'eighty', 'ninety'];
  var SPK_ORD = { one: 'first', two: 'second', three: 'third', five: 'fifth', eight: 'eighth', nine: 'ninth', twelve: 'twelfth', twenty: 'twentieth', thirty: 'thirtieth' };
  var SPK_IS = { it: 1, he: 1, she: 1, that: 1, what: 1, there: 1, here: 1, who: 1, where: 1, how: 1 };
  /* 같은 소리 묶음(묶음 첫 낱말로 맞춤) */
  var SPK_SAME = 'to too two|for four|there their|hear here|know no|by buy bye|right write|new knew|one won|see sea|be bee|i eye|our hour|wear where|' +
    'weather whether|whole hole|peace piece|week weak|meet meat|would wood|which witch|ate eight|made maid|mail male|flower flour|sun son|blue blew|' +
    'threw through|pair pear|sale sail|tail tale|road rode|allowed aloud|' +
    'steal steel|role roll|dear deer|plain plane|wait weight|waste waist|night knight|cell sell|fair fare|hair hare|heal heel|higher hire|' +
    'peak peek|principal principle|stair stare';
  var SPK_HM = {};
  (function () {
    var g = SPK_SAME.split('|'), i, j, a;
    for (i = 0; i < g.length; i += 1) { a = g[i].split(' '); for (j = 0; j < a.length; j += 1) SPK_HM[a[j]] = a[0]; }
  })();
  /* 0~999 → 낱말 */
  function spkNum(n) {
    var o = [], h = Math.floor(n / 100), r = n % 100;
    if (n === 0) return ['zero'];
    if (h) o.push(SPK_ONES[h], 'hundred');
    if (r >= 20) { o.push(SPK_TENS[Math.floor(r / 10)]); if (r % 10) o.push(SPK_ONES[r % 10]); } else if (r > 0) o.push(SPK_ONES[r]);
    return o;
  }
  /* 1st~31st → 낱말 */
  function spkOrd(n) {
    var o = spkNum(n), l = o[o.length - 1];
    o[o.length - 1] = has(SPK_ORD, l) ? SPK_ORD[l] : l + 'th';
    return o;
  }
  /* 영국 철자 → 미국 철자(양쪽에 똑같이 · 검수 A3): -our → -or(5자 이상 · colour · neighbourhood · favourite) ·
     -tre → -ter(centre · theatre · metre · litre) · grey → gray · -ise → -ize(7자 이상 · realise · organisation · apologising) */
  var SPK_OUR_NO = { flour: 1, scour: 1, devour: 1, detour: 1, contour: 1, velour: 1, amour: 1, paramour: 1, troubadour: 1 };
  var SPK_ISE_NO = { otherwise: 1, likewise: 1, clockwise: 1, exercise: 1, surprise: 1, promise: 1, premise: 1, compromise: 1, enterprise: 1,
                     expertise: 1, franchise: 1, merchandise: 1, paradise: 1, precise: 1, concise: 1, despise: 1, comprise: 1, disguise: 1,
                     chastise: 1, treatise: 1, tortoise: 1, porpoise: 1, turquoise: 1, advertise: 1, supervise: 1, televise: 1, improvise: 1 };
  function spkUs(w) {
    var m = /^([a-z]{2,})our(s|ed|ing|er|ers|ite|ites|able|ably|ful|less|hood|hoods|ist|ists)?$/.exec(w);
    if (m && (m[1] + 'our').length >= 5 && !has(SPK_OUR_NO, m[1] + 'our')) return m[1] + 'or' + (m[2] || '');
    m = /^([a-z]{2,})tre(s|d)?$/.exec(w);
    if (m && (m[1] + 'tre').length >= 5) return m[1] + 'ter' + (m[2] === 'd' ? 'ed' : (m[2] || ''));
    m = /^grey(s|er|est|ish|ness)?$/.exec(w);
    if (m) return 'gray' + (m[1] || '');
    m = /^([a-z]{3,})is(e|ed|es|ing|er|ers|ation|ations)$/.exec(w);
    if (m && (m[1] + 'ise').length >= 7 && !has(SPK_ISE_NO, m[1] + 'ise')) return m[1] + 'iz' + m[2];
    return w;
  }
  /* 소유 's(it's · he's 같은 줄임말 말고): X's = X · Xs(friend's ↔ friends ↔ friend · 검수 A3) · 아포스트로피 없는 복수는 그대로 다름 */
  function spkPos(t) {
    var a = t.split('|'), o = t, i;
    for (i = 0; i < a.length; i += 1) { if (a[i] && o.split('|').indexOf(a[i] + 's') < 0) o += '|' + a[i] + 's'; }
    return o;
  }
  /* 조각 하나(소문자 · a-z 0-9 ') → 낱말들 · 대안은 «|»(’d = would|had · it’s = is|has · Tom’s = tom|toms) */
  function spkOne(w) {
    var m, b;
    w = str(w).replace(/^'+/g, '');
    if (/[a-z0-9]s'+$/.test(w)) w = w.replace(/s'+$/, "'s"); /* 복수 소유 students' = student's */
    w = w.replace(/'+$/g, '');
    if (!w) return [];
    if (w === "can't" || w === 'cannot') return ['can', 'not'];
    if (w === "won't") return ['will', 'not'];
    if (w === "shan't") return ['shall', 'not'];
    if (w === "let's") return ['let', 'us'];
    if (w === 'ok') return ['okay']; /* OK · O.K. = okay */
    if (/n't$/.test(w) && w.length > 3) return spkOne(w.slice(0, -3)).concat(['not']);
    m = /^(.+)'(re|ve|ll|m|d|s)$/.exec(w);
    if (m) {
      b = spkOne(m[1]);
      if (m[2] === 're') return b.concat(['are']);
      if (m[2] === 've') return b.concat(['have']);
      if (m[2] === 'll') return b.concat(['will']);
      if (m[2] === 'm') return b.concat(['am']);
      if (m[2] === 'd') return b.concat(['would|had']);
      if (has(SPK_IS, m[1])) return b.concat(['is|has']);
      if (b.length) b[b.length - 1] = spkPos(b[b.length - 1]); /* 그 밖 's = 소유 · X|Xs */
      return b;
    }
    w = w.replace(/'/g, '');
    if (!w) return [];
    m = /^(\d{1,2})(st|nd|rd|th)$/.exec(w);
    if (m && +m[1] >= 1 && +m[1] <= 31) return spkOrd(+m[1]);
    if (/^\d{1,3}$/.test(w)) return spkNum(+w);
    return [spkUs(w)];
  }
  function spkCanon(t) {
    var a = t.split('|'), i;
    for (i = 0; i < a.length; i += 1) { if (has(SPK_HM, a[i])) a[i] = SPK_HM[a[i]]; }
    return a.join('|');
  }
  /* 겉 낱말 하나 → 맞춘 낱말들: NFC · 둥근 따옴표 → ' · 소문자 · 1,000 → 1000 · 점 약어(U.S. · a.m.) → 붙임 · 한 글자 붙임표(e-mail · T-shirt) → 붙임 ·
     % → percent · «/» 와 붙임표 · 줄표 → 빈칸 · a-z 0-9 ' 빈칸 밖 지움 */
  function spkToks(s) {
    var o = [], a, i, j, b;
    s = nfc(s).replace(/[‘’ʼ′`´]/g, "'").toLowerCase()
      .replace(/(\d),(?=\d{3}(?!\d))/g, '$1')
      .replace(/(^|[^a-z0-9'])((?:[a-z]\.){2,})/g, function (x, p, q) { return p + q.replace(/\./g, ''); })
      .replace(/(^|[^a-z0-9'])([a-z])[\-‐‑](?=[a-z]{2})/g, '$1$2')
      .replace(/%/g, ' percent ').replace(/[\/\-‐-―−]/g, ' ').replace(/[^a-z0-9' ]+/g, ' ');
    a = s.split(' ');
    for (i = 0; i < a.length; i += 1) {
      if (!a[i]) continue;
      b = spkOne(a[i]);
      for (j = 0; j < b.length; j += 1) { if (b[j]) o.push(spkCanon(b[j])); }
    }
    return o;
  }
  /* 글 → 겉 낱말(화면에 보일 것 · «/» 뺀 빈칸 나눔) + 맞춘 낱말마다 어느 겉 낱말인지 */
  function spkSplit(text) {
    var words = sayText(text) ? sayText(text).split(' ') : [], toks = [], i, j, t;
    for (i = 0; i < words.length; i += 1) {
      t = spkToks(words[i]);
      for (j = 0; j < t.length; j += 1) toks.push({ w: t[j], s: i });
    }
    return { words: words, toks: toks };
  }
  function spkWords(text) {
    var a = str(text).replace(/\s+/g, ' ').split(' '), o = [], i;
    for (i = 0; i < a.length; i += 1) { if (a[i]) o = o.concat(spkToks(a[i])); }
    return o;
  }
  /* 편집 거리(cap 넘으면 cap+1) */
  function spkLev(a, b, cap) {
    var n = a.length, m = b.length, p = [], q, i, j, lo, c;
    if (Math.abs(n - m) > cap) return cap + 1;
    for (j = 0; j <= m; j += 1) p.push(j);
    for (i = 1; i <= n; i += 1) {
      q = [i]; lo = i;
      for (j = 1; j <= m; j += 1) {
        c = Math.min(p[j] + 1, q[j - 1] + 1, p[j - 1] + (a.charAt(i - 1) === b.charAt(j - 1) ? 0 : 1));
        q.push(c);
        if (c < lo) lo = c;
      }
      if (lo > cap) return cap + 1;
      p = q;
    }
    return p[m];
  }
  /* 끝 -s · -es · -ed · -d 만 다른 꼴(walk · walks · student · students · remember · remembered)은 문법 차이 = 오타로 봐주지 않음 */
  function spkStems(w) {
    var o = [w];
    if (/s$/.test(w)) o.push(w.slice(0, -1));
    if (/es$/.test(w)) o.push(w.slice(0, -2));
    if (/ed$/.test(w)) o.push(w.slice(0, -2));
    if (/d$/.test(w)) o.push(w.slice(0, -1));
    return o;
  }
  function spkForm(p, q) {
    var a = spkStems(p), b = spkStems(q), i, j;
    for (i = 0; i < a.length; i += 1) { for (j = 0; j < b.length; j += 1) { if (a[i] && a[i] === b[j]) return true; } }
    return false;
  }
  /* 낱말 같음: 같음 · 같은 소리(이미 맞춤) · 대안 하나 · 둘 다 6자 이상이고 편집 거리 1 이하 · 둘 다 9자 이상이고 2 이하
     (숫자 든 낱말 · 끝 -s -es -ed -d 만 다른 꼴은 오타 봐주기 없음 · 5자 이하는 같아야 함: come · came · than · then) */
  /* 이름(검수 A3 · A4): 첫 글자가 같고 로마자 oo → u · ee → i 로 맞춘 뒤 편집 거리로 셈
     nm 1(문장 가운데 대문자 낱말) = 2 이하(짧은 쪽이 3자 이하면 1 이하 · Yeonwoo ↔ Yonu) · nm 2(문장 첫 이름 후보) = 1 이하만(Minsoo ↔ Minsu · Jiwoo ↔ Jiu · Music ↔ Magic 은 다름)
     끝 -s -es -ed -d 만 다른 꼴 · 숫자 든 낱말은 이름이어도 봐주지 않음 */
  function spkNmFold(w) { return w.replace(/oo/g, 'u').replace(/ee/g, 'i'); }
  function spkNameEq(p, q, nm) {
    var a, b, d;
    if (!p || !q || p.charAt(0) !== q.charAt(0) || /\d/.test(p + q) || spkForm(p, q)) return false;
    a = spkNmFold(p); b = spkNmFold(q);
    d = spkLev(a, b, 2);
    if (nm === 2) return d <= 1;
    return d <= 1 || (d <= 2 && Math.min(a.length, b.length) >= 4);
  }
  /* nm = 0 이름 아님 · 1 문장 가운데 이름 · 2 문장 첫 이름 후보(spkNames) */
  function spkEq(a, b, nm) {
    var x = a.split('|'), y = b.split('|'), i, j, p, q, d;
    for (i = 0; i < x.length; i += 1) {
      for (j = 0; j < y.length; j += 1) {
        p = x[i]; q = y[j];
        if (p === q) return true;
        if (p.length >= 6 && q.length >= 6 && !/\d/.test(p + q) && !spkForm(p, q)) {
          d = spkLev(p, q, 2);
          if (d <= 1 || (d <= 2 && p.length >= 9 && q.length >= 9)) return true;
        }
        if (nm && spkNameEq(p, q, nm)) return true;
      }
    }
    return false;
  }
  /* 문장 첫 낱말로 흔한 말(이 말로 시작하면 이름으로 안 봄 · 문장 가운데 대문자 낱말은 목록 상관없이 이름(1)) */
  var SPK_LEAD = {};
  (function () {
    var a = ('the a an i you he she it we they this that these those there here my your his her its our their me him us them ' +
      'what when where why how who whom whose which if because after before as while although though since so but and or nor yet ' +
      'in on at for with to from by of about into onto over under up down out off through during without within between among around ' +
      'across along against toward towards behind beyond near like unlike than until unless whether ' +
      'many most some all every each any both either neither no not none one two three four five ten ' +
      'today yesterday tomorrow tonight last next first second third then now also however therefore instead still even just only once ' +
      'soon later finally again always never often sometimes usually maybe perhaps actually yes yeah oh well wow hey hi hello thanks thank sorry ' +
      'please let do does did can could will would should shall may might must have has had is are was were be been being am ' +
      'go come give take look listen read write make put keep tell ask try think open close turn stop wait walk run sit stand get see say ' +
      'find help bring show call check use choose answer follow imagine remember know want need love such other another more less few much ' +
      'very too everyone everybody everything someone somebody something anyone anybody anything nobody nothing people dear').split(' '), i;
    for (i = 0; i < a.length; i += 1) SPK_LEAD[a[i]] = 1;
  })();
  /* 겉 낱말 → 이름인지: 0 아님 · 1 문장 가운데 대문자 낱말 · 2 문장 첫 이름 후보(검수 A4)
     원래 글에서 대문자로 시작 · I 와 다 대문자인 말(TV · USA) 빼고 · 문장 첫 낱말은 흔한 첫 낱말이 아니고 끝이 s 가 아닐 때만 2(Cats · Dogs · James = 0) */
  function spkNames(words) {
    var o = [], i, w, c, st, k, k0;
    for (i = 0; i < words.length; i += 1) {
      w = nfc(words[i]);
      c = w.replace(/^[^A-Za-z]+/, '');
      st = i === 0 || /[.?!:]['"’”)\]]*$/.test(nfc(words[i - 1])) || /^["“‘']/.test(w);
      if (!/^[A-Z]/.test(c) || /^I(?![A-Za-z])/.test(c) || !/[a-z]/.test(c)) { o.push(0); continue; }
      if (!st) { o.push(1); continue; }
      k0 = c.replace(/[‘’ʼ′`´]/g, "'").toLowerCase().replace(/[^a-z'].*$/, '');
      k = k0 ? (spkOne(k0)[0] || '').split('|')[0] : '';
      o.push(!k || has(SPK_LEAD, k) || /s$/.test(k) || /s'+$/.test(k0) ? 0 : 2); /* Cats' 같은 복수 소유도 0 */
    }
    return o;
  }
  /* 맞춤(LCS · 맞은 수가 가장 많게) → 목표 낱말마다 1/0 · nm = 목표 낱말마다 이름 표시(0 · 1 · 2 · spkNames) */
  function spkAlign(tw, hw, nm) {
    var n = tw.length, m = hw.length, T = [], i, j, mk = [], hit = 0, e;
    nm = nm || [];
    for (i = 0; i <= n; i += 1) { T.push([]); for (j = 0; j <= m; j += 1) T[i].push(0); }
    for (i = n - 1; i >= 0; i -= 1) {
      for (j = m - 1; j >= 0; j -= 1) {
        T[i][j] = Math.max(T[i + 1][j], T[i][j + 1], spkEq(tw[i], hw[j], nm[i]) ? T[i + 1][j + 1] + 1 : 0);
      }
    }
    for (i = 0; i < n; i += 1) mk.push(0);
    i = 0; j = 0;
    while (i < n && j < m) {
      e = spkEq(tw[i], hw[j], nm[i]);
      if (e && T[i][j] === T[i + 1][j + 1] + 1) { mk[i] = 1; hit += 1; i += 1; j += 1; }
      else if (T[i + 1][j] >= T[i][j + 1]) i += 1;
      else j += 1;
    }
    return { mk: mk, hit: hit };
  }
  /* 통과 기준: 낱말 3개 이하면 전부 · 그 위는 80% 올림 · 3번째 시도부터 70% 올림(정수 셈) */
  function spkNeed(n, tryNo) {
    n = Math.max(0, Math.floor(+n || 0));
    if (n <= 3) return n;
    return (Math.floor(+tryNo || 1) >= 3) ? Math.floor((n * 7 + 9) / 10) : Math.floor((n * 8 + 9) / 10);
  }
  /* 목표 글 · 들린 후보(최대 5 · 가장 많이 맞는 것) · 몇 번째 시도(1부터) →
     {n, hit, need, pass, marks(맞춘 낱말마다), words(겉 낱말), wm(겉 낱말마다 · 그 안 낱말이 다 맞아야 1), miss(빠진 겉 낱말 수), heard} */
  function spkScore(target, heard, tryNo) {
    var sp = spkSplit(target), tw = [], nm = [], sn = spkNames(sp.words), alts, best = null, i, r, n, wm = [], miss = 0, need;
    for (i = 0; i < sp.toks.length; i += 1) { tw.push(sp.toks[i].w); nm.push(sn[sp.toks[i].s] || 0); }
    n = tw.length;
    alts = isArr(heard) ? heard : (heard == null ? [] : [heard]);
    for (i = 0; i < alts.length && i < 5; i += 1) {
      r = spkAlign(tw, spkWords(alts[i]), nm);
      if (!best || r.hit > best.hit) { best = r; best.heard = str(alts[i]).replace(/\s+/g, ' ').replace(/^\s+|\s+$/g, ''); }
    }
    if (!best) { best = spkAlign(tw, [], nm); best.heard = ''; }
    for (i = 0; i < sp.words.length; i += 1) wm.push(1);
    for (i = 0; i < n; i += 1) { if (!best.mk[i]) wm[sp.toks[i].s] = 0; }
    for (i = 0; i < wm.length; i += 1) { if (!wm[i]) miss += 1; }
    tryNo = Math.max(1, Math.floor(+tryNo || 1));
    need = spkNeed(n, tryNo);
    /* 맞출 영어 낱말이 없는 문장은 통과 없음(화면은 그 문장을 스스로 확인으로) */
    return { n: n, hit: best.hit, need: need, pass: n > 0 && best.hit >= need, marks: best.mk, words: sp.words, wm: wm, miss: miss, heard: best.heard };
  }

  /* ------------------------------------------------------------- 쓰기 오답 · 문항 차례(11-18) */

  /* 내 답 · 바른 답의 다른 글자(둘 중 하나가 40자 넘으면 낱말) · 대소문자는 같게 봄 · 우리 식 LCS
     → {u: 'c'|'w', same(같은 수), a: [{t, d}](내 답 조각 · d 1 = 다름), b: [{t, d}](바른 답)} */
  function setDiff(mine, right) {
    var A = str(mine), B = str(right), wm = A.length > 40 || B.length > 40, ua, ub, n, m, T = [], i, j, fa = [], fb = [], same = 0;
    function units(s) {
      var a = wm ? s.replace(/\s+/g, ' ').replace(/^ | $/g, '').split(' ') : s.split(''), o = [], k;
      for (k = 0; k < a.length; k += 1) { if (a[k] !== '') o.push(a[k]); }
      return o;
    }
    function low(s) { return s.replace(/[A-Z]/g, function (c) { return c.toLowerCase(); }); }
    function segs(u, f) {
      var o = [], k;
      function put(t, d) { if (o.length && o[o.length - 1].d === d) o[o.length - 1].t += t; else o.push({ t: t, d: d }); }
      for (k = 0; k < u.length; k += 1) {
        if (wm && k) put(' ', 0);
        put(u[k], f[k]);
      }
      return o;
    }
    ua = units(A); ub = units(B); n = ua.length; m = ub.length;
    for (i = 0; i <= n; i += 1) { T.push([]); for (j = 0; j <= m; j += 1) T[i].push(0); }
    for (i = n - 1; i >= 0; i -= 1) {
      for (j = m - 1; j >= 0; j -= 1) T[i][j] = low(ua[i]) === low(ub[j]) ? T[i + 1][j + 1] + 1 : Math.max(T[i + 1][j], T[i][j + 1]);
    }
    for (i = 0; i < n; i += 1) fa.push(1);
    for (j = 0; j < m; j += 1) fb.push(1);
    i = 0; j = 0;
    while (i < n && j < m) {
      if (low(ua[i]) === low(ub[j])) { fa[i] = 0; fb[j] = 0; same += 1; i += 1; j += 1; }
      else if (T[i + 1][j] >= T[i][j + 1]) i += 1;
      else j += 1;
    }
    return { u: wm ? 'w' : 'c', same: same, a: segs(ua, fa), b: segs(ub, fb) };
  }
  /* 화면 차례: 고르기(f 'c') 먼저 → 쓰기('w' · 'r') 나중 · 각 묶음 안은 서버 차례 · 돌려줌 = 서버 번호(p_i) 목록 */
  function setOrder(qs, n) {
    var a = [], b = [], i, len = isArr(qs) ? qs.length : 0;
    n = n == null ? len : Math.min(len, Math.max(0, Math.floor(+n || 0)));
    for (i = 0; i < n; i += 1) { if (isObj(qs[i]) && qs[i].f === 'c') a.push(i); else b.push(i); }
    return a.concat(b);
  }

  /* ------------------------------------------------------------- 학생: 서버 부르기 */

  /* 서버에 함수가 없거나 막힘: 404 · 401 · 403 · PGRST202 · 42883 */
  function gone(e) {
    return !!e && (e.status === 404 || e.status === 401 || e.status === 403 || e.code === 'PGRST202' || e.code === '42883');
  }
  function failOf(e) {
    if (gone(e)) return { ok: false, err: 'old' };
    return { ok: false, err: e && e.message === 'network' ? 'network' : 'error' };
  }
  function pv() { return !!w.__lecPvIn && !w.__lecPvSee; }   /* SE1(12-28) «학생으로 보기» = 부름(읽는 것만 서버까지 감 · class-see.js) */
  /* opt = Lec.rpc 옵션(F5 11-21: 숨을 때 · 화면을 거둘 때 외우기 표시 = {keepalive: true}) */
  function stuCall(fn, args, opt) {
    var p;
    if (pv()) return Promise.resolve({ ok: false, err: 'preview' }); /* 미리 보기 안쪽 = 부르지 않음 */
    try { p = opt ? Lec.rpc(fn, args, opt) : Lec.rpc(fn, args); } catch (e0) { return Promise.resolve(failOf(e0)); }
    return Promise.resolve(p).then(function (r) {
      return isObj(r) ? r : { ok: false, err: 'error' };
    }, failOf).then(null, function () { return { ok: false, err: 'error' }; });
  }
  function k0(key) { return key == null ? null : str(key); }

  var homeGone = false;
  /* 공부 묶음 목록 · 서버에 함수가 없으면(옛 SQL) 이 화면에서는 다시 안 부름 · 실패 = null · ok 아님 = 그 값 */
  function setHome(key) {
    var p;
    if (pv()) return Promise.resolve(null);
    if (homeGone || key == null || key === '') return Promise.resolve(null);
    try { p = Lec.rpc('lec_set_home', { p_key: str(key) }); } catch (e0) { return Promise.resolve(null); }
    return Promise.resolve(p).then(function (r) {
      return isObj(r) ? r : null;
    }, function (e) {
      if (gone(e)) homeGone = true;
      return null;
    }).then(null, function () { return null; });
  }
  /* LI1(12-27) 듣기(풀고 채점) · 수업 자료 · 화면 = class-lis.js · 서버에 함수가 없으면(옛 SQL) 이 화면에서는 다시 안 부름(null) */
  var moreGone = false;
  function more(key) {
    var p;
    if (pv() || moreGone || key == null || key === '') return Promise.resolve(null);
    try { p = Lec.rpc('lec_more', { p_key: str(key) }); } catch (e0) { return Promise.resolve(null); }
    return Promise.resolve(p).then(function (r) {
      return isObj(r) ? r : null;
    }, function (e) {
      if (gone(e)) moreGone = true;
      return null;
    }).then(null, function () { return null; });
  }
  function lisOpen(key, id) { return stuCall('lec_lis_open', { p_key: k0(key), p_id: id || null }); }
  /* d = {pick, seen, end, fix} · opt = {keepalive: true}(화면을 떠날 때) */
  function lisSave(key, id, d, opt) { return stuCall('lec_lis_save', { p_key: k0(key), p_id: id || null, p_d: d || {} }, opt); }
  /* OM1(12-30) OMR 채점 · 화면 = class-omr.js · 셈은 모두 서버 · d = {start, clk, pick, flag, at, lp, used, run, pz, end, fix, stp}(확인 시험 = {pick, vp, end}) · opt = {keepalive: true}(화면을 떠날 때) */
  function omrOpen(key, id) { return stuCall('lec_omr_open', { p_key: k0(key), p_id: id || null }); }
  function omrSave(key, id, d, opt) { return stuCall('lec_omr_save', { p_key: k0(key), p_id: id || null, p_d: d || {} }, opt); }
  function omrSelf(key) { return stuCall('lec_omr_self', { p_key: k0(key) }); }   /* SF1(12-31) 스스로 푸는 시험의 목록 {lv, rows} · 없는 서버 = err 'old' */
  function omrChk(key, id) { return stuCall('lec_omr_chk_open', { p_key: k0(key), p_id: id || null }); }
  function omrChkSave(key, id, d, opt) { return stuCall('lec_omr_chk_save', { p_key: k0(key), p_id: id || null, p_d: d || {} }, opt); }
  function docOpen(key, id) { return stuCall('lec_doc_open', { p_key: k0(key), p_id: id || null }); }
  /* 비공개 저장 곳의 잠깐 주소(6시간) 한 번에 받기 → {자리: 주소} · 이 학생이 볼 수 있는 것만 담김(서버가 기기 열쇠로 가름) · 못 받음 = null */
  function fileUrls(bucket, paths, key) {
    var p, ac = null;
    if (pv() || !paths || !paths.length) return Promise.resolve(null);
    if (Lec.DEMO) {
      if (w.__lecOffline || !w.LecMock || typeof w.LecMock.fileUrls !== 'function') return Promise.resolve(null);
      return new Promise(function (res) { setTimeout(function () { var o = null; try { o = w.LecMock.fileUrls(bucket, paths, str(key)); } catch (e) { if (w.console) w.console.error(e); } res(o); }, 80); });
    }
    if (typeof w.fetch !== 'function') return Promise.resolve(null);
    try {
      if (typeof w.AbortController === 'function') { ac = new w.AbortController(); setTimeout(function () { try { ac.abort(); } catch (e2) { /* 없음 */ } }, 15000); }   /* 15초 넘게 답이 없음 = 못 받은 것으로 */
      p = w.fetch(Lec.SUPA_URL + '/storage/v1/object/sign/' + bucket, {
        method: 'POST',
        signal: ac ? ac.signal : undefined,
        headers: { 'apikey': Lec.SUPA_KEY, 'Authorization': 'Bearer ' + Lec.SUPA_KEY, 'Content-Type': 'application/json', 'x-lec-key': str(key) },
        body: JSON.stringify({ expiresIn: 21600, paths: paths }),
        cache: 'no-store'
      });
    } catch (e1) { return Promise.resolve(null); }
    return Promise.resolve(p).then(function (r) { return r && r.ok ? r.json() : null; }).then(function (a) {
      var o = {}, i, n = 0;
      if (!isArr(a)) return null;
      for (i = 0; i < a.length; i += 1) { if (a[i] && a[i].path && a[i].signedURL) { o[a[i].path] = Lec.SUPA_URL + '/storage/v1' + a[i].signedURL; n += 1; } }
      return n ? o : null;
    }).then(null, function () { return null; });
  }
  function setItems(key, id) { return stuCall('lec_set_items', { p_key: k0(key), p_set: id || null }); }
  /* 표시: 0 다시 · 1 알아요 · 2 알아요 + 말해서 확인(구문 · 11-18) → 옛 서버가 2 를 'input' 으로 거절하면 2 → 1 로 바꿔 한 번 다시 보냄 */
  function setCard(key, id, marks, opt) {
    var m = isObj(marks) ? marks : {};
    return stuCall('lec_set_card', { p_key: k0(key), p_set: id || null, p_marks: m }, opt).then(function (r) {
      var m1 = {}, two = false, k;
      if (!r || r.ok || r.err !== 'input') return r;
      for (k in m) {
        if (!has(m, k)) continue;
        if (m[k] === 2) { two = true; m1[k] = 1; } else m1[k] = m[k];
      }
      if (!two) return r;
      return stuCall('lec_set_card', { p_key: k0(key), p_set: id || null, p_marks: m1 }, opt);
    });
  }
  function setTest(key, id) { return stuCall('lec_set_test', { p_key: k0(key), p_set: id || null }); }
  /* 2판(11-23) 지난 세트: 목록(40개) 다음부터 40개씩 · from = 이미 받은 수 · {ok, sets(목록과 같은 꼴), more(그 뒤 남은 수)} · 옛 서버 = 'old' */
  function setMore(key, from) { return stuCall('lec_set_more', { p_key: k0(key), p_from: Math.max(0, Math.floor(+from || 0)) }); }
  function setDue(key) { return stuCall('lec_set_due', { p_key: k0(key) }); }
  function setAns(key, tryId, i, v) {
    return stuCall('lec_set_ans', { p_key: k0(key), p_try: tryId || null, p_i: Math.floor(+i || 0), p_v: str(v) });
  }
  function recBegin(key, id, k, mime, bytes, ms) {
    return stuCall('lec_rec_begin', {
      p_key: k0(key), p_set: id || null, p_k: str(k), p_mime: str(mime),
      p_bytes: Math.max(0, Math.floor(+bytes || 0)), p_ms: Math.max(0, Math.round(+ms || 0))
    });
  }
  function recDone(key, recId) { return stuCall('lec_rec_done', { p_key: k0(key), p_id: recId || null }); }
  /* 녹음 파일 올리기(Storage · 비공개 버킷 lec-rec · 표가 열린 이름으로 한 번 · 덮어쓰기 없음) */
  function recPut(path, blob, mime) {
    var base = recBase(mime), size = blob && typeof blob.size === 'number' ? blob.size : 0, M = w.LecMock, p;
    if (pv()) return Promise.resolve({ ok: false, err: 'preview' });
    if (!base) return Promise.resolve({ ok: false, err: 'mime' });
    if (!REC_PATH.test(str(path))) return Promise.resolve({ ok: false, err: 'upload', status: 0 });
    if (w.__lecOffline) return Promise.resolve({ ok: false, err: 'network' });
    if (Lec.DEMO) {
      if (!M || typeof M.recPut !== 'function') return Promise.resolve({ ok: false, err: 'upload', status: 0 });
      try { p = M.recPut(str(path), size, base); } catch (e0) { return Promise.resolve({ ok: false, err: 'upload', status: (e0 && e0.status) || 0 }); }
      return Promise.resolve(p).then(function () {
        return w.__lecOffline ? { ok: false, err: 'network' } : { ok: true };
      }, function (e) {
        return { ok: false, err: 'upload', status: (e && e.status) || 0 };
      });
    }
    if (typeof w.fetch !== 'function') return Promise.resolve({ ok: false, err: 'network' });
    try {
      p = w.fetch(Lec.SUPA_URL + '/storage/v1/object/lec-rec/' + str(path), {
        method: 'POST',
        headers: { 'apikey': Lec.SUPA_KEY, 'Authorization': 'Bearer ' + Lec.SUPA_KEY, 'Content-Type': base, 'x-upsert': 'false' },
        body: blob,
        cache: 'no-store'
      });
    } catch (e1) { return Promise.resolve({ ok: false, err: 'network' }); }
    return Promise.resolve(p).then(function (r) {
      return r && r.ok ? { ok: true } : { ok: false, err: 'upload', status: (r && r.status) || 0 };
    }, function () {
      return { ok: false, err: 'network' };
    }).then(null, function () { return { ok: false, err: 'upload', status: 0 }; });
  }
  /* 녹음 보내기 = 표 받기 → 올리기 → 냄(앞 단계 err 그대로) */
  function recSend(key, id, k, blob, mime, ms) {
    var base = recBase(mime), size = blob && typeof blob.size === 'number' ? blob.size : 0;
    if (pv()) return Promise.resolve({ ok: false, err: 'preview' });
    if (!base) return Promise.resolve({ ok: false, err: 'mime' });
    return recBegin(key, id, k, base, size, ms).then(function (b) {
      if (!b || !b.ok) return b || { ok: false, err: 'error' };
      return recPut(b.path, blob, base).then(function (u) {
        if (!u.ok) return u;
        return recDone(key, b.id);
      });
    }).then(null, function () { return { ok: false, err: 'error' }; });
  }

  /* ------------------------------------------------------------- 선생님(관리자): 서버 부르기 */

  function staffGone(e) {
    if (typeof Lec.rngGoneErr === 'function') return Lec.rngGoneErr(e);
    return !!e && (e.status === 404 || e.code === 'PGRST202' || e.code === 'PGRST205' || e.code === '42883' || e.code === '42P01');
  }
  /* call(fn, args) = 선생님 화면의 서버 부르기(Promise) · 늘 {ok, …} · 실패 = 'old' | 'network' | 'error' | 'forbidden' … */
  function staffCall(call, fn, args) {
    var p;
    if (typeof call !== 'function') return Promise.resolve({ ok: false, err: 'network' });
    try { p = call(fn, args); } catch (e0) { return Promise.resolve(staffGone(e0) ? { ok: false, err: 'old' } : { ok: false, err: 'error' }); }
    return Promise.resolve(p).then(function (r) {
      return isObj(r) ? r : { ok: false, err: 'error' };
    }, function (e) {
      if (staffGone(e)) return { ok: false, err: 'old' };
      return { ok: false, err: e && e.message === 'network' ? 'network' : 'error' };
    }).then(null, function () { return { ok: false, err: 'error' }; });
  }
  function setListStaff(call) {
    return staffCall(call, 'lec_set_list_staff', {}).then(function (r) {
      return r.ok && !isArr(r.items) ? { ok: false, err: 'error' } : r;
    });
  }
  function setGet(call, id) { return staffCall(call, 'lec_set_get', { p_set: id || null }); }
  /* o = {id(null = 새로), kind, title, cls, on('YYYY-MM-DD' | null = 오늘 · 고칠 때 null = 그대로), items} ·
     p_pick 은 늘 null(§8-252 ★ 고르기 없앰 · 새 서버는 안 봄 · 옛 서버는 앞 두 문장) */
  function setPut(call, o) {
    var cls = [], i;
    o = isObj(o) ? o : {};
    if (isArr(o.cls)) { for (i = 0; i < o.cls.length; i += 1) cls.push(str(o.cls[i])); }
    return staffCall(call, 'lec_set_put', {
      p_id: o.id || null, p_kind: str(o.kind), p_title: str(o.title), p_cls: cls, p_on: o.on || null,
      p_items: isArr(o.items) ? o.items : [], p_pick: null
    });
  }
  function setHide(call, id, on) { return staffCall(call, 'lec_set_hide', { p_set: id || null, p_hidden: !!on }); }
  /* 시험 문항 수(11-18 · 구문은 11-23 종이 시험지 문항 수): n = 1 ~ 99999 · null · '' = 전부 · 옛 서버(함수 없음) = 'old' ·
     세트마다 한도(어휘 · 문법 300 · 구문 300 과 문장 수 가운데 큰 수)는 서버가 봄('input') */
  function setTestN(call, id, n) {
    var v = (n == null || n === '') ? null : Math.floor(+n);
    if (v !== null && !(v >= 1 && v <= 99999)) return Promise.resolve({ ok: false, err: 'input' });
    return staffCall(call, 'lec_set_testn', { p_set: id || null, p_n: v });
  }
  /* 스피킹 문장 수(§8-252 · 구문만): n = 1 ~ 99999 · null · '' · 0 = 전부(null 을 보냄) · 돌려줌 {ok, rec_n(null = 전부)} · 옛 서버(함수 없음) = 'old' */
  function setRecN(call, id, n) {
    var v = (n == null || n === '' || +n === 0) ? null : Math.floor(+n);
    if (v !== null && !(v >= 1 && v <= 99999)) return Promise.resolve({ ok: false, err: 'input' });
    return staffCall(call, 'lec_set_recn', { p_set: id || null, p_n: v });
  }
  /* 통과 기준(%) · 답 시간(SP1 12-29 · 어휘 · 문법만): pc = 70 ~ 100 · null = 90 / t = 0 ~ 3 · null = 없음 ·
     돌려줌 {ok, pass_pc, ans_t, up(이 바꿈으로 바로 통과한 학생 수 · 올리면 0 · 이미 통과한 학생은 그대로)} · 옛 서버(함수 없음) = 'old' */
  function setPass(call, id, pc, t) {
    var a = (pc == null || pc === '') ? null : Math.floor(+pc), b = (t == null || t === '') ? null : Math.floor(+t);
    if ((a !== null && !(a >= 70 && a <= 100)) || (b !== null && !(b >= 0 && b <= 3))) return Promise.resolve({ ok: false, err: 'input' });
    return staffCall(call, 'lec_set_pass', { p_set: id || null, p_pc: a, p_t: b });
  }
  function setDel(call, id) { return staffCall(call, 'lec_set_del', { p_set: id || null }); }
  function setStaff(call, id) { return staffCall(call, 'lec_set_staff', { p_set: id || null }); }
  /* 구문 세트 한 문장의 녹음(§8-252 듣기 서랍): 학생마다 가장 새 냄 하나 · {ok, k, no(세트 안 문장 번호 1부터),
     rows: [{sid, sname, id, k, path('' = 30일 지남 · 지움), mime, ms, at, st, mark, why, heard_at}]} · 고른 문장이 아니면 'pick' · 옛 서버 = 'old' */
  function setRecsStaff(call, id, k) {
    return staffCall(call, 'lec_set_recs_staff', { p_set: id || null, p_k: str(k) }).then(function (r) {
      return r.ok && !isArr(r.rows) ? { ok: false, err: 'error' } : r;
    });
  }
  /* 종이 «쌓인 오답 시험»: 반 하나(id)의 학생마다 쌓인 단어 · 문법 오답 · rows = [{sid, sname, n, items:[{k, s, kd, t, f, q, a, pt, z}]}] */
  function setWrongStaff(call, cls) {
    return staffCall(call, 'lec_set_wrong_staff', { p_cls: str(cls) }).then(function (r) {
      return r.ok && !isArr(r.rows) ? { ok: false, err: 'error' } : r;
    });
  }
  /* 2판(11-23) 학생 시험지 보기(읽기만): 한 학생 · 한 세트의 시험 · 드릴 판 새것부터 20 · total = 판 수 전부 · prog = {f1, best, last_sc, tn, pass_at} | null
     tries = [{id, kind, day, at, done_at, n, got, sc, drawn, q:[{p, a, f, pt, v(첫 답 · 안 냈으면 null), r}]}] · 옛 서버 = 'old' */
  function setTriesStaff(call, id, sid) {
    return staffCall(call, 'lec_set_tries_staff', { p_set: id || null, p_sid: str(sid) }).then(function (r) {
      return r.ok && !isArr(r.tries) ? { ok: false, err: 'error' } : r;
    });
  }
  function recMark(call, id, mark, why) {
    return staffCall(call, 'lec_rec_mark', { p_id: id || null, p_mark: str(mark), p_why: Math.floor(+why || 0) });
  }
  /* BX1(12-25) 세트 보관함(원장님만 · 서버 = class-setup.sql BX1 절): 모두 {ok, …} · 옛 서버(함수 없음) = 'old'
     boxList = {today, items: [{id, folder, title, kind, n, ord, ex, up: [{set, cls, on}]}]}(문항 없음) · boxGet = {set: {… items, ex}} ·
     boxPut(폴더, [{id?, title, kind?, items?, ex?}]) = {res: [{id, title, r: 'new'|'upd'|'same', n}]} · boxMove(ids, 폴더) · boxDel(ids) = {n} ·
     boxPost(ids, 반, 공개일 | null = 오늘, 시험 문항 수 | null = 전부) = {made, skip} · boxFrom(올린 세트, 폴더) = {id} */
  function boxStrs(a) {
    var o = [], i;
    if (isArr(a)) { for (i = 0; i < a.length; i += 1) o.push(str(a[i])); }
    return o;
  }
  function boxArr(p, k) {
    return p.then(function (r) { return r.ok && !isArr(r[k]) ? { ok: false, err: 'error' } : r; });
  }
  function boxList(call) {
    return boxArr(staffCall(call, 'lec_box_list', {}), 'items').then(function (r) {
      if (r.ok && !isArr(r.folds)) r.folds = null;   /* 볼 사람 표(FD1 12-29) · null = 아직 안 넣은 서버 */
      return r;
    });
  }
  function boxGet(call, id) {
    return staffCall(call, 'lec_box_get', { p_id: id || null }).then(function (r) {
      return r.ok && !(isObj(r.set) && isArr(r.set.items)) ? { ok: false, err: 'error' } : r;
    });
  }
  function boxPut(call, folder, sets) { return boxArr(staffCall(call, 'lec_box_put', { p_folder: str(folder), p_sets: isArr(sets) ? sets : [] }), 'res'); }
  function boxMove(call, ids, folder) { return staffCall(call, 'lec_box_move', { p_ids: boxStrs(ids), p_folder: str(folder) }); }
  function boxDel(call, ids) { return staffCall(call, 'lec_box_del', { p_ids: boxStrs(ids) }); }
  function boxPost(call, ids, cls, on, n) {
    var v = (n == null || n === '') ? null : Math.floor(+n);
    if (v !== null && !(v >= 1 && v <= 99999)) return Promise.resolve({ ok: false, err: 'input' });
    return boxArr(staffCall(call, 'lec_box_post', { p_ids: boxStrs(ids), p_cls: boxStrs(cls), p_on: on || null, p_test_n: v }), 'made');
  }
  function boxFrom(call, set, folder) { return staffCall(call, 'lec_box_from', { p_set: set || null, p_folder: str(folder) }); }
  /* FD1(12-29) 보관함 폴더에 볼 사람 · 옛 서버(함수 없음) = 'old'
     foldPut(폴더, {new?: true, name?: 새 이름, cls?: [반], sids?: [학생 열쇠], opt?: {tn, pc, at, rx, vn}}) = {folder, cls, sids, opt, made, open} · 준 칸만 바꿈 ·
     foldDel(폴더) = {n, kept 학생 기록이 있어 숨긴 세트로 남긴 수} · setBoard(반) = {today, at, sets: [{id, c: {학생: 칸}}], lis: [{id, c}]} */
  function foldPut(call, folder, d) { return staffCall(call, 'lec_fold_put', { p_folder: str(folder), p_d: isObj(d) ? d : {} }); }
  function foldDel(call, folder) { return staffCall(call, 'lec_fold_del', { p_folder: str(folder) }); }
  function setBoard(call, cls) {
    return staffCall(call, 'lec_set_board', { p_cls: str(cls) }).then(function (r) {
      return r.ok && !(isArr(r.sets) && isArr(r.lis)) ? { ok: false, err: 'error' } : r;
    });
  }
  /* ------------------------------------------------------------- RX1(12-26) 말하기 무대: 입해석 ih · 쉐도잉 sh · 영어로 말하기 en · 어휘 말하기 vo
     서버 = class-setup.sql RX1 절 · 냄 = 지금 녹음 길 그대로(recPut · recDone) · 녹음 줄의 열쇠만 '종류:문항'(ih:k12) · 옛 서버 = 'old' */
  var RX = {
    ih: { n: '입해석', s: '영어를 보고 바로 우리말로' },
    sh: { n: '쉐도잉', s: '듣고 바로 따라 말하기' },
    en: { n: '영어로 말하기', s: '해석을 보고 영어로' },
    vo: { n: '어휘 말하기', s: '어휘를 읽고 바로 뜻 말하기' }
  };
  var rxOrder = ['ih', 'sh', 'en', 'vo'];
  var RX_R = { gu: 5, voc: 10 };   /* 한 판의 문항 수 */
  var RX_WHY = { ih: ['', '끊는 자리', '어휘 뜻', '문장 구조', '빠뜨림'], sh: REC_WHY, en: REC_WHY, vo: ['', '발음', '뜻', '빠뜨림', '소리 작음'] };
  var RX_C = '0123456789abcdefghijklmnopqrstuvwxyz', RX_SEG = 40, RX_BAD = 20;
  /* «다시»의 까닭 글: 번호의 뜻이 종류마다 다름 · 0 · 모르는 값 = '' */
  function rxWhy(kind, n) {
    var a = has(RX_WHY, str(kind)) ? RX_WHY[str(kind)] : null;
    return (a && a[+n || 0]) || '';
  }
  /* 우리말 덩어리: 양옆이 빈칸(또는 글의 끝)인 «/» 에서만 나눔(«을/를» · «1/2» 는 그대로) */
  function koParts(t) {
    var a = (' ' + str(t).replace(/\s+/g, ' ') + ' ').split(/ \/(?= )/), o = [], i, v;
    for (i = 0; i < a.length; i += 1) {
      v = a[i].replace(/^ +| +$/g, '');
      if (v) o.push(v);
    }
    return o;
  }
  /* 해석을 통으로 보일 때: 덩어리 «/» 를 빈칸으로 */
  function koText(t) { return koParts(t).join(' '); }
  /* 영어 ↔ 우리말 덩어리 짝: 조각 수가 같으면 al true · 다르면 한 덩어리(영어 전체 · 우리말 전체) */
  function rxPairs(e, t) {
    var a = sayParts(e), b = koParts(t), p = [], i;
    if (!a.length || a.length !== b.length) return { al: false, p: [[a.join(' '), b.join(' ')]] };
    for (i = 0; i < a.length; i += 1) p.push([a[i], b[i]]);
    return { al: true, p: p };
  }
  /* 목소리 줄을 글자로: levels = 0~1 소리 크기 배열(크기 맞추기는 부르는 쪽 몫 · 밖은 0 · 1 로 자름) → 글자 n 개(기본 96 · 120까지 · 0~z 36단계) ·
     칸보다 많으면 그 칸의 가장 큰 값 · 적으면 늘려 채움 · 빈 배열 = '' */
  function rxWave(levels, n) {
    var m = isArr(levels) || (levels && typeof levels.length === 'number' && typeof levels !== 'string') ? levels.length : 0, o = '', i, j, a, b, v, x;
    n = Math.max(1, Math.min(120, Math.floor(+n || 96)));
    if (!m) return '';
    for (i = 0; i < n; i += 1) {
      a = Math.floor(i * m / n);
      b = Math.max(a + 1, Math.floor((i + 1) * m / n));
      v = 0;
      for (j = a; j < b && j < m; j += 1) { x = +levels[j]; if (x > v) v = x; }
      o += RX_C.charAt(Math.round(Math.min(1, v) * 35));
    }
    return o;
  }
  function rxUnwave(s) {
    var o = [], i, v;
    s = str(s);
    for (i = 0; i < s.length; i += 1) { v = RX_C.indexOf(s.charAt(i)); o.push(v < 0 ? 0 : v / 35); }
    return o;
  }
  /* 말한 구간 [[시작ms, 끝ms], …]: 정수로 · 40쌍까지(넘으면 앞 40쌍) · 꼴이 아니면 null */
  function rxSegOf(a) {
    var o = [], i, s, e;
    if (!isArr(a)) return null;
    for (i = 0; i < a.length && o.length < RX_SEG; i += 1) {
      s = isArr(a[i]) ? Math.round(+a[i][0]) : NaN;
      e = isArr(a[i]) ? Math.round(+a[i][1]) : NaN;
      if (!(s >= 0 && e >= s)) return null;
      o.push([s, e]);
    }
    return o;
  }
  /* 학생: 올리기 표 · k = 문항 열쇠(k12 · 종류는 따로) · 잘못 말은 recBegin 과 같음(none = 안 열림 · 그 종류를 안 고름) */
  function rxBegin(key, set, kind, k, mime, bytes, ms, wv, seg) {
    return stuCall('lec_rx_begin', {
      p_key: k0(key), p_set: set || null, p_kind: str(kind), p_k: str(k), p_mime: str(mime),
      p_bytes: Math.max(0, Math.floor(+bytes || 0)), p_ms: Math.max(0, Math.round(+ms || 0)), p_wv: str(wv), p_seg: rxSegOf(seg)
    });
  }
  /* 학생: 보내기 = 표 받기 → 올리기 → 냄(앞 단계 err 그대로 · recSend 와 같은 꼴) · o = {ms, wv, seg} */
  function rxSend(key, set, kind, k, blob, mime, o) {
    var base = recBase(mime), size = blob && typeof blob.size === 'number' ? blob.size : 0;
    o = isObj(o) ? o : {};
    if (pv()) return Promise.resolve({ ok: false, err: 'preview' });
    if (!base) return Promise.resolve({ ok: false, err: 'mime' });
    return rxBegin(key, set, kind, k, base, size, o.ms, o.wv, o.seg).then(function (b) {
      if (!b || !b.ok) return b || { ok: false, err: 'error' };
      return recPut(b.path, blob, base).then(function (u) {
        if (!u.ok) return u;
        return recDone(key, b.id);
      });
    }).then(null, function () { return { ok: false, err: 'error' }; });
  }
  /* 선생님: 세트들(60개까지)의 말하기 종류를 정함 · kinds 빈 것 · null = 안 고름으로 되돌림 ·
     n = 녹음할 수(null · 안 줌 = 그대로 · 0 · '' = 전부 · 1~99999) → {ok, n, skip, sets: [{id, kinds, rn}]} */
  function rxSet(call, ids, kinds, n) {
    var v = n == null ? null : Math.floor(+n), ks = boxStrs(kinds);
    if (v !== null && !(v >= 0 && v <= 99999)) return Promise.resolve({ ok: false, err: 'input' });
    return boxArr(staffCall(call, 'lec_rx_set', { p_sets: boxStrs(ids), p_kinds: ks.length ? ks : null, p_n: v }), 'sets');
  }
  /* 선생님: 세트 하나에서 낸 것 한 번에 전부 → {ok, today, set, ks, items, rows: [{sid, sname, last, r: […]}]} */
  function rxStaff(call, id) {
    return staffCall(call, 'lec_rx_staff', { p_set: id || null }).then(function (r) {
      return r.ok && !(isObj(r.set) && isArr(r.ks) && isArr(r.items) && isArr(r.rows)) ? { ok: false, err: 'error' } : r;
    });
  }
  /* 선생님: 표시 여러 줄을 한 번에(200줄까지 · 모두 되거나 모두 안 됨) · rows = [{id, m: '' | 'ok' | 'again', w: 0~4, b: [덩어리 차례 0부터]}] ·
     실패 = {ok: false, err, at: 걸린 줄(0부터)} · 'none' = 그 녹음이 그 사이 새로 바뀌거나 지워짐(그 줄만 빼고 다시 보내면 됨) */
  function rxMark(call, rows) {
    var o = [], i, j, x, b;
    if (isArr(rows)) {
      for (i = 0; i < rows.length; i += 1) {
        x = isObj(rows[i]) ? rows[i] : {};
        b = [];
        if (str(x.m) === 'again' && isArr(x.b)) { for (j = 0; j < x.b.length && b.length < RX_BAD; j += 1) b.push(Math.floor(+x.b[j])); }
        o.push({ id: str(x.id), m: str(x.m), w: str(x.m) === 'again' ? Math.floor(+x.w || 0) : 0, b: b });
      }
    }
    return staffCall(call, 'lec_rx_mark', { p_rows: o });
  }
  /* 선생님: 말하기를 켠 세트들의 셈 → {ok, un: 안 들은 수 모두, sets: {세트 id: {kinds, rn, st: 낸 학생 수, un}}} */
  function rxList(call) {
    return staffCall(call, 'lec_rx_list', {}).then(function (r) {
      return r.ok && !isObj(r.sets) ? { ok: false, err: 'error' } : r;
    });
  }
  /* 지난 녹음 정리(원장님이 선생님 화면을 열 때 한 번): 지울 목록 → 파일 100개씩 del → del 이 돌려준 이름(지운 파일)의 줄만 gone ·
     이름이 없거나 f false(파일이 이미 없음) = 지울 파일 없이 줄만 · del 실패(reject) · 빈손([]) = 그 줄은 두고 다음에 ·
     del(paths) = 지운 것 [{name}] 또는 [이름] 으로 풀림 · 오류면 reject(class-admin DA.recDel = rq) · 서버도 파일이 남은 줄은 둠(keep)
     이어서(11-30 · 학생에게 «30일 뒤 지워요»라고 알림 · 서버는 한 번에 REC_LIST 개까지만 줌): 목록이 꽉 찼고(꼭 REC_LIST 개)
     이번에 실제로 줄었을 때만(서버가 센 n > 0) REC_REST 밀리초 쉬고 목록을 다시 · 한 번 부르면 REC_ROUNDS 번까지(1만 개) ·
     꽉 안 참 · 줄인 수 0 · 실패 = 멈춤(남은 것은 다음에 열 때) · 돌려줌 {ok, n: 줄인 합} · 첫 번이 실패면 그 오류 그대로 · 뒤에서 실패면 그때까지의 합 ·
     도는 중에 또 부르면(열 때 + 학생 기록을 지운 뒤) 나란히 돌지 않고 끝난 뒤 한 번 더(기다리는 동안 여러 번 불러도 하나 · 그 사이 지운 학생의 녹음도 새 목록에 듦) */
  var REC_LIST = 500, REC_ROUNDS = 20, REC_REST = 300, recRun = null, recNext = null;
  function recClean(call, del) {
    if (recNext) return recNext;
    if (!recRun) return recStart(call, del);
    recNext = recRun.then(function () { recNext = null; return recStart(call, del); });
    return recNext;
  }
  function recStart(call, del) {
    recRun = recRounds(call, del).then(function (r) { recRun = null; return r; });
    return recRun;
  }
  function recRounds(call, del) {
    var sum = 0;
    function round(no) {
      return recOnce(call, del).then(function (r) {
        if (!r.ok) return no > 1 ? { ok: true, n: sum } : r;
        sum += r.n;
        if (!r.full || !(r.n > 0) || no >= REC_ROUNDS) return { ok: true, n: sum };
        return new Promise(function (go) { setTimeout(go, REC_REST); }).then(function () { return round(no + 1); });
      });
    }
    return round(1);
  }
  /* 목록 한 번 → {ok, n: 줄인 수, full: 목록이 꽉 찼나} · 실패는 {ok: false, err}(reject 안 함) */
  function recOnce(call, del) {
    return staffCall(call, 'lec_rec_expired', {}).then(function (r) {
      var items, groups = [], ids = [], i, full;
      if (!r.ok) return r;
      items = isArr(r.items) ? r.items : [];
      full = items.length === REC_LIST;
      if (!items.length) return { ok: true, n: 0, full: full };
      if (typeof del !== 'function') return { ok: false, err: 'error' };
      for (i = 0; i < items.length; i += 100) groups.push(items.slice(i, i + 100));
      function step(j) {
        var g, paths = [], pid = {}, x, p, id, pa;
        if (j >= groups.length) return Promise.resolve();
        g = groups[j];
        for (x = 0; x < g.length; x += 1) {
          if (!isObj(g[x]) || !str(g[x].id)) continue;
          id = str(g[x].id);
          pa = str(g[x].path);
          if (!pa || g[x].f === false) { ids.push(id); continue; }
          if (!Object.prototype.hasOwnProperty.call(pid, '#' + pa)) { pid['#' + pa] = []; paths.push(pa); }
          pid['#' + pa].push(id);
        }
        if (!paths.length) return step(j + 1);
        try { p = del(paths); } catch (e0) { p = Promise.reject(e0); }
        return Promise.resolve(p).then(function (res) {
          var y, nm;
          if (!isArr(res)) return;
          for (y = 0; y < res.length; y += 1) {
            nm = typeof res[y] === 'string' ? res[y] : (isObj(res[y]) ? str(res[y].name) : '');
            if (nm && Object.prototype.hasOwnProperty.call(pid, '#' + nm)) {
              ids = ids.concat(pid['#' + nm]);
              delete pid['#' + nm];
            }
          }
        }, function () { /* 이 묶음은 다음에 */ })
          .then(function () { return step(j + 1); });
      }
      return step(0).then(function () {
        if (!ids.length) return { ok: true, n: 0, full: full };
        return staffCall(call, 'lec_rec_gone', { p_ids: ids }).then(function (g) {
          return g.ok ? { ok: true, n: +g.n || 0, full: full } : g;
        });
      });
    }).then(null, function () { return { ok: false, err: 'error' }; });
  }

  var api = {
    SET_LIM: SET_LIM, REC_MAX_BYTES: REC_MAX_BYTES, REC_MAX_MS: REC_MAX_MS, REC_WHY: REC_WHY,
    SET_ERR: SET_ERR,
    setOpts: setOpts, gramParts: gramParts,
    setKeys: setKeys, setPc: setPc, setNeed: setNeed, SET_SEC: SET_SEC, setSec: setSec, setNorm: setNorm, setVars: setVars, setAlts: setAlts, setMatch: setMatch,
    setFm: setFm, setFirst: setFirst, setRetake: setRetake, setChoices: setChoices, setTq: setTq, setRk: setRk, setDraw: setDraw, setDrawFirst: setDrawFirst,
    setKeyDiff: setKeyDiff, setKtext: ktext, setMore: setMore, setTriesStaff: setTriesStaff,
    setMark: setMark, setMemo: setMemo, setInDue: setInDue, setDueOn: setDueOn, setLeft: setLeft, setDeck: setDeck, setNextQ: setNextQ,
    setPrint: setPrint, sayParts: sayParts, sayText: sayText, sayVoice: sayVoice,
    recMime: recMime, recBase: recBase,
    spkCan: spkCan, spkWords: spkWords, spkScore: spkScore, spkNeed: spkNeed, setDiff: setDiff, setOrder: setOrder,
    more: more, lisOpen: lisOpen, lisSave: lisSave, docOpen: docOpen, omrOpen: omrOpen, omrSave: omrSave, omrSelf: omrSelf, omrChk: omrChk, omrChkSave: omrChkSave, fileUrls: fileUrls,
    setHome: setHome, setItems: setItems, setCard: setCard, setTest: setTest, setDue: setDue, setAns: setAns,
    recBegin: recBegin, recDone: recDone, recPut: recPut, recSend: recSend,
    setListStaff: setListStaff, setGet: setGet, setPut: setPut, setHide: setHide, setTestN: setTestN, setRecN: setRecN, setPass: setPass, setDel: setDel,
    setStaff: setStaff, setRecsStaff: setRecsStaff,
    setWrongStaff: setWrongStaff, recMark: recMark, recClean: recClean,
    boxList: boxList, boxGet: boxGet, boxPut: boxPut, boxMove: boxMove, boxDel: boxDel, boxPost: boxPost, boxFrom: boxFrom,
    foldPut: foldPut, foldDel: foldDel, setBoard: setBoard,
    RX: RX, rxOrder: rxOrder, RX_R: RX_R, rxWhy: rxWhy, rxPairs: rxPairs, koText: koText, rxWave: rxWave, rxUnwave: rxUnwave,
    rxBegin: rxBegin, rxSend: rxSend, rxSet: rxSet, rxStaff: rxStaff, rxMark: rxMark, rxList: rxList
  };
  for (var name in api) { if (has(api, name)) Lec[name] = api[name]; }
})(window);

/* ======================================================= CDL (12-01) 본 횟수 · 목표 횟수(결론안 «고객감동» 1~7번 · 서버 = class-setup.sql CDL 절)
   - 새/옛 서버 = Lec.cdl(null 모름 · true 새 · false 옛 · 이 쪽이 열려 있는 동안만 · 저장 안 함): beat(p_mine 404 · 답의 laps) · 아래 부름들이 정함
   - 학생: viewsMe(key, lecture?) = lec_views_me · viewsMap(r) = {강의 id: {laps, goal, today(, cur)}}
   - 선생님: goalSet(call, lecture, goals) = lec_goal_set · goalRows(읽기) = lec_goal 표 줄 · cdlProbe(call) = 새/옛 서버(아무것도 안 쓰는 부름 하나) ·
     progRead(read, cols) = 진도 표를 «옛 칸 + laps» 로 읽고 laps 를 모르는 서버면 옛 칸만으로 다시(select('*') 는 pre_seen 이 실려 오므로 안 씀)
     call = 선생님 화면의 서버 부르기(fn, args) → Promise(관리 화면 자료 길의 rpc)
   - 모두 거절하지 않고 값으로 돌려줌: 실패 = {ok:false, err:'old'(서버에 없음) | 서버 err('key' · 'lecture' · 'forbidden' · 'input') | 'network' | 'error'}
   - 도움: goalIndex(rows) · goalOf(ix, sid, lecture)(학생 줄 → 강의 기본값 줄 · 0 · 없음 = null · lec_views_me 와 같은 셈) · goalOwn · goalBase ·
     lapsOf(진도 줄)(칸이 없으면 null = 옛 서버) · numKo(n)(1 → '한' … 9 → '아홉' · 문장 «세 번»용) */
(function (w) {
  'use strict';

  var Lec = w.Lec;
  if (!Lec) return;

  function isArr(v) { return Object.prototype.toString.call(v) === '[object Array]'; }
  function has(o, k) { return Object.prototype.hasOwnProperty.call(o, k); }
  function str(v) { return v == null ? '' : String(v); }
  function isObj(v) { return !!v && typeof v === 'object' && !isArr(v); }
  function int9(v) { return typeof v === 'number' && Math.floor(v) === v && v >= 0 && v <= 9 ? v : null; }

  /* 서버에 함수(또는 표)가 없음(CDL 전 · 되돌린 뒤): 404 · 401 · 403 · PGRST202(함수) · PGRST205(표) · 42883 · 42P01 */
  function goneErr(e) {
    return !!e && (e.status === 404 || e.status === 401 || e.status === 403 ||
      e.code === 'PGRST202' || e.code === 'PGRST205' || e.code === '42883' || e.code === '42P01');
  }
  function fail(e) {
    if (goneErr(e)) { Lec.cdl = false; return { ok: false, err: 'old' }; }
    return { ok: false, err: e && e.message === 'network' ? 'network' : 'error' };
  }
  function errOf(r) {
    return r && r.ok === false && typeof r.err === 'string' && r.err ? { ok: false, err: r.err } : { ok: false, err: 'error' };
  }
  function safe(p) { return p.then(null, function () { return { ok: false, err: 'error' }; }); }

  /* 학생: lec_views_me · lecture 없음 = 목록 꼴 {ok, day, items:[{id, laps, goal, today}]}(보이는 강의만 · id 차례) ·
     있음 = 하나 꼴(items 한 칸 + cur = 이번 바퀴에서 이미 본 칸 · 진도 칸 꼴) · 서버 답 그대로 돌려줌 ·
     옛 서버면 {ok:false, err:'old'} 이고 이 쪽에서는 다시 묻지 않음 */
  function viewsMe(key, lecture) {
    var a = { p_key: key == null ? null : str(key) }, p;
    if (Lec.cdl === false) return Promise.resolve({ ok: false, err: 'old' });
    if (lecture != null && lecture !== '') a.p_lecture = str(lecture);
    try { p = Lec.rpc('lec_views_me', a); } catch (e0) { return Promise.resolve(fail(e0)); }
    return safe(Promise.resolve(p).then(function (r) {
      if (r && r.ok === true && isArr(r.items)) { Lec.cdl = true; return r; }
      return errOf(r);
    }, fail));
  }
  /* viewsMe 답 → {강의 id: {laps(0 이상 정수), goal(1~9 또는 null), today(참/거짓), cur(하나 꼴에만)}} · 실패 답이면 {} */
  function viewsMap(r) {
    var out = {}, i, it, o, n;
    if (!r || r.ok !== true || !isArr(r.items)) return out;
    for (i = 0; i < r.items.length; i += 1) {
      it = r.items[i];
      if (!isObj(it) || it.id == null) continue;
      n = typeof it.laps === 'number' && isFinite(it.laps) && it.laps > 0 ? Math.floor(it.laps) : 0;
      o = { laps: n, goal: int9(it.goal) || null, today: it.today === true };
      if (has(it, 'cur')) o.cur = typeof it.cur === 'string' ? it.cur : '';
      out[str(it.id)] = o;
    }
    return out;
  }

  /* 선생님: lec_goal_set · goals = {"학생 열쇠": 0~9 또는 null, "*": 0~9 또는 null}(null = 그 줄 지움 · 학생 줄 0 = 이 학생은 목표 없음)
     → {ok:true, prev:{열쇠: 앞 값 또는 null}, n: 바뀐 줄 수}(prev 를 그대로 다시 보내면 되돌림) · 실패 {ok:false, err:'forbidden'|'lecture'|'input'|'old'|'network'|'error'} */
  function goalSet(call, lecture, goals) {
    var p;
    if (typeof call !== 'function') return Promise.resolve({ ok: false, err: 'network' });
    if (!isObj(goals)) return Promise.resolve({ ok: false, err: 'input' });
    try {
      p = call('lec_goal_set', { p_lecture: lecture == null || lecture === '' ? null : str(lecture), p_goals: goals });
    } catch (e0) { return Promise.resolve(fail(e0)); }
    return safe(Promise.resolve(p).then(function (r) {
      if (r && r.ok === true) {
        Lec.cdl = true;
        return { ok: true, prev: isObj(r.prev) ? r.prev : {}, n: typeof r.n === 'number' && isFinite(r.n) ? r.n : 0 };
      }
      if (r && r.ok === false) Lec.cdl = true;   /* 함수가 있음 = 새 서버 */
      return errOf(r);
    }, fail));
  }
  /* 선생님: lec_goal 표 줄 · src = 표 읽기 Promise 또는 그것을 돌려주는 함수(관리 화면 자료 길 · select('*'))
     → {ok:true, rows:[{sid, lecture_id, n, by, at}]} · 표 없음 = {ok:false, err:'old'}
     되돌린 서버는 표가 남고 정책만 없어 빈 줄 [] 이 옴(오류 아님) → 표 읽기로는 새 서버라고 정하지 않음(Lec.cdl 은 그대로 · cdlProbe 와 함께 씀) */
  function goalRows(src) {
    var p;
    try { p = typeof src === 'function' ? src() : src; } catch (e0) { return Promise.resolve(fail(e0)); }
    return safe(Promise.resolve(p).then(function (rows) {
      var out = [], i, x;
      if (!isArr(rows)) return { ok: false, err: 'error' };
      for (i = 0; i < rows.length; i += 1) {
        x = rows[i];
        if (!isObj(x) || x.sid == null || x.lecture_id == null || int9(x.n) === null) continue;
        out.push({ sid: str(x.sid), lecture_id: str(x.lecture_id), n: x.n, by: str(x.by), at: x.at == null ? null : x.at });
      }
      return { ok: true, rows: out };
    }, fail));
  }
  /* 선생님: 진도 표 읽기(관리 화면 자료 길) · read(cols) = 그 칸 목록으로 lec_progress 를 읽는 Promise · cols = 지금 읽는 옛 칸 목록(글자 · pre_seen 은 넣지 말 것)
     먼저 cols + ',laps' · 서버가 laps 칸을 모르면(400 · 42703 «column … does not exist») cols 만으로 한 번 다시 + Lec.cdl = false(이 쪽 동안은 laps 를 안 붙임)
     → 줄 그대로(laps 는 lapsOf 로) · 그 밖 오류는 read 처럼 거절 · 되돌린 서버는 laps 가 남아 멈춘 값으로 옴(cdlProbe 와 함께 씀) */
  function colGone(e) {
    var m = e ? str(e.message) + ' ' + str(e.details) : '';
    return !!e && (e.code === '42703' || (e.status === 400 && /laps/.test(m) && /does not exist|Could not find/i.test(m)));
  }
  function progRead(read, cols) {
    var base = str(cols);
    if (Lec.cdl === false || /(^|,)\s*laps\s*(,|$)/.test(base)) return Promise.resolve().then(function () { return read(base); });
    return Promise.resolve().then(function () { return read(base + ',laps'); }).then(null, function (e) {
      if (!colGone(e)) throw e;
      Lec.cdl = false;
      return read(base);
    });
  }

  /* 선생님: 새/옛 서버 알아보기 → 'new' | 'old' | ''(모름 · 끊김) · lec_goal_set 에 없는 강의 + 빈 목표를 보냄
     (새 서버는 선생님 확인 → 강의 확인에서 'forbidden' · 'lecture' 로 끝남 = 아무것도 안 씀 · 옛 서버 · 되돌린 서버 = 함수 없음 404) */
  var PROBE_ID = '00000000-0000-0000-0000-000000000000';
  function cdlProbe(call) {
    var p;
    if (typeof call !== 'function') return Promise.resolve('');
    try { p = call('lec_goal_set', { p_lecture: PROBE_ID, p_goals: {} }); } catch (e0) {
      if (goneErr(e0)) { Lec.cdl = false; return Promise.resolve('old'); }
      return Promise.resolve('');
    }
    return Promise.resolve(p).then(function (r) {
      if (r && typeof r.ok === 'boolean') { Lec.cdl = true; return 'new'; }
      return '';
    }, function (e) {
      if (goneErr(e)) { Lec.cdl = false; return 'old'; }
      return '';
    }).then(null, function () { return ''; });
  }

  /* 목표 줄 → {강의 id: {열쇠: n}}(rows = goalRows 의 rows 또는 표 줄 그대로) */
  function goalIndex(rows) {
    var ix = {}, i, x, n;
    if (!isArr(rows)) return ix;
    for (i = 0; i < rows.length; i += 1) {
      x = rows[i];
      n = x ? int9(x.n) : null;
      if (!isObj(x) || x.sid == null || x.lecture_id == null || n === null) continue;
      if (!has(ix, str(x.lecture_id))) ix[str(x.lecture_id)] = {};
      ix[str(x.lecture_id)][str(x.sid)] = n;
    }
    return ix;
  }
  function ixOf(ix) { return isArr(ix) ? goalIndex(ix) : (isObj(ix) ? ix : {}); }
  /* 그 학생의 목표(서버 lec_views_me 와 같은 셈): 학생 줄 → 강의 기본값 줄('*') · 0 이나 없음 = null */
  function goalOf(ix, sid, lecture) {
    var m = ixOf(ix)[str(lecture)], n;
    if (!isObj(m)) return null;
    n = has(m, str(sid)) ? m[str(sid)] : (has(m, '*') ? m['*'] : null);
    return n >= 1 && n <= 9 ? n : null;
  }
  /* 학생 줄 값 그대로(0 = 이 학생은 목표 없음 · 줄 없음 = null) */
  function goalOwn(ix, sid, lecture) {
    var m = ixOf(ix)[str(lecture)];
    return isObj(m) && str(sid) !== '*' && has(m, str(sid)) ? m[str(sid)] : null;
  }
  /* 강의 기본값(«이 반 모두» · 1~9 · 없음이나 0 = null) */
  function goalBase(ix, lecture) {
    var m = ixOf(ix)[str(lecture)];
    return isObj(m) && m['*'] >= 1 && m['*'] <= 9 ? m['*'] : null;
  }
  /* 진도 줄의 본 횟수 · 칸이 없으면(옛 서버) null */
  function lapsOf(row) {
    return row && typeof row.laps === 'number' && isFinite(row.laps) ? row.laps : null;
  }
  /* 문장에 쓰는 한글 수(«세 번» · «두 번째»): 1~20 · 그 밖은 숫자 그대로 */
  var KO1 = ['', '한', '두', '세', '네', '다섯', '여섯', '일곱', '여덟', '아홉'];
  function numKo(n) {
    n = +n;
    if (!(n >= 1 && n <= 20) || Math.floor(n) !== n) return String(n);
    if (n < 10) return KO1[n];
    if (n === 20) return '스무';
    return '열' + KO1[n - 10];
  }
  /* 시험용: 새/옛 서버 표시를 처음(모름)으로 */
  function cdlReset() { Lec.cdl = null; }

  var api = {
    viewsMe: viewsMe, viewsMap: viewsMap, goalSet: goalSet, goalRows: goalRows, cdlProbe: cdlProbe, progRead: progRead,
    goalIndex: goalIndex, goalOf: goalOf, goalOwn: goalOwn, goalBase: goalBase, lapsOf: lapsOf, numKo: numKo, cdlReset: cdlReset
  };
  for (var name in api) { if (has(api, name)) Lec[name] = api[name]; }
})(window);

/* ======================================================= JN1 (12-08 · §8-JN1) 내 성장일지 · 휴원/휴강 띠 — 학생 앱이 부르는 단 하나 lec_feed_me
   - feedMe(key, after?, pick?) → 서버 답 그대로({ok, v, now, j, gone, dd, mm, x, c, …} · pick 이면 {ok, v, now, j:[하나 또는 빈]})
   - 실패도 거절하지 않고 값으로: 서버에 함수 없음(404 · 401 · 403 · PGRST202 · 42883) = {ok:false, err:'old'} 이고 이 쪽이 열려 있는 동안 다시 부르지 않음 ·
     그 밖의 실패 = {ok:false, err:'net'} · 서버가 거절한 답({ok:false, err:'key'})은 그대로
   - after · pick 이 없으면 인자에서 뺀다(null 을 보내지 않음) · p_n = 6 */
(function (w) {
  'use strict';

  var Lec = w.Lec;
  if (!Lec) return;

  var gone = false;
  function isObj(v) { return !!v && typeof v === 'object' && Object.prototype.toString.call(v) !== '[object Array]'; }
  function goneErr(e) {
    return !!e && (e.status === 404 || e.status === 401 || e.status === 403 ||
      e.code === 'PGRST202' || e.code === '42883');
  }
  function feedMe(key, after, pick) {
    var a, p;
    if (gone) return Promise.resolve({ ok: false, err: 'old' });
    a = { p_key: key == null ? null : String(key), p_n: 6 };
    if (after != null && after !== '') a.p_after = String(after);
    if (isObj(pick)) a.p_pick = pick;
    try { p = Lec.rpc('lec_feed_me', a); } catch (e0) {
      if (goneErr(e0)) { gone = true; return Promise.resolve({ ok: false, err: 'old' }); }
      return Promise.resolve({ ok: false, err: 'net' });
    }
    return Promise.resolve(p).then(function (r) {
      if (isObj(r) && r.ok === true) return r;
      if (isObj(r) && r.ok === false && typeof r.err === 'string' && r.err) return { ok: false, err: r.err };
      return { ok: false, err: 'net' };
    }, function (e) {
      if (goneErr(e)) { gone = true; return { ok: false, err: 'old' }; }
      return { ok: false, err: 'net' };
    }).then(null, function () { return { ok: false, err: 'net' }; });
  }
  /* 시험용: 옛 서버 표시를 처음으로 */
  function feedReset() { gone = false; }

  Lec.feedMe = feedMe;
  Lec.feedReset = feedReset;
})(window);

/* ======================================================= JN2 (12-08 · §8-JN2) 학원 공지 · 소식함 — 학생 앱이 더 부르는 단 하나 lec_feed_seen
   - feedSeen(key, ids) → 서버 답 그대로({ok:true, n} · {ok:false, err:'key'}) · 거절하지 않음 · 서버에 함수 없음 = {ok:false, err:'old'}(이 쪽이 열려 있는 동안 다시 안 부름) · 그 밖 = {ok:false, err:'net'}
   - ids 는 앞 30개 · uuid 꼴만 보냄 · 공지 본문 · 목록은 lec_feed_me 답(n · nid · un · np)이 실어 옴(Lec.feedMe 0 바뀜)
   - 알림 카드 글: 공지 알림이 켜짐(np)일 때만 쓰는 여섯(영상 없는 반 JN · 영상 있는 반 VJN) · at 다루기는 pushCardText 와 같음 */
(function (w) {
  'use strict';

  var Lec = w.Lec;
  if (!Lec) return;

  var gone = false, UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
  function isObj(v) { return !!v && typeof v === 'object' && Object.prototype.toString.call(v) !== '[object Array]'; }
  function goneErr(e) {
    return !!e && (e.status === 404 || e.status === 401 || e.status === 403 ||
      e.code === 'PGRST202' || e.code === '42883');
  }
  function feedSeen(key, ids) {
    var a = [], i, p;
    if (gone) return Promise.resolve({ ok: false, err: 'old' });
    for (i = 0; Object.prototype.toString.call(ids) === '[object Array]' && i < ids.length && a.length < 30; i += 1) { if (typeof ids[i] === 'string' && UUID.test(ids[i]) && a.indexOf(ids[i]) < 0) a.push(ids[i]); }
    if (!a.length) return Promise.resolve({ ok: true, n: 0 });
    try { p = Lec.rpc('lec_feed_seen', { p_key: key == null ? null : String(key), p_ids: a }); } catch (e0) {
      if (goneErr(e0)) { gone = true; return Promise.resolve({ ok: false, err: 'old' }); }
      return Promise.resolve({ ok: false, err: 'net' });
    }
    return Promise.resolve(p).then(function (r) {
      if (isObj(r) && r.ok === true) return r;
      if (isObj(r) && r.ok === false && typeof r.err === 'string' && r.err) return { ok: false, err: r.err };
      return { ok: false, err: 'net' };
    }, function (e) {
      if (goneErr(e)) { gone = true; return { ok: false, err: 'old' }; }
      return { ok: false, err: 'net' };
    }).then(null, function () { return { ok: false, err: 'net' }; });
  }
  function seenReset() { gone = false; }
  function at8(at) {
    var a = at == null ? '' : String(at);
    return /^\d{1,2}시( \d{1,2}분)?$/.test(a) ? a : '8시';
  }
  function pushCardTextJN(at) {
    return '성장일지와 학원 공지, 등하원을 이 폰으로 바로 알려 드려요. 새벽에 올라온 일지 · 공지는 아침 ' + at8(at) + '에 알려 드려요.';
  }
  function pushCardTextVJN(at) {
    return '수업 영상과 성장일지, 학원 공지, 등하원을 이 폰으로 바로 알려 드려요. 새벽에 올라온 일지 · 공지는 아침 ' + at8(at) + '에 알려 드려요.';
  }

  Lec.feedSeen = feedSeen;
  Lec.feedSeenReset = seenReset;
  Lec.pushCardTextJN = pushCardTextJN;
  Lec.pushCardTextVJN = pushCardTextVJN;
  Lec.PUSH_TITLE_JN = '일지 · 공지 · 등하원 알림';
  Lec.PUSH_TITLE_VJN = '영상 · 일지 · 공지 · 등하원 알림';
  Lec.PUSH_ON_TOAST_JN = '일지 · 공지 · 등하원이 오면 알려 드릴게요.';
  Lec.PUSH_ON_TOAST_VJN = '영상 · 일지 · 공지 · 등하원이 오면 알려 드릴게요.';
})(window);

/* ======================================================= VC1 히즈톡 (12-09 · 12-10 원장님 «히즈톡» · «서로 대화를 주고 받을 수 있도록») — 학생 앱이 부르는 셋 lec_voice_put · lec_voice_me · lec_voice_del
   약속 = hisbooks-cdl voice_build_brief.md «서버 ↔ 앱 약속(VC1)» + 12-10 p_cid(앱이 만든 보냄 번호 · 같은 번호 = 한 줄)
   - voicePut(key, cat, body, who, whn, parent?, cid?) → {ok:true, id, left} · {ok:false, err:'off'|'agree'|'len'|'day'|'open'|'dup'|'busy'|'mute'|'chain'|'key'}
   - voiceMe(key, seen) → {on:true, tel, left, tn, mute_until, items} · 꺼짐 {on:false} · 실패 {ok:false, err}
   - voiceDel(key, id) → {ok:true} · {ok:false, err}
   - 거절하지 않고 값으로: 서버에 함수 없음(404 · 401 · 403 · PGRST202 · 42883) = {ok:false, err:'old'}(이 쪽이 열려 있는 동안 다시 부르지 않음) · 그 밖 = {ok:false, err:'net'}
   - p_cid 를 모르는 옛 서버(인자 404) = 한 번만 p_cid 없이 다시 부르고 그 뒤로는 안 붙임
   - voiceErr(err) = 오류 값 → 학생 화면 글(답 기한 약속 글 없음 · 모르는 값 = '' → 화면이 netTx) */
(function (w) {
  'use strict';

  var Lec = w.Lec;
  if (!Lec) return;

  var gone = false, noCid = false, UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i, CID = /^[0-9a-z-]{8,64}$/i, WHN = { am: 1, pm: 1, eve: 1, any: 1 };
  function isObj(v) { return !!v && typeof v === 'object' && Object.prototype.toString.call(v) !== '[object Array]'; }
  function goneErr(e) {
    return !!e && (e.status === 404 || e.status === 401 || e.status === 403 ||
      e.code === 'PGRST202' || e.code === '42883');
  }
  function argErr(e) { return !!e && e.status === 404 && /p_cid/.test(String(e.body || '') + String(e.detail || '')); }
  function raw(fn, a) {
    try { return Promise.resolve(Lec.rpc(fn, a)); } catch (e0) { return Promise.reject(e0); }
  }
  function call(fn, a) {
    if (gone) return Promise.resolve({ ok: false, err: 'old' });
    return raw(fn, a).then(function (r) { return r; }, function (e) {
      if (goneErr(e)) { gone = true; return { ok: false, err: 'old' }; }
      return { ok: false, err: 'net' };
    });
  }
  function okOf(r) {
    if (isObj(r) && r.ok === true) return r;
    if (isObj(r) && r.ok === false && typeof r.err === 'string' && r.err) return { ok: false, err: r.err };
    return { ok: false, err: 'net' };
  }
  function voicePut(key, cat, body, who, whn, parent, cid) {
    var a = { p_key: key == null ? null : String(key), p_cat: String(cat || ''), p_body: body == null ? '' : String(body),
      p_who: who === 'p' ? 'p' : 's', p_whn: WHN[whn] === 1 ? whn : '' };
    if (typeof parent === 'string' && UUID.test(parent)) a.p_parent = parent;
    if (gone) return Promise.resolve({ ok: false, err: 'old' });
    if (!noCid && typeof cid === 'string' && CID.test(cid)) {
      a.p_cid = cid;
      return raw('lec_voice_put', a).then(okOf, function (e) {
        if (!argErr(e)) return goneErr(e) ? (gone = true, { ok: false, err: 'old' }) : { ok: false, err: 'net' };
        noCid = true;
        delete a.p_cid;
        return call('lec_voice_put', a).then(okOf);
      }).then(null, function () { return { ok: false, err: 'net' }; });
    }
    return call('lec_voice_put', a).then(okOf).then(null, function () { return { ok: false, err: 'net' }; });
  }
  function voiceMe(key, seen) {
    return call('lec_voice_me', { p_key: key == null ? null : String(key), p_seen: !!seen }).then(function (r) {
      if (isObj(r) && r.on === true) return r;
      if (isObj(r) && r.on === false) return { on: false };
      return okOf(r).ok ? { ok: false, err: 'net' } : okOf(r);
    }).then(null, function () { return { ok: false, err: 'net' }; });
  }
  function voiceDel(key, id) {
    if (typeof id !== 'string' || !UUID.test(id)) return Promise.resolve({ ok: false, err: 'none' });
    return call('lec_voice_del', { p_key: key == null ? null : String(key), p_id: id }).then(okOf).then(null, function () { return { ok: false, err: 'net' }; });
  }
  /* 보냄 번호(같은 글을 두 번 눌러도 · 다시 보내도 서버에 한 줄) */
  function voiceCid() {
    var s = '', i, b = null;
    try { if (w.crypto && w.crypto.getRandomValues) { b = new Uint8Array(12); w.crypto.getRandomValues(b); } } catch (e) { b = null; }
    for (i = 0; i < 12; i += 1) s += ('0' + ((b ? b[i] : Math.floor(Math.random() * 256)) & 255).toString(16)).slice(-2);
    return 'c' + Date.now().toString(36) + '-' + s;
  }
  var VOICE_ERR = {
    off: '지금은 히즈톡을 쓸 수 없어요.',
    old: '지금은 히즈톡을 쓸 수 없어요.',
    agree: '히즈톡을 쓰려면 기록에 동의해 주세요.',
    no_consent: '히즈톡을 쓰려면 기록에 동의해 주세요.',
    len: '500자까지 쓸 수 있어요.',
    day: '오늘은 더 보낼 수 없어요. 내일 다시 써 주세요.',
    open: '답을 기다리는 이야기가 많아요. 답이 온 뒤에 다시 써 주세요.',
    dup: '같은 글을 방금 보냈어요.',
    busy: '지금은 보내는 분이 많아요. 조금 뒤에 다시 보내 주세요.',
    mute: '지금은 히즈톡을 쓸 수 없어요. 급한 일은 전화 주세요.',
    chain: '마무리된 이야기예요. 다시 보내 주세요.',
    input: '쓰는 사람을 다시 골라 주세요.',   /* 12-10 서버: cat · who · whn 값이 틀림 */
    key: '다시 들어와 주세요.'
  };
  function voiceErr(e) {
    return typeof e === 'string' && Object.prototype.hasOwnProperty.call(VOICE_ERR, e) ? VOICE_ERR[e] : '';
  }

  Lec.voicePut = voicePut;
  Lec.voiceMe = voiceMe;
  Lec.voiceDel = voiceDel;
  Lec.voiceCid = voiceCid;
  Lec.voiceErr = voiceErr;
  Lec.VOICE_ERR = VOICE_ERR;
  Lec.voiceReset = function () { gone = false; noCid = false; };
})(window);

/* ======================================================= DH1 장면 담기 (12-13 · 원장님 고르심 1번) — 학생 앱이 부르는 둘 lec_mark_me · lec_mark_set
   - markMe(key) → {ok:true, items:[{l, t, at}]}(보이는 강의만 · 새것부터) · 실패 {ok:false, err}
   - markSet(key, lecture, at, on) → {ok:true, at, marks:[초…]} · {ok:false, err:'key'|'lecture'|'input'|'ended'|'no_consent'|'many'}
   - 거절하지 않고 값으로: 서버에 함수 없음(404 · 401 · 403 · PGRST202 · 42883) = {ok:false, err:'old'}(이 쪽이 열려 있는 동안 다시 부르지 않음 · 화면은 담기 단추를 안 그림) · 그 밖 = {ok:false, err:'net'} */
(function (w) {
  'use strict';

  var Lec = w.Lec;
  if (!Lec) return;

  var gone = false, UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
  function isObj(v) { return !!v && typeof v === 'object' && Object.prototype.toString.call(v) !== '[object Array]'; }
  function isArr(v) { return Object.prototype.toString.call(v) === '[object Array]'; }
  function goneErr(e) {
    return !!e && (e.status === 404 || e.status === 401 || e.status === 403 ||
      e.code === 'PGRST202' || e.code === '42883');
  }
  function call(fn, a) {
    if (gone) return Promise.resolve({ ok: false, err: 'old' });
    var p;
    try { p = Promise.resolve(Lec.rpc(fn, a)); } catch (e0) { p = Promise.reject(e0); }
    return p.then(function (r) {
      if (isObj(r) && r.ok === true) return r;
      if (isObj(r) && r.ok === false && typeof r.err === 'string' && r.err) return { ok: false, err: r.err };
      return { ok: false, err: 'net' };
    }, function (e) {
      if (goneErr(e)) { gone = true; return { ok: false, err: 'old' }; }
      return { ok: false, err: 'net' };
    });
  }
  function secs(v) { var n = Math.floor(+v); return isFinite(n) && n >= 0 && n <= 86400 ? n : null; }
  function markMe(key) {
    return call('lec_mark_me', { p_key: key == null ? null : String(key) }).then(function (r) {
      var out = [], a, i, x, t;
      if (!r.ok) return r;
      a = isArr(r.items) ? r.items : [];
      for (i = 0; i < a.length; i += 1) {
        x = a[i];
        t = isObj(x) ? secs(x.t) : null;
        if (t == null || typeof x.l !== 'string' || !UUID.test(x.l)) continue;
        out.push({ l: x.l, t: t, at: typeof x.at === 'string' ? x.at : '' });
      }
      return { ok: true, items: out };
    });
  }
  function markSet(key, lecture, at, on) {
    var t = secs(at);
    if (typeof lecture !== 'string' || !UUID.test(lecture) || t == null) return Promise.resolve({ ok: false, err: 'input' });
    return call('lec_mark_set', { p_key: key == null ? null : String(key), p_lecture: lecture, p_at: t, p_on: !!on }).then(function (r) {
      var m = [], i, v;
      if (!r.ok) return r;
      for (i = 0; isArr(r.marks) && i < r.marks.length; i += 1) { v = secs(r.marks[i]); if (v != null) m.push(v); }
      return { ok: true, at: secs(r.at), marks: m };
    });
  }

  /* DH1-5 질문 수 미리 보기(검수 지적 1): lec_qna_peek → {ok:true, ats:[초…]}(지문마다 셀 장면 초만 · 읽음 표시 없음)
     함수 없는 서버 = {ok:false, err:'old'}(이 쪽이 열려 있는 동안 다시 부르지 않음 · 담기와 따로 셈) */
  var pgone = false;
  function qnPeek(key, lecture) {
    var p;
    if (pgone) return Promise.resolve({ ok: false, err: 'old' });
    if (typeof lecture !== 'string' || !UUID.test(lecture)) return Promise.resolve({ ok: false, err: 'input' });
    try { p = Promise.resolve(Lec.rpc('lec_qna_peek', { p_key: key == null ? null : String(key), p_lecture: lecture })); } catch (e0) { p = Promise.reject(e0); }
    return p.then(function (r) {
      var out = [], i, v;
      if (!(isObj(r) && r.ok === true)) return isObj(r) && r.ok === false && typeof r.err === 'string' && r.err ? { ok: false, err: r.err } : { ok: false, err: 'net' };
      for (i = 0; isArr(r.ats) && i < r.ats.length; i += 1) { v = secs(r.ats[i]); if (v != null) out.push(v); }
      return { ok: true, ats: out };
    }, function (e) {
      if (goneErr(e)) { pgone = true; return { ok: false, err: 'old' }; }
      return { ok: false, err: 'net' };
    });
  }

  Lec.markMe = markMe;
  Lec.markSet = markSet;
  Lec.qnPeek = qnPeek;
  Lec.markReset = function () { gone = false; pgone = false; };
})(window);

/* ======================================================= HK1 (12-20 · §8-HK1) 성장일지 «과제 칸» — 학생 앱이 부르는 둘 lec_hk_me · lec_hk_tap
   - hkLines(body.prepLines) → 단추가 서는 과제 글 목록(서버 · 선생님 앱과 글자까지 같은 규칙 · 많아야 12)
   - hkMe(key) → {ok:true, on, rows:[{cls, dk, t, s, e}]}(누른 줄만 · s · e = 시각 글 또는 null) · 실패 {ok:false, err}
   - hkTap(key, cls, dk, t, v) → {ok:true, s, e} · {ok:false, err:'key'|'off'|'old'|'line'|'input'|'busy'|'fail'} · v = 2 완료 · 1 진행 중 · 0 처음으로
   - 거절하지 않고 값으로: 서버에 함수 없음(404 · 401 · 403 · PGRST202 · 42883) = {ok:false, err:'gone'}(10분 동안 다시 부르지 않음 · 그 뒤 부르면 다시 물음 = SQL 을 나중에 넣어도 켜 둔 앱에 나옴) · 그 밖 = {ok:false, err:'net'}
     (다른 묶음은 함수 없음을 'old' 로 쓰지만 여기서 'old' 는 서버가 주는 «지난 일지» 라 'gone')
   - hkTap 은 keepalive(누르고 바로 앱을 닫아도 감) · 12초 안에 답이 없으면 'net' */
(function (w) {
  'use strict';

  var Lec = w.Lec;
  if (!Lec) return;

  var goneAt = 0;   /* 함수 없음을 본 때 */
  function isObj(v) { return !!v && typeof v === 'object' && Object.prototype.toString.call(v) !== '[object Array]'; }
  function isArr(v) { return Object.prototype.toString.call(v) === '[object Array]'; }
  function goneErr(e) {
    return !!e && (e.status === 404 || e.status === 401 || e.status === 403 ||
      e.code === 'PGRST202' || e.code === '42883');
  }
  /* 한 줄 다듬기: 앞뒤 공백 → 맨 앞 «숫자.» 한 번(점 바로 뒤가 숫자면 번호가 아님 = «1.5배속으로 듣기» 그대로) → 이어진 공백 하나로 → 400자(코드 포인트) */
  function hkNorm(t) {
    var s = String(t == null ? '' : t).replace(/^\s+|\s+$/g, '').replace(/^[0-9]+\.(?![0-9])\s*/, '').replace(/\s+/g, ' '), i = 0, n = 0, c;
    while (i < s.length && n < 400) {
      c = s.charCodeAt(i);
      i += c >= 0xD800 && c <= 0xDBFF && i + 1 < s.length && s.charCodeAt(i + 1) >= 0xDC00 && s.charCodeAt(i + 1) <= 0xDFFF ? 2 : 1;
      n += 1;
    }
    return s.slice(0, i);
  }
  function hkLines(prep) {
    var out = [], i, x, t;
    if (!isArr(prep)) return out;
    for (i = 0; i < prep.length && out.length < 12; i += 1) {
      x = prep[i];
      if (x && typeof x === 'object') x = x.t;
      if (typeof x !== 'string') continue;
      t = hkNorm(x);
      if (!t || '-=*#※—'.indexOf(t.charAt(0)) >= 0 || out.indexOf(t) >= 0) continue;
      out.push(t);
    }
    return out;
  }
  function at(v) { return typeof v === 'string' && isFinite(Lec.ts(v)) ? v : null; }
  function call(fn, a, opt, ms) {
    var p;
    if (goneAt && Math.abs(Date.now() - goneAt) < 600000) return Promise.resolve({ ok: false, err: 'gone' });
    goneAt = 0;
    try { p = Promise.resolve(Lec.rpc(fn, a, opt)); } catch (e0) { p = Promise.reject(e0); }
    p = p.then(function (r) {
      if (isObj(r) && r.ok === true) return r;
      if (isObj(r) && r.ok === false && typeof r.err === 'string' && r.err) return { ok: false, err: r.err };
      return { ok: false, err: 'net' };
    }, function (e) {
      if (goneErr(e)) { goneAt = Date.now(); return { ok: false, err: 'gone' }; }
      return { ok: false, err: 'net' };
    });
    if (!ms) return p;
    return new Promise(function (res) {
      var t = setTimeout(function () { res({ ok: false, err: 'net' }); }, ms);
      p.then(function (r) { clearTimeout(t); res(r); });
    });
  }
  function hkMe(key) {
    return call('lec_hk_me', { p_key: key == null ? null : String(key) }).then(function (r) {
      var out = [], a, i, x;
      if (!r.ok) return r;
      a = isArr(r.rows) ? r.rows : [];
      for (i = 0; i < a.length && out.length < 200; i += 1) {
        x = a[i];
        if (!isObj(x) || typeof x.cls !== 'string' || typeof x.dk !== 'string' || typeof x.t !== 'string' || !x.t) continue;
        out.push({ cls: x.cls, dk: x.dk, t: x.t, s: at(x.s), e: at(x.e) });
      }
      return { ok: true, on: r.on === true, rows: out };
    });
  }
  function hkTap(key, cls, dk, t, v) {
    return call('lec_hk_tap', { p_key: key == null ? null : String(key), p_cls: String(cls), p_dk: String(dk), p_t: String(t), p_v: v }, { keepalive: true }, 12000)
      .then(function (r) { return r.ok ? { ok: true, s: at(r.s), e: at(r.e) } : r; });
  }

  Lec.hkNorm = hkNorm;
  Lec.hkLines = hkLines;
  Lec.hkMe = hkMe;
  Lec.hkTap = hkTap;
  Lec.hkReset = function () { goneAt = 0; };   /* 시험용: 옛 서버 표시를 처음으로 */
})(window);

/* ======================================================= GM1 (12-23) 보호자 한 장 — 학생 앱이 부르는 둘 lec_family · lec_cheer_put
   - famMe(key, 's') → {ok:true, cheer:{w, day}|null}(가벼움 · 7일 안 가장 새것) · famMe(key, 'p') → {ok:true, from, to, kind, n, ask:[{w, m}], cheer(오늘 것)}
     kind = 'back' 되찾은 단어 · 'memo' 외운 단어 · 'lec' 끝까지 본 영상 · 'hk' 마친 과제 · '' 없음
   - cheerPut(key, w) → {ok:true, cheer} · w = 1 애썼어 · 2 고마워 · 3 응원할게 · 0 거둠 · keepalive · 12초
   - 거절하지 않고 값으로: 함수 없음 = {ok:false, err:'gone'}(10분 동안 다시 부르지 않음) · 끊김 · 모르는 답 = 'net' · 그 밖 = 서버 err 그대로 */
(function (w) {
  'use strict';

  var Lec = w.Lec;
  if (!Lec) return;

  var goneAt = 0, DAY = /^\d{4}-\d{2}-\d{2}$/;
  function isObj(v) { return !!v && typeof v === 'object' && Object.prototype.toString.call(v) !== '[object Array]'; }
  function goneErr(e) {
    return !!e && (e.status === 404 || e.status === 401 || e.status === 403 ||
      e.code === 'PGRST202' || e.code === '42883');
  }
  function call(fn, a, opt, ms) {
    var p;
    if (goneAt && Math.abs(Date.now() - goneAt) < 600000) return Promise.resolve({ ok: false, err: 'gone' });
    goneAt = 0;
    try { p = Promise.resolve(Lec.rpc(fn, a, opt)); } catch (e0) { p = Promise.reject(e0); }
    p = p.then(function (r) {
      if (isObj(r) && r.ok === true) return r;
      if (isObj(r) && r.ok === false && typeof r.err === 'string' && r.err) return { ok: false, err: r.err };
      return { ok: false, err: 'net' };
    }, function (e) {
      if (goneErr(e)) { goneAt = Date.now(); return { ok: false, err: 'gone' }; }
      return { ok: false, err: 'net' };
    });
    if (!ms) return p;
    return new Promise(function (res) {
      var t = setTimeout(function () { res({ ok: false, err: 'net' }); }, ms);
      p.then(function (r) { clearTimeout(t); res(r); });
    });
  }
  function cheer(c) { return isObj(c) && (c.w === 1 || c.w === 2 || c.w === 3) && DAY.test(c.day) ? { w: c.w, day: c.day } : null; }
  function famMe(key, who) {
    return call('lec_family', { p_key: key == null ? null : String(key), p_who: who === 'p' ? 'p' : 's' }).then(function (r) {
      var o, i, x;
      if (!r.ok) return r;
      if (who !== 'p') return { ok: true, cheer: cheer(r.cheer) };
      o = { ok: true, from: '', to: '', kind: '', n: 0, ask: [], cheer: cheer(r.cheer) };
      if (!DAY.test(r.from) || !DAY.test(r.to) || !/^(back|memo|lec|hk)$/.test(r.kind) || !(r.n >= 1)) return o;
      o.from = r.from; o.to = r.to; o.kind = r.kind; o.n = Math.floor(r.n);
      for (i = 0; r.ask && i < r.ask.length && o.ask.length < 3; i += 1) {
        x = r.ask[i];
        if (isObj(x) && typeof x.w === 'string' && x.w && typeof x.m === 'string' && x.m) o.ask.push({ w: x.w, m: x.m });
      }
      return o;
    });
  }
  function cheerPut(key, v) {
    return call('lec_cheer_put', { p_key: key == null ? null : String(key), p_w: v }, { keepalive: true }, 12000)
      .then(function (r) { return r.ok ? { ok: true, cheer: cheer(r.cheer) } : r; });
  }

  Lec.famMe = famMe;
  Lec.cheerPut = cheerPut;
  Lec.famReset = function () { goneAt = 0; };   /* 시험용: 옛 서버 표시를 처음으로 */
})(window);
