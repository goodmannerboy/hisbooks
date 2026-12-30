/* 히즈클래스 · OMR 채점의 종이 — 확인 시험지 · 오답 시험지 · 새 지문 시험지 · 정답(선생님용) (12-30 · OM1)
   window.LecOmrP = {sheet(data, opt), html(data), open({kind:'new', g, st}, opt)} · 지문 · 보기 · 지시문은 모두 class-omr-d.js(window.LecOmrD) 것
   data = lec_omr_sheet 의 답 {ok,title,kind,items:[{sid,name,cls,it:[{ty,src,no,f,a,q}],rest,vo}]}
        학생에 vs · va(확인 시험의 vo · va 와 같은 꼴: 섞인 뜻 셋과 바른 자리)가 있으면 어휘는 그 자리 그대로, 없으면 학생과 낱말에 따라 섞음
   sheet(data, {win, print, toast}) → Promise {ok, pages, n} | {ok:false, why:'none'|'fail'}
        win   = 누르는 순간 미리 연 새 창. 서버 답을 기다렸다 부를 때는 꼭 넘길 것(기다린 뒤에 여는 창은 브라우저가 막음)
        print = false 면 그리기만 하고 인쇄 창은 안 띄움 · toast(글) = 못 했을 때 알리는 함수
   html(data) → Promise {html, pages, n, title}
   open({kind:'new', g:'i', st:[{sid,name,cls,it}]}, opt) = 새 지문 시험지(lec_omr_new 의 답 · 제목은 묶음 글자 g 로) · opt 와 돌려주는 것은 sheet 와 같음
   근거를 쓰는 유형(LecOmrD.geu): 보기 아래 «근거 ____» 한 줄 · 정답 쪽에는 으뜸 문장과 강한 다른 문장마다 보기 답(card.w · card.kw), 약한 문장은 번호만
   판: A4 595.276 × 841.89pt · 단위 pt · 검정 하나 · 날짜 없음 · 머리와 바닥글은 class-paper.js 의 head · foot 와 같은 값(글꼴 · 크기 · 자리 · 줄 굵기) · 옆 여백 40pt
   높이는 숨은 틀(인쇄할 글과 같은 CSS · 글꼴)에서 재고, 본문 10 · 9.75 · 9.5pt 가운데 단을 가장 적게 쓰는 것(같으면 큰 글자) · ES5 */
