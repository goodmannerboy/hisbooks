/* 히즈클래스 단어 엑셀(.xlsx) 읽기(선생님 화면 «세트» 보관함 · 원장님만 · «엑셀 넣기»를 처음 누를 때 읽음 · 12-25 BX1)
   window.LecXlsx = { read(blob, 파일 이름) → Promise(늘 이행 · 던지지 않음), batches(세트들) → [[차례 번호…], …] }
   ① 클래스카드 «세트 일괄 내보내기»(from 'cc'): 한 시트에 [[세트 이름]] → 번호 | 단어 | 뜻 | 예문(해석) → 문항들
   ② 그 밖의 단어 표(from 'tbl'): 시트마다 한 세트 · 칸 이름(단어 · 뜻 …)이 있으면 그 칸, 없으면 영어 칸 · 한글 칸 짝을 찾음
      나란한 짝이 여럿이면 왼쪽부터 이어 붙임 · 짝 왼쪽의 번호 칸도 가져옴
   .xlsx = zip: 가운데 목록 → DecompressionStream 으로 필요한 것만 풂(푼 크기를 세다가 80MB 를 넘으면 바로 멈춤) → DOMParser 로 조각조각
   글자는 바꾸지 않고 그대로 돌려줌(화면에 넣을 때 막는 것은 화면 몫) · 매크로 · 그림 · 바깥 링크는 풀지도 읽지도 않음
   화면을 만지지 않음 · 바깥 요청 없음 · ES5 + Promise */
