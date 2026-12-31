/* 히즈클래스 · OMR 채점의 바탕 부품 (12-30 · OM1)
   학생 화면(class-omr.js) · 선생님 화면(class-omr-t.js) · 종이(class-omr-p.js)가 함께 씀 · ES5 · window.LecOmrD
   유형 이름과 지시문은 이 파일 한 곳에만 둔다.

   LecOmrD.nm(ty)            유형 이름 «빈칸»            LecOmrD.g(ty)  묶음 글자 l c i f g d · LecOmrD.G 묶음 이름 · LecOmrD.GO 묶음 차례
   LecOmrD.tx(ty, 'w'|'a')   지시문 — w 종이 · a 앱 · 'g' 종이에서 근거까지 쓰게 할 때(근거 쓰기가 없는 유형은 w 와 같음) · 'y' 앱에서 근거를 물을 때
   LecOmrD.steps(ty, card)   오답의 처음 걸음 ['r','k'] = 답을 다시 고르고 한 곳을 더 누름 · card 가 없으면 ['r'] · 어법 ['r','f','p'] · 이름 = LecOmrD.sn(ty, 걸음)
        r 다시 고르기(어법에서는 틀린 곳) · k 근거 문장 · b 첫 단락에서 이어 주는 말 · w 주어진 문장에서 이어 주는 말 · f 바른 꼴 · p 까닭
        그 뒤의 걸음(어휘 둘 → 문장 뜻 → 근거 쓰기)은 서버의 답(fx.nx)을 보고 학생 화면이 이어 감
   LecOmrD.gw(card, 말)      지문의 어휘 하나 → [기본꼴, 뜻, 셈에 넣는지] · 없으면 null       LecOmrD.gk(card)  핵심 문장에 든 어휘(기본꼴)의 모음
   LecOmrD.kl(ty, card)      칠한 문장이 무엇인지 한마디
   LecOmrD.wy('s3')          막힌 곳의 이름 → {c 's', a '구문', d 한 줄 뜻, b '수식어 놓침'} · 갈래만 알면 b 는 '' · LecOmrD.WO 갈래의 차례 · LecOmrD.wyx('s') 그 갈래의 세부들
   LecOmrD.pass(card, o)     지문 HTML. o 는 모두 없어도 됨
        o.tap 's' 문장 · 'b' 단락 · 'w' 주어진 문장의 말 · 'm' 밑줄 다섯 을 누르는 자리로(role=button)
              눌린 자리 읽기: data-s 문장 번호 · data-b 단락 글자 · data-w "시작,끝" · data-m 1~5
        o.g   [기본꼴] 이면 지문의 어휘를 하나씩 누르는 자리로(data-g) · 이미 누른 것은 칠함(다시 고르는 동안에만)
        o.tb  순서: 이 단락의 첫 문장만 말마다 누르는 자리로(o.tap 'w' 와 함께)
        o.k   [문장 번호] 근거 밑줄 · o.me 칠할 문장 번호(-1 = 주어진 문장)      o.no  [문장 번호] 잘못 누른 문장
        o.vw  굵게 보일 말(하나 또는 여럿) · o.vi 그 말을 찾을 문장
        o.c   true 면 순서 · 넣기의 이어 주는 말에 동그라미
        o.nb  [단락 글자] 잘못 누른 단락     o.yb 맞게 누른 단락 글자
        o.a   정답 번호 하나(다시 고른 뒤): 빈칸은 채우고, 순서는 맞는 차례로, 넣기는 그 자리에, 어법은 바른 꼴로, 무관은 그 문장에 표시
        o.p   고른 번호(어법 · 어휘에서 틀리게 고른 밑줄 표시)
        o.ty  종이 없는 시험의 유형: 빈칸이 답 자리인 유형에서만 빈칸을 채움(내용 일치의 지문에 든 빈칸은 그대로) · 장문은 문단을 나눠 보임
        card.ko 우리말 줄 · card.tb {head:[…], rows:[[…]]} 표(head 가 비면 줄마다 첫 칸이 이름) 는 있으면 저절로 그림 · card.s 가 비어도 됨
   LecOmrD.sc(card)          듣기 대본 [[화자, 글], …] 의 HTML · 없으면 ''
   LecOmrD.even(바탕)        바탕 안의 지문(.od)을 양쪽 정렬로 고르게(화면에 넣은 바로 뒤에 부름 · 폭이 바뀌면 스스로 다시 · 종이는 부르지 않음)
   LecOmrD.geu(ty, card)     고른 근거를 쓰는 문항인지(주장 · 함축 · 요지 · 주제 · 제목 · 빈칸 · 요약문 · 장문 제목 가운데 지문 카드가 있는 것)
   LecOmrD.see(card)         밑줄로 보여 줄 문장 번호: 으뜸 + 강한 다른 문장. card.k 의 나머지는 눌러도 맞지만 먼저 보여 주지 않음
   LecOmrD.why(card, n)      문장 n 의 보기 답 한 줄(card.w · card.kw) · 없으면 ''
   LecOmrD.nt(ty)            지문에 붙는 알림 한 줄(장문 제목: 42번의 틀린 어휘) · 없으면 ''
   LecOmrD.hit(ty, card, 걸음, 값, 단락)  눌러 맞았는지 · 값 = 문장 번호 | "시작,끝" · 단락 = 순서에서 고른 첫 단락
   LecOmrD.opts(card)        보기 다섯의 HTML 배열 · 보기가 없는 유형은 null(①~⑤ 단추만)
   LecOmrD.ansTx(a)          [3] → «③» · [2,4] → «② · ④» · 다섯이면 «모두 맞음»
   LecOmrD.parse(글, 방법)    정답 글 읽기 → {no1, a:['3','2,4','-',''], how:'pair'|'seq'|'row', amb, bad:[못 읽은 말]}
   LecOmrD.nosTx([18,…,45])  «18~45» · LecOmrD.nosOf('20~24, 29~41') → 배열(못 읽으면 null)
   LecOmrD.clock(초) 32:10 · LecOmrD.mins(초) 77 · LecOmrD.grade(점수) 1~9 · LecOmrD.esc(글) · LecOmrD.N = ['①',…]
   LecOmrD.css               지문의 바탕 꼴(부르는 쪽이 자기 <style> 앞에 붙임). 색은 --od-… 변수로 바꿈 */
