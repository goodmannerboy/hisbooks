/* 히즈클래스 선생님 앱 «인쇄» 창 — 고르고(왼쪽) · 보고(가운데) · 한 번에 뽑음(오른쪽).
   window.LecPaperT.create(env) → {open(o), isOpen(), close()} · 종이는 모두 class-paper.js(window.HisPaper)가 그림
   o = {ids 세트, box 보관함 세트, wrong 참이면 «학생이 틀린 것» 먼저, cls 반, back 닫은 뒤 초점을 되돌릴 data-act 이름이나 [고르개]}
   뿌리 #pt 하나를 body 에 붙이고 누름 · 자판 · 끌어 놓기를 스스로 받음 · 고른 모양만 이 컴퓨터에 기억(제목 · 고른 세트는 기억하지 않음) · ES5 */
(function () {
  'use strict';
  var KD = ['voc', 'gu', 'gram'], LS = 'hc-paper';
  var VF = [['ko', '뜻 쓰기'], ['en', '영어 쓰기'], ['mix', '섞어서']],
    GF = [['write', '영어로 쓰기'], ['mean', '우리말로 쓰기'], ['blank', '빈칸'], ['scr', '어순']],
    TY = [['test', '시험지'], ['key', '정답지'], ['hand', '외우는 유인물'], ['fold', '접는 복습지']];
  var CSS = [
    'html.pt-on,html.pt-on body{overflow:hidden}',
    '#pt{position:fixed;inset:0;z-index:44;display:flex;align-items:center;justify-content:center;background:rgba(40,34,14,.34);color:#1A1A18;font-size:15px;line-height:1.45}',
    '#pt *{box-sizing:border-box}#pt button,#pt input,#pt select{font-family:inherit}',
    '#pt .q-pw{display:flex;flex-direction:column;width:min(1240px,calc(100vw - 32px));height:min(900px,calc(100vh - 32px));border-radius:20px;background:#FAF6EC;overflow:hidden;box-shadow:0 0 0 .75px #D9CDA9,0 24px 60px -18px rgba(40,34,14,.5);outline:0}',
    '#pt .q-ph{flex:none;display:flex;align-items:center;justify-content:space-between;height:62px;padding:0 16px 0 22px;border-bottom:1px solid #E3D9BD}',
    '#pt .q-ph h2{margin:0;font-size:20px;line-height:28px;font-weight:600;letter-spacing:-.02em}',
    '#pt .x{width:40px;height:40px;border:0;border-radius:10px;background:transparent;box-shadow:none;color:var(--ink);font-size:22px}#pt .x:hover{background:rgba(157,129,72,.12)}',
    '#pt .q-pb{flex:1;min-height:0;display:grid;grid-template:"l m r" minmax(0,1fr) "l m g" auto/336px minmax(0,1fr) 304px}',
    '#pt .q-pl{grid-area:l;display:flex;flex-direction:column;min-height:0;padding-top:16px;border-right:1px solid #E3D9BD}',
    '#pt .q-pm{grid-area:m;display:flex;flex-direction:column;align-items:center;min-height:0;min-width:0;background:#E9E2CD;box-shadow:inset 0 0 14px rgba(108,85,38,.14)}',
    '#pt .q-pr{grid-area:r;min-height:0;overflow-y:auto;padding:18px 20px 14px;border-left:1px solid #E3D9BD}',
    '#pt .q-pg{grid-area:g;padding:12px 20px 14px;border-left:1px solid #E3D9BD;border-top:1px solid #E3D9BD;background:#FAF6EC}',
    '#pt h4{margin:18px 0 8px;font-size:14px;line-height:20px;font-weight:600}#pt .q-pr>h4:first-child{margin-top:0}',
    '#pt h4 em{font-style:normal;font-weight:400;color:#57534A}',
    /* 갈래 고르개 */
    '#pt .q-sg{display:flex;padding:3px;border-radius:12px;background:#EFE8D5;box-shadow:inset 0 1px 2px rgba(108,85,38,.2),inset 0 0 0 .5px rgba(108,85,38,.1)}',
    '#pt .q-sg button{flex:1 1 0;min-width:0;min-height:36px;padding:0 5px;border:0;border-radius:9.5px;background:none;color:#57534A;font-size:14px;line-height:18px;font-weight:400;letter-spacing:-.01em;cursor:pointer;white-space:nowrap}',
    '#pt .q-sg .on{background:linear-gradient(180deg,#FFFEFA,#F9F4E6);color:#1A1A18;font-weight:600;box-shadow:0 0 0 .75px #D9CDA9,0 1px 3px rgba(90,70,30,.24)}',
    '#pt .q-sg.q-two{flex-wrap:wrap}#pt .q-sg.q-two button{flex:1 1 48%}',
    '#pt .q-sg b{display:block;font-size:16px;font-weight:600;font-variant-numeric:tabular-nums}#pt .q-sg small{display:block;font-size:12px;line-height:16px;color:#0C4631;font-weight:600}#pt .q-sg .q-hi{padding:5px 4px;min-height:44px}',
    '#pt .q-pm .q-sg{background:#DCD3B8}#pt .q-pl>.q-sg{flex:none;margin:0 18px 0 20px}',
    /* 체크 · 칸 */
    '#pt input[type=checkbox]{-webkit-appearance:none;appearance:none;flex:none;width:21px;height:21px;margin:0;border-radius:6.5px;border:1.4px solid #A8986A;background:#FFFEFA center/13px no-repeat;box-shadow:inset 0 1px 1.5px rgba(108,85,38,.12);cursor:pointer}',
    '#pt input[type=checkbox]:checked{border-color:#0C4631;background:url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 12 12\' fill=\'none\' stroke=\'%23FFFDF6\' stroke-width=\'2\' stroke-linecap=\'round\' stroke-linejoin=\'round\'%3E%3Cpath d=\'M2.2 6.4l2.6 2.6 5-5.6\'/%3E%3C/svg%3E") center/13px no-repeat,linear-gradient(180deg,#1E5B40,#0F3F2A);box-shadow:0 1px 2px rgba(20,58,39,.35)}',
    '#pt input[type=checkbox]:disabled{opacity:.4;cursor:default}',
    '#pt .q-nb{flex:none;width:52px;height:36px;min-height:0;padding:0 4px;border:1px solid #D9CDA9;border-radius:10px;background:#FFFEFA;box-shadow:inset 0 1px 2px rgba(108,85,38,.14);color:#1A1A18;font-size:16px;font-weight:600;text-align:center;font-variant-numeric:tabular-nums}',
    '#pt .q-nb.q-bad{border-color:#A8402F}',
    '#pt select{width:100%;height:40px;padding:0 34px 0 12px;border:1px solid #D9CDA9;border-radius:12px;color:#1A1A18;font-size:15px;-webkit-appearance:none;appearance:none;background:#FFFEFA url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 16 16\' fill=\'none\' stroke=\'%2357534A\' stroke-width=\'1.7\' stroke-linecap=\'round\' stroke-linejoin=\'round\'%3E%3Cpath d=\'M3.5 6l4.5 4.5L12.5 6\'/%3E%3C/svg%3E") right 11px center/16px no-repeat}',
    '#pt .q-se{flex:none;position:relative;margin:10px 18px 4px 20px}#pt .q-se svg{position:absolute;left:12px;top:12px}',
    '#pt .q-se input{width:100%;height:40px;min-height:0;padding:0 12px 0 38px;border:1px solid #D9CDA9;border-radius:12px;background:#FFFEFA;box-shadow:inset 0 1px 2px rgba(108,85,38,.12);font-size:16px;color:#1A1A18}',
    '#pt .q-se input::placeholder{color:#6B6557}',
    /* 목록 */
    '#pt .q-ls{flex:1;min-height:0;overflow-y:auto;padding:4px 18px 12px 20px}',
    '#pt .q-ls h5{margin:14px 0 2px;font-size:13px;line-height:20px;font-weight:400;color:#57534A}',
    '#pt .q-li{display:flex;align-items:center;gap:10px;min-height:59px;border-bottom:1px solid #EEE6D0}#pt .q-li label,#pt .q-li .q-nm{flex:1;min-width:0;display:flex;align-items:center;gap:12px;min-height:58px;cursor:pointer}',
    '#pt .q-li p{margin:0;min-width:0;flex:1}#pt .q-li b{display:block;font-size:15px;line-height:21px;font-weight:600;letter-spacing:-.01em;overflow-wrap:anywhere}#pt .q-li span{display:block;font-size:13px;line-height:18px;color:#57534A}',
    '#pt .q-li .q-nm{border:0;background:none;padding:0;text-align:left;color:inherit}#pt .q-li .q-nm.on b{text-decoration:underline;text-decoration-color:#0C4631;text-underline-offset:4px}',
    '#pt .q-fo{display:flex;align-items:center;justify-content:space-between;gap:10px;width:100%;min-height:44px;padding:0;border:0;border-bottom:1px solid #EEE6D0;background:none;color:#1A1A18;font-size:15px;text-align:left;cursor:pointer}#pt .q-fo i{font-style:normal;margin-left:auto;font-size:13px;color:#57534A}',
    '#pt .q-fo svg,#pt .q-fd svg{flex:none;transition:transform .16s ease}#pt [aria-expanded=true]>svg{transform:rotate(90deg)}',
    '#pt .q-su{flex:none;display:flex;align-items:center;justify-content:space-between;min-height:58px;padding:0 10px 0 20px;border-top:1px solid #E3D9BD;background:#FBF7EB}#pt .q-su b{font-size:15.5px;font-weight:600;font-variant-numeric:tabular-nums}',
    '#pt .q-tb{min-height:44px;padding:0 10px;border:0;border-radius:10px;background:none;color:#0C4631;font-size:14px;font-weight:600;cursor:pointer}#pt .q-tb:hover{background:rgba(157,129,72,.12)}',
    '#pt .q-em{margin:18px 0;font-size:14px;line-height:22px;color:#57534A}#pt .q-er{margin:8px 0 0;font-size:13px;line-height:19px;color:#8C2F1E}',
    /* 종이 */
    '#pt .q-pt1{flex:none;padding:14px 16px 12px;width:100%;display:flex;justify-content:center}#pt .q-pt1 .q-sg{width:100%;max-width:440px}',
    '#pt .q-vw{flex:1;min-height:0;width:100%;overflow:auto;padding:2px 20px 16px;display:flex}#pt .q-pp{position:relative;margin:auto;flex:none;background:#fff;box-shadow:0 1px 2px rgba(60,45,15,.28),0 18px 36px -14px rgba(60,45,15,.46)}',
    '#pt .q-pp svg{display:block;width:100%;height:auto}#pt .q-pp text{white-space:pre;font-kerning:normal}',
    '#pt .q-ti{position:absolute;padding:0;border:0;border-bottom:1.5px dotted #0C4631;background:none;cursor:text}#pt .q-ti::before{content:"";position:absolute;inset:-14px -8px}#pt .q-ti:hover{background:rgba(12,70,49,.07)}',
    '#pt .q-gp{display:none}@media (hover:hover) and (pointer:fine){#pt .q-gp{display:block;position:absolute;width:20px;margin-left:-10px;cursor:ew-resize;opacity:0;transition:opacity .15s}#pt .q-pp:hover .q-gp,#pt .q-dg .q-gp{opacity:1}#pt .q-gp::before{content:"";position:absolute;left:9px;top:0;bottom:0;width:2px;background:#0C4631;opacity:.55}#pt .q-gp::after{content:"";position:absolute;left:4px;top:-6px;width:12px;height:12px;border-radius:6px;background:#0C4631;box-shadow:0 0 0 2px #fff}}#pt .q-dg,#pt .q-dg *{cursor:ew-resize!important;-webkit-user-select:none;user-select:none}',
    '#pt .q-te{position:absolute;z-index:2;height:40px;padding:0 10px;border:1.5px solid #0C4631;border-radius:8px;background:#FFFEFA;color:#1A1A18;font-size:17px;font-weight:600}',
    '#pt .q-pn{flex:none;display:flex;align-items:center;justify-content:center;gap:8px;width:100%;min-height:58px;padding:0 12px;border-top:1px solid #DACFAE;background:#E4DCC4;font-size:14px;font-variant-numeric:tabular-nums}#pt .q-pn span{min-width:96px;text-align:center;overflow-wrap:anywhere}',
    '#pt .q-sq{width:44px;height:44px;flex:none;display:grid;place-items:center;padding:0;border:0;border-radius:12px;background:none;color:#0C4631;cursor:pointer}#pt .q-sq:hover{background:rgba(157,129,72,.16)}#pt .q-sq[aria-disabled=true]{color:#A79F8B;cursor:default;background:none}',
    '#pt .q-nt{margin:auto;padding:20px;text-align:center;font-size:15px;line-height:24px;color:#57534A}',
    /* 뽑을 것 */
    '#pt .q-ro{display:flex;align-items:center;gap:8px;min-height:56px;border-bottom:1px solid #EEE6D0}#pt .q-ro label{flex:1;min-width:0;display:flex;align-items:center;gap:12px;min-height:55px;cursor:pointer}#pt .q-ro b{display:block;font-size:15px;line-height:21px;font-weight:600}#pt .q-ro span{display:block;font-size:13px;line-height:18px;color:#57534A}#pt .q-ro em{font-style:normal;font-size:14px;color:#57534A}#pt .q-ro strong{font-weight:600;font-size:15px;font-variant-numeric:tabular-nums}',
    '#pt .q-fd{display:flex;align-items:center;justify-content:space-between;gap:10px;width:100%;min-height:60px;margin-top:18px;padding:8px 0;border:0;border-top:1px solid #E3D9BD;border-bottom:1px solid #E3D9BD;background:none;color:#1A1A18;text-align:left;cursor:pointer}#pt .q-fd+.q-fd,#pt .q-fx+.q-fd{margin-top:0;border-top:0}#pt .q-fd b{display:block;font-size:15px;line-height:21px;font-weight:600}#pt .q-fd span span{display:block;font-size:13px;line-height:18px;color:#57534A}',
    '#pt .q-fx{padding:4px 0 12px;border-bottom:1px solid #E3D9BD}',
    '#pt .q-rw{display:flex;align-items:center;justify-content:space-between;gap:10px;min-height:54px;border-bottom:1px solid #EEE6D0;font-size:14px}#pt .q-rw:last-child{border-bottom:0}#pt .q-rw>span{flex:0 1 auto}#pt .q-rw .q-sg{flex:0 1 180px}#pt .q-rw small{display:block;font-size:12px;line-height:16px;color:#57534A}#pt .q-rw .q-st{flex:none;display:flex;align-items:center}#pt .q-rw .q-st b{min-width:62px;text-align:center;font-weight:600;font-variant-numeric:tabular-nums}#pt .q-rw .q-st .q-sq{width:40px;background:linear-gradient(180deg,#FFFEFA,#F7F1E1);height:36px;box-shadow:0 0 0 .75px #CFC19A,0 1px 3px rgba(90,70,30,.2);border-radius:10px;touch-action:manipulation;-webkit-user-select:none;user-select:none}#pt .q-rw .q-st .q-sq[aria-disabled=true]{background:#F1EBDB;box-shadow:0 0 0 .75px #DDD3BA}',
    '#pt .q-rw.v{display:block;padding:10px 0}#pt .q-rw.v>span:first-child{display:block;margin-bottom:6px}#pt .q-rw .q-rg{flex:none;display:flex;align-items:center;gap:6px}',
    '#pt .q-ns{display:flex;flex-wrap:wrap;gap:0 14px}#pt .q-ns label{display:flex;align-items:center;gap:8px;min-height:44px;font-size:14px;cursor:pointer}',
    '#pt .q-go{width:100%;min-height:52px;font-size:16.5px;justify-content:center}#pt .q-go[aria-disabled=true]{opacity:.55}#pt .q-no{margin:9px 0 0;text-align:center;font-size:13px;line-height:18px;color:#57534A}',
    '#pt :focus-visible{outline:2px solid #0C4631;outline-offset:2px}#pt .q-pw:focus{outline:0}',
    '@media (max-width:1100px){#pt .q-pb{grid-template-columns:288px minmax(0,1fr) 288px}#pt .q-sg.q-t4{flex-wrap:wrap}#pt .q-sg.q-t4 button{flex:1 1 40%}}',
    '@media (max-width:899px){#pt .q-pw{width:100vw;height:100vh;height:100dvh;border-radius:0}#pt .q-pb{display:block;overflow-y:auto;-webkit-overflow-scrolling:touch}#pt .q-pl{border-right:0}#pt .q-ls{flex:none;max-height:318px}#pt .q-pm{border-top:1px solid #E3D9BD}#pt .q-vw{flex:none;padding:2px 16px 18px}#pt .q-pr{border-left:0;overflow:visible;padding-bottom:22px}#pt .q-pg{position:sticky;bottom:0;z-index:3;border-left:0;padding-bottom:calc(14px + env(safe-area-inset-bottom,0px))}',
    '#pt .q-sg button{min-height:44px}#pt .q-nb{height:44px;width:58px}#pt .q-rw .q-st .q-sq{width:44px;height:44px}#pt select,#pt .q-se input{height:44px}#pt .q-se svg{top:14px}#pt .q-pw .x{width:44px;height:44px}#pt .q-rw .q-sg{flex-basis:220px}#pt .q-rw .btn{min-height:44px}}',
    '@media (prefers-reduced-motion:reduce){#pt *{transition:none!important}}'
  ].join('\n');
  var CH = '<svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="#57534A" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 3.5l4.5 4.5L6 12.5"/></svg>';
  function ic(d) { return '<svg width="18" height="18" viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="' + d + '"/></svg>'; }

  function create(env) {
    var P = window.HisPaper, esc = env.esc, str = env.str, isArr = env.isArr, has = env.has, toast = env.toast;
    var root = null, on = false, back = '', gen = 0, W, pf = load(), J0 = null, T0 = null, tm = 0, cnt = 0, hold = 0, held = 0, down = 0, wait = false, late = {}, gx = null;

    /* ---- 기억하는 모양 ---- */
    function load() {
      var d = { out: { test: 1, key: 1, hand: 0, fold: 0 }, vf: 'ko', wv: 'en', gf: 'write', mode: 'j', ord: 'o', name: 'b', pass: 1, dup: 1, land: { test: 0, hand: 0, fold: 0 } }, o, k;
      try { o = JSON.parse(window.localStorage.getItem(LS) || 'null'); } catch (e) { o = null; }
      if (!o || typeof o !== 'object') return d;
      function one(k2, a) { if (a.indexOf(o[k2]) >= 0) d[k2] = o[k2]; }
      one('vf', ['ko', 'en', 'mix']); one('wv', ['ko', 'en', 'mix']); one('gf', ['write', 'mean', 'blank', 'scr']); one('mode', ['j', 'n']); one('ord', ['o', 's', 'ab']); one('name', ['b', 'n']); one('pass', [0, 1]); one('dup', [0, 1]);
      for (k in d.out) if (o.out && (o.out[k] === 0 || o.out[k] === 1)) d.out[k] = o.out[k];
      for (k in d.land) if (o.land && (o.land[k] === 0 || o.land[k] === 1)) d.land[k] = o.land[k];
      return d;
    }
    function keep() { try { window.localStorage.setItem(LS, JSON.stringify(pf)); } catch (e) { /* 저장소 막힘 = 이 창 동안만 */ } }

    /* ---- 고를 수 있는 것 ---- */
    function D() { return env.D(); }
    function ids(a) {                                  // 세트를 보는 반('*' = 내 반 모두)
      var o = [], i;
      a = isArr(a) ? a : [];
      for (i = 0; i < a.length; i += 1) if (a[i] !== '*' && o.indexOf(a[i]) < 0) o.push(a[i]);
      if (a.indexOf('*') >= 0) D().my.forEach(function (c) { if (o.indexOf(c.id) < 0) o.push(c.id); });
      return o;
    }
    function sets() { return (env.S.set && isArr(env.S.set.items) ? env.S.set.items : []).filter(function (x) { return x && KD.indexOf(x.kind) >= 0; }); }
    function boxes() { var a = env.boxItems(); return (a.length ? a : W.bx || []).filter(function (x) { return x && KD.indexOf(x.kind) >= 0; }); }
    function classes() {                               // 부수 · 이름에 쓸 반: 내 반 + 고른 세트를 보는 반
      var o = D().my.map(function (c) { return c.id; });
      W.pk.forEach(function (p) { p.cls.forEach(function (c) { if (o.indexOf(c) < 0 && has(D().cname, c)) o.push(c); }); });
      return o;
    }
    function cls() {
      var a = classes(), i;
      if (W.cls && a.indexOf(W.cls) >= 0) return W.cls;
      for (i = 0; i < a.length; i += 1) if (W.pk.length && W.pk.every(function (p) { return p.cls.indexOf(a[i]) >= 0; })) return a[i];
      for (i = 0; i < a.length; i += 1) if (W.pk.some(function (p) { return p.cls.indexOf(a[i]) >= 0; })) return a[i];
      return a[0] || '';
    }
    function cn() { var c = W.tab === 'w' ? W.wc : cls(); return str(D().cname[c]); }
    function stu() { var c = cls(); return c ? env.stu([c]) : []; }
    function offK(t, id) { return t + (t === 'w' ? W.wc : cls()) + '|' + id; }   /* 뺀 학생은 반마다 따로 */
    function names() { return pf.name === 'n' ? stu().filter(function (s) { return !W.off[offK('n', s.skey)]; }).map(function (s) { return s.sname; }) : []; }

    function key(id, box) { return (box ? 'b:' : 's:') + id; }
    function at(k) { var i; for (i = 0; i < W.pk.length; i += 1) if (W.pk[i].k === k) return i; return -1; }
    function add(it, box) {
      var k = key(it.id, box), p, my = gen;
      if (at(k) >= 0) return;
      p = { k: k, id: it.id, box: !!box, kind: it.kind, title: str(it.title), set: null, err: '', n: '', a: '', b: '',
        cls: ids(box ? (isArr(it.up) ? it.up : []).map(function (u) { return u.cls; }) : it.class_ids) };
      W.pk.push(p);
      W.pk.sort(function (x, y) { return KD.indexOf(x.kind) - KD.indexOf(y.kind) || x.box - y.box || pos(x) - pos(y); });
      Promise.resolve().then(function () { return box ? env.boxFull(it.id) : env.full(it.id); }).then(function (r) {
        var tq;
        if (box) { if (!r || !r.ok || !r.set) throw { r: r }; r = r.set; }
        if (my !== gen) return;
        p.set = r; if (r.title) p.title = str(r.title);
        p.all = (isArr(r.items) ? r.items : []).filter(function (x) { return x && typeof x === 'object'; });
        p.nu = nums(p.all); p.pc = +(r.pass_pc || it.pass_pc) || 90;
        tq = env.L.setTq ? env.L.setTq(p.all.length, r.test_n != null ? r.test_n : it.test_n) : null;
        p.n = String(tq !== null ? tq : p.all.length); p.a = String(p.nu[0] || 1); p.b = String(p.nu[p.nu.length - 1] || 1);
        if (at(k) >= 0) all();
      }).then(null, function (e) { if (my === gen) { p.err = env.err(e && e.r ? e.r : { err: 'network' }); all(); } });
    }
    function pos(p) { var a = p.box ? boxes() : sets(), i; for (i = 0; i < a.length; i += 1) if (a[i].id === p.id) return i; return 1e6; }
    function nums(a) {                                 // 세트 표의 «번호» 칸 · 모두 숫자이고 차례대로 커질 때만, 아니면 1부터
      var o = [], i, v;
      for (i = 0; i < a.length; i += 1) { v = int(str(a[i].n)); if (isNaN(v) || (i && v < o[i - 1])) return a.map(function (x, j) { return j + 1; }); o.push(v); }
      return o;
    }
    function int(v) { v = str(v).trim(); return /^\d{1,5}$/.test(v) ? +v : NaN; }
    function rng(p) {
      var a = int(p.a), b = int(p.b), lo = p.nu[0], hi = p.nu[p.nu.length - 1];
      if (!p.all.length) return [];
      if (isNaN(a) || isNaN(b) || a > b || a > hi || b < lo || a < lo || b > hi) return null;
      return p.all.filter(function (x, i) { return p.nu[i] >= a && p.nu[i] <= b; });
    }
    function bad(p) {                                  // 칸에 잘못 적은 것(세트 이름과 함께 단추 위에)
      if (!p.set) return '';
      if (str(p.n).trim() !== '' && isNaN(int(p.n))) return '문항 수는 숫자로 적어 주세요. 비우면 전부예요.';
      if (!rng(p)) return '«' + p.title + '» 번호는 ' + p.nu[0] + '부터 ' + p.nu[p.nu.length - 1] + ' 안에서, 앞 번호가 뒤 번호보다 작게 적어 주세요.';
      return '';
    }

    /* ---- 문항 → 한 벌(책) ---- */
    function say(e) { return env.L.sayText ? str(env.L.sayText(e)) : str(e).replace(/\s*\/\s*/g, ' '); }
    function same(kd, e) {                             // 종이에 찍히는 글이 모두 같으면 같은 문항
      return kd + JSON.stringify((kd === 'voc' ? [e.w, e.m] : kd === 'gram' ? [e.s, e.a, e.p] : [say(e.e), e.t]).map(function (v) { return str(v).replace(/\s+/g, ' ').trim(); }));
    }
    function item(kd, e) {
      if (kd === 'voc') return { w: str(e.w), m: str(e.m) };
      if (kd === 'gram') return { s: str(e.s), a: str(e.a), x: str(e.x), p: str(e.p) };
      return { e: say(e.e), t: str(e.t), b: P.bold(say(e.e), e.p) };
    }
    function uniq(p, seen) {
      var out = [], ad = [];
      (rng(p) || []).forEach(function (e) { var t = '#' + same(p.kind, e); if (has(seen, t)) return; out.push(e); ad.push(t); });
      ad.forEach(function (t) { seen[t] = 1; });
      return out;
    }
    function seedOf(a) { return 'pt:' + a.map(function (p) { return p.k; }).join('|'); }
    function parts(a, sd, form, hand) {                // a = 고른 세트들 → 갈래마다 문항
      var g = {}, seen = {}, need = 0, rnd = false;
      a.forEach(function (p) {
        var pl = uniq(p, seen), n = int(p.n), ix;
        if (!hand) {
          if (n >= 1 && n < pl.length) { rnd = true; ix = P.pick(pl.length, n, P.seeded(sd + '|n|' + p.k)).sort(function (x, y) { return x - y; }); pl = ix.map(function (i) { return pl[i]; }); }
          need += pl.length * p.pc;
        }
        (g[p.kind] = g[p.kind] || []).push.apply(g[p.kind], pl.map(function (e) { return item(p.kind, e); }));
      });
      g = KD.filter(function (k) { return g[k] && g[k].length; }).map(function (k) {
        var it = g[k], f = k === 'voc' ? pf.vf : k === 'gu' ? pf.gf : '', q;
        if (!hand && k === 'gu' && f === 'blank') {
          rnd = true; q = env.L.setPrint({ kind: 'gu', items: it }, 'blank', { shuffle: false, rnd: P.seeded(sd + '|b') }).q;
          it.forEach(function (x, i) { x.ws = q[i].words; });
        }
        if (!hand && pf.ord !== 'o') { rnd = true; it = P.pick(it.length, it.length, P.seeded(sd + '|' + k + '|' + form)).map(function (i) { return it[i]; }); }
        return { kd: k, f: f, items: it };
      });
      return { ps: g, need: Math.floor((need + 99) / 100), rnd: rnd };
    }
    function total(ps) { return ps.reduce(function (s, p) { return s + p.items.length; }, 0); }
    function wrongItems(s) {
      var v = [], c = [], r = [], u = [];
      s.items.forEach(function (x) {
        if (!x) return;
        if (x.kd === 'voc') v.push({ w: str(x.a), m: str(x.q) });
        else if (x.kd === 'gu') u.push({ e: say(x.a), t: str(x.q), b: say(x.a) });
        else (x.f !== 'r' && /\([^()]*\/[^()]*\)/.test(str(x.q)) ? c : r).push({ s: str(x.q), a: str(x.a), x: '', p: str(x.pt), f: x.f });
      });
      return [{ kd: 'voc', f: pf.wv, items: v }, { kd: 'gu', f: 'write', items: u }, { kd: 'gram', f: '', items: c.concat(r) }].filter(function (p) { return p.items.length; });
    }
    function wrongs() {                                // 명단 차례 · 명단 밖 줄은 뺌 · 최근 7일에 없으면 전부
      var by = {}, cut = W.wr && W.wr.today ? env.addDays(W.wr.today, -6) : '';
      if (!W.wr || !W.wr.rows) return [];
      W.wr.rows.forEach(function (r) { if (r && r.sid) by['#' + r.sid] = isArr(r.items) ? r.items : []; });
      return env.stu([W.wc]).map(function (s) {
        var a = by['#' + s.skey] || [], b = W.rg === 'd7' ? a.filter(function (x) { return x && str(x.z) >= cut; }) : a, c = {};
        if (!b.length) b = a;
        b.forEach(function (x) { if (x) c[x.kd] = (c[x.kd] || 0) + 1; });
        return { sid: s.skey, name: s.sname, items: b, fb: W.rg === 'd7' && b === a && a.length && !a.some(function (x) { return x && str(x.z) >= cut; }), c: c };
      });
    }
    /* 책 = 한 벌로 인쇄될 것 {k 열쇠, sid 모양을 나누는 이름, lab 이름표, ps 갈래, rest 머리 작은 줄, ttl 제목, code, who 학생} */
    function books(hand) {
      var out = [], F = pf.ord === 'ab' && !hand ? ['A', 'B'] : [''], ok = W.pk.filter(function (p) { return p.set && p.all.length; }), sep = pf.mode === 'n' && ok.length > 1;
      if (W.tab === 'w') {
        wrongs().forEach(function (s) {
          var ps, t = has(W.ttl, 'w') ? W.ttl.w : '틀린 것 다시 풀기';
          if (!s.items.length || W.off[offK('w', s.sid)]) return;
          ps = wrongItems(s); if (!ps.length) return;
          out.push({ k: 'w' + s.sid, sid: 'w', tk: 'w', lab: s.name, who: s.name, ps: ps, ttl: t, base: t, rest: hand ? '외우기' : kinds(ps, 0), code: P.code(s.sid + JSON.stringify(ps)), foot: '히즈클래스에서 다른 날 두 번 맞히면 빠져요' });
        });
        return out;
      }
      (sep ? ok.map(function (p) { return [p]; }) : ok.length ? [ok] : []).forEach(function (a) {
        var sd = env.seed(seedOf(a)), k = sep ? a[0].k : '*';
        F.forEach(function (f) {
          var r = parts(a, sd, f, hand), t = has(W.ttl, k) ? W.ttl[k] : a.length === 1 ? a[0].title : (cn() ? cn() + (hand ? ' 외우기' : ' 시험') : hand ? '외우기' : '시험');
          if (!r.ps.length) return;
          out.push({ k: k + f, sid: k, tk: k, form: f, rnd: r.rnd, ps: r.ps, set: a.length === 1 ? a[0].title : '', lab: (sep ? a[0].title : '') + (sep && f ? ' · ' : '') + (f ? f + '형' : ''), base: t, ttl: t + (f ? ' · ' + f + '형' : ''),
            rest: hand ? '외우기' : kinds(r.ps, pf.pass ? r.need : 0), code: P.code(f + JSON.stringify(r.ps)) });
        });
      });
      return out;
    }
    function lab(a, v) { var i; for (i = 0; i < a.length; i += 1) if (a[i][0] === v) return a[i][1]; return ''; }
    function kinds(ps, need) {
      var p = ps[0], t = ps.length > 1 ? ps.map(function (q) { return P.KN[q.kd] + ' ' + q.items.length; }).join(' · ') : p.kd === 'voc' ? (p.f === 'mix' ? '뜻과 영어 섞어 쓰기' : lab(VF, p.f)) : p.kd === 'gu' ? lab(GF, p.f) : '문법';
      return t + (need ? ' · ' + need + '개부터 통과' : '');
    }

    /* ---- 종이 셈(같은 것은 다시 셈하지 않음) ---- */
    var ST = {}, SG = {}, jobs = {}, jn = 0, bk = {};
    function base(t) { return t === 'key' ? 'test' : t; }
    function list(t) {
      var h = t === 'hand' || t === 'fold', k = h ? 'h' : 't';
      if (!bk[k]) bk[k] = books(h);
      return t === 'fold' ? bk[k].filter(function (b) { return b.ps[0].kd === 'voc'; }) : bk[k];
    }
    /* 머리 작은 줄: 제목에 있는 말은 되풀이하지 않음 — 반 이름이 있으면 빼고, «외우기»가 있으면 종류 이름만. 제목이 세트 이름 그대로면 모두 찍음 */
    function small(t, b) {
      var c = cn(), own = b.set && b.base === b.set, mem = t === 'hand' || t === 'fold', kn = mem && !own && b.base.indexOf('외우기') >= 0, a = [];
      if (own || !c || b.base.indexOf(c) < 0) a.push(c || '히즈어학원');
      if (b.who && t !== 'test') a.push(b.who);
      return { book: a.join(' · '), rest: t === 'fold' ? (kn ? '어휘 · 접는 복습지' : '접어서 외우기') : b.rest, kn: kn };
    }
    function opt(t, b) {
      var tt = base(t), k = tt + '|' + b.sid, sg = b.sid === 'w' ? pf.wv : b.ps.map(function (p) { return p.kd + (tt === 'test' ? p.f : '') + p.items.length; }).join(), st, x, o, s = small(t, b);
      if (SG[k] !== sg) { SG[k] = sg; ST[k] = {}; }
      st = { land: pf.land[tt] }; for (x in ST[k]) st[x] = ST[k][x];
      o = { type: t, st: st, h: { book: s.book, rest: s.rest, kn: s.kn, title: b.ttl, code: tt === 'test' ? b.code : '', named: t === 'test', foot: tt === 'test' ? b.foot || '' : '' },
        parts: b.ps.map(function (p) { return { kd: p.kd, f: p.f, items: p.items.map(function (it) { var c = {}, q; for (q in it) c[q] = it[q]; return c; }) }; }) };
      return { o: o, k: k };
    }
    function job(t, b) {
      var q = opt(t, b), k = [t, b.k, b.code, JSON.stringify(q.o.h), JSON.stringify(q.o.st), t === 'hand' || t === 'fold' ? JSON.stringify(b.ps) : ''].join('|');
      if (!has(jobs, k)) { if (jn > 400) { jobs = {}; jn = 0; } jobs[k] = P.job(q.o); jn += 1; }
      return jobs[k];
    }
    function copies(t) {
      var v;
      if (t === 'test' && names().length) return names().length;
      v = str(W.cp[t]).trim(); if (v !== '') return isNaN(int(v)) ? NaN : int(v);
      return t === 'key' ? 1 : stu().length || 1;
    }
    /* 뽑을 차례: 갈래마다, 한 학생이 받을 것끼리 이어서(A · B형은 번갈아) */
    function pieces() {
      var out = [];
      TY.forEach(function (y) {
        var t = y[0], bs, n, nm, i;
        if (!pf.out[t]) return;
        bs = list(t);
        if (W.tab === 'w') { bs.forEach(function (b) { out.push([t, b, b.who]); }); return; }
        n = copies(t); nm = t === 'test' ? names() : [];
        for (i = 0; i < n && i < 500; i += 1) bs.forEach(function (b) { if (t === 'key' || !b.form || b.form === (i % 2 ? 'B' : 'A')) out.push([t, b, nm[i] || '']); });
      });
      return out;
    }

    /* ---- 그리기 ---- */
    function seg(id, a, v, c, lb) {
      return '<div class="q-sg' + (c ? ' ' + c : '') + '" role="group"' + (lb ? ' aria-label="' + esc(lb) + '"' : '') + '>' + a.map(function (x) {
        return '<button type="button" data-p="' + id + '" data-v="' + esc(x[0]) + '" data-f="' + id + '.' + esc(x[0]) + '" class="' + (x[0] === v ? 'on' : '') + '" aria-pressed="' + (x[0] === v) + '">' + (x[2] || esc(x[1])) + '</button>';
      }).join('') + '</div>';
    }
    /* 칸을 고치고 바로 다른 칸이나 단추를 누르면 change 가 누르는 도중에 옴 → 누르던 것이 바뀌지 않게, 손을 떼고 초점이 옮겨진 뒤에 그림 */
    function busy() { return wait || (down && Date.now() - down < 3000); }
    function holdOn(k, f) { delete late[k]; if (busy()) late[k] = f; return busy(); }
    function flush() {
      var a = late, k;
      if (!on || busy()) return;
      late = {}; for (k in a) if (has(a, k)) a[k]();
    }
    function put(el, h) {                              // 다시 그려도 초점 · 커서 · 스크롤은 제자리
      var a = document.activeElement, f = a && el.contains(a) ? a.getAttribute('data-f') : '', s = null, ls = el.querySelector('.q-ls'), y = ls ? ls.scrollTop : 0, v = el.querySelector('.q-vw'), vx = v ? [v.scrollLeft, v.scrollTop] : null, i, b;
      if (f) { try { s = [a.selectionStart, a.selectionEnd]; } catch (e) { s = null; } }
      el.innerHTML = h;
      ls = el.querySelector('.q-ls'); if (ls) ls.scrollTop = y;
      v = el.querySelector('.q-vw'); if (v && vx) { v.scrollLeft = vx[0]; v.scrollTop = vx[1]; }
      if (!f) return;
      b = el.querySelectorAll('[data-f]');
      for (i = 0; i < b.length; i += 1) if (b[i].getAttribute('data-f') === f) { b[i].focus({ preventScroll: true }); if (s && s[0] !== null) { try { b[i].setSelectionRange(s[0], s[1]); } catch (e2) { /* 글 칸이 아님 */ } } return; }
      root.querySelector('.q-pw').focus({ preventScroll: true });
    }
    function q(s) { return root.querySelector(s); }
    function meta(x) { return P.KN[x.kind] + ' ' + (+x.n || 0) + env.unit(x.kind); }
    function row(x, box) {
      var k = key(x.id, box), i = at(k), p = i < 0 ? null : W.pk[i];
      return '<div class="q-li"><label><input type="checkbox" data-i="pk" data-v="' + esc(k) + '" data-f="pk.' + esc(k) + '"' + (p ? ' checked' : '') + '><p><b>' + esc(x.title) + '</b><span' + (p && p.err ? ' class="q-er"' : '') + '>' + esc(p && p.err ? p.err : meta(x)) + '</span></p></label>' +
        (p && p.set ? '<input type="text" inputmode="numeric" maxlength="5" class="q-nb" data-i="n" data-v="' + esc(k) + '" data-f="n.' + esc(k) + '" value="' + esc(p.n) + '" placeholder="' + p.all.length + '" aria-label="' + esc(x.title + ' 문항 수') + '">' : '') + '</div>';
    }
    function left() {
      if (holdOn('left', left)) return;
      var h = seg('tab', [['s', '세트'], ['w', '학생이 틀린 것']], W.tab, '', '무엇으로 뽑을지'), g = [], by = {}, s = W.q.trim().toLowerCase(), fo = [], fb = {}, a, any = 0;
      function hit(x, n) { return !s || (str(x.title) + ' ' + n).toLowerCase().indexOf(s) >= 0; }
      if (W.tab === 'w') { put(q('.q-pl'), h + leftW()); return; }
      h += '<div class="q-se"><svg width="17" height="17" viewBox="0 0 18 18" fill="none" stroke="#6B6557" stroke-width="1.6" stroke-linecap="round" aria-hidden="true"><circle cx="8" cy="8" r="5.2"/><path d="M12 12l3.6 3.6"/></svg><input type="search" data-i="q" data-f="q" value="' + esc(W.q) + '" placeholder="이름으로 찾기" aria-label="이름으로 찾기" autocomplete="off"></div><div class="q-ls">';
      sets().forEach(function (x) { var n = env.clsNames(x.class_ids) || (env.who ? env.who(x) : '반 없음'); if (!hit(x, n) || (env.skip && env.skip(x) && at(key(x.id, false)) < 0)) return; if (!has(by, '#' + n)) { by['#' + n] = []; g.push(n); } by['#' + n].push(x); any += 1; });
      g.forEach(function (n) { h += '<h5>' + esc(n) + '</h5>' + by['#' + n].map(function (x) { return row(x, false); }).join(''); });
      boxes().forEach(function (x) { var n = str(x.folder); if (!hit(x, n)) return; if (!has(fb, '#' + n)) { fb['#' + n] = []; fo.push(n); } fb['#' + n].push(x); any += 1; });
      if (fo.length) {
        fo.sort(function (x, y) { return x.localeCompare(y, 'ko', { numeric: true }); });
        h += '<h5>보관함</h5>';
        fo.forEach(function (n) {
          var o = !!s || fo.length === 1 || !!W.fo['#' + n] || fb['#' + n].some(function (x) { return at(key(x.id, true)) >= 0; });
          h += '<button type="button" class="q-fo" data-p="fo" data-v="' + esc(n) + '" data-f="fo.' + esc(n) + '" aria-expanded="' + o + '"><span>' + esc(n || '폴더 없음') + '</span><i>' + fb['#' + n].length + '</i>' + CH + '</button>';
          if (o) h += fb['#' + n].map(function (x) { return row(x, true); }).join('');
        });
      }
      if (!any) h += '<p class="q-em">' + (s ? '«' + esc(W.q.trim()) + '» 세트가 없어요.' : '아직 올린 세트가 없어요.') + '</p>';
      h += '</div><div class="q-su"><b>' + sum() + '</b>' + (W.pk.length ? '<button type="button" class="q-tb" data-p="none" data-f="none">모두 빼기</button>' : '') + '</div>';
      put(q('.q-pl'), h);
    }
    function sum() {
      var b = W.pk.length ? list('test') : [], n = 0;
      b.forEach(function (x) { if (x.form !== 'B') n += total(x.ps); });
      return W.pk.length + '세트 · ' + n + '문항';
    }
    function sel(id, v, a, lb) {
      return '<select data-i="' + id + '" data-f="' + id + '" aria-label="' + lb + '">' + a.map(function (c) { return '<option value="' + esc(c) + '"' + (c === v ? ' selected' : '') + '>' + esc(D().cname[c] || '지워진 반') + '</option>'; }).join('') + '</select>';
    }
    function wcs() {                                   // 어휘 · 문법 세트를 보는 반(없으면 내 반)
      var o = [];
      sets().forEach(function (x) { if (x.kind !== 'gu') ids(x.class_ids).forEach(function (c) { if (o.indexOf(c) < 0 && has(D().cname, c)) o.push(c); }); });
      if (!o.length) o = D().my.map(function (c) { return c.id; });
      if (W.wc && o.indexOf(W.wc) < 0) o.unshift(W.wc);
      return o.sort(function (a, b) { return env.cmpKo(str(D().cname[a]), str(D().cname[b])); });
    }
    function leftW() {
      var h = '<div class="q-se">' + sel('wc', W.wc, wcs(), '반') + '</div><div class="q-se" style="margin-top:4px">' + seg('rg', [['all', '쌓인 것 모두'], ['d7', '최근 7일']], W.rg, '', '범위') + '</div><div class="q-ls">', a, n = 0, t = 0, any = 0, off = 0, cur = list('test')[W.b];
      if (!W.wr || W.wr.wait) return h + '<p class="q-em">불러오는 중이에요</p></div>';
      if (W.wr.err) return h + '<p class="q-em" role="alert">' + esc(W.wr.err) + '</p>' + (W.wr.old ? '' : '<button type="button" class="btn" data-p="wre" data-f="wre">다시 해 보기</button>') + '</div>';
      a = wrongs();
      if (!a.length) h += '<p class="q-em">이 반에 학생이 없어요.</p>';
      else if (!a.some(function (s) { return s.items.length; })) h += '<p class="q-em" role="status">쌓인 오답이 있는 학생이 없어요. 틀린 문항은 다른 날 두 번 맞히면 빠져요.</p>';
      a.forEach(function (s) {
        var x = !!W.off[offK('w', s.sid)], m = KD.filter(function (k) { return s.c[k]; }).map(function (k) { return P.KN[k] + ' ' + s.c[k]; }).join(' · ');
        if (!s.items.length) { h += '<div class="q-li"><label style="cursor:default"><input type="checkbox" disabled aria-label="' + esc(s.name) + '"><p><b style="font-weight:400">' + esc(s.name) + '</b><span>오답 없음 · 인쇄 안 함</span></p></label></div>'; return; }
        any += 1; if (x) off += 1; else { n += 1; t += s.items.length; }
        h += '<div class="q-li"><input type="checkbox" data-i="ws" data-v="' + esc(s.sid) + '" data-f="ws.' + esc(s.sid) + '"' + (x ? '' : ' checked') + ' aria-label="' + esc(s.name + ' 인쇄에 넣기') + '"><button type="button" class="q-nm' + (cur && cur.k === 'w' + s.sid ? ' on' : '') + '" data-p="see" data-v="' + esc(s.sid) + '" data-f="see.' + esc(s.sid) + '"><p><b>' + esc(s.name) + '</b><span>' + m + (s.fb ? ' · 최근 7일에 없어 전부' : '') + '</span></p></button></div>';
      });
      return h + '</div><div class="q-su"><b>' + n + '명 · ' + t + '문항</b>' + (any ? '<button type="button" class="q-tb" data-p="wall" data-f="wall">' + (off < any ? '모두 빼기' : '모두 고르기') + '</button>' : '') + '</div>';
    }

    function views() { return TY.filter(function (y) { return y[0] !== 'fold' || list('fold').length; }); }
    function mid() {
      if (holdOn('mid', mid)) return;
      var el = q('.q-pm'), L0 = list(W.v), b, h, B, r, x, pc, bs, svg, lb, first, last, e;
      if (W.v === 'fold' && !L0.length && list('test').length) { W.v = 'test'; L0 = list('test'); }
      if (W.b >= L0.length) { W.b = Math.max(0, L0.length - 1); W.p = 1; }
      b = L0[W.b]; J0 = b ? job(W.v, b) : null;
      if (!J0) {
        T0 = null; W.te = false; e = W.pk.filter(function (p) { return p.err; })[0];
        h = W.tab === 'w' ? (!W.wr || W.wr.wait ? '불러오는 중이에요' : '인쇄할 학생을 골라 주세요') : !W.pk.length ? '왼쪽에서 세트를 고르면<br>종이가 여기에 보여요' : e ? esc(e.err) : W.pk.some(function (p) { return !p.set; }) ? '불러오는 중이에요' : '넣을 문항이 없어요';
        put(el, '<p class="q-nt">' + h + '</p>'); return;
      }
      if (W.p > J0.n) W.p = J0.n;
      T0 = P.tune(opt(W.v, b).o, J0);
      svg = J0.page(W.p); if (W.v === 'test') svg = P.named(svg, W.tab === 'w' ? b.who : names()[W.b % 2 && b.form ? 1 : 0] || '');
      B = P.box(); r = Math.min(P.tw(b.ttl, 16.5, 'B'), (B.R - B.L - 36) / 3 + 25); pc = function (v, of) { return (v / of * 100).toFixed(2) + '%'; };
      bs = L0.length; first = W.p === 1 && W.b === 0; last = W.p === J0.n && W.b === bs - 1;
      lb = (b.lab ? b.lab + ' · ' : '') + W.p + ' / ' + J0.n + '쪽';
      h = '<div class="q-pt1">' + seg('v', views(), W.v, views().length > 3 ? 'q-t4' : '', '볼 종이') + '</div><div class="q-vw' + (W.zoom ? ' q-big' : '') + '" tabindex="0" role="img" aria-label="' + esc(lab(TY, W.v) + ' 미리 보기 · ' + lb) + '"><div class="q-pp" data-w="' + B.W + '" data-h="' + B.H + '">' + svg + '</div></div>' +
        '<div class="q-pn"><button type="button" class="q-sq" data-p="pv" data-f="pv" aria-label="앞 쪽" aria-disabled="' + first + '">' + ic('M11 4L6 9l5 5') + '</button><span role="status">' + esc(lb) + '</span><button type="button" class="q-sq" data-p="nx" data-f="nx" aria-label="다음 쪽" aria-disabled="' + last + '">' + ic('M7 4l5 5-5 5') + '</button>' +
        '<button type="button" class="q-sq" data-p="zm" data-f="zm" aria-pressed="' + !!W.zoom + '" aria-label="크게 보기">' + ic('M12 8a4 4 0 1 1-8 0 4 4 0 0 1 8 0zM11 11l4 4' + (W.zoom ? 'M6.4 8h3.2' : 'M6.4 8h3.2M8 6.4v3.2')) + '</button></div>';
      put(el, h);
      x = 'left:' + pc(B.L, B.W) + ';top:' + pc(40, B.H) + ';';
      q('.q-pp').insertAdjacentHTML('beforeend', W.te ? '<input type="text" class="q-te" data-i="tt" data-f="tt" maxlength="60" aria-label="제목" value="' + esc(b.base) + '" style="' + x + 'width:' + (B.W > 700 ? 60 : 82) + '%;margin-top:-10px">' :
        '<button type="button" class="q-ti" data-p="te" data-f="te" aria-label="' + esc('제목 고치기 · ' + b.base) + '" title="제목 고치기" style="' + x + 'width:' + (Math.max(r, 40) / B.W * 100).toFixed(2) + '%;height:' + (20 / B.H * 100).toFixed(2) + '%"></button>');
      e = W.te ? -1 : barAt();
      if (e >= 0) q('.q-pp').insertAdjacentHTML('beforeend', '<span class="q-gp" data-g="' + e + '" title="끌어서 칸 폭 맞추기" aria-hidden="true" style="left:' + pc(J0.r.bars[0], B.W) + ';top:' + pc(B.Y0, B.H) + ';height:' + pc(B.Y1 - B.Y0, B.H) + '"></span>');
      size();
    }
    function size() {
      var v = q('.q-vw'), p = q('.q-pp'), w, h, W1, H1, n;
      if (!v || !p) return;
      W1 = +p.getAttribute('data-w'); H1 = +p.getAttribute('data-h'); n = window.innerWidth < 900;
      w = v.clientWidth - (n ? 32 : 40); h = v.clientHeight - 18;
      if (W.zoom) w = Math.max(w, W1 * 1.75); else if (!n) w = Math.min(w, h * W1 / H1);
      p.style.width = Math.max(200, Math.floor(w)) + 'px';
    }

    function copyBox(t, x) {
      var v = copies(t), ro = W.tab === 'w' || (t === 'test' && names().length);
      if (ro) return '<strong>' + (W.tab === 'w' ? list(t).length : v) + '</strong><em>명</em>';
      return '<input type="text" inputmode="numeric" maxlength="3" class="q-nb' + (isNaN(v) ? ' q-bad' : '') + '" data-i="cp" data-v="' + t + '" data-f="cp.' + t + '" value="' + esc(str(W.cp[t]) !== '' ? W.cp[t] : v) + '" aria-label="' + esc(x + ' 부수') + '"><em>부</em>';
    }
    function right() {
      if (holdOn('right', right)) return;
      var w = W.tab === 'w', kd = {}, h = '', cs = classes(), n = stu().length, who = w ? '학생마다 이름을 찍어요' : cn() ? cn() + ' ' + n + '명' : '', ft = list('fold').length, two, sb, s;
      if (w) list('test').forEach(function (b) { b.ps.forEach(function (p) { kd[p.kd] = 1; }); }); else W.pk.forEach(function (p) { kd[p.kind] = 1; });
      h += '<h4>뽑을 것</h4>';
      if (!w && cs.length > 1) h += sel('cls', cls(), cs, '부수와 이름에 쓸 반');
      TY.forEach(function (y) {
        var t = y[0], dis = t === 'fold' && !ft && (W.pk.length || w), o = !!pf.out[t] && !dis;
        h += '<div class="q-ro"><label><input type="checkbox" data-i="out" data-v="' + t + '" data-f="out.' + t + '"' + (o ? ' checked' : '') + (dis ? ' disabled' : '') + '><span style="flex:1"><b style="color:#1A1A18">' + y[1] + '</b><span>' +
          esc(t === 'test' ? (w ? '학생마다 새 장' : names().length ? '이름을 찍어서' : who) : t === 'key' ? (w ? '학생마다 새 장' : '선생님용') : t === 'hand' ? '영어와 뜻' : dis ? '어휘가 있을 때만' : '어휘 · 접어서 두 번') + '</span></span></label>' + (o ? copyBox(t, y[1]) : '') + '</div>';
      });
      if (T0 && T0.ch.length > 1 && !w) h += '<h4>쪽수' + (W.v === 'test' || W.v === 'key' ? '' : ' <em>' + lab(TY, W.v) + '</em>') + '</h4>' + seg('p', T0.ch.map(function (c) { return [String(c.p), '', '<b>' + c.n + '쪽</b>' + (c.rec ? '<small>추천</small>' : '')]; }), T0.ch.filter(function (c) { return c.on; }).map(function (c) { return String(c.p); })[0], 'q-pc', '쪽수');
      if (kd.voc) h += '<h4>어휘 문제</h4>' + seg('vf', VF, w ? pf.wv : pf.vf, '', '어휘 문제');
      if (kd.gu && !w) h += '<h4>구문 문제</h4>' + seg('gf', GF, pf.gf, 'q-two', '구문 문제');
      if (!w && W.pk.length > 1) h += '<h4>세트가 여럿일 때</h4>' + seg('mode', [['j', '한 장에 이어서'], ['n', '세트마다 새 장']], pf.mode, '', '세트가 여럿일 때');
      if (T0) {
        h += '<button type="button" class="q-fd" data-p="fx" data-v="t" data-f="fx.t" aria-expanded="' + !!W.fx.t + '"><span><b>직접 맞추기</b><span>' + (T0.own ? '직접 맞춘 모양이에요' : '지금은 추천 그대로예요') + '</span></span>' + CH + '</button>';
        if (W.fx.t) {
          h += '<div class="q-fx"><p class="q-em" style="margin:8px 0 2px;font-size:13px">' + lab(TY, base(W.v)) + (base(W.v) === 'test' ? '와 정답지' : '') + '의 모양이에요</p>';
          T0.rows.forEach(function (r, i) {
            h += '<div class="q-rw"><span>' + r.lab + (r.b !== undefined ? '<small>추천' + (String(r.b) === String(r.seg ? r.v : r.val) ? '' : ' ' + r.b + (r.seg ? r.u : '')) + '</small>' : '') + '</span>' + (r.seg ? seg('ts', r.seg.map(function (x) { return [i + ':' + x[0], x[1]]; }), i + ':' + r.v, '', r.lab) :
              '<span class="q-st"><button type="button" class="q-sq" data-p="dn" data-v="' + i + '" data-f="dn.' + i + '" aria-label="' + r.lab + ' 줄이기" aria-disabled="' + !r.dn + '">' + ic('M4.5 9h9') + '</button><b role="status">' + r.val + '</b><button type="button" class="q-sq" data-p="up" data-v="' + i + '" data-f="up.' + i + '" aria-label="' + r.lab + ' 늘리기" aria-disabled="' + !r.up + '">' + ic('M4.5 9h9M9 4.5v9') + '</button></span>') + '</div>';
          });
          if (T0.tiny) h += '<p class="q-er" role="status">글자가 많이 작아요</p>';
          if (T0.own || ST[opt(W.v, list(W.v)[W.b]).k].p) h += '<button type="button" class="btn" data-p="rec" data-f="rec" style="margin-top:8px">추천대로</button>';
          h += '</div>';
        }
      }
      two = [pf.ord === 'o' ? '차례 그대로' : pf.ord === 's' ? '섞기' : 'A · B형', pf.name === 'n' ? '학생마다' : '이름 빈칸', pf.dup ? '양면' : '단면'];
      if (w) two = [two[2]];
      h += '<button type="button" class="q-fd" data-p="fx" data-v="m" data-f="fx.m" aria-expanded="' + !!W.fx.m + '"><span><b>모양 바꾸기</b><span>' + two.join(' · ') + '</span></span>' + CH + '</button>';
      if (W.fx.m) {
        h += '<div class="q-fx">';
        if (!w) {
          h += '<div class="q-rw v"><span>차례</span>' + seg('ord', [['o', '그대로'], ['s', '섞기'], ['ab', 'A · B형']], pf.ord, '', '차례') + '</div>';
          if (list('test').some(function (b) { return b.rnd; })) h += '<div class="q-rw"><span>문항을 새로 뽑고 섞기</span><button type="button" class="btn" data-p="re" data-f="re">다시 섞기</button></div>';
          h += '<div class="q-rw v"><span>이름</span>' + seg('name', [['b', '빈칸'], ['n', '학생마다']], pf.name, '', '이름') + (pf.name === 'n' ? '<div class="q-ns">' + (stu().map(function (x) {
            return '<label><input type="checkbox" data-i="ns" data-v="' + esc(x.skey) + '" data-f="ns.' + esc(x.skey) + '"' + (W.off[offK('n', x.skey)] ? '' : ' checked') + '>' + esc(x.sname) + '</label>';
          }).join('') || '<p class="q-em">이 반에 학생이 없어요.</p>') + '</div>' : '') + '</div>';
          h += '<div class="q-rw"><span>통과 개수</span>' + seg('pass', [['1', '넣기'], ['0', '빼기']], String(pf.pass), '', '통과 개수') + '</div>';
        }
        h += '<div class="q-rw"><span>인쇄 면</span>' + seg('dup', [['1', '양면'], ['0', '단면']], String(pf.dup), '', '인쇄 면') + '</div>';
        if (!w) W.pk.forEach(function (p) {
          if (!p.set || !p.all.length) return;
          h += '<div class="q-rw v"><span>번호' + (W.pk.length > 1 ? '<small>' + esc(p.title) + '</small>' : '') + '</span><span class="q-rg"><input type="text" inputmode="numeric" maxlength="5" class="q-nb" data-i="ra" data-v="' + esc(p.k) + '" data-f="ra.' + esc(p.k) + '" value="' + esc(p.a) + '" aria-label="' + esc(p.title + ' 처음 번호') + '">부터<input type="text" inputmode="numeric" maxlength="5" class="q-nb" data-i="rb" data-v="' + esc(p.k) + '" data-f="rb.' + esc(p.k) + '" value="' + esc(p.b) + '" aria-label="' + esc(p.title + ' 끝 번호') + '">까지</span></div>';
        });
        h += '</div>';
      }
      put(q('.q-pr'), h);
    }
    function stop() {                                  // 지금 인쇄할 수 없는 까닭
      var i, m, t;
      if (W.tab === 'w') { if (!list('test').length) return '인쇄할 학생을 골라 주세요'; }
      else {
        if (!W.pk.length) return '세트를 골라 주세요';
        for (i = 0; i < W.pk.length; i += 1) { if (W.pk[i].err) return '«' + W.pk[i].title + '» ' + W.pk[i].err; m = bad(W.pk[i]); if (m) return m; }
        if (W.pk.some(function (p) { return !p.set; })) return '불러오는 중이에요';
        for (i = 0; i < TY.length; i += 1) { t = TY[i][0]; if (pf.out[t] && isNaN(copies(t))) return '부수는 숫자로 적어 주세요'; if (pf.out[t] && copies(t) > 500) return '부수는 500까지 적어 주세요'; }
        if (pf.out.test && pf.name === 'n' && stu().length && !names().length) return '이름을 넣을 학생을 골라 주세요';
      }
      if (!pieces().length) return '뽑을 것을 골라 주세요';
      return '';
    }
    function foot(n) {
      if (holdOn('foot', function () { foot(n); })) return;
      var m = stop(), er = m && (/숫자|번호는|부수는|이름을/.test(m) || W.pk.some(function (p) { return p.err; }));
      put(q('.q-pg'), (er ? '<p class="q-er" role="alert" style="margin:0 0 8px">' + esc(m) + '</p>' : '') + '<button type="button" class="btn fill q-go" data-p="go" data-f="go" aria-disabled="' + !!m + '">인쇄' + (!m && n ? ' · ' + n + '장' : '') + '</button><p class="q-no">' + (pf.dup ? '프린터 창에서 «양면»을 골라 주세요' : '고른 모양은 다음에도 그대로예요') + '</p>');
    }
    /* 몇 장인지는 틈틈이 셈(학생이 많아도 창이 멈추지 않게) */
    function tally() {
      var my = ++cnt, a, i = 0, s = 0;
      if (stop()) { foot(0); return; }
      a = pieces();
      (function go() {
        var t = Date.now();
        if (my !== cnt || !on) return;
        for (; i < a.length && Date.now() - t < 40; i += 1) s += sheets(job(a[i][0], a[i][1]).n);
        if (i < a.length) { if (i && a.length > 8) foot(0); setTimeout(go, 0); } else foot(s);
      })();
    }
    function sheets(n) { return pf.dup ? Math.ceil(n / 2) : n; }
    function all() { if (!on) return; clearTimeout(tm); bk = {}; mid(); left(); right(); tally(); }
    function count() { mid(); if (q('.q-su b') && W.tab === 's') q('.q-su b').textContent = sum(); }
    function soon() { clearTimeout(tm); bk = {}; tm = setTimeout(function () { if (!on) return; count(); tally(); }, 180); }   /* 적는 동안: 적는 칸은 그대로 두고 종이만 */

    /* ---- 인쇄 ---- */
    function print() {
      var m = stop(), w, a, pg = [], mem = {}, tt;
      if (m) { toast(m); return; }
      try { w = window.open('', '_blank'); } catch (e) { w = null; }
      a = pieces();
      a.forEach(function (x) {
        var J = job(x[0], x[1]), k = x[0] + '|' + x[1].k, i, land = J.st.land;
        if (!mem[k]) { mem[k] = []; for (i = 1; i <= J.n; i += 1) mem[k].push(J.page(i)); }
        P.paper(land);
        mem[k].forEach(function (s) { pg.push({ svg: x[0] === 'test' ? P.named(s, x[2]) : s, land: land }); });
        if (pf.dup && J.n % 2) pg.push({ svg: '', land: land });
      });
      while (pg.length && !pg[pg.length - 1].svg) pg.pop();
      tt = (cn() ? cn() + ' · ' : '') + a[0][1].base;
      write(w, P.doc(pg, tt), tt);
    }
    /* 새 창(막히면 숨은 틀)에 쪽을 쓰고 글꼴 · 그림을 다 읽은 뒤 인쇄 */
    function write(w, html, tt) {
      var f = null, d;
      if (!w || w.closed) {
        f = document.createElement('iframe'); f.setAttribute('aria-hidden', 'true'); f.tabIndex = -1;
        f.style.cssText = 'position:fixed;right:0;bottom:0;width:0;height:0;border:0'; document.body.appendChild(f); w = f.contentWindow;
      }
      d = w.document; d.open(); d.write(html); d.close(); try { d.title = tt; w.focus(); } catch (e) { /* 창 이름만 */ }
      Promise.race([Promise.all(['R', 'B', 'L', 'X', 'Y'].map(function (k) { return d.fonts.load('20px HisPaper' + k, k === 'L' ? '0' : k === 'X' || k === 'Y' ? 'a' : '가'); })), new Promise(function (ok) { setTimeout(ok, 6000); })]).then(null, function () { return null; }).then(function () {
        setTimeout(function () { try { w.focus(); w.print(); } catch (e) { toast('인쇄 창을 열지 못했어요. 다시 눌러 주세요', true); } if (f) setTimeout(function () { if (f.parentNode) f.parentNode.removeChild(f); }, 60000); }, 60);
      });
    }

    /* ---- 누름 ---- */
    function step(t, i) {                              // 직접 맞추기 한 걸음 · 못 가면 거짓
      var b = list(W.v)[W.b], o, T, fn;
      if (!b) return false;
      o = opt(W.v, b); T = P.tune(o.o); fn = T && T.rows[i] && T.rows[i][t];
      if (!fn) return false;
      fn(); took(o, base(W.v)); return true;
    }
    function took(o, tt) {
      var st = o.o.st, k, land = st.land || 0;
      if (land !== pf.land[tt]) { pf.land[tt] = land; keep(); for (k in ST) if (k.indexOf(tt + '|') === 0) ST[k] = {}; return; }
      ST[o.k] = {}; for (k in st) if (k !== 'land') ST[o.k][k] = st[k];
    }
    function tuned() { mid(); right(); tally(); }
    function act(p, v, el) {
      var b, o, i;
      if (el.getAttribute('aria-disabled') === 'true' && p !== 'go') return;
      if (p === 'x') close();
      else if (p === 'tab') { if (W.tab === v) return; W.tab = v; W.b = 0; W.p = 1; W.te = false; if (v === 'w' && !W.wr) wrongLoad(); all(); }
      else if (p === 'rg') { W.rg = v; W.b = 0; W.p = 1; all(); }
      else if (p === 'fo') { W.fo['#' + v] = el.getAttribute('aria-expanded') !== 'true'; left(); }
      else if (p === 'none') { W.pk = []; W.b = 0; W.p = 1; all(); }
      else if (p === 'wre') wrongLoad();
      else if (p === 'wall') { o = wrongs().filter(function (s) { return s.items.length; }); b = o.some(function (s) { return !W.off[offK('w', s.sid)]; }); o.forEach(function (s) { W.off[offK('w', s.sid)] = b; }); W.b = 0; W.p = 1; all(); }
      else if (p === 'see') { if (W.off[offK('w', v)]) { W.off[offK('w', v)] = false; bk = {}; } o = list(W.v); for (i = 0; i < o.length; i += 1) if (o[i].k === 'w' + v) { W.b = i; W.p = 1; } all(); }
      else if (p === 'v') { W.v = v; W.p = 1; mid(); right(); }
      else if (p === 'zm') { W.zoom = !W.zoom; mid(); }
      else if (p === 'pv') { if (W.p > 1) W.p -= 1; else { W.b -= 1; W.p = job(W.v, list(W.v)[W.b]).n; } turned(); }
      else if (p === 'nx') { if (W.p < J0.n) W.p += 1; else { W.b += 1; W.p = 1; } turned(); }
      else if (p === 'te') { W.te = true; mid(); i = q('.q-te'); if (i) { i.focus(); i.select(); } }
      else if (p === 'p') { o = opt(W.v, list(W.v)[W.b]); P.wipe(o.o.st, true); if (+v) o.o.st.p = +v; took(o, base(W.v)); W.p = 1; tuned(); }
      else if (p === 'vf') { if (W.tab === 'w') pf.wv = v; else pf.vf = v; keep(); all(); }
      else if (p === 'gf' || p === 'mode' || p === 'ord' || p === 'name') { pf[p] = v; keep(); W.b = 0; W.p = 1; all(); }
      else if (p === 'pass' || p === 'dup') { pf[p] = +v; keep(); all(); }
      else if (p === 'fx') { W.fx[v] = !W.fx[v]; right(); }
      else if (p === 'ts') { o = opt(W.v, list(W.v)[W.b]); b = P.tune(o.o); v = v.split(':'); b.rows[+v[0]].set(+v[1]); took(o, base(W.v)); tuned(); }
      else if (p === 'dn' || p === 'up') { if (step(p, +v)) tuned(); }
      else if (p === 'rec') { o = opt(W.v, list(W.v)[W.b]); P.wipe(o.o.st, !P.own(o.o.st)); took(o, base(W.v)); tuned(); }
      else if (p === 're') { bk = {}; o = W.pk.filter(function (x) { return x.set && x.all.length; }); (pf.mode === 'n' && o.length > 1 ? o.map(function (x) { return [x]; }) : [o]).forEach(function (a) { env.seed(seedOf(a), true); }); all(); toast('새로 섞었어요 · 시험 코드 ' + list('test').map(function (x) { return x.code; }).join(' · ')); }
      else if (p === 'go') print();
    }
    function turned() { mid(); right(); if (W.tab === 'w') left(); }
    /* 종이 위 칸 경계를 끌기 = «직접 맞추기»의 칸 폭 − / + 와 같은 값(1mm 씩 · 끝에서 멈춤) */
    function barAt() { var a = T0 && J0 && J0.r && J0.r.bars && J0.r.bars.length && !(J0.list && W.p > J0.list[0].n) ? T0.rows : [], i; for (i = 0; i < a.length; i += 1) if (a[i].bar) return i; return -1; }
    function grab(ev, i) { ev.preventDefault(); gx = { i: i, x: ev.clientX, n: 0, to: 0, w: 0, s: q('.q-pp').clientWidth / P.box().W * 72 / 25.4 }; q('.q-pm').classList.add('q-dg'); }
    function pull() {
      var d, c = 0;
      if (!gx) return;
      gx.w = 0;
      while (gx.n !== gx.to) { d = gx.to > gx.n ? 1 : -1; if (!step(d > 0 ? 'dn' : 'up', gx.i)) break; gx.n += d; c = 1; }
      if (c) tuned();
    }
    function onMove(ev) {
      if (!gx) return;
      if (!ev.buttons) { drop(); return; }             /* 창 밖에서 뗌 */
      gx.to = Math.round((ev.clientX - gx.x) / gx.s);
      if (!gx.w) gx.w = window.requestAnimationFrame(pull);
    }
    function drop() { if (!gx) return; if (gx.w) { window.cancelAnimationFrame(gx.w); pull(); } gx = null; if (q('.q-pm')) q('.q-pm').classList.remove('q-dg'); }
    function onClick(ev) {
      var el = ev.target.closest ? ev.target.closest('[data-p]') : null, p;
      ev.stopPropagation(); down = 0; wait = false;
      if (!el) return;
      p = el.getAttribute('data-p');
      if ((p === 'dn' || p === 'up') && held && Date.now() - held < 700) { held = 0; return; }   /* 손가락 · 마우스는 onDown 이 이미 함 */
      act(p, el.getAttribute('data-v'), el);
    }
    function onDown(ev) {                              // 누르고 있으면 이어서
      var el = ev.target.closest ? ev.target.closest('[data-p]') : null, p = el ? el.getAttribute('data-p') : '', v = ev.target.getAttribute ? ev.target.getAttribute('data-g') : null;
      if (v !== null && !ev.button) { grab(ev, +v); return; }
      if ((p !== 'dn' && p !== 'up') || ev.button) { down = Date.now(); return; }
      v = +el.getAttribute('data-v'); held = Date.now();
      function go(first) { if (!on || !step(p, v)) { hold = 0; return; } tuned(); if (first || hold) hold = setTimeout(go, first ? 420 : 110); }
      clearTimeout(hold); go(true);
    }
    function onUp() { drop(); down = 0; setTimeout(flush, 40); if (hold) { clearTimeout(hold); hold = 0; held = Date.now(); } }
    function onInput(ev) {
      var el = ev.target, k = el.getAttribute('data-i'), v = el.getAttribute('data-v'), i;
      ev.stopPropagation();
      if (k === 'q') { W.q = el.value; left(); return; }
      if (k === 'n' || k === 'ra' || k === 'rb') { i = at(v); if (i < 0) return; W.pk[i][k === 'n' ? 'n' : k === 'ra' ? 'a' : 'b'] = el.value; soon(); return; }
      if (k === 'cp') { W.cp[v] = el.value; tally(); }
    }
    function onChange(ev) {
      var el = ev.target, k = el.getAttribute('data-i'), v = el.getAttribute('data-v'), i, box, it;
      ev.stopPropagation();
      if (k === 'pk') {
        i = at(v);
        if (i >= 0) W.pk.splice(i, 1);
        else { box = v.charAt(0) === 'b'; it = (box ? boxes() : sets()).filter(function (x) { return x.id === v.slice(2); })[0]; if (it) add(it, box); }
        W.b = 0; W.p = 1; all();
      } else if (k === 'out') {
        pf.out[v] = el.checked ? 1 : 0; keep(); if (el.checked && (v !== 'fold' || list('fold').length)) { W.v = v; W.p = 1; } mid(); right(); tally();
      } else if (k === 'cls') { W.cls = el.value; W.cp = {}; all(); }
      else if (k === 'wc') { W.wc = el.value; wrongLoad(); }
      else if (k === 'ws') { W.off[offK('w', v)] = !el.checked; W.b = 0; W.p = 1; all(); }
      else if (k === 'ns') { W.off[offK('n', v)] = !el.checked; all(); }
      else if (k === 'n' || k === 'ra' || k === 'rb') {
        i = at(v); if (k === 'n' && i >= 0 && W.pk[i].set && (!el.value.trim() || int(el.value) === 0)) W.pk[i].n = el.value = String(W.pk[i].all.length);   /* 비움 · 0 = 전부 */
        clearTimeout(tm); bk = {}; wait = true; count(); right(); tally(); }
      else if (k === 'cp') { if (!el.value.trim()) W.cp[v] = ''; wait = true; right(); tally(); }
      else if (k === 'tt') { wait = true; named(el.value); }
      if (wait) setTimeout(function () { wait = false; flush(); }, 0);
    }
    function named(v) {
      var b = list(W.v)[W.b];
      if (!W.te) return;
      W.te = false; v = str(v).replace(/\s+/g, ' ').trim();
      if (b) { if (v) W.ttl[b.tk] = v; else delete W.ttl[b.tk]; }
      bk = {}; mid(); tally();
    }
    function onBlur(ev) { if (ev.target.getAttribute && ev.target.getAttribute('data-i') === 'tt') { var v = ev.target.value; setTimeout(function () { if (on && W.te) named(v); }, 0); } }
    function onKey(ev) {
      var a, i, el = ev.target;
      if (!on) return;
      ev.stopPropagation();
      if (ev.isComposing || ev.keyCode === 229) return;
      if (ev.key === 'Escape') { ev.preventDefault(); if (W.te) { W.te = false; mid(); i = q('.q-ti'); if (i) i.focus(); } else close(); return; }
      if (ev.key === 'Enter' && el.getAttribute && el.getAttribute('data-i') === 'tt') { ev.preventDefault(); named(el.value); i = q('.q-ti'); if (i) i.focus(); return; }
      if ((ev.key === 'ArrowLeft' || ev.key === 'ArrowRight') && el.className.indexOf('q-vw') === 0) { i = q(ev.key === 'ArrowLeft' ? '[data-p=pv]' : '[data-p=nx]'); if (i) act(i.getAttribute('data-p'), '', i); if (q('.q-vw')) q('.q-vw').focus(); return; }
      if (ev.key !== 'Tab') return;
      a = Array.prototype.filter.call(root.querySelectorAll('button,input,select,[tabindex="0"]'), function (x) { return !x.disabled && x.offsetParent !== null; });
      if (!a.length) return;
      if (!root.contains(document.activeElement)) { ev.preventDefault(); a[0].focus(); return; }
      if (ev.shiftKey && (document.activeElement === a[0] || document.activeElement === q('.q-pw'))) { ev.preventDefault(); a[a.length - 1].focus(); }
      else if (!ev.shiftKey && document.activeElement === a[a.length - 1]) { ev.preventDefault(); a[0].focus(); }
    }
    function eat(ev) { ev.preventDefault(); ev.stopPropagation(); }

    function wrongLoad() {
      var my = {}, c = W.wc;
      W.wr = { wait: my }; W.b = 0; W.p = 1; if (on) all();
      if (!c) { W.wr = { rows: [], today: env.today() }; if (on) all(); return; }
      Promise.resolve().then(function () { return env.L.setWrongStaff ? env.L.setWrongStaff(env.DA().rpc, c) : { ok: false, err: 'old' }; }).then(null, function () { return { ok: false, err: 'network' }; }).then(function (r) {
        if (!on || !W.wr || W.wr.wait !== my) return;
        if (r && r.ok) W.wr = { rows: isArr(r.rows) ? r.rows : [], today: env.isDay(r.today) ? r.today : env.today() };
        else W.wr = { err: r && r.err === 'old' ? '쌓인 오답 시험지를 쓰려면 서버 준비(SQL)를 먼저 넣어 주세요' : env.err(r), old: !!(r && r.err === 'old') };
        all();
      });
    }

    function open(o) {
      var my, st;
      o = o || {}; if (on) close(true);
      my = ++gen; on = true; back = str(o.back); pf = load(); ST = {}; SG = {}; jobs = {}; jn = 0; bk = {};
      W = { tab: o.wrong ? 'w' : 's', pk: [], q: '', cls: '', off: {}, cp: {}, ttl: {}, fo: {}, fx: {}, v: 'test', b: 0, p: 1, zoom: false, te: false, wc: '', rg: 'all', wr: null, bx: null };
      if (!document.getElementById('pt-css')) { st = document.createElement('style'); st.id = 'pt-css'; st.textContent = CSS; document.head.appendChild(st); }
      root = document.createElement('div'); root.id = 'pt'; root.className = 'k2';
      root.innerHTML = '<div class="q-pw" role="dialog" aria-modal="true" aria-labelledby="pt-t" tabindex="-1"><div class="q-ph"><h2 id="pt-t">인쇄</h2><button type="button" class="x" data-p="x" aria-label="닫기">×</button></div><div class="q-pb"><div class="q-pl"></div><div class="q-pm"><p class="q-nt">불러오는 중이에요</p></div><div class="q-pr"></div><div class="q-pg"></div></div></div>';
      document.body.appendChild(root); document.documentElement.classList.add('pt-on');
      root.addEventListener('click', onClick); root.addEventListener('pointerdown', onDown); root.addEventListener('input', onInput); root.addEventListener('change', onChange); root.addEventListener('focusout', onBlur);
      root.addEventListener('dragover', eat); root.addEventListener('drop', eat); root.addEventListener('paste', function (e) { e.stopPropagation(); });
      document.addEventListener('pointerup', onUp, true); document.addEventListener('pointermove', onMove, true); document.addEventListener('pointercancel', onUp, true); document.addEventListener('keydown', onKey, true); window.addEventListener('resize', size);
      q('.q-pw').focus();
      W.wc = str(o.cls); if (!W.wc || !has(D().cname, W.wc)) W.wc = wcs()[0] || '';
      if (o.cls && has(D().cname, str(o.cls))) W.cls = str(o.cls);
      P.ready().then(function () {
        if (my !== gen || !on) return;
        (isArr(o.ids) ? o.ids : []).forEach(function (id) { var x = sets().filter(function (y) { return y.id === id; })[0]; if (x) add(x, false); });
        (isArr(o.box) ? o.box : []).forEach(function (id) { var x = boxes().filter(function (y) { return y.id === id; })[0]; if (x) add(x, true); });
        if (W.tab === 'w') wrongLoad(); else all();
        if (env.boxOn() && !env.boxItems().length && !env.S.box) env.L.boxList(env.DA().rpc).then(function (r) {   /* 보관함을 아직 안 열어 본 때 */
          if (my !== gen || !on || !r || !r.ok || !isArr(r.items)) return;
          W.bx = r.items; if (W.tab === 's') left();
          (isArr(o.box) ? o.box : []).forEach(function (id) { var x = boxes().filter(function (y) { return y.id === id; })[0]; if (x) add(x, true); });
        }, function () { return null; });
      }).then(null, function (e) {
        if (my !== gen || !on) return;
        if (e && e.message !== 'font' && window.console) window.console.error(e);
        close(); toast('인쇄 창을 불러오지 못했어요. 인터넷 연결을 확인하고 다시 눌러 주세요', true);
      });
    }
    function close(quiet) {
      var el;
      if (!on) return;
      on = false; gen += 1; clearTimeout(tm); clearTimeout(hold); hold = down = 0; gx = null; wait = false; late = {};
      document.removeEventListener('pointerup', onUp, true); document.removeEventListener('pointermove', onMove, true); document.removeEventListener('pointercancel', onUp, true); document.removeEventListener('keydown', onKey, true); window.removeEventListener('resize', size);
      document.documentElement.classList.remove('pt-on');
      if (root && root.parentNode) root.parentNode.removeChild(root);
      root = null; jobs = {}; bk = {}; J0 = T0 = null;
      if (quiet || !back) return;
      el = document.querySelector(back.charAt(0) === '[' ? back : '[data-act="' + back + '"]'); if (el) { try { el.focus(); } catch (e) { /* 단추가 사라짐 */ } }
    }
    return { open: open, isOpen: function () { return on; }, close: close };
  }
  window.LecPaperT = { create: create };
})();