(function (w) {
  'use strict';

  var MB = 1048576, MAX_FILE = 20 * MB, MAX_OUT = 80 * MB, STEP = 8192, PIECE = 500000;
  var LIM = 300, T_MAX = 60, W_MAX = 100, M_MAX = 200, N_MAX = 8, EX_MAX = 600, COLS = 16;
  var B_SETS = 60, B_ITEMS = 1500, B_BYTES = 700 * 1024;

  var HAN = /[가-힣]/, LAT = /[A-Za-z]/, TT = /^\[\[(.+?)\]\]$/;
  var NUM = /^(\d{1,5})[.)]?$/, NUMR = /^(\d{1,5}\s*[~\u301C\uFF5E\-\u2013]\s*\d{1,5})[.)]?$/;
  var SEC = /^(unit|day|part|chapter|lesson|week|test|section)\s*[\divx]+\s*[.:]?$/i;

  function set(s) { var o = {}, a = s.split(' '), i; for (i = 0; i < a.length; i += 1) o['#' + a[i]] = 1; return o; }
  /* 칸 이름(빈칸 · 점 · 괄호 안을 빼고 소문자로) */
  var H_W = set('단어 영어 영단어 어휘 낱말 표제어 숙어 표현 어구 영어단어 영어표현 단어/숙어 스펠링 철자 word words english vocabulary vocab voca spelling expression expressions term phrase');
  var H_M = set('뜻 의미 단어의미 단어뜻 한글 한글뜻 한국어 한국어뜻 우리말 우리말뜻 국어 해석 풀이 뜻풀이 meaning meanings korean definition translation');
  var H_N = set('번호 순번 연번 문항 문항번호 문번 문제 문제번호 no num number #');
  var H_X = /^(예문|예시|문장|example|sentence)/;

  function str(v) { return v == null ? '' : String(v); }
  function isIn(o, k) { return Object.prototype.hasOwnProperty.call(o, '#' + k); }
  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function fail(err) { return { lx: err }; }                         /* 안에서만 던지는 까닭 → read 가 {ok:false, err} 로 바꿈 */
  function rest() { return new Promise(function (ok) { setTimeout(ok, 0); }); }   /* 화면이 숨 쉴 틈 */

  /* 글자 수는 서버의 char_length 와 같은 셈(그림 글자 하나 = 1) */
  function cps(s) {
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
  function left(s, n) { return s.length <= n ? s : cps(s).slice(0, Math.max(0, n)).join(''); }

  /* 칸 글: 칸 안 줄바꿈은 빈칸 하나로 잇고 앞뒤 빈칸을 뺌 */
  function flat(s) {
    var a, i;
    if (s.indexOf('\n') < 0) return s.trim();
    a = s.split('\n');
    for (i = 0; i < a.length; i += 1) a[i] = a[i].trim();
    return a.join(' ').trim();
  }

  /* ---- zip ---- */
  function u16(b, p) { return b[p] | (b[p + 1] << 8); }
  function u32(b, p) { return (b[p] | (b[p + 1] << 8) | (b[p + 2] << 16) | (b[p + 3] << 24)) >>> 0; }
  function u64(b, p) { return u32(b, p) + u32(b, p + 4) * 4294967296; }

  /* 옛 .xls 와 암호 걸린 .xlsx 는 같은 상자(OLE)에 듦 · 목록 줄(128바이트 자리)의 이름으로 가름 */
  function ole(b) {
    var nm = ['EncryptedPackage', 'Workbook', 'Book'], hit = {}, p, i, j, s;
    for (p = 512; p + 128 <= b.length; p += 128) {
      for (i = 0; i < nm.length; i += 1) {
        s = nm[i];
        if (b[p] !== s.charCodeAt(0) || b[p + 64] !== s.length * 2 + 2) continue;
        for (j = 0; j < s.length; j += 1) { if (b[p + j * 2] !== s.charCodeAt(j) || b[p + j * 2 + 1]) break; }
        if (j === s.length) hit[s] = 1;
      }
    }
    return hit.EncryptedPackage ? 'lock' : (hit.Workbook || hit.Book ? 'xls' : 'type');
  }

  /* 가운데 목록(central directory) → {이름: {m 방법, f 표시, crc, cs 눌린 크기, us 푼 크기, at 머리 자리}} · 크기는 늘 여기 것을 씀(data descriptor 가 붙어도 맞음) */
  function zipDir(b) {
    var e = -1, p, i, n, cnt, at, sz, nl, xl, cl, name, o, x, xe, out = {}, z;
    for (p = b.length - 22; p >= 0 && p >= b.length - 65557; p -= 1) {
      if (b[p] === 0x50 && u32(b, p) === 0x06054b50) { e = p; break; }
    }
    if (e < 0) throw fail('bad');
    cnt = u16(b, e + 10); sz = u32(b, e + 12); at = u32(b, e + 16);
    if ((cnt === 0xFFFF || at === 0xFFFFFFFF || sz === 0xFFFFFFFF) && e >= 20 && u32(b, e - 20) === 0x07064b50) {   /* zip64 */
      z = u64(b, e - 12);
      if (z + 56 > b.length || u32(b, z) !== 0x06064b50) throw fail('bad');
      cnt = u64(b, z + 32); at = u64(b, z + 48);
    }
    p = at;
    for (i = 0; i < cnt; i += 1) {
      if (p + 46 > b.length || u32(b, p) !== 0x02014b50) throw fail('bad');
      nl = u16(b, p + 28); xl = u16(b, p + 30); cl = u16(b, p + 32);
      if (p + 46 + nl + xl + cl > b.length) throw fail('bad');
      name = '';
      for (n = 0; n < nl; n += 1) name += String.fromCharCode(b[p + 46 + n]);
      o = { f: u16(b, p + 8), m: u16(b, p + 10), crc: u32(b, p + 16), cs: u32(b, p + 20), us: u32(b, p + 24), at: u32(b, p + 42) };
      x = p + 46 + nl; xe = x + xl;
      while (x + 4 <= xe) {
        if (u16(b, x) === 1) {
          n = x + 4;
          if (o.us === 0xFFFFFFFF && n + 8 <= xe) { o.us = u64(b, n); n += 8; }
          if (o.cs === 0xFFFFFFFF && n + 8 <= xe) { o.cs = u64(b, n); n += 8; }
          if (o.at === 0xFFFFFFFF && n + 8 <= xe) o.at = u64(b, n);
        }
        x += 4 + u16(b, x + 2);
      }
      out['#' + name.replace(/\\/g, '/').replace(/^\/+/, '').toLowerCase()] = o;
      p += 46 + nl + xl + cl;
    }
    return out;
  }

  var crcT = null;
  function crcAdd(c, b) {
    var i, k, v;
    if (!crcT) {
      crcT = [];
      for (i = 0; i < 256; i += 1) { v = i; for (k = 0; k < 8; k += 1) v = v & 1 ? (v >>> 1) ^ 0xEDB88320 : v >>> 1; crcT.push(v >>> 0); }
    }
    for (i = 0; i < b.length; i += 1) c = crcT[(c ^ b[i]) & 255] ^ (c >>> 8);
    return c;
  }

  /* 압축 풀기: 눌린 글을 8KB 씩만 먹임(한 번에 다 먹이면 크롬이 풀린 것을 모두 메모리에 쌓음) → 푼 크기가 남은 몫을 넘으면 바로 멈춤 */
  function inflate(b, room) {
    var ds, p = 0, src, rd;
    if (typeof w.DecompressionStream !== 'function' || typeof w.ReadableStream !== 'function') return Promise.reject(fail('browser'));
    try { ds = new w.DecompressionStream('deflate-raw'); } catch (e) { return Promise.reject(fail('browser')); }
    try {
      src = new w.ReadableStream({
        pull: function (c) {
          if (p >= b.length) { c.close(); return; }
          c.enqueue(b.slice(p, p + STEP));
          p += STEP;
        }
      }, { highWaterMark: 0 });
      rd = src.pipeThrough(ds).getReader();
    } catch (e2) { return Promise.reject(fail('browser')); }
    return new Promise(function (ok, no) {
      var got = [], n = 0;
      function next() {
        rd.read().then(function (r) {
          if (r.done) { ok({ a: got, n: n }); return; }
          n += r.value.length;
          if (n > room) {
            got = null;
            try { rd.cancel().then(null, function () { /* 없음 */ }); } catch (e3) { /* 없음 */ }
            no(fail('big'));
            return;
          }
          got.push(r.value);
          next();
        }, function () { no(fail('bad')); });
      }
      next();
    });
  }

  /* 한 파일을 풀어 글로 · Z = {b 바이트, d 목록, left 남은 몫} · 없는 파일이면 null */
  function part(Z, name) {
    var o = Z.d['#' + name.toLowerCase()], p, raw;
    if (!o) return Promise.resolve(null);
    if (o.f & 1) return Promise.reject(fail('lock'));
    if (o.us > Z.left) return Promise.reject(fail('big'));
    p = o.at;
    if (p + 30 > Z.b.length || u32(Z.b, p) !== 0x04034b50) return Promise.reject(fail('bad'));
    p += 30 + u16(Z.b, p + 26) + u16(Z.b, p + 28);
    if (p + o.cs > Z.b.length || (o.m !== 0 && o.m !== 8)) return Promise.reject(fail('bad'));
    raw = Z.b.subarray(p, p + o.cs);
    return (o.m === 8 ? inflate(raw, Z.left) : Promise.resolve({ a: [raw], n: raw.length })).then(function (r) {
      var c = 0xFFFFFFFF, i, one, at = 0;
      if (r.n > Z.left) throw fail('big');
      if (r.n !== o.us) throw fail('bad');
      Z.left -= r.n;
      one = r.a.length === 1 ? r.a[0] : new Uint8Array(r.n);
      for (i = 0; i < r.a.length; i += 1) {
        c = crcAdd(c, r.a[i]);
        if (r.a.length > 1) { one.set(r.a[i], at); at += r.a[i].length; r.a[i] = null; }
      }
      if (((c ^ 0xFFFFFFFF) >>> 0) !== o.crc) throw fail('bad');
      return decode(one);
    });
  }
  function decode(b) {
    var enc = 'utf-8', h = '', i, m, s;
    if (b[0] === 0xFF && b[1] === 0xFE) enc = 'utf-16le';
    else if (b[0] === 0xFE && b[1] === 0xFF) enc = 'utf-16be';
    else {
      for (i = 0; i < 100 && i < b.length; i += 1) h += String.fromCharCode(b[i]);
      m = /^(?:\xEF\xBB\xBF)?<\?xml[^>]*?encoding\s*=\s*["']([\w.\-]+)["']/.exec(h);
      if (m) enc = m[1];
    }
    try { s = new w.TextDecoder(enc).decode(b); } catch (e) { s = new w.TextDecoder('utf-8').decode(b); }
    if (/<!DOCTYPE/i.test(s.slice(0, 2000))) throw fail('bad');      /* 엑셀 파일에는 없는 것(글자를 불리는 꾀에 쓰임) */
    return s;
  }

  /* ---- XML ---- */
  function xml(s) {
    var d;
    try { d = new w.DOMParser().parseFromString(s, 'application/xml'); } catch (e) { return null; }
    return !d || !d.documentElement || d.getElementsByTagName('parsererror').length ? null : d;
  }
  function xmlOr(s) { var d = xml(s); if (!d) throw fail('bad'); return d; }
  function kids(el, name) {
    var out = [], c;
    for (c = el.firstChild; c; c = c.nextSibling) { if (c.nodeType === 1 && (!name || c.localName === name)) out.push(c); }
    return out;
  }
  function kid(el, name) {
    var c;
    for (c = el.firstChild; c; c = c.nextSibling) { if (c.nodeType === 1 && c.localName === name) return c; }
    return null;
  }
  function all(d, name) { return d.getElementsByTagNameNS('*', name); }
  function relId(el) {
    var a = el.attributes, i;
    for (i = 0; i < a.length; i += 1) { if (a[i].localName === 'id' && a[i].name.indexOf(':') > 0) return a[i].value; }
    return '';
  }

  /* 큰 XML 은 `</row>` · `</si>` 자리에서 50만 자쯤으로 잘라 조각마다 DOMParser 에 넣고 사이마다 쉼(한꺼번에 넣으면 메모리가 크게 들고 화면이 멈춤)
     조각이 하나라도 안 읽히면 통째로 다시 읽음 · each(요소) = 조각 안의 row 나 si 하나씩 차례로 */
  function walk(s, box, item, fresh, each) {
    var re = new RegExp('<((?:[\\w.\\-]+:)?)' + box + '(?:\\s[^>]*)?>'), m = re.exec(s), root, p, end, tail, open, shut, tag;
    function run(d) {
      var bx = d.documentElement.localName === box ? d.documentElement : all(d, box)[0], c;
      if (!bx) return;
      for (c = bx.firstChild; c; c = c.nextSibling) { if (c.nodeType === 1 && c.localName === item) each(c); }
    }
    function whole() { fresh(); run(xmlOr(s)); return Promise.resolve(); }
    fresh();
    if (!m || s.length < PIECE || /\/>$/.test(m[0])) return whole();
    root = /<(?![?!])([\w.\-:]+)(?:\s[^>]*)?>/.exec(s);
    tag = '</' + m[1] + item + '>'; tail = '</' + m[1] + box + '>';
    p = m.index + m[0].length; end = s.lastIndexOf(tail);
    if (!root || end < p) return whole();
    if (root.index === m.index) { open = m[0]; shut = tail; }
    else { open = root[0] + m[0]; shut = tail + '</' + root[1] + '>'; }
    function next() {
      var q, d;
      if (p >= end) return Promise.resolve();
      q = p + PIECE >= end ? -1 : s.indexOf(tag, p + PIECE);
      q = q < 0 || q >= end ? end : q + tag.length;
      d = xml(open + s.slice(p, q) + shut);
      if (!d) return whole();
      run(d);
      p = q;
      return rest().then(next);
    }
    return next();
  }

  /* 예문: 짝이 맞는 { }(굵게 할 어휘)는 남기고, 짝이 안 맞거나 길이에서 잘려 깨지면 모두 뺌 */
  function exOf(s) {
    s = left(String(s).trim(), EX_MAX);
    return /^[^{}]*(?:\{[^{}\n]+\}[^{}]*)*$/.test(s) ? s : s.replace(/[{}]/g, '').trim();
  }
  /* 글자 덩이(si · is): 서식으로 나뉜 r/t 는 잇고 발음 표시 rPh 는 뺌 */
  function rich(el) {
    var s = '', c, t;
    for (c = el.firstChild; c; c = c.nextSibling) {
      if (c.nodeType !== 1) continue;
      if (c.localName === 't') s += c.textContent;
      else if (c.localName === 'r') { t = kid(c, 't'); if (t) s += t.textContent; }
    }
    return esc(s);
  }
  /* 엑셀이 못 쓰는 글자를 적는 꼴 _x000D_ 를 풀고, 저장할 수 없는 글자(제어 글자 · 짝 없는 반쪽)는 뺌 · 줄바꿈은 \n 하나로 */
  function esc(s) {
    if (s.indexOf('_x') >= 0) {
      s = s.replace(/_x([0-9A-Fa-f]{4})_/g, function (a, h) { return String.fromCharCode(parseInt(h, 16)); })
        .replace(/[\uD800-\uDBFF][\uDC00-\uDFFF]|[\uD800-\uDFFF]/g, function (a) { return a.length === 2 ? a : ''; });
    }
    return s.replace(/\r\n?/g, '\n').replace(/[\x00-\x08\x0B\x0C\x0E-\x1F]/g, '');
  }

  /* 날짜 서식인 칸 모양 번호들 → {번호: 1} */
  function dateStyles(d) {
    var fm = {}, out = {}, a, i, k, c, id;
    if (!d) return out;
    a = all(d, 'numFmt');
    for (i = 0; i < a.length; i += 1) {
      if (a[i].parentNode.localName !== 'numFmts') continue;
      c = str(a[i].getAttribute('formatCode')).replace(/"[^"]*"|\\.|_.|\*./g, '').replace(/\[(?!h+\]|m+\]|s+\])[^\]]*\]/gi, '').split(';')[0];
      fm['#' + a[i].getAttribute('numFmtId')] = /[ymdhs]/i.test(c) && !/general/i.test(c);
    }
    c = all(d, 'cellXfs')[0];
    k = c ? kids(c, 'xf') : [];
    for (i = 0; i < k.length; i += 1) {
      id = +(k[i].getAttribute('numFmtId') || 0);
      if (isIn(fm, id) ? fm['#' + id] : (id >= 14 && id <= 22) || (id >= 27 && id <= 36) || (id >= 45 && id <= 47) || (id >= 50 && id <= 58)) out['#' + i] = 1;
    }
    return out;
  }
  /* 엑셀 날짜 수 → «2026-12-25» · 시각만이면 «16:52» · 둘 다면 «2026-12-25 16:52» */
  function dateOf(v, d1904) {
    var day = Math.floor(v), min = Math.round((v - day) * 1440), t, s;
    if (min === 1440) { day += 1; min = 0; }
    t = pad(Math.floor(min / 60)) + ':' + pad(min % 60);
    if (!d1904 && day < 1) return t;
    s = new Date(Date.UTC(1899, 11, 30) + (day + (d1904 ? 1462 : (day < 60 ? 1 : 0))) * 864e5);
    if (isNaN(s.getTime())) return '';
    s = s.getUTCFullYear() + '-' + pad(s.getUTCMonth() + 1) + '-' + pad(s.getUTCDate());
    return min ? s + ' ' + t : s;
  }

  /* 칸 하나의 글(줄바꿈 그대로) */
  function cellText(c, X) {
    var t = c.getAttribute('t') || 'n', v, n;
    if (t === 'inlineStr') { v = kid(c, 'is'); return v ? rich(v) : ''; }
    v = kid(c, 'v');
    v = v ? v.textContent : '';
    if (t === 's') { n = parseInt(v, 10); return n >= 0 && n < X.ss.length ? X.ss[n] : ''; }
    if (t === 'e' || !v) return '';                                  /* #N/A · #NAME? = 글이 없는 칸 */
    if (t === 'b') return v.trim() === '1' || v.trim() === 'true' ? 'TRUE' : 'FALSE';
    if (t === 'str') return esc(v);
    if (t === 'd') return v.replace(/T00:00(:00(\.0+)?)?Z?$/, '').replace('T', ' ');
    n = Number(v);
    if (!v.trim() || isNaN(n)) return esc(v);
    if (isIn(X.dt, c.getAttribute('s') || 0)) return dateOf(n, X.d1904);
    return String(Number(n.toPrecision(15)));
  }
  function colOf(r) {
    var i, n = 0, c;
    for (i = 0; i < r.length; i += 1) {
      c = r.charCodeAt(i);
      if (c >= 97 && c <= 122) c -= 32;
      if (c < 65 || c > 90) break;
      n = n * 26 + c - 64;
    }
    return n - 1;
  }
  /* 시트 → [{r 엑셀 줄 번호, c 칸 글(왼쪽 16칸 · 빈칸 ''), x 넷째 칸처럼 줄바꿈이 있는 칸의 본디 글 {칸: 글}}] · 빈 줄은 뺌 */
  function sheetRows(s, X) {
    var out = [], last = 0;
    return walk(s, 'sheetData', 'row', function () { out = []; last = 0; }, function (el) {
      var r = parseInt(el.getAttribute('r'), 10), c, i = -1, k, v, row, any = false;
      last = r > 0 ? r : last + 1;
      row = { r: last, c: [], x: null };
      for (c = el.firstChild; c; c = c.nextSibling) {
        if (c.nodeType !== 1 || c.localName !== 'c') continue;
        k = c.getAttribute('r');
        k = k ? colOf(k) : -1;
        i = k >= 0 ? k : i + 1;
        if (i >= COLS) continue;
        v = cellText(c, X);
        if (!v) continue;
        while (row.c.length < i) row.c.push('');
        row.c[i] = flat(v);
        if (row.c[i]) any = true;
        if (v.indexOf('\n') >= 0) { if (!row.x) row.x = {}; row.x[i] = v; }
      }
      if (any) out.push(row);
    }).then(function () { return out; });
  }

  /* ---- 단어 읽기 ---- */
  function at(r, i) { return i >= 0 && i < r.c.length ? r.c[i] || '' : ''; }
  function head(s) { return s.toLowerCase().replace(/\([^()]*\)|\[[^\[\]]*\]/g, '').replace(/[\s.:·*]+/g, ''); }
  function isHead(a, b) { return isIn(H_W, head(a)) && isIn(H_M, head(b)); }
  function numOf(s) { var m = NUM.exec(s) || NUMR.exec(s); s = m ? m[1] : ''; return s.length > N_MAX ? '' : s; }

  /* 한 줄 넣기: 빈칸 · 길이를 보고 문항이나 뺀 줄로 */
  function add(S, row, n, a, b, ex, drop) {
    var why = !a ? 'w' : (!b ? 'm' : (a.length > W_MAX && clen(a) > W_MAX ? 'wlen' : (b.length > M_MAX && clen(b) > M_MAX ? 'mlen' : '')));
    if (why) { drop.push({ set: S.t, row: row.r, why: why, w: a, m: b }); return; }
    S.it.push({ n: n, w: a, m: b });
    S.ex.push(ex);
  }

  /* ① 클래스카드 꼴 · [[ ]] 줄이 없으면 null */
  function classcard(rows, drop) {
    var out = [], cur = null, col = null, i, j, m, r, h;
    for (i = 0; i < rows.length; i += 1) {
      r = rows[i];
      m = TT.exec(at(r, 0));
      if (m && m[1].trim()) { cur = { t: m[1].trim(), it: [], ex: [] }; out.push(cur); col = null; continue; }
      if (!cur) continue;
      if (!col) {
        h = { n: -1, w: -1, m: -1, x: -1 };
        for (j = 0; j < r.c.length; j += 1) {
          m = head(at(r, j));
          if (m === '번호' && h.n < 0) h.n = j;
          else if (m === '단어' && h.w < 0) h.w = j;
          else if (m === '뜻' && h.m < 0) h.m = j;
          else if (m.indexOf('예문') === 0 && h.x < 0) h.x = j;
        }
        if (h.w >= 0 && h.m >= 0) { col = h; continue; }
        col = { n: 0, w: 1, m: 2, x: 3 };                            /* 칸 이름이 없으면 늘 오던 차례로 */
        if (h.n === 0) continue;
      }
      if (at(r, col.w) === '단어' && at(r, col.m) === '뜻') continue;
      j = col.x >= 0 && r.x && r.x[col.x] ? r.x[col.x] : at(r, col.x);
      add(cur, r, numOf(at(r, col.n)), at(r, col.w), at(r, col.m), exOf(j), drop);
    }
    return out.length ? out : null;
  }

  /* ② 그 밖의 표: 영어 칸 a · 한글 칸 b 짝마다 «맞는 줄» 수를 세어 고름 */
  function okPair(a, b) { return LAT.test(a) && !HAN.test(a) && HAN.test(b); }
  function mid(a) { a.sort(function (x, y) { return x - y; }); return a.length ? a[Math.floor(a.length / 2)] : 0; }
  /* 짝 고르기: 가장 많은 짝의 80% 가 넘는 것 가운데 가장 가까운 칸끼리 먼저 · 쓴 칸은 빼고 되풀이(첫 짝의 30% 밑은 버림) */
  function greedy(P) {
    var used = {}, got = [], g0 = 0, best, top, i, p;
    for (;;) {
      top = 0; best = null;
      for (i = 0; i < P.length; i += 1) { p = P[i]; if (!used[p.a] && !used[p.b] && p.g > top) top = p.g; }
      if (!top || top < g0 * 0.3) break;
      for (i = 0; i < P.length; i += 1) {
        p = P[i];
        if (used[p.a] || used[p.b] || p.g < top * 0.8) continue;
        if (!best || p.d < best.d || (p.d === best.d && p.g > best.g)) best = p;
      }
      if (!g0) g0 = best.g;
      used[best.a] = used[best.b] = 1;
      got.push(best);
    }
    return got;
  }
  /* 왼쪽 영어 · 오른쪽 한글 / 그 거꾸로 / 섞임 셋을 대어 보고, 담는 줄이 비슷하면 칸 사이가 가까운 쪽(두 단 표에서 옆 단의 뜻과 엇갈리지 않게) */
  function choose(P) {
    var T = [P.filter(function (p) { return p.a < p.b; }), P.filter(function (p) { return p.a > p.b; }), P], top = 0, best = null, i;
    for (i = 0; i < 3; i += 1) {
      T[i] = { got: greedy(T[i]), g: 0, d: 0 };
      T[i].got.forEach(function (t) { return function (p) { t.g += p.g; t.d += p.g * p.d; }; }(T[i]));
      if (T[i].g) T[i].d /= T[i].g;
      if (T[i].g > top) top = T[i].g;
    }
    for (i = 0; i < 3; i += 1) { if (T[i].g && T[i].g >= top * 0.85 && (!best || T[i].d < best.d - 1e-9)) best = T[i]; }
    return best ? best.got : [];
  }
  function loose(rows, name, drop) {
    var S = { t: name, it: [], ex: [] }, w0 = 0, i, j, k, r, hd = -1, from = 0, L = [], P = [], Q, got, na = {}, C, seen, q, wc;
    for (i = 0; i < rows.length; i += 1) if (rows[i].c.length > w0) w0 = rows[i].c.length;
    /* 칸 이름 줄: 처음 40줄 안에서 단어 이름과 뜻 이름이 함께 든 첫 줄 */
    for (i = 0; i < rows.length && i < 40 && hd < 0; i += 1) {
      r = rows[i]; C = { w: 0, m: 0 };
      for (j = 0; j < r.c.length; j += 1) { k = head(at(r, j)); if (isIn(H_W, k)) C.w += 1; else if (isIn(H_M, k)) C.m += 1; }
      if (C.w && C.m) hd = i;
    }
    if (hd >= 0) for (j = 0; j < w0; j += 1) na[j] = head(at(rows[hd], j));
    if (hd >= 0 && hd < 10) from = hd + 1;                           /* 칸 이름 위는 제목 · 이름 칸 */
    /* 칸마다: 영어 줄 · 한글 줄 표시 */
    for (j = 0; j < w0; j += 1) {
      C = { e: [], h: [], u: 0, n: 0, wc: 0 }; seen = {}; wc = [];
      for (i = from; i < rows.length; i += 1) {
        q = at(rows[i], j);
        k = HAN.test(q);
        C.h.push(k); C.e.push(!k && LAT.test(q));
        if (!k && LAT.test(q)) {
          C.n += 1; wc.push(q.split(/\s+/).length);
          if (!Object.prototype.hasOwnProperty.call(seen, '#' + q)) { seen['#' + q] = 1; C.u += 1; }
        }
      }
      C.wc = mid(wc);
      L.push(C);
    }
    for (i = 0; i < w0; i += 1) for (j = 0; j < w0; j += 1) {
      if (i === j || !L[i].n) continue;
      C = 0;
      for (k = 0; k < L[i].e.length; k += 1) {
        if (L[i].e[k] && L[j].h[k] && !isHead(at(rows[from + k], i), at(rows[from + k], j))) C += 1;
      }
      if (C) P.push({ a: i, b: j, g: C, d: Math.abs(i - j) });
    }
    /* 칸 이름이 있으면 그 이름으로 · 이름 없는 뜻 칸이 남으면(«표제어 뜻 파생어 뜻») 바로 왼쪽 칸과 짝(예문은 뺌) */
    got = [];
    if (hd >= 0) {
      got = choose(P.filter(function (p) { return isIn(H_W, na[p.a]) && isIn(H_M, na[p.b]); }));
      if (got.length) {
        q = {};
        got.forEach(function (p) { q[p.a] = q[p.b] = 1; });
        P.forEach(function (p) {
          if (p.a !== p.b - 1 || q[p.a] || q[p.b] || !isIn(H_M, na[p.b]) || H_X.test(na[p.a]) || !na[p.a] || p.g < got[0].g * 0.3) return;
          q[p.a] = q[p.b] = 1; got.push(p);
        });
      }
    }
    if (!got.length) {
      /* 같은 말이 되풀이되는 칸(«DAY 01» · «파생어»)은 단어 칸이 아님 */
      Q = P.filter(function (p) { return (L[p.a].n < 10 || L[p.a].u >= L[p.a].n * 0.5) && !(hd >= 0 && H_X.test(na[p.a])); });
      got = choose(Q.length ? Q : P);
      /* 단어 짝 옆의 문장 짝(예문 · 해석)은 단어로 넣지 않음 */
      if (got.length > 1) {
        k = Math.min.apply(null, got.map(function (p) { return L[p.a].wc; }));
        if (k <= 3) got = got.filter(function (p) { return L[p.a].wc < 5; });
      }
    }
    got.sort(function (x, y) { return x.a - y.a; });
    got.forEach(function (p, gi) { pair(S, rows, from, p, gi ? Math.max(got[gi - 1].a, got[gi - 1].b) : -1, got, na, hd, drop); });
    return S;
  }
  /* 짝 하나의 줄들을 S 에 · lo = 왼쪽 단의 끝 칸(번호 칸은 그 오른쪽에서 찾음) */
  function pair(S, rows, from, p, lo, got, na, hd, drop) {
    var named = hd >= 0, nc = -1, j, i, r, a, b, f = -1, t, n, st = S.it.length, dr = [];
    for (j = Math.min(p.a, p.b) - 1; j > lo && nc < 0; j -= 1) {
      if (named && na[j] && !isIn(H_N, na[j])) continue;
      t = n = 0;
      for (i = from; i < rows.length; i += 1) {
        if (!okPair(at(rows[i], p.a), at(rows[i], p.b))) continue;
        a = at(rows[i], j); t += 1;
        if (a) n += numOf(a) ? 1 : -4;
      }
      if (t && n >= t * 0.5) nc = j;
    }
    /* 단어가 시작하는 줄 f: 칸 이름 바로 아래 · 이름이 없으면 첫 영어 · 한글 줄(그 위에 빈 줄 없이 붙은 «the 비교급» 같은 줄까지) */
    if (named) f = hd + 1;
    for (i = from; i < rows.length && f < 0; i += 1) if (okPair(at(rows[i], p.a), at(rows[i], p.b)) && !isHead(at(rows[i], p.a), at(rows[i], p.b))) f = i;
    while (!named && f > from && rows[f - 1].r === rows[f].r - 1 && LAT.test(at(rows[f - 1], p.a)) && HAN.test(at(rows[f - 1], p.b)) && !isHead(at(rows[f - 1], p.a), at(rows[f - 1], p.b))) f -= 1;
    if (f < 0) f = rows.length;
    for (i = from; i < rows.length; i += 1) {
      r = rows[i]; a = at(r, p.a); b = at(r, p.b);
      if ((!a && !b) || isHead(a, b)) continue;
      n = nc >= 0 ? numOf(at(r, nc)) : '';
      if (a && b) {
        /* 첫 단어 줄 아래로는 영어 칸에 한글이 섞여도(«be used to + 동사원형») 단어로 침 · 뜻에 한글이 없는 줄은 칸 이름이 있는 표에서만 */
        if (i >= f && (HAN.test(b) ? LAT.test(a) || !HAN.test(a) : named && LAT.test(a))) add(S, r, n, a, b, '', drop);
        else if (i >= f && (LAT.test(a) || HAN.test(b))) dr.push({ set: S.t, row: r.r, why: HAN.test(b) ? 'w' : 'm', w: a, m: b });
      } else if (a) {
        if (LAT.test(a) && !HAN.test(a) && !SEC.test(a) && (i >= f || n)) dr.push({ set: S.t, row: r.r, why: 'm', w: a, m: '' });
      } else if (i >= f && HAN.test(b) && !isIn(H_M, head(b))) dr.push({ set: S.t, row: r.r, why: 'w', w: '', m: b });
    }
    if (S.it.length > st) for (i = 0; i < dr.length; i += 1) drop.push(dr[i]);
  }

  /* ---- 이름 · 나누기 ---- */
  function folderOf(fn) {
    var s = str(fn).split(/[\\\/]/).pop(), b;
    if (s.normalize) s = s.normalize('NFC');                         /* 맥에서 온 파일 이름은 한글이 풀려 있음 */
    s = s.replace(/\.(xlsx|xlsm|xls)$/i, '').trim();
    do {
      b = s;
      s = s.replace(/\s\(\d{1,2}\)$/, '').replace(/\s*-\s*단어세트$/, '').trim();
    } while (s !== b);
    return left(s, T_MAX).trim() || '엑셀';
  }
  /* 이름 + 꼬리를 60자 안으로(꼬리는 두고 이름 쪽을 줄임 · 화면의 sxTitleOf 와 같음) */
  function titleOf(base, tail) {
    if (clen(base) + clen(tail) > T_MAX) return { t: left(base, T_MAX - clen(tail)).replace(/\s+$/, '') + tail, cut: true };
    return { t: base + tail, cut: false };
  }
  function split(S, used, out) {
    var n = S.it.length, k = Math.ceil(n / LIM), i, a = 0, e, num = true, tail, t, d, ex, p = 0, v;
    for (i = 0; i < n && num; i += 1) {
      v = /^\d+$/.test(S.it[i].n) ? +S.it[i].n : -1;
      if (v < 0 || (i && v <= p)) num = false;
      p = v;
    }
    for (i = 0; i < k; i += 1) {
      e = a + Math.floor(n / k) + (i < n % k ? 1 : 0);
      tail = k === 1 ? '' : ' ' + (num ? S.it[a].n + '~' + S.it[e - 1].n : (a + 1) + '~' + e);
      t = titleOf(S.t, tail);
      for (d = 2; isIn(used, t.t); d += 1) t = titleOf(S.t, tail + ' (' + d + ')');
      used['#' + t.t] = 1;
      ex = S.ex.slice(a, e);
      out.push({
        title: t.t, base: S.t, part: k === 1 ? 0 : i + 1, of: k === 1 ? 0 : k, total: n, cut: t.cut,
        items: S.it.slice(a, e), ex: ex.some(function (x) { return !!x; }) ? ex : null
      });
      a = e;
    }
  }

  /* ---- 통합 문서 ---- */
  function join(dir, tg) {
    var a = (tg.charAt(0) === '/' ? tg.slice(1) : dir + tg).split('/'), o = [], i;
    for (i = 0; i < a.length; i += 1) { if (a[i] === '..') o.pop(); else if (a[i] && a[i] !== '.') o.push(a[i]); }
    return o.join('/');
  }
  /* 이어진 파일들 {id: {to 자리, ty 종류}} · 바깥 주소는 뺌 */
  function rels(s, dir) {
    var o = {}, a, i;
    if (!s) return o;
    a = all(xmlOr(s), 'Relationship');
    for (i = 0; i < a.length; i += 1) {
      if (/^external$/i.test(a[i].getAttribute('TargetMode') || '')) continue;
      o['#' + a[i].getAttribute('Id')] = { to: join(dir, str(a[i].getAttribute('Target'))), ty: str(a[i].getAttribute('Type')).split('/').pop() };
    }
    return o;
  }
  function relOf(R, ty) { var k; for (k in R) { if (R[k].ty === ty) return R[k].to; } return ''; }

  function book(b, fn) {
    var Z = { b: b, d: zipDir(b), left: MAX_OUT }, X = { ss: [], dt: {}, d1904: false }, main, dir, R, sh = [], sets = [], drop = [], cc = false;
    return part(Z, '_rels/.rels').then(function (s) {
      main = relOf(rels(s, ''), 'officeDocument') || 'xl/workbook.xml';
      if (!/\.xml$/i.test(main)) throw fail('type');                 /* .xlsb 는 XML 이 아님 */
      dir = main.replace(/[^\/]*$/, '');
      return part(Z, main);
    }).then(function (s) {
      var d, a, i, t;
      if (s === null) throw fail('type');
      d = xmlOr(s);
      if (d.documentElement.localName !== 'workbook') throw fail('type');   /* 워드 · 파워포인트 */
      t = all(d, 'workbookPr')[0];
      X.d1904 = !!t && /^(1|true)$/.test(t.getAttribute('date1904') || '');
      a = all(d, 'sheet');
      for (i = 0; i < a.length; i += 1) {
        t = a[i].getAttribute('state');
        if (t !== 'hidden' && t !== 'veryHidden') sh.push({ t: str(a[i].getAttribute('name')), id: relId(a[i]) });
      }
      return part(Z, dir + '_rels/' + main.slice(dir.length) + '.rels');
    }).then(function (s) {
      R = rels(s, dir);
      sh = sh.filter(function (x) { x.r = isIn(R, x.id) ? R['#' + x.id] : null; return x.r && x.r.ty === 'worksheet'; });
      return part(Z, relOf(R, 'styles') || dir + 'styles.xml');
    }).then(function (s) {
      if (s) X.dt = dateStyles(xml(s));
      return part(Z, relOf(R, 'sharedStrings') || dir + 'sharedStrings.xml');
    }).then(function (s) {
      if (!s) return null;
      return walk(s, 'sst', 'si', function () { X.ss = []; }, function (el) { X.ss.push(rich(el)); });
    }).then(function () {
      var i = 0;
      function next() {
        var one;
        if (i >= sh.length) return null;
        one = sh[i]; i += 1;
        return part(Z, one.r.to).then(function (s) {
          if (s === null) throw fail('bad');
          return sheetRows(s, X);
        }).then(function (rows) {
          var c = classcard(rows, drop), t;
          if (c) { cc = true; sets = sets.concat(c); }
          else if (rows.length) {
            /* 시트가 하나뿐이고 이름이 «Sheet1»이면 파일 이름을 세트 이름으로 */
            t = flat(esc(one.t)) || 'Sheet';
            if (sh.length === 1 && /^(sheet|시트)\s*\d*$/i.test(t)) t = folderOf(fn);
            sets.push(loose(rows, t, drop));
          }
          return rest().then(next);
        });
      }
      return next();
    }).then(function () {
      var used = {}, out = [], n = 0, i;
      for (i = 0; i < sets.length; i += 1) { n += sets[i].it.length; if (sets[i].it.length) split(sets[i], used, out); }
      if (!n) throw fail('empty');
      return { ok: true, name: fn, folder: folderOf(fn), from: cc ? 'cc' : 'tbl', sets: out, drop: drop, n: n };
    });
  }

  function bytesOf(blob) {
    if (typeof blob.arrayBuffer === 'function') return blob.arrayBuffer();
    return new Promise(function (ok, no) {
      var f = new w.FileReader();
      f.onload = function () { ok(f.result); };
      f.onerror = function () { no(fail('bad')); };
      f.readAsArrayBuffer(blob);
    });
  }
  function read(blob, fileName) {
    var fn = str(fileName == null && blob ? blob.name : fileName);
    return Promise.resolve().then(function () {
      if (!blob || typeof blob.size !== 'number') throw fail('type');
      if (blob.size > MAX_FILE) throw fail('big');
      return bytesOf(blob);
    }).then(function (buf) {
      var b = new Uint8Array(buf);
      if (b.length >= 8 && u32(b, 0) === 0xE011CFD0 && u32(b, 4) === 0xE11AB1A1) throw fail(ole(b));
      if (b.length < 4 || u32(b, 0) !== 0x04034b50) throw fail('type');
      return book(b, fn);
    }).then(null, function (e) {
      return { ok: false, name: fn, err: e && e.lx ? e.lx : 'bad' };
    });
  }

  /* 한 번에 보낼 묶음: 60세트 · 1,500문항 · 700KB(UTF-8) 가운데 먼저 닿는 데까지 · 한 세트가 혼자 넘으면 그 세트만 */
  function utf8(s) {
    var n = 0, i, c;
    for (i = 0; i < s.length; i += 1) {
      c = s.charCodeAt(i);
      if (c < 0x80) n += 1;
      else if (c < 0x800 || (c >= 0xD800 && c <= 0xDFFF)) n += 2;    /* 그림 글자 = 반쪽 둘 × 2 = 4 */
      else n += 3;
    }
    return n;
  }
  function batches(sets) {
    var out = [], cur = null, n = 0, by = 0, i, k, z;
    sets = Object.prototype.toString.call(sets) === '[object Array]' ? sets : [];
    for (i = 0; i < sets.length; i += 1) {
      k = sets[i] && sets[i].items ? sets[i].items.length : 0;
      z = utf8(JSON.stringify({ title: sets[i] && sets[i].title, kind: 'voc', items: sets[i] && sets[i].items, ex: sets[i] && sets[i].ex })) + 1;
      if (!cur || cur.length >= B_SETS || n + k > B_ITEMS || by + z > B_BYTES) { cur = []; out.push(cur); n = 0; by = 2; }
      cur.push(i); n += k; by += z;
    }
    return out;
  }

  w.LecXlsx = { read: read, batches: batches };
})(window);