(function (G) {
  'use strict';
  var W = 595.276, H = 841.89, L = 40, WD = W - 80, GUT = 20, CW = (WD - GUT) / 2, YB = 804, Y1 = 88, Y2 = 40, GAP = 15, FULL = WD;
  var SIZE = [[10, 1.56], [9.75, 1.53], [9.5, 1.5]];   /* 본문 크기 · 줄 사이 */
  var DIR = (function () { var s = document.currentScript; return s && s.src ? s.src.replace(/[^\/]*$/, '') : ''; }());
  var FILES = { R: 'sans-400', B: 'sans-700', L: 'sans-300', X: 'serif-600', Y: 'serif-400' }, HAVE = {}, wait = null, MT = null;
  var KO = "'Noto Sans KR','Malgun Gothic','Apple SD Gothic Neo',sans-serif";
  var FR = 'OmrR,' + KO, FB = 'OmrB,' + KO, FL = 'OmrL,' + KO, FE = "'Times New Roman',Times,OmrY,OmrR," + KO;
  var KIND = { chk: '확인 시험지', err: '오답 시험지' };
  var NEW = { i: '빈칸 · 함축 의미', f: '순서 · 문장 넣기', g: '어법 · 어휘', c: '주제 · 제목 · 요지', d: '내용 일치 · 도표' };   /* 새 지문 시험지의 이름 · 선생님 앱의 묶음 이름과 같음 */
  var FISH = '<svg viewBox="0 0 848 412" ><path fill="#000" fill-rule="evenodd" d="M314 0l56 0l41 5l37 9l52 20l46 24l53 37l21 19l2 0l8 9l2 0l45 45l2 0l22-22l0-2l36-37l0-2l6-5l0-2l5-4l0-2l5-4l0-2l30-35l23-32l42-2l-16 43l-27 53l-32 50l-3 2l-15 22l-16 17l2 5l8 8l20 29l3 2l32 51l19 37l24 59l-45-1l-10-19l-3-2l-20-29l-5-4l-3-6l-26-29l0-2l-7-6l0-2l-7-6l0-2l-7-6l0-2l-8-7l0-2l-27-28l-6 3l-37 38l-2 0l-23 22l-62 44l-23 12l-1 2l-14 6l-1 2l-35 16l-28 10l-40 10l-35 5l-53 0l-25-3l-33-7l-30-9l-31-12l-30-15l-45-29l-3-4l-22-16l-6-7l-2 0l-40-39l0-2l-9-8l0-2l-7-6l0-2l-23-26l-5-9l-8-9l0-3l27-32l0-2l5-4l0-2l12-12l0-2l17-17l0-2l37-36l2 0l22-20l5-2l18-14l46-25l36-15l40-12zM336 31l-35 3l-36 8l-41 15l-33 17l-46 32l-21 19l-2 0l-6 7l-2 0l-51 50l0 2l-21 22l9 8l0 2l15 15l0 2l48 48l2 0l0 2l2 0l5 6l2 0l5 6l16 11l3 4l32 22l36 19l26 11l37 11l44 7l49 0l35-5l37-10l50-21l1-2l14-6l1-2l21-11l47-34l19-18l2 0l11-12l2 0l50-52l-2-5l-27-28l0-2l-46-43l-2 0l-10-10l-2 0l-19-16l-8-4l-2-3l-38-23l-47-21l-44-13l-36-6zM105 192l9 0l8 7l0 12l-8 7l-10 0l-7-7l0-11l2-4z"/></svg>';

  function str(v) { return v === null || v === undefined ? '' : String(v); }
  function arr(v) { return Object.prototype.toString.call(v) === '[object Array]' ? v : []; }
  function one(v) { return str(v).replace(/\s+/g, ' ').replace(/^ | $/g, ''); }
  function n2(v) { return Math.round(v * 100) / 100; }
  function esc(v) { return G.LecOmrD.esc(v); }
  function N(i) { return G.LecOmrD.N[i] || ''; }

  /* ── 글꼴 ── 한 번 받아 두고 새 창도 그대로 씀(class-paper.js 와 같은 방법 · 같은 파일) */
  function face() {
    return Object.keys(FILES).map(function (k) { return '@font-face{font-family:Omr' + k + ';src:url("' + (HAVE[k] || DIR + 'class-font/' + FILES[k] + '.woff') + '") format("woff")}'; }).join('');
  }
  function ready() {
    if (!wait) {
      wait = Promise.all(Object.keys(FILES).map(function (k) {
        return HAVE[k] || fetch(DIR + 'class-font/' + FILES[k] + '.woff').then(function (r) { if (!r.ok) throw new Error('font'); return r.blob(); })
          .then(function (b) { HAVE[k] = URL.createObjectURL(b); });
      })).catch(function (e) { wait = null; throw e; });
    }
    return wait;
  }
  function load(d) {   /* 그 문서에서 글꼴을 다 읽을 때까지 · 6초를 넘기지 않음 */
    if (!d.fonts || !d.fonts.load) return Promise.resolve();
    return Promise.race([Promise.all(Object.keys(FILES).map(function (k) { return d.fonts.load('20px Omr' + k, k === 'L' ? '0' : k === 'X' || k === 'Y' ? 'a' : '가①'); })),
      new Promise(function (ok) { setTimeout(ok, 6000); })]).then(null, function () { return null; });
  }

  function css() {
    return face() + G.LecOmrD.css +
      '@page{size:210mm 297mm;margin:0}*{box-sizing:border-box}html,body{margin:0;padding:0;background:#fff;color:#000}' +
      'body{-webkit-text-size-adjust:100%;text-size-adjust:100%;text-rendering:geometricPrecision;font:9pt/1.4 ' + FR + ';word-break:keep-all;overflow-wrap:anywhere}' +
      '.pg{position:relative;width:210mm;height:297mm;overflow:hidden;background:#fff;break-after:page;page-break-after:always;break-inside:avoid}' +
      '.pg:last-child{break-after:auto;page-break-after:auto}.a{position:absolute}.fr{position:absolute;left:0;top:0;width:100%;height:100%}.fr text{white-space:pre;font-kerning:normal}' +
      '.co{position:absolute}.vl{position:absolute;left:' + n2(W / 2) + 'pt;width:0;border-left:.25pt solid #000}' +
      /* 문항 */
      '.q,.f{display:flow-root}.q{width:' + n2(CW) + 'pt}.f{width:' + n2(FULL) + 'pt}' +
      '.hd{display:flex;align-items:baseline;line-height:1.15;margin-bottom:3pt}.hd b{font:12.5pt/1 ' + FB + ';margin-right:6pt}.hd span{flex:1;font-size:8pt}' +
      '.do{font:9.4pt/1.35 ' + FB + ';border-left:2.2pt solid #000;padding-left:5pt;margin:0 0 4.5pt}' +
      '.st{font-size:9.2pt;line-height:1.42;margin-bottom:4pt}' +
      '.q .od{--od-ff:' + FE.replace(/"/g, "'") + ';--od-i:#000;--od-bd:#000;--od-q:#000;--od-g:#000;text-align:justify}' +
      '.q .od b,.q .od .od-l{font-weight:700}.q .od .od-n,.q .od .od-m b{font-family:OmrB,' + FE + ';font-weight:400}.q .od .od-n{display:inline-block;line-height:1}' +
      '.q .od .od-gv,.q .od .od-sum{border:.6pt solid #000;border-radius:0;padding:4pt 6pt;margin:0 0 5.5pt}.q .od .od-sum{margin:0}.q .od .od-b{margin:0 0 3pt}.q .od .od-dn{margin:3pt 0;font:9pt/1 ' + FR + '}' +
      '.q .od u{text-decoration-thickness:.6pt}.q .od .od-bl{border-bottom-width:.6pt}.q .od .od-fn{margin-top:2.5pt;font-size:.86em;line-height:1.35;text-align:right}.q .od .od-fn span{display:inline-block;margin-left:.7em}' +
      '.jl{text-align-last:justify}' +
      '.op{display:grid;column-gap:8pt;row-gap:1.8pt;margin-top:5.5pt;line-height:1.34;font-family:' + FE.replace(/"/g, "'") + '}.op div{padding-left:1.36em;text-indent:-1.36em;min-width:0}.op b{display:inline-block;width:1.36em;text-indent:0;font:1em/1 OmrR,' + KO + '}' +
      '.wr{display:flex;align-items:flex-end;margin-top:7pt;font-size:8.8pt;line-height:1;height:15pt}.wr span{white-space:nowrap}.wr u{flex:1;border-bottom:.5pt solid #000;margin:0 7pt 0 4pt}.wr u:last-child{margin-right:0}' +
      '.rs{border-top:.5pt solid #000;padding-top:6pt;font-size:9.2pt;line-height:1.5}.rs b{font-family:' + FB + ';font-weight:400;margin-right:6pt}' +
      '.vh{border-top:.5pt solid #000;padding-top:6pt;display:flex;align-items:baseline;line-height:1.2}.vh b{font:11pt/1.1 ' + FB + ';margin-right:7pt}.vh span{flex:1;font:9.4pt/1.2 ' + FB + '}.vh i{font-style:normal;font-size:8pt}.vh i u{display:inline-block;width:24pt;height:8pt;border-bottom:.5pt solid #000;margin-right:3pt}' +
      '.vo{display:flex;flex-wrap:wrap;align-items:baseline;line-height:1.4}.vo b{width:15pt;font:8.2pt/1.4 ' + FR + '}.vo em{min-width:62pt;padding-right:6pt;font:9.4pt/1.4 OmrX,' + FE.replace(/"/g, "'") + '}.vo span{flex:1 1 150pt;font-size:8.8pt}.vo span i{font-style:normal;display:inline-block;margin-right:7pt}' +
      /* 정답 */
      '.an{display:flex;align-items:flex-start;border-top:.25pt solid #000;padding-top:3.6pt;line-height:1.36;font-size:8.6pt}.an>b{width:20pt;font:9.4pt/1.25 ' + FB + '}.an>strong{width:40pt;padding-right:4pt;font:9.8pt/1.2 ' + FB + '}.an>span{width:92pt;padding-right:6pt;font-size:7.8pt;line-height:1.5}.an>span i{font-style:normal;display:block}.an>div{flex:1;min-width:0}' +
      '.an p{margin:0}.an p.e{font:9pt/1.3 ' + FE.replace(/"/g, "'") + ';margin-bottom:1pt}.an p.e u{text-underline-offset:.16em;text-decoration-thickness:.6pt}.an p.e small{font:7.4pt/1 ' + FR + ';margin-right:5pt}.an p.g small{font:7.4pt/1 ' + FR + ';margin-right:5pt}.an p.g{margin-bottom:1.4pt}.an p.w{font-size:7.6pt}' +
      '.nm{font:11.5pt/1.2 ' + FB + '}.nm span{font:8.6pt/1.2 ' + FR + ';margin-left:7pt}' +
      '.va{font-size:8.6pt;line-height:1.55;border-top:.25pt solid #000;padding-top:3.6pt}.va b{font:8.8pt/1.4 ' + FB + ';margin-right:8pt}.va span{display:inline-block;margin-right:11pt}.sn{display:flex;line-height:1.5}.sn em{width:104pt;padding-right:8pt;font:10pt/1.35 ' + FB + '}.sn em i{font:7.8pt/1.35 ' + FR + ';margin-left:5pt}.sn div{flex:1;min-width:0}.sn p{margin:0}' +
      '.co>.va:first-child,.co>.an:first-child,.co>.vh:first-child,.co>.rs:first-child{border-top-color:transparent}' +
      /* 새 창에서만 보이는 줄 */
      '.bar{display:none}@media screen{body.v{background:#E9E9E7}body.v .pg{margin:12pt auto}body.v .bar{display:flex;align-items:center;justify-content:space-between;position:sticky;top:0;z-index:2;background:#fff;border-bottom:1px solid #000;padding:8px 16px;font:15px/1.4 ' + FR + '}' +
      'body.v .bar button{min-height:44px;padding:0 22px;border:1px solid #000;background:#fff;color:#000;font:15px ' + FB + ';cursor:pointer}}';
  }

  /* ── 재는 틀 ── */
  function meter() {
    var f, d;
    if (MT) {
      try { if (MT.f.parentNode && MT.f.contentWindow.document === MT.d && MT.d.getElementById('z')) return Promise.resolve(MT); } catch (e) { /* 다시 만듦 */ }
      if (MT.f.parentNode) MT.f.parentNode.removeChild(MT.f);
    }
    f = document.createElement('iframe'); f.setAttribute('aria-hidden', 'true'); f.tabIndex = -1;
    f.style.cssText = 'position:fixed;left:-10000px;top:0;width:820px;height:300px;border:0;visibility:hidden;pointer-events:none';
    document.body.appendChild(f);
    d = f.contentWindow.document; d.open();
    d.write('<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><style>' + css() + '</style></head><body><div id="z"></div></body></html>'); d.close();
    MT = { f: f, d: d, z: d.getElementById('z'), c: d.createElement('canvas').getContext('2d') };
    return load(d).then(function () { return MT; });
  }
  function hOf(el) { return el.getBoundingClientRect().height * 0.75; }
  function tw(t, z, f, it) { MT.c.font = (it ? 'italic ' : '') + '100px ' + f; return MT.c.measureText(t).width / 100 * z; }
  function put(h) { var e = MT.d.createElement('div'), x; e.innerHTML = h; x = e.firstChild; MT.z.appendChild(x); return x; }
  function wipe() { MT.z.textContent = ''; }

  /* ── 문항 ── */
  function srcOf(it, big, two) {   /* «2023년 9월 고1 33번 · 빈칸» — 큰 번호가 이미 그 번호면 출처에서는 뺌 */
    var s = one(it.src), no = one(it.no), t = one(G.LecOmrD.nm(it.ty));
    if (no && !/\d번$/.test(s)) s = s ? s + ' ' + no + '번' : no + '번';
    if (big && no && s.slice(-(no.length + 1)) === no + '번') s = s.slice(0, -(no.length + 1)).replace(/\s+$/, '');
    if (two) return (s ? '<i>' + esc(s) + '</i>' : '') + (t ? '<i>' + esc(t) + '</i>' : '');
    return [s, t].filter(function (x) { return x; }).join(' · ');
  }
  function colsOf(o, fs) {
    var m = 0, i, w;
    for (i = 0; i < o.length; i += 1) { w = tw(str(o[i]), fs, FE) + fs * 1.36 + 2; if (w > m) m = w; }
    return m <= (CW - 32) / 5 ? 5 : m <= (CW - 16) / 3 ? 3 : m <= (CW - 8) / 2 ? 2 : 1;
  }
  function lines(it, c) {   /* 쓰는 줄 */
    var i, h = '', n;
    if (it.ty === 'R11') return '<div class="wr np"><span>바른 꼴</span><u style="flex:2"></u><span>까닭</span><u style="flex:4"></u></div>';
    if (G.LecOmrD.geu(it.ty, c)) return '<div class="wr np"><span>근거</span><u></u></div>';
    if (it.ty === 'R24') {
      if (arr(c.b).length > 1) return '<div class="wr np"><span>(A)</span><u></u><span>(B)</span><u></u></div>';
      return '<div class="wr np"><span>관계</span><u></u></div>';
    }
    if (it.ty === 'R22') {
      n = arr(c.m).length || 5;
      for (i = 0; i < n && i < 5; i += 1) h += '<span>' + N(i) + '</span><u></u>';
      return '<div class="wr np">' + h + '</div>';
    }
    return '';
  }
  function safePass(c) {   /* 칸이 잘못 든 카드도 멈추지 않게 */
    var h = '', k, x, n = arr(c.s).length, o = {};
    for (k in c) o[k] = c[k];
    o.s = arr(c.s).map(str);
    if (c.blk) for (k in c.blk) { x = arr(c.blk[k]); if (!(x[0] >= 0 && x[1] < n && x[1] >= x[0])) o.blk = null; }
    c = o;
    try { h = G.LecOmrD.pass(c, {}); } catch (e) {
      h = arr(c.s).length ? '<div class="od" lang="en"><p class="od-p">' + arr(c.s).map(function (t) { return '<span class="od-s">' + esc(t) + '</span>'; }).join(' ') + '</p></div>' : '';
    }
    return h.replace(/class="od-(gv|sum)"/g, 'class="od-$1 np"').replace(/<\/b> <span class="od-bl"/g, '</b>&nbsp;<span class="od-bl"')
      .replace(/(<div class="od-fn">)([\s\S]*?)(<\/div>)/, function (m, a, t, z) { return a + t.split('&nbsp;&nbsp; ').map(function (x) { return '<span>' + x + '</span>'; }).join(' ') + z; });   /* (A) 와 빈칸 · 각주 하나가 줄에서 안 갈라지게 */
  }
  function nameOf(d) { return d.kind === 'new' ? (NEW[d.g] ? NEW[d.g] + ' ' : '') + '새 지문' : KIND[d.kind] || KIND.chk; }
  function askOf(it, c) {   /* 근거까지 쓰는 유형의 지시문 · 두 줄이 되면 «그 근거»로 줄임 */
    var D = G.LecOmrD, t = D.tx(it.ty, D.geu(it.ty, c) ? 'g' : 'w');
    return tw(t, 9.4, FB) > CW - 8 ? t.replace('그렇게 판단한 근거', '그 근거') : t;
  }
  function item(it, big, isNo, fs, lh) {
    var D = G.LecOmrD, c = it.q && typeof it.q === 'object' ? it.q : {}, p = arr(c.s).length ? safePass(c) : '', o = p ? arr(c.o).filter(function (x) { return one(x); }) : [], n;
    var h = '<div class="hd np"><b>' + esc(big) + '</b><span>' + esc(srcOf(it, isNo)) + '</span></div>' +
      '<div class="do np">' + esc(askOf(it, c)) + '</div>';
    if (one(c.st)) h += '<div class="st np">' + esc(arr(c.m).length === 5 ? str(c.st).replace(/\(a\)\s*[~～∼]\s*\(e\)/, '①~⑤') : c.st) + '</div>';   /* 지문의 표시가 ①~⑤ 이므로 물음도 같게 */
    if (p && D.nt(it.ty)) h += '<div class="st np">' + esc(D.nt(it.ty).replace('있어요', '있음')) + '</div>';
    if (!p) return '<div class="q">' + h + '<div class="st np">시험지를 보며 다시 푸시오.</div></div>';
    h += p.replace('class="od"', 'class="od" style="--od-fs:' + fs + 'pt;--od-lh:' + lh + '"');
    if (o.length) {
      n = colsOf(o, fs);
      h += '<div class="op" style="font-size:' + fs + 'pt;grid-template-columns:repeat(' + n + ',minmax(0,1fr))">' +
        o.map(function (t, i) { return '<div class="np"><b>' + (N(i) || i + 1) + '</b>' + esc(t) + '</div>'; }).join('') + '</div>';
    }
    return '<div class="q">' + h + lines(it, c) + '</div>';
  }

  /* ── 어휘: 뜻 셋의 자리 ── */
  function mix(st) {
    var out = [], vs = arr(st.vs), va = arr(st.va), i, v, a, j, k, t, h, x;
    if (vs.length && vs.length === va.length) {
      for (i = 0; i < vs.length; i += 1) if (vs[i] && one(vs[i][0])) out.push({ w: one(vs[i][0]), o: arr(vs[i][1]).map(one), a: +va[i] || 0 });
      return out;
    }
    v = arr(st.vo);
    for (i = 0; i < v.length; i += 1) {
      a = arr(v[i]); if (!one(a[0]) || !one(a[1])) continue;
      x = [one(a[1])];
      for (j = 2; j < a.length && x.length < 3; j += 1) if (one(a[j]) && x.indexOf(one(a[j])) < 0) x.push(one(a[j]));
      t = one(st.sid) + '|' + one(a[0]) + '|' + i; h = 7;
      for (j = 0; j < t.length; j += 1) h = (h * 131 + t.charCodeAt(j)) % 2147483647;
      for (j = x.length - 1; j > 0; j -= 1) { h = h * 16807 % 2147483647; k = Math.floor(h / 2147483647 * (j + 1)); t = x[j]; x[j] = x[k]; x[k] = t; }
      out.push({ w: one(a[0]), o: x, a: x.indexOf(one(a[1])) + 1 });
    }
    return out;
  }

  /* ── 흘려 담기 ── 덩이 = {el, h, g 앞 간격, keep 다음 것과 함께, sp 갈라도 됨} · 쪽 = 단 배열 · 단 = [{h, g, q}] */
  function cut(el, lim) {   /* el 을 lim(pt) 높이의 줄 끝에서 가름 → 앞 조각(나머지는 el 에 남음) · 못 가르면 null */
    var d = MT.d, top = el.getBoundingClientRect().top, max = top + lim / 0.75, w = d.createTreeWalker(el, 4, null, false), r = d.createRange(), n, b, lo, hi, m, np, f, x, ps, mid;
    while ((n = w.nextNode())) {
      if (!n.nodeValue) continue;
      r.selectNodeContents(n); b = r.getBoundingClientRect();
      if (b.bottom <= max + 0.2 || !b.height) continue;
      lo = 0; hi = n.nodeValue.length - 1;
      while (lo < hi) { m = (lo + hi) >> 1; r.setStart(n, m); r.setEnd(n, m + 1); b = r.getBoundingClientRect(); if (b.height && b.bottom > max + 0.2) hi = m; else lo = m + 1; }
      r = d.createRange(); r.setStart(el, 0); mid = true;
      np = n.parentNode.closest('.np');
      if (np && hOf(np) < lim * 0.8) {
        if (np.getBoundingClientRect().top <= top + 1) return null;
        r.setEndBefore(np); mid = false;
      } else {
        if (lo === 0) { x = n.parentNode.closest('.od-s'); if (x && x.textContent.indexOf(n.nodeValue) === 0) { r.setEndBefore(x); } else r.setEnd(n, 0); } else r.setEnd(n, lo);
      }
      if (!one(r.toString())) return null;
      f = r.extractContents(); x = el.cloneNode(false); x.appendChild(f);
      if (mid) { ps = x.querySelectorAll('.od-p,.od-b'); if (ps.length) ps[ps.length - 1].className += ' jl'; }
      return x;
    }
    return null;
  }
  function flow(bl, nc) {
    var P = [], pg = null, ci = 0, y = 0, i, b, h, need, x, guard = 0, rm, hh;
    function room() { return YB - (P.length > 1 ? Y2 : Y1); }
    function np() { pg = []; P.push(pg); pg.push([]); ci = 0; y = 0; }
    function nx() { if (pg && ci < nc - 1) { ci += 1; pg.push([]); y = 0; } else np(); }
    function add(html, g, h, q) { pg[ci].push({ h: html, g: y ? g : 0, q: q }); y += (y ? g : 0) + h; }
    np();
    for (i = 0; i < bl.length; i += 1) {
      b = bl[i]; h = b.h; need = h + (b.keep && bl[i + 1] ? bl[i + 1].g + Math.min(bl[i + 1].h, 60) : 0);
      if (y && y + b.g + need > room()) {
        rm = room() - y - b.g;
        /* 한 단을 넘는 문항: 왼쪽 단의 남은 자리와 오른쪽 단에 다 들면 여기서 시작, 아니면 새 쪽 */
        if (h > room() && b.sp) { if (!(ci < nc - 1 && rm > 170 && rm + room() > h + 24)) np(); } else nx();
      }
      if (h <= room() || !b.sp) { add(b.el.outerHTML, b.g, h, b.q); continue; }
      while (h > room() - y - (y ? b.g : 0) && guard < 400) {
        guard += 1;
        x = cut(b.el, room() - y - (y ? b.g : 0));
        if (!x) { if (y) { nx(); continue; } break; }
        MT.z.insertBefore(x, b.el); hh = hOf(x);
        add(x.outerHTML, b.g, hh, 0); nx(); h = hOf(b.el);
      }
      if (h > 0.5) add(b.el.outerHTML, b.g, h, 0);
    }
    while (P.length > 1 && !P[P.length - 1][0].length) P.pop();
    return P;
  }
  function blk(h, g, o) { var e = put(h); o = o || {}; return { el: e, h: hOf(e), g: g, keep: o.keep, sp: o.sp, q: o.q }; }
  /* 끝 단이 아닌 곳의 남는 자리는 문항 사이에 고르게(풀이를 적을 자리) */
  function spread(P, nc) {
    P.forEach(function (pg, pi) {
      pg.forEach(function (c, ci) {
        var s = 0, i, e, rm;
        if (pi === P.length - 1 && ci === pg.length - 1 || c.length < 2) return;
        for (i = 0; i < c.length; i += 1) if (!c[i].q) return;
        for (i = 0; i < c.length; i += 1) { e = put(c[i].h); s += hOf(e) + c[i].g; }
        rm = YB - (pi ? Y2 : Y1) - s;
        if (rm > 2) for (i = 1; i < c.length; i += 1) c[i].g += rm / c.length;
      });
    });
    return nc;
  }

  /* ── 쪽 그리기 ── */
  /* 머리와 바닥글 = class-paper.js 의 txt · fit · line · dots · head · foot 와 같은 값 */
  function txt(x, y, t, z, f, a, it) { return '<text x="' + n2(x) + '" y="' + n2(y) + '" font-family="' + (it ? 'Georgia,serif' : f) + '" font-size="' + n2(z) + '"' + (it ? ' font-style="italic"' : '') + (a ? ' text-anchor="' + a + '"' : '') + '>' + esc(t) + '</text>'; }
  function line(x1, y1, x2, y2, w) { return '<path d="M' + n2(x1) + ' ' + n2(y1) + 'L' + n2(x2) + ' ' + n2(y2) + '" stroke="#000" stroke-width="' + w + '"/>'; }
  function dots(x1, x2, y) { return '<path d="M' + n2(x1 + 0.3) + ' ' + n2(y) + 'H' + n2(x2) + '" stroke="#000" stroke-width=".6" stroke-dasharray="0 1.56" stroke-linecap="round"/>'; }
  function fit(x, y, t, z, f, room) {   /* 길면 너비만 14%까지, 그래도 넘치면 글자를 줄임 */
    var w = tw(t, z, f), k = w > room ? room / w : 1;
    if (k === 1) return txt(x, y, t, z, f);
    if (k < 0.86) { z = z * k / 0.86; k = 0.86; }
    return '<text transform="translate(' + n2(x) + ',' + n2(y) + ') scale(' + Math.round(k * 1e4) / 1e4 + ',1)" font-family="' + f + '" font-size="' + n2(z) + '">' + esc(t) + '</text>';
  }
  function head(o) {   /* o = {title, sub, cls, name, n} · 첫 줄 = 과제 이름(굵게) · 반 */
    var R = W - 39.996, C3 = (R - L - 36) / 3, X2 = L + C3 + 39, X3 = L + 2 * (C3 + 18) + 21, room = (o.st ? X2 : R) - 17.5 - L, b = one(o.sub), c = one(o.cls), wb = tw(b, 8.6, FB), h, w, n;
    if (c) c = (b ? ' · ' : '') + c;
    if (wb + tw(c, 8.6, FR) > room) { w = Math.max(room - tw(c, 8.6, FR), room * 0.6); h = fit(L, 34.5, b, 8.6, FB, w); wb = Math.min(wb, w); } else h = b ? txt(L, 34.5, b, 8.6, FB) : '';
    if (c) h += fit(L + wb, 34.5, c, 8.6, FR, Math.max(20, room - wb));
    w = (o.st ? X2 : R) - L - 14; n = 16.5;
    while (n > 11.5 && tw(o.title, n, FB) > w) n -= 0.25;
    h += fit(L, 55.5, o.title, n, FB, w);
    if (o.st) {
      h += txt(X2, 34.5, '이름', 7, FR) + dots(X2, L + 2 * C3 + 18, 57.5) + (one(o.st.name) ? fit(X2 + 4, 54, one(o.st.name), 10.4, FR, L + 2 * C3 + 18 - X2 - 8) : '');
      if (o.n) { n = String(o.n); w = tw(n, 34, FL); h += txt(R, 55.5, n, 34, FL, 'end') + line(R - w - 15, 57.5, R - w - 6.5, 31.5, 0.5) + txt(X3, 34.5, '맞은 수', 7, FR); }
    }
    return h + line(L, 70.1, R, 70.1, 0.5);
  }
  function foot(left, pg) {
    var FT = H - 21.39, R = W - 39.996, t = 'Excellence in English, HIS', w = tw(t, 7.4, 'Georgia,serif', 1);
    return fit(L, FT, left, 7, FR, 220) + txt(W / 2, FT, pg, 7.4, FR, 'middle') + txt(R, FT, t, 7.4, '', 'end', 1) +
      FISH.replace('<svg', '<svg x="' + n2(R - w - 18.2) + '" y="' + n2(FT - 6) + '" width="12.4" height="6.1"');
  }
  function draw(P, nc, o) {
    return P.map(function (pg, pi) {
      var y = pi ? Y2 : Y1, w = nc > 1 ? CW : FULL, h;
      h = '<svg class="fr" viewBox="0 0 ' + W + ' ' + H + '" xmlns="http://www.w3.org/2000/svg" fill="#000">' + (pi ? nc < 2 ? '' : line(L, 32, W - 40, 32, 0.5) : head(o)) +
        foot(o.foot, (pi + 1) + (P.length > 1 ? ' / ' + P.length : '')) + '</svg>';
      if (pg.length > 1) h += '<div class="vl" style="top:' + y + 'pt;height:' + n2(YB - y) + 'pt"></div>';
      pg.forEach(function (c, ci) {
        h += '<div class="co" style="left:' + n2(L + ci * (CW + GUT)) + 'pt;top:' + y + 'pt;width:' + n2(w) + 'pt">' +
          c.map(function (b) { return b.g ? '<div style="margin-top:' + n2(b.g) + 'pt">' + b.h + '</div>' : b.h; }).join('') + '</div>';
      });
      return '<div class="pg" data-k="' + o.k + '" data-n="' + (pi + 1) + '">' + h + '</div>';
    });
  }

  /* ── 학생 한 명 ── */
  function bigNo(kind, it, i) { return kind === 'err' && one(it.no) ? one(it.no) : String(i + 1); }
  function student(data, st) {
    var its = arr(st.it).filter(function (x) { return x && typeof x === 'object'; }), rest = arr(st.rest), vo = st.$v, best = null, least = 0, name = nameOf(data);
    SIZE.forEach(function (z) {
      var bl, P, f;
      if (best && (least < 2 || !its.length)) return;
      wipe();
      bl = its.map(function (it, i) { return blk(item(it, bigNo(data.kind, it, i), data.kind === 'err' && one(it.no), z[0], z[1]), GAP, { sp: 1, q: 1 }); });
      if (rest.length) bl.push(blk('<div class="q rs np"><b>시험지에서 다시 풀 번호</b>' + esc(restTx(rest)) + '</div>', GAP));
      vo.forEach(function (v, i) {
        if (!i) bl.push(blk('<div class="q vh np"><b>어휘</b><span>알맞은 뜻을 고르시오.</span><i><u></u>/ ' + vo.length + '</i></div>', GAP, { keep: 1 }));
        bl.push(blk('<div class="q vo np"><b>' + (i + 1) + '</b><em>' + esc(v.w) + '</em><span>' + v.o.map(function (t, j) { return '<i>' + (N(j) || '') + ' ' + esc(t) + '</i>'; }).join(' ') + '</span></div>', i ? 2.6 : 5));
      });
      P = flow(bl, 2);
      f = P.length * 2 - (P[P.length - 1].length < 2 ? 1 : 0);   /* 쓴 단의 수 */
      if (!best || f < least) { best = P; least = f; }
    });
    spread(best, 2);
    return draw(best, 2, { k: 's', title: name, sub: one(data.title), cls: one(st.cls), st: st, n: its.length, foot: name + ' · ' + [one(st.name), one(st.cls)].filter(function (x) { return x; }).join(' · ') });
  }
  function restTx(a) {
    var n = a.map(Number);
    return n.every(function (x) { return x > 0 && x === Math.floor(x); }) ? G.LecOmrD.nosTx(n) : a.map(one).join(', ');
  }

  /* ── 정답(선생님용) ── */
  function clip(t, z, room) {   /* 한 줄에 안 들면 앞뒤를 남기고 가운데를 줄임 */
    var lo = 0, hi, m, a;
    t = one(t);
    if (tw(t, z, FE) <= room) return t;
    hi = t.length;
    function mk(n) { return t.slice(0, Math.ceil(n * 0.6)).replace(/\s+\S*$/, '') + ' … ' + t.slice(t.length - Math.floor(n * 0.4)).replace(/^\S*\s+/, ''); }
    while (lo < hi) { m = (lo + hi + 1) >> 1; if (tw(mk(m), z, FE) <= room) lo = m; else hi = m - 1; }
    a = mk(lo);
    return tw(a, z, FE) <= room ? a : t.slice(0, 40) + ' …';
  }
  function why(it) {   /* 근거 한 줄(길면 가운데를 줄임) 또는 이어 주는 말(줄이지 않음 · 길면 두 줄) · 해설 */
    var c = it.q && typeof it.q === 'object' ? it.q : {}, s = arr(c.s), k = arr(c.k).filter(function (i) { return s[i] !== undefined; }), h = '', room = FULL - 20 - 40 - 92 - 4, t, a, f = c.f && typeof c.f === 'object' ? c.f : null, D = G.LecOmrD, see;
    function ln(b, i) { return '<p class="e"><small>' + b + '</small><u>' + esc(clip(s[i], 9, room - tw(b, 7.4, FR) - 7)) + '</u></p>'; }
    function also(a) { return a.length ? '(' + a.map(function (i) { return i + 1; }).sort(function (x, y) { return x - y; }).join(' · ') + '번째도 맞음)' : ''; }
    if (k.length && D.geu(it.ty, c)) {   /* 근거를 쓰는 유형: 으뜸 문장과 강한 다른 문장마다 보기 답 · 약한 문장은 번호만 */
      see = D.see(c).filter(function (i) { return k.indexOf(i) >= 0; });
      see.forEach(function (i, j) {
        h += ln((j ? '이 문장도 맞음 · ' : D.sn(it.ty, 'k') + ' · ') + (i + 1) + '번째 문장' + (j ? '' : also(k.filter(function (x) { return see.indexOf(x) < 0; }))), i);
        if (one(D.why(c, i))) h += '<p class="g"><small>보기 답</small>' + esc(one(D.why(c, i))) + '</p>';
      });
    } else if (k.length) {
      h += ln((k[0] + 1) + '번째 문장' + also(k.slice(1)), k[0]);
    } else {
      a = [];
      if (c.cw && arr(c.gv).length) { t = arr(c.gv).join(' '); arr(c.cw).forEach(function (p) { if (p) a.push(t.slice(p[0], p[1])); }); }
      if (c.cl && c.blk) ['A', 'B', 'C'].forEach(function (b) { var p = c.cl[b], x = c.blk[b]; if (p && x && s[x[0]] !== undefined) a.push('(' + b + ') ' + str(s[x[0]]).slice(p[0], p[1])); });
      a = a.filter(function (x) { return one(x); });
      if (a.length) h += '<p class="e"><small>이어 주는 말</small><u>' + esc(one(a.join(' · '))) + '</u></p>';
    }
    if (f && (one(f.r) || one(f.p))) h += '<p>' + (one(f.r) ? '바른 꼴 <b style="font:700 9pt/1.3 ' + FE + '">' + esc(one(f.r)) + '</b>' : '') + (one(f.r) && one(f.p) ? ' · ' : '') + (one(f.p) ? '까닭 ' + esc(one(f.p)) : '') + '</p>';
    if (one(c.e)) h += '<p>' + esc(one(c.e)) + '</p>';
    return h;
  }
  function ansOf(it) { return G.LecOmrD.ansTx(arr(it.a).map(Number)) || '–'; }
  function keyPages(data, sts) {
    var bl = [], all = 0, map = {}, list = [], name = nameOf(data), share, err = data.kind === 'err';
    wipe();
    function vocab(st) {
      return '<b>어휘</b>' + st.$v.map(function (v, i) { return '<span>' + (i + 1) + ' ' + (N(v.a - 1) || '–') + ' ' + esc(v.o[v.a - 1] || '') + '</span>'; }).join(' ');
    }
    function row(it, no, who) {
      return '<div class="f an np">' + (no ? '<b>' + esc(no) + '</b>' : '') + '<strong>' + ansOf(it) + '</strong><span>' + srcOf(it, err && no === one(it.no), 1) + '</span><div>' + why(it) + (who ? '<p class="w">' + esc(who) + '</p>' : '') + '</div></div>';
    }
    sts.forEach(function (st) {
      arr(st.it).forEach(function (it, i) {
        var k;
        if (!it || typeof it !== 'object') return;
        k = [it.ty, one(it.src), one(it.no), arr(it.a).join(), it.q && arr(it.q.s)[0]].join('|');
        all += 1;
        if (!Object.prototype.hasOwnProperty.call(map, k)) { map[k] = { it: it, who: [], no: bigNo(data.kind, it, i) }; list.push(map[k]); }
        map[k].who.push([one(st.name), bigNo(data.kind, it, i)]);
      });
    });
    share = list.length + sts.length * 0.6 < all;   /* 겹치는 문항이 많으면 학생마다 번호와 답만, 근거와 해설은 문항마다 한 번 */
    sts.forEach(function (st) {
      var its = arr(st.it).filter(function (x) { return x && typeof x === 'object'; }), a = [], rest = arr(st.rest).length ? '<b>시험지에서 다시 풀 번호</b>' + esc(restTx(arr(st.rest))) : '';
      if (share) {   /* 한 학생 한 칸 */
        a.push('<div class="f va sn np"><em>' + esc(one(st.name)) + '<i>' + esc(one(st.cls)) + '</i></em><div>' +
          (its.length ? '<p class="k"><b>정답</b>' + its.map(function (it, i) { return '<span>' + esc(bigNo(data.kind, it, i)) + ' ' + ansOf(it) + '</span>'; }).join(' ') + '</p>' : '') +
          (rest ? '<p>' + rest + '</p>' : '') + (st.$v.length ? '<p class="k">' + vocab(st) + '</p>' : '') + '</div></div>');
      } else {
        a.push('<div class="f nm np">' + esc(one(st.name)) + '<span>' + esc(one(st.cls)) + '</span></div>');
        its.forEach(function (it, i) { a.push(row(it, bigNo(data.kind, it, i))); });
        if (rest) a.push('<div class="f va np">' + rest + '</div>');
        if (st.$v.length) a.push('<div class="f va k np">' + vocab(st) + '</div>');
      }
      a.forEach(function (h, i) { bl.push(blk(h, i || share ? 3.6 : 13, { keep: !i && !share })); });
    });
    if (share) {
      if (err) list.sort(function (a, b) { return +a.no - +b.no || 0; });
      bl.push(blk('<div class="f nm np">문항마다 근거와 해설</div>', 16, { keep: 1 }));
      list.forEach(function (x) { bl.push(blk(row(x.it, err ? x.no : '', x.who.map(function (p) { return err ? p[0] : p[0] + ' ' + p[1] + '번'; }).join(' · ')), 3.6)); });
    }
    return draw(flow(bl, 1), 1, { k: 'a', title: '정답(선생님용)', sub: name + (one(data.title) ? ' · ' + one(data.title) : ''), foot: '정답(선생님용) · ' + name });
  }

  /* ── 한 벌 ── */
  function html(data) {
    return ready().then(meter).then(function () {
      var sts, pg = [], tt;
      data = data && typeof data === 'object' ? data : {};
      sts = arr(data.items).filter(function (s) { return s && typeof s === 'object'; }).filter(function (s) {
        s = s || {}; return arr(s.it).length || arr(s.rest).length || arr(s.vo).length;
      }).map(function (s) { return { sid: s.sid, name: s.name, cls: s.cls, it: s.it, rest: s.rest, $v: mix(s) }; });
      if (!sts.length) return { html: '', pages: 0, n: 0, title: '' };
      sts.forEach(function (s) { pg = pg.concat(student(data, s)); });
      pg = pg.concat(keyPages(data, sts));
      wipe();
      tt = nameOf(data) + (one(data.title) ? ' · ' + one(data.title) : '');
      return { pages: pg.length, n: sts.length, title: tt,
        html: '<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=820"><title>' + esc(tt) + '</title><style>' + css() + '</style></head><body class="v">' +
          '<div class="bar"><span>' + esc(tt) + ' · ' + pg.length + '쪽</span><button type="button" onclick="print()">인쇄</button></div>' + pg.join('') + '</body></html>' };
    });
  }
  function say(w, t) {
    try { w.document.open(); w.document.write('<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"></head><body style="font:16px sans-serif;padding:24px;color:#000">' + t + '</body></html>'); w.document.close(); } catch (e) { /* 창 글만 */ }
  }
  function sheet(data, opt) {
    var o = opt || {}, w = o.win || null, f = null;
    if (!w) { try { w = window.open('', '_blank'); } catch (e) { w = null; } }
    if (w && !w.closed) say(w, '종이를 만드는 중이에요.');
    function no(why, t) { if (w && !w.closed && !f) say(w, t); if (o.toast) o.toast(t, true); return { ok: false, why: why }; }
    return html(data).then(function (r) {
      var d;
      if (!r.pages) return no('none', '뽑을 문항이 없어요.');
      if (!w || w.closed) {   /* 새 창이 막혔으면 숨은 틀에서 */
        f = document.createElement('iframe'); f.setAttribute('aria-hidden', 'true'); f.tabIndex = -1;
        f.style.cssText = 'position:fixed;right:0;bottom:0;width:0;height:0;border:0'; document.body.appendChild(f); w = f.contentWindow;
      }
      d = w.document; d.open(); d.write(r.html); d.close();
      try { d.title = r.title; w.focus(); } catch (e) { /* 창 이름만 */ }
      return load(d).then(function () { return new Promise(function (ok) { setTimeout(ok, 60); }); }).then(function () {
        if (o.print !== false) {
          try { w.focus(); w.print(); } catch (e) { if (o.toast) o.toast('인쇄 창을 열지 못했어요. 다시 눌러 주세요.', true); }
        }
        if (f) setTimeout(function () { if (f.parentNode) f.parentNode.removeChild(f); }, 60000);
        return { ok: true, pages: r.pages, n: r.n };
      });
    }).then(null, function () { return no('fail', '종이를 만들지 못했어요. 다시 눌러 주세요.'); });
  }

  /* 새 지문 시험지: d = {kind: 'new', g: 묶음 글자, st: lec_omr_new 의 st} · 나머지는 sheet 와 같음 */
  function open(d, opt) {
    d = d && typeof d === 'object' ? d : {};
    return sheet({ kind: d.kind || 'new', g: d.g, title: d.title, items: d.items || (d.st && !d.st.length && d.st.it ? [d.st] : d.st) }, opt || d);
  }

  G.LecOmrP = { sheet: sheet, html: html, open: open };
}(window));