(function (w) {
  'use strict';
  var N = ['①', '②', '③', '④', '⑤'];
  var G = { l: '듣기', c: '글의 중심', i: '뜻 미루어 알기', f: '글의 흐름', g: '어법과 어휘', d: '사실 찾기' };
  var GO = ['l', 'c', 'i', 'f', 'g', 'd'];
  var MW = '글의 요지가 담긴 문장에 밑줄을 그으시오.', MA = '글의 요지가 담긴 문장을 누르세요.';
  var VW = '문맥의 단서가 되는 말에 밑줄을 그으시오.', VA = '문맥의 단서가 되는 문장을 누르세요.';
  var BW = '빈칸의 단서가 되는 문장에 밑줄을 그으시오.', BA = '빈칸의 단서가 되는 문장을 누르세요.';
  var CW = '앞뒤를 이어 주는 말에 동그라미를 치시오.';
  var DW = '답의 근거가 되는 곳에 밑줄을 그으시오.', DA = '답의 근거가 되는 곳을 찾아보세요.';
  /* 이름 · 묶음 · 첫 걸음(k 문장 · b 단락 · w 이어 주는 말 · g 어법 · 빈 글자 = 카드 없는 유형) · 종이 말 · 앱 말 */
  var TY = {
    R01: ['목적', 'c', 'k', '글을 쓴 까닭이 담긴 문장에 밑줄을 그으시오.', '글을 쓴 까닭이 담긴 문장을 누르세요.'],
    R02: ['심경', 'i', 'k', '마음이 드러난 문장에 밑줄을 그으시오.', '마음이 드러난 문장을 누르세요.'],
    R03: ['주장', 'c', 'k', MW, MA],
    R04: ['함축 의미', 'i', 'k', '밑줄 친 말과 뜻이 같은 문장에 밑줄을 그으시오.', '밑줄 친 말과 뜻이 같은 문장을 누르세요.'],
    R05: ['요지', 'c', 'k', MW, MA],
    R06: ['주제', 'c', 'k', MW, MA],
    R07: ['제목', 'c', 'k', MW, MA],
    R08: ['도표', 'd', 'k', DW, '도표와 다른 문장을 누르세요.'],
    R09: ['내용 일치', 'd', 'k', DW, '보기와 다른 내용이 든 문장을 누르세요.'],
    R10: ['안내문', 'd', 'k', DW, '답의 근거가 되는 곳을 누르세요.'],
    R11: ['어법', 'g', 'g', '틀린 곳을 바르게 고치고 까닭을 쓰시오.', '틀린 곳을 누르세요.'],
    R12: ['어휘', 'g', 'k', VW, VA],
    R13: ['빈칸', 'i', 'k', BW, BA],
    R14: ['빈칸', 'i', 'k', BW, BA],
    R15: ['무관한 문장', 'f', 'k', MW, MA],
    R16: ['글의 순서', 'f', 'b', CW, '첫 문장에서 앞의 글을 이어받는 말을 누르세요.'],
    R17: ['문장 넣기', 'f', 'w', CW, '주어진 문장에서 앞뒤를 이어 주는 말을 누르세요.'],
    R18: ['요약문', 'c', 'k', '요약문 빈칸과 짝이 되는 문장에 밑줄을 그으시오.', '요약문 빈칸과 짝이 되는 문장을 누르세요.'],
    R19: ['장문 제목', 'c', 'k', MW, MA],
    R20: ['장문 어휘', 'g', 'k', VW, VA],
    R21: ['장문 순서', 'f', 'b', CW, '첫 문장에서 앞의 글을 이어받는 말을 누르세요.'],
    R22: ['지칭', 'i', '', '가리키는 사람의 이름을 밑줄 위에 쓰시오.', '밑줄마다 누구인지 적어 보세요.'],
    R23: ['장문 내용 일치', 'd', 'k', DW, '보기와 다른 내용이 든 문장을 누르세요.'],
    R24: ['이음말', 'i', 'k', '앞뒤 문장의 관계를 쓰시오.', '빈칸 앞뒤의 관계를 정해 주는 문장을 누르세요.'],
    /* 종이 없는 시험(영어능력평가)의 어휘와 문법 = 답만 다시 고름 */
    V01: ['유의어', 'g', '', DW, DA],
    V02: ['반의어', 'g', '', DW, DA],
    V03: ['어휘 빈칸', 'g', '', DW, DA],
    V04: ['영영 풀이', 'g', '', DW, DA],
    G01: ['영작', 'g', '', DW, DA],
    G02: ['문법 빈칸', 'g', '', DW, DA],
    G03: ['어법', 'g', '', DW, DA],
    G04: ['틀린 문장', 'g', '', DW, DA]
  };
  var TT = /^(?:[VG]|L1[89])/;   /* 종이 없는 시험에만 있는 유형 = 선생님이 유형을 고르는 자리에는 안 나옴 */
  var LN = ['목적', '의견', '요지', '그림', '할 일 · 부탁', '금액 · 시각', '이유', '언급', '내용 불일치', '표', '짧은 응답', '긴 응답', '상황에 맞는 말', '주제', '세부 내용', '관계 · 장소', '심정 · 의도', '어색한 대화', '낱말 소리'];
  /* 근거 쓰기: 첫 걸음 이름 · 종이 지시문 · 앱의 물음. «그 근거»라고만 쓰면 글쓴이가 든 근거로 읽힐 수 있어 «그렇게 판단한 근거» */
  var YW = ' 밑줄을 긋고, 그렇게 판단한 근거를 쓰시오.';
  var YM = ['요지', '글의 요지에' + YW, '칠한 문장이 요지인 근거를 쓰세요.'];
  var YB = ['단서', '빈칸의 단서에' + YW, '칠한 문장이 단서인 근거를 쓰세요.'];
  var YT = {
    R03: YM, R05: YM, R06: YM, R07: YM, R19: YM, R13: YB, R14: YB,
    R04: ['같은 뜻', '밑줄 친 말과 뜻이 같은 문장에' + YW, '칠한 문장이 밑줄 친 말과 같은 뜻인 근거를 쓰세요.'],
    R18: ['짝 문장', '요약문 빈칸과 짝이 되는 문장에' + YW, '칠한 문장이 요약문 빈칸의 짝인 근거를 쓰세요.']
  };
  var SN = { k: '근거', y: '근거 쓰기', b: '이어질 단락', w: '이어 주는 말', v: '어휘', r: '다시 고르기', f: '바른 꼴', p: '까닭' };
  (function () {
    var i, c;
    for (i = 0; i < LN.length; i += 1) {
      c = 'L' + (i < 9 ? '0' : '') + (i + 1);
      TY[c] = ['듣기 · ' + LN[i], 'l', '', '답이 되는 말을 받아 적으시오.', '그 문항만 다시 듣고 고르세요.'];
    }
  }());
  var T0 = ['', '', '', DW, DA];
  function row(ty) { return TY[String(ty == null ? '' : ty)] || T0; }
  function esc(s) {
    return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#39;');
  }
  function has(a, v) { return !!a && a.indexOf(v) >= 0; }

  /* ── 근거 쓰기 ── */
  function geu(ty, c) { return !!(YT[ty] && c && c.w && c.k && c.k.length && c.s && c.s.length); }
  function see(c) { return c && c.k ? c.k.slice(0, 1 + (c.kw || []).length) : []; }
  function why(c, n) {
    var i = c && c.k ? c.k.indexOf(+n) : -1;
    return i < 0 ? '' : i ? (c.kw || [])[i - 1] || '' : c.w || '';
  }
  function tx(ty, k) {
    if (k === 'y') return YT[ty] ? YT[ty][2] : '';
    if (k === 'g' && YT[ty]) return YT[ty][1];
    return row(ty)[k === 'w' || k === 'g' ? 3 : 4];
  }

  /* ── 걸음 ── */
  function steps(ty, c) {
    var f = row(ty)[2];
    if (!c || !c.s || !c.s.length) return ['r'];
    if (f === 'g') return c.f && c.f.r === undefined ? ['r'] : ['r', 'f', 'p'];
    return (f === 'b' ? c.blk && c.cl : f === 'w' ? c.cw && c.cw.length && c.gv : f === 'k' && c.k && c.k.length) ? ['r', f] : ['r'];
  }
  function sn(ty, s) { return s === 'r' && row(ty)[2] === 'g' ? '틀린 곳' : s === 'k' && YT[ty] ? YT[ty][0] : SN[s] || ''; }

  /* 칠한 문장(card.kn)이 무엇인지 한마디 */
  var KY = '칠한 문장이 요지예요.', KD = '칠한 문장이 단서예요.', KG = '칠한 문장이 답의 근거예요.';
  var KL = {
    R01: '칠한 문장에 글을 쓴 목적이 있어요.', R02: '칠한 문장에 심경이 드러나요.', R03: '칠한 문장이 글쓴이의 주장이에요.', R04: '칠한 문장이 밑줄 친 말과 같은 뜻이에요.',
    R05: KY, R06: KY, R07: KY, R08: KG, R09: KG, R10: KG, R12: KD, R13: KD, R14: KD, R15: KY, R18: '칠한 문장이 요약문 빈칸의 짝이에요.', R19: KY, R20: KD, R23: KG, R24: KD
  };
  function kl(ty, c) { return see(c).indexOf(c.kn) >= 0 && KL[ty] || '칠한 문장에 나온 어휘예요.'; }

  /* ── 막힌 곳(틀린 원인) ── 갈래 여섯 · 세부 스물. 문항마다 하나 = 먼저 막힌 곳. 서버(lec__omr_why)가 's3' 이나 's'(세부를 모름)로 줌 */
  var WO = ['v', 's', 'l', 'o', 't', 'm'];
  var WY = {
    v: ['어휘', '뜻을 모른다', '모르는 어휘 5개 이상', '핵심 어휘 모름', '혼동 어휘', '다의어'],
    s: ['구문', '어휘는 아는데 해석이 안 된다', '주어 · 동사 놓침', '목적어 · 보어 놓침', '수식어 놓침', '절 연결 놓침'],
    l: ['논리', '해석은 되는데 무슨 말인지 모른다', '요지 놓침', '전개 구조 놓침', '속뜻 놓침'],
    o: ['보기', '글은 이해했는데 보기에서 틀린다', '어휘만 같은 말', '일부만 맞는 말', '글과 반대인 말', '글에 없는 말'],
    t: ['시간', '풀 줄 아는데 시간이 모자란다', '한 문항에 오래 씀', '전체가 느림'],
    m: ['실수', '풀 줄 아는데 잘못 고른다', '맞은 답을 고침', '답을 밀려 적음', '서둘러 고름']
  };
  function wy(k) { var r = WY[String(k || '').charAt(0)], n = +String(k || '').charAt(1); return r ? { c: String(k).charAt(0), a: r[0], d: r[1], b: n && r[n + 1] || '' } : null; }
  function wyx(c) { return (WY[c] || []).slice(2); }

  /* ── 지문의 어휘 ── card.gl {'기본꼴|꼴|꼴': '뜻'} · 뜻 앞의 온점 = 셈에 넣지 않음(이름 · 기능어 · 각주에 뜻이 나온 말) */
  var WD = /<[^>]*>|&(?:#39|quot|amp|lt|gt|nbsp);|[A-Za-z\u00C0-\u024F\u1E00-\u1EFF]+(?:(?:&#39;|\u2019|-)[A-Za-z\u00C0-\u024F\u1E00-\u1EFF]+)*/g;
  var GC = null, GM = null;
  function glo(c) {
    var k, a, t, n, i, m;
    if (!c || !c.gl) return null;
    if (GC === c.gl) return GM;
    m = {};
    for (k in c.gl) if (Object.prototype.hasOwnProperty.call(c.gl, k)) {
      a = k.split('|'); t = String(c.gl[k]); n = t.charAt(0) !== '.';
      if (!n) t = t.slice(1) || '이름';
      for (i = 0; i < a.length; i += 1) m['$' + a[i]] = [a[0], t, n];
    }
    GC = c.gl; GM = m;
    return m;
  }
  function gw(c, x) { var m = glo(c); return m && m['$' + String(x).replace(/&#39;|\u2019/g, "'").toLowerCase()] || null; }
  function gk(c) {   /* 핵심 문장(뜻을 묻는 문장 · 요지 문장)에 든 어휘 */
    var a = see(c), o = {}, i, m, g;
    if (!glo(c)) return o;
    if (c.kn != null && a.indexOf(c.kn) < 0) a = a.concat([c.kn]);
    for (i = 0; i < a.length; i += 1) {
      m = esc(a[i] < 0 ? (c.gv || []).join(' ') : c.s[a[i]]).match(WD) || [];
      m.forEach(function (x) { g = gw(c, x); if (g && g[2]) o[g[0]] = 1; });
    }
    return o;
  }
  /* 문장의 HTML 에서 뜻이 있는 말마다 누르는 자리로 · 단락 글자와 번호, 어법의 밑줄 다섯은 그대로 둠 */
  function gloss(h, c, on, tm) {
    var sk = 0, re = tm ? /class="od-[lnm]/ : /class="od-[ln]/;
    return h.replace(WD, function (x) {
      var g;
      if (x.charAt(0) === '<') {
        if (sk) { if (/^<\//.test(x)) sk -= 1; else if (!/^<br/.test(x)) sk += 1; } else if (re.test(x)) sk = 1;
        return x;
      }
      if (sk || x.charAt(0) === '&') return x;
      g = gw(c, x);
      return g ? '<span class="od-g' + (has(on, g[0]) ? ' on' : '') + '" data-g="' + esc(g[0]) + '">' + x + '</span>' : x;
    });
  }

  /* ── 지문 그리기 ── */
  function btn(on, kind, v) { return on ? ' role="button" tabindex="0" data-' + kind + '="' + esc(v) + '"' : ''; }
  /* 두 빈칸의 보기 «말 …… 말» 을 둘로 */
  function two(t) {
    var a = String(t || '').split(/\s*(?:[…·‥]+|\.{2,}|\s[-–—\/]\s)\s*/);
    a = a.filter(function (x) { return x !== ''; });
    return a.length === 2 ? a : null;
  }
  function blanks(t, o, c, add) {
    var re = /____+(?:\(([AB])\))?/g, m, a, x, y = !o.ty || /^(?:R1[348]|R24|V03|G0[12]|L)/.test(o.ty);
    while ((m = re.exec(t))) {
      a = y && o.a && c.o && c.o[o.a - 1] ? c.o[o.a - 1] : '';
      x = '';
      if (a) x = m[1] ? (two(a) || [])[m[1] === 'A' ? 0 : 1] || '' : a;
      add(m.index, m.index + m[0].length,
        (m[1] ? '<b class="od-l">(' + m[1] + ')</b> ' : '') + (x ? '<span class="od-bl on">' + esc(x) + '</span>' : '<span class="od-bl">&nbsp;</span>'));
    }
  }
  /* 문장 하나. cut = [시작, 끝, 넣을 HTML] 또는 [시작, 끝, 앞, 뒤] */
  function weave(t, cut, v) {   /* v = 굵게 보일 자리들(묻는 어휘) · 다른 표시 안에 들어 있어도 됨 */
    var h = '', at = 0, i, x;
    function e(a, z) {
      var r = '', p = a, j;
      for (j = 0; v && j < v.length; j += 1) if (v[j][0] >= p && v[j][1] <= z) { r += esc(t.slice(p, v[j][0])) + '<b class="od-v">' + esc(t.slice(v[j][0], v[j][1])) + '</b>'; p = v[j][1]; }
      return r + esc(t.slice(p, z));
    }
    cut.sort(function (a, b) { return a[0] - b[0] || b[1] - a[1]; });
    for (i = 0; i < cut.length; i += 1) {
      x = cut[i];
      if (x[0] < at || x[1] > t.length || x[1] <= x[0]) continue;
      h += e(at, x[0]) + (x.length > 3 ? x[2] + e(x[0], x[1]) + x[3] : x[2]);
      at = x[1];
    }
    return h + e(at, t.length);
  }
  function first(c, i) {   /* 순서: 그 문장이 단락의 첫 문장이면 단락 글자 */
    var k;
    if (c.blk) for (k in c.blk) if (c.blk[k] && c.blk[k][0] === i) return k;
    return '';
  }
  /* 글 속의 줄 바꿈 = 편지의 첫인사 · 맺음말 · 안내문의 줄. 문장 끝의 것은 누르는 자리 밖에 둠 */
  function sent(c, i, o) {
    var t = String(c.s[i]), cut = [], k, cls = 'od-s', on = o.tap === 's', b, x, z = /\n\s*$/.test(t) ? '<br>' : '';
    if (z) t = t.replace(/\s+$/, '');
    function rep(a, z, h) { cut.push([a, z, h]); }
    blanks(t, o, c, rep);
    if (c.ul && c.ul[0] === i) cut.push([c.ul[1], c.ul[2], '<u class="od-u">', '</u>']);
    if (c.m) {
      for (k = 0; k < c.m.length; k += 1) {
        if (!c.m[k] || c.m[k][0] !== i) continue;
        x = o.a === k + 1 ? ' on' : o.p === k + 1 && o.a ? ' no' : '';
        cut.push([c.m[k][1], c.m[k][2], '<span class="od-m' + x + '"' + btn(o.tap === 'm', 'm', k + 1) + '><b>' + N[k] + '</b><u>',
          '</u></span>' + (o.a === k + 1 && c.f && c.f.r ? ' <span class="od-fx">' + esc(c.f.r) + '</span>' : '')]);
      }
    }
    if (o.c && c.cl && (b = first(c, i)) && c.cl[b]) cut.push([c.cl[b][0], c.cl[b][1], '<em class="od-c">', '</em>']);
    if (has(o.k, i)) cls += ' k';
    if (o.me === i) cls += ' me';
    if (has(o.no, i)) cls += ' no';
    k = c.n5 ? c.n5.indexOf(i) : -1;
    if (k >= 0 && o.a === k + 1) cls += ' x';
    x = o.tap === 'w' && o.tb && first(c, i) === o.tb ? words(t, o) : weave(t, cut, bold(o, i));
    x = x.replace(/[ \t]*\n\s*/g, '<br>');
    if (o.g) x = gloss(x, c, o.g, o.tap === 'm');
    return '<span class="' + cls + '" data-i="' + i + '"' + btn(on, 's', i) + '>' + (k >= 0 ? '<b class="od-n">' + N[k] + '</b> ' : '') + x + '</span>' + z;
  }
  function run(c, a, z, o) {
    var h = [], i;
    for (i = a; i <= z; i += 1) h.push(sent(c, i, o));
    return h.join(' ');
  }
  function words(t, o) {   /* 말마다 누르는 자리 */
    var re = /\S+/g, h = [], m, v;
    while ((m = re.exec(t))) { v = m.index + ',' + (m.index + m[0].length); h.push('<span class="od-w' + (o.nw && has(o.nw, v) ? ' no' : '') + (o.mw === v ? ' me' : '') + '"' + btn(!o.dn, 'w', v) + '>' + esc(m[0]) + '</span>'); }
    return h.join(' ');
  }
  /* 주어진 문장(넣기) · 주어진 글(순서) */
  function given(c, o) {
    var t = c.gv.join(' '), cut = [], i, h;
    if (o.tap === 'w' && !o.tb) return words(t, o);
    if (o.c && c.cw) for (i = 0; i < c.cw.length; i += 1) cut.push([c.cw[i][0], c.cw[i][1], '<em class="od-c">', '</em>']);
    h = weave(t, cut, bold(o, -1));
    if (o.g) h = gloss(h, c, o.g);
    return o.me === -1 ? '<span class="od-s k me">' + h + '</span>' : h;
  }
  function order(c, a) {   /* 정답 번호의 보기 «(B)-(A)-(C)» 에서 차례 */
    var m = a && c.o && c.o[a - 1] ? String(c.o[a - 1]).match(/[ABC]/g) : null;
    return m && m.length === 3 ? m : ['A', 'B', 'C'];
  }
  /* 어휘 단계에서 묻는 말(o.vw)이 처음 나오는 곳 = [문장(주어진 글은 -1), 시작, 끝] */
  function spot(c, t, at) {
    var re = new RegExp('(^|[^A-Za-z])(' + String(t).trim().replace(/[^A-Za-z0-9\s]/g, '\\$&').replace(/\s+/g, '\\s+') + ')(?![A-Za-z])', 'i'), i, m;
    for (i = c.gv && c.gv.length ? -1 : 0; i < c.s.length; i += 1) {
      if (at != null && i !== at) continue;
      m = re.exec(i < 0 ? c.gv.join(' ') : String(c.s[i]));
      if (m) return [i, m.index + m[1].length, m.index + m[0].length];
    }
    return null;
  }
  function bold(o, i) { return (o.vs || []).filter(function (x) { return x && x[0] === i; }).map(function (x) { return [x[1], x[2]]; }).sort(function (a, b) { return a[0] - b[0]; }); }
  function hr(s) { return esc(s).replace(/(?:\d[\d:]* )?\b[ap]\.m\./g, '<span class="od-nb">$&</span>'); }   /* 사파리는 p.m. 의 점 뒤에서도 줄을 끊음 */
  function table(b) {   /* 표: 머리 줄이 있으면 그대로 · 없으면 줄마다 첫 칸이 이름 */
    var hd = b.head || [], n = Math.max(hd.length, (b.rows && b.rows[0] || []).length), h = '';
    function td(g, x, s) { return '<' + g + (s ? ' scope="' + s + '"' : '') + '>' + hr(x) + '</' + g + '>'; }
    if (hd.length) h = '<thead><tr>' + hd.map(function (x) { return x ? td('th', x, 'col') : '<td></td>'; }).join('') + '</tr></thead>';
    return '<table class="od-tb' + (n > 3 ? ' n' : '') + '">' + h + '<tbody>' + (b.rows || []).map(function (r) { return '<tr>' + r.map(function (x, i) { return i ? td('td', x) : td('th', x, 'row'); }).join('') + '</tr>'; }).join('') + '</tbody></table>';
  }
  function talk(c) {   /* 듣기 대본. « / » 는 한 화자 칸 안의 주고받는 말 = 줄을 나눔 */
    if (!c || !c.sc || !c.sc.length) return '';
    return '<div class="od od-sc" lang="en">' + c.sc.map(function (x) {
      return '<p>' + (x[0] ? '<b>' + esc(x[0]) + '</b>' : '') + '<span>' + hr(x[1]).split(' / ').join('<br>') + '</span></p>';
    }).join('') + '</div>';
  }
  function pass(c, o) {
    var h = '', i, k, a, x, p, ko;
    o = o || {};
    if (!c || !c.s) return '';
    ko = c.ko ? '<p class="od-ko">' + esc(c.ko) + '</p>' : '';
    if (!c.s.length && !c.tb && !c.sum && !(c.fn && c.fn.length)) return ko;
    o.vs = o.vw ? [].concat(o.vw).map(function (t) { return spot(c, t, o.vi); }) : null;
    if (c.gv && c.gv.length && !(c.pos && o.a)) h += '<div class="od-gv">' + given(c, o) + '</div>';
    if (c.blk) {
      a = order(c, o.a);
      for (i = 0; i < a.length; i += 1) {
        k = a[i]; x = c.blk[k];
        if (!x) continue;
        h += '<div class="od-b' + (has(o.nb, k) ? ' no' : '') + (o.yb === k ? ' yes' : '') + '"' + btn(o.tap === 'b', 'b', k) + '><b class="od-l">(' + k + ')</b> ' + run(c, x[0], x[1], o) + '</div>';
      }
    } else {
      p = [];
      if (c.pos) for (k = 0; k < c.pos.length; k += 1) if (c.pos[k] < 0) p.push(hole(c, k, o));
      for (i = 0; i < c.s.length; i += 1) {
        p.push(sent(c, i, o));
        if (c.pos) for (k = 0; k < c.pos.length; k += 1) if (c.pos[k] === i) p.push(hole(c, k, o));
        if (o.ty && o.ty !== 'R01' && i < c.s.length - 1 && /\n\s*$/.test(String(c.s[i]))) { h += '<p class="od-p">' + p.join(' ').replace(/<br>$/, '') + '</p>'; p = []; }   /* 장문의 문단 */
      }
      if (p.length) h += '<p class="od-p' + (c.tb ? ' od-h' : '') + '">' + p.join(' ') + '</p>';
    }
    if (c.tb) h += table(c.tb);
    if (c.sum) {
      a = [];
      blanks(String(c.sum), o, c, function (s, e, t) { a.push([s, e, t]); });
      x = weave(String(c.sum), a);
      h += '<div class="od-dn" aria-hidden="true">↓</div><div class="od-sum">' + (o.g ? gloss(x, c, o.g) : x) + '</div>';
    }
    if (c.fn && c.fn.length) h += '<div class="od-fn">' + c.fn.map(function (t) { t = esc(/^\*/.test(t) ? t : '* ' + t); return o.ty ? '<span>' + t + '</span>' : t; }).join(o.ty ? ' ' : '&nbsp;&nbsp; ') + '</div>';
    return ko + '<div class="od" lang="en">' + h + '</div>';
  }
  function hole(c, k, o) {
    if (o.a === k + 1) return '<span class="od-in">' + given(c, { c: o.c, me: o.me }) + '</span>';
    return '<b class="od-n">( ' + N[k] + ' )</b>';
  }
  function opts(c) {
    return c && c.o && c.o.length === 5 ? c.o.map(function (t) { return esc(t); }) : null;
  }
  function ansTx(a) {
    if (!a || !a.length) return '';
    if (a.length >= 5) return '모두 맞음';
    return a.map(function (x) { return N[x - 1] || ''; }).join(' · ');
  }

  /* ── 눌러 맞았는지 ── */
  function hit(ty, c, s, v, l) {
    var i, p, a;
    if (s === 'k') return has(c.k, +v);
    a = s === 'b' ? (c.cl && c.cl[l] ? [c.cl[l]] : []) : s === 'w' ? c.cw || [] : [];
    p = String(v).split(',');
    for (i = 0; i < a.length; i += 1) if (+p[0] < a[i][1] && +p[1] > a[i][0]) return true;
    return false;
  }
  /* ── 번호와 시각 ── */
  function nosTx(a) {
    var h = [], i, s;
    if (!a || !a.length) return '';
    s = a[0];
    for (i = 1; i <= a.length; i += 1) {
      if (i < a.length && a[i] === a[i - 1] + 1) continue;
      h.push(s === a[i - 1] ? String(s) : a[i - 1] === s + 1 ? s + ', ' + a[i - 1] : s + '~' + a[i - 1]);
      s = a[i];
    }
    return h.join(', ');
  }
  function half(s) {
    return String(s == null ? '' : s).replace(/[０-９]/g, function (x) { return String.fromCharCode(x.charCodeAt(0) - 65248); })
      .replace(/[～〜∼]/g, '~').replace(/[，、]/g, ',').replace(/[．]/g, '.').replace(/[－–—−]/g, '-').replace(/\u00a0/g, ' ');
  }
  function nosOf(t) {
    var p = half(t).replace(/번/g, ' ').replace(/\s*([~\-])\s*/g, '$1').split(/[,\s]+/), a = {}, i, m, x, z, out = [];
    for (i = 0; i < p.length; i += 1) {
      if (!p[i]) continue;
      m = /^(\d{1,3})(?:[~\-](\d{1,3}))?$/.exec(p[i]);
      if (!m) return null;
      x = +m[1]; z = m[2] ? +m[2] : x;
      if (x < 1 || z > 100 || z < x) return null;
      for (; x <= z; x += 1) a[x] = 1;
    }
    for (i = 1; i <= 100; i += 1) if (a[i]) out.push(i);
    return out.length ? out : null;
  }
  function clock(n) {
    n = Math.max(0, Math.floor(+n || 0));
    return Math.floor(n / 60) + ':' + (n % 60 < 10 ? '0' : '') + n % 60;
  }
  function mins(n) { return Math.max(1, Math.round((+n || 0) / 60)); }
  function grade(p) { return p == null ? null : p >= 90 ? 1 : p >= 80 ? 2 : p >= 70 ? 3 : p >= 60 ? 4 : p >= 50 ? 5 : p >= 40 ? 6 : p >= 30 ? 7 : p >= 20 ? 8 : 9; }

  /* ── 정답 글 읽기 ──
     «31524 12345» · «①③⑤» · «1 ③ 2 ①» · «1. 3» · «1) 3» · 번호 줄과 답 줄이 따로인 표 · 둘이 답이면 «2,4» 나 «2/4» · 주관식은 «-» */
  function isA(t) { return /^[1-5]$/.test(t); }
  function norm(a) {   /* '4,2' → '2,4' */
    var p = a.split(/[,\/&]/), o = [], i;
    for (i = 0; i < p.length; i += 1) if (isA(p[i]) && !has(o, p[i])) o.push(p[i]);
    return o.sort().join(',');
  }
  function pack(map, how, amb, bad) {
    var k, lo = 0, hi = 0, a = [], i;
    for (k in map) { k = +k; if (!lo || k < lo) lo = k; if (k > hi) hi = k; }
    if (!lo) return { no1: 1, a: [], how: how, amb: false, bad: bad };
    if (hi - lo > 99) hi = lo + 99;
    for (i = lo; i <= hi; i += 1) a.push(map[i] == null ? '' : map[i]);
    return { no1: lo, a: a, how: how, amb: !!amb, bad: bad };
  }
  function parse(text, how) {
    var t = half(text), circ, map = {}, bad = [], ln, i, j, k, a, b, m, re, s, n, tk, ok, amb = false;
    /* 동그라미 숫자는 답이 분명하므로 «c3» 꼴로 바꿔 둠 */
    t = t.replace(/[①-⑤]/g, function (x) { return ' c' + (x.charCodeAt(0) - 9311) + ' '; }).replace(/[➀-➄]/g, function (x) { return ' c' + (x.charCodeAt(0) - 10111) + ' '; });
    t = t.replace(/c(\d)\s*[,\/&]\s*c(\d)/g, 'c$1/$2').replace(/정답|번호|문항|문제|답/g, ' ').replace(/(\d)\s*번/g, '$1. ');
    circ = /c[1-5]/.test(t);
    ln = t.split(/\r?\n/).map(function (x) { return x.replace(/[|\t;]/g, ' ').trim(); }).filter(function (x) { return x; });

    /* 1. 번호 줄 다음에 답 줄(표에서 복사한 것) */
    if (how !== 'seq' && how !== 'pair') {
      ok = ln.length >= 2; k = 0; m = {};
      for (i = 0; ok && i < ln.length; i += 2) {
        a = ln[i].split(/[\s,]+/); b = (ln[i + 1] || '').split(/\s+/);
        if (a.length < 3 || a.length !== b.length) { ok = false; break; }
        for (j = 0; j < a.length; j += 1) {
          if (!/^\d{1,3}$/.test(a[j]) || j && +a[j] !== +a[j - 1] + 1) { ok = false; break; }
          s = b[j].replace(/^c/, '');
          if (/^[1-5](?:[\/,][1-5])*$/.test(s)) m[+a[j]] = norm(s);
          else if (/^(?:-|주관식|서술형|주)$/.test(s)) m[+a[j]] = '-';
          else { ok = false; break; }
          k += 1;
        }
      }
      if (ok && k) return pack(m, 'row', false, bad);
      if (how === 'row') return pack({}, 'row', false, bad);
    }
    s = ln.join(' ');

    /* 2. 번호와 답이 짝 */
    if (how !== 'seq') {
      re = /(?:^|[\s,(])(\d{1,3})\s*(?:[.):]|\s(?=\s*c[1-5]))\s*(c?[1-5](?:\s*[,\/&]\s*c?[1-5](?![.):\d]))*(?![\d])|-|주관식|서술형)?/g;
      n = 0; m = {}; j = 0;
      while ((a = re.exec(' ' + s))) {
        if (a.index === re.lastIndex) re.lastIndex += 1;
        k = +a[1];
        if (k < 1 || k > 100 || m[k] != null) { j += 1; continue; }
        m[k] = a[2] ? /^[c1-5]/.test(a[2]) ? norm(a[2].replace(/[c\s]/g, '')) : '-' : '-';
        n += 1;
      }
      if (n >= 2 && j <= n / 4) return pack(m, 'pair', false, bad);
      /* 점 없이 «1 3 2 1 3 5»: 홀수째가 1씩 커지는 번호면 짝으로 읽되 헷갈릴 수 있다고 알림 */
      tk = s.replace(/c/g, '').split(/[\s,]+/).filter(function (x) { return x; });
      if (!circ && tk.length >= 6 && tk.length % 2 === 0) {
        ok = true; m = {};
        for (i = 0; ok && i < tk.length; i += 2) {
          if (!/^\d{1,3}$/.test(tk[i]) || !(isA(tk[i + 1]) || tk[i + 1] === '-') || i && +tk[i] !== +tk[i - 2] + 1) ok = false;
          else m[+tk[i]] = tk[i + 1];
        }
        if (ok) {
          amb = +tk[tk.length - 2] <= 5;
          if (how === 'pair' || !amb || tk.length > 6) return pack(m, 'pair', amb, bad);
        }
      }
      if (how === 'pair') return pack({}, 'pair', false, bad);
    }

    /* 3. 차례로 */
    n = 1; m = {};
    s = s.replace(/\(\s*c?([1-5](?:\s*,\s*c?[1-5])+)\s*\)/g, function (x, y) { return ' ' + y.replace(/[c\s]/g, '').replace(/,/g, '/') + ' '; });
    re = /c?[1-5](?:\s*[\/&]\s*c?[1-5])+|c?[1-5]|-|\*|[^\s,.\[\]()]+/g;
    while ((a = re.exec(s))) {
      if (/^c?[1-5]/.test(a[0])) map[n] = norm(a[0].replace(/[c\s]/g, ''));
      else if (a[0] === '-' || a[0] === '*') map[n] = a[0];
      else { if (bad.length < 5) bad.push(a[0].slice(0, 12)); continue; }
      n += 1;
      if (n > 100) break;
    }
    return pack(map, 'seq', amb, bad);
  }

  var css = [
    '.od{font-family:var(--od-ff,"Times New Roman",Georgia,serif);color:var(--od-i,#1A1A18);font-size:var(--od-fs,17px);line-height:var(--od-lh,1.72);overflow-wrap:break-word;text-align:justify}',
    '.od .ev{white-space:nowrap;word-spacing:-.04em}.od .od-r{white-space:normal}@media print{.od .ev{white-space:normal;word-spacing:0}}',
    '.od .od-p{margin:0}.od .od-p+.od-p{margin-top:.6em}.od .od-h{font-weight:700;text-align:center}.od-ko{margin:0 0 10px;font-size:17px;line-height:26px}.od .od-gv{margin:0 0 12px;padding:11px 13px;border:1px solid var(--od-bd,#CDBF9C);border-radius:10px}',
    '.od .od-b{margin:0 0 9px}.od .od-l{font-weight:600}.od .od-n{font-weight:600;white-space:nowrap}.od .od-nb{white-space:nowrap}',
    '.od .od-dn{margin:7px 0;text-align:center;line-height:1}.od .od-sum{padding:11px 13px;border:1px solid var(--od-bd,#CDBF9C);border-radius:10px}',
    '.od .od-fn{margin-top:8px;font-size:.84em;color:var(--od-q,#5F5D53);text-align:right}.od .od-fn span{display:inline-block;margin-left:.8em}',
    '.od u{text-decoration:underline;text-underline-offset:.16em;text-decoration-thickness:1px}',
    '.od .od-bl{display:inline-block;min-width:5.2em;border-bottom:1px solid currentColor;line-height:1.15}.od .od-bl.on{min-width:0;display:inline;border-bottom:0;font-weight:600;color:var(--od-g,#174730)}',
    '.od .od-v{font-weight:700}',
    '.od .od-c{font-style:normal;padding:0 .22em;margin:0 -.08em;border:1.5px solid var(--od-gd,#B08A48);border-radius:1em}',
    '.od .od-s.k{text-decoration:underline;text-decoration-color:var(--od-gd,#B08A48);text-decoration-thickness:2px;text-underline-offset:.24em}',
    '.od .od-g{cursor:pointer;touch-action:manipulation;-webkit-tap-highlight-color:transparent}.od .od-g.on,.od .od-w.me{background:var(--od-me,rgba(210,176,116,.27));border-radius:3px;box-shadow:0 0 0 2px var(--od-me,rgba(210,176,116,.27))}',
    '.od .od-s.me{background:var(--od-me,rgba(210,176,116,.27));-webkit-box-decoration-break:clone;box-decoration-break:clone}',
    '.od .od-s.x{text-decoration:line-through;text-decoration-color:var(--od-r,#A33A2A)}',
    '.od .od-in,.od .od-fx{font-weight:600;color:var(--od-g,#174730)}.od .od-m.no u,.od .od-m.on u{text-decoration-thickness:2px}',
    '.od .od-m b{font-weight:600;margin-right:.1em}',
    '.od .od-tb{width:100%;border-collapse:collapse;font-size:16px;line-height:22px;text-align:left}.od .od-p+.od-tb{margin-top:9px}.od .od-tb th,.od .od-tb td{padding:8px 10px;border:1px solid var(--od-bd,#CDBF9C);vertical-align:middle;font-weight:400;overflow-wrap:anywhere}.od .od-tb th{font-weight:700}.od .od-tb tbody th{width:1%;min-width:4.6em}',
    '.od .od-tb.n{font-size:15px;line-height:20px}.od .od-tb.n th,.od .od-tb.n td{padding:7px 4px;text-align:center}.od .od-tb.n tbody th{min-width:0}',
    '.od.od-sc{font-size:16px;line-height:1.55;text-align:left}.od.od-sc p{display:flex;gap:9px;margin:0}.od.od-sc p+p{margin-top:6px}.od.od-sc b{flex:none;min-width:1.3em;font-weight:700}.od.od-sc span{flex:1 1 0;min-width:0}'
  ].join('\n');

  /* ── 양쪽 정렬(원장님 12-30) ── 폭이 좁으면 낱말 사이가 벌어지므로 문단 전체를 보고 줄 끊는 자리를 고름.
     글자 · 눌리는 자리 · 표시는 그대로: 끊는 빈칸만 <span class="od-r">로 싸고 문단은 .ev(nowrap) · 폭이 바뀌면 다시 · 못 하는 기기는 css 의 보통 양쪽 정렬 */
  var D = w.document, PS = '.od-p,.od-b,.od-gv,.od-sum', FAT = 0, DPR = 0;
  function px(v) { return parseFloat(v) || 0; }
  function fat() {   /* 갤럭시의 영어 글꼴(Noto Serif)은 같은 크기여도 2할 넘게 넓고 큼 → 아이폰과 눈에 같은 크기로 */
    var c;
    if (!FAT) {
      FAT = 1; c = D.createElement('canvas'); c = c.getContext && c.getContext('2d');
      if (c) { c.font = '100px "Times New Roman",Georgia,serif'; if (c.measureText('the mind that keeps every detail can hardly find what matters').width > 2737) FAT = .88; }   /* 타임스 = 2444 */
    }
    return FAT;
  }
  function cut(q, W, k) {   /* q = 한 줄로 편 문단 · W = 글 폭 → 끊는 자리 [글자 마디 차례, 자리, 빈칸이면 1] · 못 하면 null */
    var t = D.createTreeWalker(q, 5, null, false), r = D.createRange(), fs = px(w.getComputedStyle(q).fontSize), out = [], nd = -1, S = 0, X = W, ok = true, x0, P, R, L, c0, c1, c, st, n, d, i, b, sp, fix;
    function open() { P = []; R = []; L = []; c0 = []; c1 = []; c = 0; st = null; }
    function shut(br) {   /* 글 끝이나 줄 바꿈(<br>)까지 한 덩이의 줄을 고름 */
      var cost = [], to = [], m = P.length, a, z, y, g, v, end;
      if (!st) return;
      r.setStart(st, 0); if (br) r.setEndBefore(br); else r.setEnd(q, q.childNodes.length);
      end = r.getBoundingClientRect().right; cost[m + 1] = 0;
      for (a = m; a >= 0; a -= 1) {
        cost[a] = 1e9;
        for (z = a; z <= m; z += 1) {
          y = ((z < m ? R[z] : end) - (a ? L[a - 1] : x0)) / k;
          if (y > X) break;
          g = z < m ? c0[z] - (a ? c1[a - 1] : 0) : 0;
          if (z === m) v = y < W * .16 ? .5 : 0; else if (!g) v = 1e4; else { v = (S + (W - y) / g) / fs - .27; v = (v < 0 ? v * v * 9 : Math.pow(v / .3, 3)) + P[z][3]; }
          if (v + cost[z + 1] < cost[a]) { cost[a] = v + cost[z + 1]; to[a] = z; }
        }
      }
      if (cost[0] >= 1e9) ok = false; else for (a = 0; to[a] < m; a = to[a] + 1) out.push(P[to[a]]);
    }
    r.selectNodeContents(q); x0 = r.getBoundingClientRect().left; open();
    while ((n = t.nextNode())) {
      if (n.nodeType === 1) { if (n.nodeName === 'BR') { shut(n); open(); } continue; }
      nd += 1; d = n.data; st = st || n; fix = n.parentNode.closest('.od-n,.od-bl:not(.on)');
      for (i = 0; i < d.length; i += 1) {
        sp = d.charAt(i) === ' ';
        if (!sp && (fix || !(d.charAt(i) === '\u2014' ? i || n.previousSibling : /[-\u2013]/.test(d.charAt(i)) && /[A-Za-z]{3}$/.test(d.slice(0, i)) && /^[A-Za-z]{3}/.test(d.slice(i + 1))))) continue;
        r.setStart(n, i); r.setEnd(n, i + 1); b = r.getBoundingClientRect();
        if (b.width < .2) continue;
        if (sp && !S) { S = b.width / k; if (b.width % 1 === 0) X = W - 1.8; }   /* 사파리는 글자 자리를 1px 단위로만 알려 줌 → 그만큼 넉넉히 */
        if (!fix && !(sp && i === d.length - 1 && n.nextSibling && n.previousSibling && n.nextSibling.className === 'od-bl' && n.previousSibling.className === 'od-l')) { P.push([nd, i, sp ? 1 : 0, !sp ? .15 : !i && n.previousSibling && n.previousSibling.className === 'od-n' ? .6 : 0]); R.push(sp ? b.left : b.right); L.push(b.right); c0.push(c); c1.push(c + (sp ? 1 : 0)); }
        if (sp) c += 1;
      }
    }
    shut(null);
    return ok ? out : null;
  }
  function put(p, a) {
    var t = D.createTreeWalker(p, 4, null, false), nd = [], n, i, s;
    if (!a) return;
    while ((n = t.nextNode())) nd.push(n);
    for (i = a.length - 1; i >= 0; i -= 1) {
      n = nd[a[i][0]].splitText(a[i][1] + (a[i][2] ? 0 : 1)); s = D.createElement('span'); s.className = 'od-r';
      if (a[i][2] && n.data.length > 1) n.splitText(1);
      n.parentNode.insertBefore(s, n); s.appendChild(a[i][2] ? n : D.createElement('wbr'));   /* 붙임표 뒤에서 끊음 = 글자 없이 자리만 */
    }
    p.className += ' ev';
  }
  function undo(e) {
    var a = e.querySelectorAll('.od-r'), i, s;
    for (i = 0; i < a.length; i += 1) { s = a[i]; if (s.firstChild && s.firstChild.nodeType === 3) s.parentNode.insertBefore(s.firstChild, s); s.parentNode.removeChild(s); }
    a = e.querySelectorAll('.ev'); for (i = 0; i < a.length; i += 1) { a[i].className = a[i].className.replace(/ ev$/, ''); a[i].normalize(); }
  }
  function lay(e) {
    var W = e.clientWidth, box, q, ps, qs, i, s, k, a = [];
    if (!W || e.odW === W) return;
    e.odW = W; s = w.getComputedStyle(e);
    if (!e.odZ) { e.odZ = 1; if (fat() < 1) e.style.fontSize = Math.round(px(s.fontSize) * FAT * 10) / 10 + 'px'; }
    undo(e);
    k = e.getBoundingClientRect().width / (px(s.width) || W); if (Math.abs(k - 1) < .002) k = 1;   /* 창이 커지며 열리는 중이어도 맞게 */
    box = D.createElement('div'); box.style.cssText = 'position:absolute;width:0;height:0;overflow:hidden;visibility:hidden'; box.setAttribute('aria-hidden', 'true');
    q = e.cloneNode(true); q.style.width = 'max-content'; box.appendChild(q);
    ps = e.querySelectorAll(PS); qs = q.querySelectorAll(PS);
    for (i = 0; i < qs.length; i += 1) qs[i].className += ' ev';
    e.parentNode.insertBefore(box, e.nextSibling);   /* 같은 자리 = 같은 글꼴 · 같은 변수 */
    for (i = 0; i < ps.length; i += 1) {
      s = w.getComputedStyle(ps[i]);
      a.push(cut(qs[i], px(s.width) - (s.boxSizing === 'border-box' ? px(s.paddingLeft) + px(s.paddingRight) + px(s.borderLeftWidth) + px(s.borderRightWidth) : 0) - .3, k));
    }
    box.parentNode.removeChild(box);
    for (i = 0; i < ps.length; i += 1) put(ps[i], a[i]);
    for (i = 0; i < ps.length; i += 1) if (ps[i].scrollWidth > ps[i].clientWidth + 4) { undo(e); break; }   /* 잰 것과 다르게 그리는 기기 = 보통 양쪽 정렬로 */
  }
  function even(root) {
    var a = root && root.querySelectorAll ? root.querySelectorAll('.od') : [], i;
    if (!w.ResizeObserver || !w.Element.prototype.closest) return;
    function go(e) {
      try { lay(e); } catch (x) { try { undo(e); } catch (y) { /* 그대로 */ } return; }
      if (e.odO) return;
      e.odO = new w.ResizeObserver(function () { if (e.clientWidth !== e.odW) w.requestAnimationFrame(function () { try { lay(e); } catch (x) { /* 그대로 */ } }); });
      e.odO.observe(e);
    }
    for (i = 0; i < a.length; i += 1) go(a[i]);
    if (DPR || !a.length) return;
    DPR = w.devicePixelRatio;   /* PC에서 화면을 확대하면 폭은 그대로여도 글자 폭이 달라짐 → 다시 고름 */
    w.addEventListener('resize', function () {
      var b, j;
      if (DPR === w.devicePixelRatio) return;
      DPR = w.devicePixelRatio; b = D.querySelectorAll('.od');
      for (j = 0; j < b.length; j += 1) if (b[j].odO) { b[j].odW = 0; go(b[j]); }
    });
  }

  w.LecOmrD = {
    V: 1, N: N, G: G, GO: GO, css: css, esc: esc,
    nm: function (ty) { return row(ty)[0]; }, g: function (ty) { return row(ty)[1]; },
    tx: tx, geu: geu, see: see, why: why, nt: function (ty) { return ty === 'R19' ? '이 글에는 42번의 틀린 어휘가 하나 들어 있어요.' : ''; }, known: function (ty) { return !!TY[ty]; },
    types: function () { return Object.keys(TY).filter(function (k) { return !TT.test(k); }).sort(); },
    steps: steps, sn: sn, pass: pass, sc: talk, even: even, opts: opts, hit: hit, gw: gw, gk: gk, kl: kl, wy: wy, wyx: wyx, WO: WO, ansTx: ansTx, order: order, two: two,
    parse: parse, nosTx: nosTx, nosOf: nosOf, clock: clock, mins: mins, grade: grade
  };
}(window));
