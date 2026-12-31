/* 히즈클래스 · 선생님 화면: OMR 채점(올리기 · 목록 · 결과 · 확인 시험지와 오답 시험지) (12-30 · OM1)
   class-admin.html 이 서버에 함수가 있는 것을 확인한 뒤에만 불러옴(ES5) · 옛 서버면 이 파일도, 왼쪽 «OMR» 칸도 없음
   LecOmrT.create(o) = 이 화면의 도구 묶음 · o = 선생님 화면이 넘겨주는 것(S · D() · DA() · L · 글자 · 그리기 · paper())
   유형 이름 · 지문 그리기 · 정답 글 읽기는 class-omr-d.js(window.LecOmrD) 한 곳의 것을 씀 */
(function () {
  'use strict';
  var W = window, doc = document;
  if (W.LecOmrT) return;

  var KEEP = 'hc-omr-last', KN = { mock: '모의고사', book: '문제집', own: '학원 자료' },
    GR = ['중1', '중2', '중3', '고1', '고2', '고3'], NO1 = 999,
    /* 막힌 곳(왜 틀렸나) 여섯 갈래: 한 명 창의 큰 글 · «성장하고 있나»의 단위 · 이름과 세부는 class-omr-d.js 의 wy() */
    CZ = [['v', '어휘를 몰라서 틀려요', '어휘에서 막힌 문항'], ['s', '문장 해석에서 막혀요', '구문에서 막힌 문항'], ['l', '해석은 되는데 글의 논리를 놓쳐요', '논리에서 막힌 문항'],
      ['o', '글은 이해했는데 보기에서 틀려요', '보기에서 틀린 문항'], ['t', '풀 줄 아는데 시간이 모자라요', '시간이 모자란 문항'], ['m', '풀 줄 아는데 잘못 골라요', '실수로 틀린 문항']],
    NX = { v: '어휘 세트부터', s: '문장 해석부터', l: '요지와 전개 찾기', o: '보기 견주기' },
    /* 유형 묶음: 이름 · 글 속에서 · 새 지문 시험지에서 하는 일 */
    GN = {
      i: ['빈칸 · 함축 의미', '빈칸과 함축 의미는', '단서에 밑줄을 긋고 근거를 쓰는 시험지'],
      f: ['순서 · 문장 넣기', '순서와 문장 넣기는', '앞뒤를 이어 주는 말에 동그라미를 치는 시험지'],
      g: ['어법 · 어휘', '어법과 어휘는', '틀린 곳을 고치고 까닭을 쓰는 시험지'],
      c: ['주제 · 제목 · 요지', '주제 · 제목 · 요지는', '요지에 밑줄을 긋고 근거를 쓰는 시험지'],
      d: ['내용 일치 · 도표', '내용 일치와 도표는', '답의 근거가 되는 곳에 밑줄을 긋는 시험지'],
      l: ['듣기', '듣기는', '']
    }, GS = ['i', 'f', 'g', 'c', 'd', 'l'], FEW = 12;

  var CSS = '.k2 .om-sx{grid-template-columns:300px minmax(0,1fr)}' +
    '@media (min-width:1440px){.k2 .om-sx{grid-template-columns:340px minmax(0,1fr)}}' +
    '@media (max-width:1100px){.k2 .om-sx{grid-template-columns:minmax(0,1fr);gap:18px}}' +
    '.k2 .om-sx .btn,#sd.om-w .btn{min-height:46px;padding:0 20px;border-radius:23px;font-size:15px;font-weight:600}.k2 .om-sx .sx-l>.btn.fill{min-height:46px}#sd.om-w .chip{min-height:44px}' +
    '.k2 .om-sx .btn.txt,#sd.om-w .btn.txt{padding:0 12px;font-size:14px}.k2 .om-sx .btn.sm,#sd.om-w .btn.sm{min-height:44px;padding:0 16px;font-size:14px}.k2 .om-sx .btn.sm.txt,#sd.om-w .btn.sm.txt{padding:0 12px}' +
    '#sd.om-w .x{width:44px;height:44px;margin:-6px -6px -6px 0}' +
    '.om-sx .sx-tt h2,.om-h{font-weight:600}' +
    /* 카드 · 학생 동그라미 */
    '.om-cd{margin:14px 0 0;padding:18px 20px;border-radius:20px;background:var(--w3-c);box-shadow:0 0 0 1px var(--w3-ln),var(--w3-cs)}.om-cd:first-child{margin-top:0}' +
    '.om-av{display:inline-flex;align-items:center;justify-content:center;flex:none;width:30px;height:30px;border-radius:50%;background:#E3E9DA;color:#174730;font-size:13px;font-weight:600}' +
    '.om-hd{align-items:center;gap:12px}.om-hd .om-ac{flex:none;max-width:100%}' +
    '.om-su{display:flex;flex-wrap:wrap;align-items:center;gap:0 14px;margin:6px 0 0;font-size:14px;line-height:20px;color:var(--ink2)}.om-su p{margin:0}.om-su .om-ln{font-weight:600;color:var(--ink)}.om-su .sx-ac{margin-left:auto;gap:0}' +
    '.om-h{margin:24px 0 8px;font-size:15px;line-height:22px;color:var(--ink)}' +
    '.om-ac{display:flex;flex-wrap:wrap;align-items:center;gap:8px 10px;margin:0}' +
    '.om-nt{margin:10px 0 0;font-size:14px;line-height:21px;color:var(--ink2)}' +
    /* 많이 틀린 셋 */
    '.om-top{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(0,1fr);list-style:none;padding:0;overflow:hidden}.om-top li{min-width:0}.om-top li+li{border-left:1px solid var(--w3-ln)}' +
    '.om-q{display:block;width:100%;height:100%;min-height:72px;padding:13px 16px;border:0;background:none;text-align:left;font:inherit;color:var(--ink);cursor:pointer}' +
    '.om-q:hover{background:rgba(157,129,72,.08)}.om-q:focus-visible{outline:2px solid var(--focus);outline-offset:-3px;border-radius:18px}' +
    '.om-q b{margin-right:7px;font-size:18px;line-height:25px;font-weight:600;font-variant-numeric:tabular-nums}.om-q .ty{font-size:15px;line-height:22px}.om-q .w{display:block;font-size:13px;line-height:19px;color:var(--ink2)}' +
    /* 표 */
    '.om-tb{padding:4px 0 0;overflow:hidden;container-type:inline-size}' +
    '.om-t{width:100%;border-collapse:collapse;font-size:14px;font-variant-numeric:tabular-nums}' +
    '.om-t th{padding:8px 6px;text-align:left;font-size:13px;line-height:18px;font-weight:400;color:var(--ink2);white-space:nowrap}' +
    '.om-t td{padding:4px 6px;border-top:1px solid var(--w3-ln);line-height:20px;color:var(--ink);vertical-align:middle}' +
    '.om-t small{font-size:13px;line-height:18px;color:var(--ink2)}' +
    '.om-t.res{table-layout:fixed}.om-t.res td{height:52px}.om-t.res .c1{width:23%;padding-left:18px}.om-t.res .c2{width:15%}.om-t.res .c4{width:12%}.om-t.res .c6{width:15%;padding-right:14px}.om-t.res .c2 b{font-size:16px;font-weight:600;margin-right:1px}.om-t.res .c2 small{white-space:nowrap}.om-t.res .c5 small{display:block}' +
    '.om-nm{display:inline-flex;align-items:center;gap:9px;max-width:100%;min-height:44px;padding:0 6px 0 0;border:0;background:none;font:inherit;font-size:15px;font-weight:600;color:var(--ink);text-align:left;cursor:pointer}' +
    '.om-nm>span:last-child{text-decoration:underline;text-decoration-color:var(--w3-fb);text-underline-offset:4px;text-decoration-thickness:1px}' +
    '.om-nm:hover>span:last-child{text-decoration-color:currentColor}.om-nm:focus-visible{outline:2px solid var(--focus);outline-offset:1px;border-radius:15px}' +
    '.om-t .late,.om-t .sf{display:block;margin:-6px 0 4px 39px}.om-t .late{color:#8A4B08}' +
    ['@container (max-width:600px)', '@media (max-width:640px)'].map(function (q) { return q + '{.om-t.res .c2 small,.om-t.res .c4,.om-t.res .c6,.om-t.res .om-av{display:none}.om-t.res .c1{width:27%;padding-left:16px}.om-t.res .c2{width:19%}.om-t.res .c5{padding-right:14px}.om-t .late,.om-t .sf{margin-left:0}}'; }).join('') +   /* 뒤의 것 = @container 를 모르는 옛 폰 */
    /* 학생 한 명 */
    '.om-who{display:flex;flex-wrap:wrap;align-items:center;gap:4px 10px}.om-who .om-av{width:38px;height:38px;font-size:16px}.om-who h2{margin:0}.om-who .mut{font-size:14px;line-height:20px}.om-who .r{margin-left:auto;padding-right:6px}' +
    '.om-sd .om-big{margin:0;font-size:26px;line-height:35px;font-weight:600;letter-spacing:-.02em;color:var(--ink)}.om-big+p,.om-wr p,.om-do p,.om-ex p{text-align:left}.om-big+p{margin:4px 0 0;font-size:15px;line-height:23px;color:var(--ink2)}' +
    '.om-dos{margin:14px 0 -8px}.om-do{display:grid;grid-template-columns:20px minmax(0,1fr) auto;align-items:center;gap:8px 14px;min-height:66px;padding:9px 0;border-top:1px solid var(--w3-ln)}' +
    '.om-do i{font-style:normal;font-size:18px;font-weight:600;text-align:center}.om-do b{display:block;font-size:15px;line-height:22px;font-weight:600}.om-do small{display:block;font-size:13px;line-height:19px;color:var(--ink2)}.om-do .btn{min-width:122px}.om-do .om-ac .btn{min-width:0}.om-do p{margin:0;font-size:15px;line-height:22px;font-weight:600}' +
    '.om-two{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.18fr);gap:14px;margin-top:14px}.om-two>.om-cd{display:flex;flex-direction:column;margin:0}.om-two>.om-cd:only-child{grid-column:1/-1}.om-two .om-br{flex:1 0 auto;align-content:center}.om-t3{grid-template-rows:1fr auto}.om-t3>.om-cd:first-child{grid-row:1/3}' +
    '.om-sd .om-hh{display:flex;align-items:baseline;justify-content:space-between;gap:10px;margin:0 0 8px;font-size:16px;line-height:23px;font-weight:600;color:var(--ink)}.om-hh span{font-size:13px;line-height:18px;font-weight:400;color:var(--ink2);text-align:right}.om-hh u{display:inline-block;width:2px;height:12px;margin-right:6px;background:var(--ink);vertical-align:-1.5px;text-decoration:none}' +
    '.om-br{display:grid;grid-template-columns:128px minmax(0,1fr) 38px;align-items:center;gap:10px;min-height:33px;font-size:14px;line-height:19px;font-variant-numeric:tabular-nums}.om-br>b{position:relative;height:8px;border-radius:4px;background:#EAE4D6}.om-br>b i{position:absolute;left:0;top:0;bottom:0;border-radius:4px;background:#DFCDA0}.om-br.t>b i{background:linear-gradient(180deg,#F0DDB2,#D2B074 50%,#B08A48)}' +
    '.om-br>b u{position:absolute;top:-4px;bottom:-4px;width:2px;margin-left:-1px;background:var(--ink)}.om-br em{font-style:normal;text-align:right}.om-br .few{grid-column:2/-1;color:var(--ink2)}.om-br.t{font-weight:600}.om-br.w{grid-template-columns:36px minmax(0,1fr) 30px;gap:0 10px;min-height:0;padding:7px 0}.om-br.w small{grid-column:2/-1;margin-top:3px;font-size:13px;line-height:19px;font-weight:400;color:var(--ink2)}.om-br small b,.om-t.ty small b{font-weight:600;color:var(--ink)}.om-wl{display:block}.om-wl b,.om-kv dd b{font-weight:600}.om-t.ty small{display:block;font-size:13px;line-height:19px;color:var(--ink2)}' +
    '.om-tr{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(0,1fr);align-items:end;margin:0;padding:0;list-style:none}.om-tr li{text-align:center;font-size:13px;line-height:18px;color:var(--ink2)}.om-tr b{display:block;font-size:16px;line-height:22px;font-weight:600;color:var(--ink);font-variant-numeric:tabular-nums}.om-tr i{display:block;width:24px;min-height:2px;margin:3px auto 0;border-radius:4px 4px 0 0;background:linear-gradient(90deg,#E6D1A0,#D2B074 45%,#BE9A56)}.om-tr span{display:block;padding-top:5px;border-top:1px solid var(--w3-ln)}' +
    '.om-kv{display:grid;grid-template-columns:76px minmax(0,1fr);gap:5px 14px;margin:0;font-size:15px;line-height:23px}.om-kv dt{font-size:14px;color:var(--ink2)}.om-kv dd{margin:0;overflow-wrap:anywhere;font-variant-numeric:tabular-nums}.om-kv+.om-ac{margin-top:14px}' +
    '.om-cd.fo{padding:0 20px}.om-fo{display:flex;align-items:center;justify-content:space-between;width:100%;min-height:54px;padding:0;border:0;background:none;font:inherit;font-size:16px;font-weight:600;color:var(--ink);text-align:left;cursor:pointer}.om-fo::after{content:"";flex:none;width:8px;height:8px;margin:-5px 4px 0 0;border:solid var(--ink2);border-width:0 1.75px 1.75px 0;transform:rotate(45deg)}.om-fo[aria-expanded=true]::after{margin-top:5px;transform:rotate(225deg)}.om-fo:focus-visible{outline:2px solid var(--focus);outline-offset:2px;border-radius:10px}.om-cd.fo .om-t{margin-bottom:12px}' +
    /* 학생이 쓴 근거 */
    '.om-wr{margin:0;padding:4px 20px;list-style:none}.om-wr li{display:flex;gap:12px;padding:12px 0}.om-wr li+li{border-top:1px solid var(--w3-ln)}.om-wr div{min-width:0}.om-wr b{display:block;font-size:14px;line-height:20px;font-weight:600}.om-wr p{margin:0;font-size:15px;line-height:23px;overflow-wrap:anywhere}.om-wr p.no{color:var(--ink2)}' +
    '.om-no{display:flex;flex-wrap:wrap;gap:4px 18px;margin:0;padding:0;list-style:none}' +
    '.om-no li{display:flex;align-items:center;font-size:13px;color:var(--ink2)}' +
    '#sd.om-w,#sd.om-w .dh{background:var(--side)}' +
    '@media (min-width:761px){#sd.om-w{width:min(760px,calc(100% - 32px))}}' +
    '@media (max-width:760px){#sd.om-w:not([hidden]){display:flex;flex-direction:column}#sd.om-w>.db{flex:1 0 auto}#sd.om-w>.dh,#sd.om-w>.edfoot{flex:none}#sd.om-w #om-sum:not(:empty){flex:1 1 100%}}' +
    '.om-tabs{margin:0 0 14px}' +
    '.om-g{margin:0 0 14px;border-radius:20px;background:var(--w3-c);box-shadow:0 0 0 1px var(--w3-ln),var(--w3-cs)}' +
    '.om-r{position:relative;padding:10px 18px}' +
    '.om-r+.om-r::before{content:"";position:absolute;left:18px;right:18px;top:0;border-top:1px solid var(--line2)}' +
    '.om-l{display:block;margin:0 0 6px;font-size:13px;line-height:18px;font-weight:600;color:var(--ink2)}' +
    '.om-v{min-width:0;font-size:14px;line-height:22px;color:var(--ink)}' +
    '.om-v p{margin:0}.om-v .chips{margin:0}.om-v .mut{font-size:13px;line-height:20px}' +
    '.om-d1{display:flex;align-items:center;gap:8px;flex-wrap:wrap}' +
    '.om-in,.om-ta{box-sizing:border-box;min-height:44px;padding:0 12px;border:1px solid var(--w3-fb);border-radius:10px;background:var(--w3-f);box-shadow:var(--w3-fs);font:inherit;font-size:16px;color:var(--ink)}' +
    '.om-in.w{width:100%}.om-in.s{width:96px}.om-ta{display:block;width:100%;min-height:92px;padding:10px 12px;line-height:26px;resize:vertical;font-variant-numeric:tabular-nums}' +
    '.om-in:focus,.om-ta:focus{outline:0;border-color:#154931;box-shadow:var(--w3-ff)}' +
    '#sd.om-w select.om-in,#sd.om-w input.om-in[type=date]{width:auto;max-width:100%}#sd.om-w input.om-in.s{width:96px}select.om-in{padding-right:30px}' +
    '.om-mv{min-width:64px;text-align:center;font-size:17px;font-weight:600;font-variant-numeric:tabular-nums;white-space:nowrap}' +
    '.om-st{min-width:44px;padding:0 10px!important;white-space:nowrap}' +
    '.om-up{margin-left:6px;font-size:12px}' +
    '.om-kl{margin:0;padding:0;list-style:none}' +
    '.om-k{display:block;width:100%;min-height:48px;padding:7px 12px;border:0;border-radius:10px;background:none;text-align:left;font:inherit;font-size:15px;line-height:20px;color:var(--ink);cursor:pointer}' +
    '.om-k:hover{background:var(--fill)}.om-k.on{background:var(--acc-tint);font-weight:600}.om-k:focus-visible{outline:2px solid var(--focus);outline-offset:-2px}' +
    '.om-k small{display:block;font-size:13px;line-height:18px;font-weight:400;color:var(--ink2)}' +
    '.om-tabs .vsg{min-width:48px}' +
    '.om-gd{display:grid;grid-template-columns:repeat(10,minmax(0,1fr));gap:4px;margin:10px 0 0}' +
    '.om-gd:empty{display:none}' +
    '.om-c{display:flex;flex-direction:column;align-items:center;justify-content:center;min-width:44px;min-height:46px;padding:2px 0;border:1px solid var(--line2);border-radius:8px;background:#FFFEFB;font:inherit;color:var(--ink);cursor:pointer}' +
    '.om-c i{font-style:normal;font-size:12px;line-height:15px;color:var(--ink2);font-variant-numeric:tabular-nums}' +
    '.om-c b{font-size:17px;line-height:22px;font-weight:600;white-space:nowrap}.om-c b.t{font-size:13px}' +
    '.om-c.e{border-color:#C98470;background:#FBE9E3}.om-c.e b{color:var(--err)}' +
    '.om-c.on{border-color:#154931;box-shadow:inset 0 0 0 1px #154931}.om-c:focus-visible{outline:2px solid var(--focus);outline-offset:1px}' +
    '.om-sg{display:inline-flex;align-items:center}.om-v .om-an{text-align:left;margin:8px 0 0;font-size:14px;line-height:21px;color:var(--ink)}.om-an b{font-weight:600}.om-an:empty{display:none}' +
    '.om-an i{font-style:normal;color:#8A4B08}' +
    '.om-ce{margin:10px 0 0;padding:10px 12px;border-radius:10px;background:var(--group)}' +
    '.om-ce p{margin:0 0 8px!important;font-size:13px;line-height:20px;color:var(--ink2)}.om-ce p b{font-size:15px;font-weight:600;color:var(--ink)}' +
    '.om-ce .chip{min-width:44px;justify-content:center;font-size:15px}' +
    '.om-fx{margin:0 0 14px}.om-fx .sx-row{margin-top:10px}' +
    '.om-sd h3{margin:22px 0 8px;font-size:16px;line-height:23px;font-weight:600;color:var(--ink)}.om-sd h3:first-child{margin-top:0}' +
    '.om-ds{display:flex;flex-wrap:wrap;gap:6px 16px;margin:0;font-size:14px;line-height:22px}.om-ds span b{font-weight:600}.om-ds .y{font-weight:600}' +
    '.om-ps{--od-fs:17px;--od-i:#1A1A18}' +
    '.om-ps .q{margin:0 0 12px;font-size:15px;line-height:23px;font-weight:600}' +
    '.om-cn,.om-c b{font-family:"Malgun Gothic","Apple SD Gothic Neo","HIS UI",sans-serif}.om-cn{font-weight:600;font-size:1.08em}' +
    '.om-op{margin:14px 0 0;padding:0;list-style:none;font-family:"Times New Roman",Georgia,serif;font-size:16px;line-height:25px}' +
    '.om-op li{display:flex;gap:8px;padding:3px 0}.om-op li.y{font-weight:600}.om-op li>span:first-child{font-family:"Malgun Gothic","Apple SD Gothic Neo","HIS UI",sans-serif}.om-op li em{margin-left:auto;padding-left:10px;font-family:"HIS UI","Pretendard",sans-serif;font-style:normal;font-size:13px;font-weight:400;color:var(--ink2);white-space:nowrap}' +
    '.om-ex{font-size:15px;line-height:24px}.om-ex p{margin:0}.om-ex p+p{margin-top:8px}.om-ex q{display:block;quotes:none;font:16px/24px "Times New Roman",Georgia,serif}.om-ex b{font-weight:600}' +
    '.om-vo{display:flex;flex-wrap:wrap;gap:2px 20px;margin:0;font-size:15px;line-height:24px}.om-vo b{font-weight:600}' +
    '.om-t.ty th:first-child,.om-t.ty td:first-child{padding-left:0}.om-t.ty th:last-child,.om-t.ty td:last-child{padding-right:0}.om-t.ty td{padding-top:7px;padding-bottom:7px}.om-t.ty tr.g td{font-weight:600}.om-t.ty tr.g td small{display:inline;margin-left:8px;font-weight:400}.om-t.ty tr.s td:first-child{padding-left:16px;font-size:14px}.om-t.ty td.r,.om-t.ty th.r{text-align:right;font-variant-numeric:tabular-nums;width:88px}' +
    '@media (min-width:761px){' +
      '.om-r{display:grid;grid-template-columns:104px minmax(0,1fr);align-items:center;column-gap:12px;min-height:44px;padding:7px 18px}' +
      '.om-r.t{align-items:start}.om-r.t .om-l{padding-top:13px}.om-l{margin:0}' +
    '}' +
    '@media (max-width:560px){' +
      '.om-gd{grid-template-columns:repeat(5,minmax(0,1fr))}.om-cd{padding:16px}.om-tb{padding:4px 0 0}.om-top{padding:0}.om-cd.fo{padding:0 16px}.om-wr{padding:2px 16px}.om-q{padding:12px 11px}.om-q b{display:block}.om-q .w{font-size:12.5px}' +
      '.om-two{grid-template:none/minmax(0,1fr)}.om-t3>.om-cd:first-child{grid-row:auto}.om-sd .om-big{font-size:23px;line-height:31px}.om-do{grid-template-columns:18px minmax(0,1fr);gap:8px 10px}.om-do>.btn,.om-do>.om-ac{grid-column:2;justify-self:start}.om-who .r{margin-left:48px;flex:1 0 60%}.om-hd .om-ac .btn{padding:0 16px}' +
    '}';

  function limit(p, ms) {   /* 기다림 끝: 인터넷이 매달리면 끊음 */
    return new Promise(function (ok, no) {
      var t = setTimeout(function () { no(new Error('network')); }, ms);
      p.then(function (r) { clearTimeout(t); ok(r); }, function (e) { clearTimeout(t); no(e); });
    });
  }
  /* 번호에 맞춘 시간: 전체 70 · 독해 48 · 듣기 22 · 그 밖은 문항당 1.7분을 5분 단위로 올림 */
  function minsOf(kd, nos) {
    var n = nos.length, a = nos[0], z = nos[n - 1], run = z - a + 1 === n;
    if (kd === 'mock' && run) {
      if (a === 1 && z === 45) return 70;
      if (a === 18 && z === 45) return 48;
      if (a === 1 && z === 17) return 22;
    }
    return Math.max(5, Math.min(180, Math.ceil(Math.round(n * 17) / 50) * 5));
  }
  /* «101~110, 113» → 번호 배열. 문제집 번호는 100을 넘을 수 있어(서버는 첫 번호 999까지) 넘는 것은 여기서 읽음 */
  function nosOf(t) {
    var a = W.LecOmrD.nosOf(t), p, i, m, x, z, by = {};
    if (a) return a;
    p = String(t == null ? '' : t).replace(/[～〜∼\-－–—]/g, '~').replace(/번/g, ' ').replace(/\s*~\s*/g, '~').split(/[,，、\s]+/);
    for (i = 0; i < p.length; i += 1) {
      if (!p[i]) continue;
      m = /^(\d{1,4})(?:~(\d{1,4}))?$/.exec(p[i]);
      if (!m) return null;
      x = +m[1]; z = m[2] ? +m[2] : x;
      if (x < 1 || z < x || z - x > 99) return null;
      for (; x <= z; x += 1) by[x] = 1;
    }
    a = Object.keys(by).map(Number).sort(function (m1, m2) { return m1 - m2; });
    return a.length ? a : null;
  }
  /* 정답 글 읽기 = LecOmrD.parse. 그 부품은 번호를 100까지만 읽으므로 «101. 3  102. 4»는 번호를 앞으로 당겨 읽고 첫 번호만 되돌림 */
  function parse(t, how) {
    var re = /(^|[\s,(])(\d{3})(?=\s*[.):번]|\s*[①-⑤])/g, a = [], m, b, r;
    if (how !== 'seq') while ((m = re.exec(t))) a.push(+m[2]);
    b = a.length > 1 ? Math.min.apply(null, a) - 1 : 0;
    if (b < 1 || Math.max.apply(null, a) <= 100) return W.LecOmrD.parse(t, how);
    r = W.LecOmrD.parse(t.replace(re, function (x, p, n) { return p + (n - b); }), how);
    if (r.how === 'pair') r.no1 += b;
    return r;
  }
  function range(a, n) { var o = [], i; for (i = 0; i < n; i += 1) o.push(a + i); return o; }
  function all5(v) { return v === '1,2,3,4,5' ? '*' : v; }
  /* 칸을 하나씩 고친 뒤의 정답을 다시 글로: 빈칸이 없으면 다섯씩 끊은 차례 글, 있으면 번호와 짝 */
  function ansText(a, no1) {
    var blank = a.some(function (x) { return x === ''; }), h = '', i, v;
    if (!blank) {
      for (i = 0; i < a.length; i += 1) {
        v = a[i].replace(/,/g, '/');
        h += (i && (i % 5 === 0 || v.length > 1 || a[i - 1].length > 1) ? ' ' : '') + v;
      }
      return { t: h, how: 'seq' };
    }
    for (i = 0; i < a.length; i += 1) if (a[i] !== '') h += (h ? '  ' : '') + (no1 + i) + '. ' + (a[i] === '*' ? '1/2/3/4/5' : a[i].replace(/,/g, '/'));
    return { t: h, how: 'pair' };
  }

  function create(o) {
    var S = o.S, L = o.L, X = W.LecOmrD, esc = o.esc, str = o.str, trim = o.trim, isArr = o.isArr, isDay = o.isDay, today = o.today, st0 = doc.createElement('style'),
      T = { rows: null, err: '', gen: 0, box: null, bErr: '', sel: '', st: null, stErr: '', sgen: 0, ask: '', busy: {}, see: '', from: '', prn: false };
    st0.textContent = (X.css || '') + CSS;
    doc.head.appendChild(st0);

    function $(id) { return doc.getElementById(id); }
    function D() { return o.D(); }
    function adm() { return !!(S.me && S.me.admin); }
    function at(el, k) { return (el && el.getAttribute(k)) || ''; }
    function num(v) { return +v || 0; }
    function find(a, id) { var i; for (i = 0; isArr(a) && i < a.length; i += 1) if (a[i].id === id) return a[i]; return null; }
    function nosIn(x) { return isArr(x.nos) && x.nos.length ? x.nos.slice() : nosOf(x.no); }
    function rowOf(id) { return find(T.rows, id); }
    function keyOf(id) { return find(T.box, id); }
    function can(x) { return !!x && (adm() || !!x.mine); }
    function canKey(k) { return !!k && (adm() || (k.kd !== 'mock' && !!k.mine)); }
    function live(ids) { return (ids || []).filter(function (c) { return !!D().cname[c]; }); }
    function mine(ids) { ids = ids || []; return adm() ? ids : ids.filter(function (c) { return D().myIds.indexOf(c) >= 0; }); }
    function byTx(x) { return x.by && x.by !== S.me.name ? ' · ' + o.who(x.by) + '이 올림' : ''; }

    /* ---- 서버 ---- */
    function call(fn, a) {
      var p;
      try { p = o.DA().rpc(fn, a || {}); } catch (e0) { p = Promise.reject(e0); }
      return limit(Promise.resolve(p), 30000).then(function (r) {
        return r && typeof r === 'object' ? r : { ok: false, err: 'error' };
      }, function (e) {
        if (L.rngGoneErr ? L.rngGoneErr(e) : !!e && (e.status === 404 || e.code === 'PGRST202')) return { ok: false, err: 'old' };
        return { ok: false, err: /fetch|network|load failed|timed? ?out/i.test(str(e && (e.message || e.code))) || W.navigator.onLine === false ? 'network' : 'error' };
      });
    }
    function errTx(r) {
      var e = r && r.err;
      if (e === 'network') return '인터넷 연결을 확인하고 한 번 더 눌러 주세요';
      if (e === 'forbidden' || e === 'staff') return '선생님 계정으로 로그인한 뒤 할 수 있어요';
      if (e === 'owner') return '올린 선생님과 원장님만 할 수 있어요';
      if (e === 'cls') return '맡은 반에만 올릴 수 있어요. 창을 닫고 «다시 불러오기»를 눌러 주세요';
      if (e === 'tried') return '방금 시작한 학생이 있어 번호는 바꿀 수 없어요. 번호를 바꾸려면 새로 올려 주세요';
      if (e === 'mock') return '모의고사 정답은 지울 수 없어요';
      if (e === 'used') return '이 정답을 쓰는 과제가 있어 문항 수와 첫 번호는 바꿀 수 없어요';
      if (e === 'none') return '지워졌거나 바뀌었어요. «다시 불러오기»를 눌러 주세요';
      if (e === 'old') return '서버 준비(SQL)를 먼저 넣어 주세요';
      if (e === 'input') return '입력을 확인해 주세요';
      return '하지 못했어요. 잠시 뒤 한 번 더 눌러 주세요';
    }
    /* 목록(바뀌었으면 true) · r = 화면이 서버를 확인하며 이미 받은 답 */
    function load(r0) {
      var my = T.gen = T.gen + 1, b0 = JSON.stringify([T.rows, T.err]);
      return (r0 ? Promise.resolve(r0) : call('lec_omr_list')).then(function (r) {
        if (my !== T.gen) return false;
        if (r.ok && isArr(r.rows)) { T.rows = r.rows; T.err = ''; } else T.err = r.err || 'error';
        if (T.rows && !rowOf(T.sel)) { T.sel = T.rows.length ? T.rows[0].id : ''; T.ask = ''; }
        return JSON.stringify([T.rows, T.err]) !== b0;
      });
    }
    function draw() {   /* 결과가 늦게 와 다시 그릴 때: 초점이 있던 단추로 되돌림 */
      var e = doc.activeElement, m = $('main'), a = e && m && m.contains(e) ? at(e, 'data-act') : '', b = a && doc.querySelectorAll('#main [data-act="' + a + '"]'), i, k = b ? [at(e, 'data-s'), at(e, 'data-v')].join('|') : '';
      o.render();
      if (!b || S.sd || m.contains(doc.activeElement)) return;
      b = doc.querySelectorAll('#main [data-act="' + a + '"]');
      for (i = 0; i < b.length; i += 1) if ([at(b[i], 'data-s'), at(b[i], 'data-v')].join('|') === k) { b[i].focus({ preventScroll: true }); return; }
    }
    function reload() { return load().then(function () { if (S.tab === 'omr') { o.render(); staff(true); } }); }
    function boxLoad() {
      return call('lec_omr_box').then(function (r) {
        if (r.ok && isArr(r.rows)) { T.box = r.rows; T.bErr = ''; } else T.bErr = r.err || 'error';
        return r;
      });
    }
    function staff(force) {
      var id = T.sel, my;
      if (!id || !rowOf(id)) return;
      if (!force && T.st && T.st.id === id) return;
      my = T.sgen = T.sgen + 1; T.stErr = '';
      call('lec_omr_staff', { p_id: id }).then(function (r) {
        if (my !== T.sgen) return;
        if (r.ok && isArr(r.rows)) T.st = { id: id, r: r }; else T.stErr = id;
        sdNew();
        if (S.tab !== 'omr') return;
        draw();
        if (T.see === id && o.see) o.see();
        T.see = '';
      });
    }

    /* ---- 목록 ---- */
    function noTx(x) { var t = str(x.no); return t + (/\d$/.test(t) ? '번' : ''); }
    function dueTx(x) { return x.due ? L.fmtDay(x.due) + '까지' : ''; }
    function meta(x) {
      var c = mine(x.cls);
      return (o.clsNames(c.length ? c : x.cls) || '반 없음') + ' · ' + noTx(x) + (x.mins ? ' · ' + x.mins + '분' : '');
    }
    function doneTx(x) {
      var all = num(x.all), d = Math.min(num(x.d), all), w = Math.max(0, num(x.t) - num(x.d));
      return all + '명 중 ' + d + '명 냄' + (w ? ' · ' + w + '명 푸는 중' : '');
    }
    function itHtml(x) {
      var on = x.id === T.sel;
      return '<button type="button" class="sx-it' + (on ? ' on' : '') + '" data-act="omSel" data-s="' + esc(x.id) + '" aria-pressed="' + (on ? 'true' : 'false') + '"><span class="t">' + esc(x.title) + (x.hidden ? ' <span class="tag t-neutral">숨김</span>' : '') + '</span>' +
        '<span class="m">' + esc(meta(x)) + '</span><span class="m">' + esc((str(x.on) > today() ? L.fmtDay(x.on) + ' 공개' : '') + (str(x.on) > today() && x.due ? ' · ' : '') + dueTx(x)) + '</span><span class="s' + (num(x.d) ? ' g' : '') + '">' + esc(doneTx(x)) + '</span></button>';
    }
    function page() {
      var a = T.rows, my = D().my.length;
      if (!isArr(a)) return '<section class="card"><p class="empty">' + (T.err ? 'OMR 과제를 불러오지 못했어요. «다시 불러오기»를 눌러 주세요.' : 'OMR 과제를 불러오는 중이에요') + '</p></section>';
      return '<div class="sx om-sx"><section class="sx-l" aria-label="올린 과제">' +
        (my ? '<button type="button" class="btn wide' + (a.length ? '' : ' fill') + '" data-act="omNew">＋ OMR 올리기</button>' : '<p class="empty">' + (adm() ? '반이 없어요. 히즈북스에서 반을 먼저 만들어 주세요.' : '맡은 반이 없어요. 히즈북스에서 반의 담당 선생님 이름을 확인해 주세요.') + '</p>') +
        (a.length ? a.map(itHtml).join('') : '<p class="empty" style="text-align:left">아직 올린 과제가 없어요.<br>모의고사는 학년과 달, 반만 고르면 돼요. 정답은 들어 있어요.</p>') +
        '</section>' + (a.length ? '<section class="card sx-r" aria-label="결과">' + resHtml() + '</section>' : '') + '</div>';
    }

    /* ---- 결과 ---- */
    function graded(r) { return num(r.s) >= 2; }
    /* 많이 틀린 차례 → [{no, ty, w 틀린 수, n 낸 수, pick 가장 많이 고른 틀린 답, pn 그 수}] */
    function topOf(st) {
      var by = {}, N = 0, out = [];
      st.rows.forEach(function (r) { if (!graded(r)) return; N += 1; (r.bad || []).forEach(function (q) { by[q] = (by[q] || 0) + 1; }); });
      (st.nos || []).forEach(function (q, i) {
        var d = (st.dist || {})[q] || [], a = str((st.ans || [])[i]).split(','), k, b = -1, m = 0;
        if (!by[q]) return;
        for (k = 1; k <= 5; k += 1) if (a.indexOf(String(k)) < 0 && num(d[k]) > m) { m = num(d[k]); b = k; }
        if (num(d[0]) > m) { m = num(d[0]); b = 0; }
        out.push({ no: q, ty: str((st.ty || [])[i]), a: str((st.ans || [])[i]), w: by[q], n: N, pick: b, pn: m, d: d });
      });
      out.sort(function (x, y) { return y.w - x.w || x.no - y.no; });
      return out;
    }
    function topHtml(st) {
      return '<ul class="om-cd om-top" aria-label="많이 틀린 문제">' + topOf(st).slice(0, 3).map(function (y) {
        return '<li><button type="button" class="om-q" data-act="omCard" data-v="' + y.no + '" aria-haspopup="dialog"><b>' + y.no + '번</b><span class="ty">' + esc(X.nm(y.ty)) + '</span><span class="w">' + y.n + '명 중 ' + y.w + '명 틀림</span></button></li>';
      }).join('') + '</ul>';
    }
    function fixed(r) { return Math.max(0, (r.bad || []).length - (r.left || []).length); }
    /* wy {번호: 막힌 곳} → {갈래: 수} · deep = {갈래와 세부: 수} */
    function cz(w, deep) { var c = {}, n, k; for (n in w || {}) { k = str(w[n]); if (X.wy(k)) { if (!deep) k = k.charAt(0); c[k] = (c[k] || 0) + 1; } } return c; }
    function add(a, b) { var k; for (k in b) a[k] = (a[k] || 0) + num(b[k]); return a; }
    function sumCz(c) { return CZ.reduce(function (n, x) { return n + num((c || {})[x[0]]); }, 0); }
    function byCz(c) {   /* 많은 차례 [갈래, 큰 글, 단위, 수] */
      return CZ.map(function (x, i) { return x.concat([num((c || {})[x[0]]), i]); }).sort(function (a, b) { return b[3] - a[3] || a[4] - b[4]; });
    }
    /* 한 곳으로 말해도 될 만큼 쏠렸는가: 가장 많은 것이 여섯 문항부터, 둘째와의 차이가 우연으로 보기 어려울 때만 */
    function lead(c) { var a = byCz(c); return sumCz(c) >= FEW && a[0][3] >= 6 && a[0][3] - a[1][3] >= Math.sqrt(a[0][3] + a[1][3]) ? a[0] : null; }
    function czTx(c, n) { return byCz(c).slice(0, n || 6).filter(function (x) { return x[3]; }).map(function (x) { return X.wy(x[0]).a + '\u00a0' + x[3]; }).join('\u00a0· '); }
    /* 세부 «요지 놓침 5 · 속뜻 놓침 2»(HTML) · k 갈래(없으면 모든 갈래) */
    function bits(c, k, m) {
      return Object.keys(c || {}).filter(function (y) { return (!k || y.charAt(0) === k) && X.wy(y).b && num(c[y]); }).sort(function (y, z) { return c[z] - c[y] || X.WO.indexOf(y.charAt(0)) - X.WO.indexOf(z.charAt(0)) || (y < z ? -1 : 1); }).slice(0, m || 9)
        .map(function (y) { return esc(X.wy(y).b) + '\u00a0<b>' + num(c[y]) + '</b>'; }).join('\u00a0· ');
    }
    function leftTx(r) { var n = (r.left || []).length; return !n ? '' : fixed(r) ? '다시 풀 문항 ' + n : '아직 다시 안 풀었어요'; }
    function whyTx(r) {   /* 표의 «왜 틀렸나»: 많은 갈래 셋까지 */
      var a = czTx(cz(r.wy), 3), l = leftTx(r);
      if (!(r.bad || []).length && !a) return '모두 맞음';
      if (a) return esc(a) + (l ? '<small>' + esc(l) + '</small>' : '');
      return esc(l || '다시 푼 문항 ' + fixed(r));
    }
    /* 한 시험의 막힌 곳: 갈래마다 한 줄 «논리 요지 놓침 22번 · 24번, 속뜻 놓침 21번» */
    function whyLs(r) {
      var w = r.wy || {}, by = {};
      Object.keys(w).map(Number).sort(function (a, b) { return a - b; }).forEach(function (n) { var k = str(w[n]), c = k.charAt(0); if (!X.wy(k)) return; by[c] = by[c] || {}; (by[c][k] = by[c][k] || []).push(n + '번'); });
      return byCz(cz(w)).filter(function (x) { return x[3]; }).map(function (x) {
        return '<span class="om-wl"><b>' + X.wy(x[0]).a + '</b> ' + Object.keys(by[x[0]]).sort(function (y, z) { return by[x[0]][z].length - by[x[0]][y].length || (y < z ? -1 : 1); }).map(function (k) { return esc((X.wy(k).b ? X.wy(k).b + ' ' : '') + by[x[0]][k].join(' · ')); }).join(', ') + '</span>';
      }).join('');
    }
    /* 다 고친 오답이 셋 이상일 때, 실수를 뺀 갈래 가운데 가장 많은 것 하나 */
    function nextTx(r, mins) {
      var b = '', m = 0, c = cz(r.wy);
      if (fixed(r) < 3) return '';
      CZ.forEach(function (x) { var v = num(c[x[0]]); if (x[0] !== 'm' && v > m) { m = v; b = x[0]; } });
      return b === 't' ? (mins ? mins + '분 재며 풀기' : '시간 재며 풀기') : NX[b] || '';
    }
    function timeTx(r) { return r.clk && num(r.used) ? X.mins(r.used) + '분' + (num(r.pz) ? ' · ' + r.pz + '번 멈춤' : '') : '시계 없이'; }
    function chkTx(r) {
      var c = r.chk;
      if (!c) return '';
      if (c.ok != null) return '확인 시험 ' + num(c.n) + '문항 중 ' + num(c.ok) + '문항 맞음';
      return num(c.s) === 1 ? '확인 시험 푸는 중' : c.pr ? '확인 시험지 뽑음' : c.on ? '확인 시험 ' + L.fmtDay(c.on) : '';
    }
    function chkSh(r) {   /* 표의 «확인 시험» */
      var c = r.chk;
      if (!c) return '–';
      if (c.ok != null) return num(c.ok) + ' / ' + num(c.n);
      return num(c.s) === 1 ? '푸는 중' : c.pr ? '시험지 뽑음' : c.on ? L.fmtDay(c.on) : '–';
    }
    function av(n) { return '<span class="om-av" aria-hidden="true">' + esc(str(n).charAt(0)) + '</span>'; }
    function nmBtn(r) { return '<button type="button" class="om-nm" data-act="omStu" data-s="' + esc(r.sid) + '" aria-haspopup="dialog">' + av(r.name) + '<span>' + esc(r.name) + '</span></button>'; }
    function okTd(ok, pt, r) { return '<td class="c2">' + (ok == null ? '–' : '<b>' + num(ok) + '</b> <small>' + (pt != null ? pt + '점' : '/ ' + num(r.n)) + '</small>') + '</td>'; }
    /* 시계를 켜고 시간 안에 다 풀었으면 lok 이 없음 = 끝까지 푼 것과 같음 · 시간을 넘겼는데 lok 이 없으면 언제 고른 답인지 모르는 것 = «–» */
    function inT(r, m) { return r.lok == null && r.clk && num(r.used) && num(r.used) <= num(m) * 60 ? [r.ok, r.pt] : [r.lok, r.lpt]; }
    function rowHtml(r, lim) {
      var q = inT(r, lim);
      return '<tr><td class="c1">' + nmBtn(r) + (r.late ? '<small class="late">늦게 냄</small>' : '') + (r.sf ? '<small class="sf">이미 풀었음</small>' : '') + '</td>' + (lim ? okTd(q[0], q[1], r) : '') + okTd(r.ok, r.pt, r) +
        '<td class="c4">' + (r.clk && num(r.used) ? X.mins(r.used) + '분' : '–') + '</td><td class="c5">' + whyTx(r) + '</td><td class="c6">' + esc(chkSh(r)) + '</td></tr>';
    }
    function resHtml() {
      var x = rowOf(T.sel), id, st, h, ok = [], no, wr = [], pub, lim;
      if (!x) return '<p class="empty">왼쪽에서 과제를 고르면 결과가 나와요.</p>';
      id = esc(x.id); st = T.st && T.st.id === x.id ? T.st.r : null;
      pub = str(x.on) > today() ? L.fmtDay(x.on) + ' 공개' : '';
      if (st) { st.rows.sort(function (a, b) { return o.cmpKo(a.name, b.name); }); ok = st.rows.filter(graded); wr = ok.filter(function (r) { return (r.bad || []).length; }); }
      h = '<div class="sx-hd om-hd"><div class="sx-tt"><h2>' + esc(x.title) + '</h2>' + (x.hidden ? '<span class="tag t-neutral">숨김 · 학생에게 안 보여요</span>' : '') + '<span class="mut">' + esc([meta(x), pub, dueTx(x)].filter(function (t) { return t; }).join(' · ') + byTx(x)) + '</span></div>' +
        (wr.length ? '<div class="om-ac"><button type="button" class="btn fill" data-act="omPrn" data-v="chk"' + (T.prn ? ' disabled' : '') + '>확인 시험지 모두 뽑기</button><button type="button" class="btn" data-act="omPrn" data-v="err"' + (T.prn ? ' disabled' : '') + '>오답 시험지</button></div>' : '') + '</div>';
      h += '<div class="om-su">' + (st && st.rows.length ? '<p class="om-ln">' + st.rows.length + '명 중 ' + ok.length + '명 냄</p>' : '') + (wr.length ? '<p>확인 시험지는 뽑으면 학생 앱에도 바로 열려요</p>' : '') +
        (can(x) ? '<div class="sx-ac"><button type="button" class="btn sm txt" data-act="omEdit" data-s="' + id + '">고치기</button><button type="button" class="btn sm txt" data-act="omHide" data-s="' + id + '" data-v="' + (x.hidden ? '0' : '1') + '">' + (x.hidden ? '다시 보이기' : '숨기기') + '</button><button type="button" class="btn sm txt" data-act="omDelAsk" data-s="' + id + '">지우기</button></div>' : '') + '</div>';
      if (T.ask === x.id && can(x)) {
        h += '<div class="box coral sx-ask" role="alert"><p>' + esc('«' + x.title + '»' + o.eul(x.title) + ' 지울까요? ' + (num(x.t) ? '학생 ' + x.t + '명의 답과 걸린 시간, 다시 푼 오답, 확인 시험 결과가 함께 지워지고 되돌릴 수 없어요.' : '아직 시작한 학생이 없어요. 학생 앱에서 바로 사라지고 되돌릴 수 없어요.')) + '</p><div class="sx-row"><button type="button" class="btn sm warn" data-act="omDelYes" data-s="' + id + '">지우기</button><button type="button" class="btn sm" data-act="omDelNo">그만두기</button></div></div>';
      }
      if (!st) return h + '<p class="empty">' + (T.stErr === x.id ? '결과를 불러오지 못했어요. «다시 불러오기»를 눌러 주세요.' : '결과를 불러오는 중이에요') + '</p>';
      if (!st.rows.length) return h + '<p class="empty">이 반에 학생이 없어요.</p>';
      no = st.rows.filter(function (r) { return !graded(r); });
      if (ok.length) {
        lim = ok.some(function (r) { return inT(r, x.mins)[0] != null; }) ? num(x.mins) : 0;
        h += (wr.length ? topHtml(st) : '<p class="om-nt">틀린 문항이 없어서 뽑을 시험지가 없어요.</p>') +
          '<div class="om-cd om-tb"><table class="om-t res"><thead><tr><th scope="col" class="c1">학생</th>' + (lim ? '<th scope="col" class="c2">' + num(x.mins) + '분 안에</th>' : '') + '<th scope="col" class="c2">' + (lim ? '끝까지' : '맞은 수') + '</th><th scope="col" class="c4">걸린 시간</th><th scope="col" class="c5">왜 틀렸나</th><th scope="col" class="c6">확인 시험</th></tr></thead><tbody>' + ok.map(function (r) { return rowHtml(r, lim); }).join('') + '</tbody></table></div>';
      } else h += '<p class="om-nt">아직 낸 학생이 없어요. 학생이 채점하면 많이 틀린 문제와 시험지 뽑기가 여기에 나와요.</p>';
      if (no.length) h += '<h3 class="om-h">안 낸 학생 ' + no.length + '명</h3><ul class="om-no">' + no.map(function (r) { return '<li>' + nmBtn(r) + (r.sf ? '이미 풀었음 · ' + num(r.sf.ok) + ' / ' + num(r.sf.n) : num(r.s) === 1 ? '푸는 중' : '시작 전') + '</li>'; }).join('') + '</ul>';
      return h;
    }

    /* ---- 서랍 ---- */
    function is(t) { return /^om(r|key|card|stu)$/.test(str(t)); }
    function head(t, sub) {
      return '<div class="dh"><div class="dt"><h2 id="sd-t">' + esc(t) + '</h2>' + (sub ? '<p class="mut">' + esc(sub) + '</p>' : '') + '</div><button type="button" class="x" data-act="sdClose" aria-label="닫기">×</button></div><div class="db om-sd">';
    }
    function fr(lb, body, top, id) { return '<div class="om-r' + (top ? ' t' : '') + '"' + (id ? ' id="' + id + '"' : '') + '><span class="om-l">' + lb + '</span><div class="om-v">' + body + '</div></div>'; }
    function dis() { return S.sd && S.sd.busy ? ' disabled' : ''; }
    function chip(act, v, lb, on, more) {
      return '<button type="button" class="chip' + (on ? ' on' : '') + '" aria-pressed="' + (on ? 'true' : 'false') + '" data-act="' + act + '" data-v="' + esc(v) + '"' + dis() + '>' + esc(lb) + (more || '') + '</button>';
    }
    function chips(lb, a) { return '<div class="chips" role="group" aria-label="' + lb + '">' + a.join('') + '</div>'; }
    function foot(sum, btn, act, more) {
      return '</div><div class="edfoot"><p class="msg bad" id="om-msg" role="alert">' + esc(S.sd.msg || '') + '</p><div class="sx-row"><span class="mut sm" id="om-sum">' + esc(sum) + '</span><span class="sp"></span>' + (more || '') +
        '<button type="button" class="btn txt" data-act="omStop"' + dis() + '>그만두기</button><button type="button" class="btn fill" id="om-go" data-act="' + act + '"' + dis() + '>' + esc(btn) + '</button></div></div>';
    }
    function say(m) { var e = $('om-msg'); S.sd.msg = m; if (e) e.textContent = m; }
    function sdHtml() { var t = S.sd.t; return t === 'omr' ? form() : t === 'omkey' ? keyForm() : t === 'omcard' ? cardHtml() : stuHtml(); }
    function re(sel) { S.sd.msg = ''; o.paintSd(sel); }

    /* 지금 고른 시험: 모의고사 · 전에 넣은 것 = 보관함 줄, 새로 넣는 것 = 글 칸에서 읽은 것 */
    function isNew(sd) { return !sd.id && sd.src !== 'mock' && sd.nw; }
    function read(sd) {   /* 정답 글 → sd.a(정답) · sd.n1(첫 번호) */
      var r = parse(sd.txt, sd.how || undefined);
      sd.p = r;
      sd.a = r.a.map(all5);
      if (r.how !== 'seq' && r.a.length) sd.n1 = r.no1;
      if (sd.t === 'omkey' && sd.used && sd.a.length && sd.a.length < sd.n0) while (sd.a.length < sd.n0) sd.a.push('');
      if (sd.c >= sd.a.length) sd.c = -1;
    }
    function keyNow(sd) {
      var k;
      if (isNew(sd)) return sd.a.length ? { id: '', kd: sd.src, title: trim(sd.kt), no1: sd.n1, n: sd.a.length, mins: null } : null;
      k = keyOf(sd.key);
      return k ? { id: k.id, kd: k.kd, title: k.kd === 'mock' && k.y && k.m && k.g && !/모의고사|수능|평가/.test(str(k.title)) ? k.y + '년 ' + k.m + '월 ' + k.g + ' 모의고사' : k.title, no1: num(k.no1) || 1, n: num(k.n), mins: k.mins, q: k.q, au: k.au } : null;
    }
    function full45(k) { return k.kd === 'mock' && k.no1 === 1 && k.n === 45; }
    function nosNow(sd) {   /* {a:[번호]} | {e:'할 말'} */
      var k = keyNow(sd), a, all, bad;
      if (sd.lock) return { a: sd.nos };
      if (!k) return { e: '' };
      all = range(k.no1, k.n);
      if (sd.nm === 'read' && full45(k)) return { a: range(18, 28) };
      if (sd.nm === 'lis' && full45(k)) return { a: range(1, 17) };
      if (sd.nm !== 'own') return { a: all };
      if (!trim(sd.nt)) return { e: '풀 번호를 적어 주세요' };
      a = nosOf(sd.nt);
      if (!a) return { e: '번호를 «20~24, 29~41»처럼 적어 주세요' };
      bad = a.filter(function (q) { return all.indexOf(q) < 0; });
      if (bad.length) return { e: X.nosTx(bad) + '번은 이 시험에 없어요. ' + X.nosTx(all) + '번 안에서 적어 주세요' };
      return { a: a };
    }
    function minsAuto(sd) {
      var k = keyNow(sd), n = nosNow(sd).a;
      if (!k || !n || !n.length) return null;
      return k.kd === 'mock' ? minsOf('mock', n) : num(k.mins) || null;
    }
    function minsNow(sd) { return sd.mv === 'off' ? null : sd.mv ? sd.mv : minsAuto(sd); }
    function titleNow(sd) { var k = keyNow(sd); return sd.tt != null ? trim(sd.tt) : k ? k.title : ''; }
    function clsIds() { return live(o.sxClsAll().filter(function (c) { return !!S.sd.cls[c]; })); }
    function sumTx(sd) {
      var t = titleNow(sd), c = clsIds(), n = nosNow(sd).a;
      return t && c.length && n && n.length ? t + ' → ' + o.clsNames(c) + ' · ' + n.length + '문항' : '';
    }

    function clsRow() {
      var ids = o.sxClsAll();
      return fr('반', ids.length ? '<div class="chips" role="group" aria-label="반">' + ids.map(function (c) {
        var on = !!S.sd.cls[c];
        return '<button type="button" class="chip' + (on ? ' on' : '') + '" aria-pressed="' + (on ? 'true' : 'false') + '" data-act="omCls" data-c="' + esc(c) + '"' + dis() + '>' + esc(D().cname[c] || '지워진 반') + '</button>';
      }).join('') + '</div>' : '<span class="mut">' + (adm() ? '반이 없어요. 히즈북스에서 반을 먼저 만들어 주세요.' : '맡은 반이 없어요. 히즈북스에서 반의 담당 선생님 이름을 확인해 주세요.') + '</span>');
    }
    function gradesOf(list) { return GR.filter(function (g) { return list.some(function (k) { return k.g === g; }); }); }
    function mocks() { return (T.box || []).filter(function (k) { return k.kd === 'mock'; }); }
    function yearsOf(g) { var y = []; mocks().forEach(function (k) { if (k.g === g && y.indexOf(num(k.y)) < 0) y.push(num(k.y)); }); return y.sort(function (a, b) { return b - a; }); }
    function mockRows(sd) {
      var ys = yearsOf(sd.gr), list;
      if (ys.indexOf(sd.yr) < 0) sd.yr = ys[0] || 0;
      list = mocks().filter(function (k) { return k.g === sd.gr && num(k.y) === sd.yr; }).sort(function (a, b) { return num(a.m) - num(b.m); });
      return fr('학년', chips('학년', gradesOf(mocks()).map(function (g) { return chip('omGr', g, g, g === sd.gr); }))) +
        (sd.gr ? fr('연도', chips('연도', ys.filter(function (y, i) { return sd.more || i < 4 || y === sd.yr; }).map(function (y) { return chip('omYr', y, y + '년', y === sd.yr); }).concat(ys.length > 4 && !sd.more ? [chip('omMore', '1', '지난 연도 더', false)] : []))) +
        fr('시험', chips('시험', list.map(function (k) {
          var s = (num(k.q) ? ['지문'] : []).concat(k.au ? ['듣기'] : []);
          return chip('omKey', k.id, k.m ? k.m + '월' : k.title, k.id === sd.key, s.length ? '<span class="om-up">' + s.join(' · ') + ' 있음</span>' : '');
        }))) : '');
    }
    function oldRows(sd) {
      var a = (T.box || []).filter(function (k) { return k.kd === sd.src; }), b = sd.more ? a : a.filter(function (k, i) { return i < 6 || k.id === sd.key; });
      return fr('넣어 둔 것', '<ul class="om-kl">' + b.map(function (k) {
        return '<li><button type="button" class="om-k' + (k.id === sd.key ? ' on' : '') + '" aria-pressed="' + (k.id === sd.key ? 'true' : 'false') + '" data-act="omKey" data-v="' + esc(k.id) + '"' + dis() + '>' + esc(k.title) + '<small>' + esc(num(k.n) + '문항 · ' + X.nosTx(range(num(k.no1) || 1, num(k.n))) + '번' + (k.by && k.by !== S.me.name ? ' · ' + o.who(k.by) : '')) + '</small></button></li>';
      }).join('') + '</ul>' + (b.length < a.length ? '<button type="button" class="btn sm txt" data-act="omMore">모두 보기 ' + a.length + '개</button>' : ''), true);
    }
    /* 정답 글 칸 · 아래에 번호와 답 */
    function n1Html(sd) {
      return sd.used ? '<span id="om-n1t">' + sd.n1 + '번</span> <span class="mut">쓰는 과제가 있어 그대로예요</span>' : sd.p && sd.p.how !== 'seq' && sd.a.length ? '<span id="om-n1t">' + sd.n1 + '번</span> <span class="mut">글에 적힌 번호대로 읽었어요</span>' :
        '<input type="text" class="om-in s" id="om-n1" inputmode="numeric" maxlength="3" autocomplete="off" aria-label="첫 번호" value="' + esc(sd.n1) + '"' + dis() + '>';
    }
    function ansLb(v) { return v === '' ? '?' : v === '-' ? '주관식' : v === '*' ? '모두' : v.split(',').map(function (x) { return X.N[x - 1]; }).join(''); }
    function gridHtml(sd) {
      return sd.a.map(function (v, i) {
        var no = sd.n1 + i, on = sd.c === i;
        return '<button type="button" class="om-c' + (v === '' ? ' e' : '') + (on ? ' on' : '') + '" data-act="omCell" data-i="' + i + '" tabindex="' + (on || (sd.c < 0 && !i) ? 0 : -1) + '" aria-label="' + no + '번 정답 ' + (v === '' ? '없음' : v === '*' ? '모두 맞음' : ansLb(v)) + '"' + dis() + '><i>' + no + '</i><b' + (ansLb(v).length > 1 ? ' class="t"' : '') + '>' + ansLb(v) + '</b></button>';
      }).join('');
    }
    function cellHtml(sd) {
      var i = sd.c, v = sd.a[i], a;
      if (i < 0 || v === undefined) return '';
      a = v === '*' || v === '-' || v === '' ? [] : v.split(',');
      return '<div class="om-ce"><p><b>' + (sd.n1 + i) + '번</b> 정답이 둘이면 둘 다 누르세요</p>' + chips((sd.n1 + i) + '번 정답', X.N.map(function (t, k) { return chip('omAns', k + 1, '', a.indexOf(String(k + 1)) >= 0, '<span class="om-cn">' + t + '</span>'); })
        .concat([chip('omAns', '*', '모두 맞음', v === '*'), chip('omAns', '-', '주관식', v === '-')])) + '</div>';
    }
    function ansNote(sd) {   /* 글 칸 아래 한두 줄: 몇 문항인지 · 살펴볼 것(갈색) */
      var p = sd.p, a = sd.a, no = [], es = 0, t;
      function warn(x) { return '<br><i>' + esc(x) + '</i>'; }
      if (!trim(sd.txt)) return '';
      if (!a.length) return '<i>읽은 정답이 없어요. 1에서 5까지의 숫자로 넣어 주세요.</i>';
      a.forEach(function (v, i) { if (v === '') no.push(sd.n1 + i); if (v === '-') es += 1; });
      t = '<b>' + a.length + '문항</b> · ' + sd.n1 + '번부터 ' + (sd.n1 + a.length - 1) + '번까지' + (es ? ' · 주관식 ' + es + '문항은 채점에서 빠져요' : '');
      if (p.bad.length) t += warn('못 읽은 말: ' + p.bad.join(', ') + '. 그 자리를 확인해 주세요.');
      if (no.length) t += warn(X.nosTx(no) + '번 정답이 없어요. 칸을 눌러 넣어 주세요. 그대로 두면 채점에서 빠져요.');
      if (p.amb && !sd.how) t += warn('번호와 답이 번갈아 있는 글로 읽었어요. 답만 차례로 친 것이면 눌러 주세요.') + '<br><button type="button" class="btn sm" data-act="omHow" data-v="seq">답만 차례로 읽기</button>';
      else if (sd.amb) t += '<br><button type="button" class="btn sm" data-act="omHow" data-v="' + (sd.how === 'seq' ? 'pair' : 'seq') + '">' + (sd.how === 'seq' ? '번호와 답으로 읽기' : '답만 차례로 읽기') + '</button>';
      return t;
    }
    function ansRows(sd) {
      var n = ansNote(sd);
      return fr('정답', '<textarea class="om-ta" id="om-tx" rows="3" spellcheck="false" autocomplete="off" aria-label="정답" aria-describedby="om-an" placeholder="31524 12345처럼 이어서 치거나 붙여 넣으세요"' + (S.sd.busy ? ' readonly' : '') + '>' + esc(sd.txt) + '</textarea>' +
        '<p class="om-an" id="om-an" aria-live="polite">' + n + '</p><div class="om-gd" id="om-gd" role="group" aria-label="번호와 정답">' + gridHtml(sd) + '</div><div id="om-ce">' + cellHtml(sd) + '</div>', true) +
        fr('첫 번호', '<div class="om-d1" id="om-n1w">' + n1Html(sd) + '</div>');
    }
    function tyLb(t) { return X.nm(t) + (t === 'R13' ? '(낱말)' : t === 'R14' ? '(구와 절)' : ''); }
    function moreRow(sd) {
      function op(v, lb, on) { return '<option value="' + v + '"' + (on ? ' selected' : '') + '>' + esc(lb) + '</option>'; }
      var ty = X.types();
      return fr('학년과 유형', '<div class="om-d1"><select class="om-in" id="om-g" aria-label="학년"' + dis() + '>' + op('', '학년 안 고름', !sd.g) + GR.map(function (g) { return op(g, g, sd.g === g); }).join('') + '</select>' +
        '<select class="om-in" id="om-ty" aria-label="유형"' + dis() + '>' + (sd.mix ? op('=', '유형은 그대로', sd.ty === '=') : '') + op('', '여러 유형', !sd.ty) + ['R', 'L'].map(function (c) { return '<optgroup label="' + (c === 'R' ? '독해' : '듣기') + '">' + ty.filter(function (t) { return t.charAt(0) === c; }).map(function (t) { return op(t, tyLb(t), sd.ty === t); }).join('') + '</optgroup>'; }).join('') + '</select></div>' +
        '<p class="mut" style="margin-top:6px">안 골라도 돼요. 한 유형만 모은 문제집이면 고르세요. 확인 시험지에 같은 유형의 새 지문이 들어가요.</p>', true);
    }
    function nosRow(sd) {
      var k = keyNow(sd), r, m;
      if (sd.lock) return fr('번호', '<p>' + esc(X.nosTx(sd.nos)) + '번 · ' + sd.nos.length + '문항</p>' + (sd.t0 ? '<p class="mut">시작한 학생이 ' + sd.t0 + '명 있어 번호는 그대로예요. 번호를 바꾸려면 새로 올려 주세요.</p>' : ''));
      if (!k) return '';
      r = nosNow(sd);
      m = full45(k) ? [['all', '전체 1~45'], ['read', '독해 18~45'], ['lis', '듣기 1~17'], ['own', '직접']] : [['all', '전체 ' + X.nosTx(range(k.no1, k.n))], ['own', '직접']];
      return fr('번호', chips('번호', m.map(function (x) { return chip('omNm', x[0], x[1], (sd.nm === x[0]) || (x[0] === 'all' && !full45(k) && sd.nm !== 'own')); })) +
        (sd.nm === 'own' ? '<div class="om-d1" style="margin-top:8px"><input type="text" class="om-in" id="om-nt" style="flex:1 1 220px;min-width:0" maxlength="120" autocomplete="off" aria-label="풀 번호" placeholder="20~24, 29~41" value="' + esc(sd.nt) + '"' + dis() + '><span id="om-nn">' + (r.a ? r.a.length + '문항' : '') + '</span></div>' : ''), true);
    }
    function minsHtml(sd) {
      var m = minsNow(sd);
      return chips('시간', [chip('omClk', '1', '시간 재기', m != null), chip('omClk', '0', '시계 없음', m == null)]) +
        (m == null ? '' : '<span class="om-sg"><button type="button" class="btn sm om-st" data-act="omMin" data-v="-5" aria-label="5분 줄이기"' + (m <= 5 ? ' disabled' : dis()) + '>－ 5분</button><span class="om-mv" aria-live="polite">' + m + '분</span><button type="button" class="btn sm om-st" data-act="omMin" data-v="5" aria-label="5분 늘리기"' + (m >= 180 ? ' disabled' : dis()) + '>＋ 5분</button></span>');
    }
    function dayRow(sd) {
      return fr('공개일', '<input type="date" class="om-in" id="om-on" aria-label="공개일" value="' + esc(sd.on) + '"' + dis() + '>') +
        fr('마감일', '<div class="om-d1"><input type="date" class="om-in" id="om-due" aria-label="마감일" value="' + esc(sd.due) + '"' + dis() + '><span class="mut">비워 두면 마감이 없어요</span></div>');
    }
    function form() {
      var sd = S.sd, ed = !!sd.id, h, k, old;
      h = head(ed ? 'OMR 과제 고치기' : 'OMR 채점 올리기', '');
      if (!ed) h += '<div class="vseg om-tabs" role="group" aria-label="무엇을 풀지 고르기">' + ['mock', 'book', 'own'].map(function (v) { return '<button type="button" class="vsg' + (sd.src === v ? ' on' : '') + '" aria-pressed="' + (sd.src === v ? 'true' : 'false') + '" data-act="omSrc" data-v="' + v + '"' + dis() + '>' + KN[v] + '</button>'; }).join('') + '</div>';
      if (!isArr(T.box)) return h + '<p class="empty">' + (T.bErr ? '시험 목록을 불러오지 못했어요. <button type="button" class="btn sm" data-act="omBox">다시 불러오기</button>' : '시험 목록을 불러오는 중이에요') + '</p></div>';
      k = keyNow(sd);
      h += '<div class="om-g">';
      if (ed) h += fr('시험', esc(k ? k.title : sd.title0) + (k && canKey(keyOf(sd.key)) ? ' <button type="button" class="btn sm txt" data-act="omKed" data-v="' + esc(sd.key) + '">정답 고치기</button>' : ''));
      else if (sd.src === 'mock') {
        if (!mocks().length) return h + fr('시험', '<span class="mut">들어 있는 모의고사가 아직 없어요.</span>') + '</div></div>';
        h += mockRows(sd);
      } else {
        old = T.box.some(function (x) { return x.kd === sd.src; });
        if (old) h += fr('시험', chips('시험', [chip('omNw', '0', '전에 넣은 것', !sd.nw), chip('omNw', '1', '새로 넣기', sd.nw)]));
        if (sd.nw) h += fr('이름', '<input type="text" class="om-in w" id="om-kt" maxlength="60" autocomplete="off" aria-label="이름" placeholder="학생에게 보일 이름" value="' + esc(sd.kt) + '"' + dis() + '>') + ansRows(sd) + moreRow(sd);
        else h += oldRows(sd);
      }
      if (!ed && k && k.id && canKey(keyOf(k.id))) h += fr('들어 있는 정답', '<button type="button" class="btn sm txt" style="padding-left:0" data-act="omKed" data-v="' + esc(k.id) + '"' + dis() + '>정답 보기 · 고치기</button>');
      h += '</div>';
      if (!ed && !k && !isNew(sd)) return h + (sd.src !== 'mock' || sd.gr ? '<div class="om-g">' + clsRow() + '</div>' : '') + foot('', '올리기', 'omPut');
      h += '<div class="om-g" id="om-g2">' + g2(sd) + '</div><div class="om-g">' + clsRow() + dayRow(sd) +
        (isNew(sd) ? '' : fr('과제 이름', '<input type="text" class="om-in w" id="om-tt" maxlength="60" autocomplete="off" aria-label="과제 이름" value="' + esc(sd.tt != null ? sd.tt : k ? k.title : sd.title0) + '"' + dis() + '>')) + '</div>';
      return h + foot(sumTx(sd), sd.busy ? (ed ? '저장하는 중' : '올리는 중') : ed ? '저장' : '올리기', 'omPut');
    }
    function g2(sd) { var n = nosRow(sd); return n ? n + fr('시간', '<div class="om-d1" id="om-mn">' + minsHtml(sd) + '</div>') : fr('번호', '<span class="mut">정답을 넣으면 번호가 나와요</span>'); }
    /* 글을 치는 동안: 다시 그리지 않고 읽은 결과만 바꿈(커서 그대로) */
    function ansNow(keepN1) {
      var sd = S.sd, e = $('om-an'), n = ansNote(sd);
      if (!e) return;
      e.innerHTML = n;
      $('om-gd').innerHTML = gridHtml(sd); $('om-ce').innerHTML = cellHtml(sd);
      if (!keepN1) $('om-n1w').innerHTML = n1Html(sd);
      if ($('om-g2')) $('om-g2').innerHTML = g2(sd);
      sumNow();
    }
    function sumNow() { var e = $('om-sum'); if (e && S.sd.t === 'omr') e.textContent = sumTx(S.sd); if (S.sd.msg) say(''); }

    /* 이번에 고른 값 = 다음에 먼저 나옴 */
    function last() { var v; try { v = JSON.parse(W.localStorage.getItem(KEEP) || 'null'); } catch (e) { v = null; } return v && typeof v === 'object' ? v : {}; }
    function keep(sd) { try { W.localStorage.setItem(KEEP, JSON.stringify({ src: sd.src, gr: sd.gr, nm: sd.nm, nt: sd.nm === 'own' ? sd.nt : '', cls: clsIds() })); } catch (e) { /* 저장 못 해도 올리기는 그대로 */ } }
    function grGuess() {   /* 맡은 반 이름에 든 학년이 하나뿐이면 그 학년 */
      var g = '', ok = D().my.length > 0;
      D().my.forEach(function (c) { var m = /(중|고)(?:등)?(?:학교)?\s*([1-3])(?!\s*반)/.exec(str(c.name)), v = m ? m[1] + m[2] : ''; if (!v || (g && g !== v)) ok = false; g = v; });
      return ok ? g : '';
    }
    function setGr(sd, want) {
      var a = gradesOf(mocks());
      sd.gr = a.indexOf(want) >= 0 ? want : a.indexOf(grGuess()) >= 0 ? grGuess() : a.length === 1 ? a[0] : '';
    }
    function blank(x) {
      return { t: 'omr', id: x ? x.id : '', src: 'mock', key: x ? x.key : '', gr: '', yr: 0, more: false, nw: false, kt: '', txt: '', how: '', amb: false, p: null, a: [], n1: 1, c: -1, g: '', ty: '', mix: false,
        nm: 'all', nt: '', mv: null, tt: null, title0: x ? x.title : '', cls: {}, on: today(), due: '', hidden: !!(x && x.hidden), lock: false, nos: [], t0: 0, busy: false, msg: '', dup: '' };
    }
    function open(id) {
      var x = id ? rowOf(id) : null, sd, w = last(), c;
      if (id && !x) return;
      o.closeDrawer(); o.closeEditor();
      sd = S.sd = blank(x);
      if (x) {
        sd.src = x.kd; sd.on = str(x.on); sd.due = str(x.due); sd.tt = x.title; sd.mv = x.mins ? num(x.mins) : 'off'; sd.t0 = num(x.t);
        live(x.cls).forEach(function (q) { sd.cls[q] = true; });
        sd.nos = nosIn(x) || []; sd.lock = true;   /* 보관함이 와서 번호를 다시 고를 수 있을 때 풂 */
      } else {
        if (KN[w.src]) sd.src = w.src;
        if (/^(all|read|lis|own)$/.test(str(w.nm))) { sd.nm = w.nm; sd.nt = str(w.nt); }
        c = D().myIds; (isArr(w.cls) ? w.cls : []).forEach(function (q) { if (c.indexOf(q) >= 0 && D().cname[q]) sd.cls[q] = true; });
        if (!clsIds().length && c.length === 1) sd.cls[c[0]] = true;
        sd.wantG = str(w.gr);
      }
      ready(sd);
      o.paintSd(x ? '#om-tt' : sd.gr ? '[data-act="omGr"].on' : '.vsg.on');
      boxLoad().then(function () { if (S.sd === sd && !sd.busy && !sd.rd) { ready(sd); o.paintSd(x ? '#om-tt' : sd.gr ? '[data-act="omGr"].on' : '.vsg.on'); } });
    }
    function ready(sd) {   /* 시험 목록이 온 뒤 한 번 */
      var k, all;
      if (!isArr(T.box) || sd.rd) return;
      sd.rd = true;
      if (!sd.id) { setGr(sd, sd.wantG); srcSet(sd, sd.src, true); return; }
      k = keyOf(sd.key);
      if (!k || sd.t0) return;
      sd.lock = false; all = X.nosTx(range(num(k.no1) || 1, num(k.n)));
      sd.nm = str(X.nosTx(sd.nos)) === all ? 'all' : full45(keyNow(sd)) && X.nosTx(sd.nos) === '18~45' ? 'read' : full45(keyNow(sd)) && X.nosTx(sd.nos) === '1~17' ? 'lis' : 'own';
      sd.nt = sd.nm === 'own' ? X.nosTx(sd.nos) : '';
      if (sd.mv === minsAuto(sd)) sd.mv = null;
    }
    function srcSet(sd, v, first) {
      sd.src = v; sd.key = ''; sd.more = false; sd.tt = null; sd.mv = null; sd.c = -1;
      if (!first) { sd.nm = 'all'; sd.nt = ''; }
      sd.nw = v !== 'mock' && !(T.box || []).some(function (k) { return k.kd === v; });
      if (v !== 'mock') { sd.nm = 'all'; sd.nt = ''; }
    }
    function keyBad(sd) {   /* 새로 넣거나 고치는 정답에서 막을 것 */
      if (!trim(sd.kt)) return ['이름을 적어 주세요', '#om-kt'];
      if (!sd.a.length) return ['정답을 넣어 주세요', '#om-tx'];
      if (!sd.a.some(function (v) { return v !== '' && v !== '-'; })) return ['채점할 정답이 하나도 없어요', '#om-tx'];
      if (!(sd.n1 >= 1) || sd.n1 > NO1) return ['첫 번호를 1에서 ' + NO1 + ' 사이로 적어 주세요', '#om-n1'];
      return null;
    }
    function goTo(sel) { var e = $('sd') && $('sd').querySelector(sel); if (e) e.focus(); }
    function keyData(sd) {
      return { title: trim(sd.kt), g: sd.g, no1: sd.n1, n: sd.a.length, ans: sd.a, ty: sd.a.map(function (v, i) { return sd.ty === '=' ? str(sd.ty0[i]) : sd.ty; }) };
    }
    function put() {
      var sd = S.sd, nw = isNew(sd), c = clsIds(), k, n, b, t, p, dp, q;
      if (sd.busy || !isArr(T.box)) return;
      if (nw && (b = keyBad(sd))) { say(b[0]); goTo(b[1]); return; }
      k = keyNow(sd);
      if (!k && !sd.id) { say(sd.src !== 'mock' ? '올릴 시험을 골라 주세요' : sd.gr ? '몇 월 시험인지 골라 주세요' : '학년을 골라 주세요'); return; }
      n = nosNow(sd);
      if (!n.a || !n.a.length) { say(n.e || '풀 번호를 골라 주세요'); goTo('#om-nt'); return; }
      if (!c.length) { say('반을 골라 주세요'); goTo('[data-act="omCls"]'); return; }
      if (!isDay(sd.on)) { say('공개일을 골라 주세요'); goTo('#om-on'); return; }
      if (sd.due && !isDay(sd.due)) { say('마감일을 다시 골라 주세요'); goTo('#om-due'); return; }
      if (sd.due && sd.due < sd.on) { say('마감일이 공개일보다 빨라요. 다시 골라 주세요'); goTo('#om-due'); return; }
      t = nw ? trim(sd.kt) : titleNow(sd);
      if (!t) { say('과제 이름을 적어 주세요'); goTo('#om-tt'); return; }
      if (!sd.id && k.id) {
        q = k.id + '|' + c.join('|');
        dp = c.filter(function (z) { return (T.rows || []).some(function (y) { return y.key === k.id && (y.cls || []).indexOf(z) >= 0; }); });
        if (dp.length && sd.dup !== q) { sd.dup = q; say(o.clsNames(dp) + '에는 이미 올렸어요. 한 번 더 누르면 하나 더 올라가요'); return; }
      }
      p = { key: k ? k.id : sd.key, title: t, nos: n.a, mins: minsNow(sd), cls: c, on: sd.on, due: sd.due || null, hidden: sd.hidden };
      if (sd.id) p.id = sd.id;
      if (!sd.id) keep(sd);
      sd.busy = true; sd.msg = ''; o.paintSd('#om-go');
      function fail(r) {
        sd.busy = false;
        if (r.err === 'tried') { sd.lock = true; sd.nos = nosIn(rowOf(sd.id) || {}) || sd.nos; }
        if (S.sd === sd) { sd.msg = errTx(r); o.paintSd('#om-go'); } else o.toast(errTx(r), true);
        if (r.err === 'network' || r.err === 'tried' || r.err === 'none') reload();
      }
      (nw ? call('lec_omr_key_put', { p_d: keyNew(sd) }) : Promise.resolve({ ok: true, id: p.key })).then(function (r) {
        if (!r.ok) { fail(r); return; }
        if (nw) {   /* 정답은 들어갔음: 과제 올리기가 실패해 다시 눌러도 정답이 둘 생기지 않게 */
          p.key = r.id; sd.key = r.id; sd.nw = false; sd.tt = t;
          if (sd.mv == null) sd.mv = p.mins || 'off';
          T.box.unshift({ id: r.id, kd: sd.src, g: sd.g, title: t, n: sd.a.length, no1: sd.n1, mins: null, q: 0, qn: [], au: false, by: S.me.name, mine: true });
        }
        call('lec_omr_put', { p_d: p }).then(function (z) {
          if (!z.ok) { fail(z); return; }
          sd.busy = false; T.sel = z.id || sd.id; T.st = null; T.ask = '';
          if (S.sd === sd) { T.from = '#main [data-act="omSel"][data-s="' + T.sel + '"]'; S.tab = 'omr'; o.close(); }
          o.toast(sd.id ? '고쳤어요' : p.on > today() ? '올렸어요 · ' + L.fmtDay(p.on) + '에 학생에게 보여요' : '올렸어요');
          load().then(function () { o.render(); staff(true); if (T.sel) o.focus('omSel', T.sel); });
          if (nw) boxLoad();
        });
      });
    }
    function keyNew(sd) { var d = keyData(sd); d.kd = sd.src; d.mins = null; return d; }

    /* ---- 들어 있는 정답 고치기(모의고사는 원장님만 · 다른 것은 넣은 사람과 원장님) ---- */
    function keyOpen(id) {
      var back = S.sd && S.sd.t === 'omr' ? S.sd : null, sd;
      sd = S.sd = { t: 'omkey', id: id, back0: back, load: true, kt: '', txt: '', how: '', amb: false, p: null, a: [], n1: 1, c: -1, g: '', ty: '', ty0: [], mix: false, cls: back ? back.cls : {}, busy: false, msg: '', used: 0, n0: 0, kd: '' };
      o.paintSd('.x');
      call('lec_omr_key_get', { p_id: id }).then(function (r) {
        var t;
        if (S.sd !== sd) return;
        sd.load = false;
        if (!r.ok) { sd.msg = errTx(r); sd.fail = true; o.paintSd('.x'); return; }
        sd.kd = r.kd; sd.kt = str(r.title); sd.g = str(r.g); sd.used = num(r.used); sd.n0 = num(r.n); sd.n1 = num(r.no1) || 1; sd.no0 = sd.n1; sd.ty0 = r.ty || [];
        t = (r.ty || []).filter(function (v, i, a) { return a.indexOf(v) === i; });
        sd.mix = t.length > 1; sd.ty = sd.mix ? '=' : str(t[0]);
        sd.a = (r.ans || []).map(function (v) { return str(v); }); sd.a0 = sd.a.slice();
        t = ansText(sd.a, sd.n1); sd.txt = t.t; sd.how = t.how; read(sd);
        o.paintSd('#om-tx');
      });
    }
    function keyForm() {
      var sd = S.sd, h = head('정답 고치기', sd.kt), del = '';
      if (sd.load || sd.fail) return h + '<p class="empty">' + esc(sd.msg || '정답을 불러오는 중이에요') + '</p></div>';
      if (sd.used) h += '<p class="om-nt" style="margin:0 0 12px">과제 ' + sd.used + '개가 이 정답을 써요. 고치면 이미 채점한 결과도 함께 바뀌어요.</p>';
      if (sd.ask) h += '<div class="box coral sx-ask om-fx" role="alert"><p>' + esc('«' + sd.kt + '» 정답을 지울까요? 되돌릴 수 없어요.') + '</p><div class="sx-row"><button type="button" class="btn sm warn" data-act="omKdelYes"' + dis() + '>지우기</button><button type="button" class="btn sm" data-act="omKdelNo"' + dis() + '>그만두기</button></div></div>';
      h += '<div class="om-g">' + (sd.kd === 'mock' ? fr('이름', esc(sd.kt)) : fr('이름', '<input type="text" class="om-in w" id="om-kt" maxlength="60" autocomplete="off" aria-label="이름" value="' + esc(sd.kt) + '"' + dis() + '>')) + ansRows(sd) + (sd.kd === 'mock' ? '' : moreRow(sd)) + '</div>';
      if (sd.kd !== 'mock' && !sd.used) del = '<button type="button" class="btn sm txt" data-act="omKdel"' + dis() + '>지우기</button>';
      return h + foot('', sd.busy ? '저장하는 중' : '저장', 'omKput', del);
    }
    function keyBack(sd, sel) {
      if (sd.back0) { S.sd = sd.back0; S.sd.msg = ''; o.paintSd(sel || '[data-act="omKed"]'); } else o.close();
    }
    function keySave() {
      var sd = S.sd, b, d;
      if (sd.busy) return;
      b = keyBad(sd);
      if (b) { say(b[0]); goTo(b[1]); return; }
      if (sd.used && (sd.a.length !== sd.n0 || sd.n1 !== sd.no0)) { say('이 정답을 쓰는 과제가 있어요. ' + sd.no0 + '번부터 ' + sd.n0 + '문항을 그대로 맞춰 주세요. 지금은 ' + sd.n1 + '번부터 ' + sd.a.length + '문항이에요'); goTo('#om-tx'); return; }
      b = sd.used ? range(sd.n1, sd.n0).filter(function (q, i) { return sd.a[i] === '' && sd.a0[i] !== ''; }) : [];
      if (b.length) { say(X.nosTx(b) + '번 정답이 비었어요. 채워 주세요. 채점에서 뺄 문항은 칸을 눌러 «주관식»을 고르세요'); goTo('#om-gd [data-i="' + (b[0] - sd.n1) + '"]'); return; }
      if (sd.ty === '=' && sd.a.length !== sd.ty0.length) sd.ty = '';
      d = keyData(sd); d.id = sd.id;
      sd.busy = true; sd.msg = ''; o.paintSd('#om-go');
      call('lec_omr_key_put', { p_d: d }).then(function (r) {
        sd.busy = false;
        if (!r.ok) { if (S.sd === sd) { sd.msg = errTx(r); o.paintSd('#om-go'); } else o.toast(errTx(r), true); return; }
        o.toast('정답을 고쳤어요');
        T.st = null;
        boxLoad().then(function () { if (S.sd === sd) keyBack(sd); reload(); });
      });
    }

    /* ---- 많이 틀린 문제: 지문 · 왜 틀렸나 · 학생이 쓴 근거 ---- */
    function whoWhy(st, no) {
      var by = {}, a;
      st.rows.forEach(function (r) { var k = str((r.wy || {})[no]); if (X.wy(k)) (by[k] = by[k] || []).push(r.name); });
      a = Object.keys(by).sort(function (y, z) { return by[z].length - by[y].length || X.WO.indexOf(y.charAt(0)) - X.WO.indexOf(z.charAt(0)) || (y < z ? -1 : 1); });
      return a.length ? '<h3>왜 틀렸나</h3><div class="om-cd"><dl class="om-kv">' + a.map(function (k) { var y = X.wy(k); return '<dt>' + y.a + '</dt><dd>' + (y.b ? '<b>' + esc(y.b) + '</b> ' : '') + esc(by[k].join(' · ')) + '</dd>'; }).join('') + '</dl></div>' : '';
    }
    function cardHtml() {
      var sd = S.sd, st = T.st && T.st.id === sd.x ? T.st.r : null, y = st && topOf(st).filter(function (z) { return z.no === sd.no; })[0], c = st && (st.cards || {})[sd.no], a, h, op, k, wr;
      if (!y) return head(sd.no + '번', '') + '<p class="empty">결과가 바뀌었어요. 창을 닫고 다시 눌러 주세요.</p></div>';
      a = /^[1-5](,[1-5])*$/.test(y.a) ? y.a.split(',').map(Number) : [];
      h = head(sd.no + '번 · ' + (X.nm(y.ty) || '문제'), y.n + '명 중 ' + y.w + '명 틀림' + (y.pick >= 0 && y.pn ? ' · ' + (y.pick ? X.N[y.pick - 1] + (y.pick === 2 || y.pick === 4 || y.pick === 5 ? '를' : '을') + ' 고른 학생 ' : '비운 학생 ') + y.pn + '명' : ''));
      if (c) {
        op = X.opts(c); k = X.see(c);
        h += '<div class="om-cd om-ps">' + (c.st ? '<p class="q">' + esc(c.st) + '</p>' : '') + X.pass(c, { k: k, me: k.length ? k[0] : -1, a: a.length === 1 ? a[0] : 0, c: true, p: y.pick > 0 ? y.pick : 0 }) +
          (op ? '<ul class="om-op">' + op.map(function (t, i) { var on = a.indexOf(i + 1) >= 0; return '<li' + (on ? ' class="y"' : '') + '><span>' + X.N[i] + '</span><span>' + t + '</span><em>' + [on ? '정답' : '', num(y.d[i + 1]) ? num(y.d[i + 1]) + '명' : ''].filter(function (z) { return z; }).join(' · ') + '</em></li>'; }).join('') + '</ul>' : '') + '</div>';
      }
      if (!c || !op) h += '<div class="om-cd"><p class="om-ds">' + X.N.map(function (t, i) { var on = a.indexOf(i + 1) >= 0 || y.a === '*'; return '<span' + (on ? ' class="y"' : '') + '><span class="om-cn">' + t + '</span> <b>' + num(y.d[i + 1]) + '명</b>' + (on ? ' 정답' : '') + '</span>'; }).join('') + (num(y.d[0]) ? '<span>비운 학생 <b>' + num(y.d[0]) + '명</b></span>' : '') + '</p></div>';
      if (!c) return h + whoWhy(st, sd.no) + '<p class="om-nt">이 문항은 앱에 지문이 없어요. 시험지에서 함께 보세요.</p></div>';
      h += whoWhy(st, sd.no);
      wr = ((st.wr || {})[sd.no] || []).map(function (w) { var r = stuRow(w[0]); return r ? [r.name, trim(str(w[2]))] : null; }).filter(function (w) { return w; });
      if (wr.length) h += '<h3>학생이 쓴 근거</h3><ul class="om-cd om-wr">' + wr.map(function (w) { return '<li>' + av(w[0]) + '<div><b>' + esc(w[0]) + '</b><p' + (w[1] ? '' : ' class="no"') + '>' + esc(w[1] || '모르겠어요') + '</p></div></li>'; }).join('') + '</ul>';
      a = k.map(function (n) { return [n, X.why(c, n)]; }).filter(function (w) { return w[1]; });
      if (a.length || c.e || (c.f && c.f.p)) {
        h += '<h3>' + (X.geu(y.ty, c) ? '보기 답' : '풀이') + '</h3><div class="om-cd om-ex">' + a.map(function (w) { return '<p>' + (a.length > 1 ? '<q lang="en">' + esc(c.s[w[0]]) + '</q>' : '') + esc(w[1]) + '</p>'; }).join('') +
          (c.f && c.f.p ? '<p>' + (c.f.r ? '<b>' + esc(c.f.r) + '</b> · ' : '') + esc(c.f.p) + '</p>' : '') + (c.e ? '<p>' + esc(c.e) + '</p>' : '') + '</div>';
      }
      if (c.v && c.v.length) h += '<h3>핵심 어휘</h3><div class="om-cd"><p class="om-vo">' + c.v.map(function (v) { return '<span><b lang="en">' + esc(v[0]) + '</b> ' + esc(v[1]) + '</span>'; }).join('') + '</p></div>';
      return h + '</div>';
    }

    /* ---- 학생 한 명: 왜 틀리나 → 할 일 → 까닭과 유형 → 성장하고 있나 → 이 시험 ---- */
    function stuRow(sid) { var a = T.st ? T.st.r.rows : [], i; for (i = 0; i < a.length; i += 1) if (a[i].sid === sid) return a[i]; return null; }
    function stuLoad(sd) {
      call('lec_omr_stu', { p_sid: sd.sid }).then(function (z) {
        if (S.sd !== sd) return;
        if (z.ok) { sd.d = z; sd.msg = ''; } else sd.msg = errTx(z);
        o.paintSd();
      });
    }
    function stuOpen(sid) {
      var r = stuRow(sid), sd;
      if (!r) return;
      sd = S.sd = { t: 'omstu', sid: sid, name: r.name, x: T.sel, r: r, ask: false, vs: '', fo: {}, busy: false, msg: '', cls: {} };
      o.paintSd('.x');
      stuLoad(sd);
    }
    /* 열려 있는 학생 창을 새 결과로 다시 그림 · 초점이 있던 단추는 그대로 */
    function sdNew() {
      var sd = S.sd, e = doc.activeElement, a, v;
      if (!sd || sd.t !== 'omstu') return;
      sd.r = (T.st && T.st.id === sd.x && stuRow(sd.sid)) || sd.r;
      a = e && $('sd').contains(e) ? at(e, 'data-act') : ''; v = at(e, 'data-v');
      o.paintSd(a ? '[data-act="' + a + '"]' + (v ? '[data-v="' + v + '"]' : '') : '');
    }
    function gOf(d) { var g = {}; (d.g || []).forEach(function (y) { if (num(y.n)) g[y.g] = [num(y.n), num(y.w)]; }); return g; }
    function hh(t, r) { return '<h3 class="om-hh">' + t + (r ? '<span>' + r + '</span>' : '') + '</h3>'; }
    function doHtml(sd, d, top) {   /* 할 일: 있는 것만 · 첫 줄의 단추가 초록 */
      var a = [], vo = (d.vo || []).length, nw = d.nw && GN[d.nw.g] && num(d.nw.n) ? d.nw : null;
      if (nw) a.push(['n', GN[nw.g][0] + ' 새 지문 ' + num(nw.n) + '문항', GN[nw.g][2], 'omNewP', '시험지 뽑기']);
      if (d.vs && vo) a.push(['v', '틀린 어휘 ' + vo + '개', '다시 풀 때 뜻을 틀린 어휘만 모은 세트', 'omVs', '세트 만들기']);
      if (top && top[0] === 'v') a.reverse();
      if (!a.length) return '';
      return '<div class="om-dos">' + a.map(function (w, i) {
        if (w[0] === 'v' && sd.vs) return '<div class="om-do" role="alert"><i>' + (i + 1) + '</i><p>' + esc(sd.name) + '에게만 보이는 어휘 세트를 올릴까요?</p><div class="om-ac"><button type="button" class="btn" data-act="omVsNo"' + dis() + '>그만두기</button><button type="button" class="btn' + (i ? '' : ' fill') + '" data-act="omVsYes"' + dis() + '>' + (sd.busy ? '올리는 중' : '올리기') + '</button></div></div>';
        return '<div class="om-do"><i>' + (i + 1) + '</i><div><b>' + esc(w[1]) + '</b><small>' + esc(w[2]) + '</small></div><button type="button" class="btn' + (i ? '' : ' fill') + '" data-act="' + w[3] + '"' + (T.prn && w[0] === 'n' ? ' disabled' : dis()) + '>' + w[4] + '</button></div>';
      }).join('') + '</div>';
    }
    function allCz(d, deep) { return (d.list || []).reduce(function (c, y) { return add(c, cz(y.wy, deep)); }, {}); }   /* 지금까지 푼 시험을 모두 더함 */
    function whyCd(d) {
      var a = byCz(allCz(d)), c = allCz(d, true), m = a[0][3];
      if (!m) return '';
      return '<section class="om-cd">' + hh('왜 틀렸나', '문항') + a.map(function (x, i) {
        var b = bits(c, x[0]);
        return '<div class="om-br w' + (i ? '' : ' t') + '"><span>' + X.wy(x[0]).a + '</span><b aria-hidden="true">' + (x[3] ? '<i style="width:' + Math.round(x[3] / m * 100) + '%"></i>' : '') + '</b><em>' + x[3] + '</em>' + (b ? '<small>' + b + '</small>' : '') + '</div>';
      }).join('') + '</section>';
    }
    function tyCd(d) {
      var g = gOf(d), a = GS.filter(function (k) { return g[k]; }), mk = false, h;
      function pc(k) { return g[k][1] / g[k][0]; }
      if (!a.length) return '';
      /* 유난히 약한 묶음 먼저 → 많이 틀린 차례 · 열두 문항이 안 되는 묶음은 비율로 말하지 않고 문항 수만 */
      a.sort(function (x, y) { return (y === d.wk) - (x === d.wk) || (g[y][0] >= FEW) - (g[x][0] >= FEW) || pc(y) - pc(x) || GS.indexOf(x) - GS.indexOf(y); });
      h = a.map(function (k) {
        var p = Math.round(pc(k) * 100), e = (d.ex || {})[k];
        if (g[k][0] < FEW) return '<div class="om-br"><span>' + GN[k][0] + '</span><span class="few">' + g[k][0] + '문항 중 ' + g[k][1] + '문항</span></div>';
        if (e != null) mk = true;
        return '<div class="om-br' + (k === d.wk ? ' t' : '') + '"><span>' + GN[k][0] + '</span><b aria-hidden="true">' + (p ? '<i style="width:' + p + '%"></i>' : '') + (e != null ? '<u style="left:' + Math.max(1, Math.min(99, num(e))) + '%"></u>' : '') + '</b><em>' + p + '%</em>' + (e != null ? '<span class="sr">같은 점수대 ' + num(e) + '%</span>' : '') + '</div>';
      }).join('');
      return '<section class="om-cd">' + hh(a.some(function (k) { return g[k][0] >= FEW; }) ? '유형마다 틀린 비율' : '유형마다 틀린 문항', mk ? '<u></u>같은 점수대' : '') + h + '</section>';
    }
    /* 45문항 모의고사가 셋부터 · 까닭으로 셀 때는 틀린 독해 문항의 절반도 까닭을 모르는 회차를 뺌(안 풀어서 적은 것이 나아진 것으로 보이지 않게) · kn [까닭을 아는 수, 모두] */
    function trCd(d, top) {
      var a = (d.list || []).filter(function (y) { return y.f; }).reverse(), b, m;
      b = top ? a.filter(function (y) { var q = y.kn || [0, y.w]; return num(q[0]) * 2 >= num(q[1]); }) : [];
      if (b.length < 3) { b = a; top = null; }
      if (b.length < 3) return '';
      b = b.slice(-6).map(function (y) { return [num(y.m), top ? num(cz(y.wy)[top[0]]) : num(y.w), y.title]; });
      m = Math.max.apply(null, b.map(function (y) { return y[1]; })) || 1;
      return '<section class="om-cd">' + hh('성장하고 있나', top ? top[2] : '틀린 문항') + '<ul class="om-tr">' + b.map(function (y) { return '<li title="' + esc(y[2]) + '"><b>' + y[1] + '</b><i style="height:' + Math.round(y[1] / m * 50) + 'px"></i><span>' + (y[0] ? y[0] + '월' : '') + '</span></li>'; }).join('') + '</ul></section>';
    }
    function exCd(sd) {   /* 이 시험 */
      var r = sd.r, x = rowOf(sd.x) || {}, s = num(r.s), bad = r.bad || [], a = [], nx, h;
      function kv(k, v) { if (v) a.push('<dt>' + k + '</dt><dd>' + v + '</dd>'); }
      h = '<section class="om-cd">' + hh('이 시험', esc(x.title));
      if (s < 2) kv('경과', s === 1 ? '푸는 중이에요' : '아직 시작하지 않았어요');
      else {
        if (x.mins && r.lok != null) kv(num(x.mins) + '분 안에', num(r.n) + '문항 중 ' + num(r.lok) + '문항 맞음' + (r.lpt != null ? ' · ' + r.lpt + '점' : ''));
        kv(x.mins && r.lok != null ? '끝까지' : '맞은 수', num(r.n) + '문항 중 ' + num(r.ok) + '문항 맞음' + (r.pt != null ? ' · ' + r.pt + '점' : '') + (r.gr != null ? ' · ' + r.gr + '등급' : ''));
        kv('걸린 시간', timeTx(r) + (r.late ? ' · 늦게 냄' : ''));
        kv('틀린 번호', bad.length ? esc(bad.join(' · ')) : '모두 맞음');
        nx = whyLs(r); if (bad.length || nx) kv('왜 틀렸나', nx + (leftTx(r) ? '<span class="om-wl">' + esc(leftTx(r)) + '</span>' : nx ? '' : '다시 푼 문항 ' + fixed(r)));
        nx = bad.length ? nextTx(r, x.mins) : ''; kv('먼저 할 것', esc(nx)); kv('확인 시험', esc(chkTx(r).replace(/^확인 시험 /, '').replace(/^확인 시험지 /, '시험지 ')));
      }
      h += '<dl class="om-kv">' + a.join('') + '</dl>';
      if (sd.ask) h += '<div class="box coral sx-ask" role="alert"><p>' + esc(sd.name + ' 학생의 이 과제를 처음부터 다시 풀게 할까요? 고른 답과 걸린 시간' + (s >= 2 ? ', 다시 푼 오답, 확인 시험 결과' : '') + (s >= 2 ? '가' : '이') + ' 모두 지워지고 되돌릴 수 없어요.') + '</p><div class="sx-row"><button type="button" class="btn sm warn" data-act="omRedoYes"' + dis() + '>다시 풀게 하기</button><button type="button" class="btn sm" data-act="omRedoNo"' + dis() + '>그만두기</button></div></div>';
      else if (s >= 1) h += '<div class="om-ac">' + (s >= 2 && bad.length ? '<button type="button" class="btn sm" data-act="omPrn" data-v="chk" data-s="' + esc(sd.sid) + '">확인 시험지</button><button type="button" class="btn sm" data-act="omPrn" data-v="err" data-s="' + esc(sd.sid) + '">오답 시험지</button>' : '') + '<button type="button" class="btn sm txt" data-act="omRedo">다시 풀게 하기</button></div>';
      return h + '</section>';
    }
    function fold(sd, k, t, body) {
      var on = !!sd.fo[k];
      return '<section class="om-cd fo"><button type="button" class="om-fo" data-act="omFo" data-v="' + k + '" aria-expanded="' + (on ? 'true' : 'false') + '">' + t + '</button>' + (on ? body : '') + '</section>';
    }
    function tyTb(d) {   /* 유형 하나하나: 틀린 적 있는 유형만 */
      var g = gOf(d);
      return '<table class="om-t ty"><thead><tr><th scope="col">유형</th><th scope="col" class="r">푼 문항</th><th scope="col" class="r">틀린 문항</th></tr></thead><tbody>' + GS.map(function (k) {
        var by = {}, nm = [];
        if (!g[k]) return '';
        (d.ty || []).forEach(function (z) { var t; if (X.g(z.ty) !== k || !num(z.n)) return; t = X.nm(z.ty); if (!by[t]) { by[t] = [0, 0, {}]; nm.push(t); } by[t][0] += num(z.n); by[t][1] += num(z.w); add(by[t][2], z.c || {}); });
        return '<tr class="g"><td>' + GN[k][0] + '</td><td class="r">' + g[k][0] + '</td><td class="r">' + g[k][1] + '</td></tr>' + nm.filter(function (t) { return by[t][1]; }).sort(function (p, q) { return by[q][1] - by[p][1]; }).map(function (t) { var b = bits(by[t][2], '', 3); return '<tr class="s"><td>' + esc(t) + (b ? '<small>' + b + '</small>' : '') + '</td><td class="r">' + by[t][0] + '</td><td class="r">' + by[t][1] + '</td></tr>'; }).join('');
      }).join('') + '</tbody></table>';
    }
    function stuHtml() {
      var sd = S.sd, d = sd.d, ls = d && isArr(d.list) ? d.list : [], mk = ls.filter(function (y) { return y.f; }).length, n, top, w, a, b, t, two, h, cls = str(d && d.cls) || str(sd.r.cls);
      h = '<div class="dh"><div class="dt om-who">' + av(sd.name) + '<h2 id="sd-t">' + esc(sd.name) + '</h2><span class="mut">' + esc(cls) + '</span>' +
        (ls.length ? '<span class="mut r">' + (mk === ls.length ? '모의고사 ' : '시험 ') + ls.length + '회' + (num(d.it) ? ' · ' + num(d.it) + '문항' : '') + '</span>' : '') + '</div><button type="button" class="x" data-act="sdClose" aria-label="닫기">×</button></div><div class="db om-sd">';
      if (!d) return h + '<p class="om-nt" style="margin:0 0 14px">' + esc(sd.msg || '불러오는 중이에요') + (sd.msg ? ' <button type="button" class="btn sm" data-act="omStuRe">다시 불러오기</button>' : '') + '</p>' + exCd(sd) + '</div>';
      n = sumCz(allCz(d)); top = lead(allCz(d)); w = GN[d.wk];
      h += '<section class="om-cd"><p class="om-big">' + (top ? top[1] : n >= FEW ? '막힌 곳이 한쪽으로 쏠리지 않았어요' : '더 풀면 막힌 곳이 또렷해져요') + '</p><p>' + (w ? w[1] + ' 같은 점수대보다 유난히 많이 틀려요.' : '유난히 약한 유형은 아직 안 보여요.') + '</p>' + doHtml(sd, d, top) + '</section>';
      a = whyCd(d); b = tyCd(d); t = trCd(d, top); two = a && b && t;   /* 셋이 다 있으면 셋째는 둘째 아래(왼쪽 칸이 길어 오른쪽이 비지 않게) */
      h += (a || b ? '<div class="om-two' + (two ? ' om-t3' : '') + '">' + a + b + (two ? t : '') + '</div>' : '') + (two ? '' : t) + exCd(sd);
      if (ls.length) {
        h += fold(sd, 'ty', '유형별 문항 수', tyTb(d)) + fold(sd, 'ls', '푼 시험 ' + ls.length + '회', '<table class="om-t ty"><thead><tr><th scope="col">시험</th><th scope="col" class="r">맞은 수</th><th scope="col" class="r">시간</th></tr></thead><tbody>' + ls.map(function (y) { var b = [y.self ? '스스로 풀기' : '', czTx(cz(y.wy))].filter(function (z) { return z; }).join(' · '); return '<tr><td>' + esc(y.title) + (b ? '<small>' + esc(b) + '</small>' : '') + '</td><td class="r">' + num(y.ok) + ' / ' + num(y.n) + '</td><td class="r">' + (num(y.used) ? X.mins(y.used) + '분' : '–') + '</td></tr>'; }).join('') + '</tbody></table>');
      }
      return h + '</div>';
    }
    /* 틀린 어휘 세트: 그 학생에게만 · 세트 목록도 새로 받아 둠(«세트»를 열면 바로 보이게) */
    function vsPut(sd) {
      var n = (sd.d.vo || []).length;
      if (sd.busy) return;
      sd.busy = true; o.paintSd();
      call('lec_omr_vset', { p_sid: sd.sid }).then(function (r) {
        sd.busy = false; sd.vs = '';
        if (r.ok) sd.d.vo = [];
        o.toast(r.ok ? sd.name + '에게 어휘 ' + (num(r.n) || n) + '개를 올렸어요' : r.err === 'none' ? '올릴 어휘가 없어요. 이미 만든 세트에 들어 있어요' : r.err === 'forbidden' ? '원장님만 만들 수 있어요' : errTx(r), !r.ok);
        if (S.sd === sd) o.paintSd(r.ok ? '.x' : '[data-act="omVs"]');
        if (r.ok && L.setListStaff) Promise.resolve().then(function () { return L.setListStaff(o.DA().rpc); }).then(function (z) { if (z && z.ok && isArr(z.items)) S.set = { today: isDay(z.today) ? z.today : today(), unheard: num(z.unheard), items: z.items }; }, function () { /* 다음에 불러올 때 나옴 */ });
      });
    }

    /* ---- 시험지 뽑기 ---- 누르는 순간 빈 창을 열어 둠(기다린 뒤에 여는 창은 브라우저가 막음) */
    function paper(ask, none, draw1, after) {
      var w = null;
      T.prn = true;
      try { w = W.open('', '_blank'); } catch (e) { w = null; }
      try { if (w) { w.document.title = '시험지'; w.document.body.innerHTML = '<p style="font:16px sans-serif;padding:24px">시험지를 만드는 중이에요.</p>'; } } catch (e1) { /* 글만 */ }
      function end(t) { T.prn = false; if (t) { try { if (w) w.close(); } catch (e2) { /* 닫기만 */ } o.toast(t, true); } if (S.tab === 'omr') draw(); sdNew(); if (after) after(); }
      Promise.all([o.paper(), ask()]).then(function (a) {
        var r = a[1];
        if (!r.ok) { end(errTx(r)); return null; }
        if (!(r.items || r.st || []).some(function (y) { return (y.it || []).length || (y.rest || []).length || (y.vo || []).length; })) { end(none); return null; }
        return Promise.resolve(draw1(a[0], r, { win: w, toast: o.toast })).then(function () { end(''); });
      }).then(null, function () { end('시험지를 만들지 못했어요. 인터넷을 확인하고 한 번 더 눌러 주세요'); });
    }
    function print(kind, sid) {
      var x = rowOf(T.sel), st = T.st && T.st.id === T.sel ? T.st.r : null, ids;
      if (!x || !st || T.prn) return;
      ids = sid ? [sid] : st.rows.filter(function (r) { return graded(r) && (r.bad || []).length; }).map(function (r) { return r.sid; });
      if (!ids.length) return;
      paper(function () { return call('lec_omr_sheet', { p_id: x.id, p_sids: ids, p_kind: kind }); }, '틀린 문항의 지문이 아직 들어 있지 않아 뽑을 것이 없어요', function (P, r, op) { return P.sheet(r, op); },
        function () { if (kind === 'chk' && S.tab === 'omr') staff(true); });
    }
    function printNew(sd) {   /* 새 지문 시험지 */
      var q = sd.d && sd.d.nw;
      if (!q || T.prn) return;
      paper(function () { return call('lec_omr_new', { p_sid: sd.sid, p_g: q.g, p_n: num(q.n) }).then(function (r) { return r.err === 'none' ? { ok: true, st: [] } : r; }); }, '뽑을 새 지문이 없어요', function (P, r, op) { return P.open({ kind: 'new', g: r.g || q.g, st: r.st }, op); },
        function () { if (S.sd === sd) o.paintSd('[data-act="omNewP"]'); });
      o.paintSd();
    }

    /* ---- 누름 · 글 칸 · 자판 ---- */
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
    function cellTo(i) { var e; S.sd.c = i; $('om-gd').innerHTML = gridHtml(S.sd); $('om-ce').innerHTML = cellHtml(S.sd); e = $('om-gd').querySelector('[data-i="' + i + '"]'); if (e) e.focus(); }
    function cellSet(i, v) {
      var sd = S.sd, a = sd.a.slice(), t, n = 0;
      a[i] = v;
      a.forEach(function (z) { if (z !== '') n += 1; });
      if (v === '' && n < 2) return;
      t = ansText(a, sd.n1);
      sd.txt = t.t; sd.how = t.how; sd.amb = false; read(sd);
      if ($('om-tx')) $('om-tx').value = sd.txt;
      ansNow();
    }
    function click(a, el) {
      var s = at(el, 'data-s'), v = at(el, 'data-v'), c = at(el, 'data-c'), sd = S.sd, x, k;
      switch (a) {
        case 'omNew': T.from = '#main [data-act="omNew"]'; open(''); break;
        case 'omSel':
          if (T.sel !== s) { T.sel = s; T.ask = ''; }
          o.render(); o.focus('omSel', s); if (o.see) o.see(); T.see = s; staff(true);
          break;
        case 'omEdit': T.from = '#main [data-act="omEdit"]'; open(s); break;
        case 'omHide':
          x = rowOf(s);
          if (x) once('h' + s, el, call('lec_omr_put', { p_d: { id: x.id, key: x.key, title: x.title, nos: nosIn(x), mins: x.mins || null, cls: live(x.cls), on: x.on, due: x.due || null, hidden: v === '1' } }), v === '1' ? '숨겼어요 · 학생 앱에서 안 보여요' : '다시 보여요');
          break;
        case 'omDelAsk': T.ask = s; o.render(); o.focus('omDelNo', null); break;
        case 'omDelNo': T.ask = ''; o.render(); o.focus('omDelAsk', T.sel); break;
        case 'omDelYes': once('d' + s, el, call('lec_omr_del', { p_id: s }), '지웠어요', function () { T.ask = ''; T.st = null; T.rows = T.rows.filter(function (y) { return y.id !== s; }); if (T.sel === s) T.sel = T.rows.length ? T.rows[0].id : ''; }); break;
        case 'omCard': T.from = '#main [data-act="omCard"][data-v="' + v + '"]'; S.sd = { t: 'omcard', x: T.sel, no: +v, cls: {} }; o.paintSd('.x'); break;
        case 'omStu': T.from = '#main [data-act="omStu"][data-s="' + s.replace(/["\\]/g, '\\$&') + '"]'; stuOpen(s); break;
        case 'omPrn': print(v, s); break;
        case 'omNewP': printNew(sd); break;
        case 'omStuRe': stuLoad(sd); break;
        case 'omFo': sd.fo[v] = !sd.fo[v]; re('[data-act="omFo"][data-v="' + v + '"]'); break;
        case 'omVs': sd.vs = '1'; re('[data-act="omVsNo"]'); break;
        case 'omVsNo': sd.vs = ''; re('[data-act="omVs"]'); break;
        case 'omVsYes': vsPut(sd); break;
        case 'omRedo': sd.ask = true; re('[data-act="omRedoNo"]'); break;
        case 'omRedoNo': sd.ask = false; re('[data-act="omRedo"]'); break;
        case 'omRedoYes':
          if (sd.busy) break;
          sd.busy = true; o.paintSd();
          call('lec_omr_redo', { p_id: sd.x, p_sid: sd.sid }).then(function (r) {
            sd.busy = false;
            if (!r.ok) { o.toast(errTx(r), true); if (S.sd === sd) o.paintSd('[data-act="omRedoYes"]'); return; }
            T.st = null; T.from = '#main [data-act="omSel"][data-s="' + sd.x + '"]';
            if (S.sd === sd) o.close();
            o.toast(sd.name + ' 학생이 처음부터 다시 풀 수 있어요'); reload();
          });
          break;
        /* 올리는 창 */
        case 'omStop': if (!sd || sd.busy) break; if (sd.t === 'omkey') keyBack(sd); else { sd.stop = true; o.close(); } break;
        case 'omBox': T.bErr = ''; o.paintSd(); boxLoad().then(function () { if (S.sd === sd) { ready(sd); o.paintSd('.vsg.on'); } }); break;
        case 'omSrc': if (sd.src !== v) { srcSet(sd, v); if (v === 'mock' && !sd.gr) setGr(sd, sd.wantG); } re('[data-act="omSrc"][data-v="' + v + '"]'); break;
        case 'omGr': sd.gr = v; sd.key = ''; sd.more = false; sd.tt = null; sd.mv = null; re('[data-act="omGr"][data-v="' + v + '"]'); break;
        case 'omYr': sd.yr = +v; sd.key = ''; sd.tt = null; sd.mv = null; re('[data-act="omYr"][data-v="' + v + '"]'); break;
        case 'omMore': sd.more = true; re(sd.src === 'mock' ? '[data-act="omYr"]:nth-of-type(5)' : '.om-kl li:nth-child(7) .om-k'); break;
        case 'omKey': sd.key = v; sd.tt = null; sd.mv = null; if (!full45(keyNow(sd)) && sd.nm !== 'own') sd.nm = 'all'; re('[data-act="omKey"][data-v="' + v + '"]'); break;
        case 'omNw': sd.nw = v === '1'; sd.key = ''; sd.tt = null; sd.mv = null; sd.nm = 'all'; sd.nt = ''; re(sd.nw ? '#om-kt' : '[data-act="omKey"]'); break;
        case 'omKed': keyOpen(v); break;
        case 'omNm': sd.nm = v; sd.mv = sd.mv === 'off' ? 'off' : null; re(v === 'own' ? '#om-nt' : '[data-act="omNm"][data-v="' + v + '"]'); break;
        case 'omClk': k = nosNow(sd).a; sd.mv = v === '0' ? 'off' : minsAuto(sd) || (k && k.length ? minsOf('book', k) : 30); re('[data-act="omClk"][data-v="' + v + '"]'); break;
        case 'omMin': k = minsNow(sd) || 0; k = +v > 0 ? Math.floor(k / 5) * 5 + 5 : Math.ceil(k / 5) * 5 - 5; sd.mv = Math.max(5, Math.min(180, k)); re('[data-act="omMin"][data-v="' + v + '"]:not([disabled]),[data-act="omMin"]:not([disabled])'); break;
        case 'omCls': sd.cls[c] = !sd.cls[c]; re('[data-act="omCls"][data-c="' + c.replace(/["\\]/g, '\\$&') + '"]'); break;
        case 'omHow': sd.how = v; sd.amb = true; sd.c = -1; if (v === 'seq') sd.n1 = 1; read(sd); re('#om-tx'); break;
        case 'omCell': cellTo(+at(el, 'data-i')); break;
        case 'omAns':
          x = sd.a[sd.c]; if (x === undefined) break;
          if (v === '*' || v === '-') x = x === v ? '' : v;
          else {
            k = /^[1-5]/.test(x) ? x.split(',') : [];
            x = k.indexOf(v) >= 0 ? k.filter(function (z) { return z !== v; }) : k.concat([v]);
            x = all5(x.sort().join(','));
          }
          cellSet(sd.c, x); x = $('om-ce') && $('om-ce').querySelector('[data-v="' + v + '"]'); if (x) x.focus();
          break;
        case 'omPut': put(); break;
        case 'omKput': keySave(); break;
        case 'omKdel': sd.ask = true; re('[data-act="omKdelNo"]'); break;
        case 'omKdelNo': sd.ask = false; re('[data-act="omKdel"]'); break;
        case 'omKdelYes':
          if (sd.busy) break;
          sd.busy = true; o.paintSd();
          call('lec_omr_key_del', { p_id: sd.id }).then(function (r) {
            sd.busy = false;
            if (!r.ok) { sd.msg = errTx(r); sd.ask = false; if (S.sd === sd) o.paintSd('#om-go'); return; }
            o.toast('지웠어요');
            T.box = (T.box || []).filter(function (y) { return y.id !== sd.id; });
            if (sd.back0 && sd.back0.key === sd.id) srcSet(sd.back0, sd.back0.src);
            if (S.sd === sd) keyBack(sd, '.vsg.on');
          });
          break;
        default: break;
      }
    }
    function input(t) {
      var id = str(t && t.id), sd = S.sd, e, r, v;
      if (!sd || !is(sd.t) || !/^om-/.test(id)) return false;
      v = t.value;
      if (id === 'om-tx') {
        sd.txt = v;
        if (!trim(v)) sd.amb = false;
        if (!sd.amb) sd.how = '';   /* 읽는 방법은 선생님이 고른 것만 이어 감 */
        r = sd.p && sd.p.how !== 'seq'; e = sd.n1;
        read(sd);
        if (sd.p.how === 'seq' && r) sd.n1 = sd.used ? sd.no0 : 1;
        sd.c = -1; ansNow((sd.p.how === 'seq' || !sd.a.length) && !!$('om-n1') && e === sd.n1);
      } else if (id === 'om-n1') {
        if (/\D/.test(v)) { v = v.replace(/\D/g, ''); t.value = v; }
        sd.n1 = +v || 0; ansNow(true);
      } else if (id === 'om-nt') {
        sd.nt = v; r = nosNow(sd);
        if ($('om-nn')) $('om-nn').textContent = r.a ? r.a.length + '문항' : '';
        if ($('om-mn')) $('om-mn').innerHTML = minsHtml(sd);
        sumNow();
      } else {
        if (id === 'om-kt') sd.kt = v; else if (id === 'om-tt') sd.tt = v; else if (id === 'om-on') sd.on = v; else if (id === 'om-due') sd.due = v; else if (id === 'om-g') sd.g = v; else if (id === 'om-ty') sd.ty = v;
        sumNow();
      }
      return true;
    }
    function change(t) { return !!t && /^om-(on|due|g|ty)$/.test(str(t.id)) && input(t); }
    function key(ev) {
      var sd = S.sd, t = ev.target, k = ev.key, i, n, col, go;
      if (!sd || !is(sd.t)) return false;
      if ((k === 'Enter' || ev.keyCode === 13) && (ev.ctrlKey || ev.metaKey) && !ev.isComposing && ev.keyCode !== 229 && (sd.t === 'omr' || sd.t === 'omkey')) {
        ev.preventDefault();
        if (sd.t === 'omr') put(); else if (!sd.load && !sd.fail) keySave();
        return true;
      }
      if (k === 'Escape' && sd.t === 'omkey' && sd.back0 && !sd.busy) { ev.preventDefault(); keyBack(sd); return true; }
      /* 정답 칸 위에서: 1~5 = 그 번호의 정답을 넣고 다음 칸으로 · 화살표 = 옮기기 · Delete = 비우기 */
      if (!t || at(t, 'data-act') !== 'omCell' || ev.ctrlKey || ev.metaKey || ev.altKey) return false;
      i = +at(t, 'data-i'); n = sd.a.length; col = W.innerWidth <= 560 ? 5 : 10;
      if (/^[1-5]$/.test(k) || k === '-') { ev.preventDefault(); cellSet(i, k); cellTo(Math.min(sd.a.length - 1, i + 1)); return true; }
      if (k === 'Delete' || k === 'Backspace') { ev.preventDefault(); cellSet(i, ''); cellTo(Math.min(i, sd.a.length - 1)); return true; }
      go = k === 'ArrowRight' ? i + 1 : k === 'ArrowLeft' ? i - 1 : k === 'ArrowDown' ? i + col : k === 'ArrowUp' ? i - col : k === 'Home' ? 0 : k === 'End' ? n - 1 : -9;
      if (go === -9) return false;
      ev.preventDefault();
      if (go >= 0 && go < n) cellTo(go);
      return true;
    }
    function hold(sd) {
      if (!sd || !is(sd.t) || !sd.busy) return false;
      o.toast(sd.t === 'omr' && !sd.id ? '올리는 중이에요. 잠시만 기다려 주세요' : '저장하는 중이에요. 잠시만 기다려 주세요');
      return true;
    }
    function closed(sd) {
      var f = T.from;
      if (!is(sd.t)) return;
      T.from = '';
      if (f) setTimeout(function () { var e = S.sd || S.ed || S.drawer ? null : doc.querySelector(f); if (e) e.focus(); }, 0);
    }

    return {
      load: load, page: page, staff: staff, reload: reload, bad: function () { return !!T.err; }, is: is, sd: sdHtml, hold: hold, closed: closed,
      go: function () { T.from = '#main [data-act="upMenu"]'; open(''); }, click: click, input: input, change: change, key: key
    };
  }

  W.LecOmrT = { create: create, _t: { minsOf: minsOf, ansText: ansText, parse: parse, nosOf: nosOf } };
}());
