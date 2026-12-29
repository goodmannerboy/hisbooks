/* 히즈클래스 · 선생님 화면: 모의고사 듣기(올리기 · 결과) · 수업 자료(문서 · 사진 올리기) · 앱에 안 들어온 학생
   class-admin.html 이 자료를 처음 받은 뒤 불러옴(ES5) · 서버 함수가 없는 옛 서버면 아무것도 안 그림(지금 화면 그대로)
   LecLisT.create(o) = 이 화면의 도구 묶음 · o = 선생님 화면이 넘겨주는 것(S · D() · DA() · L · 글자 · 그리기) */
(function () {
  'use strict';
  var W = window, doc = document;
  if (W.LecLisT) return;

  /* PDF 읽는 부품 = 관리 앱과 같은 판 · 문서를 고른 때만 받음 · 지문(SRI)이 다르면 브라우저가 막음 */
  var PJ = 'https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/',
    PJ_SRI = {
      'pdf.min.js': 'sha512-q+4liFwdPC/bNdhUpZx6aXDx/h77yEQtn4I1slHydcbZK34nLaR3cAeYSJshoxIOq3mjEf7xJE8YWIUHMn+oCQ==',
      'pdf.worker.min.js': 'sha512-BbrZ76UNZq5BhH7LL7pn9A4TKQpQeNCHOo65/akfelcIBbcVvYWOFQKPXIrykE3qZxYjmDX573oa4Ywsc7rpTw=='
    },
    PJ_CM = 'https://cdn.jsdelivr.net/npm/pdfjs-dist@3.11.174/cmaps/',   /* 글꼴표가 따로 있는 옛 한글 PDF 용(글자 값만 · 코드 아님) */
    MB = 1048576, MAX_B = 50 * MB, MAX_P = 200, MAX_F = 10, NV_DAY = 3;

  var CSS = '#sd.lt-w{background:var(--side)}' +
    '@media (min-width:761px){#sd.lt-w{width:min(760px,calc(100% - 32px))}}' +
    '@media (max-width:760px){#sd.lt-w:not([hidden]){display:flex;flex-direction:column}#sd.lt-w>.db{flex:1 0 auto}#sd.lt-w>.dh,#sd.lt-w>.edfoot{flex:none}}' +
    '@media (max-width:760px){#sd.lt-w #lt-sum:not(:empty){flex:1 1 100%}}' +
    '.lt-nt{margin:8px 0 0!important;font-size:13px;line-height:20px;color:#8A4B08;overflow-wrap:anywhere}' +
    '.lt-tch{display:none}@media (pointer:coarse){.lt-tch{display:inline}.lt-mou{display:none}}' +
    '#sd.lt-w .dh{background:var(--bg)}' +
    '.lt-tabs{margin:0 0 14px}' +
    '.lt-g{margin:0 0 12px;border-radius:12px;background:var(--card);border:1px solid var(--line2)}' +
    '.lt-r{position:relative;padding:10px 14px}' +
    '.lt-r+.lt-r::before{content:"";position:absolute;left:14px;right:0;top:0;border-top:1px solid var(--line2)}' +
    '.lt-l{display:block;margin:0 0 6px;font-size:13px;line-height:18px;font-weight:600;color:var(--ink2)}' +
    '.lt-l .req{margin-left:6px;font-size:12px;font-weight:400;color:#7A5410}' +
    '.lt-v{min-width:0;font-size:14px;line-height:22px;color:var(--ink)}' +
    '.lt-v p{margin:0}' +
    '.lt-v .chips{margin:0}' +
    '.lt-r input[type=text]{width:100%;min-height:44px;font-size:16px}' +
    '.lt-r input[type=date]{width:auto;min-height:44px;font-size:16px}' +
    '.lt-d1{display:flex;align-items:center;gap:8px;flex-wrap:wrap}' +
    '.lt-an{font-size:15px;font-variant-numeric:tabular-nums;letter-spacing:.16em;word-spacing:.2em}' +
    '.lt-up{margin-left:6px;font-size:12px;opacity:.78}' +
    '.lt-drop{margin:0 0 14px;padding:20px 16px;border:1.5px dashed #C9BD98;border-radius:14px;background:rgba(255,255,255,.35);text-align:center}' +
    '.lt-drop.dg{border-color:#0C4631;background:#EDF3EF}' +
    '.lt-drop p{margin:0 0 12px;text-align:center}' +
    '.lt-drop p b{display:block;margin-bottom:4px;font-size:15px;line-height:22px;font-weight:600;color:var(--ink)}' +
    '.lt-r .pdc{margin-top:0}' +
    '.lt-kp{margin:0 0 12px;font-size:13px;line-height:20px;color:var(--ink2)}' +
    '.lt-ok{display:flex;align-items:flex-start;gap:12px;margin:0 0 16px;padding:14px;border-radius:12px;background:var(--card);border:1px solid var(--line2)}' +
    '.lt-ok svg{flex:none;width:24px;height:24px;color:var(--acc)}' +
    '.lt-ok b{display:block;font-size:16px;line-height:24px;font-weight:600}' +
    '.lt-ok p{margin:2px 0 0;font-size:14px;line-height:20px;color:var(--ink2)}' +
    '.lt-ns{margin:0 0 12px;padding:14px;border-radius:12px;background:var(--card);border:1px solid var(--line2)}' +
    '.lt-ns h3{margin:0 0 8px;font-size:14px;line-height:20px;font-weight:600;color:var(--ink)}' +
    '.lt-ns ul{margin:0;padding:0;list-style:none}' +
    '.lt-ns li{display:flex;align-items:baseline;gap:12px;padding:8px 0;font-size:15px;line-height:20px}' +
    '.lt-ns li+li{border-top:1px solid var(--line2)}' +
    '.lt-ns li b{font-weight:600}' +
    '.lt-ns li span{font-size:13px;color:var(--ink2)}' +
    '.lt-ns li .r{margin-left:auto;text-align:right}' +
    '.lt-ns p{margin:8px 0 10px;font-size:13px;line-height:20px;color:var(--ink2)}' +
    '.lt-n{font-weight:600;font-size:16px;font-variant-numeric:tabular-nums;white-space:nowrap}' +
    '.lt-h{margin-left:10px;font-size:13px;color:var(--ink2);white-space:nowrap}' +
    '.lt-h.am{color:#8A4B08;font-weight:600}' +
    '.lt-m{color:var(--ink2)}' +
    '.lt-pg{margin:0 0 12px;border-radius:8px;overflow:hidden;background:#FFFFFF;box-shadow:0 0 0 1px var(--line2)}' +
    '.lt-pg img{display:block;width:100%;height:auto}' +
    '.lt-nw{display:block;margin-top:2px;font-size:12px;line-height:16px;font-weight:400;color:#8A4B08}' +
    '.k2 .stbar .lt-nv+.stqw{margin-left:0}.k2 .stbar .lt-nv:disabled{cursor:default;color:var(--ink3)}' +
    '.lt-nb{display:flex;align-items:center;gap:8px 12px;flex-wrap:wrap;margin:12px 0;font-size:13px;line-height:20px;color:var(--ink2)}' +
    'button.stu{border:0;background:none;font-family:inherit;cursor:pointer}' +
    '@media (min-width:761px){' +
      '.lt-r{display:grid;grid-template-columns:104px minmax(0,1fr);align-items:center;column-gap:12px;min-height:44px;padding:6px 14px}' +
      '.lt-l{margin:0}' +
      '.lt-r input[type=text]{min-height:36px;height:36px;padding:0 12px;font-size:15px}' +
      '.lt-r input[type=date]{min-height:36px;height:36px;padding:0 10px;font-size:14px}' +
    '}';

  function mkErr(c) { var e = new Error(c); e.code = 'lt-' + c; e.lt = c; return e; }
  /* 기다림 끝: 인터넷이 매달리면 c 로 끊음 */
  function limit(p, ms, c) {
    return new Promise(function (ok, no) {
      var t = setTimeout(function () { no(mkErr(c)); }, ms);
      p.then(function (r) { clearTimeout(t); ok(r); }, function (e) { clearTimeout(t); no(e); });
    });
  }
  /* 반으로 잘린 그림 글자(이모지)는 뺌 = 서버가 안 받음 */
  function fixU(s) { return s.replace(/[\uD800-\uDBFF](?![\uDC00-\uDFFF])/g, '').replace(/(^|[^\uD800-\uDBFF])[\uDC00-\uDFFF]/g, '$1'); }
  function p2(n) { return (n < 10 ? '0' : '') + n; }
  /* 쪽 그림 이름 = 학생 화면과 같은 규칙(100쪽부터 세 자리) */
  function pgName(i, n) { i += 1; return 'p' + (n >= 100 ? (i < 10 ? '00' : i < 100 ? '0' : '') + i : p2(i)) + '.webp'; }

  /* ---- PDF 부품 ---- */
  var pjReq = null;
  function pjGet(n) {
    return W.fetch(PJ + n, { integrity: PJ_SRI[n], mode: 'cors', credentials: 'omit' }).then(function (r) {
      if (!r.ok) throw mkErr('lib');
      return r.blob();
    }).then(function (b) { return W.URL.createObjectURL(new W.Blob([b], { type: 'text/javascript' })); });
  }
  function pjLoad() {
    if (pjReq) return pjReq;
    pjReq = Promise.all([pjGet('pdf.min.js'), pjGet('pdf.worker.min.js')]).then(function (u) {
      return new Promise(function (ok, no) {
        var s = doc.createElement('script');
        s.src = u[0];
        s.onload = function () {
          var P = W.pdfjsLib;
          if (!P || !P.getDocument) { no(mkErr('lib')); return; }
          P.GlobalWorkerOptions.workerSrc = u[1];
          ok(P);
        };
        s.onerror = function () { no(mkErr('lib')); };
        doc.head.appendChild(s);
      });
    });
    pjReq.then(null, function () { pjReq = null; });
    return pjReq;
  }

  /* ---- 그림 ---- */
  function blobOf(cv, type, q) {
    return new Promise(function (ok, no) {
      cv.toBlob(function (b) { if (b) ok(b); else no(mkErr('img')); }, type, q);
    });
  }
  /* 쪽 그림: webp · 못 만드는 브라우저(사파리)면 jpeg(이름은 그대로 · 형식은 내용으로 읽힘) */
  function pageBlob(cv) {
    return blobOf(cv, 'image/webp', 0.82).then(function (b) { return b.type === 'image/webp' ? b : blobOf(cv, 'image/jpeg', 0.85); });
  }
  function fit(w, h) {   /* 세로 쪽 1600 · 가로 쪽 2200 · 아주 긴 쪽은 5000까지 */
    var s = (w > h ? 2200 : 1600) / w;
    return h * s > 5000 ? 5000 / h : s;
  }
  function abOf(f) {
    if (f.arrayBuffer) return f.arrayBuffer();
    return new Promise(function (ok, no) { var r = new W.FileReader(); r.onload = function () { ok(r.result); }; r.onerror = function () { no(mkErr('img')); }; r.readAsArrayBuffer(f); });
  }
  /* 인쇄용으로 그리면 다른 탭에 가 있어도 안 멈춤(화면용은 그리는 차례를 기다림) · «인쇄 안 함»이 붙은 필기가 있는 쪽은 그것이 빠지므로 화면용으로 */
  function quiet(pg) {
    return pg.getAnnotations().then(function (a) {
      return !a.some(function (x) { return x.subtype !== 'Link' && x.subtype !== 'Popup' && !((+x.annotationFlags || 0) & 4); });
    }).then(null, function () { return false; });
  }
  /* PDF 한 벌 → 쪽 그림(한 쪽씩 · 메모리 적게) · step(다 된 쪽, 모두) · stop() 이면 그만 */
  function readPdf(file, step, stop) {
    var pages = [], cv = doc.createElement('canvas'), g = cv.getContext('2d');
    return Promise.all([pjLoad(), abOf(file)]).then(function (a) {
      return a[0].getDocument({ data: new W.Uint8Array(a[1]), isEvalSupported: false, cMapUrl: PJ_CM, cMapPacked: true }).promise;
    }).then(function (pdf) {
      var n = pdf.numPages, i = 0;
      if (n > MAX_P) { pdf.destroy(); throw mkErr('many'); }
      step(0, n);
      function next() {
        if (stop()) { pdf.destroy(); throw mkErr('gone'); }
        if (i >= n) { pdf.destroy(); return pages; }
        i += 1;
        return pdf.getPage(i).then(function (pg) {
          var v = pg.getViewport({ scale: 1 }), vp = pg.getViewport({ scale: fit(v.width, v.height) });
          cv.width = Math.max(10, Math.round(vp.width)); cv.height = Math.max(10, Math.round(vp.height));
          g.fillStyle = '#FFFFFF'; g.fillRect(0, 0, cv.width, cv.height);
          return quiet(pg).then(function (q) { return pg.render({ canvasContext: g, viewport: vp, intent: q ? 'print' : 'display' }).promise; }).then(function () { return pageBlob(cv); }).then(function (b) {
            pages.push({ b: b, w: cv.width, h: cv.height });
            pg.cleanup();
            step(i, n);
          });
        }).then(next);
      }
      return next();
    }, function (e) {
      if (e && e.name === 'PasswordException') throw mkErr('pw');
      if (e && /^(InvalidPDF|MissingPDF|UnexpectedResponse|FormatError)/.test(String(e.name))) throw mkErr('pdf');
      throw e;
    });
  }
  /* 사진 한 장 → 쪽 그림 + 저장용 jpeg(다시 그려서 · 찍은 곳 같은 숨은 정보가 안 남음) */
  function readImg(file) {
    return new Promise(function (ok, no) {
      var u = W.URL.createObjectURL(file), im = new W.Image();
      im.onload = function () {
        var w = im.naturalWidth, h = im.naturalHeight, s, cv = doc.createElement('canvas'), g;
        if (!w || !h) { W.URL.revokeObjectURL(u); no(mkErr('img')); return; }
        s = Math.min(1, fit(w, h));
        cv.width = Math.max(10, Math.round(w * s)); cv.height = Math.max(10, Math.round(h * s));
        g = cv.getContext('2d'); g.fillStyle = '#FFFFFF'; g.fillRect(0, 0, cv.width, cv.height);
        g.drawImage(im, 0, 0, cv.width, cv.height);
        W.URL.revokeObjectURL(u);
        Promise.all([pageBlob(cv), blobOf(cv, 'image/jpeg', 0.9)]).then(function (a) { ok({ b: a[0], j: a[1], w: cv.width, h: cv.height }); }, no);
      };
      im.onerror = function () { W.URL.revokeObjectURL(u); no(mkErr(/hei[cf]/i.test(file.type + file.name) ? 'heic' : 'img')); };
      im.src = u;
    });
  }
  /* 사진 여러 장 → 저장용 PDF 하나(한 장 = 한 쪽 · 폭 595) */
  function jpgPdf(pages) {
    return Promise.all(pages.map(function (p) { return abOf(p.j); })).then(function (a) {
      var parts = [], off = [], len = 0, i, ob, h, t, kids = [];
      function s(x) { var u = new W.Uint8Array(x.length), k; for (k = 0; k < x.length; k += 1) u[k] = x.charCodeAt(k) & 255; parts.push(u); len += u.length; }
      function o(n, x) { off[n] = len; s(n + ' 0 obj\n' + x + '\nendobj\n'); }
      s('%PDF-1.4\n%\u00e2\u00e3\u00cf\u00d3\n');
      for (i = 0; i < a.length; i += 1) kids.push((3 + i * 3) + ' 0 R');
      o(1, '<</Type/Catalog/Pages 2 0 R>>');
      o(2, '<</Type/Pages/Kids[' + kids.join(' ') + ']/Count ' + a.length + '>>');
      for (i = 0; i < a.length; i += 1) {
        ob = 3 + i * 3; h = Math.round(595 * pages[i].h / pages[i].w * 100) / 100; t = 'q 595 0 0 ' + h + ' 0 0 cm /I Do Q';
        o(ob, '<</Type/Page/Parent 2 0 R/MediaBox[0 0 595 ' + h + ']/Resources<</XObject<</I ' + (ob + 2) + ' 0 R>>>>/Contents ' + (ob + 1) + ' 0 R>>');
        o(ob + 1, '<</Length ' + t.length + '>>\nstream\n' + t + '\nendstream');
        off[ob + 2] = len;
        s((ob + 2) + ' 0 obj\n<</Type/XObject/Subtype/Image/Width ' + pages[i].w + '/Height ' + pages[i].h + '/ColorSpace/DeviceRGB/BitsPerComponent 8/Filter/DCTDecode/Length ' + a[i].byteLength + '>>\nstream\n');
        parts.push(new W.Uint8Array(a[i])); len += a[i].byteLength;
        s('\nendstream\nendobj\n');
      }
      t = len;
      s('xref\n0 ' + off.length + '\n0000000000 65535 f \n');
      for (i = 1; i < off.length; i += 1) s(('0000000000' + off[i]).slice(-10) + ' 00000 n \n');
      s('trailer\n<</Size ' + off.length + '/Root 1 0 R>>\nstartxref\n' + t + '\n%%EOF');
      return new W.Blob(parts, { type: 'application/pdf' });
    });
  }
  /* 한꺼번에 n개까지 */
  function pool(q, n, fn) {
    return new Promise(function (ok, no) {
      var i = 0, run = 0, bad = null;
      function go() {
        if (bad) { if (!run) no(bad); return; }
        if (i >= q.length && !run) { ok(); return; }
        while (run < n && i < q.length) { run += 1; i += 1; fn(q[i - 1]).then(end, fail); }
      }
      function end() { run -= 1; go(); }
      function fail(e) { run -= 1; bad = bad || e || mkErr('up'); go(); }
      go();
    });
  }
  function kindOf(f) {
    var n = String(f.name || '').toLowerCase(), t = String(f.type || '').toLowerCase();
    if (/\.pdf$/.test(n) || t === 'application/pdf') return 'pdf';
    if (/\.(jpe?g|png|webp|gif|bmp|hei[cf])$/.test(n) || /^image\//.test(t)) return 'img';
    if (/\.(hwpx?|docx?|xlsx?|pptx?|cell|show)$/.test(n)) return 'office';
    if (/\.(mp3|m4a|wav|aac|mp4|mov|avi)$/.test(n) || /^(audio|video)\//.test(t)) return 'av';
    return '';
  }
  function fmtB(b) { return b >= MB / 10 ? (Math.round(b / MB * 10) / 10) + 'MB' : Math.max(1, Math.round(b / 1024)) + 'KB'; }
  function cut(s, n) { return s.length > n ? s.slice(0, n - 1) + '…' : s; }

  function create(o) {
    var S = o.S, L = o.L, esc = o.esc, str = o.str, trim = o.trim, isArr = o.isArr, isDay = o.isDay, today = o.today, st0 = doc.createElement('style'),
      T = { noDoc: false, noLis: false, shut: false, bad: false, see: '', doc: null, lis: null, aud: null, trash: [], st: null, stErr: '', ask: '', busy: {}, tidy: {}, gen: 0, sgen: 0, keep: null, from: '', err: 0, nv: null, kAt: 0, kDay: '', nvw: 0 };
    st0.textContent = CSS;
    doc.head.appendChild(st0);

    function $(id) { return doc.getElementById(id); }
    function D() { return o.D(); }
    function adm() { return !!(S.me && S.me.admin); }
    function hasDoc() { return isArr(T.doc); }
    function hasLis() { return isArr(T.lis); }
    /* LT1(12-28): 다른 선생님 = 자기 반에 올리고 자기 반 학생만 봄 · 고치기와 지우기는 자기가 올린 것만(서버도 같은 규칙) */
    function mine(ids) { ids = ids || []; return adm() ? ids : ids.filter(function (c) { return D().myIds.indexOf(c) >= 0; }); }
    function canLis(x) { return adm() || (!!x && !!x.by && x.by === S.me.name); }
    function byTx(x) { return x.by && x.by !== S.me.name ? ' · ' + (o.who ? o.who(x.by) : x.by + ' 선생님') + '이 올림' : ''; }   /* o.who 없음 = 올리기 전부터 열어 둔 화면 */
    function at(el, k) { return (el && el.getAttribute(k)) || ''; }
    function findId(a, id) { var i; for (i = 0; isArr(a) && i < a.length; i += 1) { if (a[i].id === id) return a[i]; } return null; }
    function docOf(id) { return findId(T.doc, str(id).replace(/^doc:/, '')); }
    function lisOf(id) { return findId(T.lis, str(id).replace(/^lis:/, '')); }
    function audOf(id) { return findId(T.aud, id); }
    function live(ids) { return (ids || []).filter(function (c) { return !!D().cname[c]; }); }   /* 지워진 반은 뺌(서버가 안 받음) */
    function stu(ids) { return o.sxStu(ids || []); }

    /* ---- 서버 ---- */
    function call(fn, a) {
      var p;
      try { p = o.DA().rpc(fn, a || {}); } catch (e0) { p = Promise.reject(e0); }
      return limit(Promise.resolve(p), 30000, 'network').then(function (r) {
        if (!r || typeof r !== 'object') return { ok: false, err: 'error' };
        if (r.err === 'forbidden' && /^lec_doc/.test(fn)) r.err = 'staff';   /* 문서 = 선생님이면 누구나 */
        return r;
      }, function (e) {
        if (L.rngGoneErr ? L.rngGoneErr(e) : !!e && (e.status === 404 || e.code === 'PGRST202')) return { ok: false, err: 'old' };
        return { ok: false, err: /fetch|network|load failed|timed? ?out/i.test(str(e && (e.message || e.code))) || W.navigator.onLine === false ? 'network' : 'error' };
      });
    }
    function errTx(r) {
      var e = r && (r.err || r.lt);
      if (e === 'network') return '인터넷 연결을 확인해 주세요';
      if (e === 'forbidden') return '원장님 계정만 할 수 있어요';
      if (e === 'staff') return '선생님 계정으로 로그인한 뒤 할 수 있어요';
      if (e === 'owner') return '올린 선생님과 원장님만 할 수 있어요';
      if (e === 'cls') return '맡은 반에만 올릴 수 있어요. 창을 닫고 «다시 불러오기»를 눌러 주세요';
      if (e === 'old') return '서버 준비(SQL)를 먼저 넣어 주세요';
      if (e === 'none') return '지워졌거나 바뀌었어요. «다시 불러오기»를 눌러 주세요';
      if (e === 'input') return '입력을 확인해 주세요';
      if (e === 'files') return '덜 올라간 파일이 있어요. 한 번 더 눌러 주세요';
      if (e === 'big') return '파일이 50MB를 넘어요. 나눠서 올려 주세요';
      if (e === 'up') return '파일을 다 올리지 못했어요. 인터넷을 확인하고 한 번 더 눌러 주세요';
      return '하지 못했어요. 잠시 뒤 다시 해 주세요';
    }
    /* 자료 목록 · 듣기 목록 · 듣기 보관함 → 바뀌었으면 true(다른 선생님은 화면이 이 목록뿐이라 못 받은 것 T.err 도 셈) */
    function load() {
      var my = T.gen = T.gen + 1, b0 = JSON.stringify([T.doc, T.lis, T.aud, T.err, T.noLis, T.shut]);
      if (!S.me || !D()) return Promise.resolve(false);
      T.kDay = today();   /* 기기 목록도 방금 함께 받음 */
      return Promise.all([T.noDoc ? null : call('lec_doc_list'), T.noLis ? null : call('lec_lis_list'), T.noLis ? null : call('lec_aud_list')]).then(function (a) {
        if (my !== T.gen) return false;
        if (a[0]) { if (a[0].ok && isArr(a[0].doc)) { T.doc = a[0].doc; T.trash = isArr(a[0].trash) ? a[0].trash : []; tidy(); } else if (a[0].err === 'old') { T.noDoc = true; T.doc = null; } }
        /* 다른 선생님께 forbidden = 듣기를 아직 원장님께만 여는 옛 서버 → 듣기 자리를 안 그림 */
        if (a[1]) { if (a[1].ok && isArr(a[1].lis)) { T.lis = a[1].lis; T.shut = false; } else if (a[1].err === 'old') { T.noLis = true; T.lis = null; } else if (a[1].err === 'forbidden' && !adm()) { T.shut = true; T.lis = null; } }
        if (a[2] && a[2].ok && isArr(a[2].aud)) T.aud = a[2].aud;
        T.aBad = !!a[2] && !isArr(T.aud);
        if (cur('lis', '') && S.sd.wait) { if (isArr(T.aud)) { S.sd.wait = false; if (T.aud.length) S.sd.gr = adm() ? T.aud[0].grade : grMy(); } o.paintSd(); }   /* UP1 목록이 오기 전에 연 창 */
        T.err = !adm() && !T.noLis && !T.shut && !hasLis() ? 1 : 0;
        T.bad = !!a[1] && !a[1].ok && !T.noLis && !T.shut;
        if (adm()) { if (hasLis() && !S.setSel && T.lis.length) S.setSel = 'lis:' + T.lis[0].id; } else pick();   /* 원장님 = 세트가 하나도 없는 때 */
        return JSON.stringify([T.doc, T.lis, T.aud, T.err, T.noLis, T.shut]) !== b0;
      });
    }
    /* 다른 선생님 = 세트 줄이 없으니 고른 듣기가 없으면 맨 위 듣기 */
    function pick() { if (!adm() && !lisOf(selId())) { S.setSel = hasLis() && T.lis.length ? 'lis:' + T.lis[0].id : ''; T.ask = ''; } }
    function reload() { return load().then(function () { o.render(); if (S.tab === 'set' && selId()) staff(true); }); }

    /* ---- 앱에 안 들어온 학생 = 들어온 기기가 없음 · 마지막으로 들어온 지 3일 넘음 ----
       기기 줄과 영상을 본 기록 가운데 가장 늦은 때(로그아웃하면 기기 줄은 지워짐) · 이름을 고친 학생은 번호가 같은 줄로(그 번호가 명단에 한 명뿐일 때만 = 서버와 같은 규칙) */
    function ridOf(k) { return str(k).split('|')[0]; }
    function nvIdx() {
      var d = D(), x = T.nv, i, k, v;
      function put(sid, t) {
        [str(sid), '#' + ridOf(sid)].forEach(function (q) { x.m[q] = Math.max(x.m[q] || 0, isFinite(t) ? t : 0); });
      }
      if (x && x.d === d && x.ks === d.keys) return x;
      x = T.nv = { d: d, ks: d.keys, m: {}, one: {} };
      for (i = 0; i < d.rosterAll.length; i += 1) { k = ridOf(d.rosterAll[i].skey); x.one[k] = (x.one[k] || 0) + 1; }
      for (i = 0; i < d.keys.length; i += 1) {
        k = d.keys[i]; v = L.ts(k.last_at);
        if (k.made_by && Math.abs(v - L.ts(k.created_at)) < 60000) continue;   /* 선생님이 만들어 두고 아직 안 연 개인 링크 = 들어온 것이 아님 */
        put(k.sid, v);
      }
      for (i = 0; i < d.progress.length; i += 1) { if (d.progress[i].last_at) put(d.progress[i].sid, L.ts(d.progress[i].last_at)); }
      return x;
    }
    function nvOf(k) {
      var x, q, n;
      if (!isArr(D().keys) || !D().keys.length) return '';
      x = nvIdx(); q = x.one[ridOf(k)] === 1 ? '#' + ridOf(k) : k;
      if (!Object.prototype.hasOwnProperty.call(x.m, q)) return '들어온 기기 없음';
      if (!x.m[q]) return '';
      n = Math.round((Date.parse(today() + 'T00:00:00Z') - Date.parse(L.isoDay(x.m[q]) + 'T00:00:00Z')) / 86400000);
      return n >= NV_DAY ? n + '일째 안 들어옴' : '';
    }
    /* 창을 오래 켜 두면 기기 목록이 낡음 → 이름을 보여 줄 때 새로 받음(2분 안에 받은 것이면 그대로) · 못 받으면 false */
    function nvOk(ms) { return T.kDay === today() && Math.abs(new Date().getTime() - Math.max(+S.loadedAt || 0, T.kAt)) < ms; }
    function nvFresh() {
      var d = D();
      if (nvOk(120000)) return Promise.resolve(true);
      return limit(Promise.resolve().then(function () { return o.DA().keys(); }), 15000, 'network').then(function (ks) {
        if (!isArr(ks)) return false;
        if (D() === d) { d.keys = ks; T.kAt = new Date().getTime(); T.kDay = today(); }
        return true;
      }).then(null, function () { return false; });
    }
    function nvGo(el) {
      function foc() { var e = doc.querySelector('#main .lt-nv'); if (e && !e.disabled) e.focus(); }
      if (S.stNv) { S.stNv = false; o.render(); foc(); return; }
      if (T.nvw) return;
      T.nvw = 1; el.disabled = true;
      nvFresh().then(function (ok) {
        T.nvw = 0; S.stNv = ok && S.tab === 'stat';
        if (S.tab === 'stat') { o.render(); foc(); }
        if (!ok) o.toast('기기 목록을 새로 받지 못했어요. 인터넷을 확인하고 한 번 더 눌러 주세요', true);
        else if (S.tab === 'stat' && !S.stNv) o.toast('이 반 학생은 모두 앱에 들어와 있어요');
      });
    }
    /* 이름을 띄워 둔 채 오래 지난 창(다른 모니터) = 다시 그릴 때 뒤에서 새로 받음 · 못 받으면 이름을 접음 */
    function nvAuto() {
      if (T.nvw || nvOk(600000)) return;
      T.nvw = 1;
      nvFresh().then(function (ok) {
        T.nvw = 0;
        if (!ok && !S.stNv) return;
        if (!ok) S.stNv = false;
        if (S.tab === 'stat') o.render();
      });
    }
    function nvList(rows) { return rows.map(function (r) { return { r: r, t: nvOf(r.skey) }; }).filter(function (x) { return !!x.t; }); }
    function nvChip(rows) {
      var n = nvList(rows).length;
      if (!n) S.stNv = false;
      return '<button type="button" class="chip lt-nv' + (S.stNv ? ' on' : '') + '" aria-pressed="' + (S.stNv ? 'true' : 'false') + '" data-act="ltNv"' + (n ? '' : ' disabled') + '>아직 안 들어온 학생 <span class="cnt">' + n + '</span></button>';
    }
    function nvBar() { if (S.stNv) nvAuto(); return S.stNv ? '<div class="lt-nb"><span>카톡을 따로 보내야 할 학생만 이름으로 보여요</span><button type="button" class="btn sm" data-act="insImg">설치 안내 그림 복사</button></div>' : ''; }
    function nvTag(k) { var t = S.stNv ? nvOf(k) : ''; return t ? '<span class="lt-nw">' + esc(t) + '</span>' : ''; }
    function nvBlock(rows, main) {
      var a = nvList(rows);
      if (main) nvAuto();
      if (!a.length) return '';
      return '<section class="lt-ns"><h3>아직 앱에 안 들어온 학생 ' + a.length + '명</h3><ul>' + a.map(function (x) { return '<li><b>' + esc(x.r.sname) + '</b><span class="r">' + esc(x.t) + '</span></li>'; }).join('') +
        '</ul><p>이 학생에게만 카톡으로 알려 주시면 돼요.</p><button type="button" class="btn sm" data-act="insImg">설치 안내 그림 복사</button></section>';
    }

    /* ---- 강의 표 안의 문서 줄 ---- */
    function canDoc(d) { return adm() || d.by === S.me.name; }
    function docs() {
      if (!hasDoc()) return [];
      return T.doc.filter(function (d) { return canDoc(d) || (d.class_ids || []).some(function (c) { return D().myIds.indexOf(c) >= 0; }); });
    }
    function mix(list) {
      var a = docs().map(function (d) { return { id: 'doc:' + d.id, __doc: d, title: d.title, class_ids: d.class_ids, lesson_on: d.posted_on, posted_on: d.posted_on, hidden: d.hidden }; });
      return a.length ? list.concat(a).sort(o.lecSort) : list;
    }
    function row(l) {
      var d = l.__doc, id = esc(l.id), on = S.menu === l.id, k = d.k === 'img' ? '사진' : '문서', N = stu(d.class_ids).length, n = Math.min(+d.s || 0, N),
        cn = esc(o.clsNames(d.class_ids) || '–'), dy = esc(L.fmtDay(d.posted_on) || '–'), t = esc(d.title), ln = (+d.n || 0) + (d.k === 'img' ? '장' : '쪽');
      return '<tr class="lr" data-row="' + id + '"><td class="thc"><span class="thm" aria-hidden="true"><span class="thm-n">' + k + '</span><span class="thm-p"></span></span></td>' +
        '<td data-l="제목" class="ttl"><button type="button" class="lnk ttl-a" data-act="ltDoc" data-l="' + id + '" title="' + t + '"><span class="ttl-t">' + t + '</span></button>' +
          '<span class="sub">' + k + ' · ' + cn + '</span><span class="subc" aria-hidden="true">' + dy + ' · ' + cn + ' · ' + o.pubHtml(l, true) + '</span></td>' +
        '<td data-l="교재" class="bk">–</td><td data-l="반" class="cl">' + cn + '</td><td data-l="수업일" class="dt">' + dy + '</td>' +
        '<td data-l="길이" class="num len">' + ln + '</td><td data-l="공개 상태" class="pub">' + o.pubHtml(l) + '</td>' +
        '<td data-l="완료" class="cqc"><button type="button" class="rb" data-act="ltDsee" data-l="' + id + '">' + (N && n >= N ? o.ring(1, 'done') : o.ring(N ? n / N : 0, 'gray')) + '<span class="cq">본 학생 ' + n + '/' + N + '</span></button></td>' +
        '<td data-l="질문" class="qcc"><span class="sr">질문 없음</span></td>' +
        '<td class="vb"><button type="button" class="stu" data-act="ltDvw" data-l="' + id + '" aria-label="' + t + ' 미리 보기">미리 보기' + o.nIcon('arrow') + '</button></td>' +
        '<td class="mo"><button type="button" class="ibtn more" data-act="rowMenu" data-l="' + id + '" aria-haspopup="menu" aria-expanded="' + (on ? 'true' : 'false') + '" aria-label="' + t + ' 더 보기">' + o.nIcon('more') + '</button>' + (on ? menu(d, id) : '') + '</td></tr>';
    }
    function menu(d, id) {
      var can = canDoc(d);
      function it(act, ic, lb, c, v) {
        return '<button type="button" role="menuitem" tabindex="-1" class="' + (c || '') + '" data-act="' + act + '" data-l="' + id + '"' + (v == null ? '' : ' data-v="' + v + '"') + '>' + o.nIcon(ic) + '<span>' + lb + '</span></button>';
      }
      return '<div class="menu" role="menu" aria-label="' + esc(d.title) + ' 더 보기">' + (can ? it('ltDoc', 'pencil', '고치기') : '') + it('ltDsee', 'watch', '본 학생') +
        (can ? it('ltDhide', 'eyeoff', d.hidden ? '학생에게 다시 보이기' : '학생에게 숨기기', '', d.hidden ? '0' : '1') + '<hr>' + it('ltDdel', 'trash', '수업 자료 지우기', 'red-t') : '') + '</div>';
    }

    /* ---- 세트 화면의 듣기 줄 · 결과 ---- */
    function selId() { return /^lis:/.test(str(S.setSel)) ? str(S.setSel).slice(4) : ''; }
    function setMix(list) {
      var a, out = [], i = 0;
      if (!hasLis() || !T.lis.length) return list;
      a = T.lis.slice();
      list.forEach(function (x) {
        while (i < a.length && str(a[i].posted_on) >= str(x && x.posted_on)) { out.push({ __lis: a[i] }); i += 1; }
        out.push(x);
      });
      while (i < a.length) { out.push({ __lis: a[i] }); i += 1; }
      return out;
    }
    function lisMeta(x, full) {
      var a = audOf(x.aud), c = mine(x.class_ids), t = (o.clsNames(c.length ? c : x.class_ids) || '반 없음') + ' · ' + (+x.n || 17) + '문항';   /* 아래 학생 수와 같은 반 */
      if (full && a && a.dur) t += ' · ' + Math.round(a.dur / 60) + '분';
      return t + ' · ' + L.fmtDay(x.posted_on) + (str(x.posted_on) > today() ? ' 공개' : '') + byTx(x);
    }
    function setRow(m) {
      var x = m.__lis, on = S.setSel === 'lis:' + x.id, N = stu(mine(x.class_ids)).length, d = Math.min(+x.d || 0, N);
      return '<button type="button" class="sx-it' + (on ? ' on' : '') + '" data-act="ltSel" data-s="lis:' + esc(x.id) + '" aria-pressed="' + (on ? 'true' : 'false') + '">' +
        '<span class="t">' + kd() + esc(x.title) + (x.hidden ? ' <span class="tag t-neutral">숨김</span>' : '') + '</span>' +
        '<span class="m">' + esc(lisMeta(x, true)) + '</span><span class="s' + (d ? ' g' : '') + '">' + esc(adm() || mine(x.class_ids).length ? '채점 ' + d + ' / ' + N + ' · 안 함 ' + Math.max(0, N - (+x.t || 0)) : '지금 맡은 반이 아니에요') + '</span></button>';
    }
    function staff(force) {
      var id = selId(), my;
      if (!id || !hasLis()) return;
      if (!force && T.st && T.st.id === id) return;
      my = T.sgen = T.sgen + 1; T.stErr = '';
      call('lec_lis_staff', { p_id: id }).then(function (r) {
        if (my !== T.sgen) return;
        if (r.ok && isArr(r.rows)) T.st = { id: id, r: r }; else T.stErr = id;
        o.render();
        if (T.see === id && o.see) o.see();   /* 폰: 표가 온 뒤에야 끝까지 내려갈 수 있음 */
        T.see = '';
      });
    }
    var HR = 0.8;   /* 문항 사이 조용한 시간(한 회의 한두 할)은 «다음 문제 듣기»로 건너뛸 수 있음 */
    function heard(m, need) {
      if (m.hs >= need * HR) return '<span class="lt-h">끝까지 들음</span>';
      return '<span class="lt-h am">' + (m.hs < 60 ? '1분도 안 들음' : Math.round(m.hs / 60) + '분만 들음') + '</span>';
    }
    function resHtml() {
      var x = lisOf(selId()), id, h, st, rows, by = {}, need, N, g = 0, w = 0, cnt = [], top, i, on, al;
      if (!x) return '<p class="empty">' + (adm() ? '왼쪽에서 세트를 고르면 결과 표가 나와요.' : '왼쪽에서 듣기를 고르면 결과 표가 나와요.') + '</p>';
      id = esc(x.id); st = T.st && T.st.id === x.id ? T.st.r : null;
      h = '<div class="sx-hd"><div class="sx-tt">' + kd() + '<h2>' + esc(x.title) + '</h2>' + (x.hidden ? '<span class="tag t-neutral">숨김 · 학생에게 안 보여요</span>' : '') +
        '<span class="mut">' + esc(lisMeta(x)) + '</span></div>' + (!canLis(x) ? '' : '<div class="sx-ac"><button type="button" class="btn sm txt" data-act="ltEdit" data-s="' + id + '">고치기</button>' +
        '<button type="button" class="btn sm txt" data-act="ltHide" data-s="' + id + '" data-v="' + (x.hidden ? '0' : '1') + '">' + (x.hidden ? '다시 보이기' : '숨기기') + '</button>' +
        '<button type="button" class="btn sm txt" data-act="ltDelAsk" data-s="' + id + '">지우기</button></div>') + '</div>';
      if (T.ask === x.id && canLis(x)) {
        h += '<div class="box coral sx-ask" role="alert"><p>' + esc('«' + x.title + '» 듣기를 지울까요? 학생이 고른 답과 채점 결과도 함께 지워지고 되돌릴 수 없어요.') + '</p><div class="sx-row">' +
          '<button type="button" class="btn sm warn" data-act="ltDelYes" data-s="' + id + '">지우기</button><button type="button" class="btn sm" data-act="ltDelNo">그만두기</button></div></div>';
      }
      if (!st) return h + '<p class="empty">' + (T.stErr === x.id ? '결과를 불러오지 못했어요. «다시 불러오기»를 눌러 주세요.' : '결과를 불러오는 중이에요') + '</p>';
      need = +(st.lis && st.lis.need) || 1;
      rows = stu(mine(x.class_ids)).map(function (r) { return by[r.skey] = { r: r, name: r.sname, m: null }; });
      N = rows.length;
      /* 다른 선생님: 내 학생이 남의 반에서 푼 것은 그 반 선생님 표에 나옴(내 반 수와 섞지 않음) */
      al = {}; if (!adm()) stu(x.class_ids).forEach(function (r) { al[r.skey] = 1; });
      st.rows.forEach(function (m) { if (by[m.sid]) by[m.sid].m = m; else if (!al[m.sid]) rows.push({ out: true, name: m.sname, m: m }); });
      rows.forEach(function (y) {
        var m = y.m;
        y.o = !m ? 3 : (m.g ? (m.hs >= need * HR ? 0 : 1) : 2);
        if (y.out) return;
        if (m && m.g) (m.bad || []).forEach(function (q) { cnt[q] = (cnt[q] || 0) + 1; });
        if (m && m.g) g += 1; else if (m) w += 1;
      });
      if (!rows.length) return h + '<p class="empty">' + (adm() || mine(x.class_ids).length ? '이 반에 학생이 없어요.' : '지금 맡은 반이 아니라서 결과가 보이지 않아요.') + '</p>';
      rows.sort(function (a, b) { return a.o - b.o || o.cmpKo(a.name, b.name); });
      h += '<div class="sx-sum"><span class="s3w" aria-hidden="true"><span class="s3">' + o.ring(N ? g / N : 0, N && g >= N ? 'done' : '') + '<span class="s3t"><b>' + g + '/' + N + '</b><span class="s3l">채점</span></span></span>' +
        n3(w, '듣는 중') + n3(Math.max(0, N - g - w), '안 함') + '</span><span class="sr">' + esc(N + '명 중 ' + g + '명 채점 · ' + w + '명 듣는 중 · ' + Math.max(0, N - g - w) + '명 안 함') + '</span></div>';
      top = [];
      for (i = 1; i < cnt.length; i += 1) { if (cnt[i] > 1) top.push([i, cnt[i]]); }
      top.sort(function (a, b) { return b[1] - a[1] || a[0] - b[0]; });
      if (top.length) {
        h += '<div class="sx-ft sx-of sx-o1"><h3 class="sx-oh">많이 틀린 문항</h3><ul class="sx-ol">' + top.slice(0, 5).map(function (y) {
          var ty = str((st.lis.ty || [])[y[0] - 1]);
          return '<li class="sx-p no"><span class="sx-ow"><b>' + y[0] + '번</b>' + (ty ? ' · ' + esc(ty) : '') + '</span><span class="sx-on">' + y[1] + '명</span></li>';
        }).join('') + '</ul></div>';
      }
      h += '<table class="sxt"><colgroup><col style="width:22%"><col style="width:34%"><col style="width:28%"><col style="width:16%"></colgroup><thead><tr><th scope="col">학생</th><th scope="col">맞은 문항</th><th scope="col">틀린 문항</th><th scope="col">마지막</th></tr></thead><tbody>';
      rows.forEach(function (y) {
        var m = y.m, bad = m && m.g && isArr(m.bad) ? m.bad : [];
        on = !m ? '<span class="lt-m">안 함</span>' : (m.g ? '<b class="lt-n">' + (+m.ok || 0) + ' / ' + (+x.n || 17) + '</b>' + heard(m, need) : '<span class="lt-m">' + (m.p ? m.p + '번까지 고름' : '듣기만 함') + '</span>');
        h += '<tr><td data-l="학생" class="nm"><span class="nmw"><span class="av" data-i="' + esc(str(y.name || '학생').charAt(0)) + '" aria-hidden="true"></span><span class="nmt"><b>' + esc(y.name) + '</b>' + (y.out ? '<span class="tag t-line">지금 반 밖</span>' : '') + '</span></span></td>' +
          '<td data-l="맞은 문항">' + on + '</td><td data-l="틀린 문항" class="num">' + (bad.length ? esc(bad.join(' · ')) : '–') + '</td><td data-l="마지막" class="dt">' + esc(m ? o.sxLast(m.last) : '–') + '</td></tr>';
      });
      return h + '</tbody></table>';
    }
    function n3(v, lb) { return '<span class="s3"><b' + (v ? ' class="o"' : '') + '>' + v + '</b><span class="s3l">' + lb + '</span></span>'; }

    function kd() { return adm() ? '<span class="sx-k">듣기</span>' : ''; }   /* 다른 선생님 화면은 듣기뿐이라 갈래 이름을 안 붙임 */
    /* LT1: 다른 선생님의 «듣기» 쪽 = 올리기 단추 · 올린 듣기 줄 · 고른 듣기의 결과 */
    function page() {
      var a = T.lis, my = D().my.length, no = '맡은 반이 없어요. 히즈북스에서 반의 담당 선생님 이름을 확인해 주세요.';
      if (!isArr(a)) return '<section class="card"><p class="empty">' + (T.err ? '듣기를 불러오지 못했어요. «다시 불러오기»를 눌러 주세요.' : '듣기를 불러오는 중이에요') + '</p></section>';
      if (!my && !a.length) return '<section class="card"><p class="empty">' + no + '</p></section>';
      return '<div class="sx"><section class="sx-l" aria-label="올린 듣기">' + (my ? '<button type="button" class="btn fill wide" data-act="ltNew">＋ 듣기 올리기</button>' : '<p class="empty">' + no + '</p>') +
        (a.length ? a.map(function (x) { return setRow({ __lis: x }); }).join('') : '<p class="empty" style="text-align:left">아직 올린 듣기가 없어요.<br>시험과 볼 반만 고르면 돼요. 소리와 문제, 정답은 들어 있어요.</p>') +
        '</section>' + (a.length ? '<section class="card sx-r" aria-label="결과 표">' + resHtml() + '</section>' : '') + '</div>';
    }

    /* ---- 서랍 ---- */
    function is(t) { return /^(lis|doc|lup|dsee|dvw)$/.test(str(t)); }
    function cur(t, id) { return !!S.sd && S.sd.t === t && (id === undefined || S.sd.id === id); }
    function seg(a, v) {
      return '<div class="vseg lt-tabs" role="group" aria-label="올릴 것 고르기">' + a.map(function (x) {
        return '<button type="button" class="vsg' + (x[0] === v ? ' on' : '') + '" aria-pressed="' + (x[0] === v ? 'true' : 'false') + '" data-act="ltTab" data-v="' + x[0] + '">' + x[1] + '</button>';
      }).join('') + '</div>';
    }
    function tabs(v) {
      if (v === 'vid' || v === 'doc') return hasDoc() ? seg([['vid', '수업 영상'], ['doc', '수업 자료']], v) : '';
      return adm() && hasLis() ? seg([['set', '어휘 · 구문 · 문법'], ['lis', '듣기']], v) : '';   /* 세트는 원장님만 → 다른 선생님은 듣기 하나뿐 */
    }
    function head(t, sub) {
      return '<div class="dh"><div class="dt"><h2 id="sd-t">' + esc(t) + '</h2>' + (sub ? '<p class="mut">' + esc(sub) + '</p>' : '') + '</div><button type="button" class="x" data-act="sdClose" aria-label="닫기">×</button></div><div class="db">';
    }
    function fr(lb, body, req) { return '<div class="lt-r"><span class="lt-l">' + lb + (req ? '<span class="req">꼭</span>' : '') + '</span><div class="lt-v">' + body + '</div></div>'; }
    function chip(act, k, v, lb, on, more) {
      return '<button type="button" class="chip' + (on ? ' on' : '') + '" aria-pressed="' + (on ? 'true' : 'false') + '" data-act="' + act + '" data-' + k + '="' + esc(v) + '"' + (S.sd.busy ? ' disabled' : '') + '>' + esc(lb) + (more || '') + '</button>';
    }
    function chips(lb, a) { return '<div class="chips" role="group" aria-label="' + lb + '">' + a.join('') + '</div>'; }
    function clsRow() {
      var ids = o.sxClsAll();
      return fr('볼 반', ids.length ? chips('볼 반', ids.map(function (c) { return chip('ltCls', 'c', c, D().cname[c] || '지워진 반', !!S.sd.cls[c]); })) : '<span class="lt-m">' + (adm() ? '반이 없어요. 히즈북스에서 반을 먼저 만들어 주세요.' : '맡은 반이 없어요. 히즈북스에서 반의 담당 선생님 이름을 확인해 주세요.') + '</span>', true);
    }
    function clsIds() { return live(o.sxClsAll().filter(function (c) { return !!S.sd.cls[c]; })); }
    function foot(sum, btn, act) {
      var b = S.sd.busy;
      return '</div><div class="edfoot"><p class="msg bad" id="lt-msg" role="alert">' + esc(S.sd.msg || '') + '</p><div class="sx-row"><span class="mut sm" id="lt-sum">' + esc(sum) + '</span><span class="sp"></span>' +
        '<button type="button" class="btn txt" data-act="ltStop"' + (b ? ' disabled' : '') + '>그만두기</button><button type="button" class="btn fill" id="lt-go" data-act="' + act + '"' + (b ? ' disabled' : '') + '>' + esc(btn) + '</button></div></div>';
    }
    function say(m) { var e = $('lt-msg'); S.sd.msg = m; if (e) e.textContent = m; }
    function sdHtml() {
      var t = S.sd.t;
      return t === 'lis' ? lisForm() : t === 'doc' ? docForm() : t === 'lup' ? upCard() : t === 'dsee' ? seeHtml() : viewHtml();
    }

    /* 듣기 올리기: 학년 → 시험 → 반 · 듣기 · 문항 · 정답해설지는 이미 들어 있음(답을 새로 적는 단계 없음) */
    function audLab(a, y) { var t = trim(str(a.title).replace(a.grade, '').replace('듣기평가', '').replace(/\s+/g, ' ')); return (y && trim(t.replace(a.yy + '년', ''))) || t || str(a.title); }   /* y = 연도를 위 줄에서 골랐으니 «3월»만 */
    function audN(a) { return (a && a.ans || []).length || 17; }   /* 고등 모의고사 17문항 · 중학 듣기평가 20문항 */
    function grN(g) { return (str(g).charAt(0) === '중' ? 0 : 10) + (+str(g).charAt(1) || 0); }
    function audTx(a) { return '듣기 ' + L.fmtDur(a.dur) + ' · ' + (a.q ? '문제 ' : '문항 번호 ') + audN(a) + '개' + (!a.x ? '' : str(a.grade).charAt(0) === '중' ? ' · 정답 · 영어 대본' : ' · 정답해설지'); }
    function ansTx(a) { return (a.ans || []).join('').replace(/(\d{5})(?=\d)/g, '$1 '); }   /* 다섯 개씩 끊어 읽음 */
    function ansRow(a) {
      if (!S.sd.ansE) return fr('정답', '<div class="lt-d1"><span class="lt-an">' + ansTx(a) + '</span>' + (adm() ? '<button type="button" class="btn sm txt" data-act="ltAnsE">고치기</button>' : '') + '</div>');   /* 정답은 모든 반이 함께 쓰는 것이라 원장님만 고침 */
      return fr('정답', '<div class="lt-ai"><input type="text" id="lt-ans" inputmode="numeric" autocomplete="off" maxlength="' + (audN(a) + 9) + '" aria-label="1번부터 ' + audN(a) + '번까지 정답 숫자" value="' + esc(S.sd.ansV) + '"><div class="sx-row" style="margin-top:8px">' +
        '<button type="button" class="btn sm strong" data-act="ltAnsOk">정답 저장</button><button type="button" class="btn sm txt" data-act="ltAnsNo">그만두기</button><span class="mut sm">이미 채점한 결과도 함께 바뀌어요</span></div></div>');
    }
    function lisForm() {
      var sd = S.sd, ed = !!sd.id, a = audOf(sd.aud), h, gs = [], ys = [], list, up;
      h = head(ed ? '듣기 고치기' : '듣기 올리기', ed ? '' : '시험과 볼 반만 고르면 돼요') + (ed ? '' : tabs('lis'));
      if (!isArr(T.aud) || !T.aud.length) return h + '<p class="empty">' + (isArr(T.aud) ? '보관함에 듣기가 아직 없어요.' : T.aBad ? '시험 목록을 불러오지 못했어요. 이 창을 닫고 «다시 불러오기»를 눌러 주세요.' : '듣기 목록을 불러오는 중이에요') + '</p></div>';
      h += '<div class="lt-g">';
      if (ed) h += fr('시험', esc(sd.title));
      else {
        T.aud.forEach(function (x) { if (gs.indexOf(x.grade) < 0) gs.push(x.grade); });
        gs.sort(function (p, q) { return grN(p) - grN(q); });
        list = T.aud.filter(function (x) { return x.grade === sd.gr; });
        list.forEach(function (x) { if (ys.indexOf(+x.yy) < 0) ys.push(+x.yy); });
        ys.sort(function (p, q) { return q - p; });
        if (ys.indexOf(sd.yr) < 0) sd.yr = ys[0];
        list = list.filter(function (x) { return +x.yy === sd.yr; });
        up = {}; (T.lis || []).forEach(function (x) { up[x.aud] = 1; });
        h += fr('학년', chips('학년', gs.map(function (g) { return chip('ltGr', 'v', g, g, g === sd.gr); })), true) +
          (ys.length > 1 ? fr('연도', chips('연도', ys.filter(function (y, i) { return sd.more || i < 4 || y === sd.yr; }).map(function (y) { return chip('ltYr', 'v', y, y + '년', y === sd.yr); })
            .concat(ys.length > 4 && !sd.more ? [chip('ltMore', 'v', '1', '지난 연도 더', false)] : []))) : '') +
          fr('시험', sd.gr ? chips('시험', list.map(function (x) { return chip('ltAud', 'v', x.id, audLab(x, ys.length > 1), x.id === sd.aud, up[x.id] ? '<span class="lt-up">올림</span>' : ''); })) : '<span class="lt-m">학년을 먼저 골라 주세요</span>', true);
      }
      if (a) h += fr('함께 올라가요', '<p>' + esc(audTx(a)) + '</p>') + ansRow(a);
      h += '</div><div class="lt-g">' + clsRow();
      if (ed) h += fr('공개일', '<input type="date" id="lt-on" aria-label="공개일" value="' + esc(sd.on) + '">');
      else h += fr('공개일', '<div class="lt-d1">' + chips('공개일', [chip('ltOn', 'v', 'now', '지금 바로', !sd.dm), chip('ltOn', 'v', 'day', '날짜 고르기', !!sd.dm)]) + (sd.dm ? '<input type="date" id="lt-on" aria-label="공개일" value="' + esc(sd.on) + '">' : '') + '</div>');
      return h + '</div>' + foot(lisSum(), sd.busy ? (ed ? '저장하는 중' : '올리는 중') : (ed ? '저장' : '듣기 올리기'), 'ltPut');
    }
    function lisSum() {
      var a = audOf(S.sd.aud), c = clsIds(), t = S.sd.id ? S.sd.title : (a ? a.title : '');
      return t && c.length ? t + ' → ' + o.clsNames(c) : '';
    }
    /* 다른 선생님 = 맡은 반 이름에 든 학년이 하나뿐이면 그 학년부터(고1 반만 맡은 선생님이 늘 «고1»을 다시 누르지 않게) · 아니면 비워 두고 고르게 함 */
    function grOf(n) {   /* «고1 A반» · «○○고2» · «중등 3학년» · «고1반»은 읽음 · 반 번호(«○○고 1반» · «집중 1반»)와 두 학년이 든 이름(«고1·2» · «중2 · 중3 통합»)은 안 읽음 */
      var s = str(n).replace(/집중|최고|중\s+[1-3](?=[주시회차])/g, ' '), g = '', two = false;
      function add(v) { if (g && g !== v) two = true; g = v; return ' '; }
      s = s.replace(/(^|[^가-힣])(중|고)([1-3])\s*반/g, function (m, a, b, c) { return add(b + c); });
      s.replace(/(중|고)(?:등)?(?:학교)?\s*([1-3])(?!\s*반|\d)(\s*[,·~\/&]\s*[1-3])?/g, function (m, b, c, d) { if (d) two = true; return add(b + c); });
      return two ? '' : g;
    }
    function grMy() {
      var g = '';
      if (adm() || !D().my.every(function (c) { var v = grOf(c.name); if (!v || (g && g !== v)) return false; g = v; return true; })) return '';
      return T.aud.some(function (a) { return a.grade === g; }) ? g : '';
    }
    function openLis(id) {
      var x = id ? lisOf(id) : null, i;
      if (id && !x) return;
      o.closeDrawer(); o.closeEditor();
      S.sd = { t: 'lis', id: x ? x.id : '', aud: x ? x.aud : '', title: x ? x.title : '', gr: '', cls: {}, on: x ? str(x.posted_on) : o.addDays(today(), 1), dm: false, yr: 0, more: false, ansE: false, ansV: '', busy: false, msg: '', wait: !x && !isArr(T.aud) };
      if (x) live(x.class_ids).forEach(function (c) { S.sd.cls[c] = true; });
      else if (isArr(T.aud) && T.aud.length) S.sd.gr = adm() ? T.aud[0].grade : grMy();
      i = o.sxClsAll();
      if (!x && i.length === 1) S.sd.cls[i[0]] = true;
      o.paintSd(x ? '' : adm() ? '[data-act="ltTab"][data-v="lis"]' : S.sd.gr ? '[data-act="ltGr"].on' : '[data-act="ltGr"]');
    }
    function lisPut() {
      var sd = S.sd, c = clsIds(), on = sd.id || sd.dm ? sd.on : today(), x = sd.id ? lisOf(sd.id) : null, p, k, dp;
      if (sd.busy) return;
      if (!sd.id && !audOf(sd.aud)) { say(sd.gr ? '올릴 시험을 골라 주세요' : '학년을 골라 주세요'); return; }
      if (!c.length) { say('볼 반을 골라 주세요'); return; }
      if (!isDay(on)) { say('공개일을 골라 주세요'); return; }
      if (!sd.id) {
        k = sd.aud + '|' + c.join('|');
        dp = c.filter(function (q) { return (T.lis || []).some(function (y) { return y.aud === sd.aud && (y.class_ids || []).indexOf(q) >= 0; }); });
        if (dp.length && sd.dup !== k) { sd.dup = k; say(o.clsNames(dp) + '에는 이미 올렸어요 · 한 번 더 누르면 또 올라가요'); return; }
      }
      p = { class_ids: c, posted_on: on, hidden: !!(x && x.hidden) };
      if (sd.id) p.id = sd.id; else p.aud = sd.aud;
      sd.busy = true; sd.msg = ''; o.paintSd('#lt-go');
      call('lec_lis_put', { p_d: p }).then(function (r) {
        var a = audOf(sd.aud);
        sd.busy = false;
        if (!r.ok) { if (S.sd === sd) { sd.msg = errTx(r); o.paintSd('#lt-go'); } else o.toast(errTx(r), true); if (r.err === 'network') reload(); return; }
        S.setSel = 'lis:' + r.id; T.st = null; T.ask = '';
        if (sd.id) { o.toast('고쳤어요'); if (S.sd === sd) o.close(); }
        else if (S.sd === sd) upOpen('lis', [(a ? a.title : '') + ' 듣기'], c, on);
        reload();
      });
    }
    function ansOk(el) {
      var sd = S.sd, v = str(($('lt-ans') || {}).value).replace(/\s+/g, ''), a = audOf(sd.aud), n;
      if (!a) return;
      if (!/^[1-5]+$/.test(v) || v.length !== audN(a)) { say('정답은 1에서 5까지 숫자로 ' + audN(a) + '개를 적어 주세요 · 지금 ' + v.length + '개'); return; }
      n = v.split('').map(Number);
      el.disabled = true; say('');
      call('lec_aud_ans', { p_id: a.id, p_ans: n }).then(function (r) {
        el.disabled = false;
        if (!r.ok) { if (S.sd === sd) say(errTx(r)); return; }
        a.ans = n; T.st = null;
        o.toast('정답을 고쳤어요');
        if (S.sd === sd) { sd.ansE = false; o.paintSd('[data-act="ltAnsE"]'); }
        reload();
      });
    }

    /* 올린 뒤 = 어디에 올라갔는지 · 앱에 안 들어온 학생 이름 */
    function upOpen(k, tt, c, on) {
      S.sd = { t: 'lup', k: k, tt: tt, cls: c, on: on, nv: 0 };
      o.paintSd('[data-act="sdClose"].fill');
      upNv(S.sd);
    }
    function upNv(sd) {
      nvFresh().then(function (ok) { sd.nv = ok ? 1 : -1; if (S.sd === sd) o.paintSd('[data-act="sdClose"].fill'); });
    }
    function upCard() {
      var sd = S.sd, rows = stu(sd.cls), late = sd.on > today(), nm = sd.tt[0] + (sd.tt.length > 1 ? ' 외 ' + (sd.tt.length - 1) + '개' : '');
      return head('올렸어요') + '<div class="lt-ok">' + o.kIcon('check') + '<div><b>' + esc(nm) + '</b><p>' + esc(o.clsNames(sd.cls) + ' · ' + (late ? L.fmtDay(sd.on) + '부터 보여요' : '지금부터 보여요' + (sd.on === today() ? ' · 학생 폰에 알림이 가요' : ''))) + '</p></div></div>' +
        (!rows.length ? '' : sd.nv < 0 ? '<p class="mut">앱에 안 들어온 학생은 확인하지 못했어요 · <button type="button" class="lnk" data-act="ltNvRe">다시 확인</button></p>' :
          !sd.nv ? '<p class="mut">앱에 안 들어온 학생이 있는지 보는 중이에요</p>' : nvBlock(rows) || '<p class="mut">이 반 학생 ' + rows.length + '명이 모두 앱에 들어와 있어요.</p>') +
        '</div><div class="edfoot"><div class="sx-row"><span class="sp"></span><button type="button" class="btn txt" data-act="ltAgain" data-v="' + sd.k + '">하나 더 올리기</button><button type="button" class="btn fill" data-act="sdClose">닫기</button></div></div>';
    }

    /* 문서 올리기: 놓거나 고르면 바로 읽음 → 이름 · 반 → 올리기 · PDF 하나 = 자료 하나 · 사진은 여러 장이 자료 하나 */
    function fileTx(it) {
      var n = it.pages.length;
      if (it.st === 'bad') return it.msg;
      if (it.st !== 'ok') return it.total ? it.done + ' / ' + it.total + (it.k === 'img' ? '장' : '쪽') + ' 읽는 중' : '읽는 중';
      return n + (it.k === 'img' ? '장' : '쪽') + ' · ' + fmtB(it.size);
    }
    function fileHtml(it) {
      var bad = it.st === 'bad';
      return '<div class="pdc' + (bad ? ' bad' : it.st === 'ok' ? '' : ' up') + '">' + o.kIcon('pdf') + '<span class="nm">' + esc(it.k === 'img' && it.files.length ? (it.files.length > 1 ? '사진' : str(it.files[0].name) || '사진') : it.name) + '</span><span class="sz">' + esc(fileTx(it)) + '</span><span class="sp"></span>' +
        (S.sd.busy ? '' : '<button type="button" class="btn sm txt" data-act="ltRm" data-i="' + it.i + '" aria-label="' + esc(it.name) + ' 빼기">빼기</button>') + '</div>' + (it.out.length && !bad ? '<p class="lt-nt">' + esc('뺀 사진' + (it.out.length > 1 ? ' ' + it.out.length + '장' : '') + ': ' +
          it.out.slice(0, 3).map(function (x) { return cut(x, 24); }).join(', ') + (it.out.length > 3 ? ' …' : '') + (it.hei ? ' · JPG로 바꿔서 올려 주세요' : ' · 읽지 못했어요')) + '</p>' : '');
    }
    function svRow() { return fr('학생이', chips('학생이', [chip('ltSv', 'v', '1', '보기 + 저장', S.sd.save), chip('ltSv', 'v', '0', '보기만', !S.sd.save)])); }
    function nameIn(id, v) { return '<input type="text" id="' + id + '" maxlength="80" autocomplete="off" aria-label="이름" placeholder="학생에게 보일 이름" value="' + esc(v) + '"' + (S.sd.busy ? ' readonly' : '') + '>'; }
    function docForm() {
      var sd = S.sd, ed = !!sd.id, h, d;
      if (ed) {
        d = docOf(sd.id);
        h = head('수업 자료 고치기', '');
        if (sd.ask) h += '<div class="box coral sx-ask" role="alert" style="margin:0 0 14px"><p>' + esc('«' + sd.title0 + '»' + o.eul(sd.title0) + ' 지울까요? 학생 화면에서도 바로 사라지고 되돌릴 수 없어요.') + '</p><div class="sx-row"><button type="button" class="btn sm warn" data-act="ltDdelYes">지우기</button><button type="button" class="btn sm" data-act="ltDdelNo">그만두기</button></div></div>';
        h += '<div class="lt-g">' + fr('파일', '<p>' + esc((d && d.k === 'img' ? '사진 ' : '문서 ') + (d ? d.n : '') + (d && d.k === 'img' ? '장' : '쪽')) + '</p>') + fr('이름', nameIn('lt-nm', sd.title), true) + '</div><div class="lt-g">' + clsRow() + svRow() + '</div>';
        return h + foot('', sd.busy ? '저장하는 중' : '저장', 'ltDput');
      }
      h = head('수업 자료 올리기', '') + tabs('doc');
      if (sd.okd) h += '<p class="lt-kp">' + esc('올라간 자료: ' + cut(sd.okd[0], 30) + (sd.okd.length > 1 ? ' 외 ' + (sd.okd.length - 1) + '개' : '') + ' · 아래 파일만 다시 올려 주세요') + '</p>';
      if (sd.kept) h += '<p class="lt-kp">아까 고른 파일이에요 · <button type="button" class="lnk" data-act="ltKeepDel">지우기</button></p>';
      if (!sd.busy) h += '<div class="lt-drop" id="lt-drop"><p><b><span class="lt-mou">파일을 여기에 끌어다 놓으세요</span><span class="lt-tch">올릴 파일을 골라 주세요</span></b><span class="mut">PDF · 사진<br>한글 · 워드 · 엑셀은 PDF로 저장해서 올려 주세요</span></p><button type="button" class="btn sm" data-act="ltPick">파일 고르기</button>' +
        '<input id="lt-file" class="sr" type="file" accept=".pdf,application/pdf,image/*" multiple tabindex="-1" aria-hidden="true"></div>';
      sd.items.forEach(function (it, i) {
        it.i = i;
        h += '<div class="lt-g">' + fr('고른 파일', '<div id="lt-f-' + it.u + '">' + fileHtml(it) + '</div>') + fr('이름', nameIn('lt-nm-' + it.u, it.title), true) + '</div>';
      });
      h += '<div class="lt-g">' + clsRow() + svRow() + '</div>';
      return h + foot(docSum(), sd.busy ? '올리는 중 ' + sd.dn + '/' + sd.tot : '수업 자료 올리기', 'ltDput');
    }
    function docSum() {
      var a = S.sd.items || [], c = clsIds(), t = a.length ? trim(a[0].title) : '';
      return t && c.length ? cut(t, 24) + (a.length > 1 ? ' 외 ' + (a.length - 1) + '개' : '') + ' → ' + o.clsNames(c) : '';
    }
    function sumNow() { var e = $('lt-sum'); if (e && S.sd) e.textContent = S.sd.t === 'doc' ? (S.sd.id ? '' : docSum()) : lisSum(); }
    function openDoc(id, ask) {
      var d = id ? docOf(id) : null, i;
      if (id && !d) return;
      if (d && !canDoc(d)) { openSee(d.id); return; }
      o.closeDrawer(); o.closeEditor();
      if (!d && T.keep) { S.sd = T.keep; T.keep = null; S.sd.kept = true; S.sd.msg = ''; }
      else {
        S.sd = { t: 'doc', id: d ? d.id : '', cls: {}, save: d ? !!d.save : true, title: d ? d.title : '', title0: d ? d.title : '', items: [], ask: !!ask, busy: false, msg: '', u: 0 };
        if (d) live(d.class_ids).forEach(function (c) { S.sd.cls[c] = true; });
        i = o.sxClsAll();
        if (!d && i.length === 1) S.sd.cls[i[0]] = true;
      }
      o.paintSd(d ? (ask ? '[data-act="ltDdelNo"]' : '#lt-nm') : '[data-act="ltTab"][data-v="doc"]');
    }
    /* 이름 기본값 = 파일 이름 · 찍은 사진 이름(IMG_1234 · KakaoTalk_…)이면 비워 둠 */
    function nameOf(f) {
      var n = trim(str(f.name).replace(/\.[^.]{1,5}$/, '').replace(/_/g, ' '));
      if (n.normalize) n = n.normalize('NFC');
      return /^(img|dsc|pxl|image|photo|kakaotalk|screenshot|스크린샷|화면 ?캡처|캡처|사진)?[\s\d().\-~]*$/i.test(n) || /^(kakaotalk|screenshot|스크린샷)/i.test(n) ? '' : fixU(n.slice(0, 80));
    }
    function addFiles(fs) {
      var sd = S.sd, i, f, k, img = [], bad = [], it;
      for (i = 0; i < fs.length; i += 1) {
        f = fs[i]; k = kindOf(f);
        if (k === 'img') img.push(f);
        else if (k !== 'pdf') bad.push(cut(str(f.name), 30) + (k === 'office' ? ' = PDF로 저장해서 올려 주세요' : k === 'av' ? ' = 소리와 영상은 여기에 못 올려요' : ' = 올릴 수 없는 파일이에요'));
        else if (f.size > MAX_B) bad.push(cut(str(f.name), 30) + ' = 50MB까지 올릴 수 있어요');
        else if (sd.items.length >= MAX_F) bad.push('한 번에 ' + MAX_F + '개까지 올릴 수 있어요');
        else sd.items.push(newItem('doc', [f]));
      }
      if (img.length) {
        it = sd.items.filter(function (x) { return x.k === 'img'; })[0];
        i = Math.max(0, MAX_P - (it ? it.files.length : 0));
        if (img.length > i) { img = img.slice(0, i); bad.push('사진은 한 번에 ' + MAX_P + '장까지 올릴 수 있어요'); }
        if (!img.length) it = null;
        else if (it) { it.files = it.files.concat(img); it.total = it.files.length; if (it.st !== 'read') it.st = 'wait'; }
        else sd.items.push(newItem('img', img));
      }
      sd.msg = bad.join(' · ');
      sd.tpw = 1;
      o.paintSd(sd.items.length ? '' : '[data-act="ltPick"]');
      run(sd);
    }
    function newItem(k, fs) { S.sd.u += 1; return { u: S.sd.u, k: k, files: fs, name: str(fs[0].name) || '사진', title: k === 'doc' || fs.length === 1 ? nameOf(fs[0]) : '', st: 'wait', msg: '', pages: [], done: 0, total: k === 'img' ? fs.length : 0, size: k === 'doc' ? fs[0].size : 0, sid: '', sent: {}, out: [], er: null, hei: false }; }
    function itPaint(sd, it) { var e = S.sd === sd ? $('lt-f-' + it.u) : null; if (e) e.innerHTML = fileHtml(it); }
    /* 하나씩 읽음(메모리) */
    function run(sd) {
      var it;
      if (sd.run) return;
      it = sd.items.filter(function (x) { return x.st === 'wait'; })[0];
      if (!it) return;
      sd.run = true; it.st = 'read';
      itPaint(sd, it);
      (it.k === 'doc' ? readPdf(it.files[0], function (i, n) { it.done = i; it.total = n; itPaint(sd, it); }, function () { return !!it.gone; }).then(function (p) { it.pages = p; })
        : readPics(sd, it)).then(function () {
        it.st = 'ok';
      }, function (e) {
        it.st = 'bad'; it.msg = badTx(e);
      }).then(function () {
        sd.run = false;
        itPaint(sd, it);
        if (it.st === 'ok' && it.k === 'img' && it.files.length > it.pages.length) it.st = 'wait';
        run(sd);
      });
    }
    function readPics(sd, it) {   /* 못 읽는 사진(HEIC 등)은 그 장만 뺌 */
      function next() {
        var f = it.files[it.pages.length];
        if (it.gone) return Promise.reject(mkErr('gone'));
        if (!f) return it.pages.length ? Promise.resolve() : Promise.reject(it.er || mkErr('img'));
        return readImg(f).then(function (p) { it.pages.push(p); it.size += p.j.size; }, function (e) {
          it.er = e; it.out.push(str(f.name) || '사진'); if (e && e.lt === 'heic') it.hei = true;
          it.files.splice(it.pages.length, 1); it.total = it.files.length;
        }).then(function () {
          it.done = it.pages.length;
          itPaint(sd, it);
          return next();
        });
      }
      return next();
    }
    function badTx(e) {
      var c = e && e.lt;
      if (c === 'pw') return '암호가 걸려 있어요. 암호를 푼 파일로 올려 주세요';
      if (c === 'many') return MAX_P + '쪽까지 올릴 수 있어요. 나눠서 올려 주세요';
      if (c === 'heic') return '아이폰 사진(HEIC)은 못 읽어요. JPG로 바꿔서 올려 주세요';
      if (c === 'lib' || /fetch|network|integrity/i.test(str(e && e.message))) return '읽는 부품을 못 받았어요. 인터넷을 확인하고 다시 골라 주세요';
      return '읽지 못했어요. 파일이 열리는지 확인해 주세요';
    }
    function docPut() {
      var sd = S.sd, c = clsIds(), bad, e, d;
      if (sd.busy) return;
      if (sd.id) {
        d = docOf(sd.id);
        if (!ttl(sd.title)) { say('이름을 적어 주세요'); e = $('lt-nm'); if (e) e.focus(); return; }
        if (!c.length) { say('볼 반을 골라 주세요'); return; }
        sd.busy = true; sd.msg = ''; o.paintSd('#lt-go');
        call('lec_doc_put', { p_d: { id: sd.id, title: ttl(sd.title), save: sd.save, class_ids: c, posted_on: d ? d.posted_on : today(), hidden: !!(d && d.hidden) } }).then(function (r) {
          sd.busy = false;
          if (!r.ok) { if (S.sd === sd) { sd.msg = errTx(r); o.paintSd('#lt-go'); } else o.toast(errTx(r), true); return; }
          o.toast('고쳤어요');
          if (S.sd === sd) o.close();
          reload();
        });
        return;
      }
      if (!sd.items.length) { say('올릴 파일을 골라 주세요'); return; }
      if (sd.items.some(function (x) { return x.st === 'wait' || x.st === 'read'; })) { say('파일을 읽는 중이에요. 다 읽으면 눌러 주세요'); return; }
      if (sd.items.some(function (x) { return x.st === 'bad'; })) { say('못 읽은 파일은 «빼기»를 눌러 주세요'); return; }
      bad = sd.items.filter(function (x) { return !ttl(x.title); })[0];
      if (bad) { say('이름을 적어 주세요'); e = $('lt-nm-' + bad.u); if (e) e.focus(); return; }
      if (!c.length) { say('볼 반을 골라 주세요'); return; }
      busy(sd, true); sd.msg = ''; sd.dn = 0; sd.tot = 0;
      sd.items.forEach(function (x) { sd.tot += x.pages.length + 1; });
      o.paintSd();
      sd.items.reduce(function (p, it) { return p.then(function () { return putOne(sd, it, c); }); }, Promise.resolve()).then(function () {
        busy(sd, false);
        if (S.sd === sd) upOpen('doc', sd.items.map(function (x) { return ttl(x.title); }), c, today());
        sd.items = [];
        reload();
      }, function (e1) {   /* 먼저 올라간 것은 칸에서 뺌 = 반을 바꿔 다시 올려도 이미 올라간 것과 섞이지 않게 */
        var up = sd.items.filter(function (x) { return x.up; });
        busy(sd, false); sd.msg = errTx(e1);
        if (up.length) { sd.items = sd.items.filter(function (x) { return !x.up; }); sd.okd = (sd.okd || []).concat(up.map(function (x) { return ttl(x.title); })); }
        if (S.sd === sd) o.paintSd('#lt-go'); else o.toast(sd.msg, true);
        reload();
      });
    }
    function ttl(s) { return trim(fixU(str(s))); }
    /* 문서를 올리는 동안만 창을 닫을 때 브라우저가 물어봄 */
    function leave(ev) { ev.preventDefault(); ev.returnValue = ''; return ''; }
    function busy(sd, v) { sd.busy = v; W[v ? 'addEventListener' : 'removeEventListener']('beforeunload', leave); }
    /* 덜 올라간 것 버리기(줄과 파일) */
    function drop1(it) { if (it.sid) sweep({ id: it.sid, n: it.sn, f: it.f ? { e: it.f.e } : null }).then(null, function () {}); it.sid = ''; it.sent = {}; it.f = null; }
    function fail(r) { var e = mkErr(r.err || 'error'); e.err = r.err || 'error'; return e; }
    function putOne(sd, it, c) {
      var key = JSON.stringify([ttl(it.title), sd.save, c, it.pages.length]);
      if (it.up) return Promise.resolve();
      if (it.key !== key) drop1(it);   /* 바꿔서 다시 = 앞엣것(덜 올라간 줄 · 미리 만든 저장용 파일)은 버림 */
      it.key = key;
      return (it.f ? Promise.resolve(it.f.b) : it.k === 'doc' ? Promise.resolve(it.files[0]) : it.pages.length === 1 ? Promise.resolve(it.pages[0].j) : jpgPdf(it.pages)).then(function (b) {
        it.f = { e: it.k === 'img' && it.pages.length === 1 ? 'jpg' : 'pdf', b: b };
        if (b.size > MAX_B) throw mkErr('big');
        if (it.sid) return { ok: true, id: it.sid };
        return call('lec_doc_put', { p_d: { title: ttl(it.title), kind: it.k, pg: it.pages.map(function (p) { return [p.w, p.h]; }), f: { e: it.f.e, b: b.size }, save: sd.save, class_ids: c, posted_on: today(), hidden: false } });
      }).then(function (r) {
        var q;
        if (!r.ok) throw fail(r);
        it.sid = r.id; it.sn = it.pages.length;
        q = it.pages.map(function (p, i) { return [pgName(i, it.pages.length), p.b]; });
        q.push(['f.' + it.f.e, it.f.b.type === (it.f.e === 'pdf' ? 'application/pdf' : 'image/jpeg') ? it.f.b : new W.Blob([it.f.b], { type: it.f.e === 'pdf' ? 'application/pdf' : 'image/jpeg' })]);
        return pool(q.filter(function (x) { if (it.sent[x[0]]) sd.dn += 1; return !it.sent[x[0]]; }), 4, function (x) {
          return putFile(it.sid + '/' + x[0], x[1], 3).then(function () {
            var b = S.sd === sd ? $('lt-go') : null;
            it.sent[x[0]] = 1; sd.dn += 1;
            if (b) b.textContent = '올리는 중 ' + sd.dn + '/' + sd.tot;
          });
        });
      }).then(function () { return call('lec_doc_put', { p_d: { id: it.sid, done: true } }); }).then(function (r) {
        if (!r.ok) { if (r.err === 'files') it.sent = {}; throw fail(r); }
        it.up = true;
      });
    }
    function putFile(path, b, left) {
      return limit(Promise.resolve().then(function () { return o.DA().filePut('lec-doc', path, b); }), 45000 + Math.ceil(b.size / MB) * 12000, 'up').then(null, function () {
        if (left <= 1) throw mkErr('up');
        return new Promise(function (ok) { setTimeout(ok, 700 * (4 - left)); }).then(function () { return putFile(path, b, left - 1); });
      });
    }
    /* 지우기 = 학생 화면에서 먼저 뺌 → 파일 → 줄 · 중간에 끊겨도 다음에 열 때 마저 지움(tidy) */
    function sweep(t) {
      var paths = [], i;
      for (i = 0; i < (+t.n || 0); i += 1) paths.push(t.id + '/' + pgName(i, +t.n));
      if (t.f && t.f.e) paths.push(t.id + '/f.' + t.f.e);
      T.tidy[t.id] = 1;
      return call('lec_doc_del', { p_id: t.id, p_done: false }).then(function (r) {
        if (!r.ok && r.err !== 'none') throw fail(r);
        return Promise.resolve().then(function () { return o.DA().fileDel('lec-doc', paths); }).then(function () { return call('lec_doc_del', { p_id: t.id, p_done: true }); }, function () { return null; });
      });
    }
    function tidy() {
      T.trash.filter(function (t) { return !T.tidy[t.id]; }).slice(0, 5).reduce(function (p, t) { return p.then(function () { return sweep(t).then(null, function () {}); }); }, Promise.resolve());
    }

    /* 본 학생 · 학생 화면 */
    function openAny(t, id, fn) {
      var d = docOf(id), sd;
      if (!d) return;
      o.closeDrawer(); o.closeEditor();
      sd = S.sd = { t: t, id: d.id, title: d.title, d: d, load: true, msg: '' };
      o.paintSd('.x');
      call('lec_doc_staff', { p_id: d.id }).then(function (r) {
        if (S.sd !== sd) return null;
        if (!r.ok) { sd.load = false; sd.msg = errTx(r); o.paintSd('.x'); return null; }
        return fn(sd, r);
      });
    }
    function openSee(id) { openAny('dsee', id, function (sd, r) { return nvFresh().then(function (ok) { if (S.sd !== sd) return; sd.load = false; sd.r = r; sd.nv = ok; o.paintSd('.x'); }); }); }
    function openView(id) {
      openAny('dvw', id, function (sd, r) {
        var n = r.pg.length, a = r.pg.map(function (x, i) { return sd.id + '/' + pgName(i, n); }), f = r.f && r.f.e ? sd.id + '/f.' + r.f.e : '';
        if (f) a.push(f);
        return Promise.resolve().then(function () { return o.DA().fileUrls('lec-doc', a); }).then(function (u) {
          if (S.sd !== sd) return;
          sd.load = false; sd.pg = r.pg.map(function (x, i) { return { w: x[0], h: x[1], u: u[a[i]] }; }); sd.f = f ? u[f] : '';
          o.paintSd('.x');
        }, function (e) { if (S.sd === sd) { sd.load = false; sd.msg = errTx({ err: /fetch|network/i.test(str(e && e.message)) ? 'network' : 'error' }); o.paintSd('.x'); } });
      });
    }
    function seeHtml() {
      var sd = S.sd, h = head('본 학생', sd.title), by = {}, all, yes, no;
      if (sd.load || !sd.r) return h + '<p class="empty">' + esc(sd.msg || '불러오는 중이에요') + '</p></div>';
      (sd.r.rows || []).forEach(function (x) { by[x.sid] = x; });
      all = stu(sd.d.class_ids);
      yes = all.filter(function (r) { return by[r.skey]; }); no = all.filter(function (r) { return !by[r.skey]; });
      h += '<section class="lt-ns"><h3>본 학생 ' + yes.length + '/' + all.length + '</h3>' + (yes.length ? '<ul>' + yes.map(function (r) { return '<li><b>' + esc(r.sname) + '</b><span class="r">' + esc(o.sxLast(by[r.skey].last)) + '</span></li>'; }).join('') + '</ul>' : '<p style="margin:0">아직 본 학생이 없어요.</p>') + '</section>';
      if (no.length) h += '<section class="lt-ns"><h3>아직 안 본 학생 ' + no.length + '명</h3><ul>' + no.map(function (r) { return '<li><b>' + esc(r.sname) + '</b><span class="r">' + (sd.nv ? esc(nvOf(r.skey)) : '') + '</span></li>'; }).join('') + '</ul></section>';
      return h + '</div>';
    }
    function viewHtml() {
      var sd = S.sd, h = head(sd.title, '학생에게 이렇게 보여요');
      if (sd.load || !sd.pg) return h + '<p class="empty">' + esc(sd.msg || '불러오는 중이에요') + '</p></div>';
      if (sd.f) h += '<p style="margin:0 0 12px"><a class="btn sm" href="' + esc(sd.f) + '" target="_blank" rel="noopener">' + (sd.d.save ? '학생이 저장하는 파일 열기' : '원래 파일 열기') + '</a></p>';
      return h + sd.pg.map(function (p, i) { return '<div class="lt-pg">' + (p.u ? '<img src="' + esc(p.u) + '" width="' + (+p.w || 1) + '" height="' + (+p.h || 1) + '" alt="' + (i + 1) + '쪽" loading="lazy" decoding="async">' : '<p class="empty">' + (i + 1) + '쪽을 불러오지 못했어요</p>') + '</div>'; }).join('') + '</div>';
    }

    /* ---- 누름 · 글 칸 · 끌어 놓기 ---- */
    function once(key, el, p, ok, after) {
      if (T.busy[key]) return;
      T.busy[key] = 1; if (el) el.disabled = true;
      p.then(function (r) {
        T.busy[key] = 0; if (el) el.disabled = false;
        if (!r.ok) { o.toast(errTx(r), true); if (r.err === 'none') reload(); return; }
        if (after) after();
        o.toast(ok);
        reload();
      });
    }
    function tab(v) {
      var up = T.from === UPB || (S.ed || S.sd || {}).back === 'upl';   /* UP1 «올리기»에서 연 창은 갈래를 바꿔도 이어 줌 */
      if (v === 'doc') { if (!o.edAway()) return; openDoc(''); }
      else { if (!o.close()) return; if (v === 'lis') openLis(''); else if (v === 'vid') o.openEd(); else o.openPut(); }
      if (up) { if (v === 'doc' || v === 'lis') T.from = UPB; else if (S.ed || S.sd) (S.ed || S.sd).back = 'upl'; }
    }
    /* UP1 «올리기» 목록에서 바로 엶 · UPB = 닫은 뒤 초점이 갈 단추 · can = 이 서버와 이 선생님이 쓸 수 있는 것(아직 모르면 보여 줌) */
    var UPB = '#main [data-act="upMenu"]';
    function can(v) { return v === 'doc' ? !T.noDoc : !T.noLis && !T.shut; }
    function go(v) { T.from = UPB; if (v === 'doc') openDoc(''); else openLis(''); }
    function re(sel) { S.sd.msg = ''; S.sd.tpw = 1; o.paintSd(sel); }
    function click(a, el) {
      var s = at(el, 'data-s'), l = at(el, 'data-l'), v = at(el, 'data-v'), c = at(el, 'data-c'), sd = S.sd, x;
      if (S.menu && el.getAttribute('role') === 'menuitem') { S.menu = ''; o.render(); }
      if (a === 'ltNew') T.from = '#main [data-act="ltNew"]';
      if (/^(ltDoc|ltDsee|ltDvw|ltDdel|ltEdit)$/.test(a)) T.from = '#main ' + (l ? 'tr[data-row="' + l + '"] ' + (a === 'ltDvw' ? '.stu' : a === 'ltDsee' ? '.cqb,tr[data-row="' + l + '"] .rb' : '.ttl-a') : '[data-act="ltEdit"]');
      switch (a) {
        case 'ltTab': tab(v); break;
        case 'ltAgain': x = T.from; o.close(); T.from = x; if (v === 'doc') openDoc(''); else openLis(''); break;
        case 'ltStop': if (sd && !sd.busy) { sd.stop = true; o.close(); } break;
        case 'ltNv': nvGo(el); break;
        case 'ltNvRe': upNv(sd); break;
        /* 듣기 */
        case 'ltSel':
          S.bxFrom = '';
          if (S.setSel !== s) { S.setSel = s; S.pp = null; S.setAsk = ''; T.ask = ''; }
          o.render(); o.focus('ltSel', s); if (o.see) o.see(); T.see = s.slice(4); staff(true);
          break;
        case 'ltNew': openLis(''); break;
        case 'ltEdit': openLis(s); break;
        case 'ltHide':
          x = lisOf(s);
          if (x) once('h' + s, el, call('lec_lis_put', { p_d: { id: x.id, class_ids: live(x.class_ids), posted_on: x.posted_on, hidden: v === '1' } }), v === '1' ? '숨겼어요 · 학생 폰 목록에서 빠져요' : '다시 보여요 · 학생 폰 목록에 떠요');
          break;
        case 'ltDelAsk': T.ask = s; S.pp = null; o.render(); o.focus('ltDelNo', null); break;
        case 'ltDelNo': T.ask = ''; o.render(); o.focus('ltDelAsk', selId()); break;
        case 'ltDelYes': once('d' + s, el, call('lec_lis_del', { p_id: s }), '지웠어요', function () { T.ask = ''; T.st = null; if (selId() === s) S.setSel = ''; T.lis = T.lis.filter(function (y) { return y.id !== s; }); o.fix(); pick(); }); break;
        case 'ltGr': sd.gr = v; sd.aud = ''; sd.more = false; sd.ansE = false; re('[data-act="ltGr"][data-v="' + v + '"]'); break;
        case 'ltAud': sd.aud = v; sd.ansE = false; re('[data-act="ltAud"][data-v="' + v + '"]'); break;
        case 'ltYr': sd.yr = +v; sd.aud = ''; sd.ansE = false; re('[data-act="ltYr"][data-v="' + v + '"]'); break;
        case 'ltMore': sd.more = true; re('[data-act="ltYr"]:nth-of-type(5)'); break;
        case 'ltOn': sd.dm = v === 'day'; re(sd.dm ? '#lt-on' : '[data-act="ltOn"][data-v="now"]'); break;
        case 'ltAnsE': x = audOf(sd.aud); sd.ansE = true; sd.ansV = ansTx(x); re('#lt-ans'); break;
        case 'ltAnsNo': sd.ansE = false; re('[data-act="ltAnsE"]'); break;
        case 'ltAnsOk': ansOk(el); break;
        case 'ltPut': lisPut(); break;
        /* 두 칸 함께 */
        case 'ltCls': sd.cls[c] = !sd.cls[c]; re('[data-act="ltCls"][data-c="' + c.replace(/["\\]/g, '') + '"]'); break;
        /* 문서 */
        case 'ltPick': x = $('lt-file'); if (x) x.click(); break;
        case 'ltRm': x = sd.items.splice(+at(el, 'data-i'), 1)[0]; if (x) { x.gone = true; drop1(x); } re('[data-act="ltPick"]'); break;
        case 'ltSv': sd.save = v === '1'; re('[data-act="ltSv"][data-v="' + v + '"]'); break;
        case 'ltDput': docPut(); break;
        case 'ltKeepDel': sd.items.forEach(function (y) { y.gone = true; drop1(y); }); S.sd = null; openDoc(''); break;
        case 'ltDoc': openDoc(l); break;
        case 'ltDsee': openSee(l); break;
        case 'ltDvw': openView(l); break;
        case 'ltDhide':
          x = docOf(l);
          if (x) once('h' + l, null, call('lec_doc_put', { p_d: { id: x.id, title: x.title, save: !!x.save, class_ids: live(x.class_ids), posted_on: x.posted_on, hidden: v === '1' } }), v === '1' ? '학생에게 숨겼어요 · 다시 누르면 보여요' : '학생에게 다시 보여요');
          break;
        case 'ltDdel': openDoc(l, true); break;
        case 'ltDdelNo': sd.ask = false; re('#lt-nm'); break;
        case 'ltDdelYes':
          x = docOf(sd.id);
          if (x) once('d' + sd.id, el, sweep(x).then(function () { return { ok: true }; }, function (e) { return { ok: false, err: e && e.err }; }), '지웠어요', function () { T.doc = T.doc.filter(function (y) { return y.id !== x.id; }); if (S.sd === sd) o.close(); });
          break;
        default: break;
      }
    }
    /* 글 칸 = 다시 그리지 않고 값만(커서 그대로) */
    function input(t) {
      var id = str(t && t.id), m = /^lt-nm-(\d+)$/.exec(id), sd = S.sd;
      if (!sd || !/^lt-/.test(id)) return false;
      if (m) sd.items.forEach(function (x) { if (x.u === +m[1]) x.title = t.value; });
      else if (id === 'lt-nm') sd.title = t.value;
      else if (id === 'lt-ans') sd.ansV = t.value;
      else if (id === 'lt-on') sd.on = t.value;
      sd.tpw = 1;
      if (sd.msg) say('');
      sumNow();
      return true;
    }
    function change(t) {
      var fs;
      if (t && t.id === 'lt-file') { fs = t.files ? [].slice.call(t.files) : []; t.value = ''; if (fs.length && cur('doc', '')) addFiles(fs); return true; }
      return !!(t && t.id === 'lt-on') && input(t);
    }
    function key(ev) {   /* Ctrl(⌘) + Enter = 올리기 · 저장 */
      if (!S.sd || !(S.sd.t === 'lis' || S.sd.t === 'doc') || !(ev.ctrlKey || ev.metaKey) || !(ev.key === 'Enter' || ev.keyCode === 13) || ev.isComposing || ev.keyCode === 229) return false;
      ev.preventDefault();
      if (S.sd.t === 'lis') lisPut(); else docPut();
      return true;
    }
    function dropOk(ev) { var t = ev && ev.dataTransfer && ev.dataTransfer.types; return cur('doc') && !!t && [].indexOf.call(t, 'Files') >= 0; }   /* 서랍이 열린 동안 놓은 파일은 늘 여기로(브라우저가 파일을 열며 쪽을 떠나지 않게) */
    function drag(on) { var e = $('lt-drop'); if (e) e.className = 'lt-drop' + (on ? ' dg' : ''); }
    function drop(ev) {
      var fs = ev.dataTransfer && ev.dataTransfer.files ? [].slice.call(ev.dataTransfer.files) : [];
      drag(false);
      if (cur('doc', '') && !S.sd.busy && fs.length) addFiles(fs);
    }
    function hold(sd) {
      if (!sd || !(sd.t === 'doc' || sd.t === 'lis') || !sd.busy) return false;
      o.toast(sd.t === 'doc' && !sd.id ? '올리는 중이에요. 잠시만 기다려 주세요' : '저장하는 중이에요. 잠시만 기다려 주세요');
      return true;
    }
    /* 저장 없이 닫음 = 고른 파일은 남겨 둠(다음에 열면 그대로) · «그만두기»면 버림 */
    function closed(sd) {
      var f = T.from;
      T.from = '';
      if (f && is(sd.t)) setTimeout(function () { var e = S.sd || S.ed || S.drawer ? null : doc.querySelector(f); if (e) e.focus(); }, 0);   /* 연 단추로 초점 */
      if (sd.t !== 'doc' || sd.id) return;
      if (sd.stop || !sd.items.length) { sd.items.forEach(function (x) { x.gone = true; drop1(x); }); return; }
      T.keep = sd;
    }

    return {
      load: load, n: function () { return docs().length; }, mix: mix, row: row, edit: function (id) { if (!/^doc:/.test(str(id))) return false; openDoc(id); return true; },
      open: function (id) { if (!/^doc:/.test(str(id))) return false; openSee(id); return true; },
      page: page, off: function () { return T.noLis || T.shut; }, bad: function () { return T.bad; }, setMix: setMix, setRow: setRow, setN: function () { return hasLis() ? T.lis.length : 0; }, sel: function () { return !!selId() && hasLis(); }, has: function (id) { return /^lis:/.test(str(id)) && !!lisOf(id); }, res: resHtml, staff: staff,
      is: is, sd: sdHtml, tabs: tabs, hold: hold, closed: closed, can: can, go: go,
      click: click, input: input, change: change, key: key, dropOk: dropOk, drag: drag, drop: drop,
      nvOf: nvOf, nvChip: nvChip, nvBar: nvBar, nvTag: nvTag, nvBlock: nvBlock
    };
  }

  W.LecLisT = { create: create, _t: { pgName: pgName, kindOf: kindOf, jpgPdf: jpgPdf, readImg: readImg, fmtB: fmtB } };
}());
